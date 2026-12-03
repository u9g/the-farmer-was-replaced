#!/usr/bin/env python3
"""Self-contained race-free c2163a4 upgrader: optimal 5/4-star sorting + inlined hub_protect junctions."""
import sys, re, ast
from collections import defaultdict

DIR_DELTA = {"North": (0, 1), "South": (0, -1), "East": (1, 0), "West": (-1, 0)}

OLD_FSW_NE = """def fSW_NE():
\tv = measure()
\ts = measure(South)
\tw = measure(West)
\tif not s <= v >= w:
\t\tif w > s:
\t\t\tswap(West)
\t\t\tq = w
\t\t\tw = v
\t\t\tv = q
\t\telse:
\t\t\tswap(South)
\t\t\tq = s
\t\t\ts = v
\t\t\tv = q
\ta = measure(North)
\tb = measure(East)
\twhile not a >= v <= b:
\t\tif b < a:
\t\t\tswap(East)
\t\t\tq = b
\t\t\tb = v
\t\t\tv = q
\t\telse:
\t\t\tswap(North)
\t\t\tq = a
\t\t\ta = v
\t\t\tv = q
\t\tif not s <= v >= w:
\t\t\tif w > s:
\t\t\t\tswap(West)
\t\t\t\tq = w
\t\t\t\tw = v
\t\t\t\tv = q
\t\t\telse:
\t\t\t\tswap(South)
\t\t\t\tq = s
\t\t\t\ts = v
\t\t\t\tv = q"""

NEW_FSW_NE = """def fSW_NE():
\tv = measure()
\ts = measure(South)
\tw = measure(West)
\ta = measure(North)
\tb = measure(East)
\tif not s <= v >= w:
\t\tif not a < v > b:
\t\t\tif w > s:
\t\t\t\tswap(West)
\t\t\t\tq = w
\t\t\t\tw = v
\t\t\t\tv = q
\t\t\telse:
\t\t\t\tswap(South)
\t\t\t\tq = s
\t\t\t\ts = v
\t\t\t\tv = q
\twhile not a >= v <= b:
\t\tif b < a:
\t\t\tswap(East)
\t\t\tq = b
\t\t\tb = v
\t\t\tv = q
\t\telse:
\t\t\tswap(North)
\t\t\tq = a
\t\t\ta = v
\t\t\tv = q
\t\tif not s <= v >= w:
\t\t\tif w > s:
\t\t\t\tswap(West)
\t\t\t\tq = w
\t\t\t\tw = v
\t\t\t\tv = q
\t\t\telse:
\t\t\t\tswap(South)
\t\t\t\tq = s
\t\t\t\ts = v
\t\t\t\tv = q"""

OLD_FSSW_NE = """def fsSW_NE():
\twhile True:
\t\tv = measure()
\t\ta = measure(South)
\t\tb = measure(West)
\t\tif not a != None != b:
\t\t\tcontinue
\t\twhile not a <= v >= b:
\t\t\tif b > a:
\t\t\t\tswap(West)
\t\t\telse:
\t\t\t\tswap(South)
\t\t\tv = measure()
\t\t\ta = measure(South)
\t\t\tb = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif not a != None != b:
\t\t\tcontinue
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(South)
\t\tb = measure(West)
\t\twhile not a <= v >= b:
\t\t\tif b > a:
\t\t\t\tswap(West)
\t\t\telse:
\t\t\t\tswap(South)
\t\t\tv = measure()
\t\t\ta = measure(South)
\t\t\tb = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)"""

