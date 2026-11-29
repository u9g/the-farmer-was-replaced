"""Pumpkins subsystem meta-generator (`pk_job`, `pk_pass`, `pumpkin_round`).

Demonstrates:
  1. Closed 2D Hamiltonian loops + 3x3 closest-corner blocks (FIFO revisit of oldest cells).
  2. Unified replant + tiered watering macro (`_emit_pk_replant`) eliminating 3 duplicated blocks.
  3. Specialized todo-pass loop macro (`_emit_pk_todo_loop`) unifying the `n >= 12, L <= 16`
     tail-fertilize loop and the general reversible-sweep loop.
  4. Persistent multi-round drone reuse synced on `measure() == measure(South)` merge detection.
"""

from __future__ import annotations

from .ir import Emitter, cache_enums


def _emit_pk_replant(e: Emitter, on_merged_stmt: str, two_drop_cond: str) -> None:
    """Primitive: dead/empty pumpkin replant + tiered multi-drop watering."""
    with e.primitive("domain_policy", "pk_replant_water", two_drop_cond):
        with e.if_("e != e_dp"):
            with e.if_("e == None and a > 0 and num_items(Items.Pumpkin) > p0"):
                e.line(on_merged_stmt)
            with e.if_("e != None"):
                e.line("harvest()")
            with e.if_("get_ground_type() != g_soil"):
                e.line("till()")
        with e.if_("not plant(e_pk)"):
            e.line("return 0")
        e.line("_w = get_water()")
        with e.if_("_w < 0.5"):
            e.line("_s = num_items(i_wat)")
            with e.if_("_s >= wwg"):
                with e.if_("_s >= 4"):
                    with e.if_(two_drop_cond):
                        e.line("use_item(i_wat, 2 - _w // 0.25)")
                    with e.else_():
                        e.line("use_item(i_wat, 3 - _w // 0.25)")
                with e.else_():
                    e.line("use_item(i_wat)")


def _emit_pk_todo_loop(
    e: Emitter,
    fert_len_expr: str,
    fert_time_expr: str,
    alone_fert_cond: str,
    reversible: bool,
) -> None:
    """Primitive `@specialize`: emit pumpkin tail-replant + late-fertilizer pass loop."""
    tag = "reversible" if reversible else "small_block"
    with e.primitive("vm_lowering", "specialize_pk_todo", tag):
        with e.while_("len(todo) > 0"):
            e.line("nt = []")
            if reversible:
                with e.if_("pn > 0 and loop_mode == 0 and abs(at - todo[len(todo) - 1]) < abs(at - todo[0])"):
                    e.line("r = []")
                    with e.for_("qi", "range(len(todo) - 1, -1, -1)"):
                        e.line("r.append(todo[qi])")
                    e.line("todo = r")
            e.line("alone = len(todo) == 1")
            e.line(f"fert = len(todo) <= {fert_len_expr} and get_time() - t0 >= {fert_time_expr}")
            with e.for_("t", "todo"):
                with e.if_("t == at + 1 or (loop_mode == 1 and at == Lm1 and t == 0)"):
                    e.line("move(pdir[at])")
                with e.else_():
                    e.line("go_n(px[t], py[t], n)")
                e.line("at = t")
                with e.while_("True"):
                    e.line("e = get_entity_type()")
                    with e.if_("e == e_pk"):
                        with e.if_("can_harvest()"):
                            e.line("break")
                        with e.if_(alone_fert_cond):
                            e.line("fert = True")
                        with e.if_("fert and num_items(i_frt) >= wg"):
                            e.line("use_item(i_frt)")
                            e.line("continue")
                        with e.if_("not alone"):
                            e.line("nt.append(t)")
                            e.line("break")
                    with e.else_():
                        _emit_pk_replant(e, on_merged_stmt="break", two_drop_cond="_s < 40 or wwg == 125")
                        with e.if_(alone_fert_cond):
                            e.line("fert = True")
                        with e.if_("fert and num_items(i_frt) >= wg"):
                            e.line("use_item(i_frt)")
                            e.line("continue")
                        with e.if_("not alone"):
                            e.line("nt.append(t)")
                            e.line("break")
            e.line("todo = nt")
            e.line("pn += 1")


