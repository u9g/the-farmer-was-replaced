#!/usr/bin/env python3
"""Unified analysis, screening, and verification CLI for run_reset.py."""
import argparse
import ast
import builtins
import collections
import concurrent.futures
import math
import os
import re
import signal
import statistics as st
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

WINDOWS = {
    "full": {"flags": ["--sync"], "default_seed": 1, "max_run_s": "1250", "env": {}, "desc": "whole runs with --sync"},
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
        "desc": "Megafarm 1 -> Cactus 3 (no --crn)",
    },
    "cactus12": {
        "flags": ["--fork-at", "pumpkins=5", "--until", "megafarm=3"],
        "default_seed": 1,
        "max_run_s": "900",
        "env": {},
        "desc": "Pumpkins 5 -> Megafarm 3 (12x12 cactus)",
    },
    "cactus16": {
        "flags": ["--fork-at", "expand=7", "--until", "mazes=5"],
        "default_seed": 1,
        "max_run_s": "1150",
        "env": {},
        "desc": "Expand 7 -> Mazes 5 (16x16 cactus)",
    },
    "late": {
        "flags": ["--fork-at", "mazes=5", "--crn"],
        "default_seed": 100,
        "max_run_s": "1250",
        "env": {},
        "desc": "Mazes 5 -> Leaderboard (snakes + final maze, seed >= 100)",
    },
}

# Section headers emitted by tfwr_sim.rs --profile and --audit.
PROFILE_HEADERS = [
    ("summary", "Profile of "),
    ("unlocks", "Unlocks."),
    ("fns", "Top main-drone overhead"),
    ("fns", "Functions on the main drone's path"),
    ("fns", "Functions by drone time"),
    ("fns", "Worker Load Balance"),
    ("lines", "Lines by the main drone's time"),
    ("lines", "Lines by main-drone compute + reads"),
    ("lines", "Lines by drone time, all drones"),
    ("audit_hdr", "=== AUDIT of "),
    ("economy", "1. Item Economy"),
    ("economy", "1b. Phase-Boundary Surplus"),
    ("economy", "1c. Tech-Tree Multiplier Delay"),
    ("crops", "2. Crops:"),
    ("water", "2b. Water Pour Efficiency"),
    ("water", "2c. Dry Harvests"),
    ("water", "2d. Water Timeline"),
    ("crops", "2f. Ripe Wait at Harvest"),
    ("crops", "2e. Drone Hand-offs"),
    ("power", "3. Sunflowers & Power"),
    ("moves", "4a. Main Drone Move Waste"),
    ("moves", "4b. All Drones Move Waste"),
    ("maze", "5. Mazes"),
    ("dino", "6. Dinosaur Snake"),
    ("cactus", "7. Pumpkins & Cactus"),
]
AUDIT_SECTIONS = {"economy", "crops", "water", "power", "moves", "maze", "dino", "cactus", "pumpkins"}
PROFILE_SECTION_NAMES = ["summary", "unlocks", "fns", "lines", "economy", "crops", "water", "power", "moves", "maze", "dino", "cactus", "pumpkins", "all"]

UNPORTED_BUILTINS = {"round", "simulate", "dig", "push", "place", "hover", "prospect_iron", "prospect_quartz"}
AST_RE = re.compile(r"AST\s+([\d,]+)\s*/\s*([\d,]+)")
SCORE_RE = re.compile(r"score\s+\S+\s+\((\d+\.\d+)s\)\s+=\s+mean of\s+(\d+)\s+runs?")
NOISE_LINES = ("note: save.json not found, starting with nothing unlocked",)


def run_sim(scripts, flags, env_extra=None):
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    cmd = SIM_CMD + list(scripts) + ["--leaderboard", "fastest_reset"] + list(flags)
    return subprocess.run(cmd, env=env, capture_output=True, text=True)


def strip_noise(text):
    return "\n".join(ln for ln in text.splitlines() if ln.strip() not in NOISE_LINES)


# --- Static analysis ---

def load_tfwr_builtins():
    names = set(dir(builtins)) | {"True", "False", "None"}
    ruff_path = os.path.join(REPO, "ruff.toml")
    if os.path.exists(ruff_path):
        with open(ruff_path, "rb") as f:
            names.update(tomllib.load(f).get("builtins", []))
    return names - UNPORTED_BUILTINS


def static_check(path):
    with open(path, encoding="utf-8") as f:
        src = f.read()
    tree = ast.parse(src, filename=path)
    mod_defined = set(load_tfwr_builtins())

    def collect_targets(node, dst):
        if isinstance(node, ast.Name):
            dst.add(node.id)
        elif isinstance(node, (ast.Tuple, ast.List)):
            for e in node.elts:
                collect_targets(e, dst)
        elif isinstance(node, ast.Starred):
            collect_targets(node.value, dst)

    def collect_scope_defs(body, dst, globals_out=None):
        for s in body:
            if isinstance(s, ast.FunctionDef):
                dst.add(s.name)
            elif isinstance(s, ast.Assign):
                for t in s.targets:
                    collect_targets(t, dst)
            elif isinstance(s, (ast.AugAssign, ast.AnnAssign)):
                collect_targets(s.target, dst)
            elif isinstance(s, ast.For):
                collect_targets(s.target, dst)
                collect_scope_defs(s.body, dst, globals_out)
                collect_scope_defs(s.orelse, dst, globals_out)
            elif isinstance(s, (ast.If, ast.While)):
                collect_scope_defs(s.body, dst, globals_out)
                collect_scope_defs(s.orelse, dst, globals_out)
            elif isinstance(s, ast.Global) and globals_out is not None:
                globals_out.update(s.names)
            elif isinstance(s, (ast.Import, ast.ImportFrom)):
                for a in s.names:
                    dst.add(a.asname or a.name.split(".")[0])

    collect_scope_defs(tree.body, mod_defined)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            gs, loc = set(), set()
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
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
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
        for s in stmts:
            if isinstance(s, ast.FunctionDef):
                for d in s.args.defaults + [d for d in s.args.kw_defaults if d is not None]:
                    check_expr(d, env)
                fn_env = set(env)
                for a in s.args.args + s.args.posonlyargs + s.args.kwonlyargs:
                    fn_env.add(a.arg)
                if s.args.vararg:
                    fn_env.add(s.args.vararg.arg)
                if s.args.kwarg:
                    fn_env.add(s.args.kwarg.arg)
                collect_scope_defs(s.body, fn_env)
                check_body(s.body, fn_env)
            elif isinstance(s, ast.For):
                check_expr(s.iter, env)
                check_body(s.body, env)
                check_body(s.orelse, env)
            elif isinstance(s, (ast.If, ast.While)):
                check_expr(s.test, env)
                check_body(s.body, env)
                check_body(s.orelse, env)
            else:
                for ch in ast.iter_child_nodes(s):
                    check_expr(ch, env)

    check_body(tree.body, mod_defined)
    return errors


