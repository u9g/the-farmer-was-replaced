"""Per-stretch variance across seeds from tfwr_sim's UNLOCK_TSV output.

usage: python unlock_var.py unlocks.tsv [--slow 0.25]

For each unlock stretch (time since the previous unlock), prints mean, sd, the share of the
run-time variance it explains (cov(stretch, total) / var(total)), and how much longer it is in the
slowest --slow fraction of seeds than in the rest: a stretch with a big share and a tail (slow
seeds much slower there) is a failure mode worth fixing, not just noise spread evenly.
"""
import sys
from collections import defaultdict


def main():
    path = sys.argv[1]
    slow = 0.25
    if "--slow" in sys.argv:
        slow = float(sys.argv[sys.argv.index("--slow") + 1])
    runs = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            seed, u, lvl, t = line.rstrip("\n").split("\t")
            runs[int(seed)].append((u + " " + lvl, float(t)))
    order = []
    st = {}
    tot = {}
    for seed, rows in runs.items():
        prev = 0.0
        for k, t in rows:
            if k not in st:
                order.append(k)
                st[k] = {}
            st[k][seed] = t - prev
            prev = t
        tot[seed] = prev
    seeds = sorted(tot)
    n = len(seeds)
    mt = sum(tot.values()) / n
    vt = sum((tot[s] - mt) ** 2 for s in seeds) / max(n - 1, 1)
    ranked = sorted(seeds, key=lambda s: -tot[s])
    ns = max(1, int(n * slow))
    slow_set = set(ranked[:ns])
    print("%d seeds, total mean %.2fs sd %.2fs; slow = slowest %d seeds (mean %.2fs)" % (
        n, mt, vt ** 0.5, ns, sum(tot[s] for s in slow_set) / ns))
    print("  %-18s %8s %7s %7s %9s" % ("stretch to", "mean", "sd", "var%", "slow-rest"))
    rows = []
    for k in order:
        d = st[k]
        ss = [s for s in seeds if s in d]
        if len(ss) < n:
            continue
        m = sum(d[s] for s in ss) / n
        sd = (sum((d[s] - m) ** 2 for s in ss) / max(n - 1, 1)) ** 0.5
        cov = sum((d[s] - m) * (tot[s] - mt) for s in ss) / max(n - 1, 1)
        a = [d[s] for s in ss if s in slow_set]
        b = [d[s] for s in ss if s not in slow_set]
        gap = sum(a) / len(a) - sum(b) / max(len(b), 1)
        rows.append((k, m, sd, 100 * cov / vt if vt else 0, gap))
    for r in rows:
        print("  %-18s %8.2f %7.2f %6.1f%% %+9.2f" % r)


main()
