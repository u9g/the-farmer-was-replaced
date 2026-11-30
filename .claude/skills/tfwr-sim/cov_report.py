"""Summarise a tfwr_sim COVERAGE=<tsv> dump against its source file.

usage: python cov_report.py <cov.tsv> <script.py> [--top N] [--rare F] [--annotate out.txt]

Reports, with exact AST node counts (the leaderboard's 100,000 budget):
  1. functions never called in any run
  2. dead blocks inside called functions (lines whose code never ran)
  3. seed-dependent / rare blocks (ran in fewer than F of the runs, default 0.25)
  4. names assigned but never read, or read only on dead lines
  5. called-but-cold functions (few calls per run) - candidates for inlining
--annotate writes the script with a per-line "runs-hit avg-count" gutter.
"""

import ast
import sys
from collections import defaultdict


def main():
    args = sys.argv[1:]
    top, rare, annot = 40, 0.25, None
    pos = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--top":
            top = int(args[i + 1]); i += 2; continue
        if a == "--rare":
            rare = float(args[i + 1]); i += 2; continue
        if a == "--annotate":
            annot = args[i + 1]; i += 2; continue
        pos.append(a); i += 1
    tsv, src = pos
    stem = src.rsplit("/", 1)[-1][:-3]
    runs = 1
    L = {}  # line -> (nodes, cnt, hit)
    F = []  # (def, name, lo, hi, nodes, calls, hit)
    for row in open(tsv):
        p = row.rstrip("\n").split("\t")
        if p[0] == "#runs":
            runs = int(p[1])
        elif p[0] == "L" and p[1] == stem:
            L[int(p[2])] = (int(p[3]), int(p[4]), int(p[5]))
        elif p[0] == "F" and p[1] == stem:
            F.append((int(p[2]), p[3], int(p[4]), int(p[5]), int(p[6]), int(p[7]), int(p[8])))
    lines = open(src).read().split("\n")
    total = sum(v[0] for v in L.values())

    # innermost function of each line
    owner = {}
    for f in sorted(F, key=lambda f: f[3] - f[2], reverse=True):
        for ln in range(f[2], f[3] + 1):
            owner[ln] = f
    fdead = {f[0] for f in F if f[5] == 0}

    def in_dead_func(ln):
        f = owner.get(ln)
        while f is not None:
            if f[0] in fdead:
                return True
            # outer function: owner of the def line's parent (def line belongs to f itself)
            parents = [g for g in F if g[2] < f[0] <= g[3] and g is not f and g[2] <= f[2] and g[3] >= f[3]]
            f = min(parents, key=lambda g: g[3] - g[2]) if parents else None
        return False

    # per-line status: (runs hit, total count); lines without ops inherit the previous code line's
    status = {}
    prev = (runs, 1)
    for ln in sorted(L):
        nodes, cnt, hit = L[ln]
        if in_dead_func(ln):
            st = (0, 0)
        elif cnt >= 0:
            st = (hit, cnt)
        else:
            st = prev
        status[ln] = st
        prev = st

    def text(ln):
        return lines[ln - 1].strip()[:90] if 0 < ln <= len(lines) else ""

    def blocks(pred):
        out = []
        cur = None
        for ln in sorted(L):
            if pred(ln):
                f = owner.get(ln)
                key = f[0] if f else 0
                if cur and cur["fn"] == key and cur["hi"] < ln and all(
                    (k not in L) or pred(k) for k in range(cur["hi"] + 1, ln)
                ):
                    cur["hi"] = ln
                    cur["nodes"] += L[ln][0]
                    cur["hits"].append(status[ln])
                else:
                    cur = {"fn": key, "fname": f[1] if f else "<module>", "lo": ln, "hi": ln, "nodes": L[ln][0], "hits": [status[ln]]}
                    out.append(cur)
            else:
                cur = None
        return out

    print(f"== {src}: {runs} runs, {total:,} AST nodes counted ==\n")

    dead_fns = sorted((f for f in F if f[5] == 0), key=lambda f: -f[4])
    print(f"1. Functions never called ({len(dead_fns)}, {sum(f[4] for f in dead_fns):,} AST incl. nested):")
    for f in dead_fns[:top]:
        print(f"   {f[4]:6,}  L{f[0]:<6} {f[1]}  (lines {f[2]}-{f[3]})")
    print()

    dead = [b for b in blocks(lambda ln: status[ln][0] == 0 and not in_dead_func(ln))]
    dead.sort(key=lambda b: -b["nodes"])
    print(f"2. Dead blocks in called functions ({len(dead)}, {sum(b['nodes'] for b in dead):,} AST):")
    for b in dead[:top]:
        print(f"   {b['nodes']:6,}  L{b['lo']}-{b['hi']:<6} in {b['fname']}: {text(b['lo'])}")
    print()

    lim = max(1, int(rare * runs))
    rb = [b for b in blocks(lambda ln: 0 < status[ln][0] < lim)]
    rb.sort(key=lambda b: -b["nodes"])
    print(f"3. Rare blocks (ran in 1..{lim - 1} of {runs} runs) ({len(rb)}, {sum(b['nodes'] for b in rb):,} AST):")
    for b in rb[:top]:
        h = max(x[0] for x in b["hits"])
        c = max(x[1] for x in b["hits"])
        print(f"   {b['nodes']:6,}  L{b['lo']}-{b['hi']:<6} {h:3}/{runs} runs, {c / runs:9.2f}/run  in {b['fname']}: {text(b['lo'])}")
    print()

    # 4. names
    try:
        tree = ast.parse(open(src).read())
    except SyntaxError as e:
        print(f"4. (cannot parse with python ast: {e})")
        tree = None
    if tree is not None:
        stores = defaultdict(list)
        loads = defaultdict(list)
        for n in ast.walk(tree):
            if isinstance(n, ast.Name):
                (loads if isinstance(n.ctx, ast.Load) else stores)[n.id].append(n.lineno)
            elif isinstance(n, ast.arg):
                stores[n.arg].append(n.lineno)
            elif isinstance(n, (ast.FunctionDef,)):
                stores[n.name].append(n.lineno)
        live = lambda ln: status.get(ln, (1, 1))[0] > 0
        never, deadread = [], []
        for name, st in stores.items():
            ld = loads.get(name, [])
            cost = sum(1 for _ in st)
            if not ld:
                never.append((name, st))
            elif not any(live(x) for x in ld) and any(live(x) for x in st):
                deadread.append((name, st, ld))
        print(f"4a. Names stored but never read anywhere ({len(never)}) [each store is >=2 AST: target + value]:")
        for name, st in sorted(never, key=lambda x: -len(x[1]))[:top * 2]:
            print(f"   {name:24} stored at L{', L'.join(map(str, st[:8]))}{' ...' if len(st) > 8 else ''}")
        print()
        print(f"4b. Names stored on live lines but read only on dead lines ({len(deadread)}):")
        for name, st, ld in sorted(deadread, key=lambda x: -len(x[1]))[:top * 2]:
            print(f"   {name:24} live stores L{', L'.join(str(x) for x in st if live(x))[:60]}  dead reads L{', L'.join(map(str, ld[:6]))}")
        print()

    cold = sorted((f for f in F if 0 < f[5] and f[5] / runs <= 2 and f[4] < 400), key=lambda f: f[4])
    print(f"5. Cold small functions (<=2 calls/run, <400 AST) - inline candidates ({len(cold)}):")
    for f in cold[:top]:
        print(f"   {f[4]:6,}  L{f[0]:<6} {f[1]:24} {f[5] / runs:5.2f} calls/run, called in {f[6]}/{runs} runs")

    if annot:
        with open(annot, "w") as o:
            for ln, t in enumerate(lines, 1):
                if ln in status:
                    h, c = status[ln]
                    g = f"{h:3}/{runs} {c / runs:10.1f} " if h else "  ##DEAD##      "
                else:
                    g = " " * 16
                o.write(f"{ln:6} {g}| {t}\n")


main()
