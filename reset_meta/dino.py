"""Dinosaur snake subsystem meta-generator (16x16 multi-phase snake: helper -> free -> line -> cyc -> M6).

Demonstrates compile-time table synthesis and hot-path specialization:
  1. Compile-time 16x16 two-halves Hamiltonian cycle & neighbor/corner/mask table synthesis
     (`IDX`, `PX`, `PY`, `NB`, `NB2`, `COR`, `MT`, `MT2`, `ORD`) — bit-exact, zero runtime setup cost.
  2. Compile-time shortest-path DAG DP for `M6_SW2_MAX` (exact upper bound on shortcut `sw2` safety).
  3. Compile-time prefix-compatibility DP for `M6_BEST_M`, `M6_DVS`, `M6_TBS`, `M6_DVC`, `M6_TBC`,
     `M6_CBEST`, `M6_PAIR`, `M6_PAIR2` directly from `M6_J0S`, `m6_mk_4x8`, and `m6_mk_cross`.
  4. Specialized 4-bit occupancy-mask split checkers (`chk`, `chk_plan`, `chk_line`) from one spec.
  5. Shared 3-leg straight-run segment validator/rollback macro across `plan_fast` and `plan`.
  6. Shared anti-oscillation axis-step macro inside `fly()`.
  7. Compile-time dead-branch folding for `HALVES` (controlled via `CompileConfig.halves`).
"""

from __future__ import annotations

from typing import Any

from .ir import Emitter, bake_const, swap_vars


# ---------------------------------------------------------------------------
# Compile-Time Table Synthesis (Bit-Exact with Shipped 16x16 Dino Tables)
# ---------------------------------------------------------------------------

M6_J0S: tuple[str, ...] = (
    "EEEEEEENWWWWWWWNEEEEEEENWWWWWWW",
    "EEEEEEENNNWWWWWWSEEEEESWWWWWWNN",
    "NNEEEEEESWWWWWSEEEEEENNNWWWWWWW",
    "EEEENWWWWNEEEEESSEENWNENWWWWWWW",
    "EEEEEEENNNWWWSEESWWWWWWNEEENWWW",
    "NNEESWSEEEEEENWWWWNEEEENWWWWWWW",
    "EEEENWNEESSEENWNENWWWWWWSESWWNN",
    "EEEEENWNEESSENNNWWWWWWSEESWWWNN",
    "EEEEENWWWWWNEEEEEESSENNNWWWWWWW",
    "NESENESENESEENWNENWWSWNWSWNWSWN",
    "NNEEEESWWWSEEEEEENWWNEENWWWWWWW",
    "EEEEEEENNNWSSWWWWWWNEEEEENWWWWW",
    "EENWWNEEESSEEEENWWWNEEENWWWWWWW",
    "EEEEEEENNNWWWWWSEEEESWWWWWWNENW",
    "NESEEEEEENWWWWWNEEEEENWWWWWWSWN",
    "EEEEEEENNNWWWWSEEESWWWWWWNEENWW",
    "NNEEEEESWWWWSEEEEEENWNENWWWWWWW",
    "NNESSEEEEEENWWWWWNEEEEENWWWWWWW",
    "EEEEEEENNNWWSESWWWWWWNEEEENWWWW",
    "NNEEESWWSEEEEEENWWWNEEENWWWWWWW",
    "ENWNEESSEEEEENWWWWNEEEENWWWWWWW",
    "NESENESEEEENWWWNEEENWWWWSWNWSWN",
    "EEEEEEENNNWSSWNNWSSWNNWSSWWNENW",
    "EEENWWWNEEEESSEEENWWNEENWWWWWWW",
    "EEENWNEESSEEENWWNEENWWWWWWSSWNN",
)


def _py_m6_mk_4x8(j: int, m: int) -> list[tuple[int, int]]:
    if j == 0:
        x, y, p = 0, 0, [(0, 0)]
        for ch in M6_J0S[m]:
            if ch == "E":
                x += 1
            elif ch == "W":
                x -= 1
            elif ch == "N":
                y += 1
            else:
                y -= 1
            p.append((x, y))
        return p
    r0 = 4 * j
    H = r0 + 4
    p: list[tuple[int, int]] = []
    if m < 6:
        a = m + 1
        for y in range(r0 + 1):
            p.append((0, y))
        for x in range(1, a + 1):
            p.append((x, r0))
        for ri in range(r0):
            y = r0 - 1 - ri
            xs = range(a, 0, -1) if ri % 2 == 0 else range(1, a + 1)
            for x in xs:
                p.append((x, y))
        for ri in range(r0):
            xs = range(a + 1, 8) if ri % 2 == 0 else range(7, a, -1)
            for x in xs:
                p.append((x, ri))
        for x in range(a + 1, 8):
            p.append((x, r0))
        for x in range(7, -1, -1):
            p.append((x, r0 + 1))
        for x in range(8):
            p.append((x, r0 + 2))
        for x in range(7, -1, -1):
            p.append((x, r0 + 3))
        return p
    if m < 12:
        a = m - 5
        for y in range(r0 + 3):
            p.append((0, y))
        for x in range(1, a + 1):
            p.append((x, r0 + 2))
        for x in range(a, 0, -1):
            p.append((x, r0 + 1))
        for x in range(1, a + 1):
            p.append((x, r0))
        for ri in range(r0):
            y = r0 - 1 - ri
            xs = range(a, 0, -1) if ri % 2 == 0 else range(1, a + 1)
            for x in xs:
                p.append((x, y))
        for ri in range(r0 + 3):
            xs = range(a + 1, 8) if ri % 2 == 0 else range(7, a, -1)
            for x in xs:
                p.append((x, ri))
        for x in range(7, -1, -1):
            p.append((x, r0 + 3))
        return p
    for x in range(8):
        p.append((x, 0))
    for y in range(1, H):
        p.append((7, y))
    for x in range(6, 0, -1):
        p.append((x, H - 1))
    for ri in range(H - 2):
        y = H - 2 - ri
        xs = range(1, 7) if ri % 2 == 0 else range(6, 0, -1)
        for x in xs:
            p.append((x, y))
    for y in range(1, H):
        p.append((0, y))
    return p


def _py_m6_mk_cross(ctype: int, m: int) -> list[tuple[int, int]]:
    p: list[tuple[int, int]] = []
    if ctype == 0:
        a = 8 + m
        p.extend([(7, 0), (7, 1)])
        for x in range(8, a + 1):
            p.append((x, 1))
        for x in range(a, 7, -1):
            p.append((x, 2))
        p.append((7, 2))
        for x in range(6, 0, -1):
            p.append((x, 2))
        for x in range(1, 7):
            p.append((x, 1))
        for x in range(6, -1, -1):
            p.append((x, 0))
        p.extend([(0, 1), (0, 2), (0, 3)])
        for x in range(1, 16):
            p.append((x, 3))
        for x in range(15, a, -1):
            p.append((x, 2))
        for x in range(a + 1, 16):
            p.append((x, 1))
        for x in range(15, 7, -1):
            p.append((x, 0))
        return p
    if ctype == 1:
        a = 8 + m
        for y in range(6):
            p.append((7, y))
        for x in range(8, a + 1):
            p.append((x, 5))
        for x in range(a, 7, -1):
            p.append((x, 6))
        p.append((7, 6))
        for ri, y in enumerate(range(6, 0, -1)):
            xs = range(6, 0, -1) if ri % 2 == 0 else range(1, 7)
            for x in xs:
                p.append((x, y))
        for x in range(6, -1, -1):
            p.append((x, 0))
        for y in range(1, 8):
            p.append((0, y))
        for x in range(1, 16):
            p.append((x, 7))
        for x in range(15, a, -1):
            p.append((x, 6))
        for x in range(a + 1, 16):
            p.append((x, 5))
        for x in range(15, 7, -1):
            p.append((x, 4))
        return p
    a = 9 + m
    p.extend([(7, 4), (7, 5)])
    for y in range(5, 0, -1):
        p.append((8, y))
    for x in range(9, a + 1):
        p.append((x, 1))
    for ri, y in enumerate(range(2, 7)):
        xs = range(a, 8, -1) if ri % 2 == 0 else range(9, a + 1)
        for x in xs:
            p.append((x, y))
    p.extend([(8, 6), (7, 6)])
    for x in range(6, 0, -1):
        p.append((x, 6))
    for x in range(1, 7):
        p.append((x, 5))
    for x in range(6, -1, -1):
        p.append((x, 4))
    p.extend([(0, 5), (0, 6), (0, 7)])
    for x in range(1, 16):
        p.append((x, 7))
    for ri, y in enumerate(range(6, 0, -1)):
        xs = range(15, a, -1) if ri % 2 == 0 else range(a + 1, 16)
        for x in xs:
            p.append((x, y))
    for x in range(15, 7, -1):
        p.append((x, 0))
    return p


def _build_mode_div_tables(
    paths: list[list[tuple[int, int]]], W: int, H: int
) -> tuple[tuple[int, ...], tuple[tuple[int, ...], ...], tuple[tuple[int, ...], ...]]:
    """Compute (best_mode, divergence_id[mode][step], best_compatible[div_id][cell])."""
    nm = len(paths)
    N = W * H
    L = len(paths[0])
    pos: list[list[int]] = []
    for p in paths:
        arr = [0] * N
        for idx, (x, y) in enumerate(p):
            arr[x * H + y] = idx
        pos.append(arr)
    best_m = tuple(min(range(nm), key=lambda m: pos[m][la]) for la in range(N))
    dvs: list[tuple[int, ...]] = []
    tbs: list[tuple[int, ...]] = []
    tb_map: dict[tuple[int, ...], int] = {}
    for m in range(nm):
        row: list[int] = []
        pm = paths[m]
        for i in range(L):
            compat = [m2 for m2 in range(nm) if paths[m2][: i + 1] == pm[: i + 1]]
            if len(compat) <= 1:
                row.append(-1)
            else:
                tb = tuple(min(compat, key=lambda m2: pos[m2][la]) for la in range(N))
                if tb not in tb_map:
                    tb_map[tb] = len(tbs)
                    tbs.append(tb)
                row.append(tb_map[tb])
        dvs.append(tuple(row))
    return best_m, tuple(dvs), tuple(tbs)


