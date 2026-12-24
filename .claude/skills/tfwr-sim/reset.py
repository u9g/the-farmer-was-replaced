#!/usr/bin/env python3
"""Unified screening, status, and verification CLI for run_reset.py (Leaderboards.Fastest_Reset).

Encodes safe --fork-at/--until windows, STOCK_PRICE, TFWR_MAX_RUN_S, AST limit checks,
static undefined-name checks, all 14 regression canaries, TFWR_FAST=0 parity, chunked
--sync confirmation, and rarecheck.py (32k seeds) so nothing has to be remembered in prose.

Subcommands:
  reset.py status   [SCRIPT] [--seeds 8] [--seed 1]
      Print exact AST count/headroom, mean time, subsystem budget, and top tail stretches.
  reset.py screen   [--window full|early|mid|cactus12|cactus16|late] [--base run_reset.py]
                    [--seeds 64] [--seed S] [--stop-early [OPTS]] [--no-stop-early]
                    [--extra "..."] CAND [CAND ...]
      Screen candidate(s) paired against base using the exact safe checkpoint flags.
  reset.py canaries [SCRIPT] [--jobs N]
      Run all 14 regression canary seeds in parallel and report pass/fail per seed.
  reset.py verify   NEW.py [--base run_reset.py] [--seeds 512] [--seed 10000]
                    [--plain] [--parity-seeds 1,45] [--rare-seeds 32768] [--skip-rare]
      Full pre-push gate: static check -> AST <= 100,000 -> 14 canaries -> TFWR_FAST=0 parity
      -> chunked paired --sync confirmation -> rarecheck.py. Exits non-zero on any failure.
"""
import argparse
import ast
import builtins
import concurrent.futures
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import tomllib

signal.signal(signal.SIGPIPE, signal.SIG_DFL)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SIM_RS = os.path.join(HERE, "tfwr_sim.rs")
SIM_CMD = ["cargo", "+nightly", "-Zscript", SIM_RS]
AST_LIMIT = 100_000
MAX_RUNS_PER_CMD = 8192

# 14 regression canaries that caught real hangs/crashes on run_reset.py.
CANARIES = [
    (45, "carrot/seed hang"),
    (820, "hay/wood guard"),
    (1135, "drone-slot deadlock"),
    (2211, "12x12 pumpkin livelock"),
    (7042, "max_drones > width"),
    (7156, "cactus round-43 hang / dino Phase 3 death"),
    (7266, "e_pm_pf1 0-carrot measure() None"),
    (60232, "maze exit hang"),
    (70070, "snake measure() returning None"),
    (80033, "snake measure() returning None"),
    (80408, "early maze launch / worker treasure race"),
    (81934, "Phase 4 ch_h[t15] OOB at k < 16"),
    (140033, "sunflower-to-pumpkin chain hang"),
    (200066, "1-round cactus livelock"),
]

# Safe screening windows: avoids late/corrupt --fork-at checkpoints and stock-drain bias.
#   early:    never fork at trees=2; stock-priced at megafarm=1
#   mid:      megafarm=1 -> cactus=3 WITHOUT --crn (avoids +0.46s bias); never fork at expand=6
#   cactus12: pumpkins=5 -> megafarm=3 (never cactus=1 or cactus=2)
#   cactus16: expand=7 -> mazes=5 (never cactus=3/mazes=4/dinosaurs=*; use full for power-round handover)
#   late:     mazes=5 -> end, seed >= 100 (seed 17 hangs as fork artifact; DM_ST[4] adds fake 1.8s dm_want spike)
#   full:     un-forked whole runs with --sync
WINDOWS = {
    "full": {
        "flags": ["--sync"],
        "default_seed": 1,
        "max_run_s": "1250",
        "env": {},
        "desc": "whole runs with --sync",
    },
    "early": {
        "flags": ["--until", "megafarm=1", "--sync"],
        "default_seed": 1,
        "max_run_s": "560",
        "env": {"STOCK_PRICE": "water=0.24,carrot=0.015,wood=0.0023,hay=0.005,weird_substance=0.003"},
        "desc": "Start -> Megafarm 1, stock-priced with --sync",
    },
    "mid": {
        "flags": ["--fork-at", "megafarm=1", "--until", "cactus=3"],
        "default_seed": 1,
        "max_run_s": "900",
        "env": {},
        "desc": "Megafarm 1 -> Cactus 3 (no --crn; avoids +0.46s fork bias)",
    },
    "cactus12": {
        "flags": ["--fork-at", "pumpkins=5", "--until", "megafarm=3"],
        "default_seed": 1,
        "max_run_s": "900",
        "env": {},
        "desc": "Pumpkins 5 -> Megafarm 3 (12x12 cactus batch)",
    },
    "cactus16": {
        "flags": ["--fork-at", "expand=7", "--until", "mazes=5"],
        "default_seed": 1,
        "max_run_s": "1150",
        "env": {},
        "desc": "Expand 7 -> Mazes 5 (16x16 cactus batch; use full for power-round planting)",
    },
    "late": {
        "flags": ["--fork-at", "mazes=5", "--crn"],
        "default_seed": 100,
        "max_run_s": "1250",
        "env": {},
        "desc": "Mazes 5 -> Leaderboard (snakes + final maze, seed >= 100)",
    },
}

