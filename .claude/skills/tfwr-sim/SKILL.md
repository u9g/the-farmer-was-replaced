---
name: tfwr-sim
description: Run and benchmark The Farmer Was Replaced scripts offline with a headless port of the game. Use when asked how fast a farming script is (items per minute), to compare or optimise script versions for a crop, to explain where a script spends its ticks, or to check a script against the running game.
---

# tfwr-sim

`tfwr_sim.rs` (next to this file) is a single-file headless Rust port of the game (nightly Rust, no crates). Run `--help` for all CLI flags (`--seeds`, `--brief`, `--leaderboard`, `--profile`, `--whatif`, `--tweak`, `--until`, `--fork-at`, `--sweep`, `@NAME=val`, `--crn`).

## Usage

```
cargo +nightly -Zscript <skill folder>/tfwr_sim.rs script.py [script2.py ...] --seed 1 --seeds 32 --brief
```

- Pass all scripts and `--seeds` in one command (parallel across cores, paired by seed) rather than looping in the shell. Always include the baseline in the same command.
- First build after `tfwr_sim.rs` changes takes ~25s; subsequent runs reuse cargo's cache. Parallel agents running simultaneously should split cores with `--jobs` (and use separate `CARGO_TARGET_DIR` if rebuilding).
- For leaderboard runs, pass the launcher script or `--leaderboard NAME` (`leaderboard_run()` is not run inside a script). Mining DLC and `simulate()` are not ported.
- Screen fast with `--profile`, `--whatif`, `--until`, `--fork-at`, `--sweep`/`@NAME=val`, and `--crn`; always confirm final winners on full runs **without** `--crn`.

## Gotchas

- **Scratch files:** Never drop temporary `.py` files into the game save folder (the game deletes unknown `.py` files when it saves). Use a temp/scratch folder, or inline `@NAME=val` / `--sweep`.
- **Never read `save.json` directly while the game is running:** Normal file reads (`open()`, `cat`, etc.) break the game's `File.Replace` save. Use `watch_save.py` (next to this file) or `tfwr_sim`, which open with `FILE_SHARE_DELETE`:
  ```
  python <skill folder>/watch_save.py <save folder> 10 cactus pumpkin
  ```
- **Real-time cap:** Runs abort at 10s wall time (120s for leaderboards). Write busy waits in skippable forms (`while get_time() < x: pass`, `while num_items(Items.X) > y: pass`, or pure farm-read loops like `while not can_harvest(): pass`) rather than spinning on non-skippable work.
- **Exact mechanics & edits:** Check `tfwr_sim.rs` directly for exact tick/plant/unlock rules (actions = 200 ticks, sensors/ops = 1 tick, `400 * 1.5^speed` ticks/s, ×2 with power). If modifying `tfwr_sim.rs`, preserve `yp()` yield points and verify determinism by `cmp`ing full output of old vs new binaries on the same seeds.
