#!/bin/bash
# rbuild.sh ROOT OUT [extra rattle options...]  : rattle build --unproved of a crate named sim, root ROOT
# RATTLE_HOME: the rattle checkout with build/rattle and the bazel-built libraries (bazel build --output_groups=code //library/...)
root=$1; out=$2; shift 2
RH=${RATTLE_HOME:-$HOME/rattle_src/rattle/rattle}; L=$RH/bazel-bin/library
R=$RH/build/rattle
libs=""; for c in core os access heap global alloc std; do libs="$libs $c=$L/$c/$c.rti"; done
exec $R build --unproved --crate-name sim --output $out --library-crates core,os,access,heap,global,alloc,std "$@" $libs sim=$root,core,std
