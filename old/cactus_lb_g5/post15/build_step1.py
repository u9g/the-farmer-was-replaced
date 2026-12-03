import sys, re, copy
sys.path.insert(0, 'old/cactus_lb_g5/post8')
import retree

D = {'North': (0, 1), 'South': (0, -1), 'East': (1, 0), 'West': (-1, 0)}
N = 32

def step_pos(p, d):
    dx, dy = D[d]
    return ((p[0] + dx) % N, (p[1] + dy) % N)

def path_moves(a, b):
    dx = (b[0] - a[0]) % N
    dy = (b[1] - a[1]) % N
    mv = []
    mv += ['East'] * dx if dx <= 16 else ['West'] * (N - dx)
    mv += ['North'] * dy if dy <= 16 else ['South'] * (N - dy)
    return mv

def mk_pretravel(moves):
    # Generates the exact nested if-tree + P.append + wuT + signal + for q in P block
    lines = ['\te = tl + 0.9345', '\tP = []']
    if moves:
        for i, d in enumerate(moves):
            ind = '\t' * (i + 1)
            lines.append(f'{ind}if get_time() < e:')
            lines.append(f'{ind}\tmove({d})')
        for i in range(len(moves) - 1, -1, -1):
            ind = '\t' * (i + 1)
            rem = moves[i:]
            tup = ', '.join(rem) + ','
            lines.append(f'{ind}else:')
            lines.append(f'{ind}\tP.append(({tup}))')
    lines += [
        '\twuT = tl + 0.9676',
        '\twhile get_time() < wuT:',
        '\t\tpass',
        '\tif (get_time() // WDT) - num_items(Items.Water) >= NSIG:',
        '\t\tif get_entity_type() == Entities.Cactus:',
        '\t\t\tharvest()',
        '\t\telse:',
        '\t\t\tuse_item(Items.Water)',
        '\telse:',
        '\t\tuse_item(Items.Water)',
        '\tfor q in P:',
        '\t\tfor d in q:',
        '\t\t\tmove(d)',
        '\thb = 0',
    ]
    return lines

def split_round_a_b(body):
    # Split body into (round_a_before_hb, round_b_from_while_num_items)
    rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
    return body[:rb_i], body[rb_i:]

def get_spawn_pos(funcs):
    sp = {}
    def walk(name, pos):
        cur = pos
        for k, a in funcs[name][0]:
            if k == 'M':
                cur = step_pos(cur, a)
            else:
                walk(a, cur)
        sp[name] = cur
    walk('w0', (0, 0))
    return sp

