#!/bin/bash
# rdev.sh ROOT OUT [C_FILES...] : unproved dev (non-O3) build of crate `sim` with foreign code:
# bodies -> per-crate object (with the libraries' exports) -> imports -> cc image -> link with the libraries' objects
set -euo pipefail
root=$1; out=$2; shift 2
RH=${RATTLE_HOME:-$HOME/rattle_src/rattle/rattle}; L=$RH/bazel-bin/library
R=$RH/build/rattle
w=$out.work; mkdir -p $w
common=(--library-crates core,os,access,heap,global,alloc,std --crate-name sim)
deps=(); ex=(); objs=()
for c in core os access heap global alloc std; do
  deps+=(--interface $L/$c/$c.rti --codegen-interface $L/$c/$c.rtc); ex+=($L/$c/$c.rtg); objs+=($L/$c/$c.rts)
done
$R bodies "${common[@]}" --output $w/sim.rtb "${deps[@]}" $root
$R object "${common[@]}" --output $w/sim.rts $w/sim.rtb "${ex[@]}" 2>&1 | sed '/no theorem covers it/d' >&2
$R imports "${common[@]}" --output $w/imports.o $w/sim.rts "${objs[@]}"
cc -O2 $w/imports.o "$@" -o $w/image -Wl,--build-id=sha1 -lpthread -ldl -lm
$R link --unproved "${common[@]}" --output $out --image $w/image $w/sim.rts "${objs[@]}"
chmod +x $out
