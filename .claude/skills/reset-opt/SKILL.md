---
name: reset-opt
description: Playbook, traps, canary seeds, and proven dead ends for optimizing run_reset.py (Leaderboards.Fastest_Reset). Read before profiling or editing run_reset.py.
---

# Optimizing `run_reset.py` (`Leaderboards.Fastest_Reset`)

Target: minimize mean time of `run_reset.py` on `Leaderboards.Fastest_Reset` (always invoke `run_reset.py --leaderboard fastest_reset`, not `run_reset_lb.py`).

**Current baseline:** ~18:24 (~1,105s mean), **AST ~99,986 / 100,000**. Headroom is ~14 AST nodes — before adding code, run `COVERAGE` + `cov_report.py` to reclaim AST from dead, cold, or repeated blocks.

**Hard invariants:** `AST <= 100,000` (`--audit` prints exact count), `0` hangs or failures (one hang voids an attempt), no regression in `3+ snakes` or cactus shorts.

## Optimization Loop

1. **Find real time and tail cost:** Run `--profile --audit --whatif`, `UNLOCK_TSV` + `unlock_dist.py`, and `COV_SEEDS` + `cov_seeds.py` (`branches` / `counts`). Inspect slow or outlier seeds with `--trace` instead of adding `quick_print`.
2. **Price the ceiling before rewriting:** Use `COMPUTE_FN` (factor `0.05`, never `0` on busy waits), `GIVE_AT`, or `--tweak` paired on `--sync` (`LB_ALL_RUNS=1`) to verify an idea has meaningful headroom.
3. **Screen fast:** Compare baseline and candidates in one command with `--sync --stop-early`, or in a safe `--fork-at` / `--until` window (with `STOCK_PRICE` for `--until`).
4. **Confirm before pushing:**
   - Fresh un-forked whole runs with `--sync` (typically 512–2,048+ seeds until the paired `±` settles the gain; snake-path tweaks benefit less from `--sync` and need more seeds).
   - All 14 canary seeds (below).
   - `TFWR_FAST=0` bit-exact parity check on representative seeds.
   - `rarecheck.py OLD.py NEW.py` over 32,768 seeds (8,192 clean seeds is not enough for late-chain edits — `f4e2f1c` passed 8,192 and crashed ~1 in 8,000).
5. **Commit and push each verified win straight to `main`** (per `commit-and-push`).

## Safe `--fork-at` Checkpoints

`--fork-at` waits until the main drone is alone and resets all module globals, so several natural-looking checkpoints fire late or corrupt state:

- **Early game (`Start -> Megafarm 1`):** Run from scratch with `--until megafarm=1` + `STOCK_PRICE`. Do not fork at `trees=2` (corrupts 3x3 phase state).
- **Mid game:** `--fork-at megafarm=1 --until cactus=3` **without `--crn`** (with `--crn`, `--fork-at megafarm=1` has a ~`+0.46s` false-negative bias even on semantically identical edits). Do not fork at `expand=6` (resets `LAST_CACTUS_12X12_TIME` and `SUNFLOWER_CHAIN_MIXED_GOAL`, distorting `12x12 -> 16x16`).
- **12x12 cactus:** `--fork-at pumpkins=5 --until megafarm=3`. Do not use `cactus=1` (resets timing globals) or `cactus=2` (fires after the batch).
- **16x16 cactus:** `--fork-at expand=7 --until mazes=5`. Do not use `cactus=3`, `mazes=4`, or `dinosaurs=*` (all fire after the batch). For 16x16 power-round planting changes, fork at `megafarm=4` or run whole runs because `expand=7` loses the handover.
- **Final snakes + maze:** `--fork-at mazes=5` with `--seed 100+` (seed `17` hangs as a fork artifact; `--fork-at mazes=5` also resets `DM_ST[4]=None`, causing a fake `1.8s` compute spike on `dm_want` that is `0.0s` on whole runs).

## Traps & Code Invariants

- **Memory & hang protection:** Memory grows ~0.5 MB per run in one process; keep `scripts * seeds <= 10,000` (and `<= 4` full `run_reset.py` scripts on large runs, `<= 15` variants per `--sweep`). Set `TFWR_MAX_RUN_S` (`560` early / `900` mid / `1250` full) to abort hung mutants in `<0.1s`. Keep the run cache enabled (do not set `TFWR_RUN_CACHE=0` for standard A/B or keyed env vars).
- **Window stock drain:** `--until` screens over-credit edits that finish with less water, carrots, wood, hay, power, or pumpkins and repay it downstream. Rank with `STOCK_PRICE` and verify on whole runs.
- **Startup-tick & sentinel sensitivity:** Deleting a dead top-level `def` shifts startup ticks and desyncs 20s water-tank clocks on plain/`--crn` runs; stub removed top-level functions in place with `pass` during screening (note `_free_slot_7` sits directly above top-level snake globals — only edit its 2-line body). Never replace `nm = []` at slot 0 of `tu[u]` with a primitive (hangs `TFWR_FAST=0`) and never drop the `_dm` sentinel in `m6_blk` (hangs seed `1189`).
- **Background worker power burn:** Extra compute on background workers (`cyc_tables`, `m6_blk_setup`, `dm_worker`) burns real `ITEM_POWER` (`1.0125/s`), costing `+0.17s..+0.41s` when seeds cross a sunflower threshold.
- **Rare fallbacks & 14 canary seeds:** 32–256 seed coverage misses live ~1% safety fallbacks (such as `if not nxt:` in `play()` or `if not cmp:` in `use_blk`); confirm deletions on 512+ seeds and check statically for undefined names. Always test these 14 regression canaries:
  - `45` (carrot/seed hang)
  - `820` (hay/wood guard)
  - `1135` (drone-slot deadlock)
  - `2211` (12x12 pumpkin livelock)
  - `7042` (`max_drones > width`)
  - `7156` (cactus round-43 hang / dino Phase 3 death)
  - `7266` (`e_pm_pf1` 0-carrot `measure()` None)
  - `60232` (maze exit hang)
  - `70070`, `80033` (snake `measure()` returning `None`)
  - `80408` (early maze launch / worker treasure race)
  - `81934` (Phase 4 `ch_h[t15]` OOB at `k < 16`)
  - `140033` (sunflower-to-pumpkin chain hang)
  - `200066` (1-round cactus livelock)

