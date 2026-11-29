"""Power / Sunflowers subsystem meta-generator (`power_round2`, `sun_plant2`, `sun_cut2`, `power_mini`).

Demonstrates:
  1. Compile-time dead-branch folding (`CompileConfig.sun_new`, `fast_pr5`, `sun_strip`) —
     omits legacy `sun_plant_job` / `sun_cut_job` / `sun_water` when `sun_new=True`.
  2. Shared 2D square-block partitioner (`grid_block_bounds`) + closest-corner snaking.
  3. Zero-handoff phase chaining (`sun_cut2` -> `mz_life` via `SUN_MZ`) and overlapping
     background `dino_setup()` during sunflower growth wait.
  4. Reusable 1D torus walk macro (`emit_torus_move_axis`) inside `power_mini`.
"""

from __future__ import annotations

from .ir import Emitter, grid_block_bounds, spin_wait
from .opening import emit_torus_move_axis


def emit_power(e: Emitter) -> None:
    cfg = e.config
    with e.subsystem("power"):
        e.section("power / sunflowers (level-scheduled parallel harvest + zero-handoff maze chain)")

        with e.primitive("vm_lowering", "dead_flag_fold", f"SUN_NEW={cfg.sun_new}"):
            if not cfg.sun_new:
                e.raw("""
                def sun_plant_job(i, d, a, b):
                	n = get_world_size()
                	cells = []
                	for x in my_cols(i, d):
                		for y in range(n):
                			go(x, y)
                			if get_entity_type() != Entities.Sunflower:
                				clear_cell()
                				soil()
                				plant(Entities.Sunflower)
                			if b and get_water() < SUN_WET and num_items(Items.Water) >= SUN_WN:
                				use_item(Items.Water, SUN_WN)
                			m = measure()
                			if m != None:
                				cells.append((x, y, m))
                	return cells


                def sun_cut_job(i, d, lists, v):
                	for c in lists[i]:
                		go(c[0], c[1])
                		while not can_harvest():
                			pass
                		harvest()
                """)
                e.blank()

        with e.def_("power_round"):
            e.raw("""
            n = width() * get_world_size()
            if max_drones() == 1:
            	if n >= 12:
            		power_mini()
            	return
            if num_items(Items.Carrot) < n:
            	global LP_PW
            	_lp = LP_PW
            	LP_PW = 0
            	carrots_for(n)
            	LP_PW = _lp
            	if num_items(Items.Carrot) < n:
            		return
            """)
            if cfg.sun_new:
                e.line("power_round2(n)")
            else:
                e.raw("""
                d = drones()
                cells = all_drones(sun_plant_job, 0, 0)
                for v in range(15, 6, -1):
                	if SUN_TARGET > 0 and num_items(Items.Power) >= SUN_TARGET:
                		break
                	cv = []
                	for cl in cells:
                		for c in cl:
                			if c[2] == v:
                				cv.append(c)
                	m = len(cv)
                	if m == 0:
                		continue
                	k = min(d, (m + SUN_PER - 1) // SUN_PER)
                	lists = []
                	for j in range(k):
                		lists.append(cv[j * m // k:(j + 1) * m // k])
                	spawn_node(0, k, k, (sun_cut_job, lists, v))
                """)
        e.blank()

        e.raw(f"""
        SUN_STRIP = {cfg.sun_strip}
        SUN_COLS = 2
        SUN_WET = 1.0
        SUN_WN = 4
        SUN_WRES = 0
        SUN_GRADED = True
        SUN_WSAFE = 1.06
        SUN_DINO = True
        SUN_MARGIN = 1.03
        SUN_SLACK = 0
        SUN_NEW = {cfg.sun_new}
        SUN_PER = 1
        SUN_BLK = 16
        SUN_MINP = 0
        SUN_SEEDS = 100


        def sun_dist(x0, y0, x1, y1, w, n):
        	dx = (x1 - x0) % w
        	if dx > w - dx:
        		dx = w - dx
        	dy = (y1 - y0) % n
        	if dy > n - dy:
        		dy = n - dy
        	return dx + dy
        """)
        e.blank()

        with e.def_("sun_plant2", "i, d, wet, b"):
            e.raw("""
            n = get_world_size()
            w = width()
            by = []
            for v in range(16):
            	by.append([])
            ready = 0
            minp = 0
            gm = 8.1
            if num_unlocked(Unlocks.Mazes) >= 4:
            	minp = SUN_MINP
            	gm = 8.4
            N = w * n
            lo = i * N // d
            hi = (i + 1) * N // d
            if d <= w:
            	cs = my_cols(i, d)
            	lo = cs[0] * n
            	hi = lo + len(cs) * n
            if b > 0 and hi > lo + b:
            	hi = lo + b
            cl = []
            """)
            with e.if_("SUN_BLK > 0 and d >= SUN_BLK and w == n"):
                grid_block_bounds(e, "d", "bj")
                e.raw("""
                sx = get_pos_x()
                sy = get_pos_y()
                fx = i > 0 and min((x1 - 1 - sx) % w, (sx - (x1 - 1)) % w) < min((x0 - sx) % w, (sx - x0) % w)
                fy = i > 0 and min((y1 - 1 - sy) % n, (sy - (y1 - 1)) % n) < min((y0 - sy) % n, (sy - y0) % n)
                xr = range(x0, x1)
                if fx:
                	xr = range(x1 - 1, x0 - 1, -1)
                k_col = 0
                for x in xr:
                	if (k_col % 2 == 0) != fy:
                		for y in range(y0, y1):
                			cl.append((x, y))
                	else:
                		for y in range(y1 - 1, y0 - 1, -1):
                			cl.append((x, y))
                	k_col += 1
                if b > 0 and len(cl) > b:
                	cl = cl[:b]
                """)
            with e.else_():
                e.raw("""
                if d <= w and b == 0:
                	x0 = cs[0]
                	x1 = cs[-1]
                	sx = get_pos_x()
                	sy = get_pos_y()
                	fx = i > 0 and min((x1 - sx) % w, (sx - x1) % w) < min((x0 - sx) % w, (sx - x0) % w)
                	xr = range(x0, x1 + 1)
                	if fx:
                		xr = range(x1, x0 - 1, -1)
                	k_col = 0
                	if i > 0:
                		for x in xr:
                			if k_col % 2 == 0:
                				for _dy in range(n):
                					cl.append((x, (sy + _dy) % n))
                			else:
                				for _dy in range(n - 1, -1, -1):
                					cl.append((x, (sy + _dy) % n))
                			k_col += 1
                	else:
                		for x in xr:
                			if (x - x0) % 2 == 0:
                				for y in range(n):
                					cl.append((x, y))
                			else:
                				for y in range(n - 1, -1, -1):
                					cl.append((x, y))
                else:
                	for c in range(lo, hi):
                		x = c // n
                		y = c % n
                		if d > w and x % 2 == 1:
                			y = n - 1 - y
                		cl.append((x, y))
                """)
            e.raw("""
            act_p = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
            if num_items(Items.Power) > 0:
            	act_p = act_p / 2
            act_pm = act_p * SUN_MARGIN
            if d >= 16:
            	step_p = act_p * (len(cl) * 2 / 9 + 7)
            	pl_per = act_p * 5.0
            else:
            	step_p = act_p * (len(cl) * 2 / 9 + 3)
            	pl_per = act_p * 2.6
            ci = len(cl)
            for xy in cl:
            	x = xy[0]
            	y = xy[1]
            	go_n(x, y, n)
            	ci -= 1
            	if get_entity_type() != Entities.Sunflower:
            		clear_cell()
            		soil()
            		plant(Entities.Sunflower)
            		m = measure()
            		while m != None and m < minp and num_items(Items.Carrot) > SUN_SEEDS:
            			harvest()
            			plant(Entities.Sunflower)
            			m = measure()
            	m = measure()
            	w_cur = get_water()
            	if wet[0] == 2:
            		if m != None and ci < 17 and m >= 11 and w_cur < 0.2 and num_items(Items.Water) >= 1:
            			use_item(Items.Water, 1)
            			w_cur = get_water()
            	elif wet[0] == 3 and m != None:
            		avail_t = wet[1] + ci * pl_per + (15 - m) * step_p
            		w_need = (8.1 / avail_t - 1.0) / 4.0
            		if w_need < wet[3]:
            			w_need = wet[3]
            		if w_need > 1.0:
            			w_need = 1.0
            		if w_need > w_cur + 0.02:
            			k = (w_need - w_cur + 0.24) // 0.25
            			if k > 4:
            				k = 4
            			if k >= 1 and num_items(Items.Water) >= k + wet[2]:
            				use_item(Items.Water, k)
            				w_cur = get_water()
            	t = get_time() + gm / (1 + 4.0 * w_cur)
            	if t > ready:
            		ready = t
            	if m != None:
            		by[m].append((x, y, t))
            c = 1 * N // d
            if d <= w:
            	c = (my_cols(0, d)[-1] + 1) * n
            if b > 0 and c > b:
            	c = b
            c -= 1
            cx = c // n
            cy = c % n
            if (d > w or b == 0) and cx % 2 == 1:
            	cy = n - 1 - cy
            if SUN_BLK > 0 and d >= SUN_BLK and w == n:
            	gy = 1
            	while (gy + 1) * (gy + 1) <= d:
            		gy += 1
            	while d % gy != 0:
            		gy -= 1
            	gx = d // gy
            	y1 = n // gy
            	x1 = w // gx
            	cx = x1 - 1
            	cy = y1 - 1
            	if (x1 - 1) % 2 == 1:
            		cy = 0
            	if b > 0 and b < x1 * y1:
            		k = b - 1
            		cx = k // y1
            		cy = k % y1
            		if cx % 2 == 1:
            			cy = y1 - 1 - cy
            plan = []
            for v in range(15, 6, -1):
            	left = by[v]
            	route = []
            	walk = 0
            	work = 0
            	rend = 0
            	while len(left) > 0:
            		bj = 0
            		bd = 999
            		for j in range(len(left)):
            			c = left[j]
            			dd = sun_dist(cx, cy, c[0], c[1], w, n)
            			if dd < bd:
            				bd = dd
            				bj = j
            		c = left.pop(bj)
            		if len(route) == 0:
            			walk = bd
            			rend = c[2] + act_pm
            		else:
            			work += bd
            			rend = rend + (bd + 1) * act_pm
            			if c[2] + act_pm > rend:
            				rend = c[2] + act_pm
            		work += 1
            		route.append((c[0], c[1]))
            		cx = c[0]
            		cy = c[1]
            	plan.append((route, walk, work, rend))
            return (plan, ready)
            """)
        e.blank()

        with e.def_("sun_cut2", "i, d, a"):
            with e.primitive("concurrency", "zero_handoff_chain", "sun_cut2 -> mz_life"):
                e.raw("""
                n = get_world_size()
                plans = a[0]
                T = a[1]
                plan = plans[i]
                mz = a[3]
                for li in range(a[2]):
                	route = plan[li][0]
                	until = T[li]
                	for k in range(len(route)):
                		c = route[k]
                		go_n(c[0], c[1], n)
                		if k == 0:
                			while get_time() < until:
                				pass
                		if mz == None:
                			while not can_harvest():
                				pass
                			harvest()
                		else:
                			e = get_entity_type()
                			while e == Entities.Sunflower and not can_harvest():
                				e = get_entity_type()
                			if e == Entities.Sunflower:
                				harvest()
                if mz != None:
                	mz_life(mz[0][i], mz[1], mz[2], mz[3], mz[4], mz[5])
                """)
        e.blank()

        with e.def_("power_round2", "n"):
            e.raw("""
            d = drones()
            if width() > 1:
            	d = min(max_drones(), width() * get_world_size())
            b = 0
            nf = n
            if SUN_TARGET > 0 and SUN_PART:
            	k = (SUN_TARGET - num_items(Items.Power) + d * SUN_PDR) // (8 * lvl_mult(Unlocks.Sunflowers)) + 12
            	b = k // d + 1
            	nf = min(n, b * d)
            w_av = num_items(Items.Water)
            w_r = 20
            if num_unlocked(Unlocks.Dinosaurs) > 0 or num_unlocked(Unlocks.Mazes) >= 4 or get_world_size() >= 16 or (get_world_size() == 12 and d == 4):
            	w_r = SUN_WRES
            if w_av <= w_r + 12 and d == 2:
            	wet = [2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            else:
            	av = w_av - w_r
            	if av < 0:
            		av = 0
            	if get_world_size() == 12 and d == 4 and av >= 35:
            		g_t = 1.62
            	elif av >= nf * 0.8:
            		g_t = 1.62
            	elif av >= nf * 0.45:
            		g_t = 2.15
            		if get_world_size() >= 16 and num_unlocked(Unlocks.Cactus) < 3:
            			if av < 145:
            				g_t = 3.1
            			elif av < 190:
            				g_t = 2.8
            	elif av >= nf * 0.2:
            		g_t = 2.9
            	else:
            		g_t = 3.8
            	w_fl = 0.0
            	if num_unlocked(Unlocks.Dinosaurs) >= 5 and av >= nf * 3.5:
            		w_fl = 1.0
            	elif d >= 16 and num_unlocked(Unlocks.Dinosaurs) == 0 and get_world_size() < 16 and av >= nf * 2.2:
            		w_fl = 0.5
            	wet = [3, g_t, w_r, w_fl]
            res = spawn_node(0, d, d, (sun_plant2, wet, b))
            if SUN_DINO and SUN_TARGET == 0 and get_world_size() >= 16 and SN != get_world_size():
            	dino_setup()
            d = len(res)
            act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
            if num_items(Items.Power) > 0:
            	act = act / 2
            act = act * SUN_MARGIN
            plans = []
            ready = 0
            for r in res:
            	plans.append(r[0])
            	if r[1] > ready:
            		ready = r[1]
            cnt = []
            tot = 0
            for li in range(9):
            	c = 0
            	for i in range(d):
            		c += len(plans[i][li][0])
            	cnt.append(c)
            	tot += c
            L = 9
            if SUN_TARGET > 0:
            	gain = num_items(Items.Power) - d * 0.5 * (ready - get_time() + 3)
            	per = 8 * lvl_mult(Unlocks.Sunflowers)
            	L = 0
            	while L < 9 and gain < SUN_TARGET:
            		gain += per * cnt[L]
            		L += 1
            else:
            	cut_tot = tot
            	while L > 0 and tot - cut_tot < 9:
            		L -= 1
            		cut_tot -= cnt[L]
            mz_asg = None
            mz_last = None
            if SUN_MZ != None and d == len(SUN_MZ[2]) and d == MZ_GXS * MZ_GXS:
            	global SUN_MZ_DONE
            	SUN_MZ_DONE = True
            	n2 = get_world_size()
            	st = SUN_MZ[2]
            	w = width()
            	mz_last = []
            	for i in range(d):
            		c = (0, 0)
            		for li in range(L):
            			r = plans[i][li][0]
            			if len(r) > 0:
            				c = r[-1]
            		mz_last.append(c)
            	gx = MZ_GXS
            	gy = d // gx
            	mz_asg = []
            	for i in range(d):
            		mz_asg.append(-1)
            	used = {}
            	for i in range(d):
            		j = (mz_last[i][0] * gx // n2) + (mz_last[i][1] * gy // n2) * gx
            		if j < d and not (j in used):
            			mz_asg[i] = j
            			used[j] = True
            	j = 0
            	for i in range(d):
            		if mz_asg[i] < 0:
            			while j in used:
            				j += 1
            			mz_asg[i] = j
            			used[j] = True
            	for i in range(d):
            		if mz_asg[i] == 0:
            			mz_asg[i] = mz_asg[0]
            			mz_asg[0] = 0
            est = 0.03 + d * 0.022
            if mz_asg != None:
            	est += 0.06
            t_ref = get_time()
            T = [0]
            d_pad = 4
            if d <= 4:
            	d_pad = 2
            now = t_ref + est + d_pad * act
            ts = []
            for i in range(d):
            	ts.append(now)
            slack_t = SUN_SLACK * act
            for li in range(L):
            	tv = T[li]
            	f = tv
            	some = False
            	for i in range(d):
            		c = plans[i][li]
            		if len(c[0]) == 0:
            			continue
            		some = True
            		ti = ts[i] + c[1] * act
            		if ti < tv:
            			ti = tv
            		ti = ti + c[2] * act
            		if c[3] > ti:
            			ti = c[3]
            		ts[i] = ti
            		if ti > f:
            			f = ti
            	if some:
            		T.append(f + slack_t)
            	else:
            		T.append(tv)
            mz = None
            """)
            with e.primitive("vm_lowering", "dead_flag_fold", f"fast_pr5={cfg.fast_pr5}"):
                if cfg.fast_pr5:
                    e.raw("""
                    if mz_asg != None:
                    	start_at = 0
                    	act0 = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed)) / 2
                    	for i in range(d):
                    		x = st[mz_asg[i]]
                    		t = ts[i] + act0 * (sun_dist(mz_last[i][0], mz_last[i][1], x % n2, x // n2, w, n2) + MZ_SUNW)
                    		if t > start_at:
                    			start_at = t
                    	rem = get_time() - (t_ref + est)
                    	if rem != 0:
                    		for li in range(1, len(T)):
                    			T[li] = T[li] + rem
                    		start_at = start_at + rem
                    	mz = (mz_asg, SUN_MZ[0], SUN_MZ[1], st, start_at, SUN_MZ[3])
                    else:
                    	rem = get_time() - (t_ref + est)
                    	if rem != 0:
                    		for li in range(1, len(T)):
                    			T[li] = T[li] + rem
                    """)
                else:
                    e.raw("""
                    dt = get_time() - t_ref
                    if dt > 0:
                    	for li in range(1, len(T)):
                    		T[li] = T[li] + dt
                    	for i in range(d):
                    		ts[i] = ts[i] + dt
                    if mz_asg != None:
                    	start_at = 0
                    	act0 = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed)) / 2
                    	for i in range(d):
                    		x = st[mz_asg[i]]
                    		t = ts[i] + act0 * (sun_dist(mz_last[i][0], mz_last[i][1], x % n2, x // n2, w, n2) + MZ_SUNW)
                    		if t > start_at:
                    			start_at = t
                    	dt2 = get_time() - (t_ref + dt)
                    	if dt2 > 0:
                    		for li in range(1, len(T)):
                    			T[li] = T[li] + dt2
                    		start_at = start_at + dt2
                    	mz = (mz_asg, SUN_MZ[0], SUN_MZ[1], st, start_at, SUN_MZ[3])
                    """)
            e.line("fan(sun_cut2, 0, d, d, (plans, T, L, mz))")
        e.blank()

        e.raw("""
        MZ_TPF = 0.21
        SUN_PAD = 150
        SUN_TARGET = 0
        SUN_PART = True
        SUN_PDR = 4
        PW_LATE = 100
        PW_MARGIN = 0.74
        """)
        e.blank()

        with e.def_("power_mini"):
            e.raw("""
            n = get_world_size()
            w = width()
            bk = []
            for _ in range(16):
            	bk.append([])
            cnt = 0
            miss = []
            nw = n * w
            cx = get_pos_x()
            cy = get_pos_y()
            for i in range(w):
            	for k in range(n):
            		e = get_entity_type()
            		if e == Entities.Sunflower:
            			m = measure()
            			bk[m].append((cx, cy, 0))
            			cnt += 1
            		else:
            			if e != None:
            				harvest()
            			if num_items(Items.Carrot) >= 1:
            				if get_ground_type() != Grounds.Soil:
            					till()
            				if plant(Entities.Sunflower):
            					m = measure()
            					cnt += 1
            					wv = get_water()
            					if m >= 12 and cnt >= nw - 14 and wv < 0.25 and num_items(Items.Water) >= 5:
            						use_item(Items.Water)
            						wv += 0.25
            					bk[m].append((cx, cy, get_time() + 7.0 / (1 + 4 * wv)))
            			else:
            				miss.append((cx, cy))
            		if k < n - 1:
            			move(North)
            			cy = (cy + 1) % n
            	move(East)
            	cx = (cx + 1) % w
            if len(miss) > 0 and cnt < nw:
            	for pos in miss:
            		if cnt >= nw or num_items(Items.Carrot) < 1:
            			break
            		go_n(pos[0], pos[1], n)
            		cx = pos[0]
            		cy = pos[1]
            		if get_ground_type() != Grounds.Soil:
            			till()
            		if plant(Entities.Sunflower):
            			m = measure()
            			cnt += 1
            			bk[m].append((cx, cy, get_time() + 7.0))
            m = 15
            """)
            with e.while_("cnt >= PM_MIN"):
                e.raw("""
                while len(bk[m]) == 0:
                	m -= 1
                b = bk[m]
                now = get_time()
                bi = 0
                bd = 999
                br = 999999999
                have_ripe = False
                for j in range(len(b)):
                	q = b[j]
                	r = q[2]
                	if r <= now:
                		dx = (q[0] - cx) % w
                		if dx > w - dx:
                			dx = w - dx
                		dy = (q[1] - cy) % n
                		if dy > n - dy:
                			dy = n - dy
                		dd = dx + dy
                		if (not have_ripe) or dd < bd:
                			have_ripe = True
                			bd = dd
                			bi = j
                	elif not have_ripe:
                		if r < br:
                			br = r
                			bi = j
                mp = b.pop(bi)
                mx = mp[0]
                my = mp[1]
                """)
                emit_torus_move_axis(e, "dx", "mx", "cx", "w", "East", "West")
                emit_torus_move_axis(e, "dy", "my", "cy", "n", "North", "South")
                e.line("cx = mx")
                e.line("cy = my")
                with e.if_("not can_harvest() and num_items(Items.Water) >= 1"):
                    e.line("use_item(Items.Water)")
                spin_wait(e, "not can_harvest()")
                e.line("harvest()")
                e.line("cnt -= 1")
        e.blank()

        e.raw("""
        PM_LO = 10
        PM_MIN = 10


        def power_check():
        	if num_unlocked(Unlocks.Sunflowers) > 0 and drones() == 1 and width() * get_world_size() >= 12:
        		if num_items(Items.Power) < PM_LO:
        			power_mini()
        		return
        	if num_unlocked(Unlocks.Sunflowers) == 0 or width() < 6 or (SUN_STRIP and drones() == 1):
        		return
        	lim = 50 * drones()
        	if drones() <= 2:
        		lim = 20 * drones()
        	elif max_drones() >= 16:
        		lim = 260
        	if get_world_size() >= 16 and num_unlocked(Unlocks.Cactus) < 3:
        		lim = 1500
        	elif num_unlocked(Unlocks.Dinosaurs) >= 1 or num_unlocked(Unlocks.Mazes) >= 4:
        		lim = PW_LATE
        	if num_unlocked(Unlocks.Mazes) >= 5:
        		if num_items(Items.Bone) > 0:
        			lim = 115
        		else:
        			lim = 145
        	if num_items(Items.Power) < lim:
        		global SUN_TARGET
        		if drones() == 4 and get_world_size() == 12:
        			SUN_TARGET = 1000
        		elif num_unlocked(Unlocks.Mazes) >= 5:
        			if num_items(Items.Bone) > 0:
        				SUN_TARGET = 1020
        			else:
        				SUN_TARGET = 1160
        		power_round()
        		SUN_TARGET = 0
        """)
        e.blank()
