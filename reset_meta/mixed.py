"""Mixed & Polyculture farm meta-generator (hay, wood, carrots, pre-cactus weird substance).

Demonstrates staged specialization and data-structure lowering:
  1. Single crop-tending spec (`_emit_crop_tend`) specialized at compile time into:
       - `tg`, `tt`, `tb`, `tc` (zero-arg specialized functions for `TF` dispatch table)
       - Inlined `(Tree, Grass)` and `(Carrot, Grass)` checker pairs for 1d `n=4/6`
         (`ev_first` True/False emitted from one macro, eliminating 4x duplication)
  2. Unrolled column loops for `n == 3` (3-column torus) and `n == 4 / 6` (2-color checkerboard).
  3. Wave-JIT mid-pass unlock advancement (`_emit_wave_jit_1d`) unified across `mixed_job`.
  4. Flat 1D-array companion graph (`wt[idx]`, `req[idx]`, `reqc[idx]`) + shared companion
     claim/reroll macro (`_emit_ham_companion_claim`) in `mixed_ham`.
  5. Closest-corner 2D block partitioning (`grid_block_bounds`) + 16-drone Carrot Wave-JIT
     in `mixed_blk`.
"""

from __future__ import annotations

from .ir import (
    Emitter,
    cache_enums,
    goal_check,
    grid_block_bounds,
    spin_wait,
    unpack_goal,
)


# ---------------------------------------------------------------------------
# Specialized Cell-Tending Macros
# ---------------------------------------------------------------------------

def _emit_crop_tend_inline(
    e: Emitter,
    crop: str,
    cached: bool = True,
    water_tree: bool = True,
) -> None:
    """Primitive `@specialize`: emit inlined cell-tending body for one fixed crop type."""
    e_grass = "e_grass" if cached else "Entities.Grass"
    e_tree = "e_tree" if cached else "Entities.Tree"
    e_bush = "e_bush" if cached else "Entities.Bush"
    e_car = "e_car" if cached else "Entities.Carrot"
    g_soil = "g_soil" if cached else "Grounds.Soil"
    pend = "pend" if cached else "PEND"
    i_wood = "i_wood" if cached else "Items.Wood"
    i_car = "i_car" if cached else "Items.Carrot"
    i_wat = "i_wat" if cached else "Items.Water"
    wt_lo = "wt_lo" if cached else "WT_LO"
    yc_t = "yc_t" if cached else "YC[Entities.Tree]"
    yc_b = "yc_b" if cached else "YC[Entities.Bush]"
    yc_c = "yc_c" if cached else "YC[Entities.Carrot]"

    with e.primitive("vm_lowering", "specialize_crop_tend", f"{crop} (cached={cached})"):
        e.line("e = get_entity_type()")
        if crop == "Grass":
            with e.if_(f"e == {e_grass}"):
                with e.if_("can_harvest()"):
                    e.line("harvest()")
            with e.elif_("e != None"):
                with e.if_("can_harvest()"):
                    e.line("harvest()")
                    with e.if_(f"get_ground_type() == {g_soil}"):
                        e.line("till()")
            with e.elif_(f"get_ground_type() == {g_soil}"):
                e.line("till()")
        elif crop == "Tree":
            with e.if_("e != None"):
                with e.if_(f"e == {e_grass} or can_harvest()"):
                    e.line("harvest()")
                    with e.if_(f"plant({e_tree})"):
                        e.line(f"{pend}[{i_wood}] += {yc_t}")
                        if water_tree:
                            with e.if_(f"get_water() < {wt_lo} and num_items({i_wat}) >= 1"):
                                e.line(f"use_item({i_wat})")
            with e.elif_(f"plant({e_tree})"):
                e.line(f"{pend}[{i_wood}] += {yc_t}")
                if water_tree:
                    with e.if_(f"get_water() < {wt_lo} and num_items({i_wat}) >= 1"):
                        e.line(f"use_item({i_wat})")
        elif crop == "Carrot":
            with e.if_("e != None"):
                with e.if_(f"e == {e_grass} or can_harvest()"):
                    e.line("harvest()")
                    with e.if_(f"get_ground_type() != {g_soil}"):
                        e.line("till()")
                    with e.if_(f"plant({e_car})"):
                        e.line(f"{pend}[{i_car}] += {yc_c}")
            with e.else_():
                with e.if_(f"get_ground_type() != {g_soil}"):
                    e.line("till()")
                with e.if_(f"plant({e_car})"):
                    e.line(f"{pend}[{i_car}] += {yc_c}")
        elif crop == "Bush":
            with e.if_("e != None"):
                with e.if_(f"e == {e_grass} or can_harvest()"):
                    e.line("harvest()")
                    with e.if_(f"plant({e_bush})"):
                        e.line(f"{pend}[{i_wood}] += {yc_b}")
            with e.elif_(f"plant({e_bush})"):
                e.line(f"{pend}[{i_wood}] += {yc_b}")


def _emit_checker_pair_col(e: Emitter, primary: str) -> None:
    """Emit alternating `(primary, Grass)` column loop for 1-drone `n == 4 or 6`."""
    with e.for_("_k", "range(n // 2)"):
        with e.if_("ev_first"):
            _emit_crop_tend_inline(e, primary, cached=True)
            e.line("move(North)")
            _emit_crop_tend_inline(e, "Grass", cached=True)
        with e.else_():
            _emit_crop_tend_inline(e, "Grass", cached=True)
            e.line("move(North)")
            _emit_crop_tend_inline(e, primary, cached=True)
        with e.if_("_k < n // 2 - 1"):
            e.line("move(North)")


def _emit_pick_ce_co(e: Emitter, cached: bool = True, bind_tf: bool = True) -> None:
    """Emit dual-crop checkerboard target selection from `choose3()`."""
    eg = "e_grass" if cached else "Entities.Grass"
    et = "e_tree" if cached else "Entities.Tree"
    eb = "e_bush" if cached else "Entities.Bush"
    e.line("p = choose3()")
    e.line("ce = p[0]")
    e.line("co = p[1]")
    with e.if_("ce == co and plant_on"):
        with e.if_(f"ce == {eg} and FL[2]"):
            e.line(f"ce = {et}")
        with e.elif_(f"ce == {eg}"):
            e.line(f"co = {eb}")
        with e.else_():
            e.line(f"co = {eg}")
    if bind_tf:
        e.line("fe = TF[ce]")
        e.line("fo = TF[co]")


def _emit_wave_jit_1d(e: Emitter, reselect: bool) -> None:
    """Primitive: Wave-JIT unlock advancement inside 1-drone `n=4/6` loop without returning."""
    with e.primitive("domain_policy", "wave_jit_advance", f"1d_reselect={reselect}"):
        with e.if_("pi1 < 0"):
            e.line("return 0")
        with e.while_("pi1 < len(P_PLAN)"):
            e.line("u0 = P_PLAN[pi1][0]")
            with e.if_("num_unlocked(u0) >= P_PLAN[pi1][1]"):
                e.line("pi1 += 1")
                e.line("continue")
            with e.if_("lacking(u0) == None"):
                e.line("buy(u0)")
                e.line("pi1 += 1")
                e.line("continue")
            e.line("break")
        with e.if_("pi1 >= len(P_PLAN) or get_world_size() != n"):
            e.line("return 0")
        with e.if_("num_unlocked(Unlocks.Sunflowers) > 0 and num_items(Items.Power) < PM_LO"):
            e.line("return 0")
        e.line("it0 = lacking(P_PLAN[pi1][0])")
        with e.if_("it0 != i_hay and it0 != i_wood and it0 != i_car"):
            e.line("return 0")
        e.line("NEED = set_need(P_PLAN, pi1)")
        e.line("goal = NEED[2]")
        e.line("need_vars()")
        e.line("lt = lvl_mult(Unlocks.Trees)")
        e.line("lc = lvl_mult(Unlocks.Carrots)")
        e.line("yc_t = 5 * lt * 2")
        e.line("yc_b = lt * 2")
        e.line("yc_c = lc * 2")
        e.line("YC[e_tree] = yc_t")
        e.line("YC[e_bush] = yc_b")
        e.line("YC[e_car] = yc_c")
        unpack_goal(e, "goal")
        if reselect:
            e.line("pend[i_hay] = 0")
            e.line("pend[i_wood] = 0")
            e.line("pend[i_car] = 0")
            _emit_pick_ce_co(e, cached=True, bind_tf=True)


