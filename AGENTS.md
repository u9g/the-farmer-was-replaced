Primary target: `run_reset.py` (`Leaderboards.Fastest_Reset`). Read `.claude/skills/tfwr-sim/SKILL.md` for simulator flags (`--trace`, `--profile`, `--whatif`, `COMPUTE_FN`, `GIVE_AT`, `--sweep`) and `rarecheck.py`.

## Standard Workflow (`reset.py`)

```bash
R="python3 .claude/skills/tfwr-sim/reset.py"
$R status                                                          # live AST headroom, profile, top variance stretches
$R profile fns|lines|unlocks|maze|dino|cactus|water|moves          # sliced --profile/--audit section (avoids 15k-token dump)
$R ast                                                             # reclaim AST from dead/cold/repeated code
$R tails --seeds 64                                                # top variance stretches, slow branches, extra-round counters
$R screen --window full|early|mid|cactus12|cactus16|late cand.py   # safe checkpoint + --sync --stop-early
$R verify cand.py --seeds 1024                                     # static check, AST<=100k, 14 canaries, TFWR_FAST=0 parity, paired --sync, rarecheck (32k)
```

Always confirm winners with `reset.py verify` before pushing.

## Proven Dead Ends & Ceilings (Do Not Retry)

- **Global floor:** ~12 min of unavoidable actions even with god-mode oracles; remaining real wins are small and surgical.
- **Unlock set & macro order:** Globally optimal. Dropping/adding tiers, reordering major unlocks, shrinking world via `set_world_size`, or running the final maze before snakes all lose.
- **Early game (`Start -> Megafarm 1`):** Heavily zero-sum; local wins repay downstream via missing stock/water (`--window early` prices stock). Pre-Polyculture companions are SHA-256 unobservable (`<= 1/3` hit ceiling); `Expand` resets ground to grassland.
- **Mixed / polyculture & pumpkins:** Shrinking growth-bound fields or static companion lattices drops output; post-`Megafarm 1` water stays near zero; pumpkins are at the growth + 20%-death-chain floor (sub-square harvests lose).
- **Power / sunflowers:** Every power round is required; `wait_for` still drains power retroactively (only exited drones stop); extra compute on background workers (`cyc_tables`, `m6_blk_setup`, `dm_worker`) burns real `ITEM_POWER` (`1.0125/s`).
- **Cactus (`12x12` & `16x16`):** 4-round `12x12` and 6-separator `195`-cell `16x16` layouts are optimal; wider bands, extra cells, standing-plant rewrites, or looser barriers cause shorts/hangs. Wood/carrot tails before `16x16` pumpkins total ~0.1s mean and adding a 12x12 wood goal didn't recover it.
- **Mazes:** Disjoint sub-mazes and dynamic mid-maze Voronoi re-splitting lose (no cheap broadcast channel); 13 drones on a `5x5` corner mini-maze is uniquely optimal during snakes.
- **Dinosaur snake:** Online BFS/A*/lane planners cannot beat the 33-tick move floor (no bitwise ops); current Phase 4 cycle and Phase 5 block library already beat tested alternatives. Partial body sync in `dino_sync_occ` loses 1.8-10s (detours rewrite `ch_h`, so skipped cells cannot be rebuilt); continuing the free phase with `leg()` loses 1-34s; precomputing snake tables in cactus idle time is worth at most ~0.2-0.5s.
- **Exploits & blanket micro-opts:** RNG prediction, bone/gold/cactus exploits, and `set_execution_speed` side-channels don't work. Local and global reads cost the same; hot `if A and B:` nesting and truthiness over `!= None` are already harvested. 2,417 single operand drops/swaps/truthiness edits were screened on 2026-12-24: none survived 2,048 fresh seeds. Stub deleted top-level `def`s with `pass` during screening to avoid shifting startup ticks.

## Commit & Push

Repo: `github.com/u9g/the-farmer-was-replaced` (`main`). After every verified change, commit and push straight to `main` in the same turn (no feature branches/PRs):
1. Stage only files you changed by name (never `git add -A`). Keep all scratch files in `/tmp/`.
2. Commit with a concise message including measured delta ± SE, failure count, and AST count for `run_reset.py` edits (no AI attribution).
3. `git push` (if rejected: `git pull --rebase && git push`), and include `https://github.com/u9g/the-farmer-was-replaced/commit/<sha>` in your reply.
4. **Never touch `save.json` or `__builtins__.py` with git**, and keep `.git` as a pointer file if in a live game save folder. Prefer existing simulator flags (`--trace`, `--profile`, `reset.py`) over adding new helper scripts.
