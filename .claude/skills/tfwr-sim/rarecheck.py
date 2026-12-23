#!/usr/bin/env python3
"""rarecheck.py OLD.py NEW.py [--seeds N] [--seed S] : does an edit bring rare crashes or hangs?

Same question as simulating OLD and NEW on N whole runs and counting failures, for a fraction of the
runs. A pool on disk keeps, for every seed of a version, the run's result and which rarely run
blocks of statements ("regions") it entered. NEW runs only where that says something can happen:

  local edit   every changed statement sits in regions that many runs never enter. A seed whose OLD
               run never got to a changed place runs the same instructions in NEW, so its result is
               OLD's. Only the other seeds are simulated, and the answer is exact: as if all N had
               run, down to the mean time difference.
  broad edit   (nearly) every run reaches the change, or it cannot be followed (module level,
               signatures, variable scopes). NEW runs on about F*N seeds (--sample F, default 0.1),
               picked so that seeds whose earlier run entered rare regions come first: with --sync's
               random streams many of them do so again. The result is an estimate (failures weighted
               by 1/chance), and the `worth` line says how good the pick was. Measured: 10% of the
               seeds hold 72% of the rare events after edits to the late game, 30% after an edit all
               over the script (5%: 62% and 20%). --full runs all N seeds.

The first check of a script nothing is known about simulates NEW on all N seeds. After that every
check leaves NEW's pool behind for the next one: exact after a local edit, a full run or --record;
after a sampled check the other seeds keep their old record as a guess, good for picking seeds only.
Each broad edit makes the guesses a little worse: refresh them with --record now and then.

Failed runs do not stop a batch. The limit per run is CPU time (60 s, a run takes ~0.05 s), so an
overloaded machine does not look like a hang; a run over it is reported as `slow`. Every local check
also simulates --audit seeds (default 64) whose result was taken over from OLD and compares all
reported numbers; any difference is printed, nothing is saved, and the exit code is 2.

  --plain        the game's random streams, not --sync's (own pool; broad checks then need --full)
  --record       only simulate the seeds NEW.py's pool lacks (one script): rarecheck.py --record main.py
  --why          print the regions an edit touches and stop
  --jobs J       parallel runs (default 4)
  --pool DIR     default ~/.cache/tfwr_rarecheck
Exit code: 0 no failures in NEW, 1 failures, 2 audit mismatch or unusable setup.
"""
import argparse, ast, builtins, collections, difflib, hashlib, json, math, os, random, struct, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
STATUS = ['ok', 'slow', 'error', 'short', 'crash']
GUESS = 255                     # status of a record that is an earlier version's
FIXED = struct.Struct('<iBdQ')  # seed, status, time, result hash
ALWAYS = -1                     # region number: assume every run enters it
SAMPLE = 96                     # runs that decide which regions of an unknown script are rare
COMMON = 0.5                    # a region entered by more of the runs than this is not recorded
BATCH = 1024                    # seeds per simulator process (its memory grows ~0.6 MB a run)
NEST = 0.7                      # nor one entered this often (or more) when its parent region is


# ---- the script as regions ---------------------------------------------------------------------
def leaves(s):
    """may control leave the block inside statement s, so that what follows s is not reached?"""
    if isinstance(s, (ast.Return, ast.Break, ast.Continue)):
        return True
    if isinstance(s, (ast.FunctionDef, ast.ClassDef)):
        return False
    return any(leaves(c) for b in blocks(s) for c in b)


def blocks(s):
    return [getattr(s, f) for f in ('body', 'orelse') if isinstance(getattr(s, f, None), list) and getattr(s, f)]


class Script:
    """start[line]: for every statement inside a function, the line its region starts on;
    parent[region line]: the region around it (0: the function's entry)"""

    def __init__(self, path):
        self.path = path
        self.text = open(path, encoding='utf-8').read()
        self.md5 = hashlib.md5(self.text.encode()).hexdigest()
        self.lines = self.text.split('\n')
        self.tree = ast.parse(self.text)
        self.start, self.parent, self.funcs = {}, {}, {}
        self.entry = None
        for s in self.tree.body:
            if isinstance(s, ast.FunctionDef):
                self.funcs[s.name] = s
                self.walk(s.body, 0)
        last = self.tree.body[-1]
        if isinstance(last, ast.Expr) and isinstance(last.value, ast.Call) and isinstance(last.value.func, ast.Name) and last.value.func.id in self.funcs:
            self.entry = self.funcs[last.value.func.id].body[0].lineno

    def walk(self, stmts, outer):
        cur = None
        for s in stmts:
            if s.lineno in self.start:      # shares a line with the statement around it
                cur = self.start[s.lineno]
            if cur is None:
                cur = s.lineno
                self.parent[cur] = outer
            self.start[s.lineno] = cur
            for b in blocks(s):
                self.walk(b, cur)
            if leaves(s):
                outer, cur = cur, None

    def src(self, s):
        return '\n'.join(self.lines[s.lineno - 1:s.end_lineno])