def synthesize_dino_tables(N: int = 16) -> dict[str, Any]:
    """Synthesize all 16x16 dinosaur snake geometry and M6 block-mode tables at compile time."""
    S = N * N
    h = N // 2
    PX: list[int] = []
    PY: list[int] = []
    for y in range(N):
        xs = range(h - 1, -1, -1) if y % 2 == 0 else range(h)
        for x in xs:
            PX.append(x)
            PY.append(y)
    for c in range(N):
        xs = range(h, N) if c % 2 == 0 else range(N - 1, h - 1, -1)
        for x in xs:
            PX.append(x)
            PY.append(N - 1 - c)
    IDX = [[0] * N for _ in range(N)]
    for i in range(S):
        IDX[PX[i]][PY[i]] = i

    dx4, dy4 = (0, 1, 0, -1), (1, 0, -1, 0)
    cdx, cdy = (1, 1, -1, -1), (1, -1, -1, 1)
    NB, NB2, COR = [], [], []
    d1, d2 = [], []
    for i in range(S):
        x, y = PX[i], PY[i]
        nb, nb2, cor = [], [], []
        fdeltas = []
        for k in range(4):
            nx, ny = x + dx4[k], y + dy4[k]
            if 0 <= nx < N and 0 <= ny < N:
                v = IDX[nx][ny]
                nb.append(v)
                nb2.append(v)
                fdeltas.append((v - i) % S)
            else:
                nb.append(-1)
                nb2.append(S)
        for k in range(4):
            nx, ny = x + cdx[k], y + cdy[k]
            cor.append(IDX[nx][ny] if 0 <= nx < N and 0 <= ny < N else S)
        NB.append(tuple(nb))
        NB2.append(tuple(nb2))
        COR.append(tuple(cor))
        fdeltas.sort(reverse=True)
        b1, b2 = 1000000, 1000000
        for dv in fdeltas:
            if dv != 1 and dv != S - 1:
                if b1 == 1000000:
                    b1 = dv
                b2 = dv
        if b1 == b2:
            b1 = S
        d1.append(b1)
        d2.append(b2)

    # Shortest-path DP on 2-lap DAG -> M6_SW2_MAX
    M = 2 * S
    dist = [[9999] * M for _ in range(M)]
    for v in range(M):
        dist[v][v] = 0
    for u in range(M - 1, -1, -1):
        i = u % S
        jumps = [1]
        if d2[i] < S:
            jumps.append(d2[i])
        if d1[i] < S:
            jumps.append(d1[i])
        for v in range(u + 1, min(M, u + S + 1)):
            best = 9999
            for jp in jumps:
                if u + jp <= v:
                    c = 1 + dist[u + jp][v]
                    if c < best:
                        best = c
            dist[u][v] = best
    sw2_max: list[int] = []
    for i in range(S):
        if d2[i] >= S:
            sw2_max.append(S)
            continue
        lim = S
        for delta in range(d2[i], S):
            v = i + delta
            c_sw2 = 1 + dist[i + d2[i]][v]
            c_alt = 1 + dist[i + 1][v]
            if d1[i] < S and i + d1[i] <= v:
                c_alt = min(c_alt, 1 + dist[i + d1[i]][v])
            if c_alt < c_sw2:
                lim = delta
                break
        sw2_max.append(lim)

    # 4-bit occupancy-mask lookup tables MT / MT2
    MT, MT2 = [], []
    for m in range(16):
        fr = [k for k in range(4) if ((m >> k) & 1) == 0]
        bl = [k for k in range(4) if ((m >> k) & 1) == 1]
        v, v2 = -1, 0
        if len(fr) == 1:
            v = 4
        elif len(fr) == 2:
            if fr[1] - fr[0] == 1:
                v = fr[0]
            elif fr[0] == 0 and fr[1] == 3:
                v = 3
        elif len(fr) == 3:
            j = bl[0]
            v = 10 + (j + 1) % 4
            v2 = (j + 2) % 4
        MT.append(v)
        MT2.append(v2)

    # Direction priority table ORD[sx * 6 + sy * 2 + (|dx| < |dy|)]
    ORD = []
    for sx in range(3):
        for sy in range(3):
            for mj in range(2):
                hs = (1, 3, -1)[sx]
                vs = (0, 2, -1)[sy]
                o: list[int] = []
                if mj == 0:
                    if hs >= 0:
                        o.append(hs)
                    if vs >= 0:
                        o.append(vs)
                else:
                    if vs >= 0:
                        o.append(vs)
                    if hs >= 0:
                        o.append(hs)
                if not o:
                    o = [0, 1, 2, 3]
                op = (o[0] + 2) % 4
                for e in (0, 1, 2, 3):
                    if e not in o and e != op:
                        o.append(e)
                for e in (0, 1, 2, 3):
                    if e not in o:
                        o.append(e)
                ORD.append(tuple(o))

    # M6 4x8 block-mode tables (1-, 2-, 3-block runs)
    bm_all, dvs_all, tbs_all = [], [], []
    for j, nm in ((0, len(M6_J0S)), (1, 13), (2, 13)):
        paths = [_py_m6_mk_4x8(j, m) for m in range(nm)]
        bm, dv, tb = _build_mode_div_tables(paths, 8, 4 * (j + 1))
        bm_all.append(bm)
        dvs_all.append(dv)
        tbs_all.append(tb)

    # M6 cross-seam block-mode tables (ct=0: 2-blk, ct=1/2: 3-blk)
    dvc_all, tbc_all = [], []
    for ct, nm, H in ((0, 7, 4), (1, 7, 8), (2, 6, 8)):
        paths = [_py_m6_mk_cross(ct, m) for m in range(nm)]
        _, dv, tb = _build_mode_div_tables(paths, 16, H)
        dvc_all.append(dv)
        tbc_all.append(tb)

    cbest_0 = [-1] * 64
    for x in range(8, 15):
        for y in (1, 2):
            cbest_0[x * 4 + y] = x - 8
    cbest_1 = [-1] * 128
    for x in range(8, 15):
        for y in (5, 6):
            cbest_1[x * 8 + y] = x - 8
    cbest_2 = [-1] * 128
    for x in range(8, 15):
        for y in (1, 2, 3):
            cbest_2[x * 8 + y] = max(0, x - 9)

    pair2 = (
        (0, 1, 2, -1, -1, -1, -1, -1),
        (-1, 0, 1, 2, -1, -1, -1, -1),
        (-1, -1, 0, 1, 12, -1, -1, -1),
        (-1, -1, -1, 0, 10, 14, -1, -1),
        (-1, -1, -1, -1, 0, 1, 2, -1),
        (-1, -1, -1, -1, -1, 0, 1, 2),
        (13, -1, -1, -1, -1, -1, 0, 1),
        (11, 15, -1, -1, -1, -1, -1, 0),
    )
    pair_flat = tuple(v for row in pair2 for v in row)
    mod8 = tuple(i % 8 for i in range(16))

    return {
        "IDX": tuple(tuple(r) for r in IDX),
        "PX": tuple(PX),
        "PY": tuple(PY),
        "NB": tuple(NB),
        "NB2": tuple(NB2),
        "COR": tuple(COR),
        "MT": tuple(MT),
        "MT2": tuple(MT2),
        "ORD": tuple(ORD),
        "M6_SW2_MAX": tuple(sw2_max),
        "M6_BEST_M": tuple(bm_all),
        "M6_DVS": tuple(dvs_all),
        "M6_TBS": tuple(tbs_all),
        "M6_DVC": tuple(dvc_all),
        "M6_TBC": tuple(tbc_all),
        "M6_CBEST": (tuple(cbest_0), tuple(cbest_1), tuple(cbest_2)),
        "M6_PAIR": pair_flat,
        "M6_PAIR2": pair2,
        "M6_MOD8": mod8,
        "M6_J0S": M6_J0S,
    }


# ---------------------------------------------------------------------------
# Specialized Dino Primitives (chk family, 3-leg segment planner, fly)
# ---------------------------------------------------------------------------

def _emit_chk_variant(e: Emitter, name: str, corner_ret: str, cap_var: str | None = None) -> None:
    """Primitive `@specialize`: 4-bit occupancy-mask split checker (`chk`, `chk_plan`, `chk_line`)."""
    with e.primitive("vm_lowering", "specialize_chk", name):
        with e.def_(name, "c, low, need"):
            e.line("o = NB2[c]")
            e.line("oc = occ")
            e.line("m = 0")
            with e.if_("oc[o[0]] >= low"):
                e.line("m = 1")
            with e.if_("oc[o[1]] >= low"):
                e.line("m += 2")
            with e.if_("oc[o[2]] >= low"):
                e.line("m += 4")
            with e.if_("oc[o[3]] >= low"):
                e.line("m += 8")
            e.line("v = MT[m]")
            if cap_var is None:
                with e.if_("v == 4"):
                    e.line("return alive(c, low, need)")
                with e.if_("v >= 0"):
                    e.line("q = COR[c]")
                    with e.if_("v < 4"):
                        with e.if_("oc[q[v]] < low"):
                            e.line(f"return {corner_ret}")
                    with e.elif_("oc[q[v - 10]] < low and oc[q[MT2[m]]] < low"):
                        e.line(f"return {corner_ret}")
                e.line("return sides(c, o, low, need)")
            else:
                with e.if_("v >= 0 and v != 4"):
                    e.line("q = COR[c]")
                    with e.if_("v < 4"):
                        with e.if_("oc[q[v]] < low"):
                            e.line(f"return {corner_ret}")
                    with e.elif_("oc[q[v - 10]] < low and oc[q[MT2[m]]] < low"):
                        e.line(f"return {corner_ret}")
                e.line("cap = need")
                with e.if_(f"cap > {cap_var}"):
                    e.line(f"cap = {cap_var}")
                with e.if_("v == 4"):
                    e.line("return alive(c, low, cap)")
                e.line("return sides(c, o, low, cap)")
        e.blank()


def _emit_segment_try(e: Emitter, cap_need: int | None = None, loop_var: str = "j") -> None:
    """Primitive: unrolled 3-leg straight-run segment check + `occ` commit/rollback."""
    with e.primitive("vm_lowering", "segment_try_3leg", f"cap={cap_need}"):
        for i, nm in enumerate(("d0", "n1", "d1", "n2", "d2", "n3")):
            e.line(f"{nm} = sg[{i}]")
        e.line("n = n1 + n2 + n3")
        with e.if_("n == 0"):
            e.line("continue")
        e.line("f = d2")
        with e.if_("n1 > 0"):
            e.line("f = d0")
        with e.elif_("n2 > 0"):
            e.line("f = d1")
        with e.if_("bd[nb2[ch][f]] == t"):
            e.line("continue")
        e.line("c = ch")
        e.line("lim = low - 1")
        e.line("ok = True")
        for d_v, n_v in (("d0", "n1"), ("d1", "n2"), ("d2", "n3")):
            with e.for_(loop_var, f"range({n_v})"):
                e.line(f"c = nb2[c][{d_v}]")
                e.line("lim += 1")
                with e.if_("oc[c] >= lim"):
                    e.line("ok = False")
                    e.line("break")
            with e.if_("not ok"):
                e.line("continue")
        e.line("cells = []")
        e.line("olds = []")
        e.line("ds = []")
        e.line("c = ch")
        e.line("i = t")
        for d_v, n_v in (("d0", "n1"), ("d1", "n2"), ("d2", "n3")):
            e.line(f"w = drs[{d_v}]")
            with e.for_(loop_var, f"range({n_v})"):
                e.line(f"c = nb2[c][{d_v}]")
                e.line("i += 1")
                e.line("cells.append(c)")
                e.line("ds.append(w)")
                e.line("olds.append(oc[c])")
                e.line("oc[c] = i")
        if cap_need is not None:
            e.line("nc = need")
            with e.if_(f"nc > {cap_need}"):
                e.line(f"nc = {cap_need}")
            e.line("nb = chk_plan(c, lim, nc)")
        else:
            e.line("nb = chk_plan(c, lim, need)")
        with e.if_("nb != None"):
            with e.for_("x", "nb"):
                e.line("bd[x] = t + n")
            e.line("return [cells, ds]")
        with e.for_("j", "range(n)"):
            e.line("oc[cells[j]] = olds[j]")


