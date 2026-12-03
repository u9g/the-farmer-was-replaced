#!/usr/bin/env python3
"""Exact Round-B perm[32] polish (2-swaps & 3-cycles) evaluated directly in tfwr_sim on w6_12 and w6_00_prp!"""
import os, sys, json, time, subprocess
sys.path.insert(0, '/tmp/sa15')
sys.path.insert(0, 'old/cactus_lb_g5/post17')
sys.path.insert(0, '/tmp/g7_dev')
import sa14_core as sc
import passes_trace as pt
import run_v15_wave2 as rv15b
import run_v16_wave4 as rv16
import run_v16_wave6 as rv16_6

BASE_ENTRY = '/tmp/sa14/g1826_rb_c256.py'

def tdist(a, b):
    dx = abs(a[0] - b[0]); dy = abs(a[1] - b[1])
    return min(dx, 32 - dx) + min(dy, 32 - dy)

def eval_perm_model(perm, holA, D_rb, rb_mean, rb_sd, doneA_mean, hA_mean):
    """Score a Round-B perm by expected max(doneB) approx + lag penalty."""
    import math
    # Approximate E[max_i (lag_i + rb_i)] over a fine grid
    pts = [D_rb[ti][perm[ti]] for ti in range(32)]
    DT = 200.0 / 6075.0
    # Normal approx per drone (mixture of harv vs non-harv)
    mu = []; sd = []; ph = []; lag_h = []; lag_nh = []
    for ti in range(32):
        ci = perm[ti]
        pt_s = pts[ti] * DT
        lh = 0.033 + pt_s
        # overflow for non-harv
        slack = max(0.0, hA_mean - doneA_mean[ti])
        lnh = max(0.0, pt_s - slack) * 0.7 + 0.012
        ph.append(holA[ti])
        lag_h.append(lh); lag_nh.append(lnh)
        mu.append(rb_mean[ci]); sd.append(max(0.020, rb_sd[ci]))
    E = 2.40
    dt = 0.005
    for k in range(80):
        t = 2.40 + (k + 0.5) * dt
        prod = 1.0
        for ti in range(32):
            z1 = (t - mu[ti] - lag_nh[ti]) / (sd[ti] * 1.41421356)
            z2 = (t - mu[ti] - lag_h[ti]) / (sd[ti] * 1.41421356)
            f1 = 0.5 * (1.0 + math.erf(z1))
            f2 = 0.5 * (1.0 + math.erf(z2))
            f = (1.0 - ph[ti]) * f1 + ph[ti] * f2
            prod *= f
        E += (1.0 - prod) * dt
    return E + 0.00010 * sum(pts)