# ---- what an edit can reach ----------------------------------------------------------------------
def dump(n):
    return ast.dump(n) if n is not None else ''


def header(s):
    """a compound statement without its blocks"""
    if isinstance(s, (ast.If, ast.While)):
        return type(s).__name__ + dump(s.test)
    if isinstance(s, ast.For):
        return 'For' + dump(s.target) + dump(s.iter)
    return None


def scopes(f):
    """({name: (parameter, assigned here, declared global)} of every name f mentions, nested functions)"""
    params = {x.arg for x in f.args.args}
    names, stored, glob, inner = set(params), set(), set(), []
    todo = list(f.body)
    while todo:
        x = todo.pop()
        if isinstance(x, ast.FunctionDef):
            stored.add(x.name)
            names.add(x.name)
            inner.append((x.lineno, x.name, x))
            todo += x.args.defaults
            continue
        if isinstance(x, ast.Global):
            glob |= set(x.names)
            names |= set(x.names)
        elif isinstance(x, ast.Name):
            names.add(x.id)
            if not isinstance(x.ctx, ast.Load):
                stored.add(x.id)
        todo += ast.iter_child_nodes(x)
    return {n: (n in params, n in stored, n in glob) for n in names}, [(n, scopes(x)) for _, n, x in sorted(inner, key=lambda i: i[0])]


def scope_same(a, b):
    """every name of a means the same in b (b may have more names, unless a has nested functions:
    there the simulator tracks what calling a local costs by the variable's number)"""
    if a[1] and a[0].keys() != b[0].keys() or any(b[0].get(k, v) != v for k, v in a[0].items()) or len(a[1]) != len(b[1]):
        return False
    return all(x[0] == y[0] and scope_same(x[1], y[1]) for x, y in zip(a[1], b[1]))


def global_stores(script):
    """names a function assigns through `global`"""
    out = set()
    for f in script.funcs.values():
        g = {n for x in ast.walk(f) if isinstance(x, ast.Global) for n in x.names}
        if g:
            out |= {x.id for x in ast.walk(f) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) and x.id in g}
            out |= {x.name for x in ast.walk(f) if isinstance(x, ast.FunctionDef) and x.name in g}
    return out


def diff(old, new):
    """(why the edit cannot be followed or None, trigger lines in OLD: the edit matters only to runs
    that get to one of them, {line in NEW: line in OLD} for the statements both have)"""
    why = None
    def top(s):
        return [('def', x.name, dump(x.args), len(x.decorator_list)) if isinstance(x, ast.FunctionDef) else dump(x) for x in s.tree.body]
    if top(old) != top(new):
        why = 'module-level code, a definition or a signature changed'
    elif len(old.funcs) != sum(isinstance(x, ast.FunctionDef) for x in old.tree.body):
        why = 'a function is defined twice'
    moved = global_stores(old) ^ global_stores(new)
    if moved & (set(old.funcs) | set(dir(builtins))):
        why = 'a function name became (or stopped being) assigned: %s' % ', '.join(sorted(moved))
    triggers, same = set(), {}

    def keep(a, b):
        for x, y in zip(ast.walk(a), ast.walk(b)):
            if isinstance(x, ast.stmt):
                same[y.lineno] = x.lineno

    def run(a, b, around):
        """a, b: a block in OLD and NEW; around: line of the statement that holds it"""
        da, db = [dump(x) for x in a], [dump(x) for x in b]
        for op, i, j, k, l in difflib.SequenceMatcher(None, da, db, autojunk=False).get_opcodes():
            if op == 'equal':
                for x, y in zip(a[i:j], b[k:l]):
                    keep(x, y)
                continue
            while i < j and k < l and header(a[i]) is not None and header(a[i]) == header(b[k]):
                x, y = a[i], b[k]
                same[y.lineno] = x.lineno
                run(x.body, y.body, x.lineno)
                if x.orelse or y.orelse:
                    run(x.orelse, y.orelse, x.lineno)
                i, k = i + 1, k + 1
            if i == j and k == l:
                continue
            # control at the first statement that differs; at the end of a block: its last statement
            t = a[i].lineno if i < len(a) else a[-1].lineno if a else around
            triggers.add(t)

    for name, f in old.funcs.items():
        g = new.funcs.get(name)
        if g is None:
            continue
        if old.src(f) == new.src(g) or dump(f) == dump(g):
            keep(f, g)
            continue
        if not scope_same(scopes(f), scopes(g)):
            triggers.add(f.body[0].lineno)
        run(f.body, g.body, f.body[0].lineno)
    return why, triggers, same


