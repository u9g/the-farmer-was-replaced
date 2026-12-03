import sys, re, copy, math
sys.path.insert(0, 'old/cactus_lb_g5/post8')
sys.path.insert(0, '/tmp/sa6')
sys.path.insert(0, '.claude/skills/cactus-diag')
import retree, model
from build_step1 import (
    D, N, step_pos, path_moves, mk_pretravel, split_round_a_b,
    get_spawn_pos, set_launch_to, insert_till_at_cell, remove_pre_till,
    build_3wide_nw_chunk, build_3wide_se_chunk
)
from opt_round_a import GT_POS, torus_dist, get_action_times, verify_round_a, strip_leading_moves
from test_s3_measured import apply_rb_swaps
from test_empirical_kraft import extract_per_seed_done_a, optimize_kraft_empirical
from build_step2 import add_pretills_any_detour

DT = 0.032922

def build_b2_bodies(funcs0, drop_w9_pretill=False, swap_15_21=False):
    rb_starts0 = {w: GT_POS[w][1] for w in GT_POS}
    f = copy.deepcopy(funcs0)
    fe = {w: GT_POS[w][0] for w in GT_POS}

    if drop_w9_pretill:
        remove_pre_till(f, 'w9', (9, 14))
        f['w9'] = (f['w9'][0], strip_leading_moves(f['w9'][1]))
        set_launch_to(f, 'w9', (10, 14))
        insert_till_at_cell(f, 'w10', (9, 14))

    insert_till_at_cell(f, 'w21', (26, 9))
    remove_pre_till(f, 'w8', (29, 2))
    _, rb15 = split_round_a_b(f['w15'][1])
    st15, ra15 = build_3wide_nw_chunk(
        start_col=29, end_col=22, S=32, xcas_start='xcas(East, 1)',
        first_fix='fsSW_NE', last_fix='fsSW_N', rb_start=rb_starts0['w15'])
    f['w15'] = (f['w15'][0], ra15 + rb15); set_launch_to(f, 'w15', st15); fe['w15'] = (29, 3)

    f['w16'] = ([('S', 'w24'), ('S', 'w21'), ('S', 'w18'), ('S', 'w17')], f['w16'][1])
    set_launch_to(f, 'w17', (8, 25))
    insert_till_at_cell(f, 'w24', (15, 25))
    remove_pre_till(f, 'w24', (0, 28)); remove_pre_till(f, 'w24', (0, 27))
    f['w24'] = (f['w24'][0], strip_leading_moves(f['w24'][1])); set_launch_to(f, 'w24', (14, 26))
    insert_till_at_cell(f, 'w11', (0, 28)); insert_till_at_cell(f, 'w11', (0, 27))

    _, rb16 = split_round_a_b(f['w16'][1])
    st16, ra16 = build_3wide_nw_chunk(
        start_col=21, end_col=15, S=32, extra_end_cell=(16, 19), water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w16'])
    f['w16'] = (f['w16'][0], ra16 + rb16); set_launch_to(f, 'w16', st16); fe['w16'] = (21, 11)

    _, rb17 = split_round_a_b(f['w17'][1])
    st17, ra17 = build_3wide_se_chunk(
        start_col=8, end_col=14, S=32, first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w17'])
    f['w17'] = (f['w17'][0], ra17 + rb17); set_launch_to(f, 'w17', st17); fe['w17'] = (8, 24)

    swaps = {'w16': 'w20', 'w20': 'w16'}
    if swap_15_21:
        swaps['w15'] = 'w21'; swaps['w21'] = 'w15'
    apply_rb_swaps(f, fe, swaps)
    pt = {f'w{i}': torus_dist(fe[f'w{i}'], rb_starts0[swaps.get(f'w{i}', f'w{i}')]) for i in range(32)}
    return f, fe, pt

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    _, _, plant_t0 = get_action_times(funcs0)
    ref_cells = set(plant_t0.keys())

    # Exact 32-seed rem samples from b2_tr!
    b2_done = extract_per_seed_done_a('/tmp/sa6/b2_tr/run.*.tsv', '/tmp/sa6/b2_v2_xfer_pretill_retree.py')
    _, funcs_b2, _ = retree.flatten(open('/tmp/sa6/b2_v2_xfer_pretill_retree.py').read())
    arr_b2, pos_b2 = model.arrivals({k: v[0] for k, v in funcs_b2.items()})
    dep_b2 = {f'w{i}': arr_b2[f'w{i}'] - torus_dist((0, 0), pos_b2[f'w{i}']) for i in range(32)}
    b2_rem = {w: [t - dep_b2[w] * DT for t in b2_done[w]] for w in b2_done}
    ns = len(b2_done['w0'])
    b2_max = sum(max(b2_done[w][s] for w in b2_done) for s in range(ns)) / ns
    print(f'b2 measured 32-seed mean max doneA = {b2_max:.4f}s')

    # e1: b2 + refit Kraft tree DIRECTLY on b2's OWN 32-seed traces (exact same bodies & pre-tills as b2!)
    fe1, _, pt1 = build_b2_bodies(funcs0, drop_w9_pretill=False, swap_15_21=False)
    la1, d1, pred1 = optimize_kraft_empirical(fe1, b2_rem, pt1, target_harv=4.22)
    for w in la1: fe1[w] = (la1[w], fe1[w][1])
    add_pretills_any_detour(fe1, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
    add_pretills_any_detour(fe1, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
    add_pretills_any_detour(fe1, 'w30', [('w11', (0, 28))])
    bad1 = verify_round_a(fe1, ref_cells, 'e1_b2_refit')
    for c, tw, tt, pw, pt_t in bad1:
        if tt + 1 >= pt_t:
            print(f'  [e1] fix risky {c}: {tw}->{pw}')
            remove_pre_till(fe1, tw, c); insert_till_at_cell(fe1, pw, c)
    print(f'  [e1] pred={pred1:.4f}s (delta={(pred1-b2_max)*1000:+.1f}ms) d(w12)={d1["w12"]} d(w13)={d1["w13"]} d(w26)={d1["w26"]} d(w27)={d1["w27"]} d(w15)={d1["w15"]}')
    open('/tmp/sa6/e1_b2_refit.py', 'w').write(retree.build(head0, fe1, tail0, {k: v[0] for k, v in fe1.items()}))

    # e2: b2 + remove backwards w9->w10 + add 0-detour w16->w13 (21,7),(21,8) + Kraft refit!
    fe2, _, pt2 = build_b2_bodies(funcs0, drop_w9_pretill=True, swap_15_21=False)
    rem2 = copy.deepcopy(b2_rem)
    rem2['w9'] = [t - DT for t in rem2['w9']]
    rem2['w10'] = [t + DT for t in rem2['w10']]
    rem2['w13'] = [t - 2 * DT for t in rem2['w13']]
    rem2['w16'] = [t + 2 * DT for t in rem2['w16']]
    la2, d2, pred2 = optimize_kraft_empirical(fe2, rem2, pt2, target_harv=4.22)
    for w in la2: fe2[w] = (la2[w], fe2[w][1])
    add_pretills_any_detour(fe2, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
    add_pretills_any_detour(fe2, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
    add_pretills_any_detour(fe2, 'w30', [('w11', (0, 28))])
    add_pretills_any_detour(fe2, 'w16', [('w13', (21, 7)), ('w13', (21, 8))])
    bad2 = verify_round_a(fe2, ref_cells, 'e2_b2_w9_w16_refit')
    for c, tw, tt, pw, pt_t in bad2:
        if tt + 1 >= pt_t:
            print(f'  [e2] fix risky {c}: {tw}({tt})->{pw}({pt_t})')
            remove_pre_till(fe2, tw, c); insert_till_at_cell(fe2, pw, c)
    print(f'  [e2] pred={pred2:.4f}s (delta={(pred2-b2_max)*1000:+.1f}ms) d(w12)={d2["w12"]} d(w13)={d2["w13"]} d(w16)={d2["w16"]} d(w15)={d2["w15"]}')
    open('/tmp/sa6/e2_b2_w9_w16_refit.py', 'w').write(retree.build(head0, fe2, tail0, {k: v[0] for k, v in fe2.items()}))

    # e3: e2 + w15<->w21 RB swap (shorter pre-travel for w15: 11 -> 7!)
    fe3, _, pt3 = build_b2_bodies(funcs0, drop_w9_pretill=True, swap_15_21=True)
    la3, d3, pred3 = optimize_kraft_empirical(fe3, rem2, pt3, target_harv=4.22)
    for w in la3: fe3[w] = (la3[w], fe3[w][1])
    add_pretills_any_detour(fe3, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
    add_pretills_any_detour(fe3, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
    add_pretills_any_detour(fe3, 'w30', [('w11', (0, 28))])
    add_pretills_any_detour(fe3, 'w16', [('w13', (21, 7)), ('w13', (21, 8))])
    bad3 = verify_round_a(fe3, ref_cells, 'e3_e2_swap15_21')
    for c, tw, tt, pw, pt_t in bad3:
        if tt + 1 >= pt_t:
            print(f'  [e3] fix risky {c}: {tw}({tt})->{pw}({pt_t})')
            remove_pre_till(fe3, tw, c); insert_till_at_cell(fe3, pw, c)
    print(f'  [e3] pred={pred3:.4f}s (delta={(pred3-b2_max)*1000:+.1f}ms)')
    open('/tmp/sa6/e3_e2_swap15_21.py', 'w').write(retree.build(head0, fe3, tail0, {k: v[0] for k, v in fe3.items()}))

    # e4: e1 + dynwat threshold tuned from 6.0 -> 5.92 (since Round A harvests earlier!)
    s_e1 = open('/tmp/sa6/e1_b2_refit.py').read()
    s_e4 = s_e1.replace('if get_time() > 6.0:', 'if get_time() > 5.92:')
    assert s_e4 != s_e1
    open('/tmp/sa6/e4_e1_dynwat592.py', 'w').write(s_e4)

    # e5: b2 + dynwat 5.92 ONLY (clean ablation of dynwat threshold on b2!)
    s_b2 = open('/tmp/sa6/b2_v2_xfer_pretill_retree.py').read()
    open('/tmp/sa6/e5_b2_dynwat592.py', 'w').write(s_b2.replace('if get_time() > 6.0:', 'if get_time() > 5.92:'))

if __name__ == '__main__':
    main()