UNPORTED_BUILTINS = {"round", "simulate", "dig", "push", "place", "hover", "prospect_iron", "prospect_quartz"}
AST_RE = re.compile(r"AST\s+([\d,]+)\s*/\s*([\d,]+)")
SCORE_RE = re.compile(r"score\s+\S+\s+\((\d+\.\d+)s\)\s+=\s+mean of\s+(\d+)\s+runs?")
PAIR_RE = re.compile(r"^\s*([+-]\d+\.\d+)s ± (\d+\.\d+)s\s+\(faster on (\d+) of (\d+) seeds")
RUN_LINE_RE = re.compile(r"^run\s+(\d+):\s+(\d+\.\d+)s")


def load_tfwr_builtins():
    names = set(dir(builtins)) | {"True", "False", "None"}
    ruff_path = os.path.join(REPO, "ruff.toml")
    if os.path.exists(ruff_path):
        with open(ruff_path, "rb") as f:
            cfg = tomllib.load(f)
        names.update(cfg.get("builtins", []))
    return names - UNPORTED_BUILTINS


def static_check(path):
    """Parse with Python AST and flag undefined names or unported TFWR builtins."""
    with open(path, encoding="utf-8") as f:
        src = f.read()
    tree = ast.parse(src, filename=path)
    allowed = load_tfwr_builtins()

    # Collect module-level bindings (defs, assignments, imports, globals).
    mod_defined = set(allowed)

    def collect_targets(node, dst):
        if isinstance(node, ast.Name):
            dst.add(node.id)
        elif isinstance(node, (ast.Tuple, ast.List)):
            for e in node.elts:
                collect_targets(e, dst)
        elif isinstance(node, ast.Starred):
            collect_targets(node.value, dst)

    def collect_scope_defs(body, dst, globals_out=None):
        for st in body:
            if isinstance(st, ast.FunctionDef):
                dst.add(st.name)
            elif isinstance(st, ast.Assign):
                for t in st.targets:
                    collect_targets(t, dst)
            elif isinstance(st, ast.AugAssign):
                collect_targets(st.target, dst)
            elif isinstance(st, ast.AnnAssign):
                collect_targets(st.target, dst)
            elif isinstance(st, ast.For):
                collect_targets(st.target, dst)
                collect_scope_defs(st.body, dst, globals_out)
                collect_scope_defs(st.orelse, dst, globals_out)
            elif isinstance(st, (ast.If, ast.While)):
                collect_scope_defs(st.body, dst, globals_out)
                collect_scope_defs(st.orelse, dst, globals_out)
            elif isinstance(st, ast.Global) and globals_out is not None:
                globals_out.update(st.names)
            elif isinstance(st, (ast.Import, ast.ImportFrom)):
                for a in st.names:
                    dst.add(a.asname or a.name.split(".")[0])

    collect_scope_defs(tree.body, mod_defined)
    # Any `global X` assigned inside a function also defines a module-level name.
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            gs = set()
            loc = set()
            collect_scope_defs(node.body, loc, gs)
            mod_defined.update(gs & loc)

    errors = []

    def check_expr(node, env):
        if node is None:
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in UNPORTED_BUILTINS and node.id not in env:
                errors.append((node.lineno, f"unported/unavailable builtin `{node.id}`"))
            elif node.id not in env:
                errors.append((node.lineno, f"undefined name `{node.id}`"))
        elif isinstance(node, ast.ListComp) or isinstance(node, ast.SetComp) or isinstance(node, ast.GeneratorExp):
            cur = set(env)
            for g in node.generators:
                check_expr(g.iter, cur)
                collect_targets(g.target, cur)
                for cond in g.ifs:
                    check_expr(cond, cur)
            check_expr(node.elt, cur)
        elif isinstance(node, ast.DictComp):
            cur = set(env)
            for g in node.generators:
                check_expr(g.iter, cur)
                collect_targets(g.target, cur)
                for cond in g.ifs:
                    check_expr(cond, cur)
            check_expr(node.key, cur)
            check_expr(node.value, cur)
        elif isinstance(node, ast.Lambda):
            cur = set(env)
            for a in node.args.args + node.args.posonlyargs + node.args.kwonlyargs:
                cur.add(a.arg)
            if node.args.vararg:
                cur.add(node.args.vararg.arg)
            if node.args.kwarg:
                cur.add(node.args.kwarg.arg)
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                check_expr(d, env)
            check_expr(node.body, cur)
        else:
            for ch in ast.iter_child_nodes(node):
                check_expr(ch, env)

    def check_body(stmts, env):
        for st in stmts:
            if isinstance(st, ast.FunctionDef):
                for d in st.args.defaults + [d for d in st.args.kw_defaults if d is not None]:
                    check_expr(d, env)
                fn_env = set(env)
                for a in st.args.args + st.args.posonlyargs + st.args.kwonlyargs:
                    fn_env.add(a.arg)
                if st.args.vararg:
                    fn_env.add(st.args.vararg.arg)
                if st.args.kwarg:
                    fn_env.add(st.args.kwarg.arg)
                collect_scope_defs(st.body, fn_env)
                check_body(st.body, fn_env)
            elif isinstance(st, ast.For):
                check_expr(st.iter, env)
                check_body(st.body, env)
                check_body(st.orelse, env)
            elif isinstance(st, (ast.If, ast.While)):
                check_expr(st.test, env)
                check_body(st.body, env)
                check_body(st.orelse, env)
            else:
                for ch in ast.iter_child_nodes(st):
                    check_expr(ch, env)

    check_body(tree.body, mod_defined)
    return errors


