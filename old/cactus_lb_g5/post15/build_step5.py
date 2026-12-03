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
from test_empirical_kraft import extract_per_seed_done_a
from build_step2 import add_pretills_any_detour
from build_step4 import build_b2_bodies

DT = 0.032922

def optimize_kraft_capped(funcs, rem_samples, pt_dist, hard_max_d):
    """Exact empirical Kraft optimizer with hard per-drone max depth caps (zero Round-B arrival regressions!)."""
    ws = [f'w{i}' for i in range(32)]
    ns = len(rem_samples['w0'])
    pos = get_spawn_pos(funcs)
    depths = {w: 5 for w in ws}
    mean_rem = {w: sum(rem_samples[w]) / ns for w in ws}

    def eval_obj(d):
        tot = 0.0
        for s in range(ns):
            mx = 0.0
            for w in ws:
                v = d[w] * DT + rem_samples[w][s]
                if v > mx: mx = v
            tot += mx
        pen = 0.0
        for w in ws:
            if d[w] > hard_max_d[w]:
                pen += 1.0 * (d[w] - hard_max_d[w])
            v = d[w] * DT + mean_rem[w]
            pen += 0.0001 * math.exp((v - 4.10) / 0.04)
        return tot / ns + pen

    cur = eval_obj(depths)
    for it in range(250):
        best_move = None
        best_val = cur - 1e-7
        for i in range(32):
            u = ws[i]
            for j in range(i + 1, 32):
                v = ws[j]
                if depths[u] == depths[v]: continue
                depths[u], depths[v] = depths[v], depths[u]
                val = eval_obj(depths)
                if val < best_val: best_val = val; best_move = ('swap', u, v)
                depths[u], depths[v] = depths[v], depths[u]

        by_d = {}
        for w in ws: by_d.setdefault(depths[w], []).append(w)
        for d, grp in by_d.items():
            if d <= 2 or len(grp) < 3: continue
            s_grp = sorted(grp, key=lambda w: -(depths[w] * DT + mean_rem[w]))
            for u in s_grp[:4]:
                cands = [w for w in s_grp[-8:] if w != u]
                for a in range(len(cands)):
                    for b in range(a + 1, len(cands)):
                        v1, v2 = cands[a], cands[b]
                        depths[u] -= 1; depths[v1] += 1; depths[v2] += 1
                        val = eval_obj(depths)
                        if val < best_val: best_val = val; best_move = ('p1d2', u, v1, v2)
                        depths[u] += 1; depths[v1] -= 1; depths[v2] -= 1

        for d, grp in by_d.items():
            if d <= 2 or len(grp) < 2 or (d - 2) not in by_d: continue
            s_grp = sorted(grp, key=lambda w: -(depths[w] * DT + mean_rem[w]))[:4]
            for a in range(len(s_grp)):
                for b in range(a + 1, len(s_grp)):
                    u1, u2 = s_grp[a], s_grp[b]
                    for v in by_d[d - 2]:
                        depths[u1] -= 1; depths[u2] -= 1; depths[v] += 1
                        val = eval_obj(depths)
                        if val < best_val: best_val = val; best_move = ('p2d1', u1, u2, v)
                        depths[u1] += 1; depths[u2] += 1; depths[v] -= 1

        if best_move is None: break
        cur = best_val
        if best_move[0] == 'swap':
            _, u, v = best_move; depths[u], depths[v] = depths[v], depths[u]
        elif best_move[0] == 'p1d2':
            _, u, v1, v2 = best_move; depths[u] -= 1; depths[v1] += 1; depths[v2] += 1
        elif best_move[0] == 'p2d1':
            _, u1, u2, v = best_move; depths[u1] -= 1; depths[u2] -= 1; depths[v] += 1

    assert abs(sum(2.0 ** (-d) for d in depths.values()) - 1.0) < 1e-9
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
    pred_max = sum(max(depths[w] * DT + rem_samples[w][s] for w in ws) for s in range(ns)) / ns
    return new_launch, depths, pred_max

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    _, _, plant_t0 = get_action_times(funcs0)
    ref_cells = set(plant_t0.keys())

    b2_done = extract_per_seed_done_a('/tmp/sa6/b2_tr/run.*.tsv', '/tmp/sa6/b2_v2_xfer_pretill_retree.py')
    _, funcs_b2, _ = retree.flatten(open('/tmp/sa6/b2_v2_xfer_pretill_retree.py').read())
    arr_b2, pos_b2 = model.arrivals({k: v[0] for k, v in funcs_b2.items()})
    dep_b2 = {f'w{i}': arr_b2[f'w{i}'] - torus_dist((0, 0), pos_b2[f'w{i}']) for i in range(32)}
    b2_rem = {w: [t - dep_b2[w] * DT for t in b2_done[w]] for w in b2_done}
    ns = len(b2_done['w0'])

    # Hard caps protecting ALL long-pretravel & pre-tiller drones!
    # Baseline pt_dists: w1=9, w15=11 (or 7 w/ swap), w22=9, w29=8, w30=8, w20=7(->4), w19=5, w17=5, w3=5, w31=5
    def make_caps(pt_dist):
        caps = {}
        for i in range(32):
            w = f'w{i}'
            m = sum(b2_rem[w]) / ns
            # Ensure m + d*DT + pt_dist[w]*DT <= 4.30 (i.e. arrives BEFORE harvest!)
            # For drones with pt_dist <= 4, allow up to 10; for pt_dist >= 6, tighten!
            if pt_dist[w] >= 7:
                c = int(math.floor((4.28 - m - pt_dist[w] * DT + 0.08) / DT))
                caps[w] = max(4, min(6, c))
            else:
                caps[w] = 10
        # Also keep w14 <= 5 (junction sd=0.12)
        caps['w14'] = min(caps['w14'], 5)
        caps['w15'] = min(caps['w15'], 5)
        caps['w22'] = min(caps['w22'], 6)
        return caps

    def save_with_dynwat(path, text, thresh=None):
        if thresh is not None:
            text = text.replace('if get_time() > 6.0:', f'if get_time() > {thresh}:')
        open(path, 'w').write(text)

    # f1: b2 + capped Kraft refit on b2's own 32-seed trace (+ dynwat 5.92)
    ff1, _, pt1 = build_b2_bodies(funcs0, drop_w9_pretill=False, swap_15_21=False)
    caps1 = make_caps(pt1)
    la1, d1, pred1 = optimize_kraft_capped(ff1, b2_rem, pt1, caps1)
    for w in la1: ff1[w] = (la1[w], ff1[w][1])
    add_pretills_any_detour(ff1, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
    add_pretills_any_detour(ff1, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
    add_pretills_any_detour(ff1, 'w30', [('w11', (0, 28))])
    verify_round_a(ff1, ref_cells, 'f1_b2_capped_refit')
    print(f'  [f1] pred={pred1:.4f}s d12={d1["w12"]} d13={d1["w13"]} d15={d1["w15"]} d22={d1["w22"]} d26={d1["w26"]} d29={d1["w29"]}')
    save_with_dynwat('/tmp/sa6/f1_b2_capped_refit.py', retree.build(head0, ff1, tail0, {k: v[0] for k, v in ff1.items()}), 5.92)

    # f2: f1 + drop backwards w9->w10 + add 0-detour w16->w13 (21,7),(21,8) + capped Kraft refit!
    ff2, _, pt2 = build_b2_bodies(funcs0, drop_w9_pretill=True, swap_15_21=False)
    rem2 = copy.deepcopy(b2_rem)
    rem2['w9'] = [t - DT for t in rem2['w9']]
    rem2['w10'] = [t + DT for t in rem2['w10']]
    rem2['w13'] = [t - 2 * DT for t in rem2['w13']]
    rem2['w16'] = [t + 2 * DT for t in rem2['w16']]
    caps2 = make_caps(pt2)
    caps2['w16'] = 4  # guarantee w16 arrives >= 2 actions before w13!
    la2, d2, pred2 = optimize_kraft_capped(ff2, rem2, pt2, caps2)
    for w in la2: ff2[w] = (la2[w], ff2[w][1])
    add_pretills_any_detour(ff2, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
    add_pretills_any_detour(ff2, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
    add_pretills_any_detour(ff2, 'w30', [('w11', (0, 28))])
    add_pretills_any_detour(ff2, 'w16', [('w13', (21, 7)), ('w13', (21, 8))])
    bad2 = verify_round_a(ff2, ref_cells, 'f2_b2_w9_w16_capped')
    for c, tw, tt, pw, pt_t in bad2:
        if tt + 1 >= pt_t:
            print(f'  [f2] fix risky {c}: {tw}({tt})->{pw}({pt_t})')
            remove_pre_till(ff2, tw, c); insert_till_at_cell(ff2, pw, c)
    print(f'  [f2] pred={pred2:.4f}s d12={d2["w12"]} d13={d2["w13"]} d15={d2["w15"]} d16={d2["w16"]} d22={d2["w22"]}')
    save_with_dynwat('/tmp/sa6/f2_b2_w9_w16_capped.py', retree.build(head0, ff2, tail0, {k: v[0] for k, v in ff2.items()}), 5.92)

    # f3: f2 + w15<->w21 RB swap (7 moves for w15, 3 for w21!)
    ff3, _, pt3 = build_b2_bodies(funcs0, drop_w9_pretill=True, swap_15_21=True)
    caps3 = make_caps(pt3)
    caps3['w16'] = 4
    la3, d3, pred3 = optimize_kraft_capped(ff3, rem2, pt3, caps3)
    for w in la3: ff3[w] = (la3[w], ff3[w][1])
    add_pretills_any_detour(ff3, 'w17', [('w19', (6, 30)), ('w19', (7, 29)), ('w19', (8, 28)), ('w19', (8, 27))])
    add_pretills_any_detour(ff3, 'w5', [('w2', (0, 9)), ('w2', (0, 10)), ('w2', (0, 11)), ('w2', (0, 12))])
    add_pretills_any_detour(ff3, 'w30', [('w11', (0, 28))])
    add_pretills_any_detour(ff3, 'w16', [('w13', (21, 7)), ('w13', (21, 8))])
    bad3 = verify_round_a(ff3, ref_cells, 'f3_f2_swap15_21')
    for c, tw, tt, pw, pt_t in bad3:
        if tt + 1 >= pt_t:
            print(f'  [f3] fix risky {c}: {tw}({tt})->{pw}({pt_t})')
            remove_pre_till(ff3, tw, c); insert_till_at_cell(ff3, pw, c)
    print(f'  [f3] pred={pred3:.4f}s d12={d3["w12"]} d13={d3["w13"]} d15={d3["w15"]} d16={d3["w16"]} d22={d3["w22"]}')
    save_with_dynwat('/tmp/sa6/f3_f2_swap15_21.py', retree.build(head0, ff3, tail0, {k: v[0] for k, v in ff3.items()}), 5.92)

    # f4: b2 + ONLY w15<->w21 RB swap + dynwat 5.92 (directly on funcs_b2!)
    ff4 = copy.deepcopy(funcs_b2)
    fe4 = {w: GT_POS[w][0] for w in GT_POS}
    fe4['w15'] = (29, 3); fe4['w16'] = (21, 11); fe4['w17'] = (8, 24)
    apply_rb_swaps(ff4, fe4, {'w15': 'w21', 'w21': 'w15'})
    verify_round_a(ff4, ref_cells, 'f4_b2_swap15_21_only')
    save_with_dynwat('/tmp/sa6/f4_b2_swap15_21_only.py', retree.build(head0, ff4, tail0, {k: v[0] for k, v in ff4.items()}), 5.92)

if __name__ == '__main__':
    main()
