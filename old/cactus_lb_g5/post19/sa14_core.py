#!/usr/bin/env python3
"""Grand Unification (SA14) core library: candG_18_26 + hub_protect + decoupled radial opt_v8."""
import os, re, sys, glob, json, math, time, tempfile, subprocess
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, 'old/cactus_lb_g5/post17')
sys.path.insert(0, '/tmp/g7_dev')
sys.path.insert(0, '.claude/skills/cactus-diag')

import compile_c216
import passes_trace as pt
from cactus_diag import load
from hungarian import linear_sum_assignment

N = 32
DT = 200.0 / 6075.0
BASE_ENTRY = '/tmp/sa14/g1826_rb_c256.py'
OPT_V8_BIN = '/tmp/sa14/opt_v8'
SIM_RS = '.claude/skills/tfwr-sim/tfwr_sim.rs'
DIAG_RS = '.claude/skills/cactus-diag/tfwr_diag.rs'

def parse_base(entry_path=BASE_ENTRY):
    return compile_c216.parse_c216(entry_path)

def extract_steiner_hubs(entry_path):
    src = open(entry_path).read()
    head, funcs, tail = pt.flatten_launch(src)
    DV = pt.DV
    spawn_pt = {}; spawn_t = {}; trunk = {}
    def walk(w, pos, t):
        seq = funcs[w][0]
        last_s = -1
        for idx, (k, a) in enumerate(seq):
            if k == 'S': last_s = idx
        cur = pos; ct = t
        for idx, (k, a) in enumerate(seq):
            if k == 'M':
                cur = ((cur[0] + DV[a][0]) % N, (cur[1] + DV[a][1]) % N)
                ct += 1
            else:
                ct += 1
                walk(a, cur, ct)
            if idx == last_s:
                spawn_pt[w] = cur; spawn_t[w] = ct
        if last_s == -1:
            spawn_pt[w] = pos; spawn_t[w] = t
        trunk[w] = seq[:last_s + 1]
    walk('w0', (0, 0), 0)
    return spawn_pt, spawn_t, trunk

