import sys, re, copy, math
sys.path.insert(0, 'old/cactus_lb_g5/post8')
sys.path.insert(0, '/tmp/sa6')
import retree, model
from build_step1 import (
    D, N, step_pos, path_moves, mk_pretravel, split_round_a_b,
    get_spawn_pos, set_launch_to, insert_till_at_cell, remove_pre_till,
    build_3wide_nw_chunk, build_3wide_se_chunk
)

GT_POS = {
    'w0': ((1, 5), (2, 4)), 'w1': ((8, 2), (0, 1)), 'w2': ((4, 9), (6, 7)), 'w3': ((11, 5), (13, 2)),
    'w4': ((3, 13), (5, 12)), 'w5': ((4, 16), (2, 17)), 'w6': ((11, 9), (11, 9)), 'w7': ((19, 1), (20, 1)),
    'w8': ((18, 6), (17, 6)), 'w9': ((10, 14), (9, 15)), 'w10': ((2, 22), (1, 24)), 'w11': ((6, 22), (6, 21)),
    'w12': ((13, 15), (15, 14)), 'w13': ((21, 7), (23, 5)), 'w14': ((30, 1), (31, 30)), 'w15': ((22, 10), (25, 10)),
    'w16': ((16, 16), (17, 19)), 'w17': ((8, 24), (9, 28)), 'w18': ((5, 31), (4, 29)), 'w19': ((12, 24), (12, 19)),
    'w20': ((19, 17), (21, 12)), 'w21': ((27, 9), (30, 9)), 'w22': ((29, 11), (29, 2)), 'w23': ((22, 18), (23, 18)),
    'w24': ((14, 26), (15, 25)), 'w25': ((12, 31), (14, 30)), 'w26': ((28, 16), (29, 17)), 'w27': ((28, 18), (25, 19)),
    'w28': ((18, 31), (18, 29)), 'w29': ((31, 21), (27, 25)), 'w30': ((24, 31), (25, 24)), 'w31': ((30, 31), (29, 27)),
}

def torus_dist(a, b):
    dx = (b[0] - a[0]) % N
    dy = (b[1] - a[1]) % N
    return min(dx, N - dx) + min(dy, N - dy)