def get_rb_starts(funcs):
    sp = get_spawn_pos(funcs)
    out = {}
    for i in range(32):
        w = f'w{i}'
        cur = sp[w]
        body = funcs[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next((idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +')), rb_i)
        for idx in range(e_i):
            l = body[idx]
            if l.startswith('\t') and not l.startswith('\t\t'):
                m = re.match(r'\tmove\((\w+)\)$', l)
                if m:
                    cur = step_pos(cur, m.group(1))
        p_moves = []
        for l in body[e_i:rb_i]:
            m = re.search(r'P\.append\(\(([^)]+)\)\)', l)
            if m:
                p_moves = [x.strip() for x in m.group(1).split(',') if x.strip()]
        for d in p_moves:
            cur = step_pos(cur, d)
        out[w] = cur
    return out

def verify_script(text, ref_cells, ref_rb_starts, label):
    head, funcs, tail = retree.flatten(text)
    sp = get_spawn_pos(funcs)
    planted = {}
    tilled = {}
    for i in range(32):
        w = f'w{i}'
        cur = sp[w]
        body = funcs[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next((idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +')), rb_i)
        for idx in range(e_i):
            l = body[idx]
            if l.startswith('\t') and not l.startswith('\t\t'):
                s = l.strip()
                m = re.match(r'move\((\w+)\)$', s)
                if m:
                    cur = step_pos(cur, m.group(1))
                elif s == 'till()':
                    assert cur not in tilled, f'{label}: double till at {cur} by {tilled[cur]} and {w}'
                    tilled[cur] = w
                elif s == 'plant(Entities.Cactus)':
                    assert cur not in planted, f'{label}: double plant at {cur} by {planted[cur]} and {w}'
                    planted[cur] = w
    assert set(planted.keys()) == ref_cells, f'{label}: planted mismatch missing={ref_cells - set(planted.keys())} extra={set(planted.keys()) - ref_cells}'
    assert set(tilled.keys()) >= ref_cells, f'{label}: untilled cells {ref_cells - set(tilled.keys())}'
    rb = get_rb_starts(funcs)
    for w in ref_rb_starts:
        assert rb[w] == ref_rb_starts[w], f'{label}: {w} rb_start {rb[w]} != {ref_rb_starts[w]}'
    print(f'[OK] {label}: {len(planted)} planted, {len(tilled)} tilled, all 32 rb_starts match!')

def set_launch_to(funcs, w, target_pos):
    # Replace final moves of w's launch (after last spawn) to go from last spawn pos to target_pos
    # First find where w is spawned
    spawn_at = {}
    def walk(name, pos):
        spawn_at[name] = pos
        cur = pos
        for k, a in funcs[name][0]:
            if k == 'M': cur = step_pos(cur, a)
            else: walk(a, cur)
    walk('w0', (0, 0))
    launch = list(funcs[w][0])
    # Find index after last 'S'
    last_s = -1
    cur = spawn_at[w]
    for idx, (k, a) in enumerate(launch):
        if k == 'M': cur = step_pos(cur, a)
        else: last_s = idx
    # Recompute cur at last_s
    cur = spawn_at[w]
    for idx in range(last_s + 1):
        k, a = launch[idx]
        if k == 'M': cur = step_pos(cur, a)
    new_launch = launch[:last_s + 1] + [('M', d) for d in path_moves(cur, target_pos)]
    funcs[w] = (new_launch, funcs[w][1])

def insert_till_at_cell(funcs, w, target_cell):
    sp = get_spawn_pos(funcs)[w]
    body = list(funcs[w][1])
    cur = sp
    for idx, l in enumerate(body):
        if 'while num_items(Items.Cactus)' in l: break
        if l.startswith('\t') and not l.startswith('\t\t'):
            s = l.strip()
            m = re.match(r'move\((\w+)\)$', s)
            if m: cur = step_pos(cur, m.group(1))
            elif s == 'plant(Entities.Cactus)' and cur == target_cell:
                assert body[idx-1].strip() != 'till()', f'{w} already tills {target_cell}'
                body.insert(idx, '\ttill()')
                funcs[w] = (funcs[w][0], body)
                return
    raise RuntimeError(f'{w} does not plant {target_cell}')

def remove_pre_till(funcs, w, target_cell):
    # Remove a pre-till at target_cell from w (and collapse moves if it was at start of body)
    sp = get_spawn_pos(funcs)[w]
    body = list(funcs[w][1])
    cur = sp
    for idx, l in enumerate(body):
        if 'while num_items(Items.Cactus)' in l: break
        if l.startswith('\t') and not l.startswith('\t\t'):
            s = l.strip()
            m = re.match(r'move\((\w+)\)$', s)
            if m: cur = step_pos(cur, m.group(1))
            elif s == 'till()' and cur == target_cell:
                del body[idx]
                funcs[w] = (funcs[w][0], body)
                return
    raise RuntimeError(f'{w} does not till {target_cell}')

def build_3wide_nw_chunk(start_col, end_col, S, extra_start_cells=None, extra_end_cell=None,
                         water_end=False, xcas_start=None, first_fix='fsSW_NE', last_fix='fsSW_NE',
                         rb_start=None, start_is_partial_col=None, end_is_partial_col=None,
                         pretilled=set()):
    """
    Build a 3-wide diagonal band (x + y in {S-1, S, S+1}) walking NW from start_col down to end_col (start_col > end_col).
    Each full column x has y in [S-1-x, S-x, S+1-x], planted bottom-to-top.
    Returns (start_pos, body_round_a_lines).
    """
    # Build ordered list of (cell, is_watered_post_tl, is_xcas)
    cells = []
    if extra_start_cells:
        cells.extend(extra_start_cells)
    for x in range(start_col, end_col - 1, -1):
        if start_is_partial_col and x == start_col:
            ys = start_is_partial_col
        elif end_is_partial_col and x == end_col:
            ys = end_is_partial_col
        else:
            ys = [S - 1 - x, S - x, S + 1 - x]
        for y in ys:
            cells.append((x, y))
    start_pos = cells[0]
    cur = start_pos
    lines = []
    for ci, c in enumerate(cells):
        for d in path_moves(cur, c):
            lines.append(f'\tmove({d})')
        cur = c
        if c not in pretilled:
            lines.append('\ttill()')
        lines.append('\tplant(Entities.Cactus)')
        if ci == 0 and xcas_start:
            lines.append(f'\t{xcas_start}')
    if water_end and extra_end_cell is not None:
        lines.append('\ttl = get_time()')
        for d in path_moves(cur, extra_end_cell):
            lines.append(f'\tmove({d})')
        cur = extra_end_cell
        if extra_end_cell not in pretilled:
            lines.append('\ttill()')
        lines.append('\twA = use_item(Items.Water, 4)')
        lines.append('\tplant(Entities.Cactus)')
    else:
        if extra_end_cell is not None:
            for d in path_moves(cur, extra_end_cell):
                lines.append(f'\tmove({d})')
            cur = extra_end_cell
            if extra_end_cell not in pretilled:
                lines.append('\ttill()')
            lines.append('\tplant(Entities.Cactus)')
        lines.append('\ttl = get_time()')

    # Fix SE from end_col to start_col along middle cells (x, S - x)
    # Wait: only fix columns that have a middle cell owned by this chunk
    mids = [(x, S - x) for x in range(end_col, start_col + 1)]
    for mi, mpos in enumerate(mids):
        for d in path_moves(cur, mpos):
            lines.append(f'\tmove({d})')
        cur = mpos
        if mi == 0:
            lines.append(f'\t{first_fix}()')
        elif mi == len(mids) - 1:
            lines.append(f'\t{last_fix}()')
        else:
            lines.append('\tfSW_NE()')
    lines += mk_pretravel(path_moves(cur, rb_start))
    return start_pos, lines

def build_3wide_se_chunk(start_col, end_col, S, extra_start_cells=None, extra_end_cell=None,
                         water_end=False, first_fix='fsSW_NE', last_fix='fsSW_NE',
                         rb_start=None, start_is_partial_col=None, end_is_partial_col=None,
                         pretilled=set()):
    """
    Build a 3-wide diagonal band (x + y in {S-1, S, S+1}) walking SE from start_col up to end_col (start_col < end_col).
    Each full column x has y in [S+1-x, S-x, S-1-x], planted top-to-bottom.
    Fixes NW from end_col down to start_col.
    """
    cells = []
    if extra_start_cells:
        cells.extend(extra_start_cells)
    for x in range(start_col, end_col + 1):
        if start_is_partial_col and x == start_col:
            ys = start_is_partial_col
        elif end_is_partial_col and x == end_col:
            ys = end_is_partial_col
        else:
            ys = [S + 1 - x, S - x, S - 1 - x]
        for y in ys:
            cells.append((x, y))
    start_pos = cells[0]
    cur = start_pos
    lines = []
    for c in cells:
        for d in path_moves(cur, c):
            lines.append(f'\tmove({d})')
        cur = c
        if c not in pretilled:
            lines.append('\ttill()')
        lines.append('\tplant(Entities.Cactus)')
    if water_end and extra_end_cell is not None:
        lines.append('\ttl = get_time()')
        for d in path_moves(cur, extra_end_cell):
            lines.append(f'\tmove({d})')
        cur = extra_end_cell
        if extra_end_cell not in pretilled:
            lines.append('\ttill()')
        lines.append('\twA = use_item(Items.Water, 4)')
        lines.append('\tplant(Entities.Cactus)')
    else:
        if extra_end_cell is not None:
            for d in path_moves(cur, extra_end_cell):
                lines.append(f'\tmove({d})')
            cur = extra_end_cell
            if extra_end_cell not in pretilled:
                lines.append('\ttill()')
            lines.append('\tplant(Entities.Cactus)')
        lines.append('\ttl = get_time()')

    mids = [(x, S - x) for x in range(end_col, start_col - 1, -1)]
    for mi, mpos in enumerate(mids):
        for d in path_moves(cur, mpos):
            lines.append(f'\tmove({d})')
        cur = mpos
        if mi == 0:
            lines.append(f'\t{first_fix}()')
        elif mi == len(mids) - 1:
            lines.append(f'\t{last_fix}()')
        else:
            lines.append('\tfSW_NE()')
    lines += mk_pretravel(path_moves(cur, rb_start))
    return start_pos, lines

def main():
    base_text = open('cactus_lb_entry.py').read()
    head0, funcs0, tail0 = retree.flatten(base_text)
    rb_starts0 = get_rb_starts(funcs0)

    # Collect ref planted cells
    sp0 = get_spawn_pos(funcs0)
    ref_cells = set()
    for i in range(32):
        w = f'w{i}'
        cur = sp0[w]
        body = funcs0[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next((idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +')), rb_i)
        for idx in range(e_i):
            l = body[idx]
            if l.startswith('\t') and not l.startswith('\t\t'):
                s = l.strip()
                m = re.match(r'move\((\w+)\)$', s)
                if m: cur = step_pos(cur, m.group(1))
                elif s == 'plant(Entities.Cactus)': ref_cells.add(cur)
    assert len(ref_cells) == 725, len(ref_cells)

    def apply_rev15(funcs):
        # 1. w21 tills (26,9) itself; w8 drops pre-till of (29,2)
        insert_till_at_cell(funcs, 'w21', (26, 9))
        remove_pre_till(funcs, 'w8', (29, 2))
        # Also remove w8's extra moves if any? w8's (29,2) was on shortest path (0,0)->(17,2), no extra moves!
        _, rb15 = split_round_a_b(funcs['w15'][1])
        st15, ra15 = build_3wide_nw_chunk(
            start_col=29, end_col=22, S=32,
            xcas_start='xcas(East, 1)',
            first_fix='fsSW_NE', last_fix='fsSW_N',
            rb_start=rb_starts0['w15'],
            end_is_partial_col=[9, 10],
        )
        funcs['w15'] = (funcs['w15'][0], ra15 + rb15)
        set_launch_to(funcs, 'w15', st15)

    def apply_rev16(funcs):
        # Move w17 spawn from (8,25) back to (0,0) inside w16 so w16 goes straight to (22,11)
        # Currently w16 launch: [('S','w24'),('S','w21'),('S','w18'), 8E, 7S, ('S','w17'), 7E]
        funcs['w16'] = ([('S', 'w24'), ('S', 'w21'), ('S', 'w18'), ('S', 'w17')], funcs['w16'][1])
        set_launch_to(funcs, 'w17', (8, 25))
        # w24 tills (15,25) itself, and w24 drops pre-tills (0,28),(0,27) giving them back to w11!
        insert_till_at_cell(funcs, 'w24', (15, 25))
        remove_pre_till(funcs, 'w24', (0, 28))
        remove_pre_till(funcs, 'w24', (0, 27))
        # Collapse w24's launch directly to (14,26) instead of via (0,28),(0,27)!
        # Wait: currently w24 launch goes to (0,28), then body has move(South), 14E, 1S to (14,26).
        # After removing the 2 till()s at lines 0 and 2 of w24 body, let's strip leading moves of w24 body and set launch to (14,26)!
        b24 = list(funcs['w24'][1])
        while b24 and re.match(r'\tmove\(\w+\)$', b24[0]):
            b24.pop(0)
        funcs['w24'] = (funcs['w24'][0], b24)
        set_launch_to(funcs, 'w24', (14, 26))
        insert_till_at_cell(funcs, 'w11', (0, 28))
        insert_till_at_cell(funcs, 'w11', (0, 27))

        _, rb16 = split_round_a_b(funcs['w16'][1])
        st16, ra16 = build_3wide_nw_chunk(
            start_col=21, end_col=16, S=32,
            extra_start_cells=[(22, 11)],
            extra_end_cell=(16, 19),
            water_end=True,
            first_fix='fsSW_NE', last_fix='fsSW_NE',
            rb_start=rb_starts0['w16'],
        )
        funcs['w16'] = (funcs['w16'][0], ra16 + rb16)
        set_launch_to(funcs, 'w16', st16)

    def apply_rev12(funcs):
        _, rb12 = split_round_a_b(funcs['w12'][1])
        # w12 band: S = 28 (col 7: 20,21,22; ... col 13: 14,15,16) + stray (13,12)
        st12, ra12 = build_3wide_se_chunk(
            start_col=7, end_col=13, S=28,
            extra_end_cell=(13, 12),
            water_end=True,
            first_fix='fsSW_NE', last_fix='fsSW_NE',
            rb_start=rb_starts0['w12'],
        )
        funcs['w12'] = (funcs['w12'][0], ra12 + rb12)
        set_launch_to(funcs, 'w12', st12)

    # Variant 1: rev15 only
    f1 = copy.deepcopy(funcs0)
    apply_rev15(f1)
    t1 = retree.build(head0, f1, tail0, {k: v[0] for k, v in f1.items()})
    verify_script(t1, ref_cells, rb_starts0, 'v1_rev15')
    open('/tmp/sa6/v1_rev15.py', 'w').write(t1)

    # Variant 2: rev15 + rev16 (+ w24->w11 backwards pre-till fix)
    f2 = copy.deepcopy(funcs0)
    apply_rev15(f2)
    apply_rev16(f2)
    t2 = retree.build(head0, f2, tail0, {k: v[0] for k, v in f2.items()})
    verify_script(t2, ref_cells, rb_starts0, 'v2_rev15_16')
    open('/tmp/sa6/v2_rev15_16.py', 'w').write(t2)

    # Variant 3: rev15 + rev16 + rev12
    f3 = copy.deepcopy(funcs0)
    apply_rev15(f3)
    apply_rev16(f3)
    apply_rev12(f3)
    t3 = retree.build(head0, f3, tail0, {k: v[0] for k, v in f3.items()})
    verify_script(t3, ref_cells, rb_starts0, 'v3_rev15_16_12')
    open('/tmp/sa6/v3_rev15_16_12.py', 'w').write(t3)

    # Variant 4: rev15 + rev16 + rev12 + band transfers (w17->w16->w15 by 1 col, w13->w12 by 1 col)
    f4 = copy.deepcopy(f3)
    # Band 4 transfer:
    # w15: cols 29..21 (27 cells: col 29..21 full 3-wide! Wait: col 22 now has all 3 cells (22,9),(22,10),(22,11)!)
    _, rb15 = split_round_a_b(f4['w15'][1])
    st15, ra15 = build_3wide_nw_chunk(
        start_col=29, end_col=21, S=32,
        xcas_start='xcas(East, 1)',
        first_fix='fsSW_NE', last_fix='fsSW_N',
        rb_start=rb_starts0['w15'],
    )
    f4['w15'] = (f4['w15'][0], ra15 + rb15)
    set_launch_to(f4, 'w15', st15)

    # w16: cols 20..15 + stray (16,19) (19 cells)
    _, rb16 = split_round_a_b(f4['w16'][1])
    st16, ra16 = build_3wide_nw_chunk(
        start_col=20, end_col=15, S=32,
        extra_end_cell=(16, 19),
        water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE',
        rb_start=rb_starts0['w16'],
    )
    f4['w16'] = (f4['w16'][0], ra16 + rb16)
    set_launch_to(f4, 'w16', st16)

    # w17: cols 8..14 (21 cells instead of 24!)
    _, rb17 = split_round_a_b(f4['w17'][1])
    st17, ra17 = build_3wide_se_chunk(
        start_col=8, end_col=14, S=32,
        first_fix='fsSW_NE', last_fix='fsSW_NE',
        rb_start=rb_starts0['w17'],
    )
    f4['w17'] = (f4['w17'][0], ra17 + rb17)
    set_launch_to(f4, 'w17', st17)

    # Band 3 transfer: col 14 from w13 -> w12
    # w12: cols 7..14 + stray (13,12) (25 cells)
    _, rb12 = split_round_a_b(f4['w12'][1])
    st12, ra12 = build_3wide_se_chunk(
        start_col=7, end_col=14, S=28,
        extra_end_cell=(13, 12),
        water_end=True,
        first_fix='fsSW_NE', last_fix='fsSW_NE',
        rb_start=rb_starts0['w12'],
    )
    f4['w12'] = (f4['w12'][0], ra12 + rb12)
    set_launch_to(f4, 'w12', st12)

    # w13: cols 21..15 (21 cells instead of 24!)
    _, rb13 = split_round_a_b(f4['w13'][1])
    st13, ra13 = build_3wide_nw_chunk(
        start_col=21, end_col=15, S=28,
        first_fix='fsSW_NE', last_fix='fsSW_NE',
        rb_start=rb_starts0['w13'],
    )
    f4['w13'] = (f4['w13'][0], ra13 + rb13)
    set_launch_to(f4, 'w13', st13)

    t4 = retree.build(head0, f4, tail0, {k: v[0] for k, v in f4.items()})
    verify_script(t4, ref_cells, rb_starts0, 'v4_rev_xfer')
    open('/tmp/sa6/v4_rev_xfer.py', 'w').write(t4)

if __name__ == '__main__':
    main()
