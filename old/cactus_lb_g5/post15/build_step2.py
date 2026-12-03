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

DT = 0.032922

def add_pretills_any_detour(funcs, tiller_w, target_cells_by_target):
    """
    Reroute tiller_w from (0,0) through a list of (target_w, cell) pairs (in given order) before tiller_w's body start.
    Allows small detours (not just 0-detour). Must be called AFTER Kraft launch tree (all spawns at (0,0)).
    """
    sp = get_spawn_pos(funcs)[tiller_w]
    launch = list(funcs[tiller_w][0])
    last_s = -1
    for idx, (k, a) in enumerate(launch):
        if k == 'S': last_s = idx
    prefix_launch = launch[:last_s + 1]
    cells = [c for _, c in target_cells_by_target]
    new_launch = prefix_launch + [('M', d) for d in path_moves((0, 0), cells[0])]
    pre_body = []
    cur = cells[0]
    for ci, c in enumerate(cells):
        if ci > 0:
            for d in path_moves(cur, c):
                pre_body.append(f'\tmove({d})')
            cur = c
        pre_body.append('\ttill()')
    for d in path_moves(cur, sp):
        pre_body.append(f'\tmove({d})')
    funcs[tiller_w] = (new_launch, pre_body + list(funcs[tiller_w][1]))
    for tw, c in target_cells_by_target:
        remove_pre_till(funcs, tw, c)

def add_j2_fork_to_head_and_funcs(head, funcs):
    """
    Extract Junction #2 of w14 and w1 Round B into top-level helper functions _j2_w14(cur) and _j2_w1(cur),
    and inside Junction #1's main 'while qi < qn:' loop, attempt:
      if not _f2 and get_time() > hb + 1.95:
          _f2 = spawn_drone(_j2_w14, cur)
    When Junction #1 finishes, skip Junction #2 if _f2 is truthy!
    """
    new_head = list(head)
    for w, hname in [('w14', '_j2_w14'), ('w1', '_j2_w1')]:
        body = list(funcs[w][1])
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        rb = body[rb_i:]
        wks = [idx for idx, l in enumerate(rb) if l.strip().startswith('wk =')]
        assert len(wks) == 2, (w, wks)
        j1_start, j2_wk = wks[0], wks[1]
        # Find where J1's 'while qi < qn:' loop ends (right before the 'if cur == 0:' move block to J2)
        # Look backwards from j2_wk for top-level '\tif cur == 0:'
        j2_move_start = None
        for idx in range(j2_wk - 1, j1_start, -1):
            if re.match(r'\tif cur == \d+:$', rb[idx]):
                j2_move_start = idx
                break
        assert j2_move_start is not None, w
        # Find where J2 ends (right before '\tif tl + 0.9676 > hb + 2.6:')
        j2_end = next(idx for idx in range(j2_wk, len(rb)) if rb[idx].startswith('\tif tl + 0.9676'))
        # Extract helper function from rb[j2_move_start:j2_end]
        helper = [f'def {hname}(cur):'] + rb[j2_move_start:j2_end] + ['']
        new_head += helper

        # Inside J1: initialize '_f2 = None' right before j1_start,
        # and inside J1's 'while qi < qn:' loop (at top of loop body) add the spawn attempt!
        while_qi = next(idx for idx in range(j1_start, j2_move_start) if rb[idx] == '\twhile qi < qn:')
        # Wrap rb[j2_move_start:j2_end] in 'if not _f2:' (indenting it by 1 tab)
        wrapped_j2 = ['\tif not _f2:'] + ['\t' + l for l in rb[j2_move_start:j2_end]]
        new_rb = (
            rb[:j1_start]
            + ['\t_f2 = None']
            + rb[j1_start:while_qi + 1]
            + [
                '\t\tif not _f2 and get_time() > hb + 1.95:',
                f'\t\t\t_f2 = spawn_drone({hname}, cur)',
            ]
            + rb[while_qi + 1:j2_move_start]
            + wrapped_j2
            + rb[j2_end:]
        )
        funcs[w] = (funcs[w][0], body[:rb_i] + new_rb)
    return new_head

