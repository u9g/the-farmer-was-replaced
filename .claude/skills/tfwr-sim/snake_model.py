# Offline model of the dinosaur snake on 16x16 with the game's exact apple rules (next apple cell
# pre-drawn from the cells free when the previous apple is left, redrawn when the head leaves it;
# hat cost 400 ticks/move, -3% per apple, floor 33). Runs a whole snake in ~1 s of Python, so a
# movement policy can be priced per tail-length bucket (moves per apple, modelled ticks incl. the
# policy's own compute) against the audit table of run_reset.py's play() before any game code is
# written.   python3 snake_model.py [snakes]     env: C_PM, C_TM (compute ticks per move), RETRY
#
# The policy modelled here is "lane mode": every 2x2 coarse cell is circulated counter-clockwise
# (even rows go east, odd rows west, even columns south, odd columns north), the coarse cells that
# hold body form a tree, and the body is always an arc of the closed tour around that tree. The
# tour successor is therefore always free: no safety search is needed, with coarse bookkeeping only
# (cst = last time the head was in a coarse cell, ecr = last crossing time of a coarse edge).
# Result (2026-12-04): moves/apple 28.0 at k 60-79 and 33.9 at k 80-119 (play(): 30.1 / 42.3), but
# its planning (greedy descent + one flood per apple + tour steps) costs 440-490 ticks per apple, so
# modelled time is +1.6 s / +3.8 s there and worse everywhere else. Free-compute ceiling of the
# framework (shortest lane-legal path every apple): 16.4 / 18.7 / 22.8 / 34.1 moves at k 20-39 /
# 40-59 / 60-79 / 80-119, far worse above 120. Not a win; kept as a tool for pricing other policies.
import sys, random, os
from collections import deque
N = 16
BUCKETS = [(0,20),(20,40),(40,60),(60,80),(80,120),(120,160),(160,200),(200,256)]
CUR_MV = [10.13,15.59,20.75,30.10,42.25,33.13,23.64,11.01]
CUR_T = [20.7,19.8,15.6,14.7,22.4,14.9,10.7,6.4]   # both snakes, seconds
TPS = 5320.0
C_PLAN_MOVE = float(os.environ.get('C_PM', 3))
C_TOUR_MOVE = float(os.environ.get('C_TM', 9))
C_GREEDY = 8.0; C_GREEDY0 = 15.0
C_FLOOD = 14.0; C_FLOOD0 = 20.0
C_APPLE = 25.0
RETRY = int(os.environ.get('RETRY', 4))
K0 = int(os.environ.get('K0', 0))
DX = (1, 0, -1, 0); DY = (0, 1, 0, -1)   # 0 E, 1 N, 2 W, 3 S
# parity -> (turn dir, exit dir)
PAR = {(0,0): (0, 3), (1,0): (1, 0), (1,1): (2, 1), (0,1): (3, 2)}
OPS = [400]
for _ in range(300):
    OPS.append(OPS[-1] - int(OPS[-1] * 0.03))

class Dead(Exception):
    pass

def run(seed, target=250):
    try:
        return run0(seed, target)
    except Dead:
        return None

