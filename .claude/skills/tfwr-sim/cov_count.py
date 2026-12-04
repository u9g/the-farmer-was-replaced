#!/usr/bin/env python3
"""cov_count.py seeds.tsv script.py [unl.tsv] [--top 40] [--z 4] [--max-values 8]

The "one more round" detector. For every line whose per-run count takes only a few distinct values
(2..max-values) across seeds - round, lap, snake and retry counters - it reports the count distribution,
the slope of run time on the count (seconds per extra execution, with z) and `cost` = slope x (mean count -
smallest count): the seconds per average run that go with running the line more often than the luckiest
seeds do. Lines with the same counts on every seed are merged. With unl.tsv the stretch whose time moves
most per extra execution is named. Like cov_time.py this shows what goes together, not what causes what."""
import sys, collections, statistics as st, math
args = sys.argv[1:]
def opt(name, d):
    if name in args:
        i = args.index(name); v = float(args[i + 1]); del args[i:i + 2]; return v
    return d
top = int(opt('--top', 40)); zmin = opt('--z', 4.0); maxv = int(opt('--max-values', 8))
src = open(args[1]).read().split('\n')
T = {}; cnt = collections.defaultdict(dict)
for ln in open(args[0]):
    p = ln.rstrip('\n').split('\t')
    if float(p[1]) < 0: continue
    s = int(p[0]); T[s] = float(p[1])
    for kv in p[2:]:
        l, c = kv.split(':'); cnt[int(l)][s] = int(c)
seeds = sorted(T); n = len(seeds); y = [T[s] for s in seeds]; my = st.mean(y)
stretch = collections.defaultdict(dict)
if len(args) > 2:
    rows = collections.defaultdict(list)
    f = open(args[2]); next(f)
    for ln in f:
        sd, u, lv, t = ln.rstrip('\n').split('\t'); rows[int(sd)].append((u + lv, float(t)))
    for s, v in rows.items():
        p = 0.0
        for l, t in v: stretch[l][s] = t - p; p = t
def slope(x, yy):
    mx = st.mean(x); m2 = st.mean(yy)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0: return 0.0, 0.0
    b = sum((a - mx) * (c - m2) for a, c in zip(x, yy)) / sxx
    res = sum((c - m2 - b * (a - mx)) ** 2 for a, c in zip(x, yy))
    return b, math.sqrt(res / max(len(x) - 2, 1) / sxx)
groups = collections.defaultdict(list)
for l, d in cnt.items():
    x = tuple(d.get(s, 0) for s in seeds)
    vals = set(x)
    if 2 <= len(vals) <= maxv and max(collections.Counter(x).values()) <= 0.99 * n: groups[x].append(l)
out = []
for x, ls in groups.items():
    b, se = slope(x, y)
    if se == 0 or abs(b / se) < zmin: continue
    out.append((b * (st.mean(x) - min(x)), b, se, x, sorted(ls)))
out.sort(key=lambda o: -abs(o[0]))
print('%d runs; %d counter-like line groups, %d with |z| >= %.1f' % (n, len(groups), len(out), zmin))
print('%7s %8s %6s  %s' % ('cost', 's/extra', 'z', 'lines | count: share of runs | stretch'))
for cost, b, se, x, ls in out[:top]:
    dist = collections.Counter(x)
    ds = ' '.join('%d:%.0f%%' % (v, 100 * c / n) for v, c in sorted(dist.items()))
    where = ''
    if stretch:
        best = None
        for l, d in stretch.items():
            idx = [i for i, s in enumerate(seeds) if s in d]
            if len(idx) < n * 0.9: continue
            bb, _ = slope([x[i] for i in idx], [d[seeds[i]] for i in idx])
            if best is None or abs(bb) > abs(best[1]): best = (l, bb)
        if best: where = ' | %s %+.2fs/extra' % best
    rng = '%d-%d' % (ls[0], ls[-1]) if len(ls) > 1 else str(ls[0])
    print('%+7.2f %+8.2f %+6.1f  L%s (%d): %s | %s%s' % (cost, b, b / se, rng, len(ls), src[ls[0] - 1].strip()[:50], ds, where))