def emit_pumpkin(e: Emitter) -> None:
    with e.subsystem("pumpkin"):
        e.section("pumpkins (closed Hamiltonian loops + persistent multi-round workers)")
        e.raw("""
        PK_WLO = 0.2
        PK_FA = 1
        PK_FT = 2.0
        PK_RES = 10000
        PK_ALL = True
        PK_PERS = True
        PK_PERS_MIN = 4
        PK_PERS_C = 1.4
        PK_STC = 0


        def pk_job(i, d, a):
        	n = get_world_size()
        	loop_mode = 0
        	if (d == 2 and (n == 6 or n == 8)) or (d == 4 and (n == 8 or n == 12)) or (d == 16 and n == 16):
        		if d == 2:
        			tw = n // 2
        			th = n
        			x0 = i * tw
        			y0 = 0
        		elif d == 4:
        			tw = n // 2
        			th = tw
        			x0 = (i % 2) * tw
        			y0 = (i // 2) * th
        		else:
        			tw = 4
        			th = 4
        			x0 = (i % 4) * 4
        			y0 = (i // 4) * 4
        		px = []
        		py = []
        		for dy in range(th):
        			px.append(x0)
        			py.append(y0 + dy)
        		for dy in range(th - 1, -1, -1):
        			if (th - 1 - dy) % 2 == 0:
        				for dx in range(1, tw):
        					px.append(x0 + dx)
        					py.append(y0 + dy)
        			else:
        				for dx in range(tw - 1, 0, -1):
        					px.append(x0 + dx)
        					py.append(y0 + dy)
        		loop_mode = 1
        	elif d == 16 and n == 12:
        		x0 = (i % 4) * 3
        		y0 = (i // 4) * 3
        		sx = get_pos_x()
        		sy = get_pos_y()
        		fx = i > 0 and min((x0 + 2 - sx) % 12, (sx - (x0 + 2)) % 12) < min((x0 - sx) % 12, (sx - x0) % 12)
        		fy = i > 0 and min((y0 + 2 - sy) % 12, (sy - (y0 + 2)) % 12) < min((y0 - sy) % 12, (sy - y0) % 12)
        		xa = x0
        		xb = x0 + 2
        		if fx:
        			xa = x0 + 2
        			xb = x0
        		ya = y0
        		yb = y0 + 2
        		if fy:
        			ya = y0 + 2
        			yb = y0
        		px = [xa, xa, xa, x0 + 1, xb, xb, xb, x0 + 1, x0 + 1]
        		py = [ya, y0 + 1, yb, yb, yb, y0 + 1, ya, ya, y0 + 1]
        		loop_mode = 2
        	else:
        		p = snake(i, d)
        		px = p[0]
        		py = p[1]
        	L = len(px)
        	seed = get_cost(Entities.Pumpkin)[Items.Carrot]
        	if loop_mode == 1 and i > 0:
        		sx = get_pos_x()
        		sy = get_pos_y()
        		bi = 0
        		bd = 999
        		for _t in range(L):
        			_dx = (px[_t] - sx) % n
        			if _dx > n - _dx:
        				_dx = n - _dx
        			_dy = (py[_t] - sy) % n
        			if _dy > n - _dy:
        				_dy = n - _dy
        			if _dx + _dy < bd:
        				bd = _dx + _dy
        				bi = _t
        		if bi > 0:
        			px = px[bi:] + px[:bi]
        			py = py[bi:] + py[:bi]
        	go_n(px[0], py[0], n)
        	while get_pos_x() != px[0] or get_pos_y() != py[0]:
        		e = get_entity_type()
        		if e == Entities.Hedge or e == Entities.Treasure:
        			harvest()
        		go_n(px[0], py[0], n)
        	pdir = []
        	for t in range(L - 1):
        		pdir.append(step_dir(px[t], py[t], px[t + 1], py[t + 1]))
        	if loop_mode == 1:
        		pdir.append(step_dir(px[L - 1], py[L - 1], px[0], py[0]))
        	elif loop_mode == 2:
        		pdir.append(step_dir(px[L - 1], py[L - 1], px[L - 1], py[0]))
        		pdir.append(step_dir(px[L - 1], py[0], px[0], py[0]))
        	first = True
        	while True:
        		pk_pass(px, py, L, seed, i, n, a, pdir, first, loop_mode)
        		first = False
        		if a <= 1:
        			return 0
        		a -= 1
        		if i == 0:
        			go_n(0, 0, n)
        			tw = get_time() + 2.5
        			while not (can_harvest() and measure() == measure(South)):
        				if num_items(Items.Carrot) < seed and get_time() > tw:
        					if get_entity_type() == Entities.Pumpkin:
        						harvest()
        					return 0
        			harvest()
        		else:
        			if get_pos_x() != px[0] or get_pos_y() != py[0]:
        				go_n(px[0], py[0], n)
        			tw = get_time() + 2.5
        			while get_entity_type() == Entities.Pumpkin:
        				if num_items(Items.Carrot) < seed and get_time() > tw:
        					return 0
        """)
        e.blank()

        with e.def_("pk_pass", "px, py, L, seed, i, n, a, pdir, first, loop_mode"):
            e.line("t0 = get_time()")
            e.line("todo = []")
            e.line("p0 = num_items(Items.Pumpkin)")
            cache_enums(e, [
                ("e_pk", "Entities.Pumpkin"),
                ("e_dp", "Entities.Dead_Pumpkin"),
                ("g_soil", "Grounds.Soil"),
                ("i_car", "Items.Carrot"),
                ("i_wat", "Items.Water"),
                ("i_frt", "Items.Fertilizer"),
            ])
            e.raw("""
            wlo = PK_WLO
            Lm1 = L - 1
            wg = 1 + (i % 3)
            if (n <= 8 and L >= 18) or n >= 12:
            	wg = 1
            wwg = wg
            if n == 12 and num_unlocked(Unlocks.Megafarm) >= 4 and num_unlocked(Unlocks.Expand) == 6:
            	wwg = 125
            if first:
            	for t in range(L):
            		e = get_entity_type()
            		if e != e_pk:
            			if e == e_dp:
            				if not plant(e_pk):
            					return 0
            			else:
            				if e != None:
            					harvest()
            				if num_items(i_car) < seed:
            					return 0
            				if get_ground_type() != g_soil:
            					till()
            				plant(e_pk)
            			if get_water() < wlo and num_items(i_wat) >= wwg:
            				use_item(i_wat)
            			todo.append(t)
            		elif not can_harvest():
            			todo.append(t)
            		if t < Lm1:
            			move(pdir[t])
            else:
            	for t in range(L):
            		if not plant(e_pk):
            			return 0
            		if get_water() < wlo and num_items(i_wat) >= wwg:
            			use_item(i_wat)
            		todo.append(t)
            		if t < Lm1:
            			move(pdir[t])
            at = Lm1
            pn = 0
            """)
            with e.if_("loop_mode > 0 and len(todo) == L"):
                with e.if_("loop_mode == 1"):
                    e.line("move(pdir[Lm1])")
                with e.else_():
                    e.line("move(pdir[Lm1])")
                    e.line("move(pdir[L])")
                e.line("nt = []")
                with e.for_("t", "range(L)"):
                    e.line("e = get_entity_type()")
                    with e.if_("e == e_pk"):
                        with e.if_("not can_harvest()"):
                            e.line("nt.append(t)")
                    with e.else_():
                        _emit_pk_replant(e, on_merged_stmt="return 0", two_drop_cond="(n >= 16 and _s < 25) or wwg == 125")
                        e.line("nt.append(t)")
                    with e.if_("t < Lm1"):
                        e.line("move(pdir[t])")
                e.line("todo = nt")
                e.line("at = Lm1")
                e.line("pn = 1")
            with e.if_("n >= 12 and L <= 16"):
                e.line("ft = 4.2")
                _emit_pk_todo_loop(
                    e,
                    fert_len_expr="2",
                    fert_time_expr="ft",
                    alone_fert_cond="not fert and alone and get_time() - t0 >= ft",
                    reversible=False,
                )
            with e.else_():
                _emit_pk_todo_loop(
                    e,
                    fert_len_expr="PK_FA",
                    fert_time_expr="PK_FT",
                    alone_fert_cond="not fert and alone and n <= 8 and get_time() - t0 >= PK_FT",
                    reversible=True,
                )
            e.line("return 0")
        e.blank()

        e.raw("""
        def pumpkin_round(goal):
        	d = drones()
        	if PK_ALL and width() > 1:
        		d = min(max_drones(), width() * get_world_size())
        	n = get_world_size()
        	r = 0
        	if PK_PERS and d >= 2 and n >= 6:
        		per = n * n * 6 * lvl_mult(Unlocks.Pumpkins)
        		pc = PK_PERS_C
        		if n >= 16:
        			pc = 0.92
        		elif n == 8 and d == 4:
        			pc = 1.20
        		elif n == 8 and d == 2:
        			pc = 1.26
        		elif n == 6:
        			pc = 1.50
        		r = min((goal - num_items(Items.Pumpkin) + per - 1) // per, (num_items(Items.Carrot) + PK_STC) // (n * n * get_cost(Entities.Pumpkin)[Items.Carrot] * pc))
        	if r >= 2:
        		fan(pk_job, 0, d, d, r)
        	else:
        		fan(pk_job, 0, d, d, 0)
        	if get_entity_type() == Entities.Pumpkin:
        		p0 = num_items(Items.Pumpkin)
        		harvest()
        		if n == 16 and num_items(Items.Pumpkin) - p0 >= 10000:
        			global B3_LT_16
        			B3_LT_16 = get_time()
        		elif n == 12 and num_items(Items.Pumpkin) - p0 >= 5000:
        			global B3_LT_12
        			B3_LT_12 = get_time()
        """)
        e.blank()
