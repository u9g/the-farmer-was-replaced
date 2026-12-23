#!/usr/bin/env python3
"""rarecheck_test.py SCRIPT.py [--mutants K] [--seeds N] [--seed S] : is rarecheck.py's shortcut exact?

Makes K random edits in rarely run blocks of SCRIPT (delete, repeat, change a number, insert statements,
swap an `if`'s sense), simulates every seed of every mutant in full, and checks that
  - each seed rarecheck.py would take over from SCRIPT's pool has the very same result (all reported
    numbers, by hash) in the full run, and enters the same recorded regions;
  - the pool rarecheck.py would write equals the pool of the full run.
Options --pool, --sim, --jobs, --plain as in rarecheck.py. Exit code 1 on any difference."""
import argparse, ast, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rarecheck as R


def mutate(sc, pool, rng, n):
    freq = {r: pool.count(r) for r in range(len(pool.lines)) if pool.lines[r]}
    stmts = [x for f in sc.funcs.values() for x in ast.walk(f) if isinstance(x, ast.stmt) and not isinstance(x, (ast.FunctionDef, ast.Global))]
    rare = [x for x in stmts if pool.region(x.lineno) in freq and 0 < freq[pool.region(x.lineno)] < 0.4 * n]
    while True:
        s = rng.choice(rare)
        lines = list(sc.lines)
        i, j = s.lineno - 1, s.end_lineno
        pad = lines[i][:len(lines[i]) - len(lines[i].lstrip('\t'))]
        kind = rng.choice(['delete', 'repeat', 'number', 'insert', 'compute', 'negate'])
        if kind == 'delete':
            lines[i:j] = [pad + 'pass']
        elif kind == 'repeat' and R.header(s) is None and not R.leaves(s):
            lines[j:j] = lines[i:j]
        elif kind == 'insert':
            lines[i:i] = [pad + 'zz_new = 1', pad + 'if zz_new == 2:', pad + '\treturn 7']
        elif kind == 'compute':
            lines[i:i] = [pad + 'for zz_i in range(%d):' % rng.choice([1, 30, 400]), pad + '\tzz_new = zz_i + 1']
        elif kind == 'negate' and isinstance(s, ast.If) and lines[i].strip().startswith('if ') and lines[i].endswith(':') and s.test.end_lineno == s.lineno:
            lines[i] = pad + 'if not (' + lines[i].strip()[3:-1] + '):'
        elif kind == 'number':
            nums = [x for x in ast.walk(s) if isinstance(x, ast.Constant) and type(x.value) is int and x.end_lineno == x.lineno]
            if not nums:
                continue
            x = rng.choice(nums)
            l = lines[x.lineno - 1].encode()
            lines[x.lineno - 1] = (l[:x.col_offset] + str(x.value + rng.choice([-1, 1, 2])).replace('-1', '(-1)').encode() + l[x.end_col_offset:]).decode()
        else:
            continue
        try:
            ast.parse('\n'.join(lines))
        except SyntaxError:
            continue
        return kind, s.lineno, freq[pool.region(s.lineno)], '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--mutants', type=int, default=12)
    ap.add_argument('--seeds', type=int, default=2048)
    ap.add_argument('--seed', type=int, default=20000000)
    ap.add_argument('--rng', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--plain', action='store_true')
    ap.add_argument('--pool', default=os.path.expanduser('~/.cache/tfwr_rarecheck'))
    ap.add_argument('--sim', default=os.path.join(R.HERE, 'tfwr_sim.rs'))
    a = ap.parse_args()
    a.sync = not a.plain
    sim, rng, wrong = R.Sim(a), random.Random(a.rng), 0
    sc = R.Script(a.script)
    pool = R.Pool(os.path.join(a.pool, sc.md5 + ('.sync' if a.sync else '')), sc).load()
    seeds = [s for s in range(a.seed, a.seed + a.seeds) if s in pool.runs]
    print('%d seeds with a record' % len(seeds))
    for k in range(a.mutants):
        kind, line, n, text = mutate(sc, pool, rng, len(pool.runs))
        path = os.path.join(sim.tmp.name, 'mutant%d.py' % k)
        open(path, 'w').write(text)
        new = R.Script(path)
        why, trig, same = R.diff(sc, new)
        assert why is None, why
        regs = {pool.region(t) for t in trig}
        if R.ALWAYS in regs:
            print('%2d %-8s line %5d: broad' % (k, kind, line))
            continue
        full = R.Pool('', new)
        R.carry(pool, full, same)
        R.absorb(full, sim.run(new, seeds, R.probes(full)))
        hit = {s for s in seeds if pool.hits(s, regs)}
        w = len(full.runs[seeds[0]][3])
        diff = [s for s in seeds if s not in hit and (full.runs[s][:3] != pool.runs[s][:3])]
        # a region number OLD had and NEW still probes must agree on the seeds taken over
        live = [r for r, l in enumerate(pool.lines) if l and full.lines[r]]
        off = [s for s in seeds if s not in hit and any(full.hits(s, [r]) != pool.hits(s, [r]) for r in live)]
        new_only = [s for s in seeds if s not in hit and any(full.hits(s, [r]) for r in range(len(pool.lines), len(full.lines)))]
        moved = sum(full.runs[s][:3] != pool.runs[s][:3] for s in hit)
        wrong += bool(diff or off or new_only)
        print('%2d %-8s line %5d: region in %4d runs, %4d seeds to simulate, %4d of them changed, %d failed; taken over: %d results differ, %d records differ%s'
              % (k, kind, line, n, len(hit), moved, len(full.fails), len(diff), len(set(off) | set(new_only)), '  <-- WRONG %s' % (diff + off + new_only)[:5] if diff or off or new_only else ''), flush=True)
    print('%d mutants wrong' % wrong)
    return wrong > 0


if __name__ == '__main__':
    sys.exit(main())
