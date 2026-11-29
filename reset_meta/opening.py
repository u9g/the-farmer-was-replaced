"""Opening sequence, grid navigation helpers, and binary-tree drone fan-out primitives."""

from __future__ import annotations

from .ir import Emitter, spin_wait


def emit_torus_move_axis(
    e: Emitter,
    delta_var: str,
    target: str,
    cur: str,
    size: str,
    pos_dir: str,
    neg_dir: str,
) -> None:
    """Primitive: shortest 1D torus walk with 1-step fast paths (avoids range() overhead)."""
    with e.primitive("topology", "torus_move_1d", f"{pos_dir}/{neg_dir}"):
        e.line(f"{delta_var} = ({target} - {cur}) % {size}")
        with e.if_(delta_var):
            with e.if_(f"{delta_var} == 1"):
                e.line(f"move({pos_dir})")
            with e.elif_(f"{delta_var} == {size} - 1"):
                e.line(f"move({neg_dir})")
            with e.elif_(f"{delta_var} + {delta_var} <= {size}"):
                with e.for_("_", f"range({delta_var})"):
                    e.line(f"move({pos_dir})")
            with e.else_():
                with e.for_("_", f"range({size} - {delta_var})"):
                    e.line(f"move({neg_dir})")


def emit_opening(e: Emitter) -> None:
    with e.subsystem("opening"):
        e.comment("Fastest Reset — compiled by reset_meta (staged Python -> TFWR-Python)")
        e.comment("Run with run_reset_lb.py or tfwr_sim.rs --leaderboard fastest_reset")
        e.blank()
        e.line("T0 = get_time()")
        e.blank()
        e.raw("""
        def log(msg):
        	quick_print(get_time() - T0, msg)


        def width():
        	if num_unlocked(Unlocks.Expand) == 1:
        		return 1
        	return get_world_size()


        def lacking(u):
        	cost = get_cost(u)
        	for item in cost:
        		if num_items(item) < cost[item]:
        			return item
        	return None


        def buy(u):
        	if lacking(u) == None and unlock(u):
        		log(str(u) + " " + str(num_unlocked(u)))
        		return True
        	return False


        def lvl_mult(u):
        	n = num_unlocked(u)
        	if n <= 1:
        		return 1
        	return 2 ** (n - 1)
        """)
        e.blank()

        with e.def_("go_n", "tx, ty, n"):
            emit_torus_move_axis(e, "dx", "tx", "get_pos_x()", "n", "East", "West")
            emit_torus_move_axis(e, "dy", "ty", "get_pos_y()", "n", "North", "South")
        e.blank()

        e.raw("""
        def go(tx, ty):
        	n = get_world_size()
        	if n > 3:
        		go_n(tx, ty, n)
        		return
        	w = width()
        	dx = (tx - get_pos_x()) % w
        	if dx <= w // 2:
        		for _ in range(dx):
        			move(East)
        	else:
        		for _ in range(w - dx):
        			move(West)
        	dy = (ty - get_pos_y()) % n
        	if dy <= n // 2:
        		for _ in range(dy):
        			move(North)
        	else:
        		for _ in range(n - dy):
        			move(South)
        """)
        e.blank()

        with e.def_("opening"):
            spin_wait(e, "not can_harvest()")
            e.raw("""
            for _ in range(50):
            	harvest()
            unlock(Unlocks.Plant)
            for _ in range(30):
            	harvest()
            unlock(Unlocks.Expand)
            due = 0
            while num_unlocked(Unlocks.Expand) < 2:
            	y = get_pos_y()
            	if y == OG1:
            		while get_time() < due:
            			if can_harvest():
            				harvest()
            				if num_unlocked(Unlocks.Speed) == 0 and num_items(Items.Hay) >= 20:
            					buy(Unlocks.Speed)
            		if can_harvest():
            			harvest()
            	else:
            		e = get_entity_type()
            		if e == Entities.Bush:
            			while not can_harvest():
            				pass
            			harvest()
            		elif e != None:
            			harvest()
            		plant(Entities.Bush)
            		if y == (OG1 + 1) % 3:
            			due = get_time() + 4.5
            		if num_unlocked(Unlocks.Speed) > 0:
            			buy(Unlocks.Expand)
            		elif num_items(Items.Hay) >= 20:
            			buy(Unlocks.Speed)
            	move(North)
            for u in OPENING_WOOD:
            	while num_unlocked(u[0]) < u[1]:
            		n = get_world_size()
            		w = width()
            		if w == 1 and SW_ON:
            			go(0, 0)
            			ta = get_time()
            			while num_unlocked(u[0]) < u[1]:
            				for y in range(2):
            					if get_entity_type() == Entities.Bush:
            						while not can_harvest():
            							pass
            					harvest()
            					plant(Entities.Bush)
            					if y == 0:
            						ta = get_time()
            					move(North)
            				if buy(u[0]):
            					break
            				ta = ta + SW_T
            				while get_time() < ta:
            					if can_harvest():
            						harvest()
            				move(North)
            			break
            		if w == 3:
            			u0 = u[0]
            			gw = get_cost(u0)[Items.Wood]
            			x = get_pos_x()
            			while num_items(Items.Wood) < gw:
            				if x == 2:
            					if can_harvest():
            						harvest()
            					move(North)
            					if can_harvest():
            						harvest()
            					move(North)
            					if can_harvest():
            						harvest()
            				else:
            					for _r in range(3):
            						e = get_entity_type()
            						if e == Entities.Bush:
            							if can_harvest():
            								harvest()
            								if num_items(Items.Wood) >= gw:
            									break
            								plant(Entities.Bush)
            						else:
            							if e != None:
            								harvest()
            							plant(Entities.Bush)
            						if _r < 2:
            							move(North)
            				if num_items(Items.Wood) >= gw:
            					break
            				move(East)
            				x = (x + 1) % 3
            			buy(u0)
            			break
            		for x in range(w):
            			for y in range(n):
            				e = get_entity_type()
            				if open_grass(x, y, w, n):
            					if OG_H and e == Entities.Grass and can_harvest():
            						harvest()
            				elif e == Entities.Bush:
            					if can_harvest():
            						harvest()
            						plant(Entities.Bush)
            				else:
            					if e != None:
            						harvest()
            					plant(Entities.Bush)
            				if y < n - 1:
            					move(North)
            			move(North)
            			if w > 1:
            				move(East)
            			if buy(u[0]):
            				break
            """)
        e.blank()

        e.raw("""
        def open_grass(x, y, w, n):
        	if w == 1:
        		return y == OG1
        	return (x + y) % OG_M == 0 and OG_M > 0


        OG1 = 2
        SW_ON = True
        SW_T = 3.6
        OG_H = True
        OG_M = 2
        OPENING_WOOD = [(Unlocks.Expand, 2), (Unlocks.Speed, 2), (Unlocks.Carrots, 1)]

        if num_unlocked(Unlocks.Carrots) == 0:
        	opening()

        WET_LO = 0.5
        WET_N = 3


        def wet():
        	if get_water() < WET_LO and num_items(Items.Water) >= WET_N:
        		use_item(Items.Water, WET_N)


        def soil():
        	if get_ground_type() != Grounds.Soil:
        		till()


        def clear_cell():
        	if get_entity_type() != None:
        		harvest()
        """)
        e.blank()

        e.section("drone tree fan-out (O(log d) spawn latency)")
        with e.primitive("concurrency", "binary_tree_fanout", "spawn_node + fan"):
            e.raw("""
            def drones():
            	return min(max_drones(), width())


            def spawn_node(lo, hi, d, pack):
            	hs = []
            	while hi - lo > 1:
            		mid = (lo + hi + 1) // 2
            		h = spawn_drone(spawn_node, mid, hi, d, pack)
            		if h == None:
            			break
            		hs.append(h)
            		hi = mid
            	job = pack[0]
            	res = [job(lo, d, pack[1], pack[2])]
            	k = len(hs) - 1
            	while k >= 0:
            		res = res + wait_for(hs[k])
            		k -= 1
            	return res


            def all_drones(job, a, b):
            	return spawn_node(0, drones(), drones(), (job, a, b))


            def my_cols(i, d):
            	w = width()
            	return range(i * w // d, (i + 1) * w // d)


            def fan(job, lo, hi, d, a):
            	hs = []
            	left = []
            	while hi - lo > 1:
            		mid = (lo + hi + 1) // 2
            		h = spawn_drone(fan, job, mid, hi, d, a)
            		if h == None:
            			left.append((mid, hi))
            		else:
            			hs.append(h)
            		hi = mid
            	job(lo, d, a)
            	for r in left:
            		fan(job, r[0], r[1], d, a)
            	for h in hs:
            		wait_for(h)


            def snake(i, d):
            	n = get_world_size()
            	if d > n:
            		px = []
            		py = []
            		N = n * n
            		for t in range(i * N // d, (i + 1) * N // d):
            			x = t // n
            			px.append(x)
            			if x % 2 == 0:
            				py.append(t % n)
            			else:
            				py.append(n - 1 - t % n)
            		return (px, py)
            	px = []
            	py = []
            	up = True
            	for x in my_cols(i, d):
            		for k in range(n):
            			px.append(x)
            			if up:
            				py.append(k)
            			else:
            				py.append(n - 1 - k)
            		up = not up
            	return (px, py)


            def step_dir(x0, y0, x1, y1):
            	if x1 > x0:
            		return East
            	if x1 < x0:
            		return West
            	if y1 > y0:
            		return North
            	return South
            """)
        e.blank()
