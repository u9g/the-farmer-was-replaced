#!/usr/bin/env python3
"""CLI compiler for the Fastest Reset staged Python meta-language -> `run_reset.py`.

Usage:
    python3 reset_meta/compile.py                     # Compile -> run_reset.py
    python3 reset_meta/compile.py --check             # Verify run_reset.py matches compiled output
    python3 reset_meta/compile.py --primitives        # Print optimization/lowering primitive inventory
    python3 reset_meta/compile.py --stats             # Compare source vs emitted size
    python3 reset_meta/compile.py --flag halves=True  # Override CompileConfig feature flags
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reset_meta.cactus import emit_cactus
from reset_meta.dino import emit_dino
from reset_meta.ir import CompileConfig, Emitter, validate_tfwr_source
from reset_meta.maze import emit_maze
from reset_meta.mixed import emit_mixed
from reset_meta.opening import emit_opening
from reset_meta.planner import emit_planner
from reset_meta.power import emit_power
from reset_meta.pumpkin import emit_pumpkin


def compile_reset(config: CompileConfig | None = None) -> tuple[str, Emitter]:
    """Compile all staged subsystems into a single flat TFWR-Python script."""
    e = Emitter(config or CompileConfig())
    emit_opening(e)
    emit_mixed(e)
    emit_power(e)
    emit_pumpkin(e)
    emit_cactus(e)
    emit_maze(e)
    emit_dino(e)
    emit_planner(e)
    source = e.build()
    errors = validate_tfwr_source(source)
    if errors:
        raise RuntimeError(
            "TFWR syntax validation failed:\n" + "\n".join(errors[:20])
        )
    return source, e


def _parse_bool(val: str) -> bool:
    low = val.strip().lower()
    if low in ("1", "true", "yes", "on"):
        return True
    if low in ("0", "false", "no", "off"):
        return False
    raise argparse.ArgumentTypeError(f"Expected bool value, got {val!r}")


def _build_config(flags: list[str]) -> CompileConfig:
    cfg = CompileConfig()
    valid = {f: getattr(cfg, f) for f in cfg.__dataclass_fields__}
    for item in flags:
        if "=" not in item:
            raise SystemExit(f"Invalid --flag {item!r}: expected name=value")
        k, v = item.split("=", 1)
        k = k.strip()
        if k not in valid:
            raise SystemExit(f"Unknown flag {k!r}. Valid: {', '.join(sorted(valid))}")
        setattr(cfg, k, _parse_bool(v))
    return cfg


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compile reset_meta -> run_reset.py")
    ap.add_argument(
        "--out",
        type=Path,
        default=ROOT / "run_reset.py",
        help="Output TFWR script path (default: run_reset.py)",
    )
    ap.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if --out differs from freshly compiled output (does not write)",
    )
    ap.add_argument(
        "--primitives",
        action="store_true",
        help="Print summary of every optimization/lowering primitive and its emitted line count",
    )
    ap.add_argument(
        "--stats",
        action="store_true",
        help="Print line/byte counts of meta sources vs compiled output",
    )
    ap.add_argument(
        "--flag",
        action="append",
        default=[],
        help="Override CompileConfig boolean flag, e.g. --flag halves=True",
    )
    args = ap.parse_args(argv)

    cfg = _build_config(args.flag)
    source, emitter = compile_reset(cfg)

    if args.primitives:
        print(emitter.registry.format_report())
        print()

    if args.stats:
        meta_dir = Path(__file__).resolve().parent
        meta_files = sorted(p for p in meta_dir.glob("*.py") if p.name != "__init__.py")
        src_lines = sum(len(p.read_text().splitlines()) for p in meta_files)
        src_bytes = sum(p.stat().st_size for p in meta_files)
        out_lines = len(source.splitlines())
        out_bytes = len(source.encode("utf-8"))
        print(f"Meta sources ({len(meta_files)} files): {src_lines:6d} lines, {src_bytes:7d} bytes")
        print(f"Compiled TFWR output:     {out_lines:6d} lines, {out_bytes:7d} bytes")
        print(f"Expansion ratio:          {out_lines / src_lines:.2f}x lines, {out_bytes / src_bytes:.2f}x bytes")
        print()

    if args.check:
        if not args.out.exists():
            print(f"FAIL: {args.out} does not exist", file=sys.stderr)
            return 1
        existing = args.out.read_text()
        if existing != source:
            print(f"FAIL: {args.out} is out of date with reset_meta/", file=sys.stderr)
            return 1
        print(f"OK: {args.out} matches reset_meta/ ({len(source.splitlines())} lines, TFWR AST valid)")
        return 0

    args.out.write_text(source)
    print(f"Compiled {args.out} ({len(source.splitlines())} lines, {len(source)} bytes, TFWR AST valid)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