# ---- the pool --------------------------------------------------------------------------------------
class Pool:
    """regions: number -> line it starts on (0: gone from this version). at[line]: region number of a
    region's first line, or ALWAYS. runs[seed] = (status, time, hash, bytes with one bit per region).
    fails[seed] = message"""

    def __init__(self, path, script):
        self.path, self.script = path, script
        self.lines, self.at, self.runs, self.fails = [], None, {}, {}

    def load(self):
        try:
            data = open(self.path, 'rb').read()
        except OSError:
            return self
        head, _, body = data.partition(b'\n')
        h = json.loads(head)
        self.lines, self.fails = h['lines'], {int(k): v for k, v in h['fails'].items()}
        self.at = {int(l): r for l, r in h['at'].items()}
        w, n = h['width'], FIXED.size
        for o in range(0, len(body), n + w):
            seed, st, t, hs = FIXED.unpack_from(body, o)
            self.runs[seed] = (st, t, hs, body[o + n:o + n + w])
        return self

    def save(self):
        w = (len(self.lines) + 7) // 8
        head = {'script': self.script.path, 'width': w, 'lines': self.lines, 'at': self.at,
                'fails': {str(k): v for k, v in self.fails.items()}}
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(self.path))
        with os.fdopen(fd, 'wb') as f:
            f.write(json.dumps(head).encode() + b'\n')
            f.write(b''.join(FIXED.pack(s, r[0], r[1], r[2]) + r[3].ljust(w, b'\0') for s, r in sorted(self.runs.items())))
        os.replace(tmp, self.path)

    def region(self, line):
        """the recorded region that is entered whenever the statement on `line` begins"""
        r = self.at.get(self.script.start.get(line, 0), ALWAYS)
        return r

    def count(self, r):
        return sum((x[3][r >> 3] >> (r & 7)) & 1 for x in self.runs.values() if len(x[3]) > r >> 3)

    def hits(self, seed, regions):
        b = self.runs[seed][3]
        return any(r >> 3 < len(b) and b[r >> 3] >> (r & 7) & 1 for r in regions)


def bits(b):
    b, v = int.from_bytes(b, 'little'), []
    while b:
        low = b & -b
        v.append(low.bit_length() - 1)
        b ^= low
    return v


