#!/usr/bin/env python3
"""Differential test of the incremental simulator caches.

The compiled-program, pure-memo and JIT disk caches reuse per-function units from the cache of
the version of a script that was run before. This test checks that doing so never changes a
result: every run made on caches left behind by a DIFFERENT version of the script must print
exactly (stdout + stderr, byte for byte) what a run with all three caches switched off prints.

Three chains of edits are run, each in one cache directory that is never cleared, as in real use:

  history   the last N committed versions of the script, oldest to newest
  mutants   the newest version, then one mutant after another, returning to the newest version
            between mutants: functions added (start / middle / end), removed, renamed and
            reordered, global constants changed and added, a global written by a function added,
            memoized ("pure") functions changed, and callees of memoized functions changed (one
            and two calls deep). Before some mutants the compiled-program cache alone is deleted:
            the next program is then numbered afresh while the other caches still hold files of
            the old numbering.
  synth     a small script whose memoized functions are handed function values and return them
            and their names; its functions are swapped, renamed, removed and added, with and
            without the compiled-program cache deleted in between.

A new version of a script keeps the function and global ids of the version before it. --scramble N
additionally runs the newest version N times, each on fresh caches, with the ids assigned in a
random order (TFWR_IC_TEST_SCRAMBLE): ids must never show in a result.

Every version is run RUNS times in a row (the first run inherits from the previous version, the
later ones run on what the first wrote), and each run is compared with the reference.

With --jit-check every version is run once more, on a second cache directory per chain, with
TFWR_JIT_INHERIT_CHECK=1: each function whose machine code would have been inherited is compiled
instead and compared with the inherited record byte for byte. Any difference fails the test.

--dep-audit runs every version once more on fresh caches with TFWR_JIT_DEP_AUDIT=1: each function
is compiled again with every table row its dependency hash does not cover changed, and the two
results must be the same bytes.

Switches that break the simulator on purpose; the test is then EXPECTED to fail (it shows that the
test can fail):
  --no-depcheck   TFWR_IC_TEST_NO_DEPCHECK=1: inherit without checking dependencies
  --no-namecheck  TFWR_IC_TEST_NO_NAMECHECK=1: take memo entries over without checking that
                  function ids stand for the same names (the synth chain fails)
  --narrow-deps   TFWR_IC_TEST_NARROW_DEPS=1: leave the rows of the globals a function names out of
                  its dependency hash (--jit-check and --dep-audit fail)

  ic_difftest.py --bin /path/to/tfwr_sim [--versions 32] [--seeds 4] [--jobs 1] [--runs 2]
                 [--script run_reset.py] [--entry run_reset_lb.py] [--cpus 0-2] [--keep]
                 [--jit-check] [--dep-audit] [--scramble N]
                 [--no-depcheck] [--no-namecheck] [--narrow-deps]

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
    # -- a global constant added at the start and in the middle, and a global that a function writes
    #    (each shifts the numbering of the globals mentioned after it, and of one kind of them)
    if defs:
        out.append(("addglobal-start", "ZZ_IC_G0 = 12345\n" + base))
        _n, s, _e = defs[len(defs) // 2]
        out.append(("addglobal-middle", base[:s] + "ZZ_IC_G1 = 54321\n\n\n" + base[s:]))
        _n, s, _e = defs[len(defs) // 4]
        out.append(("addglobal-rw", base[:s] + "def zz_ic_setg(v):\n    global zz_ic_gw\n    zz_ic_gw = v\n\n\n" + base[s:]))
    # -- a function renamed everywhere (the old id is retired, a new one is made)
    n_ren = 0
    for n, s, e in defs[len(defs) // 3:]:
        cnt = len(re.findall(r"\b%s\b" % re.escape(n), base))
        if 2 <= cnt <= 6 and ("'" + n + "'") not in base and ('"' + n + '"') not in base:
            out.append((f"rename-{n}", re.sub(r"\b%s\b" % re.escape(n), n + "_zzr", base)))
            n_ren += 1
            if n_ren >= 2:
                break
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


# ---- synthetic script -------------------------------------------------------------------------
SYNTH_NAME = "ic_synth.py"
SYNTH_HEAD = """# Synthetic script of ic_difftest.py. Its memoized functions (heavy, heavy_call, table) are handed
# function values, return them, and return their names: what a memo entry holds of a function it
# never ran is its id, and what a script can see of it is its name. The edits made to this script
# move names between ids whenever the simulator numbers a version afresh, so an entry taken over
# from a version with another numbering shows up as a wrong name, a wrong callee or a wrong sum.
# (This comment also keeps the file above the size from which programs are cached on disk.)
"""
SYNTH_FUNCS = {
    "helper_a": "def helper_a(x):\n    return x + 1\n\n\n",
    "helper_b": "def helper_b(x):\n    return x + 2\n\n\n",
    "helper_c": "def helper_c(x):\n    return x * 3\n\n\n",
    "heavy": "def heavy(f, n):\n    s = 0\n    for i in range(n):\n        s += i * 2 + 1\n    return (s, str(f), f)\n\n\n",
    "heavy_call": "def heavy_call(f, n):\n    s = 0\n    for i in range(n):\n        s += f(i)\n    return s\n\n\n",
    "table": "def table(n):\n    d = {}\n    for f in HELPERS:\n        d[f] = len(d)\n    out = []\n    for k in d:\n        out.append(str(k))\n    t = 0\n    for i in range(n):\n        t += i\n    return (out, t, d)\n\n\n",
    "zz_new": "def zz_new(x):\n    return x - 7\n\n\n",
}
SYNTH_MAIN = """SCALE = 300
for rnd in range(3):
    for f in HELPERS:
        r = heavy(f, SCALE)
        quick_print(rnd, r[0], r[1], str(r[2]), r[2](rnd))
        quick_print(heavy_call(f, SCALE))
    quick_print(table(SCALE))