def run0(seed, target=250):
    rng = random.Random(seed)
    stamp = [[-10**9] * N for _ in range(N)]
    cst = [[-10**9] * 8 for _ in range(8)]
    ecr = {}
    hx, hy = rng.randrange(N), rng.randrange(N)
    t = 0; k = 0
    stamp[hx][hy] = 0
    ax, ay = hx, hy
    def free_cells(ox, oy):
        r = []
        lo = t - k
        for x in range(N):
            sx = stamp[x]
            for y in range(N):
                if (x != ox or y != oy) and (x != ax or y != ay) and not (lo <= sx[y] <= t - 1):
                    r.append((x, y))
        return r
    nxt = rng.choice([c for c in free_cells(hx, hy) if c != (hx, hy)])
    mv = [0] * 256; ap = [0] * 256; tk = [0.0] * 256; cmp_ = [0.0] * 256
    stat = {'greedy_ok': 0, 'flood_ok': 0, 'fail': 0, 'inT': 0, 'same': 0, 'flood_nodes': 0}
    state = {'first': True}

    def empty(cx, cy, tau):
        return cst[cx][cy] < tau - k
    def edge_in(cx, cy, e, tau):
        return ecr.get((cx, cy, e), -10**9) >= tau - k

    def do_move(d, cost):
        nonlocal hx, hy, t, nxt
        ox, oy = hx, hy
        nx, ny = hx + DX[d], hy + DY[d]
        assert 0 <= nx < N and 0 <= ny < N, 'oob'
        if not stamp[nx][ny] < t + 1 - k:
            raise Dead()
        if not state['first'] and nxt == (ox, oy):
            fl = free_cells(ox, oy)
            if fl:
                nxt = rng.choice(fl)
        state['first'] = False
        ocx, ocy = ox >> 1, oy >> 1
        ncx, ncy = nx >> 1, ny >> 1
        if (ocx, ocy) != (ncx, ncy):
            cst[ocx][ocy] = t
            ecr[(ocx, ocy, d)] = t
            ecr[(ncx, ncy, (d + 2) % 4)] = t
        t += 1
        stamp[nx][ny] = t
        hx, hy = nx, ny
        mv[k - 1] += 1
        tk[k - 1] += OPS[k] + cost
        cmp_[k - 1] += cost

    def tour_step():
        td, ed = PAR[(hx & 1, hy & 1)]
        cx, cy = hx >> 1, hy >> 1
        if edge_in(cx, cy, ed, t):
            do_move(ed, C_TOUR_MOVE)
        else:
            do_move(td, C_TOUR_MOVE)

    def first_exits():
        # exits reachable by tour TURNs from the head: list of (turns, dir); stops at a forced exit
        res = []
        x, y = hx, hy
        cx, cy = hx >> 1, hy >> 1
        for j in range(4):
            td, ed = PAR[(x & 1, y & 1)]
            if edge_in(cx, cy, ed, t + j):
                break
            res.append((j, ed))
            x += DX[td]; y += DY[td]
        return res

    def plan(allow_flood=True):
        # returns list of dirs to the apple, or None. charges ticks into tk[k-1]
        cx, cy = hx >> 1, hy >> 1
        acx, acy = ax >> 1, ay >> 1
        fe = first_exits()
        if not fe:
            return None
        # greedy descent on coarse grid
        tk[k - 1] += C_GREEDY0
        best = None
        for (j, ed) in fe:
            # must reduce distance
            nx_, ny_ = cx + DX[ed], cy + DY[ed]
            if not (0 <= nx_ < 8 and 0 <= ny_ < 8):
                continue
            if abs(nx_ - acx) + abs(ny_ - acy) >= abs(cx - acx) + abs(cy - acy):
                continue
            if not empty(nx_, ny_, t + 1):
                continue
            # walk greedily
            path = [ed]
            px, py, hd = nx_, ny_, ed
            cost = j + 1
            ok = True
            while (px, py) != (acx, acy):
                tk[k - 1] += C_GREEDY
                cands = []
                for e, extra in (((hd - 1) % 4, 1), (hd, 2), ((hd + 1) % 4, 3)):
                    qx, qy = px + DX[e], py + DY[e]
                    if 0 <= qx < 8 and 0 <= qy < 8 and abs(qx - acx) + abs(qy - acy) < abs(px - acx) + abs(py - acy) and empty(qx, qy, t + 1):
                        cands.append((extra, e, qx, qy))
                if not cands:
                    ok = False
                    break
                extra, e, qx, qy = min(cands)
                path.append(e); cost += extra
                px, py, hd = qx, qy, e
            if ok and (best is None or cost < best[0]):
                best = (cost, j, path)
        if best is not None:
            stat['greedy_ok'] += 1
            return best[1], best[2]
        if not allow_flood:
            return None
        # flood from the apple's coarse cell over empty cells
        dist = {(acx, acy): 0}
        q = deque([(acx, acy)])
        targets = {}
        for (j, ed) in fe:
            nx_, ny_ = cx + DX[ed], cy + DY[ed]
            if 0 <= nx_ < 8 and 0 <= ny_ < 8 and empty(nx_, ny_, t + 1):
                targets[(nx_, ny_)] = (j, ed)
        nodes = 0
        found = None
        if targets:
            while q:
                c = q.popleft()
                nodes += 1
                if c in targets:
                    found = c
                    break
                for e in range(4):
                    qx, qy = c[0] + DX[e], c[1] + DY[e]
                    if 0 <= qx < 8 and 0 <= qy < 8 and (qx, qy) not in dist and empty(qx, qy, t + 1):
                        dist[(qx, qy)] = dist[c] + 1
                        q.append((qx, qy))
        tk[k - 1] += C_FLOOD0 + C_FLOOD * nodes
        stat['flood_nodes'] += nodes
        if found is None:
            stat['fail'] += 1
            return None
        # among targets reached at equal dist prefer fewer turns (only first found is used); descend
        j, ed = targets[found]
        path = [ed]
        px, py, hd = found[0], found[1], ed
        while (px, py) != (acx, acy):
            tk[k - 1] += C_GREEDY
            pick = None
            for e in ((hd - 1) % 4, hd, (hd + 1) % 4):
                qx, qy = px + DX[e], py + DY[e]
                if dist.get((qx, qy), 10**9) == dist[(px, py)] - 1:
                    pick = (e, qx, qy)
                    break
            if pick is None:
                # only a U-turn descends (cannot happen on shortest paths except at start)
                stat['fail'] += 1
                return None
            path.append(pick[0]); px, py, hd = pick[1], pick[2], pick[0]
        stat['flood_ok'] += 1
        return j, path

    def exec_plan(j, path):
        # j TURNs, then exits along path; then TURNs inside the apple's coarse cell
        for _ in range(j):
            do_move(PAR[(hx & 1, hy & 1)][0], C_PLAN_MOVE)
        for e in path:
            while True:
                td, ed = PAR[(hx & 1, hy & 1)]
                if ed == e:
                    do_move(ed, C_PLAN_MOVE)
                    break
                do_move(td, C_PLAN_MOVE)
        while (hx, hy) != (ax, ay):
            do_move(PAR[(hx & 1, hy & 1)][0], C_PLAN_MOVE)

    while k < target:
        fl = free_cells(hx, hy)
        k += 1
        ap[k - 1] += 1
        tk[k - 1] += C_APPLE
        cand = [c for c in fl if c != nxt]
        if not cand:
            break
        ax, ay = nxt
        nxt = rng.choice(cand)
        state['first'] = True
        flooded = [False]
        since = RETRY
        guard = 0
        while (hx, hy) != (ax, ay) or state['first']:
            guard += 1
            if guard > 3000:
                return None
            acx, acy = ax >> 1, ay >> 1
            cx, cy = hx >> 1, hy >> 1
            if (acx, acy) == (cx, cy) or not empty(acx, acy, t + 1):
                tour_step()
                continue
            if since >= RETRY:
                p = plan(not flooded[0])
                flooded[0] = True
                since = 0
                if p is not None:
                    exec_plan(*p)
                    continue
            since += 1
            # tour-follow with opportunistic exit toward the apple through an empty neighbour
            td, ed = PAR[(hx & 1, hy & 1)]
            if not edge_in(cx, cy, ed, t):
                qx, qy = cx + DX[ed], cy + DY[ed]
                if 0 <= qx < 8 and 0 <= qy < 8 and abs(qx - acx) + abs(qy - acy) < abs(cx - acx) + abs(cy - acy) and empty(qx, qy, t + 1):
                    do_move(ed, C_TOUR_MOVE)
                    since = RETRY
                    continue
                do_move(td, C_TOUR_MOVE)
            else:
                do_move(ed, C_TOUR_MOVE)
    for i in range(256):
        cmp_[i] = tk[i] - mv[i] * OPS[i + 1]
    return mv, ap, tk, stat, cmp_

if __name__ == '__main__':
    ns = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    tm = [0] * 256; ta = [0] * 256; tt = [0.0] * 256; tc = [0.0] * 256
    S = {}
    dead = 0
    for s in range(ns):
        r = run(1000 + s)
        if r is None:
            dead += 1
            continue
        for i in range(256):
            tm[i] += r[0][i]; ta[i] += r[1][i]; tt[i] += r[2][i]; tc[i] += r[4][i]
        for kk, v in r[3].items():
            S[kk] = S.get(kk, 0) + v
    n_ok = ns - dead
    print('dead', dead, 'of', ns, S)
    for (a, b), cm, ct in zip(BUCKETS, CUR_MV, CUR_T):
        m = sum(tm[a:b]); n = sum(ta[a:b])
        if n:
            sec = sum(tt[a:b]) / n_ok / TPS * 2   # two snakes
            print('k %3d-%3d  moves/apple %6.2f (cur %6.2f)   time %5.1fs (cur %5.1fs)  delta %+5.1fs   compute ticks/apple %5.0f' % (a, b, m / n, cm, sec, ct, sec - ct, sum(tc[a:b]) / n))