class Sim:
    def __init__(self, args):
        self.cmd = ['cargo', '+nightly', '-Zscript', args.sim] if args.sim.endswith('.rs') else [args.sim]
        self.jobs, self.sync, self.n, self.wall = args.jobs, args.sync, 0, 0.0
        self.tmp = tempfile.TemporaryDirectory(prefix='rarecheck')

    def once(self, script, seeds, lines):
        d = self.tmp.name
        out = os.path.join(d, 'out')
        if os.path.exists(out):
            os.remove(out)
        open(os.path.join(d, 'seeds'), 'w').write('\n'.join(map(str, seeds)))
        open(os.path.join(d, 'lines'), 'w').write('\n'.join(map(str, sorted(lines))))
        env = dict(os.environ, TFWR_CHECK_OUT=out, TFWR_CHECK_SEEDS=os.path.join(d, 'seeds'), TFWR_PROBES=os.path.join(d, 'lines'))
        t = time.time()
        p = subprocess.run(self.cmd + [script.path, '--leaderboard', 'fastest_reset', '--jobs', str(self.jobs)] + ['--sync'] * self.sync,
                           env=env, capture_output=True, text=True)
        self.wall += time.time() - t
        res = {}
        if os.path.exists(out):
            for l in open(out, encoding='utf-8', errors='replace'):
                f = l.rstrip('\n').split('\t')
                if len(f) == 7:
                    res[int(f[1])] = (STATUS.index(f[2]), float(f[3]), int(f[4], 16), [int(x) for x in f[5].split(',') if x], f[6])
        return res, p

    def run(self, script, seeds, lines):
        """{seed: (status, time, hash, lines hit, message)}: every seed, whatever happens to a run"""
        seeds, res = list(seeds), {}
        if len(seeds) > BATCH:
            for i in range(0, len(seeds), BATCH):
                res.update(self.run(script, seeds[i:i + BATCH], lines))
            return res
        self.n += len(seeds)
        lines = set(lines) | ({script.entry} if script.entry else set())
        todo, tries = seeds, 0
        while todo:
            got, p = self.once(script, todo, lines)
            if not got and tries == 0 and p.returncode not in (0, 1) and len(todo) > 1 and p.returncode > 0:
                sys.exit('the simulator did not run (exit %d):\n%s' % (p.returncode, p.stderr[-1500:]))
            res.update(got)
            left = [s for s in todo if s not in res]
            if left and len(todo) == 1:     # alone in its process and still no result
                res[todo[0]] = (4, 0.0, 0, [], 'the simulator died (exit %d): %s' % (p.returncode, p.stderr[-200:].replace('\n', ' | ')))
                left = []
            if left and (tries >= 2 or len(left) <= 2 * self.jobs):
                for s in left:
                    got, p = self.once(script, [s], lines)
                    res[s] = got.get(s) or (4, 0.0, 0, [], 'the simulator died (exit %d): %s' % (p.returncode, p.stderr[-200:].replace('\n', ' | ')))
                left = []
            todo, tries = left, tries + 1
        if script.entry:
            lost = [s for s, r in res.items() if r[0] == 0 and script.entry not in r[3]]
            if lost:
                sys.exit('the probe on the entry function was not hit (seed %d): is the script running on the slow path?' % lost[0])
        return res


def absorb(pool, res):
    """add runs whose hits are line numbers"""
    w = (len(pool.lines) + 7) // 8
    for s, (st, t, h, hit, msg) in res.items():
        b = bytearray(w)
        for l in hit:
            r = pool.at.get(l, ALWAYS)
            if r != ALWAYS:
                b[r >> 3] |= 1 << (r & 7)
        pool.runs[s] = (st, t, h, bytes(b))
        pool.fails.pop(s, None)
        if st:
            pool.fails[s] = msg


def learn(pool, sim, seeds):
    """a script nothing is known about: find its rare regions on a few runs with every region probed"""
    sc = pool.script
    res = sim.run(sc, seeds[:SAMPLE], sc.parent)
    n = max(1, sum(r[0] == 0 for r in res.values()))
    cnt = collections.Counter(l for r in res.values() if r[0] == 0 for l in r[3])
    choose(pool, {l: cnt[l] / n for l in sc.parent})


def choose(pool, freq):
    """number the regions worth recording: rare ones, unless they say no more than the one around"""
    pool.lines, pool.at = [], {}
    near = {0: ALWAYS}      # region line -> recorded region line that stands for it
    for l in sorted(pool.script.parent):
        p = near[pool.script.parent[l]]
        if freq[l] > COMMON or p != ALWAYS and freq[l] >= NEST * freq[p]:
            near[l] = p
        else:
            near[l] = l
            pool.at[l] = len(pool.lines)
            pool.lines.append(l)
    for l, p in near.items():
        if l and p != l:
            pool.at[l] = ALWAYS if p == ALWAYS else pool.at[p]


def carry(old, new, same):
    """number NEW's regions like OLD's; a region that starts in new code gets a number of its own"""
    new.lines, new.at = [0] * len(old.lines), {}
    for l in sorted(new.script.parent):
        if l in same:
            r = old.region(same[l])
        else:
            r = None
        if r is None:
            r = len(new.lines)
            new.lines.append(l)
        elif r != ALWAYS and same[l] == old.lines[r]:
            new.lines[r] = l
        new.at[l] = r


def probes(pool):
    """lines to probe: the line each recorded region starts on. Where an edit has removed that line,
    the first line of every region that was counted under it instead"""
    return [l for l, r in pool.at.items() if r != ALWAYS and pool.lines[r] in (0, l)]


def prune(pool):
    """regions of new code that turn out to be common are not worth a probe"""
    runs = [x for x in pool.runs.values() if x[0] != GUESS]
    n = len(runs)
    cnt = [0] * len(pool.lines)
    for x in runs:
        for r in bits(x[3]):
            cnt[r] += 1
    for l, r in pool.at.items():
        if r != ALWAYS and cnt[r] > COMMON * n:
            pool.at[l] = ALWAYS
    live = set(pool.at.values())
    pool.lines = [l if r in live else 0 for r, l in enumerate(pool.lines)]


