#!/usr/bin/env python3
"""100% sound static AST abstract interpretation of Round-A tail swap touches for all 32 drones."""
import ast, os, re, sys, json
sys.path.insert(0, '/tmp/sa15')
sys.path.insert(0, 'old/cactus_lb_g5/post17')
sys.path.insert(0, '/tmp/g7_dev')
import compile_c216
import sa14_core as sc

N = 32
DV = {'North': (0, 1), 'South': (0, -1), 'East': (1, 0), 'West': (-1, 0)}

def step(pos, d):
    dx, dy = DV[d]
    return ((pos[0] + dx) % N, (pos[1] + dy) % N)

def star_cells(pos, fn):
    res = {pos}
    if 'N' in fn: res.add(step(pos, 'North'))
    if 'S' in fn: res.add(step(pos, 'South'))
    if 'E' in fn: res.add(step(pos, 'East'))
    if 'W' in fn: res.add(step(pos, 'West'))
    return res

def abstract_tail(raw_lines, start_pos):
    """Soundly explore all reachable (pos, cur_var) states in raw_lines, returning dict: cell -> min_move_steps."""
    # Wrap raw_lines in a dummy function to parse with Python ast
    src = "def _f():\n" + "\n".join(raw_lines) + "\n"
    tree = ast.parse(src).body[0].body
    touched = {} # cell -> min_step

    def touch(c, st):
        if c not in touched or st < touched[c]:
            touched[c] = st

    # Walk statement list taking a dict of reachable states: (pos, cur_val) -> min_step
    def exec_stmts(stmts, states, loop_exits=None):
        cur_states = dict(states)
        for stmt in stmts:
            if not cur_states:
                break
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                fn = stmt.value.func.id if isinstance(stmt.value.func, ast.Name) else ''
                if fn == 'move':
                    d = stmt.value.args[0].id
                    nxt = {}
                    for (pos, cv), st in cur_states.items():
                        np = step(pos, d)
                        k = (np, cv)
                        if k not in nxt or st + 1 < nxt[k]: nxt[k] = st + 1
                    cur_states = nxt
                elif fn == 'swap':
                    d = stmt.value.args[0].id
                    for (pos, cv), st in cur_states.items():
                        touch(pos, st)
                        touch(step(pos, d), st)
                elif re.match(r'^f[sa]*[NSEW_]+$', fn):
                    for (pos, cv), st in cur_states.items():
                        for c in star_cells(pos, fn):
                            touch(c, st)
                elif fn.startswith('xcas'):
                    d = stmt.value.args[0].id
                    for (pos, cv), st in cur_states.items():
                        touch(pos, st)
                        touch(step(pos, d), st)
            elif isinstance(stmt, ast.Assign):
                if len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name) and stmt.targets[0].id == 'cur':
                    if isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, int):
                        nv = stmt.value.value
                        nxt = {}
                        for (pos, cv), st in cur_states.items():
                            k = (pos, nv)
                            if k not in nxt or st < nxt[k]: nxt[k] = st
                        cur_states = nxt
            elif isinstance(stmt, ast.Break):
                if loop_exits is not None:
                    for k, st in cur_states.items():
                        if k not in loop_exits or st < loop_exits[k]: loop_exits[k] = st
                cur_states = {}
            elif isinstance(stmt, ast.Continue):
                # Handled by while loop fixed point; conservatively return empty fallthrough
                # Wait: push to loop_conts if provided!
                if loop_exits is not None and '__cont__' in loop_exits:
                    cont = loop_exits['__cont__']
                    for k, st in cur_states.items():
                        if k not in cont or st < cont[k]: cont[k] = st
                cur_states = {}
            elif isinstance(stmt, ast.If):
                # Check if test is `cur == K`
                test_cur = None
                if (isinstance(stmt.test, ast.Compare) and isinstance(stmt.test.left, ast.Name)
                    and stmt.test.left.id == 'cur' and len(stmt.test.ops) == 1
                    and isinstance(stmt.test.ops[0], ast.Eq)
                    and isinstance(stmt.test.comparators[0], ast.Constant)):
                    test_cur = stmt.test.comparators[0].value
                if test_cur is not None:
                    t_in = {k: st for k, st in cur_states.items() if k[1] == test_cur or k[1] is None}
                    f_in = {k: st for k, st in cur_states.items() if k[1] != test_cur or k[1] is None}
                else:
                    t_in = dict(cur_states)
                    f_in = dict(cur_states)
                t_out = exec_stmts(stmt.body, t_in, loop_exits) if t_in else {}
                f_out = exec_stmts(stmt.orelse, f_in, loop_exits) if f_in else {}
                nxt = dict(t_out)
                for k, st in f_out.items():
                    if k not in nxt or st < nxt[k]: nxt[k] = st
                cur_states = nxt
            elif isinstance(stmt, ast.While):
                # Fixed-point iteration until all (pos, cur_val) states stabilize
                is_while_true = isinstance(stmt.test, ast.Constant) and stmt.test.value is True
                exits = {'__cont__': {}}
                if not is_while_true:
                    for k, st in cur_states.items(): exits[k] = st
                seen = dict(cur_states)
                frontier = dict(cur_states)
                for _ in range(40):
                    if not frontier: break
                    exits['__cont__'] = {}
                    fall = exec_stmts(stmt.body, frontier, exits)
                    # merge fallthrough + continues into next iteration
                    nxt_iter = dict(fall)
                    for k, st in exits['__cont__'].items():
                        if k not in nxt_iter or st < nxt_iter[k]: nxt_iter[k] = st
                    if not is_while_true:
                        for k, st in nxt_iter.items():
                            if k not in exits or st < exits[k]: exits[k] = st
                    new_f = {}
                    for k, st in nxt_iter.items():
                        if k not in seen or st < seen[k]:
                            seen[k] = st
                            new_f[k] = st
                    frontier = new_f
                exits.pop('__cont__', None)
                cur_states = exits
        return cur_states

    exec_stmts(tree, {(start_pos, None): 0})
    return touched

