#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define ND 32
#define NR 725
#define MAX_NS 256
#define MAX_LEN 40
#define KNN 14
#define MAX_INL 128

#define LUT_N 1500
#define LUT_DT 0.002f
#define LUT_INV 500.0f

#define GA 60
#define TA0 3.55f
#define DTA 0.015f

#define GB 36
#define TB0 2.36f
#define DTB 0.015f

static const float DT = 200.0f / 6075.0f;

static const float GH_Z[5] = {-2.85697001f, -1.35562618f, 0.0f, 1.35562618f, 2.85697001f};
static const float GH_W[5] = {0.01125741f, 0.22207592f, 0.53333333f, 0.22207592f, 0.01125741f};

static uint8_t Dmat[NR][NR];
static uint8_t D_start[ND][NR];
static uint8_t D_end_fwd[ND][NR];
static uint8_t D_end_rev[ND][NR];
static uint8_t can_rev[ND];
static uint16_t knn[NR][KNN];
static int sp_t[ND];
static float D_rb_fwd[ND][ND];
static float D_rb_rev[ND][ND];
static float base_bias[ND];
static float harv_extra = 0.035f;

static uint8_t ext_tail_early[ND][NR];
static uint16_t own_fwd_step[ND][NR];
static uint16_t own_rev_step[ND][NR];
static uint8_t cell_prewat[NR];

static int n_inl;
static uint16_t inl_u[MAX_INL], inl_v[MAX_INL];
static uint8_t inl_deg[NR];
static uint16_t inl_nb[NR][6];

static int NS;
static float raw_tail_cdf[ND][LUT_N];
static float rb_dur_cdf[ND][LUT_N];
static float raw_tail_mean[ND];

// State
static int paths[ND][MAX_LEN];
static int plen_cells[ND];
static int pmv[ND];
static int trs[ND];
static int ra_wat[ND];
static int tanks_used[ND];
static int sum_tanks;
static int sum_wat_cells;
static int rev_flag[ND];
static int perm[ND];
static int loc_d[NR], loc_k[NR];
static float cell_act[NR];
static int n_split;

static int n_inl_exec[ND];
static float FA[ND][GA];
static float FT[ND][GA];
static float meanA[ND];
static float hol_prob[ND];
static float rb_hol_prob[ND];
static float xcasw_pen[ND];
static float tail_bnd_prob[ND];
static float floor_t_arr[ND];

// Best state
static int best_paths[ND][MAX_LEN];
static int best_len[ND];
static int best_wat[ND];
static int best_rev[ND];
static int best_perm[ND];
static double best_obj = 1e18;

// Params
static int max_tanks = 56;
static int max_k_wat = 2;
static int allow_rev = 1;
static int allow_perm = 1;
static float wB = 1.15f;
static float avg_w = 0.08f;
static float mv_w = 0.00035f;
static float split_w = 0.0014f;
static float tank_cost = 0.00001f;
static float pt_w = 0.00015f;
static float max_wat_tail = 0.900f;

static uint64_t rng_state = 1;
static inline uint64_t xorshift64(void) {
    uint64_t x = rng_state;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    rng_state = x;
    return x * 2685821657736338717ULL;
}
static inline double rand_u01(void) { return (xorshift64() >> 11) * (1.0 / 9007199254740992.0); }
static inline int rand_int(int n) { return (int)(xorshift64() % (uint64_t)n); }

static inline int get_d_end(int ti, int cell) { return rev_flag[ti] ? D_end_rev[ti][cell] : D_end_fwd[ti][cell]; }
static inline float get_d_rb(int ti, int ci) { return rev_flag[ti] ? D_rb_rev[ti][ci] : D_rb_fwd[ti][ci]; }
static inline int get_own_step(int ti, int cell) { return rev_flag[ti] ? own_rev_step[ti][cell] : own_fwd_step[ti][cell]; }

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
        t += 2.0f + (float)cell_prewat[p[k]];
        cell_act[p[k]] = t;
        t += 0.22f * (float)inl_deg[p[k]];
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

static inline float safe_save_sec(int m_wet, int tanks) {
    if (tanks <= 0 || m_wet <= 0) return 0.0f;
    float g_full = 1.0f / (1.0f + 0.94f * (float)tanks);
    float s1 = 1.0f - g_full;
    float s2 = 0.94f * (float)tanks * (float)m_wet * DT;
    return (s1 < s2) ? s1 : s2;
}

static void eval_water_for_drone(int ti, int k_req, float lp, int *out_k, int *out_tanks, float *out_floor) {
    int L = plen_cells[ti];
    const int *p = paths[ti];
    int k = k_req;
    if (k > L - 2) k = L - 2;
    if (k > max_k_wat) k = max_k_wat;
    if (k > 0 && raw_tail_mean[ti] > max_wat_tail) k = 0;

    while (k > 0) {
        int ok = 1;
        for (int j = L - k; j < L; j++) {
            int c = p[j];
            if (ext_tail_early[ti][c] || cell_prewat[c]) { ok = 0; break; }
            if (inl_deg[c] > 0) {
                if (k == 1 && j == L - 1) {
                    for (int q = 0; q < inl_deg[c]; q++) {
                        if (loc_d[inl_nb[c][q]] != ti) { ok = 0; break; }
                    }
                    if (!ok) break;
                } else {
                    ok = 0; break;
                }
            }
        }
        if (ok) break;
        k--;
    }

    if (k == 0) {
        *out_k = 0; *out_tanks = 0; *out_floor = lp + 1.001f;
        return;
    }

    int rem[4], gap[4];
    int acc = 0;
    for (int r = k - 1; r >= 0; r--) {
        int j = L - k + r;
        rem[r] = acc;
        if (r > 0) acc += Dmat[p[j - 1]][p[j]] + 3;
    }
    acc = 0;
    for (int r = 0; r < k; r++) {
        int j = L - k + r;
        acc += Dmat[p[j - 1]][p[j]] + 3;
        gap[r] = acc;
    }
    int tot_gap = gap[k - 1];
    float t_dry = lp - (float)tot_gap * DT;
    float fl = t_dry + 1.001f;
    int tr_d = trs[ti];
    int tot_t = 0;

    for (int r = 0; r < k; r++) {
        int j = L - k + r;
        int c = p[j];
        int ost = get_own_step(ti, c);
        int m_wet = (inl_deg[c] > 0) ? 1 : (1 + rem[r] + tr_d + (ost < 900 ? ost : 100));
        float need_save = (float)gap[r] * DT + 0.004f;
        int chosen_T = 4;
        for (int T = 1; T <= 4; T++) {
            if (safe_save_sec(m_wet, T) >= need_save) { chosen_T = T; break; }
        }
        float sv = safe_save_sec(m_wet, chosen_T);
        tot_t += chosen_T;
        float t_j = t_dry + (float)gap[r] * DT;
        float fl_j = t_j + 1.001f - sv;
        if (fl_j > fl) fl = fl_j;
    }
    *out_k = k; *out_tanks = tot_t; *out_floor = fl;
}

