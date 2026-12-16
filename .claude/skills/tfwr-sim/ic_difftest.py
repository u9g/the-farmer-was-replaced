#!/usr/bin/env python3
"""Differential test of the incremental simulator caches.

The compiled-program, pure-memo and JIT disk caches reuse per-function units from the cache of
the version of a script that was run before. This test checks that doing so never changes a
result: every run made on caches left behind by a DIFFERENT version of the script must print
exactly (stdout + stderr, byte for byte) what a run with all three caches switched off prints.

Two chains of edits are run, each in one cache directory that is never cleared, as in real use:

  history   the last N committed versions of the script, oldest to newest
  mutants   the newest version, then one mutant after another, returning to the newest version
            between mutants: functions added (start / middle / end), removed and reordered, global
            constants changed, memoized ("pure") functions changed, and callees of memoized
            functions changed (one and two calls deep)

Every version is run RUNS times in a row (the first run inherits from the previous version, the
later ones run on what the first wrote), and each run is compared with the reference.

With --jit-check every version is run once more, on a second cache directory per chain, with
TFWR_JIT_INHERIT_CHECK=1: each function whose machine code would have been inherited is compiled
instead and compared with the inherited record byte for byte. Any difference fails the test.

--no-depcheck sets TFWR_IC_TEST_NO_DEPCHECK=1, which makes the simulator inherit without checking
dependencies. The test is then EXPECTED to report mismatches: it shows the test can fail.

  ic_difftest.py --bin /path/to/tfwr_sim [--versions 32] [--seeds 4] [--jobs 1] [--runs 2]
                 [--script run_reset.py] [--entry run_reset_lb.py] [--cpus 0-2] [--keep]
                 [--jit-check] [--no-depcheck]

Exit status 0 and a last line "DIFFTEST OK ..." when nothing differs; 1 otherwise.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True).stdout


def history(repo, script, entry, n):
    """[(sha, script_text, entry_text)] newest first, adjacent versions that differ."""
    shas = git(repo, "log", f"-n{n}", "--format=%H", "--", script).decode().split()
    out = []
    for sha in shas:
        try:
            s = git(repo, "show", f"{sha}:{script}")
            e = git(repo, "show", f"{sha}:{entry}")
        except subprocess.CalledProcessError:
            continue
        if out and out[-1][1] == s:
            continue
        out.append((sha[:10], s, e))
    return out


# ---- mutants ----------------------------------------------------------------------------------
DEF_RE = re.compile(r"^def ([A-Za-z_][A-Za-z0-9_]*)\(", re.M)
CONST_RE = re.compile(r"^([A-Z][A-Z0-9_]*) = (\d+)$", re.M)


def top_defs(text):
    """[(name, start, end)] of top-level function definitions (end: start of the next top-level
    statement)."""
    lines = text.split("\n")
    offs = [0]
    for ln in lines:
        offs.append(offs[-1] + len(ln) + 1)
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r"def ([A-Za-z_][A-Za-z0-9_]*)\(", lines[i])
        if m:
            j = i + 1
            while j < len(lines) and (lines[j] == "" or lines[j][0] in " \t#"):
                j += 1
            # trailing blank lines / comments stay with the function
            out.append((m.group(1), offs[i], min(offs[j], len(text))))
            i = j
        else:
            i += 1
    return out


def body_insert_pos(text, start):
    """Offset of the first body line of the def at `start`, and that line's indentation."""
    p = start
    depth = 0
    # the header ends at the ':' that closes the def at bracket depth 0
    while p < len(text):
        c = text[p]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ":" and depth == 0:
            break
        p += 1
    nl = text.index("\n", p)
    if text[p + 1:nl].strip():
        return None  # one-line def
    q = nl + 1
    while True:
        e = text.index("\n", q)
        line = text[q:e]
        if line.strip():
            break
        q = e + 1
    indent = line[: len(line) - len(line.lstrip())]
    return q, indent


PAD_ITERS = 30


def pad_function(text, name, tag):
    """`name` with a short empty loop at the top of its body: same values, more operations, so
    everything that runs it takes a different number of ticks (a single extra operation is too
    little to move the printed score)."""
    for n, s, _e in top_defs(text):
        if n == name:
            r = body_insert_pos(text, s)
            if r is None:
                return None
            q, indent = r
            return text[:q] + f"{indent}for zz_ic_{tag} in range({PAD_ITERS}):\n{indent}{indent}pass\n" + text[q:]
    return None


