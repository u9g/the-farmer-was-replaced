import sys, math, random
from collections import defaultdict

sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post8')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post15')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g2')

import retree, jlazy
from opt_round_a import get_action_times, torus_dist

N = 32
DT_ACT = 200.0 / 6075.0
GROW_ACTS = 0.9676 / DT_ACT  # 29.39 acts

ENTRY = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/cactus_lb_entry.py'
text = open(ENTRY).read()
head, funcs, tail = retree.flatten(text)
sp, till_t, plant_t = get_action_times(funcs)
R = set(plant_t.keys())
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

# Check exact 1-step and 2-step grid neighbors in R
nb1 = [[] for _ in range(NR)]
nb2 = [[] for _ in range(NR)]
for i in range(NR):
    for j in range(NR):
        if i == j: continue
        d = Dmat[i][j]
        if d == 1: nb1[i].append(j)
        elif d == 2: nb2[i].append(j)

# =====================================================================
# TEST 1: Exact lower bound on sum(pre + plt_mv) via constructive greedy
# + steepest-descent 2-opt/Or-opt/relocate/swap (NO high-temp meltdown!)
# =====================================================================
def path_len(p):
    if not p: return 0
    s = Dmat[ORIG][p[0]]
    for k in range(len(p) - 1): s += Dmat[p[k]][p[k + 1]]
    return s

def polish_path(p, end_target=None):
    """Exact 2-opt + Or-opt polish for open path ORIG -> p (optionally -> end_target)."""
    imp = True
    while imp:
        imp = False
        L = len(p)
        # 2-opt
        for a in range(L - 1):
            pa = ORIG if a == 0 else p[a - 1]
            for b in range(a + 1, L):
                nb_ = end_target if (b + 1 == L and end_target is not None) else (p[b + 1] if b + 1 < L else None)
                old_d = Dmat[pa][p[a]] + (Dmat[p[b]][nb_] if nb_ is not None else 0)
                new_d = Dmat[pa][p[b]] + (Dmat[p[a]][nb_] if nb_ is not None else 0)
                if new_d < old_d:
                    p[a:b + 1] = p[a:b + 1][::-1]
                    imp = True
        # Or-opt (single cell move)
        for a in range(L):
            c = p[a]
            pa = ORIG if a == 0 else p[a - 1]
            na = end_target if (a + 1 == L and end_target is not None) else (p[a + 1] if a + 1 < L else None)
            rem_gain = Dmat[pa][c] + (Dmat[c][na] if na is not None else 0) - (Dmat[pa][na] if na is not None else 0)
            best_pos = -1; best_delta = 0
            # Test inserting c at pos b in list without a
            for b in range(L):
                if b == a: continue
                # After popping a, index b is between prev and nxt
                if b < a:
                    pb = ORIG if b == 0 else p[b - 1]
                    nb_ = p[b]
                else:
                    pb = p[b]
                    nb_ = end_target if (b + 1 == L and end_target is not None) else (p[b + 1] if b + 1 < L else None)
                ins_cost = Dmat[pb][c] + (Dmat[c][nb_] if nb_ is not None else 0) - (Dmat[pb][nb_] if nb_ is not None else 0)
                delta = ins_cost - rem_gain
                if delta < best_delta:
                    best_delta = delta; best_pos = b
            if best_pos != -1:
                p.pop(a)
                p.insert(best_pos, c)
                imp = True
                break
    return p

# Constructive radial-greedy: grow 32 paths SIMULTANEOUSLY outward from (0,0)!
# At each step, pick the drone with smallest current move-count + 2*cells, and extend it to its nearest unvisited cell!
def grow_32_radial(alpha_r=0.0):
    unvis = set(range(NR))
    paths = [[] for _ in range(32)]
    cur = [ORIG] * 32
    cost = [0] * 32  # total moves + 2*cells
    while unvis:
        # Pick drone with smallest cost
        i = min(range(32), key=lambda k: (cost[k], len(paths[k])))
        c0 = cur[i]
        # Nearest unvisited cell (tie-break by smaller distance to origin or larger)
        nxt = min(unvis, key=lambda c: (Dmat[c0][c] + alpha_r * Dmat[ORIG][c], Dmat[ORIG][c]))
        cost[i] += Dmat[c0][nxt] + 2
        cur[i] = nxt
        paths[i].append(nxt)
        unvis.remove(nxt)
    for i in range(32):
        polish_path(paths[i])
    return paths