static void recompute_xcasw_and_F(int dirty_mask_all, int d1, int d2, int d3) {
    float new_pen[ND];
    int new_inl_ex[ND];
    memset(new_pen, 0, sizeof(new_pen));
    memset(new_inl_ex, 0, sizeof(new_inl_ex));
    int nsp = 0;
    for (int e = 0; e < n_inl; e++) {
        int u = inl_u[e], v = inl_v[e];
        int du = loc_d[u], dv = loc_d[v];
        if (du == dv) {
            new_inl_ex[du]++;
        } else {
            nsp++;
            float au = cell_act[u], av = cell_act[v];
            if (au >= av) {
                new_inl_ex[du]++;
                if (au - av < 5.0f) new_pen[du] += 0.065f;
            } else {
                new_inl_ex[dv]++;
                if (av - au < 5.0f) new_pen[dv] += 0.065f;
            }
        }
    }
    n_split = nsp;

    for (int ti = 0; ti < ND; ti++) {
        int changed = dirty_mask_all || ti == d1 || ti == d2 || ti == d3
                      || (fabsf(new_pen[ti] - xcasw_pen[ti]) > 1e-6f)
                      || (new_inl_ex[ti] != n_inl_exec[ti]);
        xcasw_pen[ti] = new_pen[ti];
        n_inl_exec[ti] = new_inl_ex[ti];
        if (!changed) continue;

        int L = plen_cells[ti];
        int n_pw = 0;
        for (int k = 0; k < L; k++) n_pw += cell_prewat[paths[ti][k]];
        int k_req = ra_wat[ti];
        float inl_mean = 0.45f * DT * (float)n_inl_exec[ti];
        int k_eff = 0, tk = 0;
        float fl = 0.0f;
        float lp = (sp_t[ti] + pmv[ti] + 2 * L + k_req + n_pw) * DT + inl_mean + base_bias[ti] + xcasw_pen[ti];
        eval_water_for_drone(ti, k_req, lp, &k_eff, &tk, &fl);
        if (k_eff != k_req) {
            sum_wat_cells += (k_eff - ra_wat[ti]);
            ra_wat[ti] = k_eff;
            lp = (sp_t[ti] + pmv[ti] + 2 * L + k_eff + n_pw) * DT + inl_mean + base_bias[ti] + xcasw_pen[ti];
            eval_water_for_drone(ti, k_eff, lp, &k_eff, &tk, &fl);
        }
        while (k_eff > 0 && (sum_tanks - tanks_used[ti] + tk) > max_tanks) {
            k_eff--; sum_wat_cells--; ra_wat[ti] = k_eff;
            lp = (sp_t[ti] + pmv[ti] + 2 * L + k_eff + n_pw) * DT + inl_mean + base_bias[ti] + xcasw_pen[ti];
            eval_water_for_drone(ti, k_eff, lp, &k_eff, &tk, &fl);
        }
        sum_tanks += (tk - tanks_used[ti]);
        tanks_used[ti] = tk;
        floor_t_arr[ti] = fl;

        float tr_s = trs[ti] * DT;
        const float *lut = raw_tail_cdf[ti];
        tail_bnd_prob[ti] = 1.0f - lut_lookup(lut, fl - lp - tr_s - 0.033f);

        float *fa = FA[ti];
        float *ft = FT[ti];
        float m = TA0;
        if (n_inl_exec[ti] == 0) {
            for (int g = 0; g < GA; g++) {
                float t = TA0 + (g + 0.5f) * DTA;
                float fv_t = lut_lookup(lut, t - lp - tr_s);
                ft[g] = fv_t;
                float fv_a = (t < fl) ? 0.0f : fv_t;
                fa[g] = fv_a;
                m += (1.0f - fv_a) * DTA;
            }
        } else {
            float sig = sqrtf(0.28f * DT * DT * (float)n_inl_exec[ti]);
            float lpq[5], flq[5];
            for (int q = 0; q < 5; q++) {
                float dz = sig * GH_Z[q];
                lpq[q] = lp + dz + tr_s;
                flq[q] = fl + dz;
            }
            for (int g = 0; g < GA; g++) {
                float t = TA0 + (g + 0.5f) * DTA;
                float acc_t = 0.0f, acc_a = 0.0f;
                for (int q = 0; q < 5; q++) {
                    float fv_t = lut_lookup(lut, t - lpq[q]);
                    acc_t += GH_W[q] * fv_t;
                    if (t >= flq[q]) acc_a += GH_W[q] * fv_t;
                }
                ft[g] = acc_t;
                fa[g] = acc_a;
                m += (1.0f - acc_a) * DTA;
            }
        }
        meanA[ti] = m;
    }
}

static float cached_HA[GA];
static float cached_EA;
static int cached_glo, cached_ghi;
static float cached_ph[ND];

static void compute_roundA_summary(int update_hol) {
    for (int g = 0; g < GA; g++) cached_HA[g] = 1.0f;
    for (int ti = 0; ti < ND; ti++) {
        const float *fa = FA[ti];
        for (int g = 0; g < GA; g++) cached_HA[g] *= fa[g];
    }
    float EA = TA0;
    int g_lo = 0, g_hi = GA;
    for (int g = 0; g < GA; g++) {
        EA += (1.0f - cached_HA[g]) * DTA;
        if (cached_HA[g] < 1e-4f) g_lo = g + 1;
    }
    if (g_lo > 0) g_lo--;
    while (g_hi > g_lo + 1 && cached_HA[g_hi - 2] > 0.9999f) g_hi--;
    cached_EA = EA; cached_glo = g_lo; cached_ghi = g_hi;

    for (int ti = 0; ti < ND; ti++) {
        const float *fa = FA[ti];
        float ph = 0.0f;
        float prev_f = (g_lo > 0) ? fa[g_lo - 1] : 0.0f;
        for (int g = g_lo; g < g_hi; g++) {
            float f = fa[g];
            float df = f - prev_f;
            prev_f = f;
            if (f > 1e-5f && df > 1e-6f) ph += df * (cached_HA[g] / f);
        }
        cached_ph[ti] = ph;
        if (update_hol) hol_prob[ti] = ph;
    }
}

static float eval_roundB_only(int update_rb_hol, float *out_tot_pt) {
    float HB[GB];
    for (int g = 0; g < GB; g++) HB[g] = 1.0f;
    float FB[ND][GB];
    float tot_pt = 0.0f;
    int g_lo = cached_glo, g_hi = cached_ghi;

    for (int ti = 0; ti < ND; ti++) {
        int ci = perm[ti];
        float pt_m = get_d_rb(ti, ci);
        tot_pt += pt_m;
        float pt_sec = pt_m * DT;
        float ph = cached_ph[ti];

        float total_over = 0.0f;
        if (pt_sec > 1e-4f) {
            int sh = (int)roundf(pt_sec / DTA);
            if (sh < 1) sh = 1;
            const float *fa = FA[ti];
            const float *ft = FT[ti];
            for (int g = g_lo; g < g_hi; g++) {
                float f = fa[g];
                if (f > 1e-5f) {
                    int gs = g - sh;
                    float f_sh = (gs < 0) ? 0.0f : ft[gs];
                    float diff = f - f_sh;
                    if (diff > 0.0f) total_over += diff * (cached_HA[g] / f) * DTA;
                }
            }
            total_over *= (pt_sec / (sh * DTA));
        }
        float lag_non = total_over / fmaxf(0.10f, 1.0f - ph);
        float lag_harv = DT + pt_sec * (0.20f + 0.80f * tail_bnd_prob[ti]);

        const float *lut = rb_dur_cdf[ci];
        if (update_rb_hol) {
            for (int g = 0; g < GB; g++) {
                float t = TB0 + (g + 0.5f) * DTB;
                float fv = (1.0f - ph) * lut_lookup(lut, t - lag_non) + ph * lut_lookup(lut, t - lag_harv);
                FB[ti][g] = fv; HB[g] *= fv;
            }
        } else {
            for (int g = 0; g < GB; g++) {
                float t = TB0 + (g + 0.5f) * DTB;
                float fv = (1.0f - ph) * lut_lookup(lut, t - lag_non) + ph * lut_lookup(lut, t - lag_harv);
                HB[g] *= fv;
            }
        }
    }
    float EB = TB0;
    for (int g = 0; g < GB; g++) EB += (1.0f - HB[g]) * DTB;

    if (update_rb_hol) {
        for (int ti = 0; ti < ND; ti++) {
            float phb = 0.0f, prev_f = 0.0f;
            for (int g = 0; g < GB; g++) {
                float f = FB[ti][g];
                float df = f - prev_f;
                prev_f = f;
                if (f > 1e-5f && df > 1e-6f) phb += df * (HB[g] / f);
            }
            rb_hol_prob[ti] = phb;
        }
    }
    if (out_tot_pt) *out_tot_pt = tot_pt;
    return EB;
}

