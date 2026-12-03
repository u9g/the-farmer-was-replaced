import sys, collections
f, dr, T0, T1 = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
cur = None
for ln in open(f):
    p = ln.split()
    if p[0] == 'TLU': 
        t=float(p[1])
        if T0<=t<=T1: print('UNLOCK', p[2], p[3], t)
        continue
    if int(p[1]) != dr: continue
    a, b = float(p[2]), float(p[3])
    if b < T0 or a > T1: continue
    fn = p[5]; c = p[4]
    if cur and cur[2] == fn and abs(a - cur[1]) < 1e-3:
        cur[1] = b; cur[3][c] += b - a
    else:
        if cur: print(f'{cur[0]:.3f}-{cur[1]:.3f} {cur[1]-cur[0]:6.3f} {cur[2]:18s} ' + ' '.join(f'{k}{v:.2f}' for k, v in sorted(cur[3].items())))
        cur = [a, b, fn, collections.Counter({c: b - a})]
if cur: print(f'{cur[0]:.3f}-{cur[1]:.3f} {cur[1]-cur[0]:6.3f} {cur[2]:18s} ' + ' '.join(f'{k}{v:.2f}' for k, v in sorted(cur[3].items())))