def get_action_times(funcs):
    sp = {}
    def walk(name, pos, t):
        cur = pos; act = t
        for k, a in funcs[name][0]:
            if k == 'M': cur = step_pos(cur, a); act += 1
            else: act += 1; walk(a, cur, act)
        sp[name] = (cur, act)
    walk('w0', (0, 0), 0)

    till_t = {}; plant_t = {}
    for i in range(32):
        w = f'w{i}'
        cur, act = sp[w]
        body = funcs[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        for idx in range(e_i):
            l = body[idx]
            if l.startswith('\t') and not l.startswith('\t\t'):
                s = l.strip()
                m = re.match(r'move\((\w+)\)$', s)
                if m: cur = step_pos(cur, m.group(1)); act += 1
                elif s == 'till()': till_t[cur] = (w, act); act += 1
                elif s == 'plant(Entities.Cactus)': plant_t[cur] = (w, act); act += 1
                elif s.startswith('use_item(') or s.startswith('swap('): act += 1
    return sp, till_t, plant_t

def verify_round_a(funcs, ref_cells, label):
    sp, till_t, plant_t = get_action_times(funcs)
    assert set(plant_t.keys()) == ref_cells, f'{label}: missing={ref_cells - set(plant_t.keys())} extra={set(plant_t.keys()) - ref_cells}'
    assert set(till_t.keys()) >= ref_cells, f'{label}: untilled={ref_cells - set(till_t.keys())}'
    bad = []
    for c, (pw, pt) in plant_t.items():
        tw, tt = till_t[c]
        if tw != pw and tt + 2 >= pt:
            bad.append((c, tw, tt, pw, pt))
    print(f'[OK] {label}: 725 planted, {len(till_t)} tilled, risky_pretills={len(bad)}')
    return bad

def strip_leading_moves(body):
    b = list(body)
    while b and re.match(r'\tmove\(\w+\)$', b[0]):
        b.pop(0)
    return b

def build_kraft_launch_tree(funcs, rem_sec, sd_sec=None):
    DT = 0.032922
    if sd_sec is None:
        sd_sec = {f'w{i}': 0.04 for i in range(32)}
    pos = get_spawn_pos(funcs)
    score = {w: rem_sec[w] + 1.0 * sd_sec.get(w, 0.04) for w in rem_sec}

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

def rematch_round_b(funcs, fix_end_map, est_doneA, rb_dur):
    DT = 0.032922
    rb_starts = {w: GT_POS[w][1] for w in GT_POS}
    ra_pre = {}; rb_body = {}
    for i in range(32):
        w = f'w{i}'
        body = funcs[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        ra_pre[w] = body[:e_i]
        rb_body[w] = body[rb_i:]

    fixed = {'w0', 'w19'}
    # Also fix any chunk whose pre-travel block has multi-exit 'elif c ==' (junction chunks)
    for i in range(32):
        w = f'w{i}'
        body = funcs[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        if any('elif c ==' in l or 'elif cur ==' in l for l in body[e_i:rb_i]):
            fixed.add(w)
    mov = [f'w{i}' for i in range(32) if f'w{i}' not in fixed]
    perm = {f'w{i}': f'w{i}' for i in range(32)}
    H = max(est_doneA.values()) + 0.05

    def cost(w, j):
        d = torus_dist(fix_end_map[w], rb_starts[j])
        self_harv_risk = max(0.0, 1.0 - max(0.0, (max(est_doneA.values()) - est_doneA[w]) / 0.12))
        arr_b = max(0.0, est_doneA[w] + d * DT - H) + self_harv_risk * (d * DT) * 0.5
        return arr_b + rb_dur[j] + 0.002 * d

    def obj():
        cs = [cost(w, perm[w]) for w in mov]
        return (max(cs), sum(math.exp((c - 2.5) / 0.03) for c in cs))

    improved = True
    while improved:
        improved = False
        cur_o = obj()
        for a in range(len(mov)):
            for b in range(a + 1, len(mov)):
                wa, wb = mov[a], mov[b]
                perm[wa], perm[wb] = perm[wb], perm[wa]
                no = obj()
                if no < cur_o: cur_o = no; improved = True
                else: perm[wa], perm[wb] = perm[wb], perm[wa]

    swaps = [(w, perm[w]) for w in mov if perm[w] != w]
    print(f'Round-B rematch swaps ({len(swaps)}): {swaps}')
    for i in range(32):
        w = f'w{i}'
        j = perm[w]
        if j != w:
            new_p = mk_pretravel(path_moves(fix_end_map[w], rb_starts[j]))
            rb_lines = [l.replace('if wA:', 'if False:') for l in rb_body[j]]
            funcs[w] = (funcs[w][0], ra_pre[w] + new_p + rb_lines)
    return perm

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    rb_starts0 = {w: GT_POS[w][1] for w in GT_POS}
    _, _, plant_t0 = get_action_times(funcs0)
    ref_cells = set(plant_t0.keys())
    assert len(ref_cells) == 725

    doneA0 = {'w0':3.705,'w1':4.061,'w2':4.177,'w3':3.871,'w4':4.125,'w5':3.987,'w6':4.174,'w7':4.127,
              'w8':4.091,'w9':4.211,'w10':4.206,'w11':4.107,'w12':4.238,'w13':4.244,'w14':4.064,'w15':4.255,
              'w16':4.167,'w17':4.234,'w18':3.941,'w19':4.199,'w20':4.133,'w21':4.162,'w22':3.969,'w23':4.212,
              'w24':4.222,'w25':4.234,'w26':4.205,'w27':4.183,'w28':4.147,'w29':4.202,'w30':4.029,'w31':3.784}
    sdA0 = {'w0':0.110,'w1':0.061,'w2':0.051,'w3':0.089,'w4':0.040,'w5':0.075,'w6':0.027,'w7':0.041,
            'w8':0.104,'w9':0.024,'w10':0.052,'w11':0.110,'w12':0.047,'w13':0.030,'w14':0.121,'w15':0.041,
            'w16':0.003,'w17':0.045,'w18':0.137,'w19':0.000,'w20':0.003,'w21':0.048,'w22':0.123,'w23':0.032,
            'w24':0.042,'w25':0.032,'w26':0.065,'w27':0.055,'w28':0.054,'w29':0.074,'w30':0.065,'w31':0.151}
    doneB0 = {'w0':2.509,'w1':2.453,'w2':2.544,'w3':2.505,'w4':2.578,'w5':2.457,'w6':2.589,'w7':2.582,
              'w8':2.468,'w9':2.591,'w10':2.559,'w11':2.485,'w12':2.509,'w13':2.580,'w14':2.533,'w15':2.544,
              'w16':2.603,'w17':2.478,'w18':2.569,'w19':2.517,'w20':2.573,'w21':2.535,'w22':2.470,'w23':2.473,
              'w24':2.508,'w25':2.483,'w26':2.499,'w27':2.522,'w28':2.485,'w29':2.502,'w30':2.467,'w31':2.559}
    DT = 0.032922

    def build_rev15_16_12(funcs):
        fix_end = {w: GT_POS[w][0] for w in GT_POS}
        insert_till_at_cell(funcs, 'w21', (26, 9))
        remove_pre_till(funcs, 'w8', (29, 2))
        _, rb15 = split_round_a_b(funcs['w15'][1])
        st15, ra15 = build_3wide_nw_chunk(
            start_col=29, end_col=22, S=32, xcas_start='xcas(East, 1)',
            first_fix='fsSW_NE', last_fix='fsSW_N', rb_start=rb_starts0['w15'], end_is_partial_col=[9, 10])
        funcs['w15'] = (funcs['w15'][0], ra15 + rb15)
        set_launch_to(funcs, 'w15', st15)
        fix_end['w15'] = (29, 3)

        funcs['w16'] = ([('S', 'w24'), ('S', 'w21'), ('S', 'w18'), ('S', 'w17')], funcs['w16'][1])
        set_launch_to(funcs, 'w17', (8, 25))
        insert_till_at_cell(funcs, 'w24', (15, 25))
        remove_pre_till(funcs, 'w24', (0, 28))
        remove_pre_till(funcs, 'w24', (0, 27))
        funcs['w24'] = (funcs['w24'][0], strip_leading_moves(funcs['w24'][1]))
        set_launch_to(funcs, 'w24', (14, 26))
        insert_till_at_cell(funcs, 'w11', (0, 28))
        insert_till_at_cell(funcs, 'w11', (0, 27))

        _, rb16 = split_round_a_b(funcs['w16'][1])
        st16, ra16 = build_3wide_nw_chunk(
            start_col=21, end_col=16, S=32, extra_start_cells=[(22, 11)], extra_end_cell=(16, 19),
            water_end=True, first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w16'])
        funcs['w16'] = (funcs['w16'][0], ra16 + rb16)
        set_launch_to(funcs, 'w16', st16)
        fix_end['w16'] = (21, 11)

        _, rb12 = split_round_a_b(funcs['w12'][1])
        rb12 = [l.replace('if wA:', 'if False:') for l in rb12]
        st12, ra12 = build_3wide_se_chunk(
            start_col=7, end_col=13, S=28, extra_end_cell=(13, 12),
            water_end=True, first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w12'])
        funcs['w12'] = (funcs['w12'][0], ra12 + rb12)
        set_launch_to(funcs, 'w12', st12)
        fix_end['w12'] = (7, 21)
        return fix_end

    # s1: rev15+16+12 + Round-B rematch
    f_s1 = copy.deepcopy(funcs0)
    fe1 = build_rev15_16_12(f_s1)
    est1 = dict(doneA0)
    est1.update({'w15': 3.764, 'w16': 3.884, 'w12': 4.086, 'w24': 4.180, 'w11': 4.180, 'w21': 4.186, 'w8': 4.051})
    rematch_round_b(f_s1, fe1, est1, doneB0)
    verify_round_a(f_s1, ref_cells, 's1_rev_rematch')
    open('/tmp/sa6/s1_rev_rematch.py', 'w').write(retree.build(head0, f_s1, tail0, {k: v[0] for k, v in f_s1.items()}))

    # s2: rev15+16+12 + balanced band transfers + Round-B rematch
    f_s2 = copy.deepcopy(funcs0)
    fe2 = build_rev15_16_12(f_s2)
    _, rb15 = split_round_a_b(f_s2['w15'][1])
    st15, ra15 = build_3wide_nw_chunk(
        start_col=29, end_col=22, S=32, xcas_start='xcas(East, 1)',
        first_fix='fsSW_NE', last_fix='fsSW_N', rb_start=rb_starts0['w15'])
    f_s2['w15'] = (f_s2['w15'][0], ra15 + rb15); set_launch_to(f_s2, 'w15', st15); fe2['w15'] = (29, 3)

    _, rb16 = split_round_a_b(f_s2['w16'][1])
    st16, ra16 = build_3wide_nw_chunk(
        start_col=21, end_col=15, S=32, extra_end_cell=(16, 19), water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w16'])
    f_s2['w16'] = (f_s2['w16'][0], ra16 + rb16); set_launch_to(f_s2, 'w16', st16); fe2['w16'] = (21, 11)

    _, rb17 = split_round_a_b(f_s2['w17'][1])
    st17, ra17 = build_3wide_se_chunk(
        start_col=8, end_col=14, S=32, first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w17'])
    f_s2['w17'] = (f_s2['w17'][0], ra17 + rb17); set_launch_to(f_s2, 'w17', st17); fe2['w17'] = (8, 24)

    _, rb13 = split_round_a_b(f_s2['w13'][1])
    st13, ra13 = build_3wide_nw_chunk(
        start_col=21, end_col=14, S=28, end_is_partial_col=[13, 14],
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w13'])
    f_s2['w13'] = (f_s2['w13'][0], ra13 + rb13); set_launch_to(f_s2, 'w13', st13); fe2['w13'] = (21, 7)

    _, rb12 = split_round_a_b(f_s2['w12'][1])
    st12, ra12_base = build_3wide_se_chunk(
        start_col=7, end_col=13, S=28, extra_end_cell=(13, 12), water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE', rb_start=rb_starts0['w12'])
    tl_idx = ra12_base.index('\ttl = get_time()')
    splice = ['\tmove(East)', '\ttill()', '\tplant(Entities.Cactus)', '\tmove(West)']
    ra12 = ra12_base[:tl_idx - 3] + splice + ra12_base[tl_idx - 3:]
    f_s2['w12'] = (f_s2['w12'][0], ra12 + rb12); set_launch_to(f_s2, 'w12', st12); fe2['w12'] = (7, 21)

    est2 = dict(est1)
    est2.update({'w15': 3.87, 'w16': 4.10, 'w17': 3.87, 'w13': 4.13, 'w12': 4.18})
    rematch_round_b(f_s2, fe2, est2, doneB0)
    verify_round_a(f_s2, ref_cells, 's2_rev_xfer_rematch')
    open('/tmp/sa6/s2_rev_xfer_rematch.py', 'w').write(retree.build(head0, f_s2, tail0, {k: v[0] for k, v in f_s2.items()}))

    # s3b: s1 + Kraft launch tree
    f_s3b = copy.deepcopy(f_s1)
    arr_s1, pos_s1 = model.arrivals({k: v[0] for k, v in f_s1.items()})
    rem_s1 = {f'w{i}': est1[f'w{i}'] - (arr_s1[f'w{i}'] - torus_dist((0, 0), pos_s1[f'w{i}'])) * DT for i in range(32)}
    la3b, d3b = build_kraft_launch_tree(f_s3b, rem_s1, sdA0)
    for w in la3b: f_s3b[w] = (la3b[w], f_s3b[w][1])
    bad = verify_round_a(f_s3b, ref_cells, 's3b_rev_retree')
    for c, tw, tt, pw, pt in bad:
        remove_pre_till(f_s3b, tw, c); insert_till_at_cell(f_s3b, pw, c)
    open('/tmp/sa6/s3b_rev_retree.py', 'w').write(retree.build(head0, f_s3b, tail0, {k: v[0] for k, v in f_s3b.items()}))

    # s3: s2 + Kraft launch tree
    f_s3 = copy.deepcopy(f_s2)
    arr_s2, pos_s2 = model.arrivals({k: v[0] for k, v in f_s2.items()})
    rem_s2 = {f'w{i}': est2[f'w{i}'] - (arr_s2[f'w{i}'] - torus_dist((0, 0), pos_s2[f'w{i}'])) * DT for i in range(32)}
    la3, d3 = build_kraft_launch_tree(f_s3, rem_s2, sdA0)
    for w in la3: f_s3[w] = (la3[w], f_s3[w][1])
    bad = verify_round_a(f_s3, ref_cells, 's3_rev_xfer_retree')
    for c, tw, tt, pw, pt in bad:
        remove_pre_till(f_s3, tw, c); insert_till_at_cell(f_s3, pw, c)
    open('/tmp/sa6/s3_rev_xfer_retree.py', 'w').write(retree.build(head0, f_s3, tail0, {k: v[0] for k, v in f_s3.items()}))

if __name__ == '__main__':
    main()