def _emit_ham_companion_claim(e: Emitter, is_grass: bool) -> None:
    """Primitive: flat-array 1D companion claim + bounded reroll inside `mixed_ham`."""
    with e.primitive("domain_policy", "flat_companion_claim", "grass" if is_grass else "crop"):
        with e.for_("_r", "range(mx)"):
            e.line("comp = get_companion()")
            with e.if_("comp == None"):
                e.line("break")
            e.line("cc = comp[0]")
            e.line("cp = comp[1]")
            e.line("cx = cp[0]")
            e.line("cy = cp[1]")
            with e.if_("cx >= c0_col and cx < c1_col"):
                e.line("ci = cx + cy * n")
                with e.if_(
                    "ci != idx and (wt[ci] == None or wt[ci] == cc) "
                    "and (cc != Entities.Tree or (ce != Entities.Tree and not m4) or (cx + cy) % 2 == 0)"
                ):
                    e.line("wt[ci] = cc")
                    e.line("req[idx] = ci")
                    e.line("reqc[idx] = cc")
                    e.line("break")
            with e.elif_("(cc == ce and (cx + cy) % 2 == 0) or (cc == co and (cx + cy) % 2 == 1)"):
                e.line("break")
            with e.if_("_r < mx - 1"):
                if is_grass:
                    e.line("plant(Entities.Grass)")
                else:
                    e.line("harvest()")
                    with e.if_("not plant(c)"):
                        e.line("break")


def _emit_unrolled_col_calls(e: Emitter, count: int) -> None:
    """Primitive `@unroll`: unrolled `fa(); move(North); fb(); ...` column pass."""
    with e.primitive("vm_lowering", "unroll_col_calls", f"n={count}"):
        for k in range(count):
            e.line("fa()" if k % 2 == 0 else "fb()")
            if k < count - 1:
                e.line("move(North)")


# ---------------------------------------------------------------------------
# Subsystem Emitter Entrypoint
# ---------------------------------------------------------------------------

