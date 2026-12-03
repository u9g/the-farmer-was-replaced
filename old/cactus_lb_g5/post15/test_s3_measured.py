import sys, re, copy, math
sys.path.insert(0, 'old/cactus_lb_g5/post8')
sys.path.insert(0, '/tmp/sa6')
import retree, model
from build_step1 import (
    D, N, step_pos, path_moves, mk_pretravel, split_round_a_b,
    get_spawn_pos, set_launch_to, insert_till_at_cell, remove_pre_till,
    build_3wide_nw_chunk, build_3wide_se_chunk
)
from opt_round_a import GT_POS, torus_dist, get_action_times, verify_round_a, strip_leading_moves

DT = 0.032922

# Exact measured Round A times from 16-seed trace of s2_rev_xfer_rematch
S2_DONE_A = {
    'w0':3.716,'w1':4.040,'w2':4.191,'w3':3.860,'w4':4.112,'w5':3.989,'w6':4.167,'w7':4.131,
    'w8':4.029,'w9':4.203,'w10':4.190,'w11':4.159,'w12':4.139,'w13':4.139,'w14':4.063,'w15':3.904,
    'w16':4.142,'w17':3.897,'w18':3.914,'w19':4.199,'w20':4.133,'w21':4.204,'w22':3.958,'w23':4.226,
    'w24':4.181,'w25':4.224,'w26':4.207,'w27':4.193,'w28':4.147,'w29':4.212,'w30':3.999,'w31':3.768
}
S2_SD_A = {
    'w0':0.115,'w1':0.051,'w2':0.051,'w3':0.058,'w4':0.020,'w5':0.096,'w6':0.004,'w7':0.044,
    'w8':0.058,'w9':0.007,'w10':0.046,'w11':0.073,'w12':0.074,'w13':0.021,'w14':0.160,'w15':0.049,
    'w16':0.056,'w17':0.041,'w18':0.113,'w19':0.000,'w20':0.000,'w21':0.063,'w22':0.146,'w23':0.034,
    'w24':0.040,'w25':0.035,'w26':0.063,'w27':0.053,'w28':0.070,'w29':0.062,'w30':0.081,'w31':0.141
}
DONE_B0 = {
    'w0':2.509,'w1':2.453,'w2':2.544,'w3':2.505,'w4':2.578,'w5':2.457,'w6':2.589,'w7':2.582,
    'w8':2.468,'w9':2.591,'w10':2.559,'w11':2.485,'w12':2.509,'w13':2.580,'w14':2.533,'w15':2.544,
    'w16':2.603,'w17':2.478,'w18':2.569,'w19':2.517,'w20':2.573,'w21':2.535,'w22':2.470,'w23':2.473,
    'w24':2.508,'w25':2.483,'w26':2.499,'w27':2.522,'w28':2.485,'w29':2.502,'w30':2.467,'w31':2.559
}

