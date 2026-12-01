"""Per-drone critical path and what-if ceilings for multi-drone cactus rounds, from CACTUS_PROF traces.

    python cactus_prof_ceil.py "<prefix>.*.tsv" [--size 16] [--drones 16] [--cut "d:acts,d:acts;..."]

Reads the H/D rows `CACTUS_PROF=<prefix>` writes and keeps the steady rounds of one field size
(dt < 2.2 s, every drone active, every worker signalled). For each drone it prints mean work done
(last move/plant/swap/water before its first weird-substance signal), last plant, last growth of a
cell it planted, its effective finish E (start of its last signal; the main drone: work done),
action counts and how often it is the round's slowest. Then the ceilings, all as seconds over
--rounds rounds (default 41) with every other drone unchanged:
  - balanced means: every drone's E shifted to the mean of all drones (noise kept)
  - perfect information: harvest at max over drones of max(work done, last growth)
  - every drone 1 / 2 actions faster; the oracle "last drone always signals once"
  - --cut: drone:actions[,..][;...] removes that many actions from those drones' E.
Drone ids are the sim's (0 = main); `D` rows carry each drone's first planted cell to map them to
the script's roles.
"""
import collections
import glob
import statistics as st
import sys

args = sys.argv[1:]
pat = args[0]
size = "16"
nd = 16
rounds = 41
cuts = ""
for i, a in enumerate(args):
    if a == "--size":
        size = args[i + 1]
    elif a == "--drones":
        nd = int(args[i + 1])
    elif a == "--cut":
        cuts = args[i + 1]
    elif a == "--rounds":
        rounds = int(args[i + 1])
A = 0.03358  # one action at Speed max + power (200 ticks)

rows = collections.defaultdict(dict)
H = {}
for f in glob.glob(pat):
    for line in open(f):
        p = line.rstrip("\n").split("\t")
        if p[0] == "H" and p[2] == size:
            H[(p[1], int(p[3]))] = float(p[6])
        elif p[0] == "D" and p[2] == size:
            k = (p[1], int(p[3]))
            rows[k][int(p[4])] = dict(
                pos=p[5], fa=float(p[6]), lp=float(p[8]), lg=float(p[9]), wd=float(p[10]),
                sf=float(p[11]), sl=float(p[12]), mv=int(p[14]), pl=int(p[17]), sw=int(p[18]),
                wa=int(p[19]), ws=int(p[20]))
keys = [k for k in rows if k in H and H[k] < 2.2 and len(rows[k]) == nd and all(rows[k][d]["sl"] > 0 for d in range(1, nd))]
if not keys:
    sys.exit("no steady rounds")
print("steady rounds %d, mean harvest-to-harvest %.4f s" % (len(keys), st.mean(H[k] for k in keys)))


def E(k, d):
    x = rows[k][d]
    return x["wd"] if d == 0 else x["sl"]


def acts(x):
    return x["mv"] + x["pl"] + x["sw"] + x["wa"]


def argmax(k, f):
    return max(range(nd), key=lambda d: f(k, d))


means = {d: st.mean(E(k, d) for k in keys) for d in range(nd)}
gm = st.mean(means.values())
print("drone first_cell  E     wd    sd(wd) lastPlant lastGrow acts  mv    pl    sw    nonAct  slowestE% slowestWd%")
for d in range(nd):
    g = lambda f: st.mean(rows[k][d][f] for k in keys)
    wd = [rows[k][d]["wd"] for k in keys]
    print("%5d %-10s %.3f %.3f %.3f  %.3f     %.3f    %5.1f %5.1f %5.1f %5.1f  %.3f   %5.1f     %5.1f" % (
        d, rows[keys[0]][d]["pos"], means[d], st.mean(wd), st.pstdev(wd), g("lp"), g("lg"),
        st.mean(acts(rows[k][d]) for k in keys), g("mv"), g("pl"), g("sw"),
        st.mean(rows[k][d]["wd"] - acts(rows[k][d]) * A for k in keys),
        100 * sum(1 for k in keys if argmax(k, E) == d) / len(keys),
        100 * sum(1 for k in keys if argmax(k, lambda kk, dd: rows[kk][dd]["wd"]) == d) / len(keys)))
mx = st.mean(max(E(k, d) for d in range(nd)) for k in keys)
print("E[max E] %.4f (harvest follows it by %.4f s); max of drone means %.4f; mean of all drones %.4f" % (
    mx, st.mean(H[k] for k in keys) - mx, max(means.values()), gm))
print("E[max work done] %.4f, E[max last growth] %.4f" % (
    st.mean(max(rows[k][d]["wd"] for d in range(nd)) for k in keys),
    st.mean(max(rows[k][d]["lg"] for d in range(nd)) for k in keys)))


def ceil(name, m):
    print("  %-52s E[max] %.4f  gain %.3f s/round = %.2f s over %d rounds" % (name, m, mx - m, rounds * (mx - m), rounds))


print("ceilings:")
ceil("balanced drone means", st.mean(max(E(k, d) - means[d] + gm for d in range(nd)) for k in keys))
ceil("perfect information (max of work done, growth)", st.mean(max(max(rows[k][d]["wd"], rows[k][d]["lg"]) for d in range(nd)) for k in keys))


def E1(k, d):
    x = rows[k][d]
    if d == 0:
        return x["wd"]
    if x["sf"] < x["sl"] - 0.001 and x["sf"] - x["wd"] < 0.02:
        return x["sf"]
    return x["sl"]


tot = 0.0
for k in keys:
    es = {d: E(k, d) for d in range(nd)}
    for _ in range(nd):
        a = max(es, key=es.get)
        e1 = E1(k, a)
        if e1 < es[a] - 1e-9:
            es[a] = e1
        else:
            break
    tot += max(es.values())
ceil("oracle: the last drone signals with one action", tot / len(keys))
for n in (1, 2):
    ceil("every drone %d action(s) faster" % n, st.mean(max(E(k, d) - n * A for d in range(nd)) for k in keys))
for spec in cuts.split(";"):
    if spec:
        cut = {int(a): float(b) for a, b in (p.split(":") for p in spec.split(","))}
        ceil("cut " + spec, st.mean(max(E(k, d) - cut.get(d, 0) * A for d in range(nd)) for k in keys))
