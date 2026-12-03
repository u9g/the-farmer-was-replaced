import sys, collections
runs = collections.defaultdict(list)
for line in open(sys.argv[1]):
    if line.startswith(('GDB', 'GDF', 'GDM')):
        p = line.split()
        runs[p[1]].append(p)
COST = {'megafarm', 'leaderboard', 'mazes'}
agg = collections.defaultdict(list)
for seed, ev in runs.items():
    maze = None
    for p in ev:
        kind, t = p[0], float(p[2])
        if kind == 'GDM':
            if maze and maze['key']:
                agg[maze['key']].append(maze)
            maze = {'size': int(p[3].split('=')[1]), 't0': t, 'finds': [], 'key': None, 'ws0': float(p[4].split('=')[1])}
        elif kind == 'GDF' and maze:
            maze['finds'].append(t)
            n = float(p[5].split('=')[1])
            if maze['key'] is None:
                maze['key'] = (maze['size'], int(n))
        elif kind == 'GDB':
            u, l = p[3], int(p[4])
            g = float(p[5].split('=')[1])
            if u in COST:
                agg[('buy', u, l)].append((t, g, float(p[6].split('=')[1])))
    if maze and maze['key']:
        agg[maze['key']].append(maze)
for k, v in sorted(agg.items(), key=lambda kv: str(kv[0])):
    if k[0] == 'buy':
        print(k, 'n=%d at %.1fs  gold left after buy: mean %.0f min %.0f max %.0f  ws left %.0f' % (
            len(v), sum(x[0] for x in v) / len(v), sum(x[1] for x in v) / len(v), min(x[1] for x in v), max(x[1] for x in v), sum(x[2] for x in v) / len(v)))
for k, v in agg.items():
    if k[0] == 'buy':
        continue
    nf = [len(m['finds']) for m in v]
    dur = [m['finds'][-1] - m['t0'] for m in v]
    first = [m['finds'][0] - m['t0'] for m in v]
    print('maze size %s gold/find %s: mazes=%d finds %.1f (min %d max %d) make->last %.2fs make->first %.2fs' % (
        k[0], k[1], len(v), sum(nf) / len(nf), min(nf), max(nf), sum(dur) / len(dur), sum(first) / len(first)))
    q = []
    for m in v:
        f = m['finds']
        n = len(f)
        q.append([(f[min(n - 1, int(n * i / 10))] - m['t0']) for i in range(11)])
    print('   time to decile of finds:', ' '.join('%.1f' % (sum(x[i] for x in q) / len(q)) for i in range(11)))
    lg = [m['finds'][-1] - m['finds'][-2] for m in v if len(m['finds']) > 1]
    sg = [(m['finds'][-1] - m['finds'][len(m['finds'])//2]) / (len(m['finds']) - 1 - len(m['finds'])//2) for m in v if len(m['finds']) > 3]
    if lg:
        print('   last-find gap %.3f s, 2nd-half mean gap %.3f s' % (sum(lg) / len(lg), sum(sg) / max(1, len(sg))))
