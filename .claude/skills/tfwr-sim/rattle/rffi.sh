#!/bin/bash
# rffi.sh ROOT OUT [C_FILES...] : unproved O3 whole-program build of crate `sim` with foreign code
# (extern "C" imports and exports): bodies -> object -> imports -> cc image -> link.
set -euo pipefail
root=$1; out=$2; shift 2
RH=${RATTLE_HOME:-$HOME/rattle_src/rattle/rattle}; L=$RH/bazel-bin/library
R=$RH/build/rattle
w=$out.work; mkdir -p $w
common=(--library-crates core,os,access,heap,global,alloc,std --crate-name sim)
deps=(); bodies=()
for c in core os access heap global alloc std; do
  deps+=(--interface $L/$c/$c.rti --codegen-interface $L/$c/$c.rtc); bodies+=($L/$c/$c.rtb)
done
$R bodies "${common[@]}" --output $w/sim.rtb "${deps[@]}" $root
$R object "${common[@]}" --output $w/sim.rts ${OPT--O3} --whole-program $w/sim.rtb "${bodies[@]}" 2>&1 | sed '/no theorem covers it/d' >&2
$R imports "${common[@]}" --output $w/imports.o $w/sim.rts
cc -O2 $w/imports.o "$@" -o $w/image -Wl,--build-id=sha1 -lpthread -ldl -lm
$R link --unproved "${common[@]}" --output $out --image $w/image $w/sim.rts
chmod +x $out