static double eval_obj_from_cachedA(float *out_EB, int update_rb_hol) {
    float tot_pt = 0.0f;
    float EB = eval_roundB_only(update_rb_hol, &tot_pt);
    if (out_EB) *out_EB = EB;
    float sum_mA = 0.0f;
    int tot_mv = 0;
    for (int ti = 0; ti < ND; ti++) {
        sum_mA += meanA[ti];
        tot_mv += pmv[ti] + trs[ti];
    }
    return (double)cached_EA + (double)wB * (double)EB + (double)avg_w * (double)(sum_mA / ND)
           + (double)mv_w * tot_mv + (double)split_w * n_split + (double)tank_cost * sum_tanks
           + (double)pt_w * tot_pt;
}

static double eval_obj(float *out_EA, float *out_EB, int update_hol) {
    compute_roundA_summary(update_hol);
    if (out_EA) *out_EA = cached_EA;
    return eval_obj_from_cachedA(out_EB, update_hol);
}

static void polish_perm(void) {
    if (!allow_perm) return;
    compute_roundA_summary(0);
    double cur = eval_obj_from_cachedA(NULL, 0);
    for (int pass = 0; pass < 10; pass++) {
        int imp = 0;
        for (int i = 1; i < ND; i++) {
            for (int j = i + 1; j < ND; j++) {
                int tmp = perm[i]; perm[i] = perm[j]; perm[j] = tmp;
                double nv = eval_obj_from_cachedA(NULL, 0);
                if (nv < cur - 1e-7) { cur = nv; imp = 1; }
                else { tmp = perm[i]; perm[i] = perm[j]; perm[j] = tmp; }
            }
        }
        if (!imp) break;
    }
}