fs = set()
for f in HELPERS:
    fs.add(f)
names = []
for f in fs:
    names.append(str(f))
quick_print(names)
"""


def synth_text(order, helpers, tag=""):
    t = SYNTH_HEAD + (f"# {tag}\n" if tag else "")
    for n in order:
        t += SYNTH_FUNCS.get(n) or SYNTH_FUNCS[n.split("=")[0]].replace(n.split("=")[0], n.split("=")[1])
    names = [h.split("=")[1] if "=" in h else h for h in helpers]
    return t + "HELPERS = [" + ", ".join(names) + "]\n" + SYNTH_MAIN


def synth_chain():
    """[(label, text, delete the compiled-program cache first)]"""
    base_order = ["helper_a", "helper_b", "helper_c", "heavy", "heavy_call", "table"]
    abc = ["helper_a", "helper_b", "helper_c"]
    base = synth_text(base_order, abc)
    swap = ["helper_b", "helper_a", "helper_c", "heavy", "heavy_call", "table"]
    ren = ["helper_a", "helper_b", "helper_c=helper_z", "heavy", "heavy_call", "table"]
    out = [
        ("base", base, False),
        ("swap-ab", synth_text(swap, abc), False),
        ("base-2", base, False),
        # numbered afresh: helper_b now has the id helper_a has in the files of the other caches
        ("swap-ab-fresh", synth_text(swap, abc, "a"), True),
        ("base-3", base, False),
        ("rename-c", synth_text(ren, ["helper_a", "helper_b", "helper_c=helper_z"]), False),
        ("remove-b", synth_text(["helper_a", "helper_c", "heavy", "heavy_call", "table"], ["helper_a", "helper_c"]), False),
        ("add-first", synth_text(["zz_new"] + base_order, ["zz_new"] + abc), False),
        ("add-first-fresh", synth_text(["zz_new"] + base_order, ["zz_new"] + abc, "b"), True),
        ("rotate-fresh", synth_text(["helper_c", "helper_a", "helper_b", "heavy", "heavy_call", "table"], abc, "c"), True),
        ("rotate-order", synth_text(base_order, ["helper_c", "helper_a", "helper_b"], "d"), False),
        ("base-4", base, False),
    ]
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
        self.audited = set()
        self.audit_same = 0
        self.audit_diff = 0
        self.n_scramble = 0
        self.entry_name = os.path.basename(a.entry)
        self.script_name = os.path.basename(a.script)

    def _run(self, d, env_extra):
        env = dict(os.environ)
        env["TFWR_RUN_CACHE"] = "0"
        env.update(env_extra)
        synth = os.path.exists(os.path.join(d, SYNTH_NAME))
        if synth:
            cmd = [self.a.bin, SYNTH_NAME, "--seed", "1", "--seeds", "1", "--jobs", "1"]
        else:
            cmd = [self.a.bin, self.entry_name, "--seed", "1", "--seeds", str(self.a.seeds), "--jobs", str(self.a.jobs), "--brief"]
        if self.a.cpus:
            cmd = ["taskset", "-c", self.a.cpus] + cmd
        self.n_runs += 1
        try:
            p = subprocess.run(cmd, cwd=d, env=env, capture_output=True, timeout=self.a.timeout)
        except subprocess.TimeoutExpired:
            return b"--timeout--\n"
        out = p.stdout
        if synth and not self.a.synth_times:
            # The time stamp quick_print puts in front of a line is left out for the synthetic
            # script: right after a memoized call it is a few ticks off against a run that executes
            # the call (seen with the memo in memory against TFWR_PURE_MEMO=0, and with the memo on
            # disk against the memo in memory), in simulators from before per-function reuse as
            # well, and with no edit involved. What this chain is for is the values printed.
            out = re.sub(rb"(?m)^\[ *[0-9.]+s\] ", b"", out)
        return out + b"\n--stderr--\n" + p.stderr + b"\n--rc %d--\n" % p.returncode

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
        if self.a.no_namecheck:
            env["TFWR_IC_TEST_NO_NAMECHECK"] = "1"
        if self.a.narrow_deps:
            env["TFWR_IC_TEST_NARROW_DEPS"] = "1"
        if extra:
            env.update(extra)
        return self._run(d, env)

    def dep_audit(self, chain, label, d, refs):
        """One run on fresh caches with TFWR_JIT_DEP_AUDIT=1."""
        cdir = os.path.join(self.work, "cache_audit")
        shutil.rmtree(cdir, ignore_errors=True)
        got = self.cached(d, cdir, {"TFWR_JIT_DEP_AUDIT": "1"})
        lines = got.split(b"\n")
        m = None
        for ln in lines:
            mm = re.match(rb"\[jit-dep-audit\] same=(\d+) DIFFERENT=(\d+)", ln)
            if mm:
                m = mm
        plain = b"\n".join(ln for ln in lines if not ln.startswith(b"[jit-dep-audit]"))
        same, diff = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        self.audit_same += same
        self.audit_diff += diff
        if m is None or diff or plain != refs[d]:
            self.fail.append((chain, label, "dep-audit"))
            bad = os.path.join(self.work, f"FAIL_{chain}_{label}_depaudit".replace("/", "_"))
            with open(bad + ".got", "wb") as f:
                f.write(got)
            print(f"  MISMATCH {chain} {label} dep-audit (functions whose code depends on uncovered rows: {diff}): {bad}.got", flush=True)
        elif self.a.verbose:
            print(f"  ok   {chain:8} {label} dep-audit: {same} compilations unchanged", flush=True)

    def scramble(self, chain, label, d, refs, n):
        """n runs on fresh caches with function and global ids assigned in a random order."""
        bad_n = 0
        for k in range(1, n + 1):
            cdir = os.path.join(self.work, "cache_scramble")
            shutil.rmtree(cdir, ignore_errors=True)
            for i in range(2):
                got = self.cached(d, cdir, {"TFWR_IC_TEST_SCRAMBLE": str(k)})
                if got != refs[d]:
                    bad_n += 1
                    self.fail.append((chain, label, f"scramble{k}"))
                    bad = os.path.join(self.work, f"FAIL_{chain}_{label}_scramble{k}_{i + 1}".replace("/", "_"))
                    with open(bad + ".ref", "wb") as f:
                        f.write(refs[d])
                    with open(bad + ".got", "wb") as f:
                        f.write(got)
                    print(f"  MISMATCH {chain} {label} scramble seed {k} run {i + 1}: {bad}.ref / .got", flush=True)
        self.n_scramble += n
        return bad_n

    def drop_prog_cache(self, cdir):
        """Deletes the compiled-program cache alone (both the chain's directory and its jit-check twin)."""
        for c in (cdir, cdir + "_jitcheck"):
            shutil.rmtree(os.path.join(c, "prog"), ignore_errors=True)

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
        if self.a.dep_audit and (chain, d) not in self.audited:
            self.audited.add((chain, d))
            self.dep_audit(chain, label, d, refs)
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
    ap.add_argument("--dep-audit", action="store_true", help="also compile every function again with the table rows its dependency hash leaves out changed")
    ap.add_argument("--scramble", type=int, default=0, help="runs of the newest version with ids assigned in a random order")
    ap.add_argument("--no-depcheck", action="store_true", help="run the simulator with dependency checks off: mismatches are expected")
    ap.add_argument("--no-namecheck", action="store_true", help="memo entries are taken over without the function-name check: mismatches are expected")
    ap.add_argument("--narrow-deps", action="store_true", help="dependency hashes leave out the rows of named globals: mismatches are expected")
    ap.add_argument("--skip-synth", action="store_true")
    ap.add_argument("--synth-times", action="store_true", help="compare the time stamps of the synthetic script's output too")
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
            fresh = 0
            for i, (label, text) in enumerate(muts):
                d = r.version_dir(f"m_{i:03d}", text.encode(), entry)
                if i % 5 == 3:
                    # the next program is numbered afresh; the other caches keep the old numbering
                    r.drop_prog_cache(cdir)
                    fresh += 1
                r.check("mutants", label, d, cdir, refs)
                # a mutant whose own result equals the unedited script's cannot show stale reuse
                visible += refs[d] != refs[dbase]
                # back to the unedited script: it now inherits from the mutant
                r.check("mutants", "base-after-" + label, dbase, cdir, refs)
                k = label.split("-")[0]
                kinds[k] = kinds.get(k, 0) + 1
            counts["mutants"] = len(muts)
            print(f"mutants: {len(muts)} ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}); {visible} of them change the output; memoized functions seen: {len(pure)}; "
                  f"{fresh} numbered afresh; {len([f for f in r.fail if f[0] == 'mutants'])} mismatching runs", flush=True)
            if a.scramble:
                bad = r.scramble("scramble", "newest", dbase, refs, a.scramble)
                print(f"scramble: {a.scramble} random numberings of the newest version, {bad} mismatching runs", flush=True)
        if not a.skip_synth:
            cdir = os.path.join(work, "cache_synth")
            chain = synth_chain()
            outs = set()
            for i, (label, text, drop) in enumerate(chain):
                d = os.path.join(work, "v", f"s_{i:02d}")
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, SYNTH_NAME), "wb") as f:
                    f.write(text.encode())
                if drop:
                    r.drop_prog_cache(cdir)
                r.check("synth", label, d, cdir, refs)
                outs.add(refs[d])
            counts["synth"] = len(chain)
            if a.scramble:
                d0 = os.path.join(work, "v", "s_00")
                bad = r.scramble("scramble", "synth", d0, refs, a.scramble)
                print(f"scramble: {a.scramble} random numberings of the synthetic script, {bad} mismatching runs", flush=True)
            print(f"synth: {len(chain)} versions ({len(outs)} different outputs), {len([f for f in r.fail if f[0] == 'synth'])} mismatching runs", flush=True)
    finally:
        if not a.keep and not r.fail and a.work is None:
            shutil.rmtree(work, ignore_errors=True)
    summary = f"{counts.get('history', 0)} history versions, {counts.get('mutants', 0)} mutants, {counts.get('synth', 0)} synthetic versions, {r.n_runs} runs, seeds={a.seeds} jobs={a.jobs}"
    if a.jit_check:
        summary += f", jit-check: {r.jit_same} inheritable records identical, {r.jit_diff} differing"
    if a.dep_audit:
        summary += f", dep-audit: {r.audit_same} compilations unchanged, {r.audit_diff} changed"
    if a.scramble:
        summary += f", scramble: {r.n_scramble} random numberings"
    if a.no_depcheck:
        summary += ", DEPENDENCY CHECKS OFF (mismatches expected)"
    if a.no_namecheck:
        summary += ", NAME CHECK OFF (mismatches expected)"
    if a.narrow_deps:
        summary += ", NARROW DEPENDENCY HASHES (mismatches expected)"
    if r.fail:
        print(f"DIFFTEST FAILED: {len(r.fail)} mismatching runs ({summary}); see {work}")
        return 1
    print(f"DIFFTEST OK: 0 mismatches ({summary})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