NEW_FSSW_NE = """def fsSW_NE():
\twhile True:
\t\tv = measure()
\t\ts = measure(South)
\t\tw = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif not (s != None != w and a != None != b):
\t\t\tcontinue
\t\tif not s <= v >= w:
\t\t\tif not a < v > b:
\t\t\t\twhile not s <= v >= w:
\t\t\t\t\tif w > s:
\t\t\t\t\t\tswap(West)
\t\t\t\t\telse:
\t\t\t\t\t\tswap(South)
\t\t\t\t\tv = measure()
\t\t\t\t\ts = measure(South)
\t\t\t\t\tw = measure(West)
\t\t\t\ta = measure(North)
\t\t\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(South)
\t\tb = measure(West)
\t\twhile not a <= v >= b:
\t\t\tif b > a:
\t\t\t\tswap(West)
\t\t\telse:
\t\t\t\tswap(South)
\t\t\tv = measure()
\t\t\ta = measure(South)
\t\t\tb = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)"""

OLD_FSS_NE = """def fsS_NE():
\twhile True:
\t\tv = measure()
\t\ta = measure(South)
\t\tif a == None:
\t\t\tcontinue
\t\twhile a > v:
\t\t\tswap(South)
\t\t\tv = measure()
\t\t\ta = measure(South)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif not a != None != b:
\t\t\tcontinue
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(South)
\t\twhile a > v:
\t\t\tswap(South)
\t\t\tv = measure()
\t\t\ta = measure(South)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)"""

NEW_FSS_NE = """def fsS_NE():
\twhile True:
\t\tv = measure()
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif not a != None != b:
\t\t\tcontinue
\t\twhile not a >= v <= b:
\t\t\tif b < a:
\t\t\t\tswap(East)
\t\t\telse:
\t\t\t\tswap(North)
\t\t\tv = measure()
\t\t\ta = measure(North)
\t\t\tb = measure(East)
\t\ta = measure(South)
\t\tif a == None:
\t\t\tcontinue
\t\tif a <= v:
\t\t\treturn
\t\tswap(South)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(North)
\t\tb = measure(East)
\t\twhile not a >= v <= b:
\t\t\tif b < a:
\t\t\t\tswap(East)
\t\t\telse:
\t\t\t\tswap(North)
\t\t\tv = measure()
\t\t\ta = measure(North)
\t\t\tb = measure(East)
\t\ta = measure(South)
\t\tif a <= v:
\t\t\treturn
\t\tswap(South)"""

OLD_FSW_NE_4 = """def fsW_NE():
\twhile True:
\t\tv = measure()
\t\ta = measure(West)
\t\tif a == None:
\t\t\tcontinue
\t\twhile a > v:
\t\t\tswap(West)
\t\t\tv = measure()
\t\t\ta = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif not a != None != b:
\t\t\tcontinue
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(West)
\t\twhile a > v:
\t\t\tswap(West)
\t\t\tv = measure()
\t\t\ta = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)"""

NEW_FSW_NE_4 = """def fsW_NE():
\twhile True:
\t\tv = measure()
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif not a != None != b:
\t\t\tcontinue
\t\twhile not a >= v <= b:
\t\t\tif b < a:
\t\t\t\tswap(East)
\t\t\telse:
\t\t\t\tswap(North)
\t\t\tv = measure()
\t\t\ta = measure(North)
\t\t\tb = measure(East)
\t\ta = measure(West)
\t\tif a == None:
\t\t\tcontinue
\t\tif a <= v:
\t\t\treturn
\t\tswap(West)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(North)
\t\tb = measure(East)
\t\twhile not a >= v <= b:
\t\t\tif b < a:
\t\t\t\tswap(East)
\t\t\telse:
\t\t\t\tswap(North)
\t\t\tv = measure()
\t\t\ta = measure(North)
\t\t\tb = measure(East)
\t\ta = measure(West)
\t\tif a <= v:
\t\t\treturn
\t\tswap(West)"""

