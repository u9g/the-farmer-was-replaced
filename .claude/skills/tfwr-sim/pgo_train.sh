#!/usr/bin/env bash
# Retrain the shared PGO profile that cargo_shim.sh builds every simulator copy against, from the
# tfwr_sim.rs next to this file. Run it after large interpreter changes on main (functions changed
# since the last training just go unprofiled until then). Binaries already built keep their build.
#   bash .claude/skills/tfwr-sim/pgo_train.sh
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
out=${TFWR_PGO_PROFILE:-$HOME/.cache/tfwr_pgo/tfwr_sim.profdata}
sysroot=$(rustc +nightly --print sysroot)
profdata=$sysroot/lib/rustlib/x86_64-unknown-linux-gnu/bin/llvm-profdata
[ -x "$profdata" ] || rustup +nightly component add llvm-tools
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$here/tfwr_sim.rs" "$d/tfwr_sim.rs"
# the same flags cargo_shim.sh's pgo_build uses (crate name tfwr_sim, no -C metadata)
nat_flags=()
[ -z "${TFWR_NATIVE_OFF-}" ] && nat_flags=(-C target-cpu=native)
(cd "$d" && rustc +nightly --edition=2021 tfwr_sim.rs --crate-name tfwr_sim --crate-type bin -C opt-level=3 -C panic=abort \
  -C lto=fat -C codegen-units=1 -C debuginfo=line-tables-only "${nat_flags[@]}" \
  -Z crate-attr='feature(frontmatter)' \
  -Z crate-attr='allow(unused_features)' -Cprofile-generate="$d/prof" -o gen 2>/dev/null)
cd "$repo"
export TFWR_RUN_CACHE=0
"$d/gen" run_reset.py --leaderboard fastest_reset --seed 100 --seeds 6 --brief --jobs 6 >/dev/null 2>&1
"$d/gen" run_reset.py --leaderboard fastest_reset --seed 200 --seeds 4 --crn --fork-at megafarm=1 --brief --jobs 4 >/dev/null 2>&1
"$d/gen" run_cactus_lb.py --seed 1 --seeds 4 --brief --jobs 4 >/dev/null 2>&1
"$d/gen" run_maze_lb.py --seed 1 --seeds 4 --brief --jobs 4 >/dev/null 2>&1
"$profdata" merge -o "$d/merged.profdata" "$d"/prof/*.profraw
mkdir -p "$(dirname "$out")"
cp "$d/merged.profdata" "$out.tmp.$$" && mv -f "$out.tmp.$$" "$out"
echo "profile written to $out"
