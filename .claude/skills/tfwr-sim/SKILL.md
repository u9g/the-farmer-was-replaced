---
name: tfwr-sim
description: Run, profile, trace, and benchmark run_reset.py offline using the headless Rust simulator (tfwr_sim.rs) and its companion analysis tools.
---

# Offline Simulator (`tfwr-sim`)

For `run_reset.py`, prefer the unified wrapper [`reset.py`](.claude/skills/tfwr-sim/reset.py) (encodes safe `--fork-at`/`--until` windows, `STOCK_PRICE`, AST limits, all 14 regression canaries, `TFWR_FAST=0` parity, chunked `--sync` confirmation, and `rarecheck.py`):

```bash
R="python3 .claude/skills/tfwr-sim/reset.py"
$R status
$R screen --window full|early|mid|cactus12|cactus16|late cand.py
$R verify cand.py --seeds 1024
```

Direct simulator invocation:

```bash
SIM="cargo +nightly -Zscript .claude/skills/tfwr-sim/tfwr_sim.rs"
$SIM run_reset.py --leaderboard fastest_reset --seeds 64 --sync --brief
```

Run `$SIM --help` for all CLI flags. Search `env::var` in `tfwr_sim.rs` for extra diagnostic/oracle env vars.

## Benchmarking Workflow

1. **Pass baseline and all candidates in one command** so seeds are paired and executed in parallel across CPU cores. Never shell-loop or spawn subagents to parallelize runs.
2. **Profile & audit first:** `$SIM run_reset.py --leaderboard fastest_reset --seeds 8 --sync --profile --audit --whatif`.
3. **Check ceilings before rewriting:** Use `--tweak`, `COMPUTE_FN=fn:0.05` (with `COMPUTE_FN_MODULE`), or `GIVE_AT` + `GIVE_MODULE`. For `COMPUTE_FN` and `GIVE_AT` what-ifs, pair per-seed times (`LB_ALL_RUNS=1`) of a `--sync` run with and without the switch (22–55x lower variance).
4. **Screen fast with `--sync --stop-early`, confirm on fresh `--sync` seeds:**
   - `--sync` restarts every random stream at each unlock, maze, treasure move, snake, and apple from `(seed, event)`. Times keep the game's distribution (12,288 seeds: mean 1105.80 vs 1105.77s, sd 16.3 vs 16.1), while paired error drops ~3x (median 6.8x less CPU to the same error bar; snake-path-only edits gain less). Costs ~7% more CPU per run and disables the fork cache.
   - `--stop-early[=min=S,first=N,same=N]` drops clearly worse/futile candidates early. Pass `same=0` when testing rare-event fixes; never rely on `--stop-early` alone to catch rare crashes.
   - Use `script.py@NAME=value` or `--sweep NAME=v1,v2,...` to scan top-level constants without writing temporary files.

## Companion Tools (`.claude/skills/tfwr-sim/`)

| Script | Purpose | Quick usage |
|---|---|---|
| `reset.py` | Unified `status`, safe-window `screen`, `canaries`, and full pre-push `verify` gate | `python3 .claude/skills/tfwr-sim/reset.py status\|screen\|canaries\|verify ...` |
| `rarecheck.py` | Fast 32k-seed rare-crash/hang check | `python3 .claude/skills/tfwr-sim/rarecheck.py OLD.py NEW.py` |
| `cov_report.py` | AST budget, dead/cold/repeated code (`COVERAGE=<tsv>`) | `python3 .claude/skills/tfwr-sim/cov_report.py /tmp/cov.tsv run_reset.py` |
| `unlock_dist.py` | Per-stretch timing, `var%`, `slow-rest`, `tail3sd`, histograms (`UNLOCK_TSV`) | `python3 .claude/skills/tfwr-sim/unlock_dist.py /tmp/unl.tsv [stretch \| a:b]` |
| `cov_seeds.py` | Slow-run branches, extra-round counters, per-line stretch impact (`COV_SEEDS`) | `python3 .claude/skills/tfwr-sim/cov_seeds.py branches\|counts\|line /tmp/seeds.tsv run_reset.py [/tmp/unl.tsv]` |
| `mutsearch.py` | Automated literal/comparison/delete mutation search (`--stop-early`, `STOCK_PRICE`) | `python3 .claude/skills/tfwr-sim/mutsearch.py gen\|run\|top\|emit ...` |
| `flame_html.py` | Self-contained HTML flamegraph from `PROF_FOLDED=<path>` | `python3 .claude/skills/tfwr-sim/flame_html.py /tmp/prof.folded /tmp/flame.html` |

## Inspecting Inside One Run (`--trace`)

Never add `quick_print` to `run_reset.py` (shifts ticks and costs AST nodes) and avoid rebuilding the simulator with `eprintln!`. `--trace` inspects a run unchanged in 0.5–1.5s per seed:

```bash
S="$SIM run_reset.py --leaderboard fastest_reset --seeds 1 --seed 40002652 --sync"
$S --trace 'crash on'                                           # failing seed: every drone's pos, calls, locals
$S --trace 'events maze,harvest; from 1060'                     # actions with yield/cost
$S --trace 'watch SNAKE_TILE_OCCUPIED_UNTIL[256]'               # every write to an element, with source line
$S --trace 'watch get_entity_type(1,13); from 1060'             # farm cell or num_items(Items.Gold) changes
$S --trace 'at 9695 if home == 202: cur, goal, own; drones 7'   # values before a line executes (0 ticks)
$S --trace 'at mz_serve3: caller(); ret _free_slot_13'          # calls and return values
```

