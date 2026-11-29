"""Core staged Python metaprogramming IR, lowering macros, and validator for TFWR.

TFWR executes Python in a custom AST interpreter where:
  - Actions (move, harvest, plant, till, swap, use_item, unlock, spawn_drone) cost 200 ticks.
  - Sensors, arithmetic, variable reads, attribute lookups, and control-flow ops cost ~1 tick.
  - Local and global variable reads have the same cost, while attribute lookups (`Entities.X`)
    and dict/tuple-key lookups add extra ticks in inner loops.
  - Simulator-skippable busy waits must take the form `while <cond>: pass`.
  - No list/dict comprehensions, f-strings, `round()`, `enumerate()`, `lambda`, or `class`.

This module separates *what* optimization primitive is used from *how* it lowers into
TFWR-optimal flat Python, and tracks every primitive expansion for introspection (`--primitives`).
"""

from __future__ import annotations

import ast
import contextlib
from dataclasses import dataclass, field
from typing import Any, Callable, Iterator, Sequence


# ---------------------------------------------------------------------------
# Compile-time configuration (dead-branch / feature-flag folding)
# ---------------------------------------------------------------------------

@dataclass
class CompileConfig:
    """Compile-time flags that fold dead legacy paths out of the emitted script."""

    sun_new: bool = True         # Use power_round2 instead of legacy sun_plant_job/sun_cut_job
    sun_strip: bool = False      # Legacy 2-column sunflower strip inside mixed_cell
    fast_pr5: bool = True        # Use estimated pre-cut offset in power_round2
    halves: bool = False         # Legacy 2-halves-only tail in dino play()
    merge_mf: bool = True        # Merge consecutive Megafarm gold goals in one maze
    weird_early: bool = True     # Pre-make weird substance during last cactus round before maze
    emit_comments: bool = True   # Include concise primitive comments in emitted run_reset.py


# ---------------------------------------------------------------------------
# Primitive usage telemetry (--primitives)
# ---------------------------------------------------------------------------

@dataclass
class PrimitiveRecord:
    subsystem: str
    category: str
    name: str
    detail: str
    lines: int


