---
name: reset-opt
description: Screening traps, canary seeds, and proven dead ends for optimizing run_reset.py (Leaderboards.Fastest_Reset). Read before profiling or editing run_reset.py so you avoid misleading forks and already-ruled-out ideas.
---

# Optimizing `run_reset.py` (`Leaderboards.Fastest_Reset`)

## Screening & Verification Traps

Always run `run_reset.py --leaderboard fastest_reset` (not `run_reset_lb.py`).

### Safe `--fork-at` Checkpoints

Because `--fork-at` waits until the main drone is alone and resets all module globals, several natural-looking unlock checkpoints fire late or change behavior:

- **Early game (`Start -> Megafarm 1`):** Run from scratch with `--until megafarm=1`. Do not fork at `trees=2` (corrupts 3x3 phase state).
- **Mid game:** `--fork-at megafarm=1 --until cactus=3` **without `--crn`** (with `--crn`, `--fork-at megafarm=1` has a ~`+0.46s` false-negative bias on even semantically identical AST edits). Do not use `--fork-at expand=6` (resets `LAST_CACTUS_12X12_TIME` and `SUNFLOWER_CHAIN_MIXED_GOAL`, distorting the `12x12 -> 16x16` handover).
- **12x12 cactus:** `--fork-at pumpkins=5 --until megafarm=3`. Do not use `cactus=1` (resets timing globals) or `cactus=2` (fires after the batch).
- **16x16 cactus:** `--fork-at expand=7 --until mazes=5`. Do not use `cactus=3`, `mazes=4`, or `dinosaurs=*` (all fire after the batch). For 16x16 power-round planting changes, fork from `megafarm=4` or run whole runs because `expand=7` loses the handover.
- **Final snakes + maze:** `--fork-at mazes=5` with `--seed 100+` under `--crn` (seed `17` hangs as a fork artifact; note `--fork-at mazes=5` resets `DM_ST[4]=None`, creating a fake `1.8s` compute spike on `dm_want` that is `0.0s` on whole runs).

### Avoiding False Signals

- **Process stability (`tfwr_sim`):** Keep `<= 4` full `run_reset.py` scripts and `<= 512` seeds per `tfwr_sim` invocation (`>= 6` full scripts can trigger a Tier-1.5 JIT SIGBUS/SIGSEGV). Always set `TFWR_RUN_CACHE=0` for un-forked confirmations. Use `TFWR_MAX_RUN_S` (`560` early / `900` mid / `1250` full) to abort hung mutants in `<0.1s`.
- **Window stock drain:** `--until` screens over-credit edits that finish with less water, carrots, wood, hay, power, or pumpkins and repay it downstream. Use `STOCK_PRICE` for early-game ranking and verify on whole runs.
- **Startup-tick & CRN sensitivity:** Under `--crn`, even deleting a dead top-level `def` shifts startup ticks, desyncs downstream RNG and 20s water-tank clocks, and creates false deltas. Stub removed top-level functions in place with `pass` during testing (note `_free_slot_7` sits directly above top-level snake globals—only modify its 2-line body). Never replace `nm = []` at slot 0 of `tu[u]` with a primitive (hangs `TFWR_FAST=0`) and never drop the `_dm` sentinel in `m6_blk` (hangs seed 1189).
- **Background worker power burn:** Extra compute on background workers (`cyc_tables`, `m6_blk_setup`, `dm_worker`) burns real `ITEM_POWER` (`1.0125/s`), costing `+0.17s..+0.41s` when seeds cross a sunflower threshold.
- **Confirmation:** Confirm any winner on 1,024–2,048+ fresh, un-forked whole runs **without** `--crn` (1-tick early/mid-game shifts diverge RNG and require large N), plus 14/14 canary seeds and a `TFWR_FAST=0` bit-exact parity check. Keep `--sweep` under ~15 variants to avoid OOM.
- **Hard invariants:** Keep `AST <= 100,000` (`--audit` prints exact count), `0` hangs/failures (one hang voids a leaderboard attempt), and no regression in `3+ snakes` or cactus shorts.
- **Rare crashes:** 8,192 clean seeds do not clear a change to the late chain: `f4e2f1c` passed them and crashed on about 1 run in 8,000. Count failures on 24k+ seeds before pushing: `rarecheck.py OLD.py NEW.py` (tfwr-sim skill) does it with a fraction of the runs.
- **Rare paths & canary seeds:** 32–256 seed coverage misses live ~1% safety fallbacks (such as `if not nxt:` in `play()` or `if not cmp:` in `use_blk`); confirm deletions on 512+ fresh seeds and check statically for undefined names. Regression canaries: `45` (carrot/seed hang), `820` (hay/wood guard), `1135` (drone-slot deadlock), `2211` (12x12 pumpkin livelock), `7042` (`max_drones > width`), `7156` (cactus round-43 hang / dino Phase 3 death), `7266` (`e_pm_pf1` 0-carrot `measure()` None), `60232` (maze exit hang), `70070` / `80033` (snake `measure()` returning `None`), `80408` (early maze launch / worker treasure race), `81934` (Phase 4 `ch_h[t15]` OOB at `k < 16`), `140033` (sunflower-to-pumpkin chain hang), `200066` (1-round cactus livelock).
- **Tool caveat:** `snake_model.py` uses an outdated TPS constant (`5320`); real Speed-5 powered TPS is `6075`.