def callees(text, name, defs):
    names = {n for n, _s, _e in defs}
    for n, s, e in defs:
        if n == name:
            body = text[s:e]
            found = []
            for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\b", body):
                c = m.group(1)
                if c in names and c != name and c not in found:
                    found.append(c)
            return found
    return []


def make_mutants(base, pure_names, max_each):
    """[(label, text)]"""
    out = []
    defs = top_defs(base)
    new_fn = "def zz_ic_new_{0}(a):\n    return a + {0}\n\n\n"
    # -- functions added at the start, in the middle and at the end (ids of everything after shift)
    if defs:
        for k, (label, idx) in enumerate((("start", 0), ("middle", len(defs) // 2), ("end", len(defs) - 1))):
            _n, s, e = defs[idx]
            at = e if label == "end" else s
            out.append((f"add-fn-{label}", base[:at] + new_fn.format(k + 1) + base[at:]))
        # -- two added, then (next mutant in the chain) one of them removed again
        _n, s, _e = defs[len(defs) // 3]
        two = base[:s] + new_fn.format(7) + new_fn.format(8) + base[s:]
        out.append(("add-two-fns", two))
        out.append(("remove-fn", base[:s] + new_fn.format(8) + base[s:]))
    # -- an existing function removed, when one is never mentioned outside its own definition
    n_removed = 0
    for n, s, e in defs:
        if len(re.findall(r"\b%s\b" % re.escape(n), base)) == 1:
            out.append((f"remove-unused-{n}", base[:s] + base[e:]))
            n_removed += 1
            if n_removed >= 2:
                break
    # -- adjacent functions swapped (reorder): at a few places
    picks = sorted({len(defs) // 5, len(defs) // 2, (4 * len(defs)) // 5})
    for i in picks:
        if 0 <= i < len(defs) - 1 and defs[i][2] == defs[i + 1][1]:
            (n1, s1, e1), (n2, s2, e2) = defs[i], defs[i + 1]
            out.append((f"reorder-{n1}-{n2}", base[:s1] + base[s2:e2] + base[s1:e1] + base[e2:]))
    # -- global constants changed
    consts = list(CONST_RE.finditer(base))
    step = max(1, len(consts) // max_each)
    for m in consts[::step][:max_each]:
        v = int(m.group(2))
        out.append((f"const-{m.group(1)}", base[: m.start(2)] + str(v + 1) + base[m.end(2):]))
    # -- memoized functions, their callees, and the callees of those
    seen = set()
    n_pure = n_c1 = n_c2 = 0
    for p in pure_names:
        if n_pure < max_each:
            t = pad_function(base, p, "p")
            if t:
                out.append((f"pure-{p}", t))
                n_pure += 1
        for c in callees(base, p, defs):
            if c not in seen and n_c1 < max_each:
                seen.add(c)
                t = pad_function(base, c, "c")
                if t:
                    out.append((f"callee-{c}-of-{p}", t))
                    n_c1 += 1
            for c2 in callees(base, c, defs):
                if c2 not in seen and c2 != p and n_c2 < max_each:
                    seen.add(c2)
                    t = pad_function(base, c2, "d")
                    if t:
                        out.append((f"callee2-{c2}-of-{c}-of-{p}", t))
                        n_c2 += 1
    # -- a function nothing memoized runs (the common edit), and module-level code
    for n, _s, _e in reversed(defs):
        if n not in seen and n not in pure_names:
            t = pad_function(base, n, "u")
            if t:
                out.append((f"other-{n}", t))
                break
    out.append(("module-code", base + "\nzz_ic_tail = 1\n"))
    return out


# ---- running ----------------------------------------------------------------------------------
class Runner:
    def __init__(self, a, work):
        self.a = a
        self.work = work
        self.n_runs = 0
        self.fail = []
        self.jit_same = 0
        self.jit_diff = 0
        self.entry_name = os.path.basename(a.entry)
        self.script_name = os.path.basename(a.script)

    def _run(self, d, env_extra):
        env = dict(os.environ)
        env["TFWR_RUN_CACHE"] = "0"
        env.update(env_extra)
        cmd = [self.a.bin, self.entry_name, "--seed", "1", "--seeds", str(self.a.seeds), "--jobs", str(self.a.jobs), "--brief"]
        if self.a.cpus:
            cmd = ["taskset", "-c", self.a.cpus] + cmd
        self.n_runs += 1
        try:
            p = subprocess.run(cmd, cwd=d, env=env, capture_output=True, timeout=self.a.timeout)
        except subprocess.TimeoutExpired:
            return b"--timeout--\n"
        return p.stdout + b"\n--stderr--\n" + p.stderr + b"\n--rc %d--\n" % p.returncode

    def reference(self, d):
        return self._run(d, {"TFWR_JIT_CACHE": "0", "TFWR_PURE_DISK": "0", "TFWR_PROG_CACHE": "0"})

    def cached(self, d, cdir, extra=None):
        env = {
            "TFWR_PROG_CACHE_DIR": f"{cdir}/prog",
            "TFWR_JIT_CACHE_DIR": f"{cdir}/jit",
            "TFWR_PURE_DISK_DIR": f"{cdir}/pure",
        }
        if self.a.no_depcheck:
            env["TFWR_IC_TEST_NO_DEPCHECK"] = "1"
        if extra:
            env.update(extra)
        return self._run(d, env)

    def jit_check(self, chain, label, d, cdir, refs):
        """One run with TFWR_JIT_INHERIT_CHECK=1 on the chain's second cache directory."""
        got = self.cached(d, cdir, {"TFWR_JIT_INHERIT_CHECK": "1"})
        lines = got.split(b"\n")
        m = None
        for ln in lines:
            mm = re.match(rb"\[jit-inherit-check\] same=(\d+) MISMATCH=(\d+)", ln)
            if mm:
                m = mm
        plain = b"\n".join(ln for ln in lines if not ln.startswith(b"[jit-inherit-check]"))
        same, diff = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        self.jit_same += same
        self.jit_diff += diff
        if m is None or diff or plain != refs[d]:
            self.fail.append((chain, label, "jit-check"))
            bad = os.path.join(self.work, f"FAIL_{chain}_{label}_jitcheck".replace("/", "_"))
            with open(bad + ".got", "wb") as f:
                f.write(got)
            print(f"  MISMATCH {chain} {label} jit-check (records differing: {diff}): {bad}.got", flush=True)
        elif self.a.verbose:
            print(f"  ok   {chain:8} {label} jit-check: {same} inheritable records identical", flush=True)

    def version_dir(self, tag, script, entry):
        d = os.path.join(self.work, "v", tag)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, self.script_name), "wb") as f:
            f.write(script)
        with open(os.path.join(d, self.entry_name), "wb") as f:
            f.write(entry)
        return d

    def check(self, chain, label, d, cdir, refs):
        """Run the version in `d` on the chain's cache directory RUNS times; compare with the
        reference."""
        if d not in refs:
            refs[d] = self.reference(d)
        ref = refs[d]
        ok = True
        for i in range(self.a.runs):
            got = self.cached(d, cdir)
            if got != ref:
                ok = False
                self.fail.append((chain, label, i + 1))
                bad = os.path.join(self.work, f"FAIL_{chain}_{label}_{i + 1}".replace("/", "_"))
                with open(bad + ".ref", "wb") as f:
                    f.write(ref)
                with open(bad + ".got", "wb") as f:
                    f.write(got)
                print(f"  MISMATCH {chain} {label} run {i + 1}: {bad}.ref / .got", flush=True)
        if self.a.verbose:
            print(f"  {'ok  ' if ok else 'FAIL'} {chain:8} {label}", flush=True)
        if self.a.jit_check:
            self.jit_check(chain, label, d, cdir + "_jitcheck", refs)
        return ok


def pure_function_names(runner, d, cdir):
    """Names of the functions the memo recorded (or tried to record) in a run."""
    out = runner.cached(d, cdir, {"TFWR_PURE_STATS": "1"}).decode("utf-8", "replace")
    rows = []
    # "  fid=266 m6_blk_worker   hits=   80 ops_skip=   1448716 recs=    0 ops_rec=   0 aborts=   0"
    for m in re.finditer(r"fid=\s*\d+\s+(\S+)\s+hits=\s*(\d+)\s+ops_skip=\s*\d+\s+(?:recs|misses)=\s*(\d+)", out):
        # entries first (most hits first), then functions that only ever aborted (heuristic state)
        has_entries = int(m.group(2)) + int(m.group(3)) > 0
        rows.append((0 if has_entries else 1, -int(m.group(2)), m.group(1)))
    names = []
    for _e, _h, n in sorted(rows):
        if n not in names:
            names.append(n)
    return names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bin", required=True, help="simulator binary to test")
    ap.add_argument("--repo", default=None, help="git repository holding the script (default: the one this file is in)")
    ap.add_argument("--script", default="run_reset.py")
    ap.add_argument("--entry", default="run_reset_lb.py")
    ap.add_argument("--versions", type=int, default=32, help="committed versions in the history chain")
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--runs", type=int, default=2, help="runs of each version on the chain's caches")
    ap.add_argument("--max-each", type=int, default=6, help="mutants per kind")
    ap.add_argument("--cpus", default="", help="taskset CPU list for every run")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--work", default=None, help="work directory (default: a temporary one)")
    ap.add_argument("--keep", action="store_true", help="keep the work directory")
    ap.add_argument("--jit-check", action="store_true", help="also compile-and-compare every inheritable JIT record")
    ap.add_argument("--no-depcheck", action="store_true", help="run the simulator with dependency checks off: mismatches are expected")
    ap.add_argument("--skip-history", action="store_true")
    ap.add_argument("--skip-mutants", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    a.bin = os.path.abspath(a.bin)
    repo = a.repo or git(HERE, "rev-parse", "--show-toplevel").decode().strip()

    work = a.work or tempfile.mkdtemp(prefix="ic_difftest_")
    os.makedirs(work, exist_ok=True)
    r = Runner(a, work)
    refs = {}
    counts = {}
    try:
        hist = history(repo, a.script, a.entry, a.versions)
        if not hist:
            print("no history for", a.script)
            return 1
        if not a.skip_history:
            cdir = os.path.join(work, "cache_history")
            n = 0
            for sha, s, e in reversed(hist):
                d = r.version_dir("h_" + sha, s, e)
                r.check("history", sha, d, cdir, refs)
                n += 1
            counts["history"] = n
            print(f"history: {n} versions ({n - 1} adjacent edits), {len([f for f in r.fail if f[0] == 'history'])} mismatching runs", flush=True)
        if not a.skip_mutants:
            cdir = os.path.join(work, "cache_mutants")
            _sha, base, entry = hist[0]
            dbase = r.version_dir("m_base", base, entry)
            r.check("mutants", "base", dbase, cdir, refs)
            pure = pure_function_names(r, dbase, cdir)
            muts = make_mutants(base.decode(), pure, a.max_each)
            kinds = {}
            visible = 0
            for i, (label, text) in enumerate(muts):
                d = r.version_dir(f"m_{i:03d}", text.encode(), entry)
                r.check("mutants", label, d, cdir, refs)
                # a mutant whose own result equals the unedited script's cannot show stale reuse
                visible += refs[d] != refs[dbase]
                # back to the unedited script: it now inherits from the mutant
                r.check("mutants", "base-after-" + label, dbase, cdir, refs)
                k = label.split("-")[0]
                kinds[k] = kinds.get(k, 0) + 1
            counts["mutants"] = len(muts)
            print(f"mutants: {len(muts)} ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}); {visible} of them change the output; memoized functions seen: {len(pure)}; "
                  f"{len([f for f in r.fail if f[0] == 'mutants'])} mismatching runs", flush=True)
    finally:
        if not a.keep and not r.fail and a.work is None:
            shutil.rmtree(work, ignore_errors=True)
    summary = f"{counts.get('history', 0)} history versions, {counts.get('mutants', 0)} mutants, {r.n_runs} runs, seeds={a.seeds} jobs={a.jobs}"
    if a.jit_check:
        summary += f", jit-check: {r.jit_same} inheritable records identical, {r.jit_diff} differing"
    if a.no_depcheck:
        summary += ", DEPENDENCY CHECKS OFF (mismatches expected)"
    if r.fail:
        print(f"DIFFTEST FAILED: {len(r.fail)} mismatching runs ({summary}); see {work}")
        return 1
    print(f"DIFFTEST OK: 0 mismatches ({summary})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
