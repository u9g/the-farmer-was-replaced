"""Shared maze subsystem meta-generator (`mz_explore3`, `mz_serve_1d`, `mz_serve3`, `mz_split*`, `maze_round`).

Demonstrates reusable graph/concurrency lowering macros across the 2,480-line maze subsystem:
  1. `tree_lca_walk`: unifies all spanning-tree LCA walks (`move_only`, `interrupt_own`, `interrupt_t`).
  2. `probe_maze_cell`: unifies the 7 repeated wall-probing blocks across `mz_serve3`.
  3. `_emit_return_probe_and_relax`: unifies the two ~100-line return-to-home probe + BFS
     path-relaxation blocks (own-treasure return & raced-treasure return) in `mz_serve3`.
  4. `_emit_1d_probe_step`: unifies the duplicated up/down shortcut probing loops in `mz_serve_1d`.
  5. `chk_md_wait`: unifies all 3 Megafarm-split-aware wait loops in `mz_serve3`.
  6. `_emit_explore_dir_check`: unifies the 4 directional neighbor checks in `mz_explore3`.
"""

from __future__ import annotations

from .ir import (
    Emitter,
    chk_md_wait,
    probe_maze_cell,
    spin_wait,
    tree_lca_walk,
)


def _emit_1d_probe_step(e: Emitter) -> None:
    """Shared shortcut wall-probe step for `mz_serve_1d` (used in both up & down walks)."""
    with e.primitive("domain_policy", "maze_1d_probe_step", "up/down walk"):
        e.raw("""
        pr = prb[cur]
        if pr != None:
        	got = False
        	for d in pr:
        		if can_move(d):
        			got = True
        			k2 = d2k[d]
        			y = cur + dd[k2]
        			adj[cur].append(k2)
        			adj[y].append(bk[k2])
        			new_u = cur
        			py_p = prb[y]
        			if py_p != None:
        				rd2 = rdirs[k2]
        				for j2 in range(len(py_p)):
        					if py_p[j2] == rd2:
        						py_p.pop(j2)
        						break
        				if len(py_p) == 0:
        					prb[y] = None
        	if got:
        		keep = []
        		ax = adj[cur]
        		for d in pr:
        			if not (d2k[d] in ax):
        				keep.append(d)
        		if len(keep) > 0:
        			prb[cur] = keep
        		else:
        			prb[cur] = None
        """)


def _emit_bfs_relax_paths(e: Emitter, src_list: str, interrupt_action: str) -> None:
    """Primitive: incremental BFS shortest-path relaxation after maze walls break."""
    with e.primitive("domain_policy", "maze_bfs_relax", src_list):
        e.line("adj = MZ_ADJ")
        e.line("q = []")
        with e.for_("x2", src_list):
            with e.if_("x2 in paths"):
                e.line("lx2 = len(paths[x2])")
                with e.for_("k", "adj[x2]"):
                    e.line("y = x2 + dd[k]")
                    with e.if_("not (y in paths)"):
                        with e.if_("lx2 < race"):
                            e.line("paths[y] = paths[x2] + [k]")
                            e.line("q.append(y)")
                    with e.elif_("lx2 + 1 < len(paths[y])"):
                        e.line("paths[y] = paths[x2] + [k]")
                        e.line("q.append(y)")
                    with e.elif_("len(paths[y]) + 1 < lx2"):
                        e.line("paths[x2] = paths[y] + [bk[k]]")
                        e.line("lx2 = len(paths[x2])")
                        e.line("q.append(x2)")
        e.line("j = 0")
        if interrupt_action == "flag":
            e.line("intr_p = False")
        with e.while_("j < len(q)"):
            with e.if_("j % 2 == 0"):
                e.line("t3 = measure()")
                with e.if_("t3 in own_t"):
                    if interrupt_action == "requeue_wk":
                        with e.for_("x2", "wk"):
                            e.line("pend_wk.append(x2)")
                    else:
                        e.line("intr_p = True")
                    e.line("pref_t = t3")
                    e.line("break")
            e.line("x2 = q[j]")
            e.line("j += 1")
            e.line("px = paths[x2]")
            e.line("L = len(px) + 1")
            with e.for_("k", "adj[x2]"):
                e.line("y = x2 + dd[k]")
                with e.if_("not (y in paths)"):
                    with e.if_("L <= race"):
                        e.line("paths[y] = px + [k]")
                        e.line("q.append(y)")
                with e.elif_("L < len(paths[y])"):
                    e.line("paths[y] = px + [k]")
                    e.line("q.append(y)")
        e.line("MZ_PATH = paths")
        e.line("MZ_SC = True")


def _emit_return_probe_and_relax(e: Emitter) -> None:
    """Primitive: interruptible walk home along `paths[c]` while probing walls & relaxing BFS."""
    with e.primitive("domain_policy", "maze_return_probe_relax", "paths[c] -> home"):
        e.line("p = paths[c]")
        e.line("x = c")
        e.line("got = False")
        e.line("got_x = -1")
        def _mark_hit() -> None:
            e.line("got = True")
            e.line("got_x = x")
        probe_maze_cell(e, "x", _mark_hit)
        e.line("wk = [x]")
        e.line("brk = False")
        e.line("lp1 = len(p) - 1")
        with e.for_("i", "range(lp1, -1, -1)"):
            e.line("k = p[i]")
            e.line("move(rdirs[k])")
            e.line("x -= dd[k]")
            e.line("wk.append(x)")
            e.line("t2 = measure()")
            with e.if_("t2 == None"):
                e.line("brk = True")
                e.line("break")
            with e.if_("t2 != nt and t2 in own_t"):
                e.line("brk = True")
                e.line("pref_t = t2")
                e.line("break")
            probe_maze_cell(e, "x", _mark_hit)
        with e.if_("got"):
            with e.if_("is_m2"):
                with e.if_("got_x >= 0"):
                    e.line("lm_brk += 1")
                    e.line("sc_re += 1")
                    with e.if_("len(lm8) < lm_cap or lm_brk >= 1"):
                        e.line("lm_brk = 0")
                        e.line("lm8_pend.append(got_x)")
            with e.else_():
                e.line("sc_re += 1")
            with e.if_("brk or (measure() in own_t)"):
                with e.for_("x2", "wk"):
                    e.line("pend_wk.append(x2)")
                e.line("MZ_SC = True")
            with e.else_():
                _emit_bfs_relax_paths(e, "wk", interrupt_action="requeue_wk")
        e.line("cur = x")


def _emit_explore_dir_check(e: Emitter, k: int, d_name: str, nc_expr: str, bias_cond: str) -> None:
    """Primitive `@unroll`: directional neighbor check inside multi-drone `mz_explore3`."""
    with e.if_(f"b != {k} and can_move({d_name})"):
        e.line(f"nc = {nc_expr}")
        with e.if_("not (nc in dp)"):
            with e.if_("nc in si"):
                e.line(f"pd[nc] = {k}")
                e.line("dp[nc] = nd + 1")
                e.line(f"adj[c].append({k})")
                e.line(f"adj[nc] = [bk[{k}]]")
                e.line("found.append(nc)")
                e.line("hit = True")
                with e.if_("si[nc] < me"):
                    e.line("tie = True")
            with e.elif_(bias_cond):
                e.line(f"ks2.append({k})")
            with e.else_():
                e.line(f"ks.append({k})")


