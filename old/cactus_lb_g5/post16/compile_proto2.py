import sys, re, json, math
from collections import defaultdict

sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post8')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post15')

import retree
from build_step1 import step_pos, path_moves
from opt_round_a import get_action_times, torus_dist

N = 32
DT = 200.0 / 6075.0
DIR_VEC = {'North': (0, 1), 'East': (1, 0), 'South': (0, -1), 'West': (-1, 0)}
VEC_DIR = {v: k for k, v in DIR_VEC.items()}
UP_DIRS = {'North', 'East'}

ENTRY = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/cactus_lb_entry.py'
text = open(ENTRY).read()
head0, funcs0, tail0 = retree.flatten(text)
sp0, till_t0, plant_t0 = get_action_times(funcs0)
R_list = sorted(plant_t0.keys())
R_idx = {c: i for i, c in enumerate(R_list)}

sp_pos0 = {}
def walk_sp0(name, pos):
    cur = pos
    for k, a in funcs0[name][0]:
        if k == 'M': cur = step_pos(cur, a)
        else: walk_sp0(a, cur)
    sp_pos0[name] = cur
walk_sp0('w0', (0, 0))

# Extract ALL 117 inline pure edges from post15 (deduplicated as unordered pairs)
all_inline_edges = []
seen_e = set()
p15_tail_start = []
for i in range(32):
    w = f'w{i}'
    cells = sorted([c for c, (pw, pt) in plant_t0.items() if pw == w], key=lambda c: plant_t0[c][1])
    p15_tail_start.append(cells[-1])
    body = funcs0[w][1]
    rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
    tl_i = next(idx for idx, l in enumerate(body[:rb_i]) if 'tl = get_time()' in l)
    cur = sp_pos0[w]
    for l in body[:tl_i]:
        s = l.strip()
        m = re.match(r'move\((\w+)\)$', s)
        if m: cur = step_pos(cur, m.group(1))
        elif s.startswith('swap(') or 'xcas' in s:
            m2 = re.search(r'(?:swap|xcas\w*)\((\w+)', s)
            dd = m2.group(1)
            nb = step_pos(cur, dd)
            key = tuple(sorted((cur, nb)))
            if key not in seen_e:
                seen_e.add(key)
                all_inline_edges.append((cur, nb))

def edge_dir(a, b):
    return VEC_DIR[(b[0] - a[0], b[1] - a[1])]

SAFE_HELPERS = """
def xcas_s(d, up):
\twhile measure() == None:
\t\tpass
\tw = measure(d)
\twhile w == None:
\t\tw = measure(d)
\tif up:
\t\tif measure() > w:
\t\t\tswap(d)
\telif measure() < w:
\t\tswap(d)

def xcasw_s(d, up):
\twhile measure() == None:
\t\tpass
\tw = measure(d)
\twhile w == None:
\t\tw = measure(d)
\tt = get_time() + 0.05
\twhile get_time() < t:
\t\tpass
\tw = measure(d)
\tif up:
\t\tif measure() > w:
\t\t\tswap(d)
\telif measure() < w:
\t\tswap(d)

def fsaSW_NE():
\twhile measure() == None:
\t\tpass
\tfsSW_NE()

def fsaS_NE():
\twhile measure() == None:
\t\tpass
\tfsS_NE()

def fsaSW_E():
\twhile measure() == None:
\t\tpass
\tfsSW_E()

def fsaSW_N():
\twhile measure() == None:
\t\tpass
\tfsSW_N()

def fsaW_NE():
\twhile measure() == None:
\t\tpass
\tfsW_NE()
""".strip('\n').split('\n')

