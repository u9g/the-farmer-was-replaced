#!/usr/bin/env python3
"""Checks that --trace changes nothing in a run, and that it finds what it should.

    python3 trace_test.py [--seeds N] [--seed S] [--jobs J] [--bin SIM] [--script FILE [--board NAME]]

Each seed runs untraced (the normal way) and traced by a heavy set of directives (every statement of
the script, every action, watches, dumps); the simulator compares time, error, items, unlock times,
prints and warnings, and says so in the last line of the trace. Done with and without --sync. A seed
on which the traced run is not the untraced one, but is the one the reference interpreter gives
without a trace (TFWR_FAST=0), is counted apart: there the two interpreters differ.

Without --script it also answers two questions from the history of run_reset.py whose answers are
known. Runs in blocks of 128 seeds (memory); --each starts one simulator per seed, for scripts that
fail (a leaderboard command stops at its first failing run). Exit status 1 if the trace changed any run.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
HEAVY = [
    "at 1-9999999 if drone_id() >= 0: get_pos_x(), get_tick_count()",
    "watch num_items(Items.Gold)",
    "watch get_entity_type(1, 1)",
    "events all",
    "dump 100,300,900",
    "limit 3",
]
RESET = ["watch SNAKE_TILE_OCCUPIED_UNTIL[256]", "watch len(SNAKE_TILE_OCCUPIED_UNTIL)"]
KNOWN = [
    # (commit whose parent has the bug, seed, extra options, directives, a line the trace must have)
    ("750d439", 40002652, ["--sync"], "events maze; from 1060; crash off", r"1068\.9639 d3 +\(1,13\) line 5661 sun_plant2: the maze goes"),
    ("f382182", 20020504, [], "watch SNAKE_TILE_OCCUPIED_UNTIL[256]", r"1006\.5916 d0 .* line 17391 play: .* 1000000000 -> 0$"),
    ("f382182", 21013193, [], "watch SNAKE_TILE_OCCUPIED_UNTIL[256]", r"1024\.4033 d0 .* line 17391 play: .* 1000000000 -> 0$"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", type=int, default=128)
    ap.add_argument("--seed", type=int, default=51000000)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--bin")
    ap.add_argument("--script")
    ap.add_argument("--board", help="the leaderboard (default fastest_reset for run_reset.py)")
    ap.add_argument("--each", action="store_true", help="one command per seed: for scripts that fail")
    ap.add_argument("--light", action="store_true", help="only the watches and the default events")
    a = ap.parse_args()
    sim = [a.bin] if a.bin else ["cargo", "+nightly", "-Zscript", os.path.join(HERE, "tfwr_sim.rs")]
    script = a.script or os.path.join(REPO, "run_reset.py")
    board = a.board or (None if a.script else "fastest_reset")
    bad = 0

    def run(extra):
        return subprocess.run(sim + extra, capture_output=True, text=True, cwd=REPO)

    if not a.script:
        with tempfile.TemporaryDirectory() as d:
            for commit, seed, opts, spec, want in KNOWN:
                f = os.path.join(d, f"before_{commit}.py")
                with open(f, "w") as out:
                    subprocess.run(["git", "show", f"{commit}^:run_reset.py"], cwd=REPO, stdout=out, check=True)
                r = run([f, "--seeds", "1", "--seed", str(seed), "--leaderboard", "fastest_reset", "--trace", spec] + opts)
                ok = re.search(want, r.stderr, re.M) and "same failure" in r.stderr
                print(f"known answer {commit} seed {seed}: {'ok' if ok else 'FAILED'}")
                if not ok:
                    bad += 1
                    print(r.stderr[-3000:])

    heavy = (HEAVY[1:3] + ["events"] if a.light else HEAVY) + ([] if a.script else RESET)
    traces = [x for d in heavy for x in ("--trace", d)]
    for sync in ([], ["--sync"]):
        n = same = failures = 0
        apart = []
        size = 1 if a.each else 128

        def block(first):
            k = min(size, a.seed + a.seeds - first)
            jobs = 1 if a.each else a.jobs
            return run([script, "--seeds", str(k), "--seed", str(first), "--jobs", str(jobs), "--brief"] + (["--leaderboard", board] if board else []) + sync + traces)

        for r in ThreadPoolExecutor(a.jobs if a.each else 1).map(block, range(a.seed, a.seed + a.seeds, size)):
            for part in re.split(r"^trace of ", r.stderr, flags=re.M)[1:]:
                seed = re.search(r"seed (-?\d+)", part).group(1)
                n += 1
                if "the traced run is the untraced run" in part:
                    same += 1
                    failures += "same failure" in part
                else:
                    line = [x for x in part.splitlines() if x.startswith("WARNING")]
                    apart.append((seed, line[0] if line else part[-300:]))
        broken = [x for x in apart if "the two interpreters differ" not in x[1]]
        bad += len(broken) + (n != a.seeds)
        print(f"{'--sync' if sync else 'plain '}: {n} seeds, {same} traced = untraced ({failures} of them failing runs), "
              f"{len(apart) - len(broken)} where fast and reference differ without a trace, {len(broken)} changed by the trace")
        for s, x in apart[:20]:
            print(f"  seed {s}: {x[:300]}")
        if n != a.seeds:
            print(r.stderr[-2000:], r.stdout[-2000:])
        sys.stdout.flush()
    sys.exit(1 if bad else 0)


main()
