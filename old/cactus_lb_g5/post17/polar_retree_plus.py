#!/usr/bin/env python3
"""Fast parallel 8-angle Steiner-Kraft launch tree optimizer with optional Round-B pre-travel protection."""
import math, os, re, sys, tempfile
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, '/tmp/g7_dev')
sys.path.insert(0, '/tmp/sa10')
import passes_trace as pt
import boost_b_growth as bb

N = 32

def signed_d(p):
    dx = p[0] if p[0] <= 16 else p[0] - 32
    dy = p[1] if p[1] <= 16 else p[1] - 32
    return dx, dy

def parse_pt_dist(funcs):
    pt_dist = {}
    for w, (_, body) in funcs.items():
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        mx = 0
        for l in body[e_i:rb_i]:
            m = re.search(r'P\.append\(\(([^)]+)\)\)', l)
            if m:
                mx = max(mx, len([x for x in m.group(1).split(',') if x.strip()]))
        pt_dist[w] = mx
    return pt_dist

def _build_one(args):
    tag, head, funcs, tail, start_pos, R_act, order_list, tau_val = args
    st_list = [start_pos[n] for n in order_list]
    rs_list = [R_act[n] for n in order_list]
    n_dr = len(order_list)
    ref = max(rs_list)
    tau = float(tau_val)

    @lru_cache(None)
    def cands(i, j):
        pts = {st_list[k] for k in range(i, j)}
        pts.add((0, 0))
        dxs = [signed_d(st_list[k])[0] for k in range(i, j)]
        dys = [signed_d(st_list[k])[1] for k in range(i, j)]
        sx = min(dxs) if all(x >= 0 for x in dxs) else (max(dxs) if all(x <= 0 for x in dxs) else 0)
        sy = min(dys) if all(y >= 0 for y in dys) else (max(dys) if all(y <= 0 for y in dys) else 0)
        pts.add((sx % N, sy % N))
        if sx != 0: pts.add((sx % N, 0))
        if sy != 0: pts.add((0, sy % N))
        return tuple(pts)

    @lru_cache(None)
    def h(i, j, p):
        if j - i == 1:
            return (math.exp((pt.tdist(p, st_list[i]) + rs_list[i] - ref) / tau), None)
        best = None
        for q in set(cands(i, j)) | {p}:
            dq = pt.tdist(p, q)
            f = math.exp((dq + 1) / tau)
            for m in range(i + 1, j):
                v = f * (h(i, m, q)[0] + h(m, j, q)[0])
                if best is None or v < best[0]:
                    best = (v, (q, m))
        return best

    w0_idx = order_list.index('w0')
    def owner_of(i, j):
        return 'w0' if (i <= w0_idx < j) else order_list[i]

    launch_map = {nm: [] for nm in order_list}
    def walk(i, j, p):
        if j - i == 1:
            launch_map[order_list[i]] += [('M', d) for d in pt.path_moves(p, st_list[i])]
            return
        q, m = h(i, j, p)[1]
        if m <= w0_idx < j:
            child = owner_of(i, m)
            launch_map['w0'] += [('M', d) for d in pt.path_moves(p, q)] + [('S', child)]
            walk(i, m, q); walk(m, j, q)
        else:
            par = owner_of(i, m); child = owner_of(m, j)
            launch_map[par] += [('M', d) for d in pt.path_moves(p, q)] + [('S', child)]
            walk(m, j, q); walk(i, m, q)

    walk(0, n_dr, (0, 0))
    return tag, pt.rebuild_nested(head, funcs, tail, launch_map)

def optimize_launch_tree_plus(src, stats, verify_seeds=128, seed0=1000):
    head, funcs, tail = pt.flatten_launch(src)
    _, start_pos, _ = pt.launch_arrivals(funcs)
    pt_dist = parse_pt_dist(funcs)
    S = stats['summary']
    R_act = {n: S[n]['workA'] / pt.ACT1 for n in funcs}
    sd_act = {n: S[n].get('sdA', 0.04) / pt.ACT1 for n in funcs}
    rb_prot_act = {n: max(0.0, (pt_dist[n] - 3) * 0.65) for n in funcs}

    orders = []
    for k in range(8):
        ang0 = k * math.pi / 4.0
        ol = sorted(funcs, key=lambda s: (math.atan2(signed_d(start_pos[s])[1], signed_d(start_pos[s])[0]) + ang0) % (2 * math.pi))
        orders.append((f'p{k}', ol))

    jobs = []
    for oname, ol in orders:
        for tau in (1.8, 2.5, 3.5):
            R_z = {n: R_act[n] + 0.7 * sd_act[n] for n in funcs}
            jobs.append((f'{oname}_z07_t{tau}', head, funcs, tail, start_pos, R_z, ol, tau))
        for z in (1.1, 1.4):
            R_z = {n: R_act[n] + z * sd_act[n] for n in funcs}
            jobs.append((f'{oname}_z{int(z*10)}_t2.5', head, funcs, tail, start_pos, R_z, ol, 2.5))
        R_rb = {n: R_act[n] + 1.0 * sd_act[n] + rb_prot_act[n] for n in funcs}
        jobs.append((f'{oname}_rb_t2.5', head, funcs, tail, start_pos, R_rb, ol, 2.5))

    with ProcessPoolExecutor() as ex:
        results = list(ex.map(_build_one, jobs))

    cands = []
    seen = {src}
    for tag, cs in results:
        if cs not in seen:
            seen.add(cs)
            cands.append((tag, cs))

    with tempfile.TemporaryDirectory(prefix='polar_p_') as td:
        bp = os.path.join(td, 'base.py')
        open(bp, 'w', newline='\n').write(src)
        paths = [bp]
        cmap = {bp: ('base', src)}
        for tag, cs in cands:
            p = os.path.join(td, f'{tag}.py')
            open(p, 'w', newline='\n').write(cs)
            paths.append(p)
            cmap[p] = (tag, cs)
        print(f'[polar_plus] testing {len(paths)-1} unique trees on {verify_seeds} seeds...', flush=True)
        res, _ = bb.eval_sim(paths, seeds=verify_seeds, seed0=seed0)
        bsc, bfl = res[bp]
        print(f'[polar_plus] base={bsc:.4f}s (fails={bfl})', flush=True)
        best = (bsc, 'base', src)
        ranked = []
        for p in paths[1:]:
            sc, fl = res[p]
            tag, cs = cmap[p]
            if fl == 0:
                ranked.append((sc, tag, cs))
                if sc < best[0] - 0.0003:
                    best = (sc, tag, cs)
        ranked.sort()
        for sc, tag, _ in ranked[:8]:
            print(f'  {tag:20s}: {sc:.4f}s ({(sc-bsc)*1000:+6.1f}ms)', flush=True)
        return best[2], best[1], best[0] - bsc

if __name__ == '__main__':
    inp, outp = sys.argv[1], sys.argv[2]
    src = open(inp).read()
    with tempfile.TemporaryDirectory(prefix='polar_tr_') as td:
        ep, tfiles, sc0, fl0 = pt.run_traces(src, os.path.join(td, 'tr'), seeds=64)
        assert fl0 == 0
        stats = pt.parse_traces(ep, tfiles)
    new_src, tag, delta = optimize_launch_tree_plus(src, stats, verify_seeds=128, seed0=1000)
    open(outp, 'w', newline='\n').write(new_src)
    print(f'Wrote {outp} (picked {tag}, delta={delta*1000:+.1f}ms)', flush=True)
