# `reset_meta` — Staged Python Compiler for `run_reset.py`

`reset_meta/` is a staged Python metaprogramming compiler that generates the flat, TFWR-VM-compatible [`run_reset.py`](../run_reset.py) script for `Leaderboards.Fastest_Reset`.

## Why a Staged Compiler?

The *The Farmer Was Replaced* (TFWR) VM charges ~200 ticks per farm action (`move`, `plant`, `harvest`, `swap`, `till`, `use_item`) and ~1 tick per expression/attribute lookup, while disallowing modern Python abstractions (`class`, comprehensions, `lambda`, f-strings, `try/except`, `with`, decorators, `yield`). Optimizing `run_reset.py` by hand produced 11,700+ lines of flattened, unrolled, symmetry-duplicated code and opaque precomputed numeric lookup tables.

`reset_meta` separates **what** each subsystem does from **how** it is lowered for the TFWR VM:

1. **Compile-time table synthesis** — replaces hardcoded magic tuples with readable, verifiable Python generators:
   - **Cactus (`B3_PLAN_12_C`, `B3_PLAN_16_C`):** Declarative per-drone specs (`PLAN12_SPECS`, `PLAN16_SPECS`) compiled into shortest-path mid-cell walks (`mids[k][6]`) and junction adjacency/movement tables (`LO_J`, `UP_J`, `JMOV`).
   - **Dino (`synthesize_dino_tables(16)`):** Synthesizes all 20 16×16 snake-geometry and M6 4×8 block-mode tables (`IDX`, `PX`, `PY`, `NB`, `NB2`, `COR`, `MT`, `MT2`, `ORD`, `M6_SW2_MAX` via 2-lap DAG shortest-path DP, `M6_BEST_M`, `M6_DVS`, `M6_TBS`, `M6_DVC`, `M6_TBC`, `M6_CBEST`, `M6_PAIR`, `M6_PAIR2`, `M6_MOD8`, `M6_J0S`).
2. **Symmetry mirroring & polarity transforms** — single generators parameterized by `DirMirror` (`MIRROR_SE` / `MIRROR_NW`) and `Polarity` (`POLARITY_HI` / `POLARITY_LO`) emit mirrored cactus band planters (`b3_pk_se` / `b3_pk_nw`) and polarity-specific junction planters (`b3_jc_plant_sort`).
3. **VM-lowering macros** — reusable emitters for hot-loop idioms:
   - `spin_wait`: simulator-skippable `while <cond>: pass` loops
   - `cache_enums`: hoist `Entities.*` / `Items.*` / `Grounds.*` enum attribute lookups into locals
   - `swap_vars`: zero-tuple-alloc 3-statement variable swaps
   - `goal_check` / `unpack_goal`: unrolled 1/2-item unlock affordability checks
   - `worklist_sort`, `local_sort_cell`, `build_fj_tables` / `unpack_fj_tables`: cactus junction solvers
   - `specialize_crop_tend`, `unroll_3x3_torus`, `unroll_col_calls`: mixed-farm inner loops
   - `specialize_chk`, `segment_try_3leg`, `specialize_sides_ns2`: Dino lookahead/route planners
   - `tree_lca_walk`, `probe_maze_cell`, `chk_md_wait`, `unroll_explore_4dir`: multi-drone maze routing & discovery
   - `persistent_barrier`, `binary_tree_fanout`, `zero_handoff_chain`: multi-drone synchronization
4. **Compile-time dead-branch folding (`CompileConfig`)** — folds feature flags (`sun_new`, `fast_pr5`, `sun_strip`, `halves`) at compile time instead of branching at runtime, trimming ~587 lines of dead branches while keeping every flag toggleable via `--flag`.
5. **Static TFWR AST validation** — verifies the emitted script uses only supported TFWR-Python syntax before writing `run_reset.py`.

## Usage