- Output goes to stderr sorted by game time (`time drone (x,y) line function: ...`).
- The seed also runs untraced on the fast path; the final line confirms the traced reference run matched it (a `WARNING` means the two interpreters diverged on that seed).
- A `watch` tracks each drone's own copy of a global (names a drone never references are not copied to it). Skipped wait-loop passes are omitted. Add `from`/`to`, `drones`, `if`, or `limit` when tracing multiple seeds.

## Rare Crashes and Hangs (`rarecheck.py`)

`python3 .claude/skills/tfwr-sim/rarecheck.py OLD.py NEW.py` checks 32,768 whole `--sync` runs using per-version probe pools (`~/.cache/tfwr_rarecheck`, `TFWR_PROBES`, zero tick cost):

| Edit kind | What runs | Result |
|---|---|---|
| **Local** (all edits inside rarely reached blocks) | Only seeds whose `OLD` run entered a changed block | Exact (including paired mean delta) |
| **Broad** (reached by most runs, or touches module level / signatures / scope) | ~10% of seeds (`--sample`), prioritizing seeds that hit rare blocks | Estimate; `worth` line reports effective coverage |
| **No pool for OLD, or `--full`** | All `N` seeds on `NEW` | Exact |

- Adding an `if` condition on a line every run executes is a **broad** edit (the test costs ticks). Use `--why` to classify an edit without running.
- Keep `main`'s pool warm with `rarecheck.py --record run_reset.py` whenever `worth` drops after broad edits.
- Check an alternate seed block (`--seed`) after fixing a failure found in the default block. Use `--plain` for crashes from non-`--sync` runs.

## Gotchas

- **Run cache (`~/.cache/tfwr_sim_runs`):** Auto-bypassed for `--profile`, `--audit`, and most diagnostic env vars, **except** `LB_ALL_RUNS`, `STOCK_PRICE`, `UNLOCK_TSV` (report-only) and `COMPUTE_FN`, `COMPUTE_FN_MODULE`, `COMPUTE_FN_MAIN`, `GIVE_AT`, `GIVE_MODULE`, `TFWR_MAX_RUN_S` (keyed). Re-running the base in A/B commands costs nothing — do not set `TFWR_RUN_CACHE=0` for these. Always set `TFWR_RUN_CACHE=0` for custom/new env vars or simulator timing.
- **Incremental caches (`~/.cache/tfwr_sim_pure`, `~/.cache/tfwr_sim_jit`):** After editing `run_reset.py`, unchanged functions keep their ids, pure-memo entries, and JIT machine code automatically (`TFWR_CACHE_INHERIT=0` disables).
- **`UNLOCK_TSV=<path>`** works on plain runs without `--audit` (~15x faster; additional scripts write to `<path>.<script>`).
- **Memory limit:** Memory grows ~0.5 MB per run in one process (JIT values). Keep `scripts * seeds <= 10,000` per invocation (`rarecheck.py` chunks at 1,024 seeds).
- **`--fork-at` & `--until`:** Pass `run_reset.py --leaderboard fastest_reset`, not `run_reset_lb.py`. Forks wait for the main drone to be alone, reset all module globals, and apply `--tweak` *before* the fork. `--until` rewards stock drain unless `STOCK_PRICE` is set. Always confirm winners on whole runs.
- **Busy waits & `COMPUTE_FN`:** Write waits in skippable forms (`get_time() < x`, `num_items(...)`, or pure farm-read loops) without caching `get_time()` in a variable. `COMPUTE_FN` factors `0.02..1000` run on the fast JIT path; use `0.05` (never `0` on busy waits) for a compute ceiling. Farm reads (`can_harvest`, `measure`, `get_entity_type`, `get_pos_x`, ...) stay at 1 tick.
- **Unported & unguarded features:** Mining DLC and `simulate()` are unported; unlock gates on builtins are not enforced (e.g., `get_companion()` succeeds before Polyculture in sim but fails in-game); TFWR has no `round()`.
- **Live game safety:** Never open `save.json` directly or put scratch `.py` files in the repo root (use `/tmp/`).

## Modifying `tfwr_sim.rs` (Only If Needed)

`~/.local/bin/cargo` wraps `cargo_shim.sh`, which caches PGO/BOLT binaries by content in `~/.cache/tfwr_bin` (a full rebuild of edited `tfwr_sim.rs` takes 4–6 min). Prefer `--trace` and existing flags over editing the simulator. If you do edit a copy of `tfwr_sim.rs`:
- Test fast with `bash .claude/skills/tfwr-sim/dev_run.sh COPY.rs ARGS...` (~27s unoptimized build, ~1s/seed).
- Preserve `yp()` yield points and byte-identical output across standard, leaderboard, `--fork-at`, `--crn`, and `--sync` runs.
- Run the matching self-test: `trace_test.py` (interpreter/`rtrace`), `rarecheck_test.py` (probes), `ic_difftest.py --bin <sim> --jit-check --dep-audit --scramble 3` (caches). Retrain profiles after large interpreter changes with `bash .claude/skills/tfwr-sim/pgo_train.sh`.
