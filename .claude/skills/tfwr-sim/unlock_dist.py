#!/usr/bin/env python3
"""unlock_dist.py unl.tsv [stretch | from:to ...]

unl.tsv is the UNLOCK_TSV output of `tfwr_sim.rs ... --audit` (seed, unlock, level, time).
No extra arguments: one line per unlock stretch (time since the previous unlock) with mean, median,
p10, p90, max, mean-median, mean-p10, tail3sd (seconds per average run lost by seeds more than
3 robust sd above the stretch median) and sd.
stretch (e.g. megafarm2): histogram of that stretch plus its slowest and fastest seeds.
from:to (e.g. trees3:carrots2, start:megafarm1): the same statistics over a span of unlocks."""
import sys, collections, statistics as st
rows = collections.defaultdict(list)
f = open(sys.argv[1]); next(f)
for ln in f:
    seed, u, lv, t = ln.rstrip('\n').split('\t')
    rows[int(seed)].append((u + lv, float(t)))
seeds = sorted(rows)
T = {s: dict(rows[s]) for s in seeds}
d = collections.defaultdict(dict); prev = {}
for s in seeds:
    p = 0.0; pl = 'start'
    for l, t in rows[s]:
        d[l][s] = t - p; prev.setdefault(l, collections.Counter())[pl] += 1; p = t; pl = l
q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(p * len(xs)))]
def stats(v, n):
    m, md, sd = st.mean(v), st.median(v), st.pstdev(v)
    mad = st.median(abs(x - md) for x in v) * 1.4826
    tail = sum(x - md for x in v if x > md + 3 * max(mad, 0.05)) / n
    return m, md, q(v, .1), q(v, .9), max(v), m - md, m - q(v, .1), tail, sd
HDR = '%-26s %5s %8s %8s %8s %8s %8s %7s %7s %7s %6s' % ('stretch', 'n', 'mean', 'median', 'p10', 'p90', 'max', 'mn-med', 'mn-p10', 'tail3sd', 'sd')
ROW = '%-26s %5d %8.2f %8.2f %8.2f %8.2f %8.2f %7.2f %7.2f %7.2f %6.2f'
args = sys.argv[2:]
if not args:
    order = sorted(d, key=lambda l: st.mean(T[s][l] for s in d[l]))
    ts = [rows[s][-1][1] for s in seeds]
    print('runs %d total mean %.2f median %.2f p10 %.2f p90 %.2f sd %.2f' % (len(ts), st.mean(ts), st.median(ts), q(ts, .1), q(ts, .9), st.pstdev(ts)))
    print(HDR)
    tot = 0
    for l in order:
        v = list(d[l].values())
        if len(v) < 20: continue
        r = stats(v, len(seeds)); tot += r[7]
        print(ROW % ((l, len(v)) + r))
    print('sum tail3sd %.2f (stretches that trade time with a neighbour count twice: check spans)' % tot)
    sys.exit()
spans = [a for a in args if ':' in a]
if spans: print(HDR)
for a in spans:
    x, y = a.split(':')
    v = [T[s][y] - (T[s][x] if x != 'start' else 0) for s in seeds if y in T[s] and (x == 'start' or x in T[s])]
    print(ROW % ((x + ' -> ' + y, len(v)) + stats(v, len(seeds))))
for l in [a for a in args if ':' not in a]:
    xs = sorted(d[l].items(), key=lambda kv: kv[1]); v = [x for _, x in xs]
    print(l, 'n', len(v), 'mean %.2f median %.2f' % (st.mean(v), st.median(v)), 'previous unlock', prev[l].most_common(3))
    lo, hi = q(v, .01), q(v, .99); w = max((hi - lo) / 30, 0.05)
    h = collections.Counter(int((x - lo) / w) for x in v if lo <= x <= hi)
    for b in range(31): print('  %8.2f %5d %s' % (lo + b * w, h[b], '#' * (h[b] * 200 // len(v))))
    print('  slowest', [(s, round(x, 1)) for s, x in xs[-8:]]); print('  fastest', [(s, round(x, 1)) for s, x in xs[:5]])
