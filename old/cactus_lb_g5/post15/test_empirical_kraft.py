import sys, re, copy, math, glob
sys.path.insert(0, 'old/cactus_lb_g5/post8')
sys.path.insert(0, '/tmp/sa6')
sys.path.insert(0, '.claude/skills/cactus-diag')
import retree, model, cactus_diag, growth
from build_step1 import (
    D, N, step_pos, path_moves, mk_pretravel, split_round_a_b,
    get_spawn_pos, set_launch_to, insert_till_at_cell, remove_pre_till,
    build_3wide_nw_chunk, build_3wide_se_chunk
)
from opt_round_a import GT_POS, torus_dist, get_action_times, verify_round_a, strip_leading_moves
from test_s3_measured import apply_rb_swaps, add_zero_detour_pretill

DT = 0.032922

def extract_per_seed_done_a(trace_glob, entry_path):
    """Return {w: [done_seed0, done_seed1, ...]} using cactus-diag's exact growth/done logic."""
    import collections
    paths = sorted(glob.glob(trace_glob))
    fm = cactus_diag.func_map(entry_path)
    out = {f'w{i}': [] for i in range(32)}
    for p in paths:
        events, grows = cactus_diag.load(p)
        harvs = [e[0] for e in events if e[2] == "harvest"]
        a, b = 0.0, harvs[0]
        by = collections.defaultdict(list)
        for e in events:
            by[e[1]].append(e)
        own_rows = growth.plants_grown(p)
        own_grown = growth.grown_by(own_rows, a, b)
        act = 200 / 6075.0
        for d, es in by.items():
            es_r = [e for e in es if a <= e[0] < b and e[2] in cactus_diag.ACTIONS and e[2] != "harvest"]
            plants = [e for e in es_r if e[2] == "plant"]
            if not plants: continue
            rt = collections.Counter(cactus_diag.fname(fm, e[7]) for e in es_r if cactus_diag.ROUTINE.match(cactus_diag.fname(fm, e[7])))
            rn = rt.most_common(1)[0][0] if rt else "?"
            lp = plants[-1][0]
            sig = [e[0] for e in es_r if e[2] == "use" and e[0] > lp + 0.5]
            if sig:
                f = sig[0]
            else:
                g = own_grown.get(d)
                f = max(es_r[-1][0] + act, g if g else lp + 1.0)
            out[rn].append(f - a)
    return out

