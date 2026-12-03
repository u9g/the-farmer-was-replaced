#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define ND 32
#define NR 725
#define MAX_NS 128
#define MAX_LEN 40
#define KNN 14
#define MAX_INL 256

// Smooth CDF lookup table for raw_tail and rb_dur: step 0.002s, [0.0 .. 3.0s] -> 1500 bins
#define LUT_N 1500
#define LUT_DT 0.002f
#define LUT_INV 500.0f

// Integration grids
#define GA 56
#define TA0 3.65f
#define DTA 0.015f

#define GB 36
#define TB0 2.30f
#define DTB 0.015f

static const float DT = 200.0f / 6075.0f;

static uint8_t Dmat[NR][NR];
static uint8_t D_start[ND][NR];
static uint8_t D_end[ND][NR];
static uint16_t knn[NR][KNN];
static int sp_t[ND];
static float pt_s[ND];
static float base_bias[ND];
static float cell_inl_deg[NR];

static int n_inl;
static uint16_t inl_u[MAX_INL], inl_v[MAX_INL];
static uint8_t inl_deg[NR];
static uint16_t inl_nb[NR][6];

static int NS;
static float raw_tail_cdf[ND][LUT_N]; // P(raw_tail[ti] <= x)
static float rb_dur_cdf[ND][LUT_N];   // P(rb_dur[ti] <= x)
static float raw_tail_mean[ND];

// State
static int paths[ND][MAX_LEN];
static int plen_cells[ND];
static int pmv[ND];
static int trs[ND];
static float inls[ND];
static int ra_wat[ND];
static int sum_wat;
static int loc_d[NR], loc_k[NR];
static float cell_act[NR]; // approximate arrival action of each cell (for xcasw_s detection!)
static int n_split;

static float FA[ND][GA]; // CDF of doneA[ti] on grid TA0 + (g+0.5)*DTA
static float meanA[ND];
static float hol_prob[ND];
static float xcasw_pen[ND];

// Best state
static int best_paths[ND][MAX_LEN];
static int best_len[ND];
static int best_wat[ND];
static double best_obj = 1e18;

// Params
static int max_ra_wat = 15;
static float wB = 1.0f;
static float avg_w = 0.08f;
static float mv_w = 0.00022f;
static float split_w = 0.0012f;
static float wat_cost = 0.0003f;

static uint64_t rng_state = 1;
static inline uint64_t xorshift64(void) {
    uint64_t x = rng_state;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    rng_state = x;
    return x * 2685821657736338717ULL;
}
static inline double rand_u01(void) { return (xorshift64() >> 11) * (1.0 / 9007199254740992.0); }
static inline int rand_int(int n) { return (int)(xorshift64() % (uint64_t)n); }

static inline int calc_pmv(int ti, const int *p, int L) {
    int s = D_start[ti][p[0]];
    for (int k = 0; k < L - 1; k++) s += Dmat[p[k]][p[k + 1]];
    return s;
}

static void update_cell_act(int ti) {
    const int *p = paths[ti];
    int L = plen_cells[ti];
    float t = (float)(sp_t[ti] + D_start[ti][p[0]]);
    for (int k = 0; k < L; k++) {
        if (k > 0) t += (float)Dmat[p[k - 1]][p[k]];
        t += 2.0f;
        cell_act[p[k]] = t;
        t += 0.20f * (float)inl_deg[p[k]];
    }
}

static inline float lut_lookup(const float *lut, float x) {
    if (x <= 0.0f) return 0.0f;
    float idx = x * LUT_INV;
    int i = (int)idx;
    if (i >= LUT_N - 1) return 1.0f;
    float f = idx - (float)i;
    return lut[i] * (1.0f - f) + lut[i + 1] * f;
}