# ---- which seeds ------------------------------------------------------------------------------------
class Picker:
    """chance[seed] to be simulated: K / (runs that enter the rarest region its record has) plus a
    small floor; K is such that the chances add up to share * len(seeds)"""

    def __init__(self, pool, seeds, share):
        self.share, self.floor, self.total = share, share * 0.25, len(seeds)
        self.sets = {s: bits(pool.runs[s][3]) for s in seeds if s in pool.runs}
        self.cnt = collections.Counter(r for v in self.sets.values() for r in v)
        n = collections.Counter(self.rarest(s) for s in self.sets)
        lo, hi = 0.0, float(len(seeds))
        for _ in range(50):
            self.k = (lo + hi) / 2
            tot = sum(c * min(1.0, self.floor + self.k / q) for q, c in n.items()) + share * (len(seeds) - len(self.sets))
            lo, hi = (self.k, hi) if tot < share * len(seeds) else (lo, self.k)
        self.chance = {s: self.of(s) for s in seeds}

    def rarest(self, s, but=()):
        return min((self.cnt[r] for r in self.sets[s] if r not in but), default=self.total)

    def of(self, s, but=()):
        return min(1.0, self.floor + self.k / self.rarest(s, but)) if s in self.sets else self.share

    def worth(self, pool, picked):
        """The share of rare events such a pick holds, estimated from those it does hold. An event: a
        run of NEW enters a region that 16 or fewer of the records had. It is taken for one the
        records know nothing about: its own region and those inside it do not count towards the
        seed's chance. (Within 0.01 of the truth from full runs after late edits, within ~0.2 after
        an edit all over the script.)"""
        inside = collections.defaultdict(set)
        for l, r in pool.at.items():
            q = l
            while q:
                if pool.at[q] != ALWAYS:
                    inside[pool.at[q]].add(r)
                q = pool.script.parent[q]
        seen = collections.defaultdict(list)
        for s in picked:
            for r in bits(pool.runs[s][3]):
                if 0 < self.cnt[r] <= 16:
                    seen[r].append(s)
        got = tot = 0.0
        for r, v in seen.items():
            got += sum(self.of(s, inside[r]) / self.chance[s] for s in v)
            tot += sum(1 / self.chance[s] for s in v)
        return got / tot if tot else self.share