def emit_maze(e: Emitter) -> None:
    with e.subsystem("maze"):
        e.section("shared mazes (tree+shortcut mapping, 1-median home, landmark/APSP routing)")
        e.raw(f"""
        DIRS = [North, East, South, West]
        DX = [0, 1, 0, -1]
        DY = [1, 0, -1, 0]
        BACK = [2, 3, 0, 1]
        RDIRS = [South, West, North, East]
        DD = [0, 1, 0, -1]
        MAZE_SECS = 90
        POLY_FARM = True
        WET_PK = True
        WET_POLY = True

        MZ_N = 0
        MZ_ME = 0
        MZ_PD = {{}}
        MZ_DP = {{}}
        MZ_OWN = {{}}
        MZ_ROOT = 0
        MZ_PARK = 0
        MZ_CUR = 0
        MZ_PATH = {{}}
        MZ_ADJ = {{}}
        MZ_PROBE = {{}}
        MZ_SHORT = True
        MZ_ORDER = -1
        MZ_RACE = 4
        MZ_PRUNE = True
        MZ_RACE2 = 0
        MZ_PRUNE_MIN = 2
        MZ_LOST = 3.0
        MZ_GX = 1
        MZ_GY = 1
        MZ_WAIT = 3
        MZ_RESCUE = 1.0
        MZ_PARKING = True
        MZ_PARK_MIN = 2
        MZ_NEXT = True
        MZ_EXP_USE = 99
        MZ_COST = 0
        MZ_GOAL = 0
        MZ_NEXT2 = True
        MZ_VIA = True
        MZ_UP = 0
        MZ_EARLY = 4
        MZ_RESCUE_E = 0.2
        MZ_ADOPT = 4
        MZ_AFTER_SUN = True
        SUN_MZ = None
        SUN_MZ_DONE = False
        MZ_SUNW = 0
        MZ_GXS = 4
        MZ_BUY = 0
        MZ_SPENT = 0
        MZ_MD = 0
        MZ_KID = None
        MERGE_MF = {e.config.merge_mf}
        MZ_SC = False
        MZ_HEAL = True
        MZ_HOME = True
        MZ_HEALN = 24
        MZ_PRX = 24
        MZ_HALF = 2
        """)
        e.blank()

        # 1-drone maze server (uses tree LCA + landmark shortcuts + shared probe step)
        with e.def_("mz_serve_1d", "goal, per, cost, g0"):
            e.raw("""
            global MZ_CUR
            n = MZ_N
            nn = n * n
            dd = DD
            dirs = DIRS
            bk = BACK
            d2k = {North: 0, East: 1, South: 2, West: 3}
            pd = MZ_PD
            dp = MZ_DP
            adj = MZ_ADJ
            prb = []
            for x in range(nn):
            	px = x % n
            	py = x // n
            	ax = adj[x]
            	pr = []
            	if py < n - 1 and not (0 in ax):
            		pr.append(North)
            	if px < n - 1 and not (1 in ax):
            		pr.append(East)
            	if py > 0 and not (2 in ax):
            		pr.append(South)
            	if px > 0 and not (3 in ax):
            		pr.append(West)
            	if len(pr) > 0:
            		prb.append(pr)
            	else:
            		prb.append(None)
            rdirs = RDIRS
            lim = g0 + 300 * per
            cur = MZ_CUR
            solves = 0
            rr_cnt = 0
            lms = []
            """)
            with e.while_("True"):
                e.raw("""
                t = measure()
                if t == None:
                	MZ_CUR = cur
                	if num_items(Items.Gold) >= goal:
                		return 0
                	return 1
                c = t[0] + t[1] * n
                new_u = -1
                a = cur
                b = c
                da = dp[a]
                db = dp[b]
                up = []
                down = []
                while da > db:
                	k = pd[a]
                	up.append(k)
                	a -= dd[k]
                	da -= 1
                while db > da:
                	k = pd[b]
                	down.append(k)
                	b -= dd[k]
                	db -= 1
                while a != b:
                	k = pd[a]
                	up.append(k)
                	a -= dd[k]
                	k = pd[b]
                	down.append(k)
                	b -= dd[k]
                best_d = len(up) + len(down)
                if best_d > 4 and len(lms) > 0:
                	best_lm = None
                	for lm in lms:
                		d2 = lm[0]
                		dv = d2[cur] + d2[c]
                		if dv < best_d:
                			best_d = dv
                			best_lm = lm
                	if best_lm != None:
                		p2 = best_lm[1]
                		up = []
                		down = []
                		a = cur
                		while p2[a] >= 0:
                			k = p2[a]
                			up.append(k)
                			a -= dd[k]
                		b = c
                		while p2[b] >= 0:
                			k = p2[b]
                			down.append(k)
                			b -= dd[k]
                		while len(up) > 0 and len(down) > 0 and up[-1] == down[-1]:
                			up.pop()
                			down.pop()
                """)
                with e.if_("solves >= 6 and solves < 44 and (solves % 2 == 0)"):
                    with e.for_("k", "up"):
                        e.line("move(rdirs[k])")
                        e.line("cur -= dd[k]")
                        _emit_1d_probe_step(e)
                    with e.for_("i", "range(len(down) - 1, -1, -1)"):
                        e.line("k = down[i]")
                        e.line("move(dirs[k])")
                        e.line("cur += dd[k]")
                        _emit_1d_probe_step(e)
                with e.else_():
                    with e.for_("k", "up"):
                        e.line("move(rdirs[k])")
                    with e.for_("i", "range(len(down) - 1, -1, -1)"):
                        e.line("move(dirs[down[i]])")
                    e.line("cur = c")
                e.raw("""
                if new_u >= 0 and rr_cnt < 6:
                	rr_cnt += 1
                	lms.append((dp, pd))
                	dp = []
                	pd = []
                	for i in range(nn):
                		dp.append(-1)
                		pd.append(-1)
                	dp[new_u] = 0
                	q = [new_u]
                	qi = 0
                	while qi < len(q):
                		x = q[qi]
                		qi += 1
                		d1 = dp[x] + 1
                		for k in adj[x]:
                			y = x + dd[k]
                			if dp[y] < 0:
                				dp[y] = d1
                				pd[y] = k
                				q.append(y)
                solves += 1
                if num_items(Items.Gold) + per >= goal:
                	if get_entity_type() == Entities.Treasure:
                		harvest()
                	return 0
                if not use_item(Items.Weird_Substance, cost):
                	g = num_items(Items.Gold)
                	if (g >= lim or num_items(Items.Weird_Substance) < cost) and get_entity_type() == Entities.Treasure:
                		harvest()
                		if num_items(Items.Gold) > g:
                			MZ_CUR = cur
                			return 2
                """)
        e.blank()

        # Multi-drone maze server (uses tree_lca_walk, probe_maze_cell, _emit_return_probe_and_relax, chk_md_wait)
        with e.def_("mz_serve3", "goal, per, cost, g0, park"):
            e.raw("""
            if not park:
            	return mz_serve_1d(goal, per, cost, g0)
            global MZ_CUR
            global MZ_LAZY
            global MZ_PATH
            global MZ_SC
            global MZ_PARK
            n = MZ_N
            dd = DD
            dirs = DIRS
            rdirs = RDIRS
            bk = BACK
            own = MZ_OWN
            known = MZ_DP
            paths = MZ_PATH
            home = MZ_PARK
            race = MZ_RACE
            prb = MZ_PROBE
            lim = g0 + 300 * per
            cur = MZ_CUR
            own_t = {}
            for ox_i in own:
            	own_t[(ox_i % n, ox_i // n)] = ox_i
            pref_t = None
            t = measure()
            """)
            with e.if_("t == None or not (t in own_t)"):
                with e.if_("cur != home"):
                    tree_lca_walk(e, "cur", "home", suffix="_w", mode="interrupt_own")
            e.raw("""
            last_t = None
            last = -1
            seen = 0
            adopt = -1
            pend_wk = []
            lp_q = None
            lp_i = 0
            lp_p = None
            lp_race = race
            hp_cnt = 0
            is_m2 = n == 8
            is_m4 = n == 16
            use_med = n >= 12
            chk_md = MZ_MD > 0
            sp_chk = False
            if is_m2:
            	lm8 = []
            	lm8_pend = []
            	lm_cap = 12
            	lm_rot = 0
            	lm_brk = 0
            	sc_re = 0
            	med_cnt = 0
            	med_st = 0
            	med_q = None
            	med_best_v = home
            	ap_p = {}
            else:
            	if chk_md:
            		buy_md = MZ_BUY > 0 and MZ_ME == 0
            	elif n == 12 and max_drones() == 8 and len(own) >= 24:
            		sp_chk = True
            		sp_t = get_time() + 1.5 + max(0, 60 - len(own)) * 0.04
            	sc_re = 0
            	med_cnt = 0
            	med_st = 0
            	if MZ_SC and n == 12 and len(own) >= 6:
            		med_st = 1
            	med_q = None
            	med_best_v = home
            	ap_p = {}
            """)
            with e.while_("True"):
                e.raw("""
                if chk_md:
                	if MZ_BUY > 0 and MZ_ME == 0 and num_items(Items.Gold) >= MZ_BUY:
                		unlock(Unlocks.Megafarm)
                		log("MZ bought " + str(num_unlocked(Unlocks.Megafarm)))
                	if max_drones() > MZ_MD:
                		MZ_CUR = cur
                		return 3
                if pref_t != None:
                	t = pref_t
                	pref_t = None
                else:
                	t = measure()
                	if t == None:
                		MZ_CUR = cur
                		if num_items(Items.Gold) >= goal:
                			return 0
                		return 1
                """)
                # ULTRA-FAST PATH: treasure in own territory
                with e.if_("t in own_t"):
                    e.raw("""
                    c = own_t[t]
                    last = c
                    last_t = t
                    if cur == home and c in paths:
                    	for k in paths[c]:
                    		move(dirs[k])
                    	cur = c
                    elif use_med and c in ap_p and cur in ap_p[c]:
                    	_ap = ap_p[c]
                    	_z = cur
                    	while _z != c:
                    		_kk = _ap[_z]
                    		move(rdirs[_kk])
                    		_z -= dd[_kk]
                    	cur = c
                    elif use_med and cur in ap_p and c in ap_p[cur]:
                    	_ap = ap_p[cur]
                    	_st = []
                    	_z = c
                    	while _z != cur:
                    		_kk = _ap[_z]
                    		_st.append(_kk)
                    		_z -= dd[_kk]
                    	for _si in range(len(_st) - 1, -1, -1):
                    		move(dirs[_st[_si]])
                    	cur = c
                    elif MZ_VIA and cur in paths and c in paths:
                    	p = paths[cur]
                    	q = paths[c]
                    	j = 0
                    	m = min(len(p), len(q))
                    	while j < m and p[j] == q[j]:
                    		j += 1
                    	via_d = len(p) + len(q) - 2 * j
                    	best_lm = None
                    	if is_m2 and via_d > 3 and len(lm8) > 0:
                    		bd8 = via_d
                    		for lm in lm8:
                    			d8 = lm[0]
                    			if cur in d8 and c in d8:
                    				dv8 = d8[cur] + d8[c]
                    				if dv8 < bd8:
                    					bd8 = dv8
                    					best_lm = lm
                    	if best_lm != None:
                    """)
                    e._indent += 2
                    tree_lca_walk(e, "cur", "c", pd_expr="best_lm[1]", dp_expr="best_lm[0]", suffix="8", mode="move_only")
                    e._indent -= 2
                    e.raw("""
                    	elif not (MZ_SC and via_d > 4 and mz_walk(cur, c, via_d)):
                    		for i in range(len(p) - 1, j - 1, -1):
                    			move(rdirs[p[i]])
                    		for i in range(j, len(q)):
                    			move(dirs[q[i]])
                    	cur = c
                    else:
                    	mz_walk(cur, c, 9999)
                    	cur = c
                    if num_items(Items.Gold) >= goal:
                    	if get_entity_type() == Entities.Treasure:
                    		harvest()
                    	return 0
                    ok = use_item(Items.Weird_Substance, cost)
                    if ok:
                    	last = -1
                    	last_t = None
                    	if chk_md:
                    		if buy_md and num_items(Items.Gold) >= MZ_BUY:
                    			unlock(Unlocks.Megafarm)
                    			MZ_CUR = cur
                    			return 3
                    		if max_drones() > MZ_MD:
                    			MZ_CUR = cur
                    			return 3
                    else:
                    	g = num_items(Items.Gold)
                    	if (g >= lim or num_items(Items.Weird_Substance) < cost) and get_entity_type() == Entities.Treasure:
                    		harvest()
                    		if num_items(Items.Gold) > g:
                    			MZ_CUR = cur
                    			return 2
                    nt = None
                    """)
                    with e.if_("ok"):
                        e.line("nt = measure()")
                        with e.while_("nt == t"):
                            e.line("nt = measure()")
                        with e.if_("nt in own_t"):
                            with e.if_("is_m2"):
                                def _m2_hit() -> None:
                                    e.line("pend_wk.append(c)")
                                    e.line("lm_brk += 1")
                                    e.line("sc_re += 1")
                                    with e.if_("len(lm8) < lm_cap or lm_brk >= 1"):
                                        e.line("lm_brk = 0")
                                        e.line("lm8_pend.append(c)")
                                    e.line("MZ_SC = True")
                                probe_maze_cell(e, "c", _m2_hit)
                            e.line("pref_t = nt")
                            e.line("continue")
                    with e.if_("c in paths"):
                        _emit_return_probe_and_relax(e)
                    with e.else_():
                        tree_lca_walk(e, "cur", "home", suffix="_w", mode="interrupt_own", exclude_t="nt")
                    e.line("continue")

                # NON-OWN TREASURE PATH
                e.raw("""
                c = t[0] + t[1] * n
                go_for = False
                adj_k = -1
                """)
                with e.if_("c != last"):
                    e.raw("""
                    last = c
                    last_t = t
                    g_now = num_items(Items.Gold)
                    if g_now >= goal:
                    	return 0
                    if g_now > lim:
                    	MZ_CUR = cur
                    	return 1
                    seen = get_time()
                    df = c - cur
                    if df == n:
                    	if can_move(North):
                    		adj_k = 0
                    elif df == -n:
                    	if can_move(South):
                    		adj_k = 2
                    elif df == 1:
                    	if t[0] > 0 and can_move(East):
                    		adj_k = 1
                    elif df == -1:
                    	if t[0] < n - 1 and can_move(West):
                    		adj_k = 3
                    """)
                    with e.if_("adj_k >= 0"):
                        e.line("go_for = True")
                    with e.else_():
                        e.raw("""
                        if MZ_LAZY:
                        	adj = MZ_ADJ
                        	if lp_q == None:
                        		lp_race = race
                        		if len(own) < MZ_PRX:
                        			lp_race = 999
                        		lp_p = {home: []}
                        		lp_q = [home]
                        		lp_i = 0
                        	intr_p = False
                        	while lp_i < len(lp_q):
                        		if lp_i % 2 == 0:
                        			t3 = measure()
                        			if t3 in own_t:
                        				pref_t = t3
                        				intr_p = True
                        				break
                        		x = lp_q[lp_i]
                        		lp_i += 1
                        		px = lp_p[x]
                        		if len(px) >= lp_race and not (x in own):
                        			continue
                        		for k in adj[x]:
                        			y = x + dd[k]
                        			if not (y in lp_p):
                        				lp_p[y] = px + [k]
                        				lp_q.append(y)
                        	if intr_p:
                        		continue
                        	MZ_LAZY = False
                        	MZ_PATH = lp_p
                        	paths = lp_p
                        	lp_q = None
                        """)
                        with e.if_("len(pend_wk) > 0"):
                            _emit_bfs_relax_paths(e, "pend_wk", interrupt_action="flag")
                            with e.if_("intr_p"):
                                e.line("continue")
                            e.line("pend_wk = []")
                        e.line("go_for = cur == home and c in paths and len(paths[c]) <= race")
                        with e.if_("not go_for"):
                            e.raw("""
                            if is_m2:
                            	if len(lm8_pend) > 0:
                            		src8 = lm8_pend.pop()
                            		adj8 = MZ_ADJ
                            		if src8 in adj8:
                            			d8 = {src8: 0}
                            			p8 = {src8: -1}
                            			q8 = [src8]
                            			i8 = 0
                            			intr8 = False
                            			while i8 < len(q8):
                            				if i8 % 2 == 0:
                            					_t8 = measure()
                            					if _t8 != t:
                            						if _t8 in own_t:
                            							pref_t = _t8
                            						intr8 = True
                            						break
                            				x8 = q8[i8]
                            				i8 += 1
                            				dd8 = d8[x8] + 1
                            				for k8 in adj8[x8]:
                            					y8 = x8 + dd[k8]
                            					if not (y8 in d8) and y8 in adj8:
                            						d8[y8] = dd8
                            						p8[y8] = k8
                            						q8.append(y8)
                            			if not intr8:
                            				if len(lm8) < lm_cap:
                            					lm8.append((d8, p8))
                            				else:
                            					lm8[lm_rot] = (d8, p8)
                            					lm_rot = (lm_rot + 1) % lm_cap
                            			else:
                            				lm8_pend.append(src8)
                            """)
                            with e.if_("(not is_m2) or len(lm8_pend) == 0"):
                                e.raw("""
                                if sp_chk:
                                	if num_drones() >= 8:
                                		sp_chk = False
                                	elif get_time() >= sp_t:
                                		MZ_CUR = cur
                                		return 4
                                """)
                                with e.if_("cur == home"):
                                    e.line("hp_cnt += 1")
                                    with e.if_("hp_cnt >= 2"):
                                        e.line("hp_cnt = 0")
                                        def _home_hit() -> None:
                                            e.line("sc_re += 1")
                                            e.line("pend_wk.append(home)")
                                            with e.if_("is_m2"):
                                                e.line("lm8_pend.append(home)")
                                            e.line("MZ_SC = True")
                                        probe_maze_cell(e, "home", _home_hit)
                                    e.raw("""
                                    if len(own) >= 4 and med_cnt < 12:
                                    	if (med_st == 0 and sc_re >= 1 and g_now + 20 * per < goal) or med_st == 1:
                                    		_ad = MZ_ADJ
                                    		med_home_s = 0
                                    		_ok_h = True
                                    		for _v in own:
                                    			if _v in paths:
                                    				med_home_s += len(paths[_v])
                                    			else:
                                    				_ok_h = False
                                    				break
                                    		if _ok_h:
                                    			med_cands = []
                                    			_mc2 = []
                                    			for _v in own:
                                    				if _v != home and _v in _ad and _v in paths:
                                    					_dv = len(_ad[_v])
                                    					if _dv >= 3:
                                    						med_cands.append(_v)
                                    					elif _dv == 2:
                                    						_mc2.append(_v)
                                    			for _v in _mc2:
                                    				med_cands.append(_v)
                                    			med_ci = 0
                                    			med_q = None
                                    			med_best_v = home
                                    			med_best_s = med_home_s
                                    			med_st = 2
                                    		else:
                                    			med_st = 0
                                    			sc_re = 0
                                    	if med_st == 2:
                                    		_ad = MZ_ADJ
                                    		_intr = False
                                    		_own_n = len(own)
                                    		while med_ci < len(med_cands):
                                    			if med_q == None:
                                    				_v0 = med_cands[med_ci]
                                    				med_d = {_v0: 0}
                                    				med_par = {_v0: -1}
                                    				med_q = [_v0]
                                    				med_qi = 0
                                    				med_sm = 0
                                    				med_rem = _own_n - 1
                                    			_pruned = False
                                    			while med_qi < len(med_q) and med_rem > 0:
                                    				_t3 = measure()
                                    				if _t3 != t:
                                    					if _t3 in own_t:
                                    						pref_t = _t3
                                    					_intr = True
                                    					break
                                    				_x = med_q[med_qi]
                                    				med_qi += 1
                                    				_dx = med_d[_x] + 1
                                    				if med_sm + med_rem * _dx >= med_best_s:
                                    					_pruned = True
                                    					break
                                    				for _k in _ad[_x]:
                                    					_y = _x + dd[_k]
                                    					if not (_y in med_d) and _y in _ad:
                                    						med_d[_y] = _dx
                                    						med_par[_y] = _k
                                    						med_q.append(_y)
                                    						if _y in own:
                                    							med_sm += _dx
                                    							med_rem -= 1
                                    							if med_rem == 0:
                                    								break
                                    			if _intr:
                                    				break
                                    			ap_p[med_cands[med_ci]] = med_par
                                    			if not _pruned and med_rem == 0 and med_sm < med_best_s:
                                    				med_best_s = med_sm
                                    				med_best_v = med_cands[med_ci]
                                    			med_q = None
                                    			med_ci += 1
                                    		if _intr:
                                    			continue
                                    		_min_g = len(own) // 5
                                    		if not is_m2:
                                    			_min_g = len(own) // 10
                                    		if _min_g < 1:
                                    			_min_g = 1
                                    		if med_best_v != home and med_best_v in paths and med_home_s - med_best_s >= _min_g:
                                    			med_np = {med_best_v: []}
                                    			med_nq = [med_best_v]
                                    			med_ni = 0
                                    			med_st = 3
                                    		else:
                                    			med_st = 0
                                    			sc_re = 0
                                    	if med_st == 3:
                                    		_ad = MZ_ADJ
                                    		_mr = race
                                    		if len(own) < MZ_PRX:
                                    			_mr = 999
                                    		_intr = False
                                    		while med_ni < len(med_nq):
                                    			_t3 = measure()
                                    			if _t3 != t:
                                    				if _t3 in own_t:
                                    					pref_t = _t3
                                    				_intr = True
                                    				break
                                    			_x = med_nq[med_ni]
                                    			med_ni += 1
                                    			_px = med_np[_x]
                                    			if len(_px) >= _mr and not (_x in own):
                                    				continue
                                    			for _k in _ad[_x]:
                                    				_y = _x + dd[_k]
                                    				if not (_y in med_np) and _y in _ad:
                                    					med_np[_y] = _px + [_k]
                                    					med_nq.append(_y)
                                    		if _intr:
                                    			continue
                                    		med_st = 4
                                    	if med_st == 4:
                                    		if med_best_v in paths and measure() == t:
                                    			_wp = paths[med_best_v]
                                    			_x = cur
                                    			_ab = False
                                    			for _k in _wp:
                                    				move(dirs[_k])
                                    				_x += dd[_k]
                                    				_t2 = measure()
                                    				if _t2 == None or _t2 in own_t:
                                    					if _t2 in own_t:
                                    						pref_t = _t2
                                    					_ab = True
                                    					break
                                    				if chk_md and max_drones() > MZ_MD:
                                    					_ab = True
                                    					break
                                    			cur = _x
                                    			home = med_best_v
                                    			MZ_PARK = home
                                    			paths = med_np
                                    			MZ_PATH = paths
                                    			med_st = 0
                                    			sc_re = 0
                                    			med_cnt += 1
                                    			if _ab:
                                    				continue
                                    		elif not (med_best_v in paths):
                                    			med_st = 0
                                    			sc_re = 0
                                    """)
                with e.elif_("MZ_LOST > 0 and not (c in known) and (c % n) * MZ_GX // n + ((c // n) * MZ_GY // n) * MZ_GX == MZ_ME"):
                    e.line("deadline = seen + MZ_LOST")
                    e.line("lt_p = t")
                    chk_md_wait(e, has_deadline=True, return_on_split=True)
                    e.raw("""
                    if measure() == lt_p:
                    	x = get_pos_x() + get_pos_y() * n
                    	p = mz_seek(c, True)
                    	if get_pos_x() + get_pos_y() * n == c:
                    		use_item(Items.Weird_Substance, cost)
                    		if MZ_HEAL and x in known:
                    			pd = MZ_PD
                    			adj = MZ_ADJ
                    			if not (x in adj):
                    				adj[x] = []
                    			for k in p:
                    				y = x + dd[k]
                    				if not (y in known):
                    					pd[y] = k
                    					known[y] = known[x] + 1
                    				if not (y in adj):
                    					adj[y] = []
                    				if not (k in adj[x]):
                    					adj[x].append(k)
                    					adj[y].append(bk[k])
                    				own[y] = True
                    				own_t[(y % n, y // n)] = y
                    				if x in paths:
                    					if not (y in paths) or len(paths[x]) + 1 < len(paths[y]):
                    						paths[y] = paths[x] + [k]
                    				x = y
                    			st2 = []
                    			todo = [[]]
                    			for k in range(4):
                    				if can_move(dirs[k]) and not ((x + dd[k]) in known):
                    					todo[0].append(k)
                    			left = MZ_HEALN
                    			while len(todo) > 0:
                    				if len(todo[-1]) > 0 and left > 0:
                    					k = todo[-1].pop()
                    					y = x + dd[k]
                    					if y in known or not move(dirs[k]):
                    						continue
                    					left -= 1
                    					pd[y] = k
                    					known[y] = known[x] + 1
                    					adj[x].append(k)
                    					adj[y] = [bk[k]]
                    					own[y] = True
                    					own_t[(y % n, y // n)] = y
                    					if x in paths:
                    						paths[y] = paths[x] + [k]
                    					st2.append(k)
                    					x = y
                    					ks = []
                    					for k2 in range(4):
                    						if k2 != bk[k] and can_move(dirs[k2]) and not ((x + dd[k2]) in known):
                    							ks.append(k2)
                    					todo.append(ks)
                    				else:
                    					todo.pop()
                    					if len(st2) > 0 and len(todo) > 0:
                    						k = st2.pop()
                    						move(rdirs[k])
                    						x -= dd[k]
                    	for i in range(len(p) - 1, -1, -1):
                    		move(rdirs[p[i]])
                    """)
                with e.elif_("c in known"):
                    e.line("deadline = seen + MZ_RESCUE")
                    e.line("is_early = seen < MZ_UP + MZ_EARLY")
                    with e.if_("is_early"):
                        e.line("deadline = seen + MZ_RESCUE_E")
                    e.line("lt_p = t")
                    chk_md_wait(e, has_deadline=True, return_on_split=True)
                    e.line("go_for = measure() == lt_p")
                    with e.if_("go_for and MZ_ADOPT > 0 and not is_early and c in MZ_ADJ"):
                        e.line("adopt = c")
                with e.else_():
                    e.line("lt_p = t")
                    chk_md_wait(e, has_deadline=False, return_on_split=False)
                    e.line("continue")

                with e.if_("go_for"):
                    e.raw("""
                    aborted = False
                    abt_t = None
                    if adj_k >= 0:
                    	move(dirs[adj_k])
                    	adj = MZ_ADJ
                    	if not (c in known):
                    		known[c] = known[cur] + 1
                    		MZ_PD[c] = adj_k
                    	if cur in adj and not (adj_k in adj[cur]):
                    		adj[cur].append(adj_k)
                    		if c in adj:
                    			adj[c].append(bk[adj_k])
                    		else:
                    			adj[c] = [bk[adj_k]]
                    		if cur in paths and not (c in paths) and len(paths[cur]) < race:
                    			paths[c] = paths[cur] + [adj_k]
                    	prev_cur = cur
                    	cur = c
                    elif cur == home and c in paths:
                    	pc = paths[c]
                    	x = cur
                    	step = 0
                    	for k in pc:
                    		if step > 0:
                    			t2 = measure()
                    			if t2 != t:
                    				aborted = True
                    				abt_t = t2
                    				break
                    		move(dirs[k])
                    		x += dd[k]
                    		step += 1
                    	cur = x
                    elif MZ_VIA and cur in paths and c in paths:
                    	p = paths[cur]
                    	q = paths[c]
                    	j = 0
                    	m = min(len(p), len(q))
                    	while j < m and p[j] == q[j]:
                    		j += 1
                    	via_d = len(p) + len(q) - 2 * j
                    	if not (MZ_SC and via_d > 4 and mz_walk(cur, c, via_d)):
                    		x = cur
                    		step = 0
                    		for i in range(len(p) - 1, j - 1, -1):
                    			if step > 0:
                    				t2 = measure()
                    				if t2 != t:
                    					aborted = True
                    					abt_t = t2
                    					break
                    			k = p[i]
                    			move(rdirs[k])
                    			x -= dd[k]
                    			step += 1
                    		if not aborted:
                    			for i in range(j, len(q)):
                    				if step > 0:
                    					t2 = measure()
                    					if t2 != t:
                    						aborted = True
                    						abt_t = t2
                    						break
                    				k = q[i]
                    				move(dirs[k])
                    				x += dd[k]
                    				step += 1
                    		cur = x
                    	else:
                    		cur = c
                    else:
                    	mz_walk(cur, c, 9999)
                    	cur = c
                    """)
                    with e.if_("aborted"):
                        with e.if_("abt_t in own_t"):
                            e.line("pref_t = abt_t")
                        with e.elif_("cur in paths and cur != home"):
                            e.line("p = paths[cur]")
                            e.line("x = cur")
                            e.line("got = False")
                            probe_maze_cell(e, "x", lambda: e.line("got = True"))
                            e.line("wk = [x]")
                            with e.for_("i", "range(len(p) - 1, -1, -1)"):
                                e.line("t2 = measure()")
                                with e.if_("t2 == None"):
                                    e.line("break")
                                with e.if_("t2 in own_t"):
                                    e.line("pref_t = t2")
                                    e.line("break")
                                e.line("k = p[i]")
                                e.line("move(rdirs[k])")
                                e.line("x -= dd[k]")
                                e.line("wk.append(x)")
                                probe_maze_cell(e, "x", lambda: e.line("got = True"))
                            with e.if_("got"):
                                with e.if_("use_med"):
                                    e.line("sc_re += 1")
                                with e.for_("x2", "wk"):
                                    e.line("pend_wk.append(x2)")
                                e.line("MZ_SC = True")
                            e.line("cur = x")
                        e.line("continue")
                    e.raw("""
                    if num_items(Items.Gold) >= goal:
                    	if get_entity_type() == Entities.Treasure:
                    		harvest()
                    	return 0
                    ok = use_item(Items.Weird_Substance, cost)
                    if ok:
                    	last = -1
                    	last_t = None
                    if ok and adopt >= 0:
                    	mz_adopt(adopt)
                    	if use_med:
                    		sc_re += 1
                    	for ox_i in own:
                    		ot_k = (ox_i % n, ox_i // n)
                    		if not (ot_k in own_t):
                    			own_t[ot_k] = ox_i
                    	adopt = -1
                    if not ok:
                    	g = num_items(Items.Gold)
                    	if (g >= lim or num_items(Items.Weird_Substance) < cost) and get_entity_type() == Entities.Treasure:
                    		harvest()
                    		if num_items(Items.Gold) > g:
                    			MZ_CUR = cur
                    			return 2
                    nt = None
                    if ok:
                    	nt = measure()
                    	while nt == t:
                    		nt = measure()
                    	if nt in own_t:
                    		pref_t = nt
                    		continue
                    if adj_k >= 0 and not (c in paths):
                    	move(rdirs[adj_k])
                    	cur = prev_cur
                    """)
                    with e.elif_("c in paths"):
                        _emit_return_probe_and_relax(e)
                    with e.else_():
                        e.line("mz_walk(cur, home, 9999)")
                        e.line("cur = home")
        e.blank()

        # Maze splitting, parking, exploring, and lifecycle helpers
        e.raw("""
        def mz_splitq(goal, per, cost, g0, park, q):
        	global MZ_OWN
        	global MZ_KID
        	global MZ_BUY
        	global MZ_LOST
        	global MZ_ROOT
        	global MZ_CNT
        	n = MZ_N
        	pd = MZ_PD
        	dp = MZ_DP
        	root = MZ_ROOT
        	MZ_BUY = 0
        	if q == 0:
        		q = (2 * len(MZ_OWN) * max_drones() + MZ_QN) // (2 * MZ_QN)
        	while q > 1:
        		f = max_drones() - num_drones() + 1
        		if q > f:
        			q = f
        			if q <= 1:
        				break
        		cn = MZ_CNT
        		if cn != None and root in cn and cn[root] == len(MZ_OWN):
        			par = MZ_PAR
        			own = MZ_OWN
        			extra = {}
        			tot = len(own)
        			j = q // 2
        			best = -1
        			bv = 999999
        			side = True
        			for x in own:
        				if x != root:
        					c = cn[x]
        					v = abs(q * c - j * tot)
        					if v < bv:
        						bv = v
        						best = x
        						side = True
        					v = abs(q * (tot - c) - j * tot)
        					if v < bv:
        						bv = v
        						best = x
        						side = False
        			if best < 0:
        				break
        			sub = {best: True}
        			for x in MZ_ORD:
        				if x in own and x != best and par[x] in sub:
        					sub[x] = True
        			rest = {}
        			for x in own:
        				if not (x in sub):
        					rest[x] = True
        			ts = len(sub)
        			y = par[best]
        			while True:
        				cn[y] -= ts
        				if y == root:
        					break
        				y = par[y]
        		else:
        			MZ_CNT = None
        			own = {}
        			extra = {}
        			md = 0
        			for x in MZ_OWN:
        				if dp[x] > md:
        					md = dp[x]
        			lv = []
        			byd = []
        			for i in range(md + 1):
        				lv.append([])
        				byd.append([])
        			for x in MZ_OWN:
        				lv[dp[x]].append(x)
        			par = {}
        			cnt = {}
        			for L in range(md + 1):
        				for x in lv[L]:
        					if x == root:
        						own[x] = True
        						byd[L].append(x)
        						cnt[x] = 1
        					else:
        						k = pd[x]
        						y = x - DX[k] - DY[k] * n
        						if y in own:
        							own[x] = True
        							byd[L].append(x)
        							cnt[x] = 1
        							par[x] = y
        						else:
        							extra[x] = True
        			for L in range(md, dp[root], -1):
        				for x in byd[L]:
        					cnt[par[x]] += cnt[x]
        			tot = len(own)
        			j = q // 2
        			best = -1
        			bv = 999999
        			for x in own:
        				if x != root:
        					c = cnt[x]
        					v = abs(q * c - j * tot)
        					if v < bv:
        						bv = v
        						best = x
        						side = True
        					v = abs(q * (tot - c) - j * tot)
        					if v < bv:
        						bv = v
        						best = x
        						side = False
        			if best < 0:
        				break
        			sub = {best: True}
        			for L in range(dp[best] + 1, md + 1):
        				for x in byd[L]:
        					if par[x] in sub:
        						sub[x] = True
        			rest = {}
        			for x in own:
        				if not (x in sub):
        					rest[x] = True
        			for x in extra:
        				rest[x] = True
        		if q == 2:
        			ts2 = measure()
        			if ts2 != None:
        				tc2 = ts2[0] + ts2[1] * n
        				if tc2 in sub:
        					side = False
        				elif tc2 in rest:
        					side = True
        		if side:
        			MZ_OWN = sub
        			MZ_ROOT = best
        		else:
        			MZ_OWN = rest
        		keep = MZ_LOST
        		MZ_LOST = 0
        		w = MZ_KID
        		MZ_KID = None
        		h = spawn_drone(mz_kidq, goal, per, cost, g0, park, j, w)
        		MZ_LOST = keep
        		MZ_ROOT = root
        		if h == None:
        			MZ_KID = w
        			MZ_OWN = own
        			for x in extra:
        				MZ_OWN[x] = True
        			break
        		MZ_KID = h
        		if side:
        			MZ_OWN = rest
        		else:
        			MZ_OWN = sub
        			MZ_ROOT = best
        			root = best
        		q -= j
        	mz_park()


        def mz_kidq(goal, per, cost, g0, park, q, w):
        	global MZ_MD
        	MZ_MD = 0
        	if q > 1:
        		mz_splitq(goal, per, cost, g0, park, q)
        	else:
        		mz_park()
        	r = mz_serve3(goal, per, cost, g0, park)
        	while r == 4:
        		mz_splitq(goal, per, cost, g0, park, 2)
        		r = mz_serve3(goal, per, cost, g0, park)
        	if r == 2:
        		n = MZ_N
        		g = num_items(Items.Gold)
        		finds = (goal - g) // per + 1
        		if g < goal and num_items(Items.Weird_Substance) >= cost * (min(finds, 300) + 1):
        			act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
        			t0 = get_time()
        			plant(Entities.Bush)
        			until = t0 + act * (MZ_WAIT + n)
        			while get_time() < until:
        				pass
        			use_item(Items.Weird_Substance, cost)
        	if MZ_KID != None:
        		wait_for(MZ_KID)
        	if w != None:
        		wait_for(w)
        	return 0


        def mz_park():
        	global MZ_PARK
        	global MZ_PATH
        	n = MZ_N
        	pd = MZ_PD
        	dp = MZ_DP
        	own = MZ_OWN
        	root = MZ_ROOT
        	cn = MZ_CNT
        	if cn != None and root in cn and cn[root] == len(own):
        		tr = len(own)
        		pb = root
        		for x in own:
        			if 2 * cn[x] > tr and dp[x] > dp[pb]:
        				pb = x
        	else:
        		cnt = {}
        		md = 0
        		for x in own:
        			cnt[x] = 1
        			if dp[x] > md:
        				md = dp[x]
        		byd = []
        		for i in range(md + 1):
        			byd.append([])
        		for x in own:
        			byd[dp[x]].append(x)
        		for L in range(md, 0, -1):
        			for x in byd[L]:
        				if x != root:
        					k = pd[x]
        					y = x - DX[k] - DY[k] * n
        					if y in cnt:
        						cnt[y] += cnt[x]
        		tr = len(own)
        		pb = root
        		for x in own:
        			if 2 * cnt[x] > tr and dp[x] > dp[pb]:
        				pb = x
        	MZ_PARK = pb
        	global MZ_LAZY
        	MZ_LAZY = True
        	MZ_PATH = {}


        def mz_split0(goal, per, cost, g0, park):
        	mz_splitq(goal, per, cost, g0, park, 0)


        def mz_starts(n, d):
        	g = 1
        	while (g + 1) * (g + 1) <= d:
        		g += 1
        	while d % g != 0:
        		g -= 1
        	gx = d // g
        	st = []
        	for j in range(g):
        		for i in range(gx):
        			st.append((2 * i + 1) * n // (2 * gx) + ((2 * j + 1) * n // (2 * g)) * n)
        	return st


        def mz_walk(a, b, lim):
        	dd = DD
        	pd = MZ_PD
        	dp = MZ_DP
        	bk = BACK
        	up = []
        	down = []
        	da = dp[a]
        	db = dp[b]
        	while da > db:
        		k = pd[a]
        		up.append(bk[k])
        		a -= dd[k]
        		da -= 1
        	while db > da:
        		k = pd[b]
        		down.append(k)
        		b -= dd[k]
        		db -= 1
        	while a != b:
        		k = pd[a]
        		up.append(bk[k])
        		a -= dd[k]
        		k = pd[b]
        		down.append(k)
        		b -= dd[k]
        	if len(up) + len(down) >= lim:
        		return False
        	dirs = DIRS
        	for k in up:
        		move(dirs[k])
        	for i in range(len(down) - 1, -1, -1):
        		move(dirs[down[i]])
        	return True


        def mz_paths(park):
        	dd = DD
        	adj = MZ_ADJ
        	own = MZ_OWN
        	race = MZ_RACE
        	if len(own) < MZ_PRX:
        		race = 999
        	path = {park: []}
        	q = [park]
        	i = 0
        	while i < len(q):
        		x = q[i]
        		i += 1
        		px = path[x]
        		if len(px) >= race and not (x in own):
        			continue
        		for k in adj[x]:
        			y = x + dd[k]
        			if not (y in path):
        				path[y] = px + [k]
        				q.append(y)
        	return path


        def mz_try(x):
        	prb_d = MZ_PROBE
        	adj = MZ_ADJ
        	n = MZ_N
        	if not (x in prb_d):
        		px = x % n
        		py = x // n
        		ax = adj[x]
        		pr = []
        		if py < n - 1 and not (0 in ax):
        			pr.append(North)
        		if px < n - 1 and not (1 in ax):
        			pr.append(East)
        		if py > 0 and not (2 in ax):
        			pr.append(South)
        		if px > 0 and not (3 in ax):
        			pr.append(West)
        		if len(pr) == 0:
        			prb_d[x] = None
        			return False
        		prb_d[x] = pr
        	else:
        		pr = prb_d[x]
        		if pr == None:
        			return False
        	got = False
        	dd = DD
        	bk = BACK
        	for d in pr:
        		if can_move(d):
        			got = True
        			if d == North:
        				k = 0
        			elif d == East:
        				k = 1
        			elif d == South:
        				k = 2
        			else:
        				k = 3
        			b = bk[k]
        			y = x + dd[k]
        			adj[x].append(k)
        			if y in adj:
        				adj[y].append(b)
        				if y in prb_d:
        					py = prb_d[y]
        					if py != None:
        						rd = RDIRS[k]
        						for j in range(len(py)):
        							if py[j] == rd:
        								py.pop(j)
        								break
        						if len(py) == 0:
        							prb_d[y] = None
        			else:
        				adj[y] = [b]
        				if not (y in MZ_DP):
        					MZ_DP[y] = MZ_DP[x] + 1
        					MZ_PD[y] = k
        				if x in MZ_PATH and len(MZ_PATH[x]) < MZ_RACE:
        					MZ_PATH[y] = MZ_PATH[x] + [k]
        	if got:
        		keep = []
        		ax = adj[x]
        		for d in pr:
        			if d == North:
        				k = 0
        			elif d == East:
        				k = 1
        			elif d == South:
        				k = 2
        			else:
        				k = 3
        			if not (k in ax):
        				keep.append(d)
        		if len(keep) > 0:
        			prb_d[x] = keep
        		else:
        			prb_d[x] = None
        	return got


        def mz_dist(a, b):
        	dd = DD
        	pd = MZ_PD
        	dp = MZ_DP
        	d = 0
        	da = dp[a]
        	db = dp[b]
        	while da > db:
        		a -= dd[pd[a]]
        		da -= 1
        		d += 1
        	while db > da:
        		b -= dd[pd[b]]
        		db -= 1
        		d += 1
        	while a != b:
        		a -= dd[pd[a]]
        		b -= dd[pd[b]]
        		d += 2
        	return d


        def mz_seek(tc, chase):
        	n = MZ_N
        	tx = tc % n
        	ty = tc // n
        	c = get_pos_x() + get_pos_y() * n
        	seen = {c: True}
        	stack = []
        	while c != tc:
        		if chase:
        			t = measure()
        			if t == None or t[0] + t[1] * n != tc:
        				return stack
        		x = c % n
        		y = c // n
        		best = -1
        		bd = 999
        		for k in range(4):
        			nc = c + DX[k] + DY[k] * n
        			if not (nc in seen) and can_move(DIRS[k]):
        				dd = abs(x + DX[k] - tx) + abs(y + DY[k] - ty)
        				if dd < bd:
        					bd = dd
        					best = k
        		if best >= 0:
        			move(DIRS[best])
        			stack.append(best)
        			c = c + DX[best] + DY[best] * n
        			seen[c] = True
        		else:
        			if len(stack) == 0:
        				return stack
        			k = stack.pop()
        			move(RDIRS[k])
        			c = c - DX[k] - DY[k] * n
        	return stack


        def mz_adopt(c):
        	n = MZ_N
        	own = MZ_OWN
        	adj = MZ_ADJ
        	own[c] = True
        	q = [c]
        	i = 0
        	while i < len(q) and len(q) < MZ_ADOPT:
        		x = q[i]
        		i += 1
        		for k in adj[x]:
        			y = x + DX[k] + DY[k] * n
        			if not (y in own) and y in adj:
        				own[y] = True
        				q.append(y)


        def mz_split(goal, per, cost, g0, park):
        	global MZ_OWN
        	global MZ_PARK
        	global MZ_PATH
        	global MZ_KID
        	global MZ_BUY
        	global MZ_LOST
        	n = MZ_N
        	pd = MZ_PD
        	dp = MZ_DP
        	own = {}
        	extra = {}
        	md = 0
        	for x in MZ_OWN:
        		if dp[x] > md:
        			md = dp[x]
        	lv = []
        	for i in range(md + 1):
        		lv.append([])
        	for x in MZ_OWN:
        		lv[dp[x]].append(x)
        	for L in range(md + 1):
        		for x in lv[L]:
        			k = pd[x]
        			if k < 0 or (x - DX[k] - DY[k] * n) in own:
        				own[x] = True
        			else:
        				extra[x] = True
        	md = 0
        	for x in own:
        		if dp[x] > md:
        			md = dp[x]
        	byd = []
        	for i in range(md + 1):
        		byd.append([])
        	for x in own:
        		byd[dp[x]].append(x)
        	par = {}
        	cnt = {}
        	for x in own:
        		cnt[x] = 1
        		k = pd[x]
        		if k >= 0:
        			par[x] = x - DX[k] - DY[k] * n
        	for L in range(md, 0, -1):
        		for x in byd[L]:
        			cnt[par[x]] += cnt[x]
        	tot = len(own)
        	root = MZ_ROOT
        	best = -1
        	bv = 999999
        	for x in own:
        		if x != root:
        			v = abs(2 * cnt[x] - tot)
        			if v < bv:
        				bv = v
        				best = x
        	if best < 0:
        		return
        	sub = {best: True}
        	for L in range(dp[best] + 1, md + 1):
        		for x in byd[L]:
        			if par[x] in sub:
        				sub[x] = True
        	rest = {}
        	for x in own:
        		if not (x in sub):
        			rest[x] = True
        	ts = len(sub)
        	pa = best
        	for x in sub:
        		if 2 * cnt[x] > ts and dp[x] > dp[pa]:
        			pa = x
        	anc = {}
        	x = best
        	while x != root:
        		x = par[x]
        		anc[x] = True
        	tr = len(rest)
        	pb = root
        	for x in rest:
        		c = cnt[x]
        		if x in anc:
        			c -= ts
        		if 2 * c > tr and dp[x] > dp[pb]:
        			pb = x
        	MZ_BUY = 0
        	MZ_OWN = sub
        	MZ_PARK = pa
        	MZ_PATH = mz_paths(pa)
        	keep = MZ_LOST
        	MZ_LOST = 0
        	MZ_KID = None
        	h = spawn_drone(mz_kid, goal, per, cost, g0, park)
        	MZ_LOST = keep
        	for x in extra:
        		rest[x] = True
        	if h == None:
        		MZ_OWN = own
        		for x in extra:
        			MZ_OWN[x] = True
        		MZ_PARK = pb
        		MZ_PATH = mz_paths(pb)
        		return
        	MZ_KID = h
        	MZ_OWN = rest
        	MZ_PARK = pb
        	MZ_PATH = mz_paths(pb)


        def mz_kid(goal, per, cost, g0, park):
        	global MZ_MD
        	MZ_MD = max_drones()
        	r = mz_serve3(goal, per, cost, g0, park)
        	while r == 3:
        		sp = MZ_SPENT
        		goal -= sp
        		g0 -= sp
        		MZ_MD = max_drones()
        		mz_split(goal, per, cost, g0, park)
        		MZ_MD = max_drones()
        		r = mz_serve3(goal, per, cost, g0, park)
        	if r == 2:
        		n = MZ_N
        		g = num_items(Items.Gold)
        		finds = (goal - g) // per + 1
        		if g < goal and num_items(Items.Weird_Substance) >= cost * (min(finds, 300) + 1):
        			act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
        			t0 = get_time()
        			plant(Entities.Bush)
        			until = t0 + act * (MZ_WAIT + n)
        			while get_time() < until:
        				pass
        			use_item(Items.Weird_Substance, cost)
        	if MZ_KID != None:
        		wait_for(MZ_KID)
        	return 0


        def mz_life(me, goal, stop, st, start_at, park):
        	r = mz_life2(me, goal, stop, st, start_at, park)
        	if MZ_KID != None:
        		wait_for(MZ_KID)
        	return r


        def mz_life2(me, goal, stop, st, start_at, park):
        	global MZ_RESCUE
        	global MZ_RACE
        	global MZ_ADOPT
        	global MZ_MD
        	global MZ_BUY
        	global MZ_N
        	global MZ_ME
        	global MZ_GX
        	global MZ_GY
        	n = get_world_size()
        	g = 1
        	while (g + 1) * (g + 1) <= len(st):
        		g += 1
        	while len(st) % g != 0:
        		g -= 1
        	MZ_GY = g
        	MZ_GX = len(st) // g
        	global MZ_COST
        	global MZ_GOAL
        	MZ_N = n
        	MZ_ME = me
        	if len(st) < 16:
        		MZ_RESCUE = 2.0
        		MZ_ADOPT = 4
        	else:
        		MZ_RESCUE = 1.0
        		MZ_ADOPT = 4
        	if max_drones() == 2:
        		MZ_RACE = 4
        	elif max_drones() == 4 or max_drones() == 8:
        		MZ_RACE = 5
        	m = lvl_mult(Unlocks.Mazes)
        	cost = n * m
        	MZ_COST = cost
        	MZ_GOAL = goal
        	per = n * n * m
        	si = {}
        	for i in range(len(st)):
        		si[st[i]] = i
        	if len(st) == 1:
        		root = get_pos_x() + get_pos_y() * n
        		plant(Entities.Bush)
        		use_item(Items.Weird_Substance, cost)
        	else:
        		root = st[me]
        		go_n(root % n, root // n, n)
        		if me == 0:
        			if get_entity_type() != Entities.Grass:
        				harvest()
        			plant(Entities.Bush)
        			while get_time() < start_at:
        				pass
        			use_item(Items.Weird_Substance, cost)
        	while True:
        		e = get_entity_type()
        		while e != Entities.Hedge and e != Entities.Treasure:
        			e = get_entity_type()
        		g0 = num_items(Items.Gold)
        		global MZ_UP
        		MZ_UP = get_time()
        		if get_pos_x() + get_pos_y() * n != root:
        			mz_seek(root, False)
        		mz_explore3(si)
        		if MZ_HALF > 0 and 2 * len(st) <= max_drones() and (MZ_HALF // (2 * len(st))) % 2 == 1:
        			keep = MZ_BUY
        			mz_splitq(goal, per, cost, g0, park, 2)
        			MZ_BUY = keep
        		r = mz_serve3(goal, per, cost, g0, park)
        		while r >= 3:
        			if r == 3:
        				sp = MZ_SPENT
        				goal -= sp
        				g0 -= sp
        				MZ_MD = max_drones()
        				mz_split(goal, per, cost, g0, park)
        				MZ_MD = 0
        			else:
        				mz_splitq(goal, per, cost, g0, park, 2)
        			r = mz_serve3(goal, per, cost, g0, park)
        		if r == 0:
        			return 0
        		act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
        		if r == 2:
        			t0 = get_time()
        			g = num_items(Items.Gold)
        			finds = (goal - g) // per + 1
        			if g >= goal or get_time() > stop or num_items(Items.Weird_Substance) < cost * (min(finds, 300) + 1):
        				return 0
        			go_n(root % n, root // n, n)
        			plant(Entities.Bush)
        			until = t0 + act * MZ_WAIT
        			while get_time() < until:
        				pass
        			use_item(Items.Weird_Substance, cost)
        		else:
        			while num_items(Items.Gold) < g0 + 301 * per:
        				pass
        			if num_items(Items.Gold) >= goal:
        				return 0
        			if get_pos_x() + get_pos_y() * n != root:
        				e = get_entity_type()
        				if e != Entities.Hedge and e != Entities.Treasure:
        					go_n(root % n, root // n, n)
        				else:
        					mz_seek(root, False)
        			until = get_time() + act * (MZ_WAIT + 2 * n + 4)
        			e = get_entity_type()
        			while e != Entities.Hedge and e != Entities.Treasure and get_time() < until:
        				e = get_entity_type()
        			if e != Entities.Hedge and e != Entities.Treasure:
        				return 0


        def mz_prep(goal):
        	global MZ_MD
        	MZ_MD = 0
        	stop = get_time() + MAZE_SECS
        	n = get_world_size()
        	d = min(max_drones(), n * n)
        	st = mz_starts(n, d)
        	park = MZ_PARKING and d >= MZ_PARK_MIN
        	return (goal, stop, st, park)


        def maze_round(s, goal):
        	stop = get_time() + MAZE_SECS
        	n = get_world_size()
        	d = min(max_drones(), n * n)
        	park = MZ_PARKING and d >= MZ_PARK_MIN
        	if MZ_HALF > 0 and (MZ_HALF // d) % 2 == 1:
        		d = d // 2
        	st = mz_starts(n, d)
        	global MZ_MD
        	MZ_MD = 0
        	if MZ_BUY > 0:
        		MZ_MD = max_drones()
        	clear()
        	act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
        	if num_items(Items.Power) > 0:
        		act = act * 0.55
        	dist = []
        	for i in range(len(st)):
        		x = st[i] % n
        		y = st[i] // n
        		dist.append(min(x, n - x) + min(y, n - y))
        	idx = []
        	for i in range(1, len(st)):
        		idx.append(i)
        	for a in range(len(idx)):
        		for b in range(a + 1, len(idx)):
        			if dist[idx[b]] > dist[idx[a]]:
        				tmp = idx[a]
        				idx[a] = idx[b]
        				idx[b] = tmp
        	t = get_time()
        	ready = t
        	hs = []
        	for j in range(len(idx)):
        		if j == 0 and num_items(Items.Power) > 0:
        			act = act * 0.927
        		i = idx[j]
        		h = spawn_drone(mz_life, i, goal, stop, st, 0, park)
        		if h != None:
        			hs.append(h)
        		ready = max(ready, t + act * (j + 1.5 + dist[i]))
        	ready = max(ready, get_time() + act * (dist[0] + 2))
        	mz_life(0, goal, stop, st, ready, park)
        	for h in hs:
        		wait_for(h)
        """)
        e.blank()

        # mz_explore3: uses unrolled directional check primitive
        with e.def_("mz_explore3", "si"):
            e.raw("""
            global MZ_PD
            global MZ_DP
            global MZ_OWN
            global MZ_ROOT
            global MZ_PARK
            global MZ_CUR
            global MZ_PATH
            global MZ_ADJ
            global MZ_PROBE
            global MZ_SC
            global MZ_LAZY
            global MZ_CNT
            global MZ_PAR
            global MZ_ORD
            n = MZ_N
            global DD
            dd = [n, 1, -n, -1]
            DD = dd
            dirs = DIRS
            rdirs = RDIRS
            bk = BACK
            me = MZ_ME
            c = get_pos_x() + get_pos_y() * n
            root = c
            if len(si) == 1:
            	stack = []
            	kids = []
            	ks = []
            	for k in range(4):
            		if can_move(dirs[k]):
            			ks.append(k)
            	kids.append(ks)
            	pending = len(ks)
            	if max_drones() == 1:
            		nn = n * n
            		adj = []
            		pd = []
            		dp = []
            		for i in range(nn):
            			adj.append([])
            			pd.append(-1)
            			dp.append(-1)
            		dp[c] = 0
            		vis_n = 1
            		_t0 = measure()
            		_tc0 = -1
            		if _t0 != None:
            			_tc0 = _t0[0] + _t0[1] * n
            		nd = 0
            		while pending > 0 and vis_n < nn:
            			ks = kids[-1]
            			if len(ks) > 0:
            				k = ks.pop()
            				pending -= 1
            				nc = c + dd[k]
            				if dp[nc] >= 0:
            					continue
            				move(dirs[k])
            				if nc == _tc0 and num_items(Items.Gold) < MZ_GOAL:
            					use_item(Items.Weird_Substance, MZ_COST)
            					_t0 = measure()
            					if _t0 != None:
            						_tc0 = _t0[0] + _t0[1] * n
            					else:
            						_tc0 = -1
            				stack.append(k)
            				nd += 1
            				adj[c].append(k)
            				b = bk[k]
            				adj[nc].append(b)
            				c = nc
            				pd[c] = k
            				dp[c] = nd
            				vis_n += 1
            				ks = []
            				if b != 0 and can_move(North) and dp[c + n] < 0:
            					ks.append(0)
            				if b != 1 and can_move(East) and dp[c + 1] < 0:
            					ks.append(1)
            				if b != 2 and can_move(South) and dp[c - n] < 0:
            					ks.append(2)
            				if b != 3 and can_move(West) and dp[c - 1] < 0:
            					ks.append(3)
            				kids.append(ks)
            				pending += len(ks)
            			else:
            				kids.pop()
            				k = stack.pop()
            				move(rdirs[k])
            				c -= dd[k]
            				nd -= 1
            		MZ_ADJ = adj
            		MZ_PD = pd
            		MZ_DP = dp
            		MZ_CUR = c
            		MZ_ROOT = root
            		MZ_PARK = root
            		return
            	pd = {c: -1}
            	dp = {c: 0}
            	par = {c: c}
            	adj = {c: []}
            	order = [c]
            	nn = n * n
            	nd = 0
            	while pending > 0 and len(dp) < nn:
            		ks = kids[-1]
            		if len(ks) > 0:
            			k = ks.pop()
            			pending -= 1
            			nc = c + dd[k]
            			if nc in dp:
            				continue
            			move(dirs[k])
            			if get_entity_type() == Entities.Treasure and num_items(Items.Gold) < MZ_GOAL:
            				use_item(Items.Weird_Substance, MZ_COST)
            			stack.append(k)
            			nd += 1
            			adj[c].append(k)
            			par[nc] = c
            			c = nc
            			pd[c] = k
            			dp[c] = nd
            			order.append(c)
            			b = bk[k]
            			adj[c] = [b]
            			ks = []
            			if b != 0 and can_move(North) and not ((c + n) in dp):
            				ks.append(0)
            			if b != 1 and can_move(East) and not ((c + 1) in dp):
            				ks.append(1)
            			if b != 2 and can_move(South) and not ((c - n) in dp):
            				ks.append(2)
            			if b != 3 and can_move(West) and not ((c - 1) in dp):
            				ks.append(3)
            			kids.append(ks)
            			pending += len(ks)
            		else:
            			kids.pop()
            			k = stack.pop()
            			move(rdirs[k])
            			c -= dd[k]
            			nd -= 1
            	own = {}
            	cnt = {}
            	for x in order:
            		own[x] = True
            		cnt[x] = 1
            	for i in range(len(order) - 1, 0, -1):
            		x = order[i]
            		cnt[par[x]] += cnt[x]
            	MZ_ADJ = adj
            	MZ_OWN = own
            	MZ_SC = False
            	MZ_PROBE = {}
            	MZ_LAZY = True
            	MZ_PATH = {}
            	MZ_PD = pd
            	MZ_DP = dp
            	MZ_ROOT = root
            	MZ_PARK = root
            	MZ_CUR = c
            	MZ_CNT = cnt
            	MZ_PAR = par
            	MZ_ORD = order
            	return
            dx_v = (0, 1, 0, -1)
            dy_v = (1, 0, -1, 0)
            cx = 0
            cy = 0
            pd = {c: -1}
            dp = {c: 0}
            par = {c: c}
            adj = {c: []}
            order = [c]
            found = []
            stack = []
            kids = []
            ks = []
            for k in range(4):
            	if can_move(dirs[k]):
            		nc = c + dd[k]
            		if nc in dp:
            			pass
            		elif nc in si:
            			pd[nc] = k
            			dp[nc] = 1
            			adj[c].append(k)
            			adj[nc] = [bk[k]]
            			found.append(nc)
            		else:
            			ks.append(k)
            kids.append(ks)
            pending = len(ks)
            nd = 0
            away12 = n == 12
            """)
            with e.while_("pending > 0"):
                e.line("ks = kids[-1]")
                with e.if_("len(ks) > 0"):
                    e.raw("""
                    k = ks.pop()
                    pending -= 1
                    nc = c + dd[k]
                    if nc in dp:
                    	continue
                    move(dirs[k])
                    if get_entity_type() == Entities.Treasure and num_items(Items.Gold) < MZ_GOAL:
                    	use_item(Items.Weird_Substance, MZ_COST)
                    stack.append(k)
                    nd += 1
                    cx += dx_v[k]
                    cy += dy_v[k]
                    adj[c].append(k)
                    par[nc] = c
                    c = nc
                    pd[c] = k
                    dp[c] = nd
                    order.append(c)
                    b = bk[k]
                    adj[c] = [b]
                    ks = []
                    ks2 = []
                    hit = False
                    tie = False
                    """)
                    with e.primitive("vm_lowering", "unroll_explore_4dir", "N/E/S/W DFS"):
                        _emit_explore_dir_check(e, 0, "North", "c + n", "cy < 0")
                        _emit_explore_dir_check(e, 1, "East", "c + 1", "cx < 0")
                        _emit_explore_dir_check(e, 2, "South", "c - n", "cy > 0")
                        _emit_explore_dir_check(e, 3, "West", "c - 1", "cx > 0")
                    e.raw("""
                    if len(ks2) > 0:
                    	if away12:
                    		ks = ks2 + ks
                    	else:
                    		ks = ks + ks2
                    kids.append(ks)
                    pending += len(ks)
                    if hit:
                    	h = nd + 1
                    	L = nd
                    	min_k = 0
                    	if n == 16 and len(order) < 40:
                    		min_k = 4
                    	while L >= min_k and (2 * L > h or (2 * L == h and tie)):
                    		pending -= len(kids[L])
                    		kids[L] = []
                    		L -= 1
                    """)
                with e.else_():
                    e.raw("""
                    kids.pop()
                    k = stack.pop()
                    move(rdirs[k])
                    c -= dd[k]
                    nd -= 1
                    cx -= dx_v[k]
                    cy -= dy_v[k]
                    """)
            e.raw("""
            cut = {}
            for f in found:
            	cut[f] = True
            	j = si[f]
            	h = dp[f]
            	k = pd[f]
            	x = f - dd[k]
            	while x != root:
            		if 2 * dp[x] > h or (2 * dp[x] == h and j < me):
            			cut[x] = True
            			x = par[x]
            		else:
            			break
            own = {root: True}
            cnt = {root: 1}
            for i in range(1, len(order)):
            	x = order[i]
            	if par[x] in own and not (x in cut):
            		own[x] = True
            		cnt[x] = 1
            	else:
            		cnt[x] = 0
            for i in range(len(order) - 1, 0, -1):
            	x = order[i]
            	if cnt[x] > 0:
            		cnt[par[x]] += cnt[x]
            tot = len(own)
            park = root
            for x in own:
            	if 2 * cnt[x] > tot and dp[x] > dp[park]:
            		park = x
            MZ_ADJ = adj
            MZ_OWN = own
            MZ_SC = False
            MZ_PROBE = {}
            MZ_LAZY = True
            MZ_PATH = {}
            MZ_PD = pd
            MZ_DP = dp
            MZ_ROOT = root
            MZ_PARK = park
            MZ_CUR = c
            MZ_CNT = cnt
            MZ_PAR = par
            MZ_ORD = order
            """)
        e.blank()