def extract_paths_from_entry(entry_path, R_list):
    """Extract actual Round-A planted cell index sequence per ti from any entry."""
    R_idx = {c: i for i, c in enumerate(R_list)}
    head, funcs, tail = pt.flatten_launch(open(entry_path).read())
    sp_pos = {}
    def walk(w, pos):
        cur = pos
        for k, a in funcs[w][0]:
            if k == 'M': cur = compile_c216.step_pos(cur, a)
            else: walk(a, cur)
        sp_pos[w] = cur
    walk('w0', (0, 0))
    paths = []
    for ti in range(32):
        w = f'w{ti}'
        body = funcs[w][1]
        rb_i = next(i for i, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(i for i, l in enumerate(body[:rb_i]) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        cur = sp_pos[w]
        p = []
        seen = set()
        for l in body[:e_i]:
            s = l.strip()
            m = re.match(r'move\((North|South|East|West)\)$', s)
            if m:
                cur = compile_c216.step_pos(cur, m.group(1))
            elif s == 'plant(Entities.Cactus)':
                if cur in R_idx and R_idx[cur] not in seen:
                    seen.add(R_idx[cur])
                    p.append(R_idx[cur])
        paths.append(p)
    assert sum(len(p) for p in paths) == len(R_list), f"sum={sum(len(p) for p in paths)}"
    return paths

def extract_emp_stats(entry_path, paths_by_ti, base_data, out_json_path, seeds=128):
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base_data
    R_idx = {c: i for i, c in enumerate(R_list)}
    NR = len(R_list)
    spawn_pt, spawn_t, trunk = extract_steiner_hubs(entry_path)

    src = open(entry_path).read()
    L = src.splitlines()
    defs, _ = pt.parse_entry_defs(L)
    pt_dist = [0] * 32
    ra_wat = [0] * 32
    for ti in range(32):
        w = f'w{ti}'
        ow = pt.own_lines_of(L, defs, w)
        rb_i = next(x for x in ow if 'while num_items(Items.Cactus) <= 0:' in L[x])
        ra_lines = [L[x].strip() for x in ow if x < rb_i]
        mx = 0
        for s in ra_lines:
            m = re.search(r'P\.append\(\(([^)]+)\)\)', s)
            if m: mx = max(mx, len([a for a in m.group(1).split(',') if a.strip()]))
        pt_dist[ti] = mx
        ra_wat[ti] = 1 if any('tl = get_time() - 0.0940' in s or 'use_item(Items.Water, 4)' in s for s in ra_lines) else 0

    tr_by_ti = [compile_c216.torus_dist(R_list[paths_by_ti[ti][-1]], tail_info[ti]['fix0']) for ti in range(32)]
    cell_inl_deg = [0.0] * NR
    for u, v in all_inline_edges:
        cell_inl_deg[R_idx[u]] += 0.17 * DT
        cell_inl_deg[R_idx[v]] += 0.17 * DT

    model_lp = [0.0] * 32
    for ti in range(32):
        w = f'w{ti}'
        p = paths_by_ti[ti]
        plen = compile_c216.torus_dist(spawn_pt[w], R_list[p[0]])
        for k in range(len(p) - 1):
            plen += compile_c216.torus_dist(R_list[p[k]], R_list[p[k + 1]])
        inls = sum(cell_inl_deg[c] for c in p)
        model_lp[ti] = (spawn_t[w] + plen + 2 * len(p) + ra_wat[ti]) * DT + inls

    def ind(l): return len(l) - len(l.lstrip('\t'))
    stack = []; line_owner = {}
    for i, l in enumerate(L, 1):
        s = l.strip()
        if not s: continue
        d = ind(l)
        while stack and d <= stack[-1][1]: stack.pop()
        m = re.match(r'(\t*)def (w\d+)\(\):$', l)
        if m: stack.append((m.group(2), d))
        if stack: line_owner[i] = int(stack[-1][0][1:])

    with tempfile.TemporaryDirectory(prefix='sa14_emp_') as td:
        env = dict(os.environ); env['CACTUS_TRACE'] = os.path.join(td, 'run')
        cmd = ['cargo', '+nightly', '-Zscript', DIAG_RS, entry_path,
               '--leaderboard', 'cactus', '--seed', '1', '--seeds', str(seeds), '--quiet']
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-400:]

        files = sorted(glob.glob(os.path.join(td, 'run.*.tsv')))
        NS = len(files)
        raw_tail = [[] for _ in range(32)]
        rb_dur = [[] for _ in range(32)]
        emp_lp = [[] for _ in range(32)]
        emp_doneA = [[] for _ in range(32)]

        for f in files:
            evs, gs = load(f)
            harvs = [e for e in evs if e[2] == 'harvest']
            tA = harvs[0][0]; tB = harvs[1][0]
            d_to_ti = {}; d_lastP = {}; d_doneA = {}; d_last_fix = {}
            d_rb_fp = {}; d_rb_end = {}
            for e in evs:
                t, dr, kind, x, y, dd, ticks, loc, extra = e
                if t <= tA + 1e-6:
                    if kind == 'plant' and dr not in d_to_ti:
                        ln = int(loc.split(':')[-1])
                        if ln in line_owner: d_to_ti[dr] = line_owner[ln]
                    if kind == 'plant':
                        d_lastP[dr] = t; d_last_fix[dr] = t + DT
                    elif kind == 'harvest':
                        d_doneA[dr] = t
                    elif kind == 'use' and dr in d_lastP and t > d_lastP[dr] + 0.4:
                        if dr not in d_doneA: d_doneA[dr] = t
                    elif kind in ('swap', 'measure') and dr in d_lastP and dr not in d_doneA:
                        d_last_fix[dr] = t + (DT if kind == 'swap' else 0.001)
                else:
                    if kind == 'plant' and dr not in d_rb_fp: d_rb_fp[dr] = t
                    if kind == 'end' and dr != 0: d_rb_end[dr] = t
                    elif kind in ('plant', 'swap', 'use', 'measure'):
                        if dr == 0:
                            d_rb_end[dr] = t + (DT if kind != 'measure' else 0.001)
                        elif dr not in d_rb_end:
                            d_rb_end[dr] = t + (DT if kind != 'measure' else 0.001)

            for dr, ti in d_to_ti.items():
                lp = d_lastP[dr]; rf = d_last_fix.get(dr, lp + DT)
                emp_lp[ti].append(lp)
                emp_doneA[ti].append(d_doneA.get(dr, tA))
                raw_tail[ti].append(max(0.0, (rf - lp) - tr_by_ti[ti] * DT))
                fp = d_rb_fp.get(dr, tA); eb = d_rb_end.get(dr, tB)
                rb_dur[ti].append(eb - fp)

        lp_bias = []
        for ti in range(32):
            m_lp = sum(emp_lp[ti]) / NS
            lp_bias.append(m_lp - model_lp[ti])

        out = {
            'NS': NS,
            'raw_tail': raw_tail,
            'rb_dur': rb_dur,
            'lp_bias': lp_bias,
            'pt_dist': pt_dist,
            'ra_wat': ra_wat,
        }
        json.dump(out, open(out_json_path, 'w'))
        mean_tails = [sum(raw_tail[ti]) / NS for ti in range(32)]
        mean_rbs = [sum(rb_dur[ti]) / NS for ti in range(32)]
        print(f"[emp] {NS} seeds from {entry_path}: max_tail={max(mean_tails):.3f}s max_rb={max(mean_rbs):.3f}s bias=[{min(lp_bias):+.4f}..{max(lp_bias):+.4f}]", flush=True)
        return out

def build_radial_init(R_list, tail_info, emp):
    """Build clean decoupled radial initial paths from (0,0) -> fix0[ti]."""
    NR = len(R_list)
    NS = emp['NS']
    mean_tail = [sum(emp['raw_tail'][ti]) / NS for ti in range(32)]
    # Target cell count per drone: heavier tail -> fewer cells!
    avg_t = sum(mean_tail) / 32.0
    raw_cap = [max(14, min(30, round(NR / 32.0 - (mean_tail[ti] - avg_t) / (3.1 * DT)))) for ti in range(32)]
    while sum(raw_cap) > NR:
        ti = max(range(32), key=lambda i: raw_cap[i] + mean_tail[i] * 5.0)
        raw_cap[ti] -= 1
    while sum(raw_cap) < NR:
        ti = min(range(32), key=lambda i: raw_cap[i] + mean_tail[i] * 5.0)
        raw_cap[ti] += 1

    # Assign cells radially from farthest to nearest using corridor detour d(0, c) + d(c, fix0[ti]) - d(0, fix0[ti])
    order_c = sorted(range(NR), key=lambda i: -compile_c216.torus_dist((0, 0), R_list[i]))
    bins = [[] for _ in range(32)]
    for ci in order_c:
        c = R_list[ci]
        d0c = compile_c216.torus_dist((0, 0), c)
        best_ti = min(
            (ti for ti in range(32) if len(bins[ti]) < raw_cap[ti]),
            key=lambda ti: (
                d0c + compile_c216.torus_dist(c, tail_info[ti]['fix0']) - compile_c216.torus_dist((0, 0), tail_info[ti]['fix0'])
                + 0.35 * compile_c216.torus_dist(c, tail_info[ti]['fix0']),
                len(bins[ti]) - raw_cap[ti]
            )
        )
        bins[best_ti].append(ci)

    # Order each drone's cells by increasing distance from (0,0) (with nearest-neighbor walk)
    paths = []
    for ti in range(32):
        rem = set(bins[ti])
        cur = (0, 0)
        p = []
        while rem:
            nxt = min(rem, key=lambda ci: (compile_c216.torus_dist(cur, R_list[ci]), -compile_c216.torus_dist(R_list[ci], tail_info[ti]['fix0'])))
            p.append(nxt); rem.remove(nxt); cur = R_list[nxt]
        paths.append(p)
    return paths

def export_v8_input(entry_path, paths_by_ti, emp_json_path, in_txt_path, base_data, mode='steiner', bias_mode='const', init_wat=None):
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base_data
    R_idx = {c: i for i, c in enumerate(R_list)}
    NR = len(R_list)
    emp = json.load(open(emp_json_path))
    NS = emp['NS']

    if mode == 'kraft5':
        spawn_pt = {f'w{ti}': (0, 0) for ti in range(32)}
        spawn_t = {f'w{ti}': 5 for ti in range(32)}
    else:
        spawn_pt, spawn_t, _ = extract_steiner_hubs(entry_path)

    Dmat = [[0] * NR for _ in range(NR)]
    for i in range(NR):
        x1, y1 = R_list[i]
        for j in range(NR):
            x2, y2 = R_list[j]
            dx = abs(x1 - x2); dy = abs(y1 - y2)
            Dmat[i][j] = min(dx, N - dx) + min(dy, N - dy)
    knn = [sorted((j for j in range(NR) if j != c), key=lambda j: Dmat[c][j])[:14] for c in range(NR)]

    with open(in_txt_path, 'w') as f:
        f.write(f"{NR} 32 {NS}\n")
        for i in range(NR):
            f.write(' '.join(map(str, Dmat[i])) + '\n')
        for i in range(NR):
            f.write(' '.join(map(str, knn[i])) + '\n')
        for ti in range(32):
            sx, sy = spawn_pt[f'w{ti}']
            f.write(' '.join(str(min(abs(x-sx), N-abs(x-sx)) + min(abs(y-sy), N-abs(y-sy))) for x, y in R_list) + '\n')
        for ti in range(32):
            fx, fy = tail_info[ti]['fix0']
            f.write(' '.join(str(min(abs(x-fx), N-abs(x-fx)) + min(abs(y-fy), N-abs(y-fy))) for x, y in R_list) + '\n')
        f.write(' '.join(str(spawn_t[f'w{ti}']) for ti in range(32)) + '\n')
        f.write(' '.join(str(emp['pt_dist'][ti]) for ti in range(32)) + '\n')
        biases = []
        for ti in range(32):
            b = emp['lp_bias'][ti]
            if bias_mode == 'const':
                biases.append(-0.0285)
            elif bias_mode == 'clamped':
                biases.append(max(-0.036, min(-0.016, b)))
            else:
                biases.append(-0.0285 + 0.5 * (b + 0.0285))
        f.write(' '.join(f"{b:.6f}" for b in biases) + '\n')
        f.write(f"{len(all_inline_edges)}\n")
        for u, v in all_inline_edges:
            f.write(f"{R_idx[u]} {R_idx[v]}\n")
        for ti in range(32):
            f.write(' '.join(f"{x:.6f}" for x in emp['raw_tail'][ti]) + '\n')
        for ti in range(32):
            f.write(' '.join(f"{x:.6f}" for x in emp['rb_dur'][ti]) + '\n')
        for ti in range(32):
            p = paths_by_ti[ti]
            w_init = (init_wat[ti] if init_wat is not None else (emp['ra_wat'][ti] if mode != 'kraft5' else 0))
            f.write(f"{len(p)} {w_init} " + ' '.join(map(str, p)) + '\n')

def load_sol_txt(path):
    paths = []; ra_wat = {}
    for ti, line in enumerate(open(path)):
        parts = list(map(int, line.split()))
        L, w = parts[0], parts[1]
        paths.append(parts[2:2 + L])
        if w: ra_wat[ti] = 1
    return paths, ra_wat

def compile_onto_entry(paths_by_ti, ra_water, entry_path, out_path, base_data, mode='steiner', verbose=True):
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base_data
    head_e, funcs_e, tail_e = pt.flatten_launch(open(entry_path).read())

    entry_post_rb = {}
    for ti in range(32):
        w = f'w{ti}'
        body = funcs_e[w][1]
        idx = next(i for i, l in enumerate(body) if l.strip().startswith('e = tl +') or l.strip().startswith('wuT = tl +'))
        entry_post_rb[ti] = body[idx:]

    if mode == 'kraft5':
        depths_by_w = {f'w{ti}': 5 for ti in range(32)}
        start_pos_by_w = {f'w{ti}': R_list[paths_by_ti[ti][0]] for ti in range(32)}
        new_launch = compile_c216.build_kraft_tree(depths_by_w, start_pos_by_w)
    else:
        spawn_pt, spawn_t, trunk = extract_steiner_hubs(entry_path)
        new_launch = {}
        for ti in range(32):
            w = f'w{ti}'
            p0 = R_list[paths_by_ti[ti][0]]
            new_launch[w] = list(trunk[w]) + [('M', d) for d in compile_c216.path_moves(spawn_pt[w], p0)]

    arr_act = {}
    def walk_t(w, t):
        ct = t
        for k, a in new_launch[w]:
            ct += 1
            if k == 'S': walk_t(a, ct)
        arr_act[w] = ct
    walk_t('w0', 0)

    inl_deg_c = defaultdict(int)
    for u, v in all_inline_edges:
        inl_deg_c[u] += 1; inl_deg_c[v] += 1

    who = {}
    for ti in range(32):
        w = f'w{ti}'
        p_cells = [R_list[idx] for idx in paths_by_ti[ti]]
        t_act = float(arr_act[w])
        for step, c in enumerate(p_cells):
            if step > 0:
                t_act += compile_c216.torus_dist(p_cells[step - 1], c)
            t_act += 2.0
            who[c] = (ti, step, t_act)
            t_act += 0.20 * inl_deg_c[c]

    inline_at = defaultdict(list)
    n_same = n_split_fast = n_split_wait = 0
    for u, v in all_inline_edges:
        tu, su, au = who[u]; tv, sv, av = who[v]
        if tu == tv:
            if su > sv:
                dd = compile_c216.edge_dir(u, v)
                inline_at[(tu, su)].append(('cas', dd, 1 if dd in compile_c216.UP_DIRS else 0))
            else:
                dd = compile_c216.edge_dir(v, u)
                inline_at[(tv, sv)].append(('cas', dd, 1 if dd in compile_c216.UP_DIRS else 0))
            n_same += 1
        else:
            if au >= av:
                dd = compile_c216.edge_dir(u, v)
                kind = 'xcasw_s' if (au - av) < 8.0 else 'xcas_s'
                inline_at[(tu, su)].append((kind, dd, 1 if dd in compile_c216.UP_DIRS else 0))
            else:
                dd = compile_c216.edge_dir(v, u)
                kind = 'xcasw_s' if (av - au) < 8.0 else 'xcas_s'
                inline_at[(tv, sv)].append((kind, dd, 1 if dd in compile_c216.UP_DIRS else 0))
            if kind == 'xcasw_s': n_split_wait += 1
            else: n_split_fast += 1

    new_funcs = {}
    total_ra_water_cells = 0
    for ti in range(32):
        w = f'w{ti}'
        info = tail_info[ti]
        p_cells = [R_list[idx] for idx in paths_by_ti[ti]]
        k_wat = int(ra_water.get(ti, 0))
        if k_wat > 0: total_ra_water_cells += k_wat

        plt_lines = []
        cur = p_cells[0]
        tl_emitted = False
        L = len(p_cells)
        for idx, c in enumerate(p_cells):
            if idx > 0:
                for d in compile_c216.path_moves(cur, c):
                    plt_lines.append(f'\tmove({d})')
                cur = c
            plt_lines.append('\ttill()')
            if k_wat == 1 and idx == L - 1:
                plt_lines.append('\tuse_item(Items.Water, 4)')
                plt_lines.append('\tplant(Entities.Cactus)')
                plt_lines.append('\ttl = get_time() - 0.0940')
                tl_emitted = True
            else:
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
        if not tl_emitted:
            plt_lines.append('\ttl = get_time()')

        for d in compile_c216.path_moves(cur, info['fix0']):
            plt_lines.append(f'\tmove({d})')

        ra_tail_safe = compile_c216.sanitize_tail_lines(info['raw_tail'], need_wA_false=info['need_wA_false'])
        new_funcs[w] = (new_launch[w], plt_lines + ra_tail_safe + entry_post_rb[ti])

    nsig = 31 + 4 * total_ra_water_cells
    new_head = [re.sub(r'^NSIG = \d+', f'NSIG = {nsig}', l) for l in head_e]
    if not any('def xcas_s(' in l for l in new_head):
        new_head = new_head + [''] + compile_c216.SAFE_HELPERS + ['']
    out_text = compile_c216.retree.build(new_head, new_funcs, tail_e, new_launch)
    open(out_path, 'w').write(out_text)
    if verbose:
        print(f"Wrote {out_path} (NSIG={nsig}, wat={total_ra_water_cells}, same={n_same}, sf={n_split_fast}, sw={n_split_wait})", flush=True)
    return out_path

def run_v8_one(cfg):
    name, in_txt, iters, seed, T0, T1, max_wat, wB, avg_w, mv_w, split_w, wat_cost = cfg
    out_txt = f'/tmp/sa14/{name}_sol.txt'
    t0 = time.time()
    r = subprocess.run([OPT_V8_BIN, in_txt, out_txt, str(iters), str(seed),
                        str(T0), str(T1), str(max_wat), str(wB), str(avg_w), str(mv_w), str(split_w), str(wat_cost)],
                       capture_output=True, text=True, check=True)
    return name, out_txt, time.time() - t0, r.stdout.strip()

def eval_sim_batch(paths, seeds=128, seed0=1000):
    cmd = ['cargo', '+nightly', '-Zscript', SIM_RS] + paths + [
        '--leaderboard', 'cactus', '--seed', str(seed0), '--seeds', str(seeds), '--brief'
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout + '\n' + r.stderr
    res = {}
    for p in paths:
        m = re.search(r'score \d+:\d+\.\d+ \((\d+\.\d+)s\).*?' + re.escape(p), out)
        fail = len(re.findall(r'FAILED.*?' + re.escape(p), out))
        if m: res[p] = (float(m.group(1)), fail)
        else: res[p] = (999.0, 999)
    return res, out
