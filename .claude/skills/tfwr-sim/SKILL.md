---
name: tfwr-sim
description: Run, profile, trace, and benchmark run_reset.py offline using the headless Rust simulator (tfwr_sim.rs), reset.py, and rarecheck.py.
---

# Offline Simulator (`tfwr-sim`)

For `run_reset.py`, use [`reset.py`](.claude/skills/tfwr-sim/reset.py) — it encodes safe `--fork-at`/`--until` windows, `STOCK_PRICE`, live AST headroom, dead/cold AST analysis, tail/branch correlation, all 14 regression canaries, `TFWR_FAST=0` parity, chunked `--sync` confirmation, and `rarecheck.py`:

```bash
R="python3 .claude/skills/tfwr-sim/reset.py"
$R status                                                          # AST headroom, profile, top variance stretches
$R profile fns|lines|unlocks|maze|dino|cactus|water|moves          # sliced --profile/--audit section
$R ast [--only dead|rare|vars|low|rep]                             # dead/rare/low-hit/repeated AST report
$R marginal [fns|lines|START-END:STEP]                             # run time saved if each function's / line's compute were free
$R tails --seeds 64                                                # top variance stretches, slow branches, extra-round counters
$R screen --window full|early|mid|cactus12|cactus16|late cand.py   # safe window + --sync --stop-early
$R verify cand.py --seeds 1024                                     # full pre-push gate (incl. 14 canaries + rarecheck 32k)
```

Direct simulator invocation:

```bash
SIM="cargo +nightly -Zscript .claude/skills/tfwr-sim/tfwr_sim.rs"
$SIM run_reset.py --leaderboard fastest_reset --seeds 64 --sync --brief
```

Run `$SIM --help` for all CLI flags. Search `env::var` in `tfwr_sim.rs` for extra diagnostic/oracle env vars.

## Benchmarking & Ceiling Checks

1. **Pass baseline and all candidates in one command** so seeds are paired and executed in parallel across CPU cores. Never shell-loop or spawn subagents to parallelize runs.
2. **Profile & audit one section at a time:** `$R profile maze,dino` (raw `--profile --audit` is ~690 lines / 15k tokens); use `$SIM ... --whatif` for the 20% sensitivity table.
3. **Where compute costs run time:** `$R marginal` (all functions), `$R marginal lines --top 40` (all lines) or `$R marginal 17470-17700:2` (blocks) from one instrumented run per seed (`CRIT_PATH`, ~1 CPU-s a seed); do not loop `COMPUTE_FN` / `COMPUTE_LINES` over names.
   - `replay` retimes the recorded run with that compute at 2%: a drone that waited still waits for the harvest, plant, treasure move or drone end it waited for. Standard errors are ~0.001-0.05 s also for early functions, where a paired simulation has ±0.3 s.
   - `paired` simulates the 12 largest late functions anew. It wins where the two differ (`! differ`): `replay` cannot count items made in spare time (`dm_worker`, `dm_check_leg`), or crops not yet ripe on a quicker visit (`mixed_ham`: replay -2.75 s, simulated about -1.6 s).
   - Early functions simulated against one baseline all share that baseline's luck (+0.13 s on 1024 seeds, more on 128): compare them with a near-zero function such as `fan` or `mh_goal`, not with 0.
4. **Price ceilings before rewriting:** Use `--tweak`, `COMPUTE_FN=fn:0.05` (with `COMPUTE_FN_MODULE`), or `GIVE_AT` + `GIVE_MODULE`. Pair per-seed times (`LB_ALL_RUNS=1`) of a `--sync` run with and without the switch (22–55x lower variance).
5. **Screen fast with `--sync --stop-early`, confirm on fresh `--sync` seeds:**
   - `--sync` restarts every random stream at each unlock, maze, treasure move, snake, and apple from `(seed, event)`. Times keep the game's distribution (12,288 seeds: mean 1105.80 vs 1105.77s, sd 16.3 vs 16.1), while paired error drops ~3x (median 6.8x less CPU; snake-path-only edits gain less).
   - `--stop-early[=min=S,first=N,same=N]` drops worse/futile candidates early. Pass `same=0` for rare-event fixes; never rely on `--stop-early` alone to catch rare crashes.
   - Use `script.py@NAME=value` or `--sweep NAME=v1,v2,...` to scan top-level constants without writing temporary files.

## Inspecting One Run (`--trace`)