def optimize_kraft_empirical(funcs, rem_samples, pt_dist, target_harv=4.22, min_depth=None):
    """
    Directly minimize mean_seed max_w (d_w * DT + rem_samples[w][seed])
    over valid Kraft depth vectors {d_w >= 1 : sum 2^{-d_w} == 1},
    with hard cap so no drone arrives late to Round B.
    Uses exact branch-free local search (depth swaps + split/merge moves on Kraft sum = 1).
    """
    ws = [f'w{i}' for i in range(32)]
    ns = len(rem_samples['w0'])
    pos = get_spawn_pos(funcs)

    # Start from uniform depth 5 (sum = 32 * 2^-5 = 1)
    depths = {w: 5 for w in ws}

    # Max allowed depth for Round-B arrival safety:
    # mean(rem_w) + d*DT + max(0, pt_dist[w]*DT - 0.14) <= target_harv
    mean_rem = {w: sum(rem_samples[w]) / ns for w in ws}
    max_d = {}
    for w in ws:
        # Leave margin for pre-travel
        slack = target_harv - (mean_rem[w] + max(0.0, pt_dist[w] * DT - 0.12))
        md = int(math.floor(slack / DT))
        max_d[w] = max(5, min(11, md))

    def eval_obj(d):
        tot = 0.0
        pen = 0.0
        for s in range(ns):
            mx = 0.0
            for w in ws:
                v = d[w] * DT + rem_samples[w][s]
                if v > mx: mx = v
            tot += mx
        # Small tie-breaker for mean of top-3 and pre-travel safety
        for w in ws:
            if d[w] > max_d[w]:
                pen += 0.2 * (d[w] - max_d[w])
            # Also smooth top-end pressure
            v = d[w] * DT + mean_rem[w]
            pen += 0.0001 * math.exp((v - 4.10) / 0.04)
        return tot / ns + pen

    cur = eval_obj(depths)
    # Local search with 3 valid Kraft-preserving moves:
    # Move 1: Swap depths of two drones (u, v)
    # Move 2 (promote 1, demote 2): d[u] -= 1 (adds 2^-d[u] to sum), d[v] += 1, d[x] += 1 where d[v]==d[x]==d[u]
    #   Actually general Kraft-preserving move:
    #   Decrease d[u] by 1 (+2^-d[u]), increase any subset of drones {v1, v2} with d[v1]=d[v2]=d[u] by 1 (-2*2^{-(d[u]+1)} = -2^-d[u])!
    #   Or decrease d[u] by 1 (+2^-d[u]) and increase 1 drone v with d[v]=d[u]-1 by 1? No, increasing d[v] by 1 removes 2^{-(d[v]+1)}.
    #   So: delta(d[u] -= 1) = +2^{-d[u]}.
    #       delta(d[v] += 1) = -2^{-(d[v]+1)}.
    #   Therefore:
    #     A) Promote u (d -> d-1, +2^-d), Demote v (d-1 -> d, -2^-d): that's just a swap!
    #     B) Promote u (d -> d-1, +2^-d), Demote v1, v2 (both d -> d+1, each -2^{-(d+1)}): sum unchanged!
    #     C) Promote u1, u2 (both d -> d-1, each +2^-d), Demote v (d-2 -> d-1, -2^{-(d-1)}): wait +2*2^-d = +2^{-(d-1)}! Sum unchanged!
    #     D) Promote u (d -> d-1, +2^-d), Demote v1 (d -> d+1, -2^{-(d+1)}), Demote v2, v3 (d+1 -> d+2, -2^{-(d+2)} each): sum unchanged!
    for it in range(200):
        best_move = None
        best_val = cur - 1e-7
        # Type 1: swaps
        for i in range(32):
            u = ws[i]
            for j in range(i + 1, 32):
                v = ws[j]
                if depths[u] == depths[v]: continue
                depths[u], depths[v] = depths[v], depths[u]
                val = eval_obj(depths)
                if val < best_val:
                    best_val = val; best_move = ('swap', u, v)
                depths[u], depths[v] = depths[v], depths[u]

        # Type 2: promote u (d->d-1), demote v1, v2 (both at depth d -> d+1)
        by_d = {}
        for w in ws: by_d.setdefault(depths[w], []).append(w)
        for d, grp in by_d.items():
            if d <= 2 or len(grp) < 3: continue
            # Pick best u to promote (highest mean+d*DT) and 2 best v1,v2 to demote (lowest mean+d*DT)
            s_grp = sorted(grp, key=lambda w: -(depths[w] * DT + mean_rem[w]))
            for u in s_grp[:3]:
                cands = [w for w in s_grp[-6:] if w != u]
                for a in range(len(cands)):
                    for b in range(a + 1, len(cands)):
                        v1, v2 = cands[a], cands[b]
                        depths[u] -= 1; depths[v1] += 1; depths[v2] += 1
                        val = eval_obj(depths)
                        if val < best_val:
                            best_val = val; best_move = ('p1d2', u, v1, v2)
                        depths[u] += 1; depths[v1] -= 1; depths[v2] -= 1

        # Type 3: promote u (d->d-1), demote v (d+k -> d+k+1) chain? Actually: promote u (d->d-1, +2^-d),
        # demote v1 (d1 -> d1+1, -2^{-(d1+1)}) where d1 < d? Wait if d1 = d-1 that's a swap.
        # What about promote u (d -> d-1, +2^-d), demote v (d-1 -> d) = swap.
        # What about promote u1, u2 (d -> d-1, +2^{-(d-1)}), demote v (d-2 -> d-1, -2^{-(d-1)})!
        for d, grp in by_d.items():
            if d <= 2 or len(grp) < 2 or (d - 2) not in by_d: continue
            s_grp = sorted(grp, key=lambda w: -(depths[w] * DT + mean_rem[w]))[:4]
            for a in range(len(s_grp)):
                for b in range(a + 1, len(s_grp)):
                    u1, u2 = s_grp[a], s_grp[b]
                    for v in by_d[d - 2]:
                        depths[u1] -= 1; depths[u2] -= 1; depths[v] += 1
                        val = eval_obj(depths)
                        if val < best_val:
                            best_val = val; best_move = ('p2d1', u1, u2, v)
                        depths[u1] += 1; depths[u2] += 1; depths[v] -= 1

        # Type 4: split a deeper pair to promote a shallower node!
        # General: promote u (du -> du-1, +2^-du), demote v1 (d1 -> d1+1) where d1 >= du, plus demote 2 nodes at d1+1, etc.
        # Even simpler: promote u (du -> du-1, +2^-du), and repeatedly pick the slackest node at d >= du to demote?
        # Look: +2^-du can be paid by demoting one node at du (-2^{-(du+1)}) and TWO at du+1 (-2^{-(du+1)})!
        for du, grpu in by_d.items():
            if du <= 2 or (du + 1) not in by_d or len(by_d[du + 1]) < 2: continue
            su = sorted(grpu, key=lambda w: -(depths[w] * DT + mean_rem[w]))[:2]
            sv1 = [w for w in sorted(grpu, key=lambda w: depths[w] * DT + mean_rem[w])[:3]]
            sv2 = sorted(by_d[du + 1], key=lambda w: depths[w] * DT + mean_rem[w])[:3]
            for u in su:
                for v1 in sv1:
                    if v1 == u: continue
                    for a in range(len(sv2)):
                        for b in range(a + 1, len(sv2)):
                            v2, v3 = sv2[a], sv2[b]
                            depths[u] -= 1; depths[v1] += 1; depths[v2] += 1; depths[v3] += 1
                            val = eval_obj(depths)
                            if val < best_val:
                                best_val = val; best_move = ('p1d3', u, v1, v2, v3)
                            depths[u] += 1; depths[v1] -= 1; depths[v2] -= 1; depths[v3] -= 1

        if best_move is None:
            break
        cur = best_val
        if best_move[0] == 'swap':
            _, u, v = best_move; depths[u], depths[v] = depths[v], depths[u]
        elif best_move[0] == 'p1d2':
            _, u, v1, v2 = best_move; depths[u] -= 1; depths[v1] += 1; depths[v2] += 1
        elif best_move[0] == 'p2d1':
            _, u1, u2, v = best_move; depths[u1] -= 1; depths[u2] -= 1; depths[v] += 1
        elif best_move[0] == 'p1d3':
            _, u, v1, v2, v3 = best_move; depths[u] -= 1; depths[v1] += 1; depths[v2] += 1; depths[v3] += 1

    assert abs(sum(2.0 ** (-d) for d in depths.values()) - 1.0) < 1e-9

    # Build binary tree from depths
    by_d = {}
    for w, d in depths.items(): by_d.setdefault(d, []).append(('L', w))
    for d in range(max(by_d.keys()), 0, -1):
        nodes = by_d.get(d, [])
        assert len(nodes) % 2 == 0
        for k in range(0, len(nodes), 2):
            by_d.setdefault(d - 1, []).append(('N', nodes[k], nodes[k + 1]))
    root = by_d[0][0]

    def contains_w0(node):
        if node[0] == 'L': return node[1] == 'w0'
        return contains_w0(node[1]) or contains_w0(node[2])
    def pick_owner(node):
        if node[0] == 'L': return node[1]
        if contains_w0(node[1]): return pick_owner(node[1])
        if contains_w0(node[2]): return pick_owner(node[2])
        return pick_owner(node[1])

    new_launch = {}
    def emit_tree(node, owner):
        seq = []
        cur_node = node
        while cur_node[0] == 'N':
            _, left, right = cur_node
            if pick_owner(right) == owner or (owner == 'w0' and contains_w0(right)):
                left, right = right, left
            child_owner = pick_owner(right)
            seq.append(('S', child_owner))
            emit_tree(right, child_owner)
            cur_node = left
        seq += [('M', d) for d in path_moves((0, 0), pos[owner])]
        new_launch[owner] = seq
    emit_tree(root, 'w0')

    # Report predicted mean max
    pred_max = sum(max(depths[w] * DT + rem_samples[w][s] for w in ws) for s in range(ns)) / ns
    return new_launch, depths, pred_max

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    rb_starts0 = {w: GT_POS[w][1] for w in GT_POS}
    _, _, plant_t0 = get_action_times(funcs0)
    ref_cells = set(plant_t0.keys())

    # Extract per-seed Round A done times on baseline (32 seeds) and v2 (32 seeds)
    base_done = extract_per_seed_done_a('/tmp/sa6/base_tr/run.*.tsv', 'cactus_lb_entry.py')
    v2_done = extract_per_seed_done_a('/tmp/sa6/v2_tr/run.*.tsv', '/tmp/sa6/v2_rev15_16.py')

    arr0, pos0 = model.arrivals({k: v[0] for k, v in funcs0.items()})
    dep0 = {f'w{i}': arr0[f'w{i}'] - torus_dist((0, 0), pos0[f'w{i}']) for i in range(32)}
    pt0 = {f'w{i}': torus_dist(GT_POS[f'w{i}'][0], GT_POS[f'w{i}'][1]) for i in range(32)}

    base_rem = {w: [t - dep0[w] * DT for t in base_done[w]] for w in base_done}
    ns = len(base_done['w0'])
    orig_max = sum(max(base_done[w][s] for w in base_done) for s in range(ns)) / ns
    print(f'Baseline 32-seed mean max doneA = {orig_max:.4f}s')

    # ===== b0: Baseline + empirical Kraft launch tree ONLY =====
    f_b0 = copy.deepcopy(funcs0)
    la0_opt, d0_opt, pred0 = optimize_kraft_empirical(f_b0, base_rem, pt0)
    for w in la0_opt: f_b0[w] = (la0_opt[w], f_b0[w][1])
    bad = verify_round_a(f_b0, ref_cells, 'b0_retree_only')
    for c, tw, tt, pw, pt in bad:
        print(f'  [b0] fix risky pretill {c}: {tw}->{pw}')
        remove_pre_till(f_b0, tw, c); insert_till_at_cell(f_b0, pw, c)
    print(f'  b0 pred mean max doneA = {pred0:.4f}s (delta = {(pred0 - orig_max)*1000:+.1f}ms)')
    open('/tmp/sa6/b0_retree_only.py', 'w').write(retree.build(head0, f_b0, tail0, {k: v[0] for k, v in f_b0.items()}))

    # ===== b1: v2 (rev15 + rev16, keep w12 unreversed!) + Band 4 transfer (w17->w16->w15) + w16<->w20 RB swap + empirical Kraft tree =====
    f_b1 = copy.deepcopy(funcs0)
    fe1 = {w: GT_POS[w][0] for w in GT_POS}
    insert_till_at_cell(f_b1, 'w21', (26, 9))
    remove_pre_till(f_b1, 'w8', (29, 2))
    # w15: cols 29..22 FULL (24 cells, +1 cell (22,11) from w16)
    _, rb15 = split_round_a_b(f_b1['w15'][1])
    st15, ra15 = build_3wide_nw_chunk(
        start_col=29, end_col=22, S=32, xcas_start='xcas(East, 1)',
        first_fix='fsSW_NE', last_fix='fsSW_N', rb_start=rb_starts0['w15'])
    f_b1['w15'] = (f_b1['w15'][0], ra15 + rb15); set_launch_to(f_b1, 'w15', st15); fe1['w15'] = (29, 3)

    f_b1['w16'] = ([('S', 'w24'), ('S', 'w21'), ('S', 'w18'), ('S', 'w17')], f_b1['w16'][1])
    set_launch_to(f_b1, 'w17', (8, 25))
    insert_till_at_cell(f_b1, 'w24', (15, 25))
    remove_pre_till(f_b1, 'w24', (0, 28)); remove_pre_till(f_b1, 'w24', (0, 27))
    f_b1['w24'] = (f_b1['w24'][0], strip_leading_moves(f_b1['w24'][1])); set_launch_to(f_b1, 'w24', (14, 26))
    insert_till_at_cell(f_b1, 'w11', (0, 28)); insert_till_at_cell(f_b1, 'w11', (0, 27))

    # w16: cols 21..15 + (16,19) (22 cells)
    _, rb16 = split_round_a_b(f_b1['w16'][1])
    st16, ra16 = build_3wide_nw_chunk(
        start_col=21, end_col=15, S=32, extra_end_cell=(16, 19), water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w16'])
    f_b1['w16'] = (f_b1['w16'][0], ra16 + rb16); set_launch_to(f_b1, 'w16', st16); fe1['w16'] = (21, 11)

    # w17: cols 8..14 (21 cells)
    _, rb17 = split_round_a_b(f_b1['w17'][1])
    st17, ra17 = build_3wide_se_chunk(
        start_col=8, end_col=14, S=32, first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w17'])
    f_b1['w17'] = (f_b1['w17'][0], ra17 + rb17); set_launch_to(f_b1, 'w17', st17); fe1['w17'] = (8, 24)

    # ONLY swap w16 <-> w20 in Round B! (w16 (21,11)->(21,12) d=1; w20 (19,17)->(17,19) d=4!)
    # w15 finishes at 3.90s so 11 moves (0.36s) to (25,10) finishes at 4.18s (before harvest!)
    swaps1 = {'w16': 'w20', 'w20': 'w16'}
    apply_rb_swaps(f_b1, fe1, swaps1)
    pt1 = {f'w{i}': torus_dist(fe1[f'w{i}'], rb_starts0[swaps1.get(f'w{i}', f'w{i}')]) for i in range(32)}

    # Build rem samples from v2_done (32 seeds!) adjusted for the Band 4 transfer deltas:
    # From s2 vs v2: w15 +0.14s, w16 +0.25s, w17 -0.32s
    arr_v2, pos_v2 = model.arrivals({k: v[0] for k, v in retree.flatten(open('/tmp/sa6/v2_rev15_16.py').read())[1].items()})
    dep_v2 = {f'w{i}': arr_v2[f'w{i}'] - torus_dist((0, 0), pos_v2[f'w{i}']) for i in range(32)}
    b1_rem = {w: [t - dep_v2[w] * DT for t in v2_done[w]] for w in v2_done}
    b1_rem['w15'] = [t + 0.14 for t in b1_rem['w15']]
    b1_rem['w16'] = [t + 0.25 for t in b1_rem['w16']]
    b1_rem['w17'] = [t - 0.32 for t in b1_rem['w17']]

    la1_opt, d1_opt, pred1 = optimize_kraft_empirical(f_b1, b1_rem, pt1)
    for w in la1_opt: f_b1[w] = (la1_opt[w], f_b1[w][1])
    bad = verify_round_a(f_b1, ref_cells, 'b1_v2_xfer_retree')
    for c, tw, tt, pw, pt in bad:
        print(f'  [b1] fix risky pretill {c}: {tw}->{pw}')
        remove_pre_till(f_b1, tw, c); insert_till_at_cell(f_b1, pw, c)
    print(f'  b1 pred mean max doneA = {pred1:.4f}s (delta = {(pred1 - orig_max)*1000:+.1f}ms)')
    open('/tmp/sa6/b1_v2_xfer_retree.py', 'w').write(retree.build(head0, f_b1, tail0, {k: v[0] for k, v in f_b1.items()}))

    # ===== b2: b1 + 0-detour launch-flight pre-tills (w17->w19 3 cells, w5->w2 3 cells, w30->w11 1 cell) + empirical Kraft tree! =====
    f_b2 = copy.deepcopy(f_b1)
    # Re-create b1 pre-retree so we can add pre-tills cleanly on top of Kraft tree
    b2_rem = copy.deepcopy(b1_rem)
    # Planned 0-detour pre-tills (all strictly monotone shortest paths from (0,0)!):
    # 1) w17 ((0,0)->(8,25), East+South): passes (6,30)->(7,29)->(8,28)->(8,27) of w19! (4 cells of w19 = -132ms on w19!)
    #    Check monotone: (0,0)->(6,30) [6E,2S] -> (7,29) [1E,1S] -> (8,28) [1E,1S] -> (8,27) [1S] -> (8,25) [2S] = 8E, 7S = 15 = d0!
    # 2) w5 ((0,0)->(4,13), East+North): passes (0,9)->(0,10)->(0,11)->(0,12) of w2! (4 cells of w2 = -132ms on w2!)
    #    Check monotone: (0,0)->(0,9)->(0,10)->(0,11)->(0,12)->(4,13) = 4E, 13N = 17 = d0!
    # 3) w30 ((0,0)->(27,28), West+South): passes (0,28) of w11! (1 cell of w11 = -33ms on w11!)
    #    Wait: check if w30 arrives before w11 plants (0,28)!
    b2_rem['w19'] = [t - 4 * DT for t in b2_rem['w19']]
    b2_rem['w17'] = [t + 4 * DT for t in b2_rem['w17']]
    b2_rem['w2'] = [t - 4 * DT for t in b2_rem['w2']]
    b2_rem['w5'] = [t + 4 * DT for t in b2_rem['w5']]
    b2_rem['w11'] = [t - 1 * DT for t in b2_rem['w11']]
    b2_rem['w30'] = [t + 1 * DT for t in b2_rem['w30']]

    # Rebuild f_b2 cleanly from f_b1's bodies (before b1's launch tree)
    la2_opt, d2_opt, pred2 = optimize_kraft_empirical(f_b2, b2_rem, pt1)
    for w in la2_opt: f_b2[w] = (la2_opt[w], f_b2[w][1])
    add_zero_detour_pretill(f_b2, 'w17', 'w19', [(6, 30), (7, 29), (8, 28), (8, 27)])
    add_zero_detour_pretill(f_b2, 'w5', 'w2', [(0, 9), (0, 10), (0, 11), (0, 12)])
    add_zero_detour_pretill(f_b2, 'w30', 'w11', [(0, 28)])
    bad2 = verify_round_a(f_b2, ref_cells, 'b2_v2_xfer_pretill_retree')
    for c, tw, tt, pw, pt in bad2:
        print(f'  [b2] fix risky pretill {c}: {tw}->{pw}')
        remove_pre_till(f_b2, tw, c); insert_till_at_cell(f_b2, pw, c)
    print(f'  b2 pred mean max doneA = {pred2:.4f}s (delta = {(pred2 - orig_max)*1000:+.1f}ms)')
    open('/tmp/sa6/b2_v2_xfer_pretill_retree.py', 'w').write(retree.build(head0, f_b2, tail0, {k: v[0] for k, v in f_b2.items()}))

    # ===== b3: Standalone 0-detour pre-tills on UNMODIFIED baseline (Item #2 standalone!) =====
    # w22 -> w15: (29,3), (29,4), (28,4), (28,5) (4 cells, 0 detour on (0,0)->(28,11)!)
    # w5 -> w2: (0,9), (0,10), (0,11), (0,12) (4 cells, 0 detour on (0,0)->(4,13)!)
    # Fix backwards w24 -> w11 ((0,28),(0,27)) by moving (0,28) to w30 and (0,27) to w11!
    f_b3 = copy.deepcopy(funcs0)
    add_zero_detour_pretill(f_b3, 'w22', 'w15', [(29, 3), (29, 4), (28, 4), (28, 5)])
    add_zero_detour_pretill(f_b3, 'w5', 'w2', [(0, 9), (0, 10), (0, 11), (0, 12)])
    bad3 = verify_round_a(f_b3, ref_cells, 'b3_pretill_standalone')
    for c, tw, tt, pw, pt in bad3:
        print(f'  [b3] fix risky pretill {c}: {tw}->{pw}')
        remove_pre_till(f_b3, tw, c); insert_till_at_cell(f_b3, pw, c)
    open('/tmp/sa6/b3_pretill_standalone.py', 'w').write(retree.build(head0, f_b3, tail0, {k: v[0] for k, v in f_b3.items()}))

if __name__ == '__main__':
    main()