def build_c1_core(funcs0, rev12=False):
    rb_starts0 = {w: GT_POS[w][1] for w in GT_POS}
    f = copy.deepcopy(funcs0)
    fe = {w: GT_POS[w][0] for w in GT_POS}

    # 1. Remove backwards pre-till w9 -> w10 ((9,14))!
    remove_pre_till(f, 'w9', (9, 14))
    f['w9'] = (f['w9'][0], strip_leading_moves(f['w9'][1]))
    set_launch_to(f, 'w9', (10, 14))
    insert_till_at_cell(f, 'w10', (9, 14))

    # 2. Band 4:
    #    w15: cols 29..22 FULL + (21,10) (25 cells! Takes 1 extra cell (21,10) from w16 so w16 has slack to pre-till w13 & w21!)
    #    Wait: let's check w15 planting (21,10) at the end: col 22 is (22,9)->(22,10)->(22,11), then move W,S to (21,10) till+plant,
    #    then tl = get_time(), then move E to (22,10) fsSW_NE -> ... -> (29,3) fsSW_N!
    #    Wait: w16 starts at (21,11) (still d0=22, 11W,11N -> col 21 partial [11,12], then cols 20..15 + (16,19) = 21 cells!).
    insert_till_at_cell(f, 'w21', (26, 9))
    remove_pre_till(f, 'w8', (29, 2))
    _, rb15 = split_round_a_b(f['w15'][1])
    st15, ra15 = build_3wide_nw_chunk(
        start_col=29, end_col=22, S=32,
        extra_end_cell=(21, 10),
        xcas_start='xcas(East, 1)',
        first_fix='fsSW_NE', last_fix='fsSW_N',
        rb_start=rb_starts0['w15'],
    )
    f['w15'] = (f['w15'][0], ra15 + rb15); set_launch_to(f, 'w15', st15); fe['w15'] = (29, 3)

    f['w16'] = ([('S', 'w24'), ('S', 'w21'), ('S', 'w18'), ('S', 'w17')], f['w16'][1])
    set_launch_to(f, 'w17', (8, 25))
    insert_till_at_cell(f, 'w24', (15, 25))
    remove_pre_till(f, 'w24', (0, 28)); remove_pre_till(f, 'w24', (0, 27))
    f['w24'] = (f['w24'][0], strip_leading_moves(f['w24'][1])); set_launch_to(f, 'w24', (14, 26))
    insert_till_at_cell(f, 'w11', (0, 28)); insert_till_at_cell(f, 'w11', (0, 27))

    _, rb16 = split_round_a_b(f['w16'][1])
    st16, ra16 = build_3wide_nw_chunk(
        start_col=21, end_col=15, S=32,
        start_is_partial_col=[11, 12],
        extra_end_cell=(16, 19), water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE',
        rb_start=rb_starts0['w16'],
    )
    f['w16'] = (f['w16'][0], ra16 + rb16); set_launch_to(f, 'w16', st16); fe['w16'] = (21, 11)

    _, rb17 = split_round_a_b(f['w17'][1])
    st17, ra17 = build_3wide_se_chunk(
        start_col=8, end_col=14, S=32, first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w17'])
    f['w17'] = (f['w17'][0], ra17 + rb17); set_launch_to(f, 'w17', st17); fe['w17'] = (8, 24)

    if rev12:
        _, rb12 = split_round_a_b(f['w12'][1])
        rb12 = [l.replace('if wA:', 'if False:') for l in rb12]
        st12, ra12 = build_3wide_se_chunk(
            start_col=7, end_col=13, S=28, extra_end_cell=(13, 12), water_end=True,
            first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w12'])
        f['w12'] = (f['w12'][0], ra12 + rb12); set_launch_to(f, 'w12', st12); fe['w12'] = (7, 21)
        swaps = {'w16': 'w20', 'w20': 'w16', 'w12': 'w9', 'w9': 'w12'}
    else:
        swaps = {'w16': 'w20', 'w20': 'w16'}

    apply_rb_swaps(f, fe, swaps)
    pt = {f'w{i}': torus_dist(fe[f'w{i}'], rb_starts0[swaps.get(f'w{i}', f'w{i}')]) for i in range(32)}
    return f, fe, pt

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    _, _, plant_t0 = get_action_times(funcs0)
    ref_cells = set(plant_t0.keys())

    # Extract 32-seed exact per-seed done times of b2!
    b2_done = extract_per_seed_done_a('/tmp/sa6/b2_tr/run.*.tsv', '/tmp/sa6/b2_v2_xfer_pretill_retree.py')
    _, funcs_b2, _ = retree.flatten(open('/tmp/sa6/b2_v2_xfer_pretill_retree.py').read())
    arr_b2, pos_b2 = model.arrivals({k: v[0] for k, v in funcs_b2.items()})
    dep_b2 = {f'w{i}': arr_b2[f'w{i}'] - torus_dist((0, 0), pos_b2[f'w{i}']) for i in range(32)}
    b2_rem = {w: [t - dep_b2[w] * DT for t in b2_done[w]] for w in b2_done}
    ns = len(b2_done['w0'])
    b2_max = sum(max(b2_done[w][s] for w in b2_done) for s in range(ns)) / ns
    print(f'b2 32-seed mean max doneA = {b2_max:.4f}s')

    # Note: b2 ALREADY had w17->w19 (4 cells), w5->w2 (4 cells), w30->w11 (1 cell) baked into b2_rem!
    # So relative to b2_rem, the NEW deltas in c1 are:
    #   w9: -1 till (removed w9->w10), w10: +1 till
    #   w15: +1 cell (21,10) (~+0.12s), w16: -1 cell + 1 move d0(21,11)=22 vs 21 (~-0.06s)
    #   w16 pre-tills: (26,9) of w21, (21,7), (21,8) of w13 -> +3 tills (+0.099s) on w16; -2 tills (-0.066s) on w13; -1 till (-0.033s) on w21
    #     Wait: check monotone path for w16 (0,0)->(21,11):
    #       (0,0)->(26,9) [6W,9N] -> (21,9)? No! (21,7) has y=7 < 9!!
    #       Check monotone order: (0,0)->(21,7) [11W,7N] -> (21,8) [1N] -> (21,11) [3N] = 11W,11N = 22 (0 detour!)
    #       What about (26,9)? (0,0)->(26,9) [6W,9N] -> (25,10) [1W,1N] -> (21,11) [4W,1N] = 11W,11N = 22 (0 detour!)
    #       Can't hit BOTH (21,7) and (26,9) at 0 detour because (21,7) has x=21,y=7 while (26,9) has x=26,y=9!
    #       SO: w16 hits (21,6),(21,7),(21,8) -> NO, (21,6) is w13's first cell (risky timing); hit (21,8) AND (21,7) (0 detour on w13!)
    #       AND let w22 hit (31,12) of w27, (28,12) of w23 (+2 detour total), AND (27,9)? No, (0,0)->(27,9)->(28,11) is +2 detour!
    #       Wait: (0,0)->(31,12)->(28,12)->(28,11) is 1W,12N + 3W + 1S = 17 vs 15 (+2 detour total for w27 + w23!)
    #       AND w15 ((0,0)->(29,2))? Doesn't pass w21.
    def build_variant(rev12=False, name='c1'):
        fc, fec, ptc = build_c1_core(funcs0, rev12=rev12)
        rem = copy.deepcopy(b2_rem)
        rem['w9'] = [t - DT for t in rem['w9']]
        rem['w10'] = [t + DT for t in rem['w10']]
        rem['w15'] = [t + 0.12 for t in rem['w15']]
        rem['w16'] = [t - 0.06 + 2 * DT for t in rem['w16']]
        rem['w13'] = [t - 2 * DT for t in rem['w13']]
        rem['w22'] = [t + 4 * DT for t in rem['w22']]  # 2 detour moves + 2 tills
        rem['w27'] = [t - DT for t in rem['w27']]
        rem['w23'] = [t - DT for t in rem['w23']]
        if rev12:
            rem['w12'] = [t - 0.15 for t in rem['w12']]

        la, depths, pred = optimize_kraft_empirical(fc, rem, ptc, target_harv=4.20)
        for w in la: fc[w] = (la[w], fc[w][1])

        # Apply the 0-detour & +2-detour pre-tills!
        add_pretills_any_detour(fc, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
        add_pretills_any_detour(fc, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
        add_pretills_any_detour(fc, 'w30', [('w11', (0, 28))])
        add_pretills_any_detour(fc, 'w16', [('w13', (21, 7)), ('w13', (21, 8))])
        add_pretills_any_detour(fc, 'w22', [('w27', (31, 12)), ('w23', (28, 12))])

        bad = verify_round_a(fc, ref_cells, name)
        for c, tw, tt, pw, pt in bad:
            if tt + 1 >= pt:
                print(f'  [{name}] fixing risky pretill {c}: {tw}(t={tt})->{pw}(t={pt})')
                remove_pre_till(fc, tw, c); insert_till_at_cell(fc, pw, c)
            else:
                print(f'  [{name}] keeping deterministic 2-act pretill {c}: {tw}(t={tt})->{pw}(t={pt})')
        print(f'  [{name}] pred mean max doneA = {pred:.4f}s (vs b2 {b2_max:.4f}s, delta={(pred-b2_max)*1000:+.1f}ms)')
        return fc

    # c1: Round A upgrade (w12 unreversed)
    fc1 = build_variant(rev12=False, name='c1_b2_plus_pretills')
    open('/tmp/sa6/c1_b2_plus_pretills.py', 'w').write(retree.build(head0, fc1, tail0, {k: v[0] for k, v in fc1.items()}))

    # c2: Round A upgrade (w12 reversed + w12<->w9 RB swap)
    fc2 = build_variant(rev12=True, name='c2_rev12_fast_rb')
    open('/tmp/sa6/c2_rev12_fast_rb.py', 'w').write(retree.build(head0, fc2, tail0, {k: v[0] for k, v in fc2.items()}))

    # c3: Item #3 standalone on baseline (w14 & w1 Junction #2 dynamic fork)
    fc3 = copy.deepcopy(funcs0)
    h3 = add_j2_fork_to_head_and_funcs(head0, fc3)
    open('/tmp/sa6/c3_rb_j2fork_only.py', 'w').write(retree.build(h3, fc3, tail0, {k: v[0] for k, v in fc3.items()}))
    print('[OK] c3_rb_j2fork_only built')

    # c4: c1 + J2 fork
    fc4 = copy.deepcopy(fc1)
    h4 = add_j2_fork_to_head_and_funcs(head0, fc4)
    open('/tmp/sa6/c4_combined.py', 'w').write(retree.build(h4, fc4, tail0, {k: v[0] for k, v in fc4.items()}))
    print('[OK] c4_combined built')

    # c5: c2 + J2 fork
    fc5 = copy.deepcopy(fc2)
    h5 = add_j2_fork_to_head_and_funcs(head0, fc5)
    open('/tmp/sa6/c5_c2_plus_j2fork.py', 'w').write(retree.build(h5, fc5, tail0, {k: v[0] for k, v in fc5.items()}))
    print('[OK] c5_c2_plus_j2fork built')

if __name__ == '__main__':
    main()
