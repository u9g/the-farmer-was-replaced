# The Farmer Was Replaced — Fastest Reset

Repository for optimizing [`run_reset.py`](run_reset.py) (`Leaderboards.Fastest_Reset`) with the
offline Rust simulator [`tfwr_sim.rs`](.claude/skills/tfwr-sim/tfwr_sim.rs).

## Quick Start

Needs nightly Rust (no external crates) and Python 3.11+:

```bash
R="python3 .claude/skills/tfwr-sim/reset.py"
$R status                                                          # AST headroom, profile, top variance stretches
$R ast                                                             # dead/cold/repeated AST report
$R tails --seeds 64                                                # stretch distributions, slow branches, extra-round counters
$R screen --window full|early|mid|cactus12|cactus16|late cand.py   # safe window screening with --sync --stop-early
$R verify cand.py --seeds 1024                                     # full pre-push gate (static, AST<=100k, 14 canaries, parity, --sync, rarecheck)
```

Direct simulator invocation:

```bash
cargo +nightly -Zscript .claude/skills/tfwr-sim/tfwr_sim.rs \
  run_reset.py --leaderboard fastest_reset --seed 1 --seeds 8 --sync --profile --audit --whatif
```

See [`AGENTS.md`](AGENTS.md) for proven ceilings/dead ends and
[`.claude/skills/tfwr-sim/SKILL.md`](.claude/skills/tfwr-sim/SKILL.md) for `--trace`, `rarecheck.py`,
`COMPUTE_FN`, `GIVE_AT`, and simulator gotchas.