def emit_mixed(e: Emitter) -> None:
    with e.subsystem("mixed"):
        e.section("mixed & polyculture farm (hay, wood, carrots, pre-cactus weird substance)")
        e.raw("""
        NEED = ({}, {})
        POLY = False
        PEND = {Items.Hay: 0, Items.Wood: 0, Items.Carrot: 0, Items.Weird_Substance: 0}
        SUN = {}


        def yield_of(e):
        	f = 1
        	if POLY:
        		f = 5 * 2 ** num_unlocked(Unlocks.Polyculture) * 0.6
        	if e == Entities.Tree:
        		return 5 * lvl_mult(Unlocks.Trees) * f
        	if e == Entities.Bush:
        		return lvl_mult(Unlocks.Trees) * f
        	if e == Entities.Carrot:
        		return lvl_mult(Unlocks.Carrots) * f
        	return 0


        def item_of(e):
        	if e == Entities.Carrot:
        		return Items.Carrot
        	if e == Entities.Grass:
        		return Items.Hay
        	return Items.Wood
        """)
        e.blank()

        with e.primitive("vm_lowering", "dead_flag_fold", f"SUN_STRIP={e.config.sun_strip}"):
            if e.config.sun_strip:
                e.raw("""
                def sun_max():
                	m = 0
                	for k in SUN:
                		if SUN[k] > m:
                			m = SUN[k]
                	return m


                def sun_cell():
                	pos = (get_pos_x(), get_pos_y())
                	e = get_entity_type()
                	if e == Entities.Sunflower and pos in SUN:
                		if not can_harvest() or SUN[pos] < sun_max() or len(SUN) < 10:
                			return
                		harvest()
                	elif e != None:
                		harvest()
                	soil()
                	if plant(Entities.Sunflower):
                		SUN[pos] = measure()
                	elif pos in SUN:
                		SUN.pop(pos)
                """)
                e.blank()

        with e.def_("mixed_cell", "strip, weird, c"):
            if e.config.sun_strip:
                with e.if_("strip and get_pos_x() < 2"):
                    e.line("sun_cell()")
                    e.line("return")
            e.raw("""
            if POLY:
            	tend_mixed(c)
            else:
            	tend_plain(c)
            if weird and (get_pos_x() + 2 * get_pos_y()) % 5 == 0:
            	if num_items(Items.Weird_Substance) >= 1:
            		use_item(Items.Weird_Substance)
            	elif num_items(Items.Fertilizer) >= 1:
            		use_item(Items.Fertilizer)
            """)
        e.blank()

        e.raw("""
        def tend_plain(c):
        	e = get_entity_type()
        	if e == Entities.Grass:
        		if c == Entities.Grass:
        			if can_harvest():
        				harvest()
        			if get_ground_type() == Grounds.Soil:
        				till()
        			return
        		harvest()
        	elif e != None:
        		if not can_harvest():
        			return
        		harvest()
        	if c == Entities.Grass:
        		if get_ground_type() == Grounds.Soil:
        			till()
        		return
        	if c == Entities.Carrot:
        		if get_ground_type() != Grounds.Soil:
        			till()
        	if plant(c):
        		PEND[item_of(c)] += yield_of(c)
        		if (c == Entities.Tree or c == Entities.Carrot) and get_water() < WT_LO and num_items(Items.Water) >= 1:
        			use_item(Items.Water)


        WT_LO = 0.12
        LPS = None
        LP_PW = 40
        WM_LO = 0.25
        RR_N = 2
        RR_FEW = 1
        RR_FEW_D = 4
        WANT = {}
        REQ = {}
        COLS = [0, 0]


        def tend_mixed(cdef):
        	e = get_entity_type()
        	pos = (get_pos_x(), get_pos_y())
        	if e != None and e != Entities.Grass and not can_harvest():
        		if pos not in WANT or WANT[pos][0] == e:
        			return
        	if e != None:
        		harvest()
        	if pos in REQ:
        		c = REQ.pop(pos)
        		if c in WANT and WANT[c][1] == pos:
        			WANT.pop(c)
        	if pos in WANT:
        		c = WANT[pos][0]
        	else:
        		c = cdef
        	if c == Entities.Grass:
        		if get_ground_type() == Grounds.Soil:
        			plant(Entities.Grass)
        	else:
        		if c == Entities.Carrot:
        			soil()
        		if not plant(c):
        			return
        		PEND[item_of(c)] += yield_of(c)
        		if pos not in WANT and get_water() < WM_LO and num_items(Items.Water) >= 1:
        			use_item(Items.Water)
        	if POLY and pos not in WANT:
        		k = RR_N
        		if max_drones() <= RR_FEW_D:
        			k = RR_FEW
        		for r in range(k):
        			comp = get_companion()
        			if comp == None:
        				return
        			cp = comp[1]
        			ok = cp[0] >= COLS[0] and cp[0] < COLS[1] and cp != pos
        			if ok and PW_C1[0] > 0:
        				n = get_world_size()
        				tc = cp[0] * n + cp[1]
        				if cp[0] % 2 == 1:
        					tc = cp[0] * n + n - 1 - cp[1]
        				ok = tc >= PW_C0[0] and tc < PW_C1[0]
        			if ok:
        				WANT[cp] = (comp[0], pos)
        				REQ[pos] = cp
        				return
        			if r == k - 1:
        				return
        			harvest()
        			if c != Entities.Grass or get_ground_type() == Grounds.Soil:
        				if not plant(c):
        					return


        def tend_fm(pos, cdef):
        	e = get_entity_type()
        	w = pos in WANT
        	if e != None and e != Entities.Grass and not can_harvest():
        		if not w or WANT[pos][0] == e:
        			return
        	if e != None:
        		harvest()
        	if pos in REQ:
        		c = REQ.pop(pos)
        		if c in WANT and WANT[c][1] == pos:
        			WANT.pop(c)
        	if w:
        		c = WANT[pos][0]
        	else:
        		c = cdef
        	if c == Entities.Grass:
        		if get_ground_type() == Grounds.Soil:
        			plant(Entities.Grass)
        	else:
        		if c == Entities.Carrot:
        			if get_ground_type() != Grounds.Soil:
        				till()
        		if not plant(c):
        			return
        		PEND[IT[c]] += YLD[c]
        		if not w and get_water() < WM_LO and num_items(Items.Water) >= 1:
        			use_item(Items.Water)
        	if w:
        		if c == F_CE or c == F_CO:
        			comp = get_companion()
        			if comp != None:
        				cp = comp[1]
        				if cp[0] >= COLS[0] and cp[0] < COLS[1] and cp != pos and not (cp in WANT):
        					if comp[0] != Entities.Tree or F_CE != Entities.Tree or (cp[0] + cp[1]) % 2 == 0:
        						WANT[cp] = (comp[0], pos)
        						REQ[pos] = cp
        		return
        	k = RRK[0]
        	for r in range(k):
        		comp = get_companion()
        		if comp == None:
        			return
        		cp = comp[1]
        		if cp[0] >= COLS[0] and cp[0] < COLS[1] and cp != pos:
        			if comp[0] != Entities.Tree or F_CE != Entities.Tree or (cp[0] + cp[1]) % 2 == 0:
        				WANT[cp] = (comp[0], pos)
        				REQ[pos] = cp
        				return
        		if r == k - 1 or (c == Entities.Grass and get_ground_type() != Grounds.Soil):
        			return
        		harvest()
        		if c != Entities.Grass or get_ground_type() == Grounds.Soil:
        			if not plant(c):
        				return
        """)
        e.blank()

        # mixed_blk: 2D square-block polyculture + 16d Carrot Wave-JIT
        with e.def_("mixed_blk", "i, d, n, w, lp, goal"):
            grid_block_bounds(e, "d", "by")
            e.raw("""
            bw = x1 - x0
            bh = y1 - y0
            px = []
            py = []
            if bh % 2 == 0 and bw >= 2:
            	for y in range(y0, y1):
            		px.append(x0)
            		py.append(y)
            	for r in range(y1 - 1, y0 - 1, -1):
            		if (y1 - 1 - r) % 2 == 0:
            			for x in range(x0 + 1, x1):
            				px.append(x)
            				py.append(r)
            		else:
            			for x in range(x1 - 1, x0, -1):
            				px.append(x)
            				py.append(r)
            else:
            	for x in range(x0, x1):
            		if (x - x0) % 2 == 0:
            			for y in range(y0, y1):
            				px.append(x)
            				py.append(y)
            		else:
            			for y in range(y1 - 1, y0 - 1, -1):
            				px.append(x)
            				py.append(y)
            N = len(px)
            steps = []
            for t in range(N):
            	u = (t + 1) % N
            	dx = px[u] - px[t]
            	dy = py[u] - py[t]
            	mv = None
            	if dx == 1 and dy == 0:
            		mv = East
            	elif dx == -1 and dy == 0:
            		mv = West
            	elif dy == 1 and dx == 0:
            		mv = North
            	elif dy == -1 and dx == 0:
            		mv = South
            	steps.append(((px[t], py[t]), (px[t] + py[t]) % 2, mv, px[u], py[u]))
            """)
            unpack_goal(e, "goal")
            cache_enums(e, [
                ("e_grass", "Entities.Grass"),
                ("e_car", "Entities.Carrot"),
                ("e_tree", "Entities.Tree"),
                ("g_soil", "Grounds.Soil"),
                ("i_wat", "Items.Water"),
                ("i_pw", "Items.Power"),
            ])
            e.line("rrk = RRK[0]")
            e.raw("""
            if lp and gn == 1 and g0 == Items.Carrot:
            	e_bush = Entities.Bush
            	c_x = []
            	c_y = []
            	for t in range(N):
            		if (px[t] + py[t]) % 2 == 0:
            			c_x.append(px[t])
            			c_y.append(py[t])
            	nc = len(c_x)
            	while num_items(g0) < v0 and num_items(i_pw) >= LP_PW:
            		if num_items(Items.Wood) < FL4_40 or num_items(Items.Hay) < FL5_40:
            			break
            		for ci_k in range(nc):
            			if num_items(g0) >= v0:
            				return (0, True)
            			rx = c_x[ci_k]
            			ry = c_y[ci_k]
            			go_n(rx, ry, n)
            			e = get_entity_type()
            			if e == e_car:
            				if can_harvest():
            					harvest()
            					if num_items(g0) >= v0:
            						return (0, True)
            				else:
            					continue
            			elif e != None and e != e_grass:
            				harvest()
            			if get_ground_type() != g_soil:
            				till()
            			if plant(e_car):
            				wv = get_water()
            				if n == 12 and wv < 0.5 and num_items(i_wat) >= 80:
            					use_item(i_wat, 2 - wv // 0.25)
            				elif (wv < 0.25 and num_items(i_wat) >= 1) or (wv < 0.65 and num_items(i_wat) >= 45):
            					use_item(i_wat)
            				for _r in range(5):
            					comp = get_companion()
            					if comp == None:
            						break
            					if (comp[1][0] + comp[1][1]) % 2 == 1:
            						break
            					if _r < 4:
            						harvest()
            						if not plant(e_car):
            							break
            		for ci_k in range(nc):
            			if num_items(g0) >= v0:
            				return (0, True)
            			rx = c_x[ci_k]
            			ry = c_y[ci_k]
            			go_n(rx, ry, n)
            			e = get_entity_type()
            			if e == e_car:
            				comp = get_companion()
            				if comp != None:
            					cc = comp[0]
            					cp = comp[1]
            					cx = cp[0]
            					cy = cp[1]
            					dx = (cx - rx) % n
            					if dx > n // 2:
            						dx -= n
            					dy = (cy - ry) % n
            					if dy > n // 2:
            						dy -= n
            					for _s in range(abs(dx)):
            						if dx > 0:
            							move(East)
            						else:
            							move(West)
            					for _s in range(abs(dy)):
            						if dy > 0:
            							move(North)
            						else:
            							move(South)
            					e2 = get_entity_type()
            					if e2 != cc and e2 != e_car:
            						if e2 != None and e2 != e_grass:
            							harvest()
            						if cc == e_grass:
            							if get_ground_type() == g_soil:
            								plant(e_grass)
            						else:
            							if cc == e_car and get_ground_type() != g_soil:
            								till()
            							plant(cc)
            					for _s in range(abs(dx)):
            						if dx > 0:
            							move(West)
            						else:
            							move(East)
            					for _s in range(abs(dy)):
            						if dy > 0:
            							move(South)
            						else:
            							move(North)
            				while not can_harvest():
            					if num_items(g0) >= v0:
            						return (0, True)
            				harvest()
            				if num_items(g0) >= v0:
            					return (0, True)
            	if num_items(g0) >= v0 or num_items(i_pw) < LP_PW:
            		return (0, True)
            sx = get_pos_x()
            sy = get_pos_y()
            bi = 0
            bd = 999
            for _t in range(N):
            	_dx = (px[_t] - sx) % w
            	if _dx > w - _dx:
            		_dx = w - _dx
            	_dy = (py[_t] - sy) % n
            	if _dy > n - _dy:
            		_dy = n - _dy
            	if _dx + _dy < bd:
            		bd = _dx + _dy
            		bi = _t
            if bi > 0:
            	steps = steps[bi:] + steps[:bi]
            go_n(steps[0][0][0], steps[0][0][1], n)
            j = 0
            while True:
            	if lp and j > 0:
            		if gn == 1:
            			if num_items(g0) >= v0 or num_items(i_pw) < LP_PW:
            				return (0, True)
            		else:
            			done = True
            			for q in range(gn):
            				if num_items(gi[q]) < gv[q]:
            					done = False
            			if done or num_items(i_pw) < LP_PW:
            				return (0, True)
            	PEND[Items.Hay] = 0
            	PEND[Items.Wood] = 0
            	PEND[Items.Carrot] = 0
            	p3 = choose3()
            	ce = p3[0]
            	co = p3[1]
            	cs = [ce, co]
            	for st in steps:
            		if lp and gn == 1 and num_items(g0) >= v0:
            			return (0, True)
            		pos = st[0]
            		e = get_entity_type()
            		if (pos in WANT and e == WANT[pos][0] and e != e_grass and e != ce and e != co) or (e != None and e != e_grass and not can_harvest()):
            			mv = st[2]
            			if mv != None:
            				move(mv)
            			else:
            				go_n(st[3], st[4], n)
            			continue
            		if e != None:
            			harvest()
            			if lp and gn == 1 and num_items(g0) >= v0:
            				return (0, True)
            		if pos in REQ:
            			rc = REQ.pop(pos)
            			if rc in WANT and WANT[rc][1] == pos:
            				WANT.pop(rc)
            		w_in = pos in WANT
            		if w_in:
            			c = WANT[pos][0]
            		else:
            			c = cs[st[1]]
            		pl = True
            		if c == e_grass:
            			if get_ground_type() == g_soil:
            				plant(e_grass)
            		else:
            			if c == e_car and get_ground_type() != g_soil:
            				till()
            			if not plant(c):
            				pl = False
            			else:
            				PEND[IT[c]] += YLD[c]
            				if not w_in and get_water() < WM_LO and num_items(i_wat) >= 1:
            					use_item(i_wat)
            		if pl:
            			if w_in:
            				if c == ce or c == co:
            					comp = get_companion()
            					if comp != None:
            						cp = comp[1]
            						cx = cp[0]
            						cy = cp[1]
            						if cx >= x0 and cx < x1 and cy >= y0 and cy < y1 and cp != pos and not (cp in WANT):
            							if comp[0] != e_tree or ce != e_tree or (cx + cy) % 2 == 0:
            								WANT[cp] = (comp[0], pos)
            								REQ[pos] = cp
            			else:
            				for r2 in range(rrk):
            					comp = get_companion()
            					if comp == None:
            						break
            					cp = comp[1]
            					cx = cp[0]
            					cy = cp[1]
            					if cx >= x0 and cx < x1 and cy >= y0 and cy < y1 and cp != pos:
            						if comp[0] != e_tree or ce != e_tree or (cx + cy) % 2 == 0:
            							WANT[cp] = (comp[0], pos)
            							REQ[pos] = cp
            							break
            					if r2 == rrk - 1 or (c == e_grass and get_ground_type() != g_soil):
            						break
            					harvest()
            					if c != e_grass or get_ground_type() == g_soil:
            						if not plant(c):
            							break
            		mv = st[2]
            		if mv != None:
            			move(mv)
            		else:
            			go_n(st[3], st[4], n)
            	j += 1
            	if not lp:
            		return (0, True)
            """)
        e.blank()

        e.raw("""
        YLD = {}
        RRK = [1]
        F_CE = None
        F_CO = None
        P_PLAN = None
        """)
        e.blank()

        # mixed_job: dispatches block poly, Hamiltonian strip, unrolled 1d n=3, unrolled 1d n=4/6, fallback
        with e.def_("mixed_job", "i, d, need, flags"):
            e.raw("""
            global NEED
            global POLY
            global F_CE
            global F_CO
            NEED = need
            POLY = num_unlocked(Unlocks.Polyculture) > 0
            n = get_world_size()
            w = width()
            if POLY and not flags[0] and not flags[1] and (d >= 16 or (d == 4 and n == 8 and len(NEED) > 2 and len(NEED[2]) == 1 and Items.Carrot in NEED[2])):
            	for k in PEND:
            		PEND[k] = 0
            	for ct in [Entities.Carrot, Entities.Tree, Entities.Bush, Entities.Grass]:
            		YLD[ct] = yield_of(ct)
            	RRK[0] = RR_N
            	if max_drones() <= RR_FEW_D:
            		RRK[0] = RR_FEW
            	need_vars()
            	lp = len(NEED) > 2
            	goal = NEED[0]
            	if lp:
            		goal = NEED[2]
            	return mixed_blk(i, d, n, w, lp, goal)
            cols = my_cols(i, d)
            COLS[0] = cols[0]
            COLS[1] = cols[0] + len(cols)
            if flags[0]:
            	COLS[0] = 2
            strip = flags[0]
            weird = flags[1]
            for k in PEND:
            	PEND[k] = 0
            if w * n == 1:
            	goal = 0
            	if Items.Hay in NEED[0]:
            		goal = NEED[0][Items.Hay]
            	if num_items(Items.Hay) >= goal:
            		goal = num_items(Items.Hay) + 1
            	while num_items(Items.Hay) < goal:
            		if can_harvest():
            			harvest()
            	return 0
            if POLY or d > 1 or strip or weird:
            	cl = my_cols(i, d)
            	m = len(cl)
            	lp = d >= 2 and len(NEED) > 2
            	fm = POLY and not strip and not weird and PW_C1[0] == 0
            	if fm:
            		for ct in [Entities.Carrot, Entities.Tree, Entities.Bush, Entities.Grass]:
            			YLD[ct] = yield_of(ct)
            		RRK[0] = RR_N
            		if max_drones() <= RR_FEW_D:
            			RRK[0] = RR_FEW
            	k = 0
            	if lp and len(flags) > 2 and flags[2] != None and len(flags[2]) == d and flags[2][i][1] == POLY:
            		k = flags[2][i][0]
            	goal = NEED[0]
            	if lp:
            		goal = NEED[2]
            	need_vars()
            	j = 0
            	if m > 1 and m < w and n % 2 == 0 and HAM:
            		pi = -1
            		if lp and len(flags) > 3 and (fm or (not strip and not weird)):
            			pi = flags[3]
            		return mixed_ham(cl, m, n, k, lp, goal, strip, weird, fm, pi)
            	while True:
            		if lp and j > 0:
            			done = True
            			for it in goal:
            				if num_items(it) < goal[it]:
            					done = False
            			if done or (k == 0 and num_items(Items.Power) < LP_PW):
            				return (k, POLY)
            			if k == 0:
            				for it in PEND:
            					PEND[it] = 0
            		x = cl[k]
            		go(x, 0)
            		p3 = choose3()
            		ce = p3[0]
            		co = p3[1]
            		if ce == co and not POLY and num_unlocked(Unlocks.Plant) > 0:
            			if ce == Entities.Grass and FL[2]:
            				ce = Entities.Tree
            			elif ce == Entities.Grass:
            				co = Entities.Bush
            			else:
            				co = Entities.Grass
            		if x % 2 == 0:
            			cs = [ce, co]
            		else:
            			cs = [co, ce]
            		if fm:
            			F_CE = ce
            			F_CO = co
            			for y in range(n):
            				tend_fm((x, y), cs[y % 2])
            				move(North)
            		else:
            			for y in range(n):
            				mixed_cell(strip, weird, cs[y % 2])
            				move(North)
            		k = (k + 1) % m
            		j += 1
            		if not lp and k == 0:
            			return (k, POLY)
            small = w * n <= 3
            lt = lvl_mult(Unlocks.Trees)
            lc = lvl_mult(Unlocks.Carrots)
            YC[Entities.Tree] = 5 * lt * 2
            YC[Entities.Bush] = lt * 2
            YC[Entities.Carrot] = lc * 2
            plant_on = num_unlocked(Unlocks.Plant) > 0
            need_vars()
            goal = NEED[0]
            if len(NEED) > 2:
            	goal = NEED[2]
            """)
            unpack_goal(e, "goal", init_g1=True)
            e.line("x = get_pos_x()")
            e.line("y = get_pos_y()")
            with e.if_("not small"):
                e.line("move(East)")
                e.line("x = (x + 1) % w")

            # Unrolled 1-drone 3x3 torus fast path
            with e.if_("n == 3 and not small"):
                with e.while_("True"):
                    e.raw("""
                    p = choose3()
                    ce = p[0]
                    co = p[1]
                    if ce == co and plant_on:
                    	if ce == Entities.Grass:
                    		co = Entities.Bush
                    		if FL[2]:
                    			ce = Entities.Tree
                    			co = Entities.Grass
                    	else:
                    		co = Entities.Grass
                    cl = [ce, co, third(ce, co)]
                    fs = [TF[cl[0]], TF[cl[1]], TF[cl[2]]]
                    fa = fs[y]
                    fb = fs[(y + 1) % 3]
                    fc = fs[(y + 2) % 3]
                    """)
                    with e.primitive("vm_lowering", "unroll_3x3_torus", "3 cols"):
                        for col_fns in (("fa", "fb", "fc"), ("fc", "fa", "fb"), ("fb", "fc", "fa")):
                            e.line(f"{col_fns[0]}()")
                            e.line("move(North)")
                            e.line(f"{col_fns[1]}()")
                            e.line("move(North)")
                            e.line(f"{col_fns[2]}()")
                            goal_check(e, on_done=lambda: e.line("return 0"))
                            e.line("move(East)")
                    e.line("PEND[Items.Hay] = 0")
                    e.line("PEND[Items.Wood] = 0")
                    e.line("PEND[Items.Carrot] = 0")

            # Unrolled 1-drone 4x4 & 6x6 checkerboard fast path
            with e.if_("(n == 4 or n == 6) and w == n"):
                e.line("y0 = y % 2")
                e.line("pi1 = -1")
                with e.if_("len(flags) > 3"):
                    e.line("pi1 = flags[3]")
                cache_enums(e, [
                    ("e_grass", "Entities.Grass"),
                    ("e_tree", "Entities.Tree"),
                    ("e_bush", "Entities.Bush"),
                    ("e_car", "Entities.Carrot"),
                    ("g_soil", "Grounds.Soil"),
                    ("i_wood", "Items.Wood"),
                    ("i_car", "Items.Carrot"),
                    ("i_hay", "Items.Hay"),
                    ("i_wat", "Items.Water"),
                ])
                e.raw("""
                pend = PEND
                wt_lo = WT_LO
                yc_t = YC[e_tree]
                yc_b = YC[e_bush]
                yc_c = YC[e_car]
                """)
                with e.while_("True"):
                    _emit_pick_ce_co(e, cached=True, bind_tf=True)
                    with e.for_("i", "range(n)"):
                        with e.if_("i > 0"):
                            goal_check(e, dest_var="done")
                            with e.if_("done"):
                                _emit_wave_jit_1d(e, reselect=True)
                            e.line("move(East)")
                            e.line("x = (x + 1) % n")
                            with e.if_("i % 2 == 0 and not done"):
                                _emit_pick_ce_co(e, cached=True, bind_tf=True)
                        e.line("ev_first = (x + y0) % 2 == 0")
                        with e.if_("co == e_grass and (ce == e_tree or ce == e_car)"):
                            with e.if_("ce == e_tree"):
                                _emit_checker_pair_col(e, "Tree")
                            with e.else_():
                                _emit_checker_pair_col(e, "Carrot")
                        with e.else_():
                            with e.if_("ev_first"):
                                e.line("fa = fe")
                                e.line("fb = fo")
                            with e.else_():
                                e.line("fa = fo")
                                e.line("fb = fe")
                            with e.if_("n == 4"):
                                _emit_unrolled_col_calls(e, 4)
                            with e.else_():
                                _emit_unrolled_col_calls(e, 6)
                        e.line("y0 = 1 - y0")
                    goal_check(e, dest_var="done")
                    with e.if_("done"):
                        _emit_wave_jit_1d(e, reselect=False)
                    e.line("move(East)")
                    e.line("x = (x + 1) % n")
                    e.line("pend[i_hay] = 0")
                    e.line("pend[i_wood] = 0")
                    e.line("pend[i_car] = 0")

            # Fallback for small / non-standard grid sizes
            e.raw("""
            x0 = (get_pos_x() + 1) % w
            while True:
            	p = None
            	for i in range(w):
            		x = (x0 + i) % w
            		if i > 0:
            			done = True
            			for it in goal:
            				if num_items(it) < goal[it]:
            					done = False
            			if done:
            				return 0
            		px = get_pos_x()
            		if px != x:
            			if (px + 1) % w == x:
            				move(East)
            			else:
            				go_n(x, get_pos_y(), n)
            		if p == None or (n != 3 and i % 2 == 0):
            			p = choose3()
            		ce = p[0]
            		co = p[1]
            		if ce == co and plant_on:
            			if ce == Entities.Grass and FL[2] and n != 3:
            				ce = Entities.Tree
            			elif ce == Entities.Grass:
            				co = Entities.Bush
            				if FL[2]:
            					ce = Entities.Tree
            					co = Entities.Grass
            			else:
            				co = Entities.Grass
            		if x % 2 == 0:
            			cs = [ce, co]
            		else:
            			cs = [co, ce]
            		if small:
            			for k in range(n):
            				tend_wait(cs[get_pos_y() % 2])
            				move(North)
            		else:
            			for k in range(n - 1):
            				tend_fast(cs[get_pos_y() % 2])
            				move(North)
            			tend_fast(cs[get_pos_y() % 2])
            	done = True
            	for it in goal:
            		if num_items(it) < goal[it]:
            			done = False
            	if done:
            		return 0
            	for k in PEND:
            		PEND[k] = 0
            """)
        e.blank()

        # mixed_ham: closed 2D Hamiltonian strip + flat 1D array companion state
        with e.def_("mixed_ham", "cl, m, n, k, lp, goal, strip, weird, fm, pi"):
            with e.primitive("topology", "hamiltonian_strip", "2D closed strip + flat arrays"):
                e.raw("""
                c0 = cl[0]
                px = []
                py = []
                for y in range(n):
                	px.append(c0)
                	py.append(y)
                for r in range(n - 1, -1, -1):
                	if (n - 1 - r) % 2 == 0:
                		for x in range(c0 + 1, c0 + m):
                			px.append(x)
                			py.append(r)
                	else:
                		for x in range(c0 + m - 1, c0, -1):
                			px.append(x)
                			py.append(r)
                N = m * n
                ds = []
                idxs = []
                par = []
                for t in range(N):
                	idxs.append(px[t] + py[t] * n)
                	par.append((px[t] + py[t]) % 2)
                	u = (t + 1) % N
                	if px[u] > px[t]:
                		ds.append(East)
                	elif px[u] < px[t]:
                		ds.append(West)
                	elif py[u] > py[t]:
                		ds.append(North)
                	else:
                		ds.append(South)
                c0_col = COLS[0]
                c1_col = COLS[1]
                rrk = RRK[0]
                if fm:
                	m4 = m == 4
                	nn = n * n
                	wt = []
                	req = []
                	reqc = []
                	for _z in range(nn):
                		wt.append(None)
                		req.append(-1)
                		reqc.append(None)
                else:
                	for ct in [Entities.Carrot, Entities.Tree, Entities.Bush, Entities.Grass]:
                		YLD[ct] = yield_of(ct)
                u0 = None
                gi = []
                gv = []
                gn = 0
                g0 = None
                v0 = 0
                g1 = None
                v1 = 0
                pf_v = 0
                if pi >= 0:
                	while pi < len(P_PLAN) and num_unlocked(P_PLAN[pi][0]) >= P_PLAN[pi][1]:
                		pi += 1
                	if pi < len(P_PLAN):
                		u0 = P_PLAN[pi][0]
                		uc = get_cost(u0)
                		for it in uc:
                			gi.append(it)
                			gv.append(uc[it])
                		gn = len(gi)
                		g0 = gi[0]
                		v0 = gv[0]
                		if gn == 2:
                			g1 = gi[1]
                			v1 = gv[1]
                else:
                	for it in goal:
                		gi.append(it)
                		gv.append(goal[it])
                	gn = len(gi)
                	if gn >= 1:
                		g0 = gi[0]
                		v0 = gv[0]
                		if gn == 1 and g0 == Items.Carrot and lp:
                			pf_v = v0
                	if gn == 2:
                		g1 = gi[1]
                		v1 = gv[1]
                j = 0
                t = k * n
                go_n(px[t], py[t], n)
                """)
            with e.while_("True"):
                with e.if_("lp and j > 0"):
                    with e.if_("pi >= 0"):
                        goal_check(e, dest_var="can_buy", fallback_mode="lacking", u0_var="u0")
                        e.raw("""
                        if can_buy or num_unlocked(u0) >= P_PLAN[pi][1]:
                        	adv = False
                        	while pi < len(P_PLAN):
                        		u0 = P_PLAN[pi][0]
                        		if num_unlocked(u0) >= P_PLAN[pi][1]:
                        			pi += 1
                        			adv = True
                        			continue
                        		if lacking(u0) == None:
                        			buy(u0)
                        			pi += 1
                        			adv = True
                        			continue
                        		break
                        	if adv:
                        		if pi >= len(P_PLAN) or get_world_size() != n:
                        			return (k, POLY)
                        		it0 = lacking(P_PLAN[pi][0])
                        		if it0 == Items.Pumpkin and (num_unlocked(Unlocks.Pumpkins) == 1 or num_unlocked(Unlocks.Pumpkins) == 4 or (num_unlocked(Unlocks.Pumpkins) == 5 and m == 3)):
                        			u_pk = P_PLAN[pi][0]
                        			pk_amt = get_cost(u_pk)[Items.Pumpkin]
                        			if num_unlocked(Unlocks.Cactus) == 0 and num_unlocked(Unlocks.Pumpkins) >= 5:
                        				pk_amt += 20000
                        			pk_need = pk_amt - num_items(Items.Pumpkin)
                        			per_pk = n * n * min(n, 6) * lvl_mult(Unlocks.Pumpkins)
                        			r_pk = (pk_need + per_pk - 1) // per_pk
                        			if r_pk >= 2:
                        				pf_c = (r_pk * n * n * get_cost(Entities.Pumpkin)[Items.Carrot] * PK_PERS_C) // 1 + 16
                        			else:
                        				pf_c = n * n * 2 * lvl_mult(Unlocks.Pumpkins)
                        			if num_items(Items.Carrot) < pf_c:
                        				pi = -1
                        				goal = {Items.Carrot: pf_c}
                        				gn = 1
                        				g0 = Items.Carrot
                        				v0 = pf_c
                        				pf_v = pf_c
                        				global NEED
                        				NEED = ({Items.Carrot: pf_c * 2}, {Items.Carrot: pf_c * 2}, goal)
                        				need_vars()
                        				PEND[Items.Hay] = 0
                        				PEND[Items.Wood] = 0
                        				PEND[Items.Carrot] = 0
                        			else:
                        				return (k, POLY)
                        		elif it0 != Items.Hay and it0 != Items.Wood and it0 != Items.Carrot:
                        			return (k, POLY)
                        		if pi >= 0:
                        			global NEED
                        			NEED = set_need(P_PLAN, pi)
                        			goal = NEED[2]
                        			need_vars()
                        			for ct in [Entities.Carrot, Entities.Tree, Entities.Bush, Entities.Grass]:
                        				YLD[ct] = yield_of(ct)
                        			PEND[Items.Hay] = 0
                        			PEND[Items.Wood] = 0
                        			PEND[Items.Carrot] = 0
                        			u0 = P_PLAN[pi][0]
                        			uc = get_cost(u0)
                        			gi = []
                        			gv = []
                        			for it in uc:
                        				gi.append(it)
                        				gv.append(uc[it])
                        			gn = len(gi)
                        			g0 = gi[0]
                        			v0 = gv[0]
                        			if gn == 2:
                        				g1 = gi[1]
                        				v1 = gv[1]
                        if k == 0 and num_items(Items.Power) < LP_PW:
                        	return (k, POLY)
                        """)
                    with e.else_():
                        goal_check(e, dest_var="done", fallback_mode="dict")
                        with e.if_("done or (k == 0 and num_items(Items.Power) < LP_PW)"):
                            e.line("return (k, POLY)")
                    with e.if_("k == 0"):
                        e.line("PEND[Items.Hay] = 0")
                        e.line("PEND[Items.Wood] = 0")
                        e.line("PEND[Items.Carrot] = 0")
                e.raw("""
                p3 = choose3()
                ce = p3[0]
                co = p3[1]
                if POLY and NV[2] >= 100000 and NV[6] == 0 and num_items(Items.Hay) < 3000:
                	co = Entities.Grass
                if ce == co and not POLY and FL[0]:
                	if ce == Entities.Grass and FL[2]:
                		ce = Entities.Tree
                	elif ce == Entities.Grass:
                		co = Entities.Bush
                	else:
                		co = Entities.Grass
                if fm and m4 and u0 == Unlocks.Pumpkins and NV6 > 0 and NV6 <= 5000 and num_items(Items.Carrot) >= NV6 - 2500:
                	ce = Entities.Tree
                cs = [ce, co]
                """)
                with e.if_("fm and rrk == 1"):
                    with e.for_("q", "range(t, t + n)"):
                        e.raw("""
                        idx = idxs[q]
                        e = get_entity_type()
                        wc = wt[idx]
                        if wc != None:
                        	c = wc
                        else:
                        	c = cs[par[q]]
                        if e != None:
                        	if e != Entities.Grass and not can_harvest():
                        		if wc == None or wc == e:
                        			if wc == e:
                        				wt[idx] = None
                        			rc = req[idx]
                        			if rc >= 0 and wt[rc] == None:
                        				wt[rc] = reqc[idx]
                        			move(ds[q])
                        			continue
                        	harvest()
                        	if pf_v and num_items(Items.Carrot) >= pf_v:
                        		return (k, POLY)
                        wt[idx] = None
                        req[idx] = -1
                        """)
                        with e.if_("c == Entities.Grass"):
                            with e.if_("get_ground_type() == Grounds.Soil"):
                                with e.if_("co == Entities.Grass"):
                                    e.line("till()")
                                with e.else_():
                                    e.line("plant(Entities.Grass)")
                            with e.if_("(wc == None or c == ce or c == co) and (NV0 > 0 or NV1 > 0 or num_items(Items.Hay) < 12000)"):
                                e.line("mx = 6")
                                with e.if_("c != ce and c != co"):
                                    e.line("mx = 1")
                                _emit_ham_companion_claim(e, is_grass=True)
                        with e.else_():
                            with e.if_("c == Entities.Carrot and get_ground_type() != Grounds.Soil"):
                                e.line("till()")
                            with e.if_("plant(c)"):
                                e.line("PEND[IT[c]] += YLD[c]")
                                with e.if_("wc == None and get_water() < WM_LO and num_items(Items.Water) >= 1"):
                                    e.line("use_item(Items.Water)")
                                with e.if_("wc == None or c == ce or c == co or (c == Entities.Bush and ce == Entities.Tree) or (m4 and c != Entities.Grass)"):
                                    e.line("mx = 1")
                                    with e.if_("c == Entities.Tree"):
                                        with e.if_("u0 == Unlocks.Watering and num_unlocked(Unlocks.Watering) == 5"):
                                            e.line("mx = 1")
                                        with e.elif_("m == 3"):
                                            e.line("mx = 4")
                                        with e.elif_("co == Entities.Carrot"):
                                            e.line("mx = 6")
                                        with e.else_():
                                            e.line("mx = 8")
                                    _emit_ham_companion_claim(e, is_grass=False)
                        e.line("move(ds[q])")
                with e.elif_("fm"):
                    with e.for_("q", "range(t, t + n)"):
                        e.line("tend_fm((px[q], py[q]), cs[par[q]])")
                        e.line("move(ds[q])")
                with e.elif_("not strip and not weird and not POLY"):
                    with e.for_("q", "range(t, t + n)"):
                        e.raw("""
                        c = cs[par[q]]
                        e = get_entity_type()
                        if e == Entities.Grass:
                        	if c == Entities.Grass:
                        		if can_harvest():
                        			harvest()
                        		if get_ground_type() == Grounds.Soil:
                        			till()
                        		move(ds[q])
                        		continue
                        	if can_harvest():
                        		harvest()
                        elif e != None:
                        	if not can_harvest():
                        		move(ds[q])
                        		continue
                        	harvest()
                        	if pf_v and num_items(Items.Carrot) >= pf_v:
                        		return (k, POLY)
                        if c == Entities.Grass:
                        	if get_ground_type() == Grounds.Soil:
                        		till()
                        else:
                        	if c == Entities.Carrot and get_ground_type() != Grounds.Soil:
                        		till()
                        	if plant(c):
                        		PEND[IT[c]] += YLD[c]
                        		if c == Entities.Tree or c == Entities.Carrot:
                        			wt2 = get_water()
                        			if (wt2 < WT_LO and num_items(Items.Water) >= 1) or (wt2 < 0.5 and num_items(Items.Water) >= 4):
                        				use_item(Items.Water)
                        move(ds[q])
                        """)
                with e.else_():
                    with e.for_("q", "range(t, t + n)"):
                        e.line("mixed_cell(strip, weird, cs[par[q]])")
                        e.line("move(ds[q])")
                e.line("k = (k + 1) % m")
                e.line("t = k * n")
                e.line("j += 1")
                with e.if_("not lp and k == 0"):
                    e.line("return (k, POLY)")
        e.blank()

        # Crop selector (third, need_vars, choose3) + specialized TF dispatch functions
        e.raw("""
        HAM = True


        def third(ce, co):
        	best = co
        	bs = 0
        	if ce != Entities.Grass and co != Entities.Grass:
        		hv = num_items(Items.Hay) + PEND[Items.Hay]
        		s = 0
        		if NV0 > hv:
        			s = 10 + (NV0 - hv) / NV0
        		if NV1 > hv:
        			s += (NV1 - hv) / NV1
        		if s > bs:
        			bs = s
        			best = Entities.Grass
        	if FL0 and ce != Entities.Bush and co != Entities.Bush and ce != Entities.Tree and co != Entities.Tree:
        		hv = num_items(Items.Wood) + PEND[Items.Wood]
        		s = 0
        		if NV2 > hv:
        			s = 10 + (NV2 - hv) / NV2
        		if NV3 > hv:
        			s += (NV3 - hv) / NV3
        		if s > bs:
        			bs = s
        			best = Entities.Bush
        			if FL2:
        				best = Entities.Tree
        	if FL3 and ce != Entities.Carrot and co != Entities.Carrot:
        		hv = num_items(Items.Carrot) + PEND[Items.Carrot]
        		s = 0
        		if NV6 > hv:
        			s = 10 + (NV6 - hv) / NV6
        		if NV7 > hv:
        			s += (NV7 - hv) / NV7
        		if s > bs and num_items(Items.Wood) >= FL4 and num_items(Items.Hay) >= FL5:
        			best = Entities.Carrot
        	return best


        def need_vars():
        	global NV
        	global FL
        	global NV0
        	global NV1
        	global NV2
        	global NV3
        	global NV4
        	global NV5
        	global NV6
        	global NV7
        	global FL0
        	global FL1
        	global FL2
        	global FL3
        	global FL4
        	global FL5
        	global FL4_40
        	global FL5_40
        	cur = NEED[0]
        	look = NEED[1]
        	NV = []
        	for it in [Items.Hay, Items.Wood, Items.Weird_Substance, Items.Carrot]:
        		for d in [cur, look]:
        			if it in d:
        				NV.append(d[it])
        			else:
        				NV.append(0)
        	NV0 = NV[0]
        	NV1 = NV[1]
        	NV2 = NV[2]
        	NV3 = NV[3]
        	NV4 = NV[4]
        	NV5 = NV[5]
        	NV6 = NV[6]
        	NV7 = NV[7]
        	c = get_cost(Entities.Carrot)
        	FL0 = num_unlocked(Unlocks.Plant) > 0
        	FL1 = NV4 > 0 or NV5 > 0
        	FL2 = num_unlocked(Unlocks.Trees) > 0
        	FL3 = num_unlocked(Unlocks.Carrots) > 0
        	FL4 = c[Items.Wood]
        	FL5 = c[Items.Hay]
        	FL4_40 = FL4 * 40
        	FL5_40 = FL5 * 40
        	FL = [FL0, FL1, FL2, FL3, FL4, FL5]


        NV = []
        FL = []


        def choose3():
        	be = Entities.Grass
        	bo = be
        	if not POLY:
        		hay = num_items(Items.Hay)
        		bs = 0
        		if NV0 or NV1:
        			hv = hay + PEND[Items.Hay]
        			if NV0 > hv:
        				bs = 10 + (NV0 - hv) / NV0
        			if NV1 > hv:
        				bs += (NV1 - hv) / NV1
        		so = bs
        		wood = 0
        		if FL0:
        			wood = num_items(Items.Wood)
        			s = 0
        			if NV2 or NV3:
        				hv = wood + PEND[Items.Wood]
        				if NV2 > hv:
        					s = 10 + (NV2 - hv) / NV2
        				if NV3 > hv:
        					s += (NV3 - hv) / NV3
        			if FL1:
        				hv = num_items(Items.Weird_Substance) + PEND[Items.Weird_Substance]
        				s2 = 0
        				if NV4 > hv:
        					s2 = 10 + (NV4 - hv) / NV4
        				if NV5 > hv:
        					s2 += (NV5 - hv) / NV5
        				if s2 > s:
        					s = s2
        			if s > bs:
        				bs = s
        				if FL2:
        					be = Entities.Tree
        				else:
        					so = s
        					be = Entities.Bush
        					bo = be
        		if FL3 and wood >= FL4 and hay >= FL5 and (NV6 or NV7):
        			chv = num_items(Items.Carrot) + PEND[Items.Carrot]
        			s = 0
        			if NV6 > chv:
        				s = 10 + (NV6 - chv) / NV6
        			if NV7 > chv:
        				s += (NV7 - chv) / NV7
        			if s > bs:
        				be = Entities.Carrot
        			if s > so:
        				bo = Entities.Carrot
        		return (be, bo)
        	sd = 0
        	chv = -1
        	if NV6 > 0:
        		chv = num_items(Items.Carrot) + PEND[Items.Carrot]
        		if NV6 > chv:
        			sd = (NV6 - chv) // 16
        	hay = num_items(Items.Hay)
        	bs = 0
        	if NV0 or NV1 or sd:
        		hv = hay + PEND[Items.Hay]
        		c0 = NV0
        		l0 = NV1
        		if NV0 >= 15000 and hay >= NV0 - 4000:
        			c0 = 0
        		if sd:
        			if hay < FL5 * 15:
        				c0 += min(sd, FL5 * 25)
        			else:
        				l0 += sd
        		if c0 > hv:
        			bs = 10 + (c0 - hv) / c0
        		if l0 > hv:
        			bs += (l0 - hv) / l0
        	so = bs
        	wood = num_items(Items.Wood)
        	s = 0
        	if NV2 or NV3 or sd:
        		hv = wood + PEND[Items.Wood]
        		c0 = NV2
        		l0 = NV3
        		if NV2 >= 100000 and wood >= NV2 - 28000:
        			c0 = 0
        		if NV2 >= 50000 and NV2 < 100000 and NV3 == NV2 and wood >= NV2 - 10000:
        			c0 = 0
        		if NV2 >= 10000 and NV2 < 20000 and NV1 >= 15000 and wood >= NV2 - 4000:
        			c0 = 0
        		if sd:
        			if wood < FL4 * 15:
        				c0 += min(sd, FL4 * 25)
        			else:
        				l0 += sd
        		if c0 > hv:
        			s = 10 + (c0 - hv) / c0
        		if l0 > hv:
        			s += (l0 - hv) / l0
        	if FL1:
        		hv = num_items(Items.Weird_Substance) + PEND[Items.Weird_Substance]
        		s2 = 0
        		if NV4 > hv:
        			s2 = 10 + (NV4 - hv) / NV4
        		if NV5 > hv:
        			s2 += (NV5 - hv) / NV5
        		if s2 > s:
        			s = s2
        	if s > bs:
        		bs = s
        		be = Entities.Tree
        	if wood >= FL4 and hay >= FL5 and (NV6 or NV7):
        		if chv < 0:
        			chv = num_items(Items.Carrot) + PEND[Items.Carrot]
        		s = 0
        		if NV6 > chv:
        			s = 10 + (NV6 - chv) / NV6
        		if NV7 > chv:
        			s += (NV7 - chv) / NV7
        		if s > bs:
        			be = Entities.Carrot
        		if s > so:
        			bo = Entities.Carrot
        	return (be, bo)

        YC = {Entities.Grass: 0}
        IT = {Entities.Carrot: Items.Carrot, Entities.Grass: Items.Hay, Entities.Bush: Items.Wood, Entities.Tree: Items.Wood}


        def tend_fast(c):
        	e = get_entity_type()
        	if e == Entities.Grass:
        		if c == Entities.Grass:
        			if can_harvest():
        				harvest()
        			if get_ground_type() == Grounds.Soil:
        				till()
        			return
        		harvest()
        	elif e != None:
        		if not can_harvest():
        			return
        		harvest()
        	if c == Entities.Grass:
        		if get_ground_type() == Grounds.Soil:
        			till()
        		return
        	if c == Entities.Carrot:
        		if get_ground_type() != Grounds.Soil:
        			till()
        	if plant(c):
        		PEND[IT[c]] += YC[c]
        		if c == Entities.Tree and get_water() < WT_LO and num_items(Items.Water) >= 1:
        			use_item(Items.Water)
        """)
        e.blank()

        # Emit tg, tt, tb, tc via single crop-tend specializer
        for fn_name, crop in (("tg", "Grass"), ("tt", "Tree"), ("tb", "Bush"), ("tc", "Carrot")):
            with e.def_(fn_name):
                _emit_crop_tend_inline(e, crop, cached=False)
            e.blank()

        e.raw("""
        TF = {Entities.Grass: tg, Entities.Tree: tt, Entities.Bush: tb, Entities.Carrot: tc}


        def tend_wait(c):
        	e = get_entity_type()
        	if e != None and e != Entities.Grass and e == c:
        		while not can_harvest():
        			pass
        	tend_plain(c)


        def mixed_round(need, pi=-1):
        	strip = False
        	weird = Items.Weird_Substance in need[0] and num_unlocked(Unlocks.Fertilizer) > 0
        	global LPS
        	LPS = all_drones(mixed_job, need, (strip, weird, LPS, pi))


        PW_T = []
        PW_BY = []
        PW_C0 = [0]
        PW_C1 = [0]


        def wsub_job(i, d, goal, b):
        	n = get_world_size()
        	if d == 1:
        		while True:
        			for k in range(n):
        				e = get_entity_type()
        				if (get_pos_x() + get_pos_y()) % 2 == 0:
        					if e != Entities.Tree or can_harvest():
        						if e == Entities.Tree:
        							if num_items(Items.Weird_Substance) >= 1:
        								use_item(Items.Weird_Substance)
        							elif num_items(Items.Fertilizer) >= 1:
        								use_item(Items.Fertilizer)
        						if e != None:
        							harvest()
        						if get_water() < 0.1 and num_items(Items.Water) >= 1:
        							use_item(Items.Water)
        						plant(Entities.Tree)
        				elif get_ground_type() == Grounds.Soil:
        					if e != None and can_harvest():
        						harvest()
        					till()
        				elif e != None and can_harvest():
        					harvest()
        				if num_items(Items.Weird_Substance) >= goal:
        					return 0
        				if k < n - 1:
        					move(North)
        			move(East)
        	cols = my_cols(i, d)
        	while num_items(Items.Weird_Substance) < goal:
        		for x in cols:
        			if num_items(Items.Weird_Substance) >= goal:
        				return 0
        			go_n(x, get_pos_y(), n)
        			if get_pos_y() == 0:
        				ys = range(n)
        				dy = North
        			else:
        				ys = range(n - 1, -1, -1)
        				dy = South
        			k = 0
        			for y in ys:
        				e = get_entity_type()
        				if (x + y) % 2 == 0:
        					if e == Entities.Tree and not can_harvest():
        						pass
        					elif e == Entities.Tree:
        						if num_items(Items.Weird_Substance) >= 1:
        							use_item(Items.Weird_Substance)
        						elif num_items(Items.Fertilizer) >= 1:
        							use_item(Items.Fertilizer)
        						harvest()
        						if get_water() < 0.25 and num_items(Items.Water) >= 1:
        							use_item(Items.Water)
        						plant(Entities.Tree)
        					else:
        						if e != None:
        							harvest()
        						if get_water() < 0.25 and num_items(Items.Water) >= 1:
        							use_item(Items.Water)
        						plant(Entities.Tree)
        				elif get_ground_type() == Grounds.Soil:
        					if e != None and can_harvest():
        						harvest()
        					till()
        				elif e != None and e != Entities.Grass:
        					if can_harvest():
        						harvest()
        				k += 1
        				if k < n:
        					move(dy)
        	return 0


        def weird_round(goal):
        	all_drones(wsub_job, goal, 0)
        """)
        e.blank()
