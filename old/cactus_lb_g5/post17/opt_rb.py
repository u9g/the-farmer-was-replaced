import sys, os, re, glob, math, tempfile, subprocess
import statistics as st

sys.path.insert(0, '/tmp/g7_dev')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/.claude/skills/cactus-diag')
from hungarian import linear_sum_assignment
from cactus_diag import load

N = 32
ACT = 200.0 / 6075.0
DV = {'North': (0, 1), 'East': (1, 0), 'South': (0, -1), 'West': (-1, 0)}
SIM_RS = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/.claude/skills/tfwr-sim/tfwr_sim.rs'
DIAG_RS = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/.claude/skills/cactus-diag/tfwr_diag.rs'

def _ind(l):
    return len(l) - len(l.lstrip('\t'))

def _block_end(lines, i, k):
    j = i + 1
    while j < len(lines):
        if lines[j].strip() != '' and _ind(lines[j]) <= k:
            break
        j += 1
    return j

def tdist(a, b):
    dx = abs(a[0] - b[0]); dy = abs(a[1] - b[1])
    return min(dx, N - dx) + min(dy, N - dy)

def path_moves(a, b, order='xy'):
    dx = (b[0] - a[0]) % N; dy = (b[1] - a[1]) % N
    xs = ['East'] * dx if dx <= 16 else ['West'] * (N - dx)
    ys = ['North'] * dy if dy <= 16 else ['South'] * (N - dy)
    return xs + ys if order == 'xy' else ys + xs

def parse_defs(L):
    defs = {}
    for i, l in enumerate(L):
        m = re.match(r'(\t*)def (w\d+)\(\):$', l)
        if m:
            defs[m.group(2)] = (i, len(m.group(1)))
    return defs

def line_owners(L):
    stack = []
    out = {}
    for i, l in enumerate(L, 1):
        s = l.strip()
        if not s: continue
        d = _ind(l)
        while stack and d <= stack[-1][1]:
            stack.pop()
        m = re.match(r'(\t*)def (w\d+)\(\):$', l)
        if m:
            stack.append((m.group(2), d))
        if stack:
            out[i] = stack[-1][0]
    return out

def collect_rb_stats(entry_path, seeds=64, seed0=1):
    with tempfile.TemporaryDirectory(prefix='sa12_tr_') as td:
        env = os.environ.copy()
        env['CACTUS_TRACE'] = os.path.join(td, 'run')
        cmd = ['cargo', '+nightly', '-Zscript', DIAG_RS, entry_path,
               '--leaderboard', 'cactus', '--seed', str(seed0), '--seeds', str(seeds), '--quiet']
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f'tfwr_diag failed: {r.stderr[-400:]}')

        L = open(entry_path).read().split('\n')
        lown = line_owners(L)
        files = sorted(glob.glob(os.path.join(td, 'run.*.tsv')))
        names = [f'w{i}' for i in range(32)]
        seed_rows = []
        start_map = {}

        for f in files:
            evs, gs = load(f)
            harvs = [e for e in evs if e[2] == 'harvest']
            if len(harvs) < 2:
                continue
            tA = harvs[0][0]; tB = harvs[1][0]
            harv_dr = harvs[0][1]

            d_to_w = {}
            d_lastP = {}; d_doneA = {}; d_last_fix = {}; d_pos_fix = {}
            d_rb_fp = {}; d_rb_end = {}
            for e in evs:
                t, dr, kind, x, y, dd, ticks, loc, extra = e
                if t <= tA + 1e-6:
                    if kind == 'plant' and dr not in d_to_w:
                        ln = int(loc.split(':')[-1])
                        if ln in lown:
                            d_to_w[dr] = lown[ln]
                    if kind == 'plant':
                        d_lastP[dr] = t
                        d_last_fix[dr] = t + ACT
                        d_pos_fix[dr] = (x, y)
                    elif kind == 'harvest':
                        d_doneA[dr] = t
                    elif kind == 'use' and dr in d_lastP and t > d_lastP[dr] + 0.4:
                        if dr not in d_doneA:
                            d_doneA[dr] = t
                    elif kind in ('swap', 'measure') and dr in d_lastP and dr not in d_doneA:
                        d_last_fix[dr] = t + (ACT if kind == 'swap' else 0.001)
                        d_pos_fix[dr] = (x, y)
                else:
                    if kind == 'plant' and dr not in d_rb_fp:
                        d_rb_fp[dr] = t
                        if dr in d_to_w and d_to_w[dr] not in start_map:
                            start_map[d_to_w[dr]] = (x, y)
                    if kind in ('end', 'harvest'):
                        d_rb_end[dr] = t
                    elif kind in ('plant', 'swap', 'use') and dr not in d_rb_end:
                        d_rb_end[dr] = t + ACT

            dr_rec = {}; ch_rec = {}
            for dr, w in d_to_w.items():
                tail_t = d_last_fix.get(dr, d_lastP[dr] + ACT)
                done_a = d_doneA.get(dr, tA)
                G_t = done_a if tail_t < done_a - 0.003 else tail_t
                dr_rec[w] = {
                    'G': G_t,
                    'tail': tail_t,
                    'pos': d_pos_fix[dr],
                    'is_harv': (dr == harv_dr),
                }
                fp = d_rb_fp.get(dr, tA)
                eb = d_rb_end.get(dr, tB)
                ch_rec[w] = {
                    'start': start_map[w],
                    'fp': fp,
                    'done': eb,
                    'dur': eb - fp,
                }
            if len(dr_rec) == 32:
                seed_rows.append({'hA': tA, 'hB': tB, 'dr': dr_rec, 'ch': ch_rec})
        return {'names': names, 'start_map': start_map, 'seeds': seed_rows}