print("=== CONSTRUCTIVE SIMULTANEOUS RADIAL GROWTH (plant_only) ===")
for alpha in (-0.3, -0.1, 0.0, 0.1, 0.25):
    ps = grow_32_radial(alpha)
    pls = [path_len(p) for p in ps]
    pres = [Dmat[ORIG][p[0]] for p in ps]
    pmvs = [pls[i] - pres[i] for i in range(32)]
    rems = [pls[i] + 2 * len(p) for i, p in enumerate(ps)]
    # Exact continuous Kraft makespan
    m = max(rems)
    kmk = m + math.log2(sum(2.0 ** (r - m) for r in rems))
    print(f"  alpha={alpha:+.2f}: pre={sum(pres):3d} plt_mv={sum(pmvs):4d} TOTAL={sum(pls):4d} (avg {sum(pls)/32:.1f}) | max_rem={m} kraft_mk={kmk:.2f} ({kmk*DT_ACT:.3f}s) | n=[{min(len(p) for p in ps)}..{max(len(p) for p in ps)}]")

# Now polish the best radial growth with pure steepest-descent + low-temp SA on (pre + plt_mv) & Kraft makespan!
ps = grow_32_radial(0.0)
def improve_plant_only(paths, iters=150000, seed=1):
    rng = random.Random(seed)
    paths = [list(p) for p in paths]
    plens = [path_len(p) for p in paths]
    rems = [plens[i] + 2 * len(paths[i]) for i in range(32)]
    loc = [None] * NR
    for i, p in enumerate(paths):
        for k, c in enumerate(p): loc[c] = (i, k)
    knn = [sorted(range(NR), key=lambda j: Dmat[idx][j])[1:10] for idx in range(NR)]

    def obj(rs, pls):
        m = max(rs)
        km = m + math.log2(sum(2.0 ** min(30.0, r - m) for r in rs))
        return km + 0.01 * sum(pls)

    cur_o = obj(rems, plens)
    best_o = cur_o
    best_p = [list(p) for p in paths]
    T0, T1 = 0.12, 0.002
    for it in range(iters):
        temp = T0 * ((T1 / T0) ** (it / iters))
        mv = rng.random()
        if mv < 0.30:
            # 2-opt
            i = rng.randrange(32); p = paths[i]; L = len(p)
            if L < 2: continue
            a = rng.randrange(L - 1); b = rng.randrange(a + 1, L)
            pa = ORIG if a == 0 else p[a - 1]
            od = Dmat[pa][p[a]] + (Dmat[p[b]][p[b + 1]] if b + 1 < L else 0)
            nd = Dmat[pa][p[b]] + (Dmat[p[a]][p[b + 1]] if b + 1 < L else 0)
            if nd > od + 3: continue
            ol = plens[i]; or_ = rems[i]
            p[a:b + 1] = p[a:b + 1][::-1]
            plens[i] = ol - od + nd; rems[i] = plens[i] + 2 * L
            no = obj(rems, plens)
            if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                cur_o = no
                for k in range(a, b + 1): loc[p[k]] = (i, k)
                if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]
            else:
                p[a:b + 1] = p[a:b + 1][::-1]; plens[i] = ol; rems[i] = or_
        elif mv < 0.75:
            # Relocate 1 cell from drone i to best position in neighbor drone j
            i = rng.choice(sorted(range(32), key=lambda x: -rems[x])[:10]) if rng.random() < 0.6 else rng.randrange(32)
            pi = paths[i]
            if len(pi) <= 10: continue
            ki = rng.randrange(len(pi)); c = pi[ki]
            nb_c = rng.choice(knn[c]); j, kj = loc[nb_c]
            if j == i or len(paths[j]) >= 34: continue
            pj = paths[j]
            # Delta for removing c from pi
            pri = ORIG if ki == 0 else pi[ki - 1]
            nxi = pi[ki + 1] if ki + 1 < len(pi) else None
            di = (Dmat[pri][nxi] if nxi is not None else 0) - Dmat[pri][c] - (Dmat[c][nxi] if nxi is not None else 0)
            # Best insertion in pj near kj (check kj-1..kj+2)
            best_pos = kj; best_dj = 10**9
            for pos in range(max(0, kj - 1), min(len(pj), kj + 2) + 1):
                prj = ORIG if pos == 0 else pj[pos - 1]
                nxj = pj[pos] if pos < len(pj) else None
                dj = Dmat[prj][c] + (Dmat[c][nxj] if nxj is not None else 0) - (Dmat[prj][nxj] if nxj is not None else 0)
                if dj < best_dj: best_dj = dj; best_pos = pos
            if di + best_dj > 3: continue
            oli, olj = plens[i], plens[j]; ori, orj = rems[i], rems[j]
            plens[i] += di; plens[j] += best_dj
            rems[i] = plens[i] + 2 * (len(pi) - 1); rems[j] = plens[j] + 2 * (len(pj) + 1)
            no = obj(rems, plens)
            if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                cur_o = no
                pi.pop(ki); pj.insert(best_pos, c)
                for k in range(ki, len(pi)): loc[pi[k]] = (i, k)
                for k in range(best_pos, len(pj)): loc[pj[k]] = (j, k)
                if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]
            else:
                plens[i], plens[j] = oli, olj; rems[i], rems[j] = ori, orj
        else:
            # 2-opt* (swap suffixes of two neighboring paths)
            c = rng.randrange(NR); i, ki = loc[c]
            nb_c = rng.choice(knn[c]); j, kj = loc[nb_c]
            if i == j: continue
            pi, pj = paths[i], paths[j]
            npi = pi[:ki + 1] + pj[kj + 1:]
            npj = pj[:kj + 1] + pi[ki + 1:]
            if not (10 <= len(npi) <= 34 and 10 <= len(npj) <= 34): continue
            nli, nlj = path_len(npi), path_len(npj)
            if nli + nlj > plens[i] + plens[j] + 4: continue
            oli, olj = plens[i], plens[j]; ori, orj = rems[i], rems[j]
            plens[i], plens[j] = nli, nlj
            rems[i], rems[j] = nli + 2 * len(npi), nlj + 2 * len(npj)
            no = obj(rems, plens)
            if no <= cur_o or rng.random() < math.exp((cur_o - no) / temp):
                cur_o = no
                paths[i], paths[j] = npi, npj
                for k, x in enumerate(npi): loc[x] = (i, k)
                for k, x in enumerate(npj): loc[x] = (j, k)
                if cur_o < best_o: best_o = cur_o; best_p = [list(q) for q in paths]
            else:
                plens[i], plens[j] = oli, olj; rems[i], rems[j] = ori, orj
    for i in range(32): polish_path(best_p[i])
    return best_p

