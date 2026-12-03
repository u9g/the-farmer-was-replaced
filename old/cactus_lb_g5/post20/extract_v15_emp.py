#!/usr/bin/env python3
"""Extract 256-seed exact empirical stats from any post19-based entry for opt_v15."""
import sys, os, re, glob, json, math, tempfile, subprocess
from collections import Counter

sys.path.insert(0, '/tmp/sa15')
sys.path.insert(0, 'old/cactus_lb_g5/post17')
sys.path.insert(0, '/tmp/g7_dev')
sys.path.insert(0, '.claude/skills/cactus-diag')
import compile_c216
import sa14_core as sc
import passes_trace as pt
from cactus_diag import load

N = 32
DT = 200.0 / 6075.0
DIAG_RS = '.claude/skills/cactus-diag/tfwr_diag.rs'
BASE_ENTRY = '/tmp/sa14/g1826_rb_c256.py'

def tdist(a, b):
    dx = abs(a[0] - b[0]); dy = abs(a[1] - b[1])
    return min(dx, N - dx) + min(dy, N - dy)

def extract(entry_path, sol_json_path, out_json_path, seeds=256):
    base = sc.parse_base(BASE_ENTRY)
    head0, funcs0, tail0, R_list, all_inline_edges, tail_info = base
    R_idx = {c: i for i, c in enumerate(R_list)}
    NR = len(R_list)
    sol = json.load(open(sol_json_path))
    paths = [list(sol['p_by_ti'][str(ti)]) for ti in range(32)]
    rev_flags = sol.get('rev', [0] * 32)
    perm_in = sol.get('perm', list(range(32)))

    spawn_pt, spawn_t, trunk = sc.extract_steiner_hubs(entry_path)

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
        # Count planting water pours (any use_item(Items.Water, k) before wuT)
        wu_idx = next((idx for idx, s in enumerate(ra_lines) if s.startswith('wuT = tl +')), len(ra_lines))
        ra_wat[ti] = sum(1 for s in ra_lines[:wu_idx] if s.startswith('use_item(Items.Water'))

    tr_by_ti = []
    for ti in range(32):
        ep = tail_info[ti]['end_pos'] if (rev_flags[ti] and tail_info[ti]['is_pure_stars']) else tail_info[ti]['fix0']
        tr_by_ti.append(tdist(R_list[paths[ti][-1]], ep))

    cell_inl_deg = [0.0] * NR
    for u, v in all_inline_edges:
        cell_inl_deg[R_idx[u]] += 0.17 * DT
        cell_inl_deg[R_idx[v]] += 0.17 * DT

    model_lp = [0.0] * 32
    for ti in range(32):
        w = f'w{ti}'
        p = paths[ti]
        plen = tdist(spawn_pt[w], R_list[p[0]])
        for k in range(len(p) - 1):
            plen += tdist(R_list[p[k]], R_list[p[k + 1]])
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

    # Track empirically which R_list cells EVER get swapped in Round A!
    swapped_cells = set()

    with tempfile.TemporaryDirectory(prefix='v15_emp_') as td:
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
        ra_exit_pos = [Counter() for _ in range(32)]
        rb_start = [None] * 32
        harv_lags = []
        non_harv_lags = []

        DV = {'North': (0, 1), 'South': (0, -1), 'East': (1, 0), 'West': (-1, 0)}

        for f in files:
            evs, gs = load(f)
            harvs = [e for e in evs if e[2] == 'harvest']
            tA = harvs[0][0]; tB = harvs[1][0]
            harv_dr = harvs[0][1]
            d_to_ti = {}; d_lastP = {}; d_doneA = {}; d_last_fix = {}; d_pos_fix = {}
            d_rb_fp = {}; d_rb_end = {}; d_rb_lp = {}; d_rb_lfix = {}
            for e in evs:
                t, dr, kind, x, y, dd, ticks, loc, extra = e
                if t <= tA + 1e-6:
                    if kind == 'plant' and dr not in d_to_ti:
                        ln = int(loc.split(':')[-1])
                        if ln in line_owner: d_to_ti[dr] = line_owner[ln]
                    if kind == 'plant':
                        d_lastP[dr] = t; d_last_fix[dr] = t + DT; d_pos_fix[dr] = (x, y)
                    elif kind == 'harvest':
                        d_doneA[dr] = t
                    elif kind == 'use' and dr in d_lastP and t > d_lastP[dr] + 0.4:
                        if dr not in d_doneA: d_doneA[dr] = t
                    elif kind in ('swap', 'measure') and dr in d_lastP and dr not in d_doneA:
                        d_last_fix[dr] = t + (DT if kind == 'swap' else 0.001)
                        d_pos_fix[dr] = (x, y)
                    if kind == 'swap':
                        swapped_cells.add((x, y))
                        if dd in DV:
                            dx, dy = DV[dd]
                            swapped_cells.add(((x + dx) % N, (y + dy) % N))
                else:
                    if kind == 'plant' and dr not in d_rb_fp:
                        d_rb_fp[dr] = t
                        if dr in d_to_ti and rb_start[d_to_ti[dr]] is None:
                            rb_start[d_to_ti[dr]] = (x, y)
                    if kind == 'plant':
                        d_rb_lp[dr] = t; d_rb_lfix[dr] = t + DT
                    elif kind in ('swap', 'use'):
                        d_rb_lfix[dr] = t + DT
                    if kind == 'end': d_rb_end[dr] = t
                    elif kind in ('plant', 'swap', 'use') and dr not in d_rb_end: d_rb_end[dr] = t + DT

            for dr, ti in d_to_ti.items():
                lp = d_lastP[dr]; rf = d_last_fix.get(dr, lp + DT)
                emp_lp[ti].append(lp)
                emp_doneA[ti].append(d_doneA.get(dr, tA))
                raw_tail[ti].append(max(0.0, (rf - lp) - tr_by_ti[ti] * DT))
                ra_exit_pos[ti][d_pos_fix[dr]] += 1
                fp = d_rb_fp.get(dr, tA)
                if ti == 0:
                    eb = max(d_rb_lfix.get(dr, fp), d_rb_lp.get(dr, fp) + 1.000)
                else:
                    eb = d_rb_end.get(dr, tB)
                rb_dur[ti].append(eb - fp)
                lag = fp - tA
                if dr == harv_dr:
                    harv_lags.append((lag, pt_dist[ti] * DT, lag - pt_dist[ti] * DT))
                else:
                    non_harv_lags.append(lag)

        D_rb_fwd = [[0.0] * 32 for _ in range(32)]
        D_rb_rev = [[0.0] * 32 for _ in range(32)]
        can_rev = [1 if tail_info[ti]['is_pure_stars'] else 0 for ti in range(32)]
        for ti in range(32):
            tot_cnt = sum(ra_exit_pos[ti].values())
            for ci in range(32):
                rbs = rb_start[ci]
                if can_rev[ti]:
                    D_rb_fwd[ti][ci] = float(tdist(tail_info[ti]['end_pos'], rbs))
                    D_rb_rev[ti][ci] = float(tdist(tail_info[ti]['fix0'], rbs))
                else:
                    D_rb_fwd[ti][ci] = sum(cnt * tdist(pos, rbs) for pos, cnt in ra_exit_pos[ti].items()) / tot_cnt
                    D_rb_rev[ti][ci] = D_rb_fwd[ti][ci]

        lp_bias = []
        print(f'Extracted {NS} seeds from {entry_path}:')
        mean_hl = sum(x[0] for x in harv_lags) / len(harv_lags)
        mean_h_extra = sum(x[2] for x in harv_lags) / len(harv_lags)
        print(f'  Harv lag mean={mean_hl*1000:.1f}ms, extra over pt*DT={mean_h_extra*1000:.1f}ms | non-harv lag mean={sum(non_harv_lags)/len(non_harv_lags)*1000:.1f}ms')
        print(f'  Empirically NEVER swapped R_list cells: {sum(1 for c in R_list if c not in swapped_cells)} / {NR}')
        sum_lp = 0.0; sum_tail = 0.0; sum_done = 0.0
        for ti in range(32):
            m_lp = sum(emp_lp[ti]) / NS
            b = m_lp - model_lp[ti]
            lp_bias.append(b)
            m_tail = sum(raw_tail[ti]) / NS
            sd_tail = math.sqrt(sum((x - m_tail)**2 for x in raw_tail[ti]) / NS)
            m_done = sum(emp_doneA[ti]) / NS
            m_rb = sum(rb_dur[ti]) / NS
            sd_rb = math.sqrt(sum((x - m_rb)**2 for x in rb_dur[ti]) / NS)
            sum_lp += m_lp; sum_tail += m_tail + tr_by_ti[ti] * DT; sum_done += m_done
            print(f'  w{ti:2d}: L={len(paths[ti]):2d} tr={tr_by_ti[ti]} lp={m_lp:.3f} bias={b:+.4f} | tail={m_tail:.3f}±{sd_tail:.3f} (lp+t={m_lp+m_tail+tr_by_ti[ti]*DT:.3f}) done={m_done:.3f} | rb={m_rb:.3f}±{sd_rb:.3f} pt={pt_dist[ti]:2d} wat={ra_wat[ti]} rev={can_rev[ti]}')
        print(f'  MEANS: lp={sum_lp/32:.3f}s | tail+tr={sum_tail/32:.3f}s | lp+tail+tr={(sum_lp+sum_tail)/32:.3f}s | doneA={sum_done/32:.3f}s')

        # Unswapped cell mask (also check static inline edges!)
        inl_set = set()
        for u, v in all_inline_edges:
            inl_set.add(u); inl_set.add(v)
        never_swapped = [1 if (c not in swapped_cells and c not in inl_set) else 0 for c in R_list]

        out = {
            'NS': NS,
            'raw_tail': raw_tail,
            'rb_dur': rb_dur,
            'lp_bias': lp_bias,
            'pt_dist': pt_dist,
            'ra_wat': ra_wat,
            'can_rev': can_rev,
            'rb_start': [list(p) for p in rb_start],
            'D_rb_fwd': D_rb_fwd,
            'D_rb_rev': D_rb_rev,
            'harv_extra': mean_h_extra,
            'never_swapped': never_swapped,
        }
        json.dump(out, open(out_json_path, 'w'))
        print(f'Saved {out_json_path}')

if __name__ == '__main__':
    entry = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sa15/base_post19.py'
    sol_j = sys.argv[2] if len(sys.argv) > 2 else '/tmp/sa15/grand_unification_champion.json'
    out_j = sys.argv[3] if len(sys.argv) > 3 else '/tmp/sa15/p19_emp256.json'
    extract(entry, sol_j, out_j, seeds=256)