static void polish_path(int ti) {
    int *p = paths[ti];
    int L = plen_cells[ti];
    int lim = L - ra_wat[ti];
    if (lim < 2) lim = L;
    int imp = 1;
    while (imp) {
        imp = 0;
        for (int a = 0; a < lim - 1; a++) {
            for (int b = a + 1; b < lim; b++) {
                int da = (a == 0) ? D_start[ti][p[a]] : Dmat[p[a - 1]][p[a]];
                int db = (b + 1 == L) ? get_d_end(ti, p[b]) : Dmat[p[b]][p[b + 1]];
                int na = (a == 0) ? D_start[ti][p[b]] : Dmat[p[a - 1]][p[b]];
                int nb = (b + 1 == L) ? get_d_end(ti, p[a]) : Dmat[p[a]][p[b + 1]];
                if (na + nb < da + db) {
                    int l = a, r = b;
                    while (l < r) { int t = p[l]; p[l] = p[r]; p[r] = t; l++; r--; }
                    imp = 1;
                }
            }
        }
        for (int a = 0; a < lim; a++) {
            int c = p[a];
            int d_prev_c = (a == 0) ? D_start[ti][c] : Dmat[p[a - 1]][c];
            int d_c_next = (a + 1 == L) ? get_d_end(ti, c) : Dmat[c][p[a + 1]];
            int d_prev_next;
            if (a == 0) d_prev_next = (L == 1) ? get_d_end(ti, c) : D_start[ti][p[1]];
            else if (a + 1 == L) d_prev_next = get_d_end(ti, p[a - 1]);
            else d_prev_next = Dmat[p[a - 1]][p[a + 1]];
            int old_rem = d_prev_c + d_c_next - d_prev_next;
            int best_pos = -1, best_delta = 0;
            for (int b = 0; b < lim; b++) {
                if (b == a) continue;
                int ins;
                if (b < a) {
                    if (b == 0) ins = D_start[ti][c] + Dmat[c][p[0]] - D_start[ti][p[0]];
                    else ins = Dmat[p[b - 1]][c] + Dmat[c][p[b]] - Dmat[p[b - 1]][p[b]];
                } else {
                    int pb = p[b];
                    ins = Dmat[pb][c] + ((b + 1 == L) ? get_d_end(ti, c) : Dmat[c][p[b + 1]])
                                      - ((b + 1 == L) ? get_d_end(ti, pb) : Dmat[pb][p[b + 1]]);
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
    trs[ti] = get_d_end(ti, p[L - 1]);
    for (int k = 0; k < L; k++) { loc_d[p[k]] = ti; loc_k[p[k]] = k; }
    update_cell_act(ti);
}

static void save_best(double obj) {
    best_obj = obj;
    for (int ti = 0; ti < ND; ti++) {
        best_len[ti] = plen_cells[ti];
        best_wat[ti] = ra_wat[ti];
        best_rev[ti] = rev_flag[ti];
        best_perm[ti] = perm[ti];
        memcpy(best_paths[ti], paths[ti], plen_cells[ti] * sizeof(int));
    }
}

static void restore_best(void) {
    sum_tanks = 0; sum_wat_cells = 0;
    memset(tanks_used, 0, sizeof(tanks_used));
    memset(n_inl_exec, 0, sizeof(n_inl_exec));
    for (int ti = 0; ti < ND; ti++) {
        plen_cells[ti] = best_len[ti];
        ra_wat[ti] = best_wat[ti];
        rev_flag[ti] = best_rev[ti];
        perm[ti] = best_perm[ti];
        sum_wat_cells += ra_wat[ti];
        memcpy(paths[ti], best_paths[ti], best_len[ti] * sizeof(int));
        polish_path(ti);
    }
    recompute_xcasw_and_F(1, -1, -1, -1);
}

// Find best insertion position for single cell `c` anywhere in drone `tj`'s path [0..Lj]
static int best_ins_pos_all(int tj, int c) {
    const int *p = paths[tj];
    int L = plen_cells[tj];
    int bp = 0, bsc = 1000000;
    for (int pos = 0; pos <= L; pos++) {
        int ds = (pos == 0) ? D_start[tj][c] : Dmat[p[pos - 1]][c];
        int dn = (pos < L) ? Dmat[c][p[pos]] : get_d_end(tj, c);
        int d_old = (pos == 0) ? D_start[tj][p[0]] : ((pos < L) ? Dmat[p[pos - 1]][p[pos]] : get_d_end(tj, p[L - 1]));
        int sc = ds + dn - d_old;
        if (sc < bsc) { bsc = sc; bp = pos; }
    }
    return bp;
}

static void build_kde_cdf(const float *samples, int n, float sigma, float *lut) {
    float inv_s = 1.0f / (sigma * 1.41421356f);
    for (int i = 0; i < LUT_N; i++) {
        float x = i * LUT_DT;
        double acc = 0.0;
        for (int s = 0; s < n; s++) acc += 0.5 * (1.0 + erf((x - samples[s]) * inv_s));
        lut[i] = (float)(acc / n);
    }
}

int main(int argc, char **argv) {
    if (argc < 12) {
        fprintf(stderr, "Usage: %s in.txt out.txt iters seed T0 T1 max_tanks wB avg_w mv_w split_w [tank_cost] [max_k_wat] [allow_rev] [allow_perm] [pt_w] [max_wat_tail]\n", argv[0]);
        return 1;
    }
    const char *in_path = argv[1];
    const char *out_path = argv[2];
    int iters = atoi(argv[3]);
    rng_state = (uint64_t)atoll(argv[4]) + 987654321ULL;
    double T0 = atof(argv[5]);
    double T1 = atof(argv[6]);
    max_tanks = atoi(argv[7]);
    wB = (float)atof(argv[8]);
    avg_w = (float)atof(argv[9]);
    mv_w = (float)atof(argv[10]);
    split_w = (float)atof(argv[11]);
    if (argc > 12) tank_cost = (float)atof(argv[12]);
    if (argc > 13) max_k_wat = atoi(argv[13]);
    if (argc > 14) allow_rev = atoi(argv[14]);
    if (argc > 15) allow_perm = atoi(argv[15]);
    if (argc > 16) pt_w = (float)atof(argv[16]);
    if (argc > 17) max_wat_tail = (float)atof(argv[17]);

    FILE *f = fopen(in_path, "r");
    if (!f) { perror("open input"); return 1; }
    int nr_in, nd_in;
    if (fscanf(f, "%d %d %d %f", &nr_in, &nd_in, &NS, &harv_extra) != 4) return 2;
    for (int i = 0; i < NR; i++)
        for (int j = 0; j < NR; j++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; Dmat[i][j] = (uint8_t)v; }
    for (int i = 0; i < NR; i++)
        for (int k = 0; k < KNN; k++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; knn[i][k] = (uint16_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; D_start[ti][i] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; D_end_fwd[ti][i] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; D_end_rev[ti][i] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; can_rev[ti] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++) if (fscanf(f, "%d", &sp_t[ti]) != 1) return 2;
    for (int ti = 0; ti < ND; ti++)
        for (int ci = 0; ci < ND; ci++) if (fscanf(f, "%f", &D_rb_fwd[ti][ci]) != 1) return 2;
    for (int ti = 0; ti < ND; ti++)
        for (int ci = 0; ci < ND; ci++) if (fscanf(f, "%f", &D_rb_rev[ti][ci]) != 1) return 2;
    for (int ti = 0; ti < ND; ti++) if (fscanf(f, "%f", &base_bias[ti]) != 1) return 2;
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; ext_tail_early[ti][i] = (uint8_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; own_fwd_step[ti][i] = (uint16_t)v; }
    for (int ti = 0; ti < ND; ti++)
        for (int i = 0; i < NR; i++) { int v; if (fscanf(f, "%d", &v) != 1) return 2; own_rev_step[ti][i] = (uint16_t)v; }

    if (fscanf(f, "%d", &n_inl) != 1) return 2;
    memset(inl_deg, 0, sizeof(inl_deg));
    for (int e = 0; e < n_inl; e++) {
        int u, v; if (fscanf(f, "%d %d", &u, &v) != 2) return 2;
        inl_u[e] = u; inl_v[e] = v;
        inl_nb[u][inl_deg[u]++] = v;
        inl_nb[v][inl_deg[v]++] = u;
    }
    float tmp_samp[MAX_NS];
    for (int ti = 0; ti < ND; ti++) {
        float sm = 0.0f;
        for (int s = 0; s < NS; s++) { if (fscanf(f, "%f", &tmp_samp[s]) != 1) return 2; sm += tmp_samp[s]; }
        raw_tail_mean[ti] = sm / NS;
        build_kde_cdf(tmp_samp, NS, 0.012f, raw_tail_cdf[ti]);
    }
    for (int ci = 0; ci < ND; ci++) {
        for (int s = 0; s < NS; s++) if (fscanf(f, "%f", &tmp_samp[s]) != 1) return 2;
        build_kde_cdf(tmp_samp, NS, 0.010f, rb_dur_cdf[ci]);
    }

    sum_tanks = 0; sum_wat_cells = 0;
    memset(tanks_used, 0, sizeof(tanks_used));
    memset(n_inl_exec, 0, sizeof(n_inl_exec));
    for (int ti = 0; ti < ND; ti++) {
        int L, w; if (fscanf(f, "%d %d", &L, &w) != 2) return 2;
        plen_cells[ti] = L;
        if (w > max_k_wat) w = max_k_wat;
        ra_wat[ti] = w;
        sum_wat_cells += w;
        rev_flag[ti] = 0;
        perm[ti] = ti;
        for (int k = 0; k < L; k++) if (fscanf(f, "%d", &paths[ti][k]) != 1) return 2;
    }
    memset(cell_prewat, 0, sizeof(cell_prewat));
    for (int i = 0; i < NR; i++) {
        int v = 0;
        if (fscanf(f, "%d", &v) == 1) cell_prewat[i] = (uint8_t)v;
        else break;
    }
    fclose(f);

    for (int ti = 0; ti < ND; ti++) polish_path(ti);
    memset(xcasw_pen, 0, sizeof(xcasw_pen));
    recompute_xcasw_and_F(1, -1, -1, -1);

    float initA, initB;
    double cur_o = eval_obj(&initA, &initB, 1);
    save_best(cur_o);

    int rev_list[ND], n_rev_cands = 0;
    for (int ti = 0; ti < ND; ti++) if (can_rev[ti]) rev_list[n_rev_cands++] = ti;

    int hol_top[10], rb_top[10];
    int acc = 0, acc_perm = 0, acc_rev = 0, acc_jump = 0;

    float bak_FA[ND][GA], bak_FT[ND][GA];
    float bak_mA[ND], bak_xp[ND], bak_tb[ND], bak_fl[ND];
    int bak_wat[ND], bak_tk[ND], bak_inlex[ND];

    #define SAVE_BAK() do { \
        memcpy(bak_FA, FA, sizeof(FA)); memcpy(bak_FT, FT, sizeof(FT)); \
        memcpy(bak_mA, meanA, sizeof(meanA)); memcpy(bak_xp, xcasw_pen, sizeof(xcasw_pen)); \
        memcpy(bak_tb, tail_bnd_prob, sizeof(tail_bnd_prob)); memcpy(bak_fl, floor_t_arr, sizeof(floor_t_arr)); \
        memcpy(bak_wat, ra_wat, sizeof(ra_wat)); memcpy(bak_tk, tanks_used, sizeof(tanks_used)); \
        memcpy(bak_inlex, n_inl_exec, sizeof(n_inl_exec)); \
    } while(0)

    #define RESTORE_BAK() do { \
        memcpy(FA, bak_FA, sizeof(FA)); memcpy(FT, bak_FT, sizeof(FT)); \
        memcpy(meanA, bak_mA, sizeof(meanA)); memcpy(xcasw_pen, bak_xp, sizeof(xcasw_pen)); \
        memcpy(tail_bnd_prob, bak_tb, sizeof(tail_bnd_prob)); memcpy(floor_t_arr, bak_fl, sizeof(floor_t_arr)); \
        memcpy(ra_wat, bak_wat, sizeof(ra_wat)); memcpy(tanks_used, bak_tk, sizeof(tanks_used)); \
        memcpy(n_inl_exec, bak_inlex, sizeof(n_inl_exec)); \
    } while(0)

    // Multi-cycle basin-hopping SA: 6 cycles, restoring best at start of each cycle!
    int n_cycles = 6;
    int cy_len = iters / n_cycles;
    if (cy_len < 1) { n_cycles = 1; cy_len = iters; }

    for (int cy = 0; cy < n_cycles; cy++) {
        if (cy > 0) {
            restore_best();
            polish_perm();
            cur_o = eval_obj(NULL, NULL, 1);
            if (cur_o < best_obj) save_best(cur_o);
        }
        double cy_T0 = T0 * pow(0.75, (double)cy);
        double log_ratio = log(T1 / cy_T0);

        for (int it = 0; it < cy_len; it++) {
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
                for (int i = 0; i < ND; i++) ord[i] = i;
                for (int i = 0; i < 10; i++) {
                    int bi = i;
                    for (int j = i + 1; j < ND; j++)
                        if (rb_hol_prob[ord[j]] > rb_hol_prob[ord[bi]]) bi = j;
                    int t = ord[i]; ord[i] = ord[bi]; ord[bi] = t;
                    rb_top[i] = ord[i];
                }
            }
            double temp = cy_T0 * exp(log_ratio * ((double)it / (double)cy_len));
            double mv = rand_u01();

            if (mv < 0.12) {
                // 1. Intra-path 2-opt reverse
                int ti = rand_int(ND);
                int L = plen_cells[ti];
                if (L < 2) continue;
                int a = rand_int(L - 1);
                int b = a + 1 + rand_int(L - 1 - a);
                int *p = paths[ti];
                int od = ((a == 0) ? D_start[ti][p[a]] : Dmat[p[a - 1]][p[a]]) + ((b + 1 < L) ? Dmat[p[b]][p[b + 1]] : 0);
                int nd = ((a == 0) ? D_start[ti][p[b]] : Dmat[p[a - 1]][p[b]]) + ((b + 1 < L) ? Dmat[p[a]][p[b + 1]] : 0);
                int opmv = pmv[ti], otr = trs[ti], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                int l = a, r = b;
                while (l < r) { int t = p[l]; p[l] = p[r]; p[r] = t; l++; r--; }
                pmv[ti] = opmv - od + nd;
                trs[ti] = get_d_end(ti, p[L - 1]);
                update_cell_act(ti);
                recompute_xcasw_and_F(0, ti, -1, -1);
                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++;
                    for (int k = a; k <= b; k++) loc_k[p[k]] = k;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    l = a; r = b;
                    while (l < r) { int t = p[l]; p[l] = p[r]; p[r] = t; l++; r--; }
                    pmv[ti] = opmv; trs[ti] = otr; n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti);
                    RESTORE_BAK();
                }
            } else if (mv < 0.21) {
                // 2. Intra-path relocate (1..3 cells)
                int ti = rand_int(ND);
                int L = plen_cells[ti];
                double r1 = rand_u01();
                int sl = (r1 < 0.65) ? 1 : ((r1 < 0.90) ? 2 : 3);
                if (L <= sl + 1) continue;
                int a = rand_int(L - sl + 1);
                int b = (rand_u01() < 0.25) ? (L - sl) : rand_int(L - sl + 1);
                if (a == b) continue;
                int old_p[MAX_LEN]; memcpy(old_p, paths[ti], L * sizeof(int));
                int opmv = pmv[ti], otr = trs[ti], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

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
                trs[ti] = get_d_end(ti, p[L - 1]);
                update_cell_act(ti);
                recompute_xcasw_and_F(0, ti, -1, -1);
                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++;
                    for (int k = 0; k < L; k++) loc_k[p[k]] = k;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    memcpy(paths[ti], old_p, L * sizeof(int));
                    pmv[ti] = opmv; trs[ti] = otr; n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti);
                    RESTORE_BAK();
                }
            } else if (mv < 0.31) {
                // 3a. BRIDGE-PULL: find a dist>=2 jump (p[k], p[k+1]) in ti, pull a bridge cell m from tj != ti!
                int ti = rand_int(ND);
                int Li = plen_cells[ti];
                if (Li < 2 || Li >= 36) continue;
                int *pi = paths[ti];
                // Find a random or worst jump edge
                int j_idx[MAX_LEN], nj = 0;
                for (int k = 0; k < Li - 1; k++) {
                    if (Dmat[pi[k]][pi[k + 1]] >= 2) j_idx[nj++] = k;
                }
                if (nj == 0) continue;
                int k = j_idx[rand_int(nj)];
                int u = pi[k], v = pi[k + 1];
                int duv = Dmat[u][v];
                int best_m = -1;
                for (int q = 0; q < 8; q++) {
                    int m = knn[u][q];
                    if (loc_d[m] != ti && Dmat[u][m] == 1 && Dmat[m][v] < duv) {
                        best_m = m;
                        if (Dmat[u][m] + Dmat[m][v] == duv) break;
                    }
                }
                if (best_m < 0) continue;
                int tj = loc_d[best_m], kj = loc_k[best_m];
                int Lj = plen_cells[tj];
                if (Lj <= 11) continue;

                int old_pi[MAX_LEN], old_pj[MAX_LEN];
                memcpy(old_pi, paths[ti], Li * sizeof(int));
                memcpy(old_pj, paths[tj], Lj * sizeof(int));
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                int nLj = Lj - 1;
                for (int r = kj; r < nLj; r++) paths[tj][r] = old_pj[r + 1];
                plen_cells[tj] = nLj;

                int nLi = Li + 1;
                for (int r = Li - 1; r >= k + 1; r--) paths[ti][r + 1] = old_pi[r];
                paths[ti][k + 1] = best_m;
                plen_cells[ti] = nLi;
                loc_d[best_m] = ti;

                pmv[ti] = calc_pmv(ti, paths[ti], nLi);
                pmv[tj] = calc_pmv(tj, paths[tj], nLj);
                trs[ti] = get_d_end(ti, paths[ti][nLi - 1]);
                trs[tj] = get_d_end(tj, paths[tj][nLj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++; acc_jump++;
                    for (int r = 0; r < nLi; r++) loc_k[paths[ti][r]] = r;
                    for (int r = 0; r < nLj; r++) loc_k[paths[tj][r]] = r;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    loc_d[best_m] = tj;
                    memcpy(paths[ti], old_pi, Li * sizeof(int));
                    memcpy(paths[tj], old_pj, Lj * sizeof(int));
                    plen_cells[ti] = Li; plen_cells[tj] = Lj;
                    pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.42) {
                // 3b. JUMP-CRUSHER / ISLAND EJECTION: find worst jump cell in ti, eject to closest dist-1 neighbor's drone!
                int ti = (rand_u01() < 0.50) ? hol_top[rand_int(10)] : rand_int(ND);
                int Li = plen_cells[ti];
                if (Li <= 11) continue;
                int *pi = paths[ti];
                int best_ki = -1, best_rg = -100;
                for (int k = 0; k < Li; k++) {
                    int c = pi[k];
                    int dp = (k == 0) ? D_start[ti][c] : Dmat[pi[k - 1]][c];
                    int dn = (k + 1 == Li) ? get_d_end(ti, c) : Dmat[c][pi[k + 1]];
                    int dpn = (k == 0) ? D_start[ti][pi[1]] : ((k + 1 == Li) ? get_d_end(ti, pi[k - 1]) : Dmat[pi[k - 1]][pi[k + 1]]);
                    int rg = dp + dn - dpn;
                    if (rg > best_rg || (rg == best_rg && rand_u01() < 0.3)) { best_rg = rg; best_ki = k; }
                }
                if (best_ki < 0) continue;
                int c = pi[best_ki];
                // Pick among 6 nearest neighbors belonging to a different drone
                int tj = -1;
                for (int tries = 0; tries < 6; tries++) {
                    int nb = knn[c][rand_int(6)];
                    if (loc_d[nb] != ti) { tj = loc_d[nb]; break; }
                }
                if (tj < 0 || plen_cells[tj] >= 36) continue;
                int Lj = plen_cells[tj];

                int old_pi[MAX_LEN], old_pj[MAX_LEN];
                memcpy(old_pi, paths[ti], Li * sizeof(int));
                memcpy(old_pj, paths[tj], Lj * sizeof(int));
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                int nLi = Li - 1;
                for (int k = best_ki; k < nLi; k++) paths[ti][k] = old_pi[k + 1];
                plen_cells[ti] = nLi;

                int bpos = best_ins_pos_all(tj, c);
                int nLj = Lj + 1;
                for (int k = Lj - 1; k >= bpos; k--) paths[tj][k + 1] = old_pj[k];
                paths[tj][bpos] = c;
                plen_cells[tj] = nLj;
                loc_d[c] = tj;

                pmv[ti] = calc_pmv(ti, paths[ti], nLi);
                pmv[tj] = calc_pmv(tj, paths[tj], nLj);
                trs[ti] = get_d_end(ti, paths[ti][nLi - 1]);
                trs[tj] = get_d_end(tj, paths[tj][nLj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++; acc_jump++;
                    for (int k = 0; k < nLi; k++) loc_k[paths[ti][k]] = k;
                    for (int k = 0; k < nLj; k++) loc_k[paths[tj][k]] = k;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    loc_d[c] = ti;
                    memcpy(paths[ti], old_pi, Li * sizeof(int));
                    memcpy(paths[tj], old_pj, Lj * sizeof(int));
                    plen_cells[ti] = Li; plen_cells[tj] = Lj;
                    pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.65) {
                // 4. Inter-path segment transfer (1..3 cells, biased to HOL drones)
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
                for (int k = 0; k < sl; k++) seg[k] = paths[ti][ki + k];
                if (sl > 1 && rand_u01() < 0.35) {
                    for (int k = 0; k < sl / 2; k++) { int t = seg[k]; seg[k] = seg[sl - 1 - k]; seg[sl - 1 - k] = t; }
                }
                int old_pi[MAX_LEN], old_pj[MAX_LEN];
                memcpy(old_pi, paths[ti], Li * sizeof(int));
                memcpy(old_pj, paths[tj], Lj * sizeof(int));
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                int nLi = Li - sl;
                for (int k = ki; k < nLi; k++) paths[ti][k] = old_pi[k + sl];
                plen_cells[ti] = nLi;

                int lo = kj - 3; if (lo < 0) lo = 0;
                int hi_p = kj + 4; if (hi_p > Lj) hi_p = Lj;
                int best_pos = kj, best_sc = 1000000;
                for (int pos = lo; pos <= hi_p; pos++) {
                    int ds = (pos == 0) ? D_start[tj][seg[0]] : Dmat[old_pj[pos - 1]][seg[0]];
                    int dn = (pos < Lj) ? Dmat[seg[sl - 1]][old_pj[pos]] : 0;
                    int d_old = (pos < Lj) ? ((pos == 0) ? D_start[tj][old_pj[0]] : Dmat[old_pj[pos - 1]][old_pj[pos]]) : 0;
                    int sc = ds + dn - d_old + ((pos == Lj) ? (get_d_end(tj, seg[sl - 1]) - get_d_end(tj, old_pj[Lj - 1])) : 0);
                    if (sc < best_sc) { best_sc = sc; best_pos = pos; }
                }
                int nLj = Lj + sl;
                for (int k = Lj - 1; k >= best_pos; k--) paths[tj][k + sl] = old_pj[k];
                for (int k = 0; k < sl; k++) paths[tj][best_pos + k] = seg[k];
                plen_cells[tj] = nLj;

                for (int k = 0; k < sl; k++) loc_d[seg[k]] = tj;
                pmv[ti] = calc_pmv(ti, paths[ti], nLi);
                pmv[tj] = calc_pmv(tj, paths[tj], nLj);
                trs[ti] = get_d_end(ti, paths[ti][nLi - 1]);
                trs[tj] = get_d_end(tj, paths[tj][nLj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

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
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.71) {
                // 5a. Inter-path PREFIX cross-exchange (2-opt* prefix swap, keeps fix0 anchored!)
                int ti, tj, ki, kj;
                if (rand_u01() < 0.55) {
                    int c = rand_int(NR);
                    ti = loc_d[c]; ki = loc_k[c];
                    int nb_c = knn[c][rand_int(KNN)];
                    tj = loc_d[nb_c]; kj = loc_k[nb_c];
                } else {
                    ti = (rand_u01() < 0.50) ? hol_top[rand_int(10)] : rand_int(ND);
                    tj = rand_int(ND);
                    ki = 1 + rand_int(plen_cells[ti] > 2 ? plen_cells[ti] - 2 : 1);
                    kj = 1 + rand_int(plen_cells[tj] > 2 ? plen_cells[tj] - 2 : 1);
                }
                if (ti == tj) continue;
                int Li = plen_cells[ti], Lj = plen_cells[tj];
                if (ki <= 0 || ki >= Li || kj <= 0 || kj >= Lj) continue;
                int nLi = kj + (Li - ki);
                int nLj = ki + (Lj - kj);
                if (nLi < 10 || nLi > 36 || nLj < 10 || nLj > 36) continue;

                int old_pi[MAX_LEN], old_pj[MAX_LEN];
                memcpy(old_pi, paths[ti], Li * sizeof(int));
                memcpy(old_pj, paths[tj], Lj * sizeof(int));
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                int rev1 = (rand_u01() < 0.30);
                int rev2 = (rand_u01() < 0.30);
                for (int k = 0; k < kj; k++) paths[ti][k] = rev1 ? old_pj[kj - 1 - k] : old_pj[k];
                for (int k = ki; k < Li; k++) paths[ti][kj + k - ki] = old_pi[k];
                for (int k = 0; k < ki; k++) paths[tj][k] = rev2 ? old_pi[ki - 1 - k] : old_pi[k];
                for (int k = kj; k < Lj; k++) paths[tj][ki + k - kj] = old_pj[k];
                plen_cells[ti] = nLi; plen_cells[tj] = nLj;
                for (int k = 0; k < kj; k++) loc_d[paths[ti][k]] = ti;
                for (int k = 0; k < ki; k++) loc_d[paths[tj][k]] = tj;

                pmv[ti] = calc_pmv(ti, paths[ti], nLi);
                pmv[tj] = calc_pmv(tj, paths[tj], nLj);
                trs[ti] = get_d_end(ti, paths[ti][nLi - 1]);
                trs[tj] = get_d_end(tj, paths[tj][nLj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++; acc_jump++;
                    for (int k = 0; k < nLi; k++) loc_k[paths[ti][k]] = k;
                    for (int k = 0; k < nLj; k++) loc_k[paths[tj][k]] = k;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    memcpy(paths[ti], old_pi, Li * sizeof(int));
                    memcpy(paths[tj], old_pj, Lj * sizeof(int));
                    plen_cells[ti] = Li; plen_cells[tj] = Lj;
                    for (int k = 0; k < ki; k++) loc_d[old_pi[k]] = ti;
                    for (int k = 0; k < kj; k++) loc_d[old_pj[k]] = tj;
                    pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.74) {
                // 5b. Long-segment (sl=4..8) inter-path relocate with optimal full-path insertion!
                int ti = (rand_u01() < 0.55) ? hol_top[rand_int(10)] : rand_int(ND);
                int Li = plen_cells[ti];
                int sl = 4 + rand_int(5);
                if (Li <= 10 + sl) continue;
                int ki = rand_int(Li - sl + 1);
                int c0 = paths[ti][ki];
                int nb_c = knn[c0][rand_int(KNN)];
                int tj = loc_d[nb_c];
                int Lj = plen_cells[tj];
                if (tj == ti || Lj + sl >= 37) continue;

                int seg[8];
                for (int k = 0; k < sl; k++) seg[k] = paths[ti][ki + k];
                if (rand_u01() < 0.40) {
                    for (int k = 0; k < sl / 2; k++) { int t = seg[k]; seg[k] = seg[sl - 1 - k]; seg[sl - 1 - k] = t; }
                }
                int old_pi[MAX_LEN], old_pj[MAX_LEN];
                memcpy(old_pi, paths[ti], Li * sizeof(int));
                memcpy(old_pj, paths[tj], Lj * sizeof(int));
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                int nLi = Li - sl;
                for (int k = ki; k < nLi; k++) paths[ti][k] = old_pi[k + sl];
                plen_cells[ti] = nLi;

                int best_pos = 0, best_sc = 1000000;
                for (int pos = 0; pos <= Lj; pos++) {
                    int ds = (pos == 0) ? D_start[tj][seg[0]] : Dmat[old_pj[pos - 1]][seg[0]];
                    int dn = (pos < Lj) ? Dmat[seg[sl - 1]][old_pj[pos]] : get_d_end(tj, seg[sl - 1]);
                    int d_old = (pos == 0) ? D_start[tj][old_pj[0]] : ((pos < Lj) ? Dmat[old_pj[pos - 1]][old_pj[pos]] : get_d_end(tj, old_pj[Lj - 1]));
                    int sc = ds + dn - d_old;
                    if (sc < best_sc) { best_sc = sc; best_pos = pos; }
                }
                int nLj = Lj + sl;
                for (int k = Lj - 1; k >= best_pos; k--) paths[tj][k + sl] = old_pj[k];
                for (int k = 0; k < sl; k++) paths[tj][best_pos + k] = seg[k];
                plen_cells[tj] = nLj;
                for (int k = 0; k < sl; k++) loc_d[seg[k]] = tj;

                pmv[ti] = calc_pmv(ti, paths[ti], nLi);
                pmv[tj] = calc_pmv(tj, paths[tj], nLj);
                trs[ti] = get_d_end(ti, paths[ti][nLi - 1]);
                trs[tj] = get_d_end(tj, paths[tj][nLj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++; acc_jump++;
                    for (int k = 0; k < nLi; k++) loc_k[paths[ti][k]] = k;
                    for (int k = 0; k < nLj; k++) loc_k[paths[tj][k]] = k;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    for (int k = 0; k < sl; k++) loc_d[seg[k]] = ti;
                    memcpy(paths[ti], old_pi, Li * sizeof(int));
                    memcpy(paths[tj], old_pj, Lj * sizeof(int));
                    plen_cells[ti] = Li; plen_cells[tj] = Lj;
                    pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.76) {
                // 5c. Inter-path tail cross-exchange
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
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                for (int k = 0; k < Lj - kj - 1; k++) paths[ti][ki + 1 + k] = old_pj[kj + 1 + k];
                for (int k = 0; k < Li - ki - 1; k++) paths[tj][kj + 1 + k] = old_pi[ki + 1 + k];
                plen_cells[ti] = nLi; plen_cells[tj] = nLj;
                for (int k = ki + 1; k < nLi; k++) loc_d[paths[ti][k]] = ti;
                for (int k = kj + 1; k < nLj; k++) loc_d[paths[tj][k]] = tj;

                pmv[ti] = calc_pmv(ti, paths[ti], nLi);
                pmv[tj] = calc_pmv(tj, paths[tj], nLj);
                trs[ti] = get_d_end(ti, paths[ti][nLi - 1]);
                trs[tj] = get_d_end(tj, paths[tj][nLj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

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
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.81) {
                // 6. Inter-path cell swap with optimal re-insertion!
                int c = rand_int(NR);
                int ti = loc_d[c], ki = loc_k[c];
                int nb_c = knn[c][rand_int(KNN)];
                int tj = loc_d[nb_c], kj = loc_k[nb_c];
                if (ti == tj) continue;
                int Li = plen_cells[ti], Lj = plen_cells[tj];
                int old_pi[MAX_LEN], old_pj[MAX_LEN];
                memcpy(old_pi, paths[ti], Li * sizeof(int));
                memcpy(old_pj, paths[tj], Lj * sizeof(int));
                int opi = pmv[ti], opj = pmv[tj], oti = trs[ti], otj = trs[tj], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();

                // Remove c from ti, nb_c from tj, then re-insert each at best position!
                for (int k = ki; k < Li - 1; k++) paths[ti][k] = old_pi[k + 1];
                plen_cells[ti] = Li - 1;
                for (int k = kj; k < Lj - 1; k++) paths[tj][k] = old_pj[k + 1];
                plen_cells[tj] = Lj - 1;

                int bi = best_ins_pos_all(ti, nb_c);
                for (int k = Li - 2; k >= bi; k--) paths[ti][k + 1] = paths[ti][k];
                paths[ti][bi] = nb_c; plen_cells[ti] = Li;

                int bj = best_ins_pos_all(tj, c);
                for (int k = Lj - 2; k >= bj; k--) paths[tj][k + 1] = paths[tj][k];
                paths[tj][bj] = c; plen_cells[tj] = Lj;

                loc_d[nb_c] = ti; loc_d[c] = tj;
                pmv[ti] = calc_pmv(ti, paths[ti], Li);
                pmv[tj] = calc_pmv(tj, paths[tj], Lj);
                trs[ti] = get_d_end(ti, paths[ti][Li - 1]);
                trs[tj] = get_d_end(tj, paths[tj][Lj - 1]);
                update_cell_act(ti); update_cell_act(tj);
                recompute_xcasw_and_F(0, ti, tj, -1);

                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++;
                    for (int k = 0; k < Li; k++) loc_k[paths[ti][k]] = k;
                    for (int k = 0; k < Lj; k++) loc_k[paths[tj][k]] = k;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    loc_d[c] = ti; loc_d[nb_c] = tj;
                    memcpy(paths[ti], old_pi, Li * sizeof(int));
                    memcpy(paths[tj], old_pj, Lj * sizeof(int));
                    pmv[ti] = opi; pmv[tj] = opj; trs[ti] = oti; trs[tj] = otj;
                    n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti); update_cell_act(tj);
                    RESTORE_BAK();
                }
            } else if (mv < 0.89) {
                // 7. Round-A water change
                if (max_tanks == 0 || max_k_wat == 0) continue;
                int osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();
                if (rand_u01() < 0.65) {
                    int ti = (rand_u01() < 0.45) ? hol_top[rand_int(10)] : rand_int(ND);
                    if (raw_tail_mean[ti] > max_wat_tail && ra_wat[ti] == 0) continue;
                    int old_w = ra_wat[ti];
                    int nw = rand_int(max_k_wat + 1);
                    if (nw == old_w) nw = (old_w + 1) % (max_k_wat + 1);
                    ra_wat[ti] = nw;
                    sum_wat_cells += (nw - old_w);
                    recompute_xcasw_and_F(0, ti, -1, -1);
                    if (ra_wat[ti] == old_w) {
                        sum_wat_cells = osw; sum_tanks = ostk;
                        RESTORE_BAK(); continue;
                    }
                    double no = eval_obj(NULL, NULL, 0);
                    if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                        cur_o = no; acc++;
                        if (cur_o < best_obj) save_best(cur_o);
                    } else {
                        sum_wat_cells = osw; sum_tanks = ostk;
                        RESTORE_BAK();
                    }
                } else {
                    int ti = rand_int(ND), tj = rand_int(ND);
                    if (ti == tj || ra_wat[ti] == ra_wat[tj]) continue;
                    int tmp = ra_wat[ti]; ra_wat[ti] = ra_wat[tj]; ra_wat[tj] = tmp;
                    recompute_xcasw_and_F(0, ti, tj, -1);
                    double no = eval_obj(NULL, NULL, 0);
                    if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                        cur_o = no; acc++;
                        if (cur_o < best_obj) save_best(cur_o);
                    } else {
                        sum_wat_cells = osw; sum_tanks = ostk;
                        RESTORE_BAK();
                    }
                }
            } else if (mv < 0.96) {
                // 8. JOINT Round-B perm move
                if (!allow_perm) continue;
                compute_roundA_summary(0);
                if (rand_u01() < 0.78) {
                    int ti = (rand_u01() < 0.55) ? rb_top[rand_int(10)] : (1 + rand_int(ND - 1));
                    if (ti == 0) ti = 1 + rand_int(ND - 1);
                    int tj;
                    if (rand_u01() < 0.70) {
                        int cands[6]; float csc[6]; int nc = 0;
                        for (int k = 1; k < ND; k++) {
                            if (k == ti) continue;
                            float sc = get_d_rb(ti, perm[k]) + get_d_rb(k, perm[ti]);
                            if (nc < 6) { cands[nc] = k; csc[nc] = sc; nc++; }
                            else {
                                int wi = 0;
                                for (int q = 1; q < 6; q++) if (csc[q] > csc[wi]) wi = q;
                                if (sc < csc[wi]) { cands[wi] = k; csc[wi] = sc; }
                            }
                        }
                        tj = cands[rand_int(nc)];
                    } else {
                        tj = 1 + rand_int(ND - 1);
                        if (ti == tj) continue;
                    }
                    int tmp = perm[ti]; perm[ti] = perm[tj]; perm[tj] = tmp;
                    double no = eval_obj_from_cachedA(NULL, 0);
                    if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                        cur_o = no; acc++; acc_perm++;
                        if (cur_o < best_obj) save_best(cur_o);
                    } else {
                        tmp = perm[ti]; perm[ti] = perm[tj]; perm[tj] = tmp;
                    }
                } else {
                    int ti = rb_top[rand_int(10)];
                    if (ti == 0) ti = 1 + rand_int(ND - 1);
                    int tj = 1 + rand_int(ND - 1), tk = 1 + rand_int(ND - 1);
                    if (ti == tj || ti == tk || tj == tk) continue;
                    int a = perm[ti], b = perm[tj], c = perm[tk];
                    perm[ti] = b; perm[tj] = c; perm[tk] = a;
                    double no = eval_obj_from_cachedA(NULL, 0);
                    if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                        cur_o = no; acc++; acc_perm++;
                        if (cur_o < best_obj) save_best(cur_o);
                    } else {
                        perm[ti] = a; perm[tj] = b; perm[tk] = c;
                    }
                }
            } else {
                // 9. Pure-star Round-A tail reversal flip
                if (!allow_rev || n_rev_cands == 0) continue;
                int ti = rev_list[rand_int(n_rev_cands)];
                int L = plen_cells[ti];
                int old_p[MAX_LEN]; memcpy(old_p, paths[ti], L * sizeof(int));
                int opmv = pmv[ti], otr = trs[ti], osp = n_split, osw = sum_wat_cells, ostk = sum_tanks;
                SAVE_BAK();
                rev_flag[ti] ^= 1;
                polish_path(ti);
                recompute_xcasw_and_F(0, ti, -1, -1);
                double no = eval_obj(NULL, NULL, 0);
                if (no <= cur_o || rand_u01() < exp((cur_o - no) / temp)) {
                    cur_o = no; acc++; acc_rev++;
                    if (cur_o < best_obj) save_best(cur_o);
                } else {
                    rev_flag[ti] ^= 1;
                    memcpy(paths[ti], old_p, L * sizeof(int));
                    for (int k = 0; k < L; k++) loc_k[paths[ti][k]] = k;
                    pmv[ti] = opmv; trs[ti] = otr; n_split = osp; sum_wat_cells = osw; sum_tanks = ostk;
                    update_cell_act(ti);
                    RESTORE_BAK();
                }
            }

            if ((it + 1) % 250000 == 0) {
                for (int ti = 0; ti < ND; ti++) polish_path(ti);
                recompute_xcasw_and_F(1, -1, -1, -1);
                polish_perm();
                cur_o = eval_obj(NULL, NULL, 1);
                if (cur_o < best_obj) save_best(cur_o);
            }
        }
    }

    restore_best();
    polish_perm();
    float finA, finB;
    eval_obj(&finA, &finB, 1);
    int tot_leaf = 0, tot_pmv = 0, tot_tr = 0, n_xcw = 0, n_rev = 0, n_pmoved = 0, n_wdr = 0;
    float tot_pt = 0.0f;
    for (int ti = 0; ti < ND; ti++) {
        int lf = D_start[ti][paths[ti][0]];
        tot_leaf += lf;
        tot_pmv += pmv[ti] - lf;
        tot_tr += trs[ti];
        if (xcasw_pen[ti] > 0.01f) n_xcw += (int)roundf(xcasw_pen[ti] / 0.065f);
        if (rev_flag[ti]) n_rev++;
        if (perm[ti] != ti) n_pmoved++;
        if (ra_wat[ti] > 0) n_wdr++;
        tot_pt += get_d_rb(ti, perm[ti]);
    }
    printf("init A=%.4f B=%.4f TOT=%.4f -> fin A=%.4f B=%.4f TOT=%.4f | leaf=%d pmv=%d tr=%d pt=%.0f sp=%d xcw=%d wdr=%d wcel=%d tnk=%d rev=%d pmvB=%d acc=%d(j=%d,p=%d,r=%d)\n",
           initA, initB, initA + initB, finA, finB, finA + finB, tot_leaf, tot_pmv, tot_tr, tot_pt, n_split, n_xcw, n_wdr, sum_wat_cells, sum_tanks, n_rev, n_pmoved, acc, acc_jump, acc_perm, acc_rev);

    FILE *fo = fopen(out_path, "w");
    for (int ti = 0; ti < ND; ti++) {
        fprintf(fo, "%d %d %d %d", plen_cells[ti], ra_wat[ti], rev_flag[ti], perm[ti]);
        for (int k = 0; k < plen_cells[ti]; k++) fprintf(fo, " %d", paths[ti][k]);
        fprintf(fo, "\n");
    }
    fclose(fo);
    return 0;
}