# --- Unlock stretch distribution & variance (UNLOCK_TSV) ---

def _quantile(xs, p):
    return sorted(xs)[min(len(xs) - 1, int(p * len(xs)))]


def _stretch_stats(v, n):
    m, md, sd = st.mean(v), st.median(v), st.pstdev(v)
    mad = st.median(abs(x - md) for x in v) * 1.4826
    tail = sum(x - md for x in v if x > md + 3 * max(mad, 0.05)) / n
    return m, md, _quantile(v, 0.1), _quantile(v, 0.9), max(v), m - md, tail, sd


def load_unlock_tsv(path):
    rows = collections.defaultdict(list)
    with open(path) as f:
        next(f)
        for ln in f:
            seed, u, lv, t = ln.rstrip("\n").split("\t")
            rows[int(seed)].append((u + lv, float(t)))
    return rows


def print_unlock_summary(unl_path, slow=0.25, top_n=12):
    rows = load_unlock_tsv(unl_path)
    seeds = sorted(rows)
    n = len(seeds)
    if n < 2:
        return
    T = {s: dict(rows[s]) for s in seeds}
    tot = {s: rows[s][-1][1] for s in seeds}
    d = collections.defaultdict(dict)
    for s in seeds:
        p = 0.0
        for l, t in rows[s]:
            d[l][s] = t - p
            p = t
    mt = st.mean(tot.values())
    vt = sum((tot[s] - mt) ** 2 for s in seeds) / max(n - 1, 1)
    ranked = sorted(seeds, key=lambda s: -tot[s])
    ns = max(1, int(n * slow))
    slow_set = set(ranked[:ns])
    ts = list(tot.values())
    print(
        "runs %d  mean %.2f  median %.2f  p10 %.2f  p90 %.2f  sd %.2f  (slow %.0f%% = %d runs, mean %.2f)"
        % (n, mt, st.median(ts), _quantile(ts, 0.1), _quantile(ts, 0.9), vt ** 0.5, 100 * slow, ns, st.mean(tot[s] for s in slow_set))
    )
    print(
        "%-20s %5s %7s %7s %7s %7s %7s %7s %6s %6s %9s"
        % ("stretch", "n", "mean", "median", "p10", "p90", "max", "tail3sd", "sd", "var%", "slow-rest")
    )
    order = sorted(d, key=lambda l: st.mean(T[s][l] for s in d[l]))
    table = []
    tot_tail = 0.0
    for l in order:
        ss = [s for s in seeds if s in d[l]]
        if len(ss) < 2:
            continue
        v = [d[l][s] for s in ss]
        m, md, p10, p90, mx, _mm, tail, sd = _stretch_stats(v, n)
        tot_tail += tail
        cov = sum((d[l][s] - m) * (tot[s] - mt) for s in ss) / max(len(ss) - 1, 1)
        var_pct = 100.0 * cov / vt if vt else 0.0
        a = [d[l][s] for s in ss if s in slow_set]
        b = [d[l][s] for s in ss if s not in slow_set]
        gap = (st.mean(a) - st.mean(b)) if (a and b) else 0.0
        table.append((max(var_pct, 0.0) + tail * 5.0, "%-20s %5d %7.2f %7.2f %7.2f %7.2f %7.2f %7.2f %6.2f %5.1f%% %+9.2f" % (l, len(ss), m, md, p10, p90, mx, tail, sd, var_pct, gap)))
    if top_n is not None and len(table) > top_n:
        for _, line in sorted(table, key=lambda x: -x[0])[:top_n]:
            print(line)
        print(f"(showing top {top_n} of {len(table)} stretches by var%/tail; pass --all for all; sum tail3sd {tot_tail:.2f})")
    else:
        for _, line in table:
            print(line)
        print("sum tail3sd %.2f (use --span to check neighboring stretch trade-offs)" % tot_tail)