def polish_perm_on_candidate(tag, sol_json, emp_json, base_raw, prewat_cells, out_fin, out_sol, rounds=3):
    base = sc.parse_base(BASE_ENTRY)
    R_list = base[3]
    ext_tables = rv15b.build_ext_early_tables(base, step_thresh=10)
    sol = json.load(open(sol_json))
    emp = json.load(open(emp_json))
    paths = [sol['p_by_ti'][str(ti)] for ti in range(32)]
    ra_wat = {int(k): v for k, v in sol['ra_wat'].items()}
    rev_flags = sol['rev']
    cur_perm = list(sol['perm'])

    D_rb = emp['D_rb_fwd']
    rb_dur = emp['rb_dur']
    rb_mean = [sum(x) / len(x) for x in rb_dur]
    rb_sd = [(sum((v - m) ** 2 for v in x) / len(x)) ** 0.5 for x, m in zip(rb_dur, rb_mean)]
    # Approximate holA from emp_doneA
    NS = len(emp['raw_tail'][0])
    # Compute doneA proxy from emp['emp_doneA'] if present, else lp + raw_tail
    if 'emp_doneA' in emp:
        doneA = emp['emp_doneA']
    else:
        doneA = [[emp['raw_tail'][ti][s] + 2.85 for s in range(NS)] for ti in range(32)]
    holA = [0.0] * 32
    hA_list = []
    for s in range(NS):
        mx = -1.0; mi = 0
        for ti in range(32):
            if doneA[ti][s] > mx: mx = doneA[ti][s]; mi = ti
        holA[mi] += 1.0 / NS
        hA_list.append(mx)
    hA_mean = sum(hA_list) / NS
    doneA_mean = [sum(doneA[ti]) / NS for ti in range(32)]

    def build_cand(perm, name):
        rp = f'/tmp/sa15/rbp_{tag}_{name}_raw.py'
        fp0 = f'/tmp/sa15/rbp_{tag}_{name}_pre.py' if prewat_cells else f'/tmp/sa15/rbp_{tag}_{name}_fin.py'
        fp = f'/tmp/sa15/rbp_{tag}_{name}_fin.py'
        rv15b.compile_v15b_full(paths, ra_wat, rev_flags, perm, base_raw,
                                emp['rb_start'], rp, fp0, base, ext_tables,
                                margin_min=12, use_xcas_ud=True, verbose=False)
        if prewat_cells:
            rv16.inject_prewat_cells(fp0, fp, paths, R_list, prewat_cells)
        return fp

    cur_fp = build_cand(cur_perm, 'init')
    sc0, fl0 = sc.eval_sim_batch([cur_fp], seeds=256, seed0=1000)[0][cur_fp]
    print(f"[{tag}] init={sc0:.4f}s (fail={fl0}) | tot_pt={sum(D_rb[ti][cur_perm[ti]] for ti in range(32)):.1f}", flush=True)
    best_sc = sc0; best_fp = cur_fp

    for rd in range(rounds):
        base_m = eval_perm_model(cur_perm, holA, D_rb, rb_mean, rb_sd, doneA_mean, hA_mean)
        # Enumerate ALL 2-swaps (1..31 x 1..31) and rank by model delta!
        swaps = []
        for i in range(1, 32):
            for j in range(i + 1, 32):
                p2 = list(cur_perm); p2[i], p2[j] = p2[j], p2[i]
                # Skip crazy pt jumps (> +10 tiles)
                dpt = (D_rb[i][p2[i]] + D_rb[j][p2[j]]) - (D_rb[i][cur_perm[i]] + D_rb[j][cur_perm[j]])
                if dpt > 6.0: continue
                m2 = eval_perm_model(p2, holA, D_rb, rb_mean, rb_sd, doneA_mean, hA_mean)
                swaps.append((m2 - base_m, f'r{rd}_s_{i}_{j}', p2, dpt))
        # Also sample good 3-cycles involving top HOL / top RB drones!
        hot = sorted(range(1, 32), key=lambda ti: -(holA[ti] * 5 + max(0, rb_mean[cur_perm[ti]] - 2.48) * 10 + D_rb[ti][cur_perm[ti]] * 0.1))[:12]
        for i in hot:
            for j in range(1, 32):
                if j == i: continue
                if D_rb[i][cur_perm[j]] - D_rb[i][cur_perm[i]] > 4.0: continue
                for k in range(1, 32):
                    if k == i or k == j: continue
                    dpt = (D_rb[i][cur_perm[j]] + D_rb[j][cur_perm[k]] + D_rb[k][cur_perm[i]]) - (D_rb[i][cur_perm[i]] + D_rb[j][cur_perm[j]] + D_rb[k][cur_perm[k]])
                    if dpt > 5.0: continue
                    p3 = list(cur_perm); p3[i], p3[j], p3[k] = cur_perm[j], cur_perm[k], cur_perm[i]
                    m3 = eval_perm_model(p3, holA, D_rb, rb_mean, rb_sd, doneA_mean, hA_mean)
                    if m3 < base_m - 0.0005:
                        swaps.append((m3 - base_m, f'r{rd}_c_{i}_{j}_{k}', p3, dpt))
        swaps.sort(key=lambda x: x[0])
        top_cands = swaps[:18]
        if not top_cands: break
        fps = [best_fp]
        cmap = {}
        for md, nm, pm, dpt in top_cands:
            fp = build_cand(pm, nm)
            fps.append(fp); cmap[fp] = (md, nm, pm, dpt)
        res, _ = sc.eval_sim_batch(fps, seeds=128, seed0=1000)
        b128 = res[best_fp][0]
        ranked = sorted([(res[fp][0], res[fp][1], fp, cmap[fp]) for fp in fps[1:]], key=lambda x: (x[1], x[0]))
        print(f"  [{tag} rd {rd}] base128={b128:.4f}s | top 5:", flush=True)
        for s, fl, fp, (md, nm, pm, dpt) in ranked[:5]:
            print(f"    {nm:16s}: {s:.4f}s ({(s-b128)*1000:+5.1f}ms, fail={fl}, dpt={dpt:+.1f}, md={md*1000:+.2f}ms)", flush=True)
        # Verify top 3 on 256 seeds!
        vfps = [best_fp] + [x[2] for x in ranked[:3] if x[1] == 0]
        vres, _ = sc.eval_sim_batch(vfps, seeds=256, seed0=1000)
        v_best = best_sc; v_pick = None
        for fp in vfps[1:]:
            s256, fl256 = vres[fp]
            if fl256 == 0 and s256 < v_best - 0.0004:
                v_best = s256; v_pick = fp
        if v_pick is None:
            print(f"  [{tag} rd {rd}] no 256-seed improvement, stopping.", flush=True)
            break
        md, nm, pm, dpt = cmap[v_pick]
        print(f"  [{tag} rd {rd}] ACCEPTED {nm}: {best_sc:.4f}s -> {v_best:.4f}s ({(v_best-best_sc)*1000:+.1f}ms on 256 seeds!)", flush=True)
        cur_perm = pm; best_sc = v_best; best_fp = v_pick

    import shutil
    shutil.copy(best_fp, out_fin)
    sol2 = dict(sol); sol2['perm'] = cur_perm
    json.dump(sol2, open(out_sol, 'w'))
    print(f"[{tag}] DONE -> {out_fin} ({best_sc:.4f}s on 256 seeds)", flush=True)

if __name__ == '__main__':
    # 1. Polish Round-B perm on w6_12_fin (6.712s)!
    # Use w5_08_emp256.json (which matches base_prp13_raw.py 1-to-1!)
    polish_perm_on_candidate(
        'w612', '/tmp/sa15/w6_12.json', '/tmp/sa15/w5_08_emp256.json',
        '/tmp/sa15/base_prp13_raw.py', {},
        '/tmp/sa15/w6_12_rbp_fin.py', '/tmp/sa15/w6_12_rbp.json', rounds=3
    )
    # 2. Polish Round-B perm on w6_00_prp (6.716s T4, -26.2ms zero-lag oracle!!)!
    # First copy p2_z07_t3.5 launch tree from w6_00_prp onto base_prp13_t4_raw!
    import run_v16_wave5 as rv16_5
    rv16_5.copy_launch_tree('/tmp/sa15/w6_00_prp.py', '/tmp/sa15/base_prp13_t4_raw.py', '/tmp/sa15/base_w600p_t4_raw.py')
    polish_perm_on_candidate(
        'w600p', '/tmp/sa15/w6_00.json', '/tmp/sa15/w508_t4_emp256.json',
        '/tmp/sa15/base_w600p_t4_raw.py', rv16_6.TOP4_PREWAT,
        '/tmp/sa15/w6_00_rbp_fin.py', '/tmp/sa15/w6_00_rbp.json', rounds=3
    )