```bash
# Compile reset_meta/ -> run_reset.py
python3 reset_meta/compile.py

# Verify run_reset.py is up to date (exits non-zero on drift)
python3 reset_meta/compile.py --check

# Print the full optimization/lowering primitive inventory and emitted line counts
python3 reset_meta/compile.py --primitives --stats

# Override compile-time feature flags (e.g., to test alternative branches)
python3 reset_meta/compile.py --flag halves=True --out /tmp/run_reset_halves.py

# Run compiler invariant checks (determinism, 6-config flag matrix, table invariants)
python3 reset_meta/verify.py
```

## Architecture

| Module | Responsibility |
| --- | --- |
| `reset_meta/ir.py` | `CompileConfig`, `Emitter`, `PrimitiveRegistry`, `DirMirror`/`Polarity`, core VM-lowering primitives, `validate_tfwr_source` |
| `reset_meta/opening.py` | Movement helpers, 1D torus walk macro, single-drone opening (`opening()`), binary-tree drone fanout (`spawn_node`, `fan`, `all_drones`) |
| `reset_meta/mixed.py` | Crop-tending specialization (`tg`/`tt`/`tb`/`tc`, 3×3/4×4/6×6 unrolls), `mixed_blk`, `mixed_job`, `mixed_ham`, weird-substance rounds |
| `reset_meta/power.py` | Parallel level-scheduled sunflowers (`power_round2`, `sun_plant2`, `sun_cut2`, `power_mini`) with dead-flag folding & zero-handoff maze chaining |
| `reset_meta/pumpkin.py` | Parallel mega-pumpkin planting, replant-and-water policy, and 1/2-cell todo loops (`pk_job`, `pk_pass`, `pumpkin_round`) |
| `reset_meta/cactus.py` | Offline 12×12 & 16×16 band-plan compiler (`build_plan12`, `build_plan16`), mirrored planters, junction worklist solvers, persistent multi-round barriers |
| `reset_meta/maze.py` | Multi-drone maze exploration (`mz_explore3`), spanning-tree LCA routing (`tree_lca_walk`), shortcut probing, and parallel treasure serving (`mz_serve3`) |
| `reset_meta/dino.py` | Offline 16×16 geometry & M6 2-lap DP table synthesizer (`synthesize_dino_tables`), specialized `chk*`/`plan*`/`sides`/`fly`/`play` |
| `reset_meta/planner.py` | Resource dependency solver (`farm`, `set_need`, `run_plan`) and declarative `UNLOCK_PLAN` |
| `reset_meta/compile.py` | CLI driver (`--out`, `--check`, `--primitives`, `--stats`, `--flag`) |
| `reset_meta/verify.py` | Verification suite (determinism, flag matrix, undefined-name check, table invariants, optional `--baseline` bit-exact table check) |

## Verification

- **Synthesized tables:** 22/22 compile-time tables (`B3_PLAN_12_C`, `B3_PLAN_16_C`, and all 20 Dino tables) verified 100% bit-exact against commit `d6cda9e`.
- **Flag matrix:** All 6 `CompileConfig` combinations pass TFWR AST validation with 0 undefined identifiers.
- **Simulator parity (`tfwr_sim.rs --leaderboard fastest_reset`):**
  - Per-subsystem CRN parity (16 seeds each):
    - Pumpkins + Mixed (`pumpkins=1 -> cactus=1`): `-0.025s ± 0.932s`
    - Cactus 12×12 + Maze (`cactus=1 -> megafarm=3`): `-0.066s ± 0.028s`
    - Cactus 16×16 (`cactus=3 -> mazes=5`): `-0.018s ± 0.012s`
    - Dino + Final Maze (`dinosaurs=5 -> end`): `-0.013s ± 0.019s`
  - Full end-to-end 32-seed paired benchmark (non-CRN): `23:00.084` (`1380.084s`) vs `22:59.866` (`1379.866s`), `+0.218s ± 3.348s` (faster on 16/32 seeds).