def print_unlock_detail(unl_path, stretches, spans):
    rows = load_unlock_tsv(unl_path)
    seeds = sorted(rows)
    n = len(seeds)
    T = {s: dict(rows[s]) for s in seeds}
    d = collections.defaultdict(dict)
    prev = {}
    for s in seeds:
        p, pl = 0.0, "start"
        for l, t in rows[s]:
            d[l][s] = t - p
            prev.setdefault(l, collections.Counter())[pl] += 1
            p, pl = t, l
    if spans:
        print("%-26s %5s %8s %8s %8s %8s %8s %7s %7s %6s" % ("span", "n", "mean", "median", "p10", "p90", "max", "mn-med", "tail3sd", "sd"))
        for sp in spans:
            x, y = sp.split(":")
            v = [T[s][y] - (T[s][x] if x != "start" else 0.0) for s in seeds if y in T[s] and (x == "start" or x in T[s])]
            if v:
                print("%-26s %5d %8.2f %8.2f %8.2f %8.2f %8.2f %7.2f %7.2f %6.2f" % ((x + " -> " + y, len(v)) + _stretch_stats(v, n)))
    for l in stretches:
        if l not in d:
            print(f"stretch {l!r} not found", file=sys.stderr)
            continue
        xs = sorted(d[l].items(), key=lambda kv: kv[1])
        v = [x for _, x in xs]
        print(l, "n", len(v), "mean %.2f median %.2f" % (st.mean(v), st.median(v)), "prev", prev[l].most_common(3))
        lo, hi = _quantile(v, 0.01), _quantile(v, 0.99)
        w = max((hi - lo) / 30, 0.05)
        h = collections.Counter(int((x - lo) / w) for x in v if lo <= x <= hi)
        for b in range(31):
            print("  %8.2f %5d %s" % (lo + b * w, h[b], "#" * (h[b] * 200 // len(v))))
        print("  slowest", [(s, round(x, 1)) for s, x in xs[-8:]])
        print("  fastest", [(s, round(x, 1)) for s, x in xs[:5]])


# --- Per-seed coverage correlation (COV_SEEDS) ---

def print_cov_branches(seeds_path, script_path, unl_path, min_frac=0.01, zmin=4.0, top=10):
    src = open(script_path).read().split("\n")
    T = {}
    hits = collections.defaultdict(set)
    for ln in open(seeds_path):
        p = ln.rstrip("\n").split("\t")
        if float(p[1]) < 0:
            continue
        s = int(p[0])
        T[s] = float(p[1])
        for kv in p[2:]:
            hits[int(kv.split(":")[0])].add(s)
    seeds = sorted(T)
    n = len(seeds)
    if n < 2:
        return
    allT = [T[s] for s in seeds]
    mu, tot, tot2 = st.mean(allT), sum(allT), sum(x * x for x in allT)
    stretch = {}
    if unl_path:
        for s, v in load_unlock_tsv(unl_path).items():
            p = 0.0
            stretch[s] = {}
            for l, t in v:
                stretch[s][l] = t - p
                p = t
    blocks = collections.defaultdict(list)
    for l, ss in hits.items():
        if min_frac * n <= len(ss) <= (1 - min_frac) * n:
            blocks[frozenset(ss)].append(l)
    out = []
    for ss, ls in blocks.items():
        k = len(ss)
        a = [T[s] for s in ss]
        sa, sa2 = sum(a), sum(x * x for x in a)
        ma, mb = sa / k, (tot - sa) / (n - k)
        va = max(sa2 / k - ma * ma, 0.0)
        vb = max((tot2 - sa2) / (n - k) - mb * mb, 0.0)
        se = math.sqrt(va / k + vb / (n - k))
        d = ma - mb
        if k * 2 > n:
            rare = frozenset(s for s in seeds if s not in ss)
            out.append(((n - k) / n * -d, -d, se, n - k, sorted(ls), rare, "skip"))
        else:
            out.append((k / n * d, d, se, k, sorted(ls), ss, "run"))
    out.sort(key=lambda o: -abs(o[0]))
    print("Slow-run branches (%d runs, mean %.2f s; |z| >= %.1f):" % (n, mu, zmin))
    print("%7s %7s %6s %6s %6s %-4s %s" % ("cost", "delta", "se", "z", "runs%", "side", "lines | top stretch | example seeds"))
    shown = 0
    for cost, d, se, k, ls, ss, side in out:
        if se == 0 or abs(d / se) < zmin:
            continue
        where = ""
        if stretch:
            labs = set().union(*(stretch.get(s, {}).keys() for s in seeds))
            best = None
            for l in labs:
                a = [stretch[s][l] for s in ss if l in stretch.get(s, {})]
                b = [stretch[s][l] for s in seeds if s not in ss and l in stretch.get(s, {})]
                if len(a) < 3 or len(b) < 3:
                    continue
                dd = st.mean(a) - st.mean(b)
                if best is None or abs(dd) > abs(best[1]):
                    best = (l, dd)
            if best:
                where = " | %s %+.1fs" % best
        rng = "%d-%d" % (ls[0], ls[-1]) if len(ls) > 1 else str(ls[0])
        ex = sorted(ss, key=lambda s: -T[s])[:3]
        print("%+7.2f %+7.2f %6.2f %+6.1f %5.1f%% %-4s L%s (%d): %s%s | %s" % (cost, d, se, d / se, 100 * k / n, side, rng, len(ls), src[ls[0] - 1].strip()[:50], where, ex))
        shown += 1
        if shown >= top:
            break


def print_cov_counts(seeds_path, script_path, unl_path, max_values=8, zmin=4.0, top=10):
    src = open(script_path).read().split("\n")
    T = {}
    cnt = collections.defaultdict(dict)
    for ln in open(seeds_path):
        p = ln.rstrip("\n").split("\t")
        if float(p[1]) < 0:
            continue
        s = int(p[0])
        T[s] = float(p[1])
        for kv in p[2:]:
            l, c = kv.split(":")
            cnt[int(l)][s] = int(c)
    seeds = sorted(T)
    n = len(seeds)
    if n < 2:
        return
    y = [T[s] for s in seeds]
    stretch = collections.defaultdict(dict)
    if unl_path:
        for s, v in load_unlock_tsv(unl_path).items():
            p = 0.0
            for l, t in v:
                stretch[l][s] = t - p
                p = t

    def slope(x, yy):
        mx, m2 = st.mean(x), st.mean(yy)
        sxx = sum((a - mx) ** 2 for a in x)
        if sxx == 0:
            return 0.0, 0.0
        b = sum((a - mx) * (c - m2) for a, c in zip(x, yy)) / sxx
        res = sum((c - m2 - b * (a - mx)) ** 2 for a, c in zip(x, yy))
        return b, math.sqrt(res / max(len(x) - 2, 1) / sxx)

    groups = collections.defaultdict(list)
    for l, d in cnt.items():
        x = tuple(d.get(s, 0) for s in seeds)
        vals = set(x)
        if 2 <= len(vals) <= max_values and max(collections.Counter(x).values()) <= 0.99 * n:
            groups[x].append(l)
    out = []
    for x, ls in groups.items():
        b, se = slope(x, y)
        if se == 0 or abs(b / se) < zmin:
            continue
        out.append((b * (st.mean(x) - min(x)), b, se, x, sorted(ls)))
    out.sort(key=lambda o: -abs(o[0]))
    print("Extra-round counters (%d runs; %d groups with |z| >= %.1f):" % (n, len(out), zmin))
    print("%7s %8s %6s  %s" % ("cost", "s/extra", "z", "lines | count: share | stretch"))
    for cost, b, se, x, ls in out[:top]:
        dist = collections.Counter(x)
        ds = " ".join("%d:%.0f%%" % (v, 100 * c / n) for v, c in sorted(dist.items()))
        where = ""
        if stretch:
            best = None
            for l, d in stretch.items():
                idx = [i for i, s in enumerate(seeds) if s in d]
                if len(idx) < n * 0.9:
                    continue
                bb, _ = slope([x[i] for i in idx], [d[seeds[i]] for i in idx])
                if best is None or abs(bb) > abs(best[1]):
                    best = (l, bb)
            if best:
                where = " | %s %+.2fs/extra" % best
        rng = "%d-%d" % (ls[0], ls[-1]) if len(ls) > 1 else str(ls[0])
        print("%+7.2f %+8.2f %+6.1f  L%s (%d): %s | %s%s" % (cost, b, b / se, rng, len(ls), src[ls[0] - 1].strip()[:45], ds, where))


def print_cov_line(seeds_path, unl_path, line, side="run"):
    T = {}
    hit = set()
    prefix = f"{line}:"
    for ln in open(seeds_path):
        p = ln.rstrip("\n").split("\t")
        if float(p[1]) < 0:
            continue
        s = int(p[0])
        T[s] = float(p[1])
        for kv in p[2:]:
            if kv.startswith(prefix):
                hit.add(s)
    A = hit if side == "run" else set(T) - hit
    B = set(T) - A
    if not A or not B:
        print("%d runs %s line %d, %d do not (need both sides)" % (len(A), side, line, len(B)))
        return
    print("%d runs %s line %d, %d do not; run time %+.2f s" % (len(A), side, line, len(B), st.mean(T[s] for s in A) - st.mean(T[s] for s in B)))
    d, at = collections.defaultdict(dict), collections.defaultdict(dict)
    for s, v in load_unlock_tsv(unl_path).items():
        p = 0.0
        for l, t in v:
            d[l][s] = t - p
            at[l][s] = t
            p = t
    for l in sorted(d, key=lambda k: st.mean(at[k].values())):
        a = [d[l][s] for s in A if s in d[l]]
        b = [d[l][s] for s in B if s in d[l]]
        if len(a) < 2 or len(b) < 2:
            continue
        ca = st.mean(at[l][s] for s in A if s in at[l]) - st.mean(at[l][s] for s in B if s in at[l])
        dd = st.mean(a) - st.mean(b)
        if abs(dd) >= 0.3:
            print("  %-14s %+7.2f  (cumulative %+7.2f)  %s" % (l, dd, ca, "#" * int(abs(dd) * 2)))


# --- AST coverage report (COVERAGE) ---

def print_ast_report(tsv, src, top=8, rare=0.25, low=2.0, annot=None, only=None):
    stem = os.path.basename(src).rsplit(".", 1)[0]
    runs = 1
    L, F = {}, []
    for row in open(tsv):
        p = row.rstrip("\n").split("\t")
        if p[0] == "#runs":
            runs = int(p[1])
        elif p[0] == "L" and p[1] == stem:
            L[int(p[2])] = (int(p[3]), int(p[4]), int(p[5]))
        elif p[0] == "F" and p[1] == stem:
            F.append((int(p[2]), p[3], int(p[4]), int(p[5]), int(p[6]), int(p[7]), int(p[8])))
    lines = open(src).read().split("\n")
    total = sum(v[0] for v in L.values())

    owner = {}
    for f in sorted(F, key=lambda f: f[3] - f[2], reverse=True):
        for ln in range(f[2], f[3] + 1):
            owner[ln] = f
    fdead = {f[0] for f in F if f[5] == 0}

    def in_dead_func(ln):
        f = owner.get(ln)
        while f is not None:
            if f[0] in fdead:
                return True
            parents = [g for g in F if g[2] < f[0] <= g[3] and g is not f and g[2] <= f[2] and g[3] >= f[3]]
            f = min(parents, key=lambda g: g[3] - g[2]) if parents else None
        return False

    status = {}
    prev = (runs, 1)
    for ln in sorted(L):
        nodes, cnt, hit = L[ln]
        s = (0, 0) if in_dead_func(ln) else ((hit, cnt) if cnt >= 0 else prev)
        status[ln] = s
        prev = s

    def text(ln):
        return lines[ln - 1].strip()[:75] if 0 < ln <= len(lines) else ""

    def blocks(pred):
        out, cur = [], None
        for ln in sorted(L):
            if pred(ln):
                f = owner.get(ln)
                key = f[0] if f else 0
                if cur and cur["fn"] == key and cur["hi"] < ln and all((k not in L) or pred(k) for k in range(cur["hi"] + 1, ln)):
                    cur["hi"] = ln
                    cur["nodes"] += L[ln][0]
                    cur["hits"].append(status[ln])
                else:
                    cur = {"fn": key, "fname": f[1] if f else "<module>", "lo": ln, "hi": ln, "nodes": L[ln][0], "hits": [status[ln]]}
                    out.append(cur)
            else:
                cur = None
        return out

    want = set(only.split(",")) if only else {"dead", "rare", "vars", "low", "rep"}
    print(f"== {src}: {runs} runs, {total:,} / {AST_LIMIT:,} AST (headroom: {AST_LIMIT - total:,}) ==")

    if "dead" in want:
        dead_fns = sorted((f for f in F if f[5] == 0), key=lambda f: -f[4])
        print(f"\n[dead] Never-called fns ({len(dead_fns)}, {sum(f[4] for f in dead_fns):,} AST):")
        for f in dead_fns[:top]:
            print(f"  {f[4]:5,}  L{f[0]:<5} {f[1]} ({f[2]}-{f[3]})")
        dead = sorted(blocks(lambda ln: status[ln][0] == 0 and not in_dead_func(ln)), key=lambda b: -b["nodes"])
        print(f"[dead] Dead blocks in live fns ({len(dead)}, {sum(b['nodes'] for b in dead):,} AST):")
        for b in dead[:top]:
            print(f"  {b['nodes']:5,}  L{b['lo']}-{b['hi']:<5} {b['fname']}: {text(b['lo'])}")

    if "rare" in want:
        lim = max(1, int(rare * runs))
        rb = sorted(blocks(lambda ln: 0 < status[ln][0] < lim), key=lambda b: -b["nodes"])
        if rb:
            print(f"\n[rare] Rare blocks (1..{lim - 1}/{runs} runs) ({len(rb)}, {sum(b['nodes'] for b in rb):,} AST):")
            for b in rb[:top]:
                h = max(x[0] for x in b["hits"])
                print(f"  {b['nodes']:5,}  L{b['lo']}-{b['hi']:<5} {h}/{runs} runs  {b['fname']}: {text(b['lo'])}")

    if "vars" in want:
        tree = ast.parse(open(src).read())
        stores, loads = collections.defaultdict(list), collections.defaultdict(list)
        for n in ast.walk(tree):
            if isinstance(n, ast.Name):
                (loads if isinstance(n.ctx, ast.Load) else stores)[n.id].append(n.lineno)
            elif isinstance(n, ast.arg):
                stores[n.arg].append(n.lineno)
            elif isinstance(n, ast.FunctionDef):
                stores[n.name].append(n.lineno)
        live = lambda ln: status.get(ln, (1, 1))[0] > 0
        never = [(name, ss) for name, ss in stores.items() if not loads.get(name)]
        deadread = [(name, ss, loads[name]) for name, ss in stores.items() if loads.get(name) and not any(live(x) for x in loads[name]) and any(live(x) for x in ss)]
        print(f"\n[vars] Stored never read ({len(never)}), read only on dead lines ({len(deadread)}):")
        for name, ss in sorted(never, key=lambda x: -len(x[1]))[:top]:
            print(f"  never   {name:22} L{', L'.join(map(str, ss[:6]))}{' ...' if len(ss) > 6 else ''}")
        for name, ss, ld in sorted(deadread, key=lambda x: -len(x[1]))[:top]:
            print(f"  dead-rd {name:22} live L{', '.join(str(x) for x in ss if live(x))[:35]}  dead L{', '.join(map(str, ld[:4]))}")

    if "low" in want:
        lowb = sorted(blocks(lambda ln: status[ln][0] > 0 and status[ln][1] / runs <= low), key=lambda b: -b["nodes"])
        print(f"\n[low] Low-hit blocks (<={low:g}/run) ({len(lowb)}, {sum(b['nodes'] for b in lowb):,} AST):")
        for b in lowb[:top]:
            print(f"  {b['nodes']:5,}  L{b['lo']}-{b['hi']:<5} <={max(x[1] for x in b['hits']) / runs:.1f}/run  {b['fname']}: {text(b['lo'])}")
        oneshot = sorted(
            ((f[4], f) for f in F if f[5] > 0 and max((status[ln][1] / runs for ln in range(f[2], f[3] + 1) if ln in status and owner.get(ln) is f), default=0) <= low),
            key=lambda r: -r[0],
        )
        print(f"[low] One-shot fns (<={low:g}/run) ({len(oneshot)}, {sum(r[0] for r in oneshot):,} AST):")
        for nodes, f in oneshot[:top]:
            print(f"  {nodes:5,}  L{f[0]:<5} {f[1]:22} {f[5] / runs:.2f} calls/run")

    if "rep" in want:
        tok = re.compile(r"\b(North|South|East|West)\b|-?\b\d+(\.\d+)?\b")
        norm = {
            ln: (len(lines[ln - 1]) - len(lines[ln - 1].lstrip("\t")), tok.sub("#", lines[ln - 1].strip()))
            for ln in sorted(L)
            if lines[ln - 1].strip() and not lines[ln - 1].strip().startswith("#")
        }
        seq = sorted(norm)
        K = 3
        idx = collections.defaultdict(list)
        for i in range(len(seq) - K + 1):
            w = seq[i : i + K]
            if w[-1] - w[0] > K + 2:
                continue
            base = norm[w[0]][0]
            key = tuple((norm[x][0] - base, norm[x][1]) for x in w)
            if not all(k[1] in ("pass", "else:", "break", "continue", "return") for k in key):
                idx[key].append(i)
        seen, reps = set(), []
        for key, starts in idx.items():
            if len(starts) < 2 or starts[0] in seen:
                continue
            n = K
            while all(s + n < len(seq) and seq[s + n] - seq[s + n - 1] <= 2 for s in starts):
                b0 = norm[seq[starts[0]]][0]
                ref = (norm[seq[starts[0] + n]][0] - b0, norm[seq[starts[0] + n]][1])
                if not all((norm[seq[s + n]][0] - norm[seq[s]][0], norm[seq[s + n]][1]) == ref for s in starts):
                    break
                n += 1
            occ = []
            for s0 in starts:
                if not occ or s0 >= occ[-1] + n:
                    occ.append(s0)
            if len(occ) < 2:
                continue
            for s0 in occ:
                for j in range(n):
                    seen.add(s0 + j)
            ast_each = sum(L[seq[occ[0] + j]][0] for j in range(n))
            hot = max(status[seq[s0 + j]][1] / runs for s0 in occ for j in range(n))
            if hot <= 20:
                reps.append(((len(occ) - 1) * ast_each, n, occ, ast_each, hot))
        reps.sort(key=lambda r: -r[0])
        print(f"\n[rep] Cold repeated code (<=20/run, >=3 lines) ({len(reps)}, ~{sum(r[0] for r in reps):,} AST):")
        for save, n, occ, each, hot in reps[:top]:
            where = ", ".join(f"L{seq[s0]}" for s0 in occ[:5]) + (" ..." if len(occ) > 5 else "")
            fn = owner.get(seq[occ[0]])
            print(f"  {save:5,}  {len(occ)}x{n}L ({each} AST, {hot:.1f}/run) {fn[1] if fn else '<mod>'}: {where}: {text(seq[occ[0]])}")

    if annot:
        with open(annot, "w") as o:
            for ln, t in enumerate(lines, 1):
                g = (f"{status[ln][0]:3}/{runs} {status[ln][1] / runs:10.1f} " if status[ln][0] else "  ##DEAD##      ") if ln in status else " " * 16
                o.write(f"{ln:6} {g}| {t}\n")


# --- Subcommands ---

def run_one_canary(script, seed, max_run_s="1250"):
    pr = run_sim([script], ["--seed", str(seed), "--seeds", "1", "--jobs", "1", "--quiet"], env_extra={"TFWR_MAX_RUN_S": max_run_s})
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
    jobs = args.jobs or min(os.cpu_count() or 4, len(CANARIES))
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = [ex.submit(run_one_canary, args.script, s) for s, _ in CANARIES]
        for fut in concurrent.futures.as_completed(futs):
            s, ok, t, err = fut.result()
            results.append((s, ok, t, err, dict(CANARIES)[s]))
    order = {s: i for i, (s, _) in enumerate(CANARIES)}
    results.sort(key=lambda r: order[r[0]])
    fails = [r for r in results if not r[1]]
    times = [r[2] for r in results if r[1] and r[2] is not None]
    if getattr(args, "verbose", False) or fails:
        for s, ok, t, err, why in results:
            if ok and getattr(args, "verbose", False):
                print(f"  PASS  seed {s:<7d} {t:7.2f}s  ({why})")
            elif not ok:
                print(f"  FAIL  seed {s:<7d} {err}  ({why})")
    span = f" ({min(times):.1f}s..{max(times):.1f}s)" if times else ""
    print(f"Canaries: {len(results) - len(fails)}/{len(results)} passed{span}")
    return 0 if not fails else 1


def cmd_status(args):
    with tempfile.NamedTemporaryFile(prefix="reset_unl_", suffix=".tsv", delete=False) as tf:
        unl_path = tf.name
    try:
        pr = run_sim([args.script], ["--seed", str(args.seed), "--seeds", str(args.seeds), "--sync", "--profile", "--audit", "--quiet"], env_extra={"UNLOCK_TSV": unl_path})
        out = pr.stdout + "\n" + pr.stderr
        if pr.returncode != 0:
            print(strip_noise(out), file=sys.stderr)
            return pr.returncode
        ast_m = AST_RE.search(out)
        if ast_m:
            n_ast = int(ast_m.group(1).replace(",", ""))
            lim = int(ast_m.group(2).replace(",", ""))
            headroom = lim - n_ast
            note = "  [TIGHT: run `reset.py ast`]" if headroom < 200 else ""
            print(f"AST: {n_ast:,} / {lim:,} (headroom: {headroom:,}){note}")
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
        if os.path.exists(unl_path) and os.path.getsize(unl_path) > 0:
            print()
            print_unlock_summary(unl_path, top_n=10)
    finally:
        if os.path.exists(unl_path):
            os.remove(unl_path)
    return 0


def cmd_profile(args):
    raw_secs = [s.strip().lower() for tok in (args.sections or ["summary"]) for s in tok.split(",") if s.strip()]
    bad = [s for s in raw_secs if s not in PROFILE_SECTION_NAMES]
    if bad:
        print(f"unknown section(s): {', '.join(bad)}; choices: {', '.join(PROFILE_SECTION_NAMES)}", file=sys.stderr)
        return 2
    want = set(raw_secs)
    if "pumpkins" in want:
        want.add("cactus")
    show_all = "all" in want
    need_audit = show_all or bool(want & AUDIT_SECTIONS)
    flags = ["--seed", str(args.seed), "--seeds", str(args.seeds), "--sync", "--profile", "--quiet"]
    if need_audit:
        flags.append("--audit")
    pr = run_sim([args.script], flags)
    out = strip_noise(pr.stdout + "\n" + pr.stderr)
    if pr.returncode != 0:
        print(out, file=sys.stderr)
        return pr.returncode
    if show_all:
        print(out)
        return 0
    cur_sec = None
    buf = []
    for ln in out.splitlines():
        for sec, prefix in PROFILE_HEADERS:
            if ln.startswith(prefix):
                cur_sec = sec
                break
        if cur_sec in want:
            buf.append(ln)
    print("\n".join(buf).strip())
    return 0


def marginal_groups(what, src):
    """CRIT_GROUPS rows (start, end, name) and what COMPUTE_FN / COMPUTE_LINES calls each group."""
    m = re.fullmatch(r"(\d+)-(\d+)(?::(\d+))?", what)
    if m:
        a, b, step = int(m[1]), int(m[2]), int(m[3] or 1)
        return [(x, min(b, x + step - 1), f"{x}-{min(b, x + step - 1)}") for x in range(a, b + 1, max(step, 1))], "COMPUTE_LINES"
    rows = []

    def visit(node, owner):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.FunctionDef):
                visit(ch, ch.name)
            else:
                # (a def's own line runs in the code around it)
                if owner and isinstance(ch, ast.stmt):
                    rows.append((ch.lineno, ch.end_lineno, owner))
                visit(ch, owner)

    visit(ast.parse(src), None)
    return rows, "COMPUTE_FN"


def cmd_marginal(args):
    """Run time saved if each function's / line block's compute were (almost) free."""
    if args.confirm is None:
        args.confirm = 12 if args.what == "fns" else 0
    if args.seeds is None:
        args.seeds = 64 if args.what == "fns" else 24
    with open(args.script) as f:
        src = f.read()
    lines = src.split("\n")
    if args.what not in ("fns", "lines") and not re.fullmatch(r"\d+-\d+(:\d+)?", args.what):
        print("marginal: expected fns, lines or START-END[:STEP]", file=sys.stderr)
        return 2
    groups, var = marginal_groups(args.what, src) if args.what != "lines" else ([], "COMPUTE_LINES")
    common = ["--seed", str(args.seed), "--jobs", str(args.jobs), "--sync"]
    with tempfile.TemporaryDirectory() as td:
        gp, out = os.path.join(td, "groups"), os.path.join(td, "out")
        with open(gp, "w") as f:
            f.writelines(f"{a}\t{b}\t{n}\n" for a, b, n in groups)
        pr = run_sim([args.script], common + ["--seeds", str(args.seeds), "--quiet"],
                     env_extra={"CRIT_PATH": out, "CRIT_GROUPS": gp if groups else "", "CRIT_FACTOR": str(args.factor)})
        if pr.returncode != 0 or not os.path.exists(out):
            print(strip_noise(pr.stdout + "\n" + pr.stderr), file=sys.stderr)
            return pr.returncode or 1
        rows = [ln.rstrip("\n").split("\t") for ln in open(out)]
    runs = int(rows[0][1])
    if runs < args.seeds:
        print(f"marginal: only {runs} of {args.seeds} runs finished", file=sys.stderr)
    if args.what == "lines":
        top = sorted(((float(r[2]), float(r[3]), int(r[1])) for r in rows if r[0] == "line"))
        print(f"Compute on the critical path by line ({runs} --sync seeds from {args.seed}), s of the run:")
        for m, se, ln in top[: args.top or None]:
            print(f"{ln:>6} {m:+9.4f} ± {se:.4f}  {lines[ln - 1].strip()[:90]}")
        return 0
    est = {r[1]: (float(r[2]), float(r[3]), float(r[4]), int(r[5]), float(r[6])) for r in rows if r[0] == "group"}
    # Late code: the paired simulation is precise there, and sees what the replay cannot (items made in
    # time a drone has to spare). Early code: every change reshuffles the rest of the run (± 0.3 s).
    late = [n for n, e in est.items() if e[3] and e[4] >= args.late]
    late.sort(key=lambda n: -max(abs(est[n][0]), 0.01 * est[n][2]))
    conf = {}

    def paired(env):
        pr = run_sim([args.script], common + ["--seeds", str(args.confirm_seeds)], env_extra={"LB_ALL_RUNS": "1", **env})
        return {int(a): float(b) for a, b in re.findall(r"^seed (\d+): simulated ([\d.]+)s", pr.stdout + pr.stderr, re.M)}

    if args.confirm > 0 and late:
        base = paired({})
        for n in late[: args.confirm]:
            v = paired({var: f"{n}:{args.factor}"})
            d = [v[s] - base[s] for s in base if s in v]
            if len(d) > 1:
                conf[n] = (st.mean(d), st.stdev(d) / math.sqrt(len(d)))
    print(f"Run time change with compute at {args.factor} ({runs} --sync seeds from {args.seed}); replay = same events retimed;")
    if conf:
        print(f"paired = simulated anew ({args.confirm_seeds} seeds), for the {len(conf)} largest that first run after {args.late:.0f} s")
    print(f"{'':<22}{'replay':>9}   se     {'paired' if conf else '':>9}   {'se' if conf else '  '}    all drones  first run")
    order = list(est) if var == "COMPUTE_LINES" else sorted(est, key=lambda n: conf.get(n, est[n])[0])
    for n in order[: args.top or None]:
        m, se, al, k, first = est[n]
        c = f"{conf[n][0]:+9.3f} {conf[n][1]:.3f}" if n in conf else " " * 15
        note = "  ! differ" if n in conf and abs(conf[n][0] - m) > max(0.05, 3 * math.hypot(se, conf[n][1])) else ""
        text = "  " + lines[int(n.split("-")[0]) - 1].strip()[:60] if var == "COMPUTE_LINES" else ""
        print(f"{n:<22}{m:+9.3f} {se:.3f}  {c}  {al:9.2f}s  {f'{first:7.0f}s' if k else '  never'}{note}{text}")
    return 0


def cmd_ast(args):
    tmp = None
    cov_path = args.cov
    try:
        if not cov_path:
            tf = tempfile.NamedTemporaryFile(prefix="reset_cov_", suffix=".tsv", delete=False)
            cov_path = tmp = tf.name
            tf.close()
            pr = run_sim([args.script], ["--seed", str(args.seed), "--seeds", str(args.seeds), "--sync", "--quiet"], env_extra={"COVERAGE": cov_path})
            if pr.returncode != 0:
                print(strip_noise(pr.stdout + "\n" + pr.stderr), file=sys.stderr)
                return pr.returncode
        print_ast_report(cov_path, args.script, top=args.top, rare=args.rare, low=args.low, annot=args.annotate, only=args.only)
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)
    return 0


def cmd_tails(args):
    tmp_u = tmp_c = None
    unl_path, cov_path = args.unl, args.cov
    try:
        need_sim = (not unl_path) or (not cov_path and not args.stretch and not args.span)
        if need_sim:
            env = {}
            if not unl_path:
                f1 = tempfile.NamedTemporaryFile(prefix="reset_unl_", suffix=".tsv", delete=False)
                unl_path = tmp_u = f1.name
                f1.close()
                env["UNLOCK_TSV"] = unl_path
            if not cov_path and not args.stretch and not args.span:
                f2 = tempfile.NamedTemporaryFile(prefix="reset_covs_", suffix=".tsv", delete=False)
                cov_path = tmp_c = f2.name
                f2.close()
                env["COVERAGE"] = os.devnull
                env["COV_SEEDS"] = cov_path
            pr = run_sim([args.script], ["--seed", str(args.seed), "--seeds", str(args.seeds), "--sync", "--quiet"], env_extra=env)
            if pr.returncode != 0:
                print(strip_noise(pr.stdout + "\n" + pr.stderr), file=sys.stderr)
                return pr.returncode

        if args.line is not None:
            print_cov_line(cov_path, unl_path, args.line, args.side)
        elif args.stretch or args.span:
            print_unlock_detail(unl_path, args.stretch or [], args.span or [])
        else:
            print_unlock_summary(unl_path, slow=args.slow, top_n=None if args.all else 12)
            print()
            print_cov_branches(cov_path, args.script, unl_path, zmin=args.z, top=args.top)
            print()
            print_cov_counts(cov_path, args.script, unl_path, zmin=args.z, top=args.top)
    finally:
        for p in (tmp_u, tmp_c):
            if p and os.path.exists(p):
                os.remove(p)
    return 0


def cmd_screen(args):
    w = WINDOWS[args.window]
    seed = args.seed if args.seed is not None else w["default_seed"]
    if args.window == "late" and seed < 100:
        print("warning: --window late should use --seed >= 100 (seed 17 hangs as fork artifact)", file=sys.stderr)
    scripts = [args.base] + args.candidates
    if len(scripts) * args.seeds > 10_000:
        print(f"warning: {len(scripts)}x{args.seeds} > 10,000 runs may OOM", file=sys.stderr)
    flags = list(w["flags"]) + ["--seed", str(seed), "--seeds", str(args.seeds), "--brief", "--quiet"]
    if not args.no_stop_early:
        flags.append(f"--stop-early={args.stop_early}" if args.stop_early else "--stop-early")
    if args.extra:
        flags.extend(args.extra.split())
    env = dict(w["env"])
    env.setdefault("TFWR_MAX_RUN_S", w["max_run_s"])
    pr = run_sim(scripts, flags, env_extra=env)
    out = strip_noise(pr.stdout + "\n" + pr.stderr)
    print(f"[{args.window}] seed {seed} x {args.seeds} ({w['desc']})")
    if out:
        print(out)
    return pr.returncode


def check_parity(script, seeds):
    ok_all = True
    parts = []
    for s in seeds:
        a = run_sim([script], ["--seed", str(s), "--seeds", "1", "--jobs", "1", "--quiet"], env_extra={"TFWR_RUN_CACHE": "0", "TFWR_MAX_RUN_S": "1250"})
        b = run_sim([script], ["--seed", str(s), "--seeds", "1", "--jobs", "1", "--quiet"], env_extra={"TFWR_FAST": "0", "TFWR_RUN_CACHE": "0", "TFWR_MAX_RUN_S": "1250"})
        if a.returncode != 0 or b.returncode != 0 or a.stdout != b.stdout:
            ok_all = False
            print(f"  FAIL  parity seed {s}: fast rc={a.returncode}, ref rc={b.returncode}, match={a.stdout == b.stdout}")
        else:
            ma = SCORE_RE.search(a.stdout)
            parts.append(f"{s}={ma.group(1) if ma else '?'}s")
    if ok_all:
        print(f"Parity (TFWR_FAST=0): PASS ({', '.join(parts)})")
    return ok_all


def run_paired_confirm(base, cand, seed0, n_seeds, plain=False):
    # TFWR_CHECK_OUT writes one line per run; the text report lists per-seed times for 20 seeds at most.
    mode = "plain" if plain else "--sync"

    def run_times(script):
        times, bad = {}, []
        for cur in range(seed0, seed0 + n_seeds, 1024):
            k = min(1024, seed0 + n_seeds - cur)
            flags = ["--seed", str(cur), "--seeds", str(k), "--quiet"] + ([] if plain else ["--sync"])
            with tempfile.TemporaryDirectory() as td:
                out = os.path.join(td, "runs")
                pr = run_sim([script], flags, env_extra={"TFWR_CHECK_OUT": out, "TFWR_MAX_RUN_S": "1250"})
                if os.path.exists(out):
                    with open(out, errors="replace") as f:
                        for ln in f:
                            q = ln.rstrip("\n").split("\t")
                            if q[2] == "ok":
                                times[int(q[1])] = float(q[3])
                            else:
                                bad.append((int(q[1]), q[-1][:200]))
            if not bad and len(times) != cur + k - seed0:
                print(strip_noise(pr.stdout + "\n" + pr.stderr), file=sys.stderr)
                break
        for seed, msg in bad[:10]:
            print(f"Paired: {script} seed {seed} FAILED: {msg}", file=sys.stderr)
        return times, len(bad)

    bt, _ = run_times(base)
    ct, n_bad = run_times(cand)
    if n_bad or len(ct) != n_seeds:
        print(f"Paired: FAIL ({n_bad} failed runs, {len(ct)} of {n_seeds} finished)", file=sys.stderr)
        return False
    both = sorted(set(bt) & set(ct))
    if len(both) < n_seeds:
        print(f"Paired: base has no time for {n_seeds - len(both)} seeds; compared on the other {len(both)}")
    base_times, cand_times = [bt[s] for s in both], [ct[s] for s in both]
    diffs = [c - b for b, c in zip(base_times, cand_times)]
    if not diffs:
        return False
    n_seeds = len(diffs)

    if n_seeds > 1:
        mb, mc, md = st.mean(base_times), st.mean(cand_times), st.mean(diffs)
        se = math.sqrt(sum((x - md) ** 2 for x in diffs) / (n_seeds - 1) / n_seeds)
        z = md / se if se > 0 else 0.0
        faster = sum(1 for x in diffs if x < 0)
        slower = sum(1 for x in diffs if x > 0)
        print(
            f"Paired ({n_seeds} {mode} seeds from {seed0}): {mb:.3f}s -> {mc:.3f}s  "
            f"delta {md:+.4f}s ± {se:.4f}s (z={z:+.2f}, +{faster}/-{slower}/={n_seeds - faster - slower})"
        )
    return True


def cmd_verify(args):
    new_py, base_py = args.script, args.base

    errs = static_check(new_py)
    if errs:
        for ln, msg in errs[:20]:
            print(f"  L{ln}: {msg}", file=sys.stderr)
        print(f"Static: FAIL ({len(errs)} error(s))", file=sys.stderr)
        return 1
    print("Static: PASS")

    pr = run_sim([new_py], ["--seed", "1", "--seeds", "1", "--jobs", "1", "--audit", "--quiet"], env_extra={"TFWR_MAX_RUN_S": "1250"})
    out = strip_noise(pr.stdout + "\n" + pr.stderr)
    ast_m = AST_RE.search(out)
    if pr.returncode != 0 or "FAILED" in out or "ERROR:" in out or not ast_m:
        print(out, file=sys.stderr)
        return 1
    n_ast, lim = int(ast_m.group(1).replace(",", "")), int(ast_m.group(2).replace(",", ""))
    if n_ast > lim:
        print(f"AST: FAIL ({n_ast:,} > {lim:,})", file=sys.stderr)
        return 1
    print(f"AST: PASS ({n_ast:,} / {lim:,}, headroom {lim - n_ast:,})")

    if cmd_canaries(argparse.Namespace(script=new_py, jobs=args.jobs, verbose=False)) != 0:
        return 1

    parity_seeds = [int(x) for x in args.parity_seeds.split(",") if x.strip()]
    if parity_seeds and not check_parity(new_py, parity_seeds):
        return 1

    if args.seeds > 0 and not run_paired_confirm(base_py, new_py, args.seed, args.seeds, plain=args.plain):
        return 1

    if not args.skip_rare:
        rc = subprocess.run(
            [sys.executable, os.path.join(HERE, "rarecheck.py"), base_py, new_py, "--seeds", str(args.rare_seeds)]
            + (["--plain"] if args.plain else [])
        )
        if rc.returncode != 0:
            return rc.returncode

    print("VERIFY: ALL GATES PASSED")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Analyze, screen, and verify run_reset.py.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status", help="AST headroom, subsystem budget, top variance stretches")
    p.add_argument("script", nargs="?", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--seed", type=int, default=1)
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("profile", help="Sliced --profile/--audit section(s): summary,unlocks,fns,lines,economy,crops,water,power,moves,maze,dino,cactus,all")
    p.add_argument("sections", nargs="*", help="Section name(s), e.g. fns or maze,dino (default: summary)")
    p.add_argument("--script", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=8)
    p.add_argument("--seed", type=int, default=1)
    p.set_defaults(fn=cmd_profile)

    p = sub.add_parser("ast", help="Reclaim AST headroom (dead/rare/low/vars/rep)")
    p.add_argument("script", nargs="?", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=16)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--top", type=int, default=8)
    p.add_argument("--only", default=None, help="Comma-separated: dead,rare,vars,low,rep")
    p.add_argument("--rare", type=float, default=0.25)
    p.add_argument("--low", type=float, default=2.0)
    p.add_argument("--cov", default=None)
    p.add_argument("--annotate", default=None)
    p.set_defaults(fn=cmd_ast)

    p = sub.add_parser("tails", help="Top variance stretches, slow branches, extra-round counters")
    p.add_argument("script", nargs="?", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=64)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--all", action="store_true", help="Show all 62 stretches")
    p.add_argument("--stretch", action="append")
    p.add_argument("--span", action="append")
    p.add_argument("--line", type=int, default=None)
    p.add_argument("--side", choices=["run", "skip"], default="run")
    p.add_argument("--z", type=float, default=4.0)
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--slow", type=float, default=0.25)
    p.add_argument("--unl", default=None)
    p.add_argument("--cov", default=None)
    p.set_defaults(fn=cmd_tails)

    p = sub.add_parser("marginal", help="Run time saved if each function's / line's compute were free, from one run per seed")
    p.add_argument("what", nargs="?", default="fns", help="fns (default), lines (all, by critical path) or START-END[:STEP] (line blocks)")
    p.add_argument("--script", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=None, help="Default: 64 for fns, else 24")
    p.add_argument("--seed", type=int, default=5000)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--factor", type=float, default=0.02)
    p.add_argument("--top", type=int, default=0, help="Rows to print (0: all)")
    p.add_argument("--confirm", type=int, default=None, help="Paired simulations of the N largest late groups (default: 12 for fns, else 0)")
    p.add_argument("--confirm-seeds", type=int, default=128)
    p.add_argument("--late", type=float, default=850.0, help="Confirm only what first runs after this game time")
    p.set_defaults(fn=cmd_marginal)

    p = sub.add_parser("screen", help="Safe-window paired screening (--sync --stop-early)")
    p.add_argument("candidates", nargs="+")
    p.add_argument("--window", choices=list(WINDOWS), default="full")
    p.add_argument("--base", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=64)
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--stop-early", default="")
    p.add_argument("--no-stop-early", action="store_true")
    p.add_argument("--extra", default="")
    p.set_defaults(fn=cmd_screen)

    p = sub.add_parser("canaries", help="Run all 14 regression canary seeds")
    p.add_argument("script", nargs="?", default="run_reset.py")
    p.add_argument("--jobs", type=int, default=None)
    p.add_argument("--verbose", action="store_true")
    p.set_defaults(fn=cmd_canaries)

    p = sub.add_parser("verify", help="Full pre-push gate (static, AST, canaries, parity, --sync, rarecheck)")
    p.add_argument("script")
    p.add_argument("--base", default="run_reset.py")
    p.add_argument("--seeds", type=int, default=512)
    p.add_argument("--seed", type=int, default=10000)
    p.add_argument("--plain", action="store_true")
    p.add_argument("--parity-seeds", default="1,45")
    p.add_argument("--rare-seeds", type=int, default=32768)
    p.add_argument("--skip-rare", action="store_true")
    p.add_argument("--jobs", type=int, default=None)
    p.set_defaults(fn=cmd_verify)

    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