def run_sim(scripts, flags, env_extra=None, stream=False):
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    cmd = SIM_CMD + list(scripts) + ["--leaderboard", "fastest_reset"] + list(flags)
    if stream:
        return subprocess.run(cmd, env=env)
    return subprocess.run(cmd, env=env, capture_output=True, text=True)


def run_one_canary(script, seed, max_run_s="1250"):
    pr = run_sim(
        [script],
        ["--seed", str(seed), "--seeds", "1", "--jobs", "1", "--quiet"],
        env_extra={"TFWR_MAX_RUN_S": max_run_s},
    )
    out = pr.stdout + "\n" + pr.stderr
    m = SCORE_RE.search(out)
    failed = pr.returncode != 0 or "FAILED" in out or "ERROR:" in out or m is None
    t = float(m.group(1)) if m else None
    err = ""
    if failed:
        for ln in out.splitlines():
            if any(k in ln for k in ("ERROR:", "FAILED", "timed out", "limit", "exceed")):
                err = ln.strip()
                break
        if not err:
            err = f"exit={pr.returncode}"
    return seed, not failed, t, err


def cmd_canaries(args):
    script = args.script
    jobs = args.jobs or min(os.cpu_count() or 4, len(CANARIES))
    print(f"Canaries ({len(CANARIES)} seeds) on {script} (jobs={jobs}):")
    ok_all = True
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(run_one_canary, script, s): (s, why) for s, why in CANARIES}
        for fut in concurrent.futures.as_completed(futs):
            s, ok, t, err = fut.result()
            results.append((s, ok, t, err, dict(CANARIES)[s]))
    order = {s: i for i, (s, _) in enumerate(CANARIES)}
    results.sort(key=lambda r: order[r[0]])
    for s, ok, t, err, why in results:
        if ok:
            print(f"  PASS  seed {s:<7d} {t:7.2f}s  ({why})")
        else:
            ok_all = False
            print(f"  FAIL  seed {s:<7d} {err}  ({why})")
    passed = sum(1 for r in results if r[1])
    print(f"Canaries: {passed}/{len(CANARIES)} passed")
    return 0 if ok_all else 1


