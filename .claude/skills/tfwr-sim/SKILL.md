---
name: tfwr-sim
description: Run, profile, and benchmark The Farmer Was Replaced scripts offline using the headless Rust simulator (tfwr_sim.rs) and its companion analysis tools.
---

# Offline Simulator (`tfwr-sim`)

Run the simulator with `cargo +nightly -Zscript .claude/skills/tfwr-sim/tfwr_sim.rs ...`.

A plain-Rattle port, generated from `tfwr_sim.rs` with byte-identical output (JIT included, ~1.3x the Rust JIT's CPU time), lives in `rattle/`: see `rattle/README.md`.

- Run `--help` for CLI flags.
- Search `env::var` in `tfwr_sim.rs` for diagnostic and oracle environment variables.
- Check the header docstring of each companion script in this folder (`mutsearch.py`, `cov_report.py`, `cov_time.py`, `cov_count.py`, `cov_set.py`, `rarecheck.py`, `rarecheck_test.py`, `trace_test.py`, `unlock_var.py`, `unlock_dist.py`, `unlock_order_dp.py`, `flame_html.py`, `cactus_prof_ceil.py`, `snake_model.py`, `snake_free_ref.py`, `watch_save.py`, `sample_report.py`) for usage.

## Benchmarking Workflow

1. **Always pass the baseline and all candidates in one command** so seeds are paired and executed in parallel across CPU cores. Do not loop in the shell or spawn subagents to parallelize runs.
2. **Profile and audit first** (`--profile --audit --whatif`) to find where time actually goes.
3. **Check ceilings before big rewrites** using `--tweak` or an oracle env var to confirm the phase is not already floored by growth time, water, or downstream stock.
4. **Screen fast, confirm once with `--sync`:** Screen on 16–32 `--crn` seeds (or with `--stop-early`), then confirm the final candidate once on fresh whole-run seeds with `--sync`. It restarts every random stream at each unlock, maze, treasure move, snake and apple from the seed and the event, so two versions that drifted apart see the same luck again; the distribution of times is the game's (12,288 seeds: mean 1105.80 vs 1105.77 s, sd 16.3 vs 16.1). Paired standard errors on 1024 seeds, plain vs `--sync`: 0.097 vs 0.033 s, 0.100 vs 0.020, 0.124 vs 0.040, 0.117 vs 0.043, 0.119 vs 0.070, 0.319 vs 0.126; a change to the snake's own path decisions gained nothing (0.090 vs 0.120). CPU time to the same error bar over 49 real one-line variants of 2026-12-23: median 6.8x lower, at least 10x for 12 of them, under 2x for 8 (snake path limits), 3.7x over the whole sweep; start with a sixth of the seeds and read the ±. For `COMPUTE_FN` and `GIVE_AT` what-ifs the gain is larger still: compare per-seed times (`LB_ALL_RUNS=1`) of a `--sync` run with and without the switch on the same seeds (22–55x smaller variance). It costs ~7% more CPU per run and switches the fork cache off. Rare failures (1 run in 8000) are a job for `rarecheck.py` (next section).

## Rare Crashes and Hangs (`rarecheck.py`)

`python3 .claude/skills/tfwr-sim/rarecheck.py OLD.py NEW.py` answers "would NEW fail on any of these 32,768 whole runs?" without simulating them all. It keeps a pool per version (`~/.cache/tfwr_rarecheck`): each seed's result, and which of the ~1,200 rarely run statement blocks the run entered (`TFWR_PROBES`, no ticks, no measurable time).

| Edit | What runs | Answer |
|---|---|---|
| local: every changed statement sits in blocks many runs never enter | only the seeds whose OLD run got there | exact, including the mean time difference |
| broad: most runs reach the change, or it touches module level, a signature or a variable's scope | ~10% of the seeds (`--sample`), those with rare blocks in their record first | an estimate; the `worth` line says how many seeds a full check would need to be as good (72% of the pool after two edits to the late game, 30% after one all over the script) |
| no pool of OLD yet, or `--full` | every seed, NEW only | exact |

- **A condition added to a line that every run reaches is a broad edit**, however rarely it is true: the test costs ticks. `--why` shows which kind an edit is and stops.
- **Keep main's pool warm:** `rarecheck.py --record run_reset.py` fills what is missing. A local or full check leaves NEW's pool complete. After a sampled check most records are guesses from the older version; they get worse with every broad edit (the `worth` line shows it), so record again when it drops.
- **The seeds stay the same from check to check.** After fixing a seed that failed here, check another block too (`--seed`).
- Runs use `--sync` streams. A failing seed from a plain run needs `--plain`, where a broad edit needs `--full` (the records predict nothing once the streams have shifted).
- A run may take 60 s of its own CPU time (`TFWR_CHECK_CPU_S`), so a loaded machine is not reported as a hang; a failed or crashed run does not stop the others.
- `rarecheck_test.py SCRIPT.py` checks the shortcut for local edits on random mutants against full runs. Run it after changing the probes or the region logic.
- Do not run tens of thousands of seeds in one simulator process: its memory grows by ~0.6 MB per run (`rarecheck.py` starts a new one every 1,024 seeds).

## What Happens Inside One Run (`--trace`)

Do not add `quick_print` to a copy (it takes ticks, so the run shifts, and `run_reset.py` has no AST nodes to spare), and do not rebuild the simulator with an `eprintln!` in it. `--trace DIRECTIVE` answers in 0.5–1.5 s per seed, on the script as it is:

```bash
S="cargo +nightly -Zscript .claude/skills/tfwr-sim/tfwr_sim.rs run_reset.py --leaderboard fastest_reset --seeds 1 --seed 40002652 --sync"
$S --trace 'crash on'                                    # a failing seed: every drone's position, calls and variables
$S --trace 'events maze,harvest; from 1060'              # who harvested what, which action ended a maze
$S --trace 'watch SNAKE_TILE_OCCUPIED_UNTIL[256]'        # every change of a list element, with the line that made it
$S --trace 'watch get_entity_type(1,13); from 1060'      # the same for a cell of the farm, or num_items(Items.Gold)
$S --trace 'at 9695 if home == 202: cur, goal, own; drones 7'   # values just before a line, at no ticks
$S --trace 'at mz_serve3: caller(); ret _free_slot_13'   # calls and what they return
```

`--help` lists every directive. Lines go to stderr, sorted by game time, as `time drone (x,y) line function: ...`.

- **The run is not changed, and the last line says so:** the seed also runs untraced on the fast path, and the two are compared (time, error, items, unlock times, prints). The traced one is the reference interpreter's. If the last line is a WARNING, the two interpreters differ on that seed (rare) and the trace shows the reference's run.
- **A watch follows each drone's own copy** of a global. A name the drone's code never mentions is not copied to it and cannot be read there. A small list can be watched as a whole (its text is made at every write, up to 64 KB); of a large one watch an element or `len(...)`.
- **Not shown:** wait-loop passes the simulator skips, and anything in a run that fails on the fast path only.
- With `--seeds N` it traces every seed (a leaderboard command stops at its first failing run); add `from`/`to`, `drones`, `if` or `limit`.
- `trace_test.py` checks all this on many seeds. Run it after changing the interpreter loop, `Compiler` or `mod rtrace`.
- **If the simulator source itself has to change** for a look inside: `dev_run.sh COPY.rs ARGS...` builds without optimisation in about 27 s (the shared build takes 4–6 min) and runs. Output is the same; a seed takes ~1 s instead of 0.1 s, or 3 s with `TFWR_FAST=0`. An incremental build is no faster to speak of (18–28 s): half of the time is type-checking one huge function.

## Shared Build Cache & PGO (`cargo_shim.sh`)

On this machine, `~/.local/bin/cargo` is a copy of `cargo_shim.sh` (first on `PATH`). It caches compiled simulator binaries by source content under `~/.cache/tfwr_bin` and builds each content once, with the best recipe the machine can support:

| What is present | Build | Cycles vs plain `-C opt-level=3 -C codegen-units=16` (reset / maze) |
|---|---|---|
| nothing | cargo's own build (fat LTO from the frontmatter) | 0 to -1% / -1% |
| `~/.cache/tfwr_pgo/tfwr_sim.profdata` | fat LTO + `target-cpu=native` + PGO, text on 2 MB pages | -4.5% / -4.5% |
| also `tfwr_sim.fdata` and `llvm-bolt` | the same, then BOLT (block reordering, function clustering, hot/cold splitting) | -5.5% / -6% |

(Measured 2026-12-16 at 58bbb77 on the Xeon E-2274G: 61 interleaved rounds, one pinned core, `cycles:u`.)

- **Retrain after major interpreter changes:** `bash .claude/skills/tfwr-sim/pgo_train.sh` (two fat-LTO builds, ~15 min idle). It writes both profiles; the training set is listed in the script. A stale profile is nearly worthless: one ~100 commits old measured within 1% of no profile at all. Functions a copy has changed since training simply go unprofiled (PGO) or are left in compiler order (BOLT), so output is never affected.
- **BOLT is optional.** `llvm-bolt` is looked up as `$TFWR_BOLT`, then `~/.cache/tfwr_pgo/bolt/bin/llvm-bolt`, then `PATH`. `TFWR_BOLT_FETCH=1 bash .claude/skills/tfwr-sim/pgo_train.sh` fetches it without root from the LLVM release matching rustc's LLVM. Without it, or if it fails on a binary, the shim keeps the PGO binary. The BOLT profile is ignored when it is older than the PGO profile.
- **Switches:** `TFWR_BOLT_OFF=1`, `TFWR_PGO_OFF=1`, `TFWR_NATIVE_OFF=1`, `TFWR_CARGO_SHIM_OFF=1` each drop one layer. Already-cached binaries are not rebuilt when a profile changes; delete `~/.cache/tfwr_bin/*.bin` to force it.
- **What did not help** (measured on top of the recipe above, do not retry): `-split-machine-functions` with `-enable-ext-tsp-block-placement`, `-hot-cold-split`, JCC-erratum branch padding (`-x86-branches-within-32B-boundaries`), a linker `--symbol-ordering-file`, BOLT `-hugify` and its alignment options, LBR-sampled instead of instrumented BOLT profiles. `-enable-machine-outliner` is harmful (+14% cycles). More than half of the cycles and about three quarters of the decoded-uop-cache misses are in JIT-generated code, which no build flag reaches.
- If you edit `cargo_shim.sh`, install it atomically (`cp cargo_shim.sh ~/.local/bin/cargo.new && mv ~/.local/bin/cargo.new ~/.local/bin/cargo`)—never edit `~/.local/bin/cargo` in place.

## Profiling the Simulator

`perf` and `samply` are blocked in this environment (`perf_event_paranoid=2`, no sudo). Instead, build a frame-pointer binary and sample it in-process with `SAMPLE_PROF`:

```bash
mkdir -p /tmp/p && cp .claude/skills/tfwr-sim/tfwr_sim.rs /tmp/p/ && cd /tmp/p && \
rustc +nightly --edition=2021 tfwr_sim.rs --crate-name tfwr_sim --crate-type bin \
  -C opt-level=3 -C panic=abort -C lto=fat -C codegen-units=1 -C debuginfo=line-tables-only \
  -Z crate-attr='feature(frontmatter)' -Z crate-attr='allow(unused_features)' \
  -Cprofile-use=$HOME/.cache/tfwr_pgo/tfwr_sim.profdata -Cllvm-args=-no-pgo-warn-mismatch \
  -C force-frame-pointers=yes -o simfp
```

Run from the repo with `SAMPLE_PROF=/tmp/p/s.txt /tmp/p/simfp ... --jobs 2 --brief`, then symbolize with `python3 .claude/skills/tfwr-sim/sample_report.py /tmp/p/simfp /tmp/p/s.txt`.

Any simulator speedup must preserve `yp()` yield points, produce byte-identical output across standard, leaderboard, `--fork-at`, and `--crn` runs, and be measured by total child CPU of interleaved runs rather than wall time.

## Gotchas

- **Run cache (`~/.cache/tfwr_sim_runs`):** Bypassed automatically for `--profile`, `--audit`, and most built-in diagnostic env vars. Exceptions, which use both the cache and the fast path: the report-only switches `LB_ALL_RUNS`, `STOCK_PRICE`, `UNLOCK_TSV` (`REPORT_ONLY_VARS`), and `COMPUTE_FN`, `COMPUTE_FN_MODULE`, `COMPUTE_FN_MAIN`, `GIVE_AT`, `GIVE_MODULE`, `TFWR_MAX_RUN_S`, whose values are in the key (`KEYED_VARS`). So a re-run base costs nothing in A/B commands: do not set `TFWR_RUN_CACHE=0` for them. **Newly added env vars are not automatically part of the cache key**. Set `TFWR_RUN_CACHE=0` when testing custom oracles or timing the simulator itself.
- **Disk caches are incremental (`~/.cache/tfwr_sim_pure`, `~/.cache/tfwr_sim_jit`):** after an edit, the first run takes over from the cache of the version run before it: memo entries whose recorded functions are unchanged, and machine code of functions whose inputs are unchanged. `TFWR_CACHE_INHERIT=0` switches that off (each text of a script then starts cold, as before). A new version of a script also keeps the function and global ids of the version compiled before it (names keep their ids, a removed function leaves a dead slot, new read-only globals use spare slots), so adding, removing or moving a function or a global no longer throws away what is cached for the others; scripts under 1 KiB and runs without the compiled-program cache number plainly. After changing anything the caches depend on, run `python3 .claude/skills/tfwr-sim/ic_difftest.py --bin <sim> --jit-check --dep-audit --scramble 3`: it replays the last 32 committed versions of `run_reset.py`, generated mutants and a synthetic function-value script on inherited caches and compares every run with a run that has all caches off; `--dep-audit` recompiles every function with all table rows its dependency hash leaves out changed, `--scramble` runs with random ids. `--no-depcheck`, `--no-namecheck` and `--narrow-deps` each switch one check off to show the test failing on purpose. At exit the simulator also compiles the few functions that ran only inside memo recordings the memo then gave up on, so that the second run of a new text does not compute the program types again for them (`TFWR_JIT_PRECOMPILE=0` switches that off). `TFWR_IC_DIAG=1` prints where cache time goes. The compiled-program cache (`~/.cache/tfwr_sim_prog`) is still keyed by the whole text: every edit is parsed, compiled and type-inferred in full (the bulk of what a first run after an edit still costs over a warm run).
- **`UNLOCK_TSV=<path>`** needs no `--audit`: plain runs write the same file about 15x faster (further scripts of the command go to `<path>.<script>`).
- **`--fork-at`:** Pass the entry script with `--leaderboard NAME`, not the launcher script. Forks wait until the main drone is alone (watch for late-fork warnings) and **reset all module globals**, which can send the first post-fork round down a different path than a whole run. `--tweak` also applies *before* the fork point. Always confirm winners on whole runs.
- **`--until`:** Rewards exiting the window with empty stock. Use `STOCK_PRICE` to rank early-game candidates and re-prove winners on whole runs.
- **`--stop-early`:** Cannot catch rare hangs or outliers that have not appeared yet, and its default `same` rule drops rare-event fixes early unless you pass `same=0`.
- **Memory grows ~0.5 MB per run** within one command (values the JIT code never lets go of; `TFWR_JIT=0` does not): keep scripts x seeds under ~10,000 per command. 65 scripts x 512 seeds took over 13 GB and ran the machine out of memory.
- **Wall-time caps & busy waits:** Runs abort at 10s wall time (120s for leaderboards). Write busy waits in skippable forms (`get_time() < x`, `num_items(...)`, or pure farm-read loops) rather than storing `now = get_time()` in a variable, and never set `COMPUTE_FN` factor to `0` on a busy-wait loop (the simulator will spin). `COMPUTE_FN` factors from 0.02 to 1000 run on the fast path, about as fast as a plain run (smaller ones, and `COMPUTE_LINES`, on the slow reference); use 0.05, not 0, for a compute ceiling. It does not scale farm reads (`can_harvest`, `measure`, `get_entity_type`, `get_pos_x`, ...), which stay at 1 tick.
- **Unported & unguarded features:** Mining DLC and `simulate()` are not ported, and the simulator does **not** enforce unlock gates on builtins (for example, `get_companion()` works before Polyculture in the simulator even though the game rejects it). TFWR also has no `round()` builtin.
- **Live game safety:** Never read `save.json` directly while the game is running—use `watch_save.py` or `tfwr_sim.rs` (they open with `FILE_SHARE_DELETE`). Never put temporary `.py` files in the save folder because the game deletes them on save.