## Hard Ceilings & Proven Dead Ends

Already closed by ceiling tests or exhaustive evaluation — do not spend time retrying:

- **Global ceiling:** Even with impossible god-mode oracles (perfect companions, unlimited water/fertilizer, near-zero growth and compute), unavoidable game actions still take ~12 minutes. Remaining real gains are small and surgical.
- **Unlock set & macro order:** Both are at their optimum. Dropping any current upgrade or adding tiers (`Fertilizer 4`, `Grass 6`, `Watering 7`, `Trees 6`, `Pumpkins 6`, `Cactus 4`, `Megafarm 5`, `Dinosaurs 6`, `Polyculture 2+`, `Expand 8`) loses time. Running the final maze before snakes, shrinking the world via `set_world_size`, or moving major unlocks (`Sunflowers`, `Polyculture`, `Pumpkins`, `Megafarm`, `Expand 4–7`) earlier all lose overall.
- **Early game (`Start -> Megafarm 1`):** Heavily zero-sum — local gains almost always repay downstream via missing stock or water tanks. Pre-Polyculture companion RNG is SHA-256 seeded (unobservable), capping static layouts at `<= 1/3` hits (already near optimum). `Expand` resets ground to grassland (pre-tilling across expands is wasted), and banking water before `Megafarm 1–2` hurts higher-value earlier crops.
- **Mixed farming & polyculture:** Shrinking growth-bound multi-drone fields or using static companion lattices drops net water-assisted output. Post-`Megafarm 1` water stock stays near zero, so reshuffling pour thresholds is flat; cross-strip companion servicing on `12x12` mostly collides with neighbors' unripe crops.
- **Power / sunflowers:** Every power round is needed; skipping or splitting rounds causes power starvation or doubles growth and per-level barrier waits. Idle drones blocked in `wait_for` still drain power retroactively on wake (only exited drones stop draining). Per-level rebalancing works for `<= 4` drones (already used) but loses on `16x16`.
- **Pumpkins:** Already near the growth and 20%-death-chain floor. Quadrant or sub-square harvests lose to cross-border merges, lost area, or diluted fertilizer; smaller final rounds merely shift leftover pumpkins downstream.
- **Cactus (`12x12` and `16x16`):** Current layouts (4-round `12x12` and 6-separator `195`-cell `16x16`) are globally optimal. Wider bands add cross-drone seams; filling extra cells adds more variance and actions than one round saved. Standing-plant rewrites, dynamic helpers, and loosening safety barriers cause shorts or hangs.
- **Wood and carrot tails before 16x16 pumpkins:** ~2% of runs enter the 16x16 sunflower round with `< 4,000` wood (+4–5s growing trees), and ~0.1% run out of carrots in the last pumpkin round (+25s); ~0.1s total mean impact. Adding a wood goal to the preceding 12x12 carrot stage recovered none of it.
- **Mazes:** Disjoint parallel sub-mazes lose to worse parking efficiency and higher weird-substance cost. Dynamic mid-maze wall pooling / Voronoi re-splitting costs more in communication or compute than its small oracle ceiling (no cheap multi-drone broadcast channel exists). During snake time, 13 drones on a `5x5` corner mini-maze is the unique full-coverage setup leaving enough helper slots for the snake.
- **Dinosaur snake:** Online graph-search and dynamic-cycle planners (BFS, A*, spanning trees, lane modes) lose live because the VM has no bitwise ops and cannot beat the 33-tick move floor. In Phase 4, the current Hamiltonian cycle beats tested alternatives and anti-spread caps lose. In Phase 5, skipping empty blocks traps the body and explodes moves, 180-degree reversals are blocked by the live tail, and the current block-mode library beats free-form BFS at high tail lengths (the audit's `bfs` column is a single-apple bound, not a sustainable policy).
- **Exploits & side channels:** RNG prediction, bone duplication, stuck-treasure gold taps, apple confinement, and cactus replay are blocked by game mechanics. Using `set_execution_speed` as a broadcast channel loses to polling overhead. `simulate()` is unported and returns only elapsed seconds in-game.
- **Blanket compute micro-opts:** Remaining non-polling compute is spread thinly across many functions. Local and global reads cost the same in TFWR's VM; hot `if A and B:` nesting and truthiness over `!= None` have already been harvested (`-0.21s` on ~150 lines, filling the AST budget). Further blanket micro-opts yield tiny gains and risk cactus timing shorts or deep-copy stalls on `spawn_drone` / `wait_for`.