def build_touch_tables(base_data=None):
    if base_data is None:
        base_data = sc.parse_base('/tmp/sa14/g1826_rb_c256.py')
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base_data
    R_idx = {c: i for i, c in enumerate(R_list)}
    NR = len(R_list)

    inl_cells = set()
    for u, v in all_inline_edges:
        inl_cells.add(u); inl_cells.add(v)

    fwd_touch = []
    rev_touch = []
    for ti in range(32):
        info = tail_info[ti]
        tf = abstract_tail(info['raw_tail'], info['fix0'])
        fwd_touch.append(tf)
        if info['is_pure_stars']:
            raw_rev = compile_c216.reverse_pure_star_tail(info['raw_tail'])
            tr = abstract_tail(raw_rev, info['end_pos'])
            rev_touch.append(tr)
        else:
            rev_touch.append(tf)

    # Check every cell: which drones can EVER touch it (in either fwd or rev)?
    any_touch_by = [set() for _ in range(NR)]
    for ti in range(32):
        for c in set(fwd_touch[ti].keys()) | set(rev_touch[ti].keys()):
            if c in R_idx:
                any_touch_by[R_idx[c]].add(ti)

    # Compare against empirical 256-seed never_swapped if available
    emp = json.load(open('/tmp/sa15/p19_emp256.json'))
    emp_ns = emp['never_swapped']
    stat_ns = [1 if (len(any_touch_by[ci]) == 0 and R_list[ci] not in inl_cells) else 0 for ci in range(NR)]
    missed = [ci for ci in range(NR) if stat_ns[ci] == 1 and emp_ns[ci] == 0]
    print(f"Static never-swapped: {sum(stat_ns)} / {NR} (empirical never-swapped: {sum(emp_ns)} / {NR}, soundness check missed={len(missed)})")
    assert len(missed) == 0, f"SOUNDNESS VIOLATION on cells {missed[:10]}!"

    # For each (ti, ci):
    #   ext_touch[ti][ci] = 1 if ci is in inl_cells OR touched by ANY tj != ti
    #   own_fwd_step[ti][ci] = min move steps in ti's fwd tail (999 if never touched by ti)
    #   own_rev_step[ti][ci] = min move steps in ti's rev tail (999 if never touched by ti)
    ext_touch = [[0] * NR for _ in range(32)]
    own_fwd = [[999] * NR for _ in range(32)]
    own_rev = [[999] * NR for _ in range(32)]
    for ti in range(32):
        for ci, c in enumerate(R_list):
            if c in inl_cells or any(tj != ti for tj in any_touch_by[ci]):
                ext_touch[ti][ci] = 1
            if c in fwd_touch[ti]:
                own_fwd[ti][ci] = fwd_touch[ti][c]
            if c in rev_touch[ti]:
                own_rev[ti][ci] = rev_touch[ti][c]

    print(f"Cells with ext_touch==0 (per drone avg): {sum(sum(1-x for x in row) for row in ext_touch)/32:.1f} / {NR}")
    return stat_ns, ext_touch, own_fwd, own_rev

if __name__ == '__main__':
    build_touch_tables()
