#!/usr/bin/env python3
"""Driver for opt_v8.c (exact independent KDE-CDF integral + xcasw_s 50ms modeling + Round-B cascade)."""
import os, sys, json, time, subprocess
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, '/tmp/sa12')
import run_v7

def run_one(cfg):
    name, in_txt, iters, seed, T0, T1, max_wat, wB, avg_w, mv_w, split_w, wat_cost = cfg
    out_txt = f'/tmp/sa12/{name}_sol.txt'
    t0 = time.time()
    r = subprocess.run(['/tmp/sa12/opt_v8', in_txt, out_txt, str(iters), str(seed),
                        str(T0), str(T1), str(max_wat), str(wB), str(avg_w), str(mv_w), str(split_w), str(wat_cost)],
                       capture_output=True, text=True, check=True)
    return name, out_txt, time.time() - t0, r.stdout.strip()

if __name__ == '__main__':
    entry = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sa12/v5_d_final.py'
    sol_j = sys.argv[2] if len(sys.argv) > 2 else '/tmp/sa12/v5_d.json'
    emp_j = sys.argv[3] if len(sys.argv) > 3 else '/tmp/sa12/v7_emp128.json'
    prefix = sys.argv[4] if len(sys.argv) > 4 else 'v8'

    in_co = f'/tmp/sa12/{prefix}_in_co.txt'
    in_cl = f'/tmp/sa12/{prefix}_in_cl.txt'
    base = run_v7.export_input(entry, sol_j, emp_j, in_co, bias_mode='const')
    run_v7.export_input(entry, sol_j, emp_j, in_cl, bias_mode='clamped')

    # Note: keep T0 cool (0.00035..0.00050) + strong avg_w (0.10..0.16) + mv_w (0.00022..0.00030) so pmv stays <= 905!
    cfgs = [
        (f'{prefix}_0', in_co, 1000000, 101, 0.00040, 0.000002, 14, 1.00, 0.12, 0.00024, 0.0012, 0.0003),
        (f'{prefix}_1', in_co, 1000000, 202, 0.00045, 0.000002, 16, 1.00, 0.10, 0.00022, 0.0015, 0.0002),
        (f'{prefix}_2', in_co, 1000000, 303, 0.00040, 0.000002, 16, 1.25, 0.12, 0.00026, 0.0015, 0.0002),
        (f'{prefix}_3', in_co, 1000000, 404, 0.00035, 0.000002, 15, 1.00, 0.15, 0.00028, 0.0012, 0.0002),
        (f'{prefix}_4', in_cl, 1000000, 505, 0.00040, 0.000002, 15, 1.00, 0.12, 0.00024, 0.0012, 0.0003),
        (f'{prefix}_5', in_cl, 1000000, 606, 0.00045, 0.000002, 16, 1.20, 0.10, 0.00024, 0.0015, 0.0002),
        (f'{prefix}_6', in_co, 1000000, 707, 0.00050, 0.000002, 12, 1.10, 0.14, 0.00026, 0.0018, 0.0003),
        (f'{prefix}_7', in_co, 1000000, 808, 0.00040, 0.000002, 17, 1.00, 0.12, 0.00024, 0.0015, 0.0001),
    ]
    with ProcessPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(run_one, cfgs))
    for name, out_txt, dt, msg in res:
        print(f"[{name} {dt:.1f}s] {msg}")
        paths, ra_wat = run_v7.load_sol_txt(out_txt)
        json.dump({'p_by_ti': {str(ti): paths[ti] for ti in range(32)}, 'ra_wat': ra_wat},
                  open(f'/tmp/sa12/{name}.json', 'w'))
        run_v7.compile_onto_entry_rb(paths, ra_wat, entry, f'/tmp/sa12/{name}.py', base_data=base, verbose=True)
