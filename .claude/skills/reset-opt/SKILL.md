---
name: reset-opt
description: Map, phase fork commands, invariants, and proven dead-ends for optimizing run_reset.py (Leaderboards.Fastest_Reset). Use before profiling or editing run_reset.py so you target live bottlenecks instead of re-exploring tight or already-ruled-out ideas.
---

# `run_reset.py` Optimization Notes

Target: `run_reset.py` (~6,400 lines, launched by `run_reset_lb.py` for `Leaderboards.Fastest_Reset`, ~25:20 mean).

## File Map (approximate line ranges)

- **1–113**: helpers (`go_n`, `go`, `wet`, `width`, `lvl_mult`)
- **114–150**: drone fan-out (`all_drones`, `spawn_node`)
- **150–822**: early/mid mixed farm (`mixed_job`, `mixed_ham`, `choose3`, `tend_plain`, `tend_fm`)
- **823–1187**: `mz_serve3` (4/8/16-drone mazes) + `tend_fast`/`tg`/`tt`/`tb`/`tc`
- **1188–1521**: polyculture (`pw_*`, `mixed_seg`) + `mz_splitq`/`mz_kidq`/`mz_park`
- **1522–1611**: `wsub_job` (pre-cactus weird substance)
- **1612–2244**: power (`power_round2`, `sun_plant2`, `sun_cut2`, `power_mini`, `power_check`)
- **2245–2472**: pumpkins (`pk_job`, `pk_pass`, `pumpkin_round`)
- **2473–3256**: cactus (`bd_plan`, `bd_job` 12×12 2-wide bands; `cactus3_job` 16×16 3-wide bands; `cj_fix`, `cj_sort`, `cactus_round`)
- **3257–4258**: shared mazes (`mz_explore`, `mz_serve`, `mz_life2`, `maze_round`)
- **4259–5955**: dinosaur snake (`mk_path`, `play()`; 2 snakes `k=255` + `k=245`)
- **5956–6400**: `farm`, `opening`, `run_plan`, `PLAN`

## Fast Phase Screening Commands

Always use `run_reset.py --leaderboard fastest_reset` (not `run_reset_lb.py`) with `--fork-at`:

- Early (`0:00 → ~11:00`): `--until megafarm` (or `--fork-at sunflowers=1 --until megafarm=1`)
- Mid pumpkins/mixed (`~11:00 → ~19:50`): `--fork-at megafarm=1 --until dinosaurs=3`
- 12×12 cactus (`Mazes 2–3`): `--fork-at cactus=2 --until megafarm=3`
- 16×16 cactus (`Dinosaurs 2–5`): `--fork-at megafarm=4 --until dinosaurs=5`
- Final snake + maze (`Leaderboard`): `--fork-at dinosaurs=5`

Confirm any winner on 128–256 fresh whole runs **without** `--crn`.

## Key Invariants & Proven Dead-Ends (Do Not Repeat)

- **Early-game zero-sum law:** Shifting hay/wood/carrot ratios before `Megafarm 1` (e.g., 3×3 4C/4B/1G, forcing Carrot+Bush, `Trees 3` 1-col Grass Ring, moving `Expand 4` before `Sunflowers`) often looks `-10s` to `-25s` faster to a local unlock, then pays it back or regresses downstream due to lower banked stock. Always verify early changes on whole runs.
- **`cactus3_job` (16×16 3-wide bands):** Already tightly balanced against the 1.0s cactus grow floor (`t_last_plant + 1.0s ≈ t_sort_done`). Interleaving 1-pass plant+fix pushes `t_last_plant` back and adds grow wait; spending water on cactus before `Cactus 3` starves `Cactus 3` pumpkins.
- **Dinosaur snake (`play()`):** `dino.ops` floors permanently at `33` ticks/move once `k >= ~82` (due to `.floor()`). `K2=80`, `FREE_LIMIT=26`, `JMAX=1`, and 40-mode 4-row blocks are tightly tuned: dynamic 2-row bands lose `+109s`, 4-row empty-block skipping loses `+6.7s`, and `WALK`+lazy `hist` loses `+2.0s`.
- **Pumpkins (`pk_job`/`pk_pass`):** `PK_PERS_C < 1.4` runs out of carrots mid-batch (`+5.8s`); `PK_PERS_MIN = 2` on 6×6 risks carrot-exhaustion hangs (`1.4 * 36` is only `+1.6σ`); cross-drone idle helping pulls drones off `(px[0], py[0])` at harvest and regresses.
- **Polyculture / Sunflowers / Mazes:** `tend_fm` companion rerolling (`RR_FEW > 1` on 2d/4d) and leaving ripe companions unharvested or blocking `WANT` overwrites (`not (cp in WANT)` on primary claims) lose `+4s` to `+7s`; `WM_LO = 0.25` is a sharp V-shaped optimum (both `0.20` and `0.40` lose `+3s`–`+4.4s`); on a torus, `6×6` blocks on `4d 12×12` have the exact same perimeter (`24`) as `3×12` strips and gain nothing (`+0.46s`), whereas `4×4`/`3×3` blocks on `16d` halve perimeter (`16` vs `32`) and win; `SUN_GRADED` before `Dinosaurs 1` drains pumpkin water; removing `rl[v]` global barriers in `power_round2` increases `not_max` and loses `+1s`–`+6s`; `power_mini` mid-plant kickstart without replanting regresses on whole runs; lowering `MZ_RESCUE`/`MZ_LOST`, raising `MZ_RACE` above `4` (8×8/12×12) or `5` (16×16), Python Voronoi re-centering in `mz_split`, or enabling BFS wall-probing on 1-drone `MF1` loses `+0.3s` to `+44s`; `bd_job` cuts `[0,24,44,72,97]` and non-persistent `bd_job` are already optimal (`12×12` cactus).
- **`PLAN` order & VM rules:** `Trees 5` before `Watering 5` wins (`-1.0s`); 25 other adjacent swaps all lose `+0.2s` to `+64s`. In TFWR's VM, local vs global variable reads cost the same ticks (do not waste statements localizing globals); `for q in list:` is faster than index loops; inlining hot callees and hoisting loop-invariant dict/cost unpacking saves real compute.