def cmd_status(args):
    with tempfile.NamedTemporaryFile(prefix="reset_unl_", suffix=".tsv", delete=False) as tf:
        unl_path = tf.name
    try:
        pr = run_sim(
            [args.script],
            ["--seed", str(args.seed), "--seeds", str(args.seeds), "--sync", "--profile", "--audit", "--quiet"],
            env_extra={"UNLOCK_TSV": unl_path},
        )
        out = pr.stdout + "\n" + pr.stderr
        if pr.returncode != 0:
            print(out, file=sys.stderr)
            return pr.returncode

        ast_m = AST_RE.search(out)
        if ast_m:
            n_ast = int(ast_m.group(1).replace(",", ""))
            lim = int(ast_m.group(2).replace(",", ""))
            headroom = lim - n_ast
            note = "  [TIGHT: run cov_report.py to reclaim AST before adding code]" if headroom < 200 else ""
            print(f"AST: {n_ast:,} / {lim:,} (headroom: {headroom:,}){note}")

        # Print profile header + exclusive macro subsystem wall-time budget.
        lines = out.splitlines()
        for i, ln in enumerate(lines):
            if ln.startswith("Profile of ") or ln.startswith("  move "):
                print(ln)
            elif ln.startswith("Exclusive Macro Subsystem"):
                print()
                for sub in lines[i : i + 12]:
                    if not sub.strip():
                        break
                    print(sub)
                break

        # Top variance / tail stretches via unlock_dist.py.
        if os.path.exists(unl_path) and os.path.getsize(unl_path) > 0:
            print()
            ud = subprocess.run(
                [sys.executable, os.path.join(HERE, "unlock_dist.py"), unl_path],
                capture_output=True,
                text=True,
            )
            ulines = ud.stdout.splitlines()
            if ulines:
                print(ulines[0])
                print(ulines[1])
                body = [l for l in ulines[2:] if not l.startswith("sum tail3sd")]
                # Sort by var% descending, show top 10
                def var_key(line):
                    parts = line.split()
                    try:
                        return -float(parts[-2].rstrip("%"))
                    except (IndexError, ValueError):
                        return 0.0
                for l in sorted(body, key=var_key)[:10]:
                    print(l)
    finally:
        if os.path.exists(unl_path):
            os.remove(unl_path)
    return 0


def cmd_screen(args):
    w = WINDOWS[args.window]
    seed = args.seed if args.seed is not None else w["default_seed"]
    if args.window == "late" and seed < 100:
        print("warning: --window late should use --seed >= 100 (seed 17 hangs as a fork artifact)", file=sys.stderr)
    scripts = [args.base] + args.candidates
    total_runs = len(scripts) * args.seeds
    if total_runs > 10_000:
        print(
            f"warning: {len(scripts)} scripts x {args.seeds} seeds = {total_runs} runs (>10,000 may OOM; split candidates)",
            file=sys.stderr,
        )
    flags = list(w["flags"]) + ["--seed", str(seed), "--seeds", str(args.seeds), "--brief", "--quiet"]
    if not args.no_stop_early:
        if args.stop_early:
            flags.append(f"--stop-early={args.stop_early}")
        else:
            flags.append("--stop-early")
    if args.extra:
        flags.extend(args.extra.split())
    env = dict(w["env"])
    env.setdefault("TFWR_MAX_RUN_S", w["max_run_s"])
    print(f"Window `{args.window}` ({w['desc']}), seed {seed} x {args.seeds}:", flush=True)
    pr = run_sim(scripts, flags, env_extra=env, stream=True)
    return pr.returncode


