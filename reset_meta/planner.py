"""Macro economy planner: unlock progression `PLAN`, seed reservations, and round dispatch."""

from __future__ import annotations

from .ir import Emitter


UNLOCK_PLAN: tuple[tuple[str, int], ...] = (
    ("Speed", 1),
    ("Plant", 1),
    ("Expand", 1),
    ("Speed", 2),
    ("Expand", 2),
    ("Carrots", 1),
    ("Speed", 3),
    ("Expand", 3),
    ("Grass", 2),
    ("Trees", 1),
    ("Trees", 2),
    ("Watering", 1),
    ("Watering", 2),
    ("Carrots", 2),
    ("Carrots", 3),
    ("Grass", 3),
    ("Sunflowers", 1),
    ("Expand", 4),
    ("Speed", 4),
    ("Fertilizer", 1),
    ("Trees", 3),
    ("Watering", 3),
    ("Mazes", 1),
    ("Megafarm", 1),
    ("Watering", 4),
    ("Grass", 4),
    ("Speed", 5),
    ("Pumpkins", 1),
    ("Expand", 5),
    ("Trees", 4),
    ("Carrots", 4),
    ("Pumpkins", 2),
    ("Polyculture", 1),
    ("Grass", 5),
    ("Trees", 5),
    ("Watering", 5),
    ("Pumpkins", 3),
    ("Carrots", 5),
    ("Watering", 6),
    ("Pumpkins", 4),
    ("Megafarm", 2),
    ("Expand", 6),
    ("Carrots", 6),
    ("Pumpkins", 5),
    ("Cactus", 1),
    ("Cactus", 2),
    ("Mazes", 2),
    ("Mazes", 3),
    ("Megafarm", 3),
    ("Megafarm", 4),
    ("Expand", 7),
    ("Cactus", 3),
    ("Dinosaurs", 1),
    ("Dinosaurs", 2),
    ("Dinosaurs", 3),
    ("Dinosaurs", 4),
    ("Mazes", 4),
    ("Dinosaurs", 5),
    ("Mazes", 5),
    ("Leaderboard", 1),
)