static void recompute_xcasw_and_F(int dirty_mask_all, int d1, int d2) {
    // Recompute exact xcasw_s (+0.050s sleep) penalty on all 116 inline edges
    float new_pen[ND];
    memset(new_pen, 0, sizeof(new_pen));
    int nsp = 0;
    for (int e = 0; e < n_inl; e++) {
        int u = inl_u[e], v = inl_v[e];
        int du = loc_d[u], dv = loc_d[v];
        if (du != dv) {
            nsp++;
            float au = cell_act[u], av = cell_act[v];
            if (au >= av) {
                if (au - av < 8.0f) new_pen[du] += 0.050f;
            } else {
                if (av - au < 8.0f) new_pen[dv] += 0.050f;
            }
        }
    }
    n_split = nsp;

    for (int ti = 0; ti < ND; ti++) {
        int changed = dirty_mask_all || ti == d1 || ti == d2 || (fabsf(new_pen[ti] - xcasw_pen[ti]) > 1e-6f);
        xcasw_pen[ti] = new_pen[ti];
        if (!changed) continue;
        int k = ra_wat[ti];
        float lp = (sp_t[ti] + pmv[ti] + 2 * plen_cells[ti] + k) * DT + inls[ti] + base_bias[ti] + xcasw_pen[ti];
        float gf = k ? 0.907f : 1.001f;
        float tr_s = trs[ti] * DT;
        float floor_t = lp + gf;
        const float *lut = raw_tail_cdf[ti];
        float *fa = FA[ti];
        float m = TA0;
        for (int g = 0; g < GA; g++) {
            float t = TA0 + (g + 0.5f) * DTA;
            float fv;
            if (t < floor_t) fv = 0.0f;
            else fv = lut_lookup(lut, t - lp - tr_s);
            fa[g] = fv;
            m += (1.0f - fv) * DTA;
        }
        meanA[ti] = m;
    }
}

static double eval_obj(float *out_EA, float *out_EB, int update_hol) {
    float HA[GA];
    for (int g = 0; g < GA; g++) HA[g] = 1.0f;
    for (int ti = 0; ti < ND; ti++) {
        const float *fa = FA[ti];
        for (int g = 0; g < GA; g++) HA[g] *= fa[g];
    }
    float EA = TA0;
    int g_lo = 0, g_hi = GA;
    for (int g = 0; g < GA; g++) {
        EA += (1.0f - HA[g]) * DTA;
        if (HA[g] < 1e-4f) g_lo = g + 1;
    }
    if (g_lo > 0) g_lo--;
    while (g_hi > g_lo + 1 && HA[g_hi - 2] > 0.9999f) g_hi--;

    // Only integrate over active support [g_lo .. g_hi) — ~12-16 bins instead of 72! (5x faster!)
    float lag_b[ND];
    for (int ti = 0; ti < ND; ti++) {
        const float *fa = FA[ti];
        float ph = 0.0f;
        float prev_f = (g_lo > 0) ? fa[g_lo - 1] : 0.0f;
        int sh = (int)roundf(pt_s[ti] / DTA);
        float over = 0.0f;
        for (int g = g_lo; g < g_hi; g++) {
            float f = fa[g];
            float df = f - prev_f;
            prev_f = f;
            if (f > 1e-5f) {
                float h_minus = HA[g] / f;
                if (df > 1e-6f) ph += df * h_minus;
                int gs = g - sh;
                float f_shifted = (gs < 0) ? 0.0f : fa[gs];
                over += (1.0f - f_shifted) * h_minus * DTA;
            }
        }
        if (update_hol) hol_prob[ti] = ph;
        lag_b[ti] = ph * 0.085f + over;
    }

    // Round B independent CDF integral: Y_ti = lag_b[ti] + rb_dur[ti]
    float HB[GB];
    for (int g = 0; g < GB; g++) HB[g] = 1.0f;
    for (int ti = 0; ti < ND; ti++) {
        const float *lut = rb_dur_cdf[ti];
        float lb = lag_b[ti];
        for (int g = 0; g < GB; g++) {
            float t = TB0 + (g + 0.5f) * DTB - lb;
            HB[g] *= lut_lookup(lut, t);
        }
    }
    float EB = TB0;
    for (int g = 0; g < GB; g++) EB += (1.0f - HB[g]) * DTB;

    if (out_EA) *out_EA = EA;
    if (out_EB) *out_EB = EB;

    float sum_mA = 0.0f, overflow = 0.0f;
    int tot_mv = 0;
    const float TA_MAX = TA0 + GA * DTA;
    for (int ti = 0; ti < ND; ti++) {
        sum_mA += meanA[ti];
        tot_mv += pmv[ti] + trs[ti];
        int k = ra_wat[ti];
        float lp = (sp_t[ti] + pmv[ti] + 2 * plen_cells[ti] + k) * DT + inls[ti] + base_bias[ti] + xcasw_pen[ti];
        float gf = k ? 0.907f : 1.001f;
        float tail_e = raw_tail_mean[ti] + trs[ti] * DT;
        float est = lp + (tail_e > gf ? tail_e : gf);
        if (est > TA_MAX - 0.05f) overflow += (est - (TA_MAX - 0.05f));
    }
    return (double)EA + (double)wB * (double)EB + (double)avg_w * (double)(sum_mA / ND) + 2.0 * (double)overflow
           + (double)mv_w * tot_mv + (double)split_w * n_split + (double)wat_cost * sum_wat;
}