def check_parity(script, seeds):
    print(f"Parity check (fast vs TFWR_FAST=0) on seeds {seeds}:")
    ok_all = True
    for s in seeds:
        a = run_sim(
            [script],
            ["--seed", str(s), "--seeds", "1", "--jobs", "1", "--quiet"],
            env_extra={"TFWR_RUN_CACHE": "0", "TFWR_MAX_RUN_S": "1250"},
        )
        b = run_sim(
            [script],
            ["--seed", str(s), "--seeds", "1", "--jobs", "1", "--quiet"],
            env_extra={"TFWR_FAST": "0", "TFWR_RUN_CACHE": "0", "TFWR_MAX_RUN_S": "1250"},
        )
        if a.returncode != 0 or b.returncode != 0 or a.stdout != b.stdout:
            ok_all = False
            print(f"  FAIL  seed {s}: fast rc={a.returncode}, ref rc={b.returncode}, stdout_match={a.stdout == b.stdout}")
            if a.stdout != b.stdout:
                ma = SCORE_RE.search(a.stdout)
                mb = SCORE_RE.search(b.stdout)
                print(f"        fast={ma.group(1) if ma else 'ERR'} ref={mb.group(1) if mb else 'ERR'}")
        else:
            ma = SCORE_RE.search(a.stdout)
            print(f"  PASS  seed {s} ({ma.group(1) if ma else '?'}s bit-exact)")
    return ok_all


