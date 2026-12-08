#!/usr/bin/env python3
"""Physics-based Pareto-Frontier DP solver for Fastest_Reset early-game unlock ordering.

Models the single-drone era (Start -> Megafarm 1) directly from tfwr_sim.rs game rules:
  - Exact unlock costs and resource-reachability prerequisites (no artificial parent locks)
  - Action-time vs. growth-time ceilings per grid size (1x1, 1x3, 3x3, 4x4, 6x6)
  - Optimal passive pre-Polyculture companion geometry (5x bonus, Manhattan-3 torus laws)
  - Conserved water tanks (accrual 2^W / 20 tanks/s, soil moisture carry across expands,
    evaporation 0.04 * m * w tanks/s), fertilizer accrual, power rounds, and item carry-over
  - Interleaved mixed-lap co-production (e.g., 4x4 diagonal staircase, 3x3 mixed, 6x6)
  - Measured GIVE_AT terminal shadow prices at Megafarm 1 so early savings cannot cheat
    by draining water/carrots/wood that the post-Megafarm-1 run has to pay back.

Subcommands:
  eval          Evaluate baseline run_reset.py order (or --order ...) stretch-by-stretch
                and report calibration residuals vs. 64-seed simulator ground truth.
  search        Exact layered topological Pareto-DP over all ~29k legal unlock subsets
                from Start -> Megafarm 1, reporting top-K structurally diverse orders.
  sensitivity   Single-upgrade shift, optional-upgrade deferral, and pairwise bundle
                synergy matrix around the baseline order.
  sim-prices    Measure live Megafarm 1 shadow prices via tfwr_sim.rs GIVE_AT + --fork-at.
  sim-calibrate Run tfwr_sim.rs --until megafarm=1 --profile --audit and compare stretch-by-stretch.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact game constants (extracted 1:1 from .claude/skills/tfwr-sim/tfwr_sim.rs)
# ---------------------------------------------------------------------------

UNLOCK_NAMES: Tuple[str, ...] = (
    "plant",       # 0: max 1
    "expand",      # 1: max 4 (1x1 -> 1x3 -> 3x3 -> 4x4 -> 6x6)
    "speed",       # 2: max 4 (1.5^S)
    "grass",       # 3: starts at 1, max 3 (2^(G-1) hay)
    "carrots",     # 4: max 3 (2^(C-1) carrot yield & seed cost)
    "trees",       # 5: max 3 (tree=5*2^(T-1), bush=2^(T-1) wood)
    "watering",    # 6: max 3 (2^W / 20 tanks/s)
    "sunflowers",  # 7: max 1 (8x power boost with >=10 flowers)
    "fertilizer",  # 8: max 1 (2^F / 20 fert/s, enables weird_substance)
    "mazes",       # 9: max 1 (enables gold mazes)
    "megafarm",    # 10: max 1 (2 drones; epoch goal)
)

U_IDX: Dict[str, int] = {name: i for i, name in enumerate(UNLOCK_NAMES)}
U_START: Tuple[int, ...] = (0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0)
U_MAX: Tuple[int, ...] = (1, 4, 4, 3, 3, 3, 3, 1, 1, 1, 1)

# Cost tuples: (hay, wood, carrot, weird_substance, gold)
# Exact values from UNLOCKS in tfwr_sim.rs lines 2634-2688 & get_unlock_cost_untweaked.
UNLOCK_COSTS: Dict[Tuple[str, int], Tuple[float, float, float, float, float]] = {
    ("plant", 1):      (50.0,    0.0,   0.0,    0.0,    0.0),
    ("expand", 1):     (30.0,    0.0,   0.0,    0.0,    0.0),
    ("expand", 2):     (0.0,    20.0,   0.0,    0.0,    0.0),
    ("expand", 3):     (0.0,    30.0,  20.0,    0.0,    0.0),
    ("expand", 4):     (0.0,   100.0,  50.0,    0.0,    0.0),
    ("speed", 1):      (20.0,    0.0,   0.0,    0.0,    0.0),
    ("speed", 2):      (0.0,    20.0,   0.0,    0.0,    0.0),
    ("speed", 3):      (0.0,    50.0,  50.0,    0.0,    0.0),
    ("speed", 4):      (0.0,     0.0, 500.0,    0.0,    0.0),
    ("grass", 2):      (300.0,   0.0,   0.0,    0.0,    0.0),
    ("grass", 3):      (0.0,   500.0,   0.0,    0.0,    0.0),
    ("carrots", 1):    (0.0,    50.0,   0.0,    0.0,    0.0),
    ("carrots", 2):    (0.0,   250.0,   0.0,    0.0,    0.0),
    ("carrots", 3):    (0.0,  1250.0,   0.0,    0.0,    0.0),
    ("trees", 1):      (0.0,    50.0,  70.0,    0.0,    0.0),
    ("trees", 2):      (300.0,   0.0,   0.0,    0.0,    0.0),
    ("trees", 3):      (1200.0,  0.0,   0.0,    0.0,    0.0),
    ("watering", 1):   (0.0,    50.0,   0.0,    0.0,    0.0),
    ("watering", 2):   (0.0,   200.0,   0.0,    0.0,    0.0),
    ("watering", 3):   (0.0,   800.0,   0.0,    0.0,    0.0),
    ("sunflowers", 1): (0.0,     0.0, 500.0,    0.0,    0.0),
    ("fertilizer", 1): (0.0,   500.0,   0.0,    0.0,    0.0),
    ("mazes", 1):      (0.0,     0.0,   0.0, 1000.0,    0.0),
    ("megafarm", 1):   (0.0,     0.0,   0.0,    0.0, 2000.0),
}

# Current run_reset.py early-game buy order (24 steps, verified from 64-seed audit).
BASELINE_ORDER: Tuple[Tuple[str, int], ...] = (
    ("plant", 1),
    ("expand", 1),
    ("speed", 1),
    ("expand", 2),
    ("speed", 2),
    ("watering", 1),
    ("carrots", 1),
    ("trees", 1),
    ("speed", 3),
    ("grass", 2),
    ("trees", 2),
    ("watering", 2),
    ("grass", 3),
    ("trees", 3),
    ("expand", 3),
    ("carrots", 2),
    ("carrots", 3),
    ("watering", 3),
    ("sunflowers", 1),
    ("expand", 4),
    ("fertilizer", 1),
    ("speed", 4),
    ("mazes", 1),
    ("megafarm", 1),
)

# 64-seed empirical baseline timings (seeds 1000..1063 on run_reset.py HEAD, mean 8:08 = 488.4s).
# Columns: (unlock, lvl): (elapsed_s, dt_s, end_hay, end_wood, end_car, end_ws, end_pow, end_wat)
BASELINE_AUDIT_64: Dict[Tuple[str, int], Tuple[float, float, float, float, float, float, float, float]] = {
    ("plant", 1):      (25.5,  25.5,    0,    0,   0,   0,  0,  0.0),
    ("expand", 1):     (41.0,  15.5,    0,    0,   0,   0,  0,  0.0),
    ("speed", 1):      (48.1,   7.1,    1,    0,   0,   0,  0,  0.0),
    ("expand", 2):     (73.9,  25.8,   55,    1,   0,   0,  0,  0.0),
    ("speed", 2):      (89.4,  15.5,   55,    1,   0,   0,  0,  0.0),
    ("watering", 1):   (116.1, 26.7,   66,    1,   0,   0,  0,  0.0),
    ("carrots", 1):    (141.8, 25.7,   78,    1,   0,   0,  0,  2.1),
    ("trees", 1):      (206.8, 65.0,   65,    7,   2,   0,  0,  5.7),
    ("speed", 3):      (236.5, 29.7,   43,   33,   2,   0,  0,  2.5),
    ("grass", 2):      (254.4, 17.9,    2,   42,   2,   0,  0,  3.2),
    ("trees", 2):      (264.6, 10.2,    3,   42,   2,   0,  0,  3.7),
    ("watering", 2):   (273.3,  8.7,   14,   21,   9,   0,  0,  0.1),
    ("grass", 3):      (292.9, 19.6,   53,   18,  19,   0,  0,  0.8),
    ("trees", 3):      (312.2, 19.3,    6,   31,  19,   0,  0,  4.2),
    ("expand", 3):     (314.5,  2.3,   12,   76,   2,   0,  0,  3.7),
    ("carrots", 2):    (324.7, 10.2,  111,   38,   2,   0,  0,  1.7),
    ("carrots", 3):    (347.3, 22.6,  285,   35,  22,   0,  0,  3.5),
    ("watering", 3):   (364.5, 17.2,  227,   31, 164,   0,  0,  0.5),
    ("sunflowers", 1): (394.0, 29.5,   34,  233,  45,   0,  0, 11.3),
    ("expand", 4):     (404.5, 10.5,   34,  139,  27,   0, 63,  7.3),
    ("fertilizer", 1): (419.7, 15.2,  111,   35, 182,   0, 56,  8.3),
    ("speed", 4):      (436.1, 16.4,   78,  428,   6,   0, 48, 12.1),
    ("mazes", 1):      (456.5, 20.4,  423, 1679,  76, 351, 35, 11.9),
    ("megafarm", 1):   (487.5, 31.0,  423, 1679,  76,  15, 14, 24.2),
}

# Measured whole-run GIVE_AT shadow prices at Megafarm 1 (128 CRN seeds, --fork-at megafarm=1):
#   water:  -4.766s / 20  = 0.238 s/tank  (10.8 sigma)
#   carrot: -4.742s / 300 = 0.0158 s/car  (9.3 sigma)
#   wood:   -2.368s / 1000 = 0.00237 s/w  (5.3 sigma)
#   hay:    -0.858s / 1000 = 0.00086 s/h  (1.5 sigma)
#   ws:     -0.800s / 400  = 0.0020 s/ws  (1.8 sigma)
#   power:  +100 power loses (+6.23s) because it skips the 2d power round; cap credit at baseline 14.
DEFAULT_SHADOW_PRICES: Dict[str, float] = {
    "water": 0.238,
    "carrot": 0.0158,
    "wood": 0.00237,
    "hay": 0.00086,
    "ws": 0.0020,
    "power_floor": 0.05,  # small penalty if arriving with <14 power
}

# Baseline end stocks at Megafarm 1 (reference point so delta_J = 0 at baseline stocks).
BASE_MF1_STOCK: Dict[str, float] = {
    "hay": 423.0,
    "wood": 1679.0,
    "carrot": 76.0,
    "ws": 15.0,
    "power": 14.0,
    "water": 24.2,
}

# Optional post-MF1 deferral penalty (seconds to pay after MF1 if an optional unlock is skipped).
# Derived from post-MF1 2-drone rates + lost multiplier time across MF1 -> MF2 (~95s stretch).
DEFER_PENALTIES: Dict[Tuple[str, int], float] = {
    ("watering", 3):   18.0,  # losing 0.40 -> 0.20 tanks/s across MF1..W4 costs ~18-22 tanks + 800w
    ("watering", 2):   35.0,
    ("watering", 1):   55.0,
    ("speed", 4):      38.0,  # losing 1.5x speed across post-MF1 stretch + buying 500c later
    ("speed", 3):      65.0,
    ("sunflowers", 1): 45.0,  # losing 2x power in MF1..MF2
    ("trees", 3):      28.0,
    ("trees", 2):      48.0,
    ("trees", 1):      80.0,
    ("grass", 3):      20.0,
    ("grass", 2):      35.0,
    ("carrots", 3):    24.0,
    ("carrots", 2):    40.0,
    ("expand", 4):     30.0,
    ("expand", 3):     55.0,
}

# ---------------------------------------------------------------------------
# Physical parameters (calibrated from tfwr_sim.rs & 64-seed audit)
# ---------------------------------------------------------------------------

COMP_OVH = 0.020            # ~2% VM compute + reads overhead on 1d actions
POWER_PER_ACT = 1.0 / 29.5  # 1/30 power per 200-op action + ~1.5% compute ops
EVAP_COEFF = 0.04           # 0.01 * w / s = 0.04 * w tanks/s per wet cell (1 tank = 0.25 vol)
SOIL_DECAY_RATE = 0.01      # expected exponential decay rate of soil water volume per second

WORLD_CELLS = (1, 3, 9, 16, 36)
WORLD_WIDTH = (1, 1, 3, 4, 6)


def act_time(speed: int, powered: bool) -> float:
    base = 0.5 / (1.5 ** speed)
    if powered:
        base *= 0.5
    return base * (1.0 + COMP_OVH)


def water_rate(w_lvl: int) -> float:
    return 0.0 if w_lvl <= 0 else (1 << w_lvl) / 20.0


def fert_rate(f_lvl: int) -> float:
    return 0.0 if f_lvl <= 0 else (1 << f_lvl) / 20.0


def can_earn_cost(u: Tuple[int, ...], cost: Tuple[float, float, float, float, float]) -> bool:
    """True iff every positive item in `cost` can be produced in unlock state `u`."""
    ch, cw, cc, cws, cg = cost
    plant, expand, _spd, _g, carrots, _t, _w, _sun, fert, mazes, _mf = u
    if cw > 0.0 and plant < 1:
        return False
    if cc > 0.0 and carrots < 1:
        return False
    if cws > 0.0 and (fert < 1 or plant < 1):
        return False
    if cg > 0.0 and (mazes < 1 or fert < 1 or expand < 2):
        # Need >= 3x3 (expand >= 2) to build a usable maze
        return False
    return True


def legal_next_unlocks(
    u: Tuple[int, ...],
    allowed_max: Tuple[int, ...] = U_MAX,
) -> List[Tuple[int, str, int]]:
    """Return list of (idx, name, next_level) reachable from unlock state `u`."""
    out: List[Tuple[int, str, int]] = []
    for i, name in enumerate(UNLOCK_NAMES):
        cur = u[i]
        if cur >= allowed_max[i]:
            continue
        nxt = cur + 1
        cost = UNLOCK_COSTS[(name, nxt)]
        if can_earn_cost(u, cost):
            out.append((i, name, nxt))
    return out


# ---------------------------------------------------------------------------
# State representation
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PhysState:
    t: float
    hay: float
    wood: float
    carrot: float
    ws: float
    power: float
    water: float
    soil_w: float        # mean water volume on active wet tiles [0, 1]
    wet_tiles: float     # effective count of currently wet tiles
    fert: float
    order: Tuple[Tuple[str, int], ...]
    modes: Tuple[str, ...]
    times: Tuple[float, ...]
    stocks: Tuple[Tuple[float, float, float, float, float, float], ...]

    def mf1_score(
        self,
        u: Tuple[int, ...],
        prices: Dict[str, float] = DEFAULT_SHADOW_PRICES,
        allow_defer: bool = False,
    ) -> float:
        """Shadow-price-adjusted effective time at Megafarm 1."""
        adj = self.t
        # Value carried stocks relative to baseline MF1 stocks (concave water value:
        # deficits below baseline 24.2 tanks starve the 2d mixed era more sharply than surplus helps).
        dwat = self.water - BASE_MF1_STOCK["water"]
        if dwat >= 0.0:
            adj -= prices["water"] * dwat
        else:
            adj -= (prices["water"] * 1.45) * dwat  # ~0.345 s/tank deficit penalty
        adj -= prices["carrot"] * (self.carrot - BASE_MF1_STOCK["carrot"])
        adj -= prices["wood"] * (self.wood - BASE_MF1_STOCK["wood"])
        adj -= prices["hay"] * (self.hay - BASE_MF1_STOCK["hay"])
        adj -= prices["ws"] * (self.ws - BASE_MF1_STOCK["ws"])
        # Penalize arriving under baseline power, AND penalize large excess power (>35)
        # because GIVE_AT showed +100 power at MF1 hurts (+6.23s) by skipping the 2d power round.
        if self.power < BASE_MF1_STOCK["power"]:
            adj += prices["power_floor"] * (BASE_MF1_STOCK["power"] - self.power)
        elif self.power > 35.0:
            adj += 0.05 * (self.power - 35.0)
        if allow_defer:
            for i, name in enumerate(UNLOCK_NAMES):
                for lvl in range(u[i] + 1, U_MAX[i] + 1):
                    adj += DEFER_PENALTIES.get((name, lvl), 25.0)
        return adj


def initial_state() -> PhysState:
    return PhysState(
        t=0.0,
        hay=0.0,
        wood=0.0,
        carrot=0.0,
        ws=0.0,
        power=0.0,
        water=0.0,
        soil_w=0.0,
        wet_tiles=0.0,
        fert=0.0,
        order=(),
        modes=(),
        times=(),
        stocks=(),
    )


# ---------------------------------------------------------------------------
# Exact single-drone stretch physics
# ---------------------------------------------------------------------------

def _spend_power_and_time(
    n_actions: float,
    grow_bound_s: float,
    speed: int,
    power: float,
) -> Tuple[float, float]:
    """Compute wall time and remaining power for a segment requiring `n_actions`
    (with an action-independent growth floor `grow_bound_s`).

    If power runs out mid-segment, splits cleanly into powered + unpowered parts.
    """
    ta_u = act_time(speed, False)
    ta_p = act_time(speed, True)
    if n_actions <= 0.0:
        return grow_bound_s, power
    if power <= 1e-9:
        return max(n_actions * ta_u, grow_bound_s), 0.0

    max_pow_acts = power / POWER_PER_ACT
    if max_pow_acts >= n_actions:
        dt = max(n_actions * ta_p, grow_bound_s)
        # Power drains during actions + ~15% polling/wait ticks if growth-bound
        poll_acts = max(0.0, (dt - n_actions * ta_p) / ta_p) * 0.25
        rem_pow = max(0.0, power - (n_actions + poll_acts) * POWER_PER_ACT)
        return dt, rem_pow

    # Splits into powered prefix + unpowered suffix
    frac_p = max_pow_acts / n_actions
    dt_p = max(max_pow_acts * ta_p, grow_bound_s * frac_p)
    rem_acts = n_actions - max_pow_acts
    dt_u = max(rem_acts * ta_u, grow_bound_s * (1.0 - frac_p))
    return dt_p + dt_u, 0.0


def _jensen_grow_wait(lap_act: float, g_mean: float, dev: float = 0.2) -> float:
    """Exact E[max(lap_act, U((1-dev)*g_mean, (1+dev)*g_mean))] for grow_dev variance."""
    if dev <= 0.0 or g_mean <= 0.0:
        return max(lap_act, g_mean)
    lo = (1.0 - dev) * g_mean
    hi = (1.0 + dev) * g_mean
    if lap_act <= lo:
        return g_mean
    if lap_act >= hi:
        return lap_act
    # Integral of max(L, x) over [lo, hi] divided by (hi - lo):
    # = L + (hi - L)^2 / (2 * (hi - lo))
    return lap_act + (hi - lap_act) ** 2 / (2.0 * (hi - lo))


def _solve_watered_cycle(
    n_cycles: float,
    acts_per_cycle: float,
    grow_dry: float,
    m_tiles: float,
    speed: int,
    power: float,
    w_lvl: int,
    water_stock: float,
    soil_w_prev: float,
    wet_tiles_prev: float,
    spend_water: bool,
    grow_dev: float = 0.2,
) -> Tuple[float, float, float, float, float]:
    """Solve a repeated cycle of `n_cycles` laps with STRICT water conservation & grow_dev Jensen wait.

    `soil_w_prev` is the mean water volume on `wet_tiles_prev` wet tiles, so total conserved
    water sitting in the soil is `S_prev = 4.0 * wet_tiles_prev * soil_w_prev` tank-equivalents.
    Every pour increases soil water by at most `poured` tanks, and all wet soil decays at
    `SOIL_DECAY_RATE = 0.01 / s` (so zero phantom soil water can ever be created!).

    Returns: (dt, power_after, water_after, soil_w_after, wet_tiles_after)
    """
    if n_cycles <= 1e-9:
        return 0.0, power, water_stock, soil_w_prev, wet_tiles_prev

    ta_est = act_time(speed, power > 1.0)
    lap_act = acts_per_cycle * ta_est
    rw = water_rate(w_lvl)

    # Conserved soil water in tank-equivalents currently on the board
    s_prev = 4.0 * wet_tiles_prev * soil_w_prev
    # Fraction of existing wet tiles that overlap the active `m_tiles`
    overlap_frac = min(1.0, m_tiles / max(1.0, wet_tiles_prev)) if wet_tiles_prev > 0.0 else 0.0
    s_on_m = s_prev * overlap_frac
    s_off_m = s_prev - s_on_m
    w_carry = min(1.0, s_on_m / max(1e-6, 4.0 * m_tiles))
    # If new active tiles exceed previously wet tiles, dry outer tiles bottleneck an unwatered lap
    dry_gap_pen = (min(1.0, wet_tiles_prev / max(1.0, m_tiles))) if wet_tiles_prev < m_tiles else 1.0

    if grow_dry * (1.0 + grow_dev) <= lap_act * 1.01:
        # Completely action-bound even at upper tail of grow_dev on dry soil
        dt, p_after = _spend_power_and_time(n_cycles * acts_per_cycle, n_cycles * grow_dry, speed, power)
        wat_after = water_stock + rw * dt
        s_after = s_prev * math.exp(-SOIL_DECAY_RATE * dt)
        wt_after = wet_tiles_prev if s_after > 0.05 else 0.0
        sw_after = (s_after / (4.0 * wt_after)) if wt_after > 0.0 else 0.0
        return dt, p_after, wat_after, sw_after, wt_after

    # Growth-bound (or boundary-bound) dry: target w_req so grow_eff <= lap_act
    g_target = grow_dry * (1.0 + 0.5 * grow_dev)
    w_req = min(0.85, max(0.0, (g_target / max(1e-6, lap_act) - 1.0) / 4.0))

    if not spend_water or (w_lvl == 0 and water_stock < 0.5):
        # Bank water: only use residual soil water decaying exponentially over dt
        g_eff0 = grow_dry / (1.0 + 4.0 * w_carry * 0.85)
        dt0 = n_cycles * _jensen_grow_wait(lap_act, g_eff0, grow_dev)
        # Mean moisture over [0, dt0] under exponential decay
        decay_avg = (1.0 - math.exp(-SOIL_DECAY_RATE * dt0)) / max(1e-6, SOIL_DECAY_RATE * dt0) if dt0 > 1e-4 else 1.0
        w_eff = w_carry * decay_avg * dry_gap_pen
        g_eff = grow_dry / (1.0 + 4.0 * w_eff)
        eff_lap = _jensen_grow_wait(lap_act, g_eff, grow_dev)
        dt, p_after = _spend_power_and_time(n_cycles * acts_per_cycle, n_cycles * eff_lap, speed, power)
        wat_after = water_stock + rw * dt
        s_after = s_prev * math.exp(-SOIL_DECAY_RATE * dt)
        wt_after = wet_tiles_prev if s_after > 0.05 else 0.0
        sw_after = (s_after / (4.0 * wt_after)) if wt_after > 0.0 else 0.0
        return dt, p_after, wat_after, sw_after, wt_after

    # Spend water: fixed-point solve for sustainable w_soil <= w_req given water_stock + rw * dt
    w_soil = max(w_carry * 0.85, w_req)
    eff_lap = _jensen_grow_wait(lap_act, grow_dry / (1.0 + 4.0 * w_soil), grow_dev)
    dt = n_cycles * eff_lap
    for _ in range(4):
        avail = water_stock + rw * dt
        fill_need = max(0.0, 4.0 * m_tiles * max(0.0, w_soil - w_carry))
        evap_need = EVAP_COEFF * m_tiles * w_soil * dt
        if fill_need + evap_need <= avail or w_soil <= w_carry + 1e-6:
            break
        w_max_aff = (avail + 4.0 * m_tiles * w_carry) / max(1e-6, m_tiles * (4.0 + EVAP_COEFF * dt))
        w_soil = max(w_carry * 0.85, min(w_req, w_max_aff))
        eff_lap = _jensen_grow_wait(lap_act, grow_dry / (1.0 + 4.0 * w_soil), grow_dev)
        dt = n_cycles * eff_lap

    g_eff = grow_dry / (1.0 + 4.0 * w_soil)
    eff_lap = _jensen_grow_wait(lap_act, g_eff, grow_dev)
    fill_tanks = max(0.0, 4.0 * m_tiles * max(0.0, w_soil - w_carry))
    dt0, _ = _spend_power_and_time(n_cycles * acts_per_cycle, n_cycles * eff_lap, speed, power)
    evap_tanks = EVAP_COEFF * m_tiles * w_soil * dt0
    poured = min(water_stock + rw * dt0, fill_tanks + evap_tanks)
    pour_act_pen = poured * (1.0 if g_eff <= lap_act * 1.05 else 0.5)
    dt, p_after = _spend_power_and_time(
        n_cycles * acts_per_cycle + pour_act_pen,
        n_cycles * eff_lap,
        speed,
        power,
    )
    wat_after = max(0.0, water_stock + rw * dt - poured)

    # STRICT water conservation on soil:
    # Active tiles end with at most min(4*m*w_soil, s_on_m*exp(-0.01*dt) + poured_net)
    s_on_after = min(4.0 * m_tiles * w_soil, max(0.0, s_on_m * math.exp(-SOIL_DECAY_RATE * dt) + max(0.0, poured - evap_tanks)))
    s_off_after = s_off_m * math.exp(-SOIL_DECAY_RATE * dt)
    s_after = s_on_after + s_off_after
    wt_after = max(wet_tiles_prev, m_tiles) if poured > 0.25 else wet_tiles_prev
    if s_after <= 0.05:
        wt_after, sw_after = 0.0, 0.0
    else:
        sw_after = min(1.0, s_after / max(1e-6, 4.0 * wt_after))
    return dt, p_after, wat_after, sw_after, wt_after


def _mode_companion_prob(expand: int, n_same: float, mode_tag: str) -> float:
    """Exact pre-Polyculture passive companion hit rate P_comp from grid geometry.

    Every crop chooses a uniform random offset within torus Manhattan distance <= 3
    (excluding self) and a uniform random target type among the 3 OTHER valid types
    {grass, bush, tree, carrot}.
      - On 1x1 (N=1): P = 0.
      - On 1x3 (N=3, 2 other cells): P = (2 - (n_same - 1)) / (3 * 2), or 1/3 for 2-bush
        alternating harvest where the first cut regrows grass before the second cut.
      - On 3x3 (N=9, all 8 other cells are within Manhattan-3):
        exact P = (9 - n_same) / (3 * 8) = (9 - n_same) / 24.
      - On 4x4 (N=16, 12 distinct cells in torus Manhattan-3 diamond):
        4-diagonal staircase (4T/4C/4B/4G): exact 11/36 = 0.3056 (SKILL.md Manhattan-3 law).
        8-cell checkerboard (8 same + 8 other): exact 8/15 / 3 ~= 0.178 (or 16.7% diamond).
        1-tile standing burst (15 other cells): exact 1/3.
      - On 6x6 (N=36, 24 cells in Manhattan-3 diamond):
        18-cell checkerboard (12 same, 12 other in diamond): exact 12/(24*3) = 1/6 = 0.167.
        9-cell carrot/grass parity (6 same, 18 other in diamond): exact 18/(24*3) = 0.250.
    """
    if expand == 0:
        return 0.0
    if expand == 1:
        if mode_tag == "grass_alone":
            return 0.0
        if mode_tag == "burst":
            return 1.0 / 3.0       # 1 grass + 2 bushes -> 2/2 * 1/3 = 1/3
        if mode_tag == "strip_bush":
            return 0.25            # 1st bush: 1/6, 2nd bush (after 1st regrows grass): 1/3 -> avg 1/4
        return 1.0 / 6.0           # 2 carrots or 2 trees on 1x3: only 1 other-type cell -> 1/6
    if expand == 2:
        return max(0.0, min(1.0 / 3.0, (9.0 - n_same) / 24.0))
    if expand == 3:
        if mode_tag == "burst":
            return 1.0 / 3.0
        if mode_tag == "staircase":
            return 11.0 / 36.0  # 0.3056 exact torus Manhattan-3 optimum
        if mode_tag == "checker8":
            return 1.0 / 6.0    # 8 trees on 4x4 checkerboard -> half of diamond is trees
        return max(0.0, min(1.0 / 3.0, (16.0 - n_same) / 45.0))
    # 6x6
    if mode_tag == "burst":
        return 1.0 / 3.0
    if mode_tag == "checker18":
        return 1.0 / 6.0        # 18 trees on 6x6 checkerboard: 12/24 other in M3 diamond -> 1/6
    if mode_tag == "mixed6_car":
        return 0.25             # 9-12 carrots on 6x6 mixed: ~18/24 other in M3 diamond -> 0.25
    return 0.222


def _power_mini_step(
    u: Tuple[int, ...],
    st: PhysState,
    spend_water: bool = True,
) -> Optional[PhysState]:
    """Simulate a 4x4 or 6x6 sunflower power_mini round to refill power.

    If current carrot stock is below the sunflower seed count (19 on 4x4, 24 on 6x6),
    automatically farms the missing sunflower-seed carrots first!
    """
    _p, expand, speed, grass, carrots, trees, w_lvl, sun, fert_lvl, _m, _mf = u
    if sun < 1 or carrots < 1 or expand < 3:
        return None
    if expand == 3:
        n_plant, n_cut, pwr_gain, wat_use, setup_till = 19.0, 9.0, 65.0, 8.0, 7.0
    else:
        n_plant, n_cut, pwr_gain, wat_use, setup_till = 24.0, 15.0, 113.0, 10.0, 10.0

    t, hay, wood, car, ws = st.t, st.hay, st.wood, st.carrot, st.ws
    pwr, wat, sw, wt, fert = st.power, st.water, st.soil_w, st.wet_tiles, st.fert
    rw = water_rate(w_lvl)
    rf = fert_rate(fert_lvl)

    # Farm missing sunflower seed carrots (and their wood/hay seeds) if needed
    if car < n_plant:
        dc = n_plant - car
        pc = _mode_companion_prob(expand, 4.0 if expand == 3 else 12.0, "staircase" if expand == 3 else "mixed6_car")
        c_mult = float(1 << (carrots - 1))
        y_c = c_mult * (1.0 + 4.0 * pc)
        n_ch = dc / y_c
        seed_need = n_ch * c_mult
        if wood < seed_need:
            dw = seed_need - wood
            t_mult = float(1 << max(0, trees - 1))
            kt_s = 4.0 if expand == 3 else 18.0
            pt_s = _mode_companion_prob(expand, kt_s, "staircase" if expand == 3 else "checker18")
            yw_s = (5.0 if trees >= 1 else 1.0) * t_mult * (1.0 + 4.0 * pt_s)
            n_wh = dw / yw_s
            dt_w, pwr, wat, sw, wt = _solve_watered_cycle(
                n_wh / kt_s, kt_s * 3.1, 7.0 if trees >= 1 else 4.0, kt_s, speed, pwr, w_lvl, wat, sw, wt, spend_water
            )
            t += dt_w
            fert += rf * dt_w
            wood += dw
        if hay < seed_need:
            dh = seed_need - hay
            y_h = float(1 << (grass - 1)) * (1.0 + 4.0 / 3.0)
            dt_h, pwr, wat, sw, wt = _solve_watered_cycle(
                dh / y_h, 1.0, 0.5, 1.0, speed, pwr, w_lvl, wat, sw, wt, spend_water, grow_dev=0.0
            )
            t += dt_h
            fert += rf * dt_h
            hay += dh
        kc = 4.0 if expand == 3 else 12.0
        dt_c, pwr, wat, sw, wt = _solve_watered_cycle(
            n_ch / kc, kc * 3.05, 6.0, kc, speed, pwr, w_lvl, wat, sw, wt, spend_water
        )
        t += dt_c
        fert += rf * dt_c
        hay -= seed_need
        wood -= seed_need
        car += dc

    car -= n_plant
    w_poured = min(wat, wat_use) if spend_water else 0.0
    s_prev = 4.0 * wt * sw
    w_avg = min(0.75, (s_prev + w_poured) / (4.0 * min(16.0, n_plant)))
    first_grow = 7.0 / (1.0 + 4.0 * w_avg)

    # Plant & water sunflowers unpowered (up to cut #1), then remaining cuts run powered!
    plant_acts = setup_till + n_plant * 2.1 + w_poured
    dt_plant, p1 = _spend_power_and_time(plant_acts, first_grow, speed, pwr)
    cut_acts = n_cut * 2.5
    dt_cut, p2 = _spend_power_and_time(cut_acts, 0.0, speed, p1 + pwr_gain)
    dt = dt_plant + dt_cut

    wat_after = max(0.0, wat + rw * dt - w_poured)
    fert_after = fert + rf * dt
    s_after = (s_prev + w_poured) * math.exp(-SOIL_DECAY_RATE * dt)
    wt_after = max(wt, min(16.0, n_plant)) if w_poured > 1.0 else wt
    sw_after = min(1.0, s_after / max(1e-6, 4.0 * wt_after)) if wt_after > 0.0 else 0.0
    return PhysState(
        t=t + dt,
        hay=hay,
        wood=wood,
        carrot=car,
        ws=ws,
        power=p2,
        water=wat_after,
        soil_w=sw_after,
        wet_tiles=wt_after,
        fert=fert_after,
        order=st.order,
        modes=st.modes,
        times=st.times,
        stocks=st.stocks,
    )


def _eval_stretch_policy(
    u: Tuple[int, ...],
    st: PhysState,
    buy_idx: int,
    buy_name: str,
    buy_lvl: int,
    policy: str,
) -> Optional[PhysState]:
    """Simulate acquiring and purchasing `(buy_name, buy_lvl)` from `(u, st)` under `policy`.

    Policies:
      - 'foc_w' : focused minimal-action modes, spending water when growth-bound
      - 'foc_b' : focused minimal-action modes, banking water
      - 'mix_w' : interleaved mixed-lap co-production (wood+carrot+hay), spending water
      - 'mix_b' : interleaved mixed-lap co-production, banking water
      - 'pm_w'  : run sunflower power_mini first, then optimal stretch (spending water)
    """
    cost = UNLOCK_COSTS[(buy_name, buy_lvl)]
    ch, cw, cc, cws, cg = cost
    plant, expand, speed, grass, carrots, trees, w_lvl, sun, fert_lvl, mazes, _mf = u

    spend_water = policy.endswith("_w") or policy == "pm_m"
    use_mixed = policy.startswith("mix_") or policy == "pm_m"
    cur = st

    if policy in ("pm_w", "pm_m"):
        if sun < 1 or expand < 3 or st.power >= 15.0 or carrots < 1:
            return None
        pm = _power_mini_step(u, st, spend_water=True)
        if pm is None:
            return None
        cur = pm

    hay, wood, car, ws = cur.hay, cur.wood, cur.carrot, cur.ws
    pwr, wat, sw, wt, fert = cur.power, cur.water, cur.soil_w, cur.wet_tiles, cur.fert
    t = cur.t

    g_mult = float(1 << (grass - 1))
    t_mult = float(1 << max(0, trees - 1))
    c_mult = float(1 << max(0, carrots - 1))
    y_h_burst = g_mult * (1.0 + 4.0 * _mode_companion_prob(expand, 1.0, "burst" if plant >= 1 else "grass_alone"))
    rw = water_rate(w_lvl)
    rf = fert_rate(fert_lvl)

    # 1. If gold is needed (Megafarm 1), account for the weird_substance needed by the maze!
    ws_for_maze = 0.0
    maze_acts = 0.0
    if cg > 0.0:
        if mazes < 1 or expand < 2:
            return None
        S = WORLD_WIDTH[expand]
        gold_per_tr = float(S * S * (1 << (mazes - 1)))
        n_tr = math.ceil(cg / gold_per_tr)
        ws_per_tr = float(S * (1 << (mazes - 1)))
        ws_for_maze = (n_tr + 1.0) * ws_per_tr
        if S == 6:
            maze_acts = 52.0 + n_tr * 10.45
        elif S == 4:
            maze_acts = 26.0 + n_tr * 6.50
        else:
            maze_acts = 15.0 + n_tr * 4.50

    # 2. Weird substance farming (produces weird_substance AND 1:1 by-product wood!)
    need_ws = max(0.0, cws + ws_for_maze - ws)
    if need_ws > 0.0:
        if fert_lvl < 1 or plant < 1:
            return None
        if fert < 1.0:
            wait_f = (1.0 - fert) / max(1e-6, rf)
            t += wait_f
            wat += rw * wait_f
            fert = 1.0
            sw *= math.exp(-SOIL_DECAY_RATE * wait_f)
        fert -= 1.0
        if trees >= 1:
            n_wt = {0: 1.0, 1: 2.0, 2: 5.0, 3: 8.0, 4: 18.0}[expand]
            pt_ws = _mode_companion_prob(expand, n_wt, "checker18" if expand == 4 else ("checker8" if expand == 3 else "mixed"))
            y_base = 5.0 * t_mult * (1.0 + 4.0 * pt_ws)
            grow_w = 7.0
        else:
            n_wt = {0: 1.0, 1: 2.0, 2: 6.0, 3: 8.0, 4: 18.0}[expand]
            pb_ws = _mode_companion_prob(expand, n_wt, "checker18" if expand == 4 else ("checker8" if expand == 3 else "mixed"))
            y_base = t_mult * (1.0 + 4.0 * pb_ws)
            grow_w = 4.0
        toggles_per_tree = 1.0 / {0: 1.0, 1: 1.2, 2: 1.6, 3: 2.0, 4: 2.4}[expand]
        net_ws_per_harv = max(0.5, 0.5 * y_base - toggles_per_tree)
        wood_byprod_per_harv = 0.5 * y_base
        n_harv = need_ws / net_ws_per_harv
        n_cyc = n_harv / n_wt
        # 4.75 acts/tree on 6x6 checkerboard (2 moves across alt cell + harv + plant + 0.42 toggle + 0.33 grass)
        acts_per_ws = {0: 3.5, 1: 4.0, 2: 4.2, 3: 4.4, 4: 4.75}[expand]
        dt_ws, pwr, wat, sw, wt = _solve_watered_cycle(
            n_cyc, n_wt * acts_per_ws, grow_w, n_wt, speed, pwr, w_lvl, wat, sw, wt, spend_water
        )
        t += dt_ws
        fert += rf * dt_ws
        ws += n_harv * net_ws_per_harv
        wood += n_harv * wood_byprod_per_harv
        if expand >= 4:
            hay += n_harv * 0.4 * g_mult * (1.0 + 4.0 * 0.25)

    # 3. Remaining deficits for hay, wood, carrot
    def_h = max(0.0, ch - hay)
    def_w = max(0.0, cw - wood)
    def_c = max(0.0, cc - car)

    if use_mixed:
        if carrots < 1 or expand < 2 or (def_w <= 0.0 and def_c <= 0.0):
            return None
        c_seed = c_mult
        if expand == 2:
            # 3x3 mixed:
            #   Post-Trees 1: 5-move 3C + 1T (or 2T + 3C) with 1-2 grass
            #   Pre-Trees 1: 3C + 3B + 3G (7-move loop)
            if trees >= 1:
                kt, kc, kg_cut = 2.0, 3.0, 1.0
                acts_lap = 19.0
                grow_lap = 7.0
                pt = _mode_companion_prob(2, kt, "mixed")
                pc = _mode_companion_prob(2, kc, "mixed")
                yw = 5.0 * t_mult * (1.0 + 4.0 * pt)
            else:
                kt, kc, kg_cut = 3.0, 3.0, 1.5
                acts_lap = 21.0
                grow_lap = 6.0
                pb = _mode_companion_prob(2, kt, "mixed")
                pc = _mode_companion_prob(2, kc, "mixed")
                yw = t_mult * (1.0 + 4.0 * pb)
            yc = c_mult * (1.0 + 4.0 * pc)
            yh = g_mult * (1.0 + 4.0 * _mode_companion_prob(2, 3.0, "mixed"))
            m_wet = kt + kc
        elif expand == 3:
            # 4x4 diagonal staircase (D0=4T, D1=4C, D2=4B static, D3=4G static): exact 30.56% comp!
            kt, kc, kg_cut = 4.0, 4.0, 1.0
            acts_lap = 26.0
            grow_lap = 7.0 if trees >= 1 else 6.0
            pm = _mode_companion_prob(3, 4.0, "staircase" if trees >= 1 else "mixed")
            yw = (5.0 if trees >= 1 else 1.0) * t_mult * (1.0 + 4.0 * pm)
            yc = c_mult * (1.0 + 4.0 * pm)
            yh = g_mult * (1.0 + 4.0 * pm)
            m_wet = 8.0
        else:
            # 6x6 checkerboard (18T/B + 12C + 6G)
            kt, kc, kg_cut = 12.0, 12.0, 6.0
            acts_lap = 80.0
            grow_lap = 7.0 if trees >= 1 else 6.0
            pt = _mode_companion_prob(4, 18.0, "checker18")
            pc = _mode_companion_prob(4, 12.0, "mixed6_car")
            yw = (5.0 if trees >= 1 else 1.0) * t_mult * (1.0 + 4.0 * pt)
            yc = c_mult * (1.0 + 4.0 * pc)
            yh = g_mult * (1.0 + 4.0 * 0.25)
            m_wet = 18.0

        lap_car = kc * yc
        lap_wood = kt * yw - kc * c_seed
        lap_hay = kg_cut * yh - kc * c_seed

        laps_needed = 0.0
        if def_c > 0.0:
            laps_needed = max(laps_needed, def_c / max(1e-6, lap_car))
        if def_w > 0.0:
            if lap_wood <= 0.5:
                return None
            laps_needed = max(laps_needed, def_w / lap_wood)
        if laps_needed <= 0.0:
            return None

        hay_req_total = ch + max(0.0, -lap_hay * laps_needed)
        extra_hay = max(0.0, hay_req_total - hay)
        if extra_hay > 0.0:
            n_hc = extra_hay / y_h_burst
            dt_h, pwr, wat, sw, wt = _solve_watered_cycle(
                n_hc, 1.0, 0.5, 1.0, speed, pwr, w_lvl, wat, sw, wt, spend_water, grow_dev=0.0
            )
            t += dt_h
            fert += rf * dt_h
            hay += extra_hay

        dt_m, pwr, wat, sw, wt = _solve_watered_cycle(
            laps_needed, acts_lap, grow_lap, m_wet, speed, pwr, w_lvl, wat, sw, wt, spend_water
        )
        t += dt_m
        fert += rf * dt_m
        car += laps_needed * lap_car
        wood += laps_needed * lap_wood
        hay += laps_needed * lap_hay
        if wood < cw:
            rem_w = cw - wood
            kt_f = {2: 5.0, 3: 8.0, 4: 18.0}[expand] if trees >= 1 else {2: 6.0, 3: 8.0, 4: 18.0}[expand]
            gw_f = 7.0 if trees >= 1 else 4.0
            pt_f = _mode_companion_prob(expand, kt_f, "checker18" if expand == 4 else ("checker8" if expand == 3 else "mixed"))
            yw_f = (5.0 if trees >= 1 else 1.0) * t_mult * (1.0 + 4.0 * pt_f)
            n_wh = rem_w / yw_f
            dt_w, pwr, wat, sw, wt = _solve_watered_cycle(
                n_wh / kt_f, kt_f * 3.25, gw_f, kt_f, speed, pwr, w_lvl, wat, sw, wt, spend_water
            )
            t += dt_w
            fert += rf * dt_w
            wood += rem_w
    else:
        # Focused minimal-action modes (with exact companion geometry per crop count)
        seed_h = 0.0
        seed_w = 0.0
        if def_c > 0.0:
            if carrots < 1:
                return None
            kc_f = {0: 1.0, 1: 2.0, 2: 3.0, 3: 4.0, 4: 12.0}[expand]
            pc_f = _mode_companion_prob(expand, kc_f, "staircase" if expand == 3 else ("mixed6_car" if expand == 4 else "mixed"))
            yc_f = c_mult * (1.0 + 4.0 * pc_f)
            n_ch = def_c / yc_f
            seed_h = n_ch * c_mult
            seed_w = n_ch * c_mult

        tot_def_h = max(0.0, ch + seed_h - hay)
        tot_def_w = max(0.0, cw + seed_w - wood)

        if tot_def_w > 0.0:
            if plant < 1:
                return None
            if expand == 0:
                y_b0 = t_mult
                n_bh = tot_def_w / y_b0
                dt_w, pwr, wat, sw, wt = _solve_watered_cycle(
                    n_bh, 2.0, 4.0, 1.0, speed, pwr, w_lvl, wat, sw, wt, spend_water
                )
                t += dt_w
                fert += rf * dt_w
                wood += tot_def_w
            elif expand == 1:
                # 1x3 strip: 2 bushes (or 2 trees) + 1 grass; parked on grass ONLY during actual idle wait!
                if trees >= 1:
                    y_w1 = 5.0 * t_mult * (1.0 + 4.0 / 6.0)
                    gw1 = 7.2
                else:
                    # 1st bush 1/6 comp, 2nd bush 1/3 comp -> exact average 1/4 = 25% (2.00x)
                    y_w1 = t_mult * (1.0 + 4.0 * 0.25)
                    gw1 = 4.27
                n_bh = tot_def_w / y_w1
                # If Speed 1 was already farmed on 1x3 (overlapping 4s bush grow with hay cuts),
                # the first 2 bushes are already ripe (0 grow latency); else pay +0.5 cycle initial wait.
                already_on_strip = (len(st.order) >= 1 and st.order[-1] != ("expand", 1))
                n_cyc = n_bh / 2.0 + (0.0 if already_on_strip else 0.75)
                ta_est1 = act_time(speed, pwr > 0.5)
                dt_w, pwr, wat, sw, wt = _solve_watered_cycle(
                    n_cyc, 6.5, gw1, 2.0, speed, pwr, w_lvl, wat, sw, wt, spend_water, grow_dev=0.1
                )
                t += dt_w
                fert += rf * dt_w
                wood += tot_def_w
                # Free hay ONLY from genuine idle wait time (capped at 1 grass / 0.5s regrow)
                idle_per_cyc = max(0.0, (dt_w / max(1e-6, n_cyc)) - 6.0 * ta_est1)
                free_cuts_per_cyc = min(4.8, idle_per_cyc / max(0.5, ta_est1))
                hay += n_cyc * free_cuts_per_cyc * y_h_burst
                tot_def_h = max(0.0, ch + seed_h - hay)
            else:
                if trees >= 1:
                    # 3x3: 5 non-adjacent trees (exact P_comp = 4/24 = 16.7%!)
                    # 4x4: 8 non-adjacent trees (exact P_comp = 1/6 = 16.7%!)
                    # 6x6: 18 non-adjacent trees (exact P_comp = 1/6 = 16.7%!)
                    kt = {2: 5.0, 3: 8.0, 4: 18.0}[expand]
                    gw = 7.0
                    pt_f = _mode_companion_prob(expand, kt, "checker18" if expand == 4 else ("checker8" if expand == 3 else "mixed"))
                    yw_f = 5.0 * t_mult * (1.0 + 4.0 * pt_f)
                    acts_per_t = {2: 3.30, 3: 3.35, 4: 3.50}[expand]
                else:
                    # 3x3: 6 bushes + 3 grass (exact P_comp = 3/24 = 12.5%!)
                    kt = {2: 6.0, 3: 8.0, 4: 18.0}[expand]
                    gw = 4.0
                    pb_f = _mode_companion_prob(expand, kt, "checker18" if expand == 4 else ("checker8" if expand == 3 else "mixed"))
                    yw_f = t_mult * (1.0 + 4.0 * pb_f)
                    acts_per_t = {2: 3.20, 3: 3.30, 4: 3.45}[expand]
                n_wh = tot_def_w / yw_f
                n_cyc = n_wh / kt
                dt_w, pwr, wat, sw, wt = _solve_watered_cycle(
                    n_cyc, kt * acts_per_t, gw, kt, speed, pwr, w_lvl, wat, sw, wt, spend_water
                )
                t += dt_w
                fert += rf * dt_w
                wood += tot_def_w
                if expand == 2 and trees == 0:
                    hay += n_cyc * 0.45 * y_h_burst
                    tot_def_h = max(0.0, ch + seed_h - hay)

        if tot_def_h > 0.0:
            n_hh = tot_def_h / y_h_burst
            ta_cur = act_time(speed, pwr > 0.5)
            if expand >= 2 and 2.0 * ta_cur < 0.12:
                dt_h, pwr, wat, sw, wt = _solve_watered_cycle(
                    n_hh / 2.0, 4.0, 0.5, 2.0, speed, pwr, w_lvl, wat, sw, wt, spend_water, grow_dev=0.0
                )
            else:
                dt_h, pwr, wat, sw, wt = _solve_watered_cycle(
                    n_hh, 1.0, 0.5, 1.0, speed, pwr, w_lvl, wat, sw, wt, spend_water, grow_dev=0.0
                )
            t += dt_h
            fert += rf * dt_h
            hay += tot_def_h

        if def_c > 0.0:
            kc = {0: 1.0, 1: 2.0, 2: 3.0, 3: 4.0, 4: 12.0}[expand]
            pc_f = _mode_companion_prob(expand, kc, "staircase" if expand == 3 else ("mixed6_car" if expand == 4 else "mixed"))
            yc_f = c_mult * (1.0 + 4.0 * pc_f)
            n_ch = def_c / yc_f
            # On 4x4, keeping static trees/bushes/grass for 30.56% staircase companion requires walking
            # all 8 diagonal steps (4 carrots + 4 skipped cells = 4 moves + 4 skips + 4h + 4p = 16 acts -> 4.0 acts/car)
            acts_per_c = {0: 2.0, 1: 3.5, 2: 3.6, 3: 4.0, 4: 3.35}[expand]
            dt_c, pwr, wat, sw, wt = _solve_watered_cycle(
                n_ch / kc, kc * acts_per_c, 6.0, kc, speed, pwr, w_lvl, wat, sw, wt, spend_water
            )
            t += dt_c
            fert += rf * dt_c
            hay -= seed_h
            wood -= seed_w
            car += def_c

    # 4. Run 1-drone maze for gold if needed
    if cg > 0.0:
        dt_mz, pwr = _spend_power_and_time(maze_acts, 0.0, speed, pwr)
        t += dt_mz
        wat += rw * dt_mz
        fert += rf * dt_mz
        sw *= math.exp(-SOIL_DECAY_RATE * dt_mz)
        ws -= ws_for_maze

    # 5. Pay the unlock action (1 action) + transition setup cost
    setup_acts = 1.0
    if buy_name == "expand":
        new_e = buy_lvl
        old_cells = WORLD_CELLS[expand]
        new_cells = WORLD_CELLS[new_e]
        if new_e == 2:
            setup_acts += 8.0   # initial 6-bush plant on 3x3
        elif new_e == 3:
            setup_acts += 16.0  # initial 4x4 diagonal staircase till/plant
        elif new_e == 4:
            setup_acts += 24.0  # initial 6x6 checkerboard setup
        sw = sw * (old_cells / max(old_cells, min(new_cells, max(wt, old_cells))))
    elif buy_name == "speed" and buy_lvl == 1 and expand == 1:
        setup_acts += 4.0  # plant the 2 bushes on 1x3 while harvesting grass for Speed 1
    elif buy_name == "watering" and buy_lvl == 1:
        wat = max(0.0, wat - 0.5)
    elif buy_name == "carrots" and buy_lvl == 1:
        setup_acts += 5.0  # initial tilling + planting of carrot tiles

    dt_buy, pwr = _spend_power_and_time(setup_acts, 0.0, speed, pwr)
    t += dt_buy
    wat += rw * dt_buy
    fert += rf * dt_buy

    hay = max(0.0, hay - ch)
    wood = max(0.0, wood - cw)
    car = max(0.0, car - cc)
    ws = max(0.0, ws - cws)

    if hay < -1e-3 or wood < -1e-3 or car < -1e-3:
        return None

    return PhysState(
        t=t,
        hay=hay,
        wood=wood,
        carrot=car,
        ws=ws,
        power=pwr,
        water=wat,
        soil_w=sw,
        wet_tiles=wt,
        fert=fert,
        order=st.order + ((buy_name, buy_lvl),),
        modes=st.modes + (policy,),
        times=st.times + (t,),
        stocks=st.stocks + ((hay, wood, car, ws, pwr, wat),),
    )


POLICIES: Tuple[str, ...] = ("foc_w", "foc_b", "mix_w", "mix_b", "pm_w", "pm_m")


# ---------------------------------------------------------------------------
# Pareto-frontier selection (keeps diverse time/water/power/stock trade-offs)
# ---------------------------------------------------------------------------

# Weight vectors (w_water, w_power, w_carrot, w_wood, w_hay) for scalarized Pareto selection.
# Always includes pure min-time, real MF1 shadow prices, water-banking heavy, power heavy,
# and intermediate resource-carry weights so multi-stretch trade-offs are never pruned!
PARETO_WEIGHTS: Tuple[Tuple[float, float, float, float, float], ...] = (
    (0.00, 0.00, 0.000, 0.0000, 0.0000),  # pure earliest time
    (0.24, 0.04, 0.016, 0.0024, 0.0009),  # measured MF1 shadow prices
    (0.65, 0.04, 0.016, 0.0024, 0.0009),  # strong water-banking trajectory
    (1.20, 0.04, 0.016, 0.0024, 0.0009),  # extreme early water-banking
    (0.24, 0.25, 0.016, 0.0024, 0.0009),  # power-preserving trajectory (sunflower branch)
    (0.24, 0.04, 0.060, 0.0024, 0.0009),  # carrot-carrying trajectory (mixed 4x4 -> Sunflowers)
    (0.24, 0.04, 0.016, 0.0150, 0.0040),  # wood/hay-carrying trajectory (early/wsub)
)


def _prune_frontier(
    candidates: List[PhysState],
    max_keep: int = 8,
    min_t_margin: float = 35.0,
) -> List[PhysState]:
    """Select up to `max_keep` non-dominated Pareto states using diverse shadow-price
    scalarizations, plus deduplication in `(water, power, carrot, wood)` space.
    """
    if len(candidates) <= 1:
        return candidates
    best_t = min(s.t for s in candidates)
    # Drop hopelessly slow states (> min_t_margin slower than fastest at same unlock set)
    pool = [s for s in candidates if s.t <= best_t + min_t_margin]
    if len(pool) <= max_keep:
        pool.sort(key=lambda s: s.t)
        return pool

    chosen: List[PhysState] = []
    seen_buckets = set()

    def _bucket(s: PhysState) -> Tuple[int, int, int, int]:
        return (
            int(s.water // 2.0),
            1 if s.power > 8.0 else 0,
            int(s.carrot // 40.0),
            int(s.wood // 120.0),
        )

    for ww, wp, wc, wwo, wh in PARETO_WEIGHTS:
        best_s = min(
            pool,
            key=lambda s: s.t - ww * min(s.water, 35.0) - wp * min(s.power, 90.0)
            - wc * min(s.carrot, 550.0) - wwo * min(s.wood, 1800.0) - wh * min(s.hay, 600.0),
        )
        bk = _bucket(best_s)
        if bk not in seen_buckets:
            seen_buckets.add(bk)
            chosen.append(best_s)
            if len(chosen) >= max_keep:
                break

    if len(chosen) < max_keep:
        for s in sorted(pool, key=lambda x: x.t):
            bk = _bucket(s)
            if bk not in seen_buckets:
                seen_buckets.add(bk)
                chosen.append(s)
                if len(chosen) >= max_keep:
                    break

    chosen.sort(key=lambda s: s.t)
    return chosen


# ---------------------------------------------------------------------------
# Fixed-order evaluator (runs Pareto DP along a single given unlock sequence!)
# ---------------------------------------------------------------------------

def evaluate_order(
    order: Sequence[Tuple[str, int]],
    prices: Dict[str, float] = DEFAULT_SHADOW_PRICES,
    allow_defer: bool = False,
    beam: int = 12,
) -> Optional[Tuple[PhysState, Tuple[int, ...]]]:
    """Find the optimal policy/water/power trajectory along a fixed unlock order."""
    u = list(U_START)
    frontier: List[PhysState] = [initial_state()]

    for name, lvl in order:
        idx = U_IDX[name]
        if u[idx] != lvl - 1:
            return None
        cost = UNLOCK_COSTS[(name, lvl)]
        u_tup = tuple(u)
        if not can_earn_cost(u_tup, cost):
            return None

        nxt: List[PhysState] = []
        for st in frontier:
            for pol in POLICIES:
                res = _eval_stretch_policy(u_tup, st, idx, name, lvl, pol)
                if res is not None:
                    nxt.append(res)
        if not nxt:
            return None
        u[idx] = lvl
        frontier = _prune_frontier(nxt, max_keep=beam, min_t_margin=45.0)

    u_final = tuple(u)
    best = min(frontier, key=lambda s: s.mf1_score(u_final, prices=prices, allow_defer=allow_defer))
    return best, u_final


# ---------------------------------------------------------------------------
# Global Layered Topological Pareto-Frontier Dynamic Programming
# ---------------------------------------------------------------------------

def global_pareto_dp(
    prices: Dict[str, float] = DEFAULT_SHADOW_PRICES,
    allow_defer: bool = False,
    beam_per_state: int = 6,
    layer_beam: int = 4000,
    top_k: int = 12,
    min_order_diff: int = 3,
    verbose: bool = True,
) -> Tuple[List[Tuple[float, PhysState, Tuple[int, ...]]], Dict[str, float]]:
    """Run exact layered topological DP over the early-game unlock DAG (Start -> Megafarm 1).

    Layer `d` contains all reachable unlock tuples `u` with `sum(u) - sum(U_START) == d`.
    At every layer, expands every legal next unlock `(name, lvl)` across all physical policies
    and prunes each destination unlock subset to its Pareto frontier.
    """
    t0 = time.perf_counter()
    start_sum = sum(U_START)
    max_depth = sum(U_MAX) - start_sum  # 24

    # Layer 0
    layers: Dict[int, Dict[Tuple[int, ...], List[PhysState]]] = {0: {U_START: [initial_state()]}}
    mf1_terminals: List[Tuple[float, PhysState, Tuple[int, ...]]] = []

    states_visited = 0
    transitions = 0

    for d in range(max_depth):
        cur_layer = layers.pop(d, {})
        if not cur_layer:
            continue

        # Optional layer-wide beam prune if a middle layer grows large
        if len(cur_layer) > layer_beam:
            # Rank unlock subsets by optimistic proxy score of their fastest Pareto state
            scored_u = []
            for u_key, f_list in cur_layer.items():
                best_proxy = min(
                    s.t - 0.24 * min(s.water, 30.0) - 0.04 * min(s.power, 80.0)
                    - 0.015 * min(s.carrot, 500.0) - 0.0024 * min(s.wood, 1500.0)
                    for s in f_list
                )
                scored_u.append((best_proxy, u_key))
            scored_u.sort(key=lambda x: x[0])
            keep_keys = {k for _, k in scored_u[:layer_beam]}
            cur_layer = {k: cur_layer[k] for k in keep_keys}

        nxt_layer: Dict[Tuple[int, ...], List[PhysState]] = {}
        states_visited += len(cur_layer)

        for u, f_list in cur_layer.items():
            # If Megafarm 1 is already unlocked in `u`, record terminal (when allow_defer=True)
            if u[U_IDX["megafarm"]] >= 1:
                if allow_defer:
                    for st in f_list:
                        sc = st.mf1_score(u, prices=prices, allow_defer=True)
                        mf1_terminals.append((sc, st, u))
                continue

            for idx, name, nxt_lvl in legal_next_unlocks(u):
                # If not allowing deferrals, don't buy Megafarm 1 until all other 23 unlocks are owned
                if name == "megafarm" and not allow_defer and d < max_depth - 1:
                    continue

                u_nxt = u[:idx] + (nxt_lvl,) + u[idx + 1:]
                bucket = nxt_layer.setdefault(u_nxt, [])
                for st in f_list:
                    for pol in POLICIES:
                        res = _eval_stretch_policy(u, st, idx, name, nxt_lvl, pol)
                        if res is not None:
                            bucket.append(res)
                            transitions += 1

        # Prune Pareto frontier at every destination state in layer d+1
        pruned_nxt: Dict[Tuple[int, ...], List[PhysState]] = {}
        for u_nxt, cands in nxt_layer.items():
            if not cands:
                continue
            pruned_nxt[u_nxt] = _prune_frontier(cands, max_keep=beam_per_state, min_t_margin=30.0)

        layers[d + 1] = pruned_nxt
        if verbose and (d + 1 in (6, 12, 18, 24)):
            elapsed = time.perf_counter() - t0
            print(
                f"  layer {d+1:2d}/{max_depth}: {len(pruned_nxt):5d} unlock states "
                f"({transitions:,} transitions, {elapsed:.2f}s)",
                file=sys.stderr,
            )

    # Collect final layer terminals
    for u, f_list in layers.get(max_depth, {}).items():
        if u[U_IDX["megafarm"]] >= 1:
            for st in f_list:
                sc = st.mf1_score(u, prices=prices, allow_defer=allow_defer)
                mf1_terminals.append((sc, st, u))

    mf1_terminals.sort(key=lambda x: x[0])

    # Extract top-K structurally diverse orders (measured by Kendall-tau inversion distance / set diff)
    diverse: List[Tuple[float, PhysState, Tuple[int, ...]]] = []
    for item in mf1_terminals:
        sc, st, u = item
        if all(_order_distance(st.order, prev[1].order) >= min_order_diff for prev in diverse):
            diverse.append(item)
            if len(diverse) >= top_k:
                break

    stats = {
        "elapsed_s": time.perf_counter() - t0,
        "states_visited": float(states_visited),
        "transitions": float(transitions),
        "terminal_count": float(len(mf1_terminals)),
    }
    return diverse, stats


def _order_distance(a: Sequence[Tuple[str, int]], b: Sequence[Tuple[str, int]]) -> int:
    """Kendall-tau inversion distance + symmetric set difference between two unlock orders."""
    pos_a = {u: i for i, u in enumerate(a)}
    pos_b = {u: i for i, u in enumerate(b)}
    common = [u for u in a if u in pos_b]
    diff = len(set(a) ^ set(b)) * 3
    inv = 0
    for i in range(len(common)):
        for j in range(i + 1, len(common)):
            if pos_b[common[i]] > pos_b[common[j]]:
                inv += 1
    return diff + inv


def describe_order_diff(
    base: Sequence[Tuple[str, int]],
    cand: Sequence[Tuple[str, int]],
) -> List[str]:
    """Summarize the major positional moves / drops between `base` and `cand`."""
    pos_b = {u: i for i, u in enumerate(base)}
    pos_c = {u: i for i, u in enumerate(cand)}
    notes: List[str] = []
    dropped = [u for u in base if u not in pos_c]
    if dropped:
        notes.append("deferred: " + ", ".join(f"{n}{l}" for n, l in dropped))
    moves = []
    for u, ib in pos_b.items():
        if u in pos_c:
            ic = pos_c[u]
            shift = ic - ib
            if abs(shift) >= 2:
                moves.append((shift, u, ib + 1, ic + 1))
    moves.sort(key=lambda x: -abs(x[0]))
    for shift, (n, l), ib, ic in moves[:8]:
        direction = f"earlier ({ib}->{ic})" if shift < 0 else f"later ({ib}->{ic})"
        notes.append(f"{n} {l} {direction}")
    return notes


# ---------------------------------------------------------------------------
# Sensitivity & Pairwise Bundle Synergy ("Calculus of Upgrades")
# ---------------------------------------------------------------------------

def _is_valid_order(order: Sequence[Tuple[str, int]]) -> bool:
    u = list(U_START)
    for name, lvl in order:
        idx = U_IDX[name]
        if u[idx] != lvl - 1:
            return False
        if not can_earn_cost(tuple(u), UNLOCK_COSTS[(name, lvl)]):
            return False
        u[idx] = lvl
    return True


def _shift_unlock(
    order: Tuple[Tuple[str, int], ...],
    item: Tuple[str, int],
    new_pos: int,
) -> Optional[Tuple[Tuple[str, int], ...]]:
    lst = list(order)
    old_pos = lst.index(item)
    if old_pos == new_pos:
        return None
    lst.pop(old_pos)
    lst.insert(new_pos, item)
    cand = tuple(lst)
    return cand if _is_valid_order(cand) else None


def run_sensitivity(
    prices: Dict[str, float] = DEFAULT_SHADOW_PRICES,
) -> None:
    base_res = evaluate_order(BASELINE_ORDER, prices=prices)
    assert base_res is not None
    base_st, base_u = base_res
    base_j = base_st.mf1_score(base_u, prices=prices)
    print(f"Baseline physics score: T_MF1={base_st.t:.2f}s, J_eff={base_j:.2f}s\n")

    # 1. Single-upgrade best shift
    print("=== 1. Best Single-Upgrade Shifts (all legal positions) ===")
    best_single: Dict[Tuple[str, int], Tuple[float, int, int, float]] = {}
    for pos, item in enumerate(BASELINE_ORDER):
        if item == ("megafarm", 1):
            continue
        best_dj = 0.0
        best_np = pos
        best_dt = 0.0
        for np in range(len(BASELINE_ORDER) - 1):
            cand = _shift_unlock(BASELINE_ORDER, item, np)
            if cand is None:
                continue
            r = evaluate_order(cand, prices=prices, beam=8)
            if r is None:
                continue
            st, uf = r
            dj = st.mf1_score(uf, prices=prices) - base_j
            if dj < best_dj:
                best_dj = dj
                best_np = np
                best_dt = st.t - base_st.t
        best_single[item] = (best_dj, pos, best_np, best_dt)

    ranked = sorted(best_single.items(), key=lambda kv: kv[1][0])
    print(f"  {'unlock':15s}  {'move':10s}  {'dJ_eff':>8s}  {'dT_MF1':>8s}")
    for (n, l), (dj, op, np, dt) in ranked[:15]:
        if dj >= -0.05:
            break
        print(f"  {n+' '+str(l):15s}  {op+1:2d} -> {np+1:<2d}    {dj:+7.2f}s  {dt:+7.2f}s")

    # 2. Optional upgrade deferral scan
    print("\n=== 2. Optional Upgrade Deferrals (skip before MF1, pay post-MF1 penalty) ===")
    defer_rows = []
    for item, pen in DEFER_PENALTIES.items():
        # Must also drop higher levels of the same unlock chain
        name, lvl = item
        cand = tuple(x for x in BASELINE_ORDER if not (x[0] == name and x[1] >= lvl))
        if not _is_valid_order(cand):
            continue
        r = evaluate_order(cand, prices=prices, allow_defer=True, beam=8)
        if r is None:
            continue
        st, uf = r
        dj = st.mf1_score(uf, prices=prices, allow_defer=True) - base_j
        defer_rows.append((dj, st.t - base_st.t, item, pen))
    defer_rows.sort(key=lambda x: x[0])
    print(f"  {'defer':15s}  {'dJ_eff':>8s}  {'dT_MF1':>8s}  {'post_pen':>8s}")
    for dj, dt, (n, l), pen in defer_rows[:10]:
        print(f"  {n+' '+str(l):15s}  {dj:+7.2f}s  {dt:+7.2f}s  {pen:+7.1f}s")

    # 3. Pairwise coupled-bundle synergy scan
    # Test moving pairs (u1, u2) together earlier/later to detect super-additive bundles!
    print("\n=== 3. Pairwise Coupled-Bundle Synergies (dJ(u1+u2) - dJ(u1) - dJ(u2) < -0.5s) ===")
    synergies = []
    # Focus on unlocks from idx 5..21 (Watering 1 through Speed 4)
    focus = list(BASELINE_ORDER[5:22])
    single_cache: Dict[Tuple[Tuple[str, int], int], float] = {}

    def _single_dj(it: Tuple[str, int], target: int) -> Optional[float]:
        key = (it, target)
        if key in single_cache:
            return single_cache[key]
        cand = _shift_unlock(BASELINE_ORDER, it, target)
        if cand is None:
            return None
        r = evaluate_order(cand, prices=prices, beam=6)
        if r is None:
            return None
        val = r[0].mf1_score(r[1], prices=prices) - base_j
        single_cache[key] = val
        return val

    for i in range(len(focus)):
        u1 = focus[i]
        p1 = BASELINE_ORDER.index(u1)
        for j in range(i + 1, len(focus)):
            u2 = focus[j]
            p2 = BASELINE_ORDER.index(u2)
            # Try moving the pair (u1, u2) together to earlier anchor targets
            for target in range(max(4, p1 - 5), p1):
                lst = [x for x in BASELINE_ORDER if x != u1 and x != u2]
                t_ins = min(target, len(lst) - 1)
                lst.insert(t_ins, u2)
                lst.insert(t_ins, u1)
                cand = tuple(lst)
                if not _is_valid_order(cand):
                    continue
                r = evaluate_order(cand, prices=prices, beam=6)
                if r is None:
                    continue
                dj_both = r[0].mf1_score(r[1], prices=prices) - base_j
                dj1 = _single_dj(u1, target)
                dj2 = _single_dj(u2, target)
                if dj1 is None or dj2 is None:
                    continue
                syn = dj_both - (dj1 + dj2)
                if syn < -0.8 and dj_both < min(dj1, dj2) - 0.5:
                    synergies.append((syn, dj_both, dj1, dj2, u1, u2, target))

    synergies.sort(key=lambda x: x[1])
    seen_pairs = set()
    print(f"  {'bundle':26s}  {'to':>4s}  {'dJ_both':>8s}  {'dJ1':>7s}  {'dJ2':>7s}  {'synergy':>8s}")
    for syn, djb, dj1, dj2, u1, u2, tgt in synergies:
        if (u1, u2) in seen_pairs:
            continue
        seen_pairs.add((u1, u2))
        lbl = f"{u1[0]} {u1[1]} + {u2[0]} {u2[1]}"
        print(f"  {lbl:26s}  #{tgt+1:<3d}  {djb:+7.2f}s  {dj1:+6.2f}s  {dj2:+6.2f}s  {syn:+7.2f}s")
        if len(seen_pairs) >= 12:
            break


# ---------------------------------------------------------------------------
# Pretty printing & calibration table
# ---------------------------------------------------------------------------

def print_eval_table(
    st: PhysState,
    u_final: Tuple[int, ...],
    audit: Optional[Dict[Tuple[str, int], Tuple[float, float, float, float, float, float, float, float]]] = None,
    prices: Dict[str, float] = DEFAULT_SHADOW_PRICES,
    allow_defer: bool = False,
) -> None:
    print(
        f"{'#':>2s} {'unlock':14s} {'mode':5s} {'pred_t':>7s} {'pred_dt':>7s} "
        + (f"{'act_t':>7s} {'act_dt':>7s} {'err':>7s} " if audit else "")
        + f"{'hay':>5s} {'wood':>5s} {'car':>4s} {'ws':>4s} {'pwr':>4s} {'wat':>5s}"
    )
    prev_t = 0.0
    errs: List[float] = []
    for k, (item, mode, t_at, stk) in enumerate(zip(st.order, st.modes, st.times, st.stocks), 1):
        dt = t_at - prev_t
        prev_t = t_at
        hay, wood, car, ws, pwr, wat = stk
        lbl = f"{item[0]} {item[1]}"
        row = f"{k:2d} {lbl:14s} {mode:5s} {t_at:7.1f} {dt:7.1f} "
        if audit:
            if item in audit:
                at, adt = audit[item][0], audit[item][1]
                e = dt - adt
                errs.append(e)
                row += f"{at:7.1f} {adt:7.1f} {e:+7.1f} "
            else:
                row += f"{'-':>7s} {'-':>7s} {'-':>7s} "
        row += f"{hay:5.0f} {wood:5.0f} {car:4.0f} {ws:4.0f} {pwr:4.0f} {wat:5.1f}"
        print(row)

    j_eff = st.mf1_score(u_final, prices=prices, allow_defer=allow_defer)
    print(f"\nPredicted T_MF1 = {st.t:.2f}s ({int(st.t)//60}:{st.t%60:04.1f})  |  J_eff (shadow-priced) = {j_eff:.2f}s")
    if audit and errs:
        mae = sum(abs(e) for e in errs) / len(errs)
        rmse = math.sqrt(sum(e * e for e in errs) / len(errs))
        act_tot = audit[("megafarm", 1)][0]
        print(
            f"Calibration vs. simulator ({act_tot:.1f}s actual): "
            f"total err = {st.t - act_tot:+.1f}s ({(st.t - act_tot)/act_tot*100:+.1f}%), "
            f"stretch MAE = {mae:.2f}s, RMSE = {rmse:.2f}s"
        )


# ---------------------------------------------------------------------------
# Live tfwr_sim.rs integration (sim-calibrate & sim-prices)
# ---------------------------------------------------------------------------

def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _sim_rs() -> Path:
    return Path(__file__).resolve().parent / "tfwr_sim.rs"


def parse_sim_audit(text: str) -> Dict[Tuple[str, int], Tuple[float, float, float, float, float, float, float, float]]:
    """Parse section 1b (Phase-Boundary Surplus) from `tfwr_sim --profile --audit`."""
    out: Dict[Tuple[str, int], Tuple[float, float, float, float, float, float, float, float]] = {}
    in_1b = False
    for line in text.splitlines():
        if "1b. Phase-Boundary Surplus" in line:
            in_1b = True
            continue
        if in_1b:
            if not line.strip():
                if out:
                    break
                continue
            if line.strip().startswith("at "):
                continue
            # Example: "  25.5s  25.5s  plant 1  0  0  0  0  0  0  0  0  0  0"
            m = re.match(
                r"\s*(\d+:\d+|\d+\.\d+s)\s+(\d+:\d+|\d+\.\d+s)\s+([a-z_]+)\s+(\d+)\s+"
                r"([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+[\d,]+\s+[\d,]+\s+([\d,]+)\s+[\d,]+\s+([\d,]+)\s+([\d,]+)",
                line,
            )
            if not m:
                continue
            def _sec(tok: str) -> float:
                if tok.endswith("s"):
                    return float(tok[:-1])
                mm, ss = tok.split(":")
                return int(mm) * 60.0 + float(ss)
            t_at = _sec(m.group(1))
            dt = _sec(m.group(2))
            name = m.group(3)
            lvl = int(m.group(4))
            vals = [float(m.group(i).replace(",", "")) for i in (5, 6, 7, 8, 9, 10)]
            out[(name, lvl)] = (t_at, dt, vals[0], vals[1], vals[2], vals[3], vals[4], vals[5])
    return out


def cmd_sim_calibrate(args: argparse.Namespace) -> None:
    root = _repo_root()
    sim = _sim_rs()
    script = root / args.script
    cmd = [
        "cargo", "+nightly", "-Zscript", str(sim), str(script),
        "--leaderboard", "fastest_reset",
        "--until", "megafarm=1",
        "--seed", str(args.seed),
        "--seeds", str(args.seeds),
        "--profile", "--audit",
    ]
    print(f"Running simulator ({args.seeds} seeds)...", file=sys.stderr)
    out = subprocess.check_output(cmd, cwd=str(root), text=True)
    audit = parse_sim_audit(out)
    if not audit:
        print("Failed to parse 1b. Phase-Boundary Surplus from simulator output.", file=sys.stderr)
        sys.exit(1)
    order = tuple(audit.keys())
    res = evaluate_order(order, beam=12)
    assert res is not None
    print_eval_table(res[0], res[1], audit=audit)


def cmd_sim_prices(args: argparse.Namespace) -> None:
    root = _repo_root()
    sim = _sim_rs()
    script = root / args.script
    gifts = [
        ("wat", "water", 20),
        ("car", "carrot", 300),
        ("wood", "wood", 1000),
        ("hay", "hay", 1000),
        ("ws", "weird_substance", 400),
        ("pow", "power", 100),
    ]
    tmp = Path(tempfile.mkdtemp(prefix="tfwr_sp_"))
    try:
        copies = []
        give_parts = []
        for tag, item, amt in gifts:
            dst = tmp / f"sp_{tag}.py"
            shutil.copy2(script, dst)
            copies.append(str(dst))
            give_parts.append(f"sp_{tag}@megafarm=1:{item}={amt}")
        env = dict(os.environ)
        env["GIVE_AT"] = ";".join(give_parts)
        cmd = [
            "cargo", "+nightly", "-Zscript", str(sim), str(script), *copies,
            "--leaderboard", "fastest_reset",
            "--fork-at", "megafarm=1",
            "--seed", str(args.seed),
            "--seeds", str(args.seeds),
            "--crn", "--brief",
        ]
        print(f"Measuring shadow prices at Megafarm 1 ({args.seeds} CRN seeds)...", file=sys.stderr)
        out = subprocess.check_output(cmd, cwd=str(root), env=env, text=True)
        print(out)
        print("Per-unit shadow prices (whole-run seconds saved per +1 unit at Megafarm 1):")
        for tag, item, amt in gifts:
            m = re.search(rf"([+-]\d+\.\d+)s\s+±\s+(\d+\.\d+)s.*sp_{tag}\.py", out)
            if m:
                delta = float(m.group(1))
                se = float(m.group(2))
                unit = -delta / amt
                unit_se = se / amt
                print(f"  {item:16s}: {unit:+.5f} ± {unit_se:.5f} s/unit  (from +{amt}: {delta:+.2f} ± {se:.2f}s)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parse_order_arg(spec: str) -> Tuple[Tuple[str, int], ...]:
    out = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        parts = tok.replace(":", " ").replace("=", " ").split()
        out.append((parts[0].lower(), int(parts[1])))
    return tuple(out)


def main() -> None:
    p = argparse.ArgumentParser(description="Physics-based Pareto-DP unlock-order optimizer (Start -> Megafarm 1).")
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("eval", help="Evaluate baseline (or custom --order) stretch-by-stretch.")
    pe.add_argument("--order", type=str, default="", help="Comma-separated unlock list, e.g. 'plant 1,expand 1,...'")
    pe.add_argument("--beam", type=int, default=12)

    ps = sub.add_parser("search", help="Run exact layered topological Pareto-DP over the early-game unlock DAG.")
    ps.add_argument("--allow-defer", action="store_true", help="Allow skipping optional unlocks before MF1 (charged post-MF1 penalties).")
    ps.add_argument("--beam", type=int, default=6, help="Max Pareto states kept per unlock subset.")
    ps.add_argument("--layer-beam", type=int, default=5000, help="Max unlock subsets kept per topological layer.")
    ps.add_argument("--top", type=int, default=10, help="Number of structurally diverse top orders to report.")
    ps.add_argument("--min-diff", type=int, default=3, help="Min Kendall-tau inversion distance between reported orders.")
    ps.add_argument("--detail", action="store_true", help="Print stretch-by-stretch table for the #1 DP order.")
    ps.add_argument("--json", type=str, default="", help="Optional path to save top orders as JSON.")

    pn = sub.add_parser("sensitivity", help="Single-upgrade shifts, deferrals, and pairwise coupled-bundle synergy scan.")

    pc = sub.add_parser("sim-calibrate", help="Run tfwr_sim.rs --until megafarm=1 and compare model residuals.")
    pc.add_argument("--script", type=str, default="run_reset.py")
    pc.add_argument("--seed", type=int, default=1000)
    pc.add_argument("--seeds", type=int, default=64)

    pp = sub.add_parser("sim-prices", help="Measure live GIVE_AT shadow prices at Megafarm 1.")
    pp.add_argument("--script", type=str, default="run_reset.py")
    pp.add_argument("--seed", type=int, default=3000)
    pp.add_argument("--seeds", type=int, default=128)

    args = p.parse_args()

    if args.cmd == "eval":
        order = _parse_order_arg(args.order) if args.order else BASELINE_ORDER
        res = evaluate_order(order, beam=args.beam)
        if res is None:
            print("Invalid or infeasible unlock order.", file=sys.stderr)
            sys.exit(1)
        audit = BASELINE_AUDIT_64 if not args.order else None
        print_eval_table(res[0], res[1], audit=audit)

    elif args.cmd == "search":
        base_res = evaluate_order(BASELINE_ORDER, allow_defer=args.allow_defer, beam=12)
        assert base_res is not None
        base_st, base_u = base_res
        base_j = base_st.mf1_score(base_u, allow_defer=args.allow_defer)

        print(
            f"Running global Pareto-DP (allow_defer={args.allow_defer}, "
            f"beam={args.beam}, layer_beam={args.layer_beam})...",
            file=sys.stderr,
        )
        diverse, stats = global_pareto_dp(
            allow_defer=args.allow_defer,
            beam_per_state=args.beam,
            layer_beam=args.layer_beam,
            top_k=args.top,
            min_order_diff=args.min_diff,
        )
        print(
            f"\nDP finished in {stats['elapsed_s']:.2f}s: "
            f"{int(stats['states_visited']):,} unlock states expanded, "
            f"{int(stats['transitions']):,} transitions, "
            f"{int(stats['terminal_count']):,} MF1 terminals."
        )
        print(
            f"Baseline order (same physics model): T_MF1 = {base_st.t:.2f}s, "
            f"J_eff = {base_j:.2f}s  "
            f"(wat={base_st.water:.1f}, car={base_st.carrot:.0f}, wood={base_st.wood:.0f}, pwr={base_st.power:.0f})\n"
        )
        print(f"=== Top {len(diverse)} Structurally Diverse Orders ===")
        for rank, (sc, st, uf) in enumerate(diverse, 1):
            dj = sc - base_j
            dt = st.t - base_st.t
            diff_notes = describe_order_diff(BASELINE_ORDER, st.order)
            print(
                f"#{rank:2d}  J_eff={sc:6.2f}s ({dj:+6.2f}s)  T_MF1={st.t:6.2f}s ({dt:+6.2f}s)  "
                f"[wat={st.water:4.1f}, car={st.carrot:3.0f}, wood={st.wood:4.0f}, pwr={st.power:3.0f}]"
            )
            print("     order: " + " -> ".join(f"{n}{l}" for n, l in st.order))
            if diff_notes:
                print("     diff:  " + "; ".join(diff_notes))
            else:
                print("     diff:  (matches baseline order)")

        if args.detail and diverse:
            print("\n=== Stretch-by-Stretch Detail for #1 DP Order ===")
            print_eval_table(diverse[0][1], diverse[0][2], allow_defer=args.allow_defer)

        if args.json:
            payload = {
                "stats": stats,
                "baseline": {"t_mf1": base_st.t, "j_eff": base_j, "order": list(BASELINE_ORDER)},
                "top": [
                    {
                        "rank": r,
                        "j_eff": sc,
                        "delta_j": sc - base_j,
                        "t_mf1": st.t,
                        "delta_t": st.t - base_st.t,
                        "order": list(st.order),
                        "modes": list(st.modes),
                        "times": list(st.times),
                        "diff": describe_order_diff(BASELINE_ORDER, st.order),
                    }
                    for r, (sc, st, _u) in enumerate(diverse, 1)
                ],
            }
            Path(args.json).write_text(json.dumps(payload, indent=2))
            print(f"\nSaved JSON report to {args.json}")

    elif args.cmd == "sensitivity":
        run_sensitivity()

    elif args.cmd == "sim-calibrate":
        cmd_sim_calibrate(args)

    elif args.cmd == "sim-prices":
        cmd_sim_prices(args)


if __name__ == "__main__":
    main()
