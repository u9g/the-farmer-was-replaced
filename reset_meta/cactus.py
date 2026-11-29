"""Cactus subsystem meta-generator (3-wide antidiagonal bands, 12x12 4d & 16x16 16d).

Demonstrates the highest-ROI metaprogramming primitives in `run_reset.py`:
  1. Compile-time plan synthesis (`build_plan12`, `build_plan16`): derives junction
     edges, LO/UP neighbor lists, all-pairs torus move matrices (`JMOV`), and mid-cell
     step vectors from declarative 2D coordinates alone.
  2. Directional symmetry mirroring (`@mirror` SE <-> NW): emits `b3_pk_se` and
     `b3_pk_nw` from a single parameterized online-routing band planter.
  3. Value-order polarity mirroring (`@mirror` HI <-> LO): emits both halves of
     `b3_jc_plant_sort` from one junction planting+routing generator.
  4. Unrolled scalarized SoA worklist sorting (`worklist_sort(unroll_m=5|6)` and
     dynamic `worklist_sort(wdir_hysteresis=True)`).
  5. Reusable cell-settling (`local_sort_cell`), growth-floor (`track_grow`), and
     multi-round persistent drone sync (`persistent_barrier`) macros.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from .ir import (
    DirMirror,
    Emitter,
    MIRROR_NW,
    MIRROR_SE,
    POLARITY_HI,
    POLARITY_LO,
    Polarity,
    bake_const,
    build_fj_tables,
    cache_enums,
    local_sort_cell,
    persistent_barrier,
    spin_wait,
    swap_vars,
    track_grow,
    unpack_fj_tables,
    worklist_sort,
)


# ---------------------------------------------------------------------------
# Compile-Time Geometry Synthesis for 3-Wide Antidiagonal Cactus Bands
# ---------------------------------------------------------------------------

DIRS_DELTA = ((0, 1), (1, 0), (0, -1), (-1, 0))  # 0:N, 1:E, 2:S, 3:W


def torus_moves(ax: int, ay: int, bx: int, by: int, n: int) -> tuple[int, ...]:
    """Shortest torus step sequence (East/West then North/South) as direction indices."""
    dx = (bx - ax) % n
    dy = (by - ay) % n
    mv: list[int] = []
    if dx <= n - dx:
        mv.extend([1] * dx)
    else:
        mv.extend([3] * (n - dx))
    if dy <= n - dy:
        mv.extend([0] * dy)
    else:
        mv.extend([2] * (n - dy))
    return tuple(mv)


def compile_junction(cells: tuple[tuple[int, int], ...], m: int, n: int) -> tuple[Any, ...]:
    """Compile a junction's 2D coordinates into `(cells, edges, m, LO_J, UP_J, JMOV)`."""
    c2i = {c: idx for idx, c in enumerate(cells)}
    edges: list[list[tuple[int, int, bool]]] = []
    lo_j: list[tuple[tuple[int, int], ...]] = []
    up_j: list[tuple[tuple[int, int], ...]] = []
    for k in range(m):
        x, y = cells[k]
        ed: list[tuple[int, int, bool]] = []
        lo: list[tuple[int, int]] = []
        up: list[tuple[int, int]] = []
        for d, (dx, dy) in enumerate(DIRS_DELTA):
            nb = (x + dx, y + dy)
            if nb in c2i:
                j = c2i[nb]
                is_lo = d in (2, 3)  # South, West must be <= center
                ed.append((d, j, is_lo))
                if is_lo:
                    lo.append((d, j))
                else:
                    up.append((d, j))
        edges.append(ed)
        lo_j.append(tuple(lo))
        up_j.append(tuple(up))
    jmov = tuple(
        tuple(torus_moves(cells[a][0], cells[a][1], cells[b][0], cells[b][1], n) for b in range(m))
        for a in range(m)
    )
    return (cells, tuple(edges), m, tuple(lo_j), tuple(up_j), jmov)


def compile_mids(mids_spec: tuple[tuple[int, int, bool, bool, bool, bool], ...], n: int) -> tuple[Any, ...]:
    """Attach relative torus move vectors `m[6]` between consecutive band mid-cells."""
    out = []
    for km, md in enumerate(mids_spec):
        mv = () if km == 0 else torus_moves(mids_spec[km - 1][0], mids_spec[km - 1][1], md[0], md[1], n)
        out.append(md + (mv,))
    return tuple(out)


@dataclass(frozen=True)
class DroneSpec12:
    acells: tuple[tuple[int, int], ...]
    mids: tuple[tuple[int, int, bool, bool, bool, bool], ...]
    jcs: tuple[tuple[tuple[tuple[int, int], ...], int], ...]
    sync: tuple[int, int]


@dataclass(frozen=True)
class DroneSpec16:
    ops: tuple[tuple[Any, ...], ...]
    acells: tuple[tuple[int, int], ...]
    mids: tuple[tuple[int, int, bool, bool, bool, bool], ...]
    jcs: tuple[tuple[tuple[tuple[int, int], ...], int], ...]
    wcells: tuple[tuple[int, int], ...]
    sync: tuple[int, int]


PLAN12_SPECS: tuple[DroneSpec12, ...] = (
    # D0: SW corner + top-edge junctions
    DroneSpec12(
        acells=((2, 0), (1, 0), (1, 1), (0, 0), (0, 11), (1, 11), (2, 11), (11, 11), (11, 10), (0, 10), (0, 9), (11, 9), (10, 10), (10, 11), (9, 11), (8, 11), (7, 11), (6, 11), (5, 11), (6, 10), (7, 10), (7, 9), (8, 9), (9, 9), (8, 8)),
        mids=((8, 9, True, False, True, True), (11, 10, False, True, True, True), (1, 0, True, True, True, False)),
        jcs=(
            (((2, 11), (1, 11), (0, 11), (0, 10), (0, 9), (3, 11), (2, 10), (1, 9), (0, 8)), 5),
            (((10, 11), (9, 11), (8, 11), (7, 11), (6, 11), (7, 10), (11, 11), (10, 10), (6, 10), (5, 11), (7, 9)), 6),
        ),
        sync=(7, 10),
    ),
    # D1: lower-central 3-wide band + bottom junction
    DroneSpec12(
        acells=((3, 2), (4, 2), (4, 1), (3, 1), (5, 1), (5, 0), (4, 0), (6, 0), (7, 0), (8, 0), (8, 1), (8, 2), (7, 2), (6, 2), (6, 3), (5, 3), (5, 4), (4, 4), (4, 5), (3, 5), (3, 6), (4, 6), (5, 5), (6, 4), (7, 3), (9, 1), (9, 0), (10, 0), (3, 7), (2, 6)),
        mids=((3, 6, True, True, True, True), (4, 5, True, True, True, True), (5, 4, True, True, True, True), (6, 3, True, True, True, True), (7, 2, True, True, True, False), (4, 1, True, True, True, True), (3, 2, True, True, True, True)),
        jcs=((((5, 0), (6, 0), (7, 0), (8, 0), (8, 1), (9, 0), (5, 1), (4, 0), (8, 2), (9, 1), (10, 0)), 6),),
        sync=(9, 0),
    ),
    # D2: NW band + west-edge 8-cell junction
    DroneSpec12(
        acells=((0, 6), (0, 5), (1, 5), (1, 4), (0, 4), (0, 3), (0, 2), (0, 1), (1, 3), (2, 3), (2, 4), (3, 3), (2, 2), (2, 10), (3, 10), (3, 9), (4, 9), (4, 8), (2, 8), (2, 7), (1, 7), (1, 8), (0, 8), (1, 9), (3, 11), (4, 10), (5, 9)),
        mids=((4, 9, True, True, True, True), (3, 10, True, True, True, True), (1, 8, True, True, True, True), (2, 7, True, True, True, True)),
        jcs=((((0, 5), (2, 3), (1, 4), (1, 3), (0, 4), (0, 3), (0, 2), (0, 1), (0, 6), (1, 5), (2, 4), (3, 3), (2, 2), (1, 1), (0, 0)), 8),),
        sync=(0, 1),
    ),
    # D3: upper-central 3-wide band + east-edge 8-cell junction
    DroneSpec12(
        acells=((5, 8), (6, 8), (6, 7), (5, 7), (7, 7), (7, 6), (6, 6), (8, 6), (8, 5), (7, 5), (9, 5), (9, 4), (8, 4), (9, 3), (10, 3), (10, 4), (11, 4), (11, 5), (11, 6), (11, 7), (10, 7), (10, 8), (9, 8), (9, 7), (10, 6), (11, 3), (11, 2), (10, 2), (11, 1)),
        mids=((10, 7, True, True, True, True), (9, 8, True, True, True, True), (8, 5, True, True, True, True), (7, 6, True, True, True, True), (6, 7, True, True, True, True), (5, 8, True, True, True, True)),
        jcs=((((11, 6), (11, 5), (11, 4), (9, 4), (10, 4), (11, 3), (11, 2), (10, 3), (11, 7), (10, 6), (9, 5), (9, 3), (8, 4), (11, 1), (10, 2)), 8),),
        sync=(10, 3),
    ),
)

