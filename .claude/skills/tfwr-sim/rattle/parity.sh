#!/bin/bash
# parity.sh CAND... : full stdout of each candidate binary vs the real sim's TFWR_FAST=0 (reference)
# and default JIT mode, on fresh seeds of the reset, cactus and maze leaderboards.
# SEED0 (default 500001) picks the seed range; reset seed 1038 is a known reference divergence.
REPO=${REPO:-$(cd "$(dirname "$0")/../../../.." && pwd)}
REAL=${REAL:?set REAL to the Rust sim binary (the cargo -Zscript build of ../tfwr_sim.rs)}
S=${SEED0:-500001}
NR=${NR:-64}; NC=${NC:-32}; NM=${NM:-16}
O=${O:-$HOME/.cache/tfwr_rattle/parity}; mkdir -p $O
export TFWR_RUN_CACHE=0 TFWR_PROG_CACHE=0
cd $REPO
work=("reset|run_reset.py --leaderboard fastest_reset --seed $S --seeds $NR"
      "cactus|cactus_lb_entry.py --leaderboard cactus --seed $S --seeds $NC"
      "maze|maze_lb_entry.py --leaderboard maze --seed $S --seeds $NM")
bins=("ref|env TFWR_FAST=0 $REAL" "jit|$REAL")
i=0; for c in "$@"; do bins+=("cand$i|$c"); i=$((i+1)); done
fail=0
for w in "${work[@]}"; do
  wn=${w%%|*}; wa=${w#*|}
  for b in "${bins[@]}"; do
    bn=${b%%|*}; bc=${b#*|}
    [ "$bn" = ref ] && [ -s $O/${wn}_${S}_ref.txt ] && continue   # the reference is slow: kept per seed range
    $bc $wa > $O/${wn}_${S}_$bn.txt 2> $O/${wn}_${S}_$bn.err || echo "$wn $bn: exit $?"
  done
  for b in "${bins[@]}"; do
    bn=${b%%|*}
    if cmp -s $O/${wn}_${S}_ref.txt $O/${wn}_${S}_$bn.txt; then r=same; else r=DIFF; fail=1; fi
    printf "%-7s %-6s %s  %s\n" $wn $bn "$(md5sum < $O/${wn}_${S}_$bn.txt | cut -c1-12)" $r
  done
done
exit $fail