static void polish_path(int ti) {
    int *p = paths[ti];
    int L = plen_cells[ti];
    int imp = 1;
    while (imp) {
        imp = 0;
        for (int a = 0; a < L - 1; a++) {
            for (int b = a + 1; b < L; b++) {
                int da = (a == 0) ? D_start[ti][p[a]] : Dmat[p[a - 1]][p[a]];
                int db = (b + 1 == L) ? D_end[ti][p[b]] : Dmat[p[b]][p[b + 1]];
                int na = (a == 0) ? D_start[ti][p[b]] : Dmat[p[a - 1]][p[b]];
                int nb = (b + 1 == L) ? D_end[ti][p[a]] : Dmat[p[a]][p[b + 1]];
                if (na + nb < da + db) {
                    int l = a, r = b;
                    while (l < r) { int t = p[l]; p[l] = p[r]; p[r] = t; l++; r--; }
                    imp = 1;
                }
            }
        }
        for (int a = 0; a < L; a++) {
            int c = p[a];
            int d_prev_c = (a == 0) ? D_start[ti][c] : Dmat[p[a - 1]][c];
            int d_c_next = (a + 1 == L) ? D_end[ti][c] : Dmat[c][p[a + 1]];
            int d_prev_next;
            if (a == 0) d_prev_next = (L == 1) ? D_end[ti][c] : D_start[ti][p[1]];
            else if (a + 1 == L) d_prev_next = D_end[ti][p[a - 1]];
            else d_prev_next = Dmat[p[a - 1]][p[a + 1]];
            int old_rem = d_prev_c + d_c_next - d_prev_next;
            int best_pos = -1, best_delta = 0;
            for (int b = 0; b < L; b++) {
                if (b == a) continue;
                int ins;
                if (b < a) {
                    if (b == 0) ins = D_start[ti][c] + Dmat[c][p[0]] - D_start[ti][p[0]];
                    else ins = Dmat[p[b - 1]][c] + Dmat[c][p[b]] - Dmat[p[b - 1]][p[b]];
                } else {
                    int pb = p[b];
                    ins = Dmat[pb][c] + ((b + 1 == L) ? D_end[ti][c] : Dmat[c][p[b + 1]])
                                      - ((b + 1 == L) ? D_end[ti][pb] : Dmat[pb][p[b + 1]]);
                }
                int delta = ins - old_rem;
                if (delta < best_delta) { best_delta = delta; best_pos = b; }
            }
            if (best_pos != -1) {
                if (best_pos < a) {
                    for (int k = a; k > best_pos; k--) p[k] = p[k - 1];
                    p[best_pos] = c;
                } else {
                    for (int k = a; k < best_pos; k++) p[k] = p[k + 1];
                    p[best_pos] = c;
                }
                imp = 1;
                break;
            }
        }
    }
    pmv[ti] = calc_pmv(ti, p, L);
    trs[ti] = D_end[ti][p[L - 1]];
    for (int k = 0; k < L; k++) { loc_d[p[k]] = ti; loc_k[p[k]] = k; }
    update_cell_act(ti);
}

static void save_best(double obj) {
    best_obj = obj;
    for (int ti = 0; ti < ND; ti++) {
        best_len[ti] = plen_cells[ti];
        best_wat[ti] = ra_wat[ti];
        memcpy(best_paths[ti], paths[ti], plen_cells[ti] * sizeof(int));
    }
}