def manhattan(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

def shortest_moves(p1, p2):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    res = []
    if dx > 0: res += ["East"] * dx
    elif dx < 0: res += ["West"] * (-dx)
    if dy > 0: res += ["North"] * dy
    elif dy < 0: res += ["South"] * (-dy)
    return res

def parse_all_junctions(lines):
    junctions = []
    for start_idx, l in enumerate(lines):
        if "wk = [" not in l:
            continue
        indent = len(lines[start_idx]) - len(lines[start_idx].lstrip("\t"))
        m_wk = re.search(r"wk = (\[[^\]]+\])", lines[start_idx])
        wk_init = eval(m_wk.group(1))
        n = len(wk_init)

        fn = "?"
        fn_start = 0
        for j in range(start_idx, -1, -1):
            m = re.match(r"^\t*def (\w+)\(", lines[j])
            if m:
                fn = m.group(1)
                fn_start = j
                break
        tls = sum(1 for j in range(fn_start, start_idx)
                  if len(lines[j]) - len(lines[j].lstrip("\t")) == indent and ("tl = get_time()" in lines[j] or "tl = pkq()" in lines[j]))
        rnd = "A" if tls <= 1 else "B"

        while_idx = None
        end_idx = None
        for j in range(start_idx + 1, min(len(lines), start_idx + 600)):
            if not lines[j].strip():
                continue
            ind = len(lines[j]) - len(lines[j].lstrip("\t"))
            st = lines[j].lstrip("\t")
            if ind == indent and st.startswith("while qi < qn:"):
                while_idx = j
            elif while_idx is not None and ind <= indent:
                end_idx = j - 1
                break
        if end_idx is None:
            end_idx = len(lines) - 1

        q_lines = []
        for j in range(start_idx, while_idx):
            if len(lines[j]) - len(lines[j].lstrip("\t")) == indent:
                m = re.match(r"q(\d+) = False", lines[j].lstrip("\t"))
                if m:
                    q_lines.append((int(m.group(1)), j))
        assert len(q_lines) == n, f"Expected {n} q=False at L{start_idx+1} ({fn}), got {q_lines}"

        start_cid = q_lines[0][0]
        pos = {}
        x, y = 0, 0
        cell_lo = defaultdict(list)
        cell_hi = defaultdict(list)
        for idx_q, (cid, ql) in enumerate(q_lines):
            nxt_ql = q_lines[idx_q + 1][1] if idx_q + 1 < n else while_idx
            blk = lines[ql:nxt_ql]
            for bl in blk:
                if len(bl) - len(bl.lstrip("\t")) == indent:
                    mm = re.match(r"move\((\w+)\)", bl.lstrip("\t"))
                    if mm:
                        dx, dy = DIR_DELTA[mm.group(1)]
                        x += dx; y += dy
            pos[cid] = (x, y)
            swaps = set(re.findall(r"swap\((\w+)\)", "".join(blk)))
            for d in ("South", "West"):
                if d in swaps:
                    cell_lo[cid].append(d)
            for d in ("North", "East"):
                if d in swaps:
                    cell_hi[cid].append(d)

        exit_moves = {c: 0 for c in range(n)}
        j = end_idx + 1
        if j < len(lines) and len(lines[j]) - len(lines[j].lstrip("\t")) == indent and lines[j].lstrip("\t").startswith("if cur =="):
            cur_branch = None
            seen_c = set()
            else_cnt = 0
            while j < len(lines):
                if not lines[j].strip():
                    j += 1; continue
                ind = len(lines[j]) - len(lines[j].lstrip("\t"))
                st = lines[j].lstrip("\t")
                if ind == indent:
                    m = re.match(r"(?:if|elif) cur == (\d+):", st)
                    if m:
                        cur_branch = int(m.group(1)); seen_c.add(cur_branch); j += 1; continue
                    elif st.startswith("else:"):
                        cur_branch = "else"; j += 1; continue
                    else:
                        break
                elif ind == indent + 1 and cur_branch is not None:
                    if st.startswith("move("):
                        if cur_branch == "else": else_cnt += 1
                        else: exit_moves[cur_branch] += 1
                    j += 1
                else:
                    break
            for c in range(n):
                if c not in seen_c:
                    exit_moves[c] = else_cnt

        pos_to_cid = {p: c for c, p in pos.items()}
        ext_cells = {}
        edges = set()
        cell_lo_map = defaultdict(list)
        cell_hi_map = defaultdict(list)
        for c in range(n):
            cx, cy = pos[c]
            for d in cell_lo.get(c, []):
                dx, dy = DIR_DELTA[d]
                np = (cx + dx, cy + dy)
                if np in pos_to_cid:
                    tid = pos_to_cid[np]
                else:
                    if np not in ext_cells:
                        ext_cells[np] = n + len(ext_cells)
                    tid = ext_cells[np]
                edges.add((tid, c))
                cell_lo_map[c].append((d, tid))
            for d in cell_hi.get(c, []):
                dx, dy = DIR_DELTA[d]
                np = (cx + dx, cy + dy)
                if np in pos_to_cid:
                    tid = pos_to_cid[np]
                else:
                    if np not in ext_cells:
                        ext_cells[np] = n + len(ext_cells)
                    tid = ext_cells[np]
                edges.add((c, tid))
                cell_hi_map[c].append((d, tid))

        junctions.append({
            "idx": len(junctions),
            "fn": fn,
            "round": rnd,
            "start": start_idx + 1,
            "end": end_idx + 1,
            "indent": indent,
            "n": n,
            "start_cid": start_cid,
            "pos": pos,
            "ext_cells": ext_cells,
            "edges": sorted(edges),
            "cell_lo": dict(cell_lo),
            "cell_hi": dict(cell_hi),
            "cell_lo_map": dict(cell_lo_map),
            "cell_hi_map": dict(cell_hi_map),
            "exit_moves": exit_moves,
        })
    return junctions

def emit_fix_block(c, j, ind, read_dirs=None, protect_target=None, protect_prefer=None, phase2=False, p2_prot=False):
    n = j["n"]
    los = j["cell_lo_map"].get(c, [])
    his = j["cell_hi_map"].get(c, [])
    ext_lo = {k: [tid for _, tid in j["cell_lo_map"].get(k, []) if tid >= n] for k in range(n)}
    ext_hi = {k: [tid for _, tid in j["cell_hi_map"].get(k, []) if tid >= n] for k in range(n)}

    def vn(tid):
        return f"v{tid}" if tid < n else f"x{tid}"

    def brk_cond(nb, val_var):
        conds = [f"x{e} > {val_var}" for e in ext_lo[nb]] + [f"x{e} < {val_var}" for e in ext_hi[nb]]
        return " or ".join(conds) if conds else "False"

    def do_swap(pind, d, tid):
        vc = f"v{c}"
        vt = vn(tid)
        if tid >= n:
            # External neighbor: re-read from board right after swap so v_c & x_e NEVER desync on concurrent drone swap!
            return [
                f"{pind}swap({d})",
                f"{pind}{vc} = measure()",
                f"{pind}{vt} = measure({d})",
            ]
        else:
            return [
                f"{pind}swap({d})",
                f"{pind}q = {vt}",
                f"{pind}{vt} = {vc}",
                f"{pind}{vc} = q",
            ]

    def refresh_ext(pind, pairs):
        return [f"{pind}{vn(tid)} = measure({d})" for d, tid in pairs if tid >= n]

    out = []
    if read_dirs is None:
        if phase2:
            for d, tid in los + his:
                if tid >= n:
                    out.append(f"{ind}{vn(tid)} = measure({d})")
    else:
        for d, tid, need_wait in read_dirs:
            if d is None:
                out.append(f"{ind}v{c} = measure()")
            else:
                out.append(f"{ind}{vn(tid)} = measure({d})")
                if need_wait:
                    out.append(f"{ind}while {vn(tid)} == None:")
                    out.append(f"{ind}\t{vn(tid)} = measure({d})")

    vc = f"v{c}"
    if protect_target is not None:
        pt = protect_target
        pp = protect_prefer
        lo_tids = [t for _, t in los]
        if pt in lo_tids:
            d_pt = [d for d, t in los if t == pt][0]
            d_pp = [d for d, t in los if t == pp][0]
            d_hi, t_hi = his[0]
            brk = brk_cond(pt, vc)
            out.append(f"{ind}while True:")
            out.extend(refresh_ext(ind + "\t", his))
            out.append(f"{ind}\tif {vn(pp)} > {vc}:")
            out.extend(do_swap(ind + "\t\t", d_pp, pp))
            out.append(f"{ind}\telif {vn(pt)} > {vc} and not ({brk}):")
            out.extend(do_swap(ind + "\t\t", d_pt, pt))
            out.append(f"{ind}\telif {vn(t_hi)} < {vc}:")
            out.extend(do_swap(ind + "\t\t", d_hi, t_hi))
            out.append(f"{ind}\telse:")
            out.append(f"{ind}\t\tbreak")
        else:
            d_pt = [d for d, t in his if t == pt][0]
            d_pp = [d for d, t in his if t == pp][0]
            d_lo, t_lo = los[0]
            brk = brk_cond(pt, vc)
            out.append(f"{ind}while True:")
            out.extend(refresh_ext(ind + "\t", los))
            out.append(f"{ind}\tif {vn(pp)} < {vc}:")
            out.extend(do_swap(ind + "\t\t", d_pp, pp))
            out.append(f"{ind}\telif {vn(pt)} < {vc} and not ({brk}):")
            out.extend(do_swap(ind + "\t\t", d_pt, pt))
            out.append(f"{ind}\telif {vn(t_lo)} > {vc}:")
            out.extend(do_swap(ind + "\t\t", d_lo, t_lo))
            out.append(f"{ind}\telse:")
            out.append(f"{ind}\t\tbreak")
        return out

    if len(los) == 2 and len(his) == 1:
        (d0, t0), (d1, t1) = los
        (dh, th) = his[0]
        v0, v1, vh = vn(t0), vn(t1), vn(th)
        out.append(f"{ind}if not {v0} <= {vc} >= {v1}:")
        out.append(f"{ind}\tif {v1} > {v0}:")
        out.extend(do_swap(ind + "\t\t", d1, t1))
        out.append(f"{ind}\telse:")
        out.extend(do_swap(ind + "\t\t", d0, t0))
        out.extend(refresh_ext(ind, his))
        out.append(f"{ind}while {vh} < {vc}:")
        out.extend(do_swap(ind + "\t", dh, th))
        out.extend(refresh_ext(ind + "\t", los))
        out.append(f"{ind}\tif not {v0} <= {vc} >= {v1}:")
        out.append(f"{ind}\t\tif {v1} > {v0}:")
        out.extend(do_swap(ind + "\t\t\t", d1, t1))
        out.append(f"{ind}\t\telse:")
        out.extend(do_swap(ind + "\t\t\t", d0, t0))
        out.extend(refresh_ext(ind + "\t", his))
    elif len(los) == 1 and len(his) == 2:
        (dl, tl) = los[0]
        (d0, t0), (d1, t1) = his
        vl, v0, v1 = vn(tl), vn(t0), vn(t1)
        out.append(f"{ind}if not {v0} >= {vc} <= {v1}:")
        out.append(f"{ind}\tif {v1} < {v0}:")
        out.extend(do_swap(ind + "\t\t", d1, t1))
        out.append(f"{ind}\telse:")
        out.extend(do_swap(ind + "\t\t", d0, t0))
        out.extend(refresh_ext(ind, los))
        out.append(f"{ind}while {vl} > {vc}:")
        out.extend(do_swap(ind + "\t", dl, tl))
        out.extend(refresh_ext(ind + "\t", his))
        out.append(f"{ind}\tif not {v0} >= {vc} <= {v1}:")
        out.append(f"{ind}\t\tif {v1} < {v0}:")
        out.extend(do_swap(ind + "\t\t\t", d1, t1))
        out.append(f"{ind}\t\telse:")
        out.extend(do_swap(ind + "\t\t\t", d0, t0))
        out.extend(refresh_ext(ind + "\t", los))
    elif len(los) == 1 and len(his) == 1:
        (dl, tl) = los[0]
        (dh, th) = his[0]
        vl, vh = vn(tl), vn(th)
        out.append(f"{ind}if {vl} > {vc}:")
        out.extend(do_swap(ind + "\t", dl, tl))
        out.extend(refresh_ext(ind + "\t", his))
        out.append(f"{ind}if {vh} < {vc}:")
        out.extend(do_swap(ind + "\t", dh, th))
        out.extend(refresh_ext(ind + "\t", los))
        out.append(f"{ind}\tif {vl} > {vc}:")
        out.extend(do_swap(ind + "\t\t", dl, tl))
    elif len(los) == 2 and len(his) == 2:
        (d0, t0), (d1, t1) = los
        (dh0, th0), (dh1, th1) = his
        v0, v1, h0, h1 = vn(t0), vn(t1), vn(th0), vn(th1)
        out.append(f"{ind}if not {v0} <= {vc} >= {v1}:")
        out.append(f"{ind}\tif not {h0} < {vc} > {h1}:")
        out.append(f"{ind}\t\tif {v1} > {v0}:")
        out.extend(do_swap(ind + "\t\t\t", d1, t1))
        out.append(f"{ind}\t\telse:")
        out.extend(do_swap(ind + "\t\t\t", d0, t0))
        out.extend(refresh_ext(ind, his))
        out.append(f"{ind}while not {h0} >= {vc} <= {h1}:")
        out.append(f"{ind}\tif {h1} < {h0}:")
        out.extend(do_swap(ind + "\t\t", dh1, th1))
        out.append(f"{ind}\telse:")
        out.extend(do_swap(ind + "\t\t", dh0, th0))
        out.extend(refresh_ext(ind + "\t", los))
        out.append(f"{ind}\tif not {v0} <= {vc} >= {v1}:")
        out.append(f"{ind}\t\tif {v1} > {v0}:")
        out.extend(do_swap(ind + "\t\t\t", d1, t1))
        out.append(f"{ind}\t\telse:")
        out.extend(do_swap(ind + "\t\t\t", d0, t0))
        out.extend(refresh_ext(ind + "\t", his))
    else:
        raise ValueError(f"Unsupported star degree len(los)={len(los)}, len(his)={len(his)} at {j['fn']}")
    return out

def emit_inline_junction(j, base_ind, shape3_skip=False, p2_prot=False):
    n = j["n"]
    pos = j["pos"]
    start = j["start_cid"]
    lo_map = j["cell_lo_map"]
    hi_map = j["cell_hi_map"]
    exit_m = j["exit_moves"]
    dist = [[manhattan(pos[a], pos[b]) for b in range(n)] for a in range(n)]
    adj = {c: [b for b in range(n) if dist[c][b] == 1] for c in range(n)}
    degs = sorted(len(v) for v in adj.values())

    def vn(tid):
        return f"v{tid}" if tid < n else f"x{tid}"

    out = []
    known_nodes = set()
    cur = start

    if n == 4 and degs == [1, 1, 1, 3] and len(adj[start]) == 1:
        hub = adj[start][0]
        others = [c for c in range(n) if c != start and c != hub]
        hub_lo = [t for _, t in lo_map.get(hub, [])]
        if start in hub_lo:
            same_leaf = [c for c in others if c in hub_lo][0]
            opp_leaf = [c for c in others if c not in hub_lo][0]
        else:
            hub_hi = [t for _, t in hi_map.get(hub, [])]
            same_leaf = [c for c in others if c in hub_hi][0]
            opp_leaf = [c for c in others if c not in hub_hi][0]
        phase1_seq = [
            (start, True, None, None),
            (hub, True, start, same_leaf),
            (same_leaf, True, None, None),
            (hub, False, None, None),
            (opp_leaf, True, None, None),
        ]
        start_exts = set(tid for _, tid in lo_map.get(start, []) + hi_map.get(start, []) if tid >= n)
        same_exts = set(tid for _, tid in lo_map.get(same_leaf, []) + hi_map.get(same_leaf, []) if tid >= n)
        can_skip_same = shape3_skip and same_exts.issubset(start_exts)

        if can_skip_same:
            cid, is_first, pt, pp = phase1_seq[0]
            rdirs = [(None, cid, False)]
            known_nodes.add(cid)
            for d, tid in lo_map.get(cid, []) + hi_map.get(cid, []):
                rdirs.append((d, tid, True)); known_nodes.add(tid)
            out.extend(emit_fix_block(cid, j, base_ind, read_dirs=rdirs, p2_prot=p2_prot))

            cid, is_first, pt, pp = phase1_seq[1]
            for d in shortest_moves(pos[cur], pos[cid]):
                out.append(f"{base_ind}move({d})")
            cur = cid
            rdirs = []
            for d, tid in lo_map.get(cid, []) + hi_map.get(cid, []):
                if tid not in known_nodes:
                    rdirs.append((d, tid, True)); known_nodes.add(tid)
            out.extend(emit_fix_block(cid, j, base_ind, read_dirs=rdirs, protect_target=pt, protect_prefer=pp))

            sl_conds = [f"{vn(t)} > v{same_leaf}" for _, t in lo_map.get(same_leaf, [])] + [f"v{same_leaf} > {vn(t)}" for _, t in hi_map.get(same_leaf, [])]
            out.append(f"{base_ind}if {' or '.join(sl_conds)}:")
            for d in shortest_moves(pos[hub], pos[same_leaf]):
                out.append(f"{base_ind}\tmove({d})")
            sl_rdirs = [(d, tid, False) for d, tid in lo_map.get(same_leaf, []) + hi_map.get(same_leaf, []) if tid >= n]
            out.extend(emit_fix_block(same_leaf, j, base_ind + "\t", read_dirs=sl_rdirs, p2_prot=p2_prot))
            for d in shortest_moves(pos[same_leaf], pos[hub]):
                out.append(f"{base_ind}\tmove({d})")
            out.extend(emit_fix_block(hub, j, base_ind, read_dirs=[], p2_prot=p2_prot))

            cid = phase1_seq[4][0]
            for d in shortest_moves(pos[hub], pos[cid]):
                out.append(f"{base_ind}move({d})")
            cur = cid
            rdirs = []
            for d, tid in lo_map.get(cid, []) + hi_map.get(cid, []):
                if tid not in known_nodes:
                    rdirs.append((d, tid, True)); known_nodes.add(tid)
            out.extend(emit_fix_block(cid, j, base_ind, read_dirs=rdirs, p2_prot=p2_prot))
        else:
            for step_i, (cid, is_first, pt, pp) in enumerate(phase1_seq):
                if step_i > 0:
                    for d in shortest_moves(pos[cur], pos[cid]):
                        out.append(f"{base_ind}move({d})")
                    cur = cid
                rdirs = []
                if cid not in known_nodes:
                    rdirs.append((None, cid, False)); known_nodes.add(cid)
                for d, tid in lo_map.get(cid, []) + hi_map.get(cid, []):
                    if tid not in known_nodes:
                        rdirs.append((d, tid, True)); known_nodes.add(tid)
                    elif tid >= n and is_first:
                        rdirs.append((d, tid, False))
                out.extend(emit_fix_block(cid, j, base_ind, read_dirs=rdirs, protect_target=pt, protect_prefer=pp, p2_prot=p2_prot))
    else:
        order = [start]
        rem = set(range(n)) - {start}
        while rem:
            nxt = min(rem, key=lambda c: (dist[order[-1]][c], c))
            order.append(nxt); rem.remove(nxt)
        for step_i, cid in enumerate(order):
            if step_i > 0:
                for d in shortest_moves(pos[cur], pos[cid]):
                    out.append(f"{base_ind}move({d})")
                cur = cid
            rdirs = []
            if cid not in known_nodes:
                rdirs.append((None, cid, False)); known_nodes.add(cid)
            for d, tid in lo_map.get(cid, []) + hi_map.get(cid, []):
                if tid not in known_nodes:
                    rdirs.append((d, tid, True)); known_nodes.add(tid)
                elif tid >= n:
                    rdirs.append((d, tid, False))
            out.extend(emit_fix_block(cid, j, base_ind, read_dirs=rdirs, p2_prot=p2_prot))

    out.append(f"{base_ind}cur = {cur}")
    out.append(f"{base_ind}while True:")
    for c in range(n):
        conds = [f"{vn(t)} > v{c}" for _, t in lo_map.get(c, [])] + [f"v{c} > {vn(t)}" for _, t in hi_map.get(c, [])]
        out.append(f"{base_ind}\td{c} = {' or '.join(conds)}")
    for a in range(n):
        kw = "if" if a == 0 else "elif"
        out.append(f"{base_ind}\t{kw} cur == {a}:")
        order = sorted([b for b in range(n) if b != a], key=lambda b: (dist[a][b], -exit_m[b], b))
        first_b = True
        for b in order:
            kw2 = "if" if first_b else "elif"
            first_b = False
            out.append(f"{base_ind}\t\t{kw2} d{b}:")
            for d in shortest_moves(pos[a], pos[b]):
                out.append(f"{base_ind}\t\t\tmove({d})")
            out.append(f"{base_ind}\t\t\tcur = {b}")
        out.append(f"{base_ind}\t\telif d{a}:")
        out.append(f"{base_ind}\t\t\tpass")
        out.append(f"{base_ind}\t\telse:")
        out.append(f"{base_ind}\t\t\tbreak")
    for c in range(n):
        kw = "if" if c == 0 else "elif"
        out.append(f"{base_ind}\t{kw} cur == {c}:")
        out.extend(emit_fix_block(c, j, base_ind + "\t\t", phase2=True, p2_prot=p2_prot))
    return "\n".join(out) + "\n"

def upgrade_entry(in_path, out_path, shape3_skip=False, p2_prot=False):
    lines = open(in_path).read().splitlines(keepends=True)
    junctions = parse_all_junctions(lines)
    new_lines = list(lines)
    for j in sorted(junctions, key=lambda x: x["start"], reverse=True):
        s_idx = j["start"] - 1
        e_idx = j["end"]
        ind = "\t" * j["indent"]
        repl = emit_inline_junction(j, ind, shape3_skip=shape3_skip, p2_prot=p2_prot)
        new_lines[s_idx:e_idx] = [repl]

    code = "".join(new_lines)
    assert OLD_FSW_NE in code
    assert OLD_FSSW_NE in code
    assert OLD_FSS_NE in code
    assert OLD_FSW_NE_4 in code
    code = code.replace(OLD_FSW_NE, NEW_FSW_NE)
    code = code.replace(OLD_FSSW_NE, NEW_FSSW_NE)
    code = code.replace(OLD_FSS_NE, NEW_FSS_NE)
    code = code.replace(OLD_FSW_NE_4, NEW_FSW_NE_4)

    nn = sum(1 for _ in ast.walk(ast.parse(code)))
    open(out_path, "w", newline="\n").write(code)
    print(f"Wrote {out_path} ({len(code.splitlines())} lines, py_nodes={nn})")

if __name__ == "__main__":
    upgrade_entry("/tmp/sa9/candG_18_26_opt.py", "/tmp/sa14/g1826_hp.py", shape3_skip=False)
    upgrade_entry("/tmp/sa9/candG_18_26_opt.py", "/tmp/sa14/g1826_hp_s3.py", shape3_skip=True)
