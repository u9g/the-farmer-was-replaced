#!/usr/bin/env python3
"""cov_time.py seeds.tsv script.py [unl.tsv] [--min-frac 0.01] [--top 40]

Which branches go with slow runs. seeds.tsv is the COV_SEEDS output of tfwr_sim.rs (one row per run:
seed, run time, line:count ...). Lines are grouped into blocks that ran on exactly the same seeds.
For every block that ran on some seeds but not all, the rarer side is reported: runs% = share of
runs on that side, side = whether those runs `run` or `skip` the block, delta = their mean run time
minus the other runs', its standard error and z, cost = runs% x delta = seconds per average run
that go with the rare side (--z sets the |z| cut, default 4: with ~1000 blocks |z| < 4 is noise). With unl.tsv (UNLOCK_TSV) the unlock stretch whose time differs most is named.
A block is a symptom or a cause: replay one of the listed seeds with EVT_TRACE to tell."""
import sys, collections, statistics as st, math
args = sys.argv[1:]
def opt(name, d):
    if name in args:
        i = args.index(name); v = float(args[i + 1]); del args[i:i + 2]; return v
    return d
minf = opt('--min-frac', 0.01); top = int(opt('--top', 40)); zmin = opt('--z', 4.0)
src = open(args[1]).read().split('\n')
T = {}; hits = collections.defaultdict(set)
for ln in open(args[0]):
    p = ln.rstrip('\n').split('\t')
    if float(p[1]) < 0: continue
    s = int(p[0]); T[s] = float(p[1])
    for kv in p[2:]:
        hits[int(kv.split(':')[0])].add(s)
seeds = sorted(T); n = len(seeds); allT = [T[s] for s in seeds]; mu = st.mean(allT); tot = sum(allT); tot2 = sum(x * x for x in allT)
stretch = {}
if len(args) > 2:
    rows = collections.defaultdict(list)
    f = open(args[2]); next(f)
    for ln in f:
        sd, u, lv, t = ln.rstrip('\n').split('\t'); rows[int(sd)].append((u + lv, float(t)))
    for s, v in rows.items():
        p = 0.0; stretch[s] = {}
        for l, t in v: stretch[s][l] = t - p; p = t
blocks = collections.defaultdict(list)
for l, ss in hits.items():
    if minf * n <= len(ss) <= (1 - minf) * n: blocks[frozenset(ss)].append(l)
out = []
for ss, ls in blocks.items():
    k = len(ss); a = [T[s] for s in ss]; sa = sum(a); sa2 = sum(x * x for x in a)
    ma = sa / k; mb = (tot - sa) / (n - k)
    va = max(sa2 / k - ma * ma, 0); vb = max((tot2 - sa2) / (n - k) - mb * mb, 0)
    se = math.sqrt(va / k + vb / (n - k)); d = ma - mb
    if k * 2 > n:
        rare = frozenset(s for s in seeds if s not in ss); out.append(((n - k) / n * -d, -d, se, n - k, sorted(ls), rare, 'skip'))
    else:
        out.append((k / n * d, d, se, k, sorted(ls), ss, 'run'))
out.sort(key=lambda o: -abs(o[0]))
print('%d runs, mean %.2f s; %d blocks ran on %.0f%%..%.0f%% of runs' % (n, mu, len(out), minf * 100, (1 - minf) * 100))
print('%7s %7s %6s %6s %6s %-4s %s' % ('cost', 'delta', 'se', 'z', 'runs%', 'side', 'lines (first line of the block) | stretch that differs most | example seeds'))
shown = 0
for cost, d, se, k, ls, ss, side in out:
    if se == 0 or abs(d / se) < zmin: continue
    where = ''
    if stretch:
        labs = collections.Counter()
        for s in seeds:
            for l in stretch.get(s, {}): labs[l] += 1
        best = None
        for l, c in labs.items():
            a = [stretch[s][l] for s in ss if l in stretch.get(s, {})]; b = [stretch[s][l] for s in seeds if s not in ss and l in stretch.get(s, {})]
            if len(a) < 3 or len(b) < 3: continue
            dd = st.mean(a) - st.mean(b)
            if best is None or abs(dd) > abs(best[1]): best = (l, dd)
        if best: where = ' | %s %+.1fs' % best
    rng = '%d-%d' % (ls[0], ls[-1]) if len(ls) > 1 else str(ls[0])
    ex = sorted(ss, key=lambda s: -T[s])[:3]
    print('%+7.2f %+7.2f %6.2f %+6.1f %5.1f%% %-4s L%s (%d lines): %s%s | %s' % (cost, d, se, d / se, 100 * k / n, side, rng, len(ls), src[ls[0] - 1].strip()[:60], where, ex))
    shown += 1
    if shown >= top: break