static void build_kde_cdf(const float *samples, int n, float sigma, float *lut) {
    float inv_s = 1.0f / (sigma * 1.41421356f);
    for (int i = 0; i < LUT_N; i++) {
        float x = i * LUT_DT;
        double acc = 0.0;
        for (int s = 0; s < n; s++) {
            acc += 0.5 * (1.0 + erf((x - samples[s]) * inv_s));
        }
        lut[i] = (float)(acc / n);
    }
}

int main(int argc, char **argv) {
    if (argc < 12) {
        fprintf(stderr, "Usage: %s input.txt output.txt iters seed T0 T1 max_wat wB avg_w mv_w split_w [wat_cost]\n", argv[0]);
        return 1;
    }
    const char *in_path = argv[1];
    const char *out_path = argv[2];
    int iters = atoi(argv[3]);
    rng_state = (uint64_t)atoll(argv[4]) + 987654321ULL;
    double T0 = atof(argv[5]);
    double T1 = atof(argv[6]);
    max_ra_wat = atoi(argv[7]);
    wB = (float)atof(argv[8]);
    avg_w = (float)atof(argv[9]);
    mv_w = (float)atof(argv[10]);
    split_w = (float)atof(argv[11]);
    if (argc > 12) wat_cost = (float)atof(argv[12]);

    FILE *f = fopen(in_path, "r");
    if (!f) { perror("open input"); return 1; }
    int nr_in, nd_in;
    if (fscanf(f, "%d %d %d", &nr_in, &nd_in, &NS) != 3) return 2;
    for (int i = 0; i < NR; i++)
        for (int j = 0; j < NR; j++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; Dmat[i][j] = (uint8_t)v; }
    for (int i = 0; i < NR; i++)
        for (int k = 0; k < KNN; k++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; knn[i][k] = (uint16_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; D_start[ti][i] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; D_end[ti][i] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++) if (fscanf(f, "%d", &sp_t[ti]) != 1) return 2;
    for (int ti = 0; ti < ND; ti++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; pt_s[ti] = v * DT; }
    for (int ti = 0; ti < ND; ti++) if (fscanf(f, "%f", &base_bias[ti]) != 1) return 2;
    if (fscanf(f, "%d", &n_inl) != 1) return 2;
    memset(inl_deg, 0, sizeof(inl_deg));
    memset(cell_inl_deg, 0, sizeof(cell_inl_deg));
    for (int e = 0; e < n_inl; e++) {
        int u, v; if (fscanf(f, "%d %d", &u, &v) != 2) return 2;
        inl_u[e] = u; inl_v[e] = v;
        inl_nb[u][inl_deg[u]++] = v;
        inl_nb[v][inl_deg[v]++] = u;
        cell_inl_deg[u] += 0.17f * DT;
        cell_inl_deg[v] += 0.17f * DT;
    }
    float tmp_samp[MAX_NS];
    for (int ti = 0; ti < ND; ti++) {
        float sm = 0.0f;
        for (int s = 0; s < NS; s++) { if (fscanf(f, "%f", &tmp_samp[s]) != 1) return 2; sm += tmp_samp[s]; }
        raw_tail_mean[ti] = sm / NS;
        build_kde_cdf(tmp_samp, NS, 0.014f, raw_tail_cdf[ti]);
    }
    for (int ti = 0; ti < ND; ti++) {
        for (int s = 0; s < NS; s++) if (fscanf(f, "%f", &tmp_samp[s]) != 1) return 2;
        build_kde_cdf(tmp_samp, NS, 0.012f, rb_dur_cdf[ti]);
    }

    sum_wat = 0;
    for (int ti = 0; ti < ND; ti++) {
        int L, w; if (fscanf(f, "%d %d", &L, &w) != 2) return 2;
        plen_cells[ti] = L;
        ra_wat[ti] = (sum_wat < max_ra_wat && w) ? 1 : 0;
        sum_wat += ra_wat[ti];
        for (int k = 0; k < L; k++) if (fscanf(f, "%d", &paths[ti][k]) != 1) return 2;
    }
    fclose(f);

    for (int ti = 0; ti < ND; ti++) {
        inls[ti] = 0.0f;
        for (int k = 0; k < plen_cells[ti]; k++) inls[ti] += cell_inl_deg[paths[ti][k]];
        polish_path(ti);
    }
    memset(xcasw_pen, 0, sizeof(xcasw_pen));
    recompute_xcasw_and_F(1, -1, -1);

    float initA, initB;
    double cur_o = eval_obj(&initA, &initB, 1);
    save_best(cur_o);

    int hol_top[10];
    double log_ratio = log(T1 / T0);
    int acc = 0;

    // Backup buffers for rollback
    float bak_FA[ND][GA];
    float bak_mA[ND];
    float bak_xp[ND];

    for (int it = 0; it < iters; it++) {
        if ((it & 2047) == 0) {
            eval_obj(NULL, NULL, 1);
            int ord[ND];
            for (int i = 0; i < ND; i++) ord[i] = i;
            for (int i = 0; i < 10; i++) {
                int bi = i;
                for (int j = i + 1; j < ND; j++)
                    if (hol_prob[ord[j]] > hol_prob[ord[bi]]) bi = j;
                int t = ord[i]; ord[i] = ord[bi]; ord[bi] = t;
                hol_top[i] = ord[i];
            }
        }
        double temp = T0 * exp(log_ratio * ((double)it / (double)iters));
        double mv = rand_u01();

        if (mv < 0.20) {
            int ti = rand_int(ND);
            int L = plen_cells[ti];
            if (L < 2) continue;
            int a = rand_int(L - 1);
            int b = a + 1 + rand_int(L - 1 - a);
            int *p = paths[ti];
            int od = ((a == 0) ? D_start[ti][p[a]] : Dmat[p[a - 1]][p[a]]) + ((b + 1 < L) ? Dmat[p[b]][p[b + 1]] : 0);
            int nd = ((a == 0) ? D_start[ti][p[b]] : Dmat[p[a - 1]][p[b]]) + ((b + 1 < L) ? Dmat[p[a]][p[b + 1]] : 0);
            int opmv = pmv[ti], otr = trs[ti], osp = n_split;
            memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen));

            int l = a, r = b;
            while (l < r) { int t = p[l]; p[l] = p[r]; p[r] = t; l++; r--; }
            pmv[ti] = opmv - od + nd;
            trs[ti] = D_end[ti][p[L - 1]];
            update_cell_act(ti);
            recompute_xcasw_and_F(0, ti, -1);
            double no = eval_obj(NULL, NULL, 0);
            if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                cur_o = no; acc++;
                for (int k = a; k <= b; k++) loc_k[p[k]] = k;
                if (cur_o < best_obj) save_best(cur_o);
            } else {
                l = a; r = b;
                while (l < r) { int t = p[l]; p[l] = p[r]; p[r] = t; l++; r--; }
                pmv[ti] = opmv; trs[ti] = otr; n_split = osp;
                update_cell_act(ti);
                memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
            }
        } else if (mv < 0.32) {
            int ti = rand_int(ND);
            int L = plen_cells[ti];
            double r1 = rand_u01();
            int sl = (r1 < 0.65) ? 1 : ((r1 < 0.90) ? 2 : 3);
            if (L <= sl + 1) continue;
            int a = rand_int(L - sl + 1);
            int b = rand_int(L - sl + 1);
            if (a == b) continue;
            int old_p[MAX_LEN]; memcpy(old_p, paths[ti], L * sizeof(int));
            int opmv = pmv[ti], otr = trs[ti], osp = n_split;
            memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen));

            int seg[3];
            for (int k = 0; k < sl; k++) seg[k] = paths[ti][a + k];
            if (sl > 1 && rand_u01() < 0.30) {
                for (int k = 0; k < sl / 2; k++) { int t = seg[k]; seg[k] = seg[sl - 1 - k]; seg[sl - 1 - k] = t; }
            }
            int tmp[MAX_LEN], idx = 0;
            for (int k = 0; k < a; k++) tmp[idx++] = old_p[k];
            for (int k = a + sl; k < L; k++) tmp[idx++] = old_p[k];
            int *p = paths[ti];
            for (int k = 0; k < b; k++) p[k] = tmp[k];
            for (int k = 0; k < sl; k++) p[b + k] = seg[k];
            for (int k = b; k < L - sl; k++) p[k + sl] = tmp[k];
            pmv[ti] = calc_pmv(ti, p, L);
            trs[ti] = D_end[ti][p[L - 1]];
            update_cell_act(ti);
            recompute_xcasw_and_F(0, ti, -1);
            double no = eval_obj(NULL, NULL, 0);
            if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                cur_o = no; acc++;
                for (int k = 0; k < L; k++) loc_k[p[k]] = k;
                if (cur_o < best_obj) save_best(cur_o);
            } else {
                memcpy(paths[ti], old_p, L * sizeof(int));
                pmv[ti] = opmv; trs[ti] = otr; n_split = osp;
                update_cell_act(ti);
                memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
            }
        } else if (mv < 0.78) {
            int ti = (rand_u01() < 0.55) ? hol_top[rand_int(10)] : rand_int(ND);
            int Li = plen_cells[ti];
            double r1 = rand_u01();
            int sl = (r1 < 0.58) ? 1 : ((r1 < 0.85) ? 2 : 3);
            if (Li <= 10 + sl) continue;
            int ki = rand_int(Li - sl + 1);
            int c = paths[ti][ki];
            int nb_c = knn[c][rand_int(KNN)];
            int tj = loc_d[nb_c], kj = loc_k[nb_c];
            int Lj = plen_cells[tj];
            if (tj == ti || Lj + sl >= 37) continue;

            int seg[3];
            float seg_inl = 0.0f;
            for (int k = 0; k < sl; k++) { seg[k] = paths[ti][ki + k]; seg_inl += cell_inl_deg[seg[k]]; }
            if (sl > 1 && rand_u01() < 0.35) {
                for (int k = 0; k < sl / 2; k++) { int t = seg[k]; seg[k] = seg[sl - 1 - k]; seg[sl - 1 - k] = t; }
            }
            int old_pi[MAX_LEN], old_pj[MAX_LEN];
            memcpy(old_pi, paths[ti], Li * sizeof(int));
            memcpy(old_pj, paths[tj], Lj * sizeof(int));
            int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split;
            float oii = inls[ti], oij = inls[tj];
            memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen));

            int nLi = Li - sl;
            for (int k = ki; k < nLi; k++) paths[ti][k] = old_pi[k + sl];
            plen_cells[ti] = nLi;

            int lo = kj - 2; if (lo < 0) lo = 0;
            int hi_p = kj + 3; if (hi_p > Lj) hi_p = Lj;
            int best_pos = kj, best_sc = 1000000;
            for (int pos = lo; pos <= hi_p; pos++) {
                int ds = (pos == 0) ? D_start[tj][seg[0]] : Dmat[old_pj[pos - 1]][seg[0]];
                int dn = (pos < Lj) ? Dmat[seg[sl - 1]][old_pj[pos]] : 0;
                int d_old = (pos < Lj) ? ((pos == 0) ? D_start[tj][old_pj[0]] : Dmat[old_pj[pos - 1]][old_pj[pos]]) : 0;
                int sc = ds + dn - d_old + ((pos == Lj) ? (D_end[tj][seg[sl - 1]] - D_end[tj][old_pj[Lj - 1]]) : 0);
                if (sc < best_sc) { best_sc = sc; best_pos = pos; }
            }
            int nLj = Lj + sl;
            for (int k = Lj - 1; k >= best_pos; k--) paths[tj][k + sl] = old_pj[k];
            for (int k = 0; k < sl; k++) paths[tj][best_pos + k] = seg[k];
            plen_cells[tj] = nLj;

            for (int k = 0; k < sl; k++) loc_d[seg[k]] = tj;
            pmv[ti] = calc_pmv(ti, paths[ti], nLi);
            pmv[tj] = calc_pmv(tj, paths[tj], nLj);
            trs[ti] = D_end[ti][paths[ti][nLi - 1]];
            trs[tj] = D_end[tj][paths[tj][nLj - 1]];
            inls[ti] = oii - seg_inl;
            inls[tj] = oij + seg_inl;
            update_cell_act(ti); update_cell_act(tj);
            recompute_xcasw_and_F(0, ti, tj);

            double no = eval_obj(NULL, NULL, 0);
            if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                cur_o = no; acc++;
                for (int k = 0; k < nLi; k++) loc_k[paths[ti][k]] = k;
                for (int k = 0; k < nLj; k++) loc_k[paths[tj][k]] = k;
                if (cur_o < best_obj) save_best(cur_o);
            } else {
                for (int k = 0; k < sl; k++) loc_d[seg[k]] = ti;
                memcpy(paths[ti], old_pi, Li * sizeof(int));
                memcpy(paths[tj], old_pj, Lj * sizeof(int));
                plen_cells[ti] = Li; plen_cells[tj] = Lj;
                pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                inls[ti] = oii; inls[tj] = oij; n_split = osp;
                update_cell_act(ti); update_cell_act(tj);
                memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
            }
        } else if (mv < 0.91) {
            int c = rand_int(NR);
            int ti = loc_d[c], ki = loc_k[c];
            int nb_c = knn[c][rand_int(KNN)];
            int tj = loc_d[nb_c], kj = loc_k[nb_c];
            if (ti == tj) continue;
            int Li = plen_cells[ti], Lj = plen_cells[tj];
            int nLi = ki + 1 + (Lj - kj - 1);
            int nLj = kj + 1 + (Li - ki - 1);
            if (nLi < 10 || nLi > 36 || nLj < 10 || nLj > 36) continue;

            int old_pi[MAX_LEN], old_pj[MAX_LEN];
            memcpy(old_pi, paths[ti], Li * sizeof(int));
            memcpy(old_pj, paths[tj], Lj * sizeof(int));
            int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split;
            float oii = inls[ti], oij = inls[tj];
            memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen));

            for (int k = 0; k < Lj - kj - 1; k++) paths[ti][ki + 1 + k] = old_pj[kj + 1 + k];
            for (int k = 0; k < Li - ki - 1; k++) paths[tj][kj + 1 + k] = old_pi[ki + 1 + k];
            plen_cells[ti] = nLi; plen_cells[tj] = nLj;
            for (int k = ki + 1; k < nLi; k++) loc_d[paths[ti][k]] = ti;
            for (int k = kj + 1; k < nLj; k++) loc_d[paths[tj][k]] = tj;

            pmv[ti] = calc_pmv(ti, paths[ti], nLi);
            pmv[tj] = calc_pmv(tj, paths[tj], nLj);
            trs[ti] = D_end[ti][paths[ti][nLi - 1]];
            trs[tj] = D_end[tj][paths[tj][nLj - 1]];
            float nii = 0.0f, nij = 0.0f;
            for (int k = 0; k < nLi; k++) nii += cell_inl_deg[paths[ti][k]];
            for (int k = 0; k < nLj; k++) nij += cell_inl_deg[paths[tj][k]];
            inls[ti] = nii; inls[tj] = nij;
            update_cell_act(ti); update_cell_act(tj);
            recompute_xcasw_and_F(0, ti, tj);

            double no = eval_obj(NULL, NULL, 0);
            if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                cur_o = no; acc++;
                for (int k = 0; k < nLi; k++) loc_k[paths[ti][k]] = k;
                for (int k = 0; k < nLj; k++) loc_k[paths[tj][k]] = k;
                if (cur_o < best_obj) save_best(cur_o);
            } else {
                memcpy(paths[ti], old_pi, Li * sizeof(int));
                memcpy(paths[tj], old_pj, Lj * sizeof(int));
                plen_cells[ti] = Li; plen_cells[tj] = Lj;
                for (int k = ki + 1; k < Li; k++) loc_d[paths[ti][k]] = ti;
                for (int k = kj + 1; k < Lj; k++) loc_d[paths[tj][k]] = tj;
                pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                inls[ti] = oii; inls[tj] = oij; n_split = osp;
                update_cell_act(ti); update_cell_act(tj);
                memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
            }
        } else if (mv < 0.96) {
            int c = rand_int(NR);
            int ti = loc_d[c], ki = loc_k[c];
            int nb_c = knn[c][rand_int(KNN)];
            int tj = loc_d[nb_c], kj = loc_k[nb_c];
            if (ti == tj) continue;
            int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split;
            float oii = inls[ti], oij = inls[tj];
            memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen));

            paths[ti][ki] = nb_c; paths[tj][kj] = c;
            loc_d[nb_c] = ti; loc_d[c] = tj;
            pmv[ti] = calc_pmv(ti, paths[ti], plen_cells[ti]);
            pmv[tj] = calc_pmv(tj, paths[tj], plen_cells[tj]);
            trs[ti] = D_end[ti][paths[ti][plen_cells[ti] - 1]];
            trs[tj] = D_end[tj][paths[tj][plen_cells[tj] - 1]];
            inls[ti] = oii - cell_inl_deg[c] + cell_inl_deg[nb_c];
            inls[tj] = oij - cell_inl_deg[nb_c] + cell_inl_deg[c];
            update_cell_act(ti); update_cell_act(tj);
            recompute_xcasw_and_F(0, ti, tj);

            double no = eval_obj(NULL, NULL, 0);
            if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                cur_o = no; acc++;
                loc_k[nb_c] = ki; loc_k[c] = kj;
                if (cur_o < best_obj) save_best(cur_o);
            } else {
                paths[ti][ki] = c; paths[tj][kj] = nb_c;
                loc_d[c] = ti; loc_d[nb_c] = tj;
                pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                inls[ti] = oii; inls[tj] = oij; n_split = osp;
                update_cell_act(ti); update_cell_act(tj);
                memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
            }
        } else {
            if (max_ra_wat == 0) continue;
            memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen));
            if (rand_u01() < 0.5) {
                int ti = rand_int(ND);
                int nw = 1 - ra_wat[ti];
                if (nw == 1 && sum_wat >= max_ra_wat) continue;
                int old_w = ra_wat[ti], old_sw = sum_wat;
                ra_wat[ti] = nw; sum_wat += (nw ? 1 : -1);
                recompute_xcasw_and_F(0, ti, -1);
                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    ra_wat[ti] = old_w; sum_wat = old_sw;
                    memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
                }
            } else {
                int ti = rand_int(ND), tj = rand_int(ND);
                if (ti == tj || ra_wat[ti] == ra_wat[tj]) continue;
                int tmp = ra_wat[ti]; ra_wat[ti] = ra_wat[tj]; ra_wat[tj] = tmp;
                recompute_xcasw_and_F(0, ti, tj);
                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    tmp = ra_wat[ti]; ra_wat[ti] = ra_wat[tj]; ra_wat[tj] = tmp;
                    memcpy(FA, bak_FA, sizeof(FA)); memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen));
                }
            }
        }

        if ((it + 1) % 500000 == 0) {
            for (int ti = 0; ti < ND; ti++) polish_path(ti);
            recompute_xcasw_and_F(1, -1, -1);
            cur_o = eval_obj(NULL, NULL, 1);
            if (cur_o < best_obj) save_best(cur_o);
        }
    }

    sum_wat = 0;
    for (int ti = 0; ti < ND; ti++) {
        plen_cells[ti] = best_len[ti];
        ra_wat[ti] = best_wat[ti];
        sum_wat += ra_wat[ti];
        memcpy(paths[ti], best_paths[ti], best_len[ti] * sizeof(int));
        inls[ti] = 0.0f;
        for (int k = 0; k < plen_cells[ti]; k++) inls[ti] += cell_inl_deg[paths[ti][k]];
        polish_path(ti);
    }
    recompute_xcasw_and_F(1, -1, -1);
    float finA, finB;
    eval_obj(&finA, &finB, 1);
    int tot_leaf = 0, tot_pmv = 0, tot_tr = 0, n_xcw = 0;
    for (int ti = 0; ti < ND; ti++) {
        int lf = D_start[ti][paths[ti][0]];
        tot_leaf += lf;
        tot_pmv += pmv[ti] - lf;
        tot_tr += trs[ti];
        if (xcasw_pen[ti] > 0.01f) n_xcw += (int)roundf(xcasw_pen[ti] / 0.050f);
    }
    printf("init A=%.4f B=%.4f TOT=%.4f -> fin A=%.4f B=%.4f TOT=%.4f | leaf=%d pmv=%d tr=%d split=%d xcw=%d wat=%d acc=%d\n",
           initA, initB, initA + initB, finA, finB, finA + finB, tot_leaf, tot_pmv, tot_tr, n_split, n_xcw, sum_wat, acc);

    FILE *fo = fopen(out_path, "w");
    for (int ti = 0; ti < ND; ti++) {
        fprintf(fo, "%d %d", plen_cells[ti], ra_wat[ti]);
        for (int k = 0; k < plen_cells[ti]; k++) fprintf(fo, " %d", paths[ti][k]);
        fprintf(fo, "\n");
    }
    fclose(fo);
    return 0;
}
