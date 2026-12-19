#!/bin/bash
# build.sh VARIANT OUT [SRC] : generates the Rattle port of tfwr_sim.rs and builds it at O3.
#   jit       plain Rattle, x86 SIMD kernels and the x86-64 JIT (tiers 1 and 2): the full sim
#   simd      plain Rattle, x86 SIMD kernels on portable vectors, no JIT (the VM only)
#   portable  plain Rattle, the portable fallback of every SIMD kernel, no JIT
#   dialect   Rattle's Rust dialect (.rs), portable, no JIT
# SRC defaults to the tfwr-sim skill's tfwr_sim.rs. DEV=1 builds without O3 (faster, for debugging).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
variant=$1; out=$(realpath -m "$2")
src=${3:-$here/../tfwr_sim.rs}
mkdir -p "$out.gen"
case $variant in
  jit) gen=(--jit); ext=rt ;;
  simd) gen=(--simd); ext=rt ;;
  portable) gen=(); ext=rt ;;
  dialect) gen=(--stage rs); ext=rs ;;
  *) echo "unknown variant $variant" >&2; exit 2 ;;
esac
python3 "$here/mkrattle.py" "$src" "$out.gen/main.$ext" "${gen[@]}"
if [ $variant = jit ]; then
  if [ "${DEV:-}" = 1 ]; then "$here/rdev.sh" "$out.gen/main.rt" "$out" "$here/cshim/spawn.c"
  else "$here/rffi.sh" "$out.gen/main.rt" "$out" "$here/cshim/spawn.c"; fi 2> >(grep -v '^note: ' >&2)
else
  "$here/rbuild.sh" "$out.gen/main.$ext" "$out" $([ "${DEV:-}" = 1 ] || echo -O3) 2> >(grep -v '^note: ' >&2)
fi
echo "built $out"
