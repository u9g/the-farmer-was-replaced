import sys, re, json, math
from collections import defaultdict

sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post8')
sys.path.insert(0, '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post15')

import retree
from build_step1 import step_pos, path_moves
from opt_round_a import torus_dist

N = 32
DT = 200.0 / 6075.0
DIR_VEC = {'North': (0, 1), 'East': (1, 0), 'South': (0, -1), 'West': (-1, 0)}
VEC_DIR = {v: k for k, v in DIR_VEC.items()}
OPP_DIR = {'North': 'South', 'South': 'North', 'East': 'West', 'West': 'East'}
UP_DIRS = {'North', 'East'}

C216_PATH = '/tmp/c2163a4_entry.py'

def parse_c216(entry_path=C216_PATH):
    text = open(entry_path).read()
    head0, funcs0, tail0 = retree.flatten(text)

    sp_pos0 = {}
    def walk_sp0(name, pos):
        cur = pos
        for k, a in funcs0[name][0]:
            if k == 'M': cur = step_pos(cur, a)
            else: walk_sp0(a, cur)
        sp_pos0[name] = cur
    walk_sp0('w0', (0, 0))

    R_set = set()
    all_inline_edges = []
    seen_e = set()
    tail_info = {}  # ti -> dict(fix0, end_pos, linear, lead_mv, start_idx, e_i, rb_i, raw_tail, raw_post)

    for ti in range(32):
        w = f'w{ti}'
        body = funcs0[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        tl_i = next(idx for idx, l in enumerate(body[:rb_i]) if 'tl = get_time()' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))

        cur = sp_pos0[w]
        for idx, l in enumerate(body[:tl_i]):
            s = l.strip()
            m = re.match(r'move\((North|South|East|West)\)$', s)
            if m:
                cur = step_pos(cur, m.group(1))
            elif s == 'till()':
                R_set.add(cur)
            elif s.startswith('swap(') or 'xcas' in s:
                m2 = re.search(r'(?:swap|xcas\w*)\((\w+)', s)
                dd = m2.group(1)
                nb = step_pos(cur, dd)
                prev_s = body[idx - 1].strip() if idx > 0 else ''
                if s.startswith('swap(') and not prev_s.startswith('if measure()'):
                    continue  # swap-plant, not CAS
                key = tuple(sorted((cur, nb)))
                if key not in seen_e:
                    seen_e.add(key)
                    all_inline_edges.append((cur, nb))

        # Handle post-tl till/water/plant (w12, w16, w23)
        p_after = [idx for idx in range(tl_i + 1, min(tl_i + 8, e_i)) if body[idx].strip() == 'plant(Entities.Cactus)']
        need_wA_false = False
        if p_after:
            for l in body[tl_i + 1:p_after[0] + 1]:
                s = l.strip()
                m = re.match(r'move\((North|South|East|West)\)$', s)
                if m: cur = step_pos(cur, m.group(1))
                elif s == 'till()': R_set.add(cur)
                if 'wA =' in s: need_wA_false = True
            start_idx = p_after[0] + 1
        else:
            start_idx = tl_i + 1

        # Strip leading pure moves before first fix so planting routes directly to fix0!
        fix0 = cur
        lead_mv = 0
        while start_idx + lead_mv < e_i:
            s = body[start_idx + lead_mv].strip()
            m = re.match(r'move\((North|South|East|West)\)$', s)
            if m:
                fix0 = step_pos(fix0, m.group(1))
                lead_mv += 1
            else:
                break

        raw_tail = body[start_idx + lead_mv:e_i]
        # Check if reversible pure star chain (only move + fSW_NE/fs* calls, no xcas/if/while/cur)
        allowed_star = {'fSW_NE()', 'fsSW_NE()', 'fsS_NE()', 'fsSW_E()', 'fsSW_N()', 'fsW_NE()'}
        is_pure_stars = all(
            (l.strip() in allowed_star) or bool(re.match(r'move\((North|South|East|West)\)$', l.strip()))
            for l in raw_tail
        ) and len(raw_tail) > 0

        end_pos = fix0
        if is_pure_stars:
            for l in raw_tail:
                m = re.match(r'move\((North|South|East|West)\)$', l.strip())
                if m: end_pos = step_pos(end_pos, m.group(1))
        else:
            end_pos = None

        # Parse pre-travel target (rb_start) if non-branching
        pt_start_i = e_i - 1 if (e_i > 0 and body[e_i - 1].strip() == 'c = cur') else e_i
        wu_i = next(idx for idx in range(e_i, rb_i) if body[idx].strip().startswith('wuT = tl +'))
        pt_moves_single = []
        if is_pure_stars:
            for l in body[e_i:wu_i]:
                m = re.match(r'move\((North|South|East|West)\)$', l.strip())
                if m: pt_moves_single.append(m.group(1))
            rb_start = end_pos
            for d in pt_moves_single:
                rb_start = step_pos(rb_start, d)
        else:
            rb_start = None

        tail_info[ti] = {
            'w': w,
            'fix0': fix0,
            'end_pos': end_pos,
            'is_pure_stars': is_pure_stars,
            'lead_mv': lead_mv,
            'need_wA_false': need_wA_false,
            'raw_tail': raw_tail,
            'pt_start_i': pt_start_i,
            'e_i': e_i,
            'wu_i': wu_i,
            'rb_i': rb_i,
            'rb_start': rb_start,
            'post_tail': body[pt_start_i:rb_i],
            'rb_part': body[rb_i:],
        }

    R_list = sorted(R_set)
    assert len(R_list) == 725, f"Expected 725 cells, got {len(R_list)}"
    return head0, funcs0, tail0, R_list, all_inline_edges, tail_info