def apply_reassign_c216(src, start_map, asg, order='xy'):
    L = src.split('\n')
    defs = parse_defs(L)

    def body_lines(n):
        i, d = defs[n]
        b = d + 1
        res = []
        j = i + 1
        while j < len(L):
            l = L[j]
            if l.strip() == '': j += 1; continue
            if _ind(l) < b: break
            if _ind(l) == b: res.append(j)
            j += 1
        return b, res

    info = {}
    for n in defs:
        b, bl = body_lines(n)
        E = [j for j in bl if L[j].strip().startswith('e = tl + ')]
        W = [j for j in bl if L[j].strip() == 'while num_items(Items.Cactus) <= 0:']
        if not W:
            continue
        W_first = W[0]
        W_last = W[-1]
        W_end = _block_end(L, W_last, b)
        wus = [j for j in bl if L[j].strip().startswith('wuT = tl + ') and j < W_first]
        sw = wus[-1]
        last_stmt = bl[-1]
        F_end = _block_end(L, last_stmt, b)
        if E:
            e = E[0]
            c0 = e - 1 if L[e - 1].strip() == 'c = cur' else e
            e_line = L[e].strip()
        else:
            e = None
            c0 = sw
            e_line = 'e = tl + 0.9345'
        info[n] = dict(b=b, ptstart=c0, e=e, e_line=e_line, sw=sw, W_first=W_first, W_end=W_end, F_end=F_end)

    def branches(n):
        I = info[n]
        if I['e'] is None:
            return {None: []}
        seg = L[I['ptstart']:I['sw']]
        br = {}; cur = None; b = I['b']
        for l in seg:
            s = l.strip()
            m = re.match(r'(?:el)?if c == (\d+):', s)
            if m and _ind(l) == b:
                cur = int(m.group(1)); br[cur] = []; continue
            m = re.match(r'move\((\w+)\)', s)
            if m:
                br.setdefault(cur, []).append(m.group(1))
        return br

    def endpos(n):
        S0 = start_map[n]
        res = {}
        for c, mv in branches(n).items():
            x, y = S0
            for d in mv:
                x -= DV[d][0]; y -= DV[d][1]
            res[c] = (x % N, y % N)
        return res

    def nested(mv, t):
        if not mv:
            return []
        out = []
        def rec(i, lv):
            out.append('\t' * lv + 'if get_time() < e:')
            out.append('\t' * (lv + 1) + 'move(%s)' % mv[i])
            if i + 1 < len(mv):
                rec(i + 1, lv + 1)
            out.append('\t' * lv + 'else:')
            out.append('\t' * (lv + 1) + 'P.append((%s,))' % ', '.join(mv[i:]))
        rec(0, t)
        return out

    def mkpt(n, target):
        I = info[n]; b = I['b']; ep = endpos(n)
        o = []
        keys = list(ep)
        if keys == [None]:
            mv = path_moves(ep[None], target, order)
            if mv:
                o.append('\t' * b + I['e_line'])
                o.append('\t' * b + 'P = []')
                o += nested(mv, b)
        else:
            o.append('\t' * b + 'c = cur')
            o.append('\t' * b + I['e_line'])
            o.append('\t' * b + 'P = []')
            for i, c in enumerate(sorted(keys)):
                mv = path_moves(ep[c], target, order)
                o.append('\t' * b + ('if' if i == 0 else 'elif') + ' c == %d:' % c)
                nb = nested(mv, b + 1)
                o += nb if nb else ['\t' * (b + 1) + 'pass']
        return o

    rep = []
    for chunk, drone in asg.items():
        if chunk == drone:
            continue
        I = info[drone]; J = info[chunk]
        blk = L[J['W_end']:J['F_end']]
        sh = I['b'] - J['b']
        nb = []
        skip_next = False
        for l in blk:
            if skip_next:
                skip_next = False
                continue
            if l.strip() == 'if wA:':
                skip_next = True
                continue
            if l.strip():
                nl = ('\t' * sh + l) if sh >= 0 else l[-sh:]
                assert not re.match(r'\s*def w\d+', nl) and 'spawn_drone(w' not in nl, nl
                nb.append(nl)
            else:
                nb.append(l)
        rep.append((I['W_end'], I['F_end'], nb))

        newpt = mkpt(drone, start_map[chunk])
        hb_line = I['W_first'] - 1 if L[I['W_first'] - 1].strip() == 'hb = 0' else I['W_first']
        if I['e'] is None:
            if newpt:
                rep.append((I['sw'], I['sw'], newpt))
                rep.append((hb_line, hb_line, [
                    '\t' * I['b'] + 'for q in P:',
                    '\t' * (I['b'] + 1) + 'for d in q:',
                    '\t' * (I['b'] + 2) + 'move(d)',
                ]))
        else:
            rep.append((I['ptstart'], I['sw'], newpt))
            if not newpt:
                for k in range(I['sw'], I['W_first']):
                    if L[k].strip() == 'for q in P:':
                        rep.append((k, k + 3, []))
                        break

    rep.sort(key=lambda r: (-r[0], -r[1]))
    for a, b, nb in rep:
        L[a:b] = nb
    return '\n'.join(L)