Never add `quick_print` to `run_reset.py` (shifts ticks and costs AST nodes). `--trace` inspects a run unchanged in 0.5–1.5s per seed:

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
- The seed also runs untraced on the fast path; the final line confirms the traced reference run matched it.
- A `watch` tracks each drone's own copy of a global (names a drone never references are not copied to it). Skipped wait-loop passes are omitted.

## Rare Crashes and Hangs (`rarecheck.py`)

`python3 .claude/skills/tfwr-sim/rarecheck.py OLD.py NEW.py` checks 32,768 whole `--sync` runs using per-version probe pools (`~/.cache/tfwr_rarecheck`, `TFWR_PROBES`, zero tick cost):

| Edit kind | What runs | Result |
|---|---|---|
| **Local** (all edits inside rarely reached blocks) | Only seeds whose `OLD` run entered a changed block | Exact (including paired mean delta) |
| **Broad** (reached by most runs, or touches module level / signatures / scope) | ~10% of seeds (`--sample`), prioritizing seeds that hit rare blocks | Estimate; `worth` line reports effective coverage |
| **No pool for OLD, or `--full`** | All `N` seeds on `NEW` | Exact |

- Adding an `if` condition on a line every run executes is a **broad** edit (the test costs ticks). Use `--why` to classify an edit without running.
- Keep `main`'s pool warm with `rarecheck.py --record run_reset.py` whenever `worth` drops after broad edits.
- Check an alternate seed block (`--seed`) after fixing a failure in the default block; use `--plain` for non-`--sync` crashes.

## Gotchas

- **Hung runs:** a `fastest_reset` run with no item gained or spent for 120 s of game time (healthy runs never exceed ~20 s) fails as `hangs`; no need for `TFWR_MAX_RUN_S`. After a script's first failed seed its later runs are dropped.
- **Run cache (`~/.cache/tfwr_sim_runs`):** Auto-bypassed for `--profile`, `--audit`, and most diagnostic env vars, **except** `LB_ALL_RUNS`, `STOCK_PRICE`, `UNLOCK_TSV` (report-only) and `COMPUTE_FN*`, `COMPUTE_LINES`, `GIVE_AT`, `GIVE_MODULE`, `TFWR_MAX_RUN_S` (keyed). Do not set `TFWR_RUN_CACHE=0` for those.
- **Incremental caches (`~/.cache/tfwr_sim_pure`, `~/.cache/tfwr_sim_jit`):** After editing `run_reset.py`, unchanged functions reuse their ids, pure-memo entries, and JIT machine code automatically (`TFWR_CACHE_INHERIT=0` disables).
- **Memory limit:** Memory grows ~0.5 MB per run in one process (JIT values). Keep `scripts * seeds <= 10,000` per invocation (`reset.py verify` and `rarecheck.py` chunk automatically).
- **`--fork-at` & `--until`:** Pass `run_reset.py --leaderboard fastest_reset`, not `run_reset_lb.py`. Forks reset all module globals and apply `--tweak` *before* the fork. Always confirm winners on whole runs.
- **Busy waits & `COMPUTE_FN`:** Write waits in skippable forms (`get_time() < x`, `num_items(...)`, or pure farm-read loops) without caching `get_time()`. `COMPUTE_FN` factors `0.02..1000` run on the fast JIT path; use `0.05` (never `0` on busy waits). Farm reads stay at 1 tick. `COMPUTE_LINES=start-end:factor` (per source line) runs on the fast path under the same limits; factor `0`, or combining it with `COMPUTE_FN`, falls back to the ~10x slower reference.
- **Reports & coverage (`--profile`, `--audit`, `COVERAGE`, `COV_SEEDS`):** Run on the fast path, at a small multiple of a plain run (`TFWR_FAST=0` is the slow reference). Do not read into which line of a multi-read wait loop gets its polling time, or into coverage *counts* on wait-loop lines: both paths skip idle passes, and not the same ones. Hit/miss is exact. Combining `COVERAGE` with `--fork-at`, or any of these with `COMPUTE_FN`/`COMPUTE_LINES`, still falls back to the reference.
- **Unported & unguarded features:** Mining DLC and `simulate()` are unported; unlock gates on builtins are not enforced (e.g., `get_companion()` succeeds before Polyculture in sim but fails in-game); TFWR has no `round()`.
- **Do not edit `tfwr_sim.rs` unless strictly required** (triggers a 4–6 min rebuild via `~/.local/bin/cargo`'s content-addressed PGO/BOLT cache).
