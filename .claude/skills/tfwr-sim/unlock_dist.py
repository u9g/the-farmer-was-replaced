#!/usr/bin/env python3
"""Per-stretch timing, variance share, and tail analysis from tfwr_sim's UNLOCK_TSV output.

usage:
  unlock_dist.py unl.tsv [--slow 0.25]          # all stretches: mean, median, p10, p90, max, tail3sd, sd, var%, slow-rest
  unlock_dist.py unl.tsv megafarm2              # histogram + slowest/fastest seeds for one stretch
  unlock_dist.py unl.tsv start:megafarm1 ...    # distribution over unlock spans

Produce unl.tsv on plain runs (no --audit needed):
  UNLOCK_TSV=/tmp/unl.tsv cargo +nightly -Zscript .claude/skills/tfwr-sim/tfwr_sim.rs \\
      run_reset.py --leaderboard fastest_reset --seeds 256 --sync --quiet
"""
import collections
import signal
import statistics as st
import sys

signal.signal(signal.SIGPIPE, signal.SIG_DFL)


def q(xs, p):
    return sorted(xs)[min(len(xs) - 1, int(p * len(xs)))]


def stats(v, n):
    m, md, sd = st.mean(v), st.median(v), st.pstdev(v)
    mad = st.median(abs(x - md) for x in v) * 1.4826
    tail = sum(x - md for x in v if x > md + 3 * max(mad, 0.05)) / n
    return m, md, q(v, 0.1), q(v, 0.9), max(v), m - md, tail, sd


def main():
    args = sys.argv[1:]
    slow = 0.25
    if "--slow" in args:
        i = args.index("--slow")
        slow = float(args[i + 1])
        del args[i:i + 2]
    if not args:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)

    rows = collections.defaultdict(list)
    with open(args[0]) as f:
        next(f)
        for ln in f:
            seed, u, lv, t = ln.rstrip("\n").split("\t")
            rows[int(seed)].append((u + lv, float(t)))
    seeds = sorted(rows)
    n = len(seeds)
    T = {s: dict(rows[s]) for s in seeds}
    tot = {s: rows[s][-1][1] for s in seeds}
    d = collections.defaultdict(dict)
    prev = {}
    for s in seeds:
        p = 0.0
        pl = "start"
        for l, t in rows[s]:
            d[l][s] = t - p
            prev.setdefault(l, collections.Counter())[pl] += 1
            p = t
            pl = l

    rest = args[1:]
    if not rest:
        mt = st.mean(tot.values())
        vt = sum((tot[s] - mt) ** 2 for s in seeds) / max(n - 1, 1)
        ranked = sorted(seeds, key=lambda s: -tot[s])
        ns = max(1, int(n * slow))
        slow_set = set(ranked[:ns])
        ts = list(tot.values())
        print(
            "runs %d  mean %.2f  median %.2f  p10 %.2f  p90 %.2f  sd %.2f  (slow %.0f%% = %d runs, mean %.2f)"
            % (n, mt, st.median(ts), q(ts, 0.1), q(ts, 0.9), vt ** 0.5, 100 * slow, ns, st.mean(tot[s] for s in slow_set))
        )
        print(
            "%-22s %5s %7s %7s %7s %7s %7s %7s %7s %6s %6s %9s"
            % ("stretch", "n", "mean", "median", "p10", "p90", "max", "mn-med", "tail3sd", "sd", "var%", "slow-rest")
        )
        order = sorted(d, key=lambda l: st.mean(T[s][l] for s in d[l]))
        tot_tail = 0.0
        for l in order:
            ss = [s for s in seeds if s in d[l]]
            if len(ss) < 2:
                continue
            v = [d[l][s] for s in ss]
            m, md, p10, p90, mx, mm, tail, sd = stats(v, n)
            tot_tail += tail
            cov = sum((d[l][s] - m) * (tot[s] - mt) for s in ss) / max(len(ss) - 1, 1)
            var_pct = 100.0 * cov / vt if vt else 0.0
            a = [d[l][s] for s in ss if s in slow_set]
            b = [d[l][s] for s in ss if s not in slow_set]
            gap = (st.mean(a) - st.mean(b)) if (a and b) else 0.0
            print(
                "%-22s %5d %7.2f %7.2f %7.2f %7.2f %7.2f %7.2f %7.2f %6.2f %5.1f%% %+9.2f"
                % (l, len(ss), m, md, p10, p90, mx, mm, tail, sd, var_pct, gap)
            )
        print("sum tail3sd %.2f (stretches that trade time with a neighbour count twice: check spans)" % tot_tail)
        return

    spans = [a for a in rest if ":" in a]
    if spans:
        print(
            "%-26s %5s %8s %8s %8s %8s %8s %7s %7s %6s"
            % ("span", "n", "mean", "median", "p10", "p90", "max", "mn-med", "tail3sd", "sd")
        )
        for a in spans:
            x, y = a.split(":")
            v = [T[s][y] - (T[s][x] if x != "start" else 0.0) for s in seeds if y in T[s] and (x == "start" or x in T[s])]
            if not v:
                continue
            r = stats(v, n)
            print("%-26s %5d %8.2f %8.2f %8.2f %8.2f %8.2f %7.2f %7.2f %6.2f" % ((x + " -> " + y, len(v)) + r))

    for l in [a for a in rest if ":" not in a]:
        if l not in d:
            print("stretch %r not found" % l, file=sys.stderr)
            continue
        xs = sorted(d[l].items(), key=lambda kv: kv[1])
        v = [x for _, x in xs]
        print(l, "n", len(v), "mean %.2f median %.2f" % (st.mean(v), st.median(v)), "prev", prev[l].most_common(3))
        lo, hi = q(v, 0.01), q(v, 0.99)
        w = max((hi - lo) / 30, 0.05)
        h = collections.Counter(int((x - lo) / w) for x in v if lo <= x <= hi)
        for b in range(31):
            print("  %8.2f %5d %s" % (lo + b * w, h[b], "#" * (h[b] * 200 // len(v))))
        print("  slowest", [(s, round(x, 1)) for s, x in xs[-8:]])
        print("  fastest", [(s, round(x, 1)) for s, x in xs[:5]])


if __name__ == "__main__":
    main()