# ---- main ------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scripts', nargs='+')
    ap.add_argument('--seeds', type=int, default=32768)
    ap.add_argument('--seed', type=int, default=20000000)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--sample', type=float, default=0.1)
    ap.add_argument('--full', action='store_true')
    ap.add_argument('--audit', type=int, default=64)
    ap.add_argument('--plain', action='store_true')
    ap.add_argument('--record', action='store_true')
    ap.add_argument('--why', action='store_true')
    ap.add_argument('--pool', default=os.path.expanduser('~/.cache/tfwr_rarecheck'))
    ap.add_argument('--sim', default=os.path.join(HERE, 'tfwr_sim.rs'))
    a = ap.parse_args()
    a.sync = not a.plain
    if len(a.scripts) != (1 if a.record else 2):
        ap.error('needs OLD.py NEW.py, or --record and one script')
    t0 = time.time()
    seeds = list(range(a.seed, a.seed + a.seeds))
    sim = Sim(a)

    def pool_of(sc):
        return Pool(os.path.join(a.pool, sc.md5 + ('.sync' if a.sync else '')), sc).load()

    def simulate(todo):
        if np.at is None:
            learn(np, sim, seeds)
        absorb(np, sim.run(new, todo, probes(np)))

    def exact(pool, s):
        return s in pool.runs and pool.runs[s][0] != GUESS

    new = Script(a.scripts[-1])
    np = pool_of(new)
    if a.record:
        simulate([s for s in seeds if not exact(np, s)])
        prune(np)
        np.save()
        return report(np, seeds, sim, t0, {})
    old = Script(a.scripts[0])
    op = pool_of(old)
    why, triggers, same = diff(old, new)
    if op.at is None:
        why = why or 'no pool of %s yet' % old.path
    regs = {ALWAYS if op.at is None else op.region(t) for t in triggers}
    if not why and ALWAYS in regs:
        why = 'line %s is reached by most runs' % ', '.join([str(t) for t in sorted(triggers) if op.region(t) == ALWAYS][:5])
    if a.why:
        print('broad edit: ' + why if why else 'local edit')
        for t in sorted(triggers) if op.at else ():
            r = op.region(t)
            print('line %d of OLD: %s' % (t, 'most runs' if r == ALWAYS else 'region from line %d, entered by %d of %d recorded runs' % (op.lines[r], op.count(r), len(op.runs))))
        return 0
    if np.at is None and op.at is not None:
        carry(op, np, same)
    todo = [s for s in seeds if not exact(np, s)]
    if why:
        if a.full or op.at is None or a.sample >= 1:
            print('broad edit (%s): NEW runs on all seeds' % why)
            simulate(todo)
            prune(np)
            np.save()
            return report(np, seeds, sim, t0, op.runs)
        if a.plain:
            ap.error('a broad edit (%s) with --plain needs --full: the records predict nothing there' % why)
        by = Picker(op, seeds, a.sample)
        p = by.chance
        rng = random.Random(new.md5)
        pick = [s for s in seeds if rng.random() < p[s]]
        print('broad edit (%s): %d of %d seeds picked' % (why, len(pick), len(seeds)))
        guess(op, np, todo)
        simulate([s for s in pick if not exact(np, s)])
        worth = by.worth(np, pick)
        prune(np)
        np.save()
        rc = report(np, pick, sim, t0, op.runs)
        bad = [s for s in pick if np.runs[s][0]]
        print('estimated failures if all %d had run: %.1f ± %.1f' % (len(seeds), sum(1 / p[s] for s in bad), math.sqrt(sum((1 - p[s]) / p[s] ** 2 for s in bad))))
        print('worth: a rare event had a %.0f%% chance to be among the picked seeds (%.0f%% in a random pick): like a full check of %d seeds' % (100 * worth, 100 * len(pick) / len(seeds), worth * len(seeds)))
        return rc
    hit = [s for s in todo if s not in op.runs or op.hits(s, regs)]
    hs = set(hit)
    taken = [s for s in todo if s not in hs and exact(op, s)]
    left = [s for s in todo if s not in hs and not exact(op, s)]
    print('local edit: %d of %d seeds get to it' % (len(hit), len(todo)))
    audit = random.Random(new.md5).sample(taken, min(a.audit, len(taken)))
    got = sim.run(new, hit + audit, probes(np))
    bad = [s for s in audit if got[s][:3] != op.runs[s][:3]]
    for s in taken:
        np.runs[s] = op.runs[s]
        if s in op.fails:
            np.fails[s] = op.fails[s]
    guess(op, np, left)
    absorb(np, got)
    if not bad:
        np.save()
        print('audit: %d seeds taken over from OLD simulated again, all identical' % len(audit))
    if left:
        print('%d seeds have no simulated result in OLD either (after a sampled check); by their guess the edit does not matter to them' % len(left))
    rc = report(np, [s for s in seeds if exact(np, s)], sim, t0, op.runs)
    if bad:
        print('AUDIT: %d of %d seeds that should not have changed did: %s' % (len(bad), len(audit), bad[:10]))
        print('(a simulator whose results changed since the pool was made also does this; nothing was saved)')
        return 2
    return rc


def guess(op, np, seeds):
    for s in seeds:
        if s in op.runs and s not in np.runs:
            np.runs[s] = (GUESS, 0.0, 0, op.runs[s][3])


def report(np, seeds, sim, t0, old):
    ok = [np.runs[s] for s in seeds if np.runs[s][0] == 0]
    bad = [s for s in seeds if np.runs[s][0]]
    print('%s: %d seeds, mean %.3f s, %d failed' % (np.script.path, len(seeds), sum(r[1] for r in ok) / max(1, len(ok)), len(bad)))
    seen = [s for s in seeds if s in old and old[s][0] != GUESS]
    d = [np.runs[s][1] - old[s][1] for s in seen if old[s][0] == 0 and np.runs[s][0] == 0]
    if d:
        print('against OLD on %d of them: %d changed, mean difference %+.4f s; OLD failed on %d' % (len(seen), sum(x != 0 for x in d), sum(d) / len(d), sum(old[s][0] != 0 for s in seen)))
    for s in bad[:40]:
        print('  FAILED seed %d (%s%s): %s' % (s, STATUS[np.runs[s][0]], ', OLD: ' + STATUS[old[s][0]] if s in seen else '', np.fails.get(s, '')[:240]))
    print('%d simulator runs, %.1f s in the simulator, %.1f s in all' % (sim.n, sim.wall, time.time() - t0))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
