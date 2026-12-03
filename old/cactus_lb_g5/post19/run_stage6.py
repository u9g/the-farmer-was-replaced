#!/usr/bin/env python3
"""Stage 6: Cool 8x5M opt_v8_s3 refinement on s5_best_raw's p0_rb_t2.5 Steiner trunk + post18 + polar + surgical wat!"""
import os, sys, json, time, tempfile, subprocess
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, '/tmp/sa14')
sys.path.insert(0, 'old/cactus_lb_g5/post17')
sys.path.insert(0, '/tmp/g7_dev')

import sa14_core as sc
import polar_retree_plus as prp
import apply_post18 as p18
import passes_trace as pt

base = sc.parse_base(sc.BASE_ENTRY)
s5_raw = '/tmp/sa14/s5_best_raw.py'
s5_p18 = '/tmp/sa14/ms_m8.py'
sol5 = json.load(open('/tmp/sa14/s5_best.json'))
paths5 = [list(sol5['p_by_ti'][str(ti)]) for ti in range(32)]
wat5 = [1 if sol5['ra_wat'].get(str(ti), 0) else 0 for ti in range(32)]

# 1. Extract fresh 128-seed post-post18 empirical stats from ms_m8.py!
emp6_path = '/tmp/sa14/s6_emp128.json'
emp6 = sc.extract_emp_stats(s5_p18, paths5, base, emp6_path, seeds=128)

in_co = '/tmp/sa14/s6_in_co.txt'
in_cl = '/tmp/sa14/s6_in_cl.txt'
sc.export_v8_input(s5_raw, paths5, emp6_path, in_co, base, mode='steiner', bias_mode='const', init_wat=wat5)
sc.export_v8_input(s5_raw, paths5, emp6_path, in_cl, base, mode='steiner', bias_mode='clamped', init_wat=wat5)

def run_v8_s3(cfg):
    name, in_txt, iters, seed, T0, T1, max_wat, wB, avg_w, mv_w, split_w, wat_cost = cfg
    out_txt = f'/tmp/sa14/{name}_sol.txt'
    t0 = time.time()
    r = subprocess.run(['/tmp/sa14/opt_v8_s3', in_txt, out_txt, str(iters), str(seed),
                        str(T0), str(T1), str(max_wat), str(wB), str(avg_w), str(mv_w), str(split_w), str(wat_cost)],
                       capture_output=True, text=True, check=True)
    return name, out_txt, time.time() - t0, r.stdout.strip()

cfgs = [
    ('s6_0', in_co, 5000000, 101, 0.00030, 0.000001, 10, 1.20, 0.12, 0.00022, 0.0012, 0.0000),
    ('s6_1', in_co, 5000000, 202, 0.00035, 0.000001, 12, 1.35, 0.10, 0.00022, 0.0012, 0.0000),
    ('s6_2', in_co, 5000000, 303, 0.00040, 0.000001, 12, 1.50, 0.12, 0.00020, 0.0015, 0.0000),
    ('s6_3', in_co, 5000000, 404, 0.00025, 0.000001, 10, 1.15, 0.14, 0.00024, 0.0012, 0.0000),
    ('s6_4', in_cl, 5000000, 505, 0.00030, 0.000001, 11, 1.25, 0.12, 0.00022, 0.0012, 0.0000),
    ('s6_5', in_cl, 5000000, 606, 0.00040, 0.000001, 13, 1.40, 0.10, 0.00020, 0.0015, 0.0000),
    ('s6_6', in_co, 5000000, 707, 0.00045, 0.000001, 11, 1.30, 0.10, 0.00022, 0.0012, 0.0000),
    ('s6_7', in_cl, 5000000, 808, 0.00025, 0.000001, 10, 1.30, 0.14, 0.00024, 0.0012, 0.0000),
]

with ProcessPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(run_v8_s3, cfgs))

cpaths = []
for name, out_txt, dt, msg in res:
    print(f"[{name} {dt:.1f}s] {msg}", flush=True)
    paths, ra_wat = sc.load_sol_txt(out_txt)
    json.dump({'p_by_ti': {str(ti): paths[ti] for ti in range(32)}, 'ra_wat': ra_wat},
              open(f'/tmp/sa14/{name}.json', 'w'))
    p = f'/tmp/sa14/{name}.py'
    sc.compile_onto_entry(paths, ra_wat, s5_raw, p, base, mode='steiner', verbose=True)
    pp = f'/tmp/sa14/{name}_p18.py'
    p18.apply_post18(p, pp, margin_min=8, strip_tail_hb0=False)
    cpaths.append((name, p, pp))

eval_list = ['cactus_lb_entry.py', s5_p18] + [pp for _, _, pp in cpaths]
scores, _ = sc.eval_sim_batch(eval_list, seeds=256, seed0=1000)
p18_sc = scores['cactus_lb_entry.py'][0]
print(f"\n=== Stage 6 (256 seeds) vs HEAD(post18)={p18_sc:.4f}s (ms_m8={scores[s5_p18][0]:.4f}s) ===", flush=True)
ranked = sorted(cpaths, key=lambda x: scores[x[2]][0])
for name, p, pp in ranked:
    s, fl = scores[pp]
    print(f"  {name:8s}: {s:.4f}s ({(s-p18_sc)*1000:+.1f}ms vs post18, fail={fl})", flush=True)

# If top Stage 6 beat ms_m8 (or is close), also run polar_retree_plus on top-2 Stage 6 candidates!
top2 = ranked[:2]
best_final = (scores[s5_p18][0], 'ms_m8', s5_raw, s5_p18, '/tmp/sa14/s5_best.json')
for name, p, pp in top2:
    if scores[pp][1] == 0 and scores[pp][0] < best_final[0]:
        best_final = (scores[pp][0], name, p, pp, f'/tmp/sa14/{name}.json')
    # Try polar_retree_plus on p
    src = open(p).read()
    with tempfile.TemporaryDirectory(prefix='sa14_pt6_') as td:
        ep, tfiles, sc0, fl0 = pt.run_traces(src, os.path.join(td, 'tr'), seeds=64)
        assert fl0 == 0
        stats = pt.parse_traces(ep, tfiles)
    new_src, ptag, pdelta = prp.optimize_launch_tree_plus(src, stats, verify_seeds=128, seed0=1000)
    po = f'/tmp/sa14/{name}_p.py'
    open(po, 'w', newline='\n').write(new_src)
    ppo = f'/tmp/sa14/{name}_p_p18.py'
    p18.apply_post18(po, ppo, margin_min=8, strip_tail_hb0=False)
    r2, _ = sc.eval_sim_batch([best_final[3], ppo], seeds=256, seed0=1000)
    print(f"[{name}_p] polar={ptag} -> 256-seed={r2[ppo][0]:.4f}s (fail={r2[ppo][1]}) vs best={r2[best_final[3]][0]:.4f}s", flush=True)
    if r2[ppo][1] == 0 and r2[ppo][0] < best_final[0]:
        best_final = (r2[ppo][0], f'{name}_p', po, ppo, f'/tmp/sa14/{name}.json')

print(f"\n>>> STAGE 6 CHAMPION: {best_final[1]} ({best_final[0]:.4f}s on 256 seeds) -> {best_final[3]} <<<", flush=True)
open('/tmp/sa14/champion_raw.py', 'w').write(open(best_final[2]).read())
open('/tmp/sa14/champion.py', 'w').write(open(best_final[3]).read())
open('/tmp/sa14/champion.json', 'w').write(open(best_final[4]).read())
