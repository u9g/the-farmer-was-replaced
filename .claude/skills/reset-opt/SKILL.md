---
name: reset-opt
description: Map, phase fork commands, invariants, and proven dead-ends for optimizing run_reset.py (Leaderboards.Fastest_Reset). Use before profiling or editing run_reset.py so you target live bottlenecks instead of re-exploring tight or already-ruled-out ideas.
---

# `run_reset.py` Optimization Notes

Target: `run_reset.py` (~14,000 lines, `~92,610 / 100,000` AST nodes, launched by `run_reset_lb.py` for `Leaderboards.Fastest_Reset`, ~21:14 mean).

## File Map (approximate line ranges)

- **1–60**: helpers (`go_n`, `go`, `wet`, `width`, `lvl_mult`)
- **61–258**: `opening()` (`Expand 1..2`, `Speed 1..2`, `Carrots 1`)
- **259–462**: drone fan-out (`all_drones_v`, `spawn_node`, `fan`)
- **463–2523**: early/mid mixed farm & polyculture (`mixed_job`, `mixed_ham`, `choose3`, `mixed_blk`, `1d 4x4` staircase lattice, `4d poly 8x8/12x12`)
- **2524–3899**: `mz_serve3` (2/4/8/16-drone mazes), `mz_kidq_m`/`mz_splitq_m`
- **3900–4361**: `wsub_job` (pre-cactus weird substance)
- **4362–4768**: power (`power_round2`, `sun_plant2`, `sun_cut2`, `power_mini`, `power_check`)
- **4769–5241**: pumpkins (`pk_job`, `pk_pass`, `pumpkin_round`)
- **5242–9447**: cactus (`b3_d12`, `b3_job12` 12×12; `b3_job16`, `b3_pk_f*`, `b3_d12_run2`, `b3_jc_plant_sort`, `b3_cj_fix_*`, `cactus_round` 16×16)
- **9448–10601**: shared mazes (`mz_explore_edges4`, `mz_explore_edges`, `mz_explore3`, `mz_serve_1d`, `mz_life2`, `maze_round`)
- **10602–13643**: dinosaur snake (`cyc_tables`/`U_TAB`/`U_TAB_D`, `m6_blk_setup`, `dino_find_dip`, `play()` with `_p3f` suffix-min Phase 3 early exit, `dino_round()`)
- **13644–13960**: `farm`, `run_plan`, `PLAN`

## Fast Phase Screening Commands

Always use `run_reset.py --leaderboard fastest_reset` (not `run_reset_lb.py`) with `--fork-at`:

- Early (`0:00 → ~10:05`): `--until megafarm` (or `--fork-at sunflowers=1 --until megafarm=1`)
- Mid pumpkins/mixed (`~10:05 → ~16:40`): `--fork-at megafarm=1 --until cactus=3`
- 12×12 cactus (`Mazes 2–3`): `--fork-at cactus=2 --until megafarm=3`
- 16×16 cactus (`Dinosaurs 1–5`): `--fork-at cactus=3 --until mazes=5`
- Final snake + maze (`Leaderboard`): `--fork-at mazes=5`

Confirm any winner on 128–256 fresh whole runs **without** `--crn`, check `Seed 45` (carrot/seed hang canary), verify `AST <= 100,000`, `0` cactus shorts, and `0` regression in Dino `3+ snakes`.

## Key Invariants & Proven Dead-Ends (Do Not Repeat)

