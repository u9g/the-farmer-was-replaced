import sys, re, math, random, glob, json
from collections import defaultdict

sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post8')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post15')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/.claude/skills/cactus-diag')
sys.path.insert(0, '/tmp/sa8')

import retree, compile_proto2
from build_step1 import step_pos
from opt_round_a import get_action_times, torus_dist
from cactus_diag import load

N = 32
DT = 200.0 / 6075.0
BASE_COMPUTE = -0.0285

ENTRY = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/cactus_lb_entry.py'
text = open(ENTRY).read()
head0, funcs0, tail0 = retree.flatten(text)
sp0, till_t0, plant_t0 = get_action_times(funcs0)
R = set(plant_t0.keys())
R_list = sorted(R)
R_idx = {c: i for i, c in enumerate(R_list)}
NR = len(R_list)
ORIG = NR

pts = R_list + [(0, 0)]
Dmat = [[0] * (NR + 1) for _ in range(NR + 1)]
for i in range(NR + 1):
    x1, y1 = pts[i]; row = Dmat[i]
    for j in range(NR + 1):
        x2, y2 = pts[j]
        dx = abs(x1 - x2); dy = abs(y1 - y2)
        row[j] = min(dx, N - dx) + min(dy, N - dy)

sp_pos0 = {}
def walk_sp0(name, pos):
    cur = pos
    for k, a in funcs0[name][0]:
        if k == 'M': cur = step_pos(cur, a)
        else: walk_sp0(a, cur)
    sp_pos0[name] = cur
walk_sp0('w0', (0, 0))

first_plant_to_w = {}
p15_paths = []; p15_tail_start = []
all_inline_edges = []; seen_e = set()
for i in range(32):
    w = f'w{i}'
    cells = sorted([c for c, (pw, pt) in plant_t0.items() if pw == w], key=lambda c: plant_t0[c][1])
    first_plant_to_w[cells[0]] = i
    p15_paths.append([R_idx[c] for c in cells])
    p15_tail_start.append(R_idx[cells[-1]])
    body = funcs0[w][1]
    rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
    tl_i = next(idx for idx, l in enumerate(body[:rb_i]) if 'tl = get_time()' in l)
    cur = sp_pos0[w]
    for l in body[:tl_i]:
        s = l.strip()
        m = re.match(r'move\((\w+)\)$', s)
        if m: cur = step_pos(cur, m.group(1))
        elif s.startswith('swap(') or 'xcas' in s:
            m2 = re.search(r'(?:swap|xcas\w*)\((\w+)', s)
            dd = m2.group(1)
            nb = step_pos(cur, dd)
            key = tuple(sorted((R_idx[cur], R_idx[nb])))
            if key not in seen_e:
                seen_e.add(key); all_inline_edges.append(key)

cell_inline_deg = [0.0] * NR
for u, v in all_inline_edges:
    cell_inline_deg[u] += 0.225 * DT
    cell_inline_deg[v] += 0.225 * DT

# Load exact 32-seed traces of post15 AND also collect exact pt_dist + Round-B done per w{ti}!
files = sorted(glob.glob('/tmp/sa8/base_tr/run.*.tsv'))
NS = len(files)
raw_tail_samples = [[] for _ in range(32)]
rb_dur_samples = [[] for _ in range(32)]
for f in files:
    evs, gs = load(f)
    harvs = [e for e in evs if e[2] == 'harvest']
    tA = harvs[0][0]; tB = harvs[1][0]
    d_to_w = {}; d_lastP = {}; d_done = {}; d_last_fix = {}; d_rb_first = {}; d_rb_end = {}
    for e in evs:
        t, dr, kind, x, y, dd, ticks, loc, extra = e
        if t <= tA + 1e-6:
            if kind == 'plant' and dr not in d_to_w: d_to_w[dr] = first_plant_to_w[(x, y)]
            if kind == 'plant': d_lastP[dr] = t; d_last_fix[dr] = t
            elif kind == 'harvest': d_done[dr] = t
            elif kind == 'use' and dr in d_lastP and t > d_lastP[dr] + 0.5:
                if dr not in d_done: d_done[dr] = t
            elif kind in ('swap', 'measure') and dr in d_lastP and dr not in d_done:
                d_last_fix[dr] = t + (DT if kind == 'swap' else 0.001)
        else:
            if kind == 'plant' and dr not in d_rb_first:
                d_rb_first[dr] = t - tA
            if kind in ('plant', 'swap', 'use', 'harvest'):
                d_rb_end[dr] = t - tA
    for dr, wi in d_to_w.items():
        lp = d_lastP[dr]; rf = d_last_fix.get(dr, lp)
        raw_tail_samples[wi].append(rf - lp)
        # Subtract start lag so we get pure Round-B body duration!
        lag = max(0.0, d_rb_first.get(dr, 0.0) - 0.005)
        rb_dur_samples[wi].append(d_rb_end.get(dr, tB - tA) - lag)

