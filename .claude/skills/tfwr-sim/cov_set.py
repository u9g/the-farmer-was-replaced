#!/usr/bin/env python3
"""cov_set.py seeds.tsv unl.tsv LINE [run|skip]: per unlock stretch, mean time of the runs that run (or skip)
LINE minus the other runs' (cumulative too), to see where a branch's runs lose or gain their time."""
import sys, collections, statistics as st
line = int(sys.argv[3]); side = sys.argv[4] if len(sys.argv) > 4 else 'run'
T = {}; hit = set()
for ln in open(sys.argv[1]):
    p = ln.rstrip('\n').split('\t'); s = int(p[0]); T[s] = float(p[1])
    for kv in p[2:]:
        if kv.startswith(str(line) + ':'): hit.add(s)
rows = collections.defaultdict(list)
f = open(sys.argv[2]); next(f)
for ln in f:
    sd, u, lv, t = ln.rstrip('\n').split('\t'); rows[int(sd)].append((u + lv, float(t)))
A = hit if side == 'run' else set(T) - hit; B = set(T) - A
print('%d runs %s line %d, %d do not; run time %+.2f s' % (len(A), side, line, len(B), st.mean(T[s] for s in A) - st.mean(T[s] for s in B)))
d = collections.defaultdict(dict); at = collections.defaultdict(dict)
for s, v in rows.items():
    p = 0.0
    for l, t in v: d[l][s] = t - p; at[l][s] = t; p = t
order = sorted(d, key=lambda l: st.mean(at[l].values()))
for l in order:
    a = [d[l][s] for s in A if s in d[l]]; b = [d[l][s] for s in B if s in d[l]]
    if len(a) < 2 or len(b) < 2: continue
    ca = st.mean(at[l][s] for s in A if s in at[l]) - st.mean(at[l][s] for s in B if s in at[l])
    dd = st.mean(a) - st.mean(b)
    if abs(dd) >= 0.3: print('  %-14s %+7.2f  (cumulative %+7.2f)  %s' % (l, dd, ca, '#' * int(abs(dd) * 2)))
