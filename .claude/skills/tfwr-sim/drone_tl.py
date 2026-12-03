import sys, collections
f = sys.argv[1]
segs = []; unl = []
for ln in open(f):
    if ln.startswith('TL '):
        _, d, a, b, c, fn = ln.split()
        segs.append((int(d), float(a), float(b), c, fn))
    elif ln.startswith('TLU '):
        _, t, n, l = ln.split(); unl.append((float(t), n + str(l)))
unl.sort()
mode = sys.argv[2] if len(sys.argv) > 2 else 'sum'
if mode == 'sum':
    bounds = [(unl[i-1][0] if i else 0.0, unl[i][0], unl[i][1]) for i in range(len(unl))]
    for t0, t1, name in bounds:
        if t1 - t0 < 0.5 and name.startswith('dino'): continue
        agg = collections.Counter(); cls = collections.Counter(); alive = collections.Counter()
        for d, a, b, c, fn in segs:
            o = min(b, t1) - max(a, t0)
            if o > 0:
                agg[(c, fn)] += o; cls[c] += o
        print(f'== {name} {t0:.2f}-{t1:.2f} took {t1-t0:.2f}  act {cls["a"]:.1f} idle {cls["i"]:.1f} comp {cls["c"]:.1f} drone-s')
        for (c, fn), v in agg.most_common(14):
            print(f'   {c} {fn:24s} {v:7.1f}')
else:
    # gantt: tl.py file gantt T0 T1 step
    T0, T1, st = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    nb = int((T1 - T0) / st)
    ds = sorted(set(s[0] for s in segs))
    code = {}
    rows = {d: [' '] * nb for d in ds}
    occ = {d: [collections.Counter() for _ in range(nb)] for d in ds}
    for d, a, b, c, fn in segs:
        if b < T0 or a > T1: continue
        for k in range(max(0, int((a - T0) / st)), min(nb, int((b - T0) / st) + 1)):
            lo = T0 + k * st; o = min(b, lo + st) - max(a, lo)
            if o > 0: occ[d][k][(c, fn)] += o
    for d in ds:
        for k in range(nb):
            if occ[d][k]:
                (c, fn), v = occ[d][k].most_common(1)[0]
                if fn not in code: code[fn] = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'[len(code) % 36]
                ch = code[fn]
                rows[d][k] = ch.lower() if c == 'i' else (ch if c == 'a' else '.')
    for t, n in unl:
        if T0 <= t <= T1: print(f'   unlock {n} at bin {int((t-T0)/st)} (t={t:.2f})')
    for d in ds: print(f'{d:3d} ' + ''.join(rows[d]))
    print('  ' + ' '.join(f'{v}={k}' for k, v in code.items()))
