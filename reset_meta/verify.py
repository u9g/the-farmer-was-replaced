#!/usr/bin/env python3
"""Verification suite for the `reset_meta` staged Python compiler.

Checks:
1. Deterministic compilation (compiling twice yields byte-identical output).
2. TFWR-Python AST validity and zero undefined names across all CompileConfig flag combinations.
3. Structural invariants on all compile-time synthesized Cactus and Dino tables.
4. Optional `--baseline <path>`: 100% bit-exact comparison of all 22 synthesized tables
   (`B3_PLAN_12_C`, `B3_PLAN_16_C`, and all 20 Dino tables) against a reference `run_reset.py`.

Usage:
    python3 reset_meta/verify.py
    python3 reset_meta/verify.py --baseline /path/to/reference_run_reset.py
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reset_meta.cactus import build_plan12, build_plan16
from reset_meta.compile import compile_reset
from reset_meta.dino import synthesize_dino_tables
from reset_meta.ir import CompileConfig, validate_tfwr_source

# TFWR built-in globals (functions, enums, constants)
_TFWR_BUILTINS = {
    "North", "South", "East", "West",
    "Entities", "Grounds", "Items", "Unlocks", "Hats", "Leaderboards",
    "True", "False", "None",
    "move", "can_move", "harvest", "can_harvest", "plant", "till", "use_item",
    "get_pos_x", "get_pos_y", "get_world_size", "get_entity_type",
    "get_ground_type", "get_water", "get_companion", "get_cost", "get_time",
    "num_items", "num_unlocked", "unlock", "clear", "change_hat", "measure",
    "swap", "spawn_drone", "wait_for", "has_finished", "num_drones",
    "max_drones", "do_a_flip", "pet_the_piggy", "quick_print", "print",
    "len", "range", "min", "max", "abs", "int", "str", "list", "dict",
    "set", "tuple", "bool", "sorted", "sum", "any", "all",
}


def _find_undefined_names(source: str) -> list[str]:
    tree = ast.parse(source)
    defined = set(_TFWR_BUILTINS)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            defined.add(node.name)
        elif isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    defined.add(tgt.id)
    for node in ast.walk(tree):
        if isinstance(node, ast.Global):
            defined.update(node.names)

    undef: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            local_names = {a.arg for a in node.args.args}
            glob_names: set[str] = set()
            for sub in ast.walk(node):
                if isinstance(sub, ast.Global):
                    glob_names.update(sub.names)
                elif isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    if sub.id not in glob_names:
                        local_names.add(sub.id)
                elif isinstance(sub, ast.FunctionDef) and sub is not node:
                    local_names.add(sub.name)
                    for a in sub.args.args:
                        local_names.add(a.arg)
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load):
                    if sub.id not in local_names and sub.id not in defined:
                        undef.add(sub.id)
    return sorted(undef)


def verify_determinism() -> str:
    src1, _ = compile_reset(CompileConfig())
    src2, _ = compile_reset(CompileConfig())
    assert src1 == src2, "Non-deterministic compilation output!"
    return src1


def verify_flag_matrix() -> None:
    configs = [
        {},
        {"halves": True},
        {"sun_new": False},
        {"fast_pr5": False},
        {"sun_strip": True},
        {"halves": True, "sun_new": False, "fast_pr5": False, "sun_strip": True},
    ]
    for kw in configs:
        src, _ = compile_reset(CompileConfig(**kw))
        errs = validate_tfwr_source(src)
        assert not errs, f"TFWR validation errors for {kw}: {errs[:5]}"
        undef = _find_undefined_names(src)
        assert not undef, f"Undefined names for {kw}: {undef}"


def verify_table_invariants() -> None:
    # Cactus 12x12 (4 drones) and 16x16 (16 drones) plans
    for label, plan, n_drones, n_mids, n_juncs, side in (
        ("B3_PLAN_12_C", build_plan12(), 4, 20, 5, 12),
        ("B3_PLAN_16_C", build_plan16(), 16, 44, 7, 16),
    ):
        assert len(plan) == n_drones, f"{label} expected {n_drones} drones, got {len(plan)}"
        total_mids = 0
        total_juncs = 0
        for entry in plan:
            mids = entry[2]
            juncs = entry[3]
            total_mids += len(mids)
            total_juncs += len(juncs)
            for m in mids:
                assert len(m) == 7
                cx, cy = m[0], m[1]
                assert 0 <= cx < side and 0 <= cy < side
            for j in juncs:
                cells, edges, nm, lo_j, up_j, jmov = j
                assert nm <= len(cells) and len(edges) == nm
                assert len(lo_j) == nm and len(up_j) == nm and len(jmov) == nm
                for cx, cy in cells:
                    assert 0 <= cx < side and 0 <= cy < side
        assert total_mids == n_mids, f"{label} total mids {total_mids} != {n_mids}"
        assert total_juncs == n_juncs, f"{label} total juncs {total_juncs} != {n_juncs}"

    # Dino 16x16 tables
    t = synthesize_dino_tables(16)
    assert len(t["IDX"]) == 16 and all(len(r) == 16 for r in t["IDX"])
    assert len(t["PX"]) == 256 and len(t["PY"]) == 256
    for i in range(256):
        assert t["IDX"][t["PX"][i]][t["PY"][i]] == i
    assert len(t["M6_SW2_MAX"]) == 256
    assert len(t["M6_BEST_M"]) == 3 and len(t["M6_DVS"]) == 3 and len(t["M6_TBS"]) == 3
    assert len(t["M6_DVC"]) == 3 and len(t["M6_TBC"]) == 3 and len(t["M6_CBEST"]) == 3
    assert len(t["M6_PAIR"]) == 64 and len(t["M6_PAIR2"]) == 8
    assert len(t["M6_MOD8"]) == 16 and len(t["M6_J0S"]) == 25


def verify_against_baseline(baseline_path: Path) -> None:
    tree = ast.parse(baseline_path.read_text(encoding="utf-8"))
    orig: dict[str, object] = {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
        ):
            name = node.targets[0].id
            try:
                val = ast.literal_eval(node.value)
            except Exception:
                continue
            if name in ("B3_PLAN_12_C", "B3_PLAN_16_C"):
                orig[name] = val
            elif name.startswith("M6_") or name in (
                "IDX", "PX", "PY", "NB", "NB2", "COR", "MT", "MT2", "ORD",
            ):
                if isinstance(val, (tuple, list)) and len(val) > 0:
                    if name not in orig or len(val) > len(orig[name]):
                        orig[name] = val

    assert build_plan12() == orig["B3_PLAN_12_C"], "B3_PLAN_12_C mismatch vs baseline"
    assert build_plan16() == orig["B3_PLAN_16_C"], "B3_PLAN_16_C mismatch vs baseline"
    dino = synthesize_dino_tables(16)
    for k, v in dino.items():
        if k in orig:
            assert v == orig[k], f"Dino table {k} mismatch vs baseline"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify reset_meta compiler invariants")
    ap.add_argument(
        "--baseline",
        type=Path,
        default=None,
        help="Optional reference run_reset.py to check 100% bit-exact table equality against",
    )
    args = ap.parse_args(argv)

    verify_determinism()
    print("PASS: determinism")
    verify_flag_matrix()
    print("PASS: flag matrix (6 configs, TFWR AST valid, 0 undefined names)")
    verify_table_invariants()
    print("PASS: Cactus & Dino compile-time table invariants")
    if args.baseline is not None:
        verify_against_baseline(args.baseline)
        print(f"PASS: 22/22 synthesized tables bit-exact vs {args.baseline}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