## Hard Ceilings & Proven Dead Ends

These ideas have already been closed by ceiling tests or exhaustive evaluation—do not spend time retrying them:

- **Global ceiling:** Even with impossible god-mode oracles (perfect companions, unlimited water/fertilizer, near-zero growth and compute), the run still takes ~12 minutes of unavoidable game actions. A 2x speedup is impossible under the rules; remaining real gains are small.
- **Unlock set & macro order:** Both the unlock set and its macro order are at their optimum. Dropping any current upgrade or adding extra tiers (`Fertilizer 4`, `Grass 6`, `Watering 7`, `Trees 6`, `Pumpkins 6`, `Cactus 4`, `Megafarm 5`, `Dinosaurs 6`, `Polyculture 2+`, `Expand 8`) loses time. Running the final maze before the snakes, shrinking the world with `set_world_size`, or moving major unlocks (`Sunflowers`, `Polyculture`, `Pumpkins`, `Megafarm`, `Expand 4–7`) earlier all lose overall.
- **Early game (`Start -> Megafarm 1`):** Heavily zero-sum—local gains almost always repay downstream via missing stock or water tanks. Pre-Polyculture companion RNG is unobservable (SHA-256 seeded), capping static layouts at `<= 1/3` hits (already near optimum). `Expand` resets ground to grassland (pre-tilling across expands is wasted), and banking water before `Megafarm 1–2` hurts higher-value earlier crops.
- **Mixed farming & polyculture:** Shrinking growth-bound multi-drone fields or using static companion lattices drops net water-assisted output. Post-`Megafarm 1` water stock stays near zero, so reshuffling pour thresholds is flat; cross-strip companion servicing on `12x12` mostly collides with neighbors' unripe crops.
- **Power / sunflowers:** Every power round is needed; skipping or splitting rounds causes power starvation or doubles growth and per-level barrier waits. Idle drones blocked in `wait_for` still drain power retroactively on wake (only exited drones stop draining). Per-level rebalancing works for `<= 4` drones (already used) but loses on `16x16`.
- **Pumpkins:** Already near the growth and 20%-death-chain floor. Quadrant or sub-square harvests lose to cross-border merges, lost area, or diluted fertilizer; smaller final rounds merely shift leftover pumpkins downstream.
- **Cactus (`12x12` and `16x16`):** The current layouts (4-round `12x12` and 6-separator `195`-cell `16x16`) are globally optimal. Wider bands add cross-drone seams, and filling additional cells adds more variance and actions than one round saved. Standing-plant rewrites, dynamic helpers, and loosening safety barriers cause shorts or hangs.
- **Wood and carrot tails before the 16x16 pumpkins:** ~2% of runs enter the 16x16 sunflower round with under ~4,000 wood and lose 4-5 s growing trees, and ~0.1% run out of carrots in the last pumpkin round and lose ~25 s. Together that is about 0.1 s of mean; adding a wood goal to the preceding 12x12 carrot stage did not recover any of it.
- **Mazes:** Disjoint parallel sub-mazes lose to worse parking efficiency and higher weird-substance costs. Dynamic mid-maze wall pooling / Voronoi re-splitting costs more in communication or compute than its small oracle ceiling (no cheap multi-drone broadcast channel exists). During snake time, 13 drones on a `5x5` corner mini-maze is the unique full-coverage setup that leaves enough helper slots for the snake.
- **Dinosaur snake:** Online graph-search and dynamic-cycle planners (BFS, A*, spanning trees, lane modes) lose live because the VM has no bitwise ops and cannot beat the 33-tick move floor. In Phase 4, the current Hamiltonian cycle beats tested alternatives and anti-spread caps lose. In Phase 5, skipping empty blocks traps the body and explodes moves, 180-degree reversals are blocked by the live tail, and the current block-mode library already beats free-form BFS at high tail lengths (the audit's `bfs` column is a single-apple bound, not a sustainable policy).
- **Exploits & side channels:** RNG prediction, bone duplication, stuck-treasure gold taps, apple confinement, and cactus replay are all blocked by game mechanics. Using `set_execution_speed` as a broadcast channel loses to polling overhead. `simulate()` is not ported in `tfwr_sim` and per the game wiki returns only elapsed seconds.
- **Broad compute trimming:** Remaining non-polling compute is spread thinly across many functions. Splitting `if A and B:` (no `else`) into nested ifs saves one tick whenever `A` is false and `x != None` costs one tick more than truthiness; doing both on the ~150 hottest lines gave only -0.21 s (32,768 seeds) and used up the AST budget. Other blanket micro-optimizations (CSE, localizing globals—local and global reads cost the same in TFWR's VM) yield negligible gains and risk cactus timing shorts or deep-copy stalls on `spawn_drone` / `wait_for`.