SAFE_HELPERS = """
def xcas_s(d, up):
\twhile measure() == None:
\t\tpass
\twhile measure(d) == None:
\t\tpass
\tif up:
\t\tif measure() > measure(d):
\t\t\tswap(d)
\telif measure() < measure(d):
\t\tswap(d)

def xcasw_s(d, up):
\twhile measure() == None:
\t\tpass
\twhile measure(d) == None:
\t\tpass
\tt = get_time() + 0.05
\twhile get_time() < t:
\t\tpass
\tif up:
\t\tif measure() > measure(d):
\t\t\tswap(d)
\telif measure() < measure(d):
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


def reverse_pure_star_tail(raw_tail):
    """Reverse a pure linear star chain (move + fSW_NE/fs* calls)."""
    out = []
    for l in reversed(raw_tail):
        s = l.strip()
        ind = l[:len(l) - len(l.lstrip('\t'))]
        m = re.match(r'move\((North|South|East|West)\)$', s)
        if m:
            out.append(f'{ind}move({OPP_DIR[m.group(1)]})')
        else:
            out.append(l)
    return out


def sanitize_tail_lines(raw_tail, need_wA_false=False):
    """Ensure every measure/star/CAS in a Round-A tail is 100% safe when planting is decoupled."""
    res = []
    if need_wA_false:
        res.append('\twA = False')
    i = 0
    n = len(raw_tail)
    while i < n:
        l = raw_tail[i]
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
        if m_cas and i + 1 < n and raw_tail[i + 1].strip() == f'swap({m_cas.group(2)})':
            op, dd = m_cas.group(1), m_cas.group(2)
            up = 1 if op == '>' else 0
            res.append(f'{ind}xcas_s({dd}, {up})')
            i += 2; continue
        m_var = re.match(r'(\w+) = measure\((.*)\)$', s)
        if m_var:
            var, arg = m_var.group(1), m_var.group(2)
            prev_s = raw_tail[i - 1].strip() if i > 0 else ''
            nxt_s = raw_tail[i + 1].strip() if i + 1 < n else ''
            res.append(l)
            if prev_s != f'while {var} == None:' and nxt_s != f'while {var} == None:':
                res.append(f'{ind}while {var} == None:')
                res.append(f'{ind}\t{var} = measure({arg})')
            i += 1; continue
        res.append(l)
        i += 1
    return res


def make_nested_pt(mv, ind='\t'):
    if not mv:
        return []
    out = []
    def rec(i, lv):
        t = ind + '\t' * lv
        out.append(t + 'if get_time() < e:')
        out.append(t + '\tmove(%s)' % mv[i])
        if i + 1 < len(mv):
            rec(i + 1, lv + 1)
        out.append(t + 'else:')
        out.append(t + '\tP.append((%s,))' % ', '.join(mv[i:]))
    rec(0, 0)
    return out


def rebuild_post_tail_for_new_end(post_tail, new_end, rb_start):
    """Replace pre-travel moves in post_tail for a reversed linear tail whose new end is new_end."""
    wu_idx = next(idx for idx, l in enumerate(post_tail) if l.strip().startswith('wuT = tl +'))
    after_wu = list(post_tail[wu_idx:])
    mv = path_moves(new_end, rb_start)
    # Check if after_wu has `for q in P:`
    has_for_p = any(l.strip() == 'for q in P:' for l in after_wu)
    if mv:
        pt = ['\te = tl + 0.9345', '\tP = []'] + make_nested_pt(mv, '\t')
        if not has_for_p:
            after_wu += ['\tfor q in P:', '\t\tfor d in q:', '\t\t\tmove(d)']
        return pt + after_wu
    else:
        if has_for_p:
            fi = next(idx for idx, l in enumerate(after_wu) if l.strip() == 'for q in P:')
            del after_wu[fi:fi + 3]
        return after_wu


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


def edge_dir(a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    if dx == 31: dx = -1
    elif dx == -31: dx = 1
    if dy == 31: dy = -1
    elif dy == -31: dy = 1
    return VEC_DIR[(dx, dy)]


def compile_c216(paths, towner, depths, out_path, rev_flags=None, ra_water=None, base_data=None, verbose=True):
    """
    paths[slot]: list of R_idx indices planted by slot
    towner[slot]: which c216 tail ti (0..31) slot owns
    depths[slot]: Kraft tree depth for slot
    rev_flags: optional dict/list ti -> bool (reverse pure star tail ti!)
    ra_water: optional dict ti -> k (water last k planted cells with Water x4, recording tl before them!)
    """
    if base_data is None:
        base_data = parse_c216()
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base_data
    if rev_flags is None:
        rev_flags = {}
    if ra_water is None:
        ra_water = {}

    by_ti = {}
    for slot in range(32):
        ti = towner[slot]
        by_ti[ti] = ([R_list[idx] for idx in paths[slot]], depths[slot])

    who = {}
    for ti in range(32):
        p_cells, dep = by_ti[ti]
        t_act = dep + torus_dist((0, 0), p_cells[0])
        for step, c in enumerate(p_cells):
            if step > 0:
                t_act += torus_dist(p_cells[step - 1], c)
            t_act += 2
            who[c] = (ti, step, t_act)

    inline_at = defaultdict(list)
    n_same = n_split_fast = n_split_wait = 0
    for u, v in all_inline_edges:
        tu, su, au = who[u]
        tv, sv, av = who[v]
        if tu == tv:
            if su > sv:
                dd = edge_dir(u, v)
                inline_at[(tu, su)].append(('cas', dd, 1 if dd in UP_DIRS else 0))
            else:
                dd = edge_dir(v, u)
                inline_at[(tv, sv)].append(('cas', dd, 1 if dd in UP_DIRS else 0))
            n_same += 1
        else:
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

    if verbose:
        print(f"Inline edges: same={n_same} split_fast={n_split_fast} split_wait={n_split_wait} (tot={n_same+n_split_fast+n_split_wait})")

    new_funcs = {}
    depths_by_w = {}
    start_pos_by_w = {}
    total_ra_water_cells = 0

    for ti in range(32):
        w = f'w{ti}'
        info = tail_info[ti]
        p_cells, dep = by_ti[ti]
        depths_by_w[w] = dep
        start_pos_by_w[w] = p_cells[0]

        is_rev = bool(rev_flags.get(ti, False) if isinstance(rev_flags, dict) else rev_flags[ti])
        assert not is_rev or info['is_pure_stars'], f"Cannot reverse non-pure-star tail w{ti}"

        entry_pos = info['end_pos'] if is_rev else info['fix0']
        k_wat = int(ra_water.get(ti, 0))
        if k_wat > 0:
            assert k_wat < len(p_cells)
            total_ra_water_cells += k_wat

        plt_lines = []
        cur = p_cells[0]
        tl_emitted = False
        L = len(p_cells)
        for idx, c in enumerate(p_cells):
            if idx > 0:
                for d in path_moves(cur, c):
                    plt_lines.append(f'\tmove({d})')
                cur = c
            plt_lines.append('\ttill()')
            if k_wat == 1 and idx == L - 1:
                plt_lines.append('\tuse_item(Items.Water, 4)')
                plt_lines.append('\tplant(Entities.Cactus)')
                plt_lines.append('\ttl = get_time() - 0.0940')
                tl_emitted = True
            else:
                if k_wat > 1 and idx >= L - k_wat:
                    plt_lines.append('\tuse_item(Items.Water, 4)')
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
            if k_wat > 1 and idx == L - 1 - k_wat:
                plt_lines.append('\ttl = get_time()')
                tl_emitted = True

        if not tl_emitted:
            plt_lines.append('\ttl = get_time()')

        for d in path_moves(cur, entry_pos):
            plt_lines.append(f'\tmove({d})')

        raw_t = reverse_pure_star_tail(info['raw_tail']) if is_rev else info['raw_tail']
        ra_tail_safe = sanitize_tail_lines(raw_t, need_wA_false=info['need_wA_false'])
        post_t = rebuild_post_tail_for_new_end(info['post_tail'], info['fix0'], info['rb_start']) if is_rev else info['post_tail']
        new_funcs[w] = ([], plt_lines + ra_tail_safe + post_t + info['rb_part'])

    new_launch = build_kraft_tree(depths_by_w, start_pos_by_w)
    for w in new_launch:
        new_funcs[w] = (new_launch[w], new_funcs[w][1])

    nsig = 31 + 4 * total_ra_water_cells
    new_head = [re.sub(r'^NSIG = \d+', f'NSIG = {nsig}', l) for l in head0] + [''] + SAFE_HELPERS + ['']
    out_text = retree.build(new_head, new_funcs, tail0, new_launch)
    open(out_path, 'w').write(out_text)
    if verbose:
        print(f"Wrote {out_path} ({len(out_text)} bytes, NSIG={nsig}, ra_water_cells={total_ra_water_cells})")
    return out_path

if __name__ == '__main__':
    # Quick smoke test: graft post16's sol_p4 onto c2163a4 using Hungarian matching of path ends -> c216 fix0!
    base = parse_c216()
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base
    sol = json.load(open('/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3/old/cactus_lb_g5/post16/sol_p4.json'))
    # Match each path end to nearest c216 fix0 using hungarian!
    sys.path.insert(0, '/tmp/g7_dev')
    from hungarian import linear_sum_assignment
    paths = sol['p']
    C = [[torus_dist(R_list[paths[slot][-1]], tail_info[ti]['fix0']) for ti in range(32)] for slot in range(32)]
    rows, cols = linear_sum_assignment(C)
    to_new = [0] * 32
    for r, c in zip(rows, cols):
        to_new[r] = c
    print("Smoke-test total tr:", sum(C[r][c] for r, c in zip(rows, cols)))
    compile_c216(paths, to_new, sol['d'], '/tmp/sa12/smoke_hybrid.py', base_data=base)
