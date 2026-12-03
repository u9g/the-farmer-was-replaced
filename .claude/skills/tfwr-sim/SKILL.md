---
name: tfwr-sim
description: Run and benchmark The Farmer Was Replaced scripts offline with a headless port of the game. Use when asked how fast a farming script is (items per minute), to compare or optimise script versions for a crop, to explain where a script spends its ticks, or to check a script against the running game.
---

# tfwr-sim

`tfwr_sim.rs` (next to this file) is a single-file headless Rust port of the game (nightly Rust, no crates). Run `--help` for all CLI flags (`--seeds`, `--brief`, `--leaderboard`, `--profile`, `--audit`, `--whatif`, `--tweak`, `--until`, `--fork-at`, `--sweep`, `@NAME=val`, `--crn`).

## Usage

```
cargo +nightly -Zscript <skill folder>/tfwr_sim.rs script.py [script2.py ...] --seed 1 --seeds 32 --brief
```

- Pass all scripts and `--seeds` in one command (parallel across cores, paired by seed) rather than looping in the shell. Always include the baseline in the same command. Paired leaderboard comparisons report the mean time difference, its standard error, and how many shared seeds saved at least five seconds.
- First build after `tfwr_sim.rs` changes takes ~25s; subsequent runs reuse cargo's cache.
- For leaderboard runs, pass the launcher script or `--leaderboard NAME` (`leaderboard_run()` is not run inside a script). **With `--fork-at`, pass the entry script + `--leaderboard NAME`, not the launcher script.** Mining DLC and `simulate()` are not ported.

## Fast Optimization Workflow