PLAN16_SPECS: tuple[DroneSpec16, ...] = (
    # D0: NE corner band
    DroneSpec16(
        ops=((1, 14, 11, 1, None), (0, 15, 13, None), (2, 15, 14, 1, (0,)), (1, 12, 13, 2, None)),
        acells=((14, 11), (15, 11), (14, 10), (15, 13), (15, 14), (14, 14), (15, 15), (12, 13), (13, 13), (12, 12), (13, 12), (14, 12), (13, 11)),
        mids=((13, 12, True, True, True, True), (12, 13, True, False, True, True), (14, 11, True, True, True, True), (15, 14, False, True, True, True)),
        jcs=(),
        wcells=((13, 12), (15, 13)),
        sync=(14, 11),
    ),
    # D1: SW corner band
    DroneSpec16(
        ops=((1, 4, 1, 1, None), (0, 2, 0, None), (2, 1, 0, 1, (3,)), (1, 2, 3, 2, None)),
        acells=((4, 1), (5, 1), (4, 0), (2, 0), (1, 0), (0, 0), (1, 1), (2, 3), (3, 3), (2, 2), (3, 2), (4, 2), (3, 1)),
        mids=((3, 2, True, True, True, True), (2, 3, True, True, False, True), (4, 1, True, True, True, True), (1, 0, True, True, True, False)),
        jcs=(),
        wcells=((3, 2), (2, 0)),
        sync=(4, 1),
    ),
    # D2..D7: 6 pure interior 3-wide band segments (15 cells each)
    DroneSpec16(
        ops=((1, 1, 8, 4, None),),
        acells=((5, 4), (4, 4), (5, 5), (4, 5), (3, 5), (4, 6), (3, 6), (2, 6), (3, 7), (2, 7), (1, 7), (2, 8), (1, 8), (0, 8), (1, 9)),
        mids=((5, 4, True, True, True, True), (4, 5, True, True, True, True), (3, 6, True, True, True, True), (2, 7, True, True, True, True), (1, 8, True, True, True, True)),
        jcs=(),
        wcells=((1, 8), (3, 6), (4, 4)),
        sync=(1, 8),
    ),
    DroneSpec16(
        ops=((1, 2, 11, 5, None),),
        acells=((2, 11), (3, 11), (2, 10), (3, 10), (4, 10), (3, 9), (4, 9), (5, 9), (4, 8), (5, 8), (6, 8), (5, 7), (6, 7), (7, 7), (6, 6)),
        mids=((6, 7, True, True, True, True), (5, 8, True, True, True, True), (4, 9, True, True, True, True), (3, 10, True, True, True, True), (2, 11, True, True, False, True)),
        jcs=(),
        wcells=((3, 10), (5, 8)),
        sync=(2, 11),
    ),
    DroneSpec16(
        ops=((2, 11, 2, 4, None),),
        acells=((7, 6), (8, 6), (7, 5), (8, 5), (9, 5), (8, 4), (9, 4), (10, 4), (9, 3), (10, 3), (11, 3), (10, 2), (11, 2), (12, 2), (11, 1)),
        mids=((7, 6, True, True, True, True), (8, 5, True, True, True, True), (9, 4, True, True, True, True), (10, 3, True, True, True, True), (11, 2, True, True, True, True)),
        jcs=(),
        wcells=((7, 6), (9, 4), (10, 2)),
        sync=(11, 2),
    ),
    DroneSpec16(
        ops=((1, 4, 13, 5, None),),
        acells=((4, 13), (5, 13), (4, 12), (5, 12), (6, 12), (5, 11), (6, 11), (7, 11), (6, 10), (7, 10), (8, 10), (7, 9), (8, 9), (9, 9), (8, 8)),
        mids=((8, 9, True, True, True, True), (7, 10, True, True, True, True), (6, 11, True, True, True, True), (5, 12, True, True, True, True), (4, 13, True, False, True, True)),
        jcs=(),
        wcells=((5, 12), (7, 10)),
        sync=(4, 13),
    ),
    DroneSpec16(
        ops=((2, 13, 4, 4, None),),
        acells=((9, 8), (10, 8), (10, 7), (9, 7), (11, 7), (11, 6), (10, 6), (12, 6), (12, 5), (11, 5), (13, 5), (13, 4), (12, 4), (14, 4), (13, 3)),
        mids=((9, 8, True, True, True, True), (10, 7, True, True, True, True), (11, 6, True, True, True, True), (12, 5, True, True, True, True), (13, 4, True, True, True, True)),
        jcs=(),
        wcells=((9, 8), (11, 6), (12, 4)),
        sync=(13, 4),
    ),
    DroneSpec16(
        ops=((2, 13, 8, 5, None),),
        acells=((13, 8), (12, 8), (13, 9), (12, 9), (11, 9), (12, 10), (11, 10), (10, 10), (11, 11), (10, 11), (9, 11), (10, 12), (9, 12), (8, 12), (9, 13)),
        mids=((9, 12, True, True, True, True), (10, 11, True, True, True, True), (11, 10, True, True, True, True), (12, 9, True, True, True, True), (13, 8, False, True, True, True)),
        jcs=(),
        wcells=((9, 12), (11, 10), (12, 8)),
        sync=(13, 8),
    ),
    # D8: two-anchor split band
    DroneSpec16(
        ops=((2, 8, 13, 2, None), (2, 7, 2, 2, None)),
        acells=((8, 13), (7, 13), (8, 14), (7, 14), (6, 14), (7, 15), (7, 2), (6, 2), (7, 3), (6, 3), (5, 3), (6, 4)),
        mids=((6, 3, True, True, True, True), (7, 2, True, True, True, False), (7, 14, True, True, True, True), (8, 13, True, True, True, True)),
        jcs=(),
        wcells=((6, 3), (7, 14)),
        sync=(8, 13),
    ),
    # D9, D10, D11: HI-polarity 6-cell edge junctions
    DroneSpec16(
        ops=((0, 0, 6, None), (0, 1, 5, (1, 2)), (0, 1, 4, (2,)), (0, 0, 4, (3,)), (0, 0, 5, (0,)), (0, 0, 3, (2, 2)), (0, 0, 2, (2,)), (0, 0, 1, (2,)), (0, 2, 4, None)),
        acells=((0, 6), (1, 5), (1, 4), (0, 4), (0, 5), (0, 3), (0, 2), (0, 1), (2, 4)),
        mids=(),
        jcs=((((0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (0, 5), (1, 1), (0, 0), (1, 5), (2, 4), (0, 6)), 6),),
        wcells=((0, 1), (0, 4), (2, 4), (1, 5)),
        sync=(0, 5),
    ),
    DroneSpec16(
        ops=((0, 10, 0, None), (0, 9, 1, (3, 0)), (0, 8, 1, (3,)), (0, 8, 0, (2,)), (0, 9, 0, (1,)), (0, 7, 0, (3, 3)), (0, 6, 0, (3,)), (0, 5, 0, (3,)), (0, 8, 2, None)),
        acells=((10, 0), (9, 1), (8, 1), (8, 0), (9, 0), (7, 0), (6, 0), (5, 0), (8, 2)),
        mids=(),
        jcs=((((5, 0), (6, 0), (7, 0), (8, 0), (8, 1), (9, 0), (5, 1), (4, 0), (8, 2), (9, 1), (10, 0)), 6),),
        wcells=((5, 0), (8, 0), (8, 2), (9, 1)),
        sync=(9, 0),
    ),
    DroneSpec16(
        ops=((0, 0, 14, None), (0, 1, 13, (1, 2)), (0, 1, 12, (2,)), (0, 0, 12, (3,)), (0, 0, 13, (0,)), (0, 0, 11, (2, 2)), (0, 0, 10, (2,)), (0, 0, 9, (2,)), (0, 2, 12, None)),
        acells=((0, 14), (1, 13), (1, 12), (0, 12), (0, 13), (0, 11), (0, 10), (0, 9), (2, 12)),
        mids=(),
        jcs=((((0, 9), (0, 10), (0, 11), (0, 12), (1, 12), (0, 13), (1, 9), (0, 8), (1, 13), (2, 12), (0, 14)), 6),),
        wcells=((0, 12), (0, 10), (2, 12), (1, 13)),
        sync=(0, 13),
    ),
    # D12: SE corner 5-cell junction + 2 mid-cells
    DroneSpec16(
        ops=((1, 14, 3, 1, None), (0, 15, 2, None), (0, 15, 1, (2,)), (0, 15, 0, (2,)), (0, 14, 0, (3,)), (0, 13, 0, (3,)), (1, 12, 1, 1, None)),
        acells=((14, 3), (15, 3), (15, 2), (14, 2), (15, 1), (15, 0), (14, 0), (13, 0), (12, 1), (13, 1), (12, 0)),
        mids=((14, 3, True, True, True, True), (12, 1, True, True, True, True)),
        jcs=((((15, 2), (15, 1), (15, 0), (14, 0), (13, 0), (15, 3), (14, 2), (13, 1), (12, 0)), 5),),
        wcells=((12, 1), (14, 3), (14, 0), (15, 1)),
        sync=(13, 0),
    ),
    # D13, D14, D15: LO-polarity 6-cell edge junctions
    DroneSpec16(
        ops=((0, 1, 15, None), (0, 2, 14, (1, 2)), (0, 3, 14, (1,)), (0, 3, 15, (0,)), (0, 2, 15, (3,)), (0, 4, 15, (1, 1)), (0, 5, 15, (1,)), (0, 6, 15, (1,)), (0, 3, 13, None)),
        acells=((1, 15), (2, 14), (3, 14), (3, 15), (2, 15), (4, 15), (5, 15), (6, 15), (3, 13)),
        mids=(),
        jcs=((((6, 15), (5, 15), (4, 15), (3, 15), (2, 15), (3, 14), (7, 15), (6, 14), (2, 14), (1, 15), (3, 13)), 6),),
        wcells=((2, 15), (3, 13), (5, 15)),
        sync=(3, 14),
    ),
    DroneSpec16(
        ops=((0, 15, 5, None), (0, 14, 6, (3, 0)), (0, 14, 7, (0,)), (0, 15, 7, (1,)), (0, 15, 6, (2,)), (0, 15, 8, (0, 0)), (0, 15, 9, (0,)), (0, 15, 10, (0,)), (0, 13, 7, None)),
        acells=((15, 5), (14, 6), (14, 7), (15, 7), (15, 6), (15, 8), (15, 9), (15, 10), (13, 7)),
        mids=(),
        jcs=((((15, 10), (15, 9), (15, 8), (15, 7), (15, 6), (14, 7), (15, 11), (14, 10), (15, 5), (14, 6), (13, 7)), 6),),
        wcells=((14, 7), (15, 10), (15, 5)),
        sync=(14, 7),
    ),
    DroneSpec16(
        ops=((0, 9, 15, None), (0, 10, 14, (1, 2)), (0, 11, 14, (1,)), (0, 11, 15, (0,)), (0, 10, 15, (3,)), (0, 12, 15, (1, 1)), (0, 13, 15, (1,)), (0, 14, 15, (1,)), (0, 11, 13, None)),
        acells=((9, 15), (10, 14), (11, 14), (11, 15), (10, 15), (12, 15), (13, 15), (14, 15), (11, 13)),
        mids=(),
        jcs=((((14, 15), (13, 15), (12, 15), (11, 15), (10, 15), (11, 14), (15, 15), (14, 14), (10, 14), (9, 15), (11, 13)), 6),),
        wcells=((10, 15), (14, 15), (11, 13)),
        sync=(11, 14),
    ),
)


def build_plan12() -> tuple[Any, ...]:
    return tuple(
        ((), sp.acells, compile_mids(sp.mids, 12), tuple(compile_junction(c, m, 12) for c, m in sp.jcs), (), (), sp.sync)
        for sp in PLAN12_SPECS
    )


def build_plan16() -> tuple[Any, ...]:
    return tuple(
        (sp.ops, sp.acells, compile_mids(sp.mids, 16), tuple(compile_junction(c, m, 16) for c, m in sp.jcs), sp.wcells, sp.sync)
        for sp in PLAN16_SPECS
    )


# ---------------------------------------------------------------------------
# Mirrored Band Planter Emitter: b3_pk_se <-> b3_pk_nw
# ---------------------------------------------------------------------------

def _emit_pk_water(e: Emitter, include_tail_water: bool, is_else_branch: bool = False, init_wm: bool = False) -> None:
    """Watering + wm tracking block shared inside b3_pk_{se,nw}."""
    with e.if_("need_w"):
        e.line("w = get_water()")
        with e.if_("is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1"):
            e.line("use_item(i_wat)")
            e.line("w = get_water()")
        if include_tail_water:
            if is_else_branch:
                cond = (
                    "wat_ok and can_wat and ("
                    "(cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) "
                    "or (w < 0.28 and num_items(i_wat) >= 20))"
                )
            else:
                cond = (
                    "wat_ok and can_wat and ("
                    "(last and ((w < 0.25 and num_items(i_wat) >= 3) "
                    "or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) "
                    "or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) "
                    "or (w < 0.28 and num_items(i_wat) >= 20))))"
                )
            with e.elif_(cond):
                e.line("use_item(i_wat)")
                e.line("w = get_water()")
        if init_wm:
            e.line("wm = w")
        else:
            with e.if_("w < wm"):
                e.line("wm = w")


def _emit_pk_grow_update(e: Emitter, is_else_branch: bool = False) -> None:
    """Emit plant + water + grow-floor update at the end of a 3-cell band step."""
    e.line("plant(e_cac)")
    with e.if_("need_w"):
        e.line("w = get_water()")
        with e.if_("is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1"):
            e.line("use_item(i_wat)")
            e.line("w = get_water()")
        if is_else_branch:
            cond = (
                "wat_ok and can_wat and ("
                "(cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) "
                "or (w < 0.28 and num_items(i_wat) >= 20))"
            )
        else:
            cond = (
                "wat_ok and can_wat and ("
                "(last and ((w < 0.25 and num_items(i_wat) >= 3) "
                "or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) "
                "or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) "
                "or (w < 0.28 and num_items(i_wat) >= 20))))"
            )
        with e.elif_(cond):
            e.line("use_item(i_wat)")
            e.line("w = get_water()")
        with e.if_("w < wm"):
            e.line("wm = w")
        e.line("t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03")
    with e.else_():
        e.line("t = get_time() + 1.03")
    with e.if_("t > gt"):
        e.line("gt = t")


def emit_pk_band(e: Emitter, fn_name: str, m: DirMirror) -> None:
    """Primitive `@mirror`: emit online-routing 3-wide band planter (`b3_pk_se` or `b3_pk_nw`)."""
    with e.primitive("symmetry_mirror", "emit_pk_band", f"{fn_name} ({m.name})"):
        with e.def_(fn_name, "cnt, gt, can_wat, is_r0"):
            cache_enums(e, [("e_cac", "Entities.Cactus"), ("i_wat", "Items.Water")])
            e.line("pd = False")
            with e.for_("s", "range(cnt)"):
                e.line("last = s == cnt - 1")
                e.line("need_w = is_r0 or cnt > 5 or s >= cnt - 3")
                e.line("wat_ok = last or (cnt <= 5 and s >= cnt - 2)")
                e.line("plant(e_cac)")
                _emit_pk_water(e, include_tail_water=True, init_wm=True)
                e.line("v = measure()")
                with e.if_("pd"):
                    with e.if_("v <= 3"):
                        e.line(f"swap({m.forward_b})")
                        e.line("plant(e_cac)")
                        _emit_pk_water(e, include_tail_water=False)
                        e.line(f"swap({m.back_b})")
                        e.line("plant(e_cac)")
                        _emit_pk_water(e, include_tail_water=False)
                        e.line("pd = False")
                        e.line(f"move({m.forward_a})")
                        _emit_pk_grow_update(e)
                        with e.if_("not last"):
                            e.line(f"move({m.forward_b})")
                        e.line("continue")
                    with e.else_():
                        e.line(f"swap({m.back_b})")
                        e.line("plant(e_cac)")
                        _emit_pk_water(e, include_tail_water=False)
                        e.line("v = measure()")
                        e.line("pd = False")
                with e.if_("v >= 6 or (last and v >= 5)"):
                    e.line(f"swap({m.forward_a})")
                    e.line("plant(e_cac)")
                    _emit_pk_water(e, include_tail_water=False)
                    e.line(f"move({m.forward_b})")
                    _emit_pk_grow_update(e)
                    with e.if_("not last"):
                        e.line(f"move({m.forward_a})")
                with e.elif_("v <= 3 or last"):
                    e.line(f"swap({m.forward_b})")
                    e.line("plant(e_cac)")
                    _emit_pk_water(e, include_tail_water=False)
                    e.line(f"move({m.forward_a})")
                    _emit_pk_grow_update(e)
                    with e.if_("not last"):
                        e.line(f"move({m.forward_b})")
                with e.else_():
                    e.line(f"move({m.forward_b})")
                    _emit_pk_grow_update(e, is_else_branch=True)
                    e.line(f"move({m.forward_a})")
                    e.line("pd = True")
            e.line("return gt")
        e.blank()


# ---------------------------------------------------------------------------
# Mirrored Junction Online-Plant + Known-V Sort: b3_jc_plant_sort
# ---------------------------------------------------------------------------

def _emit_jc_polarity_plant(e: Emitter, pol: Polarity) -> None:
    """Emit one polarity half (HI or LO) of `b3_jc_plant_sort`."""
    inv = pol.name == "lo"
    d_in_dir = pol.d_towards_inner
    d_out_dir = pol.d_towards_outer
    with e.primitive("symmetry_mirror", "jc_polarity_plant", pol.name):
        for flag in ("e_done", "c_done", "dx_done", "f_done", "g_done"):
            e.line(f"{flag} = False")
        with e.for_("_", "range(3)"):
            e.line("plant(e_cac)")
            e.line("v1 = measure()")
            with e.if_(f"not e_done and v1 {pol.t_out_first}"):
                e.line("ve = v1")
                e.line("swap(d_out)")
                e.line("e_done = True")
            with e.elif_(f"not dx_done and (v1 {pol.t_in_first} or (e_done and c_done))"):
                e.line("zdx = v1")
                e.line("swap(d_in)")
                e.line("dx_done = True")
            with e.elif_("not c_done"):
                e.line("vc = v1")
                e.line(f"swap({d_in_dir})")
                e.line("c_done = True")
            with e.else_():
                e.line("ve = v1")
                e.line("swap(d_out)")
                e.line("e_done = True")
        track_grow(e, dry_only=True)
        e.line("plant(e_cac)")
        e.line("vd = measure()")
        local_sort_cell(e, "vd", [("ve", "d_out")], [("vc", d_in_dir), ("zdx", "d_in")], invert=inv)
        e.line("V[i_dx] = zdx")
        # Move d -> e (1): smart push extreme value to f
        e.line("move(d_out)")
        with e.if_(f"ve {pol.t_push_f}"):
            e.line("vf = ve")
            e.line(f"swap({d_out_dir})")
            e.line("f_done = True")
            e.line("plant(e_cac)")
            e.line("ve = measure()")
        # Move e -> b (1): remote-plant a
        e.line(f"move({d_in_dir})")
        e.line("plant(e_cac)")
        e.line("va = measure()")
        e.line(f"swap({d_in_dir})")
        e.line("plant(e_cac)")
        e.line("vb = measure()")
        local_sort_cell(e, "vb", [("ve", d_out_dir)], [("va", d_in_dir), ("vc", "d_in")], invert=inv)
        # Move b -> e (1): settle e against f(if planted), b, d
        e.line(f"move({d_out_dir})")
        local_sort_cell(e, "ve", [("vf", d_out_dir, "f_done")], [("vb", d_in_dir), ("vd", "d_in")], invert=inv)
        # Move e -> f (1)
        e.line(f"move({d_out_dir})")
        with e.if_("not f_done"):
            e.line("plant(e_cac)")
            e.line("v1 = measure()")
            with e.if_(f"v1 {pol.t_push_g}"):
                e.line("vg = v1")
                e.line(f"swap({d_out_dir})")
                e.line("g_done = True")
                e.line("plant(e_cac)")
                e.line("vf = measure()")
            with e.else_():
                e.line("vf = v1")
        with e.elif_(f"vf {pol.t_push_g}"):
            e.line("vg = vf")
            e.line(f"swap({d_out_dir})")
            e.line("g_done = True")
            e.line("plant(e_cac)")
            e.line("vf = measure()")
        e.line("w = get_water()")
        with e.if_("can_wat and w < 0.28 and num_items(i_wat) >= 20"):
            e.line("use_item(i_wat)")
            e.line("w = get_water()")
        track_grow(e)
        with e.if_(f"vf {pol.gt_outer} ve"):
            e.line(f"swap({d_in_dir})")
            swap_vars(e, "ve", "vf")
        # Move f -> g (1)
        e.line(f"move({d_out_dir})")
        with e.if_("not g_done"):
            e.line("plant(e_cac)")
            e.line("vg = measure()")
        e.line("w = get_water()")
        with e.if_("can_wat and w < 0.50 and num_items(i_wat) >= 20"):
            e.line("use_item(i_wat)")
            e.line("w = get_water()")
        track_grow(e)
        with e.if_(f"vg {pol.gt_outer} vf"):
            e.line(f"swap({d_in_dir})")
            swap_vars(e, "vf", "vg")
        # Move g -> h (1)
        e.line(f"move({d_out_dir})")
        e.line("plant(e_cac)")
        e.line("vh = measure()")
        e.line("w = get_water()")
        with e.if_(pol.last_water_cond):
            e.line("use_item(i_wat)")
            e.line("w = get_water()")
        track_grow(e, cap=0.42)
        for idx_var, val_var in [
            ("i_a", "va"), ("i_b", "vb"), ("i_c", "vc"), ("i_d", "vd"),
            ("i_e", "ve"), ("i_f", "vf"), ("i_g", "vg"), ("i_h", "vh"),
        ]:
            e.line(f"V[{idx_var}] = {val_var}")


def _emit_plant_water_track(
    e: Emitter,
    w_thresh: float,
    w_stock: int = 4,
    cap: float | None = None,
    can_wat_guard: bool = False,
) -> None:
    e.line("w = get_water()")
    guard = "can_wat and " if can_wat_guard else ""
    with e.if_(f"{guard}w < {w_thresh:.2f} and num_items(i_wat) >= {w_stock}"):
        e.line("use_item(i_wat)")
        e.line("w = get_water()")
    track_grow(e, cap=cap)


def _emit_remote_pair_plant(e: Emitter, hi_dir: str, lo_dir: str) -> None:
    """Remote-plant two adjacent cells from a shared corner using threshold 5."""
    with e.primitive("domain_policy", "remote_pair_plant", f"{hi_dir}/{lo_dir}"):
        e.line("plant(e_cac)")
        with e.if_("measure() >= 5"):
            e.line(f"swap({hi_dir})")
            e.line("plant(e_cac)")
            e.line(f"swap({lo_dir})")
        with e.else_():
            e.line(f"swap({lo_dir})")
            e.line("plant(e_cac)")
            e.line(f"swap({hi_dir})")


def _emit_mid_sweep(e: Emitter, steps: int, dx_dir: str, dy_dir: str, end_mode: int | None = 3) -> None:
    """Emit a diagonal walk of `b3_fix_mid(2)` calls along a 3-wide band."""
    with e.primitive("topology", "band_mid_sweep", f"{steps}x {dx_dir}+{dy_dir}"):
        for s in range(steps):
            e.line(f"move({dx_dir})")
            e.line(f"move({dy_dir})")
            if s == steps - 1 and end_mode is None:
                break
            mode = end_mode if (s == steps - 1 and end_mode is not None) else 2
            e.line(f"b3_fix_mid({mode}, False, False, False)")


# ---------------------------------------------------------------------------
# Subsystem Emitter Entrypoint
# ---------------------------------------------------------------------------

def emit_cactus(e: Emitter) -> None:
    with e.subsystem("cactus"):
        e.section("cactus (3-wide antidiagonal bands: 12x12 4d & 16x16 16d)")
        e.raw("""
        B3_CELLS_12 = 111


        def bd_cells_n():
        	if get_world_size() == 12 and drones() == 4:
        		return B3_CELLS_12
        	n = get_world_size()
        	c = n * n
        	q = 3
        	while q <= 2 * n - 2:
        		if q <= n - 1:
        			c -= q
        		else:
        			c -= 2 * n - 2 - q
        		if q != n - 1:
        			c -= 1
        		q += 4
        	return c

        B3_PLAN_12_C = None
        B3_LT_12 = -99.0
        B3_PLAN_16_C = None
        B3_LT_16 = -99.0
        """)
        e.blank()

        # Compile-time synthesized band/junction plans (derived from PLAN12_SPECS / PLAN16_SPECS)
        with e.def_("b3_get_plan12"):
            e.line("global B3_PLAN_12_C")
            with e.if_("B3_PLAN_12_C == None"):
                bake_const(e, "B3_PLAN_12_C", build_plan12(), "12x12 4-drone 3-wide band plan")
            e.line("return B3_PLAN_12_C")
        e.blank()

        with e.def_("b3_get_plan16"):
            e.line("global B3_PLAN_16_C")
            with e.if_("B3_PLAN_16_C == None"):
                bake_const(e, "B3_PLAN_16_C", build_plan16(), "16x16 16-drone 3-wide band plan")
            e.line("return B3_PLAN_16_C")
        e.blank()

        # Mirrored 3-wide band planters: SE and NW from a single generator
        emit_pk_band(e, "b3_pk_se", MIRROR_SE)
        emit_pk_band(e, "b3_pk_nw", MIRROR_NW)

        # Mid-cell fixer (4 modes: cached-all-4, re-read-all-4, guarded-all-4, masked)
        with e.def_("b3_fix_mid", "f0, f1, f2, f3"):
            with e.if_("f0 == 2"):
                e.line("h = measure()")
                for var, d in [("w", "West"), ("s", "South"), ("e", "East"), ("nn", "North")]:
                    e.line(f"{var} = measure({d})")
                    with e.while_(f"{var} == None"):
                        e.line(f"{var} = measure({d})")
                local_sort_cell(e, "h", [("w", "West"), ("s", "South")], [("e", "East"), ("nn", "North")], tmp="t")
                e.line("return")
            with e.if_("f0 == 3"):
                with e.while_("True"):
                    e.line("h = measure()")
                    for var, d in [("w", "West"), ("s", "South")]:
                        e.line(f"{var} = measure({d})")
                        with e.while_(f"{var} == None"):
                            e.line(f"{var} = measure({d})")
                    with e.if_("w > s"):
                        with e.if_("w > h"):
                            e.line("swap(West)")
                            e.line("h = w")
                            e.line("continue")
                    with e.elif_("s > h"):
                        e.line("swap(South)")
                        e.line("h = s")
                        e.line("continue")
                    for var, d in [("e", "East"), ("nn", "North")]:
                        e.line(f"{var} = measure({d})")
                        with e.while_(f"{var} == None"):
                            e.line(f"{var} = measure({d})")
                    with e.if_("e < nn"):
                        with e.if_("e < h"):
                            e.line("swap(East)")
                            e.line("h = e")
                            e.line("continue")
                    with e.elif_("nn < h"):
                        e.line("swap(North)")
                        e.line("h = nn")
                        e.line("continue")
                    e.line("break")
                e.line("return")
            with e.if_("f0 and f1 and f2 and f3"):
                with e.while_("True"):
                    e.line("h = measure()")
                    with e.if_("h == None"):
                        e.line("plant(Entities.Cactus)")
                        e.line("h = measure()")
                    with e.while_("h == None or h > 9"):
                        e.line("h = measure()")
                    for var, d in [("w", "West"), ("s", "South")]:
                        e.line(f"{var} = measure({d})")
                        with e.while_(f"{var} == None or {var} > 9"):
                            e.line(f"{var} = measure({d})")
                    with e.if_("w > s"):
                        with e.if_("w > h"):
                            e.line("swap(West)")
                            e.line("continue")
                    with e.elif_("s > h"):
                        e.line("swap(South)")
                        e.line("continue")
                    for var, d in [("e", "East"), ("nn", "North")]:
                        e.line(f"{var} = measure({d})")
                        with e.while_(f"{var} == None or {var} > 9"):
                            e.line(f"{var} = measure({d})")
                    with e.if_("e < nn"):
                        with e.if_("e < h"):
                            e.line("swap(East)")
                            e.line("continue")
                    with e.elif_("nn < h"):
                        e.line("swap(North)")
                        e.line("continue")
                    e.line("break")
                e.line("return")
            with e.while_("True"):
                e.line("h = measure()")
                with e.if_("h == None"):
                    e.line("plant(Entities.Cactus)")
                    e.line("h = measure()")
                with e.while_("h == None or h > 9"):
                    e.line("h = measure()")
                for var, flag, d in [("w", "f2", "West"), ("s", "f3", "South")]:
                    e.line(f"{var} = h")
                    with e.if_(flag):
                        e.line(f"{var} = measure({d})")
                        with e.while_(f"{var} == None or {var} > 9"):
                            e.line(f"{var} = measure({d})")
                with e.if_("w > s"):
                    with e.if_("w > h"):
                        e.line("swap(West)")
                        e.line("continue")
                with e.elif_("s > h"):
                    e.line("swap(South)")
                    e.line("continue")
                for var, flag, d in [("e", "f0", "East"), ("nn", "f1", "North")]:
                    e.line(f"{var} = h")
                    with e.if_(flag):
                        e.line(f"{var} = measure({d})")
                        with e.while_(f"{var} == None or {var} > 9"):
                            e.line(f"{var} = measure({d})")
                with e.if_("e < nn"):
                    with e.if_("e < h"):
                        e.line("swap(East)")
                        e.line("continue")
                with e.elif_("nn < h"):
                    e.line("swap(North)")
                    e.line("continue")
                e.line("break")
        e.blank()

        # Live-measure junction cell fixer + generic junction worklist fallback
        e.raw("""
        def b3_cj_fix(k, lo_nb, up_nb, m, V, wl):
        	ds = DIRS
        	nl = len(lo_nb)
        	nu = len(up_nb)
        	dl0 = ds[lo_nb[0][0]]
        	jl0 = lo_nb[0][1]
        	if nl > 1:
        		dl1 = ds[lo_nb[1][0]]
        		jl1 = lo_nb[1][1]
        	du0 = ds[up_nb[0][0]]
        	ju0 = up_nb[0][1]
        	if nu > 1:
        		du1 = ds[up_nb[1][0]]
        		ju1 = up_nb[1][1]
        	while True:
        		h = measure()
        		if nl == 1:
        			z0 = measure(dl0)
        			while z0 == None or z0 > 9:
        				z0 = measure(dl0)
        			V[jl0] = z0
        			if z0 > h:
        				swap(dl0)
        				V[jl0] = h
        				h = z0
        				if jl0 < m:
        					wl[jl0] = True
        				continue
        		else:
        			z0 = measure(dl0)
        			while z0 == None or z0 > 9:
        				z0 = measure(dl0)
        			z1 = measure(dl1)
        			while z1 == None or z1 > 9:
        				z1 = measure(dl1)
        			V[jl0] = z0
        			V[jl1] = z1
        			if z0 >= z1:
        				if z0 > h:
        					swap(dl0)
        					V[jl0] = h
        					h = z0
        					if jl0 < m:
        						wl[jl0] = True
        					continue
        			elif z1 > h:
        				swap(dl1)
        				V[jl1] = h
        				h = z1
        				if jl1 < m:
        					wl[jl1] = True
        				continue
        		if nu == 1:
        			v0 = measure(du0)
        			while v0 == None or v0 > 9:
        				v0 = measure(du0)
        			V[ju0] = v0
        			if v0 < h:
        				swap(du0)
        				V[ju0] = h
        				h = v0
        				if ju0 < m:
        					wl[ju0] = True
        				continue
        		else:
        			v0 = measure(du0)
        			while v0 == None or v0 > 9:
        				v0 = measure(du0)
        			v1 = measure(du1)
        			while v1 == None or v1 > 9:
        				v1 = measure(du1)
        			V[ju0] = v0
        			V[ju1] = v1
        			if v0 <= v1:
        				if v0 < h:
        					swap(du0)
        					V[ju0] = h
        					h = v0
        					if ju0 < m:
        						wl[ju0] = True
        					continue
        			elif v1 < h:
        				swap(du1)
        				V[ju1] = h
        				h = v1
        				if ju1 < m:
        					wl[ju1] = True
        				continue
        		break
        	V[k] = h

        def b3_cj_sort(ch, n):
        	R = ch[0]
        	m = ch[2]
        	LO_J = ch[3]
        	UP_J = ch[4]
        	JMOV = ch[5]
        	ds = DIRS
        	V = []
        	wl = []
        	for _ in R:
        		V.append(-1)
        	for _ in range(m):
        		wl.append(False)
        	go_n(R[0][0], R[0][1], n)
        	b3_cj_fix(0, LO_J[0], UP_J[0], m, V, wl)
        	cur = 0
        	for k in range(1, m):
        		for md in JMOV[cur][k]:
        			move(ds[md])
        		cur = k
        		b3_cj_fix(k, LO_J[k], UP_J[k], m, V, wl)
        	while True:
        		best = -1
        		bd = 999
        		row_m = JMOV[cur]
        		for k in range(m):
        			if wl[k]:
        				dd = len(row_m[k])
        				if dd < bd:
        					h = V[k]
        					bad = False
        					for e in LO_J[k]:
        						if V[e[1]] > h:
        							bad = True
        							break
        					if not bad:
        						for e in UP_J[k]:
        							if V[e[1]] < h:
        								bad = True
        								break
        					if bad:
        						bd = dd
        						best = k
        					else:
        						wl[k] = False
        		if best < 0:
        			break
        		wl[best] = False
        		for md in row_m[best]:
        			move(ds[md])
        		cur = best
        		b3_cj_fix(best, LO_J[best], UP_J[best], m, V, wl)
        """)
        e.blank()

        # 12x12 4-drone persistent worker
        with e.def_("b3_job12", "i, d, a"):
            with e.def_("b3_wl12", "ch, fj, V, wl, cur, use_ext"):
                e.line("m = ch[2]")
                e.line("LO_J = ch[3]")
                e.line("UP_J = ch[4]")
                e.line("JMOV = ch[5]")
                unpack_fj_tables(e, "fj", include_ext=True)
                e.line("ds = DIRS")
                worklist_sort(e, unroll_m=None, ext_cond="use_ext and EXT[best]", wdir_hysteresis=True)
            e.blank()
            e.line("n = get_world_size()")
            e.line("dat = a[0][i]")
            e.line("acells = dat[1]")
            e.line("mids = dat[2]")
            e.line("jcs = dat[3]")
            e.line("sync_c = dat[6]")
            e.line("wmodes = a[1]")
            e.line("R = len(wmodes)")
            e.line("cl0 = a[2]")
            e.line("buy_m2 = a[3]")
            cache_enums(e, [
                ("e_cac", "Entities.Cactus"),
                ("g_soil", "Grounds.Soil"),
                ("i_wat", "Items.Water"),
                ("i_ws", "Items.Weird_Substance"),
                ("i_cac", "Items.Cactus"),
            ])
            e.line("ds = DIRS")
            e.line("w0 = num_items(i_ws)")
            e.line("wfull = (((1, 11), (0, 0), (0, 10), (10, 10), (10, 0), (5, 11), (3, 10), (1, 8)), ((3, 2), (6, 2), (5, 0), (2, 4)), ((9, 3), (8, 1), (8, 11), (7, 9), (9, 8), (6, 7), (4, 8), (3, 6), (5, 4), (8, 5)), ((0, 5), (11, 4), (0, 3), (11, 2), (11, 7)))[i]")
            e.line("wpart = (((3, 2), (5, 4)), (), ((1, 4), (2, 7), (3, 10), (5, 8)), ())[i]")
            e.line("x0 = (1, 3, 3, 5)[i]")
            e.line("y0 = (0, 6, 10, 8)[i]")
            e.line("fjs = []")
            with e.for_("ch", "jcs"):
                build_fj_tables(e, "ch", include_ext=True, dest="fjs.append")
            e.line("c_pre = 0")
            with e.for_("r", "range(R)"):
                with e.if_("r > 0 and i != 0"):
                    spin_wait(e, "num_items(i_cac) == c_pre")
                e.line("wm = wmodes[r]")
                e.line("gt = 0.0")
                with e.if_("cl0 or r > 0"):
                    # Drone 0 straight-line schedule
                    with e.if_("i == 0"):
                        with e.if_("r == 0"):
                            e.line("go_n(1, 0, n)")
                        # Remote-plant (0,0),(2,0),(1,1) around (1,0)
                        for f in ("e_d", "n_d", "w_d"):
                            e.line(f"{f} = False")
                        with e.for_("_", "range(3)"):
                            e.line("plant(e_cac)")
                            e.line("v = measure()")
                            with e.if_("not w_d and v <= 3"):
                                e.line("swap(West)")
                                e.line("w_d = True")
                            with e.elif_("not e_d and (v >= 5 or (w_d and n_d))"):
                                e.line("swap(East)")
                                e.line("e_d = True")
                            with e.elif_("not n_d"):
                                e.line("swap(North)")
                                e.line("n_d = True")
                            with e.else_():
                                e.line("swap(West)")
                                e.line("w_d = True")
                        e.line("plant(e_cac)")
                        e.line("b3_fix_mid(True, True, True, False)")
                        # Remote-plant around (11,10)
                        e.line("go_n(11, 10, n)")
                        for f in ("n_d", "w_d", "s_d"):
                            e.line(f"{f} = False")
                        with e.for_("_", "range(3)"):
                            e.line("plant(e_cac)")
                            e.line("v = measure()")
                            with e.if_("not n_d and v >= 6"):
                                e.line("swap(North)")
                                e.line("n_d = True")
                            with e.elif_("not w_d and (v <= 4 or (n_d and s_d))"):
                                e.line("swap(West)")
                                e.line("w_d = True")
                            with e.elif_("not s_d"):
                                e.line("swap(South)")
                                e.line("s_d = True")
                            with e.else_():
                                e.line("swap(North)")
                                e.line("n_d = True")
                        e.line("plant(e_cac)")
                        e.line("b3_fix_mid(False, True, True, True)")
                        e.line("go_n(8, 9, n)")
                        _emit_remote_pair_plant(e, "East", "South")
                        e.line("plant(e_cac)")
                        e.line("move(West)")
                        e.line("move(North)")
                        e.line("gt = b3_jc_plant_sort(B3_JC_CFG[13], jcs[1], fjs[1], n, gt, True, False)")
                        e.line("go_n(8, 9, n)")
                        e.line("b3_fix_mid(True, False, True, True)")
                        # Online-planted 5-cell corner junction (0,9)->(2,11)
                        e.line("ch0 = jcs[0]")
                        e.line("go_n(0, 9, n)")
                        for step_i, (mv, vvar, prev_v, sw_d, wt) in enumerate([
                            (None, "v4", None, None, 0.50),
                            ("North", "v3", "v4", "South", 0.50),
                            ("North", "v2", "v3", "South", 0.50),
                            ("East", "v1", "v2", "West", 0.50),
                            ("East", "v0", "v1", "West", 0.55),
                        ]):
                            if mv:
                                e.line(f"move({mv})")
                            e.line("plant(e_cac)")
                            _emit_plant_water_track(e, wt)
                            e.line(f"{vvar} = measure()")
                            if prev_v:
                                with e.if_(f"{prev_v} > {vvar}"):
                                    e.line(f"swap({sw_d})")
                                    swap_vars(e, vvar, prev_v, tmp="t")
                        e.line("V = [v0, v1, v2, v3, v4, -1, 10, -1, 10]")
                        e.line("wl = [False, True, True, True, True]")
                        e.line("b3_cj_fix(0, ch0[3][0], ch0[4][0], 5, V, wl)")
                        e.line("b3_wl12(ch0, fjs[0], V, wl, 0, True)")

                    # Drone 1 straight-line schedule
                    with e.elif_("i == 1"):
                        with e.if_("r == 0"):
                            e.line("go_n(3, 6, n)")
                        _emit_remote_pair_plant(e, "North", "West")
                        e.line("b3_pk_se(4, 0.0, False, False)")
                        e.line("go_n(7, 2, n)")
                        e.line("plant(e_cac)")
                        e.line("go_n(3, 2, n)")
                        e.line("gt = b3_pk_se(2, 0.0, False, False)")
                        e.line("go_n(8, 1, n)")
                        e.line("gt = b3_jc_plant_sort(B3_JC_CFG[10], jcs[0], fjs[0], n, gt, True, False)")
                        e.line("go_n(4, 1, n)")
                        e.line("b3_fix_mid(2, False, False, False)")
                        _emit_mid_sweep(e, 1, "West", "North", end_mode=3)
                        e.line("go_n(7, 2, n)")
                        e.line("b3_fix_mid(True, True, True, False)")
                        _emit_mid_sweep(e, 4, "West", "North", end_mode=3)

                    # Drone 2 straight-line schedule
                    with e.elif_("i == 2"):
                        with e.if_("r == 0"):
                            e.line("go_n(3, 10, n)")
                        _emit_remote_pair_plant(e, "North", "West")
                        e.line("b3_pk_se(2, 0.0, False, False)")
                        e.line("go_n(4, 9, n)")
                        e.line("b3_fix_mid(3, False, False, False)")
                        _emit_mid_sweep(e, 1, "West", "North", end_mode=3)
                        e.line("go_n(2, 7, n)")
                        e.line("b3_pk_nw(2, 0.0, False, False)")
                        e.line("go_n(1, 8, n)")
                        e.line("b3_fix_mid(3, False, False, False)")
                        _emit_mid_sweep(e, 1, "East", "South", end_mode=3)
                        # Online-planted 8-cell west-edge junction
                        e.line("go_n(0, 5, n)")
                        e.line("plant(e_cac)")
                        e.line("v8 = measure()")
                        e.line("swap(North)")
                        e.line("plant(e_cac)")
                        e.line("v9 = measure()")
                        e.line("swap(East)")
                        e.line("plant(e_cac)")
                        e.line("v0 = measure()")
                        with e.if_("v8 < v9"):
                            with e.if_("v8 < v0"):
                                e.line("swap(North)")
                                swap_vars(e, "v0", "v8", tmp="t")
                        with e.elif_("v9 < v0"):
                            e.line("swap(East)")
                            swap_vars(e, "v0", "v9", tmp="t")
                        e.line("move(South)")
                        e.line("plant(e_cac)")
                        e.line("v4 = measure()")
                        with e.if_("v4 > v0"):
                            e.line("swap(North)")
                            swap_vars(e, "v0", "v4", tmp="t")
                        e.line("move(East)")
                        e.line("plant(e_cac)")
                        e.line("v10 = measure()")
                        e.line("swap(East)")
                        e.line("plant(e_cac)")
                        e.line("v2 = measure()")
                        with e.if_("v4 > v2"):
                            e.line("swap(West)")
                            swap_vars(e, "v2", "v4", tmp="t")
                        with e.if_("v9 < v10"):
                            with e.if_("v9 < v2"):
                                e.line("swap(North)")
                                swap_vars(e, "v2", "v9", tmp="t")
                        with e.elif_("v10 < v2"):
                            e.line("swap(East)")
                            swap_vars(e, "v2", "v10", tmp="t")
                        e.line("move(South)")
                        e.line("move(East)")
                        e.line("plant(e_cac)")
                        e.line("v1 = measure()")
                        with e.if_("v1 >= 5"):
                            e.line("v11 = v1")
                            e.line("swap(East)")
                            e.line("plant(e_cac)")
                            e.line("v12 = measure()")
                            e.line("swap(South)")
                        with e.else_():
                            e.line("v12 = v1")
                            e.line("swap(South)")
                            e.line("plant(e_cac)")
                            e.line("v11 = measure()")
                            e.line("swap(East)")
                        e.line("plant(e_cac)")
                        e.line("v1 = measure()")
                        track_grow(e, dry_only=True)
                        local_sort_cell(e, "v1", [("v12", "South")], [("v10", "North"), ("v11", "East")], tmp="t")
                        # Walk West -> West -> South -> South planting v3, v5, v6, v7
                        e.line("move(West)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.45)
                        e.line("v3 = measure()")
                        with e.if_("v2 < v1"):
                            with e.if_("v2 < v3"):
                                e.line("swap(North)")
                                swap_vars(e, "v3", "v2", tmp="t")
                        with e.elif_("v1 < v3"):
                            e.line("swap(East)")
                            swap_vars(e, "v3", "v1", tmp="t")
                        e.line("move(West)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.50)
                        e.line("v5 = measure()")
                        with e.if_("v4 < v3"):
                            with e.if_("v4 < v5"):
                                e.line("swap(North)")
                                swap_vars(e, "v5", "v4", tmp="t")
                        with e.elif_("v3 < v5"):
                            e.line("swap(East)")
                            swap_vars(e, "v5", "v3", tmp="t")
                        e.line("move(South)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.50)
                        e.line("v6 = measure()")
                        with e.if_("v6 > v5"):
                            e.line("swap(North)")
                            swap_vars(e, "v5", "v6", tmp="t")
                        e.line("move(South)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.55)
                        e.line("v7 = measure()")
                        e.line("V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, -1, -1]")
                        e.line("wl = [True, True, True, True, True, True, True, False]")
                        e.line("b3_cj_fix(7, jcs[0][3][7], jcs[0][4][7], 8, V, wl)")
                        e.line("b3_wl12(jcs[0], fjs[0], V, wl, 7, True)")

                    # Drone 3 straight-line schedule
                    with e.else_():
                        with e.if_("r == 0"):
                            e.line("go_n(5, 8, n)")
                        e.line("b3_pk_se(4, 0.0, False, False)")
                        e.line("go_n(9, 8, n)")
                        e.line("b3_pk_se(2, 0.0, False, False)")
                        e.line("go_n(10, 7, n)")
                        e.line("b3_fix_mid(2, False, False, False)")
                        _emit_mid_sweep(e, 1, "West", "North", end_mode=3)
                        e.line("go_n(8, 5, n)")
                        e.line("b3_fix_mid(2, False, False, False)")
                        _emit_mid_sweep(e, 3, "West", "North", end_mode=3)
                        # Online-planted 8-cell east-edge junction
                        e.line("go_n(9, 4, n)")
                        e.line("v10 = measure(North)")
                        e.line("v12 = measure(West)")
                        e.line("plant(e_cac)")
                        e.line("v11 = measure()")
                        e.line("swap(South)")
                        e.line("plant(e_cac)")
                        e.line("v3 = measure()")
                        local_sort_cell(e, "v3", [("v11", "South"), ("v12", "West")], [("v10", "North")], tmp="t")
                        e.line("move(East)")
                        e.line("plant(e_cac)")
                        e.line("v4 = measure()")
                        with e.if_("v3 > v4"):
                            e.line("swap(West)")
                            swap_vars(e, "v4", "v3", tmp="t")
                        e.line("move(South)")
                        e.line("plant(e_cac)")
                        e.line("v14 = measure()")
                        e.line("swap(South)")
                        e.line("plant(e_cac)")
                        e.line("v7 = measure()")
                        local_sort_cell(e, "v7", [("v14", "South"), ("v11", "West")], [("v4", "North")], tmp="t")
                        e.line("move(East)")
                        e.line("plant(e_cac)")
                        e.line("v5 = measure()")
                        with e.if_("v7 > v5"):
                            e.line("swap(West)")
                            swap_vars(e, "v5", "v7", tmp="t")
                        track_grow(e, dry_only=True)
                        e.line("move(South)")
                        e.line("w = get_water()")
                        with e.if_("w < 0.50 and num_items(i_wat) >= 4"):
                            e.line("use_item(i_wat)")
                            e.line("w = get_water()")
                        e.line("plant(e_cac)")
                        e.line("v13 = measure()")
                        e.line("swap(South)")
                        e.line("plant(e_cac)")
                        track_grow(e)
                        e.line("v6 = measure()")
                        local_sort_cell(e, "v6", [("v13", "South"), ("v14", "West")], [("v5", "North")], tmp="t")
                        e.line("move(North)")
                        e.line("move(North)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.50)
                        e.line("v2 = measure()")
                        with e.if_("v5 > v4"):
                            with e.if_("v5 > v2"):
                                e.line("swap(South)")
                                swap_vars(e, "v2", "v5", tmp="t")
                        with e.elif_("v4 > v2"):
                            e.line("swap(West)")
                            swap_vars(e, "v2", "v4", tmp="t")
                        e.line("move(North)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.50)
                        e.line("v1 = measure()")
                        with e.if_("v2 > v1"):
                            e.line("swap(South)")
                            swap_vars(e, "v1", "v2", tmp="t")
                        e.line("move(North)")
                        e.line("v8 = measure(North)")
                        e.line("v9 = measure(West)")
                        e.line("plant(e_cac)")
                        _emit_plant_water_track(e, 0.55)
                        e.line("v0 = measure()")
                        local_sort_cell(e, "v0", [("v1", "South"), ("v9", "West")], [("v8", "North")], tmp="t")
                        e.line("V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, v13, v14]")
                        e.line("wl = [False, True, True, True, True, True, True, True]")
                        e.line("b3_wl12(jcs[0], fjs[0], V, wl, 0, False)")
                with e.else_():
                    # Round 0 on uncleared field: harvest/till/plant acells then sort
                    with e.for_("c", "acells"):
                        e.line("go_n(c[0], c[1], n)")
                        e.line("e = get_entity_type()")
                        with e.if_("e != e_cac"):
                            with e.if_("e != None"):
                                e.line("harvest()")
                            with e.if_("get_ground_type() != g_soil"):
                                e.line("till()")
                            e.line("plant(e_cac)")
                    e.line("gt = get_time() + 1.03")
                    with e.if_("len(mids) > 0"):
                        e.line("m0 = mids[0]")
                        e.line("go_n(m0[0], m0[1], n)")
                        e.line("b3_fix_mid(m0[2], m0[3], m0[4], m0[5])")
                        with e.for_("km", "range(1, len(mids))"):
                            e.line("m = mids[km]")
                            with e.for_("md", "m[6]"):
                                e.line("move(ds[md])")
                            e.line("b3_fix_mid(m[2], m[3], m[4], m[5])")
                    with e.for_("ch", "jcs"):
                        e.line("b3_cj_sort(ch, n)")
                with e.if_("wm == 2"):
                    with e.for_("c", "wfull"):
                        e.line("go_n(c[0], c[1], n)")
                        with e.if_("num_items(i_ws) >= 1 and get_entity_type() == e_cac"):
                            e.line("use_item(i_ws)")
                with e.elif_("wm == 1"):
                    with e.for_("c", "wpart"):
                        e.line("go_n(c[0], c[1], n)")
                        with e.if_("num_items(i_ws) >= 1 and get_entity_type() == e_cac"):
                            e.line("use_item(i_ws)")
                def _ws12() -> None:
                    with e.if_("wm == 2"):
                        e.line("ws_drop += 27")
                    with e.elif_("wm == 1"):
                        e.line("ws_drop += 6")
                def _buy_m2() -> None:
                    with e.if_("buy_m2 and r == 0"):
                        e.line("unlock(Unlocks.Mazes)")
                persistent_barrier(e, _ws12, _buy_m2)
            e.line("return 0")
        e.blank()

        # Mirrored junction planter+sorter (HI/LO polarity + unrolled m=6 worklist)
        e.raw("""
        B3_JC_CFG = {
        	9: (1, 0, 2, 1, 3, 10, 5, 8, 4, 9, 3, 2, 1, 0, 6, 7, True),
        	10: (1, 1, 3, 0, 2, 10, 5, 9, 4, 8, 3, 2, 1, 0, 6, 7, True),
        	11: (1, 0, 2, 1, 3, 10, 5, 8, 4, 9, 3, 2, 1, 0, 6, 7, True),
        	13: (0, 1, 3, 2, 0, 9, 4, 8, 5, 10, 3, 2, 1, 0, 6, 7, True),
        	14: (0, 0, 2, 3, 1, 8, 4, 9, 5, 10, 3, 2, 1, 0, 6, 7, True),
        	15: (0, 1, 3, 2, 0, 9, 4, 8, 5, 10, 3, 2, 1, 0, 6, 7, True),
        }
        """)
        e.blank()

        with e.def_("b3_jc_plant_sort", "cfg, ch, fj, n, gt, can_wat, is_r0"):
            e.line("ds = DIRS")
            cache_enums(e, [("e_cac", "Entities.Cactus"), ("i_wat", "Items.Water")])
            e.line("hi_mode = cfg[0]")
            for idx, nm in [(1, "d_hi"), (2, "d_lo"), (3, "d_in"), (4, "d_out")]:
                e.line(f"{nm} = ds[cfg[{idx}]]")
            for idx, nm in [
                (5, "i_a"), (6, "i_b"), (7, "i_c"), (8, "i_d"),
                (9, "i_dx"), (10, "i_e"), (11, "i_f"), (12, "i_g"), (13, "i_h"),
            ]:
                e.line(f"{nm} = cfg[{idx}]")
            e.line("V = [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1]")
            e.line("wl = [False, False, False, False, False, False]")
            with e.if_("hi_mode"):
                _emit_jc_polarity_plant(e, POLARITY_HI)
            with e.else_():
                _emit_jc_polarity_plant(e, POLARITY_LO)
            e.line("m = ch[2]")
            e.line("LO_J = ch[3]")
            e.line("UP_J = ch[4]")
            e.line("JMOV = ch[5]")
            unpack_fj_tables(e, "fj")
            e.line("r0_rdy = True")
            for cond_prefix, idx_arr, dir_arr in [
                ("", "L0", "LD0"),
                ("r0_rdy and NL[0] > 1 and ", "L1", "LD1"),
                ("r0_rdy and ", "U0", "UD0"),
                ("r0_rdy and NU[0] > 1 and ", "U1", "UD1"),
            ]:
                with e.if_(f"{cond_prefix}{idx_arr}[0] >= m"):
                    e.line(f"zx = measure({dir_arr}[0])")
                    with e.if_("zx == None or zx > 9"):
                        e.line("r0_rdy = False")
            for k in range(1, 6):
                e.line(f"wl[{k}] = True")
            with e.if_("r0_rdy"):
                e.line("b3_cj_fix(0, LO_J[0], UP_J[0], m, V, wl)")
                e.line("mv0 = False")
            with e.else_():
                e.line("wl[0] = True")
                e.line("mv0 = True")
            worklist_sort(e, unroll_m=6, start_cur="0", has_mv0=True, ext_cond="best == 0 or best == i_d")
            e.line("return gt")
        e.blank()

        # D12 specialized SE corner runner (uses unrolled m=5 worklist)
        with e.def_("b3_d12_run2", "ch, fj, m0, m1, n, gt, can_wat, is_r0"):
            e.line("ds = DIRS")
            cache_enums(e, [("e_cac", "Entities.Cactus"), ("i_wat", "Items.Water")])
            _emit_remote_pair_plant(e, "East", "South")
            e.line("plant(e_cac)")
            track_grow(e, dry_only=True)
            e.line("b3_fix_mid(3, False, False, False)")
            e.line("move(East)")
            e.line("move(South)")
            for f in ("n1_done", "n2_done", "n3_done"):
                e.line(f"{f} = False")
            e.line("plant(e_cac)")
            e.line("v1 = measure()")
            with e.if_("v1 <= 3"):
                e.line("v1_s = v1")
                e.line("swap(South)")
                e.line("n1_done = True")
                e.line("plant(e_cac)")
                e.line("v0 = measure()")
            with e.else_():
                e.line("v0 = v1")
            track_grow(e, dry_only=True)
            e.line("v5 = measure(North)")
            e.line("v6 = measure(West)")
            with e.if_("v6 > v0"):
                e.line("swap(West)")
                swap_vars(e, "v6", "v0")
            with e.if_("v0 > v5"):
                e.line("swap(North)")
                swap_vars(e, "v5", "v0")
                with e.if_("v6 > v0"):
                    e.line("swap(West)")
                    swap_vars(e, "v6", "v0")
            e.line("move(South)")
            with e.if_("not n1_done"):
                e.line("plant(e_cac)")
                e.line("v1_s = measure()")
            with e.if_("v1_s <= 2"):
                e.line("v2 = v1_s")
                e.line("swap(South)")
                e.line("n2_done = True")
                e.line("plant(e_cac)")
                e.line("v1_s = measure()")
            e.line("v1 = v1_s")
            with e.if_("v1 > v0"):
                e.line("swap(North)")
                swap_vars(e, "v0", "v1")
            e.line("move(South)")
            with e.if_("not n2_done"):
                e.line("plant(e_cac)")
                e.line("v2 = measure()")
            with e.if_("v2 <= 2"):
                e.line("v3 = v2")
                e.line("swap(West)")
                e.line("n3_done = True")
                e.line("plant(e_cac)")
                e.line("v2 = measure()")
            e.line("w = get_water()")
            track_grow(e)
            with e.if_("v2 > v1"):
                e.line("swap(North)")
                swap_vars(e, "v1", "v2")
            e.line("move(West)")
            with e.if_("not n3_done"):
                e.line("plant(e_cac)")
                e.line("v3 = measure()")
            e.line("w = get_water()")
            with e.if_("can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15))"):
                e.line("use_item(i_wat)")
                e.line("w = get_water()")
            track_grow(e)
            with e.if_("v3 > v2"):
                e.line("swap(East)")
                swap_vars(e, "v2", "v3")
            e.line("move(West)")
            e.line("plant(e_cac)")
            e.line("v4 = measure()")
            e.line("w = get_water()")
            with e.if_("can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15))"):
                e.line("use_item(i_wat)")
                e.line("w = get_water()")
            track_grow(e, cap=0.42)
            e.line("move(West)")
            e.line("move(North)")
            e.line("gt = b3_pk_se(1, gt, can_wat, is_r0)")
            e.line("go_n(12, 1, n)")
            e.line("b3_fix_mid(3, False, False, False)")
            e.line("move(South)")
            e.line("move(East)")
            e.line("V = [v0, v1, v2, v3, v4, v5, v6, -1, -1]")
            e.line("wl = [True, True, True, True, False]")
            e.line("m = ch[2]")
            e.line("LO_J = ch[3]")
            e.line("UP_J = ch[4]")
            e.line("JMOV = ch[5]")
            unpack_fj_tables(e, "fj")
            e.line("b3_cj_fix(4, LO_J[4], UP_J[4], m, V, wl)")
            worklist_sort(e, unroll_m=5, start_cur="4", has_mv0=False)
            e.line("return gt")
        e.blank()

        # 16x16 16-drone persistent worker
        with e.def_("b3_job16", "i, d, a"):
            e.line("n = get_world_size()")
            e.line("dat = a[0][i]")
            e.line("ops = dat[0]")
            e.line("acells = dat[1]")
            e.line("mids = dat[2]")
            e.line("jcs = dat[3]")
            e.line("wcells = dat[4]")
            e.line("sync_c = dat[5]")
            e.line("wd = a[1]")
            e.line("R = a[2]")
            e.line("can_wat = a[3]")
            e.line("cl0 = a[4]")
            cache_enums(e, [
                ("e_cac", "Entities.Cactus"),
                ("g_soil", "Grounds.Soil"),
                ("i_wat", "Items.Water"),
                ("i_ws", "Items.Weird_Substance"),
                ("i_cac", "Items.Cactus"),
            ])
            e.line("ds = DIRS")
            e.line("w0 = num_items(i_ws)")
            e.line("nops = len(ops)")
            e.line("x0 = ops[0][1]")
            e.line("y0 = ops[0][2]")
            e.line("fj = None")
            with e.if_("len(jcs) > 0"):
                build_fj_tables(e, "jcs[0]", include_ext=False, dest="fj")
            with e.if_("i in B3_JC_CFG"):
                e.line("bc = jcs[0][0][B3_JC_CFG[i][8]]")
                e.line("x0 = bc[0]")
                e.line("y0 = bc[1]")
            e.line("c_pre = 0")
            with e.for_("r", "range(R)"):
                with e.if_("r > 0 and i != 0"):
                    spin_wait(e, "num_items(i_cac) == c_pre")
                e.line("gt = 0.0")
                e.line("is_r0 = r == 0")
                e.line("did_jc = False")
                with e.if_("(cl0 or r > 0) and i in B3_JC_CFG"):
                    with e.if_("is_r0"):
                        e.line("go_n(x0, y0, n)")
                    e.line("gt = b3_jc_plant_sort(B3_JC_CFG[i], jcs[0], fj, n, gt, can_wat, is_r0)")
                    e.line("did_jc = True")
                with e.elif_("(cl0 or r > 0) and i == 12"):
                    with e.if_("is_r0"):
                        e.line("go_n(x0, y0, n)")
                    e.line("gt = b3_d12_run2(jcs[0], fj, mids[0], mids[1], n, gt, can_wat, is_r0)")
                    e.line("did_jc = True")
                with e.elif_("(cl0 or r > 0) and (i == 0 or i == 1)"):
                    with e.if_("is_r0"):
                        e.line("go_n(x0, y0, n)")
                    e.line("gt = b3_pk_se(1, gt, False, is_r0)")
                    e.line("op1 = ops[1]")
                    e.line("go_n(op1[1], op1[2], n)")
                    e.line("plant(e_cac)")
                    e.line("w = get_water()")
                    track_grow(e)
                    e.line("move(ds[ops[2][4][0]])")
                    _emit_remote_pair_plant(e, "North", "West")
                    e.line("plant(e_cac)")
                    e.line("w = get_water()")
                    track_grow(e, cap=0.18)
                    e.line("m3 = mids[3]")
                    e.line("b3_fix_mid(m3[2], m3[3], m3[4], m3[5])")
                    e.line("op3 = ops[3]")
                    e.line("go_n(op3[1], op3[2], n)")
                    e.line("gt = b3_pk_se(op3[3], gt, can_wat, is_r0)")
                    e.line("m0 = mids[0]")
                    e.line("go_n(m0[0], m0[1], n)")
                    e.line("b3_fix_mid(2, False, False, False)")
                    e.line("m1 = mids[1]")
                    with e.for_("md", "m1[6]"):
                        e.line("move(ds[md])")
                    e.line("b3_fix_mid(m1[2], m1[3], m1[4], m1[5])")
                    e.line("m2 = mids[2]")
                    with e.for_("md", "m2[6]"):
                        e.line("move(ds[md])")
                    e.line("b3_fix_mid(3, False, False, False)")
                    e.line("did_jc = True")
                with e.elif_("(cl0 or r > 0) and (i == 2 or i == 4 or i == 6)"):
                    with e.if_("is_r0"):
                        e.line("go_n(x0, y0, n)")
                    e.line("m0 = mids[0]")
                    with e.if_("ops[0][0] == 1"):
                        _emit_remote_pair_plant(e, "North", "West")
                        track_grow(e, dry_only=True)
                        e.line("gt = b3_pk_se(4, gt, can_wat, is_r0)")
                    with e.else_():
                        _emit_remote_pair_plant(e, "East", "South")
                        track_grow(e, dry_only=True)
                        e.line("gt = b3_pk_nw(4, gt, can_wat, is_r0)")
                    e.line("go_n(m0[0], m0[1], n)")
                    e.line("plant(e_cac)")
                    e.line("w = get_water()")
                    with e.if_("can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15))"):
                        e.line("use_item(i_wat)")
                        e.line("w = get_water()")
                    e.line("wc = w")
                    with e.if_("r >= 2 and num_items(i_wat) >= 12"):
                        with e.if_("wc > 0.45"):
                            e.line("wc = 0.45")
                    with e.elif_("r >= 2"):
                        with e.if_("wc > 0.25"):
                            e.line("wc = 0.25")
                    with e.elif_("wc > 0.15"):
                        e.line("wc = 0.15")
                    track_grow(e, w_var="wc")
                    e.line("b3_fix_mid(3, False, False, False)")
                    with e.if_("ops[0][0] == 1"):
                        _emit_mid_sweep(e, 4, "West", "North", end_mode=3)
                    with e.else_():
                        _emit_mid_sweep(e, 4, "East", "South", end_mode=3)
                    e.line("did_jc = True")
                with e.elif_("cl0 or r > 0"):
                    with e.for_("oi", "range(nops)"):
                        e.line("op = ops[oi]")
                        e.line("oc = op[0]")
                        with e.if_("oc == 0"):
                            with e.if_("oi > 0 or is_r0"):
                                e.line("mv = op[3]")
                                with e.if_("mv != None"):
                                    with e.for_("md", "mv"):
                                        e.line("move(ds[md])")
                                with e.else_():
                                    e.line("go_n(op[1], op[2], n)")
                            e.line("plant(e_cac)")
                            e.line("w = get_water()")
                            with e.if_("is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1"):
                                e.line("use_item(i_wat)")
                                e.line("w = get_water()")
                            with e.elif_("oi == nops - 1 and can_wat and w < 0.25 and num_items(i_wat) >= 3"):
                                e.line("use_item(i_wat)")
                                e.line("w = get_water()")
                            track_grow(e)
                        with e.else_():
                            with e.if_("oi > 0 or is_r0"):
                                e.line("mv = op[4]")
                                with e.if_("mv != None"):
                                    with e.for_("md", "mv"):
                                        e.line("move(ds[md])")
                                with e.else_():
                                    e.line("go_n(op[1], op[2], n)")
                            e.line("is_lw = oi == nops - 1")
                            with e.if_("oc == 1"):
                                e.line("gt = b3_pk_se(op[3], gt, is_lw and can_wat, is_r0)")
                            with e.else_():
                                e.line("gt = b3_pk_nw(op[3], gt, is_lw and can_wat, is_r0)")
                with e.else_():
                    e.line("t0_r0 = get_time()")
                    e.line("nac = len(acells)")
                    with e.for_("ci", "range(nac)"):
                        e.line("c = acells[ci]")
                        e.line("go_n(c[0], c[1], n)")
                        e.line("e = get_entity_type()")
                        with e.if_("e != e_cac"):
                            with e.if_("e != None"):
                                e.line("harvest()")
                            with e.if_("get_ground_type() != g_soil"):
                                e.line("till()")
                            e.line("plant(e_cac)")
                        e.line("w = get_water()")
                        with e.if_("can_wat"):
                            e.line("st = num_items(i_wat)")
                            with e.if_("i == 4 and ci < 3 and w < 0.72 and st >= 2"):
                                with e.while_("w < 0.72 and st >= 2"):
                                    e.line("use_item(i_wat)")
                                    e.line("w = get_water()")
                                    e.line("st -= 1")
                            with e.elif_("((i == 0 or i == 1) and ci >= 7 and w < 0.50 and st >= 2) or ((i == 2 or i == 4 or i == 6) and ci >= nac - 3 and w < 0.50 and st >= 2) or ((i == 3 or i == 5 or i == 8) and ci >= nac - 2 and w < 0.50 and st >= 2)"):
                                with e.while_("w < 0.50 and st >= 2"):
                                    e.line("use_item(i_wat)")
                                    e.line("w = get_water()")
                                    e.line("st -= 1")
                            with e.elif_("w < 0.12 and st >= 1"):
                                e.line("use_item(i_wat)")
                                e.line("w = get_water()")
                            with e.elif_("w < 0.25 and st > 18"):
                                e.line("use_item(i_wat)")
                                e.line("w = get_water()")
                        track_grow(e)
                    with e.if_("len(jcs) > 0 and not wd"):
                        spin_wait(e, "get_time() < t0_r0 + 0.85")
                with e.if_("not did_jc and len(mids) > 0"):
                    e.line("m0 = mids[0]")
                    e.line("go_n(m0[0], m0[1], n)")
                    with e.if_("(not is_r0) and (i == 3 or i == 5 or i == 7)"):
                        e.line("b3_fix_mid(3, False, False, False)")
                        with e.if_("ops[0][0] == 1"):
                            _emit_mid_sweep(e, 4, "West", "North", end_mode=None)
                        with e.else_():
                            _emit_mid_sweep(e, 4, "East", "South", end_mode=None)
                        e.line("m = mids[4]")
                        e.line("b3_fix_mid(m[2], m[3], m[4], m[5])")
                    with e.else_():
                        with e.if_("(not is_r0) and m0[2] and m0[3] and m0[4] and m0[5]"):
                            e.line("b3_fix_mid(3, False, False, False)")
                        with e.else_():
                            e.line("b3_fix_mid(m0[2], m0[3], m0[4], m0[5])")
                        e.line("lm = len(mids)")
                        with e.for_("km", "range(1, lm)"):
                            e.line("m = mids[km]")
                            with e.for_("md", "m[6]"):
                                e.line("move(ds[md])")
                            with e.if_("(not is_r0) and m[2] and m[3] and m[4] and m[5]"):
                                e.line("b3_fix_mid(3, False, False, False)")
                            with e.else_():
                                e.line("b3_fix_mid(m[2], m[3], m[4], m[5])")
                with e.if_("not did_jc"):
                    with e.if_("wd and len(jcs) > 0"):
                        spin_wait(e, "get_time() < t0_r0 + 0.85")
                    with e.for_("ch", "jcs"):
                        e.line("b3_cj_sort(ch, n)")
                with e.if_("wd and is_r0"):
                    with e.for_("c", "wcells"):
                        e.line("go_n(c[0], c[1], n)")
                        with e.if_("num_items(i_ws) >= 1 and get_entity_type() == e_cac"):
                            e.line("use_item(i_ws)")
                def _ws16() -> None:
                    with e.if_("wd and is_r0"):
                        e.line("ws_drop += 47")
                persistent_barrier(e, _ws16)
            e.line("return 0")
        e.blank()

        e.raw("""
        def cactus_round(weird, R):
        	global B3_LT_12
        	global B3_LT_16
        	d = drones()
        	n = get_world_size()
        	if n == 12 and d == 4:
        		pl12 = b3_get_plan12()
        		cl0 = get_time() - B3_LT_12 < 1.0
        		if not weird and num_unlocked(Unlocks.Mazes) == 1 and R == 1:
        			if num_unlocked(Unlocks.Cactus) == 2 and num_items(Items.Pumpkin) >= 4 * B3_CELLS_12 * 4 and num_items(Items.Weird_Substance) >= 60:
        				fan(b3_job12, 0, d, d, (pl12, (0, 2, 1, 0), cl0, True))
        			else:
        				fan(b3_job12, 0, d, d, (pl12, (0,), cl0, False))
        			if get_entity_type() != Entities.Cactus:
        				go_n(0, 0, n)
        			harvest()
        			B3_LT_12 = get_time()
        			return
        		if weird and num_unlocked(Unlocks.Mazes) == 2 and num_items(Items.Cactus) < 30000 and num_items(Items.Pumpkin) >= 3 * B3_CELLS_12 * 2 * lvl_mult(Unlocks.Cactus) and num_items(Items.Weird_Substance) >= 40:
        			fan(b3_job12, 0, d, d, (pl12, (2, 1, 0), cl0, False))
        			if get_entity_type() != Entities.Cactus:
        				go_n(0, 0, n)
        			harvest()
        			B3_LT_12 = get_time()
        			return
        		wmodes = []
        		wm0 = 0
        		if weird:
        			wm0 = 2
        		for _ in range(R):
        			wmodes.append(wm0)
        		fan(b3_job12, 0, d, d, (pl12, wmodes, cl0, False))
        		if get_entity_type() != Entities.Cactus:
        			go_n(0, 0, n)
        		harvest()
        		B3_LT_12 = get_time()
        		return
        	if n == 16 and d == 16:
        		pl16 = b3_get_plan16()
        		can_wat = num_unlocked(Unlocks.Cactus) >= 3
        		cl0 = num_unlocked(Unlocks.Cactus) >= 3 and (get_time() - B3_LT_16 < 2.0)
        		fan(b3_job16, 0, d, d, (pl16, weird, R, can_wat, cl0))
        		if get_entity_type() != Entities.Cactus:
        			go_n(0, 0, n)
        		harvest()
        		B3_LT_16 = get_time()
        		return
        """)
        e.blank()