def _emit_fly_axis_steps(e: Emitter, order: tuple[str, str]) -> None:
    """Emit prioritized 4-direction anti-oscillation step attempts for `fly()`."""
    steps = {
        "x": [
            ("dx > 0", "East", "West", "x = (x + 1) % n"),
            ("dx < 0", "West", "East", "x = (x - 1) % n"),
        ],
        "y": [
            ("dy > 0", "North", "South", "y = (y + 1) % n"),
            ("dy < 0", "South", "North", "y = (y - 1) % n"),
        ],
    }
    for axis in order:
        for cmp_e, d_go, d_opp, upd in steps[axis]:
            with e.if_(f"{cmp_e} and (not last_fb or last_opp != {d_go}) and move({d_go})"):
                e.line(upd)
                e.line(f"last_opp = {d_opp}")
                e.line("last_fb = False")
                e.line("continue")


# ---------------------------------------------------------------------------
# Subsystem Emitter Entrypoint
# ---------------------------------------------------------------------------

def emit_dino(e: Emitter) -> None:
    tables = synthesize_dino_tables(16)
    halves = e.config.halves

    with e.subsystem("dino"):
        e.section("dinosaur snake (16x16 multi-phase snake: helper -> free -> line -> cyc -> M6)")
        e.raw(f"""
        FREE_LIMIT = 30
        M6_LIN_CAP = 14
        M6_LIN_STEP = 32
        M6_MAX_FALL = 0
        M6_READY = False

        PLAN = True
        MARGIN = 1
        ROOM = 1
        SN = 0
        SS = 0
        SHORTCUT_LIMIT = 0
        K2 = 86
        HALVES = {halves}
        IDX = []
        PX = []
        PY = []
        AHEAD = []
        WAY = []
        NEXT = []
        NB = []
        WALK = []
        TO = []
        occ = []
        hist = []
        vis = []
        fills = [0]
        fills2 = [0]
        NB2 = []
        COR = []
        MT = []
        MT2 = []
        ORD = []
        vis2 = []
        bad = []
        SPLITS = 0
        FALLS = 0

        BG_BLK = 3
        SD1 = []
        SW1 = []
        ST1 = []
        SD2 = []
        SW2 = []
        ST2 = []
        ST0 = []
        G2 = None
        BGB = []
        BGT = None
        CX = [1, 1, -1, -1]
        CY = [1, -1, -1, 1]
        """)
        e.blank()

        # Cycle & background table builders
        e.raw("""
        def dn_rows(j, d, a, b):
        	S = SS
        	N = SN
        	nb = []
        	nb2 = []
        	cor = []
        	for i in range(j * S // d, (j + 1) * S // d):
        		row = []
        		r2 = []
        		q = []
        		px = PX[i]
        		py = PY[i]
        		for k in range(4):
        			x = px + DX[k]
        			y = py + DY[k]
        			if x >= 0 and x < N and y >= 0 and y < N:
        				c = IDX[x][y]
        				row.append(c)
        				r2.append(c)
        			else:
        				row.append(-1)
        				r2.append(S)
        			x = px + CX[k]
        			y = py + CY[k]
        			if x >= 0 and x < N and y >= 0 and y < N:
        				q.append(IDX[x][y])
        			else:
        				q.append(S)
        		nb.append(row)
        		nb2.append(r2)
        		cor.append(q)
        	return [nb, nb2, cor]


        def cyc_rep(arr):
        	a = arr + arr
        	a = a + a
        	a = a + a
        	a = a + a
        	return a

        def cyc_chunk(lo, hi):
        	S = SS
        	nb = NB
        	drs = DIRS
        	ah = []
        	wy = []
        	to = []
        	nx = []
        	d1 = []
        	w1 = []
        	d2 = []
        	w2 = []
        	for i in range(lo, hi):
        		row = nb[i]
        		ds = []
        		ws = []
        		ts = []
        		for k in range(4):
        			c = row[k]
        			if c >= 0:
        				d = c - i
        				if d < 0:
        					d += S
        				pos = len(ds)
        				ds.append(d)
        				ws.append(drs[k])
        				ts.append(c)
        				while pos > 0 and ds[pos] > ds[pos - 1]:
        					td = ds[pos]
        					ds[pos] = ds[pos - 1]
        					ds[pos - 1] = td
        					tw = ws[pos]
        					ws[pos] = ws[pos - 1]
        					ws[pos - 1] = tw
        					tt = ts[pos]
        					ts[pos] = ts[pos - 1]
        					ts[pos - 1] = tt
        					pos -= 1
        				if d == 1:
        					nx.append(drs[k])
        		ah.append(ds)
        		wy.append(ws)
        		to.append(ts)
        		b1 = 1000000
        		b1w = 0
        		b2 = 1000000
        		b2w = 0
        		for q in range(len(ds)):
        			dv = ds[q]
        			if dv != 1 and dv != S - 1:
        				if b1 == 1000000:
        					b1 = dv
        					b1w = ws[q]
        				b2 = dv
        				b2w = ws[q]
        		if b1 == b2:
        			b1 = 256
        		d1.append(b1)
        		w1.append(b1w)
        		d2.append(b2)
        		w2.append(b2w)
        	return [ah, wy, to, nx, d1, w1, d2, w2]

        def cyc_u1(arr, off, laps):
        	base = []
        	for i in range(256):
        		base.append(i + arr[i] + off)
        	out = []
        	ap = out.append
        	for lp in range(laps):
        		b = lp * 256
        		for v in base:
        			ap(b + v)
        	return out

        def cyc_u_pair(a0, a1, off0, off1, laps):
        	return [cyc_u1(a0, off0, laps), cyc_u1(a1, off1, laps)]

        def cyc_u_tri(a0, a1, a2, off0, off1, off2, laps):
        	return [cyc_u1(a0, off0, laps), cyc_u1(a1, off1, laps), cyc_u1(a2, off2, laps)]

        def cyc_tables(a, b):
        	if a == 1:
        		return list(range(2048))
        	S = SS
        	half = S // 2
        	hc = spawn_drone(cyc_chunk, half, S)
        	c0 = cyc_chunk(0, half)
        	if hc != None:
        		c1 = wait_for(hc)
        	else:
        		c1 = cyc_chunk(half, S)
        	ah = c0[0] + c1[0]
        	wy = c0[1] + c1[1]
        	to = c0[2] + c1[2]
        	nx = c0[3] + c1[3]
        	d1 = c0[4] + c1[4]
        	w1 = c0[5] + c1[5]
        	d2 = c0[6] + c1[6]
        	w2 = c0[7] + c1[7]
        	g = []
        	for i in range(S):
        		g.append(0)
        	m = 1000000
        	for q in range(2 * S - 1, -1, -1):
        		i = q % S
        		m += 1
        		if d2[i] < m:
        			m = d2[i]
        		g[i] = m
        	swm = M6_SW2_MAX
        	laps = 16
        	h1 = spawn_drone(cyc_u_tri, d2, swm, d1, -256, -256, -256, laps)
        	h2 = spawn_drone(cyc_u_pair, d2, d1, 0, 0, laps)
        	h3 = spawn_drone(cyc_u_pair, g, swm, 0, 0, laps)
        	nx_e = cyc_rep(nx)
        	w2_e = cyc_rep(w2)
        	w1_e = cyc_rep(w1)
        	nx_m = [nx[255]] + nx_e
        	if h1 != None:
        		r1 = wait_for(h1)
        	else:
        		r1 = cyc_u_tri(d2, swm, d1, -256, -256, -256, laps)
        	if h2 != None:
        		r2 = wait_for(h2)
        	else:
        		r2 = cyc_u_pair(d2, d1, 0, 0, laps)
        	if h3 != None:
        		r3 = wait_for(h3)
        	else:
        		r3 = cyc_u_pair(g, swm, 0, 0, laps)
        	return [ah, wy, to, nx_e, r1[2], w1_e, r2[1], r1[0], w2_e, r2[0], r1[1], r3[0], r3[1], nx_m, nx]
        """)
        e.blank()

        with e.def_("get_tables"):
            for g in (
                "BGT", "AHEAD", "WAY", "TO", "NEXT", "WALK", "SD1", "SW1", "ST1",
                "SD2", "SW2", "ST2", "ST0", "G2", "SW2U_E", "NXM_E", "NEXT0", "HB",
            ):
                e.line(f"global {g}")
            with e.if_("BGT != None"):
                e.line("r = wait_for(BGT)")
                e.line("BGT = None")
                for idx, g in enumerate((
                    "AHEAD", "WAY", "TO", "NEXT", "SD1", "SW1", "ST1",
                    "SD2", "SW2", "ST2", "ST0", "G2", "SW2U_E", "NXM_E", "NEXT0",
                )):
                    e.line(f"{g} = r[{idx}]")
                e.line("HB = wait_for(BGH)")
                if halves:
                    e.line("WALK = []")
                    with e.for_("i", "range(2 * SS)"):
                        e.line("WALK.append(NEXT[i % SS])")
        e.blank()

        # M6 runtime block builders (run on parallel background drones while first snake starts)
        e.raw("""
        DINO_BG = [False]
        M6_BLK_BG = None
        M6_RDIR_BY = None
        M6_RPOS = None
        M6_CDIR = None
        M6_CPOS = None
        M6_ABT = None
        M6_ACXT = None
        M6_ACYT = None
        M6_LA0T = None
        M6_CLA4T = None
        M6_CLA8T = None
        M6_BM0T = None
        M6_IA0T = None
        M6_LAT1 = None
        M6_LAT2 = None

        def m6_path_to_dirs(p):
        	ds = []
        	for i in range(len(p) - 1):
        		a = p[i]
        		b = p[i + 1]
        		if b[0] > a[0]:
        			ds.append(East)
        		elif b[0] < a[0]:
        			ds.append(West)
        		elif b[1] > a[1]:
        			ds.append(North)
        		else:
        			ds.append(South)
        	return ds

        def m6_mk_4x8(j, m):
        	if j == 0:
        		x = 0
        		y = 0
        		p = [(0, 0)]
        		for ch in M6_J0S[m]:
        			if ch == "E":
        				x += 1
        			elif ch == "W":
        				x -= 1
        			elif ch == "N":
        				y += 1
        			else:
        				y -= 1
        			p.append((x, y))
        		return p
        	r0 = 4 * j
        	H = r0 + 4
        	p = []
        	if m < 6:
        		a = m + 1
        		for y in range(r0 + 1):
        			p.append((0, y))
        		for x in range(1, a + 1):
        			p.append((x, r0))
        		for ri in range(r0):
        			y = r0 - 1 - ri
        			if ri % 2 == 0:
        				for x in range(a, 0, -1):
        					p.append((x, y))
        			else:
        				for x in range(1, a + 1):
        					p.append((x, y))
        		for ri in range(r0):
        			if ri % 2 == 0:
        				for x in range(a + 1, 8):
        					p.append((x, ri))
        			else:
        				for x in range(7, a, -1):
        					p.append((x, ri))
        		for x in range(a + 1, 8):
        			p.append((x, r0))
        		for x in range(7, -1, -1):
        			p.append((x, r0 + 1))
        		for x in range(8):
        			p.append((x, r0 + 2))
        		for x in range(7, -1, -1):
        			p.append((x, r0 + 3))
        		return p
        	if m < 12:
        		a = m - 5
        		for y in range(r0 + 3):
        			p.append((0, y))
        		for x in range(1, a + 1):
        			p.append((x, r0 + 2))
        		for x in range(a, 0, -1):
        			p.append((x, r0 + 1))
        		for x in range(1, a + 1):
        			p.append((x, r0))
        		for ri in range(r0):
        			y = r0 - 1 - ri
        			if ri % 2 == 0:
        				for x in range(a, 0, -1):
        					p.append((x, y))
        			else:
        				for x in range(1, a + 1):
        					p.append((x, y))
        		for ri in range(r0 + 3):
        			if ri % 2 == 0:
        				for x in range(a + 1, 8):
        					p.append((x, ri))
        			else:
        				for x in range(7, a, -1):
        					p.append((x, ri))
        		for x in range(7, -1, -1):
        			p.append((x, r0 + 3))
        		return p
        	for x in range(8):
        		p.append((x, 0))
        	for y in range(1, H):
        		p.append((7, y))
        	for x in range(6, 0, -1):
        		p.append((x, H - 1))
        	for ri in range(H - 2):
        		y = H - 2 - ri
        		if ri % 2 == 0:
        			for x in range(1, 7):
        				p.append((x, y))
        		else:
        			for x in range(6, 0, -1):
        				p.append((x, y))
        	for y in range(1, H):
        		p.append((0, y))
        	return p

        def m6_mk_cross(ctype, m):
        	p = []
        	if ctype == 0:
        		a = 8 + m
        		p.append((7, 0))
        		p.append((7, 1))
        		for x in range(8, a + 1):
        			p.append((x, 1))
        		for x in range(a, 7, -1):
        			p.append((x, 2))
        		p.append((7, 2))
        		for x in range(6, 0, -1):
        			p.append((x, 2))
        		for x in range(1, 7):
        			p.append((x, 1))
        		for x in range(6, -1, -1):
        			p.append((x, 0))
        		p.append((0, 1))
        		p.append((0, 2))
        		p.append((0, 3))
        		for x in range(1, 16):
        			p.append((x, 3))
        		for x in range(15, a, -1):
        			p.append((x, 2))
        		for x in range(a + 1, 16):
        			p.append((x, 1))
        		for x in range(15, 7, -1):
        			p.append((x, 0))
        		return p
        	if ctype == 1:
        		a = 8 + m
        		for y in range(6):
        			p.append((7, y))
        		for x in range(8, a + 1):
        			p.append((x, 5))
        		for x in range(a, 7, -1):
        			p.append((x, 6))
        		p.append((7, 6))
        		ri = 0
        		for y in range(6, 0, -1):
        			if ri % 2 == 0:
        				for x in range(6, 0, -1):
        					p.append((x, y))
        			else:
        				for x in range(1, 7):
        					p.append((x, y))
        			ri += 1
        		for x in range(6, -1, -1):
        			p.append((x, 0))
        		for y in range(1, 8):
        			p.append((0, y))
        		for x in range(1, 16):
        			p.append((x, 7))
        		for x in range(15, a, -1):
        			p.append((x, 6))
        		for x in range(a + 1, 16):
        			p.append((x, 5))
        		for x in range(15, 7, -1):
        			p.append((x, 4))
        		return p
        	a = 9 + m
        	p.append((7, 4))
        	p.append((7, 5))
        	for y in range(5, 0, -1):
        		p.append((8, y))
        	for x in range(9, a + 1):
        		p.append((x, 1))
        	ri = 0
        	for y in range(2, 7):
        		if ri % 2 == 0:
        			for x in range(a, 8, -1):
        				p.append((x, y))
        		else:
        			for x in range(9, a + 1):
        				p.append((x, y))
        		ri += 1
        	p.append((8, 6))
        	p.append((7, 6))
        	for x in range(6, 0, -1):
        		p.append((x, 6))
        	for x in range(1, 7):
        		p.append((x, 5))
        	for x in range(6, -1, -1):
        		p.append((x, 4))
        	p.append((0, 5))
        	p.append((0, 6))
        	p.append((0, 7))
        	for x in range(1, 16):
        		p.append((x, 7))
        	ri = 0
        	for y in range(6, 0, -1):
        		if ri % 2 == 0:
        			for x in range(15, a, -1):
        				p.append((x, y))
        		else:
        			for x in range(a + 1, 16):
        				p.append((x, y))
        		ri += 1
        	for x in range(15, 7, -1):
        		p.append((x, 0))
        	return p

        def m6_blk_worker(tasks):
        	out = []
        	dm_l = {East: West, West: East, North: North, South: South}
        	dm_r = {East: East, West: West, North: South, South: North}
        	dm_rot = {East: West, West: East, North: South, South: North}
        	for tk in tasks:
        		if tk[0] == 0:
        			j = tk[1]
        			m = tk[2]
        			p = m6_mk_4x8(j, m)
        			H = 4 * (j + 1)
        			ds = m6_path_to_dirs(p)
        			dl = []
        			dr = []
        			for d in ds:
        				dl.append(dm_l[d])
        				dr.append(dm_r[d])
        			pos = []
        			for _q in range(8 * H):
        				pos.append(0)
        			for idx in range(len(p)):
        				pos[p[idx][0] * H + p[idx][1]] = idx
        			out.append([0, j, m, dl + [North], dl + [East], dr + [South], dr + [West], pos])
        		else:
        			ct = tk[1]
        			m = tk[2]
        			p = m6_mk_cross(ct, m)
        			ds = m6_path_to_dirs(p)
        			dsr = []
        			for d in ds:
        				dsr.append(dm_rot[d])
        			H = 4
        			if ct > 0:
        				H = 8
        			pos = []
        			for _q in range(16 * H):
        				pos.append(0)
        			for idx in range(len(p)):
        				pos[p[idx][0] * H + p[idx][1]] = idx
        			out.append([1, ct, m, ds + [South], dsr + [North], pos])
        	return out

        def m6_blk_setup():
        	tasks = []
        	nm0 = len(M6_J0S)
        	for m in range(nm0):
        		tasks.append([0, 0, m])
        	for j in range(1, 3):
        		for m in range(13):
        			tasks.append([0, j, m])
        	for m in range(7):
        		tasks.append([1, 0, m])
        	for m in range(7):
        		tasks.append([1, 1, m])
        	for m in range(6):
        		tasks.append([1, 2, m])
        	nw = 7
        	qs = []
        	for _w in range(nw):
        		qs.append([])
        	for i in range(len(tasks)):
        		qs[i % nw].append(tasks[i])
        	hs = []
        	inline_q = []
        	for w in range(1, nw):
        		hw = spawn_drone(m6_blk_worker, qs[w])
        		if hw != None:
        			hs.append(hw)
        		else:
        			inline_q.append(qs[w])
        	rs = [m6_blk_worker(qs[0])]
        	for iq in inline_q:
        		rs.append(m6_blk_worker(iq))
        	for h in hs:
        		rs.append(wait_for(h))
        	rdir_ln = [[], [], []]
        	rdir_le = [[], [], []]
        	rdir_rs = [[], [], []]
        	rdir_rw = [[], [], []]
        	rpos = [[], [], []]
        	for _m in range(nm0):
        		rdir_ln[0].append(0)
        		rdir_le[0].append(0)
        		rdir_rs[0].append(0)
        		rdir_rw[0].append(0)
        		rpos[0].append(0)
        	for j in range(1, 3):
        		for _m in range(13):
        			rdir_ln[j].append(0)
        			rdir_le[j].append(0)
        			rdir_rs[j].append(0)
        			rdir_rw[j].append(0)
        			rpos[j].append(0)
        	cdir = [[], [], [], [], [], []]
        	cpos = [[], [], []]
        	for ct in range(3):
        		nc = 7
        		if ct == 2:
        			nc = 6
        		for _m in range(nc):
        			cdir[2 * ct].append(0)
        			cdir[2 * ct + 1].append(0)
        			cpos[ct].append(0)
        	for r in rs:
        		for e in r:
        			if e[0] == 0:
        				rdir_ln[e[1]][e[2]] = e[3]
        				rdir_le[e[1]][e[2]] = e[4]
        				rdir_rs[e[1]][e[2]] = e[5]
        				rdir_rw[e[1]][e[2]] = e[6]
        				rpos[e[1]][e[2]] = e[7]
        			else:
        				ct = e[1]
        				cdir[2 * ct][e[2]] = e[3]
        				cdir[2 * ct + 1][e[2]] = e[4]
        				cpos[ct][e[2]] = e[5]
        	abt = []
        	acxt = []
        	acyt = []
        	la0t = []
        	for x in range(16):
        		r_ab = []
        		r_cx = []
        		r_cy = []
        		r_la = []
        		for y in range(16):
        			if x < 8:
        				ab = y // 4
        				cx = 7 - x
        				cy = y - 4 * ab
        			else:
        				sb = y // 4
        				ab = 7 - sb
        				cx = x - 8
        				cy = 4 * sb + 3 - y
        			r_ab.append(ab)
        			r_cx.append(cx)
        			r_cy.append(cy)
        			r_la.append(cx * 4 + cy)
        		abt.append(r_ab)
        		acxt.append(r_cx)
        		acyt.append(r_cy)
        		la0t.append(r_la)
        	rdir_by = []
        	for sg in range(8):
        		row = []
        		for p in range(3):
        			if sg < 4:
        				if sg + p == 3:
        					row.append(rdir_le[p])
        				else:
        					row.append(rdir_ln[p])
        			else:
        				if sg + p == 7:
        					row.append(rdir_rw[p])
        				else:
        					row.append(rdir_rs[p])
        		rdir_by.append(row)
        	m6s = []
        	for _i in range(256):
        		if PX[_i] < 8:
        			m6s.append(PY[_i] // 4)
        		else:
        			m6s.append(7 - PY[_i] // 4)
        	rdir0 = (rdir_by[0][0], rdir_by[1][0], rdir_by[2][0], rdir_by[3][0], rdir_by[4][0], rdir_by[5][0], rdir_by[6][0], rdir_by[7][0])
        	base_d = (rdir0[0][0], rdir0[1][0], rdir0[2][0], rdir0[3][0], rdir0[4][0], rdir0[5][0], rdir0[6][0], rdir0[7][0])
        	cla4t = []
        	cla8t = []
        	for x in range(16):
        		r4 = []
        		r8 = []
        		for y in range(16):
        			if y >= 8:
        				r4.append(x * 4 + (y - 12))
        				r8.append(x * 8 + (y - 8))
        			else:
        				r4.append((15 - x) * 4 + (3 - y))
        				r8.append((15 - x) * 8 + (7 - y))
        		cla4t.append(r4)
        		cla8t.append(r8)
        	bm0t = []
        	ia0t = []
        	lat1 = []
        	lat2 = []
        	bm0_l = M6_BEST_M[0]
        	rp0_l = rpos[0]
        	for x in range(16):
        		rb = []
        		ri = []
        		r1 = []
        		r2 = []
        		for y in range(16):
        			l0 = la0t[x][y]
        			bm = bm0_l[l0]
        			rb.append(bm)
        			ri.append(rp0_l[bm][l0])
        			cx = acxt[x][y]
        			cy = acyt[x][y]
        			r1.append(cx * 8 + (4 + cy))
        			r2.append(cx * 12 + (8 + cy))
        		bm0t.append(rb)
        		ia0t.append(ri)
        		lat1.append(r1)
        		lat2.append(r2)
        	return [rdir_by, rpos, cdir, cpos, abt, acxt, acyt, la0t, m6s, rdir0, base_d, cla4t, cla8t, bm0t, ia0t, lat1, lat2]
        """)
        e.blank()

        m6_fields = (
            "M6_RDIR_BY", "M6_RPOS", "M6_CDIR", "M6_CPOS", "M6_ABT", "M6_ACXT", "M6_ACYT",
            "M6_LA0T", "M6_SEG", "M6_RDIR0", "M6_BASE_D", "M6_CLA4T", "M6_CLA8T",
            "M6_BM0T", "M6_IA0T", "M6_LAT1", "M6_LAT2",
        )
        with e.def_("m6_get_4x8"):
            e.line("global M6_BLK_BG")
            for f in m6_fields:
                e.line(f"global {f}")
            with e.if_("M6_BLK_BG != None"):
                e.line("r = wait_for(M6_BLK_BG)")
                e.line("M6_BLK_BG = None")
                for idx, f in enumerate(m6_fields):
                    e.line(f"{f} = r[{idx}]")
        e.blank()

        with e.def_("dino_bg"):
            e.line("global BGT")
            e.line("global BGB")
            e.line("global BGH")
            e.line("DINO_BG[0] = True")
            e.line("BGT = spawn_drone(cyc_tables, 0, 0)")
            e.line("BGH = spawn_drone(cyc_tables, 1, 0)")
            if not halves:
                e.line("global M6_BLK_BG")
                e.line("M6_BLK_BG = spawn_drone(m6_blk_setup)")
        e.blank()

        # dino_setup: bakes all 18 compile-time synthesized tables directly
        with e.def_("dino_setup"):
            m6_baked_names = (
                "M6_SW2_MAX", "M6_BEST_M", "M6_DVS", "M6_TBS", "M6_DVC", "M6_TBC",
                "M6_CBEST", "M6_PAIR", "M6_MOD8", "M6_PAIR2", "M6_J0S",
            )
            geo_baked_names = ("IDX", "PX", "PY", "NB", "NB2", "COR", "MT", "MT2", "ORD")
            e.line("global M6_READY")
            for nm in m6_baked_names:
                e.line(f"global {nm}")
            with e.if_("not M6_READY"):
                e.line("M6_READY = True")
                for nm in m6_baked_names:
                    bake_const(e, nm, tables[nm], f"dino M6 table {nm}")
            for nm in ("SN", "SS", "SHORTCUT_LIMIT", *geo_baked_names, "occ", "hist", "vis", "vis2", "bad", "BGT"):
                e.line(f"global {nm}")
            e.line("N = get_world_size()")
            e.line("S = N * N")
            e.line("SN = N")
            e.line("SS = S")
            e.line("SHORTCUT_LIMIT = S * 30 // 100")
            with e.if_("N == 16 and not HALVES"):
                for nm in geo_baked_names:
                    bake_const(e, nm, tables[nm], f"16x16 dino geometry {nm}")
            with e.else_():
                # Generic fallback for non-16x16 sizes
                e.raw("""
                IDX = []
                for x in range(N):
                	col = []
                	for y in range(N):
                		col.append(0)
                	IDX.append(col)
                PX = []
                PY = []
                PX.append(0)
                PY.append(0)
                for y in range(N):
                	if y % 2 == 0:
                		xs = range(1, N)
                	else:
                		xs = range(N - 1, 0, -1)
                	for x in xs:
                		PX.append(x)
                		PY.append(y)
                for y in range(N - 1, 0, -1):
                	PX.append(0)
                	PY.append(y)
                for i in range(S):
                	IDX[PX[i]][PY[i]] = i
                NB = []
                NB2 = []
                COR = []
                for r in all_drones(dn_rows, 0, 0):
                	for e in r[0]:
                		NB.append(e)
                	for e in r[1]:
                		NB2.append(e)
                	for e in r[2]:
                		COR.append(e)
                """)
                bake_const(e, "MT", tables["MT"], "4-bit mask lookup MT")
                bake_const(e, "MT2", tables["MT2"], "4-bit mask lookup MT2")
                bake_const(e, "ORD", tables["ORD"], "direction priority table ORD")
            e.raw("""
            DINO_BG[0] = False
            z = [0]
            while len(z) * 2 <= S:
            	z = z + z
            while len(z) < S:
            	z.append(0)
            occ = z + [1000000000]
            hist = z + []
            vis2 = z + [0]
            bad = z + [-5]
            """)
        e.blank()

        e.line("NOM = []")
        e.blank()

        # Three specialized 4-bit mask split checkers from one spec
        _emit_chk_variant(e, "chk", corner_ret="NOM")
        _emit_chk_variant(e, "chk_plan", corner_ret="alive(c, low, need)")
        _emit_chk_variant(e, "chk_line", corner_ret="NOM", cap_var="M6_LIN_CAP")

        # Flood-fill reachability & dual-frontier split detection (ns == 2 unrolled + generic)
        e.raw("""
        def alive(c, low, need):
        	fills2[0] += 4
        	f = fills2[0]
        	v2 = vis2
        	nb2 = NB2
        	oc = occ
        	v2[c] = f
        	front = [c]
        	cnt = 0
        	lim = low - 1
        	while front:
        		lim += 1
        		ahead = []
        		for x in front:
        			for e in nb2[x]:
        				o = oc[e]
        				if o < lim and v2[e] != f:
        					if o >= low:
        						return NOM
        					v2[e] = f
        					ahead.append(e)
        					cnt += 1
        					if cnt >= need:
        						return NOM
        		front = ahead
        	return None
        """)
        e.blank()

        # sides(): specialized ns == 2 fast path + generic ns flood-fill
        with e.def_("sides", "c, o, low, need"):
            with e.primitive("vm_lowering", "specialize_sides_ns2", "dual-frontier flood-fill"):
                e.raw("""
                fills2[0] += 4
                f = fills2[0]
                nb2_l = NB2
                occ_l = occ
                v2_l = vis2
                v2_l[c] = f
                sc = []
                for e in o:
                	if occ_l[e] < low:
                		sc.append(e)
                ns = len(sc)
                if ns == 0:
                	for e in o:
                		if occ_l[e] < low + 1:
                			return NOM
                	return None
                if ns == 2:
                	s0 = sc[0]
                	s1 = sc[1]
                	l0 = f + 1
                	l1 = f + 2
                	v2_l[s0] = l0
                	v2_l[s1] = l1
                	f0 = [s0]
                	f1 = [s1]
                	c0 = 1
                	c1 = 1
                	st0 = 0
                	st1 = 0
                	merged = False
                	dd = 0
                	while True:
                		dd += 1
                		gone = low + dd - 1
                		if st0 == 0 and f0:
                			ahead = []
                			for x in f0:
                				for e in nb2_l[x]:
                					oc = occ_l[e]
                					if oc < low:
                						w = v2_l[e]
                						if w < f:
                							v2_l[e] = l0
                							ahead.append(e)
                							c0 += 1
                							if c0 >= need:
                								st0 = 1
                								if st1 == 1 or merged:
                									return NOM
                							elif merged and c0 + c1 >= need:
                								return NOM
                						elif w == l1:
                							merged = True
                							if st0 == 1 or st1 == 1 or c0 + c1 >= need:
                								return NOM
                					elif oc < gone and e != c:
                						st0 = 1
                						if st1 == 1 or merged:
                							return NOM
                			f0 = ahead
                		if merged:
                			if st0 == 1 or st1 == 1:
                				return NOM
                			cnt_m = c0 + c1
                			front = f0 + f1
                			if f1:
                				ahead1 = []
                				for x in f1:
                					for e in nb2_l[x]:
                						oc = occ_l[e]
                						if oc < low:
                							if v2_l[e] < f:
                								v2_l[e] = l0
                								ahead1.append(e)
                								cnt_m += 1
                								if cnt_m >= need:
                									return NOM
                						elif oc < gone and e != c:
                							return NOM
                				front = f0 + ahead1
                			lim = gone
                			while front:
                				lim += 1
                				ahead = []
                				for x in front:
                					for e in nb2_l[x]:
                						oc = occ_l[e]
                						if oc < low:
                							if v2_l[e] < f:
                								v2_l[e] = l0
                								ahead.append(e)
                								cnt_m += 1
                								if cnt_m >= need:
                									return NOM
                						elif oc < lim and e != c:
                							return NOM
                				front = ahead
                			return None
                		if st1 == 0 and f1:
                			ahead = []
                			for x in f1:
                				for e in nb2_l[x]:
                					oc = occ_l[e]
                					if oc < low:
                						w = v2_l[e]
                						if w < f:
                							v2_l[e] = l1
                							ahead.append(e)
                							c1 += 1
                							if c1 >= need:
                								st1 = 1
                								if st0 == 1 or merged:
                									return NOM
                							elif merged and c0 + c1 >= need:
                								return NOM
                						elif w == l0:
                							merged = True
                							if st0 == 1 or st1 == 1 or c0 + c1 >= need:
                								return NOM
                					elif oc < gone and e != c:
                						st1 = 1
                						if st0 == 1 or merged:
                							return NOM
                			f1 = ahead
                			if merged:
                				if st0 == 1 or st1 == 1 or c0 + c1 >= need:
                					return NOM
                				cnt_m = c0 + c1
                				front = f0 + f1
                				lim = gone
                				while front:
                					lim += 1
                					ahead = []
                					for x in front:
                						for e in nb2_l[x]:
                							oc = occ_l[e]
                							if oc < low:
                								if v2_l[e] < f:
                									v2_l[e] = l0
                									ahead.append(e)
                									cnt_m += 1
                									if cnt_m >= need:
                										return NOM
                							elif oc < lim and e != c:
                								return NOM
                					front = ahead
                				return None
                		if st0 == 0:
                			if c0 >= need:
                				st0 = 1
                			elif not f0:
                				st0 = 2
                		if st1 == 0:
                			if c1 >= need:
                				st1 = 1
                			elif not f1:
                				st1 = 2
                		if st0 != 0 and st1 != 0:
                			break
                	if st0 == 1 and st1 == 1:
                		return NOM
                	if st0 == 1:
                		return [s1]
                	if st1 == 1:
                		return [s0]
                	return None
                fr = []
                lb = []
                for i in range(ns):
                	e = sc[i]
                	v2_l[e] = f + i + 1
                	fr.append([e])
                	lb.append(f + i + 1)
                grp = []
                cnt = []
                st = []
                for i in range(ns):
                	grp.append(i)
                	cnt.append(1)
                	st.append(0)
                dd = 0
                opn = True
                while opn:
                	dd += 1
                	gone = low + dd - 1
                	for i in range(ns):
                		g = grp[i]
                		if st[g] == 0 and len(fr[i]) > 0:
                			me = lb[i]
                			ahead = []
                			for x in fr[i]:
                				for e in nb2_l[x]:
                					oc = occ_l[e]
                					if oc < low:
                						w = v2_l[e]
                						if w < f:
                							v2_l[e] = me
                							ahead.append(e)
                						elif w != me and w != f:
                							h = grp[w - f - 1]
                							if h != g:
                								for j in range(ns):
                									if grp[j] == h:
                										grp[j] = g
                								cnt[g] += cnt[h]
                								if st[h] == 1:
                									st[g] = 1
                					elif oc < gone and e != c:
                						st[g] = 1
                			cnt[g] += len(ahead)
                			fr[i] = ahead
                	opn = False
                	for g in range(ns):
                		if st[g] == 0 and grp[g] == g:
                			if cnt[g] >= need:
                				st[g] = 1
                			else:
                				live = False
                				for j in range(ns):
                					if grp[j] == g and len(fr[j]) > 0:
                						live = True
                				if live:
                					opn = True
                				else:
                					st[g] = 2
                good = False
                bl = []
                for i in range(ns):
                	if st[grp[i]] == 2:
                		bl.append(sc[i])
                	else:
                		good = True
                if good:
                	return bl
                return None
                """)
        e.blank()

        # plan_fast & plan: both share _emit_segment_try
        with e.def_("plan_fast", "ch, ax, ay, t, low, need"):
            e.raw("""
            dx = ax - PX[ch]
            dy = ay - PY[ch]
            hd = 1
            if dx < 0:
            	hd = 3
            	dx = -dx
            vd = 0
            if dy < 0:
            	vd = 2
            	dy = -dy
            cs = [[hd, dx, vd, dy, 0, 0]]
            if dx > 0 and dy > 0:
            	cs.append([vd, dy, hd, dx, 0, 0])
            	if dy > 1:
            		m1 = dy // 2
            		cs.append([vd, m1, hd, dx, vd, dy - m1])
            	if dx > 1:
            		m1 = dx // 2
            		cs.append([hd, m1, vd, dy, hd, dx - m1])
            	if dy > 2:
            		cs.append([vd, 1, hd, dx, vd, dy - 1])
            	if dx > 2:
            		cs.append([hd, 1, vd, dy, hd, dx - 1])
            nb2 = NB2
            oc = occ
            bd = bad
            drs = DIRS
            """)
            with e.for_("sg", "cs"):
                _emit_segment_try(e, cap_need=14, loop_var="_j")
            e.line("return None")
        e.blank()

        with e.def_("plan", "ch, ax, ay, t, low, need"):
            e.raw("""
            dx = ax - PX[ch]
            dy = ay - PY[ch]
            hd = 1
            if dx < 0:
            	hd = 3
            	dx = -dx
            vd = 0
            if dy < 0:
            	vd = 2
            	dy = -dy
            cs = [[hd, dx, vd, dy, 0, 0]]
            if dx > 0 and dy > 0:
            	cs.append([vd, dy, hd, dx, 0, 0])
            nb2 = NB2
            oc = occ
            bd = bad
            drs = DIRS
            built = False
            q = 0
            """)
            with e.while_("True"):
                e.raw("""
                if q >= len(cs):
                	if built:
                		return None
                	built = True
                	if dx > 0 and dy > 0:
                		for a in range(1, min(dy, 5)):
                			cs.append([vd, a, hd, dx, vd, dy - a])
                		for a in range(1, min(dx, 5)):
                			cs.append([hd, a, vd, dy, hd, dx - a])
                	for e in range(1, 3):
                		if dx > 0:
                			if dy > 0:
                				cs.append([(vd + 2) % 4, e, hd, dx, vd, dy + e])
                				cs.append([vd, dy + e, hd, dx, (vd + 2) % 4, e])
                			else:
                				cs.append([0, e, hd, dx, 2, e])
                				cs.append([2, e, hd, dx, 0, e])
                		if dy > 0:
                			if dx > 0:
                				cs.append([(hd + 2) % 4, e, vd, dy, hd, dx + e])
                				cs.append([hd, dx + e, vd, dy, (hd + 2) % 4, e])
                			else:
                				cs.append([1, e, vd, dy, 3, e])
                				cs.append([3, e, vd, dy, 1, e])
                	if q >= len(cs):
                		return None
                sg = cs[q]
                q += 1
                """)
                _emit_segment_try(e, cap_need=None, loop_var="j")
        e.blank()

        # free_step, leg, fly, helper
        e.raw("""
        def free_step(ch, ax, ay, low, need, t):
        	dx = ax - PX[ch]
        	dy = ay - PY[ch]
        	h = -1
        	if dx > 0:
        		h = 1
        	elif dx < 0:
        		h = 3
        	v = -1
        	if dy > 0:
        		v = 0
        	elif dy < 0:
        		v = 2
        	nbs = NB[ch]
        	if abs(dx) >= abs(dy):
        		order = [h, v, 0, 1, 2, 3]
        	else:
        		order = [v, h, 0, 1, 2, 3]
        	oc = occ
        	bd = bad
        	fallback = -1
        	for e in order:
        		if e >= 0:
        			c = nbs[e]
        			if c >= 0 and oc[c] < low and bd[c] != t:
        				if fallback < 0:
        					fallback = e
        				r = chk(c, low, need)
        				if r != None:
        					return [e, r]
        	return [fallback, NOM]


        HL = 25


        def leg(ch, ca, t, k):
        	ax = PX[ca]
        	ay = PY[ca]
        	low = t + 1 - k
        	need = k + ROOM
        	pl = plan(ch, ax, ay, t, low, need)
        	if pl != None:
        		pl.append(True)
        		return pl
        	cells = []
        	ds = []
        	while ch != ca:
        		low = t + 1 - k
        		dx = ax - PX[ch]
        		dy = ay - PY[ch]
        		if dx > 0:
        			s = 0
        		elif dx < 0:
        			s = 6
        		else:
        			s = 12
        		if dy < 0:
        			s += 2
        		elif dy == 0:
        			s += 4
        		if abs(dx) < abs(dy):
        			s += 1
        		nbs = NB2[ch]
        		e = -1
        		fb = -1
        		mk = NOM
        		o = ORD[s]
        		lp = len(cells) > 2 * k + 40
        		for d in o:
        			c = nbs[d]
        			if occ[c] < low and bad[c] != t:
        				if fb < 0:
        					fb = d
        					if lp:
        						break
        				r = chk(c, low, need)
        				if r != None:
        					e = d
        					mk = r
        					break
        		if e < 0:
        			e = fb
        			if e < 0:
        				return [cells, ds, False]
        		ch = nbs[e]
        		t += 1
        		occ[ch] = t
        		for x in mk:
        			bad[x] = t
        		cells.append(ch)
        		ds.append(DIRS[e])
        	return [cells, ds, True]
        """)
        e.blank()

        with e.def_("fly", "tx, ty"):
            with e.primitive("domain_policy", "fly_anti_oscillation", "torus body-avoidance"):
                e.line("n = SN")
                e.line("h = n // 2")
                e.line("x = get_pos_x()")
                e.line("y = get_pos_y()")
                e.line("last_opp = None")
                e.line("last_fb = False")
                with e.for_("_i", "range(3 * n)"):
                    with e.if_("x == tx and y == ty"):
                        e.line("return True")
                    e.line("dx = (tx - x) % n")
                    e.line("dy = (ty - y) % n")
                    with e.if_("dx > h"):
                        e.line("dx -= n")
                    with e.if_("dy > h"):
                        e.line("dy -= n")
                    with e.if_("abs(dx) >= abs(dy)"):
                        _emit_fly_axis_steps(e, ("x", "y"))
                    with e.else_():
                        _emit_fly_axis_steps(e, ("y", "x"))
                    e.raw("""
                    moved = False
                    for d in DIRS:
                    	if d != last_opp and move(d):
                    		if d == North:
                    			y = (y + 1) % n
                    			last_opp = South
                    		elif d == South:
                    			y = (y - 1) % n
                    			last_opp = North
                    		elif d == East:
                    			x = (x + 1) % n
                    			last_opp = West
                    		else:
                    			x = (x - 1) % n
                    			last_opp = East
                    		moved = True
                    		last_fb = True
                    		break
                    if not moved:
                    	if last_opp != None and move(last_opp):
                    		x = get_pos_x()
                    		y = get_pos_y()
                    		last_opp = None
                    		last_fb = False
                    	else:
                    		return False
                    """)
                e.line("return x == tx and y == ty")
        e.blank()

        e.raw("""
        def helper(w, x, t, k, p):
        	global bad
        	if p == 0:
        		r = leg(w, x, t, k)
        		return [r[0], r[1], r[2], None, None, bad]
        	b = None
        	if p != None:
        		b0 = num_items(Items.Bone)
        		while get_entity_type() != Entities.Apple:
        			if num_items(Items.Bone) != b0:
        				return [None, None, None, None, None, None]
        		nxt = measure()
        		x = IDX[nxt[0]][nxt[1]]
        		if x in p:
        			x0 = x
        			until = get_time() + len(p) * 0.052
        			while x == x0 and get_time() < until:
        				if num_items(Items.Bone) != b0 or get_entity_type() != Entities.Apple:
        					return [None, None, None, None, None, None]
        				nxt = measure()
        				x = IDX[nxt[0]][nxt[1]]
        			if x in p:
        				return [None, None, None, None, None, None]
        		if abs(PX[x] - PX[w]) + abs(PY[x] - PY[w]) >= 5:
        			b = spawn_drone(helper, w, x, t, k, 0)
        	elif abs(PX[x] - PX[w]) + abs(PY[x] - PY[w]) >= 5:
        		b = spawn_drone(helper, w, x, t, k, 0)
        	if not fly(PX[x], PY[x]):
        		return [None, None, None, None, None, None]
        	if b != None:
        		r = wait_for(b)
        		c = r[0]
        		for i in range(len(c)):
        			occ[c[i]] = t + i + 1
        		bad = r[5]
        	else:
        		r = leg(w, x, t, k)
        	t += len(r[0])
        	h = None
        	if k + 2 <= HL:
        		h = spawn_drone(helper, x, -1, t, k + 1, r[0])
        	b0 = num_items(Items.Bone)
        	while get_entity_type() != Entities.Apple:
        		if num_items(Items.Bone) != b0 or get_entity_type() == Entities.Dinosaur:
        			return [None, None, None, None, None, None]
        	nxt = measure()
        	y = IDX[nxt[0]][nxt[1]]
        	if y in r[0]:
        		y0 = y
        		until = get_time() + len(r[0]) * 0.052
        		while y == y0 and get_time() < until:
        			if num_items(Items.Bone) != b0 or get_entity_type() != Entities.Apple:
        				return [None, None, None, None, None, bad]
        			nxt = measure()
        			y = IDX[nxt[0]][nxt[1]]
        		if y in r[0]:
        			return [None, None, None, None, None, bad]
        	r2 = leg(x, y, t, k + 1)
        	return [r2[0], r2[1], r2[2], h, nxt, bad]
        """)
        e.blank()

        # play(): 5-stage snake driver (helper -> free -> lining -> unwrapped cyc -> M6 4x8/cross)
        with e.def_("play"):
            e.raw("""
            S = SS
            change_hat(Hats.Dinosaur_Hat)
            x0 = get_pos_x()
            y0 = get_pos_y()
            ch = IDX[x0][y0]
            if get_entity_type() != Entities.Apple:
            	change_hat(Hats.Straw_Hat)
            	return 0
            nxt = measure()
            lim = 6 + (abs(2 * x0 + 1 - SN) // 2 + abs(2 * y0 + 1 - SN) // 2) // 3
            q = 0
            while nxt != None and abs(nxt[0] - x0) + abs(nxt[1] - y0) > lim and q < 40:
            	change_hat(Hats.Straw_Hat)
            	change_hat(Hats.Dinosaur_Hat)
            	nxt = measure()
            	q += 1
            v = -S - 2
            for i in range(S):
            	occ[i] = v
            	bad[i] = -5
            t = 0
            occ[ch] = 0
            hist[0] = ch
            ca = ch
            ax = 0
            ay = 0
            k = 0
            lining = True
            m = 0
            cum = 0
            last = False
            done = False
            global SPLITS
            global FALLS
            SPLITS = 0
            FALLS = 0
            tried = -1
            global bad
            if HL >= 2:
            	k = 1
            	ca = IDX[nxt[0]][nxt[1]]
            	h = spawn_drone(helper, ch, ca, t, k, None)
            	r = leg(ch, ca, t, k)
            	while True:
            		cells = r[0]
            		ds = r[1]
            		p_hs = hist
            		p_oc = occ
            		for j in range(len(ds)):
            			if not move(ds[j]):
            				done = True
            				break
            			t += 1
            			c_j = cells[j]
            			p_hs[t % S] = c_j
            			p_oc[c_j] = t
            		if done or not r[2]:
            			done = True
            			break
            		ch = ca
            		if get_entity_type() != Entities.Apple:
            			done = True
            			break
            		if h != None:
            			r = wait_for(h)
            			if r[5] != None:
            				bad = r[5]
            		if h == None or r[0] == None:
            			nxt = measure()
            			if k >= HL:
            				break
            			k += 1
            			ca = IDX[nxt[0]][nxt[1]]
            			h = spawn_drone(helper, ch, ca, t, k, None)
            			r = leg(ch, ca, t, k)
            		else:
            			h = r[3]
            			nxt = r[4]
            			k += 1
            			ca = IDX[nxt[0]][nxt[1]]
            fsteps = 0
            f_idx = IDX
            f_px = PX
            f_py = PY
            f_nb2 = NB2
            f_ord = ORD
            f_oc = occ
            f_bd = bad
            f_dr = DIRS
            f_hs = hist
            while k < FREE_LIMIT and not done:
            	if ch == ca:
            		if last:
            			done = True
            			break
            		k += 1
            		ax = nxt[0]
            		ay = nxt[1]
            		ca = f_idx[ax][ay]
            		fsteps = 0
            	low = t + 1 - k
            	need = k + ROOM
            	if PLAN and tried != k:
            		tried = k
            		if k >= 26:
            			pl = plan_fast(ch, ax, ay, t, low, need)
            			if pl == None and M6_MAX_FALL == 0:
            				break
            		else:
            			pl = plan(ch, ax, ay, t, low, need)
            		if pl != None:
            			cells = pl[0]
            			ds = pl[1]
            			for j in range(len(cells)):
            				if not move(ds[j]):
            					done = True
            					break
            				t += 1
            				f_hs[t % S] = cells[j]
            			if done:
            				break
            			ch = ca
            			if get_entity_type() != Entities.Apple:
            				done = True
            				break
            			nxt = measure()
            			if nxt == None:
            				last = True
            			continue
            	dx = ax - f_px[ch]
            	dy = ay - f_py[ch]
            	if dx > 0:
            		s = 0
            	elif dx < 0:
            		s = 6
            	else:
            		s = 12
            	if dy < 0:
            		s += 2
            	elif dy == 0:
            		s += 4
            	if abs(dx) < abs(dy):
            		s += 1
            	nbs = f_nb2[ch]
            	e = -1
            	fb = -1
            	mk = NOM
            	for d in f_ord[s]:
            		c = nbs[d]
            		if f_oc[c] < low and f_bd[c] != t:
            			if fb < 0:
            				fb = d
            			if k >= 26:
            				r = chk_line(c, low, need)
            			else:
            				r = chk(c, low, need)
            			if r != None:
            				e = d
            				mk = r
            				break
            	if e < 0:
            		FALLS += 1
            		e = fb
            		if e < 0:
            			done = True
            			break
            	ch = nbs[e]
            	if not move(f_dr[e]):
            		done = True
            		break
            	t += 1
            	f_hs[t % S] = ch
            	f_oc[ch] = t
            	fsteps += 1
            	if k >= 26 and fsteps >= M6_MAX_FALL:
            		break
            	for x in mk:
            		f_bd[x] = t
            	if ch == ca:
            		if get_entity_type() != Entities.Apple:
            			done = True
            			break
            		nxt = measure()
            		if nxt == None:
            			last = True
            get_tables()
            global hist
            for q in range(t - k, t + 1):
            	HB[q] = hist[q % S]
            hist = HB
            m = 0
            cum = 0
            cur_c = ch
            qq = t - 1
            qmin = t - k
            while qq >= qmin:
            	cc = hist[qq]
            	dd = cur_c - cc
            	if dd < 0:
            		dd += S
            	if dd >= 1 and cum + dd + (k - m - 1) <= S - 2:
            		m += 1
            		cum += dd
            		cur_c = cc
            		qq -= 1
            	else:
            		break
            l_idx = IDX
            l_ah = AHEAD
            l_to = TO
            l_wy = WAY
            l_oc = occ
            l_bd = bad
            l_nb = NB
            l_dr = DIRS
            l_hs = hist
            l_st = M6_LIN_STEP
            while not done:
            	if ch == ca:
            		if last:
            			done = True
            			break
            		k += 1
            		ax = nxt[0]
            		ay = nxt[1]
            		ca = l_idx[ax][ay]
            	low = t + 1 - k
            	d = 0
            	mk = NOM
            	if lining:
            		lim = ca - ch
            		if lim < 0:
            			lim += S
            		room = S - 2 - cum - (k - m)
            		if room < lim:
            			lim = room
            		if lim > l_st:
            			lim = l_st
            		ds = l_ah[ch]
            		tq = l_to[ch]
            		for j in range(len(ds)):
            			if ds[j] <= lim:
            				c = tq[j]
            				if l_oc[c] < low and l_bd[c] != t:
            					r = chk_line(c, low, k + ROOM)
            					if r != None:
            						d = ds[j]
            						way = l_wy[ch][j]
            						mk = r
            						break
            	if d > 0:
            		m += 1
            		cum += d
            		ch += d
            		if ch >= S:
            			ch -= S
            	else:
            		m = 0
            		cum = 0
            		r = free_step(ch, ax, ay, low, k + ROOM, t)
            		e = r[0]
            		mk = r[1]
            		if e < 0:
            			done = True
            			break
            		way = l_dr[e]
            		ch = l_nb[ch][e]
            	if not move(way):
            		done = True
            		break
            	t += 1
            	l_hs[t] = ch
            	l_oc[ch] = t
            	for x in mk:
            		l_bd[x] = t
            	if ch == ca:
            		if get_entity_type() != Entities.Apple:
            			done = True
            			break
            		nxt = measure()
            		if nxt == None:
            			last = True
            	if lining:
            		if m >= k:
            			break
            	elif k >= FREE_LIMIT:
            		lining = True
            sd2u = SD2
            sw2mu = ST0
            sd1u = SD1
            st2 = ST2
            st1 = ST1
            sw2 = SW2
            sw1 = SW1
            nx = NEXT
            nxm = NXM_E
            g2u = G2
            sw2u = SW2U_E
            c_idx = IDX
            u = ch + 256
            cur_u = u
            ch_h = []
            for _q in range(k + 1):
            	ch_h.append(0)
            ch_h[k] = cur_u
            for _q in range(k - 1, -1, -1):
            	_c = hist[t - k + _q]
            	_d = (cur_u - _c) % 256
            	if _d == 0:
            		_d = 256
            	cur_u -= _d
            	ch_h[_q] = cur_u
            ht_off = t - k
            ap = ch_h.append
            while not done and k < K2:
            	if ch == ca:
            		if last:
            			done = True
            			break
            		k += 1
            		ca = c_idx[nxt[0]][nxt[1]]
            	if u >= 3584:
            		sh = u - (u % 256) - 256
            		u -= sh
            		n_h = len(ch_h)
            		for _q in range(n_h - k - 1, n_h):
            			ch_h[_q] -= sh
            	dc = ca - ch
            	if dc < 0:
            		dc += 256
            	ca_u = u + dc
            	ca_m = ca_u - 256
            	tt = len(ch_h) - k
            	tail = ch_h[tt]
            	if ca_m >= tail:
            		if tail + 256 - u <= 1:
            			done = True
            			break
            		while ca_m >= tail:
            			if sd2u[u] >= tail:
            				move(nx[u])
            				u += 1
            			elif tail <= sw2mu[u]:
            				move(sw2[u])
            				u = st2[u]
            			elif sd1u[u] < tail:
            				move(sw1[u])
            				u = st1[u]
            			else:
            				move(nx[u])
            				u += 1
            			ap(u)
            			tt += 1
            			tail = ch_h[tt]
            	while u < ca_u:
            		if ca_u < g2u[u]:
            			for q in range(u + 1, ca_u + 1):
            				move(nxm[q])
            				ap(q)
            			u = ca_u
            			break
            		n2 = st2[u]
            		if n2 > ca_u:
            			move(nx[u])
            			u += 1
            		elif ca_u < sw2u[u]:
            			move(sw2[u])
            			u = n2
            		else:
            			n1 = st1[u]
            			if n1 <= ca_u:
            				move(sw1[u])
            				u = n1
            			else:
            				move(nx[u])
            				u += 1
            		ap(u)
            	ch = ca
            	if get_entity_type() != Entities.Apple:
            		done = True
            		break
            	nxt = measure()
            	if nxt == None:
            		last = True
            t = ht_off + len(ch_h) - 1
            """)
            with e.primitive("vm_lowering", "dead_flag_fold", f"HALVES={halves}"):
                if halves:
                    e.raw("""
                    while not done:
                    	if ch == ca:
                    		if last:
                    			move(NEXT0[ch])
                    			break
                    		k += 1
                    		ca = IDX[nxt[0]][nxt[1]]
                    	far = ca
                    	if far < ch:
                    		far += S
                    	for p in range(ch, far):
                    		move(WALK[p])
                    	ch = ca
                    	if get_entity_type() != Entities.Apple:
                    		break
                    	nxt = measure()
                    	if nxt == None:
                    		last = True
                    """)
                else:
                    with e.if_("not done"):
                        e.raw("""
                        m6_get_4x8()
                        rdir_by = M6_RDIR_BY
                        rdir0 = M6_RDIR0
                        base_d = M6_BASE_D
                        rpos = M6_RPOS
                        rpos0 = rpos[0]
                        best_mt = M6_BEST_M
                        bm0 = best_mt[0]
                        dvs = M6_DVS
                        tbs = M6_TBS
                        dv0 = dvs[0]
                        tb0 = tbs[0]
                        dvc = M6_DVC
                        tbc = M6_TBC
                        cdir = M6_CDIR
                        cpos = M6_CPOS
                        cbest = M6_CBEST
                        pair2 = M6_PAIR2
                        mod8 = M6_MOD8
                        abt = M6_ABT
                        acxt = M6_ACXT
                        acyt = M6_ACYT
                        la0t = M6_LA0T
                        cla4t = M6_CLA4T
                        cla8t = M6_CLA8T
                        bm0t = M6_BM0T
                        ia0t = M6_IA0T
                        lat1 = M6_LAT1
                        lat2 = M6_LAT2
                        m6_seg = M6_SEG
                        base_p0 = rpos0[0]
                        blast = [-258, -258, -258, -258, -258, -258, -258, -258]
                        sst = [0, 1, 2, 3, 4, 5, 6, 7]
                        slen = [1, 1, 1, 1, 1, 1, 1, 1]
                        smode = [0, 0, 0, 0, 0, 0, 0, 0]
                        skind = [0, 0, 0, 0, 0, 0, 0, 0]
                        sdir = [base_d[0], base_d[1], base_d[2], base_d[3], base_d[4], base_d[5], base_d[6], base_d[7]]
                        spos = [base_p0, base_p0, base_p0, base_p0, base_p0, base_p0, base_p0, base_p0]
                        n_ch = len(ch_h)
                        for q_i in range(n_ch - 1 - k, n_ch - 1):
                        	blast[m6_seg[ch_h[q_i] % 256]] = ht_off + q_i
                        hx = PX[ch]
                        hy = PY[ch]
                        if hx < 8:
                        	seg = hy // 4
                        	i = base_p0[(7 - hx) * 4 + (hy - 4 * seg)]
                        else:
                        	sb = hy // 4
                        	seg = 7 - sb
                        	i = base_p0[(hx - 8) * 4 + (4 * sb + 3 - hy)]
                        fr = False
                        ktm1 = DINO_KT - 1
                        if ch != ca:
                        	nxt = (PX[ca], PY[ca])
                        	k -= 1
                        while True:
                        	if last or k >= ktm1:
                        		move(sdir[seg][i])
                        		break
                        	k += 1
                        	ax = nxt[0]
                        	ay = nxt[1]
                        	ab = abt[ax][ay]
                        	la0 = la0t[ax][ay]
                        	sa = sst[ab]
                        	ia = -1
                        	if sa == seg:
                        		sk = skind[sa]
                        		if sk == 0:
                        			ia = spos[sa][la0]
                        			if fr and ia > i:
                        				bid = dv0[smode[seg]][i]
                        				if bid >= 0:
                        					m2 = tb0[bid][la0]
                        					rp = rpos0[m2]
                        					ia2 = rp[la0]
                        					if ia2 < ia:
                        						smode[seg] = m2
                        						sdir[seg] = rdir0[seg][m2]
                        						spos[seg] = rp
                        						ia = ia2
                        		elif sk < 0:
                        			sl_sa = slen[sa]
                        			if sa < 4:
                        				la = acxt[ax][ay] * (4 * sl_sa) + (ay - 4 * sa)
                        			else:
                        				la = acxt[ax][ay] * (4 * sl_sa) + (4 * (7 - sa) + 3 - ay)
                        			ia = spos[sa][la]
                        			if fr and ia > i:
                        				jn_s = sl_sa - 1
                        				bid = dvs[jn_s][smode[seg]][i]
                        				if bid >= 0:
                        					m2 = tbs[jn_s][bid][la]
                        					rp = rpos[jn_s][m2]
                        					ia2 = rp[la]
                        					if ia2 < ia:
                        						smode[seg] = m2
                        						sdir[seg] = rdir_by[seg][jn_s][m2]
                        						spos[seg] = rp
                        						ia = ia2
                        		else:
                        			if sk <= 2:
                        				cla = cla4t[ax][ay]
                        			else:
                        				cla = cla8t[ax][ay]
                        			ia = spos[sa][cla]
                        			if fr and ia > i:
                        				ct = (sk - 1) // 2
                        				bid = dvc[ct][smode[seg]][i]
                        				if bid >= 0:
                        					m2 = tbc[ct][bid][cla]
                        					rp = cpos[ct][m2]
                        					ia2 = rp[cla]
                        					if ia2 < ia:
                        						smode[seg] = m2
                        						sdir[seg] = cdir[sk - 1][m2]
                        						spos[seg] = rp
                        						ia = ia2
                        	while seg != sa or (ia >= 0 and i > ia):
                        		D = sdir[seg]
                        		sl = slen[seg]
                        		if i == 0:
                        			for q in D:
                        				move(q)
                        			t += 32 * sl
                        		else:
                        			for q in D[i:]:
                        				move(q)
                        			t += len(D) - i
                        		tm1 = t - 1
                        		blast[seg] = tm1
                        		if sl > 1:
                        			blast[mod8[seg + 1]] = tm1
                        			if sl == 3:
                        				blast[mod8[seg + 2]] = tm1
                        		seg = mod8[seg + sl]
                        		i = 0
                        		fr = False
                        		p = pair2[seg][ab]
                        		if p == 0 and slen[seg] == 1:
                        			if blast[seg] < t + 1 - k:
                        				bm = bm0t[ax][ay]
                        				smode[seg] = bm
                        				sdir[seg] = rdir0[seg][bm]
                        				spos[seg] = rpos0[bm]
                        				sa = seg
                        				ia = ia0t[ax][ay]
                        				fr = True
                        		elif p >= 0:
                        			ck = 0
                        			bm = 0
                        			if p >= 10:
                        				ck = p - 9
                        				if ck <= 2:
                        					cla = cla4t[ax][ay]
                        					bm = cbest[0][cla]
                        				else:
                        					cla = cla8t[ax][ay]
                        					bm = cbest[(ck - 1) // 2][cla]
                        			if bm >= 0:
                        				end_span = mod8[sa - seg + 8] + slen[sa]
                        				if end_span <= 7:
                        					low = t + 1 - k
                        					free = True
                        					for off in range(end_span):
                        						if blast[mod8[seg + off]] >= low:
                        							free = False
                        							break
                        					if free:
                        						for off in range(end_span):
                        							b = mod8[seg + off]
                        							if slen[b] != 1 or sst[b] != b or smode[b] != 0:
                        								sst[b] = b
                        								slen[b] = 1
                        								smode[b] = 0
                        								skind[b] = 0
                        								sdir[b] = base_d[b]
                        								spos[b] = base_p0
                        						if ck == 0:
                        							if p == 1:
                        								la = lat1[ax][ay]
                        							elif p == 2:
                        								la = lat2[ax][ay]
                        							else:
                        								la = la0
                        							bm = best_mt[p][la]
                        							slen[seg] = p + 1
                        							smode[seg] = bm
                        							if p > 0:
                        								skind[seg] = -1
                        							else:
                        								skind[seg] = 0
                        							sdir[seg] = rdir_by[seg][p][bm]
                        							sp = rpos[p][bm]
                        							spos[seg] = sp
                        							if p > 0:
                        								for off in range(p + 1):
                        									sst[seg + off] = seg
                        							sa = seg
                        							ia = sp[la]
                        							fr = True
                        						else:
                        							ct = (ck - 1) // 2
                        							clen = 2
                        							if ct > 0:
                        								clen = 3
                        							slen[seg] = clen
                        							smode[seg] = bm
                        							skind[seg] = ck
                        							sdir[seg] = cdir[ck - 1][bm]
                        							sp = cpos[ct][bm]
                        							spos[seg] = sp
                        							for off in range(clen):
                        								sst[mod8[seg + off]] = seg
                        							sa = seg
                        							ia = sp[cla]
                        							fr = True
                        		elif slen[seg] > 1:
                        			sl_cur = slen[seg]
                        			low = t + 1 - k
                        			free = True
                        			for off in range(sl_cur):
                        				if blast[mod8[seg + off]] >= low:
                        					free = False
                        					break
                        			if free:
                        				for off in range(sl_cur):
                        					b = mod8[seg + off]
                        					sst[b] = b
                        					slen[b] = 1
                        					smode[b] = 0
                        					skind[b] = 0
                        					sdir[b] = base_d[b]
                        					spos[b] = base_p0
                        				if sa == seg:
                        					sa = ab
                        					ia = base_p0[la0]
                        	if ia < 0:
                        		sk = skind[sa]
                        		if sk == 0:
                        			ia = spos[sa][la0]
                        		elif sk < 0:
                        			sl_sa = slen[sa]
                        			if sa < 4:
                        				la = acxt[ax][ay] * (4 * sl_sa) + (ay - 4 * sa)
                        			else:
                        				la = acxt[ax][ay] * (4 * sl_sa) + (4 * (7 - sa) + 3 - ay)
                        			ia = spos[sa][la]
                        		else:
                        			if sk <= 2:
                        				cla = cla4t[ax][ay]
                        			else:
                        				cla = cla8t[ax][ay]
                        			ia = spos[sa][cla]
                        	if ia > i:
                        		if ia == i + 1:
                        			move(sdir[seg][i])
                        		else:
                        			for q in sdir[seg][i:ia]:
                        				move(q)
                        		t += ia - i
                        		i = ia
                        	if get_entity_type() != Entities.Apple:
                        		break
                        	nxt = measure()
                        	if nxt == None:
                        		last = True
                        """)
            e.line("change_hat(Hats.Straw_Hat)")
            e.line("FALLS = num_items(Items.Power)")
            e.line("SPLITS = num_items(Items.Cactus)")
            e.line("return k")
        e.blank()

        e.raw("""
        DINO_GOAL = 0
        DINO_KT = 1000000000


        def dino_round():
        	global DINO_KT
        	if SN != get_world_size() or num_items(Items.Power) > FALLS or num_items(Items.Cactus) > SPLITS:
        		clear()
        	if SN != get_world_size():
        		dino_setup()
        	if not DINO_BG[0]:
        		dino_bg()
        	DINO_KT = 1000000000
        	need = DINO_GOAL - num_items(Items.Bone)
        	if need > 0:
        		DINO_KT = (need / lvl_mult(Unlocks.Dinosaurs)) ** 0.5 + 0.000001
        	k = play()
        	log("snake " + str(k) + " bones " + str(num_items(Items.Bone)))
        """)
        e.blank()