- **Early-game zero-sum law & `4x4` Torus Manhattan-3 law:** Shifting hay/wood/carrot ratios before `Megafarm 1` often looks `-10s` to `-25s` faster to a local unlock, then pays it back downstream — always verify early changes on whole runs. On `1d 4x4`, the 4 main diagonals (`D0=Tree, D1=Car` walked in an 8-step `(North, East)×4` staircase while leaving `D2=Bushes` and `D3=Grass` static) uniquely maximize torus Manhattan-3 `P_hit = 30.56%` (`2.222×`, `trAdj = 0`). Generalizing static companion lattices to growth-bound multi-drone grids (`2d 6x6`, `4d 8x8`) fails by the **Linear-Water Invariance Law** (`rate(K) = M(K)*(K + 4*W_tot)/7.0` decreases for `K < N/2`, and dry cells hurt `Expand 5`/`Polyculture 1` pumpkins by `+4.3s..+5.0s`). On `4x4`, `sun_car=524`, `0.42` water cap, `*6//10` wood exit, and full 16-cell `4x4` `power_mini` are sharp optima (partial `4x4` `power_mini` loses `+3.6s..+11.3s` whole-run).
- **Cactus (`b3_job12` 12×12 & `b3_job16` 16×16):** Tightly balanced against the 1.0s grow floor; `~55%` of `16x16` `maxW - avgW` (`0.20s`) is irreducible stochastic order-statistic spread across 16 drones. Standing-plant in `b3_pk_f2` (`D0`/`D8`) or `b3_d12_run2` (`D3`), flipping `D3`/`D5` into `rl == 1`, multi-tank `use_item(i_wat, 2)` on `16x16`, widening `want_1`, and spending water on cactus before `Cactus 3` all cause shorts or regressions.
- **Dinosaur snake (`play()`):** `dino.ops` floors permanently at `33` ticks/move once `k >= ~82`. `K2=86`, `FREE_LIMIT=26`, `HL=25`, `JMAX=1`, and 40-mode 4-row blocks are tightly tuned: `K2` sweeps `64..145` all lose `+1.9s..+19.7s`; dynamic 2-row bands lose `+109s`; Phase 5 k-capped empty-block skips & cross-midline teleports lose `+0.36s..+10.4s`; Phase 5 4-block (128-cell) supermodes lose `+0.24s..+1.35s`; full-board BFS dip oracle has `<1.3s` raw ceiling; mid-walk dip retries lose `+0.53s..+1.70s`; raising Phase 3 `alive`/`sides` flood caps above `12` costs more compute on healthy seeds than it saves on rare `k=25..29` deaths (`+0.28s` net); precomputing multi-block `c_pref`/`c_suf` on 14 background drones causes power starvation (`+42.5s`). Never suicide on `u - tail >= 255` in Phase 4 — hand off cleanly to Phase 5 (`break`).
- **Snake Phase 4 laps (k 26->86):** body spreads over 150–229 of 256 cycle slots, so 70–85% of apples land in skipped cells behind the head (22–38 moves vs 7–11 ahead), ~42s/run. Lap pacing (no gain), body-spread caps (+1..+40s), `HL` 22/28/31, `DIP_K_MAX` 75/95, `M6_LIN_STEP` 24/40 are noise or worse on fresh seeds; fertilizing late final-round sunflowers (`SUN_FZ` 0.3..0.9) loses (weird flowers give half power); the final power round (~3s) cannot be skipped (power at snake 2 end 196–617 vs ~650 needed). Snake1->snake2 gap 0.04s, snake2->maze 3.3–3.6s.
- **Snake free-path (body-aware BFS) in Phase 4 is compute-bound:** a zero-cost safe-path oracle would save ~12s (k 26-86, both snakes; the old `<1.3s` dip-oracle note only covered fixed cycle-rejoining shapes), but in-VM BFS costs ~9 ticks/cell (~2,200 ticks/apple incl. tail-reach check) vs a 1,300-2,100-tick walk, and helpers cannot hide it (the apple after next is only readable on the next apple). Net ~0 at k 26-40, loss above; the oracle also dies 5/40 over k 26-86. `FREE_LIMIT` is 30 in code.
- **Pumpkins (`pk_job`/`pk_pass`):** Already at 93–95% of teleportation + unlimited-fert speed-of-light lower bound. `PK_PERS_C < 1.4` runs out of carrots mid-batch (`+5.8s`); `Cactus 3` carrot mult `<1.18` hangs at `1.14`; idle-drone perimeter/neighbor helping, spine-peek (`get_entity_type(dir)`/`measure(dir)`), nearest-neighbor `todo`, `adj2`, zero-transit restarts, fresh-replant fert splitting, and aggressive straggler watering (`>0.5`) all regress or are neutral.
- **Polyculture / Sunflowers / Mazes:** On a `12×12` torus, `6×6` blocks have identical perimeter (`24`) to `3×12` strips and gain nothing (`-0.04s`); `4d poly 12x12` is 90% action-bound so extra rerolls/JIT lose `+0.7s..+6.3s`; `dist=1` Tree JIT and `Trees 5` Grass halo sprints regress on top of `4d poly 8x8` surplus watering (`+0.66s..+8.2s`); `WM_LO = 0.25` is a sharp V-shaped optimum; petal-weighted sunflower watering before `Cactus 3` hurts downstream pumpkin soil moisture (`+0.7s..+7.8s`); partial `12x12` sunflowers (`SUN_TARGET=820..1000`) trigger extra late power rounds; removing `rl[v]` global barriers in `power_round2` increases `not_max` (`+1s..+6s`); dynamic 2-drone position tracking on `8x8 2d` mazes breaks the 2-server `nearD` equilibrium (`+0.10s..+14.85s`); 83–100% of maze `detT` is undiscovered broken walls (`p=0.002`/reposition).
- **Polyculture 1 cannot move earlier:** 2–8 places earlier, alone or with Pumpkins 1/2, loses `+5.6s..+60s` (best: Pumpkins 2 + Poly before Carrots 4 `+5.7s`): the 3000 pumpkins cost ~74s at 6x6/Pumpkins 1 or ~40s at 8x8/Pumpkins 1 vs 19s now, and only ~60s of pre-poly mixed farming remains after Megafarm 1 (the `pre_comp` 5:05 ceiling is mostly before Pumpkins is reachable).
- **Maze serving / maze power are at their floor:** main-drone `mz_serve3` polling is waiting for another drone's find (one treasure per maze), not power; optimal fixed parking is within ~0.24 steps of the current split (<=0.4s). Skipping/deferring the Megafarm 2 power round `+3.6s` (moves to Carrots 4 at +9.6s), 12x12 Megafarm 3 power target x1.25..1.8 `-0.2s..+2.6s`, x0.5/0.8/skip `+4.5..+20s`, `MZ_RACE` 3..10 neutral. Polling costs no extra power (every live drone drains 1 power / 30 actions).
- **`PLAN` order & VM rules:** `Trees 5` before `Watering 5` wins (`-1.0s`); early `Fertilizer 2/3` wins; 25 other adjacent swaps lose `+0.2s` to `+64s`. In TFWR's VM, local vs global variable reads cost the same ticks (do not waste AST localizing globals); `for q in list:` is faster than index loops; inlining hot callees and hoisting loop-invariant dict/cost unpacking saves real compute. Watch the `100,000` AST node cap (`--audit` prints exact AST count; `COVERAGE=` + `cov_report.py` in tfwr-sim finds dead/rare code to cut).
- **Unlock set is optimal (whole runs, 32 crn):** dropping any mid-tier upgrade loses: Fertilizer 3 `+2.9s`, Fertilizer 2+3 `+5.1s`, Carrots 6 `+12.6s` (it halves plant/harvest work per carrot; wood per carrot is level-invariant since seed cost doubles with yield), Trees 5 `+37s`, Pumpkins 5 `+65s`, Carrots 5+6 `+70s`, Watering 6 `+82s`, Watering 5+6 `+137s`, Grass 5 `+186s`. Adding loses too: Fertilizer 4 `+3.6s`, Grass 6 `+4.8s`, Watering 7 `+14s`, Trees 6 `+21s`, Pumpkins 6 `+52s`; Cactus 4 (720k pumpkins) hangs `b3_job16`.
- **Drone unlocks cannot move earlier as blocks:** Fertilizer 1/Mazes 1/Megafarm 1 before Speed 4 `+39..+51s`, before Expand 4 (4x4 maze) `+168s`, before Trees 3 `+25s`; Megafarm 2 before Trees 4 `+5s`, with Speed 5/Watering 4/Grass 4 shuffled `+10..+45s`; Megafarm 3/4 before Mazes 2/3 hang (mid-maze buy expects Mazes 3's x2). Gold/treasure scales with field area and a Speed level beats a 2nd drone.
- **12x12 Megafarm 3->4 maze:** extra 4 drones join 0.4s after the buy (nearD 6.3 -> 3.1); per-find latency is at the (nearD+1) action ideal; the only gap is fixed territories vs a re-split after walls break (best split 2.35 vs 3.0, ceiling ~3-4s, needs mid-maze map sharing). Partial power round (`SUN_TARGET` x0.6..0.9) wins -3.9s locally, loses +3.9..+4.3s whole-run (Expand 7/Cactus 3 pay it back).
- **Snake Phase 4/5 shortcuts:** play() Phase 4 already is Hamiltonian-cycle shortcutting (`U_TAB`); removing shortcuts from k=60..80 `+2..+17s`; an early hole-free handoff to Phase 5 (K2 96..100, slack 10..40) `+1.1..+3.4s`. ops reaches 33 at k~100 (not 82). The k 86-88 handoff costs ~70 extra moves/snake (~1s) but smoothing it did not recover it.
