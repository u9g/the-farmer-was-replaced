# tfwr_sim in Rattle

`build.sh` generates a plain-Rattle (`.rt`) port of `../tfwr_sim.rs` and builds it with `rattle build --unproved`
(or the object/imports/link steps, for the JIT's foreign code). Its output matches the Rust sim's byte for byte.
The generator is deterministic and has no hand-edited output: the port is regenerated from the current
`tfwr_sim.rs`. Each rewrite asserts how many sites it matches, so when the sim changes, the generator fails
loudly instead of producing a wrong port.

```sh
./build.sh jit      OUT   # full sim: x86 SIMD kernels + x86-64 JIT (tier 1, and tier 2 through gcc)
./build.sh simd     OUT   # SIMD kernels on portable vectors, VM only
./build.sh portable OUT   # portable fallbacks only, VM only
./build.sh dialect  OUT   # Rattle's Rust dialect (.rs), portable, VM only
DEV=1 ./build.sh jit OUT  # without O3 (seconds instead of a minute), for debugging
REAL=<rust sim binary> ./parity.sh /abs/OUT...   # stdout vs TFWR_FAST=0 and JIT on reset/cactus/maze
./bench.sh name=/abs/OUT ...                     # 64-seed reset benchmark, CPU s + output md5
```

What it needs:
- A Rattle checkout (`RATTLE_HOME`, default `~/rattle_src/rattle/rattle`) with `build/rattle`, and the libraries built by
  `bazel build --output_groups=code //library/{core,os,access,heap,global,alloc,std}`.
- cargo, offline, with syn 2 / quote / proc-macro2 cached. `rtgen` is built on first use.
- cc/gcc, for the JIT variant's image and for tier 2 at run time.

## Stages (mkrattle.py)

1. **port**: no x86 and no linux code, so every kernel takes its portable fallback. Also no GlobalAlloc pool,
   no atexit note, no gzip spawn, no `include_bytes!` (the cache key becomes a digest).
   `--simd` turns the bare `target_arch` code on over `crate::x86` (`x86/x86_body.rs`). `--jit` also
   turns the linux code on.
2. **rs**: fixes for Rattle's Rust dialect: no `Index<Output = str>`, no `RefCell::as_ptr`, no fat-pointer `as`
   casts, `Box<_>` reborrows, ...
3. **rt** (`rtgen/`, a syn-based span rewriter, plus `rt_helpers.py`):
   - cfgs are evaluated;
   - `derive(Drop)` and `+ Drop` bounds are added, and every fn gets `#[unconfined]`;
   - each `+ - * << >>` and unary `-` becomes a wrapping trait call (`crate::RtAdd::w_add` ...);
   - each numeric `as` becomes `crate::RtAs::<T>::rt_as`, which builds Rust's truncating/saturating cast
     only from casts that fit;
   - loose collections, sync and thread come from `std::lang::rust`;
   - `debug_assert!`s become `if false { assert!(..) }`, as in a release build.
4. **jit** (with `--jit`):
   - the JIT's helper addresses: an `extern "C" fn`'s name is a C-callable pointer, so its bits are the address;
   - `repr(u8)` replaces `repr(C, u8)` (the JIT probes enum layouts at run time);
   - tier 2's `Command::new("gcc")` goes through `cshim/spawn.c` (posix_spawn);
   - the 150-argument header `write!` is split into chunks;
   - the SAMPLE_PROF signal sampler and the text huge-page hint are left out.

`x86/test` checks `x86_body.rs` against `core::arch` on random and edge inputs:
`cd x86/test && python3 gen_test.py && cargo +nightly run --release`.
