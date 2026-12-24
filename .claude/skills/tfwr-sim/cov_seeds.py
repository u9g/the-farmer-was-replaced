#!/usr/bin/env python3
"""Analyze per-seed line execution counts (COV_SEEDS) against run time and unlock stretches.

Subcommands:
  cov_seeds.py branches seeds.tsv script.py [unl.tsv] [--min-frac 0.01] [--z 4] [--top 40]
      Which branches/blocks correlate with slow runs (cost = runs% * delta).
  cov_seeds.py counts   seeds.tsv script.py [unl.tsv] [--max-values 8] [--z 4] [--top 40]
      "One more round" detector: counter-like lines whose count drives run time.
  cov_seeds.py line     seeds.tsv unl.tsv LINE [run|skip]
      Per-stretch time delta of runs that execute (or skip) LINE vs all other runs.

Correlation is not causation; inspect listed seeds with `tfwr_sim.rs ... --trace` to confirm.
"""
import collections
import math
import signal
import statistics as st
import sys

signal.signal(signal.SIGPIPE, signal.SIG_DFL)


def pop_opt(args, name, default):
    if name in args:
        i = args.index(name)
        v = float(args[i + 1])
        del args[i:i + 2]
        return v
    return default


def load_unlocks(path):
    rows = collections.defaultdict(list)
    with open(path) as f:
        next(f)
        for ln in f:
            sd, u, lv, t = ln.rstrip("\n").split("\t")
            rows[int(sd)].append((u + lv, float(t)))
    return rows


def cmd_branches(args):
    minf = pop_opt(args, "--min-frac", 0.01)
    top = int(pop_opt(args, "--top", 40))
    zmin = pop_opt(args, "--z", 4.0)
    src = open(args[1]).read().split("\n")
    T = {}
    hits = collections.defaultdict(set)
    for ln in open(args[0]):
        p = ln.rstrip("\n").split("\t")
        if float(p[1]) < 0:
            continue
        s = int(p[0])
        T[s] = float(p[1])
        for kv in p[2:]:
            hits[int(kv.split(":")[0])].add(s)
    seeds = sorted(T)
    n = len(seeds)
    allT = [T[s] for s in seeds]
    mu = st.mean(allT)
    tot = sum(allT)
    tot2 = sum(x * x for x in allT)
    stretch = {}
    if len(args) > 2:
        for s, v in load_unlocks(args[2]).items():
            p = 0.0
            stretch[s] = {}
            for l, t in v:
                stretch[s][l] = t - p
                p = t
    blocks = collections.defaultdict(list)
    for l, ss in hits.items():
        if minf * n <= len(ss) <= (1 - minf) * n:
            blocks[frozenset(ss)].append(l)
    out = []
    for ss, ls in blocks.items():
        k = len(ss)
        a = [T[s] for s in ss]
        sa = sum(a)
        sa2 = sum(x * x for x in a)
        ma = sa / k
        mb = (tot - sa) / (n - k)
        va = max(sa2 / k - ma * ma, 0.0)
        vb = max((tot2 - sa2) / (n - k) - mb * mb, 0.0)
        se = math.sqrt(va / k + vb / (n - k))
        d = ma - mb
        if k * 2 > n:
            rare = frozenset(s for s in seeds if s not in ss)
            out.append(((n - k) / n * -d, -d, se, n - k, sorted(ls), rare, "skip"))
        else:
            out.append((k / n * d, d, se, k, sorted(ls), ss, "run"))
    out.sort(key=lambda o: -abs(o[0]))
    print("%d runs, mean %.2f s; %d blocks ran on %.0f%%..%.0f%% of runs" % (n, mu, len(out), minf * 100, (1 - minf) * 100))
    print("%7s %7s %6s %6s %6s %-4s %s" % ("cost", "delta", "se", "z", "runs%", "side", "lines | top stretch | example seeds"))
    shown = 0
    for cost, d, se, k, ls, ss, side in out:
        if se == 0 or abs(d / se) < zmin:
            continue
        where = ""
        if stretch:
            labs = collections.Counter()
            for s in seeds:
                for l in stretch.get(s, {}):
                    labs[l] += 1
            best = None
            for l in labs:
                a = [stretch[s][l] for s in ss if l in stretch.get(s, {})]
                b = [stretch[s][l] for s in seeds if s not in ss and l in stretch.get(s, {})]
                if len(a) < 3 or len(b) < 3:
                    continue
                dd = st.mean(a) - st.mean(b)
                if best is None or abs(dd) > abs(best[1]):
                    best = (l, dd)
            if best:
                where = " | %s %+.1fs" % best
        rng = "%d-%d" % (ls[0], ls[-1]) if len(ls) > 1 else str(ls[0])
        ex = sorted(ss, key=lambda s: -T[s])[:3]
        print(
            "%+7.2f %+7.2f %6.2f %+6.1f %5.1f%% %-4s L%s (%d lines): %s%s | %s"
            % (cost, d, se, d / se, 100 * k / n, side, rng, len(ls), src[ls[0] - 1].strip()[:60], where, ex)
        )
        shown += 1
        if shown >= top:
            break


