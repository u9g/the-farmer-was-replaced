#!/usr/bin/env python3
"""Wave 6: 16-chain opt_v16b starting from 6.720s w5_08 (Round A 4.0306s!):
  - 8 chains of TOP4_PREWAT (ONLY 4 cells, 10 tanks -> w9, w10(chunk11), w6, w7! Leaves 48 tanks for Round A!)
  - 4 chains of TOP5_PREWAT (TOP4 + w4 = 6 cells, 16 tanks!)
  - 4 chains of pure NP pushing Round A straight toward 4.00-4.01s!"""
import os, re, sys, json, time, subprocess
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, '/tmp/sa15')
sys.path.insert(0, 'old/cactus_lb_g5/post17')
sys.path.insert(0, '/tmp/g7_dev')
import sa14_core as sc
import passes_trace as pt
import run_v15_wave1 as rv15
import run_v15_wave2 as rv15b
import run_v16_wave4 as rv16
import run_v16_wave5 as rv16_5

BASE_ENTRY = '/tmp/sa14/g1826_rb_c256.py'

TOP4_PREWAT = {
    (6,21): 2,   # w9 L-2
    (9,16): 2,   # w10 (chunk 11) L-2
    (2,17): 2,   # w6 L-2
    (11,9): 4,   # w7 pkA (L-1,L-2,L-3)
}
TOP5_PREWAT = dict(TOP4_PREWAT)
TOP5_PREWAT.update({(13,3): 4, (13,4): 2})  # + w4 L-1, L-2

TOP4_RB_EDITS = {
    9:  ('fert_l2_prew', '0.1600'),
    10: ('fert_l2_prew', '0.1600'),  # chunk 11 lives in w10 in base_prp13_raw!
    6:  ('fert_l2_prew', '0.1600'),
    7:  ('no_wat_prew',  '0.0988'),
}
TOP5_RB_EDITS = dict(TOP4_RB_EDITS)
TOP5_RB_EDITS[4] = ('no_wat_prew', '0.0988')