# Parse exact Round-A -> Round-B pre-travel distance (max moves in pre-travel block)
pt_dist = []
for i in range(32):
    w = f'w{i}'
    body = funcs0[w][1]
    rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
    e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
    max_pt = 0
    for l in body[e_i:rb_i]:
        m = re.search(r'P\.append\(\(([^)]+)\)\)', l)
        if m:
            max_pt = max(max_pt, len([x for x in m.group(1).split(',') if x.strip()]))
    # Also handle multi-exit junction pre-travel blocks (elif cur == ...): count moves inside branches
    if max_pt == 0:
        # Check GT_POS or count moves after 'for q in P' / before 'while num_items'
        mv_c = sum(1 for l in body[e_i:rb_i] if 'move(' in l)
        if mv_c > 0:
            max_pt = min(10, max(3, mv_c // 2))
    pt_dist.append(max_pt)

rb_mean = [sum(rb_dur_samples[ti]) / NS for ti in range(32)]
raw_mean = [sum(raw_tail_samples[ti]) / NS for ti in range(32)]
raw_sd = [math.sqrt(sum((x - raw_mean[ti])**2 for x in raw_tail_samples[ti]) / NS) for ti in range(32)]

print("Per-tail stats (pt_dist, raw_tail, rb_mean):")
for ti in range(32):
    if raw_sd[ti] > 0.08 or pt_dist[ti] >= 4:
        print(f"  w{ti:2d}: pt_dist={pt_dist[ti]:2d} raw_tail={raw_mean[ti]:.3f}±{raw_sd[ti]:.3f}s rb_mean={rb_mean[ti]:.3f}s")

# Notice: for high-sd junction drones (sd > 0.10s), extreme-value quantile across 32 drones is ~2.0*sd!
# AND if a drone has pt_dist >= 4, being late in Round A prevents it from finishing pre-travel BEFORE harvest,
# delaying Round B by ~max(0, doneA + pt_dist*DT - harvA)!
# Let's build an EXACT combined (Round A + Round B) score table for SA!
# Specifically, for tail ti and tr moves:
#   - Round A effective quantile = E[tail] + 1.9 * SD[tail]  (protects high-sd junctions from 14% HOL spikes!)
#   - Round B cascade protection = max(0, (rb_mean[ti] + pt_dist[ti]*DT + 0.05) - 2.62) * 1.1
#     Wait: if ti finishes Round A at time tA_i and harvest is at H_A:
#       If tA_i + pt_dist[ti]*DT > H_A, it starts Round B late!
#       So to keep Round B untouched (2.66s), we want:
#         tA_i + pt_dist[ti]*DT + rb_mean[ti] <= H_A + 2.58
#         => tA_i <= H_A - max(0, pt_dist[ti]*DT + rb_mean[ti] - 2.58)
#       THAT IS EXACT!!
rb_prot_s = []
for ti in range(32):
    # Extra margin needed before H_A so pre-travel completes before harvest!
    prot = max(0.0, pt_dist[ti] * DT + rb_mean[ti] - 2.56)
    # Also protect any drone with pt_dist >= 4 from self-harvesting (+0.03s harvest action + full pt_dist*DT!)
    rb_prot_s.append(min(0.22, prot))

print("\nExact Round-B protection margins (how much earlier than H_A each drone should finish Round A):")
for ti in sorted(range(32), key=lambda k: -rb_prot_s[k])[:12]:
    if rb_prot_s[ti] > 0.01:
        print(f"  w{ti:2d}: pt={pt_dist[ti]:2d} rb={rb_mean[ti]:.3f}s -> rb_prot={rb_prot_s[ti]*1000:+.0f}ms (raw_sd={raw_sd[ti]*1000:.0f}ms)")

def path_len(p):
    if not p: return 0
    s = Dmat[ORIG][p[0]]
    for k in range(len(p) - 1): s += Dmat[p[k]][p[k + 1]]
    return s

def optimize_exact_kraft_ab(rem_a_seeds, rb_seeds, towner):
    """Exact discrete Kraft optimizer directly minimizing empirical E[harv_A + harv_B] over all 32 seeds!"""
    depths = [5] * 32
    def eval_d(d):
        tot = 0.0
        for s in range(NS):
            # Round A harvest = max_i (d[i]*DT + rem_a_seeds[i][s])
            hA = 0.0; harv_i = 0
            done_i = [0.0] * 32
            for i in range(32):
                v = d[i] * DT + rem_a_seeds[i][s]
                done_i[i] = v
                if v > hA: hA = v; harv_i = i
            # Round B harvest = max_i (start_lag_i + rb_seeds[ti][s])
            hB = 0.0
            for i in range(32):
                ti = towner[i]
                pt_s = pt_dist[ti] * DT
                if i == harv_i:
                    # Self-harvester: does harvest (+1 act) THEN full pre-travel pt_s!
                    lag = DT + pt_s
                else:
                    # Finishes Round A at done_i[i], pre-travels pt_s -> arrives at done_i[i] + pt_s
                    lag = max(0.0, done_i[i] + pt_s - hA)
                vB = lag + rb_seeds[ti][s]
                if vB > hB: hB = vB
            tot += hA + hB
        return tot / NS

    cur = eval_d(depths)
    # Also compute mean rem_a for candidate pruning
    mean_r = [sum(rem_a_seeds[i]) / NS for i in range(32)]
    for _ in range(200):
        best_mv = None; best_v = cur - 1e-7
        # Swaps
        for i in range(32):
            for j in range(i + 1, 32):
                if depths[i] == depths[j]: continue
                depths[i], depths[j] = depths[j], depths[i]
                v = eval_d(depths)
                if v < best_v: best_v = v; best_mv = ('sw', i, j)
                depths[i], depths[j] = depths[j], depths[i]
        # Promote 1, demote 2
        by_d = defaultdict(list)
        for i in range(32): by_d[depths[i]].append(i)
        for d_lvl, grp in by_d.items():
            if d_lvl <= 2 or len(grp) < 3: continue
            sgrp = sorted(grp, key=lambda i: -(depths[i]*DT + mean_r[i]))
            for u in sgrp[:5]:
                cands = [x for x in sgrp[-10:] if x != u]
                for a in range(len(cands)):
                    for b in range(a + 1, len(cands)):
                        v1, v2 = cands[a], cands[b]
                        depths[u] -= 1; depths[v1] += 1; depths[v2] += 1
                        v = eval_d(depths)
                        if v < best_v: best_v = v; best_mv = ('p1d2', u, v1, v2)
                        depths[u] += 1; depths[v1] -= 1; depths[v2] -= 1
        # Promote 2, demote 1
        for d_lvl, grp in by_d.items():
            if d_lvl <= 2 or len(grp) < 2 or (d_lvl - 2) not in by_d: continue
            sgrp = sorted(grp, key=lambda i: -(depths[i]*DT + mean_r[i]))[:5]
            for a in range(len(sgrp)):
                for b in range(a + 1, len(sgrp)):
                    u1, u2 = sgrp[a], sgrp[b]
                    for v1 in by_d[d_lvl - 2]:
                        depths[u1] -= 1; depths[u2] -= 1; depths[v1] += 1
                        v = eval_d(depths)
                        if v < best_v: best_v = v; best_mv = ('p2d1', u1, u2, v1)
                        depths[u1] += 1; depths[u2] += 1; depths[v1] -= 1
        if best_mv is None: break
        cur = best_v
        if best_mv[0] == 'sw':
            _, i, j = best_mv; depths[i], depths[j] = depths[j], depths[i]
        elif best_mv[0] == 'p1d2':
            _, u, v1, v2 = best_mv; depths[u] -= 1; depths[v1] += 1; depths[v2] += 1
        else:
            _, u1, u2, v1 = best_mv; depths[u1] -= 1; depths[u2] -= 1; depths[v1] += 1
    assert abs(sum(2.0**(-d) for d in depths) - 1.0) < 1e-9
    return depths, cur

def exact_inline_per_drone(paths, depths):
    who = {}
    for slot in range(32):
        p = paths[slot]
        t_act = depths[slot] + Dmat[ORIG][p[0]]
        for step, idx in enumerate(p):
            if step > 0: t_act += Dmat[p[step - 1]][idx]
            t_act += 2
            who[idx] = (slot, step, t_act)
    inl_s = [0.0] * 32
    for u, v in all_inline_edges:
        su, stepu, au = who[u]; sv, stepv, av = who[v]
        if su == sv: inl_s[su] += 0.45 * DT
        else:
            if au >= av: inl_s[su] += 0.45 * DT + (0.05 if (au - av) < 5 else 0.0)
            else: inl_s[sv] += 0.45 * DT + (0.05 if (av - au) < 5 else 0.0)
    return inl_s

def full_eval_ab(paths, towner, label):
    plens = [path_len(p) for p in paths]
    pres = [Dmat[ORIG][p[0]] for p in paths]
    pmvs = [plens[i] - pres[i] for i in range(32)]
    trs = [Dmat[paths[i][-1]][p15_tail_start[towner[i]]] for i in range(32)]
    depths = [5] * 32
    for _ in range(2):
        inl_s = exact_inline_per_drone(paths, depths)
        rem_a_seeds = []
        for i in range(32):
            ti = towner[i]
            lp = (plens[i] + 2 * len(paths[i])) * DT + inl_s[i] + BASE_COMPUTE
            rem_a_seeds.append([lp + max(1.001, raw_tail_samples[ti][s] + trs[i] * DT) for s in range(NS)])
        depths, tot_ab = optimize_exact_kraft_ab(rem_a_seeds, rb_dur_samples, towner)
    # Break down A and B
    hAs = []; hBs = []
    for s in range(NS):
        hA = 0.0; hi = 0; ds = [0.0] * 32
        for i in range(32):
            v = depths[i] * DT + rem_a_seeds[i][s]
            ds[i] = v
            if v > hA: hA = v; hi = i
        hB = 0.0
        for i in range(32):
            ti = towner[i]; pt_s = pt_dist[ti] * DT
            lag = (DT + pt_s) if i == hi else max(0.0, ds[i] + pt_s - hA)
            vB = lag + rb_dur_samples[ti][s]
            if vB > hB: hB = vB
        hAs.append(hA); hBs.append(hB)
    mA = sum(hAs) / NS; mB = sum(hBs) / NS
    print(f"[{label}] pre={sum(pres):3d} pmv={sum(pmvs):4d} tr={sum(trs):3d} (TOT={sum(plens)+sum(trs):4d}) | pred A={mA:.4f}s B={mB:.4f}s TOT={mA+mB:.4f}s")
    return mA, mB, depths

def optimize_paths_ab(init_paths, init_towner, label, iters=900000, seed=1, T0=0.0020, T1=0.00002):
    rng = random.Random(seed)
    paths = [list(p) for p in init_paths]
    towner = list(init_towner)
    plens = [path_len(p) for p in paths]
    trs = [Dmat[paths[i][-1]][p15_tail_start[towner[i]]] for i in range(32)]
    inls = [sum(cell_inline_deg[c] for c in p) for p in paths]

    # Exact high-quantile + Round-B protection lookup table!
    tail_eff_tbl = [[0.0] * 33 for _ in range(32)]
    for ti in range(32):
        for tr in range(33):
            vals = [max(1.001, raw_tail_samples[ti][s] + tr * DT) for s in range(NS)]
            m = sum(vals) / NS
            sd = math.sqrt(sum((x - m)**2 for x in vals) / NS)
            # 1.9 * sd protects high-variance junction drones + rb_prot_s protects Round-B cascade!
            tail_eff_tbl[ti][tr] = m + 1.9 * sd + rb_prot_s[ti]

    def drone_rem(i):
        return (plens[i] + 2 * len(paths[i])) * DT + inls[i] + BASE_COMPUTE + tail_eff_tbl[towner[i]][trs[i]]

    rems = [drone_rem(i) for i in range(32)]

    def obj(rs, pls, trs_):
        m = max(rs)
        km = m + DT * math.log2(sum(2.0 ** min(30.0, (r - m) / DT) for r in rs))
        return km + 0.00008 * (sum(pls) + sum(trs_))

    cur_o = obj(rems, plens, trs)
    best_o = cur_o; best_p = [list(p) for p in paths]; best_to = list(towner)
    knn = [sorted((j for j in range(NR) if j != c), key=lambda j: Dmat[c][j])[:14] for c in range(NR)]
    loc = [None] * NR
    for i, p in enumerate(paths):
        for k, c in enumerate(p): loc[c] = (i, k)

    for it in range(iters):
        temp = T0 * ((T1 / T0) ** (it / iters))
        mv = rng.random()
        if mv < 0.28:
            i = rng.randrange(32); p = paths[i]; L = len(p)
            if L < 2: continue
            a = rng.randrange(L - 1); b = rng.randrange(a + 1, L)
            pa = ORIG if a == 0 else p[a - 1]
            od = Dmat[pa][p[a]] + (Dmat[p[b]][p[b + 1]] if b + 1 < L else 0)
            nd = Dmat[pa][p[b]] + (Dmat[p[a]][p[b + 1]] if b + 1 < L else 0)
            ol = plens[i]; ot = trs[i]; or_ = rems[i]
            p[a:b + 1] = p[a:b + 1][::-1]
            plens[i] = ol - od + nd; trs[i] = Dmat[p[-1]][p15_tail_start[towner[i]]]
            rems[i] = drone_rem(i)
            no = obj(rems, plens, trs)
            if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                cur_o = no
                for k in range(a, b + 1): loc[p[k]] = (i, k)
                if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]; best_to = list(towner)
            else:
                p[a:b + 1] = p[a:b + 1][::-1]; plens[i] = ol; trs[i] = ot; rems[i] = or_
        elif mv < 0.42:
            i = rng.randrange(32); p = paths[i]; L = len(p)
            sl = 1 if rng.random() < 0.6 else (2 if rng.random() < 0.7 else 3)
            if L <= sl + 1: continue
            a = rng.randrange(L - sl + 1); b = rng.randrange(L - sl + 1)
            if a == b: continue
            old_p = list(p); ol = plens[i]; ot = trs[i]; or_ = rems[i]
            seg = p[a:a+sl]; del p[a:a+sl]
            if rng.random() < 0.25: seg = seg[::-1]
            p[b:b] = seg
            plens[i] = path_len(p); trs[i] = Dmat[p[-1]][p15_tail_start[towner[i]]]
            rems[i] = drone_rem(i)
            no = obj(rems, plens, trs)
            if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                cur_o = no
                for k, x in enumerate(p): loc[x] = (i, k)
                if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]; best_to = list(towner)
            else:
                paths[i] = old_p; plens[i] = ol; trs[i] = ot; rems[i] = or_
        elif mv < 0.80:
            i = rng.choice(sorted(range(32), key=lambda x: -rems[x])[:8]) if rng.random() < 0.55 else rng.randrange(32)
            pi = paths[i]
            sl = 1 if rng.random() < 0.65 else (2 if rng.random() < 0.7 else 3)
            if len(pi) <= 10 + sl: continue
            ki = rng.randrange(len(pi) - sl + 1); c = pi[ki]
            nb_c = rng.choice(knn[c]); j, kj = loc[nb_c]
            if j == i or len(paths[j]) + sl >= 36: continue
            pj = paths[j]
            old_pi = list(pi); old_pj = list(pj)
            oli, olj = plens[i], plens[j]; oti, otj = trs[i], trs[j]; ori, orj = rems[i], rems[j]
            oii, oij = inls[i], inls[j]
            seg = pi[ki:ki+sl]; del pi[ki:ki+sl]
            seg_inl = sum(cell_inline_deg[x] for x in seg)
            if rng.random() < 0.35: seg = seg[::-1]
            tsj = p15_tail_start[towner[j]]
            best_pos = kj; best_sc = 10**9
            for pos in range(max(0, kj - 1), min(len(pj), kj + 2) + 1):
                prj = ORIG if pos == 0 else pj[pos - 1]
                nxj = pj[pos] if pos < len(pj) else None
                dj = Dmat[prj][seg[0]] + (Dmat[seg[-1]][nxj] if nxj is not None else 0) - (Dmat[prj][nxj] if nxj is not None else 0)
                sc = dj + (Dmat[seg[-1]][tsj] - Dmat[pj[-1]][tsj] if pos == len(pj) else 0)
                if sc < best_sc: best_sc = sc; best_pos = pos
            pj[best_pos:best_pos] = seg
            plens[i] = path_len(pi); plens[j] = path_len(pj)
            inls[i] -= seg_inl; inls[j] += seg_inl
            trs[i] = Dmat[pi[-1]][p15_tail_start[towner[i]]]
            trs[j] = Dmat[pj[-1]][p15_tail_start[towner[j]]]
            rems[i] = drone_rem(i); rems[j] = drone_rem(j)
            no = obj(rems, plens, trs)
            if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                cur_o = no
                for k, x in enumerate(pi): loc[x] = (i, k)
                for k, x in enumerate(pj): loc[x] = (j, k)
                if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]; best_to = list(towner)
            else:
                paths[i], paths[j] = old_pi, old_pj
                plens[i], plens[j] = oli, olj; trs[i], trs[j] = oti, otj
                inls[i], inls[j] = oii, oij; rems[i], rems[j] = ori, orj
        else:
            if rng.random() < 0.35:
                i = rng.randrange(32); j = rng.randrange(32)
                if i == j: continue
                oti, otj = trs[i], trs[j]; ori, orj = rems[i], rems[j]
                towner[i], towner[j] = towner[j], towner[i]
                trs[i] = Dmat[paths[i][-1]][p15_tail_start[towner[i]]]
                trs[j] = Dmat[paths[j][-1]][p15_tail_start[towner[j]]]
                rems[i] = drone_rem(i); rems[j] = drone_rem(j)
                no = obj(rems, plens, trs)
                if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                    cur_o = no
                    if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]; best_to = list(towner)
                else:
                    towner[i], towner[j] = towner[j], towner[i]
                    trs[i], trs[j] = oti, otj; rems[i], rems[j] = ori, orj
            else:
                c = rng.randrange(NR); i, ki = loc[c]
                nb_c = rng.choice(knn[c]); j, kj = loc[nb_c]
                if i == j: continue
                pi, pj = paths[i], paths[j]
                npi = pi[:ki + 1] + pj[kj + 1:]; npj = pj[:kj + 1] + pi[ki + 1:]
                if not (10 <= len(npi) <= 36 and 10 <= len(npj) <= 36): continue
                nli, nlj = path_len(npi), path_len(npj)
                oli, olj = plens[i], plens[j]; oti, otj = trs[i], trs[j]; ori, orj = rems[i], rems[j]
                oii, oij = inls[i], inls[j]
                paths[i], paths[j] = npi, npj; plens[i], plens[j] = nli, nlj
                inls[i] = sum(cell_inline_deg[x] for x in npi)
                inls[j] = sum(cell_inline_deg[x] for x in npj)
                trs[i] = Dmat[npi[-1]][p15_tail_start[towner[i]]]
                trs[j] = Dmat[npj[-1]][p15_tail_start[towner[j]]]
                rems[i] = drone_rem(i); rems[j] = drone_rem(j)
                no = obj(rems, plens, trs)
                if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                    cur_o = no
                    for k, x in enumerate(npi): loc[x] = (i, k)
                    for k, x in enumerate(npj): loc[x] = (j, k)
                    if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]; best_to = list(towner)
                else:
                    paths[i], paths[j] = pi, pj; plens[i], plens[j] = oli, olj
                    trs[i], trs[j] = oti, otj; inls[i], inls[j] = oii, oij; rems[i], rems[j] = ori, orj

    mA, mB, depths = full_eval_ab(best_p, best_to, label)
    return best_p, best_to, depths, mA + mB

sol3 = json.load(open('/tmp/sa8/sol_zd.json'))
p4, to4, d4, tot4 = optimize_paths_ab(sol3['p'], sol3['to'], "PROTO4_SD19_RBPROT", iters=900000, seed=555, T0=0.0018, T1=0.00002)
json.dump({'p': p4, 'to': to4, 'd': d4, 'tot': tot4}, open('/tmp/sa8/sol_p4.json', 'w'))
compile_proto2.compile_zero_detour(p4, to4, d4, '/tmp/sa8/proto4.py')