def eval_sim_batch(paths, seeds=128, seed0=1000):
    cmd = ['cargo', '+nightly', '-Zscript', SIM_RS] + paths + [
        '--leaderboard', 'cactus', '--seed', str(seed0), '--seeds', str(seeds), '--brief'
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout + '\n' + r.stderr
    res = {}
    for p in paths:
        m = re.search(r'score \d+:\d+\.\d+ \((\d+\.\d+)s\).*?' + re.escape(p), out)
        fail = len(re.findall(r'FAILED.*?' + re.escape(p), out))
        if m:
            res[p] = (float(m.group(1)), fail)
        else:
            res[p] = (999.0, 999)
    return res, out


def minimax_local_search(pred_mat, lat_mean, init_perm, lat_w=0.0005):
    """Direct 2-swap + 3-cycle local search minimizing E_s[max_k pred_mat[perm[k]][k][s]] + lat_w * sum(lat_mean)!
    perm[k] = drone index d assigned to chunk k (perm[0] == 0 fixed for w0).
    """
    NS = len(pred_mat[0][0])
    perm = list(init_perm)

    def score(pm):
        tot = 0.0
        for s in range(NS):
            mx = 0.0
            for k in range(32):
                v = pred_mat[pm[k]][k][s]
                if v > mx: mx = v
            tot += mx
        lat_s = sum(lat_mean[pm[k]][k] for k in range(32))
        return tot / NS + lat_w * lat_s

    cur = score(perm)
    for _ in range(100):
        best_v = cur - 1e-7
        best_mv = None
        # All 2-swaps on k1, k2 in 1..31
        for k1 in range(1, 32):
            for k2 in range(k1 + 1, 32):
                perm[k1], perm[k2] = perm[k2], perm[k1]
                v = score(perm)
                if v < best_v:
                    best_v = v; best_mv = ('2', k1, k2)
                perm[k1], perm[k2] = perm[k2], perm[k1]
        if best_mv:
            _, k1, k2 = best_mv
            perm[k1], perm[k2] = perm[k2], perm[k1]
            cur = best_v
            continue
        # Check targeted 3-cycles involving any chunk that is ever top-3 bottleneck!
        crit_k = set()
        for s in range(NS):
            top3 = sorted(range(1, 32), key=lambda k: -pred_mat[perm[k]][k][s])[:3]
            crit_k.update(top3)
        for k1 in crit_k:
            for k2 in range(1, 32):
                if k2 == k1: continue
                for k3 in range(k2 + 1, 32):
                    if k3 == k1: continue
                    # Two orientations of 3-cycle
                    a, b, c = perm[k1], perm[k2], perm[k3]
                    perm[k1], perm[k2], perm[k3] = b, c, a
                    v = score(perm)
                    if v < best_v: best_v = v; best_mv = ('3a', k1, k2, k3)
                    perm[k1], perm[k2], perm[k3] = c, a, b
                    v = score(perm)
                    if v < best_v: best_v = v; best_mv = ('3b', k1, k2, k3)
                    perm[k1], perm[k2], perm[k3] = a, b, c
        if best_mv:
            kind, k1, k2, k3 = best_mv
            a, b, c = perm[k1], perm[k2], perm[k3]
            if kind == '3a': perm[k1], perm[k2], perm[k3] = b, c, a
            else: perm[k1], perm[k2], perm[k3] = c, a, b
            cur = best_v
        else:
            break
    return perm, cur


def optimize_rb_reassign(in_path, out_path, trace_seeds=64, verify_seeds=128, seed0=1000):
    stats = collect_rb_stats(in_path, seeds=trace_seeds, seed0=1)
    seeds = stats['seeds']
    NS = len(seeds)
    names = stats['names']
    start_map = stats['start_map']
    src = open(in_path).read()

    def arrival(dr, dist):
        e = dr['G'] - 0.0331
        t = dr['tail']
        n1 = 0
        while n1 < dist and t < e:
            t += ACT
            n1 += 1
        s = max(dr['G'], t)
        return s + ACT + (dist - n1) * ACT

    # pred_mat[di][ki][s] = max(0, arr - hA) + durB[ki][s]
    pred_mat = [[[0.0] * NS for _ in range(32)] for _ in range(32)]
    lat_mean = [[0.0] * 32 for _ in range(32)]
    EXP025 = [[0.0] * 32 for _ in range(32)]
    EXP04 = [[0.0] * 32 for _ in range(32)]
    EXP06 = [[0.0] * 32 for _ in range(32)]
    SQ = [[0.0] * 32 for _ in range(32)]

    REFB = [max(r['ch'][j]['done'] - r['hA'] for j in names) for r in seeds]

    for di, d in enumerate(names):
        for ki, k in enumerate(names):
            e025 = e04 = e06 = ls = lsq = 0.0
            for si, r in enumerate(seeds):
                dist = tdist(r['dr'][d]['pos'], r['ch'][k]['start'])
                arr_t = arrival(r['dr'][d], dist)
                lag = max(0.0, arr_t - r['hA'])
                pred = lag + r['ch'][k]['dur']
                pred_mat[di][ki][si] = pred
                ls += lag; lsq += lag * lag
                diff = pred - REFB[si]
                e025 += math.exp(min(30.0, diff / 0.025))
                e04 += math.exp(min(30.0, diff / 0.04))
                e06 += math.exp(min(30.0, diff / 0.06))
            lat_mean[di][ki] = ls / NS
            SQ[di][ki] = lsq / NS
            EXP025[di][ki] = e025 / NS
            EXP04[di][ki] = e04 / NS
            EXP06[di][ki] = e06 / NS

    def solve_hung(mat):
        C = [list(row) for row in mat]
        for j in range(1, 32):
            C[0][j] += 1000.0
            C[j][0] += 1000.0
        rows, cols = linear_sum_assignment(C)
        perm = [0] * 32
        for di, ki in zip(rows, cols):
            perm[ki] = di
        return perm

    cands_perm = {}
    for nm, mat in [
        ('exp025', EXP025),
        ('exp04', EXP04),
        ('exp06', EXP06),
        ('sum', lat_mean),
        ('sq', SQ),
        ('e25_lat', [[EXP025[d][k] + 2.0 * lat_mean[d][k] for k in range(32)] for d in range(32)]),
    ]:
        p = solve_hung(mat)
        cands_perm[nm] = p

    # Direct minimax local search from identity, exp025, sum, and sq!
    for base_nm, init_p in [('mm_id', list(range(32))), ('mm_e25', cands_perm['exp025']), ('mm_sum', cands_perm['sum'])]:
        for lw in (0.0002, 0.002):
            p, sc = minimax_local_search(pred_mat, lat_mean, init_p, lat_w=lw)
            cands_perm[f'{base_nm}_{int(lw*10000)}'] = p

    seen = {}
    for nm, perm in cands_perm.items():
        asg = {names[k]: names[perm[k]] for k in range(32)}
        key = tuple(perm)
        if key != tuple(range(32)) and key not in seen:
            seen[key] = (nm, asg)

    with tempfile.TemporaryDirectory(prefix='sa12_rb_') as td:
        base_p = os.path.join(td, 'base.py')
        open(base_p, 'w').write(src)
        paths = [base_p]
        cmap = {}
        for idx, (key, (nm, asg)) in enumerate(seen.items()):
            cand_src = apply_reassign_c216(src, start_map, asg)
            p = os.path.join(td, f'c_{idx}_{nm}.py')
            open(p, 'w').write(cand_src)
            paths.append(p)
            cmap[p] = (nm, asg, cand_src)

        res, _ = eval_sim_batch(paths, seeds=verify_seeds, seed0=seed0)
        b_sc, b_fl = res[base_p]
        print(f"RB reassign ({NS} tr seeds) base={b_sc:.4f}s (fail={b_fl}) | testing {len(paths)-1} unique assignments:")
        best_sc = b_sc; best = ('base', {}, src)
        for p in paths[1:]:
            nm, asg, csrc = cmap[p]
            sc, fl = res[p]
            moved = sum(1 for k, v in asg.items() if k != v)
            print(f"  {nm:12s}: {sc:.4f}s ({(sc-b_sc)*1000:+.1f}ms, fail={fl}, moved={moved})")
            if fl == 0 and sc < best_sc - 0.0003:
                best_sc = sc; best = (nm, asg, csrc)
        open(out_path, 'w').write(best[2])
        print(f"Winner: {best[0]} -> {best_sc:.4f}s (saved {out_path})")
        return best_sc, best[0]

if __name__ == '__main__':
    optimize_rb_reassign(sys.argv[1], sys.argv[2], trace_seeds=int(sys.argv[3]) if len(sys.argv) > 3 else 64)
