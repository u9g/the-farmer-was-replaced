Primary target: `run_reset.py` (`Leaderboards.Fastest_Reset`). Read `.claude/skills/tfwr-sim/SKILL.md` for simulator tools (`--trace`, `--profile`, `COMPUTE_FN`, `GIVE_AT`, `cov_report.py`, `rarecheck.py`).

## Standard Workflow (`reset.py`)

```bash
R="python3 .claude/skills/tfwr-sim/reset.py"
$R status                                        # live AST headroom, profile, top variance stretches
$R screen --window full|early|mid|cactus12|cactus16|late cand.py   # safe checkpoint + --sync --stop-early
$R verify cand.py --seeds 1024                   # static check, AST<=100k, 14 canaries, TFWR_FAST=0 parity, paired --sync, rarecheck (32k)
```

Before adding code when AST headroom is tight, reclaim AST with `COVERAGE` + `cov_report.py`. Always confirm winners with `reset.py verify` before pushing.

## Proven Dead Ends & Ceilings (Do Not Retry)

- **Global floor:** ~12 min of unavoidable actions even with god-mode oracles; remaining real wins are small and surgical.
- **Unlock set & macro order:** Globally optimal. Dropping/adding tiers, reordering major unlocks, shrinking world via `set_world_size`, or running the final maze before snakes all lose.
- **Early game (`Start -> Megafarm 1`):** Heavily zero-sum; local wins repay downstream via missing stock/water (`--window early` prices stock). Pre-Polyculture companions are SHA-256 unobservable (`<= 1/3` hit ceiling); `Expand` resets ground to grassland.
- **Mixed / polyculture & pumpkins:** Shrinking growth-bound fields or static companion lattices drops output; post-`Megafarm 1` water stays near zero; pumpkins are at the growth + 20%-death-chain floor (sub-square harvests lose).
- **Power / sunflowers:** Every power round is required; `wait_for` still drains power retroactively (only exited drones stop); extra compute on background workers (`cyc_tables`, `m6_blk_setup`, `dm_worker`) burns real `ITEM_POWER` (`1.0125/s`).
- **Cactus (`12x12` & `16x16`):** 4-round `12x12` and 6-separator `195`-cell `16x16` layouts are optimal; wider bands, extra cells, standing-plant rewrites, or looser barriers cause shorts/hangs. Wood/carrot tails before `16x16` pumpkins total ~0.1s mean and adding a 12x12 wood goal didn't recover it.
- **Mazes:** Disjoint sub-mazes and dynamic mid-maze Voronoi re-splitting lose (no cheap broadcast channel); 13 drones on a `5x5` corner mini-maze is uniquely optimal during snakes.
- **Dinosaur snake:** Online BFS/A*/lane planners cannot beat the 33-tick move floor (no bitwise ops); current Phase 4 cycle and Phase 5 block library already beat tested alternatives.
- **Exploits & blanket micro-opts:** RNG prediction, bone/gold/cactus exploits, and `set_execution_speed` side-channels don't work. Local and global reads cost the same; hot `if A and B:` nesting and truthiness over `!= None` are already harvested. Stub deleted top-level `def`s with `pass` during screening to avoid shifting startup ticks.

## Commit & Push

After changing any file in this folder, commit and push straight to `main`, following `.claude/skills/commit-and-push/SKILL.md`. Never commit, diff, or touch `save.json`.
