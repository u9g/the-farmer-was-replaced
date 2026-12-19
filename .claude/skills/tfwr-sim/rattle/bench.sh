#!/bin/bash
# bench.sh NAME=CMD ... : runs the 64-seed reset benchmark (seed 1..64) for each, prints CPU s, wall s, output md5
# CMD may start with VAR=value words (env). Run from anywhere; scripts come from the repo.
REPO=${REPO:-$(cd "$(dirname "$0")/../../../.." && pwd)}
ARGS=${ARGS:-run_reset.py --leaderboard fastest_reset --seed 1 --seeds 64}
O=${O:-$HOME/.cache/tfwr_rattle/bench}; mkdir -p $O
export TFWR_RUN_CACHE=0 TFWR_PROG_CACHE=0
cd $REPO
for spec in "$@"; do
  name=${spec%%=*}; cmd=${spec#*=}
  t0=$(date +%s.%N)
  ( TIMEFORMAT="%U %S"; time env $cmd $ARGS > $O/$name.txt 2> $O/$name.err ) 2> $O/$name.time
  t1=$(date +%s.%N)
  printf "%-14s cpu %8.2fs wall %7.2fs  %s\n" $name "$(awk '{print $1+$2}' $O/$name.time)" "$(awk -v a=$t1 -v b=$t0 'BEGIN{print a-b}')" "$(md5sum < $O/$name.txt | cut -c1-12)"
done
