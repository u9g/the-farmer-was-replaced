# Reference: free-form planner with unlimited compute (shortest time-aware path, taken only if the
# tail stays reachable afterwards; otherwise step away keeping the tail reachable). Exact apple rules.
import sys, random
from collections import deque
N = 16
BUCKETS = [(0,20),(20,40),(40,60),(60,80),(80,120),(120,160),(160,200),(200,256)]
CUR = [10.13,15.59,20.75,30.10,42.25,33.13,23.64,11.01]
NB = {}
for x in range(N):
    for y in range(N):
        NB[(x, y)] = [(x+dx, y+dy) for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)) if 0 <= x+dx < N and 0 <= y+dy < N]

def run(seed, target=250):
    rng = random.Random(seed)
    stamp = {c: -10**9 for c in NB}
    head = (rng.randrange(N), rng.randrange(N))
    t = 0; k = 0
    stamp[head] = 0
    path = [head]
    apple = head
    def free_list(old):
        return [c for c in stamp if c != old and c != apple and not (t - k <= stamp[c] <= t - 1)]
    nxt = rng.choice([c for c in free_list(head) if c != head])
    mv = [0] * 256; ap = [0] * 256

    def bfs(src, dst, t0, kk, st):
        # time-aware shortest path; cell free on arrival at time tau iff st[c] < tau - kk
        prev = {src: None}
        q = deque([(src, t0)])
        while q:
            c, tc = q.popleft()
            for n in NB[c]:
                if n in prev:
                    continue
                if st.get(n, -10**9) < tc + 1 - kk or n == dst and st.get(n, -10**9) <= tc + 1 - kk:
                    prev[n] = c
                    if n == dst:
                        out = []
                        while n != src:
                            out.append(n); n = prev[n]
                        out.reverse()
                        return out
                    q.append((n, tc + 1))
        return None

    def tail_ok(hd, tt, kk, st):
        # can the head reach the current tail tip cell (which keeps moving away)? static approximation
        tip = None
        lo = tt - kk
        for c, s in st.items():
            if s == lo:
                tip = c
                break
        if tip is None:
            return True
        return bfs(hd, tip, tt, kk, st) is not None

    first = True
    while k < target:
        fl = free_list(head)
        k += 1
        ap[k - 1] += 1
        cand = [c for c in fl if c != nxt]
        if not cand:
            break
        apple = nxt
        nxt = rng.choice(cand)
        first = True
        guard = 0
        while head != apple or first:
            guard += 1
            if guard > 4000:
                return None
            p = bfs(head, apple, t, k, stamp)
            plan = None
            if p is not None:
                st2 = dict(stamp)
                for i, c in enumerate(p):
                    st2[c] = t + 1 + i
                # after eating at the apple the tail does not move for one step: use k + 1
                if tail_ok(p[-1], t + len(p), k + 1, st2):
                    plan = p
            if plan is None:
                # step to the legal neighbour that keeps the tail reachable and is farthest from the apple
                best = None
                for n in NB[head]:
                    if stamp[n] < t + 1 - k and n != apple:
                        st2 = dict(stamp); st2[n] = t + 1
                        ok = tail_ok(n, t + 1, k, st2)
                        d = abs(n[0] - apple[0]) + abs(n[1] - apple[1])
                        key = (ok, d)
                        if best is None or key > best[0]:
                            best = (key, n)
                if best is None:
                    return None
                plan = [best[1]]
            for c in plan:
                old = head
                if not first and nxt == old:
                    fl2 = [q_ for q_ in stamp if q_ != old and q_ != apple and not (t - k <= stamp[q_] <= t - 1)]
                    if fl2:
                        nxt = rng.choice(fl2)
                first = False
                if not stamp[c] < t + 1 - k:
                    return None
                t += 1
                stamp[c] = t
                head = c
                mv[k - 1] += 1
    return mv, ap

if __name__ == '__main__':
    ns = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    tm = [0] * 256; ta = [0] * 256; dead = 0
    for s in range(ns):
        r = run(1000 + s)
        if r is None:
            dead += 1
            continue
        for i in range(256):
            tm[i] += r[0][i]; ta[i] += r[1][i]
    print('dead', dead, 'of', ns)
    for (a, b), cur in zip(BUCKETS, CUR):
        m = sum(tm[a:b]); n = sum(ta[a:b])
        if n:
            print('k %3d-%3d  moves/apple %6.2f   current %6.2f' % (a, b, m / n, cur))