class PrimitiveRegistry:
    """Tracks every meta-primitive invocation and how many TFWR lines it expands into."""

    def __init__(self) -> None:
        self.records: list[PrimitiveRecord] = []

    def add(self, subsystem: str, category: str, name: str, detail: str, lines: int) -> None:
        self.records.append(PrimitiveRecord(subsystem, category, name, detail, lines))

    def summary_rows(self) -> list[tuple[str, str, int, int, list[str]]]:
        """Group by (category, name) -> (category, name, sites, total_lines, subsystems)."""
        grouped: dict[tuple[str, str], dict[str, Any]] = {}
        for r in self.records:
            key = (r.category, r.name)
            if key not in grouped:
                grouped[key] = {"sites": 0, "lines": 0, "subs": []}
            g = grouped[key]
            g["sites"] += 1
            g["lines"] += r.lines
            if r.subsystem not in g["subs"]:
                g["subs"].append(r.subsystem)
        rows = [
            (cat, name, g["sites"], g["lines"], g["subs"])
            for (cat, name), g in grouped.items()
        ]
        rows.sort(key=lambda x: (-x[3], x[0], x[1]))
        return rows

    def format_report(self) -> str:
        rows = self.summary_rows()
        lines = [
            f"{'Category':<18} {'Primitive':<26} {'Sites':>5} {'Emitted L':>9}  Subsystems",
            "-" * 82,
        ]
        total_sites = 0
        total_lines = 0
        for cat, name, sites, emitted, subs in rows:
            total_sites += sites
            total_lines += emitted
            lines.append(
                f"{cat:<18} {name:<26} {sites:>5} {emitted:>9}  {', '.join(subs)}"
            )
        lines.append("-" * 82)
        lines.append(f"{'TOTAL':<45} {total_sites:>5} {total_lines:>9}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Staged Python Code Emitter
# ---------------------------------------------------------------------------

class Emitter:
    """Tab-indented TFWR Python code builder with scoped blocks and primitive tracking."""

    def __init__(self, config: CompileConfig | None = None) -> None:
        self.config = config or CompileConfig()
        self.registry = PrimitiveRegistry()
        self._lines: list[str] = []
        self._indent: int = 0
        self._subsystem: str = "core"

    @property
    def line_count(self) -> int:
        return len(self._lines)

    @contextlib.contextmanager
    def subsystem(self, name: str) -> Iterator[None]:
        prev = self._subsystem
        self._subsystem = name
        try:
            yield
        finally:
            self._subsystem = prev

    @contextlib.contextmanager
    def primitive(self, category: str, name: str, detail: str = "") -> Iterator[None]:
        start = len(self._lines)
        try:
            yield
        finally:
            self.registry.add(self._subsystem, category, name, detail, len(self._lines) - start)

    def line(self, text: str = "") -> None:
        if text == "":
            self._lines.append("")
        else:
            self._lines.append(("\t" * self._indent) + text)

    def blank(self, count: int = 1) -> None:
        for _ in range(count):
            self._lines.append("")

    def comment(self, text: str) -> None:
        if self.config.emit_comments:
            self.line("# " + text)

    def section(self, title: str) -> None:
        self.blank(1)
        bar = "-" * max(4, 92 - len(title))
        self.line(f"# ---- {title} {bar}")
        self.blank(1)

    def raw(self, block: str) -> None:
        """Emit a dedented multi-line raw TFWR Python block at the current indent."""
        raw_lines = block.strip("\n").splitlines()
        if not raw_lines:
            return
        # Find minimum non-empty leading tabs (or 4-space indents)
        norm: list[str] = []
        for ln in raw_lines:
            if not ln.strip():
                norm.append("")
                continue
            # Convert leading 4-space runs to tabs if any
            stripped_sp = ln.lstrip(" ")
            n_sp = len(ln) - len(stripped_sp)
            if n_sp and not ln.startswith("\t"):
                ln = ("\t" * (n_sp // 4)) + stripped_sp
            norm.append(ln)
        min_tabs = min((len(ln) - len(ln.lstrip("\t")) for ln in norm if ln), default=0)
        prefix = "\t" * self._indent
        for ln in norm:
            if not ln:
                self._lines.append("")
            else:
                self._lines.append(prefix + ln[min_tabs:])

    @contextlib.contextmanager
    def block(self, header: str) -> Iterator[None]:
        self.line(header)
        self._indent += 1
        try:
            yield
        finally:
            self._indent -= 1

    def def_(self, name: str, params: str = "") -> contextlib.AbstractContextManager[None]:
        return self.block(f"def {name}({params}):")

    def if_(self, cond: str) -> contextlib.AbstractContextManager[None]:
        return self.block(f"if {cond}:")

    def elif_(self, cond: str) -> contextlib.AbstractContextManager[None]:
        return self.block(f"elif {cond}:")

    def else_(self) -> contextlib.AbstractContextManager[None]:
        return self.block("else:")

    def while_(self, cond: str) -> contextlib.AbstractContextManager[None]:
        return self.block(f"while {cond}:")

    def for_(self, var: str, iterable: str) -> contextlib.AbstractContextManager[None]:
        return self.block(f"for {var} in {iterable}:")

    def build(self) -> str:
        return "\n".join(self._lines) + "\n"


# ---------------------------------------------------------------------------
# Symmetry / Polarity Descriptors (@mirror primitive)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DirMirror:
    """Directional symmetry mapping (e.g., SE <-> NW cactus band mirrors)."""

    name: str
    forward_a: str   # Primary high/forward swap direction (SE: East, NW: North)
    forward_b: str   # Primary low/step direction (SE: South, NW: West)
    back_a: str      # Opposite of forward_a (SE: West, NW: South)
    back_b: str      # Opposite of forward_b (SE: North, NW: East)


MIRROR_SE = DirMirror("SE", forward_a="East", forward_b="South", back_a="West", back_b="North")
MIRROR_NW = DirMirror("NW", forward_a="North", forward_b="West", back_a="South", back_b="East")


@dataclass(frozen=True)
class Polarity:
    """High/Low value-order symmetry for cactus junction online planting."""

    name: str
    d_towards_inner: str   # Direction of the extreme-valued side (hi: d_hi, lo: d_lo)
    d_towards_outer: str   # Opposite direction (hi: d_lo, lo: d_hi)
    # Comparison operators:
    #   better_outer(a, b): True when `a` belongs further toward d_out/d_outer than `b`
    #   worse_inner(a, b):  True when `a` belongs further toward d_inner than `b`
    gt_outer: str          # hi: ">", lo: "<"
    lt_inner: str          # hi: "<", lo: ">"
    le_inner: str          # hi: "<=", lo: ">="
    # Thresholds for online push routing (0..9 cactus values)
    t_out_first: str       # hi: "<= 4", lo: ">= 5"
    t_in_first: str        # hi: ">= 5", lo: "<= 4"
    t_push_f: str          # hi: "<= 3", lo: ">= 6"
    t_push_g: str          # hi: "<= 2", lo: ">= 7"
    last_water_cond: str   # Final cell watering condition


POLARITY_HI = Polarity(
    name="hi",
    d_towards_inner="d_hi",
    d_towards_outer="d_lo",
    gt_outer=">",
    lt_inner="<",
    le_inner="<=",
    t_out_first="<= 4",
    t_in_first=">= 5",
    t_push_f="<= 3",
    t_push_g="<= 2",
    last_water_cond="can_wat and w < 0.25 and num_items(i_wat) >= 3",
)

POLARITY_LO = Polarity(
    name="lo",
    d_towards_inner="d_lo",
    d_towards_outer="d_hi",
    gt_outer="<",
    lt_inner=">",
    le_inner=">=",
    t_out_first=">= 5",
    t_in_first="<= 4",
    t_push_f=">= 6",
    t_push_g=">= 7",
    last_water_cond=(
        "can_wat and ((w < 0.25 and num_items(i_wat) >= 3) "
        "or (w < 0.55 and num_items(i_wat) >= 15))"
    ),
)


# ---------------------------------------------------------------------------
# Compact Compile-Time Literal Serializer
# ---------------------------------------------------------------------------

def compact_literal(obj: Any) -> str:
    """Serialize Python ints/bools/strings/None/tuples/lists with zero extra whitespace."""
    if obj is None or isinstance(obj, (bool, int, float)):
        return repr(obj)
    if isinstance(obj, str):
        return repr(obj)
    if isinstance(obj, tuple):
        if len(obj) == 0:
            return "()"
        if len(obj) == 1:
            return f"({compact_literal(obj[0])},)"
        return "(" + ",".join(compact_literal(x) for x in obj) + ")"
    if isinstance(obj, list):
        return "[" + ",".join(compact_literal(x) for x in obj) + "]"
    raise TypeError(f"Unsupported baked literal type: {type(obj).__name__}")


def bake_const(e: Emitter, name: str, value: Any, detail: str = "") -> None:
    """Primitive: bake an offline-computed Python table into a zero-cost TFWR tuple literal."""
    with e.primitive("compile_time_table", "bake_const", detail or name):
        e.line(f"{name} = {compact_literal(value)}")


# ---------------------------------------------------------------------------
# Cross-Cutting TFWR VM Lowering Primitives
# ---------------------------------------------------------------------------

def cache_enums(e: Emitter, pairs: Sequence[tuple[str, str]]) -> None:
    """Primitive: hoist enum/attribute lookups (`Entities.X`) out of hot loops (saves 1 tick/op)."""
    with e.primitive("vm_lowering", "cache_enums", f"{len(pairs)} attrs"):
        for var, expr in pairs:
            e.line(f"{var} = {expr}")


def swap_vars(e: Emitter, a: str, b: str, tmp: str = "tmp") -> None:
    """Primitive: 3-statement temp swap (avoids tuple allocation in TFWR VM)."""
    with e.primitive("vm_lowering", "swap_vars", f"{a}<->{b}"):
        e.line(f"{tmp} = {a}")
        e.line(f"{a} = {b}")
        e.line(f"{b} = {tmp}")


def spin_wait(e: Emitter, cond: str) -> None:
    """Primitive: simulator-skippable busy wait (`while <cond>: pass`)."""
    with e.primitive("vm_lowering", "spin_wait", cond):
        with e.while_(cond):
            e.line("pass")


def goal_check(
    e: Emitter,
    on_done: Callable[[], None] | None = None,
    dest_var: str | None = None,
    fallback_mode: str = "index",
    u0_var: str = "u0",
) -> None:
    """Primitive: specialized 1-item / 2-item / N-item goal satisfaction check.

    Avoids dict iteration on every column/pass (90%+ of unlocks depend on 1 or 2 items).
    If `dest_var` is given, assigns a boolean to `dest_var`; otherwise executes `on_done()`.
    """
    with e.primitive("vm_lowering", "goal_check", f"dest={dest_var or 'inline'}"):
        if dest_var is not None:
            with e.if_("gn == 1"):
                e.line(f"{dest_var} = num_items(g0) >= v0")
            with e.elif_("gn == 2"):
                e.line(f"{dest_var} = num_items(g0) >= v0 and num_items(g1) >= v1")
            with e.else_():
                if fallback_mode == "lacking":
                    e.line(f"{dest_var} = lacking({u0_var}) == None")
                elif fallback_mode == "dict":
                    e.line(f"{dest_var} = True")
                    with e.for_("it", "goal"):
                        with e.if_("num_items(it) < goal[it]"):
                            e.line(f"{dest_var} = False")
                else:
                    e.line(f"{dest_var} = True")
                    with e.for_("q", "range(gn)"):
                        with e.if_("num_items(gi[q]) < gv[q]"):
                            e.line(f"{dest_var} = False")
        else:
            assert on_done is not None
            with e.if_("gn == 1"):
                with e.if_("num_items(g0) >= v0"):
                    on_done()
            with e.elif_("gn == 2"):
                with e.if_("num_items(g0) >= v0 and num_items(g1) >= v1"):
                    on_done()
            with e.else_():
                e.line("done = True")
                with e.for_("q", "range(gn)"):
                    with e.if_("num_items(gi[q]) < gv[q]"):
                        e.line("done = False")
                with e.if_("done"):
                    on_done()


def unpack_goal(e: Emitter, goal_expr: str = "goal", init_g1: bool = False) -> None:
    """Primitive: hoist goal dict keys/values into parallel lists + g0/v0/g1/v1 scalars."""
    with e.primitive("vm_lowering", "unpack_goal", goal_expr):
        e.line("gi = []")
        e.line("gv = []")
        with e.for_("it", goal_expr):
            e.line("gi.append(it)")
            e.line(f"gv.append({goal_expr}[it])")
        e.line("gn = len(gi)")
        e.line("g0 = gi[0]")
        e.line("v0 = gv[0]")
        if init_g1:
            e.line("g1 = None")
            e.line("v1 = 0")
        with e.if_("gn == 2"):
            e.line("g1 = gi[1]")
            e.line("v1 = gv[1]")


def track_grow(
    e: Emitter,
    w_var: str = "w",
    gt_var: str = "gt",
    cap: float | None = None,
    dry_only: bool = False,
) -> None:
    """Primitive: update cactus growth-floor deadline `gt = max(gt, now + 1/(1+3.8*w) + 0.03)`."""
    with e.primitive("domain_policy", "track_grow", f"dry={dry_only},cap={cap}"):
        if dry_only:
            e.line("t = get_time() + 1.03")
        else:
            wv = w_var
            if cap is not None:
                e.line(f"wc = {w_var}")
                with e.if_(f"wc > {cap}"):
                    e.line(f"wc = {cap}")
                wv = "wc"
            e.line(f"t = get_time() + 1.0 / (1.0 + 3.8 * {wv}) + 0.03")
        with e.if_(f"t > {gt_var}"):
            e.line(f"{gt_var} = t")


def local_sort_cell(
    e: Emitter,
    center: str,
    lows: Sequence[tuple[str, str]],
    highs: Sequence[tuple[str, str]],
    tmp: str = "tmp",
    invert: bool = False,
) -> None:
    """Primitive: in-place cactus compare-and-swap settling loop around a single cell.

    `lows`  are `(var_name, swap_dir)` pairs that must be <= center (or >= if `invert`).
    `highs` are `(var_name, swap_dir)` pairs that must be >= center (or <= if `invert`).
    Supports 0, 1, or 2 entries in each group and optional guard expressions `(var, dir, guard)`.
    """
    gt = "<" if invert else ">"
    lt = ">" if invert else "<"
    le = ">=" if invert else "<="
    with e.primitive("domain_policy", "local_sort_cell", f"{len(lows)}L/{len(highs)}H"):
        with e.while_("True"):
            if len(lows) == 1:
                lv, ld = lows[0][0], lows[0][1]
                guard = lows[0][2] + " and " if len(lows[0]) > 2 else ""
                with e.if_(f"{guard}{lv} {gt} {center}"):
                    e.line(f"swap({ld})")
                    swap_vars(e, lv, center, tmp)
                    e.line("continue")
            elif len(lows) == 2:
                lv0, ld0 = lows[0][0], lows[0][1]
                lv1, ld1 = lows[1][0], lows[1][1]
                with e.if_(f"{lv0} {gt} {lv1}"):
                    with e.if_(f"{lv0} {gt} {center}"):
                        e.line(f"swap({ld0})")
                        swap_vars(e, center, lv0, tmp)
                        e.line("continue")
                with e.elif_(f"{lv1} {gt} {center}"):
                    e.line(f"swap({ld1})")
                    swap_vars(e, center, lv1, tmp)
                    e.line("continue")
            if len(highs) == 1:
                hv, hd = highs[0][0], highs[0][1]
                with e.if_(f"{hv} {lt} {center}"):
                    e.line(f"swap({hd})")
                    swap_vars(e, center, hv, tmp)
                    e.line("continue")
            elif len(highs) == 2:
                hv0, hd0 = highs[0][0], highs[0][1]
                hv1, hd1 = highs[1][0], highs[1][1]
                with e.if_(f"{hv0} {le} {hv1}"):
                    with e.if_(f"{hv0} {lt} {center}"):
                        e.line(f"swap({hd0})")
                        swap_vars(e, hv0, center, tmp)
                        e.line("continue")
                with e.elif_(f"{hv1} {lt} {center}"):
                    e.line(f"swap({hd1})")
                    swap_vars(e, hv1, center, tmp)
                    e.line("continue")
            e.line("break")


def emit_worklist_fix_body(e: Emitter, m_expr: str = "m") -> None:
    """Inner known-V compare-and-swap settle loop for a cactus junction cell `best`."""
    with e.primitive("vm_lowering", "worklist_fix_body", f"m={m_expr}"):
        for var, arr in [
            ("lj0", "L0"), ("lj1", "L1"), ("dl0", "LD0"), ("dl1", "LD1"), ("nl", "NL"),
            ("uj0", "U0"), ("uj1", "U1"), ("du0", "UD0"), ("du1", "UD1"), ("nu", "NU"),
        ]:
            e.line(f"{var} = {arr}[best]")
        e.line("h = V[best]")
        with e.while_("True"):
            # Lower neighbors (must be <= h)
            with e.if_("nl == 1"):
                e.line("z0 = V[lj0]")
                with e.if_("z0 > h"):
                    e.line("swap(dl0)")
                    e.line("V[best] = z0")
                    e.line("V[lj0] = h")
                    e.line("h = z0")
                    with e.if_(f"lj0 < {m_expr}"):
                        e.line("wl[lj0] = True")
                    e.line("continue")
            with e.else_():
                e.line("z0 = V[lj0]")
                e.line("z1 = V[lj1]")
                with e.if_("z0 >= z1"):
                    with e.if_("z0 > h"):
                        e.line("swap(dl0)")
                        e.line("V[best] = z0")
                        e.line("V[lj0] = h")
                        e.line("h = z0")
                        with e.if_(f"lj0 < {m_expr}"):
                            e.line("wl[lj0] = True")
                        e.line("continue")
                with e.elif_("z1 > h"):
                    e.line("swap(dl1)")
                    e.line("V[best] = z1")
                    e.line("V[lj1] = h")
                    e.line("h = z1")
                    with e.if_(f"lj1 < {m_expr}"):
                        e.line("wl[lj1] = True")
                    e.line("continue")
            # Upper neighbors (must be >= h)
            with e.if_("nu == 1"):
                e.line("v0 = V[uj0]")
                with e.if_("v0 < h"):
                    e.line("swap(du0)")
                    e.line("V[best] = v0")
                    e.line("V[uj0] = h")
                    e.line("h = v0")
                    with e.if_(f"uj0 < {m_expr}"):
                        e.line("wl[uj0] = True")
                    e.line("continue")
            with e.else_():
                e.line("v0 = V[uj0]")
                e.line("v1 = V[uj1]")
                with e.if_("v0 <= v1"):
                    with e.if_("v0 < h"):
                        e.line("swap(du0)")
                        e.line("V[best] = v0")
                        e.line("V[uj0] = h")
                        e.line("h = v0")
                        with e.if_(f"uj0 < {m_expr}"):
                            e.line("wl[uj0] = True")
                        e.line("continue")
                with e.elif_("v1 < h"):
                    e.line("swap(du1)")
                    e.line("V[best] = v1")
                    e.line("V[uj1] = h")
                    e.line("h = v1")
                    with e.if_(f"uj1 < {m_expr}"):
                        e.line("wl[uj1] = True")
                    e.line("continue")
            e.line("break")


def worklist_sort(
    e: Emitter,
    unroll_m: int | None = None,
    start_cur: str = "cur",
    has_mv0: bool = False,
    ext_cond: str | None = None,
    wdir_hysteresis: bool = False,
) -> None:
    """Primitive: flat known-V cactus junction worklist solver.

    When `unroll_m` is set (5 or 6), promotes `L0[0..m-1]..U1[0..m-1]` into scalar
    locals (`l00..u15`) and unrolls the nearest-violated-cell scan.
    Otherwise emits a dynamic loop with optional directional sweep hysteresis (`wdir`).
    """
    tag = f"unroll_m={unroll_m}" if unroll_m is not None else "dynamic"
    with e.primitive("vm_lowering", "worklist_sort", tag):
        if unroll_m is not None:
            for prefix, arr in [("l0", "L0"), ("l1", "L1"), ("u0", "U0"), ("u1", "U1")]:
                lhs = ", ".join(f"{prefix}{k}" for k in range(unroll_m))
                rhs = ", ".join(f"{arr}[{k}]" for k in range(unroll_m))
                e.line(f"{lhs} = {rhs}")
            e.line(f"cur = {start_cur}")
        if wdir_hysteresis:
            e.line("wdir = -1")
        with e.while_("True"):
            e.line("best = -1")
            e.line("bd = 999")
            e.line("row_l = JLEN[cur]")
            if unroll_m is not None:
                for k in range(unroll_m):
                    if k == 0:
                        with e.if_("wl[0]"):
                            if has_mv0:
                                e.line("dd = row_l[0]")
                                with e.if_("mv0"):
                                    e.line("dd += 50")
                                e.line("h = V[0]")
                                with e.if_(
                                    "mv0 or V[l00] > h or V[l10] > h "
                                    "or V[u00] < h or V[u10] < h"
                                ):
                                    e.line("bd = dd")
                                    e.line("best = 0")
                                with e.else_():
                                    e.line("wl[0] = False")
                            else:
                                e.line("h = V[0]")
                                with e.if_(
                                    "V[l00] > h or V[l10] > h or V[u00] < h or V[u10] < h"
                                ):
                                    e.line("bd = row_l[0]")
                                    e.line("best = 0")
                                with e.else_():
                                    e.line("wl[0] = False")
                    else:
                        with e.if_(f"wl[{k}] and row_l[{k}] < bd"):
                            e.line(f"h = V[{k}]")
                            with e.if_(
                                f"V[l0{k}] > h or V[l1{k}] > h "
                                f"or V[u0{k}] < h or V[u1{k}] < h"
                            ):
                                e.line(f"bd = row_l[{k}]")
                                e.line(f"best = {k}")
                            with e.else_():
                                e.line(f"wl[{k}] = False")
            else:
                with e.for_("k", "range(m)"):
                    with e.if_("wl[k]"):
                        e.line("h = V[k]")
                        with e.if_(
                            "V[L0[k]] > h or V[L1[k]] > h or V[U0[k]] < h or V[U1[k]] < h"
                        ):
                            e.line("dd = row_l[k]")
                            if wdir_hysteresis:
                                with e.if_("wdir == 1"):
                                    with e.if_("k < cur"):
                                        e.line("dd += 20")
                                with e.else_():
                                    with e.if_("k > cur"):
                                        e.line("dd += 20")
                            with e.if_("dd < bd"):
                                e.line("bd = dd")
                                e.line("best = k")
                        with e.else_():
                            e.line("wl[k] = False")
            with e.if_("best < 0"):
                e.line("break")
            if wdir_hysteresis:
                with e.if_("best > cur"):
                    e.line("wdir = 1")
                with e.elif_("best < cur"):
                    e.line("wdir = -1")
            e.line("wl[best] = False")
            if has_mv0:
                with e.if_("best == 0"):
                    e.line("mv0 = False")
            with e.for_("md", "JMOV[cur][best]"):
                e.line("move(ds[md])")
            e.line("cur = best")
            if ext_cond is not None:
                with e.if_(ext_cond):
                    e.line("b3_cj_fix(best, LO_J[best], UP_J[best], m, V, wl)")
                with e.else_():
                    emit_worklist_fix_body(e)
            else:
                emit_worklist_fix_body(e)


def unpack_fj_tables(e: Emitter, src: str = "fj", include_ext: bool = False) -> None:
    """Primitive: unpack flat junction SoA table tuple into local references."""
    with e.primitive("vm_lowering", "unpack_fj_tables", src):
        names = ["L0", "L1", "LD0", "LD1", "NL", "U0", "U1", "UD0", "UD1", "NU", "JLEN"]
        if include_ext:
            names.append("EXT")
        for idx, nm in enumerate(names):
            e.line(f"{nm} = {src}[{idx}]")


def build_fj_tables(e: Emitter, ch_expr: str, include_ext: bool = False, dest: str = "fj") -> None:
    """Primitive: lower junction edge lists `(LO_J, UP_J, JMOV)` into flat SoA arrays."""
    with e.primitive("vm_lowering", "build_fj_tables", dest):
        e.line(f"m = {ch_expr}[2]")
        e.line(f"LO_J = {ch_expr}[3]")
        e.line(f"UP_J = {ch_expr}[4]")
        e.line(f"JMOV = {ch_expr}[5]")
        cols = ["L0", "L1", "LD0", "LD1", "NL", "U0", "U1", "UD0", "UD1", "NU", "JLEN"]
        if include_ext:
            cols.append("EXT")
        for c in cols:
            e.line(f"{c} = []")
        with e.for_("k", "range(m)"):
            e.line("lo = LO_J[k]")
            e.line("up = UP_J[k]")
            e.line("nl = len(lo)")
            e.line("nu = len(up)")
            e.line("NL.append(nl)")
            e.line("L0.append(lo[0][1])")
            e.line("LD0.append(ds[lo[0][0]])")
            with e.if_("nl > 1"):
                e.line("L1.append(lo[1][1])")
                e.line("LD1.append(ds[lo[1][0]])")
            with e.else_():
                e.line("L1.append(lo[0][1])")
                e.line("LD1.append(ds[lo[0][0]])")
            e.line("NU.append(nu)")
            e.line("U0.append(up[0][1])")
            e.line("UD0.append(ds[up[0][0]])")
            with e.if_("nu > 1"):
                e.line("U1.append(up[1][1])")
                e.line("UD1.append(ds[up[1][0]])")
            with e.else_():
                e.line("U1.append(up[0][1])")
                e.line("UD1.append(ds[up[0][0]])")
            if include_ext:
                e.line("EXT.append(L0[k] >= m or L1[k] >= m or U0[k] >= m or U1[k] >= m)")
            e.line("rw = []")
            e.line("rm = JMOV[k]")
            with e.for_("j", "range(m)"):
                e.line("rw.append(len(rm[j]))")
            e.line("JLEN.append(rw)")
        tup = "(" + ", ".join(cols) + ")"
        if dest.endswith(".append"):
            e.line(f"{dest}({tup})")
        else:
            e.line(f"{dest} = {tup}")


def persistent_barrier(
    e: Emitter,
    ws_extra_lines: Callable[[], None],
    on_d0_after_harvest: Callable[[], None] | None = None,
) -> None:
    """Primitive: multi-round persistent drone harvest/replant synchronization barrier.

    Workers signal readiness by consuming 2 weird_substance items after `gt`;
    drone 0 waits for the exact total drop (`ws_drop`), harvests, and resets `w0`.
    """
    with e.primitive("concurrency", "persistent_barrier", "ws_drop_sync"):
        with e.if_("r < R - 1"):
            with e.if_("i == 0"):
                e.line("go_n(x0, y0, n)")
                spin_wait(e, "get_time() < gt")
                e.line("ws_drop = 2 * (d - 1)")
                ws_extra_lines()
                spin_wait(e, "num_items(i_ws) > w0 - ws_drop")
                spin_wait(e, "not can_harvest()")
                e.line("harvest()")
                if on_d0_after_harvest is not None:
                    on_d0_after_harvest()
                e.line("w0 = num_items(i_ws)")
            with e.else_():
                with e.if_("get_time() < gt - 0.03"):
                    e.line("go_n(x0, y0, n)")
                    spin_wait(e, "get_time() < gt")
                    e.line("c_pre = num_items(i_cac)")
                    e.line("use_item(i_ws)")
                    e.line("use_item(i_ws)")
                with e.else_():
                    spin_wait(e, "get_time() < gt")
                    e.line("c_pre = num_items(i_cac)")
                    with e.if_("get_entity_type() != e_cac"):
                        e.line("go_n(sync_c[0], sync_c[1], n)")
                    e.line("use_item(i_ws)")
                    e.line("use_item(i_ws)")
                    e.line("go_n(x0, y0, n)")
        with e.else_():
            spin_wait(e, "get_time() < gt")


def grid_block_bounds(e: Emitter, d_var: str = "d", by_var: str = "by") -> None:
    """Primitive: factorize `d` into near-square `gx x gy` blocks and compute drone `i`'s bounds."""
    with e.primitive("topology", "grid_block_bounds", f"{d_var} -> gx*gy"):
        e.line("gy = 1")
        with e.while_(f"(gy + 1) * (gy + 1) <= {d_var}"):
            e.line("gy += 1")
        with e.while_(f"{d_var} % gy != 0"):
            e.line("gy -= 1")
        e.line(f"gx = {d_var} // gy")
        e.line("bx = i % gx")
        e.line(f"{by_var} = i // gx")
        e.line("x0 = bx * w // gx")
        e.line("x1 = (bx + 1) * w // gx")
        e.line(f"y0 = {by_var} * n // gy")
        e.line(f"y1 = ({by_var} + 1) * n // gy")


def tree_lca_walk(
    e: Emitter,
    src_var: str,
    dst_var: str,
    pd_expr: str = "MZ_PD",
    dp_expr: str = "MZ_DP",
    suffix: str = "_w",
    mode: str = "interrupt_own",
    cur_var: str = "cur",
    target_t: str = "t",
    exclude_t: str | None = None,
) -> None:
    """Primitive: spanning-tree Lowest Common Ancestor walk between two maze cells.

    Modes:
      - 'move_only': walk directly without polling measure() (landmark routing)
      - 'interrupt_own': abort early if `measure()` is None or lands in `own_t` (sets `pref_t`)
      - 'interrupt_t': abort early if `measure() != target_t` (sets `aborted`, `abt_t`)
    """
    with e.primitive("topology", "tree_lca_walk", mode):
        a = f"a{suffix}"
        b = f"b{suffix}"
        da = f"da{suffix}"
        db = f"db{suffix}"
        up = f"up{suffix}"
        dn = f"dn{suffix}"
        k = f"k{suffix}"
        pd = f"pd{suffix}"
        dp = f"dp{suffix}"
        e.line(f"{pd} = {pd_expr}")
        e.line(f"{dp} = {dp_expr}")
        e.line(f"{a} = {src_var}")
        e.line(f"{b} = {dst_var}")
        e.line(f"{da} = {dp}[{a}]")
        e.line(f"{db} = {dp}[{b}]")
        e.line(f"{up} = []")
        e.line(f"{dn} = []")
        with e.while_(f"{da} > {db}"):
            e.line(f"{k} = {pd}[{a}]")
            e.line(f"{up}.append({k})")
            e.line(f"{a} -= dd[{k}]")
            e.line(f"{da} -= 1")
        with e.while_(f"{db} > {da}"):
            e.line(f"{k} = {pd}[{b}]")
            e.line(f"{dn}.append({k})")
            e.line(f"{b} -= dd[{k}]")
            e.line(f"{db} -= 1")
        with e.while_(f"{a} != {b}"):
            e.line(f"{k} = {pd}[{a}]")
            e.line(f"{up}.append({k})")
            e.line(f"{a} -= dd[{k}]")
            e.line(f"{k} = {pd}[{b}]")
            e.line(f"{dn}.append({k})")
            e.line(f"{b} -= dd[{k}]")
        if mode == "move_only":
            with e.for_(k, up):
                e.line(f"move(rdirs[{k}])")
            with e.for_(f"i{suffix}", f"range(len({dn}) - 1, -1, -1)"):
                e.line(f"move(dirs[{dn}[i{suffix}]])")
        elif mode == "interrupt_own":
            abt = f"abt{suffix}"
            tw = f"t{suffix}"
            own_cond = f"{tw} != {exclude_t} and {tw} in own_t" if exclude_t else f"{tw} in own_t"
            e.line(f"{abt} = False")
            with e.for_(k, up):
                e.line(f"move(rdirs[{k}])")
                e.line(f"{cur_var} -= dd[{k}]")
                e.line(f"{tw} = measure()")
                with e.if_(f"{tw} == None"):
                    e.line(f"{abt} = True")
                    e.line("break")
                with e.if_(own_cond):
                    e.line(f"pref_t = {tw}")
                    e.line(f"{abt} = True")
                    e.line("break")
            with e.if_(f"not {abt}"):
                with e.for_(f"i{suffix}", f"range(len({dn}) - 1, -1, -1)"):
                    e.line(f"{k} = {dn}[i{suffix}]")
                    e.line(f"move(dirs[{k}])")
                    e.line(f"{cur_var} += dd[{k}]")
                    e.line(f"{tw} = measure()")
                    with e.if_(f"{tw} == None"):
                        e.line("break")
                    with e.if_(own_cond):
                        e.line(f"pref_t = {tw}")
                        e.line("break")
        elif mode == "interrupt_t":
            e.line(f"x = {cur_var}")
            e.line("step = 0")
            with e.for_(k, up):
                with e.if_("step > 0"):
                    e.line("t2 = measure()")
                    with e.if_(f"t2 != {target_t}"):
                        e.line("aborted = True")
                        e.line("abt_t = t2")
                        e.line("break")
                e.line(f"move(rdirs[{k}])")
                e.line(f"x -= dd[{k}]")
                e.line("step += 1")
            with e.if_("not aborted"):
                with e.for_(f"i{suffix}", f"range(len({dn}) - 1, -1, -1)"):
                    with e.if_("step > 0"):
                        e.line("t2 = measure()")
                        with e.if_(f"t2 != {target_t}"):
                            e.line("aborted = True")
                            e.line("abt_t = t2")
                            e.line("break")
                    e.line(f"{k} = {dn}[i{suffix}]")
                    e.line(f"move(dirs[{k}])")
                    e.line(f"x += dd[{k}]")
                    e.line("step += 1")
            e.line(f"{cur_var} = x")
        else:
            raise ValueError(f"Unknown tree_lca_walk mode: {mode}")


def chk_md_wait(e: Emitter, has_deadline: bool = True, return_on_split: bool = True) -> None:
    """Primitive: maze wait loop that wakes early on Megafarm unlock/drone-count split."""
    with e.primitive("concurrency", "chk_md_wait", f"deadline={has_deadline}"):
        dl = " and get_time() < deadline" if has_deadline else ""
        with e.if_("chk_md"):
            with e.if_("buy_md"):
                spin_wait(e, f"measure() == lt_p{dl} and num_items(Items.Gold) < MZ_BUY")
                if return_on_split:
                    with e.if_("num_items(Items.Gold) >= MZ_BUY"):
                        e.line("unlock(Unlocks.Megafarm)")
                        e.line("MZ_CUR = cur")
                        e.line("return 3")
            with e.else_():
                spin_wait(e, f"measure() == lt_p{dl} and max_drones() <= MZ_MD")
                if return_on_split:
                    with e.if_("max_drones() > MZ_MD"):
                        e.line("MZ_CUR = cur")
                        e.line("return 3")
        with e.else_():
            spin_wait(e, f"measure() == lt_p{dl}")


def probe_maze_cell(e: Emitter, cell_var: str, on_hit: Callable[[], None]) -> None:
    """Primitive: probe known-closed walls of `cell_var` for newly opened maze shortcuts."""
    with e.primitive("domain_policy", "probe_maze_cell", cell_var):
        with e.if_(f"not ({cell_var} in prb)"):
            with e.if_(f"mz_try({cell_var})"):
                on_hit()
        with e.else_():
            e.line(f"_prc = prb[{cell_var}]")
            with e.if_("_prc != None"):
                with e.for_("_d", "_prc"):
                    with e.if_("can_move(_d)"):
                        with e.if_(f"mz_try({cell_var})"):
                            on_hit()
                        e.line("break")


# ---------------------------------------------------------------------------
# TFWR Static Syntax & Subset Validator
# ---------------------------------------------------------------------------

FORBIDDEN_NODES = (
    ast.JoinedStr,        # f-strings
    ast.FormattedValue,
    ast.ListComp,
    ast.SetComp,
    ast.DictComp,
    ast.GeneratorExp,
    ast.Lambda,
    ast.Yield,
    ast.YieldFrom,
    ast.With,
    ast.AsyncWith,
    ast.AsyncFor,
    ast.AsyncFunctionDef,
    ast.Try,
    ast.ClassDef,
    ast.Match,
    ast.NamedExpr,
)

FORBIDDEN_BUILTINS = {"round", "enumerate", "zip", "sorted", "reversed", "map", "filter", "any", "all", "sum"}


def validate_tfwr_source(source: str) -> list[str]:
    """Verify emitted source parses cleanly and stays strictly within TFWR's Python subset."""
    errors: list[str] = []
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"SyntaxError at line {exc.lineno}: {exc.msg}"]
    for node in ast.walk(tree):
        if isinstance(node, FORBIDDEN_NODES):
            errors.append(
                f"Line {getattr(node, 'lineno', '?')}: forbidden TFWR syntax {type(node).__name__}"
            )
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_BUILTINS:
                errors.append(
                    f"Line {node.lineno}: forbidden TFWR builtin call '{node.func.id}()'"
                )
    return errors