def run_paired_confirm(base, cand, seed0, n_seeds, plain=False):
    mode = "plain" if plain else "--sync"
    chunk_seeds = max(1, MAX_RUNS_PER_CMD // 2)
    print(f"Paired confirmation ({n_seeds} fresh {mode} seeds from {seed0}):")
    diffs = []
    base_times = []
    cand_times = []
    cur = seed0
    rem = n_seeds
    while rem > 0:
        k = min(rem, chunk_seeds)
        flags = ["--seed", str(cur), "--seeds", str(k), "--quiet"]
        if not plain:
            flags.append("--sync")
        pr = run_sim([base, cand], flags, env_extra={"LB_ALL_RUNS": "1", "TFWR_MAX_RUN_S": "1250"})
        out = pr.stdout + "\n" + pr.stderr
        if pr.returncode != 0 or "FAILED" in out or "ERROR:" in out:
            print(out, file=sys.stderr)
            return False
        # Parse per-seed run times printed by LB_ALL_RUNS=1 (grouped per script in order).
        # Format: "Leaderboards.fastest_reset with <script>" followed by "  run times: ..." or per-script blocks.
        # Also print the chunk's paired summary line directly for visibility.
        blocks = re.findall(r"run times:\s+([0-9.\s]+)", out)
        if len(blocks) == 2:
            bt = [float(x) for x in blocks[0].split()]
            ct = [float(x) for x in blocks[1].split()]
            if len(bt) == k and len(ct) == k:
                base_times.extend(bt)
                cand_times.extend(ct)
                diffs.extend(c - b for b, c in zip(bt, ct))
        for ln in out.splitlines():
            if PAIR_RE.match(ln) or "score " in ln:
                print("  " + ln.strip())
        cur += k
        rem -= k

    if len(diffs) == n_seeds and n_seeds > 1:
        mb = sum(base_times) / n_seeds
        mc = sum(cand_times) / n_seeds
        md = sum(diffs) / n_seeds
        var = sum((x - md) ** 2 for x in diffs) / (n_seeds - 1)
        se = math.sqrt(var / n_seeds)
        z = md / se if se > 0 else 0.0
        faster = sum(1 for x in diffs if x < 0)
        slower = sum(1 for x in diffs if x > 0)
        same = n_seeds - faster - slower
        print(
            f"  TOTAL ({n_seeds} {mode} seeds): base {mb:.3f}s -> new {mc:.3f}s  "
            f"delta {md:+.4f}s ± {se:.4f}s (z={z:+.2f}, faster {faster}, slower {slower}, same {same})"
        )
    return True


def cmd_verify(args):
    new_py = args.script
    base_py = args.base

    print(f"=== 1/6 Static check ({new_py}) ===")
    errs = static_check(new_py)
    if errs:
        for ln, msg in errs[:20]:
            print(f"  L{ln}: {msg}", file=sys.stderr)
        print(f"FAIL: {len(errs)} static error(s)", file=sys.stderr)
        return 1
    print("  PASS (syntax + no undefined names or unported builtins)")

    print(f"=== 2/6 Exact AST budget ({new_py}) ===")
    pr = run_sim([new_py], ["--seed", "1", "--seeds", "1", "--jobs", "1", "--audit", "--quiet"], env_extra={"TFWR_MAX_RUN_S": "1250"})
    out = pr.stdout + "\n" + pr.stderr
    ast_m = AST_RE.search(out)
    if pr.returncode != 0 or "FAILED" in out or "ERROR:" in out or not ast_m:
        print(out, file=sys.stderr)
        return 1
    n_ast = int(ast_m.group(1).replace(",", ""))
    lim = int(ast_m.group(2).replace(",", ""))
    if n_ast > lim:
        print(f"  FAIL: AST {n_ast:,} exceeds limit {lim:,}", file=sys.stderr)
        return 1
    print(f"  PASS: AST {n_ast:,} / {lim:,} (headroom: {lim - n_ast:,})")

    print(f"=== 3/6 Canary seeds ({len(CANARIES)}) ===")
    if cmd_canaries(argparse.Namespace(script=new_py, jobs=args.jobs)) != 0:
        return 1

    print("=== 4/6 TFWR_FAST=0 parity ===")
    parity_seeds = [int(x) for x in args.parity_seeds.split(",") if x.strip()]
    if parity_seeds and not check_parity(new_py, parity_seeds):
        return 1

    if args.seeds > 0:
        print("=== 5/6 Paired confirmation ===")
        if not run_paired_confirm(base_py, new_py, args.seed, args.seeds, plain=args.plain):
            return 1
    else:
        print("=== 5/6 Paired confirmation (skipped: --seeds 0) ===")

    if not args.skip_rare:
        print(f"=== 6/6 Rare-crash check (rarecheck.py, {args.rare_seeds} seeds) ===")
        rc = subprocess.run(
            [sys.executable, os.path.join(HERE, "rarecheck.py"), base_py, new_py, "--seeds", str(args.rare_seeds)]
            + (["--plain"] if args.plain else [])
        )
        if rc.returncode != 0:
            return rc.returncode
    else:
        print("=== 6/6 Rare-crash check (skipped: --skip-rare) ===")

    print("ALL VERIFICATION GATES PASSED")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_st = sub.add_parser("status", help="AST headroom, subsystem profile, and top variance stretches")
    p_st.add_argument("script", nargs="?", default="run_reset.py")
    p_st.add_argument("--seeds", type=int, default=8)
    p_st.add_argument("--seed", type=int, default=1)
    p_st.set_defaults(fn=cmd_status)

    p_sc = sub.add_parser("screen", help="Screen candidate(s) against base in a safe window")
    p_sc.add_argument("candidates", nargs="+")
    p_sc.add_argument("--window", choices=list(WINDOWS), default="full")
    p_sc.add_argument("--base", default="run_reset.py")
    p_sc.add_argument("--seeds", type=int, default=64)
    p_sc.add_argument("--seed", type=int, default=None)
    p_sc.add_argument("--stop-early", default="", help="Optional --stop-early params, e.g. min=0.05,same=0")
    p_sc.add_argument("--no-stop-early", action="store_true")
    p_sc.add_argument("--extra", default="", help="Extra flags passed verbatim to tfwr_sim.rs")
    p_sc.set_defaults(fn=cmd_screen)

    p_ca = sub.add_parser("canaries", help="Run all 14 regression canary seeds")
    p_ca.add_argument("script", nargs="?", default="run_reset.py")
    p_ca.add_argument("--jobs", type=int, default=None)
    p_ca.set_defaults(fn=cmd_canaries)

    p_vf = sub.add_parser("verify", help="Full pre-push verification gate")
    p_vf.add_argument("script", help="Candidate script to verify")
    p_vf.add_argument("--base", default="run_reset.py")
    p_vf.add_argument("--seeds", type=int, default=512, help="Fresh paired confirmation seeds (0 to skip)")
    p_vf.add_argument("--seed", type=int, default=10000, help="Starting seed for paired confirmation")
    p_vf.add_argument("--plain", action="store_true", help="Use plain RNG instead of --sync")
    p_vf.add_argument("--parity-seeds", default="1,45", help="Comma-separated seeds for TFWR_FAST=0 parity")
    p_vf.add_argument("--rare-seeds", type=int, default=32768)
    p_vf.add_argument("--skip-rare", action="store_true")
    p_vf.add_argument("--jobs", type=int, default=None)
    p_vf.set_defaults(fn=cmd_verify)

    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