1. **Profile & audit first:** Run `--profile --audit --whatif --seeds 8` and inspect **Top main-drone overhead** (`polling + wait_for + compute`), `its wait_for time, by function`, **Worker Load Balance**, and the `--audit` domain tables (exact `AST X / 100,000` node budget in header, pre/post-polyculture economy, item leftovers + water evaporation tank-equivalents, **1b. Phase-Boundary Surplus** showing mean stock carried across every unlock including `water`/`fert` and tier jumps, per-phase polyculture companion miss buckets `unQ/othD/ovrW/noV/ign` plus `rerol`/`compLost`/`unrMv`/`unrM%`/`want(G/B/T/C)`, **2b. Water Pour Efficiency** binning tanks poured by soil moisture before pour `<0.02/.02-.25/.25-.50/.50-.75/>=0.75` plus overflow per `phase x crop`, **2f. Ripe Wait at Harvest** (per `phase x crop`: mean seconds a harvested crop had already been ripe, share harvested within 0.05s of ripening = growth-bound, share waiting >= 1s = action-bound lap; long waits mean the lap is too long for the crops' grow times — shorten it / drop filler visits and wait at unripe crops, the signal behind 8c33449's -2.7s), **2e. Drone Hand-offs** (drone-seconds from each `spawn_drone` to the drone's first plant/harvest/till/swap/use, keyed `spawned fn > first acting fn`; includes any growth/treasure wait before that first action, so read it as an upper bound on hand-off waste — chaining workers into the next job on their own block won -1s twice: 5f103df, 911642b), **2c. Dry Harvests While Water Is Banked** (per `phase x crop`: ripe growables harvested on dry soil `<0.02` while >= 1 water tank sat in stock — the signal behind the 3x3 watered hay-burst win, -11s; **2d. Water Timeline** per unlock stretch: tanks made, poured by crop, decayed from soil and stock after the buy (shows where water is banked vs. spent and whether a stretch is water-starved)), adjacent trees, per-phase `(size, drones)` sunflowers & pumpkins tables, move waste, maze serve excess `wrngT/detT/lagT`, dinosaur snake move ratio plus per-snake, `3+ snakes` early-death tracker & 8-bucket `k`-breakdown with time-aware body-avoiding `bfs` lower bound & `bfsSave`, and per-size cactus yield + steady-round `dt/avgW/maxW/imbal/maxG/barOvhd/growBnd/shorts`).
2. **Ceiling-check before big rewrites:** Never write a >30-line rewrite before a 5-line diagnostic or `--tweak` (including `poly_comp=1`, `pre_comp=1`, `water=1`, `free_water=1`, `free_fert=1`, `water_rate=`, `water.<crop>=1` for `grass/bush/tree/carrot/sunflower/pumpkin/cactus/mixed`, `water.pre=1`, `water.post=1`, `grow=`, `compute=`, `cost.*=`, `yield.*=`) confirms the theoretical ceiling isn't floored by growth time, water, or downstream stock.
3. **Screen fast, confirm once:** Batch variants in one `tfwr_sim` command (uses all cores; do not spawn subagents). Screen with 16–32 `--crn` seeds (`--fork-at` / `--until` for long runs), then confirm the combined finalist **once** on 128–256 fresh seeds **without** `--crn`.

Set `PHASE_DIFF=1` for a paired leaderboard comparison to see how much earlier each route reaches a shared unlock. The checkpoint column compares actual elapsed times, including when routes buy unlocks in different orders. Each row counts only seeds that reached that checkpoint in both runs. Set `WHATIF_PHASE=1` with `--whatif` to print the top 8 unlock stretches saved by each what-if variant, and `WHATIF_CEIL=1` to include ceiling variants (`water=1`, `poly_comp=1`, `pre_comp=1`, `power=0`). `--profile` now includes an **Exclusive Macro Subsystem Wall-Time Budget** (`opening`, `mixed`, `wsub`, `sunflowers`, `pumpkins`, `cactus`, `mazes`, `dino`, `other`), and `--audit` includes **1c. Tech-Tree Multiplier Delay & Pre-Jump Surplus**. Set `MIXMV=1` with `--audit` for **4c**: main-drone mixed-farm (`mixed_ham`/`mixed_job`/`mixed_blk`) move time per phase x crop left x cell parity, split unripe/ripe/prod/other. Set `CACTUS_PROF=<prefix>` to write per-seed per-round per-drone cactus critical-path traces (`<prefix>.<seed>.tsv` with `H` harvest rows and `D` drone timing/action rows) for head-of-line and barrier debugging. `ROUTE_TRACE=1` (with `--jobs 1`) prints every main-drone move/harvest/plant to stderr (cell, crop, ripe, companion match, soil water, items gained) plus each unlock. `PROFILE_LINES=N` prints N rows (default 25) in the `--profile` line tables. `TICK_TSV=<path>` logs exact per-`(line, ast_op)` VM ticks and game-seconds charged in `check_inc` (main drone + all drones, isolating pure VM compute + 1-tick reads on the exact source line that burned them, rather than attributing compute gaps to the next side-effect line). `LINE_TSV=<path>` (with `--profile`) writes per-line main-drone and all-drone compute/read/total seconds. `DINO_PEEK=1` is a snake oracle: `measure(<dir>)` on the dinosaur-hat drone returns the current apple's next cell, for ceiling checks of apple-lookahead ideas. `--tweak` applies to the whole run, including the part before a `--fork-at` point, so for a ceiling that starts at an unlock, subtract a `--until` run of that unlock under the same tweak.

## Cactus round critical path (CACTUS_PROF + cactus_prof_ceil.py)

`cactus_prof_ceil.py` (next to this file) reads `CACTUS_PROF` traces and prints, per drone, mean work done / last plant / last growth of its own cells / effective finish (start of its last weird-substance signal) / action counts / how often it is the slowest, then trace-based ceilings in seconds over 41 rounds: balanced drone means, perfect information (harvest at max over drones of work done and growth), last-drone single signal, every drone 1-2 actions faster, and `--cut "drone:actions,..;..."` for chosen drones (sim drone ids; 0 = main; the first planted cell maps them to script roles):

```
CACTUS_PROF=/tmp/cp/r cargo +nightly -Zscript <skill folder>/tfwr_sim.rs run_reset.py --leaderboard fastest_reset --until mazes=5 --seed 100 --seeds 8 --crn --brief
python <skill folder>/cactus_prof_ceil.py "/tmp/cp/r.*.tsv" --cut "10:3,12:3"
```

`--fork-at` forks only once the main drone is alone, so a fork at an unlock bought while workers run fires when they end: `run_reset --fork-at cactus=3` forks after the whole 42-round 16x16 batch (a `do_a_flip()` added to `b3_job16` measured `+0.000s`), while `--fork-at expand=7` sees it (`+37s`). Check a fork point with a deliberately slowed variant before trusting it.

## Per-function compute ceiling

`COMPUTE_FN=name:factor[:any][,...]` scales the cost of non-action ops and 1-tick reads while `name` is the drone's innermost frame (or anywhere on its call stack with `:any`); actions keep their 200 ticks. `COMPUTE_FN_MODULE=run_reset_cf` restricts it to a renamed copy, so one paired command gives the ceiling against the untouched script:

```
cp run_reset.py /tmp/cf/run_reset_cf.py
COMPUTE_FN=mz_serve3:0.5 COMPUTE_FN_MODULE=run_reset_cf cargo +nightly -Zscript <skill folder>/tfwr_sim.rs run_reset.py /tmp/cf/run_reset_cf.py --leaderboard fastest_reset --fork-at mazes=5 --seed 1 --seeds 32 --crn --brief
```

`COMPUTE_LINES=<start>-<end>:<factor>[,...]` does the same per source line range (first matching range wins; it multiplies any `COMPUTE_FN` factor; also limited by `COMPUTE_FN_MODULE`, so line numbers refer to the copy). An op counts toward the line of its current node (the statement/expression an error would name); node-less ops (jumps, pops, the `for` step) count toward the last node run, so split ranges at statement boundaries, not inside a loop body's header. Unset: output byte-identical. Use it to split a function's ceiling into blocks, one range per command (the run is deterministic per seed, but every change re-rolls the later run, so whole-run splits carry ~±0.15s chaos; `--until` windows and the final maze are far less noisy):

```
COMPUTE_LINES=4754-4831:0 COMPUTE_FN_MODULE=run_reset_cf cargo +nightly -Zscript <skill folder>/tfwr_sim.rs run_reset.py /tmp/cf/run_reset_cf.py --leaderboard fastest_reset --fork-at mazes=3 --until expand=7 --seed 101 --seeds 32 --crn --brief
```

`COMPUTE_FN_MAIN=1` restricts `COMPUTE_FN` to the main drone (a `run_plan` frame on the stack), for functions that workers run too (`mixed_ham`, `pk_pass`). Avoid factor 0 on drones that busy-wait (`while not can_harvest(): pass`): the wait loop then costs no time and the sim spins (34 min instead of 8 s per run); use 0.2 and scale up.

`LINE_TSV=<out.tsv>` with `--profile` writes every line's main-drone compute and read seconds at full precision (`file, line, compute, reads, total`), since the printed tables round to 0.1s; summing a function's rows gives an exact compute budget without a COMPUTE_FN run.

run_reset at 0.5 (2026-11-30): whole run -20s (play -5.9s; everything outside play is spread across worker drones and polling), largest single function mz_serve3 ~-2.9s summed (mid -1.8, final -1.1), _run_4x4 -1.0, _run_3x3 -0.9, mz_serve_1d -0.8, mixed_ham -1.3, pk_job -0.9; all else < 0.8s.

## Power diagnostic

`POWER_DIAG=1` with `--profile` prints power demand (1 power per 6,000 ticks summed over live drones; actions count 200) by job/function and kind (action / compute / poll / wait), the top idle burners, idle streaks by function and line (count, mean length, power, how many >= 2 s), and per unlock stretch: demand, idle share, power spent and gained, min and end stock, seconds below 25. `POWER_DIAG_PH=1` adds stretch > main-drone phase > worker function. `POWER_FREE=fn,...|*` with `POWER_FREE_MODULE=<renamed copy>` stops billing idle power for those functions in that copy only (a paired ceiling). Note: a drone blocked in `wait_for` is billed its whole wait when it wakes (only ending a drone stops the drain).

## Pricing items at an unlock (GIVE_AT)

`GIVE_AT='[mod@]unlock=level:item=n[,item=n][;...]'` adds items to stock right after the run buys that unlock level (negative `n` removes, floored at 0); `mod@` (or `GIVE_MODULE=mod` for entries without one) limits an entry to the measured script `mod.py`, so renamed copies price several points against the untouched script in one paired command (each script runs in its own sim, the `--fork-at` base part and the fork unlock included). Unset: output unchanged (md5 of `--brief`/`--audit` checked; `--profile` phase labels are not byte-stable even between two runs of one binary).

```
for u in fertilizer=3 cactus=1; do m=g_${u%=*}${u#*=}; cp run_reset.py /tmp/g/$m.py; G="$G;$m@$u:power=200"; L="$L /tmp/g/$m.py"; done
PHASE_DIFF=1 GIVE_AT="$G" cargo +nightly -Zscript <skill folder>/tfwr_sim.rs run_reset.py $L --leaderboard fastest_reset --fork-at megafarm=2 --seed 1000 --seeds 32 --crn --brief
```

The pseudo-item `drones=N` sets `max_drones()` to N from that unlock on (stock is untouched), so `GIVE_AT='mf5@mazes=5:drones=32'` prices Megafarm 5 without its 512k gold (2026-12-01, run_reset: 32 drones from Mazes 5 `-8.3s ± 0.65` (16 crn from `cactus=3`), final 16x16 maze 40.6s -> 27.3s but the final power round, sized by `max_drones()`, starts it ~5s later; from Cactus 3/Dinosaurs 1/Mazes 4 the 16x16 cactus code crashes, `px` unassigned at line ~6699, drone 31).

## Per-seed variance (which stretch makes slow seeds slow)

`UNLOCK_TSV=<out.tsv>` with `--audit` writes every run's unlock times; `unlock_var.py` (next to this file) prints, per unlock stretch, mean, sd, its share of the run-time variance and how much longer it is in the slowest quarter of seeds:

```
UNLOCK_TSV=/tmp/unl.tsv cargo +nightly -Zscript <skill folder>/tfwr_sim.rs run_reset.py --leaderboard fastest_reset --seed 2000 --seeds 96 --audit > /dev/null
python <skill folder>/unlock_var.py /tmp/unl.tsv
```

A stretch with a large var% and a big slow-rest gap is a failure-mode candidate; a quantized spread (e.g. run_reset's Expand 2 at 16/21/25/29/35/45 s = bush regrowth cycles on the 1x3 strip) is companion/growth luck the script cannot see.

- `ALONE=1` with `--profile` prints `ALONE` rows (drones-alive class 0 = main only, 1 = under the limit, 2 = full; kind; call stack; seconds per run; line) booking the main drone's time after Megafarm 1 by how many drones are alive: finds main-drone-alone gaps between rounds (measured at 20:24: ~6.5 s/run main-alone outside the snake, no single source > 0.8 s).

- `CDIAG=1` with `--audit` writes one stderr line per companion-crop harvest (unlock stretch, wanted type and offset, miss bucket, what stands on the wanted cell, which drone planted it) for companion miss-cause tables; `POLY_COMP_ONLY=...` takes a `PCO_U` unlock filter to price perfect companions in one stretch only.

## Coverage (dead / rare code for AST cuts)

`COVERAGE=<out.tsv>` counts every executed op of every run (no cost when unset) and writes per-line hit counts, runs-hit, AST nodes per line and per-function call counts. Run **one** script per command (two scripts with the same module name merge). Then:

```
COVERAGE=/tmp/cov.tsv cargo +nightly -Zscript <skill folder>/tfwr_sim.rs run_reset.py --leaderboard fastest_reset --seed 1000 --seeds 256 --brief
python <skill folder>/cov_report.py /tmp/cov.tsv run_reset.py --top 40 --rare 0.05 --annotate /tmp/ann.txt
```

The report lists never-called functions, dead blocks in called functions, rare (seed-dependent) blocks, names stored but never read (or read only on dead lines), cold small functions, **low-hit live blocks** (`--low C`: code that runs <= C times per run), **one-shot functions**, and **repeated code** (runs of >= 3 lines that recur with numbers/directions abstracted; section 8b keeps only the ones that run <= 20 times per run, the cheap ones to fold into a loop or helper), each with exact AST counts; `--module NAME` reads a copy saved under another name; `--annotate` writes the source with a `runs-hit avg/run` gutter (`##DEAD##` for never run). Only ops that name a node count toward a line (jumps/pops are not tied to a line). `COV_DUMP=<line>` prints the ops and counts around one line to stderr. Dead in 256 sim runs is not dead: a 1-in-200 path is invisible at 256 seeds (cutting run_reset's 16x16 cactus `cl0` pre-round, never hit in 256 runs, hung 2 of ~700 runs), so confirm every cut on 512+ fresh seeds with zero `FAILED`. Low-hit code is often unrolled on purpose (early-game compute at Speed 0-2 is expensive per op, e.g. `opening`/`_run_3x3`/`_run_4x4`, the written-out dino tables): fold it only where the rolled form costs no more ticks (e.g. `a += b` in a loop is ~3x cheaper than a balanced `+` tree of list copies). Dead in the sim is also not always dead in the game: tell structural dead code (constant flags, plan-fixed branches) apart from rare safety fallbacks (`buy_md`, `can_move` repairs) before cutting.

## Diagnostic env switches (off = byte-identical output)

- `MAZE_TRACE=1` + `--audit` (`--jobs 1`): one `MZT` stderr line per 16x16 treasure find (time since maze start, finder, nearest/finder distance, moves, latency vs ideal). Showed the final 1M-gold maze loses ~4s in start-up (first 40 finds 9.96s vs 5.84s steady) and serves at ~nearD+1 actions after.
- `MAZE_KMED=1` + `--audit`: `KMED` rows per maze size x drones x treasure bucket: expected nearest-drone distance at spawn vs the k-median optimum of waiting spots (gap 0.4-1.2 moves/treasure; mostly undiscovered fallen walls).
- `DINO_TRACE=<file>` + `--audit`: one line per apple (k, head, apple, body-aware BFS distance, actual moves). `DINO_PATH=<file>` (`--jobs 1`): every snake move. Showed the Phase 4 -> 5 handoff at k=86..88 costs ~80 moves/apple (body spread over 190-250 cycle positions, gap apples cost a lap).
- `AUDIT_CROP=1` + `--audit`: per-crop sub-rows under "Mixed-Farm Companion & Watering by Phase" (the pooled rows count never-queried companion crops as misses; carrots alone are 86% at 16d 16x16).
- `WASTE_DIAG=1` (hand-over waste): with `--audit`, section **2g** counts drone-planted growables freed by anything but their harvest, by stretch (the Expand that wiped them, else the last unlock) x `cause@function` (`expand`, `clear`, `maze`, `set_world_size`, `hat`, `till`, `overplant`, `unripe_harvest`; an unripe harvest < 0.1 s after planting is `reroll`, hidden unless `WASTE_REROLL=1`) x phase x crop: plants, their plant + pour action seconds, mean age, ripe% (lost yield), tanks poured on them, age < 1 s / < 3.5 s. `act_s` is drone-seconds: divide by the drone count for run time. `WASTE_ROWS=N` rows (default 40). With `--profile` it adds the main drone's poll/wait seconds in the first 5 s after each unlock (`U`) and routine switch (`R a > b`, routine = first frame below `run_plan`/`farm`/`mixed_round`/`weird_round`, measured from the old routine's last action), with the top two `fn:line` idle sites. Off: output unchanged (verified with md5 on `--brief`). Showed (32 seeds, 2026-12-01) that hand-over crop waste is small: expand 1.75 s/run (Expand 4's 9 leftover 4x4 power_mini flowers 0.70 s, structural: boost needs >= 10 flowers; Expand 3's last-lap trees/carrots ~0.9 s), clear 0.87 s and maze 1.53 s drone-s (power-round flowers left for the boost rule; final maze), pumpkin-round starts (`pk_pass` harvesting the mixed field) ~5 drone-s at 4-16 drones; the main-drone idle windows are power-round growth/barrier waits, maze start-up and opening growth.
- `WATER_DIAG=1` (soil water waste): with `--audit`, section **2h** attributes soil water evaporation (tanks) by `(drones, size, state)` (growing vs ripe/idle/grass/hedge/empty) and reports **zero-speedup pours** (per `phase x crop`: poured tanks where `ripe_wait` ate part or all of the pour's grow-time speedup `dtSav`). Off: output unchanged.
- `MZ_ORACLE=1|2|3` (+ `MZ_ORACLE_SPLIT=1`): maze knowledge-sharing oracle for mz_serve3/mz_explore3 ceilings: 1 true walls, 2 pooled walls any drone has seen open, 3 first-to-arrive cell ownership while mapping; SPLIT re-splits regions (Voronoi around parking spots) after each treasure. Needs the script hooks in `oracles/mz_oracle_serve.diff` / `oracles/mz_oracle_map.diff` (apply to a scratch copy of run_reset.py). Unset: output unchanged. Showed (final 16x16 maze, 32 crn) true walls + re-split -1.1..-1.6s, pooled + re-split -0.78s, pooled alone +0.83s.
- `PK_ORACLE=1:<size>` replants dead pumpkins instantly for free on fields of that size, `PK_ORACLE=2:<size>` stops pumpkins dying; `PK_WDUMP=1` prints the soil-water spread at each 12x12+ pumpkin harvest. Showed (16x16, Expand 7 -> Cactus 3, 32 crn) free instant replant -0.96s (drones are at 97% of instant detection), no deaths -8.4s (a game rule).
- `LB_ALL_RUNS=1`: a leaderboard run prints every run's full report, not only the first.
- `CACTUS_MAP=<min cells>`: every cactus harvest of at least that many cells prints a `CMAP` header and the field (top row first) to stderr just before the cells are removed: popped cells as their size `0-9`, popped weird `w`, unpopped cactus `a-j`, `.` no cactus. Showed run_reset's 16x16 band layout: only the 6 empty cells beside the connectors could ever join the group (a random size fits their final neighbours 16-23% of the time); all other separator cells sit between a band's high end and the next band's low end (infeasible 97-100%).
- `POLY_COMP_ONLY=crop:size:drones` (`*` wildcards): post-Polyculture companions always satisfied for that crop/size/drones only, for per-phase ceilings (4d 12x12 carrots -7.9s, 4d 8x8 all -9.0s, 16d phases <1s).
- `STRETCH_DIAG=1` with `--profile`: prints a per-unlock-stretch table of main-drone seconds (`took`, `move`, `harv`, `plant`, `till`, `swap`, `use`, `spwn`, `comp`, `poll`, `wait`, `allD%` all-drone utilization). Off: output unchanged.
- `CACTUS_LB_DIAG=1|2` on `Leaderboards.Cactus`: fast multi-seed per-round critical-path diagnostic (no trace files needed). Prints per-round harvest mean/sd, cells/weird/water stock, growth-bound %, static vs stochastic imbalance (`max_d(mean_d) - mean_d(mean_d)` vs `mean_s(max_d) - max_d(mean_d)`), instant-growth / zero-tail / plant-only / zero-Round-B-lag oracle ceilings, move & swap splits (pre/plant/tail), self-harvester Round-B cascade rate, top-12 slowest drones (`=2` prints all 32), and paired Round A / Round B deltas when comparing multiple scripts. Off: output byte-identical.
- `ACT_COST=<rule>[,...]` (+ `ACT_COST_MODULE=<mod>`): per-function or per-line action-cost ceiling oracle (`fn:<name[*]>:<kind>:<factor>` or `lines:a-b:<kind>:<factor>`, where `<kind>` is `move|swap|plant|till|use|harvest|spawn|all` and `<factor>` scales the 200-tick action cost, floored at 1 tick; e.g. `ACT_COST=fn:hlp:move:0.005` or `ACT_COST=lines:156-159:move:0.005` with a renamed copy for single-command paired ceilings). Off: zero overhead, byte-identical output.
- `CRIT_TICK_TSV=<path>` (with `--profile`): exact per-`(line, ast_op)` VM ticks split into active vs polling (`main_act_ticks`, `main_act_sec`, `main_poll_sec`, `all_act_sec`, `all_poll_sec`), flushing per-drone ticks on every side effect by whether the ending side effect was a repeated poll/wait. Pair with `CLEAN_POLL_READ=1` to also reclassify 1-tick polling reads in `--profile` / `LINE_TSV` from `PC_READ` to `PC_POLL` (strips ~77% polling-read noise from compute+reads line tables). Off: zero overhead, byte-identical output.
- `CACTUS_SHORT_DIAG=1`: prints a `CSHORT` stderr line on any `12x12` (`<111`) or `16x16` (`<193`) cactus harvest (`>=10` cells) listing every ungrown (`U`) or unsorted (`N`/`E`/`S`/`W`) cactus cell `(x,y)=size[flags]` so cross-drone races and premature-growth shorts are pinpointed immediately. Off: zero overhead, byte-identical output.
- `DINO_WAIT_DIAG=1` (with `--profile --audit`): prints per-`k`-bucket breakdown of Dinosaur Snake non-move time into `wait_for` stalls (`wait_s`, `waits`, `spawns`) vs pure main-drone compute (`comp_s`). Off: byte-identical output.
- `ACT_WASTE=1`: per-`(kind, line)` wasted-action detector aggregating mean main-drone and all-drone counts & game-seconds for `reroll_harvest` (unripe harvest `<0.1s` old), `zero_harvest` (unripe harvest `>=0.1s` old), `fail_harvest`, `eq_swap` (swapping two equal-size cacti), `fail_swap`, `fail_plant`, `fail_move`, `water_over`, `water_ripe`, `water_empty`, `fert_ripe`, `fail_use`, and `fail_use_stock`. Off: zero overhead, byte-identical output.
- `ACT_COST=idiom:<class>:<factor>` (game-state action classes, judged from the state just before the action): `reroll` (unripe harvest < 0.1 s after planting), `zero` (other unripe harvest), `rharv` (ripe harvest), `upass` / `rpass` (a move leaving an unripe / ripe crop the drone did not touch), `tpass` (any other move with no action on the cell), `till`, `pour` (water), `fert`, `plant`. Rules may carry a `mod@fn:<name[*]>:` prefix and are tried in order, so `ACT_COST='run_reset@fn:mz_*:move:1,idiom:tpass:0.005'` prices free non-maze transit. With `ACT_WASTE=1` the waste table also counts `upass`/`rpass`/`tpass` per line. Whole-run ceilings at 0.005 (16 crn, 2026-12-03, on 11502e6): upass -15.3s, rpass -9.8s (both mostly pk_pass/mixed growth waits, not routing), pour -7.0s (-5.0s before MF1, single-drone pours are timed for awaited crops: merging or 2-tank pours lose), tpass excl. mazes -3.6s, till -2.4s, reroll -1.9s, zero -1.1s; free `plant` hangs scripts. Off: byte-identical.
- `POLL_RIPE=mod:a-b,c-d;mod2:e-f` (mod `*` = any): oracle, not in the game. When the MAIN drone's `can_harvest()` on those source lines finds an unripe crop, the crop ripens instantly. Ceiling for removing busy-wait polling at chosen call sites (opening `e_wh` sites: all -8.4s whole run, see reset-opt).
- `OVH_MIN=<s>` / `OVH_ROWS=<n>` (`--profile`): show every function in the "Top main-drone overhead" table above OVH_MIN seconds (default 0.5) / up to n rows. Give each call site its own copy of a wait helper to get per-call-site polling.
- `SUN_GROW=[mod@]size:factor[;...]`: oracle, scales sunflower grow time by factor while the world is that size (e.g. `4:0.01` instant 4x4 power_mini flowers: -2.12s ceiling at Expand 4).
- `ROUTE_TRACE=1` also prints a `C` line at every purchase (cost + stock left), the stock after every main-drone harvest/plant/water, and `T` (till) events; `scratchpad`-style `surplus.py` analyses (actions per crop, units never needed before a checkpoint) can be built on it.

- `GOLD_DIAG=1`: stderr lines per unlock bought (gold / weird substance left, drones), per treasure (time, maze size, gold, stock, reuse count) and per maze created; `gold_agg.py` (next to this file) aggregates them (gold overshoot per buy, finds per maze, pace per tenth of treasures). Showed (2026-12-03) every maze stops within one treasure of its goal (leftover 16/16/144/3,664 at MF1/MF2/MF4/Leaderboard), reuse limit never binds (max 278), gold dearest at MF1 (13 ms/gold) vs final maze 0.037 ms. Off: byte-identical.

## Gotchas

- **`--fork-at` resets script globals:** a fork restarts the script from the checkpoint's farm/items, so module globals go back to their initial values. Timing globals such as `B3_LT_12`/`B3_LT_16` (last cactus harvest) then send the first round down a slow path that never runs in whole runs: forcing the 12x12 fast path screened -0.96s +/-0.07 from `cactus=1` but -0.0003s from `pumpkins=5`. Fork at least one stretch before any code that reads state set by the previous stretch, and confirm on whole runs.

- **Scratch files:** Never drop temporary `.py` files into the game save folder (the game deletes unknown `.py` files when it saves). Use `/tmp/...` or inline `@NAME=val` / `--sweep`.
- **TFWR quirks:** No `round()` builtin; `tfwr_sim` prefixes `quick_print` lines with `[ 1234.567s] `.
- **Never read `save.json` directly while the game is running:** Normal reads (`open()`, `cat`) break the game's `File.Replace` save. Use `watch_save.py` (next to this file) or `tfwr_sim`, which open with `FILE_SHARE_DELETE`:
  ```
  python <skill folder>/watch_save.py <save folder> 10 cactus pumpkin
  ```
- **Real-time cap:** Runs abort at 10s wall time (120s for leaderboards). Write busy waits in skippable forms (`while get_time() < x: pass`, `while num_items(Items.X) > y: pass`, or pure farm-read loops like `while not can_harvest(): pass`).
- **Exact mechanics & edits:** Check `tfwr_sim.rs` directly for exact tick/plant/unlock rules (actions = 200 ticks, sensors/ops = 1 tick, `400 * 1.5^speed` ticks/s, ×2 with power). If modifying `tfwr_sim.rs`, preserve `yp()` yield points and verify determinism by `cmp`ing full output of old vs new binaries on the same seeds.

`--fork-at` hands over only once the main drone is alone, so a fork point inside a multi-drone stretch starts later than the buy; the sim prints `warning: --fork-at X: the fork starts Ns after the buy` (once per process, when > 2s). Pick an earlier fork point when you see it.
