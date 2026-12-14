---
name: cactus-diag
description: Trace and diagnose multi-drone cactus leaderboard runs (head-of-line bottlenecks, chunk balance, and wasted actions) before editing cactus_lb_entry.py or its generators.
---

# Cactus Run Diagnostics

## Workflow

1. Record per-seed traces into a scratch directory (never into the save folder; 24 seeds create ~24 multi-MB files):
   ```bash
   CACTUS_TRACE=/tmp/cactus/run cargo +nightly -Zscript .claude/skills/cactus-diag/tfwr_diag.rs run_cactus_lb.py --seeds 24 --quiet
   ```
2. Analyze the traces with the Python scripts in this folder (`cactus_diag.py`, `hol_split.py`, `hol_chain.py`, `hol_tail.py`, `cactlint.py`). Each script documents its CLI options, trace format, and lint rules in its top docstring.

For fast multi-seed summaries without writing trace files, use `CACTUS_LB_DIAG=1` in the main simulator (`../tfwr-sim/tfwr_sim.rs`).

## How to Read the Results

A cactus harvest waits only for the single slowest drone, so aggregate totals across all drones mostly show work hidden behind wait time.

- **Start with `cactus_diag.py --chunks` and `hol_split.py`** to separate two causes of slow harvests:
  - A chunk whose mean finish is consistently above the rest has a load-balance or waiting problem.
  - A chunk with high variance is only late occasionally, but several high-variance chunks together push the harvest past every chunk's mean.
- **Inspect only the critical path** using `hol_chain.py` (what the slowest drone spent its chain on), `hol_tail.py` (work after its growth wait ended), and `cactlint.py` (detours, redundant swaps, and unnecessary visits).

## Maintaining `tfwr_diag.rs`

`tfwr_diag.rs` is a copy of `../tfwr-sim/tfwr_sim.rs` with `CACTUS_TRACE` (`trace_before` / `trace_after`) added. If the main simulator changes, re-copy `tfwr_sim.rs` and re-apply those hooks.