if __name__ == '__main__':
    base_np = '/tmp/sa15/base_prp13_raw.py'
    base_t4 = '/tmp/sa15/base_prp13_t4_raw.py'
    base_t5 = '/tmp/sa15/base_prp13_t5_raw.py'
    rv16.apply_rb_edits_only(base_np, base_t4, TOP4_RB_EDITS, dl_clamp=2.52)
    rv16.apply_rb_edits_only(base_np, base_t5, TOP5_RB_EDITS, dl_clamp=2.52)
    print(f"Created {base_t4} and {base_t5}", flush=True)

    # Build ZERO-DOUBLE-COUNT empirical JSONs from w5_08_emp256 (Round A) + combo2_emp256 (Round B for edited chunks!)
    emp_np = json.load(open('/tmp/sa15/w5_08_emp256.json'))
    emp_c2_ref = json.load(open('/tmp/sa15/combo2_emp256.json'))
    sol13 = json.load(open('/tmp/sa15/prp13.json'))
    perm13 = sol13['perm']

    emp_t4 = dict(emp_np)
    emp_t4['rb_dur'] = [emp_c2_ref['rb_dur'][perm13[ti]] if ti in TOP4_RB_EDITS else emp_np['rb_dur'][ti] for ti in range(32)]
    json.dump(emp_t4, open('/tmp/sa15/w508_t4_emp256.json', 'w'))

    emp_t5 = dict(emp_np)
    emp_t5['rb_dur'] = [emp_c2_ref['rb_dur'][perm13[ti]] if ti in TOP5_RB_EDITS else emp_np['rb_dur'][ti] for ti in range(32)]
    json.dump(emp_t5, open('/tmp/sa15/w508_t5_emp256.json', 'w'))

    base = sc.parse_base(BASE_ENTRY)
    R_list = base[3]
    ext_tables = rv15b.build_ext_early_tables(base, step_thresh=10)

    in_t4_cl = '/tmp/sa15/w6_t4_cl.txt'
    in_t4_co = '/tmp/sa15/w6_t4_co.txt'
    in_t5_cl = '/tmp/sa15/w6_t5_cl.txt'
    in_np_cl = '/tmp/sa15/w6_np_cl.txt'
    in_np_co = '/tmp/sa15/w6_np_co.txt'
    _, mb1 = rv16.export_v16_input(base_t4, '/tmp/sa15/w5_08.json', '/tmp/sa15/w508_t4_emp256.json', in_t4_cl, base, ext_tables, TOP4_PREWAT, bias_mode='clamped')
    rv16.export_v16_input(base_t4, '/tmp/sa15/w5_08.json', '/tmp/sa15/w508_t4_emp256.json', in_t4_co, base, ext_tables, TOP4_PREWAT, bias_mode='const')
    rv16.export_v16_input(base_t5, '/tmp/sa15/w5_08.json', '/tmp/sa15/w508_t5_emp256.json', in_t5_cl, base, ext_tables, TOP5_PREWAT, bias_mode='clamped')
    rv16.export_v16_input(base_np, '/tmp/sa15/w5_08.json', '/tmp/sa15/w5_08_emp256.json', in_np_cl, base, ext_tables, {}, bias_mode='clamped')
    rv16.export_v16_input(base_np, '/tmp/sa15/w5_08.json', '/tmp/sa15/w5_08_emp256.json', in_np_co, base, ext_tables, {}, bias_mode='const')
    print(f"Exported Wave-6 inputs (bias={mb1:+.4f}s)", flush=True)

    # Args: [iters, seed, T0, T1, max_tk, wB, avg_w, mv_w, sp_w, tk_c, max_k, rev, perm, pt_w, max_wat_tail]
    # 3M + 3M iters = 6M total (~3.5 min on 16 cores!)
    cfgs = [
        # 8 TOP4_PREWAT chains (ONLY 10 prewat tanks -> max_tk=48 for RA water!)
        ('2stage', 'w6_00', in_t4_cl,
         [3000000, 3001, 0.0012, 0.000005, 48, 0.70, 0.11, 0.0014, 0.0013, 0.00000, 2, 0, 1, 0.00012, 0.900],
         [3000000, 3002, 0.00050, 0.000001, 48, 1.20, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00016, 0.900]),
        ('2stage', 'w6_01', in_t4_cl,
         [3000000, 3011, 0.0020, 0.000008, 48, 0.45, 0.14, 0.0024, 0.0011, 0.00000, 2, 0, 1, 0.00010, 0.900],
         [3000000, 3012, 0.00055, 0.000001, 48, 1.20, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00016, 0.900]),
        ('2stage', 'w6_02', in_t4_cl,
         [3000000, 3021, 0.0028, 0.000010, 48, 0.35, 0.15, 0.0034, 0.0010, 0.00000, 2, 0, 1, 0.00008, 0.920],
         [3000000, 3022, 0.00060, 0.000001, 48, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00018, 0.900]),
        ('2stage', 'w6_03', in_t4_cl,
         [3000000, 3031, 0.0016, 0.000005, 50, 0.55, 0.12, 0.0020, 0.0012, 0.00000, 1, 0, 1, 0.00012, 0.870],
         [3000000, 3032, 0.00050, 0.000001, 50, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 1, 0, 1, 0.00018, 0.870]),
        ('2stage', 'w6_04', in_t4_co,
         [3000000, 3041, 0.0014, 0.000005, 48, 0.65, 0.12, 0.0018, 0.0012, 0.00000, 2, 0, 1, 0.00012, 0.900],
         [3000000, 3042, 0.00050, 0.000001, 48, 1.20, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00016, 0.900]),
        ('2stage', 'w6_05', in_t4_co,
         [3000000, 3051, 0.0024, 0.000008, 48, 0.40, 0.14, 0.0028, 0.0010, 0.00000, 2, 0, 1, 0.00008, 0.920],
         [3000000, 3052, 0.00055, 0.000001, 48, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00018, 0.900]),
        ('2stage', 'w6_06', in_t4_cl,
         [3000000, 3061, 0.0009, 0.000003, 50, 0.95, 0.10, 0.0009, 0.0014, 0.00001, 2, 0, 1, 0.00015, 0.900],
         [3000000, 3062, 0.00040, 0.000001, 50, 1.30, 0.08, 0.00025, 0.0014, 0.00001, 2, 0, 1, 0.00020, 0.900]),
        ('2stage', 'w6_07', in_t4_co,
         [3000000, 3071, 0.0009, 0.000003, 50, 0.95, 0.10, 0.0009, 0.0014, 0.00001, 1, 0, 1, 0.00015, 0.870],
         [3000000, 3072, 0.00040, 0.000001, 50, 1.30, 0.08, 0.00025, 0.0014, 0.00001, 1, 0, 1, 0.00020, 0.870]),

        # 4 TOP5_PREWAT chains (16 prewat tanks -> max_tk=42 for RA water!)
        ('2stage', 'w6_08', in_t5_cl,
         [3000000, 3081, 0.0014, 0.000005, 42, 0.65, 0.12, 0.0018, 0.0012, 0.00000, 2, 0, 1, 0.00012, 0.900],
         [3000000, 3082, 0.00050, 0.000001, 42, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00018, 0.900]),
        ('2stage', 'w6_09', in_t5_cl,
         [3000000, 3091, 0.0022, 0.000008, 42, 0.40, 0.14, 0.0028, 0.0010, 0.00000, 2, 0, 1, 0.00008, 0.900],
         [3000000, 3092, 0.00055, 0.000001, 42, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00018, 0.900]),
        ('2stage', 'w6_10', in_t5_cl,
         [3000000, 3101, 0.0009, 0.000003, 44, 0.95, 0.10, 0.0009, 0.0014, 0.00001, 2, 0, 1, 0.00015, 0.900],
         [3000000, 3102, 0.00040, 0.000001, 44, 1.30, 0.08, 0.00025, 0.0014, 0.00001, 2, 0, 1, 0.00020, 0.900]),
        ('2stage', 'w6_11', in_t5_cl,
         [3000000, 3111, 0.0028, 0.000010, 44, 0.30, 0.16, 0.0036, 0.0010, 0.00000, 1, 0, 1, 0.00008, 0.870],
         [3000000, 3112, 0.00060, 0.000001, 44, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 1, 0, 1, 0.00018, 0.870]),

        # 4 PURE NP chains from w5_08 pushing Round A below 4.01s!
        ('2stage', 'w6_12', in_np_cl,
         [3000000, 3121, 0.0016, 0.000005, 60, 0.60, 0.12, 0.0020, 0.0012, 0.00000, 2, 0, 1, 0.00012, 0.900],
         [3000000, 3122, 0.00050, 0.000001, 60, 1.20, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00016, 0.900]),
        ('2stage', 'w6_13', in_np_cl,
         [3000000, 3131, 0.0026, 0.000008, 60, 0.35, 0.15, 0.0032, 0.0010, 0.00000, 2, 0, 1, 0.00008, 0.920],
         [3000000, 3132, 0.00055, 0.000001, 60, 1.20, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00016, 0.900]),
        ('2stage', 'w6_14', in_np_co,
         [3000000, 3141, 0.0022, 0.000008, 60, 0.45, 0.14, 0.0026, 0.0011, 0.00000, 2, 0, 1, 0.00010, 0.900],
         [3000000, 3142, 0.00050, 0.000001, 60, 1.25, 0.08, 0.00030, 0.0014, 0.00001, 2, 0, 1, 0.00018, 0.900]),
        ('2stage', 'w6_15', in_np_cl,
         [3000000, 3151, 0.0009, 0.000003, 60, 0.90, 0.10, 0.0010, 0.0014, 0.00001, 2, 0, 1, 0.00015, 0.900],
         [3000000, 3152, 0.00040, 0.000001, 60, 1.25, 0.08, 0.00025, 0.0014, 0.00001, 2, 0, 1, 0.00018, 0.900]),
    ]

    with ProcessPoolExecutor(max_workers=16) as ex:
        res = list(ex.map(rv16_5.run_one_c, cfgs))

    fin_paths = []
    for idx_c, (name, out_txt, dt, msg) in enumerate(res):
        print(f"[{name} {dt:5.1f}s] {msg}", flush=True)
        paths, ra_wat, rev_flags, perm = rv15.load_v15_sol(out_txt)
        mode = 'T4' if idx_c < 8 else ('T5' if idx_c < 12 else 'NP')
        json.dump({
            'p_by_ti': {str(ti): paths[ti] for ti in range(32)},
            'ra_wat': {str(k): v for k, v in ra_wat.items()},
            'rev': rev_flags,
            'perm': perm,
            'mode': mode,
        }, open(f'/tmp/sa15/{name}.json', 'w'))
        rp = f'/tmp/sa15/{name}_raw.py'
        fp_pre = f'/tmp/sa15/{name}_pre.py' if mode != 'NP' else f'/tmp/sa15/{name}_fin.py'
        fp = f'/tmp/sa15/{name}_fin.py'
        b_raw = base_t4 if mode == 'T4' else (base_t5 if mode == 'T5' else base_np)
        emp_use = emp_t4 if mode == 'T4' else (emp_t5 if mode == 'T5' else emp_np)
        tk, wc = rv15b.compile_v15b_full(paths, ra_wat, rev_flags, perm, b_raw,
                                         emp_use['rb_start'], rp, fp_pre, base, ext_tables,
                                         margin_min=12, use_xcas_ud=True, verbose=False)
        if mode != 'NP':
            pw_cells = TOP4_PREWAT if mode == 'T4' else TOP5_PREWAT
            ext_tk = rv16.inject_prewat_cells(fp_pre, fp, paths, R_list, pw_cells)
            tk += ext_tk
        fin_paths.append((name, fp, tk, wc, mode))

    print("\nEvaluating all 16 Wave-6 candidates vs post19 (6.762s) and w508_rw9_prp (6.719s) on 256 seeds...", flush=True)
    eval_list = ['cactus_lb_entry.py', '/tmp/sa15/w5_08_fin.py', '/tmp/sa15/w508_rw9_prp.py'] + [x[1] for x in fin_paths]
    scores, _ = sc.eval_sim_batch(eval_list, seeds=256, seed0=1000)
    b_sc = scores['cactus_lb_entry.py'][0]
    p_sc = scores['/tmp/sa15/w508_rw9_prp.py'][0]
    print(f"=== WAVE 6 (256 seeds) vs post19={b_sc:.4f}s (w508_rw9_prp={p_sc:.4f}s) ===", flush=True)
    ranked = sorted(fin_paths, key=lambda x: (scores[x[1]][1], scores[x[1]][0]))
    for name, fp, tk, wc, mode in ranked:
        s, fl = scores[fp]
        print(f"  {name:6s}[{mode}]: {s:.4f}s ({(s-b_sc)*1000:+6.1f}ms vs post19, {(s-p_sc)*1000:+5.1f}ms vs best, fail={fl:3d}, tanks={tk:2d}, wcel={wc:2d})", flush=True)