def cmd_counts(args):
    top = int(pop_opt(args, "--top", 40))
    zmin = pop_opt(args, "--z", 4.0)
    maxv = int(pop_opt(args, "--max-values", 8))
    src = open(args[1]).read().split("\n")
    T = {}
    cnt = collections.defaultdict(dict)
    for ln in open(args[0]):
        p = ln.rstrip("\n").split("\t")
        if float(p[1]) < 0:
            continue
        s = int(p[0])
        T[s] = float(p[1])
        for kv in p[2:]:
            l, c = kv.split(":")
            cnt[int(l)][s] = int(c)
    seeds = sorted(T)
    n = len(seeds)
    y = [T[s] for s in seeds]
    stretch = collections.defaultdict(dict)
    if len(args) > 2:
        for s, v in load_unlocks(args[2]).items():
            p = 0.0
            for l, t in v:
                stretch[l][s] = t - p
                p = t

    def slope(x, yy):
        mx = st.mean(x)
        m2 = st.mean(yy)
        sxx = sum((a - mx) ** 2 for a in x)
        if sxx == 0:
            return 0.0, 0.0
        b = sum((a - mx) * (c - m2) for a, c in zip(x, yy)) / sxx
        res = sum((c - m2 - b * (a - mx)) ** 2 for a, c in zip(x, yy))
        return b, math.sqrt(res / max(len(x) - 2, 1) / sxx)

    groups = collections.defaultdict(list)
    for l, d in cnt.items():
        x = tuple(d.get(s, 0) for s in seeds)
        vals = set(x)
        if 2 <= len(vals) <= maxv and max(collections.Counter(x).values()) <= 0.99 * n:
            groups[x].append(l)
    out = []
    for x, ls in groups.items():
        b, se = slope(x, y)
        if se == 0 or abs(b / se) < zmin:
            continue
        out.append((b * (st.mean(x) - min(x)), b, se, x, sorted(ls)))
    out.sort(key=lambda o: -abs(o[0]))
    print("%d runs; %d counter-like line groups, %d with |z| >= %.1f" % (n, len(groups), len(out), zmin))
    print("%7s %8s %6s  %s" % ("cost", "s/extra", "z", "lines | count: share of runs | stretch"))
    for cost, b, se, x, ls in out[:top]:
        dist = collections.Counter(x)
        ds = " ".join("%d:%.0f%%" % (v, 100 * c / n) for v, c in sorted(dist.items()))
        where = ""
        if stretch:
            best = None
            for l, d in stretch.items():
                idx = [i for i, s in enumerate(seeds) if s in d]
                if len(idx) < n * 0.9:
                    continue
                bb, _ = slope([x[i] for i in idx], [d[seeds[i]] for i in idx])
                if best is None or abs(bb) > abs(best[1]):
                    best = (l, bb)
            if best:
                where = " | %s %+.2fs/extra" % best
        rng = "%d-%d" % (ls[0], ls[-1]) if len(ls) > 1 else str(ls[0])
        print("%+7.2f %+8.2f %+6.1f  L%s (%d): %s | %s%s" % (cost, b, b / se, rng, len(ls), src[ls[0] - 1].strip()[:50], ds, where))


def cmd_line(args):
    line = int(args[2])
    side = args[3] if len(args) > 3 else "run"
    T = {}
    hit = set()
    for ln in open(args[0]):
        p = ln.rstrip("\n").split("\t")
        if float(p[1]) < 0:
            continue
        s = int(p[0])
        T[s] = float(p[1])
        prefix = str(line) + ":"
        for kv in p[2:]:
            if kv.startswith(prefix):
                hit.add(s)
    rows = load_unlocks(args[1])
    A = hit if side == "run" else set(T) - hit
    B = set(T) - A
    if not A or not B:
        print("%d runs %s line %d, %d do not (need both sides)" % (len(A), side, line, len(B)))
        return
    print(
        "%d runs %s line %d, %d do not; run time %+.2f s"
        % (len(A), side, line, len(B), st.mean(T[s] for s in A) - st.mean(T[s] for s in B))
    )
    d = collections.defaultdict(dict)
    at = collections.defaultdict(dict)
    for s, v in rows.items():
        p = 0.0
        for l, t in v:
            d[l][s] = t - p
            at[l][s] = t
            p = t
    order = sorted(d, key=lambda l: st.mean(at[l].values()))
    for l in order:
        a = [d[l][s] for s in A if s in d[l]]
        b = [d[l][s] for s in B if s in d[l]]
        if len(a) < 2 or len(b) < 2:
            continue
        ca = st.mean(at[l][s] for s in A if s in at[l]) - st.mean(at[l][s] for s in B if s in at[l])
        dd = st.mean(a) - st.mean(b)
        if abs(dd) >= 0.3:
            print("  %-14s %+7.2f  (cumulative %+7.2f)  %s" % (l, dd, ca, "#" * int(abs(dd) * 2)))


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0)
    cmd = sys.argv[1]
    rest = sys.argv[2:]
    if cmd == "branches":
        cmd_branches(rest)
    elif cmd == "counts":
        cmd_counts(rest)
    elif cmd == "line":
        cmd_line(rest)
    else:
        print("unknown subcommand %r (expected branches, counts, line)" % cmd, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