def apply_rb_swaps(funcs, fix_end_map, swaps_dict):
    # swaps_dict: w -> orig_rb_chunk (only for w != swaps_dict[w], non-junction chunks!)
    rb_starts = {w: GT_POS[w][1] for w in GT_POS}
    ra_pre = {}; rb_body = {}
    for w in swaps_dict:
        body = funcs[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        ra_pre[w] = body[:e_i]
        rb_body[w] = body[rb_i:]
    for w, j in swaps_dict.items():
        if j != w:
            new_p = mk_pretravel(path_moves(fix_end_map[w], rb_starts[j]))
            rb_lines = [l.replace('if wA:', 'if False:') for l in rb_body[j]]
            funcs[w] = (funcs[w][0], ra_pre[w] + new_p + rb_lines)

def build_kraft_tree_with_pt_cap(funcs, rem_sec, sd_sec, k_sd, pt_dist, target_harv=4.22):
    """
    Build Kraft-optimal binary spawn tree at (0,0) minimizing max_w (d_w * DT + rem_sec[w] + k_sd * sd_sec[w]),
    WHILE ensuring d_w * DT + rem_sec[w] + max(0, pt_dist[w]*DT - 0.10) <= target_harv (so NO drone arrives late to Round B!).
    """
    pos = get_spawn_pos(funcs)
    # Effective score includes Round-B arrival constraint!
    score = {}
    for w in rem_sec:
        s_a = rem_sec[w] + k_sd * sd_sec[w]
        # Pre-travel moves happen after fixes (~doneA - 0.08); to arrive before harvest ~4.25s:
        s_b = rem_sec[w] + max(0.0, pt_dist[w] * DT - 0.14)
        score[w] = max(s_a, s_b)

    lo = max(score.values()) + 0.01
    hi = max(score.values()) + 15 * DT
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        s = 0.0; ok = True
        for w, sc in score.items():
            dm = int(math.floor((mid - sc) / DT))
            if dm < 1: ok = False; break
            s += 2.0 ** (-min(dm, 20))
        if ok and s <= 1.0 + 1e-12: hi = mid
        else: lo = mid

    depths = {w: max(1, min(14, int(math.floor((hi + 1e-6 - sc) / DT)))) for w, sc in score.items()}
    while True:
        cur_sum = sum(2.0 ** (-d) for d in depths.values())
        if cur_sum >= 1.0 - 1e-12: break
        cands = sorted(depths.keys(), key=lambda w: -(depths[w] * DT + score[w]))
        improved = False
        for w in cands:
            if depths[w] > 1 and cur_sum + 2.0 ** (-depths[w]) <= 1.0 + 1e-12:
                depths[w] -= 1; improved = True; break
        if not improved: break

    assert abs(sum(2.0 ** (-d) for d in depths.values()) - 1.0) < 1e-9
    by_d = {}
    for w, d in depths.items():
        by_d.setdefault(d, []).append(('L', w))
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
    return new_launch, depths

def add_zero_detour_pretill(funcs, tiller_w, target_w, cells_to_pretill):
    """
    Reroute tiller_w's launch walk from (0,0) to its body start pos through cells_to_pretill (in shortest-path order),
    doing till() at each cell, and remove till() at those cells from target_w!
    """
    sp = get_spawn_pos(funcs)[tiller_w]
    # Verify cells lie on a single monotone shortest path from (0,0) to sp
    d_tot = torus_dist((0, 0), sp)
    # Sort cells by distance from (0,0)
    ordered = sorted(cells_to_pretill, key=lambda c: torus_dist((0, 0), c))
    # Verify chaining distances sum to d_tot
    pts = [(0, 0)] + ordered + [sp]
    chain_d = sum(torus_dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    assert chain_d == d_tot, f'{tiller_w}->{target_w}: chain {chain_d} != {d_tot} for {ordered}'

    # Find last 'S' in tiller_w's launch
    launch = list(funcs[tiller_w][0])
    last_s = -1
    for idx, (k, a) in enumerate(launch):
        if k == 'S': last_s = idx
    # Must be at (0,0) at last_s (true for all Kraft-tree drones!)
    prefix_launch = launch[:last_s + 1]
    # Moves from (0,0) to ordered[0] go in launch; then till() and moves to next cells go at start of body!
    new_launch = prefix_launch + [('M', d) for d in path_moves((0, 0), ordered[0])]
    pre_body = []
    cur = ordered[0]
    for ci, c in enumerate(ordered):
        if ci > 0:
            for d in path_moves(cur, c):
                pre_body.append(f'\tmove({d})')
            cur = c
        pre_body.append('\ttill()')
    for d in path_moves(cur, sp):
        pre_body.append(f'\tmove({d})')
    funcs[tiller_w] = (new_launch, pre_body + list(funcs[tiller_w][1]))

    # Remove till() at each cell from target_w
    for c in ordered:
        remove_pre_till(funcs, target_w, c)

def build_s2_base(funcs0):
    rb_starts0 = {w: GT_POS[w][1] for w in GT_POS}
    f = copy.deepcopy(funcs0)
    fe = {w: GT_POS[w][0] for w in GT_POS}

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

    _, rb13 = split_round_a_b(f['w13'][1])
    st13, ra13 = build_3wide_nw_chunk(
        start_col=21, end_col=14, S=28, end_is_partial_col=[13, 14],
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w13'])
    f['w13'] = (f['w13'][0], ra13 + rb13); set_launch_to(f, 'w13', st13); fe['w13'] = (21, 7)

    _, rb12 = split_round_a_b(f['w12'][1])
    rb12 = [l.replace('if wA:', 'if False:') for l in rb12]
    st12, ra12_base = build_3wide_se_chunk(
        start_col=7, end_col=13, S=28, extra_end_cell=(13, 12), water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w12'])
    tl_idx = ra12_base.index('\ttl = get_time()')
    splice = ['\tmove(East)', '\ttill()', '\tplant(Entities.Cactus)', '\tmove(West)']
    ra12 = ra12_base[:tl_idx - 3] + splice + ra12_base[tl_idx - 3:]
    f['w12'] = (f['w12'][0], ra12 + rb12); set_launch_to(f, 'w12', st12); fe['w12'] = (7, 21)

    # Clean, safe Round-B swaps ONLY for the 3 reversed chunks:
    # w12 <-> w9: (7,21)->(9,15) d=8, (10,14)->(15,14) d=5
    # w16 <-> w20: (21,11)->(21,12) d=1, (19,17)->(17,19) d=4
    # w15 <-> w13: (29,3)->(23,5) d=8, (21,7)->(25,10) d=7
    swaps = {'w12': 'w9', 'w9': 'w12', 'w16': 'w20', 'w20': 'w16', 'w15': 'w13', 'w13': 'w15'}
    apply_rb_swaps(f, fe, swaps)
    pt_dist = {}
    for i in range(32):
        w = f'w{i}'
        j = swaps.get(w, w)
        pt_dist[w] = torus_dist(fe[w], rb_starts0[j])
    return f, fe, pt_dist

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    _, _, plant_t0 = get_action_times(funcs0)
    ref_cells = set(plant_t0.keys())

    f_m1, fe1, pt1 = build_s2_base(funcs0)
    verify_round_a(f_m1, ref_cells, 'm1_s2_clean_rb')
    open('/tmp/sa6/m1_s2_clean_rb.py', 'w').write(retree.build(head0, f_m1, tail0, {k: v[0] for k, v in f_m1.items()}))

    # Compute exact rem_sec from measured S2_DONE_A and s2's launch tree departures
    arr_s2, pos_s2 = model.arrivals({k: v[0] for k, v in f_m1.items()})
    rem_s2 = {f'w{i}': S2_DONE_A[f'w{i}'] - (arr_s2[f'w{i}'] - torus_dist((0, 0), pos_s2[f'w{i}'])) * DT for i in range(32)}

    for name, k_sd in [('m2_kraft_k05', 0.5), ('m3_kraft_k10', 1.0), ('m4_kraft_k15', 1.5)]:
        fm = copy.deepcopy(f_m1)
        la, depths = build_kraft_tree_with_pt_cap(fm, rem_s2, S2_SD_A, k_sd, pt1)
        for w in la: fm[w] = (la[w], fm[w][1])
        bad = verify_round_a(fm, ref_cells, name)
        for c, tw, tt, pw, pt in bad:
            print(f'  [{name}] fixing risky pretill {c}: {tw}->{pw}')
            remove_pre_till(fm, tw, c); insert_till_at_cell(fm, pw, c)
        open(f'/tmp/sa6/{name}.py', 'w').write(retree.build(head0, fm, tail0, {k: v[0] for k, v in fm.items()}))
        # Show top 8 estimated doneA
        top = sorted([(depths[w]*DT + rem_s2[w], depths[w], S2_SD_A[w], w) for w in depths], reverse=True)[:8]
        print(f'  [{name}] top8: ' + ', '.join(f'{w}:{v:.3f}(d{d})' for v, d, sd, w in top))

    # m5: m3 + 0-detour launch-flight pre-tills (w3->w19 (10,0), w11->w10 [(1,22),(2,22)])
    # Also check what slack drones in m3 pass over late chunks!
    fm5 = copy.deepcopy(f_m1)
    # First add 0-detour pre-tills, update rem_s2 accordingly, THEN refit Kraft tree!
    rem5 = dict(rem_s2)
    # w3 (rem=3.630, very slack!) passes (10,0) of w19 (rem=4.001) -> -1 till on w19 (-0.033s), +1 till on w3 (+0.033s)!
    # Also check w30/w31/w15/w18/w22/w0 passing over late chunks w23, w25, w29, w26, w21, w9, w19, w27, w2, w10!
    _, till_t1, plant_t1 = get_action_times(fm5)
    sp1 = get_spawn_pos(fm5)
    print('\n=== 0-DETOUR PRE-TILLS FROM SLACK (rem < 3.88) TO LATE (rem > 3.96) IN m1 ===')
    for i in range(32):
        w = f'w{i}'
        if rem_s2[w] >= 3.88: continue
        d0 = torus_dist((0, 0), sp1[w])
        hits = {}
        for c, (pw, pt) in plant_t1.items():
            tw, tt = till_t1[c]
            if tw != pw or pw == w or rem_s2[pw] < 3.96: continue
            if torus_dist((0, 0), c) + torus_dist(c, sp1[w]) == d0:
                hits.setdefault(pw, []).append(c)
        if hits:
            print(f'  {w} (rem={rem_s2[w]:.3f}, ->{sp1[w]}): {hits}')

    # Apply safe 0-detour pre-tills on m5: w3 -> w19 [(10,0)]
    # First build Kraft tree with rem5 updated, then apply pre-till (since Kraft tree spawns all at (0,0)!)
    rem5['w19'] -= DT; rem5['w3'] += DT
    la5, d5 = build_kraft_tree_with_pt_cap(fm5, rem5, S2_SD_A, 1.0, pt1)
    for w in la5: fm5[w] = (la5[w], fm5[w][1])
    add_zero_detour_pretill(fm5, 'w3', 'w19', [(10, 0)])
    bad5 = verify_round_a(fm5, ref_cells, 'm5_kraft_pretill')
    for c, tw, tt, pw, pt in bad5:
        remove_pre_till(fm5, tw, c); insert_till_at_cell(fm5, pw, c)
    open('/tmp/sa6/m5_kraft_pretill.py', 'w').write(retree.build(head0, fm5, tail0, {k: v[0] for k, v in fm5.items()}))

if __name__ == '__main__':
    main()