bp = improve_plant_only(ps, iters=200000)
pls = [path_len(p) for p in bp]
pres = [Dmat[ORIG][p[0]] for p in bp]
pmvs = [pls[i] - pres[i] for i in range(32)]
rems = [pls[i] + 2 * len(p) for i, p in enumerate(bp)]
m = max(rems)
kmk = m + math.log2(sum(2.0 ** (r - m) for r in rems))
print(f"\n=== POLISHED PLANT-ONLY LOWER BOUND (200k iters) ===")
print(f"  sum(pre)={sum(pres)} (mean {sum(pres)/32:.1f}), sum(plt_mv)={sum(pmvs)} (mean {sum(pmvs)/32:.1f}), TOTAL pre+plt={sum(pls)} (vs post15 1321, parity LB 826!)")
print(f"  rem range=[{min(rems)}..{max(rems)}], Kraft makespan={kmk:.2f} acts = {kmk*DT_ACT:.3f}s (vs post15 plant_only 3.329s!)")
print(f"  End-cell torus dist distribution of these 32 paths: mean={sum(Dmat[ORIG][p[-1]] for p in bp)/32:.1f}, min={min(Dmat[ORIG][p[-1]] for p in bp)}, max={max(Dmat[ORIG][p[-1]] for p in bp)}")
for i in sorted(range(32), key=lambda k: -rems[k])[:10]:
    p = bp[i]
    print(f"    P{i:2d}: n={len(p):2d} pre={pres[i]:2d} plt_mv={pmvs[i]:2d} tot_mv={pls[i]:2d} rem={rems[i]:2d} | {R_list[p[0]]}(td={pres[i]:2d}) -> {R_list[p[-1]]}(td={Dmat[ORIG][p[-1]]:2d})")