def sanitize_tail_lines(w, lines):
    out = list(lines)
    has_plt = any(l.strip() == 'plant(Entities.Cactus)' for l in out[:8])
    need_wA_false = False
    if has_plt:
        p_idx = next(idx for idx, l in enumerate(out[:8]) if l.strip() == 'plant(Entities.Cactus)')
        if any('wA =' in l for l in out[:p_idx]):
            need_wA_false = True
        out = out[p_idx + 1:]

    res = []
    if need_wA_false:
        res.append('\twA = False')

    e_i = next(idx for idx, l in enumerate(out) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
    fix_part = out[:e_i]
    rest_part = out[e_i:]

    i = 0
    while i < len(fix_part):
        l = fix_part[i]
        s = l.strip()
        ind = l[:len(l) - len(l.lstrip('\t'))]
        if s in ('fSW_NE()', 'fsSW_NE()'):
            res.append(ind + 'fsaSW_NE()'); i += 1; continue
        if s == 'fsS_NE()':
            res.append(ind + 'fsaS_NE()'); i += 1; continue
        if s == 'fsSW_E()':
            res.append(ind + 'fsaSW_E()'); i += 1; continue
        if s == 'fsSW_N()':
            res.append(ind + 'fsaSW_N()'); i += 1; continue
        if s == 'fsW_NE()':
            res.append(ind + 'fsaW_NE()'); i += 1; continue
        if s.startswith('xcas('):
            res.append(ind + 'xcas_s(' + s[5:]); i += 1; continue
        if s.startswith('xcasw(') or s.startswith('xcasq('):
            res.append(ind + 'while measure() == None:')
            res.append(ind + '\tpass')
            res.append(l); i += 1; continue
        m_cas = re.match(r'if measure\(\) ([<>]) measure\((\w+)\):$', s)
        if m_cas and i + 1 < len(fix_part) and fix_part[i + 1].strip() == f'swap({m_cas.group(2)})':
            op, dd = m_cas.group(1), m_cas.group(2)
            up = 1 if op == '>' else 0
            res.append(f'{ind}xcas_s({dd}, {up})')
            i += 2; continue
        if s == 'v = measure()':
            res.append(l)
            res.append(ind + 'while v == None:')
            res.append(ind + '\tv = measure()')
            i += 1; continue
        m_iv = re.match(r'(i_\w+) = measure\((\w*)\)$', s)
        if m_iv:
            var, arg = m_iv.group(1), m_iv.group(2)
            res.append(l)
            res.append(f'{ind}while {var} == None:')
            res.append(f'{ind}\t{var} = measure({arg})')
            i += 1; continue
        res.append(l)
        i += 1
    return res + rest_part

def build_kraft_tree(depths_by_w, start_pos_by_w):
    assert abs(sum(2.0 ** (-d) for d in depths_by_w.values()) - 1.0) < 1e-9
    by_d = {}
    for w, d in depths_by_w.items():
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
        cur = node
        while cur[0] == 'N':
            _, left, right = cur
            if pick_owner(right) == owner or (owner == 'w0' and contains_w0(right)):
                left, right = right, left
            child = pick_owner(right)
            seq.append(('S', child))
            emit_tree(right, child)
            cur = left
        seq += [('M', d) for d in path_moves((0, 0), start_pos_by_w[owner])]
        new_launch[owner] = seq
    emit_tree(root, 'w0')
    return new_launch

def compile_zero_detour(paths, towner, depths, out_path):
    """ZERO-DETOUR INLINE PURE-EDGE ASSIGNMENT:
    Every one of the 117 inline pure edges (u, v) is assigned to:
      - If same drone ti plants BOTH u and v: ti does fast inline CAS at the LATER of {u, v} (0 moves!)
      - If different drones ta, tb plant u and v: whichever arrives LATER (higher estimated plant time)
        calls xcas_s (or xcasw_s if arrival times are within 0.15s!) right when it plants its endpoint (0 moves!)
    """
    by_ti = {}
    for slot in range(32):
        ti = towner[slot]
        by_ti[ti] = ([R_list[idx] for idx in paths[slot]], depths[slot])

    # Estimate exact plant time (in actions) of every cell c in R
    who = {}
    for ti in range(32):
        p_cells, dep = by_ti[ti]
        t_act = dep + torus_dist((0, 0), p_cells[0])
        for step, c in enumerate(p_cells):
            if step > 0:
                t_act += torus_dist(p_cells[step - 1], c)
            t_act += 2  # till + plant
            who[c] = (ti, step, t_act)

    inline_at = defaultdict(list)  # (ti, step) -> list of (kind, dir_str, up_int)
    n_same = 0; n_split_fast = 0; n_split_wait = 0
    for u, v in all_inline_edges:
        tu, su, au = who[u]
        tv, sv, av = who[v]
        if tu == tv:
            # Same drone! Do fast inline CAS at later step
            if su > sv:
                dd = edge_dir(u, v)
                inline_at[(tu, su)].append(('cas', dd, 1 if dd in UP_DIRS else 0))
            else:
                dd = edge_dir(v, u)
                inline_at[(tv, sv)].append(('cas', dd, 1 if dd in UP_DIRS else 0))
            n_same += 1
        else:
            # Different drones! Assign to the LATER drone!
            if au >= av:
                dd = edge_dir(u, v)
                kind = 'xcasw_s' if (au - av) < 5 else 'xcas_s'
                inline_at[(tu, su)].append((kind, dd, 1 if dd in UP_DIRS else 0))
            else:
                dd = edge_dir(v, u)
                kind = 'xcasw_s' if (av - au) < 5 else 'xcas_s'
                inline_at[(tv, sv)].append((kind, dd, 1 if dd in UP_DIRS else 0))
            if kind == 'xcasw_s': n_split_wait += 1
            else: n_split_fast += 1

    print(f"Zero-detour inline pure edges: same_drone={n_same}, split_xcas={n_split_fast}, split_xcasw={n_split_wait} (TOTAL={n_same+n_split_fast+n_split_wait})")

    new_funcs = {}
    depths_by_w = {}
    start_pos_by_w = {}

    for ti in range(32):
        w = f'w{ti}'
        p_cells, dep = by_ti[ti]
        depths_by_w[w] = dep
        start_pos_by_w[w] = p_cells[0]

        plt_lines = []
        cur = p_cells[0]
        for idx, c in enumerate(p_cells):
            if idx > 0:
                for d in path_moves(cur, c):
                    plt_lines.append(f'\tmove({d})')
                cur = c
            plt_lines.append('\ttill()')
            plt_lines.append('\tplant(Entities.Cactus)')
            for kind, dd, up in inline_at[(ti, idx)]:
                if kind == 'cas':
                    if up:
                        plt_lines.append(f'\tif measure() > measure({dd}):')
                        plt_lines.append(f'\t\tswap({dd})')
                    else:
                        plt_lines.append(f'\tif measure() < measure({dd}):')
                        plt_lines.append(f'\t\tswap({dd})')
                else:
                    plt_lines.append(f'\t{kind}({dd}, {up})')

        plt_lines.append('\ttl = get_time()')
        # Move directly from cur to p15_tail_start[ti] (0 broken-edge detour!!)
        for d in path_moves(cur, p15_tail_start[ti]):
            plt_lines.append(f'\tmove({d})')

        body0 = funcs0[w][1]
        rb_i = next(idx for idx, l in enumerate(body0) if 'while num_items(Items.Cactus)' in l)
        tl_i = next(idx for idx, l in enumerate(body0[:rb_i]) if 'tl = get_time()' in l)
        ra_tail0 = body0[tl_i + 1:rb_i]
        rb_part0 = body0[rb_i:]
        ra_tail_safe = sanitize_tail_lines(w, ra_tail0)
        new_funcs[w] = ([], plt_lines + ra_tail_safe + rb_part0)

    new_launch = build_kraft_tree(depths_by_w, start_pos_by_w)
    for w in new_launch:
        new_funcs[w] = (new_launch[w], new_funcs[w][1])

    new_head = [l.replace('NSIG = 43', 'NSIG = 31') for l in head0] + [''] + SAFE_HELPERS + ['']
    out_text = retree.build(new_head, new_funcs, tail0, new_launch)
    open(out_path, 'w').write(out_text)
    print(f"Wrote {out_path} ({len(out_text)} bytes)")

if __name__ == '__main__':
    sol = json.load(open('/tmp/sa8/sol_clean.json'))
    compile_zero_detour(sol['pC'], sol['toC'], sol['dC'], '/tmp/sa8/proto2.py')
