#!/usr/bin/env bash
# Runs a changed simulator source without the optimised build: about half a minute from an edit to
# the first line of output instead of 4-5 minutes.
#
#   dev_run.sh SIM.rs ARGS...      e.g. a copy of tfwr_sim.rs with an eprintln! in it
#
# opt-level 0, no LTO, 256 codegen units, no profile. The result is the same, the run is slower:
# about 10x on the fast path (1 s a seed of run_reset), 6x on the reference (TFWR_FAST=0, 3 s). So: a
# few seeds, never a benchmark or a search. Look at --trace first: it needs no build at all.
# At most TFWR_DEV_JOBS (4) CPUs, 1-2 GB of memory. Binaries are kept by content for a week in
# ~/.cache/tfwr_dev; the compiler's messages go to the terminal only if it fails.
set -euo pipefail
[ $# -ge 1 ] && [ -f "$1" ] || { sed -n '2,12s/^# \{0,1\}//p' "$0" >&2; exit 2; }
src=$1
shift
rustc=${RUSTUP_HOME:-/data/.rustup}/toolchains/nightly-x86_64-unknown-linux-gnu/bin/rustc
[ -x "$rustc" ] || rustc=$(rustup which --toolchain nightly rustc)
cache=${TFWR_DEV_CACHE_DIR:-$HOME/.cache/tfwr_dev}
mkdir -p "$cache"
key=$({ "$rustc" --version; sha256sum < "$0"; sha256sum < "$src"; } | sha256sum)
bin=$cache/${key:0:32}.bin
if [ ! -x "$bin" ]; then
  find "$cache" -maxdepth 1 -mindepth 1 -mtime +7 -exec rm -rf {} + 2>/dev/null || true
  d=$(mktemp -d "$cache/build.XXXXXX")
  trap 'rm -rf "$d"' EXIT
  cp "$src" "$d/tfwr_sim.rs"
  cpus=$(taskset -cp $$ | sed 's/.*: //')
  n=$(($(nproc) < ${TFWR_DEV_JOBS:-4} ? $(nproc) : ${TFWR_DEV_JOBS:-4}))
  # the first n CPUs this shell may use (rustc starts one code generator per CPU it sees)
  cpus=$(python3 -c "
import sys
v = []
for p in sys.argv[1].split(','):
    a, _, b = p.partition('-')
    v += range(int(a), int(b or a) + 1)
print(','.join(map(str, v[:int(sys.argv[2])])))" "$cpus" "$n")
  if ! (cd "$d" && nice -n 3 taskset -c "$cpus" "$rustc" --edition=2021 tfwr_sim.rs --crate-name tfwr_sim \
      --crate-type bin -C opt-level=0 -C debug-assertions=off -C overflow-checks=off -C panic=abort \
      -C codegen-units=256 -C debuginfo=0 -Z crate-attr='feature(frontmatter)' \
      -Z crate-attr='allow(unused_features)' -o out > log 2>&1); then
    grep -E -A 12 '^error' "$d/log" >&2 || tail -n 30 "$d/log" >&2
    exit 1
  fi
  mv "$d/out" "$bin"
  rm -rf "$d"
  trap - EXIT
fi
# every edit is a new simulator to the disk caches: keep its entries out of the shared ones
export TFWR_RUN_CACHE_DIR=${TFWR_RUN_CACHE_DIR:-$cache/runs} TFWR_PROG_CACHE_DIR=${TFWR_PROG_CACHE_DIR:-$cache/prog}
export TFWR_JIT_CACHE_DIR=${TFWR_JIT_CACHE_DIR:-$cache/jit} TFWR_PURE_DISK_DIR=${TFWR_PURE_DISK_DIR:-$cache/pure}
exec "$bin" "$@"