def emit_planner(e: Emitter) -> None:
    with e.subsystem("planner"):
        e.section("macro unlock planner & round dispatch")
        e.raw(f"""
        def carrots_for(n):
        	while num_items(Items.Carrot) < n:
        		cm = 2
        		if num_unlocked(Unlocks.Carrots) >= 6:
        			cm = 1.4
        			if get_world_size() >= 16:
        				cm = 1.0
        		c = with_seeds({{Items.Carrot: n * cm}})
        		if num_unlocked(Unlocks.Polyculture) > 0 and max_drones() > width():
        			d = min(max_drones(), width() * get_world_size())
        			spawn_node(0, d, d, (mixed_job, (c, c, {{Items.Carrot: n}}), (False, False)))
        		else:
        			mixed_round((c, c, {{Items.Carrot: n}}, 0))


        WSB = 60000
        PREP = True
        CJ_P = 5


        def farm(item, amount):
        	global DINO_GOAL
        	if item != Items.Gold:
        		power_check()
        	cells = width() * get_world_size()
        	if item == Items.Hay or item == Items.Wood or item == Items.Carrot:
        		n = with_seeds({{item: amount}})
        		mixed_round((n, n))
        	elif item == Items.Pumpkin:
        		if num_unlocked(Unlocks.Cactus) == 0 and num_unlocked(Unlocks.Pumpkins) >= 5:
        			amount += 20000
        		if num_unlocked(Unlocks.Expand) == 6 and num_unlocked(Unlocks.Megafarm) >= 4:
        			amount += PK_RES
        		if num_unlocked(Unlocks.Cactus) == 2 and num_unlocked(Unlocks.Expand) >= 7:
        			amount += 65000
        		m = lvl_mult(Unlocks.Pumpkins)
        		c = cells * 2 * m
        		if num_unlocked(Unlocks.Cactus) == 2 and num_unlocked(Unlocks.Expand) >= 7:
        			k = (amount - num_items(Items.Pumpkin) + cells * 6 * m - 1) // (cells * 6 * m)
        			c = max(c, k * cells * m * 1.26 + 256)
        		elif num_items(Items.Carrot) < c or num_unlocked(Unlocks.Expand) >= 6:
        			k = (amount - num_items(Items.Pumpkin)) // (cells * min(get_world_size(), 6) * m) + 1
        			fm_c = 1.1
        			if get_world_size() == 8 and drones() == 4:
        				fm_c = 1.30
        			c = max(c, k * cells * m * fm_c)
        		global PK_STC
        		if num_unlocked(Unlocks.Expand) == 6 and num_unlocked(Unlocks.Megafarm) >= 4 and num_items(Items.Carrot) < c:
        			carrots_for(c)
        			PK_STC = 3500
        		else:
        			carrots_for(c)
        		pumpkin_round(amount)
        		PK_STC = 0
        		e7 = get_cost(Unlocks.Expand)[Items.Pumpkin]
        		if num_unlocked(Unlocks.Expand) == 6 and num_items(Items.Pumpkin) >= e7 and num_items(Items.Pumpkin) < e7 + PK_RES:
        			carrots_for(cells * 2 * lvl_mult(Unlocks.Pumpkins))
        			pumpkin_round(e7 + PK_RES)
        	elif item == Items.Weird_Substance and num_unlocked(Unlocks.Cactus) == 0:
        		weird_round(amount)
        	elif item == Items.Cactus or item == Items.Weird_Substance:
        		pc = 2 * lvl_mult(Unlocks.Cactus)
        		while num_items(Items.Pumpkin) < cells * pc:
        			farm(Items.Pumpkin, cells * pc)
        		w = item == Items.Weird_Substance or (num_unlocked(Unlocks.Mazes) >= 3 and num_items(Items.Weird_Substance) < WSB)
        		R = 1
        		if (not w or (num_unlocked(Unlocks.Cactus) >= 3 and num_items(Items.Weird_Substance) >= 80)) and CJ_P > 0:
        			b = bd_cells_n()
        			y = b * b * lvl_mult(Unlocks.Cactus)
        			if num_unlocked(Unlocks.Cactus) >= 3:
        				a2 = 0
        				dl = num_unlocked(Unlocks.Dinosaurs)
        				cc = get_cost(Unlocks.Dinosaurs)[Items.Cactus]
        				while dl < 5:
        					a2 += cc
        					cc = cc * 6
        					dl += 1
        				ml = num_unlocked(Unlocks.Mazes)
        				mc = get_cost(Unlocks.Mazes)[Items.Cactus]
        				while ml < 5:
        					a2 += mc
        					mc = mc * 6
        					ml += 1
        				a2 += 16384
        				if w:
        					a2 += 68000
        				if a2 > amount:
        					amount = a2
        			pcap = (num_items(Items.Power) - 100) // drones()
        			if drones() >= 16 and num_items(Items.Power) >= 220:
        				pcap = 999
        			R = min((amount - num_items(Items.Cactus) + y - 1) // y, num_items(Items.Pumpkin) // (b * pc), pcap, num_items(Items.Weird_Substance) // (2 * drones()))
        			if R < 1:
        				R = 1
        		cactus_round(w, R)
        	elif item == Items.Gold:
        		global SUN_MZ_DONE
        		n = get_world_size()
        		m = lvl_mult(Unlocks.Mazes)
        		cost = n * m
        		finds = (amount - num_items(Items.Gold)) // (n * n * m) + 2
        		s_need = min(finds, 300) * cost
        		if num_items(Items.Weird_Substance) < s_need:
        			farm(Items.Weird_Substance, s_need)
        		else:
        			pw = min(max_drones(), n * n) * (min(finds, 600) * 0.22 + 12)
        			if MZ_BUY > 0:
        				f1 = (MZ_BUY - num_items(Items.Gold)) // (n * n * m) + 1
        				pw = min(max_drones(), n * n) * (f1 * 0.22 + 12) + 2 * min(max_drones(), n * n) * ((finds - f1) * 0.22 + 12)
        			if max_drones() == 1:
        				pw = max(pw, 60)
        			pw_chk = pw
        			if num_unlocked(Unlocks.Mazes) >= 4 and SUN_PART:
        				global MZ_RACE
        				MZ_RACE = 9
        				pw_chk = pw * PW_MARGIN
        			if num_unlocked(Unlocks.Sunflowers) > 0 and num_items(Items.Power) < pw_chk:
        				if num_unlocked(Unlocks.Mazes) >= 4 and SUN_PART:
        					global SUN_TARGET
        					global SUN_MZ
        					SUN_TARGET = pw * PW_MARGIN
        					if MZ_AFTER_SUN and MZ_BUY == 0:
        						SUN_MZ = mz_prep(amount)
        					power_round()
        					SUN_TARGET = 0
        					SUN_MZ = None
        				else:
        					power_round()
        			if SUN_MZ_DONE:
        				SUN_MZ_DONE = False
        			else:
        				maze_round(n, amount)
        	elif item == Items.Bone:
        		DINO_GOAL = amount
        		ac = 2 * lvl_mult(Unlocks.Dinosaurs) * get_world_size() * get_world_size()
        		if num_items(Items.Cactus) < ac:
        			farm(Items.Cactus, ac)
        		else:
        			dino_round()
        	else:
        		log("no farm for " + str(item))
        		mixed_round(({{Items.Hay: 100}}, {{}}))


        def add_cost(need, u):
        	cost = get_cost(u)
        	for it in cost:
        		if it in need:
        			need[it] += cost[it]
        		else:
        			need[it] = cost[it]


        def set_need(plan, i):
        	cur = {{}}
        	add_cost(cur, plan[i][0])
        	look = {{}}
        	for j in range(i, min(i + 3, len(plan))):
        		add_cost(look, plan[j][0])
        	raw = {{}}
        	add_cost(raw, plan[i][0])
        	return (with_seeds(cur), with_seeds(look), raw)


        def with_seeds(need):
        	if num_unlocked(Unlocks.Polyculture) > 0:
        		return need
        	if Items.Carrot in need:
        		seeds = need[Items.Carrot] // (lvl_mult(Unlocks.Carrots) * 10)
        		for it in [Items.Wood, Items.Hay]:
        			if it in need:
        				need[it] += seeds
        			else:
        				need[it] = seeds
        	return need


        WEIRD_EARLY = {e.config.weird_early}


        def weird_early(u, mf):
        	n = get_world_size()
        	y = bd_cells_n() * bd_cells_n() * lvl_mult(Unlocks.Cactus)
        	c = get_cost(u)[Items.Cactus] - num_items(Items.Cactus)
        	m = lvl_mult(Unlocks.Mazes)
        	if u == Unlocks.Mazes:
        		m = m * 2
        	g = get_cost(mf)[Items.Gold]
        	if MERGE_MF:
        		g = g * 5
        	w = (g // (n * n * m) + 2) * n * m - num_items(Items.Weird_Substance)
        	if w <= 0:
        		return False
        	rn = (max(c - y, 0) + w + y - 1) // y
        	rw = (max(c - y // 2, 0) + max(w - y // 2, 0) + y - 1) // y
        	return rw <= rn


        def run_plan(plan):
        	global P_PLAN
        	P_PLAN = plan
        	for i in range(len(plan)):
        		u = plan[i][0]
        		while num_unlocked(u) < plan[i][1]:
        			if buy(u):
        				continue
        			item = lacking(u)
        			if item == Items.Hay or item == Items.Wood or item == Items.Carrot:
        				power_check()
        				mixed_round(set_need(plan, i), i)
        			elif item == Items.Weird_Substance and num_unlocked(Unlocks.Cactus) == 0:
        				power_check()
        				g = get_cost(u)[item]
        				if u == Unlocks.Mazes and num_unlocked(u) == 0 and i + 2 < len(plan) and Unlocks.Megafarm in (plan[i + 1][0], plan[i + 2][0]):
        					n = get_world_size()
        					g += ((get_cost(Unlocks.Megafarm)[Items.Gold] - num_items(Items.Gold)) // (n * n) + 2) * n
        				weird_round(g)
        			elif item == Items.Cactus and WEIRD_EARLY and i + 1 < len(plan) and plan[i + 1][0] == Unlocks.Megafarm and num_unlocked(Unlocks.Mazes) > 0 and weird_early(u, plan[i + 1][0]):
        				farm(Items.Weird_Substance, 1)
        			elif item == Items.Gold and MERGE_MF and u == Unlocks.Megafarm and i + 1 < len(plan) and plan[i + 1][0] == Unlocks.Megafarm and num_unlocked(Unlocks.Megafarm) >= 2:
        				global MZ_BUY
        				global MZ_SPENT
        				c = get_cost(u)[item]
        				MZ_BUY = c
        				MZ_SPENT = c
        				global mz_split
        				global MZ_QN
        				k_split = mz_split
        				mz_split = mz_split0
        				global MZ_CNT
        				global MZ_PAR
        				global MZ_ORD
        				MZ_CNT = None
        				MZ_PAR = None
        				MZ_ORD = None
        				global MZ_LAZY
        				MZ_LAZY = False
        				MZ_QN = 1.0 * get_world_size() * get_world_size()
        				farm(item, c * 5)
        				mz_split = k_split
        				MZ_BUY = 0
        				MZ_SPENT = 0
        			else:
        				farm(item, get_cost(u)[item])
        """)
        e.blank()

        with e.primitive("compile_time_table", "unlock_plan", f"{len(UNLOCK_PLAN)} steps"):
            e.line("PLAN = [")
            for name, lvl in UNLOCK_PLAN:
                e.line(f"\t(Unlocks.{name}, {lvl}),")
            e.line("]")
        e.blank()
        e.line("run_plan(PLAN)")
        e.line('log("done")')
