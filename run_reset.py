def e_o_h10():
	harvest()
	harvest()
	harvest()
	harvest()
	harvest()
	harvest()
	harvest()
	harvest()
	harvest()
	harvest()
def e_wh():
	while not can_harvest():
		continue
	harvest()
def e_o_mw(mv):
	move(mv)
	e_wh()
def e_o_pmw(mv):
	plant(Entities.Bush)
	move(mv)
	e_wh()
def e_o_b(mv):
	e_wh()
	plant(Entities.Bush)
	move(mv)
def opening():
	while not can_harvest():
		continue
	e_o_h10()
	e_o_h10()
	e_o_h10()
	e_o_h10()
	e_o_h10()
	unlock(Unlocks.Plant)
	e_o_h10()
	e_o_h10()
	e_o_h10()
	u_exp = Unlocks.Expand
	u_spd = Unlocks.Speed
	e_bush = Entities.Bush
	i_hay = Items.Hay
	i_wood = Items.Wood
	unlock(u_exp)
	plant(e_bush)
	move(North)
	plant(e_bush)
	move(North)
	harvest()
	harvest()
	harvest()
	harvest()
	while num_items(i_hay) < 20:
		harvest()
	unlock(u_spd)
	e_o_mw(North)
	e_o_mw(North)
	plant(e_bush)
	due = get_time() + 3.0
	move(South)
	plant(e_bush)
	move(South)
	while True:
		harvest()
		while get_time() < due:
			e_wh()
		e_o_mw(South)
		if unlock(u_exp):
			break
		e_o_mw(South)
		if unlock(u_exp):
			break
		plant(e_bush)
		due = get_time() + 3.0
		move(North)
		plant(e_bush)
		move(North)
		harvest()
		while get_time() < due:
			e_wh()
		e_o_mw(North)
		if unlock(u_exp):
			break
		e_o_mw(North)
		if unlock(u_exp):
			break
		plant(e_bush)
		due = get_time() + 3.0
		move(South)
		plant(e_bush)
		move(South)
	u_wat = Unlocks.Watering
	u_car = Unlocks.Carrots
	y = get_pos_y()
	if not y:
		for d in (North, East, North, West, North):
			plant(e_bush)
			move(d)
		e_o_b(North)
		e_o_b(East)
		e_o_b(North)
		e_o_b(West)
	elif y == 1:
		for d in (East, North, West, North, North):
			plant(e_bush)
			move(d)
		e_o_b(East)
		e_o_b(North)
		e_o_b(West)
	else:
		for d in (North, North, East, North, West):
			plant(e_bush)
			move(d)
		e_o_b(North)
		e_o_b(North)
		e_o_b(East)
		e_wh()
		if unlock(u_spd):
			y = -1
		e_o_pmw(North)
		if y >= 0:
			if unlock(u_spd):
				y = -1
		plant(e_bush)
		move(West)
	if y >= 0:
		while True:
			e_wh()
			if unlock(u_spd):
				m0 = North
				rem5 = (North, East, North, West)
				break
			e_o_pmw(North)
			if unlock(u_spd):
				m0 = North
				rem5 = (East, North, West)
				break
			e_o_pmw(North)
			if unlock(u_spd):
				m0 = East
				rem5 = (North, West)
				break
			e_o_pmw(East)
			if unlock(u_spd):
				m0 = North
				rem5 = (West,)
				break
			e_o_pmw(North)
			if unlock(u_spd):
				m0 = West
				rem5 = ()
				break
			plant(e_bush)
			move(West)
		plant(e_bush)
		move(m0)
		for mv2 in rem5:
			e_o_b(mv2)
	cy6 = (North, North, East, South, South)
	w1 = True
	ut = u_wat
	while True:
		w = num_items(i_wood)
		if w < 20:
			e_o_b(North)
			e_o_b(North)
			e_o_b(East)
			e_o_b(South)
			e_o_b(South)
			e_o_b(East)
			harvest()
			move(East)
			continue
		if w < 30:
			e_o_b(North)
			e_o_b(North)
			e_o_b(East)
			e_o_b(South)
			e_wh()
			if unlock(ut):
				rem6 = (South,)
			else:
				e_o_pmw(South)
				if unlock(ut):
					rem6 = ()
				else:
					plant(e_bush)
					move(East)
					harvest()
					move(East)
					continue
		else:
			e_wh()
			if unlock(ut):
				rem6 = cy6
			else:
				e_o_pmw(North)
				if unlock(ut):
					rem6 = (North, East, South, South)
				else:
					e_o_pmw(North)
					if unlock(ut):
						rem6 = (East, South, South)
					else:
						e_o_pmw(East)
						if unlock(ut):
							rem6 = (South, South)
						else:
							e_o_pmw(South)
							if unlock(ut):
								rem6 = (South,)
							else:
								e_o_pmw(South)
								if unlock(ut):
									rem6 = ()
								else:
									plant(e_bush)
									move(East)
									harvest()
									move(East)
									continue
		plant(e_bush)
		for mv2 in rem6:
			move(mv2)
			e_wh()
			plant(e_bush)
		if w1:
			w1 = False
			ut = u_car
			move(East)
			harvest()
			move(East)
		else:
			return
if not num_unlocked(Unlocks.Carrots):
	opening()
ENTITY_GRASS = Entities.Grass
ENTITY_TREE = Entities.Tree
ENTITY_BUSH = Entities.Bush
ENTITY_CARROT = Entities.Carrot
ENTITY_PUMPKIN = Entities.Pumpkin
ENTITY_DEAD_PUMPKIN = Entities.Dead_Pumpkin
ENTITY_SUNFLOWER = Entities.Sunflower
ENTITY_TREASURE = Entities.Treasure
ENTITY_HEDGE = Entities.Hedge
ENTITY_APPLE = Entities.Apple
ENTITY_DINOSAUR = Entities.Dinosaur
GROUND_SOIL = Grounds.Soil
ITEM_HAY = Items.Hay
ITEM_WOOD = Items.Wood
ITEM_CARROT = Items.Carrot
ITEM_WATER = Items.Water
ITEM_FERTILIZER = Items.Fertilizer
ITEM_WEIRD_SUBSTANCE = Items.Weird_Substance
ITEM_PUMPKIN = Items.Pumpkin
ITEM_GOLD = Items.Gold
ITEM_POWER = Items.Power
ITEM_CACTUS = Items.Cactus
ITEM_BONE = Items.Bone
UNLOCK_GRASS = Unlocks.Grass
UNLOCK_TREES = Unlocks.Trees
UNLOCK_CARROTS = Unlocks.Carrots
UNLOCK_SUNFLOWERS = Unlocks.Sunflowers
UNLOCK_PUMPKINS = Unlocks.Pumpkins
UNLOCK_CACTUS = Unlocks.Cactus
UNLOCK_MEGAFARM = Unlocks.Megafarm
UNLOCK_EXPAND = Unlocks.Expand
UNLOCK_POLYCULTURE = Unlocks.Polyculture
HAT_DINOSAUR = Hats.Dinosaur_Hat
HAT_STRAW = Hats.Straw_Hat
LS_ARM = False
LS_H = None
LS_WS = 0
EARLY_3X3_COL0_CARROT_COUNT = 0
EARLY_3X3_COL0_ALL_CARROTS = False
EARLY_3X3_COL0_WATER_SKIP = False
EARLY_3X3_CAR5_NEW = True
EARLY_3X3_REP19 = (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
EARLY_3X3_REP7 = (0, 0, 0, 0, 0, 0, 0)
def e_3_go(target_x, target_y):
	delta_x = (target_x - get_pos_x()) % 3
	if delta_x == 1:
		move(East)
	elif delta_x == 2:
		move(West)
	delta_y = (target_y - get_pos_y()) % 3
	if delta_y == 1:
		move(North)
	elif delta_y == 2:
		move(South)
def e_3_w7():
	if num_items(ITEM_WATER):
		if get_water() < 0.7:
			use_item(ITEM_WATER)
def e_3_b_unr():
	e = get_entity_type()
	if e == ENTITY_BUSH:
		e_wh()
		return True
	if e == ENTITY_GRASS:
		harvest()
		plant(ENTITY_BUSH)
	elif not e:
		plant(ENTITY_BUSH)
	return False
def ls_arm():
	global LS_MZ
	global LS_PW
	if max_drones() < 16 or get_world_size() != 16 or num_unlocked(Unlocks.Mazes) < 5 or SNAKE_TARGET_LENGTH > 250 or MAZE_MIDRUN_BUY_GOLD:
		return False
	c = get_cost(Unlocks.Leaderboard)
	if ITEM_BONE not in c or ITEM_GOLD not in c or c[ITEM_BONE] != SNAKE_BONE_GOAL:
		return False
	g = c[ITEM_GOLD]
	m = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Mazes)]
	tn = (g - num_items(ITEM_GOLD) + 256 * m - 1) // (256 * m) + 1
	if num_items(ITEM_WEIRD_SUBSTANCE) < min(tn, 300) * 16 * m or num_items(ITEM_CARROT) < 256:
		return False
	pn = 16 * (min(tn, 600) * 0.22 + 12) * 0.7
	if num_items(ITEM_POWER) >= pn:
		return False
	LS_PW = pn
	LS_MZ = mz_prep(g)
	return True
def ls_go():
	global LS_H
	global LS_ARM
	global SUNFLOWER_POWER_TARGET
	global SUNFLOWER_CHAIN_MAZE_DATA
	global MAZE_RACE_DISTANCE
	global LS_WS
	global LS_PW
	LS_ARM = False
	LS_WS = num_items(ITEM_WEIRD_SUBSTANCE)
	fn = (LS_PW - 80 - num_items(ITEM_POWER) + 64) // (8 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_SUNFLOWERS)]) + 10
	fb = (fn + 15) // 16
	if fb < 1 or fb > 5 or num_items(ITEM_WATER) < fb * 60 or num_items(ITEM_FERTILIZER) < fb * 16 or num_items(ITEM_WEIRD_SUBSTANCE) < 16:
		LS_PW = 0
		return
	LS_PW = fb
	SUNFLOWER_CHAIN_MAZE_DATA = LS_MZ
	MAZE_RACE_DISTANCE = 9
	LS_H = spawn_drone(ls_orch)
	SUNFLOWER_CHAIN_MAZE_DATA = None
def ls_orch():
	global SUNFLOWER_WEIRD_START_STOCK
	SUNFLOWER_WEIRD_START_STOCK = LS_WS
	ls_spawn(1, 16, [3, 1.62, 0, 1.0, 2], LS_PW)
	return True
def e_3_pc0(w3):
	global EARLY_3X3_COL0_CARROT_COUNT
	global EARLY_3X3_COL0_ALL_CARROTS
	if not EARLY_3X3_COL0_ALL_CARROTS:
		if get_ground_type() != GROUND_SOIL:
			till()
		EARLY_3X3_COL0_CARROT_COUNT += 1
		if EARLY_3X3_COL0_CARROT_COUNT >= 3:
			EARLY_3X3_COL0_ALL_CARROTS = True
	plant(ENTITY_CARROT)
	if w3:
		if get_water() < w3:
			use_item(ITEM_WATER)
def e_3_c0_unr(w3, clim):
	global EARLY_3X3_COL0_CARROT_COUNT
	global EARLY_3X3_COL0_ALL_CARROTS
	e = get_entity_type()
	if e == ENTITY_BUSH:
		e_wh()
	elif e == ENTITY_CARROT:
		w = get_water()
		if w > 0.1:
			e_wh()
		else:
			if w3:
				if w < w3:
					use_item(ITEM_WATER)
			if not EARLY_3X3_COL0_ALL_CARROTS:
				EARLY_3X3_COL0_CARROT_COUNT += 1
				if EARLY_3X3_COL0_CARROT_COUNT >= 3:
					EARLY_3X3_COL0_ALL_CARROTS = True
			return False
	elif not e or e == ENTITY_GRASS:
		if e:
			harvest()
	else:
		if not EARLY_3X3_COL0_ALL_CARROTS:
			EARLY_3X3_COL0_CARROT_COUNT = 0
		return False
	if clim:
		if num_items(ITEM_CARROT) >= clim:
			plant(ENTITY_BUSH)
			if not EARLY_3X3_COL0_ALL_CARROTS:
				EARLY_3X3_COL0_CARROT_COUNT = 0
			return True
	e_3_pc0(w3)
	return False
def e_3_c0_hi_unr(clim):
	e = get_entity_type()
	if e == ENTITY_BUSH:
		while not can_harvest():
			continue
		return True
	if e == ENTITY_CARROT:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			return True
	elif not e or e == ENTITY_GRASS:
		if e:
			harvest()
		if num_items(ITEM_CARROT) >= clim:
			if num_items(ITEM_WOOD) < 50:
				plant(ENTITY_BUSH)
				return False
		plant(ENTITY_CARROT)
	return False
def e_3_c0_g2_unr(wc, idx, tr_q, co_g, cw_ok, y_tree, y_car, y_bush, loc, cs, wt, req, reqc):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	if wc == ENTITY_GRASS:
		if get_ground_type() == GROUND_SOIL:
			if co_g:
				till()
			else:
				plant(ENTITY_GRASS)
	elif wc == ENTITY_TREE:
		req[idx] = 0
		if plant(ENTITY_TREE):
			PENDING_WOOD_RESERVE += y_tree
			if tr_q:
				mt = False
				for rr in LOOP_RANGE_9:
					cc, (cx, cy) = get_companion()
					li, pc = loc[cx][cy]
					if li:
						wci = wt[li]
						if not wci:
							wt[li] = cc
							req[idx] = li
							reqc[idx] = cc
							mt = True
							break
						elif wci == cc:
							req[idx] = li
							reqc[idx] = cc
							mt = True
							break
					elif cc == cs[pc]:
						mt = True
						break
					if not rr:
						break
					harvest()
					plant(ENTITY_TREE)
				if mt:
					mh_wat1()
	elif wc == ENTITY_CARROT:
		if get_ground_type() != GROUND_SOIL:
			till()
		if plant(ENTITY_CARROT):
			PENDING_CARROT_RESERVE += y_car
			cc, (cx, cy) = get_companion()
			li, pc = loc[cx][cy]
			if li:
				wci = wt[li]
				if wci:
					if wci != cc:
						req[idx] = 0
						return
				if cc == ENTITY_TREE:
					if pc:
						if tr_q:
							req[idx] = 0
							return
				wt[li] = cc
				req[idx] = li
				reqc[idx] = cc
				if cw_ok:
					mh_wat1()
			else:
				req[idx] = 0
		else:
			req[idx] = 0
	else:
		req[idx] = 0
		if plant(wc):
			PENDING_WOOD_RESERVE += y_bush
def ls_spawn(lo, hi, wet, b):
	while hi - lo > 1:
		mid = (lo + hi + 1) // 2
		if not spawn_drone(ls_spawn, mid, hi, wet, b):
			break
		hi = mid
	while num_items(ITEM_BONE) < SNAKE_BONE_GOAL:
		continue
	sun_plant2(lo, 16, wet, b)
def e_3_pl_cw():
	plant(ENTITY_CARROT)
	if num_items(ITEM_WATER):
		if get_water() < 0.25:
			use_item(ITEM_WATER)
def e_3_pl_c(should_water):
	if not EARLY_3X3_COL0_ALL_CARROTS:
		if get_ground_type() != GROUND_SOIL:
			till()
	plant(ENTITY_CARROT)
	if should_water:
		if num_items(ITEM_WATER):
			if get_water() < 0.25:
				use_item(ITEM_WATER)
def e_3_c2_c0():
	global EARLY_3X3_CAR5_NEW
	if can_harvest():
		if num_items(ITEM_CARROT) < 20:
			harvest()
			EARLY_3X3_CAR5_NEW = True
			if num_items(ITEM_CARROT) < 20:
				if num_items(ITEM_HAY) >= 4:
					if num_items(ITEM_WOOD) >= 4:
						e_3_pl_cw()
						EARLY_3X3_CAR5_NEW = False
			else:
				plant(ENTITY_BUSH)
				EARLY_3X3_CAR5_NEW = False
	elif EARLY_3X3_CAR5_NEW:
		if num_items(ITEM_CARROT) < 20:
			e = get_entity_type()
			if e == ENTITY_CARROT:
				EARLY_3X3_CAR5_NEW = False
			elif num_items(ITEM_HAY) >= 4:
				if num_items(ITEM_WOOD) >= 4:
					if e:
						harvest()
					plant(ENTITY_CARROT)
					EARLY_3X3_CAR5_NEW = False
def e_3_c2_car(e3):
	if can_harvest():
		if e3 or num_items(ITEM_CARROT) < 20:
			harvest()
			if e3:
				if unlock(UNLOCK_EXPAND):
					return True
			if num_items(ITEM_CARROT) < 20:
				if num_items(ITEM_HAY) >= 4:
					if num_items(ITEM_WOOD) >= 4:
						if EARLY_3X3_COL0_ALL_CARROTS:
							e_3_pl_cw()
						else:
							e_3_pl_c(True)
			else:
				plant(ENTITY_BUSH)
	else:
		if num_items(ITEM_CARROT) < 20:
			e = get_entity_type()
			if e != ENTITY_CARROT:
				if num_items(ITEM_HAY) >= 4:
					if num_items(ITEM_WOOD) >= 4:
						if e:
							harvest()
						if EARLY_3X3_COL0_ALL_CARROTS:
							plant(ENTITY_CARROT)
						else:
							e_3_pl_c(False)
	return False
def e_3_pt():
	e = get_entity_type()
	if e != ENTITY_TREE:
		if e:
			harvest()
		plant(ENTITY_TREE)
def e_3_e3_u():
	e_3_pt()
	e_3_w7()
def e_3_e3_t(mv):
	if can_harvest():
		harvest()
		if unlock(UNLOCK_EXPAND):
			return True
		plant(ENTITY_TREE)
		e_3_w7()
	else:
		e_3_e3_u()
	move(mv)
	return False
def e_3_e3_01(wt):
	want_c = False
	if num_items(ITEM_CARROT) < 20:
		if num_items(ITEM_HAY) >= 4:
			if num_items(ITEM_WOOD) >= 4:
				want_c = True
	if can_harvest():
		harvest()
		if unlock(UNLOCK_EXPAND):
			return True
		if want_c:
			if EARLY_3X3_COL0_ALL_CARROTS:
				e_3_pl_cw()
			else:
				e_3_pl_c(True)
		else:
			plant(ENTITY_TREE)
			if wt:
				e_3_w7()
	else:
		e = get_entity_type()
		if want_c:
			if e != ENTITY_CARROT:
				if e != ENTITY_TREE:
					if e:
						harvest()
					e_3_pl_c(True)
		elif e != ENTITY_TREE:
			if e:
				harvest()
			plant(ENTITY_TREE)
			if wt:
				e_3_w7()
		elif wt:
			e_3_w7()
	return False
def e_3_c0f(mv):
	if can_harvest():
		harvest()
		plant(ENTITY_CARROT)
	else:
		e_3_c0_unr(0, 0)
	move(mv)
def e_3_c1f(mv):
	e_wh()
	plant(ENTITY_BUSH)
	move(mv)
def e_3_s3_lap():
	e_3_c0f(North)
	e_3_c0f(North)
	e_3_c0f(East)
	e_3_c1f(South)
	e_3_c1f(South)
	e_3_c1f(East)
	harvest()
	move(East)
def e_3_c1g(idx, ix, iy, det, gx, gy):
	det[idx] = False
	cmp = get_companion()
	if cmp:
		cc, (cx, cy) = cmp
		dx = cx - ix
		dy = cy - iy
		if dx:
			for d in gx[dx]:
				move(d)
		if dy:
			for d in gy[dy]:
				move(d)
		e2 = get_entity_type()
		if e2 != cc:
			if cc != ENTITY_TREE or not (cx + cy) % 2:
				if e2:
					if e2 != ENTITY_GRASS:
						harvest()
				if cc == ENTITY_GRASS:
					if get_ground_type() == GROUND_SOIL:
						plant(ENTITY_GRASS)
				elif cc == ENTITY_CARROT:
					if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
						if num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
							if get_ground_type() != GROUND_SOIL:
								till()
							plant(ENTITY_CARROT)
				else:
					plant(cc)
		if dx:
			for d in gx[-dx]:
				move(d)
		if dy:
			for d in gy[-dy]:
				move(d)
def e_3_c1b20(wc, idx, ce, co, ce_t, co_g, gr_q, car_q_all, car_wat, tw_iw, y_tree, y_car, y_bush, loc, loc_o, cs, wt, req, reqc, det):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	if wc == ENTITY_GRASS:
		if get_ground_type() == GROUND_SOIL:
			if co_g:
				till()
			else:
				plant(ENTITY_GRASS)
		if gr_q:
			for rr in LOOP_RANGE_9:
				cmp = get_companion()
				if not cmp:
					req[idx] = 0
					break
				cc, (cx, cy) = cmp
				li, pc = loc[cy][cx]
				if li:
					wci = wt[li]
					if not wci or wci == cc:
						if not pc or cc != ENTITY_TREE:
							wt[li] = cc
							req[idx] = li
							reqc[idx] = cc
							break
				elif cc == cs[pc]:
					req[idx] = 0
					break
				if not rr:
					req[idx] = 0
					break
				plant(ENTITY_GRASS)
		else:
			req[idx] = 0
	elif wc == ENTITY_CARROT:
		if get_ground_type() != GROUND_SOIL:
			till()
		if plant(ENTITY_CARROT):
			PENDING_CARROT_RESERVE += y_car
			mc = False
			if car_q_all:
				for rr in REROLL_TWO_TRIES_TUPLE:
					cmp = get_companion()
					if not cmp:
						req[idx] = 0
						break
					cc, (cx, cy) = cmp
					li, pc = loc[cy][cx]
					if li:
						if not (pc and cc == ENTITY_TREE):
							wci = wt[li]
							if not wci or wci == cc:
								wt[li] = cc
								req[idx] = li
								reqc[idx] = cc
								mc = True
								break
					if pc:
						if cc != ENTITY_TREE:
							req[idx] = 0
							det[idx] = True
							mc = True
							break
					elif not ce_t:
						req[idx] = 0
						det[idx] = True
						mc = True
						break
					if cc == cs[pc]:
						req[idx] = 0
						mc = True
						break
					if not rr:
						req[idx] = 0
						break
					if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST_X15:
						req[idx] = 0
						break
					if num_items(ITEM_HAY) < CARROT_SEED_HAY_COST_X15:
						req[idx] = 0
						break
					harvest()
					if not plant(ENTITY_CARROT):
						req[idx] = 0
						break
			else:
				req[idx] = 0
			if mc:
				if car_wat:
					mh_wat2(0.5, 10)
		else:
			req[idx] = 0
	elif wc == ENTITY_TREE:
		if plant(ENTITY_TREE):
			PENDING_WOOD_RESERVE += y_tree
			if ce_t:
				mh_wat2(0.35, tw_iw)
			for rr in LOOP_RANGE_9:
				cmp = get_companion()
				if not cmp:
					req[idx] = 0
					break
				cc, (cx, cy) = cmp
				li, pc = loc_o[cy][cx]
				if li:
					wci = wt[li]
					if not wci or wci == cc:
						wt[li] = cc
						req[idx] = li
						reqc[idx] = cc
						break
				elif pc:
					if cc == co:
						req[idx] = 0
						if not NEEDS_ANY_HAY:
							det[idx] = True
						break
				elif cc == ce:
					req[idx] = 0
					break
				if not rr:
					req[idx] = 0
					if not li:
						if pc:
							det[idx] = True
					break
				harvest()
				plant(ENTITY_TREE)
		else:
			req[idx] = 0
	else:
		req[idx] = 0
		if plant(wc):
			PENDING_WOOD_RESERVE += y_bush
def ls_main():
	global SUNFLOWER_WEIRD_START_STOCK
	global SUNFLOWER_CHAIN_MAZE_DATA
	SUNFLOWER_WEIRD_START_STOCK = LS_WS
	SUNFLOWER_CHAIN_MAZE_DATA = LS_MZ
	sun_plant2(0, 16, [3, 1.62, 0, 1.0, 2], LS_PW)
	SUNFLOWER_CHAIN_MAZE_DATA = None
def e_3_c0g_w(goal, per, cost, g0):
	global MAZE_CURRENT_TILE
	global MAZE_PATHS_NEED_REBUILD
	global MAZE_SHORTEST_PATHS
	global MAZE_HAS_SHORTCUT_WALL
	global MAZE_WAITING_TILE
	dd = DIR_TILE_INDEX_OFFSET
	dirs = ALL_DIRECTIONS
	rdirs = OPPOSITE_DIRECTIONS
	dmv = {8: North, 1: East, -8: South, -1: West}
	d2mv = {8: (North, South, [North]), 1: (East, West, [East]), -8: (South, North, [South]), -1: (West, East, [West])}
	tm = {North: (0, 8, South), East: (1, 1, West), South: (2, -8, North), West: (3, -1, East)}
	own = MAZE_TILE_OWNER
	known = MAZE_TILE_DEPTH
	paths = MAZE_SHORTEST_PATHS
	home = MAZE_WAITING_TILE
	prb = MAZE_WALLS_TO_CHECK
	lim = g0 + 300 * per
	gmin = goal
	if lim + 1 < gmin:
		gmin = lim + 1
	gmin4 = gmin - 4 * per
	cur = MAZE_CURRENT_TILE
	own_t = {}
	own_s = {None: -1}
	for ox_i in own:
		otk = (ox_i % 8, ox_i // 8)
		own_t[otk] = ox_i
		own_s[otk] = ox_i
	pref_t = None
	t = measure()
	if t == None or not (t in own_t):
		if cur != home:
			cur, pref_t = mz_walk_home(cur, home, own_s, None)
	last = -1
	pend_wk = []
	lp_q = None
	lp_i = 0
	lp_p = None
	goal_h = goal - per
	goal_h4 = goal_h - 4 * per
	goal_h8 = goal_h - 8 * per
	g_now = num_items(ITEM_GOLD)
	pno = None
	can_med = len(own) >= 4
	g20 = goal - 20 * per
	med_cnt = 0
	med_st = 0
	med_q = None
	med_best_v = home
	ap_p = {}
	while True:
		if pref_t:
			t = pref_t
			pref_t = None
		else:
			t = measure()
			if not t:
				MAZE_CURRENT_TILE = cur
				if num_items(ITEM_GOLD) >= goal:
					return 0
				return 1
		tx, ty = t
		c = tx + ty * 8
		if c in own:
			while True:
				has_crp = False
				if cur == home:
					if c in paths:
						pk, crp, lpk = paths[c]
						has_crp = True
						for d in pk:
							move(d)
						cur = c
					else:
						mz_walk(cur, c, 9999)
						cur = c
				else:
					need_w = True
					if c in ap_p:
						ap = ap_p[c]
						if cur in ap:
							need_w = False
							z = cur
							while z != c:
								loc_p = ap[z]
								move(dmv[loc_p - z])
								z = loc_p
							cur = c
					if need_w:
						if cur in ap_p:
							ap = ap_p[cur]
							if c in ap:
								need_w = False
								st = None
								z = c
								while z != cur:
									loc_p = ap[z]
									st = (dmv[z - loc_p], st)
									z = loc_p
								while st:
									mv, st = st
									move(mv)
								cur = c
					if need_w:
						if cur in paths:
							if c in paths:
								p, rp_cur, lp = paths[cur]
								q, crp, lq = paths[c]
								has_crp = True
								j = 0
								if lp <= lq:
									for d in p:
										if d != q[j]:
											break
										j += 1
								else:
									for d in q:
										if d != p[j]:
											break
										j += 1
								if j < lp:
									rp = rp_cur
									if j:
										for iter_idx in range(lp - j):
											rd, nx, rp = rp
											move(rd)
									else:
										while rp:
											rd, nx, rp = rp
											move(rd)
								if j:
									for d in q[j:]:
										move(d)
								else:
									for d in q:
										move(d)
								cur = c
								need_w = False
						if need_w:
							mz_walk(cur, c, 9999)
							cur = c
				if g_now >= goal_h8:
					hr = mz_try_harv(goal_h, goal)
					if hr < 2:
						if not hr:
							return 0
						break
				if use_item(ITEM_WEIRD_SUBSTANCE, cost):
					g_now += per
					pno = None
					last = -1
					nt = measure()
					if nt in own_t:
						cg = False
						if c in prb:
							cpr = prb[c]
							for cd in cpr:
								if can_move(cd):
									mz_open_dirs(c, cpr, prb, tm, MAZE_OPEN_NEIGHBORS, MAZE_OPEN_NEIGHBORS[c])
									cg = True
									break
						elif mz_try_cell(c, prb, tm, 8, 7, 56):
							cg = True
						if cg:
							pend_wk.append(c)
							if not med_st:
								if can_med:
									med_st = 1
							MAZE_HAS_SHORTCUT_WALL = True
						t = nt
						c = own_t[nt]
						continue
				else:
					nt = -1
					if mz_endh(lim, cost):
						MAZE_CURRENT_TILE = cur
						return 2
				if not has_crp:
					if c in paths:
						p0, crp, l0 = paths[c]
						has_crp = True
				if has_crp:
					x, wk, brk, ow2 = mz_wh_prb(c, crp, nt, own_s, prb, tm, 8, 7, 56)
					if wk:
						if not med_st:
							if can_med:
								med_st = 1
						if brk or (measure() in own_t):
							pend_wk += wk
							MAZE_HAS_SHORTCUT_WALL = True
						else:
							pr = mz_relax_bfs(wk, paths, 7, own_t, d2mv, None, None)
							if pr:
								pend_wk += wk
								pref_t = pr
					cur = x
					if ow2:
						t = ow2
						c = own_t[ow2]
						continue
				else:
					cur, loc_p = mz_walk_home(cur, home, own_s, nt)
					if loc_p != None:
						pref_t = loc_p
				break
			continue
		go_for = False
		adj_k = -1
		did_f = False
		if c != last:
			last = c
			old_pno = pno
			pno = t
			g_now = num_items(ITEM_GOLD)
			if g_now >= gmin:
				if g_now >= goal:
					return 0
				if g_now > lim:
					MAZE_CURRENT_TILE = cur
					return 1
			df = c - cur
			if df in dmv:
				if df == 8:
					if can_move(North):
						adj_k = 0
						go_for = True
				elif df == -8:
					if can_move(South):
						adj_k = 2
						go_for = True
				elif df == 1:
					if tx:
						if can_move(East):
							adj_k = 1
							go_for = True
				elif tx < 7:
					if can_move(West):
						adj_k = 3
						go_for = True
			if not go_for:
				if MAZE_PATHS_NEED_REBUILD:
					adj = MAZE_OPEN_NEIGHBORS
					if lp_q == None:
						lp_p = {home: ([], None, 0)}
						lp_q = [home]
						lp_i = 0
					intr_p = False
					if lp_i > 0:
						lp_q = lp_q[lp_i:]
						lp_i = 0
					lmi = True
					lqa = lp_q.append
					for x in lp_q:
						if lmi:
							t3 = measure()
							if t3 in own_t:
								pref_t = t3
								intr_p = True
								break
						lmi = not lmi
						lp_i += 1
						px, rx, lpx = lp_p[x]
						axl = adj[x]
						if x in own:
							if x not in prb:
								if len(axl) == 4:
									prb[x] = ()
								else:
									pr0 = []
									px0 = x % 8
									if x < 56:
										if (x + 8) not in axl:
											pr0.append(North)
									if px0 < 7:
										if (x + 1) not in axl:
											pr0.append(East)
									if x >= 8:
										if (x - 8) not in axl:
											pr0.append(South)
									if px0:
										if (x - 1) not in axl:
											pr0.append(West)
									if pr0:
										prb[x] = pr0
									else:
										prb[x] = ()
								lmi = True
						elif lpx >= 7:
							continue
						lpx1 = lpx + 1
						for y in axl:
							if y not in lp_p:
								u_d, rd, fd1 = d2mv[y - x]
								lp_p[y] = (px + fd1, (rd, x, rx), lpx1)
								lqa(y)
					if intr_p:
						continue
					MAZE_PATHS_NEED_REBUILD = False
					MAZE_SHORTEST_PATHS = lp_p
					paths = lp_p
					lp_q = None
				if pend_wk:
					pr = mz_relax_bfs(pend_wk, paths, 7, own_t, d2mv, None, None)
					if pr != None:
						pref_t = pr
						continue
					pend_wk = []
				if cur == home:
					if c in paths:
						p0, r0, loc_lp = paths[c]
						if loc_lp <= 4:
							go_for = True
						elif old_pno:
							if loc_lp <= 7:
								ox, oy = old_pno
								if loc_lp < abs(tx - ox) + abs(ty - oy):
									go_for = True
				if not go_for:
					if med_st:
						if cur == home:
							if med_st < 2:
								if g_now >= g20:
									med_st = 0
							if med_st == 1:
								ad = MAZE_OPEN_NEIGHBORS
								med_home_s = 0
								ok_h = True
								mc_hi = []
								med_cands = []
								mc2 = []
								for v in own:
									if v in paths:
										p0, r0, lv = paths[v]
										med_home_s += lv
										if v != home:
											dv = len(ad[v])
											if dv >= 3:
												if lv <= 2:
													mc_hi.append(v)
												else:
													med_cands.append(v)
											elif not mc_hi:
												if not med_cands:
													if dv == 2:
														mc2.append(v)
									else:
										ok_h = False
										break
								if ok_h:
									if mc_hi:
										med_cands = mc_hi + med_cands
									elif not med_cands:
										med_cands = mc2
									min_g = len(own) // 5
									if min_g < 1:
										min_g = 1
									med_ci = 0
									med_q = None
									med_best_v = home
									med_best_s = med_home_s - min_g + 1
									med_st = 2
								else:
									med_st = 0
							if med_st == 2:
								ad = MAZE_OPEN_NEIGHBORS
								intr = False
								own_m1 = len(own) - 1
								mc_n = len(med_cands)
								t1 = {t: 1}
								while med_ci < mc_n:
									pruned = False
									if not med_q:
										med_v0 = med_cands[med_ci]
										med_lb = own_m1
										med_rem = own_m1
										med_par = {med_v0: -1}
										if med_lb >= med_best_s:
											pruned = True
										else:
											med_q = None
											for loc_y in ad[med_v0]:
												med_par[loc_y] = med_v0
												med_q = (loc_y, med_q)
												if loc_y in own:
													med_rem -= 1
											if med_rem:
												med_lb += med_rem
												if med_lb >= med_best_s:
													pruned = True
											else:
												med_q = None
											med_nq2 = None
									if not pruned:
										while med_q:
											loc_t3 = measure()
											if loc_t3 not in t1:
												pref_t = loc_t3
												intr = True
												break
											while med_q:
												loc_x, med_q = med_q
												for loc_y in ad[loc_x]:
													if loc_y not in med_par:
														med_par[loc_y] = loc_x
														med_nq2 = (loc_y, med_nq2)
														if loc_y in own:
															med_rem -= 1
															if not med_rem:
																med_q = None
																break
											if not med_rem:
												break
											med_lb += med_rem
											if med_lb >= med_best_s:
												pruned = True
												break
											med_q = med_nq2
											med_nq2 = None
										if intr:
											break
									ap_p[med_v0] = med_par
									if not pruned:
										if not med_rem:
											if med_lb < med_best_s:
												med_best_s = med_lb
												med_best_v = med_v0
									med_q = None
									med_ci += 1
								if intr:
									continue
								if med_best_v != home:
									if med_best_v in paths:
										med_np = {med_best_v: ([], None, 0)}
										med_nq = (med_best_v, [], None, None)
										med_nq2 = None
										med_ni = 0
										med_st = 3
									else:
										med_st = 0
								else:
									med_st = 0
							if med_st == 3:
								ad = MAZE_OPEN_NEIGHBORS
								intr3 = False
								t1 = {t: 1}
								while med_nq:
									loc_t3 = measure()
									if loc_t3 not in t1:
										pref_t = loc_t3
										intr3 = True
										break
									ln1 = med_ni + 1
									while med_nq:
										x, px, rx, med_nq = med_nq
										if x in own or med_ni < 7:
											for y in ad[x]:
												if y not in med_np:
													u_d, rd, fd1 = d2mv[y - x]
													py = px + fd1
													ry = (rd, x, rx)
													med_np[y] = (py, ry, ln1)
													med_nq2 = (y, py, ry, med_nq2)
									med_nq = med_nq2
									med_nq2 = None
									med_ni = ln1
								if intr3:
									continue
								if med_best_v in paths:
									loc_p0, loc_r0, loc_l0 = paths[med_best_v]
									for loc_d in loc_p0:
										move(loc_d)
									home = med_best_v
									cur = home
									MAZE_WAITING_TILE = home
									MAZE_SHORTEST_PATHS = med_np
									paths = med_np
									MAZE_PATHS_NEED_REBUILD = False
									lp_q = None
									med_st = 0
									med_cnt += 1
									if med_cnt >= 12:
										can_med = False
									continue
								med_st = 0
		if not go_for:
			lt_p = t
			lt1 = {lt_p: 1}
			if cur == home:
				t = measure()
				while t in lt1:
					t = measure()
				if t in own_t:
					c0 = own_t[t]
					if c0 in paths:
						c = c0
						fpk, frp, fl0 = paths[c0]
						for d in fpk:
							move(d)
						if g_now >= goal_h4:
							hr = mz_try_harv(goal_h, goal)
							if hr < 2:
								cur = c
								if not hr:
									return 0
								continue
						fok = use_item(ITEM_WEIRD_SUBSTANCE, cost)
						did_f = True
					else:
						pref_t = t
						continue
				else:
					pref_t = t
					continue
			else:
				t = measure()
				while t in lt1:
					t = measure()
				pref_t = t
				continue
		if did_f:
			cur = c
			if fok:
				g_now += per
				pno = None
				last = -1
				nt = measure()
				if nt in own_t:
					pref_t = nt
					continue
			else:
				nt = -1
				if mz_endh(lim, cost):
					MAZE_CURRENT_TILE = cur
					return 2
			x, wk, brk, ow2 = mz_wh_prb(c, frp, nt, own_s, prb, tm, 8, 7, 56)
			if ow2:
				pref_t = ow2
			if wk:
				if not med_st:
					if can_med:
						med_st = 1
				if brk or (measure() in own_t):
					pend_wk += wk
					MAZE_HAS_SHORTCUT_WALL = True
				else:
					pr = mz_relax_bfs(wk, paths, 7, own_t, d2mv, None, None)
					if pr:
						pend_wk += wk
						pref_t = pr
			cur = x
			continue
		if go_for:
			aborted = False
			abt_t = None
			if adj_k >= 0:
				move(dirs[adj_k])
				adj = MAZE_OPEN_NEIGHBORS
				if c not in known:
					known[c] = known[cur] + 1
					MAZE_PARENT_DIR[c] = (rdirs[adj_k], dirs[adj_k], cur)
				if cur in adj:
					if c not in adj[cur]:
						adj[cur].append(c)
						if c in adj:
							adj[c].append(cur)
						else:
							adj[c] = [cur]
						if cur in paths:
							if c not in paths:
								pc0, rc0, lc0 = paths[cur]
								if lc0 < 4:
									paths[c] = (pc0 + [dirs[adj_k]], (rdirs[adj_k], cur, rc0), lc0 + 1)
				prev_cur = cur
				cur = c
			elif cur == home and c in paths:
				gms = False
				g0_r = g_now
				t1 = {t: 1}
				pc1, rc1, lc1 = paths[c]
				for d in pc1:
					if gms:
						if num_items(ITEM_GOLD) != g0_r:
							aborted = True
							abt_t = measure()
							break
						t2 = measure()
						if t2 not in t1:
							aborted = True
							abt_t = t2
							break
					move(d)
					gms = True
				if aborted:
					cur = get_pos_x() + get_pos_y() * 8
				else:
					cur = c
			else:
				mz_walk(cur, c, 9999)
				cur = c
			if aborted:
				if abt_t in own_t:
					pref_t = abt_t
				elif cur != home and cur in paths:
					p0, rrp, l0 = paths[cur]
					cur, wk, ow0 = mz_wh_ab(cur, own_s, prb, tm, rrp, 8, 7, 56)
					if ow0:
						pref_t = ow0
					if wk:
						if not med_st:
							if can_med:
								med_st = 1
						pend_wk += wk
						MAZE_HAS_SHORTCUT_WALL = True
				continue
			if g_now >= goal_h8:
				hr = mz_try_harv(goal_h, goal)
				if hr < 2:
					if not hr:
						return 0
					continue
			if can_harvest():
				ok = use_item(ITEM_WEIRD_SUBSTANCE, cost)
			else:
				ok = False
			if ok:
				g_now += per
				pno = None
				last = -1
				nt = measure()
				if nt in own_t:
					pref_t = nt
					continue
			else:
				nt = -1
				if mz_endh(lim, cost):
					MAZE_CURRENT_TILE = cur
					return 2
			if adj_k >= 0 and c not in paths:
				move(rdirs[adj_k])
				cur = prev_cur
			elif c in paths:
				p0, wh_r, l0 = paths[c]
				x, wk, brk, ow2 = mz_wh_prb(c, wh_r, nt, own_s, prb, tm, 8, 7, 56)
				if ow2:
					pref_t = ow2
				if wk:
					if not med_st:
						if can_med:
							med_st = 1
					if brk or (measure() in own_t):
						pend_wk += wk
						MAZE_HAS_SHORTCUT_WALL = True
					else:
						pr = mz_relax_bfs(wk, paths, 7, own_t, d2mv, None, None)
						if pr:
							pend_wk += wk
							pref_t = pr
				cur = x
			else:
				mz_walk(cur, home, 9999)
				cur = home
def e_3_pcw(up, c, pt, new_us, pm):
	for e0, mv, fm, cur, x, pa, pb, dd, u8 in up:
		move(mv)
		for d0 in pa:
			if can_move(d0):
				if mz_ph1d(cur, c, pa, pt, new_us, pm):
					return False
				break
	return True
def mz1d_fch(pnd, c, pd, n, dc, do_f):
	if num_items(ITEM_GOLD) >= MAZE_GOLD_GOAL or not use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST):
		return (-1, -1, -1)
	t0 = measure()
	if not t0:
		return (-1, -1, -1)
	tx0, ty0 = t0
	tc0 = tx0 + ty0 * n
	if not do_f or tc0 not in pd:
		return (tc0, tx0, ty0)
	cur_p = pnd
	while tc0 in pd:
		a = cur_p
		b = pd[tc0]
		up = []
		dn = []
		while a[7] > b[7]:
			up.append(a[1])
			a = a[0]
		while b[7] > a[7]:
			dn.append(b[2])
			b = b[0]
		while a[4] != b[4]:
			up.append(a[1])
			a = a[0]
			dn.append(b[2])
			b = b[0]
		if len(up) + len(dn) > dc:
			break
		for m_f in up:
			move(m_f)
		for m_f in dn[::-1]:
			move(m_f)
		cur_p = pd[tc0]
		if num_items(ITEM_GOLD) >= MAZE_GOLD_GOAL or not use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST):
			tc0 = -1
			tx0 = -1
			break
		t0 = measure()
		if t0:
			tx0, ty0 = t0
			tc0 = tx0 + ty0 * n
		else:
			tc0 = -1
			tx0 = -1
			break
	if cur_p[4] != c:
		a = cur_p
		b = pnd
		dn = []
		while a[7] > b[7]:
			move(a[1])
			a = a[0]
		while b[7] > a[7]:
			dn.append(b[2])
			b = b[0]
		while a[4] != b[4]:
			move(a[1])
			a = a[0]
			dn.append(b[2])
			b = b[0]
		for m_f in dn[::-1]:
			move(m_f)
	return (tc0, tx0, ty0)
def e_3_t1_hi(seed):
	if num_items(ITEM_WOOD) < 32 or num_items(ITEM_HAY) < 32:
		return False
	for iter_idx in (0, 1):
		if plant(ENTITY_CARROT):
			while get_water() < 0.75 and num_items(ITEM_WATER):
				use_item(ITEM_WATER)
			if num_items(ITEM_FERTILIZER):
				use_item(ITEM_FERTILIZER)
			else:
				while not can_harvest():
					continue
			harvest()
		if plant(ENTITY_PUMPKIN):
			return True
	return False
def e_pm_hvc():
	# stands in for harvest() in e_pm_go once power_mini sees that the 4x4 round will end short of Expand 4's
	# 50 carrots: a carrot goes on each of the next cut cells that get no replant, and the round's last cut
	# walks back to harvest them
	global MINI_POWER_HARVEST
	global MINI_POWER_4X4_CARROTS
	global MINI_POWER_CARROT_SKIP
	global MINI_POWER_CARROT_NEED
	global MINI_POWER_CARROT_LEFT
	harvest()
	MINI_POWER_CARROT_LEFT -= 1
	if MINI_POWER_CARROT_SKIP:
		MINI_POWER_CARROT_SKIP -= 1
	elif MINI_POWER_CARROT_NEED > 0:
		MINI_POWER_CARROT_NEED -= 1
		if plant(ENTITY_CARROT):
			if get_water() < 0.5:
				use_item(ITEM_WATER)
			MINI_POWER_4X4_CARROTS = (MINI_POWER_CURRENT_FLOWERS, MINI_POWER_4X4_CARROTS)
	elif MINI_POWER_CARROT_LEFT < 1:
		MINI_POWER_HARVEST = harvest
		pc = MINI_POWER_4X4_CARROTS
		MINI_POWER_4X4_CARROTS = None
		if get_world_size() == 4:
			while pc:
				dx = (pc[0] // 7 - get_pos_x()) % 4
				if dx == 3:
					move(West)
				else:
					for iter_idx in range(dx):
						move(East)
				dy = (pc[0] % 7 - get_pos_y()) % 4
				if dy == 3:
					move(South)
				else:
					for iter_idx in range(dy):
						move(North)
				if get_entity_type() == ENTITY_CARROT:
					while not can_harvest():
						continue
					harvest()
				pc = pc[1]
def wsub_dry(i, goal):
	if i:
		left = [(7, 5), (6, 4), (7, 3), (7, 1), (6, 0)]
	elif get_pos_x() < 2:
		left = [(1, 7), (3, 7), (5, 7), (7, 7)]
	else:
		left = [(3, 7), (1, 7), (7, 7), (5, 7)]
	while left:
		nxt = []
		for c in left:
			if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
				return
			x, y = c
			go_n(x, y, 8)
			if get_entity_type() == ENTITY_TREE:
				if can_harvest():
					use_item(ITEM_WEIRD_SUBSTANCE)
					harvest()
				else:
					nxt.insert(0, c)
		left = nxt
def e_3_wt():
	if get_water() >= 0.45:
		if get_entity_type() == ENTITY_TREE:
			while not can_harvest():
				continue
def _run_3x3():
	global EARLY_3X3_COL0_CARROT_COUNT
	global EARLY_3X3_COL0_ALL_CARROTS
	global EARLY_3X3_COL0_WATER_SKIP
	global EARLY_3X3_CAR5_NEW
	x = get_pos_x()
	move(East)
	x = (x + 1) % 3
	EARLY_3X3_COL0_CARROT_COUNT = 0
	EARLY_3X3_COL0_ALL_CARROTS = False
	EARLY_3X3_COL0_WATER_SKIP = False
	EARLY_3X3_CAR5_NEW = True
	m_nne = (North, North, East)
	m_sse = (South, South, East)
	t1 = num_unlocked(UNLOCK_TREES) >= 1
	if not t1:
		if x == 1:
			for mv in m_sse:
				if can_harvest():
					harvest()
					if not t1 and unlock(UNLOCK_TREES):
						t1 = True
					plant(ENTITY_BUSH)
				elif e_3_b_unr():
					if not t1 and unlock(UNLOCK_TREES):
						t1 = True
					plant(ENTITY_BUSH)
				move(mv)
			x = 2
		if not t1 and x == 2:
			yb = get_pos_y()
			if yb == 1:
				if can_harvest():
					harvest()
				move(North)
			elif yb == 0:
				if can_harvest():
					harvest()
				move(South)
			if can_harvest():
				harvest()
			move(East)
			x = 0
	clim = 64
	w3 = 0.01
	c0b = False
	wlim = 50
	c1_s3b = False
	while not t1:
		if EARLY_3X3_COL0_ALL_CARROTS and EARLY_3X3_COL0_WATER_SKIP and c1_s3b:
			break
		wcnt = 0
		chk_cl = num_items(ITEM_CARROT) >= clim - 15
		for mv in m_nne:
			if can_harvest():
				harvest()
				if chk_cl and num_items(ITEM_CARROT) >= clim and num_items(ITEM_WOOD) < 50:
					plant(ENTITY_BUSH)
					c0b = True
					wlim = 35
					if not EARLY_3X3_COL0_ALL_CARROTS:
						EARLY_3X3_COL0_CARROT_COUNT = 0
				else:
					e_3_pc0(w3)
					if get_water() >= 0.15:
						wcnt += 1
			else:
				if e_3_c0_unr(w3, clim):
					c0b = True
					wlim = 35
				elif get_water() >= 0.15:
					wcnt += 1
			move(mv)
		if wcnt == 3:
			EARLY_3X3_COL0_WATER_SKIP = True
		for mv in m_sse:
			if can_harvest():
				harvest()
				plant(ENTITY_BUSH)
			elif e_3_b_unr():
				plant(ENTITY_BUSH)
			move(mv)
		c1_s3b = True
		harvest()
		move(East)
	while not t1:
		ic = num_items(ITEM_CARROT)
		if ic < 49:
			if ic < 34:
				e_3_s3_lap()
			e_3_s3_lap()
			continue
		for mv in m_nne:
			rdy = can_harvest()
			if not rdy:
				rdy = e_3_c0_hi_unr(clim)
			if rdy:
				harvest()
				iw = num_items(ITEM_WOOD)
				if iw >= 50:
					if unlock(UNLOCK_TREES):
						t1 = True
						break
					plant(ENTITY_CARROT)
				elif num_items(ITEM_CARROT) >= clim:
					plant(ENTITY_BUSH)
					c0b = True
					wlim = 35
				else:
					plant(ENTITY_CARROT)
			move(mv)
		if t1:
			break
		chk_c1 = num_items(ITEM_CARROT) >= 88 and num_items(ITEM_WOOD) >= 35
		for mv in m_sse:
			if can_harvest():
				harvest()
				if chk_c1 and unlock(UNLOCK_TREES):
					t1 = True
					break
				plant(ENTITY_BUSH)
			elif e_3_b_unr():
				if chk_c1 and unlock(UNLOCK_TREES):
					t1 = True
					break
				plant(ENTITY_BUSH)
			move(mv)
		if t1:
			break
		if num_items(ITEM_HAY) < 55:
			harvest()
		move(East)
	# Phase 2: Trees 1 -> Speed 3 (50w + 50c) on 5-move 3C + 1T cycle:
	# (0,0)[C] -> N -> (0,1)[C] -> N -> (0,2)[C] -> W -> (2,2)[T] -> N -> (2,0)[B] -> E -> (0,0)
	s3 = num_unlocked(Unlocks.Speed) >= 3
	if not s3:
		e_3_go(2, 2)
		if get_entity_type() != ENTITY_TREE:
			if can_harvest():
				harvest()
			plant(ENTITY_TREE)
		if get_water() < 0.55:
			if use_item(ITEM_WATER):
				if get_water() < 0.55:
					use_item(ITEM_WATER)
		move(North)
		if get_entity_type() != ENTITY_BUSH:
			if can_harvest():
				harvest()
			plant(ENTITY_BUSH)
		move(East)
	s3_steps = ((North, True), (North, False), (West, True))
	while not s3:
		for mv, tc in s3_steps:
			e = get_entity_type()
			if e == ENTITY_CARROT:
				e_wh()
				if num_items(ITEM_CARROT) >= 50:
					if unlock(Unlocks.Speed):
						if tc:
							plant(ENTITY_TREE)
						else:
							plant(ENTITY_BUSH)
						s3 = True
						break
					if tc:
						plant(ENTITY_TREE)
					else:
						plant(ENTITY_BUSH)
				elif num_items(ITEM_WOOD):
					if num_items(ITEM_HAY):
						plant(ENTITY_CARROT)
						if get_water() < 0.2:
							use_item(ITEM_WATER)
					else:
						plant(ENTITY_GRASS)
				elif not num_items(ITEM_HAY):
					plant(ENTITY_GRASS)
				else:
					plant(ENTITY_BUSH)
			else:
				if can_harvest():
					harvest()
					if unlock(Unlocks.Speed):
						if tc:
							plant(ENTITY_TREE)
						else:
							plant(ENTITY_BUSH)
						s3 = True
						break
				elif e:
					e_wh()
					if unlock(Unlocks.Speed):
						if tc:
							plant(ENTITY_TREE)
						else:
							plant(ENTITY_BUSH)
						s3 = True
						break
				if get_ground_type() != GROUND_SOIL:
					till()
				if num_items(ITEM_CARROT) >= 50:
					# Speed 3's carrots are in hand and only its wood is missing: a bush (wood)
					# instead of another carrot (which costs wood)
					if tc:
						plant(ENTITY_TREE)
					else:
						plant(ENTITY_BUSH)
				elif num_items(ITEM_WOOD):
					if num_items(ITEM_HAY):
						plant(ENTITY_CARROT)
						if get_water() < 0.2:
							use_item(ITEM_WATER)
					else:
						plant(ENTITY_GRASS)
				elif not num_items(ITEM_HAY):
					plant(ENTITY_GRASS)
				else:
					plant(ENTITY_BUSH)
			move(mv)
		if s3:
			break
		e_wh()
		if unlock(Unlocks.Speed):
			s3 = True
			break
		plant(ENTITY_TREE)
		if get_water() < 0.55:
			use_item(ITEM_WATER)
		move(North)
		move(East)
	# Phase 3: Grass 2 (300h) + Trees 2 (300h) burst on (2,2)!
	g2 = num_unlocked(UNLOCK_GRASS) >= 2
	if not g2 or num_unlocked(UNLOCK_TREES) < 2:
		e_3_go(2, 1)
		if get_entity_type() != ENTITY_BUSH:
			if can_harvest():
				harvest()
			plant(ENTITY_BUSH)
		move(North)
		if get_entity_type() != ENTITY_GRASS:
			harvest()
		if get_ground_type() == GROUND_SOIL:
			till()
		if not g2:
			while True:
				ih = num_items(ITEM_HAY)
				if ih >= 300:
					unlock(UNLOCK_GRASS)
					g2 = True
					break
				wv = get_water()
				if wv < 0.65:
					if use_item(ITEM_WATER):
						wv += 0.25
						if wv < 0.65:
							if use_item(ITEM_WATER):
								wv += 0.25
				if wv >= 0.65:
					if ih <= 250:
						e_o_h10()
					else:
						sk = (299 - ih) // 5
						if sk > 0:
							for iter_idx in range(sk):
								harvest()
						else:
							e_wh()
				else:
					sk = (299 - ih) // 5
					if sk > 0:
						for iter_idx in range(sk):
							e_wh()
					else:
						e_wh()
		if num_unlocked(UNLOCK_TREES) < 2:
			while True:
				ih = num_items(ITEM_HAY)
				if ih >= 300:
					unlock(UNLOCK_TREES)
					break
				wv = get_water()
				if wv < 0.65:
					if use_item(ITEM_WATER):
						wv += 0.25
				if wv >= 0.65:
					if ih <= 200:
						e_o_h10()
					else:
						sk = (299 - ih) // 10
						if sk > 0:
							for iter_idx in range(sk):
								harvest()
						else:
							e_wh()
				else:
					sk = (299 - ih) // 10
					if sk > 0:
						for iter_idx in range(sk):
							e_wh()
					else:
						e_wh()
	plant(ENTITY_TREE)
	e_3_w7()
	move(South)
	if can_harvest():
		harvest()
	move(West)
	nw2 = num_unlocked(Unlocks.Watering) < 2
	nc2 = num_unlocked(UNLOCK_CARROTS) < 2
	st = 0
	e_3_e3_u()
	move(West)
	e_3_c2_car(False)
	move(South)
	for mv, do_w in ((South, True), (West, False)):
		if can_harvest():
			harvest()
			plant(ENTITY_TREE)
		else:
			e_3_pt()
		if do_w:
			e_3_w7()
		move(mv)
	move(South)
	if can_harvest():
		harvest()
	move(West)
	if can_harvest():
		harvest()
		if nw2 and unlock(Unlocks.Watering):
			nw2 = False
		plant(ENTITY_TREE)
		e_3_w7()
	move(West)
	e_3_c2_car(False)
	move(South)
	ng3 = num_unlocked(UNLOCK_GRASS) < 3
	while ng3:
		e_3_wt()
		if can_harvest():
			harvest()
			if nw2:
				if unlock(Unlocks.Watering):
					nw2 = False
			elif unlock(UNLOCK_GRASS):
				ng3 = False
				plant(ENTITY_TREE)
				break
			plant(ENTITY_TREE)
		e_3_w7()
		move(South)
		if can_harvest():
			harvest()
			if nw2:
				if unlock(Unlocks.Watering):
					nw2 = False
			elif unlock(UNLOCK_GRASS):
				ng3 = False
				plant(ENTITY_TREE)
				break
			plant(ENTITY_TREE)
		move(West)
		e_3_wt()
		if can_harvest():
			harvest()
			if nw2:
				if unlock(Unlocks.Watering):
					nw2 = False
			elif unlock(UNLOCK_GRASS):
				ng3 = False
				break
			plant(ENTITY_TREE)
		e_3_w7()
		move(South)
		if can_harvest():
			harvest()
		move(West)
		e_3_wt()
		if can_harvest():
			harvest()
			if nw2:
				if unlock(Unlocks.Watering):
					nw2 = False
			elif unlock(UNLOCK_GRASS):
				ng3 = False
				plant(ENTITY_TREE)
				break
			plant(ENTITY_TREE)
		e_3_w7()
		move(West)
		if EARLY_3X3_COL0_ALL_CARROTS:
			e_3_c2_c0()
		else:
			e_3_c2_car(False)
		move(South)
	if num_unlocked(UNLOCK_TREES) < 3:
		e_3_go(2, 1)
		plant(ENTITY_BUSH)
		move(North)
		if get_entity_type() != ENTITY_GRASS:
			harvest()
		if get_ground_type() == GROUND_SOIL:
			till()
		while True:
			ih = num_items(ITEM_HAY)
			if ih >= 1200:
				break
			wv = get_water()
			if wv < 0.65:
				if use_item(ITEM_WATER):
					wv += 0.25
			if wv >= 0.65:
				if ih <= 1000:
					e_o_h10()
				else:
					sk = (1199 - ih) // 20
					if sk > 0:
						for iter_idx in range(sk):
							harvest()
					else:
						e_wh()
			else:
				sk = (1199 - ih) // 20
				if sk > 0:
					for iter_idx in range(sk):
						e_wh()
				else:
					e_wh()
		unlock(UNLOCK_TREES)
		if unlock(UNLOCK_EXPAND):
			return
		# Standing at (2,2): (0,2) is 1 East (ripe Tree), (0,1) is 1 South of (0,2) (ripe Carrot)!
		move(East)
		if True:
			harvest()
			if unlock(UNLOCK_EXPAND):
				return
		move(South)
		if can_harvest():
			harvest()
			if unlock(UNLOCK_EXPAND):
				return
			if num_items(ITEM_CARROT) < 20 and num_items(ITEM_HAY) >= 4 and num_items(ITEM_WOOD) >= 4:
				e_3_pl_cw()
		move(South)
		st = 0
	while True:
		if st <= 0:
			if e_3_e3_01(True):
				return
			move(South)
		if st <= 1:
			if e_3_e3_01(False):
				return
			move(West)
		if st <= 2:
			if e_3_e3_t(South):
				return
		if st <= 3:
			if can_harvest():
				harvest()
			move(West)
		if st <= 4:
			if e_3_e3_t(West):
				return
		if e_3_c2_car(True):
			return
		move(South)
		st = 0
if num_unlocked(Unlocks.Expand) < 3:
	_run_3x3()
def e_pm_go(mc, mtab):
	global MINI_POWER_CURRENT_FLOWERS
	for d in mtab[mc - MINI_POWER_CURRENT_FLOWERS]:
		move(d)
	MINI_POWER_CURRENT_FLOWERS = mc
	if not can_harvest():
		use_item(ITEM_WATER)
		while not can_harvest():
			continue
	MINI_POWER_HARVEST()
def e_pm_one(b, mtab):
	for mc in b:
		break
	b.pop(mc)
	e_pm_go(mc, mtab)
def e_pm_one_d(b, mtab):
	for mc in b:
		break
	e_pm_go(mc, mtab)
def e_pm_rip(b, dtab, mtab):
	c = MINI_POWER_CURRENT_FLOWERS
	bd = 99
	mc = 0
	for qc in b:
		dd = dtab[qc - c]
		if dd < bd:
			bd = dd
			mc = qc
	b.pop(mc)
	e_pm_go(mc, mtab)
def e_pm_chk(b, dtab, mtab):
	now = get_time()
	c = MINI_POWER_CURRENT_FLOWERS
	bd = 99
	br = 999999999
	mc = 0
	nr = True
	all_r = True
	for qc in b:
		r = b[qc]
		if r <= now:
			dd = dtab[qc - c]
			if dd < bd:
				bd = dd
				mc = qc
			nr = False
		else:
			all_r = False
			if nr:
				if r < br:
					br = r
					mc = qc
	b.pop(mc)
	e_pm_go(mc, mtab)
	return all_r
def e_pm_p0(bk, c):
	harvest()
	if get_ground_type() != GROUND_SOIL:
		till()
	plant(ENTITY_SUNFLOWER)
	bk[measure()][c] = get_time() + 1.75 / (0.25 + get_water())
def e_pm4_p1(bk, c):
	harvest()
	plant(ENTITY_SUNFLOWER)
	bk[measure()][c] = get_time() + 1.75 / (0.25 + get_water())
def e_pm_pf1(bk, c):
	plant(ENTITY_SUNFLOWER)
	m = measure()
	wv = get_water()
	if wv:
		if m >= 12:
			if use_item(ITEM_WATER):
				wv += 0.25
		bk[m][c] = get_time() + 1.75 / (0.25 + wv)
	elif m >= 10:
		if use_item(ITEM_WATER):
			bk[m][c] = get_time() + 3.5
		else:
			bk[m][c] = get_time() + 7.0
	else:
		bk[m][c] = get_time() + 7.0
def e_pm4_p2(bk, c):
	till()
	e_pm_pf1(bk, c)
def e_pm6_f1(bk, c):
	harvest()
	if get_ground_type() != GROUND_SOIL:
		till()
	e_pm_pf1(bk, c)
def e_pm4_walk(bk, c, d1, d2, d3, d4, t1, t2, t3, t4):
	for iter_idx in (0, 1, 2):
		move(d1)
		c = t1[c]
		e_pm4_p1(bk, c)
		move(d2)
		c = t2[c]
		e_pm4_p1(bk, c)
	move(d1)
	c = t1[c]
	e_pm4_p1(bk, c)
	move(d2)
	c = t2[c]
	e_wh()
	plant(ENTITY_SUNFLOWER)
	bk[measure()][c] = get_time() + 1.75 / (0.25 + get_water())
	move(d2)
	c = t2[c]
	e_pm4_p2(bk, c)
	for iter_idx in (0, 1, 2):
		move(d3)
		c = t3[c]
		e_pm4_p2(bk, c)
		move(d4)
		c = t4[c]
		e_pm4_p2(bk, c)
	move(d3)
	c = t3[c]
	e_pm4_p2(bk, c)
	return c
STEPS_EAST_1 = (East,)
STEPS_EAST_2 = (East, East)
STEPS_WEST_1 = (West,)
STEPS_NORTH_1 = (North,)
STEPS_NORTH_2 = (North, North)
STEPS_SOUTH_1 = (South,)
POWER_MINI_6X6_DONE = False
MINI_POWER_4X4_DIST_TABLE = (0, 1, 2, 1, 2, 3, 2, 1, 2, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 3, 2, 1, 2, 3, 2, 2, 3, 2, 1, 2, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 3, 2, 1, 2, 3, 2, 1, 2, 1)
MINI_POWER_CURRENT_FLOWERS = 0
MINI_POWER_4X4_CARROTS = None
MINI_POWER_HARVEST = harvest
MINI_POWER_CARROT_SKIP = 0
MINI_POWER_CARROT_NEED = 0
MINI_POWER_CARROT_LEFT = 0
def power_mini():
	global MINI_POWER_CURRENT_FLOWERS
	global MINI_POWER_HARVEST
	global MINI_POWER_CARROT_SKIP
	global MINI_POWER_CARROT_NEED
	global MINI_POWER_CARROT_LEFT
	global POWER_MINI_6X6_DONE
	n = get_world_size()
	bk = (None, None, None, None, None, None, None, {}, {}, {}, {}, {}, {}, {}, {}, {})
	cnt = 0
	poisoned = False
	miss = []
	nw = n * n
	px = get_pos_x()
	py = get_pos_y()
	if n == 4 and EARLY_4X4_PM4_SOIL and num_items(ITEM_POWER) < 1 and num_items(ITEM_CARROT) >= 17:
		n4c = (1, 2, 3, 0, 0, 0, 0, 8, 9, 10, 7, 0, 0, 0, 15, 16, 17, 14, 0, 0, 0, 22, 23, 24, 21)
		s4c = (3, 0, 1, 2, 0, 0, 0, 10, 7, 8, 9, 0, 0, 0, 17, 14, 15, 16, 0, 0, 0, 24, 21, 22, 23)
		e4c = (7, 8, 9, 10, 0, 0, 0, 14, 15, 16, 17, 0, 0, 0, 21, 22, 23, 24, 0, 0, 0, 0, 1, 2, 3)
		w4c = (21, 22, 23, 24, 0, 0, 0, 0, 1, 2, 3, 0, 0, 0, 7, 8, 9, 10, 0, 0, 0, 14, 15, 16, 17)
		if get_entity_type():
			harvest()
		if get_ground_type() != GROUND_SOIL:
			till()
		plant(ENTITY_SUNFLOWER)
		if get_water() < 0.28:
			use_item(ITEM_WATER)
		c = px * 7 + py
		if not (py - px) % 4:
			MINI_POWER_CURRENT_FLOWERS = e_pm4_walk(bk, c, North, East, South, West, n4c, e4c, s4c, w4c)
		else:
			MINI_POWER_CURRENT_FLOWERS = e_pm4_walk(bk, c, East, North, West, South, e4c, n4c, w4c, s4c)
		cnt = 16
		poisoned = True
	else:
		st = 7
		if n == 6:
			POWER_MINI_6X6_DONE = True
			st = 11
		for ix in range(n):
			for iy in range(n):
				cc = px * st + py
				e = get_entity_type()
				if e == ENTITY_SUNFLOWER:
					bk[measure()][cc] = 0
					cnt += 1
				elif num_items(ITEM_CARROT):
					if cnt >= nw - 14:
						e_pm6_f1(bk, cc)
					else:
						e_pm_p0(bk, cc)
					cnt += 1
				else:
					if e:
						harvest()
					miss.append(cc)
				move(North)
				py = (py + 1) % n
			move(East)
			px = (px + 1) % n
		MINI_POWER_CURRENT_FLOWERS = px * st + py
	t_all = get_time() + 7.0
	if n == 4:
		dtab = MINI_POWER_4X4_DIST_TABLE
		rep = 2
		lim = 51
		m4_11 = (East, North)
		m4_12 = (East, North, North)
		m4_13 = (East, South)
		m4_21 = (East, East, North)
		m4_22 = (East, East, North, North)
		m4_23 = (East, East, South)
		m4_31 = (West, North)
		m4_32 = (West, North, North)
		m4_33 = (West, South)
		mtab = ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_SOUTH_1, m4_11, m4_12, m4_13, STEPS_EAST_1, m4_11, m4_12, m4_13, m4_21, m4_22, m4_23, STEPS_EAST_2, m4_21, m4_22, m4_23, m4_31, m4_32, m4_33, STEPS_WEST_1, m4_31, m4_32, m4_33, m4_11, m4_12, m4_13, STEPS_EAST_1, m4_11, m4_12, m4_13, m4_21, m4_22, m4_23, STEPS_EAST_2, m4_21, m4_22, m4_23, m4_31, m4_32, m4_33, STEPS_WEST_1, m4_31, m4_32, m4_33, STEPS_NORTH_1, STEPS_NORTH_2, STEPS_SOUTH_1)
	else:
		dtab = MINI_POWER_6X6_DIST_TABLE
		rep = 3
		lim = 0
		fx6 = FAST_MOVE_X_STEPS[6]
		fy6 = FAST_MOVE_Y_STEPS[6]
		mtab = []
		for df in range(121):
			d2 = df
			if df > 60:
				d2 = df - 121
			dx = (d2 + 5) // 11
			dy = d2 - dx * 11
			mtab.append(fx6[dx] + fy6[dy])
	for mc in miss:
		if cnt >= nw or not num_items(ITEM_CARROT):
			break
		for d in mtab[mc - MINI_POWER_CURRENT_FLOWERS]:
			move(d)
		MINI_POWER_CURRENT_FLOWERS = mc
		e_pm_p0(bk, mc)
		cnt += 1
	m = 15
	while rep:
		if cnt < MINI_POWER_MIN_FLOWERS:
			return
		b = bk[m]
		while not b:
			m -= 1
			b = bk[m]
		if poisoned:
			poisoned = False
			now = get_time()
			c_cur = MINI_POWER_CURRENT_FLOWERS
			mc = -1
			br = now
			bd = 99
			rc = 0
			for qc in b:
				rq = b[qc]
				if rq > br:
					br = rq
					mc = qc
				elif mc < 0:
					dd = dtab[qc - c_cur]
					if dd < bd:
						bd = dd
						rc = qc
			if mc < 0:
				mc = rc
			b.pop(mc)
			for d in mtab[mc - c_cur]:
				move(d)
			MINI_POWER_CURRENT_FLOWERS = mc
			MINI_POWER_HARVEST()
		elif len(b) == 1:
			e_pm_one(b, mtab)
		else:
			e_pm_chk(b, dtab, mtab)
		if num_items(ITEM_CARROT) > lim and plant(ENTITY_SUNFLOWER):
			rep -= 1
			m2 = measure()
			lim -= 1
		else:
			cnt -= 1
			if lim < 1:
				break
			# 4x4 round that will end short of Expand 4's 50 carrots (one short when Sunflowers was bought at
			# exactly 540 and the planting walk had no companion hit): e_pm_hvc grows the missing carrots on
			# cut cells during the round. Every other round takes the branch above, tick for tick as before
			k = (51 + 4 - num_items(ITEM_CARROT)) // 4
			if k < 4 and num_items(ITEM_WOOD) >= 100 + 4 * k and num_items(ITEM_HAY) >= 4 * k:
				MINI_POWER_CARROT_NEED = k
				MINI_POWER_CARROT_SKIP = rep - 1
				MINI_POWER_CARROT_LEFT = rep + cnt + 1 - MINI_POWER_MIN_FLOWERS
				MINI_POWER_HARVEST = e_pm_hvc
			lim = -1
			if not plant(ENTITY_SUNFLOWER):
				break
			rep -= 1
			m2 = measure()
			cnt += 1
		if m2 > m:
			m = m2
		wv2 = get_water()
		if m2 >= 12:
			if wv2 < 0.45:
				if use_item(ITEM_WATER):
					wv2 += 0.25
		r2 = get_time() + 1.75 / (0.25 + wv2)
		bk[m2][MINI_POWER_CURRENT_FLOWERS] = r2
		if r2 > t_all:
			t_all = r2
	rem = cnt - MINI_POWER_MIN_FLOWERS + 1
	while rem > 0:
		b = bk[m]
		while not b:
			m -= 1
			b = bk[m]
		bn = len(b)
		if bn == 1:
			e_pm_one_d(b, mtab)
			m -= 1
			rem -= 1
		else:
			take = bn - 1
			last = True
			if rem < bn:
				take = rem
				last = False
			rem -= bn
			if get_time() >= t_all:
				for iter_idx in range(take):
					e_pm_rip(b, dtab, mtab)
			else:
				brp = False
				for iter_idx in range(take):
					if brp:
						e_pm_rip(b, dtab, mtab)
					else:
						brp = e_pm_chk(b, dtab, mtab)
			if last:
				e_pm_one_d(b, mtab)
				m -= 1
MINI_POWER_LOW_THRESHOLD = 10
MINI_POWER_MIN_FLOWERS = 10
EARLY_4X4_HAS_SUNFLOWERS = False
EARLY_4X4_PM4_SOIL = False
def e_4_d3_set():
	tile_crop = get_entity_type()
	if tile_crop == ENTITY_GRASS:
		if can_harvest():
			harvest()
	elif tile_crop:
		harvest()
		if get_ground_type() == GROUND_SOIL:
			till()
	elif get_ground_type() == GROUND_SOIL:
		till()
def e_4_post_g3():
	global EARLY_4X4_HAS_SUNFLOWERS
	ic = num_items(ITEM_CARROT)
	if ic >= 500:
		unlock(UNLOCK_SUNFLOWERS)
		EARLY_4X4_HAS_SUNFLOWERS = True
		return True
	return num_items(ITEM_WOOD) >= 350.0 - ic * 0.45
def e_4_m_hay(mw3, hay_diag_cleared):
	mixed_phase_done = False
	for diag_step in (0, 1, 2, 3):
		if can_harvest():
			harvest()
			if mw3:
				if unlock(Unlocks.Watering):
					mw3 = False
					if e_4_post_g3():
						mixed_phase_done = True
						break
			elif e_4_post_g3():
				mixed_phase_done = True
				break
			plant(ENTITY_TREE)
		move(East)
		if hay_diag_cleared:
			harvest()
		else:
			e_4_d3_set()
		move(North)
	if not mixed_phase_done:
		hay_diag_cleared = True
	return (mw3, mixed_phase_done, hay_diag_cleared)
def e_4_m_fb(mw3, d1a, d1pa):
	global EARLY_4X4_HAS_SUNFLOWERS
	done_m = False
	all1 = True
	for s4 in (0, 1, 2, 3):
		if can_harvest():
			harvest()
			if mw3:
				if unlock(Unlocks.Watering):
					mw3 = False
					if e_4_post_g3():
						done_m = True
						break
			elif e_4_post_g3():
				done_m = True
				break
			plant(ENTITY_TREE)
		move(North)
		if num_items(ITEM_HAY) >= 4:
			if num_items(ITEM_WOOD) >= 4:
				if can_harvest():
					harvest()
					if num_items(ITEM_CARROT) >= 540:
						unlock(UNLOCK_SUNFLOWERS)
						EARLY_4X4_HAS_SUNFLOWERS = True
						done_m = True
						break
					e_4_pc(d1a)
				elif not d1pa:
					e_4_d1_unr(d1a)
				if get_water() < 0.3:
					use_item(ITEM_WATER)
			else:
				all1 = False
		else:
			all1 = False
		move(East)
	if not done_m and all1:
		d1a = True
		d1pa = True
	return (mw3, done_m, d1a, d1pa)
def e_4_sun_unr():
	tile_crop = get_entity_type()
	if tile_crop != ENTITY_CARROT:
		if tile_crop:
			harvest()
		plant(ENTITY_CARROT)
def e_4_sun_d0_u(d0a, chk_h):
	e = get_entity_type()
	if e != ENTITY_CARROT:
		iw = num_items(ITEM_WOOD)
		if e != ENTITY_TREE or iw >= 4:
			if e:
				harvest()
			if iw < 4:
				plant(ENTITY_TREE)
				return False
			elif not chk_h or num_items(ITEM_HAY) >= 4:
				e_4_pc(d0a)
				return True
		return False
	return True
def e_4_t_w55():
	if can_harvest():
		harvest()
		if num_unlocked(UNLOCK_CARROTS) < 2:
			unlock(UNLOCK_CARROTS)
		plant(ENTITY_TREE)
	if get_water() < 0.55:
		use_item(ITEM_WATER)
def e_4_d3_w():
	e_4_t_w55()
	move(East)
	harvest()
	move(North)
def e_4_d3_4():
	e_4_d3_w()
	e_4_d3_w()
	e_4_d3_w()
	e_4_d3_w()
def e_4_c3_d1w():
	e_4_t_w55()
	move(North)
	if can_harvest():
		harvest()
		plant(ENTITY_CARROT)
	move(East)
def mz_greedy_step_dir(cx, cy, tx, ty):
	dx = tx - cx
	dy = ty - cy
	if dx > 0:
		d1 = East
	elif dx < 0:
		d1 = West
		dx = -dx
	else:
		d1 = None
	if dy > 0:
		d2 = North
	elif dy < 0:
		d2 = South
		dy = -dy
	else:
		d2 = None
	if dy > dx:
		if d2 != None:
			if can_move(d2):
				return d2
		if d1 != None:
			if can_move(d1):
				return d1
		return None
	if d1 != None:
		if can_move(d1):
			return d1
	if d2 != None:
		if can_move(d2):
			return d2
	return None
def mz_greedy_sprint(cur, cx, cy, c, tx, ty, t, cost, n, n1, nn_n, tm, prb, own_t, own_s, lim_h4):
	adj = MAZE_OPEN_NEIGHBORS
	known = MAZE_TILE_DEPTH
	pd = MAZE_PARENT_DIR
	step_d = mz_greedy_step_dir(cx, cy, tx, ty)
	if step_d == None:
		return (cur, 0, None, None, False)
	g0 = num_items(ITEM_GOLD)
	if g0 >= lim_h4:
		return (cur, 0, None, None, False)
	t1 = {t: 1}
	wk = None
	bk = None
	pref = None
	got = 0
	if cur not in adj:
		adj[cur] = []
	while True:
		k_i, off_d, rev_d = tm[step_d]
		nxt = cur + off_d
		move(step_d)
		ac = adj[cur]
		if nxt not in ac:
			ac.append(nxt)
			if nxt in adj:
				adj[nxt].append(cur)
			else:
				adj[nxt] = [cur]
			if wk == None:
				wk = [cur]
			else:
				wk.append(cur)
		if nxt not in known:
			if cur in known:
				known[nxt] = known[cur] + 1
				pd[nxt] = (rev_d, step_d, cur)
		bk = (rev_d, cur, bk)
		cur = nxt
		if cur == c:
			if num_items(ITEM_GOLD) == g0:
				if can_harvest():
					if use_item(ITEM_WEIRD_SUBSTANCE, cost):
						got += 1
						nt = measure()
						if nt in own_t:
							return (cur, got, wk, nt, True)
						if nt != None:
							ntx, nty = nt
							dx = ntx - tx
							if dx < 0:
								dx = -dx
							if dx <= 3:
								dy = nty - ty
								if dy < 0:
									dy = -dy
								if dx + dy <= 3:
									g0 = num_items(ITEM_GOLD)
									if g0 < lim_h4:
										nsd = mz_greedy_step_dir(tx, ty, ntx, nty)
										if nsd != None:
											t = nt
											cx = tx
											cy = ty
											tx = ntx
											ty = nty
											c = tx + ty * n
											t1 = {t: 1}
											step_d = nsd
											continue
						break
			nt = measure()
			if nt in own_t:
				return (cur, got, wk, nt, True)
			break
		if num_items(ITEM_GOLD) != g0:
			pref = measure()
			break
		t2 = measure()
		if t2 not in t1:
			pref = t2
			break
		if k_i == 0:
			cy += 1
		elif k_i == 1:
			cx += 1
		elif k_i == 2:
			cy -= 1
		else:
			cx -= 1
		step_d = mz_greedy_step_dir(cx, cy, tx, ty)
		if step_d == None:
			break
	if pref in own_t:
		return (cur, got, wk, pref, True)
	cur, wk2, ow0 = mz_wh_ab(cur, own_s, prb, tm, bk, n, n1, nn_n)
	if wk2:
		if wk == None:
			wk = wk2
		else:
			wk += wk2
	return (cur, got, wk, ow0, True)
def mz_gs_post(cur, cx, cy, nt, cost, n, n1, nn_n, tm, prb, own_t, own_s, pend_wk, med_st, can_med, lim_h4):
	global MAZE_HAS_SHORTCUT_WALL
	_ntx, _nty = nt
	_dx = _ntx - cx
	if _dx < 0:
		_dx = -_dx
	if _dx > 3:
		return (cur, 0, None, med_st)
	_dy = _nty - cy
	if _dy < 0:
		_dy = -_dy
	if _dx + _dy > 3:
		return (cur, 0, None, med_st)
	cur, got, wk, pt, mv = mz_greedy_sprint(cur, cx, cy, _ntx + _nty * n, _ntx, _nty, nt, cost, n, n1, nn_n, tm, prb, own_t, own_s, lim_h4)
	if wk:
		if not med_st:
			if can_med:
				med_st = 1
		pend_wk += wk
		MAZE_HAS_SHORTCUT_WALL = True
	return (cur, got, pt, med_st)
def e_4_pc(da):
	if not da:
		if get_ground_type() != GROUND_SOIL:
			till()
	plant(ENTITY_CARROT)
def e_4_d1_unr(d1a):
	e = get_entity_type()
	if e != ENTITY_CARROT:
		if e:
			harvest()
		e_4_pc(d1a)
def e_4_c3_tail(rem):
	plant(ENTITY_TREE)
	for i in range(rem + 1):
		if i:
			if can_harvest():
				harvest()
				plant(ENTITY_TREE)
		move(North)
		if num_items(ITEM_WOOD) >= 4:
			if can_harvest():
				harvest()
				plant(ENTITY_CARROT)
			if get_water() < 0.3:
				use_item(ITEM_WATER)
		move(East)
def e_4_c3_t(d0a):
	if can_harvest():
		harvest()
		if num_unlocked(UNLOCK_CARROTS) < 2:
			unlock(UNLOCK_CARROTS)
		plant(ENTITY_TREE)
	elif not d0a:
		e_3_pt()
	if get_water() < 0.55:
		use_item(ITEM_WATER)
def e_4_sc(mv):
	if can_harvest():
		harvest()
		plant(ENTITY_CARROT)
	else:
		e_4_sun_unr()
	move(mv)
def e_4_sc540(mv):
	global EARLY_4X4_HAS_SUNFLOWERS
	if can_harvest():
		harvest()
		if num_items(ITEM_CARROT) >= 540:
			unlock(UNLOCK_SUNFLOWERS)
			EARLY_4X4_HAS_SUNFLOWERS = True
			return True
		plant(ENTITY_CARROT)
	else:
		e_4_sun_unr()
	move(mv)
	return False
def e_4_try_sun(lim):
	global EARLY_4X4_HAS_SUNFLOWERS
	if num_items(ITEM_CARROT) >= lim:
		unlock(UNLOCK_SUNFLOWERS)
		EARLY_4X4_HAS_SUNFLOWERS = True
		return True
	return False
def _run_4x4():
	global EARLY_4X4_HAS_SUNFLOWERS
	global EARLY_4X4_PM4_SOIL
	if num_unlocked(UNLOCK_SUNFLOWERS) == 0:
		gy4 = ((), (North,), (North, North), (South,))
		for d in gy4[(get_pos_x() + 2 - get_pos_y()) % 4]:
			move(d)
		for s in (0, 1, 2, 3):
			e = get_entity_type()
			if e != ENTITY_BUSH:
				if e:
					harvest()
				plant(ENTITY_BUSH)
			if s < 3:
				move(North)
				move(East)
		for d in gy4[(get_pos_x() - get_pos_y()) % 4]:
			move(d)
		c3 = num_unlocked(UNLOCK_CARROTS) >= 3
		g3 = num_unlocked(UNLOCK_GRASS) >= 3
		d0a = False
		d1a = False
		d1pa = False
		d3c = False
		last_d3 = True
		lim_h = 10
		r4s = (0, 1, 2, 3)
		while not c3:
			if num_unlocked(UNLOCK_CARROTS) < 2:
				if num_items(ITEM_WOOD) >= 250:
					unlock(UNLOCK_CARROTS)
			if d0a:
				if d3c:
					if d1pa:
						break
			if num_items(ITEM_HAY) < lim_h:
				lim_h = 220
				last_d3 = True
				if d0a:
					if d3c:
						e_4_d3_4()
						continue
				for s4 in r4s:
					e_4_c3_t(d0a)
					move(East)
					if d3c:
						harvest()
					else:
						e_4_d3_set()
					move(North)
				d0a = True
				d3c = True
			else:
				lim_h = 220
				last_d3 = False
				all1 = True
				for s4 in r4s:
					e_4_c3_t(d0a)
					move(North)
					if num_items(ITEM_HAY) >= 2:
						if num_items(ITEM_WOOD) >= 2:
							if can_harvest():
								harvest()
								e_4_pc(d1a)
							elif not d1pa:
								e_4_d1_unr(d1a)
						else:
							all1 = False
					else:
						all1 = False
					move(East)
				d0a = True
				if all1:
					d1a = True
					d1pa = True
		nc3 = not c3
		while nc3:
			if num_unlocked(UNLOCK_CARROTS) < 2:
				if num_items(ITEM_WOOD) >= 250:
					unlock(UNLOCK_CARROTS)
			ih = num_items(ITEM_HAY)
			if ih < 275:
				last_d3 = True
				iw = num_items(ITEM_WOOD)
				if iw < 850:
					if ih < 180:
						if iw < 500:
							e_4_d3_4()
					e_4_d3_4()
				else:
					for s4 in r4s:
						if can_harvest():
							harvest()
							if unlock(UNLOCK_CARROTS):
								nc3 = False
								plant(ENTITY_TREE)
								move(East)
								harvest()
								move(North)
								for iter_idx in range(3 - s4):
									if can_harvest():
										harvest()
										plant(ENTITY_TREE)
									move(East)
									harvest()
									move(North)
								break
							plant(ENTITY_TREE)
						if get_water() < 0.55:
							use_item(ITEM_WATER)
						move(East)
						harvest()
						move(North)
			else:
				last_d3 = False
				iw = num_items(ITEM_WOOD)
				if 10 <= iw < 850:
					e_4_c3_d1w()
					e_4_c3_d1w()
					e_4_c3_d1w()
					e_4_c3_d1w()
				elif iw < 10:
					for s4 in r4s:
						e_4_t_w55()
						move(North)
						if num_items(ITEM_WOOD) >= 2:
							if can_harvest():
								harvest()
								plant(ENTITY_CARROT)
						move(East)
				else:
					for s4 in r4s:
						if can_harvest():
							harvest()
							if unlock(UNLOCK_CARROTS):
								nc3 = False
								e_4_c3_tail(3 - s4)
								break
							plant(ENTITY_TREE)
						if get_water() < 0.55:
							use_item(ITEM_WATER)
						move(North)
						if can_harvest():
							harvest()
							plant(ENTITY_CARROT)
						move(East)
		done_m = False
		EARLY_4X4_HAS_SUNFLOWERS = False
		_mw3 = num_unlocked(Unlocks.Watering) < 3
		while not done_m:
			if last_d3:
				hlim = 12
			else:
				hlim = 80
			ih = num_items(ITEM_HAY)
			if ih < hlim:
				last_d3 = True
				_mw3, done_m, d3c = e_4_m_hay(_mw3, d3c)
			else:
				last_d3 = False
				iw = num_items(ITEM_WOOD)
				if d1pa:
					if ih >= 20:
						if iw >= 20:
							ic = num_items(ITEM_CARROT)
							if ic < 440:
								wlo = 323.0 - ic * 0.45
								if _mw3:
									for s4 in r4s:
										if can_harvest():
											harvest()
											if _mw3:
												if unlock(Unlocks.Watering):
													_mw3 = False
											elif num_items(ITEM_WOOD) >= wlo:
												if num_items(ITEM_WOOD) >= 350.0 - num_items(ITEM_CARROT) * 0.45:
													done_m = True
													break
											plant(ENTITY_TREE)
										move(North)
										if can_harvest():
											if num_items(ITEM_WOOD) >= 4:
												harvest()
												plant(ENTITY_CARROT)
										if get_water() < 0.3:
											use_item(ITEM_WATER)
										move(East)
								else:
									for s4 in r4s:
										if can_harvest():
											harvest()
											if num_items(ITEM_WOOD) >= wlo:
												if num_items(ITEM_WOOD) >= 350.0 - num_items(ITEM_CARROT) * 0.45:
													done_m = True
													break
											plant(ENTITY_TREE)
										move(North)
										if can_harvest():
											harvest()
											plant(ENTITY_CARROT)
										if get_water() < 0.3:
											use_item(ITEM_WATER)
										move(East)
								continue
				_mw3, done_m, d1a, d1pa = e_4_m_fb(_mw3, d1a, d1pa)
		if not EARLY_4X4_HAS_SUNFLOWERS:
			d0a = False
			while not EARLY_4X4_HAS_SUNFLOWERS:
				if num_items(ITEM_HAY) < 32:
					all0 = True
					chk_s = num_items(ITEM_CARROT) >= 420
					iw_ok = num_items(ITEM_WOOD) >= 16
					h_ok = False
					for s4 in r4s:
						if can_harvest():
							harvest()
							if iw_ok or num_items(ITEM_WOOD) >= 4:
								if chk_s:
									if e_4_try_sun(540):
										break
								if h_ok or num_items(ITEM_HAY) >= 4:
									if not d0a:
										if get_ground_type() != GROUND_SOIL:
											till()
									plant(ENTITY_CARROT)
								else:
									all0 = False
							else:
								if chk_s:
									if e_4_try_sun(500):
										break
								plant(ENTITY_TREE)
								all0 = False
						else:
							if not e_4_sun_d0_u(d0a, True):
								all0 = False
						move(East)
						if d3c:
							harvest()
							h_ok = True
						else:
							e_4_d3_set()
						move(North)
					d3c = True
					if all0:
						if not EARLY_4X4_HAS_SUNFLOWERS:
							d0a = True
				else:
					if d0a:
						if d1a:
							if num_items(ITEM_WOOD) >= 36:
								for iter_idx in (0, 1):
									if num_items(ITEM_CARROT) < 460:
										e_4_sc(North)
										e_4_sc(East)
										e_4_sc(North)
										e_4_sc(East)
									else:
										for s4 in (0, 1):
											if e_4_sc540(North):
												break
											if e_4_sc540(East):
												break
										if EARLY_4X4_HAS_SUNFLOWERS:
											break
								continue
					all0 = True
					all1 = True
					chk_s = num_items(ITEM_CARROT) >= 340
					iw_ok = num_items(ITEM_WOOD) >= 32
					for s4 in r4s:
						if can_harvest():
							harvest()
							if iw_ok or num_items(ITEM_WOOD) >= 4:
								if chk_s:
									if e_4_try_sun(540):
										break
								e_4_pc(d0a)
							else:
								if chk_s:
									if e_4_try_sun(500):
										break
								plant(ENTITY_TREE)
								all0 = False
						else:
							if not e_4_sun_d0_u(d0a, False):
								all0 = False
						move(North)
						if can_harvest():
							harvest()
							if iw_ok or num_items(ITEM_WOOD) >= 4:
								if chk_s:
									if e_4_try_sun(540):
										break
								e_4_pc(d1a)
							else:
								if chk_s:
									if e_4_try_sun(500):
										break
								all1 = False
						else:
							if not e_4_sun_d0_u(d1a, False):
								all1 = False
						move(East)
					if not EARLY_4X4_HAS_SUNFLOWERS:
						if all0:
							d0a = True
						if all1:
							d1a = True
			EARLY_4X4_PM4_SOIL = d0a and d1a
		else:
			EARLY_4X4_PM4_SOIL = False
	if num_unlocked(UNLOCK_SUNFLOWERS) > 0:
		if num_unlocked(UNLOCK_EXPAND) < 4:
			if num_items(ITEM_POWER) < MINI_POWER_LOW_THRESHOLD:
				power_mini()
if num_unlocked(UNLOCK_EXPAND) == 3:
	if not num_unlocked(UNLOCK_SUNFLOWERS) or num_items(ITEM_POWER) < MINI_POWER_LOW_THRESHOLD:
		_run_4x4()
def mz_1d_up(dif2, ea, c, pt, new_us, pm):
	for iter_idx in range(dif2):
		ea, rm, fm, a, x, pa, pb, dd, u8 = ea
		move(rm)
		for d0 in pa:
			if can_move(d0):
				if mz_ph1d(a, c, pa, pt, new_us, pm):
					return (False, ea, a)
				break
	return (True, ea, a)
def lacking(target_unlock):
	unlock_cost = get_cost(target_unlock)
	for cost_item in unlock_cost:
		if num_items(cost_item) < unlock_cost[cost_item]:
			return cost_item
	return None
def buy(target_unlock):
	return unlock(target_unlock)
def lvl_mult(target_unlock):
	return UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(target_unlock)]
def go_n(tx, ty, n):
	for d in FAST_MOVE_X_STEPS[n][tx - get_pos_x()]:
		move(d)
	for d in FAST_MOVE_Y_STEPS[n][ty - get_pos_y()]:
		move(d)
UNLOCK_LEVEL_MULTIPLIERS = (1, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024)
STEPS_EAST_3 = (East, East, East)
STEPS_EAST_4 = (East, East, East, East)
STEPS_EAST_5 = (East, East, East, East, East)
STEPS_EAST_6 = (East, East, East, East, East, East)
STEPS_EAST_7 = (East, East, East, East, East, East, East)
STEPS_EAST_8 = (East, East, East, East, East, East, East, East)
STEPS_WEST_2 = (West, West)
STEPS_WEST_3 = (West, West, West)
STEPS_WEST_4 = (West, West, West, West)
STEPS_WEST_5 = (West, West, West, West, West)
STEPS_WEST_6 = (West, West, West, West, West, West)
STEPS_WEST_7 = (West, West, West, West, West, West, West)
STEPS_NORTH_3 = (North, North, North)
STEPS_NORTH_4 = (North, North, North, North)
STEPS_NORTH_5 = (North, North, North, North, North)
STEPS_NORTH_6 = (North, North, North, North, North, North)
STEPS_NORTH_7 = (North, North, North, North, North, North, North)
STEPS_NORTH_8 = (North, North, North, North, North, North, North, North)
STEPS_SOUTH_2 = (South, South)
STEPS_SOUTH_3 = (South, South, South)
STEPS_SOUTH_4 = (South, South, South, South)
STEPS_SOUTH_5 = (South, South, South, South, South)
STEPS_SOUTH_6 = (South, South, South, South, South, South)
STEPS_SOUTH_7 = (South, South, South, South, South, South, South)
FAST_MOVE_X_STEPS = {}
FAST_MOVE_Y_STEPS = {}
_EX = ((), STEPS_EAST_1, STEPS_EAST_2, STEPS_EAST_3, STEPS_EAST_4, STEPS_EAST_5, STEPS_EAST_6, STEPS_EAST_7, STEPS_EAST_8)
_WX = (STEPS_WEST_7, STEPS_WEST_6, STEPS_WEST_5, STEPS_WEST_4, STEPS_WEST_3, STEPS_WEST_2, STEPS_WEST_1)
_NY = ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_NORTH_4, STEPS_NORTH_5, STEPS_NORTH_6, STEPS_NORTH_7, STEPS_NORTH_8)
_SY = (STEPS_SOUTH_7, STEPS_SOUTH_6, STEPS_SOUTH_5, STEPS_SOUTH_4, STEPS_SOUTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1)
for _n in (1, 3, 4, 6, 8, 12, 16):
	_h = _n // 2
	FAST_MOVE_X_STEPS[_n] = _EX[:_h + 1] + _WX[8 + _h - _n:]
	FAST_MOVE_Y_STEPS[_n] = _NY[:_h + 1] + _SY[8 + _h - _n:]
MINI_POWER_6X6_DIST_TABLE = (0, 1, 2, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 2, 1)
def drones():
	return min(max_drones(), get_world_size())
def spawn_node(start_drone_index, end_drone_index, total_drones, task_bundle):
	# drone lo runs job for drones lo..hi-1: it hands the upper half of its range to a new drone,
	# again and again, so the drones are spawned in a tree (log2(d) spawns before any drone works)
	child_drones = []
	while end_drone_index - start_drone_index > 1:
		split_index = (start_drone_index + end_drone_index + 1) // 2
		child_drone = spawn_drone(spawn_node, split_index, end_drone_index, total_drones, task_bundle)
		if not child_drone:
			break
		child_drones.append(child_drone)
		end_drone_index = split_index
	worker_func, first_arg, second_arg = task_bundle
	results = [worker_func(start_drone_index, total_drones, first_arg, second_arg)]
	wait_index = len(child_drones) - 1
	while wait_index >= 0:
		results += wait_for(child_drones[wait_index])
		wait_index -= 1
	return results
def spawn_node_v(start_drone_index, end_drone_index, total_drones, task_bundle):
	child_drones = []
	while end_drone_index - start_drone_index > 1:
		split_index = (start_drone_index + end_drone_index + 1) // 2
		child_drone = spawn_drone(spawn_node_v, split_index, end_drone_index, total_drones, task_bundle)
		if not child_drone:
			break
		child_drones.append(child_drone)
		end_drone_index = split_index
	worker_func, first_arg, second_arg = task_bundle
	worker_func(start_drone_index, total_drones, first_arg, second_arg)
	for child_drone in child_drones:
		wait_for(child_drone)
def all_drones_v(worker_func, first_arg, second_arg):
	total_drones = drones()
	if total_drones == 1:
		worker_func(0, 1, first_arg, second_arg)
		return
	spawn_node_v(0, total_drones, total_drones, (worker_func, first_arg, second_arg))
def my_cols(drone_index, total_drones):
	farm_width = get_world_size()
	return range(drone_index * farm_width // total_drones, (drone_index + 1) * farm_width // total_drones)
CURRENT_ITEM_GOALS = None
COMPANION_REQUESTS = False
PENDING_WOOD_RESERVE = 0
PENDING_CARROT_RESERVE = 0
def set_yld():
	polyculture_mult = 1
	if COMPANION_REQUESTS:
		polyculture_mult = 3 * 2 ** num_unlocked(UNLOCK_POLYCULTURE)
		if num_unlocked(Unlocks.Fertilizer) == 1 and num_unlocked(UNLOCK_TREES) >= 5:
			buy(Unlocks.Fertilizer)
	base_wood_yield = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_TREES)] * polyculture_mult
	CROP_HARVEST_YIELDS[ENTITY_TREE] = 5 * base_wood_yield
	CROP_HARVEST_YIELDS[ENTITY_BUSH] = base_wood_yield
	CROP_HARVEST_YIELDS[ENTITY_CARROT] = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_CARROTS)] * polyculture_mult
	CROP_HARVEST_YIELDS[ENTITY_GRASS] = 0
TREE_MIN_WATER_LEVEL = 0.12
SAVED_DRONE_LAPS = None
MIN_POWER_BEFORE_REFILL = 10
MIXED_CROP_MIN_WATER = 0.25
def pk_pl_c(companion_crop, wood_floor, hay_floor):
	if companion_crop == ENTITY_GRASS:
		if get_ground_type() == GROUND_SOIL:
			plant(ENTITY_GRASS)
	elif companion_crop != ENTITY_CARROT or (num_items(ITEM_WOOD) >= wood_floor and num_items(ITEM_HAY) >= hay_floor):
		if companion_crop == ENTITY_CARROT and get_ground_type() != GROUND_SOIL:
			till()
		plant(companion_crop)
def pk_mb_comp(companion_info, farm_size):
	companion_crop, (companion_x, companion_y) = companion_info
	go_n(companion_x, companion_y, farm_size)
	tile_crop = get_entity_type()
	if tile_crop != companion_crop and tile_crop != ENTITY_PUMPKIN and tile_crop != ENTITY_DEAD_PUMPKIN and (tile_crop != ENTITY_CARROT or (companion_x + companion_y) % 2 == 1):
		if tile_crop and tile_crop != ENTITY_GRASS:
			harvest()
		pk_pl_c(companion_crop, CARROT_SEED_WOOD_COST, CARROT_SEED_HAY_COST)
def _blk_box(drone_index, total_drones, farm_height, farm_width):
	if total_drones == 16:
		block_index = drone_index
		if SUNFLOWER_DRONE_ORDER != None:
			block_index = SUNFLOWER_DRONE_ORDER[drone_index]
		block_col = block_index % 4
		block_row = block_index // 4
		return (block_index, block_col * farm_width // 4, (block_col + 1) * farm_width // 4, block_row * farm_height // 4, (block_row + 1) * farm_height // 4)
	grid_rows = 1
	while (grid_rows + 1) * (grid_rows + 1) <= total_drones:
		grid_rows += 1
	while total_drones % grid_rows != 0:
		grid_rows -= 1
	grid_cols = total_drones // grid_rows
	block_col = drone_index % grid_cols
	block_row = drone_index // grid_cols
	return (drone_index, block_col * farm_width // grid_cols, (block_col + 1) * farm_width // grid_cols, block_row * farm_height // grid_rows, (block_row + 1) * farm_height // grid_rows)
def mixed_blk(i, d, n, w, lp, goal):
	bi, x0, x1, y0, y1 = _blk_box(i, d, n, w)
	cells = []
	if (y1 - y0) % 2 == 0 and x1 - x0 >= 2:
		for y in range(y0, y1):
			if (x0 + y) % 2 == 0:
				cells.append((x0, y))
		for r in range(y1 - 1, y0 - 1, -1):
			if (y1 - 1 - r) % 2 == 0:
				xr = range(x0 + 1, x1)
			else:
				xr = range(x1 - 1, x0, -1)
			for x in xr:
				if (x + r) % 2 == 0:
					cells.append((x, r))
	else:
		for x in range(x0, x1):
			if (x - x0) % 2 == 0:
				yr = range(y0, y1)
			else:
				yr = range(y1 - 1, y0 - 1, -1)
			for y in yr:
				if (x + y) % 2 == 0:
					cells.append((x, y))
	if d == 4 and n == 8 and len(cells) > 3:
		cells = cells[:3]
	v0 = goal[ITEM_CARROT]
	cl = -1
	while num_items(ITEM_CARROT) < v0 and num_items(ITEM_POWER) >= MIN_POWER_BEFORE_REFILL:
		if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST * 20 or num_items(ITEM_HAY) < CARROT_SEED_HAY_COST * 20:
			cn = num_items(ITEM_CARROT)
			if cn < cl:
				return (0, True)
			if STOP_MIXED_ON_CARROT_GOAL and cn - 48 > cl:
				# keep the floor here too: a drone that starts in this branch must also see the stock
				# fall when the others begin their pumpkins, or it farms on alone while they wait
				cl = cn - 48
			nh = num_items(ITEM_HAY) < CARROT_SEED_HAY_COST * 20
			rx, ry = cells[0]
			go_n(rx, ry, n)
			e = get_entity_type()
			if e:
				harvest()
			if nh:
				if get_ground_type() == GROUND_SOIL:
					plant(ENTITY_GRASS)
				cp = None
				for loc_r in (1, 1, 1, 1, 0):
					cp = get_companion()
					if not cp or ((cp[1][0] + cp[1][1]) % 2 == 1 and cp[0] != ENTITY_TREE):
						break
					if loc_r:
						plant(ENTITY_GRASS)
			else:
				plant(ENTITY_TREE)
				if num_items(ITEM_WATER) and get_water() < 0.25:
					use_item(ITEM_WATER)
				cp = None
				for loc_r in (1, 1, 1, 1, 0):
					cp = get_companion()
					if not cp or (cp[1][0] + cp[1][1]) % 2 == 1:
						break
					if loc_r:
						harvest()
						plant(ENTITY_TREE)
			if cp:
				pk_mb_comp(cp, n)
				go_n(rx, ry, n)
			while not can_harvest():
				if not get_entity_type() or num_items(ITEM_CARROT) >= v0 or num_items(ITEM_CARROT) < cl:
					break
			if can_harvest():
				harvest()
			continue
		todo = []
		for rx, ry in cells:
			cn = num_items(ITEM_CARROT)
			if cn >= v0 or cn < cl:
				return (0, True)
			if STOP_MIXED_ON_CARROT_GOAL and cn - 48 > cl:
				cl = cn - 48
			go_n(rx, ry, n)
			e = get_entity_type()
			if e == ENTITY_CARROT:
				todo.append((0.0, rx, ry, get_companion()))
				continue
			elif e and e != ENTITY_GRASS:
				harvest()
			if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST or num_items(ITEM_HAY) < CARROT_SEED_HAY_COST:
				break
			if get_ground_type() != GROUND_SOIL:
				till()
			if plant(ENTITY_CARROT):
				wv = get_water()
				if (wv < 0.25 and num_items(ITEM_WATER) >= 1) or (wv < 0.65 and num_items(ITEM_WATER) >= 45):
					use_item(ITEM_WATER)
					wv += 0.25
					if wv > 1.0:
						wv = 1.0
				comp = None
				for loc_r in (1, 1, 1, 1, 0):
					comp = get_companion()
					if not comp or (comp[1][0] + comp[1][1]) % 2 == 1:
						break
					if loc_r:
						if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST or num_items(ITEM_HAY) < CARROT_SEED_HAY_COST:
							break
						harvest()
						if not plant(ENTITY_CARROT):
							comp = False
							break
				if comp != False:
					todo.append((get_time() + 6.0 / (1.0 + 4.0 * wv), rx, ry, comp))
			else:
				break
		for si in range(1, len(todo)):
			cur = todo[si]
			sj = si - 1
			while sj >= 0 and todo[sj][0] > cur[0]:
				todo[sj + 1] = todo[sj]
				sj -= 1
			todo[sj + 1] = cur
		for tr, rx, ry, comp in todo:
			cn = num_items(ITEM_CARROT)
			if cn >= v0 or cn < cl:
				return (0, True)
			if STOP_MIXED_ON_CARROT_GOAL and cn - 48 > cl:
				cl = cn - 48
			if comp:
				pk_mb_comp(comp, n)
			go_n(rx, ry, n)
			if get_entity_type() == ENTITY_CARROT:
				while not can_harvest():
					ic = num_items(ITEM_CARROT)
					if not (cl <= ic < v0):
						return (0, True)
				harvest()
				if STOP_MIXED_ON_CARROT_GOAL and n == 12 and num_items(ITEM_CARROT) >= 16:
					plant(ENTITY_PUMPKIN)
				if num_items(ITEM_CARROT) >= v0:
					return (0, True)
	return (0, True)
CROP_HARVEST_YIELDS = {}
ACTIVE_UNLOCK_PLAN = None
MIXED_ALL_CARROT_TILES_TILLED = False
MIXED_JOB_LAP1 = False
MIXED_JOB_ALL_CARROT = True
MIXED_JOB_HAS_WATER = False
MIXED_JOB_WATER_FLAG = False
LS_MZ = None
MIXED_CARROT_TILE_TILLED_FLAGS = None
def e_mj_c(move_dir):
	if can_harvest():
		harvest()
		plant(ENTITY_CARROT)
	else:
		plant(ENTITY_CARROT)
	move(move_dir)
def e_mj_c_pl0():
	if MIXED_JOB_LAP1:
		till()
	elif not MIXED_ALL_CARROT_TILES_TILLED:
		if get_ground_type() != GROUND_SOIL:
			till()
	plant(ENTITY_CARROT)
	if get_water() < 0.01:
		use_item(ITEM_WATER)
def e_mj_pl():
	if MIXED_JOB_HAS_WATER:
		e_mj_c_pl0()
		return True
	if num_items(ITEM_HAY) < CARROT_SEED_HAY_COST:
		return False
	if not MIXED_JOB_WATER_FLAG:
		if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST:
			return False
	e_mj_c_pl0()
	return True
def e_mj_l1c(mv):
	global MIXED_JOB_ALL_CARROT
	if can_harvest():
		harvest()
		if MIXED_JOB_HAS_WATER:
			e_mj_c_pl0()
		elif num_items(ITEM_HAY) < CARROT_SEED_HAY_COST:
			MIXED_JOB_ALL_CARROT = False
		elif MIXED_JOB_WATER_FLAG:
			e_mj_c_pl0()
		elif num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
			e_mj_c_pl0()
		else:
			MIXED_JOB_ALL_CARROT = False
	elif not e_mj_c_unr(MIXED_JOB_HAS_WATER):
		MIXED_JOB_ALL_CARROT = False
	move(mv)
def e_mj_c_unr(hw_ok):
	e = get_entity_type()
	if e == ENTITY_CARROT:
		return True
	if not e or e == ENTITY_GRASS:
		if hw_ok or (num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST and num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST):
			if e:
				harvest()
			if not MIXED_ALL_CARROT_TILES_TILLED and get_ground_type() != GROUND_SOIL:
				till()
			plant(ENTITY_CARROT)
			return True
	return False
def e_mj_tu(dw):
	e = get_entity_type()
	if e != ENTITY_TREE:
		if not e or e == ENTITY_GRASS:
			if e:
				harvest()
			if plant(ENTITY_TREE) and dw:
				if get_water() < TREE_MIN_WATER_LEVEL:
					use_item(ITEM_WATER)
def e_mj_t_nw(mv):
	global MIXED_CARROT_TILE_TILLED_FLAGS
	if MIXED_CARROT_TILE_TILLED_FLAGS:
		if num_items(ITEM_WOOD) >= 400:
			move(mv)
			return
	if can_harvest():
		harvest()
		if not MIXED_CARROT_TILE_TILLED_FLAGS:
			if num_items(ITEM_WOOD) >= 500:
				if unlock(Unlocks.Fertilizer):
					MIXED_CARROT_TILE_TILLED_FLAGS = True
		plant(ENTITY_TREE)
	else:
		plant(ENTITY_TREE)
	move(mv)
def e_mj_t_f1():
	if can_harvest():
		harvest()
		if unlock(Unlocks.Fertilizer):
			return True
		plant(ENTITY_TREE)
		if get_water() < TREE_MIN_WATER_LEVEL:
			use_item(ITEM_WATER)
	else:
		e_mj_tu(True)
	return False
def e_mj_g(move_dir):
	if can_harvest():
		harvest()
	move(move_dir)
def e_mj_q0_nw():
	e_mj_t_nw(North)
	e_mj_c(North)
	e_mj_t_nw(North)
	e_mj_c(East)
	e_mj_t_nw(South)
	e_mj_c(South)
def e_mj_q1():
	e_mj_t_nw(South)
	e_mj_c(East)
	e_mj_t_nw(North)
	e_mj_c(North)
	e_mj_g(North)
	e_mj_c(East)
def e_mj_f1():
	e_mj_t_nw(South)
	e_mj_c(South)
	e_mj_g(South)
	e_mj_c(East)
	e_mj_t_nw(North)
	e_mj_c(North)
	e_mj_g(North)
	e_mj_c(East)
	e_mj_g(South)
	e_mj_c(South)
	e_mj_g(South)
	e_mj_c(East)
def mixed_job(i, d, need, flags):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	global CURRENT_ITEM_GOALS
	global COMPANION_REQUESTS
	CURRENT_ITEM_GOALS = need
	COMPANION_REQUESTS = num_unlocked(UNLOCK_POLYCULTURE) > 0
	n = get_world_size()
	w = n
	PENDING_WOOD_RESERVE = 0
	PENDING_CARROT_RESERVE = 0
	lp = len(CURRENT_ITEM_GOALS) > 2
	goal = CURRENT_ITEM_GOALS[0]
	if lp:
		goal = CURRENT_ITEM_GOALS[2]
	need_vars()
	if COMPANION_REQUESTS:
		if d >= 16 or (d == 4 and n == 8 and lp and len(goal) == 1 and ITEM_CARROT in goal):
			return mixed_blk(i, d, n, w, lp, goal)
	if COMPANION_REQUESTS or d > 1:
		cl = my_cols(i, d)
		m = len(cl)
		if d < 2:
			lp = False
		set_yld()
		k = 0
		pi = -1
		if lp:
			if len(flags) > 2:
				f2 = flags[2]
				if f2 and len(f2) == d and f2[i][1] == COMPANION_REQUESTS:
					k = f2[i][0]
			if len(flags) > 3:
				pi = flags[3]
		return mixed_ham(cl, m, n, k, lp, goal, COMPANION_REQUESTS, pi, i, d)
	if n == 6:
		if w == 6:
			if GOAL_CARROT_NOW == 500:
				global MIXED_ALL_CARROT_TILES_TILLED
				global MIXED_JOB_LAP1
				global MIXED_JOB_ALL_CARROT
				global MIXED_JOB_HAS_WATER
				global MIXED_JOB_WATER_FLAG
				pass
				go_n(0, 0, 6)
				wk = ((0, 1, North, ENTITY_TREE, 1), (1, 0, North, ENTITY_BUSH, 2), (0, 1, North, ENTITY_TREE, 3), (1, 0, East, ENTITY_BUSH, 4), (0, 1, South, ENTITY_TREE, 5), (1, 0, South, ENTITY_BUSH, 6), (0, 1, South, ENTITY_TREE, 7), (1, 0, East, ENTITY_BUSH, 8), (0, 1, North, ENTITY_TREE, 9), (1, 0, North, ENTITY_BUSH, 10), (0, 0, North, ENTITY_TREE, 11), (1, 0, East, ENTITY_BUSH, 12), (0, 1, South, ENTITY_TREE, 13), (1, 0, South, ENTITY_BUSH, 14), (0, 0, South, ENTITY_TREE, 15), (1, 0, East, ENTITY_BUSH, 16), (0, 1, North, ENTITY_TREE, 17), (1, 0, North, ENTITY_BUSH, 18), (0, 0, North, ENTITY_TREE, 19), (1, 0, East, ENTITY_BUSH, 20), (0, 0, South, ENTITY_TREE, 21), (1, 0, South, ENTITY_BUSH, 22), (0, 0, South, ENTITY_TREE, 23), (1, 0, East, ENTITY_BUSH, 24))
				global MIXED_CARROT_TILE_TILLED_FLAGS
				f1d = num_unlocked(Unlocks.Fertilizer) >= 1
				MIXED_CARROT_TILE_TILLED_FLAGS = f1d
				MIXED_ALL_CARROT_TILES_TILLED = False
				MIXED_JOB_LAP1 = not POWER_MINI_6X6_DONE
				s4d = False
				rem = wk
				fl5_12 = CARROT_SEED_HAY_COST * 12
				fl4_12 = CARROT_SEED_WOOD_COST * 12
				while not s4d:
					if not f1d:
						if MIXED_CARROT_TILE_TILLED_FLAGS:
							f1d = True
						elif num_items(ITEM_WOOD) >= 500:
							if unlock(Unlocks.Fertilizer):
								f1d = True
								MIXED_CARROT_TILE_TILLED_FLAGS = True
					elif num_unlocked(Unlocks.Watering) < 3:
						if num_items(ITEM_WOOD) >= 800:
							unlock(Unlocks.Watering)
					MIXED_JOB_WATER_FLAG = num_items(ITEM_WOOD) >= fl4_12
					MIXED_JOB_HAS_WATER = MIXED_JOB_WATER_FLAG and num_items(ITEM_HAY) >= fl5_12
					ic = num_items(ITEM_CARROT)
					swk = wk
					if MIXED_ALL_CARROT_TILES_TILLED:
						if MIXED_JOB_HAS_WATER:
							if ic < 360:
								e_mj_q0_nw()
								if num_items(ITEM_CARROT) < 360:
									e_mj_q1()
									if num_items(ITEM_CARROT) < 360:
										e_mj_f1()
										continue
									swk = wk[12:]
								else:
									swk = wk[6:]
								ic = 420
					if ic < 260:
						MIXED_JOB_ALL_CARROT = True
						e_mj_t_nw(North)
						e_mj_l1c(North)
						e_mj_t_nw(North)
						e_mj_l1c(East)
						e_mj_t_nw(South)
						e_mj_l1c(South)
						e_mj_t_nw(South)
						e_mj_l1c(East)
						e_mj_t_nw(North)
						e_mj_l1c(North)
						e_mj_g(North)
						e_mj_l1c(East)
						e_mj_t_nw(South)
						e_mj_l1c(South)
						e_mj_g(South)
						e_mj_l1c(East)
						e_mj_t_nw(North)
						e_mj_l1c(North)
						e_mj_g(North)
						e_mj_l1c(East)
						e_mj_g(South)
						e_mj_l1c(South)
						e_mj_g(South)
						e_mj_l1c(East)
						MIXED_JOB_LAP1 = False
						if MIXED_JOB_ALL_CARROT:
							MIXED_ALL_CARROT_TILES_TILLED = True
					else:
						fp = MIXED_ALL_CARROT_TILES_TILLED and MIXED_JOB_HAS_WATER
						all_c = True
						for is_c, is_t, mv, pl, nx in swk:
							if is_c:
								if can_harvest():
									harvest()
									if unlock(Unlocks.Speed):
										s4d = True
										if f1d or num_unlocked(Unlocks.Fertilizer) >= 1 or unlock(Unlocks.Fertilizer):
											f1d = True
											break
										move(mv)
										rem = wk[nx:]
										break
									if fp:
										plant(ENTITY_CARROT)
									elif not e_mj_pl():
										all_c = False
								else:
									if not e_mj_c_unr(MIXED_JOB_HAS_WATER):
										all_c = False
								move(mv)
							elif is_t:
								e_mj_t_nw(mv)
							else:
								if f1d:
									if num_items(ITEM_CARROT) >= 360 and num_items(ITEM_HAY) >= 48:
										if get_entity_type() != ENTITY_TREE:
											if can_harvest():
												harvest()
											plant(ENTITY_TREE)
											if get_water() < 0.01 and num_items(ITEM_WATER):
												use_item(ITEM_WATER)
										move(mv)
									else:
										e_mj_g(mv)
								else:
									e_mj_g(mv)
						MIXED_JOB_LAP1 = False
						if not s4d:
							if all_c:
								MIXED_ALL_CARROT_TILES_TILLED = True
				while not f1d:
					for is_c, is_t, mv, pl, nx in rem:
						if is_c:
							if can_harvest():
								harvest()
								plant(pl)
						elif is_t:
							if e_mj_t_f1():
								f1d = True
								break
						else:
							if can_harvest():
								harvest()
						move(mv)
					rem = wk
				return 0
	if n != 6:
		# Expand 4 is still short of wood or carrots after the 4x4 sunflower round: grow only the
		# missing trees and carrots, well watered (trees on every other cell, so no two touch),
		# and buy the moment a harvest makes it affordable
		nc = (53 - num_items(ITEM_CARROT)) // 4
		if nc < 0:
			nc = 0
		nt = (119 + 4 * nc - num_items(ITEM_WOOD)) // 20
		for step in range(48):
			e = get_entity_type()
			if e == ENTITY_TREE or e == ENTITY_CARROT:
				if can_harvest():
					harvest()
					if unlock(UNLOCK_EXPAND):
						return 0
			else:
				c = None
				if step % 2:
					if nc > 0:
						nc -= 1
						c = ENTITY_CARROT
				elif nt > 0:
					nt -= 1
					c = ENTITY_TREE
				if c:
					if e:
						harvest()
					plant(c)
					for iter_idx in (0, 1, 2):
						if get_water() < 0.75:
							use_item(ITEM_WATER)
			if step % 2:
				move(East)
			else:
				move(North)
	elif ITEM_CARROT in goal:
		gc = goal[ITEM_CARROT]
		while num_items(ITEM_CARROT) < gc:
			if can_harvest():
				harvest()
				if num_items(ITEM_CARROT) >= gc:
					return 0
			if not (get_pos_x() + get_pos_y()) % 2:
				if get_ground_type() != GROUND_SOIL:
					till()
				plant(ENTITY_CARROT)
			move(North)
			if not get_pos_y():
				move(East)
		return 0
	cl = my_cols(0, 1)
	set_yld()
	return mixed_ham(cl, len(cl), n, 0, False, goal, False, -1, 0, 1)
LOOP_RANGE_9 = (1, 1, 1, 1, 1, 1, 1, 1, 1, 0)
LOOP_RANGE_10 = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
MIXED_8X8_BLOCK_CACHE = {}
MIXED_12X12_STRIP_CACHE = {}
MIXED_GRID_ROUTE_CACHE = {}
ZERO_17_TILE_TEMPLATE = None
NONE_17_TILE_TEMPLATE = None
FALSE_17_TILE_TEMPLATE = None
ZERO_37_TILE_TEMPLATE = None
NONE_37_TILE_TEMPLATE = None
ROW_PARITY_8X8_EVEN = None
ROW_PARITY_8X8_ODD = None
ROW_PARITY_12X12_EVEN = None
ROW_PARITY_12X12_ODD = None
def mh_init_8(di):
	global NONE_17_TILE_TEMPLATE
	global ZERO_17_TILE_TEMPLATE
	global FALSE_17_TILE_TEMPLATE
	global ROW_PARITY_8X8_EVEN
	global ROW_PARITY_8X8_ODD
	if not ROW_PARITY_8X8_EVEN:
		ab = ((0, 0), (0, 1))
		ba = ((0, 1), (0, 0))
		ROW_PARITY_8X8_EVEN = ab + ab + ab + ab
		ROW_PARITY_8X8_ODD = ba + ba + ba + ba
		n4 = (None, None, None, None)
		NONE_17_TILE_TEMPLATE = (True,) + n4 + n4 + n4 + n4
		z4 = (0, 0, 0, 0)
		ZERO_17_TILE_TEMPLATE = (0,) + z4 + z4 + z4 + z4
		f4 = (False, False, False, False)
		FALSE_17_TILE_TEMPLATE = (False,) + f4 + f4 + f4 + f4
	bx0 = (di % 2) * 4
	by0 = (di // 2) * 4
	loc = []
	loc_o = []
	for ry in range(8):
		rw = ROW_PARITY_8X8_EVEN
		if ry % 2:
			rw = ROW_PARITY_8X8_ODD
		if ry >= by0 and ry < by0 + 4:
			loc.append(list(rw))
			loc_o.append(list(rw))
		else:
			loc.append(rw)
			loc_o.append(rw)
	s0 = []
	s1 = []
	for li, ox, oy, mv, pr in ((1, 0, 0, North, 0), (2, 0, 1, North, 1), (3, 0, 2, North, 0), (4, 0, 3, East, 1), (5, 1, 3, East, 0), (6, 2, 3, East, 1), (7, 3, 3, South, 0), (8, 3, 2, West, 1)):
		gx = bx0 + ox
		gy = by0 + oy
		t = (li, pr)
		loc[gy][gx] = t
		if pr:
			loc_o[gy][gx] = t
		s0.append((li, gx, gy, mv, pr))
	for li, ox, oy, mv, pr in ((9, 2, 2, West, 0), (10, 1, 2, South, 1), (11, 1, 1, East, 0), (12, 2, 1, East, 1), (13, 3, 1, South, 0), (14, 3, 0, West, 1), (15, 2, 0, West, 0), (16, 1, 0, West, 1)):
		gx = bx0 + ox
		gy = by0 + oy
		t = (li, pr)
		loc[gy][gx] = t
		if pr:
			loc_o[gy][gx] = t
		s1.append((li, gx, gy, mv, pr))
	MIXED_8X8_BLOCK_CACHE[di] = ((s0, s1), ((bx0, by0), (bx0 + 2, by0 + 2)), loc, loc_o, bx0, by0)
def mh_init_12(c0):
	global NONE_37_TILE_TEMPLATE
	global ZERO_37_TILE_TEMPLATE
	global ROW_PARITY_12X12_EVEN
	global ROW_PARITY_12X12_ODD
	if not ROW_PARITY_12X12_EVEN:
		ab = ((0, 0), (0, 1))
		ba = ((0, 1), (0, 0))
		ab4 = ab + ab
		ba4 = ba + ba
		ROW_PARITY_12X12_EVEN = ab4 + ab4 + ab4
		ROW_PARITY_12X12_ODD = ba4 + ba4 + ba4
		n4 = (None, None, None, None)
		n16 = n4 + n4 + n4 + n4
		NONE_37_TILE_TEMPLATE = (True,) + n16 + n16 + n4
		z4 = (0, 0, 0, 0)
		z16 = z4 + z4 + z4 + z4
		ZERO_37_TILE_TEMPLATE = (0,) + z16 + z16 + z4
	c1 = c0 + 1
	c2 = c0 + 2
	p0 = c0 % 2
	p1 = 1 - p0
	loc = [ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD]
	col0 = list(loc[c0])
	col1 = list(loc[c1])
	col2 = list(loc[c2])
	loc[c0] = col0
	loc[c1] = col1
	loc[c2] = col2
	li = 1
	s0 = []
	for y in (0, 2, 4, 6, 8):
		col0[y] = (li, p0)
		s0.append((li, North, p0))
		li += 1
		col0[y + 1] = (li, p1)
		s0.append((li, North, p1))
		li += 1
	col0[10] = (11, p0)
	s0.append((11, North, p0))
	col0[11] = (12, p1)
	s0.append((12, East, p1))
	li = 13
	s12 = ([], [])
	for si, rs in ((0, (11, 9, 7)), (1, (5, 3, 1))):
		sd = s12[si]
		for r in rs:
			col1[r] = (li, p0)
			sd.append((li, East, p0))
			li += 1
			col2[r] = (li, p1)
			sd.append((li, South, p1))
			li += 1
			r1 = r - 1
			col2[r1] = (li, p0)
			sd.append((li, West, p0))
			li += 1
			col1[r1] = (li, p1)
			sd.append((li, South, p1))
			li += 1
	s12[1][11] = (36, West, p1)
	MIXED_12X12_STRIP_CACHE[c0] = ((s0, s12[0], s12[1]), ((c0, 0), (c1, 11), (c1, 5)), loc)
REROLL_TWO_TRIES_TUPLE = (1, 0)
def mh_wat(water_target):
	tile_water = get_water()
	if tile_water < water_target:
		water_stock = num_items(ITEM_WATER)
		if water_stock:
			if water_stock >= 4:
				use_item(ITEM_WATER)
			elif tile_water < TREE_MIN_WATER_LEVEL:
				use_item(ITEM_WATER)
def mh_upd(lp, gn, has_pi, g0, pf_v, n, fm, wc_off):
	hy_chk = False
	if COMPANION_REQUESTS:
		if GOAL_WOOD_NOW >= 100000:
			if not GOAL_CARROT_NOW:
				hy_chk = True
	chk1 = False
	chk1_c = False
	if lp:
		if not has_pi:
			if gn == 1:
				chk1 = True
				chk1_c = g0 == ITEM_CARROT
	wc_c = 0.25
	if g0 == ITEM_WOOD:
		wc_c = 0.15
	pk8_ok = False
	if pf_v > 100:
		if n == 8:
			if num_unlocked(UNLOCK_PUMPKINS) == 2:
				pk8_ok = True
	pf_v_100 = pf_v - 100
	need_h = NEEDS_ANY_HAY or NEEDS_ANY_CARROTS or hy_chk
	tw_iw = 10
	if fm:
		if num_unlocked(Unlocks.Watering) < 6:
			tw_iw = 2
	i1 = 0.0
	if GOAL_HAY_LOOKAHEAD:
		i1 = 1.0 / GOAL_HAY_LOOKAHEAD
	i01 = 0.0
	if GOAL_HAY_NOW:
		i01 = 1.0 / GOAL_HAY_NOW + i1
	i3 = 0.0
	if GOAL_WOOD_LOOKAHEAD:
		i3 = 1.0 / GOAL_WOOD_LOOKAHEAD
	i23 = 0.0
	if GOAL_WOOD_NOW:
		i23 = 1.0 / GOAL_WOOD_NOW + i3
	i7 = 0.0
	if GOAL_CARROT_LOOKAHEAD:
		i7 = 1.0 / GOAL_CARROT_LOOKAHEAD
	i67 = 0.0
	if GOAL_CARROT_NOW:
		i67 = 1.0 / GOAL_CARROT_NOW + i7
	h_lim = GOAL_HAY_NOW
	if HAY_EARLY_STOP_LIMIT:
		if HAY_EARLY_STOP_LIMIT < h_lim:
			h_lim = HAY_EARLY_STOP_LIMIT
	w_cut_lim = 999999999
	if fm:
		if WOOD_EARLY_STOP_LIMIT:
			w_cut_lim = WOOD_EARLY_STOP_LIMIT + wc_off
	nv6_pos = GOAL_CARROT_NOW > 0
	return (hy_chk, chk1, chk1_c, wc_c, pk8_ok, pf_v_100, need_h, tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, nv6_pos)
def mh_kp(idx, req, reqc, wt):
	rc = req[idx]
	if not wt[rc]:
		wt[rc] = reqc[idx]
def mh_wat2(thr, lim):
	wv = get_water()
	if wv < thr:
		iw = num_items(ITEM_WATER)
		if iw:
			if iw >= lim:
				use_item(ITEM_WATER)
			elif wv < MIXED_CROP_MIN_WATER:
				use_item(ITEM_WATER)
def mh_wat1():
	if get_water() < MIXED_CROP_MIN_WATER:
		if num_items(ITEM_WATER):
			use_item(ITEM_WATER)
def mh_g10():
	for rr in LOOP_RANGE_10:
		cmp = get_companion()
		if not cmp:
			break
		cc, (cx, cy) = cmp
		if cc == ENTITY_TREE:
			if not (cx + cy) % 2:
				break
		plant(ENTITY_GRASS)
def mh_done(gn, g0, v0, g1, v1, goal):
	if gn == 1:
		return num_items(g0) >= v0
	if gn == 2:
		return num_items(g0) >= v0 and num_items(g1) >= v1
	for it in goal:
		if num_items(it) < goal[it]:
			return False
	return True
def mh_goal(uc):
	gn = 0
	g0 = None
	v0 = 0
	g1 = None
	v1 = 0
	for it in uc:
		if not gn:
			g0 = it
			v0 = uc[it]
		elif gn == 1:
			g1 = it
			v1 = uc[it]
		gn += 1
	return (gn, g0, v0, g1, v1)
def mixed_ham(cl, m, n, k, lp, goal, fm, pi, di=0, dd=1):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	use_blk = fm and dd == 4 and n == 8
	if use_blk:
		if di not in MIXED_8X8_BLOCK_CACHE:
			mh_init_8(di)
		segs, starts, loc, loc_o, bx0, by0 = MIXED_8X8_BLOCK_CACHE[di]
		m = 2
		if k >= 2:
			k = 0
	elif fm and m == 3 and n == 12:
		c0 = cl[0]
		if c0 not in MIXED_12X12_STRIP_CACHE:
			mh_init_12(c0)
		segs, starts, loc = MIXED_12X12_STRIP_CACHE[c0]
	else:
		c0 = cl[0]
		gk = (n, c0, m, fm)
		if gk in MIXED_GRID_ROUTE_CACHE:
			segs, starts, loc = MIXED_GRID_ROUTE_CACHE[gk]
		else:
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
			segs = []
			starts = []
			for kk in range(m):
				seg = []
				t0 = kk * n
				starts.append((px[t0], py[t0]))
				if fm:
					for q in range(t0, t0 + n):
						u = (q + 1) % N
						qx = px[q]
						qy = py[q]
						if px[u] > qx:
							mv = East
						elif px[u] < qx:
							mv = West
						elif py[u] > qy:
							mv = North
						else:
							mv = South
						seg.append((qx + qy * n + 1, mv, (qx + qy) % 2))
				else:
					q = t0
					qe = t0 + n
					while q < qe:
						u = (q + 1) % N
						qx = px[q]
						qy = py[q]
						if px[u] > qx:
							mv0 = East
						elif px[u] < qx:
							mv0 = West
						elif py[u] > qy:
							mv0 = North
						else:
							mv0 = South
						q += 1
						u = (q + 1) % N
						qx = px[q]
						qy = py[q]
						if px[u] > qx:
							mv1 = East
						elif px[u] < qx:
							mv1 = West
						elif py[u] > qy:
							mv1 = North
						else:
							mv1 = South
						q += 1
						seg.append((mv0, mv1))
				segs.append(seg)
			loc = None
			if fm:
				loc = []
				for loc_x in range(n):
					col = []
					for loc_y in range(n):
						if c0 <= loc_x < c0 + m:
							col.append((loc_x + loc_y * n + 1, (loc_x + loc_y) % 2))
						else:
							col.append((0, (loc_x + loc_y) % 2))
					loc.append(col)
			MIXED_GRID_ROUTE_CACHE[gk] = (segs, starts, loc)
	wc_off = 0
	if fm:
		m4 = m == 4 or use_blk
		if use_blk:
			wt = list(NONE_17_TILE_TEMPLATE)
			req = list(ZERO_17_TILE_TEMPLATE)
			reqc = list(NONE_17_TILE_TEMPLATE)
			det = list(FALSE_17_TILE_TEMPLATE)
		elif m == 3 and n == 12:
			wc_off = (1 - di) * 6000
			wt = list(NONE_37_TILE_TEMPLATE)
			req = list(ZERO_37_TILE_TEMPLATE)
			reqc = list(NONE_37_TILE_TEMPLATE)
		else:
			if n == 12:
				wc_off = (1 - di) * 6000
			nn = n * n + 1
			wt = [None]
			req = [0]
			while len(wt) < nn:
				wt += wt
				req += req
			wt[0] = True
			reqc = list(wt)
	y_car = CROP_HARVEST_YIELDS[ENTITY_CARROT]
	y_tree = CROP_HARVEST_YIELDS[ENTITY_TREE]
	y_bush = CROP_HARVEST_YIELDS[ENTITY_BUSH]
	u0 = None
	u0_lvl = 0
	gn = 0
	g0 = None
	v0 = 0
	g1 = None
	v1 = 0
	pf_v = 0
	len_pp = len(ACTIVE_UNLOCK_PLAN)
	if pi >= 0:
		while pi < len_pp and num_unlocked(ACTIVE_UNLOCK_PLAN[pi][0]) >= ACTIVE_UNLOCK_PLAN[pi][1]:
			pi += 1
		if pi < len_pp:
			u0, u0_lvl = ACTIVE_UNLOCK_PLAN[pi]
			gn, g0, v0, g1, v1 = mh_goal(get_cost(u0))
	else:
		gn, g0, v0, g1, v1 = mh_goal(goal)
		if gn == 1 and g0 == ITEM_CARROT and lp:
			pf_v = v0
	has_pi = lp and pi >= 0
	if n == 8 and dd == 2 and not fm and u0 == UNLOCK_TREES:
		c0 = cl[0]
		loc_x = get_pos_x()
		y0 = 3
		if not c0:
			y0 = 7
		go_n(loc_x, y0, n)
		par = (loc_x + y0) % 2 == 0
		for fc in (0, 1, 2):
			for loc_s in (1, 1, 1, 1, 1, 1, 1, 0):
				e = get_entity_type()
				if e:
					if can_harvest():
						harvest()
						if num_items(g0) >= v0:
							return (0, COMPANION_REQUESTS)
					elif e != ENTITY_GRASS:
						harvest()
				if par:
					plant(ENTITY_TREE)
				else:
					plant(ENTITY_BUSH)
				if loc_s:
					move(East)
					par = not par
			move(North)
			par = not par
		if not c0:
			for loc_s in (1, 1, 1, 1, 1, 1, 1, 1):
				e = get_entity_type()
				if e == ENTITY_GRASS:
					if can_harvest():
						harvest()
						if num_items(g0) >= v0:
							return (0, COMPANION_REQUESTS)
				else:
					if e:
						harvest()
						if num_items(g0) >= v0:
							return (0, COMPANION_REQUESTS)
					if get_ground_type() == GROUND_SOIL:
						till()
				move(East)
		while num_items(g0) < v0:
			harvest()
			move(East)
		return (0, COMPANION_REQUESTS)
	go_n(starts[k][0], starts[k][1], n)
	gx = FAST_MOVE_X_STEPS[n]
	gy = FAST_MOVE_Y_STEPS[n]
	s5 = n == 6 and num_unlocked(Unlocks.Speed) == 4
	ks_src = segs
	ks_full = []
	for qi in range(m):
		ks_full.append((qi, (qi + 1) % m, ks_src[qi]))
	ks = ks_full
	if k:
		ks = ks_full[k:]
	hy_chk, chk1, chk1_c, wc_c, pk8_ok, pf_v_100, need_h, tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, nv6_pos = mh_upd(lp, gn, has_pi, g0, pf_v, n, fm, wc_off)
	while True:
		trig = False
		did_b = False
		if fm:
			while True:
				did_b = False
				for k, nk, seg_k in ks:
					ce = ENTITY_GRASS
					co = ENTITY_GRASS
					hay = 0
					if need_h:
						hay = num_items(ITEM_HAY)
					wood = num_items(ITEM_WOOD)
					sd = 0
					if nv6_pos:
						chv = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
						if GOAL_CARROT_NOW > chv:
							sd = (GOAL_CARROT_NOW - chv) // 16
					bs = 0
					if sd:
						c0 = GOAL_HAY_NOW
						l0 = GOAL_HAY_LOOKAHEAD
						if HAY_EARLY_STOP_LIMIT:
							if hay >= HAY_EARLY_STOP_LIMIT:
								c0 = 0
						if hay < CARROT_SEED_HAY_COST_X15:
							if sd < CARROT_SEED_HAY_COST_X25:
								c0 += sd
							else:
								c0 += CARROT_SEED_HAY_COST_X25
						else:
							l0 += sd
						if c0 > hay:
							bs = 11 - hay / c0
						if l0 > hay:
							bs += (l0 - hay) / l0
						so = bs
						hv = wood + PENDING_WOOD_RESERVE
						c0 = GOAL_WOOD_NOW
						l0 = GOAL_WOOD_LOOKAHEAD
						if WOOD_EARLY_STOP_LIMIT:
							if wood >= WOOD_EARLY_STOP_LIMIT:
								c0 = 0
						if wood < CARROT_SEED_WOOD_COST_X15:
							if sd < CARROT_SEED_WOOD_COST_X25:
								c0 += sd
							else:
								c0 += CARROT_SEED_WOOD_COST_X25
						else:
							l0 += sd
						s = 0
						if c0 > hv:
							s = 11 - hv / c0
						if l0 > hv:
							s += (l0 - hv) / l0
						if s > bs:
							bs = s
							ce = ENTITY_TREE
					else:
						if hay < h_lim:
							bs = 12 - hay * i01
						elif hay < GOAL_HAY_LOOKAHEAD:
							bs = 1 - hay * i1
						so = bs
						hv = wood + PENDING_WOOD_RESERVE
						if hv < GOAL_WOOD_NOW:
							if wood < w_cut_lim:
								s = 12 - hv * i23
							elif hv < GOAL_WOOD_LOOKAHEAD:
								s = 1 - hv * i3
							else:
								s = 0
							if s > bs:
								bs = s
								ce = ENTITY_TREE
						elif hv < GOAL_WOOD_LOOKAHEAD:
							s = 1 - hv * i3
							if s > bs:
								bs = s
								ce = ENTITY_TREE
					if NEEDS_ANY_CARROTS:
						if wood >= CARROT_SEED_WOOD_COST:
							if hay >= CARROT_SEED_HAY_COST:
								s = 0
								if nv6_pos:
									if GOAL_CARROT_NOW > chv:
										s = 12 - chv * i67
									elif GOAL_CARROT_LOOKAHEAD > chv:
										s = 1 - chv * i7
								else:
									chv = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
									if GOAL_CARROT_LOOKAHEAD > chv:
										s = 1 - chv * i7
								if s > bs:
									ce = ENTITY_CARROT
								if s > so:
									co = ENTITY_CARROT
					if hy_chk:
						if hay < 3000:
							co = ENTITY_GRASS
					cs = (ce, co)
					co_g = co == ENTITY_GRASS
					ce_t = ce == ENTITY_TREE
					cw_ok = nv6_pos or not ce_t
					if use_blk:
						gr_q = False
						if NEEDS_ANY_HAY:
							gr_q = ce == ENTITY_GRASS
						if gr_q:
							if u0 == UNLOCK_TREES:
								loc_m4 = ((East, East), (North, North), (West, West), (South, South))
								go_n(bx0 + 1, by0, 8)
								for d0, d1 in loc_m4:
									e = get_entity_type()
									if e:
										if e != ENTITY_GRASS:
											harvest()
									if get_ground_type() == GROUND_SOIL:
										till()
									mh_g10()
									move(d0)
									move(d1)
								v0_2k = v0 + 2000
								while num_items(ITEM_HAY) < v0_2k and num_unlocked(UNLOCK_TREES) < 5:
									for d0, d1 in loc_m4:
										while not can_harvest():
											if num_items(ITEM_HAY) >= v0_2k or num_unlocked(UNLOCK_TREES) >= 5:
												break
										if num_items(ITEM_HAY) >= v0_2k or num_unlocked(UNLOCK_TREES) >= 5:
											break
										harvest()
										if num_items(ITEM_HAY) >= v0:
											if buy(UNLOCK_TREES):
												break
										if num_items(ITEM_HAY) >= v0_2k:
											break
										mh_g10()
										move(d0)
										move(d1)
								for seg_s in segs:
									for si, sx, sy, smv, spr in seg_s:
										if not spr:
											rs = req[si]
											if rs:
												if reqc[si] != ENTITY_GRASS:
													if rs == 6 or rs == 8 or rs == 10 or rs == 14 or rs == 16:
														det[si] = True
														req[si] = 0
										else:
											wt[si] = None
								go_n(starts[k][0], starts[k][1], 8)
								nk = k
								did_b = True
						if not did_b:
							car_q_all = ce == ENTITY_CARROT or co == ENTITY_CARROT
							car_wat = cw_ok and car_q_all
							if not pf_v and ce == ENTITY_CARROT and co == ENTITY_CARROT:
								for idx, ix, iy, mv, pr in seg_k:
									wc = wt[idx]
									if can_harvest():
										if det[idx]:
											e_3_c1g(idx, ix, iy, det, gx, gy)
										harvest()
									else:
										e = get_entity_type()
										if e:
											if e != ENTITY_GRASS:
												if not wc:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if wc == e:
													wt[idx] = None
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if e == ENTITY_CARROT:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
											harvest()
										if det[idx]:
											det[idx] = False
									if wc:
										wt[idx] = None
										if wc == ENTITY_GRASS:
											if get_ground_type() == GROUND_SOIL:
												plant(ENTITY_GRASS)
											req[idx] = 0
										elif wc == ENTITY_BUSH:
											req[idx] = 0
											if plant(ENTITY_BUSH):
												PENDING_WOOD_RESERVE += y_bush
										else:
											e_3_c1b20(wc, idx, ce, co, ce_t, co_g, gr_q, car_q_all, car_wat, tw_iw, y_tree, y_car, y_bush, loc, loc_o, cs, wt, req, reqc, det)
									else:
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mc = False
											for rr in REROLL_TWO_TRIES_TUPLE:
												cmp = get_companion()
												if not cmp:
													req[idx] = 0
													break
												cc, (cx, cy) = cmp
												li, pc = loc[cy][cx]
												if li:
													if not (pc and cc == ENTITY_TREE):
														wci = wt[li]
														if not wci:
															wt[li] = cc
															req[idx] = li
															reqc[idx] = cc
															mc = True
															break
														elif wci == cc:
															req[idx] = li
															reqc[idx] = cc
															mc = True
															break
												if pc:
													if cc != ENTITY_TREE:
														req[idx] = 0
														det[idx] = True
														mc = True
														break
												else:
													req[idx] = 0
													det[idx] = True
													mc = True
													break
												if cc == cs[pc]:
													req[idx] = 0
													mc = True
													break
												if not rr:
													req[idx] = 0
													break
												if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST_X15:
													req[idx] = 0
													break
												if num_items(ITEM_HAY) < CARROT_SEED_HAY_COST_X15:
													req[idx] = 0
													break
												harvest()
												if not plant(ENTITY_CARROT):
													req[idx] = 0
													break
											if mc:
												if car_wat:
													mh_wat2(0.5, 10)
										else:
											req[idx] = 0
									move(mv)
							elif not pf_v and ce == ENTITY_TREE and co == ENTITY_CARROT:
								for idx, ix, iy, mv, pr in seg_k:
									wc = wt[idx]
									if can_harvest():
										if det[idx]:
											e_3_c1g(idx, ix, iy, det, gx, gy)
										harvest()
									else:
										e = get_entity_type()
										if e:
											if e != ENTITY_GRASS:
												if not wc:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if wc == e:
													wt[idx] = None
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if e == ENTITY_TREE:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
											harvest()
										if det[idx]:
											det[idx] = False
									if wc:
										wt[idx] = None
										if wc == ENTITY_GRASS:
											if get_ground_type() == GROUND_SOIL:
												plant(ENTITY_GRASS)
											req[idx] = 0
										elif wc == ENTITY_BUSH:
											req[idx] = 0
											if plant(ENTITY_BUSH):
												PENDING_WOOD_RESERVE += y_bush
										else:
											e_3_c1b20(wc, idx, ce, co, ce_t, co_g, gr_q, car_q_all, car_wat, tw_iw, y_tree, y_car, y_bush, loc, loc_o, cs, wt, req, reqc, det)
									elif pr:
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mc = False
											for rr in REROLL_TWO_TRIES_TUPLE:
												cmp = get_companion()
												if not cmp:
													req[idx] = 0
													break
												cc, (cx, cy) = cmp
												li, pc = loc[cy][cx]
												if li:
													if not (pc and cc == ENTITY_TREE):
														wci = wt[li]
														if not wci:
															wt[li] = cc
															req[idx] = li
															reqc[idx] = cc
															mc = True
															break
														elif wci == cc:
															req[idx] = li
															reqc[idx] = cc
															mc = True
															break
												if pc:
													if cc != ENTITY_TREE:
														req[idx] = 0
														det[idx] = True
														mc = True
														break
												if cc == cs[pc]:
													req[idx] = 0
													mc = True
													break
												if not rr:
													req[idx] = 0
													break
												if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST_X15:
													req[idx] = 0
													break
												if num_items(ITEM_HAY) < CARROT_SEED_HAY_COST_X15:
													req[idx] = 0
													break
												harvest()
												if not plant(ENTITY_CARROT):
													req[idx] = 0
													break
											if mc:
												if car_wat:
													mh_wat2(0.5, 10)
										else:
											req[idx] = 0
									else:
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat2(0.35, tw_iw)
											for rr in LOOP_RANGE_9:
												cmp = get_companion()
												if not cmp:
													req[idx] = 0
													break
												cc, (cx, cy) = cmp
												li, pc = loc_o[cy][cx]
												if li:
													wci = wt[li]
													if not wci:
														wt[li] = cc
														req[idx] = li
														reqc[idx] = cc
														break
													elif wci == cc:
														req[idx] = li
														reqc[idx] = cc
														break
												elif pc:
													if cc == co:
														req[idx] = 0
														if not NEEDS_ANY_HAY:
															det[idx] = True
														break
												elif cc == ENTITY_TREE:
													req[idx] = 0
													break
												if not rr:
													req[idx] = 0
													if not li:
														if pc:
															det[idx] = True
													break
												harvest()
												plant(ENTITY_TREE)
										else:
											req[idx] = 0
									move(mv)
							elif not pf_v and ce == ENTITY_TREE and co == ENTITY_GRASS:
								for idx, ix, iy, mv, pr in seg_k:
									wc = wt[idx]
									if can_harvest():
										if det[idx]:
											e_3_c1g(idx, ix, iy, det, gx, gy)
										harvest()
									else:
										e = get_entity_type()
										if e:
											if e != ENTITY_GRASS:
												if not wc:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if wc == e:
													wt[idx] = None
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if e == ENTITY_TREE:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
											harvest()
										if det[idx]:
											det[idx] = False
									if wc:
										wt[idx] = None
										if wc == ENTITY_GRASS:
											if get_ground_type() == GROUND_SOIL:
												till()
											req[idx] = 0
										elif wc == ENTITY_BUSH:
											req[idx] = 0
											if plant(ENTITY_BUSH):
												PENDING_WOOD_RESERVE += y_bush
										else:
											e_3_c1b20(wc, idx, ce, co, ce_t, co_g, gr_q, car_q_all, car_wat, tw_iw, y_tree, y_car, y_bush, loc, loc_o, cs, wt, req, reqc, det)
									elif pr:
										if get_ground_type() == GROUND_SOIL:
											till()
										req[idx] = 0
									else:
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat2(0.35, tw_iw)
											for rr in LOOP_RANGE_9:
												cmp = get_companion()
												if not cmp:
													req[idx] = 0
													break
												cc, (cx, cy) = cmp
												li, pc = loc_o[cy][cx]
												if li:
													wci = wt[li]
													if not wci:
														wt[li] = cc
														req[idx] = li
														reqc[idx] = cc
														break
													elif wci == cc:
														req[idx] = li
														reqc[idx] = cc
														break
												elif pc:
													if cc == co:
														req[idx] = 0
														if not NEEDS_ANY_HAY:
															det[idx] = True
														break
												elif cc == ENTITY_TREE:
													req[idx] = 0
													break
												if not rr:
													req[idx] = 0
													if not li:
														if pc:
															det[idx] = True
													break
												harvest()
												plant(ENTITY_TREE)
										else:
											req[idx] = 0
									move(mv)
							else:
								for idx, ix, iy, mv, pr in seg_k:
									wc = wt[idx]
									if can_harvest():
										if det[idx]:
											e_3_c1g(idx, ix, iy, det, gx, gy)
										harvest()
										if pf_v:
											if num_items(ITEM_CARROT) >= pf_v:
												return (k, COMPANION_REQUESTS)
									else:
										e = get_entity_type()
										if e:
											if e != ENTITY_GRASS:
												if not wc:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if wc == e:
													wt[idx] = None
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
												if e == ce:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
											harvest()
											if pf_v:
												if num_items(ITEM_CARROT) >= pf_v:
													return (k, COMPANION_REQUESTS)
										if det[idx]:
											det[idx] = False
									if wc:
										wt[idx] = None
										e_3_c1b20(wc, idx, ce, co, ce_t, co_g, gr_q, car_q_all, car_wat, tw_iw, y_tree, y_car, y_bush, loc, loc_o, cs, wt, req, reqc, det)
									else:
										e_3_c1b20(cs[pr], idx, ce, co, ce_t, co_g, gr_q, car_q_all, car_wat, tw_iw, y_tree, y_car, y_bush, loc, loc_o, cs, wt, req, reqc, det)
									move(mv)
					else:
						tr_q = ce_t or m4
						if not pf_v and ce == ENTITY_CARROT and co == ENTITY_CARROT and not tr_q:
							for idx, mv, pr in seg_k:
								wc = wt[idx]
								if can_harvest():
									harvest()
								else:
									e = get_entity_type()
									if e:
										if e != ENTITY_GRASS:
											if not wc:
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
											if wc == e:
												wt[idx] = None
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
										harvest()
								if wc:
									wt[idx] = None
									if wc == ENTITY_GRASS:
										if get_ground_type() == GROUND_SOIL:
											plant(ENTITY_GRASS)
									elif wc == ENTITY_BUSH:
										req[idx] = 0
										if plant(ENTITY_BUSH):
											PENDING_WOOD_RESERVE += y_bush
									else:
										e_3_c0_g2_unr(wc, idx, tr_q, co_g, cw_ok, y_tree, y_car, y_bush, loc, cs, wt, req, reqc)
								else:
									if get_ground_type() != GROUND_SOIL:
										till()
									if plant(ENTITY_CARROT):
										PENDING_CARROT_RESERVE += y_car
										cc, (cx, cy) = get_companion()
										li, pc = loc[cx][cy]
										if li:
											wci = wt[li]
											if wci:
												if wci != cc:
													req[idx] = 0
													move(mv)
													continue
											wt[li] = cc
											req[idx] = li
											reqc[idx] = cc
											if cw_ok:
												mh_wat1()
										else:
											req[idx] = 0
									else:
										req[idx] = 0
								move(mv)
						elif not pf_v and ce == ENTITY_TREE and co == ENTITY_CARROT:
							for idx, mv, pr in seg_k:
								wc = wt[idx]
								if can_harvest():
									harvest()
								else:
									e = get_entity_type()
									if e:
										if e != ENTITY_GRASS:
											if not wc:
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
											if wc == e:
												wt[idx] = None
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
											if e == ENTITY_TREE:
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
										harvest()
								if wc:
									wt[idx] = None
									if wc == ENTITY_GRASS:
										if get_ground_type() == GROUND_SOIL:
											plant(ENTITY_GRASS)
									elif wc == ENTITY_BUSH:
										req[idx] = 0
										if plant(ENTITY_BUSH):
											PENDING_WOOD_RESERVE += y_bush
									else:
										e_3_c0_g2_unr(wc, idx, tr_q, co_g, cw_ok, y_tree, y_car, y_bush, loc, cs, wt, req, reqc)
								elif pr:
									if get_ground_type() != GROUND_SOIL:
										till()
									if plant(ENTITY_CARROT):
										PENDING_CARROT_RESERVE += y_car
										cc, (cx, cy) = get_companion()
										li, pc = loc[cx][cy]
										if li:
											wci = wt[li]
											if wci:
												if wci != cc:
													req[idx] = 0
													move(mv)
													continue
											if cc == ENTITY_TREE:
												if pc:
													req[idx] = 0
													move(mv)
													continue
											wt[li] = cc
											req[idx] = li
											reqc[idx] = cc
											if cw_ok:
												mh_wat1()
										else:
											req[idx] = 0
									else:
										req[idx] = 0
								else:
									req[idx] = 0
									if plant(ENTITY_TREE):
										PENDING_WOOD_RESERVE += y_tree
										mt = False
										for rr in LOOP_RANGE_9:
											cc, (cx, cy) = get_companion()
											li, pc = loc[cx][cy]
											if li:
												wci = wt[li]
												if not wci:
													wt[li] = cc
													req[idx] = li
													reqc[idx] = cc
													mt = True
													break
												elif wci == cc:
													req[idx] = li
													reqc[idx] = cc
													mt = True
													break
											elif cc == cs[pc]:
												mt = True
												break
											if not rr:
												break
											harvest()
											plant(ENTITY_TREE)
										if mt:
											mh_wat1()
								move(mv)
						else:
							for idx, mv, pr in seg_k:
								wc = wt[idx]
								if can_harvest():
									harvest()
									if pf_v:
										if num_items(ITEM_CARROT) >= pf_v:
											return (k, COMPANION_REQUESTS)
								else:
									e = get_entity_type()
									if e:
										if e != ENTITY_GRASS:
											if not wc:
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
											if wc == e:
												wt[idx] = None
												mh_kp(idx, req, reqc, wt)
												move(mv)
												continue
											if ce_t:
												if e == ENTITY_TREE:
													mh_kp(idx, req, reqc, wt)
													move(mv)
													continue
										harvest()
										if pf_v:
											if num_items(ITEM_CARROT) >= pf_v:
												return (k, COMPANION_REQUESTS)
								if wc:
									wt[idx] = None
									e_3_c0_g2_unr(wc, idx, tr_q, co_g, cw_ok, y_tree, y_car, y_bush, loc, cs, wt, req, reqc)
								else:
									e_3_c0_g2_unr(cs[pr], idx, tr_q, co_g, cw_ok, y_tree, y_car, y_bush, loc, cs, wt, req, reqc)
								move(mv)
					if has_pi:
						if num_items(g0) >= v0:
							if gn == 1 or (gn == 2 and num_items(g1) >= v1) or (gn > 2 and lacking(u0) == None) or num_unlocked(u0) >= u0_lvl:
								trig = True
								break
						elif num_unlocked(u0) >= u0_lvl:
							trig = True
							break
					elif lp:
						if mh_done(gn, g0, v0, g1, v1, goal):
							return (nk, COMPANION_REQUESTS)
					if did_b:
						break
				if trig:
					break
				if did_b and nk:
					ks = ks_full[nk:]
				elif lp:
					ks = ks_full
					if num_items(ITEM_POWER) < MIN_POWER_BEFORE_REFILL:
						return (0, COMPANION_REQUESTS)
					PENDING_WOOD_RESERVE = 0
					PENDING_CARROT_RESERVE = 0
				else:
					return (0, COMPANION_REQUESTS)
		else:
			c0_odd = cl[0] % 2
			while True:
				for k, nk, seg_k in ks:
					ce = None
					if chk1_c:
						if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
							if num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
								ce = ENTITY_CARROT
								co = ENTITY_GRASS
					if not ce:
						ce = ENTITY_TREE
						co = ENTITY_GRASS
						bs = 0
						if NEEDS_ANY_HAY:
							hay = num_items(ITEM_HAY)
							if GOAL_HAY_NOW > hay:
								bs = 12 - hay * i01
							elif GOAL_HAY_LOOKAHEAD > hay:
								bs = 1 - hay * i1
						elif NEEDS_ANY_CARROTS:
							hay = num_items(ITEM_HAY)
						so = bs
						if NEEDS_ANY_WOOD:
							wood = num_items(ITEM_WOOD)
							hv = wood + PENDING_WOOD_RESERVE
							if GOAL_WOOD_NOW > hv:
								if nv6_pos:
									s = 12 - hv * i23
									if s > bs:
										bs = s
								else:
									bs = 12
							elif GOAL_WOOD_LOOKAHEAD > hv:
								s = 1 - hv * i3
								if s > bs:
									bs = s
						elif NEEDS_ANY_CARROTS:
							wood = num_items(ITEM_WOOD)
						if NEEDS_ANY_CARROTS:
							if wood >= CARROT_SEED_WOOD_COST:
								if hay >= CARROT_SEED_HAY_COST:
									chv = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
									if GOAL_CARROT_NOW > chv:
										s = 12 - chv * i67
										if s > bs:
											ce = ENTITY_CARROT
										elif s > so:
											co = ENTITY_CARROT
									elif GOAL_CARROT_LOOKAHEAD > chv:
										if bs < 1:
											s = 1 - chv * i7
											if s > bs:
												ce = ENTITY_CARROT
											elif s > so:
												co = ENTITY_CARROT
										elif not so:
											co = ENTITY_CARROT
										elif so < 1:
											if 1 - chv * i7 > so:
												co = ENTITY_CARROT
					if not c0_odd:
						if co == ENTITY_GRASS:
							if ce == ENTITY_TREE:
								if not chk1:
									for mv0, mv1 in seg_k:
										if can_harvest():
											harvest()
											if plant(ENTITY_TREE):
												PENDING_WOOD_RESERVE += y_tree
												mh_wat(0.3)
										else:
											e = get_entity_type()
											if e != ENTITY_TREE:
												if not e or e == ENTITY_GRASS:
													if plant(ENTITY_TREE):
														PENDING_WOOD_RESERVE += y_tree
														mh_wat(0.3)
										move(mv0)
										e = get_entity_type()
										if e == ENTITY_GRASS:
											if can_harvest():
												harvest()
										elif e:
											if can_harvest():
												harvest()
												if get_ground_type() == GROUND_SOIL:
													till()
										elif get_ground_type() == GROUND_SOIL:
											till()
										move(mv1)
								else:
									for mv0, mv1 in seg_k:
										if can_harvest():
											e = get_entity_type()
											harvest()
											if e != ENTITY_GRASS:
												if num_items(g0) >= v0:
													return (k, COMPANION_REQUESTS)
											if plant(ENTITY_TREE):
												PENDING_WOOD_RESERVE += y_tree
												mh_wat(0.3)
										else:
											e = get_entity_type()
											if e != ENTITY_TREE:
												if not e or e == ENTITY_GRASS:
													if plant(ENTITY_TREE):
														PENDING_WOOD_RESERVE += y_tree
														mh_wat(0.3)
										move(mv0)
										e = get_entity_type()
										if e == ENTITY_GRASS:
											if can_harvest():
												harvest()
										elif e:
											if can_harvest():
												harvest()
												if num_items(g0) >= v0:
													return (k, COMPANION_REQUESTS)
												if get_ground_type() == GROUND_SOIL:
													till()
										elif get_ground_type() == GROUND_SOIL:
											till()
										move(mv1)
							else:
								for mv0, mv1 in seg_k:
									if can_harvest():
										if chk1:
											e = get_entity_type()
											harvest()
											if e != ENTITY_GRASS:
												if num_items(g0) >= v0:
													return (k, COMPANION_REQUESTS)
										else:
											harvest()
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mh_wat(wc_c)
									else:
										e = get_entity_type()
										if e != ENTITY_CARROT:
											if not e or e == ENTITY_GRASS:
												if get_ground_type() != GROUND_SOIL:
													till()
												if plant(ENTITY_CARROT):
													PENDING_CARROT_RESERVE += y_car
													mh_wat(wc_c)
									move(mv0)
									e = get_entity_type()
									if e == ENTITY_GRASS:
										if can_harvest():
											harvest()
									else:
										if e:
											if can_harvest():
												harvest()
												if chk1:
													if num_items(g0) >= v0:
														return (k, COMPANION_REQUESTS)
												if get_ground_type() == GROUND_SOIL:
													till()
										elif get_ground_type() == GROUND_SOIL:
											till()
									move(mv1)
						else:
							if not chk1:
								for mv0, mv1 in seg_k:
									if can_harvest():
										harvest()
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat(0.3)
									else:
										e = get_entity_type()
										if e != ENTITY_TREE:
											if not e or e == ENTITY_GRASS:
												if plant(ENTITY_TREE):
													PENDING_WOOD_RESERVE += y_tree
													mh_wat(0.3)
									move(mv0)
									if can_harvest():
										harvest()
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mh_wat(wc_c)
									else:
										e = get_entity_type()
										if e != ENTITY_CARROT:
											if not e or e == ENTITY_GRASS:
												if get_ground_type() != GROUND_SOIL:
													till()
												if plant(ENTITY_CARROT):
													PENDING_CARROT_RESERVE += y_car
													mh_wat(wc_c)
									move(mv1)
							else:
								for mv0, mv1 in seg_k:
									if can_harvest():
										e = get_entity_type()
										harvest()
										if e != ENTITY_GRASS:
											if num_items(g0) >= v0:
												return (k, COMPANION_REQUESTS)
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat(0.3)
									else:
										e = get_entity_type()
										if e != ENTITY_TREE:
											if not e or e == ENTITY_GRASS:
												if plant(ENTITY_TREE):
													PENDING_WOOD_RESERVE += y_tree
													mh_wat(0.3)
									move(mv0)
									if can_harvest():
										e = get_entity_type()
										harvest()
										if e != ENTITY_GRASS:
											if num_items(g0) >= v0:
												return (k, COMPANION_REQUESTS)
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mh_wat(wc_c)
									else:
										e = get_entity_type()
										if e != ENTITY_CARROT:
											if not e or e == ENTITY_GRASS:
												if get_ground_type() != GROUND_SOIL:
													till()
												if plant(ENTITY_CARROT):
													PENDING_CARROT_RESERVE += y_car
													mh_wat(wc_c)
									move(mv1)
					else:
						if co == ENTITY_GRASS:
							if ce == ENTITY_TREE:
								for mv0, mv1 in seg_k:
									e = get_entity_type()
									if e == ENTITY_GRASS:
										if can_harvest():
											harvest()
									else:
										if e:
											if can_harvest():
												harvest()
												if chk1:
													if num_items(g0) >= v0:
														return (k, COMPANION_REQUESTS)
												if get_ground_type() == GROUND_SOIL:
													till()
										elif get_ground_type() == GROUND_SOIL:
											till()
									move(mv0)
									if can_harvest():
										if chk1:
											e = get_entity_type()
											harvest()
											if e != ENTITY_GRASS:
												if num_items(g0) >= v0:
													return (k, COMPANION_REQUESTS)
										else:
											harvest()
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat(0.3)
									else:
										e = get_entity_type()
										if e != ENTITY_TREE:
											if not e or e == ENTITY_GRASS:
												if plant(ENTITY_TREE):
													PENDING_WOOD_RESERVE += y_tree
													mh_wat(0.3)
									move(mv1)
							else:
								for mv0, mv1 in seg_k:
									e = get_entity_type()
									if e == ENTITY_GRASS:
										if can_harvest():
											harvest()
									else:
										if e:
											if can_harvest():
												harvest()
												if chk1:
													if num_items(g0) >= v0:
														return (k, COMPANION_REQUESTS)
												if get_ground_type() == GROUND_SOIL:
													till()
										elif get_ground_type() == GROUND_SOIL:
											till()
									move(mv0)
									if can_harvest():
										if chk1:
											e = get_entity_type()
											harvest()
											if e != ENTITY_GRASS:
												if num_items(g0) >= v0:
													return (k, COMPANION_REQUESTS)
										else:
											harvest()
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mh_wat(wc_c)
									else:
										e = get_entity_type()
										if e != ENTITY_CARROT:
											if not e or e == ENTITY_GRASS:
												if get_ground_type() != GROUND_SOIL:
													till()
												if plant(ENTITY_CARROT):
													PENDING_CARROT_RESERVE += y_car
													mh_wat(wc_c)
									move(mv1)
						else:
							if not chk1:
								for mv0, mv1 in seg_k:
									if can_harvest():
										harvest()
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mh_wat(wc_c)
									else:
										e = get_entity_type()
										if e != ENTITY_CARROT:
											if not e or e == ENTITY_GRASS:
												if get_ground_type() != GROUND_SOIL:
													till()
												if plant(ENTITY_CARROT):
													PENDING_CARROT_RESERVE += y_car
													mh_wat(wc_c)
									move(mv0)
									if can_harvest():
										harvest()
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat(0.3)
									else:
										e = get_entity_type()
										if e != ENTITY_TREE:
											if not e or e == ENTITY_GRASS:
												if plant(ENTITY_TREE):
													PENDING_WOOD_RESERVE += y_tree
													mh_wat(0.3)
									move(mv1)
							else:
								for mv0, mv1 in seg_k:
									if can_harvest():
										e = get_entity_type()
										harvest()
										if e != ENTITY_GRASS:
											if num_items(g0) >= v0:
												return (k, COMPANION_REQUESTS)
										if get_ground_type() != GROUND_SOIL:
											till()
										if plant(ENTITY_CARROT):
											PENDING_CARROT_RESERVE += y_car
											mh_wat(wc_c)
									else:
										e = get_entity_type()
										if e != ENTITY_CARROT:
											if not e or e == ENTITY_GRASS:
												if get_ground_type() != GROUND_SOIL:
													till()
												if plant(ENTITY_CARROT):
													PENDING_CARROT_RESERVE += y_car
													mh_wat(wc_c)
									move(mv0)
									if can_harvest():
										e = get_entity_type()
										harvest()
										if e != ENTITY_GRASS:
											if num_items(g0) >= v0:
												return (k, COMPANION_REQUESTS)
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += y_tree
											mh_wat(0.3)
									else:
										e = get_entity_type()
										if e != ENTITY_TREE:
											if not e or e == ENTITY_GRASS:
												if plant(ENTITY_TREE):
													PENDING_WOOD_RESERVE += y_tree
													mh_wat(0.3)
									move(mv1)
					if has_pi:
						if s5:
							if num_items(ITEM_CARROT) >= 1000:
								unlock(Unlocks.Speed)
								s5 = False
						if num_items(g0) >= v0:
							if gn == 1 or (gn == 2 and num_items(g1) >= v1) or (gn > 2 and lacking(u0) == None) or num_unlocked(u0) >= u0_lvl:
								trig = True
								break
						elif num_unlocked(u0) >= u0_lvl:
							trig = True
							break
					elif lp:
						if mh_done(gn, g0, v0, g1, v1, goal):
							return (nk, COMPANION_REQUESTS)
				if trig:
					break
				if lp:
					ks = ks_full
					if num_items(ITEM_POWER) < MIN_POWER_BEFORE_REFILL:
						return (0, COMPANION_REQUESTS)
					PENDING_WOOD_RESERVE = 0
					PENDING_CARROT_RESERVE = 0
				else:
					return (0, COMPANION_REQUESTS)
		adv = False
		while pi < len_pp:
			u0, u0_lvl = ACTIVE_UNLOCK_PLAN[pi]
			if num_unlocked(u0) >= u0_lvl:
				pi += 1
				adv = True
				continue
			if unlock(u0):
				pi += 1
				adv = True
				continue
			break
		if adv:
			if pi >= len_pp or get_world_size() != n:
				return (nk, COMPANION_REQUESTS)
			it0 = lacking(ACTIVE_UNLOCK_PLAN[pi][0])
			if it0 == ITEM_PUMPKIN and (num_unlocked(UNLOCK_PUMPKINS) == 1 or (num_unlocked(UNLOCK_PUMPKINS) == 4 or num_unlocked(UNLOCK_PUMPKINS) == 2) or (num_unlocked(UNLOCK_PUMPKINS) == 5 and m == 3)):
				u_pk = ACTIVE_UNLOCK_PLAN[pi][0]
				pk_amt = get_cost(u_pk)[ITEM_PUMPKIN]
				if not num_unlocked(UNLOCK_CACTUS) and num_unlocked(UNLOCK_PUMPKINS) >= 5:
					pk_amt += 20000
				pk_need = pk_amt - num_items(ITEM_PUMPKIN)
				per_pk = n * n * min(n, 6) * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)]
				r_pk = (pk_need + per_pk - 1) // per_pk
				if r_pk >= 2:
					pf_c = (r_pk * n * n * get_cost(ENTITY_PUMPKIN)[ITEM_CARROT] * PUMPKIN_CARROT_MULTIPLIER) // 1 + 16
					if n == 8 and num_unlocked(UNLOCK_PUMPKINS) == 2:
						pf_c -= 120
					elif n == 12 and num_unlocked(UNLOCK_PUMPKINS) == 5:
						pf_c = 4400
				else:
					pf_c = n * n * 2 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)]
				if num_items(ITEM_CARROT) < pf_c:
					pi = -1
					has_pi = False
					goal = {ITEM_CARROT: pf_c}
					gn = 1
					g0 = ITEM_CARROT
					v0 = pf_c
					pf_v = pf_c
					global CURRENT_ITEM_GOALS
					CURRENT_ITEM_GOALS = ({ITEM_CARROT: pf_c * 2}, {ITEM_CARROT: pf_c * 2}, goal)
					need_vars()
					PENDING_WOOD_RESERVE = 0
					PENDING_CARROT_RESERVE = 0
					hy_chk, chk1, chk1_c, wc_c, pk8_ok, pf_v_100, need_h, tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, nv6_pos = mh_upd(lp, gn, has_pi, g0, pf_v, n, fm, wc_off)
				else:
					return (nk, COMPANION_REQUESTS)
			elif it0 not in MIXED_FARM_ITEM_SET:
				return (nk, COMPANION_REQUESTS)
			if has_pi:
				global CURRENT_ITEM_GOALS
				CURRENT_ITEM_GOALS = set_need(ACTIVE_UNLOCK_PLAN, pi)
				goal = CURRENT_ITEM_GOALS[2]
				need_vars()
				set_yld()
				y_car = CROP_HARVEST_YIELDS[ENTITY_CARROT]
				y_tree = CROP_HARVEST_YIELDS[ENTITY_TREE]
				y_bush = CROP_HARVEST_YIELDS[ENTITY_BUSH]
				PENDING_WOOD_RESERVE = 0
				PENDING_CARROT_RESERVE = 0
				u0, u0_lvl = ACTIVE_UNLOCK_PLAN[pi]
				gn, g0, v0, g1, v1 = mh_goal(get_cost(u0))
				hy_chk, chk1, chk1_c, wc_c, pk8_ok, pf_v_100, need_h, tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, nv6_pos = mh_upd(lp, gn, has_pi, g0, pf_v, n, fm, wc_off)
		if nk:
			ks = ks_full[nk:]
		elif did_b:
			ks = ks_full
		elif lp:
			ks = ks_full
			if num_items(ITEM_POWER) < MIN_POWER_BEFORE_REFILL:
				return (0, COMPANION_REQUESTS)
			PENDING_WOOD_RESERVE = 0
			PENDING_CARROT_RESERVE = 0
		else:
			return (0, COMPANION_REQUESTS)
def need_vars():
	global GOAL_HAY_NOW
	global GOAL_HAY_LOOKAHEAD
	global GOAL_WOOD_NOW
	global GOAL_WOOD_LOOKAHEAD
	global GOAL_CARROT_NOW
	global GOAL_CARROT_LOOKAHEAD
	global HAS_TREES_UNLOCK
	global CARROT_SEED_WOOD_COST
	global CARROT_SEED_HAY_COST
	global CARROT_SEED_WOOD_COST_X15
	global CARROT_SEED_WOOD_COST_X25
	global CARROT_SEED_HAY_COST_X15
	global CARROT_SEED_HAY_COST_X25
	global NEEDS_ANY_HAY
	global NEEDS_ANY_WOOD
	global NEEDS_ANY_CARROTS
	global HAY_EARLY_STOP_LIMIT
	global WOOD_EARLY_STOP_LIMIT
	current_needs = CURRENT_ITEM_GOALS[0]
	lookahead_needs = CURRENT_ITEM_GOALS[1]
	GOAL_HAY_NOW = 0
	if ITEM_HAY in current_needs:
		GOAL_HAY_NOW = current_needs[ITEM_HAY]
	GOAL_HAY_LOOKAHEAD = 0
	if ITEM_HAY in lookahead_needs:
		GOAL_HAY_LOOKAHEAD = lookahead_needs[ITEM_HAY]
	GOAL_WOOD_NOW = 0
	if ITEM_WOOD in current_needs:
		GOAL_WOOD_NOW = current_needs[ITEM_WOOD]
	GOAL_WOOD_LOOKAHEAD = 0
	if ITEM_WOOD in lookahead_needs:
		GOAL_WOOD_LOOKAHEAD = lookahead_needs[ITEM_WOOD]
	GOAL_CARROT_NOW = 0
	if ITEM_CARROT in current_needs:
		GOAL_CARROT_NOW = current_needs[ITEM_CARROT]
	GOAL_CARROT_LOOKAHEAD = 0
	if ITEM_CARROT in lookahead_needs:
		GOAL_CARROT_LOOKAHEAD = lookahead_needs[ITEM_CARROT]
	carrot_seed_cost = get_cost(ENTITY_CARROT)
	HAS_TREES_UNLOCK = num_unlocked(UNLOCK_TREES) > 0
	CARROT_SEED_WOOD_COST = carrot_seed_cost[ITEM_WOOD]
	CARROT_SEED_HAY_COST = carrot_seed_cost[ITEM_HAY]
	CARROT_SEED_WOOD_COST_X15 = CARROT_SEED_WOOD_COST * 15
	CARROT_SEED_WOOD_COST_X25 = CARROT_SEED_WOOD_COST * 25
	CARROT_SEED_HAY_COST_X15 = CARROT_SEED_HAY_COST * 15
	CARROT_SEED_HAY_COST_X25 = CARROT_SEED_HAY_COST * 25
	NEEDS_ANY_HAY = GOAL_HAY_NOW or GOAL_HAY_LOOKAHEAD
	NEEDS_ANY_WOOD = GOAL_WOOD_NOW or GOAL_WOOD_LOOKAHEAD
	NEEDS_ANY_CARROTS = GOAL_CARROT_NOW or GOAL_CARROT_LOOKAHEAD
	HAY_EARLY_STOP_LIMIT = 0
	if GOAL_HAY_NOW >= 15000:
		HAY_EARLY_STOP_LIMIT = GOAL_HAY_NOW - 2000
	WOOD_EARLY_STOP_LIMIT = 0
	if GOAL_WOOD_NOW >= 50000:
		if GOAL_WOOD_NOW >= 100000:
			WOOD_EARLY_STOP_LIMIT = GOAL_WOOD_NOW - 26000
		elif GOAL_WOOD_LOOKAHEAD == GOAL_WOOD_NOW:
			if max_drones() <= 2:
				WOOD_EARLY_STOP_LIMIT = GOAL_WOOD_NOW - 28000
			else:
				WOOD_EARLY_STOP_LIMIT = GOAL_WOOD_NOW - 8000
TREE_COMPANION_YIELD = 0
BUSH_COMPANION_YIELD = 0
CARROT_COMPANION_YIELD = 0
def mz_ph1d(current_tile, treasure_tile, unopened_walls, base_parent_tree, opened_tiles, wall_dir_info):
	reached_treasure = False
	opened_dirs = []
	unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, unused_depth, current_passages = base_parent_tree[current_tile]
	for wall_dir in unopened_walls:
		if can_move(wall_dir):
			opposite_dir, tile_offset = wall_dir_info[wall_dir]
			neighbor_tile = current_tile + tile_offset
			unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, neighbor_walls, unused_depth, neighbor_passages = base_parent_tree[neighbor_tile]
			current_passages.append((opposite_dir, wall_dir, neighbor_tile, unopened_walls, neighbor_walls, neighbor_passages))
			neighbor_passages.append((wall_dir, opposite_dir, current_tile, neighbor_walls, unopened_walls, current_passages))
			opened_tiles.append(current_tile)
			opened_dirs.append(wall_dir)
			if opposite_dir in neighbor_walls:
				neighbor_walls.remove(opposite_dir)
			if neighbor_tile == treasure_tile:
				reached_treasure = True
				treasure_dir = wall_dir
	for wall_dir in opened_dirs:
		unopened_walls.remove(wall_dir)
	if reached_treasure:
		move(treasure_dir)
	return reached_treasure
def mz_w1d(cur, c, da, db, has_lms, lms, ea0, eb0):
	ea = ea0
	eb = eb0
	dif = da - db
	dif2 = dif
	if has_lms:
		best_d = da + db
		got_lm = False
		for d2 in lms:
			ea2 = d2[cur]
			eb2 = d2[c]
			u0, u1, u2, u3, u4, u5, u6, da2, u8 = ea2
			u0, u1, u2, u3, u4, u5, u6, db2, u8 = eb2
			dv = da2 + db2
			if dv < best_d:
				best_d = dv
				ea = ea2
				eb = eb2
				got_lm = True
		if got_lm:
			u0, u1, u2, u3, u4, u5, u6, da2, u8 = ea
			u0, u1, u2, u3, u4, u5, u6, db2, u8 = eb
			dif2 = da2 - db2
			if dif > 0:
				rem = best_d - dif
			else:
				rem = best_d + dif
			if rem >= 0:
				a = cur
				b = c
				ta = ea0
				loc_tb = eb0
				up = []
				upa = up.append
				down = None
				if dif > 0:
					for iter_idx in range(dif):
						ta, rm, fm, a, x, pa, pb, dd, u8 = ta
						upa(rm)
				elif dif:
					for iter_idx in range(-dif):
						loc_tb, rm, fm, b, x, pa, pb, dd, u8 = loc_tb
						down = (fm, down)
				if a == b:
					for d in up:
						move(d)
					while down:
						mv, down = down
						move(mv)
					return
				if rem >= 2:
					for iter_idx in range(rem // 2):
						ta, rm, fm, a, x, pa, pb, dd, u8 = ta
						upa(rm)
						loc_tb, rm, fm, b, x, pa, pb, dd, u8 = loc_tb
						down = (fm, down)
						if a == b:
							for d in up:
								move(d)
							while down:
								mv, down = down
								move(mv)
							return
	down = None
	a = cur
	b = c
	if dif2 > 0:
		for iter_idx in range(dif2):
			ea, rm, fm, a, x, pa, pb, dd, u8 = ea
			move(rm)
	elif dif2:
		for iter_idx in range(-dif2):
			eb, rm, fm, b, x, pa, pb, dd, u8 = eb
			down = (fm, down)
	while a != b:
		ea, rm, fm, a, x, pa, pb, dd, u8 = ea
		move(rm)
		eb, rm, fm, b, x, pa, pb, dd, u8 = eb
		down = (fm, down)
	while down:
		mv, down = down
		move(mv)
def mz_serve_1d(goal, per, cost, g0):
	global MAZE_CURRENT_TILE
	n = MAZE_SIZE
	pt = MAZE_PARENT_DIR
	lim = g0 + 300 * per
	cur = MAZE_CURRENT_TILE
	rem_s = max(1, (goal - num_items(ITEM_GOLD) + per - 1) // per)
	ea0 = pt[cur]
	u0, u1, u2, u3, u4, u5, u6, da, u8 = ea0
	lms = []
	has_lms = False
	rr_cnt = 0
	pm = {North: (South, n), East: (West, 1), South: (North, -n), West: (East, -1)}
	tot = rem_s - 1
	n1 = min(6, tot)
	ok_t = True
	for iter_idx in range(n1):
		t = measure()
		if not t:
			ok_t = False
			break
		tx, ty = t
		c = tx + ty * n
		eb0 = pt[c]
		u0, u1, u2, u3, u4, u5, u6, db, u8 = eb0
		down = None
		a = cur
		b = c
		ea = ea0
		eb = eb0
		dif = da - db
		if dif > 0:
			for iter_idx in range(dif):
				ea, rm, fm, a, x, pa, pb, dd, u8 = ea
				move(rm)
		elif dif:
			for iter_idx in range(-dif):
				eb, rm, fm, b, x, pa, pb, dd, u8 = eb
				down = (fm, down)
		while a != b:
			ea, rm, fm, a, x, pa, pb, dd, u8 = ea
			move(rm)
			eb, rm, fm, b, x, pa, pb, dd, u8 = eb
			down = (fm, down)
		while down:
			mv, down = down
			move(mv)
		cur = c
		da = db
		ea0 = eb0
		if use_item(ITEM_WEIRD_SUBSTANCE, cost):
			continue
		if mz_endh(lim, cost):
			MAZE_CURRENT_TILE = cur
			return 2
	rem2 = tot - n1
	np = min(rem2 // 2, 19)
	if ok_t:
		for iter_idx in range(np):
			t = measure()
			if not t:
				ok_t = False
				break
			tx, ty = t
			c = tx + ty * n
			eb0 = pt[c]
			u0, u1, u2, u3, u4, u5, u6, db, u8 = eb0
			use_g0 = False
			ea = ea0
			eb = eb0
			dif = da - db
			dif2 = dif
			if has_lms:
				best_d = da + db
				got_lm = False
				for d2 in lms:
					ea2 = d2[cur]
					eb2 = d2[c]
					u0, u1, u2, u3, u4, u5, u6, da2, u8 = ea2
					u0, u1, u2, u3, u4, u5, u6, db2, u8 = eb2
					dv = da2 + db2
					if dv < best_d:
						best_d = dv
						ea = ea2
						eb = eb2
						got_lm = True
				if got_lm:
					u0, u1, u2, u3, u4, u5, u6, da2, u8 = ea
					u0, u1, u2, u3, u4, u5, u6, db2, u8 = eb
					dif2 = da2 - db2
					if dif > 0:
						rem = best_d - dif
					else:
						rem = best_d + dif
					if rem >= 0:
						a = cur
						b = c
						ta = ea0
						loc_tb = eb0
						up = []
						upa = up.append
						down = None
						if dif > 0:
							for iter_idx in range(dif):
								upa(ta)
								ta, rm, fm, a, x, pa, pb, dd, u8 = ta
						elif dif:
							for iter_idx in range(-dif):
								down = (loc_tb, down)
								loc_tb, rm, fm, b, x, pa, pb, dd, u8 = loc_tb
						if a == b:
							use_g0 = True
						elif rem >= 2:
							for iter_idx in range(rem // 2):
								upa(ta)
								ta, rm, fm, a, x, pa, pb, dd, u8 = ta
								down = (loc_tb, down)
								loc_tb, rm, fm, b, x, pa, pb, dd, u8 = loc_tb
								if a == b:
									use_g0 = True
									break
			new_us = []
			go = True
			if use_g0:
				go = e_3_pcw(up, c, pt, new_us, pm)
			else:
				down = None
				a = cur
				b = c
				if dif2 > 0:
					go, ea, a = mz_1d_up(dif2, ea, c, pt, new_us, pm)
				elif dif2:
					for iter_idx in range(-dif2):
						down = (eb, down)
						eb, rm, fm, b, x, pa, pb, dd, u8 = eb
				if go:
					while a != b:
						ea, rm, fm, a, x, pa, pb, dd, u8 = ea
						move(rm)
						down = (eb, down)
						eb, rm2, fm2, b, x2, pa2, pb2, dd, u8 = eb
						for d0 in pa:
							if can_move(d0):
								if mz_ph1d(a, c, pa, pt, new_us, pm):
									go = False
									a = b
								break
			if go:
				while down:
					e, down = down
					e0, rm, mv, p0, cur, pa, pc, dd, u8 = e
					move(mv)
					for d0 in pc:
						if can_move(d0):
							if mz_ph1d(cur, c, pc, pt, new_us, pm):
								down = None
							break
			cur = c
			if new_us:
				for nu in new_us:
					if rr_cnt < 10:
						rr_cnt += 1
						u0, u1, u2, u3, u4, u5, rp0, u7, ac0 = pt[nu]
						rn = (None, North, North, nu, nu, rp0, rp0, 0, ac0)
						dp2 = {nu: rn}
						q = (rn, ac0, None)
						d1 = 1
						while q:
							nq = None
							while q:
								xn, ax, q = q
								u0, u1, u2, u3, xc, u5, u6, u7, u8 = xn
								for rd, fd, y, px, py, ay in ax:
									if y not in dp2:
										yn = (xn, rd, fd, xc, y, px, py, d1, ay)
										dp2[y] = yn
										nq = (yn, ay, nq)
							q = nq
							d1 += 1
						lms.append(dp2)
						has_lms = True
			da = db
			ea0 = eb0
			if not use_item(ITEM_WEIRD_SUBSTANCE, cost):
				if mz_endh(lim, cost):
					MAZE_CURRENT_TILE = cur
					return 2
			t = measure()
			if not t:
				ok_t = False
				break
			tx, ty = t
			c = tx + ty * n
			eb0 = pt[c]
			u0, u1, u2, u3, u4, u5, u6, db, u8 = eb0
			mz_w1d(cur, c, da, db, has_lms, lms, ea0, eb0)
			cur = c
			da = db
			ea0 = eb0
			if use_item(ITEM_WEIRD_SUBSTANCE, cost):
				continue
			if mz_endh(lim, cost):
				MAZE_CURRENT_TILE = cur
				return 2
	rem3 = tot - n1 - np * 2
	if ok_t and rem3 > 0:
		for iter_idx in range(rem3):
			t = measure()
			if not t:
				ok_t = False
				break
			tx, ty = t
			c = tx + ty * n
			eb0 = pt[c]
			u0, u1, u2, u3, u4, u5, u6, db, u8 = eb0
			mz_w1d(cur, c, da, db, has_lms, lms, ea0, eb0)
			cur = c
			da = db
			ea0 = eb0
			if use_item(ITEM_WEIRD_SUBSTANCE, cost):
				continue
			if mz_endh(lim, cost):
				MAZE_CURRENT_TILE = cur
				return 2
	if ok_t:
		t = measure()
		if t:
			tx, ty = t
			c = tx + ty * n
			eb0 = pt[c]
			u0, u1, u2, u3, u4, u5, u6, db, u8 = eb0
			mz_w1d(cur, c, da, db, has_lms, lms, ea0, eb0)
			if get_entity_type() == ENTITY_TREASURE:
				harvest()
			return 0
	MAZE_CURRENT_TILE = cur
	if num_items(ITEM_GOLD) >= goal:
		return 0
	return 1
def mz_endh(max_maze_gold, substance_cost):
	gold_before = num_items(ITEM_GOLD)
	if (gold_before >= max_maze_gold or num_items(ITEM_WEIRD_SUBSTANCE) < substance_cost) and can_harvest() and get_entity_type() == ENTITY_TREASURE:
		harvest()
		return num_items(ITEM_GOLD) > gold_before
	return False
def mz_hclr():
	current_entity = get_entity_type()
	if current_entity == ENTITY_HEDGE or current_entity == ENTITY_TREASURE:
		harvest()
def mz_open_dirs(x, cand, prb, tm, adj, ax):
	got = False
	keep = []
	for d in cand:
		if can_move(d):
			got = True
			k, df, bd = tm[d]
			y = x + df
			ax.append(y)
			if y in adj:
				adj[y].append(x)
				if y in prb:
					py = prb[y]
					if py:
						if bd in py:
							py.remove(bd)
			else:
				adj[y] = [x]
				if y not in MAZE_TILE_DEPTH:
					MAZE_TILE_DEPTH[y] = MAZE_TILE_DEPTH[x] + 1
					MAZE_PARENT_DIR[y] = (bd, d, x)
				if x in MAZE_SHORTEST_PATHS:
					px, rx, lx = MAZE_SHORTEST_PATHS[x]
					if lx < MAZE_RACE_DISTANCE:
						MAZE_SHORTEST_PATHS[y] = (px + [d], (bd, x, rx), lx + 1)
		else:
			keep.append(d)
	prb[x] = keep
	return got
def mz_try_cell(x, prb, tm, n, n1, nn_n):
	adj = MAZE_OPEN_NEIGHBORS
	ax = adj[x]
	px = x % n
	keep = []
	opened = None
	if x < nn_n:
		if (x + n) not in ax:
			if can_move(North):
				opened = [North]
			else:
				keep.append(North)
	if px < n1:
		if (x + 1) not in ax:
			if can_move(East):
				if opened:
					opened.append(East)
				else:
					opened = [East]
			else:
				keep.append(East)
	if x >= n:
		if (x - n) not in ax:
			if can_move(South):
				if opened:
					opened.append(South)
				else:
					opened = [South]
			else:
				keep.append(South)
	if px:
		if (x - 1) not in ax:
			if can_move(West):
				if opened:
					opened.append(West)
				else:
					opened = [West]
			else:
				keep.append(West)
	prb[x] = keep
	if opened:
		for d in opened:
			k, df, bd = tm[d]
			y = x + df
			ax.append(y)
			if y in adj:
				adj[y].append(x)
				if y in prb:
					py = prb[y]
					if py:
						if bd in py:
							py.remove(bd)
			else:
				adj[y] = [x]
				if y not in MAZE_TILE_DEPTH:
					MAZE_TILE_DEPTH[y] = MAZE_TILE_DEPTH[x] + 1
					MAZE_PARENT_DIR[y] = (bd, d, x)
				if x in MAZE_SHORTEST_PATHS:
					pxs, rx, lx = MAZE_SHORTEST_PATHS[x]
					if lx < MAZE_RACE_DISTANCE:
						MAZE_SHORTEST_PATHS[y] = (pxs + [d], (bd, x, rx), lx + 1)
		return True
	return False
def mz_relax_bfs(wk, paths, race, own_t, d2mv, fast_p=None, race_p=None):
	global MAZE_SHORTEST_PATHS
	global MAZE_HAS_SHORTCUT_WALL
	adj = MAZE_OPEN_NEIGHBORS
	own = MAZE_TILE_OWNER
	n = MAZE_SIZE
	rlim2 = race
	if not MAZE_MAP_IS_COMPLETE:
		if n != 8:
			rlim2 = 9999
	rlim = MAZE_RACE_DISTANCE
	has_fp = fast_p != None
	q = []
	qa = q.append
	for x2 in wk:
		if x2 in paths:
			px2, rx2, lx2 = paths[x2]
			lx1 = lx2 + 1
			lxm = lx2 - 1
			for y in adj[x2]:
				upd = False
				if y not in paths:
					if lx2 < rlim2:
						upd = True
				else:
					py0, ry0, ly = paths[y]
					if lx1 < ly:
						upd = True
					elif ly < lxm:
						u_d, rd, fd1 = d2mv[x2 - y]
						px2 = py0 + fd1
						rx2 = (rd, y, ry0)
						lx2 = ly + 1
						paths[x2] = (px2, rx2, lx2)
						lx1 = lx2 + 1
						lxm = ly
						if has_fp:
							if x2 in own:
								if lx2 <= 11:
									fast_p[(x2 % n, x2 // n)] = (x2, px2, rx2)
							elif lx2 <= rlim:
								race_p[(x2 % n, x2 // n)] = px2
						qa(x2)
				if upd:
					u_d, rd, fd1 = d2mv[y - x2]
					py = px2 + fd1
					ry = (rd, x2, rx2)
					paths[y] = (py, ry, lx1)
					if has_fp:
						if y in own:
							if lx2 < 11:
								fast_p[(y % n, y // n)] = (y, py, ry)
						elif lx2 < rlim:
							race_p[(y % n, y // n)] = py
					qa(y)
	pref = None
	mi = True
	if has_fp:
		for x2 in q:
			if mi:
				t3 = measure()
				if t3 in own_t:
					pref = t3
					break
			mi = not mi
			px, rx, lpx = paths[x2]
			L = lpx + 1
			for y in adj[x2]:
				if y in paths:
					p0, r0, loc_ly = paths[y]
					if L >= loc_ly:
						continue
				elif L > rlim2:
					continue
				u_d, rd, fd1 = d2mv[y - x2]
				py = px + fd1
				ry = (rd, x2, rx)
				paths[y] = (py, ry, L)
				if y in own:
					if L <= 11:
						fast_p[(y % n, y // n)] = (y, py, ry)
				elif L <= rlim:
					race_p[(y % n, y // n)] = py
				qa(y)
	else:
		for x2 in q:
			if mi:
				t3 = measure()
				if t3 in own_t:
					pref = t3
					break
			mi = not mi
			px, rx, lpx = paths[x2]
			L = lpx + 1
			for y in adj[x2]:
				if y in paths:
					p0, r0, loc_ly = paths[y]
					if L >= loc_ly:
						continue
				elif L > rlim2:
					continue
				u_d, rd, fd1 = d2mv[y - x2]
				paths[y] = (px + fd1, (rd, x2, rx), L)
				qa(y)
	MAZE_SHORTEST_PATHS = paths
	MAZE_HAS_SHORTCUT_WALL = True
	return pref
def mz_walk_home(cur, home, own_t, skip_t):
	pd_w = MAZE_PARENT_DIR
	dp_w = MAZE_TILE_DEPTH
	a_w = cur
	b_w = home
	dif = dp_w[a_w] - dp_w[b_w]
	dn_w = None
	if dif < 0:
		for iter_idx in range(-dif):
			r0, f0, pb = pd_w[b_w]
			dn_w = (f0, b_w, dn_w)
			b_w = pb
	elif dif > 0:
		for iter_idx in range(dif):
			r0, f0, a_w = pd_w[a_w]
			move(r0)
			t_w = measure()
			if t_w in own_t:
				return (a_w, t_w)
	while a_w != b_w:
		r0, f0, a_w = pd_w[a_w]
		move(r0)
		t_w = measure()
		if t_w in own_t:
			return (a_w, t_w)
		r0, f0, pb = pd_w[b_w]
		dn_w = (f0, b_w, dn_w)
		b_w = pb
	while dn_w:
		mv, a_w, dn_w = dn_w
		move(mv)
		t_w = measure()
		if t_w in own_t:
			return (a_w, t_w)
	return (a_w, None)
def mz_do_race(race_path_dirs, treasure_coords, substance_cost):
	race_aborted = False
	new_treasure_coords = None
	has_stepped = False
	g0 = num_items(ITEM_GOLD)
	target_treasure_set = {treasure_coords: 1}
	for step_dir in race_path_dirs:
		if has_stepped:
			if num_items(ITEM_GOLD) != g0:
				race_aborted = True
				new_treasure_coords = measure()
				break
			measured_treasure = measure()
			if measured_treasure not in target_treasure_set:
				race_aborted = True
				new_treasure_coords = measured_treasure
				break
		move(step_dir)
		has_stepped = True
	if not race_aborted:
		if num_items(ITEM_GOLD) != g0 or not can_harvest():
			return (True, measure(), False)
		return (False, None, use_item(ITEM_WEIRD_SUBSTANCE, substance_cost))
	return (True, new_treasure_coords, False)
def mz_try_harv(harvest_gold_threshold, gold_goal):
	if num_items(ITEM_GOLD) >= harvest_gold_threshold:
		if can_harvest() and get_entity_type() == ENTITY_TREASURE:
			harvest()
		if num_items(ITEM_GOLD) >= gold_goal:
			return 0
		return 1
	return 2
def mz_wait_md(watched_treasure_set, wait_deadline, should_buy_megafarm, current_tile):
	global MAZE_CURRENT_TILE
	if should_buy_megafarm:
		while measure() in watched_treasure_set and get_time() < wait_deadline and num_items(ITEM_GOLD) < MAZE_MIDRUN_BUY_GOLD:
			continue
		if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
			unlock(UNLOCK_MEGAFARM)
			MAZE_CURRENT_TILE = current_tile
			return True
	else:
		while measure() in watched_treasure_set and get_time() < wait_deadline and max_drones() <= MAZE_KNOWN_MAX_DRONES:
			continue
		if max_drones() > MAZE_KNOWN_MAX_DRONES:
			MAZE_CURRENT_TILE = current_tile
			return True
	return False
def mz_wh_prb(x, rp, nt, own_s, prb, tm, n, n1, nn_n):
	adj = MAZE_OPEN_NEIGHBORS
	wk = None
	if x in prb:
		pr = prb[x]
		for d in pr:
			if can_move(d):
				mz_open_dirs(x, pr, prb, tm, adj, adj[x])
				wk = [x]
				break
	elif mz_try_cell(x, prb, tm, n, n1, nn_n):
		wk = [x]
	while rp:
		rd, x, rp = rp
		move(rd)
		t2 = measure()
		if t2 in own_s:
			return (x, wk, True, t2)
		if x in prb:
			pr = prb[x]
			for d in pr:
				if can_move(d):
					mz_open_dirs(x, pr, prb, tm, adj, adj[x])
					if wk:
						wk.append(x)
					else:
						wk = [x]
					break
		elif mz_try_cell(x, prb, tm, n, n1, nn_n):
			if wk:
				wk.append(x)
			else:
				wk = [x]
	return (x, wk, False, None)
def mz_wh_ab(x, own_s, prb, tm, rp, n, n1, nn_n):
	adj = MAZE_OPEN_NEIGHBORS
	wk = None
	if x in prb:
		pr = prb[x]
		for d in pr:
			if can_move(d):
				mz_open_dirs(x, pr, prb, tm, adj, adj[x])
				wk = [x]
				break
	elif mz_try_cell(x, prb, tm, n, n1, nn_n):
		wk = [x]
	ow = None
	while rp:
		t2 = measure()
		if t2 in own_s:
			ow = t2
			break
		rd, x, rp = rp
		move(rd)
		if x in prb:
			pr = prb[x]
			for d in pr:
				if can_move(d):
					mz_open_dirs(x, pr, prb, tm, adj, adj[x])
					if wk == None:
						wk = [x]
					else:
						wk.append(x)
					break
		elif mz_try_cell(x, prb, tm, n, n1, nn_n):
			if wk == None:
				wk = [x]
			else:
				wk.append(x)
	return (x, wk, ow)
def mz_serve3(goal, per, cost, g0, park):
 # 0: done, 1: the maze's uses are spent, 2: I harvested the spent maze, 3: megafarm split
	if not park:
		return mz_serve_1d(goal, per, cost, g0)
	if MAZE_SIZE == 8:
		if MAZE_MAP_IS_COMPLETE:
			if not MAZE_KNOWN_MAX_DRONES:
				return e_3_c0g_w(goal, per, cost, g0)
	global MAZE_CURRENT_TILE
	global MAZE_PATHS_NEED_REBUILD
	global MAZE_SHORTEST_PATHS
	global MAZE_HAS_SHORTCUT_WALL
	global MAZE_WAITING_TILE
	n = MAZE_SIZE
	n1 = n - 1
	nn_n = n * n1
	dd = DIR_TILE_INDEX_OFFSET
	dirs = ALL_DIRECTIONS
	rdirs = OPPOSITE_DIRECTIONS
	bk = OPPOSITE_DIR_INDEX
	dmv = {n: North, 1: East, -n: South, -1: West}
	d2mv = {n: (North, South, [North]), 1: (East, West, [East]), -n: (South, North, [South]), -1: (West, East, [West])}
	tm = {North: (0, n, South), East: (1, 1, West), South: (2, -n, North), West: (3, -1, East)}
	up_e = MAZE_START_TIME + MAZE_EARLY_WINDOW_SECS
	up_35 = MAZE_START_TIME + 3.5
	up_75 = MAZE_START_TIME + 7.5
	own = MAZE_TILE_OWNER
	known = MAZE_TILE_DEPTH
	paths = MAZE_SHORTEST_PATHS
	home = MAZE_WAITING_TILE
	hx = home % n
	hy = home // n
	race = MAZE_RACE_DISTANCE
	prb = MAZE_WALLS_TO_CHECK
	lim = g0 + 300 * per
	gmin = goal
	if lim + 1 < gmin:
		gmin = lim + 1
	gmin4 = gmin - 4 * per
	cur = MAZE_CURRENT_TILE
	own_t = {}
	own_s = {None: -1}
	for ox_i in own:
		otk = (ox_i % n, ox_i // n)
		own_t[otk] = ox_i
		own_s[otk] = ox_i
	pref_t = None
	t = measure()
	if t == None or not (t in own_t):
		if cur != home:
			cur, pref_t = mz_walk_home(cur, home, own_s, None)
	last = -1
	seen = 0
	adopt = -1
	pend_wk = []
	lp_q = None
	lp_i = 0
	lp_p = None
	lp_race = race
	is_m4 = n == 16
	goal_h = goal - per
	goal_h4 = goal_h - 4 * per
	goal_h8 = goal_h - 8 * per
	g_now = num_items(ITEM_GOLD)
	sx0 = 99
	sx1 = -1
	sy0 = 99
	sy1 = -1
	if MAZE_GRID_COLS > 0:
		mex = MAZE_MY_DRONE_ID % MAZE_GRID_COLS
		mey = MAZE_MY_DRONE_ID // MAZE_GRID_COLS
		sx0 = (mex * n + MAZE_GRID_COLS - 1) // MAZE_GRID_COLS
		sx1 = ((mex + 1) * n - 1) // MAZE_GRID_COLS
		sy0 = (mey * n + MAZE_GRID_ROWS - 1) // MAZE_GRID_ROWS
		sy1 = ((mey + 1) * n - 1) // MAZE_GRID_ROWS
	fast_p = {(hx, hy): (home, [], None)}
	race_p = {}
	mwake = None
	lim_h4 = goal_h4
	if lim - 4 * per < lim_h4:
		lim_h4 = lim - 4 * per
	pno = None
	rbfs = race
	plim = 11
	can_med = len(own) >= 4
	g20 = goal - 20 * per
	chk_md = MAZE_KNOWN_MAX_DRONES > 0
	buy_md = chk_md and MAZE_MIDRUN_BUY_GOLD > 0 and MAZE_MY_DRONE_ID == 0
	sp_chk = False
	if not chk_md and n == 12 and max_drones() == 8 and len(own) >= 24:
		sp_chk = True
		sp_t = get_time() + 0.5 + max(0, 60 - len(own)) * 0.02
	med_cnt = 0
	med_st = 0
	if MAZE_HAS_SHORTCUT_WALL and n == 12 and len(own) >= 6:
		med_st = 1
	med_q = None
	med_best_v = home
	ap_p = {}
	while True:
		if chk_md:
			if buy_md:
				if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
					unlock(UNLOCK_MEGAFARM)
			if max_drones() > MAZE_KNOWN_MAX_DRONES:
				MAZE_CURRENT_TILE = cur
				return 3
		if pref_t:
			t = pref_t
			pref_t = None
		else:
			t = measure()
			if not t:
				MAZE_CURRENT_TILE = cur
				if num_items(ITEM_GOLD) >= goal:
					return 0
				return 1
  # ULTRA-FAST PATH: t is in my own territory!
		tx, ty = t
		c = tx + ty * n
		if c in own:
			while True:
				has_crp = False
				if cur == home:
					if c in paths:
						pk, crp, lpk = paths[c]
						has_crp = True
						if lpk <= plim:
							for d in pk:
								move(d)
							cur = c
						else:
							st0 = 3
							t1 = {t: 1}
							oab = False
							for d in pk:
								if not st0:
									st0 = 3
									loc_t2 = measure()
									if loc_t2 not in t1:
										oab = True
										oat = loc_t2
										break
								move(d)
								st0 -= 1
							if oab:
								cur = get_pos_x() + get_pos_y() * n
								if oat in own_t:
									pref_t = oat
								elif cur != home and cur in paths:
									loc_x = cur
									p0, rp, l0 = paths[cur]
									while rp:
										loc_t2 = measure()
										if loc_t2 in own_s:
											if loc_t2:
												pref_t = loc_t2
											break
										rd, loc_x, rp = rp
										move(rd)
									cur = loc_x
								break
							cur = c
					else:
						mz_walk(cur, c, 9999)
						cur = c
				else:
					need_w = True
					if ap_p:
						if c in ap_p:
							ap = ap_p[c]
							if cur in ap:
								need_w = False
								z = cur
								while z != c:
									loc_p = ap[z]
									move(dmv[loc_p - z])
									z = loc_p
								cur = c
						if need_w:
							if cur in ap_p:
								ap = ap_p[cur]
								if c in ap:
									need_w = False
									st = None
									z = c
									while z != cur:
										loc_p = ap[z]
										st = (dmv[z - loc_p], st)
										z = loc_p
									while st:
										mv, st = st
										move(mv)
									cur = c
					if need_w:
						if cur in paths and c in paths:
							p, rp_cur, lp = paths[cur]
							q, crp, lq = paths[c]
							has_crp = True
							j = 0
							if lp <= lq:
								for d in p:
									if d != q[j]:
										break
									j += 1
							else:
								for d in q:
									if d != p[j]:
										break
									j += 1
							if j:
								via_d = lp + lq - j - j
							else:
								via_d = lp + lq
							if via_d <= plim:
								if j < lp:
									rp = rp_cur
									if j:
										for iter_idx in range(lp - j):
											rd, nx, rp = rp
											move(rd)
									else:
										while rp:
											rd, nx, rp = rp
											move(rd)
								if j:
									for d in q[j:]:
										move(d)
								else:
									for d in q:
										move(d)
								cur = c
							else:
								oab = False
								st0 = 3
								t1 = {t: 1}
								rp = rp_cur
								for iter_idx in range(lp - j):
									if not st0:
										st0 = 3
										loc_t2 = measure()
										if loc_t2 not in t1:
											oab = True
											oat = loc_t2
											break
									rd, nx, rp = rp
									move(rd)
									st0 -= 1
								if not oab:
									for d in q[j:]:
										if not st0:
											st0 = 3
											loc_t2 = measure()
											if loc_t2 not in t1:
												oab = True
												oat = loc_t2
												break
										move(d)
										st0 -= 1
								if oab:
									cur = get_pos_x() + get_pos_y() * n
									if oat in own_t:
										pref_t = oat
									elif cur != home and cur in paths:
										loc_x = cur
										p0, rp, l0 = paths[cur]
										while rp:
											loc_t2 = measure()
											if loc_t2 in own_s:
												if loc_t2:
													pref_t = loc_t2
												break
											rd, loc_x, rp = rp
											move(rd)
										cur = loc_x
									break
								cur = c
						else:
							mz_walk(cur, c, 9999)
							cur = c
				if g_now >= goal_h8:
					hr = mz_try_harv(goal_h, goal)
					if hr < 2:
						if not hr:
							return 0
						break
				if use_item(ITEM_WEIRD_SUBSTANCE, cost):
					g_now += per
					pno = None
					last = -1
					if chk_md:
						if buy_md:
							if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
								unlock(UNLOCK_MEGAFARM)
								MAZE_CURRENT_TILE = cur
								return 3
						if max_drones() > MAZE_KNOWN_MAX_DRONES:
							MAZE_CURRENT_TILE = cur
							return 3
					nt = measure()
					if nt in own_t:
						cg = False
						if c in prb:
							cpr = prb[c]
							for cd in cpr:
								if can_move(cd):
									mz_open_dirs(c, cpr, prb, tm, MAZE_OPEN_NEIGHBORS, MAZE_OPEN_NEIGHBORS[c])
									cg = True
									break
						elif mz_try_cell(c, prb, tm, n, n1, nn_n):
							cg = True
						if cg:
							pend_wk.append(c)
							if not med_st and can_med:
								med_st = 1
							MAZE_HAS_SHORTCUT_WALL = True
						t = nt
						c = own_t[nt]
						continue
					if is_m4:
						if nt != None:
							if g_now < lim_h4:
								_cx, _cy = t
								cur, _gs_got, _gs_pt, med_st = mz_gs_post(cur, _cx, _cy, nt, cost, n, n1, nn_n, tm, prb, own_t, own_s, pend_wk, med_st, can_med, lim_h4)
								if _gs_got:
									g_now += per * _gs_got
									pno = None
									last = -1
								if _gs_pt:
									t = _gs_pt
									c = own_t[_gs_pt]
									continue
								if cur != c:
									break
				else:
					nt = -1
					if mz_endh(lim, cost):
						MAZE_CURRENT_TILE = cur
						return 2
				if not has_crp:
					if c in paths:
						p0, crp, l0 = paths[c]
						has_crp = True
				if has_crp:
					x, wk, brk, ow2 = mz_wh_prb(c, crp, nt, own_s, prb, tm, n, n1, nn_n)
					if wk:
						if not med_st and can_med:
							med_st = 1
						if brk or (measure() in own_t):
							pend_wk += wk
							MAZE_HAS_SHORTCUT_WALL = True
						else:
							pr = mz_relax_bfs(wk, paths, rbfs, own_t, d2mv, fast_p, race_p)
							mwake = None
							if pr:
								pend_wk += wk
								pref_t = pr
					cur = x
					if ow2:
						if not chk_md:
							t = ow2
							c = own_t[ow2]
							continue
						pref_t = ow2
				else:
					cur, loc_p = mz_walk_home(cur, home, own_s, nt)
					if loc_p != None:
						pref_t = loc_p
				break
			continue
  # NON-OWN TREASURE PATH
		go_for = False
		adj_k = -1
		did_f = False
		did_r = False
		cfr = False
		if c != last:
			last = c
			old_pno = pno
			pno = t
			g_now = num_items(ITEM_GOLD)
			if g_now >= gmin:
				if g_now >= goal:
					return 0
				if g_now > lim:
					MAZE_CURRENT_TILE = cur
					return 1
			seen = get_time()
			df = c - cur
			if df in dmv:
				if df == n:
					if can_move(North):
						adj_k = 0
						go_for = True
				elif df == -n:
					if can_move(South):
						adj_k = 2
						go_for = True
				elif df == 1:
					if tx > 0 and can_move(East):
						adj_k = 1
						go_for = True
				elif df == -1:
					if tx < n1 and can_move(West):
						adj_k = 3
						go_for = True
			if not go_for:
				if MAZE_PATHS_NEED_REBUILD:
					adj = MAZE_OPEN_NEIGHBORS
					if lp_q == None:
						lp_race = rbfs
						if not MAZE_MAP_IS_COMPLETE:
							lp_race = 999
						lp_p = {home: ([], None, 0)}
						lp_fp = {(hx, hy): (home, [], None)}
						lp_rp = {}
						lp_q = [home]
						lp_i = 0
					intr_p = False
					if lp_i > 0:
						lp_q = lp_q[lp_i:]
						lp_i = 0
					lmi = True
					for x in lp_q:
						if lmi:
							t3 = measure()
							if t3 in own_t:
								pref_t = t3
								intr_p = True
								break
						lmi = not lmi
						lp_i += 1
						px, rx, lpx = lp_p[x]
						axl = adj[x]
						if x in own:
							if x not in prb:
								if len(axl) == 4:
									prb[x] = ()
								else:
									pr0 = []
									px0 = x % n
									if x < nn_n:
										if (x + n) not in axl:
											pr0.append(North)
									if px0 < n1:
										if (x + 1) not in axl:
											pr0.append(East)
									if x >= n:
										if (x - n) not in axl:
											pr0.append(South)
									if px0:
										if (x - 1) not in axl:
											pr0.append(West)
									if pr0:
										prb[x] = pr0
									else:
										prb[x] = ()
								lmi = True
						elif lpx >= lp_race:
							continue
						lpx1 = lpx + 1
						for y in axl:
							if y not in lp_p:
								u_d, rd, fd1 = d2mv[y - x]
								py = px + fd1
								ry = (rd, x, rx)
								lp_p[y] = (py, ry, lpx1)
								if y in own:
									if lpx < 11:
										lp_fp[(y % n, y // n)] = (y, py, ry)
								elif lpx < race:
									lp_rp[(y % n, y // n)] = py
								lp_q.append(y)
					if intr_p:
						continue
					MAZE_PATHS_NEED_REBUILD = False
					MAZE_SHORTEST_PATHS = lp_p
					paths = lp_p
					fast_p = lp_fp
					race_p = lp_rp
					mwake = None
					lp_q = None
				if pend_wk:
					pr = mz_relax_bfs(pend_wk, paths, rbfs, own_t, d2mv, fast_p, race_p)
					mwake = None
					if pr != None:
						pref_t = pr
						continue
					pend_wk = []
				if cur == home:
					if c in paths:
						p0, r0, loc_lp = paths[c]
						if loc_lp <= race:
							go_for = True
				if not go_for:
					if is_m4:
						if cur == home:
							_dx = tx - hx
							if _dx < 0:
								_dx = -_dx
							if _dx <= 4:
								_dy = ty - hy
								if _dy < 0:
									_dy = -_dy
								_dm = _dx + _dy
								if _dm <= 4:
									if _dm > 1:
										if g_now < lim_h4:
											cur, _gs_got, _gs_wk, _gs_pt, _gs_mv = mz_greedy_sprint(cur, hx, hy, c, tx, ty, t, cost, n, n1, nn_n, tm, prb, own_t, own_s, lim_h4)
											if _gs_wk:
												if not med_st:
													if can_med:
														med_st = 1
												if _gs_pt or (measure() in own_t):
													pend_wk += _gs_wk
													MAZE_HAS_SHORTCUT_WALL = True
												else:
													_pr = mz_relax_bfs(_gs_wk, paths, rbfs, own_t, d2mv, fast_p, race_p)
													mwake = None
													if _pr:
														pend_wk += _gs_wk
														_gs_pt = _pr
											if _gs_got:
												g_now += per * _gs_got
												pno = None
												last = -1
											if _gs_pt:
												pref_t = _gs_pt
												continue
											if _gs_mv:
												continue
					if cur == home:
						if not MAZE_PATHS_NEED_REBUILD:
							if not pend_wk:
								hgot = False
								if home in prb:
									hpr = prb[home]
									for hd in hpr:
										if can_move(hd):
											mz_open_dirs(home, hpr, prb, tm, MAZE_OPEN_NEIGHBORS, MAZE_OPEN_NEIGHBORS[home])
											hgot = True
											break
								elif mz_try_cell(home, prb, tm, n, n1, nn_n):
									hgot = True
								if hgot:
									if not med_st and can_med:
										med_st = 1
									pr = mz_relax_bfs([home], paths, race, own_t, d2mv, fast_p, race_p)
									mwake = None
									if pr != None:
										pend_wk.append(home)
										pref_t = pr
										continue
					if sp_chk:
						if num_drones() >= 8:
							sp_chk = False
						elif get_time() >= sp_t:
							MAZE_CURRENT_TILE = cur
							return 4
					if med_st:
						if cur == home:
							if med_st < 2:
								if g_now >= g20:
									med_st = 0
							if med_st == 1:
								ad = MAZE_OPEN_NEIGHBORS
								med_home_s = 0
								ok_h = True
								mc_hi = []
								med_cands = []
								mc2 = []
								for v in own:
									if v in paths:
										p0, r0, lv = paths[v]
										med_home_s += lv
										if v != home:
											dv = len(ad[v])
											if dv >= 3:
												if lv <= 2:
													mc_hi.append(v)
												else:
													med_cands.append(v)
											elif not mc_hi:
												if not med_cands:
													if dv == 2:
														mc2.append(v)
									else:
										ok_h = False
										break
								if ok_h:
									if mc_hi:
										med_cands = mc_hi + med_cands
									elif not med_cands:
										med_cands = mc2
									min_g = len(own) // 10
									if min_g < 1:
										min_g = 1
									med_ci = 0
									med_q = None
									med_best_v = home
									med_best_s = med_home_s - min_g + 1
									med_st = 2
								else:
									med_st = 0
							if med_st == 2:
								ad = MAZE_OPEN_NEIGHBORS
								intr = False
								med_chg = False
								own_m1 = len(own) - 1
								mc_n = len(med_cands)
								t1 = {t: 1}
								m_cont = MAZE_MAP_IS_COMPLETE and not chk_md and not sp_chk
								if m_cont:
									if not mwake:
										mwake = {None: 1}
										for wk0 in own_t:
											mwake[wk0] = 1
										for wk0 in race_p:
											mwake[wk0] = 1
								while med_ci < mc_n:
									pruned = False
									if not med_q:
										med_v0 = med_cands[med_ci]
										med_lb = own_m1
										med_rem = own_m1
										med_par = {med_v0: -1}
										if med_lb >= med_best_s:
											pruned = True
										else:
											med_q = None
											for loc_y in ad[med_v0]:
												med_par[loc_y] = med_v0
												med_q = (loc_y, med_q)
												if loc_y in own:
													med_rem -= 1
											if med_rem:
												med_lb += med_rem
												if med_lb >= med_best_s:
													pruned = True
											else:
												med_q = None
											med_nq2 = None
									if not pruned:
										if m_cont:
											while med_q:
												while med_q:
													loc_t3 = measure()
													if loc_t3 in mwake:
														pref_t = loc_t3
														intr = True
														break
													loc_x, med_q = med_q
													for loc_y in ad[loc_x]:
														if loc_y not in med_par:
															med_par[loc_y] = loc_x
															med_nq2 = (loc_y, med_nq2)
															if loc_y in own:
																med_rem -= 1
																if not med_rem:
																	med_q = None
																	break
												if intr:
													break
												if not med_rem:
													break
												med_lb += med_rem
												if med_lb >= med_best_s:
													pruned = True
													break
												med_q = med_nq2
												med_nq2 = None
										else:
											while med_q:
												while med_q:
													loc_t3 = measure()
													if loc_t3 not in t1:
														pref_t = loc_t3
														intr = True
														break
													loc_x, med_q = med_q
													for loc_y in ad[loc_x]:
														if loc_y not in med_par:
															med_par[loc_y] = loc_x
															med_nq2 = (loc_y, med_nq2)
															if loc_y in own:
																med_rem -= 1
																if not med_rem:
																	med_q = None
																	break
												if intr:
													break
												if not med_rem:
													break
												med_lb += med_rem
												if med_lb >= med_best_s:
													pruned = True
													break
												med_q = med_nq2
												med_nq2 = None
										if intr:
											break
									ap_p[med_v0] = med_par
									if not pruned:
										if not med_rem:
											if med_lb < med_best_s:
												med_best_s = med_lb
												med_best_v = med_v0
									med_q = None
									med_ci += 1
								if intr:
									if m_cont:
										t = pref_t
										pref_t = None
										cfr = True
										go_for = True
									else:
										continue
								else:
									if med_best_v != home and med_best_v in paths:
										med_np = {med_best_v: ([], None, 0)}
										med_fp = {(med_best_v % n, med_best_v // n): (med_best_v, [], None)}
										med_rp = {}
										med_nq = (med_best_v, [], None, None)
										med_nq2 = None
										med_ni = 0
										med_st = 3
									else:
										med_st = 0
									if m_cont:
										loc_t3 = measure()
										if loc_t3 not in t1:
											pref_t = loc_t3
											continue
							if med_st == 3:
								ad = MAZE_OPEN_NEIGHBORS
								mr = rbfs
								if not MAZE_MAP_IS_COMPLETE:
									mr = 999
								intr = False
								t1 = {t: 1}
								m_cont = MAZE_MAP_IS_COMPLETE and not chk_md and not sp_chk
								if m_cont:
									if not mwake:
										mwake = {None: 1}
										for wk0 in own_t:
											mwake[wk0] = 1
										for wk0 in race_p:
											mwake[wk0] = 1
								while med_nq:
									lpx1 = med_ni + 1
									past_mr = med_ni >= mr
									do_fp = med_ni < 11
									do_rp = med_ni < race
									mchk = t1
									while med_nq:
										loc_t3 = measure()
										if m_cont:
											if loc_t3 in mwake:
												pref_t = loc_t3
												intr = True
												break
										elif loc_t3 not in mchk:
											pref_t = loc_t3
											intr = True
											break
										loc_x, loc_px, loc_rx, med_nq = med_nq
										if past_mr:
											if loc_x not in own:
												continue
										for loc_y in ad[loc_x]:
											if loc_y not in med_np:
												u_d, rd, fd1 = d2mv[loc_y - loc_x]
												py = loc_px + fd1
												ry = (rd, loc_x, loc_rx)
												med_np[loc_y] = (py, ry, lpx1)
												if loc_y in own:
													if do_fp:
														med_fp[(loc_y % n, loc_y // n)] = (loc_y, py, ry)
												elif do_rp:
													med_rp[(loc_y % n, loc_y // n)] = py
												med_nq2 = (loc_y, py, ry, med_nq2)
									if intr:
										break
									med_nq = med_nq2
									med_nq2 = None
									med_ni = lpx1
								if intr:
									if m_cont:
										t = pref_t
										pref_t = None
										cfr = True
										go_for = True
									else:
										continue
								else:
									med_st = 4
									if m_cont:
										loc_t3 = measure()
										if loc_t3 not in t1:
											pref_t = loc_t3
											continue
							if med_st == 4:
								if med_best_v in paths and measure() == t:
									wp, wr0, wl0 = paths[med_best_v]
									ab = False
									for d in wp:
										move(d)
										loc_t2 = measure()
										if loc_t2 == None or loc_t2 in own_t:
											if loc_t2 in own_t:
												pref_t = loc_t2
											ab = True
											break
										if chk_md and max_drones() > MAZE_KNOWN_MAX_DRONES:
											ab = True
											break
									if ab:
										cur = get_pos_x() + get_pos_y() * n
									else:
										cur = med_best_v
									home = med_best_v
									hx = home % n
									hy = home // n
									MAZE_WAITING_TILE = home
									paths = med_np
									MAZE_SHORTEST_PATHS = paths
									fast_p = med_fp
									race_p = med_rp
									mwake = None
									med_st = 0
									med_cnt += 1
									if med_cnt >= 12:
										can_med = False
									continue
								elif not (med_best_v in paths):
									med_st = 0
		if not go_for:
			if MAZE_MAP_IS_COMPLETE:
				lt_p = t
				lt1 = {lt_p: 1}
				if chk_md:
					t = measure()
					if buy_md:
						while num_items(ITEM_GOLD) < MAZE_MIDRUN_BUY_GOLD:
							if t not in lt1:
								break
							t = measure()
							if t not in lt1:
								break
							t = measure()
						if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
							unlock(UNLOCK_MEGAFARM)
							MAZE_CURRENT_TILE = cur
							return 3
					else:
						while max_drones() <= MAZE_KNOWN_MAX_DRONES:
							if t not in lt1:
								break
							t = measure()
							if t not in lt1:
								break
							t = measure()
						if max_drones() > MAZE_KNOWN_MAX_DRONES:
							MAZE_CURRENT_TILE = cur
							return 3
					if cur == home:
						cfr = True
					else:
						pref_t = t
						continue
				elif cur == home:
					can_stay = False
					if not sp_chk:
						if not MAZE_PATHS_NEED_REBUILD:
							if not pend_wk:
								if not med_st:
									if home in prb:
										hp0 = prb[home]
										all_fp = len(fast_p) == len(own)
										can_stay = True
					t = measure()
					while True:
						while t in lt1:
							t = measure()
						if t in fast_p:
							c, fpk, frp = fast_p[t]
							for d in fpk:
								move(d)
							if g_now >= goal_h4:
								hr = mz_try_harv(goal_h, goal)
								if hr < 2:
									cur = c
									if not hr:
										return 0
									break
							fok = use_item(ITEM_WEIRD_SUBSTANCE, cost)
							did_f = True
							break
						if t in race_p:
							if g_now < lim_h4:
								rab, rat, rok = mz_do_race(race_p[t], t, cost)
								did_r = True
								break
						if can_stay:
							if t:
								if all_fp or t not in own_t:
									g_now += per
									if g_now < gmin4:
										stay = True
										for d0 in hp0:
											if can_move(d0):
												stay = False
												break
										if stay:
											lt1 = {t: 1}
											t = measure()
											continue
						pref_t = t
						break
					if not did_f:
						if not did_r:
							continue
				else:
					t = measure()
					while t in lt1:
						t = measure()
					pref_t = t
					continue
			elif c in known:
				deadline = seen + MAZE_RESCUE_WAIT_SECS
				is_early = seen < up_e
				is_w2 = False
				if cur == home and c in paths:
					p0, r0, lp2 = paths[c]
					if lp2 <= race + 7:
						wd0 = 0.18
						if is_m4:
							wd0 = 0.16
						elif chk_md:
							wd0 = 0.28
						w2d = seen + wd0 + 0.03 * (lp2 - race)
						if w2d < deadline:
							deadline = w2d
							is_w2 = True
				if is_early:
					deadline = seen + MAZE_EARLY_RESCUE_SECS
				elif is_m4 and not is_w2:
					if c in paths:
						p0, r0, rd = paths[c]
					else:
						rd = abs(cur % n - tx) + abs(cur // n - ty)
					if rd > 12:
						rd = 12
					deadline = seen + 0.55 + 0.04 * rd
				lt_p = t
				lt1 = {lt_p: 1}
				if chk_md:
					if mz_wait_md(lt1, deadline, buy_md, cur):
						return 3
					go_for = measure() in lt1
					if go_for and not is_w2 and MAZE_ADOPT_NEIGHBOR_STEPS > 0 and not is_early and (not is_m4 or seen >= up_75) and c in MAZE_OPEN_NEIGHBORS:
						adopt = c
				elif cur == home:
					chg = False
					t = measure()
					while True:
						if t not in lt1:
							chg = True
							break
						t = measure()
						if t not in lt1:
							chg = True
							break
						if get_time() >= deadline:
							break
						t = measure()
					if chg:
						cfr = True
					else:
						go_for = True
						if not is_w2 and MAZE_ADOPT_NEIGHBOR_STEPS > 0 and not is_early and (not is_m4 or seen >= up_75) and c in MAZE_OPEN_NEIGHBORS:
							adopt = c
				else:
					while measure() in lt1 and get_time() < deadline:
						continue
					go_for = measure() in lt1
					if go_for and not is_w2 and MAZE_ADOPT_NEIGHBOR_STEPS > 0 and not is_early and (not is_m4 or seen >= up_75) and c in MAZE_OPEN_NEIGHBORS:
						adopt = c
			else:
				do_lost = False
				in_sec = False
				if MAZE_LOST_WAIT_SECS > 0:
					if sx0 <= tx <= sx1:
						if sy0 <= ty <= sy1:
							in_sec = True
							do_lost = True
					if not do_lost:
						if is_m4:
							if seen >= up_35:
								if (c + n) in known:
									do_lost = True
								elif (c - n) in known:
									do_lost = True
								elif tx < n1:
									if (c + 1) in known:
										do_lost = True
								if not do_lost:
									if tx:
										if (c - 1) in known:
											do_lost = True
				if do_lost:
					lw = MAZE_LOST_WAIT_SECS
					if is_m4 and seen >= up_35:
						if in_sec:
							lw = 0.65
						else:
							lw = 1.1
					deadline = seen + lw
					lt_p = t
					lt1 = {lt_p: 1}
					lgo = False
					if chk_md:
						if mz_wait_md(lt1, deadline, buy_md, cur):
							return 3
						lgo = measure() in lt1
					elif cur == home:
						chg = False
						t = measure()
						while True:
							if t not in lt1:
								chg = True
								break
							t = measure()
							if t not in lt1:
								chg = True
								break
							if get_time() >= deadline:
								break
							t = measure()
						if chg:
							cfr = True
						else:
							lgo = True
					else:
						while measure() in lt1 and get_time() < deadline:
							continue
						lgo = measure() in lt1
					if lgo:
						pre = None
						used_w = False
						bv = cur
						if is_m4:
							bd = abs(cur % n - tx) + abs(cur // n - ty)
							for kv in known:
								kd = abs(kv % n - tx) + abs(kv // n - ty)
								if kd < bd:
									bd = kd
									bv = kv
									if bd == 1:
										break
							if bv != cur:
								if cur == home and bv in paths:
									pre = None
									rp_m = {North: South, East: West, South: North, West: East}
									pbv, rbv, lbv = paths[bv]
									for pk in pbv:
										if measure() not in lt1:
											break
										move(pk)
										pre = (rp_m[pk], pre)
								else:
									mz_walk(cur, bv, 9999)
									used_w = True
						x = get_pos_x() + get_pos_y() * n
						p = mz_seek(c, True)
						if get_pos_x() + get_pos_y() * n == c:
							use_item(ITEM_WEIRD_SUBSTANCE, cost)
							if x in known:
								pd = MAZE_PARENT_DIR
								adj = MAZE_OPEN_NEIGHBORS
								if not (x in adj):
									adj[x] = []
								for k in p:
									y = x + dd[k]
									if not (y in known):
										pd[y] = (rdirs[k], dirs[k], x)
										known[y] = known[x] + 1
									if not (y in adj):
										adj[y] = []
									if y not in adj[x]:
										adj[x].append(y)
										adj[y].append(x)
									own[y] = True
									otk = (y % n, y // n)
									own_t[otk] = y
									own_s[otk] = y
									if x in paths:
										px0, rx0, lx0 = paths[x]
										lx1 = lx0 + 1
										su = y not in paths
										if not su:
											p0, r0, ly0 = paths[y]
											su = lx1 < ly0
										if su:
											paths[y] = (px0 + [dirs[k]], (rdirs[k], x, rx0), lx1)
									x = y
								st2 = []
								todo = [[]]
								for k in range(4):
									if can_move(dirs[k]) and not ((x + dd[k]) in known):
										todo[0].append(k)
								left = MAZE_MAX_REPAIR_STEPS
								while len(todo) > 0:
									if len(todo[-1]) > 0 and left > 0:
										k = todo[-1].pop()
										y = x + dd[k]
										if y in known or not move(dirs[k]):
											continue
										left -= 1
										pd[y] = (rdirs[k], dirs[k], x)
										known[y] = known[x] + 1
										adj[x].append(y)
										adj[y] = [x]
										own[y] = True
										otk = (y % n, y // n)
										own_t[otk] = y
										own_s[otk] = y
										if x in paths:
											px0, rx0, lx0 = paths[x]
											paths[y] = (px0 + [dirs[k]], (rdirs[k], x, rx0), lx0 + 1)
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
								MAZE_PATHS_NEED_REBUILD = True
								lp_q = None
								race_p = {}
								mwake = None
								if not med_st and can_med:
									med_st = 1
						for loc_k in p[::-1]:
							move(rdirs[loc_k])
						if is_m4:
							if pre != None:
								while pre:
									mv, pre = pre
									move(mv)
							elif used_w:
								mz_walk(bv, cur, 9999)
				else:
					lt_p = t
					lt1 = {lt_p: 1}
					if chk_md:
						if buy_md:
							while measure() in lt1 and num_items(ITEM_GOLD) < MAZE_MIDRUN_BUY_GOLD:
								continue
						else:
							while measure() in lt1 and max_drones() <= MAZE_KNOWN_MAX_DRONES:
								continue
						continue
					elif cur == home:
						t = measure()
						while t in lt1:
							t = measure()
						if t in fast_p:
							c, fpk, frp = fast_p[t]
							for d in fpk:
								move(d)
							if g_now >= goal_h4:
								hr = mz_try_harv(goal_h, goal)
								if hr < 2:
									cur = c
									if not hr:
										return 0
									continue
							fok = use_item(ITEM_WEIRD_SUBSTANCE, cost)
							did_f = True
						elif t in race_p:
							if g_now < lim_h4:
								rab, rat, rok = mz_do_race(race_p[t], t, cost)
								did_r = True
							else:
								pref_t = t
								continue
						else:
							pref_t = t
							continue
					else:
						t = measure()
						while t in lt1:
							t = measure()
						pref_t = t
						continue
		if cfr:
			if t in fast_p:
				c, fpk, frp = fast_p[t]
				for d in fpk:
					move(d)
				if g_now >= goal_h4:
					hr = mz_try_harv(goal_h, goal)
					if hr < 2:
						cur = c
						if not hr:
							return 0
						continue
				fok = use_item(ITEM_WEIRD_SUBSTANCE, cost)
				did_f = True
			elif t in race_p:
				if g_now < lim_h4:
					rab, rat, rok = mz_do_race(race_p[t], t, cost)
					did_r = True
				else:
					pref_t = t
					continue
			else:
				pref_t = t
				continue
		if did_f:
			cur = c
			if fok:
				g_now += per
				pno = None
				last = -1
				if chk_md:
					if buy_md and num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
						unlock(UNLOCK_MEGAFARM)
						MAZE_CURRENT_TILE = cur
						return 3
					if max_drones() > MAZE_KNOWN_MAX_DRONES:
						MAZE_CURRENT_TILE = cur
						return 3
				nt = measure()
				if nt in own_t:
					pref_t = nt
					continue
				if is_m4:
					if nt != None:
						if g_now < lim_h4:
							_cx, _cy = t
							cur, _gs_got, _gs_pt, med_st = mz_gs_post(cur, _cx, _cy, nt, cost, n, n1, nn_n, tm, prb, own_t, own_s, pend_wk, med_st, can_med, lim_h4)
							if _gs_got:
								g_now += per * _gs_got
								pno = None
								last = -1
							if _gs_pt:
								pref_t = _gs_pt
								continue
							if cur != c:
								continue
			else:
				nt = -1
				if mz_endh(lim, cost):
					MAZE_CURRENT_TILE = cur
					return 2
			x, wk, brk, ow2 = mz_wh_prb(c, frp, nt, own_s, prb, tm, n, n1, nn_n)
			if ow2:
				pref_t = ow2
			if wk:
				if not med_st and can_med:
					med_st = 1
				if brk or (measure() in own_t):
					pend_wk += wk
					MAZE_HAS_SHORTCUT_WALL = True
				else:
					pr = mz_relax_bfs(wk, paths, rbfs, own_t, d2mv, fast_p, race_p)
					mwake = None
					if pr:
						pend_wk += wk
						pref_t = pr
			cur = x
			continue
		if did_r:
			cur = get_pos_x() + get_pos_y() * n
			if not rab:
				if rok:
					g_now += per
					pno = None
					last = -1
					rnt = measure()
					if rnt in own_t:
						pref_t = rnt
						continue
					if is_m4:
						if rnt != None:
							if g_now < lim_h4:
								_cx, _cy = t
								cur, _gs_got, _gs_pt, med_st = mz_gs_post(cur, _cx, _cy, rnt, cost, n, n1, nn_n, tm, prb, own_t, own_s, pend_wk, med_st, can_med, lim_h4)
								if _gs_got:
									g_now += per * _gs_got
									pno = None
									last = -1
								if _gs_pt:
									pref_t = _gs_pt
									continue
								rnt = measure()
					rat = rnt
			if rat in own_t:
				pref_t = rat
			elif cur != home and cur in paths:
				p0, rrp, l0 = paths[cur]
				cur, rwk, ow0 = mz_wh_ab(cur, own_s, prb, tm, rrp, n, n1, nn_n)
				if ow0:
					pref_t = ow0
				if rwk:
					if not med_st and can_med:
						med_st = 1
					pend_wk += rwk
					MAZE_HAS_SHORTCUT_WALL = True
			continue
		if go_for:
			wh_r = None
			has_wh = False
			aborted = False
			abt_t = None
			if adj_k >= 0:
				move(dirs[adj_k])
				adj = MAZE_OPEN_NEIGHBORS
				if not (c in known):
					known[c] = known[cur] + 1
					MAZE_PARENT_DIR[c] = (rdirs[adj_k], dirs[adj_k], cur)
				if cur in adj and c not in adj[cur]:
					adj[cur].append(c)
					if c in adj:
						adj[c].append(cur)
					else:
						adj[c] = [cur]
					if cur in paths and not (c in paths):
						pc0, rc0, lc0 = paths[cur]
						if lc0 < race:
							paths[c] = (pc0 + [dirs[adj_k]], (rdirs[adj_k], cur, rc0), lc0 + 1)
				prev_cur = cur
				cur = c
			elif cur == home and c in paths:
				gms = False
				g0_r = g_now
				t1 = {t: 1}
				pc1, rc1, lc1 = paths[c]
				for d in pc1:
					if gms:
						if num_items(ITEM_GOLD) != g0_r:
							aborted = True
							abt_t = measure()
							break
						t2 = measure()
						if t2 not in t1:
							aborted = True
							abt_t = t2
							break
					move(d)
					gms = True
				if aborted:
					cur = get_pos_x() + get_pos_y() * n
				else:
					cur = c
			else:
				mz_walk(cur, c, 9999)
				cur = c
			if aborted:
				if abt_t in own_t:
					pref_t = abt_t
				elif cur != home and cur in paths:
					p0, rrp, l0 = paths[cur]
					cur, wk, ow0 = mz_wh_ab(cur, own_s, prb, tm, rrp, n, n1, nn_n)
					if ow0:
						pref_t = ow0
					if wk:
						if not med_st and can_med:
							med_st = 1
						pend_wk += wk
						MAZE_HAS_SHORTCUT_WALL = True
				continue
			if g_now >= goal_h8:
				hr = mz_try_harv(goal_h, goal)
				if hr < 2:
					if not hr:
						return 0
					continue
			if can_harvest():
				ok = use_item(ITEM_WEIRD_SUBSTANCE, cost)
			else:
				ok = False
			if ok:
				g_now += per
				pno = None
				last = -1
			if ok and adopt >= 0:
				mz_adopt(adopt)
				can_med = len(own) >= 4 and med_cnt < 12
				MAZE_PATHS_NEED_REBUILD = True
				lp_q = None
				race_p = {}
				mwake = None
				if not med_st and can_med:
					med_st = 1
				for ox_i in own:
					ot_k = (ox_i % n, ox_i // n)
					if not (ot_k in own_t):
						own_t[ot_k] = ox_i
						own_s[ot_k] = ox_i
				adopt = -1
			if not ok:
				if mz_endh(lim, cost):
					MAZE_CURRENT_TILE = cur
					return 2
			nt = -1
			if ok:
				nt = measure()
				if nt in own_t:
					pref_t = nt
					continue
				if is_m4:
					if nt != None:
						if g_now < lim_h4:
							_cx, _cy = t
							cur, _gs_got, _gs_pt, med_st = mz_gs_post(cur, _cx, _cy, nt, cost, n, n1, nn_n, tm, prb, own_t, own_s, pend_wk, med_st, can_med, lim_h4)
							if _gs_got:
								g_now += per * _gs_got
								pno = None
								last = -1
							if _gs_pt:
								pref_t = _gs_pt
								continue
							if cur != c:
								continue
			if adj_k >= 0 and not (c in paths):
				move(rdirs[adj_k])
				cur = prev_cur
			elif c in paths:
				p0, wh_r, l0 = paths[c]
				has_wh = True
			else:
				mz_walk(cur, home, 9999)
				cur = home
			if has_wh:
				x, wk, brk, ow2 = mz_wh_prb(c, wh_r, nt, own_s, prb, tm, n, n1, nn_n)
				if ow2:
					pref_t = ow2
				if wk:
					if not med_st and can_med:
						med_st = 1
					if brk or (measure() in own_t):
						pend_wk += wk
						MAZE_HAS_SHORTCUT_WALL = True
					else:
						pr = mz_relax_bfs(wk, paths, rbfs, own_t, d2mv, fast_p, race_p)
						mwake = None
						if pr:
							pend_wk += wk
							pref_t = pr
				cur = x
def mixed_round(item_goals, plan_index=-1):
	global SAVED_DRONE_LAPS
	drone_count = drones()
	if drone_count == 1:
		mixed_job(0, 1, item_goals, (False, False, SAVED_DRONE_LAPS, plan_index))
		SAVED_DRONE_LAPS = None
	else:
		global SUNFLOWER_CHAIN_MIXED_DONE
		if SUNFLOWER_CHAIN_MIXED_DONE:
			SUNFLOWER_CHAIN_MIXED_DONE = False
			return
		SAVED_DRONE_LAPS = spawn_node(0, drone_count, drone_count, (mixed_job, item_goals, (False, False, SAVED_DRONE_LAPS, plan_index)))
def mz_park():
	global MAZE_WAITING_TILE
	global MAZE_SHORTEST_PATHS
	global MAZE_PATHS_NEED_REBUILD
	own = MAZE_TILE_OWNER
	root = MAZE_ROOT_TILE
	cn = MAZE_BRANCH_SIZES
	pb = root
	no = len(own)
	if cn:
		if root in cn:
			if cn[root] == no:
				half = no // 2
				ord_l = MAZE_TILE_VISIT_ORDER
				if len(ord_l) == no:
					for x, px in ord_l:
						if cn[x] > half:
							pb = x
				else:
					dp = MAZE_TILE_DEPTH
					pdp = dp[root]
					for x in own:
						if cn[x] > half:
							dx = dp[x]
							if dx > pdp:
								pdp = dx
								pb = x
	MAZE_WAITING_TILE = pb
	MAZE_PATHS_NEED_REBUILD = True
	MAZE_SHORTEST_PATHS = {}
def e_ws_th(wst, idx):
	if wst[idx]:
		wst[idx] = 0
	elif not use_item(ITEM_WEIRD_SUBSTANCE):
		use_item(ITEM_FERTILIZER)
	harvest()
def e_ws_pt():
	plant(ENTITY_TREE)
	if get_water() < 0.01:
		use_item(ITEM_WATER)
def e_ws_g0(wst, gc):
	gnb, gn4 = gc
	if gn4:
		t0, t1, t2, t3 = gnb
		ok = wst[t0] + wst[t1] + wst[t2] + wst[t3] <= 1
	else:
		t0, t1, t2 = gnb
		ok = not (wst[t0] + wst[t1] + wst[t2])
	if ok:
		e = get_entity_type()
		if not e:
			if get_ground_type() == GROUND_SOIL:
				till()
			e = get_entity_type()
		if e:
			if use_item(ITEM_WEIRD_SUBSTANCE):
				for t in gnb:
					wst[t] = not wst[t]
def e_ws_gtog(wst, gc):
	gnb, gn4 = gc
	if gn4:
		t0, t1, t2, t3 = gnb
		a = wst[t0]
		b = wst[t1]
		c = wst[t2]
		d = wst[t3]
		if a + b + c + d <= 1:
			if use_item(ITEM_WEIRD_SUBSTANCE):
				wst[t0] = not a
				wst[t1] = not b
				wst[t2] = not c
				wst[t3] = not d
	else:
		t0, t1, t2 = gnb
		if wst[t0]:
			return
		if wst[t1]:
			return
		if wst[t2]:
			return
		if use_item(ITEM_WEIRD_SUBSTANCE):
			wst[t0] = 1
			wst[t1] = 1
			wst[t2] = 1
def e_ws_run_nw(wst, hf):
	for idx, mv, gmv, gc in hf:
		if can_harvest():
			e_ws_th(wst, idx)
			plant(ENTITY_TREE)
		move(mv)
		if gc:
			e_ws_gtog(wst, gc)
		harvest()
		move(gmv)
def e_ws_run_w3(wst, hf):
	w3 = True
	for idx, mv, gmv, gc in hf:
		if can_harvest():
			e_ws_th(wst, idx)
			if w3:
				if unlock(Unlocks.Watering):
					w3 = False
			plant(ENTITY_TREE)
		move(mv)
		if gc:
			e_ws_gtog(wst, gc)
		harvest()
		move(gmv)
	return w3
def wsub_job(i, d, goal, b):
	n = get_world_size()
	if d == 1:
		if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
			return 0
		x = get_pos_x()
		y = get_pos_y()
		tp = (x + y) % 2
		st_t = get_entity_type() == ENTITY_TREE
		if not st_t:
			tp = 1 - tp
		if not tp:
			gctrs = (None, None, None, None, None, None, None, None, ((3, 4, 1, 7), 1), None, None, None, None, None, None, None, None, ((8, 5, 11), 0), None, None, None, None, None, None, None, ((12, 13, 9, 15), 1), None, None, None, None, None, None, None, None, ((16, 17, 14), 0), None)
		else:
			gctrs = (None, None, None, None, None, None, None, None, None, ((4, 5, 1, 7), 1), None, None, ((6, 3, 9), 0), None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, ((13, 14, 11, 17), 1), None, None, ((15, 16, 12), 0), None, None, None, None)
		wst = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
		wn = (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 0, 1, 2, 3, 4, 5)
		we = (1, 2, 3, 4, 5, 0, 7, 8, 9, 10, 11, 6, 13, 14, 15, 16, 17, 12, 19, 20, 21, 22, 23, 18, 25, 26, 27, 28, 29, 24, 31, 32, 33, 34, 35, 30)
		w3_need = num_unlocked(Unlocks.Watering) < 3
		h0 = []
		h1 = []
		halves = (h0, h1)
		c = x + y * 6
		g0 = None
		if not st_t:
			g0 = gctrs[c]
			c = wn[c]
		if st_t:
			tm3 = North
			gm3 = East
			t3a = wn
			t3b = we
		else:
			tm3 = East
			gm3 = North
			t3a = we
			t3b = wn
		for hf in halves:
			for iter_idx in (0, 1, 2):
				g1 = wn[c]
				hf.append((c // 2, North, North, gctrs[g1]))
				c = wn[g1]
				g2 = wn[c]
				hf.append((c // 2, North, North, gctrs[g2]))
				c = wn[g2]
				g3 = t3a[c]
				hf.append((c // 2, tm3, gm3, gctrs[g3]))
				c = t3b[g3]
		mg = (5 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_GRASS)]) // 2
		mt = (25 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_TREES)]) // 2
		step_m = mt + mg
		g_g = goal - mg
		g_half = goal - 9 * step_m
		chk_l1 = num_items(ITEM_WEIRD_SUBSTANCE) >= goal - 18 * step_m
		if not st_t:
			if g0:
				e_ws_g0(wst, g0)
			if can_harvest():
				harvest()
				if chk_l1:
					if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
						return 0
			if get_ground_type() == GROUND_SOIL:
				till()
			move(North)
		for hf in halves:
			for idx, mv, gmv, gc in hf:
				if can_harvest():
					if get_entity_type() == ENTITY_TREE:
						e_ws_th(wst, idx)
						if w3_need:
							if unlock(Unlocks.Watering):
								w3_need = False
						if chk_l1:
							if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
								return 0
					else:
						harvest()
						wst[idx] = 0
					e_ws_pt()
				else:
					e = get_entity_type()
					if e != ENTITY_TREE:
						if e:
							harvest()
						wst[idx] = 0
						e_ws_pt()
					elif get_water() < 0.01:
						use_item(ITEM_WATER)
				move(mv)
				if gc:
					e_ws_g0(wst, gc)
				if can_harvest():
					harvest()
					if chk_l1:
						if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
							return 0
				if get_ground_type() == GROUND_SOIL:
					till()
				move(gmv)
		while True:
			for hf in halves:
				loc_ws = num_items(ITEM_WEIRD_SUBSTANCE)
				if loc_ws < g_half:
					if w3_need:
						w3_need = e_ws_run_w3(wst, hf)
					else:
						e_ws_run_nw(wst, hf)
				else:
					sk = (goal - 1 - loc_ws) // step_m
					if sk > 0:
						if w3_need:
							w3_need = e_ws_run_w3(wst, hf[:sk])
						else:
							e_ws_run_nw(wst, hf[:sk])
						rem_hf = hf[sk:]
						loc_ws = num_items(ITEM_WEIRD_SUBSTANCE)
					else:
						rem_hf = hf
					chk_g = loc_ws >= g_g
					for idx, mv, gmv, gc in rem_hf:
						if can_harvest():
							e_ws_th(wst, idx)
							if w3_need:
								if unlock(Unlocks.Watering):
									w3_need = False
							loc_ws = num_items(ITEM_WEIRD_SUBSTANCE)
							if loc_ws >= g_g:
								if loc_ws >= goal:
									return 0
								chk_g = True
							pass
						move(mv)
						if gc:
							e_ws_gtog(wst, gc)
						harvest()
						if chk_g:
							if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
								return 0
						move(gmv)
	cols = list(my_cols(i, d))
	sx = get_pos_x()
	if d == 2 and i == 1:
		cols = [4, 5, 6, 7]
	elif sx in cols:
		ci = sx - cols[0]
		cols = cols[ci:] + cols[:ci]
	elif min((cols[-1] - sx) % n, (sx - cols[-1]) % n) < min((cols[0] - sx) % n, (sx - cols[0]) % n):
		cols = range(cols[-1], cols[0] - 1, -1)
	mn = []
	for q in range(n - 1):
		mn.append(1)
	mn.append(0)
	lap = 0
	g16 = goal - 16
	while num_items(ITEM_WEIRD_SUBSTANCE) < goal:
		if WEIRD_FARM_ONE_LAP_ONLY and lap:
			return 0
		for x in cols:
			if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
				return 0
			if get_pos_x() != x:
				go_n(x, get_pos_y(), n)
			par = (x + get_pos_y()) % 2 == 0
			for mv in mn:
				ws = num_items(ITEM_WEIRD_SUBSTANCE)
				if ws >= goal:
					return 0
				e = get_entity_type()
				pl = lap and par
				if e:
					if can_harvest():
						if e == ENTITY_TREE:
							if ws:
								use_item(ITEM_WEIRD_SUBSTANCE)
							elif num_items(ITEM_FERTILIZER):
								use_item(ITEM_FERTILIZER)
							harvest()
							if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
								return 0
						elif ws >= g16:
							if ws:
								use_item(ITEM_WEIRD_SUBSTANCE)
							elif num_items(ITEM_FERTILIZER):
								use_item(ITEM_FERTILIZER)
							harvest()
							if num_items(ITEM_WEIRD_SUBSTANCE) >= goal:
								return 0
						elif pl:
							harvest()
						elif e == ENTITY_CARROT:
							harvest()
						elif e == ENTITY_GRASS:
							harvest()
						elif e == ENTITY_BUSH:
							harvest()
						else:
							pl = False
					elif pl and e != ENTITY_TREE:
						harvest()
					else:
						pl = False
				if pl:
					plant(ENTITY_TREE)
				if mv:
					move(North)
					par = not par
		lap += 1
		if lap == 1:
			if n == 8:
				if d == 2:
					if not WEIRD_FARM_ONE_LAP_ONLY:
						if goal - num_items(ITEM_WEIRD_SUBSTANCE) <= 300:
							wsub_dry(i, goal)
	return 0
def weird_round(weird_goal):
	all_drones_v(wsub_job, weird_goal, 0)
def power_round():
	farm_size = get_world_size()
	total_tiles = farm_size * farm_size
	if max_drones() == 1:
		if total_tiles >= 12:
			if total_tiles >= 36 and num_items(ITEM_CARROT) < total_tiles:
				carrots_for(total_tiles)
			power_mini()
		return
	if num_items(ITEM_CARROT) < total_tiles and SUNFLOWER_PREBUILT_ROUND == None:
		global MIN_POWER_BEFORE_REFILL
		saved_power_limit = MIN_POWER_BEFORE_REFILL
		MIN_POWER_BEFORE_REFILL = 0
		carrots_for(total_tiles)
		MIN_POWER_BEFORE_REFILL = saved_power_limit
		if num_items(ITEM_CARROT) < total_tiles:
			return
	power_round2(total_tiles)
def sun_get_dxt2(m):
	if m not in SUNFLOWER_DIST_TABLE_2D:
		dt = WRAP_DISTANCE_BY_SIZE[m]
		d2 = dt + dt
		tab = []
		for c in range(m):
			s = m - c
			tab.append(d2[s:s + m])
		SUNFLOWER_DIST_TABLE_2D[m] = tab
	return SUNFLOWER_DIST_TABLE_2D[m]
SUNFLOWER_DIST_TABLE_2D = {}
WEIRD_FARM_ONE_LAP_ONLY = False
SUNFLOWER_PREPLANT_TREES = None
SUNFLOWER_PREPLANT_TREE_SPOTS = (((1, 1), (1, 3), (1, 5), (3, 1), (3, 3), (3, 5), (0, 0), (0, 4), (2, 0), (2, 4), (1, 7), (3, 7)), ((5, 1), (5, 3), (5, 5), (4, 0), (4, 4), (7, 1), (7, 3), (7, 5), (6, 0), (6, 4), (5, 7), (7, 7)))
WRAP_DISTANCE_BY_SIZE = {4: (0, 1, 2, 1), 6: (0, 1, 2, 3, 2, 1), 8: (0, 1, 2, 3, 4, 3, 2, 1), 12: (0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1), 16: (0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1)}
def sun_near(first_pos, second_pos, start_pos, farm_size):
	return min((first_pos - start_pos) % farm_size, (start_pos - first_pos) % farm_size) < min((second_pos - start_pos) % farm_size, (start_pos - second_pos) % farm_size)
def sun_plant2(i, d, wet, b):
	n = get_world_size()
	w = n
	by = (None, None, None, None, None, None, None, [], [], [], [], [], [], [], [], [])
	by_mt = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	ready = 0
	need_rd = SUNFLOWER_POWER_TARGET > 0
	gm = 8.1
	c4 = n == 8 and d == 4 and num_unlocked(Unlocks.Carrots) < 4
	c3 = n == 16 and d == 16 and num_unlocked(UNLOCK_CACTUS) < 3
	pa = 1
	if c4 or c3:
		pa = 2
		gm = 8.4
	elif n == 6 and d == 2:
		pa = 2
	elif d == 4 or num_unlocked(Unlocks.Mazes) >= 4:
		gm = 8.4
	is_blk = d >= 16 or PUMPKIN_CHAIN_ROUNDS_LEFT > 0
	cl = []
	if is_blk:
		bi, x0, x1, y0, y1 = _blk_box(i, d, n, w)
		sx = get_pos_x()
		sy = get_pos_y()
		fx = (i > 0 or (wet[0] == 3 and wet[4])) and sun_near(x1 - 1, x0, sx, w)
		fy = (i > 0 or (wet[0] == 3 and wet[4])) and sun_near(y1 - 1, y0, sy, n)
		xr = range(x0, x1)
		dxm = East
		if fx:
			xr = range(x1 - 1, x0 - 1, -1)
			dxm = West
		k_col = 0
		loc_mv = None
		for x in xr:
			if (k_col % 2 == 0) != fy:
				for y in range(y0, y1):
					cl.append((x, y, loc_mv))
					loc_mv = North
			else:
				for y in range(y1 - 1, y0 - 1, -1):
					cl.append((x, y, loc_mv))
					loc_mv = South
			loc_mv = dxm
			k_col += 1
		if b > 0 and len(cl) > b:
			cl = cl[:b]
		if wet[0] == 3 and wet[4] and b <= 5:
		 # fertilized flowers on a plus inside the block: one weird substance at its centre
		 # turns them all back (a weird flower gives half its power)
			cl = []
			pc = ((1, 0), (1, 1), (1, 2), (2, 1), (0, 1))[:b]
			if b == 1:
				pc = ((1, 1),)
			for lx, ly in pc:
				if fx:
					lx = x1 - x0 - 1 - lx
				if fy:
					ly = y1 - y0 - 1 - ly
				cl.append((x0 + lx, y0 + ly, None))
			fc = cl[1 % len(cl)]
			fz_c = (fc[0], fc[1])
	elif d <= w:
		cs = my_cols(i, d)
		x0 = cs[0]
		x1 = cs[-1]
		sx = get_pos_x()
		sy = get_pos_y()
		fx = (d == 2 and n == 8 and i == 1) or (i > 0 and min((x1 - sx) % w, (sx - x1) % w) < min((x0 - sx) % w, (sx - x0) % w))
		xr = range(x0, x1 + 1)
		dxm = East
		if fx:
			xr = range(x1, x0 - 1, -1)
			dxm = West
		k_col = 0
		loc_mv = None
		if i > 0:
			for x in xr:
				if k_col % 2 == 0:
					for dy in range(n):
						cl.append((x, (sy + dy) % n, loc_mv))
						loc_mv = North
				else:
					for dy in range(n - 1, -1, -1):
						cl.append((x, (sy + dy) % n, loc_mv))
						loc_mv = South
				loc_mv = dxm
				k_col += 1
		elif d == 2 and n == 8:
			for y in range(7, -1, -1):
				if y % 2 == 1:
					for x in range(x0, x1 + 1):
						cl.append((x, y, loc_mv))
						loc_mv = East
				else:
					for x in range(x1, x0 - 1, -1):
						cl.append((x, y, loc_mv))
						loc_mv = West
				loc_mv = South
		else:
			for x in xr:
				if (x - x0) % 2 == 0:
					for y in range(n):
						cl.append((x, y, loc_mv))
						loc_mv = North
				else:
					for y in range(n - 1, -1, -1):
						cl.append((x, y, loc_mv))
						loc_mv = South
				loc_mv = dxm
		if b > 0 and len(cl) > b:
			cl = cl[:b]
	act_p = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
	act_c = (act_p / 2) * 1.03
	if num_items(ITEM_POWER) > 0:
		act_p = act_p / 2
	act_pm = act_p * 1.03
	pa_t = pa * act_pm
	ci = len(cl)
	if d >= 16:
		step_p = act_p * (ci * 2 / 9 + 7)
		pl_per = act_p * 5.0
	else:
		step_p = act_p * (ci * 2 / 9 + 3)
		pl_per = act_p * 2.6
	w0 = wet[0]
	fz = False
	if w0 == 3:
		w1_15 = wet[1] + 15 * step_p
		w3 = wet[3]
		ci_t = w1_15 + ci * pl_per
		fz = 0
		if is_blk and b <= 5:
			fz = wet[4]
			if fz == 2:
				mine = []
				if ci > 0:
					go_n(cl[0][0], cl[0][1], n)
				for x, y, mv in cl:
					if mv:
						move(mv)
					else:
						go_n(x, y, n)
					e = get_entity_type()
					if e != ENTITY_SUNFLOWER:
						if get_ground_type() != GROUND_SOIL:
							if e:
								harvest()
							till()
						elif e:
							harvest()
						plant(ENTITY_SUNFLOWER)
					m = measure()
					while m != None and m > 8 and m in mine:
						harvest()
						plant(ENTITY_SUNFLOWER)
						m = measure()
					mine.append(m)
					if m != None and m > 8:
						w_cur = get_water()
						if w_cur < 0.98:
							k = (1.24 - w_cur) // 0.25
							if num_items(ITEM_WATER) >= k:
								use_item(ITEM_WATER, k)
						use_item(ITEM_FERTILIZER)
						by[m].append((x, y, 0))
				go_n(fz_c[0], fz_c[1], n)
				seq = []
				for v in range(15, 8, -1):
					for bx, loc_by, bt in by[v]:
						seq.append((v, bx, loc_by))
				tgt_ws = SUNFLOWER_WEIRD_START_STOCK - d
				ws0 = num_items(ITEM_WEIRD_SUBSTANCE)
				t_pre = get_time()
				use_item(ITEM_WEIRD_SUBSTANCE)
				tw = t_pre + 3.0
				waited = False
				while num_items(ITEM_WEIRD_SUBSTANCE) > tgt_ws and get_time() < tw:
					waited = True
				if waited:
					t_bar = get_time()
				elif ws0 == tgt_ws + 1:
					t_bar = t_pre
				else:
					t_bar = (t_pre + get_time()) * 0.5
				t0 = t_bar + act_p * 1.5
				fd = act_p * 1.8
				for v, bx, loc_by in seq:
					go_n(bx, loc_by, n)
					tv = t0 + (15 - v) * fd
					while get_time() < tv:
						continue
					harvest()
				mz_life(bi, SUNFLOWER_CHAIN_MAZE_DATA[0], SUNFLOWER_CHAIN_MAZE_DATA[1], SUNFLOWER_CHAIN_MAZE_DATA[2], t0 + 6 * fd + act_p * 5, SUNFLOWER_CHAIN_MAZE_DATA[3])
				return None
	mine = []
	rs = {}
	rl = []
	if SUNFLOWER_PREPLANT_TREES != None and d == 2:
		rl = SUNFLOWER_PREPLANT_TREES[i]
		for rx, ry in rl:
			rs[(rx, ry)] = True
			go_n(rx, ry, n)
			e = get_entity_type()
			if e:
				if e == ENTITY_TREE and can_harvest():
					use_item(ITEM_WEIRD_SUBSTANCE)
				harvest()
			plant(ENTITY_TREE)
			use_item(ITEM_WEIRD_SUBSTANCE)
			iw = num_items(ITEM_WATER)
			if iw and get_water() < 0.2:
				use_item(ITEM_WATER, min(iw, 2))
	is_w3 = w0 == 3
	if is_w3:
		w3_p = w3 + 0.25
	gm4 = gm * 0.25
	if ci > 0:
		go_n(cl[0][0], cl[0][1], n)
	for x, y, mv in cl:
		if mv:
			move(mv)
		elif fz:
			go_n(x, y, n)
		if rs:
			if (x, y) in rs:
				continue
		e = get_entity_type()
		if e != ENTITY_SUNFLOWER:
			if get_ground_type() != GROUND_SOIL:
				if e:
					if c4:
						if e != ENTITY_GRASS or num_items(ITEM_HAY) < 350:
							harvest()
					else:
						harvest()
				till()
			elif e:
				harvest()
			plant(ENTITY_SUNFLOWER)
		m = measure()
		w_cur = get_water()
		if m:
			if is_w3:
				ci_t -= pl_per
				w_raw = 2.025 / (ci_t - m * step_p)
				if w3:
					if w_raw < w3_p:
						w_raw = w3_p
				if w_raw > w_cur + 0.27:
					if w_cur < 0.98:
						if w_raw > 1.25:
							w_raw = 1.25
						k = (w_raw - w_cur - 0.01) // 0.25
						if num_items(ITEM_WATER) >= k:
							use_item(ITEM_WATER, k)
							w_cur = get_water()
			if fz:
				use_item(ITEM_FERTILIZER)
				by[m].append((x, y, 0))
			else:
				t = get_time() + gm4 / (0.25 + w_cur)
				if need_rd:
					if t > ready:
						ready = t
				by[m].append((x, y, t))
				if t > by_mt[m]:
					by_mt[m] = t
		else:
			t = get_time() + gm4 / (0.25 + w_cur)
			if t > ready:
				ready = t
	if fz:
		go_n(fz_c[0], fz_c[1], n)
		use_item(ITEM_WEIRD_SUBSTANCE)
		t = get_time()
		ready = t
		for v in range(7, 16):
			bv = by[v]
			by_mt[v] = t
			for j in range(len(bv)):
				bx, loc_by, bt = bv[j]
				bv[j] = (bx, loc_by, t)
		cl.append((fz_c[0], fz_c[1], None))
	cx, cy, mv0 = cl[-1]
	for rx, ry in rl:
		go_n(rx, ry, n)
		while get_entity_type() == ENTITY_TREE and not can_harvest():
			continue
		harvest()
		cx = rx
		cy = ry
	dxt2 = sun_get_dxt2(w)
	dyt2 = sun_get_dxt2(n)
	plan = []
	nz = []
	tot_i = 0
	last_xy = (0, 0)
	cur_est = get_time() + 0.1
	li = 0
	pa_c = pa * act_c
	pk_x = 0.0
	if n == 8 and d == 4 and not c4:
		pk_x = act_c
	for v in (15, 14, 13, 12, 11, 10, 9, 8, 7):
		left = by[v]
		nl = len(left)
		pe_i = None
		if not li and nl and d == 4:
			m1 = -1.0
			m2 = -1.0
			for fx, fy, ft in left:
				if ft > m1:
					m2 = m1
					m1 = ft
					pxy = (fx, fy)
				elif ft > m2:
					m2 = ft
			pe_i = (pxy, m2 + pa_t + pk_x)
		if not nl:
			plan.append(None)
		elif nl == 1:
			lx, ly, lt = left[0]
			dd = dxt2[cx][lx] + dyt2[cy][ly]
			arr = cur_est + dd * act_pm
			if lt > arr:
				arr = lt
			cur_est = arr + pa_t
			cx = lx
			cy = ly
			last_xy = (lx, ly)
			plan.append((last_xy,))
			nz.append((li, 1, (i, dd * act_c + pa_c + pk_x, pa_c + pk_x, lt + pa_t + pk_x, pe_i)))
			tot_i += 1
		else:
			route = []
			walk = 0
			work = nl * pa
			rend = 0
			tot_i += nl
			mt = by_mt[v]
			rem_l = nl - 1
			while rem_l:
				dxr = dxt2[cx]
				dyr = dyt2[cy]
				if cur_est >= mt:
					bj = 0
					bd = 999
					j = 0
					for lx, ly, loc_lt in left:
						dd = dxr[lx] + dyr[ly]
						if dd < bd:
							bd = dd
							bj = j
							if dd == 1:
								if route:
									break
						j += 1
					lx, ly, lt = left.pop(bj)
					bdt = bd * act_pm
					bf = cur_est + bdt
				else:
					bj = 0
					bd = 999
					bf = 999999999
					bf_lo = 999999998
					bf_hi = 999999999
					j = 0
					for lx, ly, loc_lt in left:
						dd = dxr[lx] + dyr[ly]
						arr = cur_est + dd * act_pm
						if loc_lt > arr:
							arr = loc_lt
						if arr < bf_hi:
							if arr < bf_lo or dd < bd:
								bf = arr
								bf_lo = arr - 0.001
								bf_hi = arr + 0.001
								bd = dd
								bj = j
						j += 1
					lx, ly, lt = left.pop(bj)
					bdt = bd * act_pm
				cur_est = bf + pa_t
				lt_p = lt + pa_t
				if route:
					work += bd
					rend = rend + bdt + pa_t
					if lt_p > rend:
						rend = lt_p
				else:
					walk = bd
					rend = lt_p
				route.append((lx, ly))
				cx = lx
				cy = ly
				rem_l -= 1
			lx, ly, lt = left[0]
			bd = dxt2[cx][lx] + dyt2[cy][ly]
			bdt = bd * act_pm
			bf = cur_est + bdt
			if lt > bf:
				bf = lt
			cur_est = bf + pa_t
			work += bd
			rend = rend + bdt + pa_t
			lt_p = lt + pa_t
			if lt_p > rend:
				rend = lt_p
			last_xy = (lx, ly)
			route.append(last_xy)
			cx = lx
			cy = ly
			plan.append(route)
			c2 = work * act_c + pk_x
			nz.append((li, nl, (i, walk * act_c + c2, c2, rend + pk_x, pe_i)))
		li += 1
	return (plan, ready, nz, tot_i, last_xy)
def sun_wait(wait_deadline, power_threshold, power_burn_rate):
	now_time = get_time()
	while now_time < wait_deadline:
		if num_items(ITEM_POWER) + now_time * power_burn_rate >= power_threshold:
			break
		now_time = get_time()
	return now_time
def sun_wc(tile_states, companion_crop, companion_x, companion_y, farm_size):
	companion_pos = (companion_x, companion_y)
	if tile_states[companion_pos] != 2:
		return False
	if companion_crop == ENTITY_CARROT and (num_items(ITEM_HAY) < 32 or num_items(ITEM_WOOD) < 32):
		return False
	go_n(companion_x, companion_y, farm_size)
	if get_entity_type() == None and plant(companion_crop):
		tile_states[companion_pos] = companion_crop
	return True
def sun_wt_e():
	current_crop = get_entity_type()
	while current_crop == ENTITY_SUNFLOWER:
		if can_harvest():
			return True
		current_crop = get_entity_type()
	return False
def sun_cut2(drone_index, total_drones, cut_args):
	farm_size = get_world_size()
	all_cut_plans, level_start_times, levels_to_cut, maze_handoff, level_power_targets, burn_ref_time, power_burn_rate, pe_d, pe_xy = cut_args
	drone_cut_plan = all_cut_plans[drone_index]
	burn_ref_offset = burn_ref_time * power_burn_rate
	power_deficit_offset = 0.0
	chain_carrot_round = SUNFLOWER_NEXT_CARROT_GOAL != None and maze_handoff == None
	is_plain_cut_mode = maze_handoff == None and SUNFLOWER_NEXT_CARROT_GOAL == None
	is_pre_carrot4_mode = is_plain_cut_mode and farm_size == 8 and total_drones == 4 and num_unlocked(Unlocks.Carrots) < 4
	is_pre_pumpkin_mode = is_plain_cut_mode and farm_size == 8 and total_drones == 4 and num_unlocked(UNLOCK_PUMPKINS) == 4 and num_unlocked(UNLOCK_EXPAND) == 5
	is_w4_mode = is_plain_cut_mode and farm_size == 6 and total_drones == 2
	if is_pre_carrot4_mode or is_w4_mode:
		carrot_seed_cost = get_cost(ENTITY_CARROT)[ITEM_HAY]
	elif is_pre_pumpkin_mode:
		pumpkin_seed_cost = get_cost(ENTITY_PUMPKIN)[ITEM_CARROT]
		cut_pumpkin_tiles = []
	if chain_carrot_round:
		preplanted_carrots = []
		tile_states = {}
		wanted_companions = {}
		queued_companions = []
		for scan_level_idx in range(levels_to_cut):
			scan_route = drone_cut_plan[scan_level_idx]
			if scan_route != None:
				for scan_tile in scan_route:
					tile_states[scan_tile] = 1
	x_step_table = FAST_MOVE_X_STEPS[farm_size]
	y_step_table = FAST_MOVE_Y_STEPS[farm_size]
	cur_x = get_pos_x()
	cur_y = get_pos_y()
	if drone_index == pe_d:
		cur_x, cur_y = pe_xy
		go_n(cur_x, cur_y, farm_size)
		harvest()
		if is_pre_pumpkin_mode:
			if num_items(ITEM_CARROT) >= pumpkin_seed_cost:
				plant(ENTITY_PUMPKIN)
		elif is_pre_carrot4_mode:
			if (cur_x + cur_y) % 2 == 0:
				plant(ENTITY_TREE)
			elif num_items(ITEM_HAY) >= carrot_seed_cost and num_items(ITEM_WOOD) >= carrot_seed_cost:
				plant(ENTITY_CARROT)
	for level_index in range(levels_to_cut):
		level_route = drone_cut_plan[level_index]
		if not level_route:
			continue
		level_start_time = level_start_times[level_index]
		level_power_target = level_power_targets[level_index]
		is_first_in_level = True
		for target_x, target_y in level_route:
			for move_dir in x_step_table[target_x - cur_x]:
				move(move_dir)
			cur_x = target_x
			for move_dir in y_step_table[target_y - cur_y]:
				move(move_dir)
			cur_y = target_y
			if is_first_in_level:
				is_first_in_level = False
				if level_index > 0:
					now_time = sun_wait(level_start_time, level_power_target - power_deficit_offset + burn_ref_offset, power_burn_rate)
					if now_time >= level_start_time:
						if total_drones >= 4:
							effective_power = num_items(ITEM_POWER) + (now_time - burn_ref_time) * power_burn_rate
							if effective_power < level_power_target:
								power_deficit_offset = level_power_target - effective_power
				else:
					while get_time() < level_start_time:
						continue
			if is_plain_cut_mode:
				if is_pre_pumpkin_mode:
					if not sun_wt_e():
						continue
					harvest()
					cut_pumpkin_tiles.append((target_x, target_y))
				else:
					while not can_harvest():
						continue
					harvest()
					if is_pre_carrot4_mode or is_w4_mode:
						if (target_x + target_y) % 2 == 0:
							plant(ENTITY_TREE)
						elif num_items(ITEM_HAY) >= carrot_seed_cost and num_items(ITEM_WOOD) >= carrot_seed_cost:
							plant(ENTITY_CARROT)
			else:
				if sun_wt_e():
					harvest()
					if chain_carrot_round:
						current_tile = (target_x, target_y)
						tile_states[current_tile] = 2
						preplant_crop = None
						is_wanted_companion = current_tile in wanted_companions
						if is_wanted_companion:
							preplant_crop = wanted_companions[current_tile]
						elif len(preplanted_carrots) < 8:
							preplant_crop = ENTITY_CARROT
						if preplant_crop != None:
							if preplant_crop != ENTITY_CARROT or (num_items(ITEM_HAY) >= 32 and num_items(ITEM_WOOD) >= 32):
								if plant(preplant_crop):
									if is_wanted_companion:
										tile_states[current_tile] = preplant_crop
									if preplant_crop == ENTITY_CARROT:
										tile_water = get_water()
										companion_info = get_companion()
										if not is_wanted_companion:
											tile_states[current_tile] = 3
										preplanted_carrots.append((get_time() + 6.0 / (1.0 + 4.0 * tile_water), target_x, target_y, companion_info))
										if companion_info:
											companion_crop, companion_pos = companion_info
											if companion_pos in tile_states:
												companion_tile_state = tile_states[companion_pos]
												if companion_tile_state == 1:
													if companion_pos not in wanted_companions:
														wanted_companions[companion_pos] = companion_crop
												elif companion_tile_state == 2:
													queued_companions.append((companion_crop, companion_pos[0], companion_pos[1]))
		if is_pre_pumpkin_mode:
			if cut_pumpkin_tiles:
				replant_x, replant_y = cut_pumpkin_tiles.pop()
				if replant_x == target_x and replant_y == target_y:
					if num_items(ITEM_CARROT) >= pumpkin_seed_cost:
						plant(ENTITY_PUMPKIN)
				else:
					cut_pumpkin_tiles.append((replant_x, replant_y))
		if chain_carrot_round and queued_companions:
			next_level_idx = level_index + 1
			while next_level_idx < levels_to_cut and drone_cut_plan[next_level_idx] == None:
				next_level_idx += 1
			next_level_time = level_start_times[next_level_idx] - 0.14
			next_power_cutoff = level_power_targets[next_level_idx] - power_deficit_offset + burn_ref_offset - 16
			while queued_companions:
				check_time = get_time()
				if check_time >= next_level_time or num_items(ITEM_POWER) + check_time * power_burn_rate >= next_power_cutoff:
					break
				queued_crop, queued_x, queued_y = queued_companions.pop()
				if sun_wc(tile_states, queued_crop, queued_x, queued_y, farm_size):
					target_x = queued_x
					target_y = queued_y
					cur_x = queued_x
					cur_y = queued_y
	if chain_carrot_round:
		adj_power_target = level_power_targets[levels_to_cut] - power_deficit_offset + burn_ref_offset
		final_level_time = level_start_times[levels_to_cut]
		has_uncut_levels = False
		for level_index in range(levels_to_cut, 9):
			if drone_cut_plan[level_index] != None:
				has_uncut_levels = True
				break
		while queued_companions:
			queued_crop, queued_x, queued_y = queued_companions.pop()
			if sun_wc(tile_states, queued_crop, queued_x, queued_y, farm_size):
				cur_x = queued_x
				cur_y = queued_y
		needs_mixed_round = True
		if preplanted_carrots:
			for sort_idx in range(1, len(preplanted_carrots)):
				sort_item = preplanted_carrots[sort_idx]
				shift_idx = sort_idx - 1
				while shift_idx >= 0 and preplanted_carrots[shift_idx][0] > sort_item[0]:
					preplanted_carrots[shift_idx + 1] = preplanted_carrots[shift_idx]
					shift_idx -= 1
				preplanted_carrots[shift_idx + 1] = sort_item
			target_carrots = SUNFLOWER_NEXT_CARROT_GOAL[2][ITEM_CARROT]
			carrot_cost_map = get_cost(ENTITY_CARROT)
			carrot_wood_cost = carrot_cost_map[ITEM_WOOD]
			carrot_hay_cost = carrot_cost_map[ITEM_HAY]
			carrot_drop_floor = -1
			remaining_carrots = []
			for carrot_entry in preplanted_carrots:
				entry_ready_time, carrot_x, carrot_y, companion_info = carrot_entry
				if companion_info and companion_info[1] in tile_states and tile_states[companion_info[1]] == companion_info[0]:
					current_carrots = num_items(ITEM_CARROT)
					if current_carrots >= target_carrots or current_carrots < carrot_drop_floor:
						needs_mixed_round = False
						break
					if STOP_MIXED_ON_CARROT_GOAL and current_carrots - 48 > carrot_drop_floor:
						carrot_drop_floor = current_carrots - 48
					go_n(carrot_x, carrot_y, farm_size)
					if get_entity_type() == ENTITY_CARROT:
						if can_harvest():
							harvest()
							if num_items(ITEM_CARROT) >= target_carrots:
								needs_mixed_round = False
								break
						else:
							remaining_carrots.append(carrot_entry)
				else:
					remaining_carrots.append(carrot_entry)
			for retry_pass in (0, 1, 2):
				if not remaining_carrots or not needs_mixed_round:
					break
				deferred_carrots = []
				for entry_ready_time, carrot_x, carrot_y, companion_info in remaining_carrots:
					current_carrots = num_items(ITEM_CARROT)
					if current_carrots >= target_carrots or current_carrots < carrot_drop_floor:
						needs_mixed_round = False
						break
					if STOP_MIXED_ON_CARROT_GOAL and current_carrots - 48 > carrot_drop_floor:
						carrot_drop_floor = current_carrots - 48
					companion_blocked = False
					if companion_info:
						companion_crop, (comp_tile_x, comp_tile_y) = companion_info
						go_n(comp_tile_x, comp_tile_y, farm_size)
						comp_tile_crop = get_entity_type()
						should_plant_companion = False
						if comp_tile_crop == ENTITY_CARROT and companion_crop != ENTITY_CARROT:
							if retry_pass < 2:
								companion_blocked = True
						elif comp_tile_crop == ENTITY_SUNFLOWER and comp_tile_crop != companion_crop:
							now_time = get_time()
							if now_time < final_level_time and num_items(ITEM_POWER) + now_time * power_burn_rate < adj_power_target:
								if retry_pass < 2:
									companion_blocked = True
								else:
									sun_wait(final_level_time, adj_power_target, power_burn_rate)
							if not companion_blocked:
								harvest()
								should_plant_companion = True
						elif comp_tile_crop != companion_crop and comp_tile_crop != ENTITY_PUMPKIN and comp_tile_crop != ENTITY_DEAD_PUMPKIN:
							if comp_tile_crop and comp_tile_crop != ENTITY_GRASS:
								harvest()
							should_plant_companion = True
						if should_plant_companion:
							pk_pl_c(companion_crop, carrot_wood_cost, carrot_hay_cost)
					if companion_blocked:
						deferred_carrots.append((entry_ready_time, carrot_x, carrot_y, companion_info))
						continue
					go_n(carrot_x, carrot_y, farm_size)
					if get_entity_type() == ENTITY_CARROT:
						while not can_harvest():
							current_carrots = num_items(ITEM_CARROT)
							if current_carrots >= target_carrots or current_carrots < carrot_drop_floor:
								needs_mixed_round = False
								break
							if get_entity_type() != ENTITY_CARROT:
								break
						if not needs_mixed_round:
							break
						if can_harvest() and get_entity_type() == ENTITY_CARROT:
							harvest()
							if num_items(ITEM_CARROT) >= target_carrots:
								needs_mixed_round = False
								break
				remaining_carrots = deferred_carrots
		if has_uncut_levels:
			sun_wait(final_level_time, adj_power_target, power_burn_rate)
		if needs_mixed_round and num_items(ITEM_CARROT) < SUNFLOWER_NEXT_CARROT_GOAL[2][ITEM_CARROT]:
			mixed_job(drone_index, total_drones, SUNFLOWER_NEXT_CARROT_GOAL, (False, False))
		if PUMPKIN_CHAIN_ROUNDS_LEFT > 0:
			pk_job(drone_index, total_drones, PUMPKIN_CHAIN_ROUNDS_LEFT)
			if drone_index == 0:
				global PUMPKIN_ALREADY_CHAINED
				PUMPKIN_ALREADY_CHAINED = True
		return None
	if is_pre_carrot4_mode and SUNFLOWER_CHAIN_MIXED_GOAL != None:
		for level_index in range(levels_to_cut, 9):
			if drone_cut_plan[level_index] != None:
				sun_wait(level_start_times[levels_to_cut], level_power_targets[levels_to_cut] - power_deficit_offset + burn_ref_offset, power_burn_rate)
				break
		start_half = 0
		if cur_y >= 4:
			start_half = 1
		mixed_job(drone_index, total_drones, SUNFLOWER_CHAIN_MIXED_GOAL, (False, False, ((start_half, False), (start_half, False), (start_half, False), (start_half, False)), SUNFLOWER_CHAIN_PLAN_INDEX))
		if drone_index == 0:
			global SUNFLOWER_CHAIN_MIXED_DONE
			SUNFLOWER_CHAIN_MIXED_DONE = True
		return None
	if is_pre_pumpkin_mode and PUMPKIN_CHAIN_ROUNDS_LEFT > 0:
		adj_power_target = level_power_targets[levels_to_cut] - power_deficit_offset + burn_ref_offset
		final_level_time = level_start_times[levels_to_cut]
		pumpkin_replant_deadline = final_level_time - 0.14
		pumpkin_replant_power = adj_power_target - 24
		now_time = get_time()
		while now_time < final_level_time:
			if num_items(ITEM_POWER) + now_time * power_burn_rate >= adj_power_target:
				break
			if cut_pumpkin_tiles:
				if now_time < pumpkin_replant_deadline and num_items(ITEM_POWER) + now_time * power_burn_rate < pumpkin_replant_power:
					replant_x, replant_y = cut_pumpkin_tiles.pop()
					go_n(replant_x, replant_y, farm_size)
					if num_items(ITEM_CARROT) >= pumpkin_seed_cost:
						plant(ENTITY_PUMPKIN)
			now_time = get_time()
		pk_job(drone_index, total_drones, PUMPKIN_CHAIN_ROUNDS_LEFT)
		if drone_index == 0:
			global PUMPKIN_ALREADY_CHAINED
			PUMPKIN_ALREADY_CHAINED = True
		return None
	if maze_handoff != None:
		if total_drones <= 4:
			return mz_sun_exp(maze_handoff[0][drone_index], maze_handoff[1], maze_handoff[2], maze_handoff[3], maze_handoff[4], maze_handoff[5])
		mz_life(maze_handoff[0][drone_index], maze_handoff[1], maze_handoff[2], maze_handoff[3], maze_handoff[4], maze_handoff[5])
	return None
def sun_wet(total_tiles, total_drones, farm_size):
	flower_budget = 0
	planned_flowers = total_tiles
	power_per_flower = 8 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_SUNFLOWERS)]
	if SUNFLOWER_POWER_TARGET > 0:
		flowers_needed = (SUNFLOWER_POWER_TARGET - num_items(ITEM_POWER) + total_drones * 4) // power_per_flower + 10
		flower_budget = (flowers_needed + total_drones - 1) // total_drones
		planned_flowers = min(total_tiles, flower_budget * total_drones)
	water_stock = num_items(ITEM_WATER)
	if water_stock <= 32 and total_drones == 2 and farm_size != 6:
		water_config = [2]
	else:
		spendable_water = water_stock
		cactus_level = num_unlocked(UNLOCK_CACTUS)
		if farm_size == 8 and total_drones == 4:
			target_grow_time = 2.4
			if num_unlocked(Unlocks.Carrots) < 4:
				target_grow_time = 3.6
		elif farm_size == 12 and total_drones == 4 and cactus_level >= 2:
			target_grow_time = 3.0
		elif farm_size == 12 and total_drones == 4 and spendable_water >= 35:
			target_grow_time = 1.62
		elif spendable_water >= planned_flowers * 0.8:
			target_grow_time = 1.62
		elif spendable_water >= planned_flowers * 0.45:
			target_grow_time = 2.15
			if farm_size >= 16 and cactus_level < 3 and spendable_water < 190:
				target_grow_time = 2.75
		elif spendable_water >= planned_flowers * 0.2:
			target_grow_time = 2.9
		else:
			target_grow_time = 3.8
		if farm_size == 6 and total_drones == 2:
			target_grow_time = 2.9
		min_water_level = 0.0
		dino_level = num_unlocked(Unlocks.Dinosaurs)
		if dino_level >= 5 and spendable_water >= planned_flowers * 3.5:
			min_water_level = 1.0
		elif total_drones >= 16 and dino_level == 0 and farm_size < 16 and spendable_water >= planned_flowers * 2.2:
			min_water_level = 0.5
		fert_mode = 0
		if min_water_level == 1.0 and SUNFLOWER_POWER_TARGET > 0 and total_drones >= 16 and farm_size >= 16 and 0 < flower_budget and flower_budget <= 5 and num_items(ITEM_FERTILIZER) >= flower_budget * total_drones and num_items(ITEM_WEIRD_SUBSTANCE) >= total_drones:
			fert_mode = 1
			global SUNFLOWER_WEIRD_START_STOCK
			SUNFLOWER_WEIRD_START_STOCK = num_items(ITEM_WEIRD_SUBSTANCE)
			if SUNFLOWER_CHAIN_MAZE_DATA != None and len(SUNFLOWER_CHAIN_MAZE_DATA[2]) == total_drones and total_drones == MAZE_EXPECTED_GRID_SIDE * MAZE_EXPECTED_GRID_SIDE and total_drones >= 16:
				fert_mode = 2
		water_config = [3, target_grow_time, 0, min_water_level, fert_mode]
	return (water_config, flower_budget)
def sun_spawn(lo, hi, d, wb0, wb1):
	hs = []
	while hi - lo > 1:
		mid = (lo + hi + 1) // 2
		h = spawn_drone(sun_spawn, mid, hi, d, wb0, wb1)
		if not h:
			break
		hs.append(h)
		hi = mid
	r0 = sun_plant2(lo, d, wb0, wb1)
	if r0 == None:
		for h in hs:
			wait_for(h)
		return None
	pl, ready, nz, tot, lx = r0
	plans = [pl]
	lxs = [lx]
	cnt = [0, 0, 0, 0, 0, 0, 0, 0, 0]
	by_l = [[], [], [], [], [], [], [], [], []]
	for li, lc, rec in nz:
		cnt[li] = lc
		by_l[li].append(rec)
	k = len(hs) - 1
	while k >= 0:
		rp, rr, rc, qb, rt, rlx = wait_for(hs[k])
		plans += rp
		lxs += rlx
		if rr > ready:
			ready = rr
		tot += rt
		for loc_li in (0, 1, 2, 3, 4, 5, 6, 7, 8):
			cnt[loc_li] += rc[loc_li]
			by_l[loc_li] += qb[loc_li]
		k -= 1
	return (plans, ready, cnt, by_l, tot, lxs)
def power_round2(n):
	ws = get_world_size()
	w_cur = ws
	d = min(max_drones(), ws * ws)
	per_pw = 8 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_SUNFLOWERS)]
	global SUNFLOWER_PREBUILT_ROUND
	if SUNFLOWER_PREBUILT_ROUND != None:
		res = SUNFLOWER_PREBUILT_ROUND
		SUNFLOWER_PREBUILT_ROUND = None
		plans = []
		lxs = []
		ready = 0
		cnt = [0, 0, 0, 0, 0, 0, 0, 0, 0]
		by_l = ([], [], [], [], [], [], [], [], [])
		tot = 0
		for pl, rd, nz, ti, loc_lx in res:
			plans.append(pl)
			lxs.append(loc_lx)
			if rd > ready:
				ready = rd
			tot += ti
			for li, lc, rec in nz:
				cnt[li] += lc
				by_l[li].append(rec)
	else:
		sun_get_dxt2(ws)
		wb = sun_wet(n, d, ws)
		agg = sun_spawn(0, d, d, wb[0], wb[1])
		if wb[0][0] == 3 and wb[0][4] == 2:
			global SUNFLOWER_CHAIN_MAZE_DONE
			SUNFLOWER_CHAIN_MAZE_DONE = True
			return
		plans, ready, cnt, by_l, tot, lxs = agg
	if SUNFLOWER_POWER_TARGET == 0 and ws >= 16 and SNAKE_BOARD_SIZE != ws:
		dino_setup()
	d = len(plans)
	spd_r = 400 * 1.5 ** num_unlocked(Unlocks.Speed)
	act0_b = 200 / spd_r
	p0_zero = num_items(ITEM_POWER) < 1.0
	act = (act0_b / 2) * 1.03
	L = 9
	if SUNFLOWER_POWER_TARGET > 0:
		gain = num_items(ITEM_POWER) - d * 0.5 * (ready - get_time() + 3)
		L = 0
		while L < 9 and gain < SUNFLOWER_POWER_TARGET:
			gain += per_pw * cnt[L]
			L += 1
	else:
		cut_tot = tot
		while L > 0 and tot - cut_tot < 9:
			L -= 1
			cut_tot -= cnt[L]
		# post-Megafarm-1 6x6 round: stock + boosted cuts predicts whether power lasts to the
		# Carrots 4 round (the 8x8 maze runs dry otherwise); if not, cut one more petal level
		if ws == 6 and L < 9 and num_items(ITEM_POWER) + per_pw * cut_tot < 208:
			L += 1
	mz_asg = None
	mz_last = None
	if SUNFLOWER_CHAIN_MAZE_DATA != None and d == len(SUNFLOWER_CHAIN_MAZE_DATA[2]) and (d == MAZE_EXPECTED_GRID_SIDE * MAZE_EXPECTED_GRID_SIDE or d == 4):
		global SUNFLOWER_CHAIN_MAZE_DONE
		SUNFLOWER_CHAIN_MAZE_DONE = True
		st = SUNFLOWER_CHAIN_MAZE_DATA[2]
		if L == 9:
			mz_last = lxs
		else:
			mz_last = []
			for i in range(d):
				c = (0, 0)
				pl = plans[i]
				li = L - 1
				while li >= 0:
					r = pl[li]
					if r != None:
						c = r[-1]
						break
					li -= 1
				mz_last.append(c)
		gx = MAZE_EXPECTED_GRID_SIDE
		if d == 4:
			gx = 2
		gy = d // gx
		mz_asg = []
		used = {}
		for i in range(d):
			lx, ly = mz_last[i]
			j = (lx * gx // ws) + (ly * gy // ws) * gx
			if j < d and j not in used:
				mz_asg.append(j)
				used[j] = True
			else:
				mz_asg.append(-1)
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
				break
	est = 0.015 + d * 0.010
	if mz_asg != None:
		est += 0.03
	if d >= 16 and SUNFLOWER_POWER_TARGET > 0:
		est = 0.14
	if SNAKE_SETUP_WORKER_DRONES != None:
		dino_wait_setup()
	t_ref = get_time()
	T = [0]
	d_pad = 4
	if d <= 4:
		d_pad = 2
	now = t_ref + est + d_pad * act
	ts = []
	for iter_idx in range(d):
		ts.append(now)
	pe_d = -1
	pe_xy = None
	tv = 0
	if L > 0:
		bl0 = by_l[0]
		if bl0:
			t_b0 = now
			if d == 4:
				bc3 = -1.0
				for i, c12, c2, c3, pi0 in bl0:
					if c3 > bc3:
						bc3 = c3
						pe_d = i
						pe_xy, pe_alt = pi0
				dp = WRAP_DISTANCE_BY_SIZE[ws]
				t_b0 = now + (dp[get_pos_x() - pe_xy[0]] + dp[get_pos_y() - pe_xy[1]] + 5) * act
				T[0] = t_b0
				_npl0 = []
				for _q in plans[pe_d][0]:
					if _q != pe_xy:
						_npl0.append(_q)
				plans[pe_d][0] = _npl0
				cnt[0] -= 1
			for i, c12, c2, c3, pi0 in bl0:
				if i == pe_d:
					if _npl0:
						ts[i] = max(t_b0 + c12, pe_alt)
					else:
						ts[i] = t_b0
				else:
					ts[i] = max(t_b0 + c12, c3)
			tv = max(ts)
		T.append(tv)
		for li in range(1, L):
			bl = by_l[li]
			if bl:
				ntv = tv
				for i, c12, c2, c3, pi0 in bl:
					v = ts[i] + c12
					v2 = tv + c2
					if v2 > v:
						v = v2
					if c3 > v:
						v = c3
					ts[i] = v
					if v > ntv:
						ntv = v
				tv = ntv
			T.append(tv)
	mz = None
	if mz_asg != None:
		start_at = 0
		act0 = act0_b / 2
		dxt = WRAP_DISTANCE_BY_SIZE[w_cur]
		dyt = WRAP_DISTANCE_BY_SIZE[ws]
		for i in range(d):
			x = st[mz_asg[i]]
			lx, ly = mz_last[i]
			t = ts[i] + act0 * (dxt[x % ws - lx] + dyt[x // ws - ly])
			if t > start_at:
				start_at = t
	rem = get_time() - (t_ref + est)
	if rem > 0:
		if pe_d >= 0:
			T[0] += rem
		for li in range(1, len(T)):
			T[li] += rem
		if mz_asg != None:
			start_at += rem
	if mz_asg != None:
		mz = (mz_asg, SUNFLOWER_CHAIN_MAZE_DATA[0], SUNFLOWER_CHAIN_MAZE_DATA[1], st, start_at, SUNFLOWER_CHAIN_MAZE_DATA[3])
	P = [0]
	t0_b = get_time()
	p_off = 2.0
	if d == 4 and pe_d < 0:
		p_off = 8.5
	p_now = num_items(ITEM_POWER)
	br_b = d * spd_r / 3000.0
	p_acc = p_now - p_off
	if by_l[0] and cnt[0]:
		m0 = by_l[0][0][3]
		for b0 in by_l[0]:
			if b0[3] < m0:
				m0 = b0[3]
		if m0 > t0_b and (p0_zero or p_now < (m0 - t0_b) * br_b):
			t0_b = m0
			p_acc = -p_off
	for li in range(L):
		p_acc += cnt[li] * per_pw
		P.append(p_acc)
	if pe_d >= 0 and not cnt[0]:
		P[1] = 9999999.0
	if mz != None and d <= 4:
		global SUNFLOWER_WEIRD_START_STOCK
		SUNFLOWER_WEIRD_START_STOCK = num_items(ITEM_WEIRD_SUBSTANCE)
		a_sc = (plans, T, L, mz, P, t0_b, br_b, pe_d, pe_xy)
		hs_sc = []
		for si in range(1, d):
			h = spawn_drone(sun_cut2, si, d, a_sc)
			if h != None:
				hs_sc.append((h, False))
		r0 = sun_cut2(0, d, a_sc)
		mz_after_exp_live(r0, hs_sc, mz[1], mz[2], d, mz[5])
	else:
		fan(sun_cut2, 0, d, d, (plans, T, L, mz, P, t0_b, br_b, pe_d, pe_xy))
SUNFLOWER_POWER_TARGET = 0
SUNFLOWER_WEIRD_START_STOCK = 0
CARROTS_4_PLAN_INDEX = -1
def power_check():
	if not num_unlocked(UNLOCK_SUNFLOWERS):
		return
	farm_size = get_world_size()
	drone_cap = max_drones()
	if drone_cap == 1:
		if farm_size >= 4:
			if num_items(ITEM_POWER) < MINI_POWER_LOW_THRESHOLD:
				power_mini()
		return
	if farm_size < 6:
		return
	active_drones = drone_cap
	if farm_size < active_drones:
		active_drones = farm_size
	power_threshold = 50 * active_drones
	if active_drones <= 2:
		power_threshold = 20 * active_drones
	elif active_drones == 4:
		if farm_size == 8:
			power_threshold = 140
			pumpkin_level = num_unlocked(UNLOCK_PUMPKINS)
			if pumpkin_level == 2 or pumpkin_level >= 4:
				power_threshold = 180
			global PUMPKIN_CARROT_MULTIPLIER
			PUMPKIN_CARROT_MULTIPLIER = 1.26
			if pumpkin_level >= 4:
				if num_unlocked(Unlocks.Fertilizer) == 2:
					unlock(Unlocks.Fertilizer)
		elif farm_size == 12:
			power_threshold = 120
			global PUMPKIN_CARROT_MULTIPLIER
			PUMPKIN_CARROT_MULTIPLIER = 1.4
			if num_unlocked(UNLOCK_CACTUS) >= 2:
				power_threshold = 100
	elif drone_cap >= 16:
		power_threshold = 360
	maze_level = num_unlocked(Unlocks.Mazes)
	if farm_size >= 16 and num_unlocked(UNLOCK_CACTUS) < 3:
		power_threshold = 1500
	elif maze_level >= 4 or num_unlocked(Unlocks.Dinosaurs) >= 1:
		power_threshold = 100
	if maze_level >= 5:
		if num_items(ITEM_BONE):
			power_threshold = 115
		else:
			power_threshold = 145
	if num_items(ITEM_POWER) < power_threshold:
		global SUNFLOWER_POWER_TARGET
		global SUNFLOWER_CHAIN_MIXED_GOAL
		global SUNFLOWER_CHAIN_PLAN_INDEX
		global PUMPKIN_CHAIN_ROUNDS_LEFT
		if maze_level >= 5:
			if num_items(ITEM_BONE):
				SUNFLOWER_POWER_TARGET = 1020
			else:
				SUNFLOWER_POWER_TARGET = 1160
		elif active_drones == 4 and farm_size == 8:
			if num_unlocked(UNLOCK_CARROTS) < 4 and ACTIVE_UNLOCK_PLAN != None:
				global CARROTS_4_PLAN_INDEX
				if CARROTS_4_PLAN_INDEX < 0:
					for plan_step_idx in range(len(ACTIVE_UNLOCK_PLAN)):
						if ACTIVE_UNLOCK_PLAN[plan_step_idx][0] == UNLOCK_CARROTS and ACTIVE_UNLOCK_PLAN[plan_step_idx][1] == 4:
							CARROTS_4_PLAN_INDEX = plan_step_idx
							break
				if CARROTS_4_PLAN_INDEX >= 0:
					SUNFLOWER_CHAIN_PLAN_INDEX = CARROTS_4_PLAN_INDEX
					SUNFLOWER_CHAIN_MIXED_GOAL = set_need(ACTIVE_UNLOCK_PLAN, CARROTS_4_PLAN_INDEX)
			elif num_unlocked(UNLOCK_PUMPKINS) == 4 and num_unlocked(UNLOCK_EXPAND) == 5 and PUMPKIN_CHAIN_ROUNDS_LEFT == 0:
				pumpkin_mult = UNLOCK_LEVEL_MULTIPLIERS[4]
				expand_pumpkin_cost = get_cost(Unlocks.Expand)[Items.Pumpkin]
				pumpkin_rounds_needed = (expand_pumpkin_cost - num_items(Items.Pumpkin) + 64 * 6 * pumpkin_mult - 1) // (64 * 6 * pumpkin_mult)
				carrots_needed = max(64 * 2 * pumpkin_mult, pumpkin_rounds_needed * 64 * pumpkin_mult * 1.26)
				if pumpkin_rounds_needed >= 2 and num_items(Items.Carrot) >= carrots_needed:
					PUMPKIN_CHAIN_ROUNDS_LEFT = pumpkin_rounds_needed
		power_round()
		SUNFLOWER_POWER_TARGET = 0
		SUNFLOWER_CHAIN_MIXED_GOAL = None
		SUNFLOWER_CHAIN_PLAN_INDEX = -1
def fan(worker_fn, start_drone, end_drone, total_drones, job_arg):
	# job(i, d, a) on drones lo..hi-1: each drone hands the upper half of its range to a new drone,
	# so the last one starts after log2(d) spawns instead of d - 1
	worker_handles = []
	unspawned_ranges = []
	while end_drone - start_drone > 1:
		mid_drone = (start_drone + end_drone + 1) // 2
		drone_handle = spawn_drone(fan, worker_fn, mid_drone, end_drone, total_drones, job_arg)
		if drone_handle == None:
			unspawned_ranges.append((mid_drone, end_drone))
		else:
			worker_handles.append(drone_handle)
		end_drone = mid_drone
	worker_fn(start_drone, total_drones, job_arg)
	for fallback_range in unspawned_ranges:
		fan(worker_fn, fallback_range[0], fallback_range[1], total_drones, job_arg)
	for drone_handle in worker_handles:
		wait_for(drone_handle)
PUMPKIN_MIN_WATER_LEVEL = 0.2
PUMPKIN_CARROT_MULTIPLIER = 1.4
PUMPKIN_EXTRA_CARROT_CREDIT = 0
PUMPKIN_SHORT_MOVE_TABLE = None
PUMPKIN_SLICE_CACHE = {}
def pk_mk_loop(w, h, st, ds, x0, y0, has_g):
	dmap = {'N': (North, 0, 1, 1), 'E': (East, 1, 0, st), 'S': (South, 0, -1, -1), 'W': (West, -1, 0, -st)}
	dirs = []
	steps = []
	da = dirs.append
	sa = steps.append
	x = x0
	y = y0
	pos = x * st + y
	i = 0
	if has_g:
		z = [0, 0, 0, 0, 0, 0][:h]
		g = []
		for ix in range(w):
			g.append(list(z))
		for ch in ds:
			d, dx, dy, dp = dmap[ch]
			g[x][y] = i
			da(d)
			sa((i, pos, d))
			x += dx
			y += dy
			pos += dp
			i += 1
		return (g, dirs, steps)
	for ch in ds:
		d, dx, dy, dp = dmap[ch]
		da(d)
		sa((i, pos, d))
		pos += dp
		i += 1
	sa((i, pos, None))
	return (None, dirs, steps)
def pk_tab(table_kind):
	global PUMPKIN_SHORT_MOVE_TABLE
	if PUMPKIN_SHORT_MOVE_TABLE == None:
		PUMPKIN_SHORT_MOVE_TABLE = [None, None, None, None, None, None]
	table_entry = PUMPKIN_SHORT_MOVE_TABLE[table_kind]
	if table_entry != None:
		return table_entry
	if table_kind == 2:
		g, ld, ls = pk_mk_loop(6, 6, 8, 'NNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWW', 0, 0, True)
		table_entry = (36, 8, g, ld + ld, ls + ls, None, False)
	elif table_kind == 0:
		gp55 = PUMPKIN_SHORT_MOVE_TABLE[5]
		if gp55 == None:
			x6 = FAST_MOVE_X_STEPS[6]
			y6 = FAST_MOVE_Y_STEPS[6]
			yr = (y6[1], y6[2], y6[3], y6[4], y6[5], y6[0], y6[1], y6[2], y6[3], y6[4], y6[5])
			gp55 = [y6[0], y6[1], y6[2], y6[3], y6[4], y6[5]]
			ga = gp55.append
			for xd in (x6[1], x6[2], x6[4], x6[5]):
				for yd in yr:
					ga(xd + yd)
			for yd in (y6[1], y6[2], y6[3], y6[4], y6[5]):
				ga(yd)
			PUMPKIN_SHORT_MOVE_TABLE[5] = gp55
		g, ld, ls = pk_mk_loop(3, 6, 11, 'NNNNNEESWSESWSESWW', 0, 0, True)
		table_entry = (18, 11, g, ld + ld, ls + ls, gp55, False)
	else:
		gp49 = PUMPKIN_SHORT_MOVE_TABLE[4]
		if gp49 == None:
			x8 = FAST_MOVE_X_STEPS[8]
			y8 = FAST_MOVE_Y_STEPS[8]
			yr = (y8[5], y8[6], y8[7], y8[0], y8[1], y8[2], y8[3])
			gp49 = [y8[0], y8[1], y8[2], y8[3]]
			ga = gp49.append
			for xd in (x8[1], x8[2], x8[3], x8[5], x8[6], x8[7]):
				for yd in yr:
					ga(xd + yd)
			for yd in (y8[5], y8[6], y8[7]):
				ga(yd)
			PUMPKIN_SHORT_MOVE_TABLE[4] = gp49
		if table_kind == 1:
			g, ld, ls = pk_mk_loop(4, 4, 7, 'NNNEEESWWSEESWWW', 0, 0, True)
			table_entry = (16, 7, g, ld + ld, ls + ls, gp49, False)
		else:
			res = []
			for x0, y0, ds in ((0, 0, 'NNEESSWN'), (0, 2, 'SSEENNWS'), (2, 0, 'NNWWSSEN'), (2, 2, 'SSWWNNES')):
				u0, ld, ls = pk_mk_loop(3, 3, 7, ds, x0, y0, False)
				res.append((9, 7, None, ld, ls, gp49, True))
			table_entry = res
	PUMPKIN_SHORT_MOVE_TABLE[table_kind] = table_entry
	return table_entry
def pk_wait(merge_check_dir, pumpkin_carrot_cost, wait_seconds, harvest_on_timeout):
	wait_deadline = get_time() + wait_seconds
	hard_deadline = wait_deadline + 25.0
	while True:
		if can_harvest():
			if measure() == measure(merge_check_dir):
				harvest()
				return True
		if get_time() > wait_deadline:
			if num_items(ITEM_CARROT) < pumpkin_carrot_cost:
				if harvest_on_timeout and get_entity_type() == ENTITY_PUMPKIN:
					harvest()
				return False
			if get_time() > hard_deadline:
				return False
def pk_replant(current_crop, still_unripe, tile_entry, is_multi_round, initial_pumpkins, max_expected_pumpkins, replant_water_limit, is_small_farm, min_water_stock, use_fertilizer):
	if current_crop != ENTITY_DEAD_PUMPKIN:
		if is_multi_round:
			current_pumpkins = num_items(ITEM_PUMPKIN)
			if not (initial_pumpkins <= current_pumpkins < max_expected_pumpkins):
				return 0
		if current_crop:
			harvest()
		if get_ground_type() != GROUND_SOIL:
			till()
	if plant(ENTITY_PUMPKIN):
		tile_water = get_water()
		if use_fertilizer:
			if num_items(ITEM_FERTILIZER):
				if tile_water < 0.225:
					if num_items(ITEM_WATER) >= min_water_stock:
						use_item(ITEM_WATER)
				use_item(ITEM_FERTILIZER)
				return 2
		if tile_water < replant_water_limit:
			if is_small_farm:
				if num_items(ITEM_WATER) >= min_water_stock:
					use_item(ITEM_WATER)
			else:
				water_stock = num_items(ITEM_WATER)
				if water_stock >= 12:
					use_item(ITEM_WATER)
				elif water_stock:
					if tile_water < 0.25:
						use_item(ITEM_WATER)
		if still_unripe != None:
			still_unripe.append(tile_entry)
		return 1
	if not is_small_farm and e_3_t1_hi(16):
		if still_unripe != None:
			still_unripe.append(tile_entry)
		return 1
	return -1
def pk_job(drone_index, total_drones, rounds_left):
	global PUMPKIN_TO_CACTUS_ARGS
	global PUMPKIN_TO_CACTUS_12X12_ARGS
	farm_size = get_world_size()
	patch_loop_mode = 1
	harvester_drone = 0
	if total_drones == 2:
		patch_width = 3
		patch_height = 6
		patch_origin_x = drone_index * 3
		patch_origin_y = 0
		patch_tile_count, tile_coord_stride, tile_to_cycle_idx, cycle_step_dirs, cycle_tile_entries, local_move_table, skip_route_slice = pk_tab(0)
	elif total_drones == 4:
		if farm_size == 8:
			patch_width = 4
			patch_height = 4
			patch_tile_count, tile_coord_stride, tile_to_cycle_idx, cycle_step_dirs, cycle_tile_entries, local_move_table, skip_route_slice = pk_tab(1)
		else:
			patch_width = 6
			patch_height = 6
			patch_tile_count, tile_coord_stride, tile_to_cycle_idx, cycle_step_dirs, cycle_tile_entries, local_move_table, skip_route_slice = pk_tab(2)
		patch_origin_x = (drone_index % 2) * patch_width
		patch_origin_y = (drone_index // 2) * patch_height
	elif farm_size == 16:
		patch_width = 4
		patch_height = 4
		patch_slot_16 = PUMPKIN_16_DRONE_TILE_ORDER[drone_index]
		patch_origin_x = (patch_slot_16 % 4) * 4
		patch_origin_y = (patch_slot_16 // 4) * 4
		harvester_drone = 1
		patch_tile_count, tile_coord_stride, tile_to_cycle_idx, cycle_step_dirs, cycle_tile_entries, local_move_table, skip_route_slice = pk_tab(1)
	else:
		patch_slot_12 = drone_index
		if SUNFLOWER_DRONE_ORDER != None:
			patch_slot_12 = SUNFLOWER_DRONE_ORDER[drone_index]
			harvester_drone = 1
		patch_origin_x = (patch_slot_12 % 4) * 3
		patch_origin_y = (patch_slot_12 // 4) * 3
		start_x = get_pos_x()
		start_y = get_pos_y()
		orient_idx = 0
		if drone_index != harvester_drone:
			if sun_near(patch_origin_x + 2, patch_origin_x, start_x, 12):
				orient_idx = 2
			if sun_near(patch_origin_y + 2, patch_origin_y, start_y, 12):
				orient_idx += 1
		patch_tile_count, tile_coord_stride, tile_to_cycle_idx, cycle_step_dirs, cycle_tile_entries, local_move_table, skip_route_slice = pk_tab(3)[orient_idx]
		patch_loop_mode = 2
	pumpkin_seed_cost = get_cost(ENTITY_PUMPKIN)[ITEM_CARROT]
	cycle_start_idx = 0
	if patch_loop_mode == 1:
		start_x = get_pos_x()
		start_y = get_pos_y()
		rel_start_x = (start_x - patch_origin_x) % farm_size
		if rel_start_x < patch_width:
			entry_local_x = rel_start_x
		elif rel_start_x - patch_width + 1 < farm_size - rel_start_x:
			entry_local_x = patch_width - 1
		else:
			entry_local_x = 0
		rel_start_y = (start_y - patch_origin_y) % farm_size
		if rel_start_y < patch_height:
			entry_local_y = rel_start_y
		elif entry_local_x == 0:
			if rel_start_y - patch_height + 1 < farm_size - rel_start_y:
				entry_local_y = patch_height - 1
			else:
				entry_local_y = 0
		else:
			if rel_start_y - patch_height + 1 <= farm_size - rel_start_y:
				entry_local_y = patch_height - 1
			else:
				entry_local_y = 0
		cycle_start_idx = tile_to_cycle_idx[entry_local_x][entry_local_y]
	start_tile_entry = cycle_tile_entries[cycle_start_idx][1]
	go_n(patch_origin_x + start_tile_entry // tile_coord_stride, patch_origin_y + start_tile_entry % tile_coord_stride, farm_size)
	last_tile_idx = patch_tile_count - 1
	min_water_stock = 1
	if farm_size == 12:
		if num_unlocked(UNLOCK_MEGAFARM) >= 4:
			if num_unlocked(UNLOCK_EXPAND) == 6:
				min_water_stock = 125
	is_first_round = True
	while True:
		end_cycle_idx = pk_pass(patch_tile_count, last_tile_idx, min_water_stock, pumpkin_seed_cost, drone_index, farm_size, rounds_left, is_first_round, cycle_step_dirs, cycle_tile_entries, cycle_start_idx, local_move_table, skip_route_slice)
		is_first_round = False
		if rounds_left <= 1:
			if PUMPKIN_TO_CACTUS_12X12_ARGS != None:
				cactus_12_plan = b3_d12(drone_index, True)
				if drone_index == 0:
					go_n(1, 0, farm_size)
					if not pk_wait(South, pumpkin_seed_cost, 4.0, False):
						return 0
					if not buy(UNLOCK_CACTUS):
						return 0
					if not buy(UNLOCK_CACTUS):
						return 0
				else:
					if drone_index == 1:
						go_n(3, 2, farm_size)
					elif drone_index == 2:
						go_n(3, 10, farm_size)
					else:
						go_n(8, 5, farm_size)
					wait_deadline = get_time() + 12.0
					while num_unlocked(UNLOCK_CACTUS) < 2:
						if get_time() > wait_deadline:
							return 0
				if b3_job12(drone_index, total_drones, (PUMPKIN_TO_CACTUS_12X12_ARGS[0], PUMPKIN_TO_CACTUS_12X12_ARGS[1], PUMPKIN_TO_CACTUS_12X12_ARGS[2], cactus_12_plan)) == 0 and drone_index == 0:
					PUMPKIN_TO_CACTUS_12X12_ARGS = 0
				return 0
			if PUMPKIN_TO_CACTUS_ARGS == None:
				return 0
			if drone_index == harvester_drone:
				go_n(3, 0, farm_size)
				if not pk_wait(South, pumpkin_seed_cost, 2.5, False):
					return 0
				if num_items(ITEM_PUMPKIN) < 121544 or not buy(UNLOCK_CACTUS):
					return 0
			if b3_job16(drone_index, total_drones, PUMPKIN_TO_CACTUS_ARGS) == 0 and drone_index == 0:
				PUMPKIN_TO_CACTUS_ARGS = 0
			return 0
		rounds_left -= 1
		if drone_index == harvester_drone:
			merge_check_dir = South
			cycle_start_idx = 0
			if patch_loop_mode != 1 or end_cycle_idx < 0:
				go_n(0, 0, farm_size)
			else:
				end_tile_entry = cycle_tile_entries[end_cycle_idx][1]
				end_local_x = end_tile_entry // tile_coord_stride
				end_local_y = end_tile_entry % tile_coord_stride
				if end_local_x == 0 and end_local_y > 0:
					merge_check_dir = West
				elif end_local_y > 0:
					if end_local_x <= end_local_y:
						go_n(0, end_local_y, farm_size)
						end_cycle_idx = tile_to_cycle_idx[0][end_local_y]
						merge_check_dir = West
					else:
						go_n(end_local_x, 0, farm_size)
						end_cycle_idx = tile_to_cycle_idx[end_local_x][0]
				cycle_start_idx = end_cycle_idx
			if not pk_wait(merge_check_dir, pumpkin_seed_cost, 2.5, True):
				return 0
		else:
			if patch_loop_mode == 1 and end_cycle_idx >= 0:
				cycle_start_idx = end_cycle_idx
			else:
				first_tile_entry = cycle_tile_entries[0][1]
				go_n(patch_origin_x + first_tile_entry // tile_coord_stride, patch_origin_y + first_tile_entry % tile_coord_stride, farm_size)
				cycle_start_idx = 0
			wait_deadline = get_time() + 2.5
			hard_deadline = wait_deadline + 25.0
			while get_entity_type() == ENTITY_PUMPKIN:
				if get_time() > wait_deadline:
					if num_items(ITEM_CARROT) < pumpkin_seed_cost or get_time() > hard_deadline:
						return 0
def pk_mv(gxy, tc, ax, ay, gx, gy):
	if gxy != None:
		for d in gxy[tc - ax]:
			move(d)
		return (tc, ay)
	tx = tc // 8
	ty = tc % 8
	for d in gx[tx - ax]:
		move(d)
	for d in gy[ty - ay]:
		move(d)
	return (tx, ty)
def pk_pass(L, Lm1, wwg, seed, i, n, a, first, pdir_init, all_t2, start_at, gxy, nosl):
	p0 = num_items(ITEM_PUMPKIN)
	if nosl:
		ts = all_t2
		ps = pdir_init
	else:
		sk = L * 64 + start_at
		if sk in PUMPKIN_SLICE_CACHE:
			ts, ps = PUMPKIN_SLICE_CACHE[sk]
		else:
			ts = all_t2[start_at:start_at + L]
			ps = pdir_init[start_at:start_at + Lm1]
			PUMPKIN_SLICE_CACHE[sk] = (ts, ps)
	if first:
		todo = []
		tda = todo.append
		no_cr = not COMPANION_REQUESTS
		rem = Lm1
		for item in ts:
			e = get_entity_type()
			if e != ENTITY_PUMPKIN:
				if e == ENTITY_DEAD_PUMPKIN:
					if not plant(ENTITY_PUMPKIN):
						if n < 12 or not e_3_t1_hi(seed):
							return -1
				else:
					if e:
						if no_cr:
							harvest()
						elif e != ENTITY_GRASS:
							harvest()
					if num_items(ITEM_CARROT) < seed:
						if get_ground_type() != GROUND_SOIL:
							till()
						if n < 12 or not e_3_t1_hi(seed):
							return -1
					else:
						if get_ground_type() != GROUND_SOIL:
							till()
						if not plant(ENTITY_PUMPKIN):
							harvest()
							plant(ENTITY_PUMPKIN)
				if get_water() < PUMPKIN_MIN_WATER_LEVEL:
					if num_items(ITEM_WATER) >= wwg:
						use_item(ITEM_WATER)
				tda(item)
			elif not can_harvest():
				tda(item)
			if rem:
				loc_a, b, dm = item
				move(dm)
				rem -= 1
	else:
		for d_m in ps:
			if not plant(ENTITY_PUMPKIN):
				if n < 12 or not e_3_t1_hi(seed):
					return -1
			if get_water() < PUMPKIN_MIN_WATER_LEVEL:
				if num_items(ITEM_WATER) >= wwg:
					use_item(ITEM_WATER)
			move(d_m)
		if not plant(ENTITY_PUMPKIN):
			if n < 12 or not e_3_t1_hi(seed):
				return -1
		if get_water() < PUMPKIN_MIN_WATER_LEVEL:
			if num_items(ITEM_WATER) >= wwg:
				use_item(ITEM_WATER)
		todo = ts
	at, ax, d_at = ts[Lm1]
	ay = 0
	gx = None
	gy = None
	if gxy == None:
		ay = ax % 8
		ax = ax // 8
		gx = FAST_MOVE_X_STEPS[n]
		gy = FAST_MOVE_Y_STEPS[n]
	t0 = get_time()
	w_rep = 0.42
	if n == 6:
		w_rep = 0.25
	if n >= 16:
		if a <= 1:
			ft = 2.8
		else:
			ft = 3.6 - min(1.0, num_items(ITEM_FERTILIZER) / (a * 5.0))
	elif n == 12:
		if L > 16:
			ft = 3.0
			w_rep = 0.0
		else:
			r = a
			if r < 1:
				r = 1
			ft = 2.95 - min(1.1, max(0, num_items(ITEM_FERTILIZER) - 24) / (r * 4.0))
	elif n == 8:
		ft = 1.8
		if L == 16:
			ft = 2.2
	else:
		ft = 2.0
	tf = t0 + ft
	w_lt16 = n < 16
	a_pos = a > 0
	pk_hi = p0 + n * n * seed
	if not first:
		if d_at:
			nt = []
			for item in todo:
				move(d_at)
				a0, c0, d_at = item
				if can_harvest():
					continue
				e = get_entity_type()
				if e == ENTITY_PUMPKIN:
					nt.append(item)
				elif pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, False) < 0:
					return -1
			todo = nt
	lt = len(todo)
	if gxy != None:
		while lt > 1:
			if lt <= 3:
				if get_time() >= tf:
					break
			nt = []
			for item in todo:
				at, tc, d_at = item
				for d in gxy[tc - ax]:
					move(d)
				ax = tc
				if can_harvest():
					continue
				e = get_entity_type()
				if e == ENTITY_PUMPKIN:
					nt.append(item)
				elif pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, False) < 0:
					return -1
			todo = nt
			lt = len(todo)
	else:
		while lt > 1:
			if lt <= 3:
				if get_time() >= tf:
					break
			nt = []
			for item in todo:
				at, loc_tc, d_at = item
				tx = loc_tc // 8
				ty = loc_tc % 8
				for d in gx[tx - ax]:
					move(d)
				for d in gy[ty - ay]:
					move(d)
				ax = tx
				ay = ty
				if can_harvest():
					continue
				e = get_entity_type()
				if e == ENTITY_PUMPKIN:
					nt.append(item)
				elif pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, False) < 0:
					return -1
			todo = nt
			lt = len(todo)
	while lt > 1:
		nt = []
		for item in todo:
			at, tc, d_at = item
			ax, ay = pk_mv(gxy, tc, ax, ay, gx, gy)
			while True:
				if can_harvest():
					break
				e = get_entity_type()
				if e == ENTITY_PUMPKIN:
					if num_items(ITEM_FERTILIZER):
						if get_water() < 0.225:
							if num_items(ITEM_WATER) >= wwg:
								use_item(ITEM_WATER)
						use_item(ITEM_FERTILIZER)
						continue
					nt.append(item)
					break
				rc = pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, True)
				if rc == 2:
					continue
				if rc < 0:
					return -1
				break
		todo = nt
		lt = len(todo)
	if lt == 1:
		at, tc, d_at = todo[0]
		pk_mv(gxy, tc, ax, ay, gx, gy)
		while True:
			if can_harvest():
				return at
			e = get_entity_type()
			if e == ENTITY_PUMPKIN:
				if get_time() >= tf:
					if num_items(ITEM_FERTILIZER):
						use_item(ITEM_FERTILIZER)
			else:
				rc = pk_replant(e, None, None, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, get_time() >= tf)
				if rc < 0:
					return -1
				if rc == 0:
					return at
	return at
def pumpkin_round(goal):
	global PUMPKIN_TO_CACTUS_ARGS
	global PUMPKIN_TO_CACTUS_12X12_ARGS
	global SUNFLOWER_PREBUILT_ROUND
	global LAST_CACTUS_12X12_TIME
	global LAST_CACTUS_16X16_TIME
	# every drone returns once its columns have grown, so the field is one pumpkin by then
	mz_hclr()
	n = get_world_size()
	d = min(max_drones(), n * n)
	if d == 2:
		pk_tab(0)
	elif d == 4:
		if n == 8:
			pk_tab(1)
		else:
			pk_tab(2)
	elif n == 16:
		sun_get_dxt2(16)
		pk_tab(1)
	else:
		pk_tab(3)
	r = 0
	if d >= 2 and n >= 6:
	 # several rounds with the same drones: drone 0 harvests once the field has merged and
	 # the others replant as soon as their cells are cut
		per = n * n * 6 * lvl_mult(UNLOCK_PUMPKINS)
		pc = PUMPKIN_CARROT_MULTIPLIER
		if n >= 16:
			pc = 0.92
		elif n == 8 and d == 4:
			pc = 1.26
		elif n == 8 and d == 2:
			pc = 1.26
		elif n == 6:
			pc = 1.50
		r = (goal - num_items(ITEM_PUMPKIN) + per - 1) // per
		rc = (num_items(ITEM_CARROT) + PUMPKIN_EXTRA_CARROT_CREDIT) // (n * n * get_cost(ENTITY_PUMPKIN)[ITEM_CARROT] * pc)
		if rc < r:
			r = rc
			PUMPKIN_TO_CACTUS_ARGS = None
			PUMPKIN_TO_CACTUS_12X12_ARGS = None
	if r < 2:
		PUMPKIN_TO_CACTUS_ARGS = None
		PUMPKIN_TO_CACTUS_12X12_ARGS = None
	if r >= 2:
		fan(pk_job, 0, d, d, r)
	else:
		fan(pk_job, 0, d, d, 0)
	if PUMPKIN_TO_CACTUS_12X12_ARGS == 0:
		if get_entity_type() != ENTITY_CACTUS:
			go_n(0, 0, n)
		harvest()
		LAST_CACTUS_12X12_TIME = get_time()
	elif PUMPKIN_TO_CACTUS_ARGS == 0:
	 # the cactus rounds ran on in pk_job: their last harvest, once every drone is back
		if get_entity_type() != ENTITY_CACTUS:
			go_n(0, 0, n)
		harvest()
		LAST_CACTUS_16X16_TIME = get_time()
	elif get_entity_type() == ENTITY_PUMPKIN:
		p0 = num_items(ITEM_PUMPKIN)
		harvest()
		if n == 16 and num_items(ITEM_PUMPKIN) - p0 >= 10000:
			LAST_CACTUS_16X16_TIME = get_time()
		elif n == 12 and num_items(ITEM_PUMPKIN) - p0 >= 5000:
			global LAST_CACTUS_12X12_TIME
			LAST_CACTUS_12X12_TIME = get_time()
def bd_cells_n():
	if get_world_size() == 12 and drones() == 4:
		return CACTUS_12X12_TILE_COUNT
	# cactus in one round of the 3-wide band layout, for yield estimates (cells squared times the
	# cactus multiplier): the field less the empty diagonals, plus a connector in each and less
	# the cell left empty beside each connector that is not in a corner
	world_size = get_world_size()
	cactus_tile_count = world_size * world_size
	empty_diagonal_sum = 3
	while empty_diagonal_sum <= 2 * world_size - 2:
		if empty_diagonal_sum <= world_size - 1:
			cactus_tile_count -= empty_diagonal_sum
		else:
			cactus_tile_count -= 2 * world_size - 2 - empty_diagonal_sum
		if empty_diagonal_sum != world_size - 1:
			cactus_tile_count -= 1
		empty_diagonal_sum += 4
	return cactus_tile_count
ENTITY_CACTUS = Entities.Cactus
CACTUS_12X12_TILE_COUNT = 111
LAST_CACTUS_12X12_TIME = -99.0
LAST_CACTUS_16X16_TIME = -99.0
def b3_mk_fj(tile_count, encoded_layout, world_size):
	hex_to_int = HEX_CHAR_TO_INT
	char_to_dir = DIR_CHAR_TO_DIRECTION
	smaller_neighbor_1 = []
	smaller_neighbor_2 = []
	dir_to_smaller_1 = []
	dir_to_smaller_2 = []
	smaller_neighbor_count = []
	larger_neighbor_1 = []
	larger_neighbor_2 = []
	dir_to_larger_1 = []
	dir_to_larger_2 = []
	larger_neighbor_count = []
	tile_coords = []
	offset_dir_smaller_1 = tile_count + tile_count
	offset_dir_smaller_2 = offset_dir_smaller_1 + tile_count
	offset_smaller_count = offset_dir_smaller_2 + tile_count
	offset_larger_1 = offset_smaller_count + tile_count
	offset_larger_2 = offset_larger_1 + tile_count
	offset_dir_larger_1 = offset_larger_2 + tile_count
	offset_dir_larger_2 = offset_dir_larger_1 + tile_count
	offset_larger_count = offset_dir_larger_2 + tile_count
	offset_coords = offset_larger_count + tile_count
	for ch in encoded_layout[:tile_count]:
		smaller_neighbor_1.append(hex_to_int[ch])
	for ch in encoded_layout[tile_count:offset_dir_smaller_1]:
		smaller_neighbor_2.append(hex_to_int[ch])
	for ch in encoded_layout[offset_dir_smaller_1:offset_dir_smaller_2]:
		dir_to_smaller_1.append(char_to_dir[ch])
	for ch in encoded_layout[offset_dir_smaller_2:offset_smaller_count]:
		dir_to_smaller_2.append(char_to_dir[ch])
	for ch in encoded_layout[offset_smaller_count:offset_larger_1]:
		smaller_neighbor_count.append(hex_to_int[ch])
	for ch in encoded_layout[offset_larger_1:offset_larger_2]:
		larger_neighbor_1.append(hex_to_int[ch])
	for ch in encoded_layout[offset_larger_2:offset_dir_larger_1]:
		larger_neighbor_2.append(hex_to_int[ch])
	for ch in encoded_layout[offset_dir_larger_1:offset_dir_larger_2]:
		dir_to_larger_1.append(char_to_dir[ch])
	for ch in encoded_layout[offset_dir_larger_2:offset_larger_count]:
		dir_to_larger_2.append(char_to_dir[ch])
	for ch in encoded_layout[offset_larger_count:offset_coords]:
		larger_neighbor_count.append(hex_to_int[ch])
	offset_external_flags = offset_coords + offset_dir_smaller_1
	coord_char_idx = offset_coords
	while coord_char_idx < offset_external_flags:
		tile_coords.append((hex_to_int[encoded_layout[coord_char_idx]] - 4, hex_to_int[encoded_layout[coord_char_idx + 1]] - 4))
		coord_char_idx += 2
	has_external_neighbor = None
	if len(encoded_layout) > offset_external_flags:
		has_external_neighbor = []
		for ch in encoded_layout[offset_external_flags:]:
			has_external_neighbor.append(ch == '1')
	x_step_table = FAST_MOVE_X_STEPS[world_size]
	y_step_table = FAST_MOVE_Y_STEPS[world_size]
	step_distances = []
	step_paths = []
	for from_x, from_y in tile_coords:
		dist_row = []
		path_row = []
		for to_x, to_y in tile_coords:
			dx = to_x - from_x
			dy = to_y - from_y
			if dx:
				if dy:
					move_steps = x_step_table[dx] + y_step_table[dy]
				else:
					move_steps = x_step_table[dx]
			else:
				move_steps = y_step_table[dy]
			dist_row.append(len(move_steps))
			path_row.append(move_steps)
		step_distances.append(dist_row)
		step_paths.append(path_row)
	return (smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, step_distances, has_external_neighbor, step_paths)
def b3_d12(i, cl0):
	if i == 1:
		fjs = None
		if not cl0:
			fjs = (b3_mk_fj(6, '701233701233WWWWSWWWWWSW11111162348912359aNEENNNEEEEEE211222445464747584100011', 12),)
		wf = (3, 2, ())
		sx = 9
		sy = 0
	elif i == 0:
		fj0 = b3_mk_fj(5, '6234812348SWSSSWWSSS211115012350127EEENNEEENE11112665646454410001', 12)
		if cl0:
			fjs = (fj0,)
		else:
			fjs = (fj0, b3_mk_fj(6, '72358a123498SWWSSSWWWWWW211222601233601233EEEEENEEEEEN111111443424140413100011', 12))
		wf = (1, 8, (STEPS_NORTH_4,))
		sx = 7
		sy = 10
	elif i == 2:
		fjs = (b3_mk_fj(8, '4c35567e4345567eSSSWSSSSSWWWSSSS122111118a9204569ba1235dNNNNNNNNEEEEEENE22222212486657564746454411100001', 12),)
		wf = (1, 4, ())
		sx = 0
		sy = 1
	else:
		fjs = (b3_mk_fj(8, '125b76de924c37ebSSSSSSSSWSWWWWWW21222222801a225480142255NNNNENNNNNNEENNE11121112686766465665645510010011', 12),)
		wf = (9, 4, ())
		sx = 10
		sy = 3
	if cl0:
		return (None, None, None, fjs, sx, sy, wf, wf)
	if i == 2:
		wf = (1, 4, (STEPS_NORTH_4, (East, East, North, North)))
	ax, ay, acs, ms, jm = ((1, 1, 'SS,E,N,W,W,S,W,S,E,S,W,WN,N,W,W,W,WW,E,S,E,S,E,E,WS', '891011;981111ES;ba0111EENN;101110EENN', ((2, 11, 9, 5), (10, 11, 11, 6))), (7, 3, 'W,S,E,E,S,E,S,E,WW,W,W,WW,E,N,W,W,N,E,NN,ES,N,E,WN,W,W,N,E,WW,EN', '451111;541111ES;631111ES;721110ES;321111WWWW;411111ES', ((5, 0, 11, 6),)), (0, 1, 'N,EE,EN,W,N,WW,S,E,N,N,W,N,EN,E,N,WW,E,N,EN,EN,S,E,SS,EN,W,W', '491111;3a1111WN;181111WWSS;271111ES;361111ES', ((0, 5, 15, 8),)), (11, 1, 'WN,E,N,W,W,N,N,W,N,W,N,W,W,N,E,SS,ES,ES,EE,E,N,N,W,N,W,N,E,ES', 'a71111;671111WWWW;581111WN;761111EESS;851111ES', ((11, 6, 15, 8),)))[i]
	ac_l, mids = b3_dec(acs, ms)
	return ((ax, ay, ac_l), mids, jm, fjs, sx, sy, wf, wf)
def b3_dec(encoded_plant_moves, encoded_mid_stops):
	char_to_dir = DIR_CHAR_TO_DIRECTION
	hex_to_int = HEX_CHAR_TO_INT
	plant_move_groups = []
	current_moves = []
	for move_char in encoded_plant_moves:
		if move_char == ',':
			plant_move_groups.append(current_moves)
			current_moves = []
		else:
			current_moves.append(char_to_dir[move_char])
	plant_move_groups.append(current_moves)
	mid_sort_stops = []
	char_idx = 0
	mid_str_len = len(encoded_mid_stops)
	while char_idx < mid_str_len:
		stop_x = hex_to_int[encoded_mid_stops[char_idx]]
		stop_y = hex_to_int[encoded_mid_stops[char_idx + 1]]
		check_east = encoded_mid_stops[char_idx + 2] == '1'
		check_north = encoded_mid_stops[char_idx + 3] == '1'
		check_west = encoded_mid_stops[char_idx + 4] == '1'
		check_south = encoded_mid_stops[char_idx + 5] == '1'
		char_idx += 6
		moves_from_prev = []
		while char_idx < mid_str_len and encoded_mid_stops[char_idx] != ';':
			moves_from_prev.append(char_to_dir[encoded_mid_stops[char_idx]])
			char_idx += 1
		char_idx += 1
		mid_sort_stops.append((stop_x, stop_y, check_east, check_north, check_west, check_south, moves_from_prev))
	return (plant_move_groups, mid_sort_stops)
def b3_r0_16(drone_index):
	plant_start_x, plant_start_y, encoded_plant_moves, encoded_mid_stops, zone_header = ((14, 10, 'N,E,NN,N,N,WS,WS,W,S,E,E,WS', 'dc1111;cd1011WN;eb1111EESS;fe0111ENNN', None), (4, 1, 'E,WS,WW,W,W,EN,ENN,E,WS,E,E,WS', '321111;231101WN;411111EESS;101110WWWS;c11111WWWWWN', None), (1, 9, 'WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS,E', '541111;451111WN;361111WN;271111WN;181111WN', None), (2, 11, 'E,WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS', '671111;581111WN;491111WN;3a1111WN;2b1101WN', None), (11, 1, 'NE,W,W,NE,W,W,NE,W,W,NE,W,W,NE,W', '761111;851111ES;941111ES;a31111ES;b21111ES', None), (4, 13, 'E,WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS', '891111;7a1111WN;6b1111WN;5c1111WN;4d1011WN', None), (13, 3, 'NE,WW,E,N,WW,E,N,WW,E,N,WW,E,N,W', '981111;a71111ES;b61111ES;c51111ES;d41111ES', None), (9, 13, 'WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS,E', 'd80111;c91111WN;ba1111WN;ab1111WN;9c1111WN', None), (8, 13, 'W,EN,W,W,EN,NNN,W,EN,W,W,EN', '631111;721110ES;7e1111SSSS;8d1111ES', None), (0, 6, 'S,E,S,E,WW,S,S,S', '', (0, 1, 11, 6)), (10, 0, 'W,N,W,N,SS,W,W,W', '', (5, 0, 11, 6)), (0, 14, 'S,E,S,E,WW,S,S,S', '', (0, 9, 11, 6)), (14, 3, 'E,S,W,ES,S,W,W,WN,E,WS', 'e31111', (15, 2, 9, 5)), (1, 15, 'E,S,E,S,NN,E,E,E', '', (6, 15, 11, 6)), (15, 5, 'N,W,N,W,EE,N,N,N', '', (15, 10, 11, 6)), (9, 15, 'E,S,E,S,NN,E,E,E', '', (14, 15, 11, 6)))[drone_index]
	plant_move_groups, mid_sort_stops = b3_dec(encoded_plant_moves, encoded_mid_stops)
	return ((plant_start_x, plant_start_y, plant_move_groups), mid_sort_stops, zone_header)
def b3_wc_16(drone_index):
	hex_to_int = HEX_CHAR_TO_INT
	encoded_coords = ('dcfd', '3220', '183644', '3a58', '7694a2', '5c7a', '98b6c4', '9cbac8', '637e', '01042415', '50808291', '0c0a2c1d', 'c1e3e0f1', '2f3d5f', 'e7faf5', 'afefbd')[drone_index]
	weird_tiles = []
	char_idx = 0
	while char_idx < len(encoded_coords):
		weird_tiles.append((hex_to_int[encoded_coords[char_idx]], hex_to_int[encoded_coords[char_idx + 1]]))
		char_idx += 2
	return weird_tiles
def b3_fj16(zone_type):
	tile_count, encoded_layout = ((6, '701233701233SSSSWSSSSSWS11111112358a623498NNNNNNENNEEE211222444546475748'), (6, '701233701233WWWWSWWWWWSW11111162348912359aNEENNNEEEEEE211222445464747584'), (5, '1234862348SSWWWWSWWW211115012750123NNNENNNNEE111124443423222'), (6, '72358a123498SWWSSSWWWWWW211222601233601233EEEEENEEEEEN111111443424140413'), (6, '12348972359aSSSSSSWSSWWW211222601233601233NNNNNENNNNNE111111444342414031'))[zone_type]
	return b3_mk_fj(tile_count, encoded_layout, 16)
def b3_gt1(water_level, latest_ready_time):
	ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_gt(water_level, min_water_level, latest_ready_time):
	if water_level < min_water_level:
		min_water_level = water_level
	ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + min_water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_pk_gt(should_track_water, target_water, min_water_level, latest_ready_time):
	if should_track_water:
		water_level = get_water()
		if water_level < target_water:
			if num_items(ITEM_WATER):
				use_item(ITEM_WATER)
				water_level = get_water()
		if water_level < min_water_level:
			min_water_level = water_level
		ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + min_water_level)
	else:
		ready_time = get_time() + 1.0
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_pk_wm(need_w, wm):
	if need_w:
		w = get_water()
		if w < wm:
			return w
	return wm
def b3_pk_mv(last, end_m, d1, d2):
	if not last or end_m == 2:
		move(d1)
	elif end_m == 1:
		move(d2)
def b3_pk(cnt, gt, can_wat, is_r0, d_hi, d_lo, d_bk):
	e_cac = ENTITY_CACTUS
	i_wat = ITEM_WATER
	end_m = 0
	d_hb = d_lo
	if cnt > 20:
		cnt -= 20
		end_m = 2
	elif cnt > 10:
		cnt -= 10
		end_m = 1
		if d_hi == East:
			d_hb = West
		else:
			d_hb = South
	pd = False
	wm = 0.0
	wt0 = 0.0
	if is_r0:
		if can_wat:
			wt0 = 0.14
	cm1 = cnt - 1
	cm2 = cnt - 2
	cm3 = cnt - 3
	for s in range(cnt):
		last = s == cm1
		need_w = is_r0 or cnt > 5 or s >= cm3
		wt = wt0
		if need_w:
			if can_wat:
				if last or (cnt <= 5 and s >= cm2):
					st = num_items(i_wat)
					if last:
						if st >= 15:
							wt = 0.55
						elif cnt == 2 and st >= 4:
							wt = 0.55
						elif st >= 3:
							wt = 0.25
					elif cnt == 2:
						if st >= 3:
							wt = 0.35
					elif st >= 20:
						wt = 0.28
		plant(e_cac)
		if need_w:
			w = get_water()
			if wt > 0.0:
				if w < wt:
					if num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
			wm = w
		v = measure()
		if pd:
			if v <= 3:
				swap(d_lo)
				plant(e_cac)
				wm = b3_pk_wm(need_w, wm)
				swap(d_bk)
				plant(e_cac)
				wm = b3_pk_wm(need_w, wm)
				pd = False
				move(d_hi)
				plant(e_cac)
				gt = b3_pk_gt(need_w, wt, wm, gt)
				b3_pk_mv(last, end_m, d_lo, d_hb)
				continue
			else:
				swap(d_bk)
				plant(e_cac)
				wm = b3_pk_wm(need_w, wm)
				v = measure()
				pd = False
		if last:
			hi_t = 5
			lo_t = 9
		else:
			hi_t = 6
			lo_t = 3
		if v >= hi_t:
			swap(d_hi)
			plant(e_cac)
			wm = b3_pk_wm(need_w, wm)
			move(d_lo)
			plant(e_cac)
			gt = b3_pk_gt(need_w, wt, wm, gt)
			b3_pk_mv(last, end_m, d_hi, d_bk)
		elif v <= lo_t:
			swap(d_lo)
			plant(e_cac)
			wm = b3_pk_wm(need_w, wm)
			move(d_hi)
			plant(e_cac)
			gt = b3_pk_gt(need_w, wt, wm, gt)
			b3_pk_mv(last, end_m, d_lo, d_hb)
		else:
			move(d_lo)
			plant(e_cac)
			gt = b3_pk_gt(need_w, wt, wm, gt)
			move(d_hi)
			pd = True
	return gt
def b3_pk_f5(dir_toward_larger, dir_toward_smaller, step_back_dir):
	cactus_entity = ENTITY_CACTUS
	plant(cactus_entity)
	cactus_size = measure()
	has_pending_mid = False
	if cactus_size >= 6:
		swap(dir_toward_larger)
		plant(cactus_entity)
		move(dir_toward_smaller)
		plant(cactus_entity)
		move(dir_toward_larger)
	elif cactus_size <= 3:
		swap(dir_toward_smaller)
		plant(cactus_entity)
		move(dir_toward_larger)
		plant(cactus_entity)
		move(dir_toward_smaller)
	else:
		move(dir_toward_smaller)
		plant(cactus_entity)
		move(dir_toward_larger)
		has_pending_mid = True
	plant(cactus_entity)
	cactus_size = measure()
	already_placed_pair = False
	if has_pending_mid:
		if cactus_size <= 3:
			swap(dir_toward_smaller)
			plant(cactus_entity)
			swap(step_back_dir)
			plant(cactus_entity)
			swap(dir_toward_larger)
			plant(cactus_entity)
			already_placed_pair = True
		else:
			swap(step_back_dir)
			plant(cactus_entity)
			cactus_size = measure()
	if not already_placed_pair:
		if cactus_size >= 5:
			swap(dir_toward_larger)
			plant(cactus_entity)
			swap(dir_toward_smaller)
			plant(cactus_entity)
		else:
			swap(dir_toward_smaller)
			plant(cactus_entity)
			swap(dir_toward_larger)
			plant(cactus_entity)
def b3_f3_u2(t2, go_after, x0, y0):
	while get_time() < t2:
		continue
	c_pre = num_items(ITEM_CACTUS)
	use_item(ITEM_WEIRD_SUBSTANCE, 2)
	if go_after:
		go_n(x0, y0, 16)
	return c_pre
def b3_pk_f3(r, rm1, gt, w0_r, wf_sh, rl, need_go, x0, y0):
	if r < rm1:
		go_after = need_go
		if need_go:
			if gt - get_time() >= 0.018:
				go_n(x0, y0, 16)
				go_after = False
		ws_now = num_items(ITEM_WEIRD_SUBSTANCE)
		t1 = gt - 0.008
		if ws_now < 102000:
			if get_time() > t1:
				dw = w0_r - ws_now
				if dw >= 28:
					return b3_f3_u2(gt + 0.025, go_after, x0, y0)
				if ws_now < 95000:
					if dw >= 27:
						return b3_f3_u2(gt + 0.025, go_after, x0, y0)
					if dw >= 25:
						if ws_now < 85000:
							if ws_now < 2500 * r + 12000:
								return b3_f3_u2(gt + 0.025, go_after, x0, y0)
			if ws_now < 95000:
				if rl < 2:
					if r < 9:
						if not wf_sh:
							return b3_f3_u2(gt + 0.025, go_after, x0, y0)
					elif r >= 34:
						if ws_now < 73000:
							return b3_f3_u2(gt + 0.025, go_after, x0, y0)
				elif r >= 37:
					if ws_now < 73000:
						return b3_f3_u2(gt + 0.025, go_after, x0, y0)
		while get_time() < t1:
			continue
		use_item(ITEM_WEIRD_SUBSTANCE)
		t2 = gt + 0.025
		while get_time() < t2:
			continue
		c_pre = num_items(ITEM_CACTUS)
		use_item(ITEM_WEIRD_SUBSTANCE)
		if go_after:
			go_n(x0, y0, 16)
		return c_pre
	t3 = gt + 0.062
	while get_time() < t3:
		continue
	return 0
def b3_f2w(target_water):
	water_level = get_water()
	if water_level < target_water:
		return b3_wt(water_level)
	return water_level
def b3_pk_f2(latest_ready_time, dir_toward_larger, dir_toward_smaller, step_back_dir, reverse_larger_dir):
	has_pending_mid = False
	target_water = 0.0
	if num_items(ITEM_WATER) >= 3:
		target_water = 0.25
	plant(ENTITY_CACTUS)
	min_water_level = b3_f2w(target_water)
	cactus_size = measure()
	if cactus_size >= 6:
		swap(dir_toward_larger)
		plant(ENTITY_CACTUS)
		move(dir_toward_smaller)
		plant(ENTITY_CACTUS)
		exit_move_dir = dir_toward_larger
	elif cactus_size <= 3:
		swap(dir_toward_smaller)
		plant(ENTITY_CACTUS)
		move(dir_toward_larger)
		plant(ENTITY_CACTUS)
		exit_move_dir = dir_toward_smaller
	else:
		move(dir_toward_smaller)
		plant(ENTITY_CACTUS)
		exit_move_dir = dir_toward_larger
		has_pending_mid = True
	latest_ready_time = b3_gt(b3_f2w(target_water), min_water_level, latest_ready_time)
	move(exit_move_dir)
	target_water = 0.0
	water_stock = num_items(ITEM_WATER)
	if water_stock >= 4:
		target_water = 0.44
	elif water_stock >= 3:
		target_water = 0.25
	plant(ENTITY_CACTUS)
	min_water_level = b3_f2w(target_water)
	cactus_size = measure()
	if has_pending_mid:
		if cactus_size <= 3:
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			move(dir_toward_larger)
			plant(ENTITY_CACTUS)
			latest_ready_time = b3_gt(b3_f2w(target_water), min_water_level, latest_ready_time)
			move(reverse_larger_dir)
			return latest_ready_time
		swap(step_back_dir)
		plant(ENTITY_CACTUS)
		cactus_size = measure()
	if cactus_size >= 5:
		swap(dir_toward_larger)
		plant(ENTITY_CACTUS)
		move(dir_toward_smaller)
		plant(ENTITY_CACTUS)
		exit_move_dir = step_back_dir
	else:
		swap(dir_toward_smaller)
		plant(ENTITY_CACTUS)
		move(dir_toward_larger)
		plant(ENTITY_CACTUS)
		exit_move_dir = reverse_larger_dir
	latest_ready_time = b3_gt(b3_f2w(target_water), min_water_level, latest_ready_time)
	move(exit_move_dir)
	return latest_ready_time
def b3_fix_mid(check_east, check_north, check_west, check_south):
	while True:
		center_size = measure()
		if center_size == None:
			plant(ENTITY_CACTUS)
			center_size = measure()
		while center_size == None or center_size > 9:
			center_size = measure()
		west_size = center_size
		if check_west:
			west_size = measure(West)
			while west_size == None or west_size > 9:
				west_size = measure(West)
		south_size = center_size
		if check_south:
			south_size = measure(South)
			while south_size == None or south_size > 9:
				south_size = measure(South)
		if west_size > south_size:
			if west_size > center_size:
				swap(West)
				continue
		elif south_size > center_size:
			swap(South)
			continue
		east_size = center_size
		if check_east:
			east_size = measure(East)
			while east_size == None or east_size > 9:
				east_size = measure(East)
		north_size = center_size
		if check_north:
			north_size = measure(North)
			while north_size == None or north_size > 9:
				north_size = measure(North)
		if east_size < north_size:
			if east_size < center_size:
				swap(East)
				continue
		elif north_size < center_size:
			swap(North)
			continue
		break
def b3_srt(center_size, west_size, south_size, east_size, north_size):
	if west_size > south_size:
		if west_size > center_size:
			swap(West)
			swap_temp = center_size
			center_size = west_size
			west_size = swap_temp
	elif south_size > center_size:
		swap(South)
		swap_temp = center_size
		center_size = south_size
		south_size = swap_temp
	if east_size < north_size:
		if east_size < center_size:
			swap(East)
			swap_temp = center_size
			center_size = east_size
			east_size = swap_temp
			if west_size > south_size:
				if west_size > center_size:
					swap(West)
					swap_temp = center_size
					center_size = west_size
					west_size = swap_temp
					if north_size < center_size:
						swap(North)
						swap_temp = center_size
						center_size = north_size
						north_size = swap_temp
						if south_size > center_size:
							swap(South)
							swap_temp = center_size
							center_size = south_size
							south_size = swap_temp
			elif south_size > center_size:
				swap(South)
				swap_temp = center_size
				center_size = south_size
				south_size = swap_temp
				if north_size < center_size:
					swap(North)
					swap_temp = center_size
					center_size = north_size
					north_size = swap_temp
					if west_size > center_size:
						swap(West)
						swap_temp = center_size
						center_size = west_size
						west_size = swap_temp
	elif north_size < center_size:
		swap(North)
		swap_temp = center_size
		center_size = north_size
		north_size = swap_temp
		if west_size > south_size:
			if west_size > center_size:
				swap(West)
				swap_temp = center_size
				center_size = west_size
				west_size = swap_temp
				if east_size < center_size:
					swap(East)
					swap_temp = center_size
					center_size = east_size
					east_size = swap_temp
					if south_size > center_size:
						swap(South)
						swap_temp = center_size
						center_size = south_size
						south_size = swap_temp
		elif south_size > center_size:
			swap(South)
			swap_temp = center_size
			center_size = south_size
			south_size = swap_temp
			if east_size < center_size:
				swap(East)
				swap_temp = center_size
				center_size = east_size
				east_size = swap_temp
				if west_size > center_size:
					swap(West)
					swap_temp = center_size
					center_size = west_size
					west_size = swap_temp
	return (center_size, west_size, south_size, east_size, north_size)
def b3_fm2():
	center_size = measure()
	west_size = measure(West)
	while west_size == None:
		west_size = measure(West)
	south_size = measure(South)
	while south_size == None:
		south_size = measure(South)
	east_size = measure(East)
	while east_size == None:
		east_size = measure(East)
	north_size = measure(North)
	while north_size == None:
		north_size = measure(North)
	b3_srt(center_size, west_size, south_size, east_size, north_size)
def b3_fm3():
	while True:
		center_size = measure()
		west_size = measure(West)
		while west_size == None:
			west_size = measure(West)
		south_size = measure(South)
		while south_size == None:
			south_size = measure(South)
		if west_size > south_size:
			if west_size > center_size:
				swap(West)
				continue
		elif south_size > center_size:
			swap(South)
			continue
		east_size = measure(East)
		while east_size == None:
			east_size = measure(East)
		north_size = measure(North)
		while north_size == None:
			north_size = measure(North)
		if east_size < north_size:
			if east_size < center_size:
				swap(East)
				continue
		elif north_size < center_size:
			swap(North)
			continue
		break
def b3_fm_nw():
	while True:
		center_size = measure()
		south_size = measure(South)
		while south_size == None:
			south_size = measure(South)
		if south_size > center_size:
			swap(South)
			continue
		east_size = measure(East)
		while east_size == None:
			east_size = measure(East)
		north_size = measure(North)
		while north_size == None:
			north_size = measure(North)
		if east_size < north_size:
			if east_size < center_size:
				swap(East)
				continue
		elif north_size < center_size:
			swap(North)
			continue
		break
def b3_fm_nn():
	while True:
		center_size = measure()
		west_size = measure(West)
		while west_size == None:
			west_size = measure(West)
		south_size = measure(South)
		while south_size == None:
			south_size = measure(South)
		if west_size > south_size:
			if west_size > center_size:
				swap(West)
				continue
		elif south_size > center_size:
			swap(South)
			continue
		east_size = measure(East)
		while east_size == None:
			east_size = measure(East)
		if east_size < center_size:
			swap(East)
			continue
		break
def b3_fm_ne():
	while True:
		center_size = measure()
		west_size = measure(West)
		while west_size == None:
			west_size = measure(West)
		south_size = measure(South)
		while south_size == None:
			south_size = measure(South)
		if west_size > south_size:
			if west_size > center_size:
				swap(West)
				continue
		elif south_size > center_size:
			swap(South)
			continue
		north_size = measure(North)
		while north_size == None:
			north_size = measure(North)
		if north_size < center_size:
			swap(North)
			continue
		break
def b3_fm_ns():
	while True:
		center_size = measure()
		west_size = measure(West)
		while west_size == None:
			west_size = measure(West)
		if west_size > center_size:
			swap(West)
			continue
		east_size = measure(East)
		while east_size == None:
			east_size = measure(East)
		north_size = measure(North)
		while north_size == None:
			north_size = measure(North)
		if east_size < north_size:
			if east_size < center_size:
				swap(East)
				continue
		elif north_size < center_size:
			swap(North)
			continue
		break
def b3_rm(d):
	v = measure(d)
	while v == None or v > 9:
		v = measure(d)
	return v
def b3_cj_fix_r0(k, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl):
	nl2 = NL[k] > 1
	jl0 = L0[k]
	dl0 = LD0[k]
	if nl2:
		jl1 = L1[k]
		dl1 = LD1[k]
	nu2 = NU[k] > 1
	ju0 = U0[k]
	du0 = UD0[k]
	if nu2:
		ju1 = U1[k]
		du1 = UD1[k]
	h = measure()
	while True:
		z0 = b3_rm(dl0)
		V[jl0] = z0
		z1 = -1
		if nl2:
			z1 = b3_rm(dl1)
			V[jl1] = z1
		if z0 >= z1:
			if z0 > h:
				swap(dl0)
				V[jl0] = h
				h = z0
				if jl0 < m:
					wl[jl0] = True
				continue
		elif z1 > h:
			swap(dl1)
			V[jl1] = h
			h = z1
			if jl1 < m:
				wl[jl1] = True
			continue
		v0 = b3_rm(du0)
		V[ju0] = v0
		v1 = 10
		if nu2:
			v1 = b3_rm(du1)
			V[ju1] = v1
		if v0 <= v1:
			if v0 < h:
				swap(du0)
				V[ju0] = h
				h = v0
				if ju0 < m:
					wl[ju0] = True
				continue
		elif v1 < h:
			swap(du1)
			V[ju1] = h
			h = v1
			if ju1 < m:
				wl[ju1] = True
			continue
		break
	V[k] = h
def b3_1l2u_hi(dl, du1, du2, c, l, u1, u2):
	if l > c:
		swap(dl)
		t = c
		c = l
		l = t
	if u1 <= u2:
		if u1 < c:
			swap(du1)
			t = c
			c = u1
			u1 = t
			if l > c:
				swap(dl)
				t = c
				c = l
				l = t
				if u2 < c:
					swap(du2)
					t = c
					c = u2
					u2 = t
	elif u2 < c:
		swap(du2)
		t = c
		c = u2
		u2 = t
		if l > c:
			swap(dl)
			t = c
			c = l
			l = t
			if u1 < c:
				swap(du1)
				t = c
				c = u1
				u1 = t
	return (c, l, u1, u2)
def b3_1l2u_lo(dl, du1, du2, c, l, u1, u2):
	if l < c:
		swap(dl)
		t = c
		c = l
		l = t
	if u1 >= u2:
		if u1 > c:
			swap(du1)
			t = c
			c = u1
			u1 = t
			if l < c:
				swap(dl)
				t = c
				c = l
				l = t
				if u2 > c:
					swap(du2)
					t = c
					c = u2
					u2 = t
	elif u2 > c:
		swap(du2)
		t = c
		c = u2
		u2 = t
		if l < c:
			swap(dl)
			t = c
			c = l
			l = t
			if u1 > c:
				swap(du1)
				t = c
				c = u1
				u1 = t
	return (c, l, u1, u2)
def b3_jcr_j5(d_hi, d_in, va, vb, vc, vd, ve, vf, zdx, mv0):
	if ve < vf:
		b3_mv2(d_hi)
		return 2
	if not (vb >= ve <= vd):
		b3_mv3(d_hi)
		return 0
	if not (vc >= vd <= zdx):
		b3_mv3(d_hi)
		move(d_in)
		return 3
	if not (va >= vb <= vc):
		b3_mv4(d_hi)
		return 4
	if mv0:
		return 5
	return -1
def b3_mv2(d):
	move(d)
	move(d)
def b3_mv3(d):
	move(d)
	move(d)
	move(d)
def b3_mv4(d):
	move(d)
	move(d)
	move(d)
	move(d)
def b3_jc_rep(d_hi, d_lo, d_in, d_out, mv0, va, vb, vc, vd, ve, vf, vg, vh, zdx, v6, v7, neg):
	if not (vh <= vg <= vf):
		move(d_hi)
		cur = 1
	else:
		cur = b3_jcr_j5(d_hi, d_in, va, vb, vc, vd, ve, vf, zdx, mv0)
		if cur < 0:
			return
	while True:
		if cur <= 1:
			if cur:
				if vh > vg:
					swap(d_lo)
					tmp = vg
					vg = vh
					vh = tmp
				if vf < vg:
					swap(d_hi)
					tmp = vg
					vg = vf
					vf = tmp
					if vh > vg:
						swap(d_lo)
						tmp = vg
						vg = vh
						vh = tmp
				if v7 > vh:
					move(d_lo)
					cur = 5
				elif ve < vf:
					move(d_hi)
					cur = 2
				elif not (vb >= ve <= vd):
					b3_mv2(d_hi)
					cur = 0
				elif not (vc >= vd <= zdx):
					b3_mv2(d_hi)
					move(d_in)
					cur = 3
				elif not (va >= vb <= vc):
					b3_mv3(d_hi)
					cur = 4
				elif mv0:
					move(d_lo)
					cur = 5
				else:
					return
			else:
				ve, vf, vb, vd = b3_1l2u_hi(d_lo, d_hi, d_in, ve, vf, vb, vd)
				if vg > vf:
					move(d_lo)
					cur = 2
				elif not (vc >= vd <= zdx):
					move(d_in)
					cur = 3
				elif not (va >= vb <= vc):
					move(d_hi)
					cur = 4
				elif vh > vg:
					b3_mv2(d_lo)
					cur = 1
				elif mv0:
					b3_mv3(d_lo)
					cur = 5
				else:
					return
		elif cur <= 3:
			if cur == 2:
				if vg > vf:
					swap(d_lo)
					tmp = vf
					vf = vg
					vg = tmp
				if ve < vf:
					swap(d_hi)
					tmp = vf
					vf = ve
					ve = tmp
					if vg > vf:
						swap(d_lo)
						tmp = vf
						vf = vg
						vg = tmp
				if vh > vg:
					move(d_lo)
					cur = 1
				elif not (vb >= ve <= vd):
					move(d_hi)
					cur = 0
				elif not (vc >= vd <= zdx):
					move(d_hi)
					move(d_in)
					cur = 3
				elif not (va >= vb <= vc):
					b3_mv2(d_hi)
					cur = 4
				elif mv0:
					b3_mv2(d_lo)
					cur = 5
				else:
					return
			else:
				while True:
					if ve > vd:
						swap(d_out)
						tmp = vd
						vd = ve
						ve = tmp
					vc = measure(d_hi)
					zdx = measure(d_in)
					if neg:
						vc = -vc
						zdx = -zdx
					if vc <= zdx:
						if vc < vd:
							swap(d_hi)
							tmp = vd
							vd = vc
							vc = tmp
							continue
					elif zdx < vd:
						swap(d_in)
						tmp = vd
						vd = zdx
						zdx = tmp
						continue
					break
				if not (vf <= ve <= vb):
					move(d_out)
					cur = 0
				elif vg > vf:
					move(d_out)
					move(d_lo)
					cur = 2
				elif not (va >= vb <= vc):
					move(d_out)
					move(d_hi)
					cur = 4
				elif vh > vg:
					move(d_out)
					b3_mv2(d_lo)
					cur = 1
				elif mv0:
					move(d_out)
					b3_mv3(d_lo)
					cur = 5
				else:
					return
		else:
			if cur == 4:
				vb, ve, va, vc = b3_1l2u_hi(d_lo, d_hi, d_in, vb, ve, va, vc)
				if not (vf <= ve <= vd):
					move(d_lo)
					cur = 0
				elif vg > vf:
					b3_mv2(d_lo)
					cur = 2
				elif not (vc >= vd <= zdx):
					move(d_lo)
					move(d_in)
					cur = 3
				elif vh > vg:
					b3_mv3(d_lo)
					cur = 1
				elif mv0:
					b3_mv4(d_lo)
					cur = 5
				else:
					return
			else:
				mv0 = False
				v7 = measure(d_lo)
				while v7 == None:
					v7 = measure(d_lo)
				v6 = measure(d_in)
				while v6 == None:
					v6 = measure(d_in)
				if neg:
					v7 = -v7
					v6 = -v6
				while True:
					if v7 > vh:
						swap(d_lo)
						vh = v7
					elif vg <= v6:
						if vg < vh:
							swap(d_hi)
							tmp = vh
							vh = vg
							vg = tmp
						else:
							break
					elif v6 < vh:
						swap(d_in)
						vh = v6
					else:
						break
					v7 = measure(d_lo)
					v6 = measure(d_in)
					if neg:
						v7 = -v7
						v6 = -v6
				if vf < vg:
					move(d_hi)
					cur = 1
				else:
					cur = b3_jcr_j5(d_hi, d_in, va, vb, vc, vd, ve, vf, zdx, False)
					if cur < 0:
						return
def b3_jw1(can_water, latest_ready_time):
	water_level = get_water()
	if water_level < 0.12:
		if can_water:
			if num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				water_level = get_water()
	ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_jw2(can_water, latest_ready_time):
	water_level = get_water()
	if water_level < 0.26:
		if can_water:
			if num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				water_level = get_water()
	if water_level > 0.45:
		ready_time = get_time() + 0.36900369003690037
	else:
		ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_jw3(can_water, latest_ready_time):
	water_level = get_water()
	if water_level < 0.34:
		if can_water:
			if num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				water_level = get_water()
			elif water_level < 0.22:
				if num_items(ITEM_WATER) >= 3:
					use_item(ITEM_WATER)
					water_level = get_water()
	if water_level > 0.40:
		ready_time = get_time() + 0.3968253968253968
	else:
		ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_jc_fast_hi(d_hi, d_lo, d_in, d_out, gt, can_wat):
	f_done = False
	g_done = False
	plant(ENTITY_CACTUS)
	v1 = measure()
	if v1 <= 4:
		ve = v1
		swap(d_out)
		plant(ENTITY_CACTUS)
		v1 = measure()
		if v1 >= 5:
			zdx = v1
			swap(d_in)
			plant(ENTITY_CACTUS)
			vc = measure()
			swap(d_hi)
		else:
			vc = v1
			swap(d_hi)
			plant(ENTITY_CACTUS)
			zdx = measure()
			swap(d_in)
	else:
		zdx = v1
		swap(d_in)
		plant(ENTITY_CACTUS)
		v1 = measure()
		if v1 <= 4:
			ve = v1
			swap(d_out)
			plant(ENTITY_CACTUS)
			vc = measure()
			swap(d_hi)
		else:
			vc = v1
			swap(d_hi)
			plant(ENTITY_CACTUS)
			ve = measure()
			swap(d_out)
	gt = b3_gt1(get_water(), gt)
	plant(ENTITY_CACTUS)
	vd = measure()
	vd, ve, vc, zdx = b3_1l2u_hi(d_out, d_hi, d_in, vd, ve, vc, zdx)
	move(d_out)
	if ve <= 3:
		vf = ve
		swap(d_lo)
		f_done = True
		plant(ENTITY_CACTUS)
		ve = measure()
	move(d_hi)
	plant(ENTITY_CACTUS)
	va = measure()
	swap(d_hi)
	plant(ENTITY_CACTUS)
	vb = measure()
	vb, ve, va, vc = b3_1l2u_hi(d_lo, d_hi, d_in, vb, ve, va, vc)
	move(d_lo)
	if f_done:
		ve, vf, vb, vd = b3_1l2u_hi(d_lo, d_hi, d_in, ve, vf, vb, vd)
	move(d_lo)
	if not f_done:
		plant(ENTITY_CACTUS)
		v1 = measure()
		if v1 <= 2:
			vg = v1
			swap(d_lo)
			g_done = True
			plant(ENTITY_CACTUS)
			vf = measure()
		else:
			vf = v1
	elif vf <= 2:
		vg = vf
		swap(d_lo)
		g_done = True
		plant(ENTITY_CACTUS)
		vf = measure()
	gt = b3_jw1(can_wat, gt)
	if vf > ve:
		swap(d_hi)
		tmp = ve
		ve = vf
		vf = tmp
	move(d_lo)
	if not g_done:
		plant(ENTITY_CACTUS)
		vg = measure()
	gt = b3_jw2(can_wat, gt)
	if vg > vf:
		swap(d_hi)
		tmp = vf
		vf = vg
		vg = tmp
	move(d_lo)
	plant(ENTITY_CACTUS)
	vh = measure()
	gt = b3_jw3(can_wat, gt)
	v7 = measure(d_lo)
	v6 = measure(d_in)
	mv0 = True
	if v7 != None:
		if v6 != None:
			mv0 = False
			while True:
				if v7 > vh:
					swap(d_lo)
					vh = v7
				elif vg <= v6:
					if vg < vh:
						swap(d_hi)
						tmp = vh
						vh = vg
						vg = tmp
					else:
						break
				elif v6 < vh:
					swap(d_in)
					vh = v6
				else:
					break
				v7 = measure(d_lo)
				v6 = measure(d_in)
	if mv0:
		v7 = -1
		v6 = 10
	b3_jc_rep(d_hi, d_lo, d_in, d_out, mv0, va, vb, vc, vd, ve, vf, vg, vh, zdx, v6, v7, False)
	return gt
def b3_jc_fast_lo(d_hi, d_lo, d_in, d_out, gt, can_wat):
	f_done = False
	g_done = False
	plant(ENTITY_CACTUS)
	v1 = measure()
	if v1 >= 5:
		ve = v1
		swap(d_out)
		plant(ENTITY_CACTUS)
		v1 = measure()
		if v1 <= 4:
			zdx = v1
			swap(d_in)
			plant(ENTITY_CACTUS)
			vc = measure()
			swap(d_lo)
		else:
			vc = v1
			swap(d_lo)
			plant(ENTITY_CACTUS)
			zdx = measure()
			swap(d_in)
	else:
		zdx = v1
		swap(d_in)
		plant(ENTITY_CACTUS)
		v1 = measure()
		if v1 >= 5:
			ve = v1
			swap(d_out)
			plant(ENTITY_CACTUS)
			vc = measure()
			swap(d_lo)
		else:
			vc = v1
			swap(d_lo)
			plant(ENTITY_CACTUS)
			ve = measure()
			swap(d_out)
	gt = b3_gt1(get_water(), gt)
	plant(ENTITY_CACTUS)
	vd = measure()
	vd, ve, vc, zdx = b3_1l2u_lo(d_out, d_lo, d_in, vd, ve, vc, zdx)
	move(d_out)
	if ve >= 6:
		vf = ve
		swap(d_hi)
		f_done = True
		plant(ENTITY_CACTUS)
		ve = measure()
	move(d_lo)
	plant(ENTITY_CACTUS)
	va = measure()
	swap(d_lo)
	plant(ENTITY_CACTUS)
	vb = measure()
	vb, ve, va, vc = b3_1l2u_lo(d_hi, d_lo, d_in, vb, ve, va, vc)
	move(d_hi)
	if f_done:
		ve, vf, vb, vd = b3_1l2u_lo(d_hi, d_lo, d_in, ve, vf, vb, vd)
	move(d_hi)
	if not f_done:
		plant(ENTITY_CACTUS)
		v1 = measure()
		if v1 >= 7:
			vg = v1
			swap(d_hi)
			g_done = True
			plant(ENTITY_CACTUS)
			vf = measure()
		else:
			vf = v1
	elif vf >= 7:
		vg = vf
		swap(d_hi)
		g_done = True
		plant(ENTITY_CACTUS)
		vf = measure()
	gt = b3_jw1(can_wat, gt)
	if vf < ve:
		swap(d_lo)
		tmp = ve
		ve = vf
		vf = tmp
	move(d_hi)
	if not g_done:
		plant(ENTITY_CACTUS)
		vg = measure()
	gt = b3_jw2(can_wat, gt)
	if vg < vf:
		swap(d_lo)
		tmp = vf
		vf = vg
		vg = tmp
	move(d_hi)
	plant(ENTITY_CACTUS)
	vh = measure()
	gt = b3_jw3(can_wat, gt)
	v7 = measure(d_in)
	v6 = measure(d_hi)
	mv0 = True
	if v7 != None:
		if v6 != None:
			mv0 = False
			while True:
				if v7 >= vg:
					if v7 > vh:
						swap(d_in)
						vh = v7
					elif v6 < vh:
						swap(d_hi)
						vh = v6
					else:
						break
				elif vg > vh:
					swap(d_lo)
					tmp = vh
					vh = vg
					vg = tmp
				elif v6 < vh:
					swap(d_hi)
					vh = v6
				else:
					break
				v7 = measure(d_in)
				v6 = measure(d_hi)
	if mv0:
		v7 = -1
		v6 = 10
	b3_jc_rep(d_lo, d_hi, d_in, d_out, mv0, -va, -vb, -vc, -vd, -ve, -vf, -vg, -vh, -zdx, -v7, -v6, True)
	return gt
def b3_cj_sort_fj(zone_header, sort_zone_data, world_size):
	start_x, start_y, total_tracked_tiles, sortable_count = zone_header
	smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, step_distances, unused_external_flags, step_paths = sort_zone_data
	cactus_sizes = []
	needs_recheck = []
	for init_idx in range(total_tracked_tiles):
		cactus_sizes.append(-1)
	for init_idx in range(sortable_count):
		needs_recheck.append(False)
	go_n(start_x, start_y, world_size)
	b3_cj_fix_r0(0, smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, sortable_count, cactus_sizes, needs_recheck)
	current_idx = 0
	for tile_idx in range(1, sortable_count):
		for move_dir in step_paths[current_idx][tile_idx]:
			move(move_dir)
		current_idx = tile_idx
		b3_cj_fix_r0(tile_idx, smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, sortable_count, cactus_sizes, needs_recheck)
	while True:
		next_tile_idx = -1
		best_distance = 999
		distances_from_cur = step_distances[current_idx]
		for tile_idx in range(sortable_count):
			if needs_recheck[tile_idx]:
				candidate_distance = distances_from_cur[tile_idx]
				if candidate_distance < best_distance:
					center_size = cactus_sizes[tile_idx]
					if cactus_sizes[smaller_neighbor_1[tile_idx]] > center_size:
						best_distance = candidate_distance
						next_tile_idx = tile_idx
					elif cactus_sizes[smaller_neighbor_2[tile_idx]] > center_size:
						best_distance = candidate_distance
						next_tile_idx = tile_idx
					elif cactus_sizes[larger_neighbor_1[tile_idx]] < center_size:
						best_distance = candidate_distance
						next_tile_idx = tile_idx
					elif cactus_sizes[larger_neighbor_2[tile_idx]] < center_size:
						best_distance = candidate_distance
						next_tile_idx = tile_idx
					else:
						needs_recheck[tile_idx] = False
		if next_tile_idx < 0:
			break
		needs_recheck[next_tile_idx] = False
		for move_dir in step_paths[current_idx][next_tile_idx]:
			move(move_dir)
		current_idx = next_tile_idx
		b3_cj_fix_r0(next_tile_idx, smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, sortable_count, cactus_sizes, needs_recheck)
def b3_wg0(latest_ready_time):
	ready_time = get_time() + 0.2564102564102564 / (0.2564102564102564 + get_water())
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_wgw(latest_ready_time, water_threshold):
	water_level = get_water()
	if water_level < water_threshold:
		if num_items(ITEM_WATER) >= 4:
			use_item(ITEM_WATER)
			water_level = get_water()
	ready_time = get_time() + 0.2564102564102564 / (0.2564102564102564 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time
def b3_s3_12(center_size, south_size, west_size, north_size):
	if south_size > west_size:
		if south_size > center_size:
			swap(South)
			swap_temp = center_size
			center_size = south_size
			south_size = swap_temp
	elif west_size > center_size:
		swap(West)
		swap_temp = center_size
		center_size = west_size
		west_size = swap_temp
	if north_size < center_size:
		swap(North)
		swap_temp = center_size
		center_size = north_size
		north_size = swap_temp
		if south_size > west_size:
			if south_size > center_size:
				swap(South)
				swap_temp = center_size
				center_size = south_size
				south_size = swap_temp
		elif west_size > center_size:
			swap(West)
			swap_temp = center_size
			center_size = west_size
			west_size = swap_temp
	return (center_size, south_size, west_size, north_size)
def b3_p2_12(dir_toward_larger, dir_toward_smaller):
	plant(ENTITY_CACTUS)
	if measure() >= 5:
		swap(dir_toward_larger)
		plant(ENTITY_CACTUS)
		swap(dir_toward_smaller)
	else:
		swap(dir_toward_smaller)
		plant(ENTITY_CACTUS)
		swap(dir_toward_larger)
def b3_wl12_fn(m, fj, ks, V, wl, cur, use_ext):
	L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, EXT, JMOVD = fj
	wdir = False
	while True:
		best = -1
		bd = 999
		row_l = JLEN[cur]
		for k, l0k, l1k, u0k, u1k in ks:
			if wl[k]:
				dd = row_l[k]
				if dd < bd:
					if wdir:
						pn = k < cur
					else:
						pn = k > cur
					if pn:
						dd += 20
						if dd >= bd:
							continue
					h = V[k]
					if V[l0k] <= h <= V[u0k]:
						if V[l1k] <= h <= V[u1k]:
							wl[k] = False
							continue
					bd = dd
					best = k
		if best < 0:
			break
		if best > cur:
			wdir = True
		elif best < cur:
			wdir = False
		for md in JMOVD[cur][best]:
			move(md)
		cur = best
		wl[cur] = False
		do_ext = False
		if use_ext:
			if EXT[cur]:
				do_ext = True
		if do_ext:
			b3_cj_fix_r0(cur, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl)
		else:
			h = V[cur]
			lj0 = L0[cur]
			dl0 = LD0[cur]
			lj1 = L1[cur]
			dl1 = LD1[cur]
			uj0 = U0[cur]
			du0 = UD0[cur]
			uj1 = U1[cur]
			du1 = UD1[cur]
			while True:
				z0 = V[lj0]
				z1 = V[lj1]
				if z0 >= z1:
					if z0 > h:
						swap(dl0)
						V[lj0] = h
						h = z0
						if lj0 < m:
							wl[lj0] = True
				elif z1 > h:
					swap(dl1)
					V[lj1] = h
					h = z1
					if lj1 < m:
						wl[lj1] = True
				v0 = V[uj0]
				v1 = V[uj1]
				if v0 <= v1:
					if v0 < h:
						swap(du0)
						V[uj0] = h
						h = v0
						if uj0 < m:
							wl[uj0] = True
						continue
				elif v1 < h:
					swap(du1)
					V[uj1] = h
					h = v1
					if uj1 < m:
						wl[uj1] = True
					continue
				break
			V[cur] = h
def b3_run_mids(mids, n):
	m0 = mids[0]
	go_n(m0[0], m0[1], n)
	b3_fix_mid(m0[2], m0[3], m0[4], m0[5])
	for km in range(1, len(mids)):
		m = mids[km]
		for md in m[6]:
			move(md)
		b3_fix_mid(m[2], m[3], m[4], m[5])
def b3_do_wc16(i, n):
	for cx, cy in b3_wc_16(i):
		go_n(cx, cy, n)
		if num_items(ITEM_WEIRD_SUBSTANCE) >= 1:
			if get_entity_type() == ENTITY_CACTUS:
				use_item(ITEM_WEIRD_SUBSTANCE)
def b3_w75(da, db):
	move(da)
	wx = get_water()
	if wx < 0.75:
		use_item(ITEM_WATER, (0.75 - wx) // 0.25 + 1)
	move(db)
def b3_w14(x0, y0, n):
	go_n(x0, y0, n)
	move(West)
	ws_d14 = get_water()
	if ws_d14 < 0.85:
		if num_items(ITEM_WATER) >= 4:
			nw = (0.85 - ws_d14) // 0.25 + 1
			if nw > 3:
				nw = 3
			use_item(ITEM_WATER, nw)
def b3_r4_mid(is_i0):
	if is_i0:
		b3_fm_ne()
		b3_mv3(West)
		move(South)
	else:
		b3_fm_ns()
		move(East)
		b3_mv3(North)
def b3_r4_end(is_i0):
	move(West)
	move(North)
	if is_i0:
		b3_fm_nn()
	else:
		b3_fm_nw()
	b3_mv2(East)
	b3_mv2(South)
	b3_fm3()
def b3_r5_tail(w5):
	b3_fm3()
	move(East)
	move(South)
	b3_fm_ns()
	b3_mv4(South)
	b3_fm3()
	if w5:
		b3_w75(West, East)
	move(East)
	move(South)
	b3_fm3()
def b3_pl_cac():
	current_crop = get_entity_type()
	if current_crop != ENTITY_CACTUS:
		if get_ground_type() != GROUND_SOIL:
			till()
		elif current_crop != None:
			till()
			till()
		plant(ENTITY_CACTUS)
def b3_12_sw(smaller_side_size, larger_side_size, swap_dir):
	if smaller_side_size > larger_side_size:
		swap(swap_dir)
		return (larger_side_size, smaller_side_size)
	return (smaller_side_size, larger_side_size)
def b3_12_mn(center_size, neighbor_a_size, neighbor_b_size, neighbor_a_dir, neighbor_b_dir):
	if neighbor_a_size < neighbor_b_size:
		if neighbor_a_size < center_size:
			swap(neighbor_a_dir)
			return (neighbor_a_size, center_size, neighbor_b_size)
	elif neighbor_b_size < center_size:
		swap(neighbor_b_dir)
		return (neighbor_b_size, neighbor_a_size, center_size)
	return (center_size, neighbor_a_size, neighbor_b_size)
def b3_12_c3(dir_slot_a, dir_slot_b, dir_slot_c, prefer_large_for_a):
	slot_a_filled = False
	slot_b_filled = False
	slot_c_filled = False
	for plant_step in (0, 1, 2):
		plant(ENTITY_CACTUS)
		cactus_size = measure()
		if prefer_large_for_a:
			fits_slot_a = cactus_size >= 6
			fits_slot_b = cactus_size <= 4
		else:
			fits_slot_a = cactus_size <= 3
			fits_slot_b = cactus_size >= 5
		if not slot_a_filled and fits_slot_a:
			swap(dir_slot_a)
			slot_a_filled = True
		elif not slot_b_filled and (fits_slot_b or (slot_a_filled and slot_c_filled)):
			swap(dir_slot_b)
			slot_b_filled = True
		elif not slot_c_filled:
			swap(dir_slot_c)
			slot_c_filled = True
		else:
			swap(dir_slot_a)
			slot_a_filled = True
	plant(ENTITY_CACTUS)
def b3_12_g0(d_mv, prev, d_sw, gt):
	move(d_mv)
	plant(ENTITY_CACTUS)
	gt = b3_wg0(gt)
	v = measure()
	prev, v = b3_12_sw(prev, v, d_sw)
	return (prev, v, gt)
def b3_12_gw(d_mv, prev, d_sw, thr, gt):
	move(d_mv)
	plant(ENTITY_CACTUS)
	gt = b3_wgw(gt, thr)
	v = measure()
	prev, v = b3_12_sw(prev, v, d_sw)
	return (prev, v, gt)
def b3_12_pf2(dh, dl):
	b3_p2_12(dh, dl)
	plant(ENTITY_CACTUS)
	b3_fm2()
def b3_12_pf3(dh, dl):
	b3_p2_12(dh, dl)
	plant(ENTITY_CACTUS)
	b3_fm3()
def b3_job12(i, d, a):
	n = 12
	if len(a) == 4:
		wmodes, cl0, buy_m2, pre12 = a
		ac, mids, jmeta, fjs, sx, sy, wf, wp = pre12
	else:
		wmodes, cl0, buy_m2 = a
		ac, mids, jmeta, fjs, sx, sy, wf, wp = b3_d12(i, cl0)
	ks0 = None
	if fjs:
		f0 = fjs[0]
		f0_0, f0_1, f0_2, f0_3, f0_4, f0_5, f0_6, f0_7, f0_8, f0_9 = f0[0], f0[1], f0[2], f0[3], f0[4], f0[5], f0[6], f0[7], f0[8], f0[9]
		ks0 = []
		for k in range(len(f0_0)):
			ks0.append((k, f0_0[k], f0_1[k], f0_5[k], f0_6[k]))
	R = len(wmodes)
	e_cac = ENTITY_CACTUS
	i_wat = ITEM_WATER
	i_ws = ITEM_WEIRD_SUBSTANCE
	i_cac = ITEM_CACTUS
	w0 = num_items(i_ws)
	x0, y0 = ((1, 0), (3, 2), (3, 10), (8, 5))[i]
	c_pre = 0
	rm1 = R - 1
	for r in range(R):
		if r > 0:
			if i != 0:
				while num_items(i_cac) == c_pre:
					continue
		wm = wmodes[r]
		gt = 0.0
		if cl0 or r > 0:
			if i == 0:
				if r == 0:
					go_n(1, 0, n)
				b3_12_c3(West, East, North, False)
				b3_fm_ns()
				b3_mv2(West)
				b3_mv2(South)
				b3_12_c3(North, West, South, True)
				b3_fm_ne()
				b3_mv3(West)
				move(South)
				b3_p2_12(East, South)
				plant(e_cac)
				move(West)
				move(North)
				gt = b3_jc_fast_lo(East, West, South, North, gt, False)
				go_n(8, 9, n)
				b3_fm_nn()
				b3_mv4(East)
				plant(e_cac)
				gt = b3_wg0(gt)
				v4 = measure()
				v4, v3, gt = b3_12_g0(North, v4, South, gt)
				v3, v2, gt = b3_12_g0(North, v3, South, gt)
				v2, v1, gt = b3_12_gw(East, v2, West, 0.15, gt)
				v1, v0, gt = b3_12_gw(East, v1, West, 0.22, gt)
				V = [v0, v1, v2, v3, v4, -1, 10, -1, 10]
				wl = [False, True, True, True, True]
				b3_cj_fix_r0(0, f0_0, f0_1, f0_2, f0_3, f0_4, f0_5, f0_6, f0_7, f0_8, f0_9, 5, V, wl)
				b3_wl12_fn(5, f0, ks0, V, wl, 0, True)
			elif i == 1:
				if r == 0:
					go_n(3, 2, n)
				b3_pk_f5(East, South, North)
				b3_fm2()
				move(West)
				b3_mv4(North)
				move(North)
				b3_p2_12(North, West)
				b3_p2_12(East, South)
				plant(e_cac)
				h = measure()
				w = measure(West)
				s = measure(South)
				e = measure(East)
				nn = measure(North)
				h, w, s, e, nn = b3_srt(h, w, s, e, nn)
				for iter_idx in range(3):
					move(East)
					move(South)
					b3_p2_12(East, South)
					plant(e_cac)
					w = s
					nn = e
					h = measure()
					s = measure(South)
					e = measure(East)
					h, w, s, e, nn = b3_srt(h, w, s, e, nn)
					if iter_idx == 0 and wm:
						use_item(i_ws)
				move(East)
				move(South)
				plant(e_cac)
				gt = get_time() + 1.0
				move(East)
				move(South)
				gt = b3_jc_fast_hi(East, West, North, South, gt, False)
				go_n(7, 2, n)
				b3_fm_ns()
				b3_mv4(West)
				b3_fm3()
			elif i == 2:
				if r == 0:
					go_n(3, 10, n)
				b3_p2_12(North, West)
				b3_pk_f5(East, South, North)
				b3_fm3()
				move(West)
				move(North)
				b3_fm3()
				if wm:
					use_item(i_ws)
				move(West)
				b3_mv3(South)
				b3_pk_f5(North, West, East)
				b3_fm3()
				move(East)
				move(South)
				b3_fm3()
				b3_mv2(West)
				b3_mv2(South)
				plant(e_cac)
				v8 = measure()
				swap(North)
				plant(e_cac)
				v9 = measure()
				swap(East)
				plant(e_cac)
				v0 = measure()
				v0, v8, v9 = b3_12_mn(v0, v8, v9, North, East)
				move(South)
				plant(e_cac)
				v4 = measure()
				v4, v0 = b3_12_sw(v4, v0, North)
				move(East)
				plant(e_cac)
				v10 = measure()
				swap(East)
				plant(e_cac)
				v2 = measure()
				v4, v2 = b3_12_sw(v4, v2, West)
				v2, v9, v10 = b3_12_mn(v2, v9, v10, North, East)
				move(South)
				move(East)
				plant(e_cac)
				v1 = measure()
				if v1 >= 5:
					v11 = v1
					swap(East)
					plant(e_cac)
					v12 = measure()
					swap(South)
				else:
					v12 = v1
					swap(South)
					plant(e_cac)
					v11 = measure()
					swap(East)
				plant(e_cac)
				v1 = measure()
				gt = get_time() + 1.0
				v1, v12, v10, v11 = b3_1l2u_hi(South, North, East, v1, v12, v10, v11)
				move(West)
				plant(e_cac)
				gt = b3_wg0(gt)
				v3 = measure()
				v3, v2, v1 = b3_12_mn(v3, v2, v1, North, East)
				move(West)
				plant(e_cac)
				gt = b3_wg0(gt)
				v5 = measure()
				v5, v4, v3 = b3_12_mn(v5, v4, v3, North, East)
				move(South)
				plant(e_cac)
				gt = b3_wg0(gt)
				v6 = measure()
				v6, v5 = b3_12_sw(v6, v5, North)
				move(South)
				plant(e_cac)
				gt = b3_wg0(gt)
				v7 = measure()
				V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, -1, -1]
				wl = [True, True, True, True, True, True, True, False]
				b3_cj_fix_r0(7, f0_0, f0_1, f0_2, f0_3, f0_4, f0_5, f0_6, f0_7, f0_8, f0_9, 8, V, wl)
				b3_wl12_fn(8, f0, ks0, V, wl, 7, True)
			else:
				if r == 0:
					go_n(8, 5, n)
				b3_p2_12(East, South)
				b3_p2_12(North, West)
				plant(e_cac)
				b3_fm3()
				move(West)
				move(North)
				b3_12_pf2(North, West)
				move(West)
				move(North)
				b3_12_pf2(North, West)
				move(West)
				move(North)
				plant(e_cac)
				b3_fm3()
				b3_mv4(East)
				b3_12_pf3(East, South)
				move(East)
				move(South)
				b3_p2_12(East, South)
				plant(e_cac)
				t = get_time() + 0.99
				if t > gt:
					gt = t
				b3_fm2()
				move(West)
				b3_mv3(South)
				v10 = measure(North)
				v12 = measure(West)
				plant(e_cac)
				v11 = measure()
				swap(South)
				plant(e_cac)
				v3 = measure()
				v3, v11, v12, v10 = b3_s3_12(v3, v11, v12, v10)
				move(East)
				plant(e_cac)
				v4 = measure()
				v3, v4 = b3_12_sw(v3, v4, West)
				move(South)
				plant(e_cac)
				v14 = measure()
				swap(South)
				plant(e_cac)
				v7 = measure()
				v7, v14, v11, v4 = b3_s3_12(v7, v14, v11, v4)
				move(East)
				plant(e_cac)
				v5 = measure()
				v7, v5 = b3_12_sw(v7, v5, West)
				gt = get_time() + 1.0
				move(South)
				w = get_water()
				plant(e_cac)
				v13 = measure()
				swap(South)
				plant(e_cac)
				gt = b3_gt1(w, gt)
				v6 = measure()
				v6, v13, v14, v5 = b3_s3_12(v6, v13, v14, v5)
				b3_mv2(North)
				plant(e_cac)
				gt = b3_wg0(gt)
				v2 = measure()
				if v5 > v4:
					if v5 > v2:
						swap(South)
						t = v2
						v2 = v5
						v5 = t
				elif v4 > v2:
					swap(West)
					t = v2
					v2 = v4
					v4 = t
				v2, v1, gt = b3_12_g0(North, v2, South, gt)
				move(North)
				v8 = measure(North)
				v9 = measure(West)
				plant(e_cac)
				gt = b3_wgw(gt, 0.15)
				v0 = measure()
				v0, v1, v9, v8 = b3_s3_12(v0, v1, v9, v8)
				V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, v13, v14]
				wl = [False, True, True, True, True, True, True, True]
				b3_wl12_fn(8, fjs[0], ks0, V, wl, 0, False)
		else:
			go_n(ac[0], ac[1], n)
			b3_pl_cac()
			for mvs in ac[2]:
				for md in mvs:
					move(md)
				b3_pl_cac()
			gt = get_time() + 1.0
			b3_run_mids(mids, n)
			for kj in range(len(fjs)):
				b3_cj_sort_fj(jmeta[kj], fjs[kj], n)
		gt += 0.025
		wh = None
		if wm == 2:
			wh = wf
		elif wm == 1 and not (r == rm1 and (i == 1 or i == 3)):
			wh = wp
		if wh != None:
			go_n(wh[0], wh[1], n)
			while get_entity_type() != e_cac:
				continue
			mv_l = wh[2]
			n_mv = len(mv_l)
			if n_mv == 0 and r < rm1 and i != 0:
				while get_time() < gt:
					continue
				c_pre = num_items(i_cac)
			if num_items(i_ws) >= 1:
				use_item(i_ws)
			for ki in range(n_mv):
				for md in mv_l[ki]:
					move(md)
				while get_entity_type() != e_cac:
					continue
				if ki == n_mv - 1 and r < rm1 and i != 0:
					while get_time() < gt:
						continue
					c_pre = num_items(i_cac)
				if num_items(i_ws) >= 1:
					use_item(i_ws)
		if r < rm1:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					continue
				ws_drop = 6
				if wm:
					ws_drop = 7
				w_lim = w0 - ws_drop
				while num_items(i_ws) > w_lim:
					continue
				while not can_harvest():
					continue
				harvest()
				if buy_m2:
					if r == 0:
						unlock(Unlocks.Mazes)
				w0 = num_items(i_ws)
			else:
				if wh != None:
					go_n(x0, y0, n)
				elif get_time() < gt + 0.002:
					go_n(x0, y0, n)
					while get_time() < gt:
						continue
					c_pre = num_items(i_cac)
					use_item(i_ws)
					use_item(i_ws)
				else:
					while get_time() < gt:
						continue
					c_pre = num_items(i_cac)
					if get_entity_type() != e_cac:
						go_n(sx, sy, n)
					use_item(i_ws)
					use_item(i_ws)
					go_n(x0, y0, n)
		else:
			while get_time() < gt:
				continue
	return 0
CACTUS_JUNCTION_DRONE_CONFIG = {
 9: (1, North, South, East, West, 8, 4),
 10: (1, East, West, North, South, 9, 4),
 11: (1, North, South, East, West, 8, 4),
 13: (0, East, West, South, North, 8, 5),
 14: (0, North, South, West, East, 9, 5),
 15: (0, East, West, South, North, 8, 5),
}
def b3_jc_plant_sort(junction_config, sort_zone_data, latest_ready_time, can_water):
	is_high_side, dir_toward_larger, dir_toward_smaller, dir_inward, dir_outward, unused_cell_count, unused_node_count = junction_config
	if is_high_side:
		return b3_jc_fast_hi(dir_toward_larger, dir_toward_smaller, dir_inward, dir_outward, latest_ready_time, can_water)
	return b3_jc_fast_lo(dir_toward_larger, dir_toward_smaller, dir_inward, dir_outward, latest_ready_time, can_water)
def b3_cw(can_water, target_water_level, min_water_stock):
	water_level = get_water()
	if can_water:
		if water_level < 0.25 and num_items(ITEM_WATER) >= 3:
			use_item(ITEM_WATER)
			water_level = get_water()
		elif water_level < target_water_level and num_items(ITEM_WATER) >= min_water_stock:
			use_item(ITEM_WATER)
			water_level = get_water()
	return water_level
def b3_d12_run2(can_wat, is_r0, is_f):
	b3_p2_12(East, South)
	plant(ENTITY_CACTUS)
	gt = get_time() + 1.0
	b3_fm3()
	move(South)
	move(East)
	v8 = measure(West)
	v7 = measure(North)
	n3_done = False
	n2_done = False
	n1_done = False
	plant(ENTITY_CACTUS)
	v4 = measure()
	if v4 >= 8:
		v3 = v4
		swap(East)
		n3_done = True
		plant(ENTITY_CACTUS)
		v4 = measure()
	while True:
		if v8 > v4:
			swap(West)
			tmp = v8
			v8 = v4
			v4 = tmp
			continue
		if v7 < v4:
			swap(North)
			tmp = v7
			v7 = v4
			v4 = tmp
			continue
		break
	gt = b3_gt1(get_water(), gt)
	move(East)
	if not n3_done:
		plant(ENTITY_CACTUS)
		v3 = measure()
	if v3 >= 8:
		v2 = v3
		swap(East)
		n2_done = True
		plant(ENTITY_CACTUS)
		v3 = measure()
	if v4 > v3:
		swap(West)
		tmp = v4
		v4 = v3
		v3 = tmp
	move(East)
	if not n2_done:
		plant(ENTITY_CACTUS)
		v2 = measure()
	if v2 >= 8:
		v1 = v2
		swap(North)
		n1_done = True
		plant(ENTITY_CACTUS)
		v2 = measure()
	gt = b3_gt1(get_water(), gt)
	if v3 > v2:
		swap(West)
		tmp = v3
		v3 = v2
		v2 = tmp
	move(North)
	if not n1_done:
		plant(ENTITY_CACTUS)
		v1 = measure()
	gt = b3_gt1(get_water(), gt)
	if v2 > v1:
		swap(South)
		tmp = v2
		v2 = v1
		v1 = tmp
	move(North)
	plant(ENTITY_CACTUS)
	v0 = measure()
	if is_f:
		w = get_water()
		if w < 0.30:
			if w < 0.25:
				if num_items(ITEM_WATER) >= 3:
					use_item(ITEM_WATER)
					w = get_water()
			elif num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				w = get_water()
	else:
		w = b3_cw(can_wat, 0.50, 15)
	gt = b3_gt1(w, gt)
	if v1 > v0:
		swap(South)
		tmp = v1
		v1 = v0
		v0 = tmp
	move(West)
	plant(ENTITY_CACTUS)
	if is_f:
		w6 = b3_w34()
	else:
		w6 = b3_cw(can_wat, 0.55, 15)
	gt = b3_gt1(w6, gt)
	move(North)
	plant(ENTITY_CACTUS)
	if is_f:
		w = b3_w34()
	else:
		w = b3_cw(can_wat, 0.55, 15)
	swap(East)
	plant(ENTITY_CACTUS)
	t_p = get_time()
	wc = w
	if w6 < wc:
		wc = w6
	if is_f:
		t = t_p + 0.2631578947368421 / (0.2631578947368421 + wc)
	else:
		if is_r0:
			if wc > 0.28:
				wc = 0.28
		elif wc > 0.4:
			wc = 0.4
		t = t_p + 0.2631578947368421 / (0.2631578947368421 + wc)
	if t > gt:
		gt = t
	b3_fm3()
	v6 = measure(South)
	move(East)
	if is_f:
		w = b3_w34()
	else:
		w = b3_cw(can_wat, 0.55, 15)
	t = t_p + 0.2631578947368421 / (0.2631578947368421 + w)
	if t > gt:
		gt = t
	v5 = measure()
	move(South)
	cur = 0
	while True:
		if cur == 0:
			if v1 >= v6:
				if v1 > v0:
					swap(South)
					tmp = v0
					v0 = v1
					v1 = tmp
			elif v6 > v0:
				swap(West)
				tmp = v0
				v0 = v6
				v6 = tmp
			if v5 < v0:
				swap(North)
				tmp = v0
				v0 = v5
				v5 = tmp
				if v1 >= v6:
					if v1 > v0:
						swap(South)
						tmp = v0
						v0 = v1
						v1 = tmp
				elif v6 > v0:
					swap(West)
					tmp = v0
					v0 = v6
					v6 = tmp
			if v2 > v1:
				move(South)
				cur = 1
			elif v3 > v2:
				b3_mv2(South)
				cur = 2
			elif v4 > v3:
				b3_mv2(South)
				move(West)
				cur = 3
			elif not (v8 <= v4 <= v7):
				b3_mv2(South)
				b3_mv2(West)
				cur = 4
			else:
				return gt
		elif cur == 1:
			if v2 > v1:
				swap(South)
				tmp = v1
				v1 = v2
				v2 = tmp
			if v0 < v1:
				swap(North)
				tmp = v1
				v1 = v0
				v0 = tmp
				if v2 > v1:
					swap(South)
					tmp = v1
					v1 = v2
					v2 = tmp
			if not (v6 <= v0 <= v5):
				move(North)
				cur = 0
			elif v3 > v2:
				move(South)
				cur = 2
			elif v4 > v3:
				move(South)
				move(West)
				cur = 3
			elif not (v8 <= v4 <= v7):
				move(South)
				b3_mv2(West)
				cur = 4
			else:
				return gt
		elif cur == 2:
			if v3 > v2:
				swap(West)
				tmp = v2
				v2 = v3
				v3 = tmp
			if v1 < v2:
				swap(North)
				tmp = v2
				v2 = v1
				v1 = tmp
				if v3 > v2:
					swap(West)
					tmp = v2
					v2 = v3
					v3 = tmp
			if v0 < v1:
				move(North)
				cur = 1
			elif v4 > v3:
				move(West)
				cur = 3
			elif not (v6 <= v0 <= v5):
				b3_mv2(North)
				cur = 0
			elif not (v8 <= v4 <= v7):
				b3_mv2(West)
				cur = 4
			else:
				return gt
		elif cur == 3:
			if v4 > v3:
				swap(West)
				tmp = v3
				v3 = v4
				v4 = tmp
			if v2 < v3:
				swap(East)
				tmp = v3
				v3 = v2
				v2 = tmp
				if v4 > v3:
					swap(West)
					tmp = v3
					v3 = v4
					v4 = tmp
			if v1 < v2:
				move(East)
				cur = 2
			elif not (v8 <= v4 <= v7):
				move(West)
				cur = 4
			elif v0 < v1:
				move(East)
				move(North)
				cur = 1
			elif not (v6 <= v0 <= v5):
				move(East)
				b3_mv2(North)
				cur = 0
			else:
				return gt
		elif cur == 4:
			v4, v8, v7, v3 = b3_1l2u_hi(West, North, East, v4, v8, v7, v3)
			if v2 < v3:
				move(East)
				cur = 3
			elif v1 < v2:
				b3_mv2(East)
				cur = 2
			elif v0 < v1:
				b3_mv2(East)
				move(North)
				cur = 1
			elif not (v6 <= v0 <= v5):
				b3_mv2(East)
				b3_mv2(North)
				cur = 0
			else:
				return gt
def b3_wt(water_level):
	return b3_wt2(water_level, num_items(ITEM_WATER))
def b3_wt2(water_level, water_stock):
	if water_level < 0.24:
		if water_stock >= 18:
			use_item(ITEM_WATER, 3)
			return get_water()
	if water_stock >= 14:
		use_item(ITEM_WATER, 2)
		return get_water()
	if water_stock:
		use_item(ITEM_WATER)
		return get_water()
	return water_level
def b3_w34():
	water_level = get_water()
	if water_level < 0.34:
		if water_level < 0.25:
			if num_items(ITEM_WATER) >= 3:
				use_item(ITEM_WATER)
				return get_water()
		elif num_items(ITEM_WATER) >= 14:
			use_item(ITEM_WATER, 2)
			return get_water()
	return water_level
def b3_s3_w34():
	w = get_water()
	if w < 0.34:
		st = num_items(ITEM_WATER)
		if st >= 12:
			return b3_wt2(w, st)
		elif w < 0.22:
			if st >= 3:
				return b3_wt2(w, st)
	return w
def b3_s3_st(pd, v, d_hi, d_lo, d_bk):
	if pd:
		if v <= 3:
			swap(d_lo)
			plant(ENTITY_CACTUS)
			swap(d_bk)
			plant(ENTITY_CACTUS)
			move(d_hi)
			plant(ENTITY_CACTUS)
			return (d_lo, False)
		swap(d_bk)
		plant(ENTITY_CACTUS)
		v = measure()
	if v >= 6:
		swap(d_hi)
		plant(ENTITY_CACTUS)
		move(d_lo)
		plant(ENTITY_CACTUS)
		return (d_hi, False)
	if v <= 3:
		swap(d_lo)
		plant(ENTITY_CACTUS)
		move(d_hi)
		plant(ENTITY_CACTUS)
		return (d_lo, False)
	move(d_lo)
	plant(ENTITY_CACTUS)
	return (d_hi, True)
def b3_s3(pd, gt, d_hi, d_lo, d_bk, d_e0, d_e1):
	plant(ENTITY_CACTUS)
	wm = get_water()
	end, pd = b3_s3_st(pd, measure(), d_hi, d_lo, d_bk)
	gt = b3_gt(get_water(), wm, gt)
	move(end)
	plant(ENTITY_CACTUS)
	wm = get_water()
	if wm < 0.14:
		st = num_items(ITEM_WATER)
		if st >= 16:
			wm = b3_wt2(wm, st)
	end, pd = b3_s3_st(pd, measure(), d_hi, d_lo, d_bk)
	w = get_water()
	if w < 0.14:
		st = num_items(ITEM_WATER)
		if st >= 16:
			w = b3_wt2(w, st)
	gt = b3_gt(w, wm, gt)
	move(end)
	plant(ENTITY_CACTUS)
	wm = b3_s3_w34()
	v = measure()
	end = None
	if pd:
		if v <= 3:
			swap(d_lo)
			plant(ENTITY_CACTUS)
			swap(d_bk)
			plant(ENTITY_CACTUS)
			move(d_hi)
			plant(ENTITY_CACTUS)
			end = d_e0
		else:
			swap(d_bk)
			plant(ENTITY_CACTUS)
			v = measure()
	if not end:
		if v >= 5:
			swap(d_hi)
			plant(ENTITY_CACTUS)
			move(d_lo)
			plant(ENTITY_CACTUS)
			end = d_e1
		else:
			swap(d_lo)
			plant(ENTITY_CACTUS)
			move(d_hi)
			plant(ENTITY_CACTUS)
			end = d_e0
	w = b3_s3_w34()
	gt = b3_gt(w, wm, gt)
	move(end)
	return gt
def b3_rl0_step(cactus_size):
	if cactus_size >= 6:
		swap(East)
		plant(ENTITY_CACTUS)
		move(South)
		plant(ENTITY_CACTUS)
		move(East)
		return False
	if cactus_size <= 3:
		swap(South)
		plant(ENTITY_CACTUS)
		move(East)
		plant(ENTITY_CACTUS)
		move(South)
		return False
	move(South)
	plant(ENTITY_CACTUS)
	move(East)
	return True
def b3_rl1_cross(first_larger_dir, first_smaller_dir, second_larger_dir, second_smaller_dir):
	plant(ENTITY_CACTUS)
	if measure() >= 5:
		swap(first_larger_dir)
		plant(ENTITY_CACTUS)
		if measure() >= 5:
			swap(second_larger_dir)
			plant(ENTITY_CACTUS)
			swap(first_smaller_dir)
			plant(ENTITY_CACTUS)
			move(second_smaller_dir)
			plant(ENTITY_CACTUS)
			ready_time = get_time() + 1.0
			move(second_larger_dir)
			return ready_time
		swap(first_smaller_dir)
	else:
		swap(first_smaller_dir)
		plant(ENTITY_CACTUS)
		if measure() < 5:
			swap(second_smaller_dir)
			plant(ENTITY_CACTUS)
			swap(first_larger_dir)
			plant(ENTITY_CACTUS)
			move(second_larger_dir)
			plant(ENTITY_CACTUS)
			ready_time = get_time() + 1.0
			move(second_smaller_dir)
			return ready_time
		swap(first_larger_dir)
	plant(ENTITY_CACTUS)
	if measure() >= 5:
		swap(second_larger_dir)
		plant(ENTITY_CACTUS)
		move(second_smaller_dir)
		plant(ENTITY_CACTUS)
		ready_time = get_time() + 1.0
		move(second_larger_dir)
	else:
		swap(second_smaller_dir)
		plant(ENTITY_CACTUS)
		move(second_larger_dir)
		plant(ENTITY_CACTUS)
		ready_time = get_time() + 1.0
		move(second_smaller_dir)
	return ready_time
def b3_srt3_wn(d1, d2):
	move(d1)
	move(d2)
	h = measure()
	w = measure(West)
	s = measure(South)
	e = measure(East)
	nn = measure(North)
	h, w, s, e, nn = b3_srt(h, w, s, e, nn)
	move(d1)
	move(d2)
	s = w
	e = nn
	h = measure()
	w = measure(West)
	nn = measure(North)
	h, w, s, e, nn = b3_srt(h, w, s, e, nn)
	move(d1)
	move(d2)
	s = w
	e = nn
	h = measure()
	w = measure(West)
	nn = measure(North)
	b3_srt(h, w, s, e, nn)
	move(d1)
	move(d2)
def b3_srt3_se(d1, d2):
	move(d1)
	move(d2)
	h = measure()
	w = measure(West)
	s = measure(South)
	e = measure(East)
	nn = measure(North)
	h, w, s, e, nn = b3_srt(h, w, s, e, nn)
	move(d1)
	move(d2)
	w = s
	nn = e
	h = measure()
	s = measure(South)
	e = measure(East)
	h, w, s, e, nn = b3_srt(h, w, s, e, nn)
	move(d1)
	move(d2)
	w = s
	nn = e
	h = measure()
	s = measure(South)
	e = measure(East)
	b3_srt(h, w, s, e, nn)
	move(d1)
	move(d2)
def b3_job16(i, d, a):
	n = 16
	wd, R, can_wat, cl0, wf_sh, t_r0 = a
	w0 = num_items(ITEM_WEIRD_SUBSTANCE)
	w_fast = wd and R >= 7
	need_go = i > 8
	fj = None
	if i == 3 or i == 5:
		rl = 0
		if i == 3:
			x0, y0 = 2, 11
		else:
			x0, y0 = 4, 13
		sx, sy = x0, y0
		d_hi, d_lo, d_bk, d_hb, d1, d2 = East, South, North, West, West, North
	elif i == 7 or i == 2 or i == 4 or i == 6:
		rl = 1
		if i == 7 or i == 2:
			if i == 7:
				x0, y0 = 9, 12
			else:
				x0, y0 = 1, 8
			dh0, dl0, dh1, dl1 = North, West, East, South
			d_hi, d_lo, d_bk, d1, d2 = East, South, North, West, North
		else:
			if i == 4:
				x0, y0 = 11, 2
			else:
				x0, y0 = 13, 4
			dh0, dl0, dh1, dl1 = East, South, North, West
			d_hi, d_lo, d_bk, d1, d2 = North, West, East, East, South
		sx, sy = x0, y0
	elif i in CACTUS_JUNCTION_DRONE_CONFIG:
		rl = 2
		x0, y0, sx, sy, loc_fj = {9: (1, 4, 0, 5, 0), 10: (8, 1, 9, 0, 1), 11: (1, 12, 0, 13, 0), 13: (3, 14, 3, 14, 3), 14: (14, 7, 14, 7, 4), 15: (11, 14, 11, 14, 3)}[i]
		jc_cfg = CACTUS_JUNCTION_DRONE_CONFIG[i]
		if not cl0:
			fj = b3_fj16(loc_fj)
	elif i == 12:
		rl = 3
		x0, y0, sx, sy = 12, 1, 13, 0
		if not cl0:
			fj = b3_fj16(2)
	elif i == 0 or i == 1:
		rl = 4
		if i == 0:
			x0, y0, op1_x, op1_y, op2_d = 14, 11, 15, 13, North
		else:
			x0, y0, op1_x, op1_y, op2_d = 4, 1, 2, 0, West
		sx, sy = x0, y0
	else:
		rl = 5
		x0, y0, sx, sy = 8, 13, 8, 13
	c_pre = 0
	rm1 = R - 1
	r_start = 0
	if not cl0:
		ac, mids, jmeta = b3_r0_16(i)
		gt = 0.0
		t0_r0 = get_time()
		go_n(ac[0], ac[1], n)
		amvs = ac[2]
		nac = len(amvs) + 1
		for ci in range(nac):
			if ci > 0:
				for md in amvs[ci - 1]:
					move(md)
			b3_pl_cac()
			w = get_water()
			if can_wat:
				st = num_items(ITEM_WATER)
				wt0 = 0.0
				if i == 4 and ci < 3:
					wt0 = 0.72
				elif (rl == 4 and ci >= 7) or (rl == 1 and ci >= nac - 3) or ((rl == 0 or i == 8) and ci >= nac - 2):
					wt0 = 0.50
				if w < wt0 and st >= 2:
					nw = (wt0 - w) // 0.25 + 1
					if nw > st - 1:
						nw = st - 1
					if nw >= 1:
						use_item(ITEM_WATER, nw)
						w = get_water()
				elif w < 0.12 and st >= 1:
					use_item(ITEM_WATER)
					w = get_water()
				elif w < 0.25 and st > 18:
					use_item(ITEM_WATER)
					w = get_water()
			gt = b3_gt1(w, gt)
		if jmeta != None:
			if not wd:
				while get_time() < t0_r0 + 0.85:
					continue
		if len(mids) > 0:
			b3_run_mids(mids, n)
		if jmeta != None:
			if wd:
				while get_time() < t0_r0 + 0.85:
					continue
			b3_cj_sort_fj(jmeta, fj, n)
		gt += 0.132
		if wd:
			if not w_fast:
				b3_do_wc16(i, n)
		if rm1 > 0:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					continue
				w_drop = 30
				if not w_fast and wd:
					w_drop = 77
				w_lim = w0 - w_drop
				while num_items(ITEM_WEIRD_SUBSTANCE) > w_lim:
					continue
				while not can_harvest():
					continue
				harvest()
				w0 = num_items(ITEM_WEIRD_SUBSTANCE)
			else:
				go_after = True
				if get_time() < gt + 0.002:
					go_n(x0, y0, n)
					go_after = False
				elif get_entity_type() != ENTITY_CACTUS:
					go_n(sx, sy, n)
				while get_time() < gt + 0.007:
					continue
				wf1 = w_fast and (not wf_sh and rl <= 1 or num_items(ITEM_WEIRD_SUBSTANCE) <= w0 - 26)
				if not wf1:
					use_item(ITEM_WEIRD_SUBSTANCE)
				while get_time() < gt:
					continue
				c_pre = num_items(ITEM_CACTUS)
				if wf1:
					use_item(ITEM_WEIRD_SUBSTANCE, 2)
				else:
					use_item(ITEM_WEIRD_SUBSTANCE)
				if go_after:
					go_n(x0, y0, n)
		else:
			while get_time() < gt:
				continue
		r_start = 1
	r_end = R
	if can_wat and w_fast:
		r_end = 1
	for r in range(r_start, r_end):
		if r > 0:
			if i != 0:
				while num_items(ITEM_CACTUS) == c_pre:
					continue
				w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
		else:
			go_n(x0, y0, n)
			if PUMPKIN_TO_CACTUS_ARGS != None:
				tw = get_time() + 30.0
				# (out of carrots: the harvester has given up on the last pumpkin)
				tc = get_time() + 6.0
				sc = get_cost(ENTITY_PUMPKIN)[ITEM_CARROT]
				while num_unlocked(UNLOCK_CACTUS) < 3:
					tq = get_time()
					if tq > tw or (tq > tc and num_items(ITEM_CARROT) < sc):
						return -1
				w0 = num_items(ITEM_WEIRD_SUBSTANCE)
			w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
		if rl == 0:
			gt = b3_pk(15, 0.0, can_wat, r == 0, d_hi, d_lo, d_bk)
			b3_fm3()
			for iter_idx in range(3):
				move(d1)
				move(d2)
				b3_fm2()
			move(d1)
			move(d2)
			if i == 3:
				b3_fm_nw()
			else:
				b3_fm_nn()
		elif rl == 1:
			gt = b3_rl1_cross(dh0, dl0, dh1, dl1)
			gt = b3_pk(23, gt, can_wat, r == 0, d_hi, d_lo, d_bk)
			plant(ENTITY_CACTUS)
			w = b3_cw(can_wat, 0.55, 12)
			wc = w
			if r >= 2:
				if num_items(ITEM_WATER) >= 8:
					if wc > 0.42:
						wc = 0.42
				elif wc > 0.36:
					wc = 0.36
			elif wc > 0.28:
				wc = 0.28
			t = get_time() + 0.2631578947368421 / (0.2631578947368421 + wc)
			if t > gt:
				gt = t
			if i == 7:
				b3_fm_ne()
			else:
				b3_fm3()
			for iter_idx in range(3):
				move(d1)
				move(d2)
				b3_fm2()
			move(d1)
			move(d2)
			b3_fm3()
			if can_wat and i == 6 and num_items(ITEM_WATER) >= 5:
				if r == 1 or r == 14 or r == 28:
					b3_w75(dh0, dl1)
				elif r == 2 or r == 15 or r == 29:
					b3_w75(dl0, dh1)
		elif rl == 2:
			gt = b3_jc_plant_sort(jc_cfg, fj, 0.0, can_wat)
			if can_wat and i == 14 and r % 10 == 1:
				b3_w14(x0, y0, n)
		elif rl == 3:
			gt = b3_d12_run2(can_wat, r == 0, False)
		elif rl == 4:
			if r == 0:
				gt = b3_pk(1, 0.0, can_wat, True, East, South, North)
			elif r % 12 == 0:
				gt = b3_pk(1, 0.0, can_wat, False, East, South, North)
			else:
				b3_p2_12(East, South)
				plant(ENTITY_CACTUS)
				gt = get_time() + 1.0
			go_n(op1_x, op1_y, n)
			plant(ENTITY_CACTUS)
			w = get_water()
			gt = b3_gt1(w, gt)
			move(op2_d)
			b3_p2_12(North, West)
			plant(ENTITY_CACTUS)
			w = get_water()
			if w > 0.18:
				w = 0.18
			gt = b3_gt1(w, gt)
			b3_r4_mid(i == 0)
			if r > 0 and can_wat:
				gt = b3_pk_f2(gt, East, South, North, West)
			else:
				gt = b3_pk(12, gt, can_wat, r == 0, East, South, North)
			b3_fm2()
			b3_r4_end(i == 0)
		else:
			gt = b3_pk(2, 0.0, False, r == 0, North, West, East)
			go_n(7, 2, n)
			if r > 0 and can_wat:
				gt = b3_pk_f2(gt, North, West, East, South)
			else:
				gt = b3_pk(12, gt, can_wat, r == 0, North, West, East)
			b3_r5_tail(False)
		if r == 0:
			if wd:
				if not w_fast:
					b3_do_wc16(i, n)
					if R > 1:
						go_n(x0, y0, n)
		if r < rm1:
			if i == 0:
				gt16 = gt + 0.025
				while get_time() < gt16:
					continue
				w_drop = 30
				if not w_fast and wd and r == 0:
					w_drop = 77
				w_lim = w0 - w_drop
				while num_items(ITEM_WEIRD_SUBSTANCE) > w_lim:
					continue
				while not can_harvest():
					continue
				if r == 0:
					R = min(R, 1 + num_items(ITEM_PUMPKIN) // 1544)
					rm1 = R - 1
				harvest()
				w0 = num_items(ITEM_WEIRD_SUBSTANCE)
			else:
				go_after = need_go
				if need_go and gt - get_time() >= 0.05:
					go_n(x0, y0, n)
					go_after = False
				ws_now = num_items(ITEM_WEIRD_SUBSTANCE)
				want_1 = False
				if w_fast and ws_now < 95000:
					if (get_time() > gt + 0.015 and (ws_now <= w0_r - 28 or (ws_now <= w0_r - 26 and ws_now < 2500 * r + 12000))) or (not wf_sh and r < 9 and rl <= 1) or (r >= 34 and ws_now < 73000 and rl <= 1) or (r >= 37 and ws_now < 73000):
						want_1 = True
				if not want_1:
					gt17 = gt + 0.015
					while get_time() < gt17:
						continue
					use_item(ITEM_WEIRD_SUBSTANCE)
				gt16 = gt + 0.025
				while get_time() < gt16:
					continue
				if r == 0:
					R = min(R, 1 + num_items(ITEM_PUMPKIN) // 1544)
					rm1 = R - 1
				c_pre = num_items(ITEM_CACTUS)
				if want_1:
					use_item(ITEM_WEIRD_SUBSTANCE, 2)
				else:
					use_item(ITEM_WEIRD_SUBSTANCE)
				if go_after:
					go_n(x0, y0, n)
		else:
			gt3 = gt + 0.062
			while get_time() < gt3:
				continue
	if can_wat and w_fast and R > 1:
		if rl == 0:
			is_i3 = i == 3
			for r in range(1, R):
				while num_items(ITEM_CACTUS) == c_pre:
					continue
				w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
				plant(ENTITY_CACTUS)
				pd = b3_rl0_step(measure())
				plant(ENTITY_CACTUS)
				v = measure()
				if pd:
					if v <= 3:
						swap(South)
						plant(ENTITY_CACTUS)
						swap(North)
						plant(ENTITY_CACTUS)
						pd = False
						move(East)
						plant(ENTITY_CACTUS)
						move(South)
					else:
						swap(North)
						plant(ENTITY_CACTUS)
						pd = b3_rl0_step(measure())
				else:
					pd = b3_rl0_step(v)
				gt = get_time() + 0.99
				gt = b3_s3(pd, gt, d_hi, d_lo, d_bk, d_hb, d_bk)
				b3_fm3()
				b3_srt3_wn(d1, d2)
				if is_i3:
					b3_fm_nw()
				else:
					b3_fm_nn()
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 0, False, x0, y0)
		elif rl == 1:
			is_i7 = i == 7
			is_i6 = i == 6 or i == 2
			is_wn = d1 == West
			i6w = (0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
			if i == 2:
				# drone 2: (0,8), West of its start, at round 26
				i6w = (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
			for r in range(1, R):
				while num_items(ITEM_CACTUS) == c_pre:
					continue
				w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
				gt = b3_rl1_cross(dh0, dl0, dh1, dl1)
				gt = b3_s3(False, gt, d_hi, d_lo, d_bk, d_lo, d_hi)
				plant(ENTITY_CACTUS)
				w = get_water()
				if w < 0.36:
					st_w = num_items(ITEM_WATER)
					if w < 0.24:
						if st_w >= 18:
							use_item(ITEM_WATER, 3)
							w = get_water()
						elif st_w >= 12:
							use_item(ITEM_WATER, 2)
							w = get_water()
						elif w < 0.22:
							if st_w >= 3:
								use_item(ITEM_WATER)
								w = get_water()
					elif st_w >= 12:
						use_item(ITEM_WATER, 2)
						w = get_water()
				gt = b3_gt1(w, gt)
				if is_i7:
					b3_fm_ne()
				else:
					b3_fm3()
				if is_wn:
					b3_srt3_wn(d1, d2)
				else:
					b3_srt3_se(d1, d2)
				b3_fm3()
				if is_i6:
					iw6 = i6w[r]
					if iw6:
						if num_items(ITEM_WATER) >= 5:
							if iw6 == 1:
								b3_w75(dh0, dl1)
							else:
								b3_w75(dl0, dh1)
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 0, False, x0, y0)
		elif rl == 2:
			is_i14 = i == 14
			hi_mode, d_hi, d_lo, d_in, d_out, ic, loc_id = jc_cfg
			if hi_mode:
				for r in range(1, R):
					while num_items(ITEM_CACTUS) == c_pre:
						continue
					w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
					gt = b3_jc_fast_hi(d_hi, d_lo, d_in, d_out, 0.0, True)
					c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, True, x0, y0)
			else:
				for r in range(1, R):
					while num_items(ITEM_CACTUS) == c_pre:
						continue
					w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
					gt = b3_jc_fast_lo(d_hi, d_lo, d_in, d_out, 0.0, True)
					if is_i14:
						if r == 4 or r == 21:
							b3_w14(x0, y0, n)
					c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, True, x0, y0)
		elif rl == 3:
			for r in range(1, R):
				while num_items(ITEM_CACTUS) == c_pre:
					continue
				w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
				gt = b3_d12_run2(True, False, True)
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, True, x0, y0)
		elif rl == 4:
			is_i0 = i == 0
			bi = 0
			bn = len(CACTUS_MIDBATCH_UNLOCKS)
			for r in range(1, R):
				if not is_i0:
					while num_items(ITEM_CACTUS) == c_pre:
						continue
					w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
					while bi < bn:
						bu, bl = CACTUS_MIDBATCH_UNLOCKS[bi]
						if num_unlocked(bu) < bl:
							if buy(bu):
								if num_unlocked(bu) >= bl:
									bi += 1
							break
						bi += 1
				if r % 12 == 0:
					gt = b3_pk(1, 0.0, True, False, East, South, North)
					go_n(op1_x, op1_y, 16)
				else:
					b3_p2_12(East, South)
					plant(ENTITY_CACTUS)
					gt = get_time() + 1.0
					if is_i0:
						move(East)
						b3_mv2(North)
					else:
						b3_mv2(West)
						move(South)
				plant(ENTITY_CACTUS)
				w = get_water()
				gt = b3_gt1(w, gt)
				move(op2_d)
				b3_p2_12(North, West)
				plant(ENTITY_CACTUS)
				w = get_water()
				gt = b3_gt1(w, gt)
				b3_r4_mid(is_i0)
				gt = b3_pk_f2(gt, East, South, North, West)
				h = measure()
				w = measure(West)
				s = measure(South)
				e = measure(East)
				nn = measure(North)
				b3_srt(h, w, s, e, nn)
				b3_r4_end(is_i0)
				if is_i0:
					if r < rm1:
						gt16 = gt + 0.044
						while get_time() < gt16:
							continue
						w30 = w0 - 30
						while num_items(ITEM_WEIRD_SUBSTANCE) > w30:
							continue
						while not can_harvest():
							continue
						harvest()
						w0 = num_items(ITEM_WEIRD_SUBSTANCE)
					else:
						gt3 = gt + 0.062
						while get_time() < gt3:
							continue
				else:
					c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, False, x0, y0)
		else:
			for r in range(1, R):
				while num_items(ITEM_CACTUS) == c_pre:
					continue
				w0_r = num_items(ITEM_WEIRD_SUBSTANCE)
				gt = b3_pk(2, 0.0, False, False, North, West, East)
				w5 = False
				if r == 26:
					if num_items(ITEM_WATER) >= 8:
						w5 = True
						go_n(7, 15, n)
						wx = get_water()
						if wx < 0.75:
							use_item(ITEM_WATER, (0.75 - wx) // 0.25 + 1)
				go_n(7, 2, n)
				gt = b3_pk_f2(gt, North, West, East, South)
				b3_r5_tail(w5)
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, False, x0, y0)
	return 0
def b3_init():
	global HEX_CHAR_TO_INT
	global DIR_CHAR_TO_DIRECTION
	HEX_CHAR_TO_INT = {'0':0,'1':1,'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'a':10,'b':11,'c':12,'d':13,'e':14,'f':15}
	DIR_CHAR_TO_DIRECTION = {'N':North,'E':East,'S':South,'W':West}
def cactus_round(make_weird_harvest, total_rounds):
	b3_init()
	global LAST_CACTUS_12X12_TIME
	global LAST_CACTUS_16X16_TIME
	total_drones = drones()
	farm_size = get_world_size()
	if farm_size == 12 and total_drones == 4:
		was_recent_round = get_time() - LAST_CACTUS_12X12_TIME < 1.0
		if num_unlocked(UNLOCK_CACTUS) == 2 and num_items(ITEM_PUMPKIN) >= 4 * CACTUS_12X12_TILE_COUNT * 4 and num_items(ITEM_WEIRD_SUBSTANCE) >= 60:
			weird_modes = (2, 1, 1, 1)
			if num_unlocked(Unlocks.Mazes) >= 2:
				# a second batch between Mazes 2 and Megafarm 3 (a round came up short, or the maze
				# lacks a little weird substance): only the rounds still needed, not four again
				weird_modes = weird_modes[:total_rounds]
			fan(b3_job12, 0, total_drones, total_drones, (weird_modes, was_recent_round, True))
		elif num_unlocked(Unlocks.Mazes) >= 2 and num_items(ITEM_PUMPKIN) >= 4 * CACTUS_12X12_TILE_COUNT * total_rounds and num_items(ITEM_WEIRD_SUBSTANCE) >= 60:
			# a further round after the batch has pumpkins for under four rounds: it still needs
			# seeds only for the rounds asked for, and it must make weird substance, or a batch
			# left short of weird substance repeats plain rounds until the pumpkins are gone
			fan(b3_job12, 0, total_drones, total_drones, ((2, 1, 1, 1)[:total_rounds], was_recent_round, True))
		else:
			fan(b3_job12, 0, total_drones, total_drones, ((0,), was_recent_round, False))
		if get_entity_type() != ENTITY_CACTUS:
			go_n(0, 0, farm_size)
		harvest()
		LAST_CACTUS_12X12_TIME = get_time()
		return
	if farm_size == 16 and total_drones == 16:
		can_water = num_unlocked(UNLOCK_CACTUS) >= 3
		was_recent_round = can_water and (get_time() - LAST_CACTUS_16X16_TIME < 2.0)
		fan(b3_job16, 0, total_drones, total_drones, (make_weird_harvest, total_rounds, can_water, was_recent_round, num_items(ITEM_WEIRD_SUBSTANCE) >= 480, 0.0))
		if get_entity_type() != ENTITY_CACTUS:
			go_n(0, 0, farm_size)
		harvest()
		LAST_CACTUS_16X16_TIME = get_time()
		return
ALL_DIRECTIONS = [North, East, South, West]
DIR_STEP_X = [0, 1, 0, -1]
DIR_STEP_Y = [1, 0, -1, 0]
OPPOSITE_DIR_INDEX = [2, 3, 0, 1]
OPPOSITE_DIRECTIONS = [South, West, North, East]
DIR_TILE_INDEX_OFFSET = [0, 1, 0, -1]
MAZE_MAX_SECONDS = 90
MAZE_SIZE = 0
MAZE_MY_DRONE_ID = 0
MAZE_PARENT_DIR = {}
MAZE_TILE_DEPTH = {}
MAZE_TILE_OWNER = {}
MAZE_ROOT_TILE = 0
MAZE_WAITING_TILE = 0
MAZE_CURRENT_TILE = 0
MAZE_SHORTEST_PATHS = {}
MAZE_OPEN_NEIGHBORS = {}
MAZE_WALLS_TO_CHECK = {}
MAZE_RACE_DISTANCE = 4
MAZE_LOST_WAIT_SECS = 3.0
MAZE_GRID_COLS = 1
MAZE_GRID_ROWS = 1
MAZE_RESCUE_WAIT_SECS = 1.0
MAZE_MIN_TILES_TO_REPARK = 2
MAZE_SUBSTANCE_COST = 0
MAZE_GOLD_GOAL = 0
MAZE_START_TIME = 0
MAZE_EARLY_WINDOW_SECS = 4
MAZE_EARLY_RESCUE_SECS = 0.2
MAZE_ADOPT_NEIGHBOR_STEPS = 4
SUNFLOWER_CHAIN_MAZE_DATA = None
SUNFLOWER_CHAIN_MAZE_DONE = False
MAZE_EXPECTED_GRID_SIDE = 4
MAZE_MIDRUN_BUY_GOLD = 0
MAZE_MIDRUN_SPENT_GOLD = 0
MAZE_KNOWN_MAX_DRONES = 0
MAZE_SPAWNED_HELPER_DRONE = None
MAZE_HAS_SHORTCUT_WALL = False
MAZE_MAX_REPAIR_STEPS = 24
MAZE_PRUNE_PATHS_MIN_TILES = 24
def mz_starts(maze_size, drone_count):
	grid_rows = 1
	while (grid_rows + 1) * (grid_rows + 1) <= drone_count:
		grid_rows += 1
	while drone_count % grid_rows != 0:
		grid_rows -= 1
	grid_cols = drone_count // grid_rows
	start_tiles = []
	for row_index in range(grid_rows):
		for col_index in range(grid_cols):
			start_tiles.append((2 * col_index + 1) * maze_size // (2 * grid_cols) + ((2 * row_index + 1) * maze_size // (2 * grid_rows)) * maze_size)
	return start_tiles
def mz_walk(a, b, lim):
	pd = MAZE_PARENT_DIR
	dp = MAZE_TILE_DEPTH
	down = None
	dif = dp[a] - dp[b]
	if dif:
		if dif > 0:
			for iter_idx in range(dif):
				rd, fd, a = pd[a]
				move(rd)
		else:
			for iter_idx in range(-dif):
				rd, fd, b = pd[b]
				down = (fd, down)
	while a != b:
		rd, fd, a = pd[a]
		move(rd)
		rd, fd, b = pd[b]
		down = (fd, down)
	while down:
		d, down = down
		move(d)
	return True
def mz_seek(target_tile, stop_if_treasure_moves):
	# depth first toward cell tc, closer steps first; gives up once the treasure leaves tc.
	# Returns the moves made, a simple path from where it started.
	maze_size = MAZE_SIZE
	target_x = target_tile % maze_size
	target_y = target_tile // maze_size
	current_tile = get_pos_x() + get_pos_y() * maze_size
	visited_tiles = {current_tile: True}
	path_dirs = []
	while current_tile != target_tile:
		if stop_if_treasure_moves:
			treasure_pos = measure()
			if treasure_pos == None or treasure_pos[0] + treasure_pos[1] * maze_size != target_tile:
				return path_dirs
		current_x = current_tile % maze_size
		current_y = current_tile // maze_size
		best_dir_index = -1
		best_distance = 999
		for dir_index in range(4):
			neighbor_tile = current_tile + DIR_STEP_X[dir_index] + DIR_STEP_Y[dir_index] * maze_size
			if neighbor_tile not in visited_tiles and can_move(ALL_DIRECTIONS[dir_index]):
				grid_distance = abs(current_x + DIR_STEP_X[dir_index] - target_x) + abs(current_y + DIR_STEP_Y[dir_index] - target_y)
				if grid_distance < best_distance:
					best_distance = grid_distance
					best_dir_index = dir_index
		if best_dir_index >= 0:
			move(ALL_DIRECTIONS[best_dir_index])
			path_dirs.append(best_dir_index)
			current_tile = current_tile + DIR_STEP_X[best_dir_index] + DIR_STEP_Y[best_dir_index] * maze_size
			visited_tiles[current_tile] = True
		else:
			if len(path_dirs) == 0:
				return path_dirs
			dir_index = path_dirs.pop()
			move(OPPOSITE_DIRECTIONS[dir_index])
			current_tile = current_tile - DIR_STEP_X[dir_index] - DIR_STEP_Y[dir_index] * maze_size
	return path_dirs
def mz_adopt(tile):
	# nobody came for spot c on my map: the maps disagree there (a wall that came down while
	# the drones mapped gives two of them different ways round), so c and up to MZ_ADOPT cells
	# joined to it that are not mine become mine
	maze_size = MAZE_SIZE
	owned_tiles = MAZE_TILE_OWNER
	open_neighbors = MAZE_OPEN_NEIGHBORS
	owned_tiles[tile] = True
	tile_queue = [tile]
	queue_index = 0
	while queue_index < len(tile_queue) and len(tile_queue) < MAZE_ADOPT_NEIGHBOR_STEPS:
		current_tile = tile_queue[queue_index]
		queue_index += 1
		for neighbor_tile in open_neighbors[current_tile]:
			if neighbor_tile not in owned_tiles and neighbor_tile in open_neighbors and (maze_size != 16 or neighbor_tile not in MAZE_DRONE_START_TILES):
				owned_tiles[neighbor_tile] = True
				tile_queue.append(neighbor_tile)
def mz_life(drone_id, gold_goal, stop_time, start_tiles, maze_start_time, should_park):
	result = mz_life2(drone_id, gold_goal, stop_time, start_tiles, maze_start_time, should_park)
	if MAZE_SPAWNED_HELPER_DRONE != None:
		if not num_unlocked(Unlocks.Leaderboard):
			wait_for(MAZE_SPAWNED_HELPER_DRONE)
	return result
def mz_life2(drone_id, gold_goal, stop_time, start_tiles, maze_start_time, should_park):
	global MAZE_MAP_IS_COMPLETE
	global MAZE_LOST_WAIT_SECS
	MAZE_MAP_IS_COMPLETE = False
	MAZE_LOST_WAIT_SECS = 3.0
	global MAZE_RESCUE_WAIT_SECS
	global MAZE_RACE_DISTANCE
	global MAZE_ADOPT_NEIGHBOR_STEPS
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_MIDRUN_BUY_GOLD
	global MAZE_SIZE
	global MAZE_MY_DRONE_ID
	global MAZE_GRID_COLS
	global MAZE_GRID_ROWS
	maze_size = get_world_size()
	grid_rows = 1
	while (grid_rows + 1) * (grid_rows + 1) <= len(start_tiles):
		grid_rows += 1
	while len(start_tiles) % grid_rows != 0:
		grid_rows -= 1
	MAZE_GRID_ROWS = grid_rows
	MAZE_GRID_COLS = len(start_tiles) // grid_rows
	global MAZE_SUBSTANCE_COST
	global MAZE_GOLD_GOAL
	MAZE_SIZE = maze_size
	MAZE_MY_DRONE_ID = drone_id
	start_tile_owners = {}
	for start_index in range(len(start_tiles)):
		start_tile_owners[start_tiles[start_index]] = start_index
	if len(start_tiles) < 16:
		MAZE_RESCUE_WAIT_SECS = 2.0
		MAZE_ADOPT_NEIGHBOR_STEPS = 4
	else:
		global MAZE_DRONE_START_TILES
		MAZE_DRONE_START_TILES = start_tile_owners
		MAZE_RESCUE_WAIT_SECS = 1.0
		MAZE_ADOPT_NEIGHBOR_STEPS = 12
		MAZE_RACE_DISTANCE = 7
	if max_drones() == 2:
		MAZE_RACE_DISTANCE = 4
	elif max_drones() == 4 or max_drones() == 8:
		MAZE_RACE_DISTANCE = 5
	maze_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Mazes)]
	substance_cost = maze_size * maze_multiplier
	MAZE_SUBSTANCE_COST = substance_cost
	MAZE_GOLD_GOAL = gold_goal
	gold_per_treasure = maze_size * maze_size * maze_multiplier
	if len(start_tiles) == 1:
		root_tile = get_pos_x() + get_pos_y() * maze_size
		plant(Entities.Bush)
		use_item(Items.Weird_Substance, substance_cost)
	else:
		root_tile = start_tiles[drone_id]
		go_n(root_tile % maze_size, root_tile // maze_size, maze_size)
		if drone_id == 0:
			if get_entity_type() != Entities.Grass:
				harvest()
			plant(Entities.Bush)
			while get_time() < maze_start_time:
				continue
			use_item(Items.Weird_Substance, substance_cost)
	while True:
		# wait for the maze on my start cell
		entity_type = get_entity_type()
		while entity_type != Entities.Hedge and entity_type != Entities.Treasure:
			entity_type = get_entity_type()
		starting_gold = num_items(Items.Gold)
		global MAZE_START_TIME
		MAZE_START_TIME = get_time()
		if get_pos_x() + get_pos_y() * maze_size != root_tile:
			mz_seek(root_tile, False)
		mz_explore3(start_tile_owners)
		mz_serve3(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park)
		if len(start_tiles) == 16 and num_items(ITEM_GOLD) >= gold_goal:
			if gold_goal >= 1000000 and not SUNFLOWER_POWER_TARGET and unlock(Unlocks.Leaderboard):
				clear()
				return 0
			mz_hclr()
		return 0
def mz_prep(gold_goal):
	# what maze_round sets up, for a maze run by the drones of the power round before it
	global MAZE_KNOWN_MAX_DRONES
	if MAZE_MIDRUN_BUY_GOLD > 0:
		MAZE_KNOWN_MAX_DRONES = max_drones()
	else:
		MAZE_KNOWN_MAX_DRONES = 0
	stop_time = get_time() + MAZE_MAX_SECONDS
	maze_size = get_world_size()
	drone_count = min(max_drones(), maze_size * maze_size)
	start_tiles = mz_starts(maze_size, drone_count)
	should_park = drone_count >= MAZE_MIN_TILES_TO_REPARK
	return (gold_goal, stop_time, start_tiles, should_park)
MAZE_STARTING_GOLD = 0
MAZE_MAP_IS_COMPLETE = False
MAZE_FETCH_WHILE_MAPPING_DIST = 8
def mz_explore_edges(me, si, n, cost, goal, ret_state):
	global DIR_TILE_INDEX_OFFSET
	md = max_drones()
	dd = [n, 1, -n, -1]
	DIR_TILE_INDEX_OFFSET = dd
	o0 = []
	o1 = []
	o2 = []
	o3 = []
	d0 = (0, n, North, South, 2, o2)
	d1 = (1, 1, East, West, 3, o3)
	d2 = (2, -n, South, North, 0, o0)
	d3 = (3, -1, West, East, 1, o1)
	o0 += (d1, d2, d3)
	o1 += (d0, d2, d3)
	o2 += (d0, d1, d3)
	o3 += (d0, d1, d2)
	dp = {}
	for sc in si:
		dp[sc] = -1
	if me < 0:
		c0 = -1 - me
		k0_, dk0_, fd0_, rd0_, b0_, init_on = (d0, d1, d2, d3)[ret_state]
		ret_state = False
		c = c0 + dk0_
		if get_ground_type(fd0_) == GROUND_SOIL:
			return ([(c0, c, rd0_, fd0_)], [])
		move(fd0_)
		if get_entity_type() == ENTITY_TREASURE:
			if num_items(ITEM_GOLD) < goal:
				use_item(ITEM_WEIRD_SUBSTANCE, cost)
		dp[c0] = 0
		dp[c] = 1
		edges = [(c0, c, rd0_, fd0_)]
	else:
		c = get_pos_x() + get_pos_y() * n
		till()
		if get_entity_type() == ENTITY_TREASURE:
			if num_items(ITEM_GOLD) < goal:
				use_item(ITEM_WEIRD_SUBSTANCE, cost)
		dp[c] = 0
		if ret_state:
			pd = {c: (North, North, c)}
			order = [(c, c)]
			ac = []
			adj = {c: ac}
		else:
			edges = []
		init_on = (d0, d1, d2, d3)
	stk = None
	kids = []
	ks = None
	pending = 0
	help_hs = []
	sp_c = []
	for dt in init_on:
		k, dk, fd, rd, b, on = dt
		if can_move(fd):
			nc = c + dk
			if nc in si or get_ground_type(fd) == GROUND_SOIL:
				dp[nc] = 1
				if ret_state:
					pd[nc] = (rd, fd, c)
					order.append((nc, c))
					ac.append(nc)
					adj[nc] = [c]
				else:
					edges.append((c, nc, rd, fd))
			else:
				ks = (dt, ks)
				pending += 1
	kids.append(ks)
	nd = 0
	cur_di = None
	cur_nc = 0
	while True:
		if cur_di:
			k, dk, fd, rd, b, on = cur_di
			nc = cur_nc
			cur_di = None
			if nc in dp:
				continue
			if get_ground_type(fd) == GROUND_SOIL:
				if ret_state:
					if nc not in adj:
						dp[nc] = nd + 1
						pd[nc] = (rd, fd, c)
						order.append((nc, c))
						ac.append(nc)
						adj[nc] = [c]
				else:
					dp[nc] = 1
					edges.append((c, nc, rd, fd))
				continue
		else:
			if not pending:
				break
			if ks:
				di, ks = ks
				pending -= 1
				if ks:
					if num_drones() < md:
						di2, k_r = ks
						nc2_ = c + di2[1]
						if nc2_ not in dp:
							if get_ground_type(di2[2]) != GROUND_SOIL:
								h = spawn_drone(mz_explore_edges, -1 - c, si, n, cost, goal, di2[0])
								if h:
									help_hs.append(h)
									dp[nc2_] = 1
									sp_c.append(nc2_)
									ks = k_r
									pending -= 1
				k, dk, fd, rd, b, on = di
				nc = c + dk
				if nc in dp:
					continue
				if get_ground_type(fd) == GROUND_SOIL:
					if ret_state:
						if nc not in adj:
							dp[nc] = nd + 1
							pd[nc] = (rd, fd, c)
							order.append((nc, c))
							ac.append(nc)
							adj[nc] = [c]
					else:
						dp[nc] = 1
						edges.append((c, nc, rd, fd))
					continue
			else:
				kids.pop()
				ks = kids[-1]
				rd, c, ac, stk = stk
				move(rd)
				if get_entity_type() == ENTITY_TREASURE:
					if num_items(ITEM_GOLD) < goal:
						use_item(ITEM_WEIRD_SUBSTANCE, cost)
				nd -= 1
				continue
		move(fd)
		if get_entity_type() == ENTITY_TREASURE:
			if num_items(ITEM_GOLD) < goal:
				use_item(ITEM_WEIRD_SUBSTANCE, cost)
		if ret_state:
			oac = ac
			ac.append(nc)
			ac = [c]
			adj[nc] = ac
			pd[nc] = (rd, fd, c)
			order.append((nc, c))
			stk = (rd, c, oac, stk)
		else:
			edges.append((c, nc, rd, fd))
			stk = (rd, c, None, stk)
		nd0 = nd
		nd += 1
		c = nc
		dp[c] = nd
		if get_ground_type() == GROUND_SOIL:
			if pending:
				rd, c, ac, stk = stk
				move(rd)
				if get_entity_type() == ENTITY_TREASURE:
					if num_items(ITEM_GOLD) < goal:
						use_item(ITEM_WEIRD_SUBSTANCE, cost)
				nd -= 1
			continue
		k1 = None
		k2 = None
		k3 = None
		for dt in on:
			loc_k, loc_dk, f2, r2, b2, on2 = dt
			if can_move(f2):
				nc0 = c + loc_dk
				if nc0 not in dp:
					if get_ground_type(f2) == GROUND_SOIL:
						if ret_state:
							dp[nc0] = nd + 1
							pd[nc0] = (r2, f2, c)
							order.append((nc0, c))
							ac.append(nc0)
							adj[nc0] = [c]
						else:
							dp[nc0] = 1
							edges.append((c, nc0, r2, f2))
					elif k1:
						if k2:
							k3 = dt
						else:
							k2 = dt
					else:
						k1 = dt
						nc1 = nc0
				elif dp[nc0] < 0:
					dp[nc0] = nd + 1
					if ret_state:
						pd[nc0] = (r2, f2, c)
						order.append((nc0, c))
						ac.append(nc0)
						adj[nc0] = [c]
					else:
						edges.append((c, nc0, r2, f2))
		if k2:
			if get_ground_type() != GROUND_SOIL:
				till()
			while k2:
				if num_drones() >= md:
					break
				h = spawn_drone(mz_explore_edges, -1 - c, si, n, cost, goal, k2[0])
				if not h:
					break
				help_hs.append(h)
				nc2_ = c + k2[1]
				dp[nc2_] = 1
				sp_c.append(nc2_)
				k2 = k3
				k3 = None
			if k2:
				if k3:
					nks = (k3, (k2, (k1, None)))
					pending += 3
				else:
					nks = (k2, (k1, None))
					pending += 2
				kids[nd0] = ks
				kids.append(nks)
				ks = nks
			else:
				kids[nd0] = ks
				kids.append(None)
				ks = None
				cur_di = k1
				cur_nc = nc1
		elif k1:
			kids[nd0] = ks
			kids.append(None)
			ks = None
			cur_di = k1
			cur_nc = nc1
		elif pending:
			rd, c, ac, stk = stk
			move(rd)
			if get_entity_type() == ENTITY_TREASURE:
				if num_items(ITEM_GOLD) < goal:
					use_item(ITEM_WEIRD_SUBSTANCE, cost)
			nd -= 1
	if ret_state:
		for sc in si:
			if dp[sc] < 0:
				dp.pop(sc)
		for sc in sp_c:
			if sc not in adj:
				dp.pop(sc)
		return (adj, dp, pd, order, c, help_hs)
	return (edges, help_hs)
def mz_sun_exp(drone_id, gold_goal, stop_time, start_tiles, maze_start_time, should_park):
	global MAZE_STARTING_GOLD
	global MAZE_START_TIME
	global MAZE_SIZE
	maze_size = get_world_size()
	MAZE_SIZE = maze_size
	maze_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Mazes)]
	substance_cost = maze_size * maze_multiplier
	start_tile_owners = {}
	for start_index in range(len(start_tiles)):
		start_tile_owners[start_tiles[start_index]] = start_index
	root_tile = start_tiles[drone_id]
	go_n(root_tile % maze_size, root_tile // maze_size, maze_size)
	if drone_id == 0:
		tgt_ws = SUNFLOWER_WEIRD_START_STOCK - (len(start_tiles) - 1)
		et = get_entity_type()
		if et != Entities.Sunflower:
			if et and et != Entities.Grass:
				harvest()
			plant(Entities.Bush)
		tw = maze_start_time + 2.0
		while num_items(Items.Weird_Substance) > tgt_ws and get_time() < tw:
			continue
		et = get_entity_type()
		if et != Entities.Bush:
			if et == Entities.Sunflower:
				till()
			elif et and et != Entities.Grass:
				harvest()
			plant(Entities.Bush)
		use_item(Items.Weird_Substance, substance_cost)
	else:
		et = get_entity_type()
		if et != Entities.Hedge and et != Entities.Treasure:
			if not et:
				plant(Entities.Grass)
			use_item(Items.Weird_Substance)
	entity_type = get_entity_type()
	while entity_type != Entities.Hedge and entity_type != Entities.Treasure:
		entity_type = get_entity_type()
	if drone_id == 0:
		MAZE_STARTING_GOLD = num_items(Items.Gold)
		MAZE_START_TIME = get_time()
	if get_pos_x() + get_pos_y() * maze_size != root_tile:
		mz_seek(root_tile, False)
	return mz_explore_edges(drone_id, start_tile_owners, maze_size, substance_cost, gold_goal, drone_id == 0)
def mz_exp_worker(drone_id, start_tiles, maze_size, substance_cost, gold_goal):
	start_tile_owners = {}
	for start_index in range(len(start_tiles)):
		start_tile_owners[start_tiles[start_index]] = start_index
	root_tile = start_tiles[drone_id]
	go_n(root_tile % maze_size, root_tile // maze_size, maze_size)
	entity_type = get_entity_type()
	while entity_type != Entities.Hedge and entity_type != Entities.Treasure:
		entity_type = get_entity_type()
	return mz_explore_edges(drone_id, start_tile_owners, maze_size, substance_cost, gold_goal, False)
def mz_merge_ext(adj, dp, pd, order, el, dd):
	if not el:
		return False
	c0 = el[0][0]
	if c0 not in adj:
		adj[c0] = []
	has_sc = False
	q = []
	oa = order.append
	qa = q.append
	for c, nc, rd, fd in el:
		ac = adj[c]
		if nc not in adj:
			adj[nc] = [c]
			ac.append(nc)
			if c in dp:
				dp[nc] = dp[c] + 1
				pd[nc] = (rd, fd, c)
				oa((nc, c))
		elif nc not in ac:
			ac.append(nc)
			adj[nc].append(c)
			has_sc = True
			if c in dp:
				if nc not in dp:
					dp[nc] = dp[c] + 1
					pd[nc] = (rd, fd, c)
					oa((nc, c))
					qa(nc)
			elif nc in dp:
				dp[c] = dp[nc] + 1
				pd[c] = (fd, rd, nc)
				oa((c, nc))
				if len(ac) > 1:
					qa(c)
	if q:
		n0 = dd[0]
		dk = {n0: (South, North), 1: (West, East), -n0: (North, South), -1: (East, West)}
		for x in q:
			dx = dp[x] + 1
			for y in adj[x]:
				if y not in dp:
					dp[y] = dx
					ry, fy = dk[y - x]
					pd[y] = (ry, fy, x)
					oa((y, x))
					qa(y)
	return has_sc
def mz_wait_and_solve(r0, hs_sc, n, cost, goal):
	adj, dp, pd, order, cur, mh0 = r0
	dd = DIR_TILE_INDEX_OFFSET
	has_sc = False
	pend = []
	for hp in hs_sc:
		pend.append(hp[0])
	for h in mh0:
		pend.append(h)
	lt1 = {}
	while pend:
		for h in pend:
			if has_finished(h):
				next_p = []
				for h2 in pend:
					if has_finished(h2):
						res = wait_for(h2)
						if res:
							el, mh = res
							if mz_merge_ext(adj, dp, pd, order, el, dd):
								has_sc = True
							if mh:
								next_p += mh
					else:
						next_p.append(h2)
				pend = next_p
				lt1 = {}
				break
		if not pend:
			break
		t = measure()
		if not t:
			while pend:
				h = pend.pop()
				res = wait_for(h)
				if res:
					el, mh = res
					if mz_merge_ext(adj, dp, pd, order, el, dd):
						has_sc = True
					if mh:
						pend += mh
			break
		if t in lt1:
			continue
		lt1 = {t: 1}
		tx, ty = t
		tc = tx + ty * n
		if tc in dp:
			a = cur
			b = tc
			df = dp[a] - dp[b]
			up = []
			dn = None
			if df > 0:
				for iter_idx in range(df):
					rd, fd, a = pd[a]
					up.append((rd, a))
			elif df < 0:
				for iter_idx in range(-df):
					rd, fd, pb = pd[b]
					dn = (fd, b, dn)
					b = pb
			while a != b:
				rd, fd, a = pd[a]
				up.append((rd, a))
				rd, fd, pb = pd[b]
				dn = (fd, b, dn)
				b = pb
			while dn:
				mv, nc, dn = dn
				up.append((mv, nc))
			rem_st = len(up)
			for mv, nc in up:
				if measure() not in lt1:
					break
				if rem_st > 3:
					abt = True
					for h0 in pend:
						if not has_finished(h0):
							abt = False
							break
					if abt:
						break
				rem_st -= 1
				move(mv)
				cur = nc
			if cur == tc:
				if measure() in lt1:
					if num_items(ITEM_GOLD) < goal:
						use_item(ITEM_WEIRD_SUBSTANCE, cost)
	return (adj, dp, pd, order, cur, has_sc)
def mz_finalize_merged(st_m, n, cost, goal):
	global MAZE_SIZE
	global DIR_TILE_INDEX_OFFSET
	global MAZE_OPEN_NEIGHBORS
	global MAZE_TILE_OWNER
	global MAZE_HAS_SHORTCUT_WALL
	global MAZE_WALLS_TO_CHECK
	global MAZE_PATHS_NEED_REBUILD
	global MAZE_SHORTEST_PATHS
	global MAZE_PARENT_DIR
	global MAZE_TILE_DEPTH
	global MAZE_ROOT_TILE
	global MAZE_WAITING_TILE
	global MAZE_CURRENT_TILE
	global MAZE_BRANCH_SIZES
	global MAZE_PARENT_TILE
	global MAZE_TILE_VISIT_ORDER
	global MAZE_LOST_WAIT_SECS
	global MAZE_MAP_IS_COMPLETE
	adj, dp, pd, order, cur, has_sc = st_m
	MAZE_SIZE = n
	DIR_TILE_INDEX_OFFSET = [n, 1, -n, -1]
	root = order[0][0]
	cnt = {}
	for x, px in order:
		cnt[x] = 1
	for x, px in order[:0:-1]:
		cnt[px] += cnt[x]
	MAZE_OPEN_NEIGHBORS = adj
	MAZE_TILE_OWNER = dp
	MAZE_HAS_SHORTCUT_WALL = has_sc
	MAZE_WALLS_TO_CHECK = {}
	MAZE_PATHS_NEED_REBUILD = True
	MAZE_SHORTEST_PATHS = {}
	MAZE_PARENT_DIR = pd
	MAZE_TILE_DEPTH = dp
	MAZE_ROOT_TILE = root
	MAZE_WAITING_TILE = root
	MAZE_CURRENT_TILE = cur
	MAZE_BRANCH_SIZES = cnt
	MAZE_TILE_VISIT_ORDER = order
	MAZE_LOST_WAIT_SECS = 0
	MAZE_MAP_IS_COMPLETE = True
def mz_splitq_m(goal, per, cost, g0, park, q, keep_md):
	global MAZE_TILE_OWNER
	global MAZE_SPAWNED_HELPER_DRONE
	global MAZE_MIDRUN_BUY_GOLD
	global MAZE_MY_DRONE_ID
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_LOST_WAIT_SECS
	global MAZE_ROOT_TILE
	global MAZE_BRANCH_SIZES
	global MAZE_TILE_VISIT_ORDER
	n = MAZE_SIZE
	pd = MAZE_PARENT_DIR
	root = MAZE_ROOT_TILE
	ord_l = MAZE_TILE_VISIT_ORDER
	own_ok = True
	while q > 1:
		f = max_drones() - num_drones() + 1
		if q > f:
			q = f
			if q <= 1:
				break
		cn = MAZE_BRANCH_SIZES
		tot = len(ord_l)
		if tot < 2:
			break
		j0 = q // 2
		targ = j0 * tot // q
		if n == 12:
			bi = tot // 2
			s0 = 1
		else:
			bi = 1
			s0 = 2
		best = ord_l[bi][0]
		bc = cn[best]
		bv = abs(bc - targ)
		if bv:
			lo = targ - bv
			hi = targ + bv
			for oi in range(s0, tot):
				x, loc_px = ord_l[oi]
				cx = cn[x]
				if cx > lo:
					if cx < hi:
						best = x
						bi = oi
						bc = cx
						bv = abs(cx - targ)
						if bv:
							lo = targ - bv
							hi = targ + bv
						else:
							break
		bj = j0
		if q > 2:
			if bv * 10 > tot:
				q2 = 2 * q
				t2 = 2 * tot
				qm = q - 1
				bv2 = abs(q * bc - j0 * tot) * 32 + abs(2 * j0 - q) + 1
				c_min = (tot - bv2 // 32) // q
				for oi in range(1, tot):
					x, loc_px = ord_l[oi]
					c = cn[x]
					if c >= c_min:
						jc = (q2 * c + tot) // t2
						if jc < 1:
							jc = 1
						elif jc > qm:
							jc = qm
						v = abs(q * c - jc * tot) * 32 + abs(2 * jc - q)
						if v < bv2:
							bv2 = v
							best = x
							bi = oi
							bc = c
							bj = jc
							c_min = (tot - bv2 // 32) // q
		ts = bc
		rest_ord = ord_l[:bi]
		if ts == 1:
			sub = {best: True}
			sub_ord = [ord_l[bi]]
			rest_ord += ord_l[bi + 1:]
		elif bi + ts == tot:
			sub_ord = ord_l[bi:]
			sub = {}
			for x, loc_px in sub_ord:
				sub[x] = True
		else:
			sub = {best: True}
			sub_ord = [ord_l[bi]]
			sa = sub_ord.append
			ra = rest_ord.append
			rem_s = ts - 1
			for oi in range(bi + 1, tot):
				e = ord_l[oi]
				x, px = e
				if px in sub:
					sub[x] = True
					sa(e)
					rem_s -= 1
					if rem_s:
						continue
					rest_ord += ord_l[oi + 1:]
					break
				else:
					ra(e)
		u0, u1, y = pd[best]
		while y != root:
			cn[y] -= ts
			u0, u1, y = pd[y]
		cn[root] -= ts
		side = True
		if q == 2:
			ts2 = measure()
			if ts2:
				t2x, t2y = ts2
				if (t2x + t2y * n) in sub:
					side = False
		elif MAZE_CURRENT_TILE in sub:
			side = False
		if side:
			if bj == 1:
				MAZE_TILE_OWNER = sub
			else:
				MAZE_TILE_OWNER = None
			MAZE_TILE_VISIT_ORDER = sub_ord
			MAZE_ROOT_TILE = best
			j_kid = bj
		else:
			if q - bj == 1:
				rest = {}
				for rx, loc_px in rest_ord:
					rest[rx] = True
				MAZE_TILE_OWNER = rest
			else:
				MAZE_TILE_OWNER = None
			MAZE_TILE_VISIT_ORDER = rest_ord
			j_kid = q - bj
		k_buy = MAZE_MIDRUN_BUY_GOLD
		k_me = MAZE_MY_DRONE_ID
		k_md = MAZE_KNOWN_MAX_DRONES
		MAZE_MIDRUN_BUY_GOLD = 0
		MAZE_MY_DRONE_ID = 1
		MAZE_LOST_WAIT_SECS = 0
		if not keep_md:
			MAZE_KNOWN_MAX_DRONES = 0
		w = MAZE_SPAWNED_HELPER_DRONE
		MAZE_SPAWNED_HELPER_DRONE = None
		h = spawn_drone(mz_kidq_m, goal, per, cost, g0, park, j_kid, w, keep_md)
		MAZE_MIDRUN_BUY_GOLD = k_buy
		MAZE_MY_DRONE_ID = k_me
		MAZE_KNOWN_MAX_DRONES = k_md
		MAZE_ROOT_TILE = root
		if not h:
			MAZE_SPAWNED_HELPER_DRONE = w
			MAZE_TILE_VISIT_ORDER = ord_l
			own_ok = False
			break
		MAZE_SPAWNED_HELPER_DRONE = h
		if side:
			ord_l = rest_ord
			MAZE_TILE_VISIT_ORDER = rest_ord
			q -= bj
			own_ok = False
		else:
			MAZE_TILE_OWNER = sub
			ord_l = sub_ord
			MAZE_TILE_VISIT_ORDER = sub_ord
			MAZE_ROOT_TILE = best
			root = best
			q = bj
			own_ok = True
	if not own_ok:
		fo = {}
		for fx, loc_px in ord_l:
			fo[fx] = True
		MAZE_TILE_OWNER = fo
	mz_park()
def mz_serve_r(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park):
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_RACE_DISTANCE
	serve_status = mz_serve3(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park)
	while serve_status >= 3:
		if serve_status == 3:
			spent_gold = MAZE_MIDRUN_SPENT_GOLD
			gold_goal -= spent_gold
			starting_gold -= spent_gold
			MAZE_KNOWN_MAX_DRONES = 0
			MAZE_RACE_DISTANCE = 4
		mz_splitq_m(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park, 2, False)
		serve_status = mz_serve3(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park)
	return (serve_status, gold_goal)
def mz_kidq_m(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park, remaining_drones, prev_helper_handle, keep_max_drones):
	global MAZE_KNOWN_MAX_DRONES
	if not keep_max_drones:
		MAZE_KNOWN_MAX_DRONES = 0
	if remaining_drones > 1:
		mz_splitq_m(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park, remaining_drones, keep_max_drones)
	elif remaining_drones == 1:
		mz_park()
	serve_status = mz_serve_r(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park)[0]
	if MAZE_SPAWNED_HELPER_DRONE:
		wait_for(MAZE_SPAWNED_HELPER_DRONE)
	if prev_helper_handle:
		wait_for(prev_helper_handle)
	return serve_status
def mz_after_exp_live(main_explore_result, worker_handles, gold_goal, stop_time, drone_count, should_park):
	global MAZE_MAP_IS_COMPLETE
	global MAZE_LOST_WAIT_SECS
	global MAZE_RESCUE_WAIT_SECS
	global MAZE_RACE_DISTANCE
	global MAZE_ADOPT_NEIGHBOR_STEPS
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_MY_DRONE_ID
	global MAZE_SUBSTANCE_COST
	global MAZE_GOLD_GOAL
	global MAZE_SPAWNED_HELPER_DRONE
	maze_size = get_world_size()
	maze_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Mazes)]
	substance_cost = maze_size * maze_multiplier
	gold_per_treasure = maze_size * maze_size * maze_multiplier
	MAZE_SUBSTANCE_COST = substance_cost
	MAZE_GOLD_GOAL = gold_goal
	MAZE_MY_DRONE_ID = 0
	MAZE_SPAWNED_HELPER_DRONE = None
	if drone_count < 16:
		MAZE_RESCUE_WAIT_SECS = 2.0
		MAZE_ADOPT_NEIGHBOR_STEPS = 0
	else:
		MAZE_RESCUE_WAIT_SECS = 1.2
		MAZE_ADOPT_NEIGHBOR_STEPS = 0
	if max_drones() == 2:
		MAZE_RACE_DISTANCE = 4
	elif max_drones() == 4:
		MAZE_RACE_DISTANCE = 7
	elif max_drones() == 8:
		MAZE_RACE_DISTANCE = 4
	else:
		MAZE_RACE_DISTANCE = 5
	starting_gold = MAZE_STARTING_GOLD
	merged_map_state = mz_wait_and_solve(main_explore_result, worker_handles, maze_size, substance_cost, gold_goal)
	if num_items(ITEM_GOLD) >= gold_goal:
		mz_hclr()
		return 0
	mz_finalize_merged(merged_map_state, maze_size, substance_cost, gold_goal)
	keep_max_drones = MAZE_MIDRUN_BUY_GOLD > 0
	if keep_max_drones:
		MAZE_KNOWN_MAX_DRONES = max_drones()
	else:
		MAZE_KNOWN_MAX_DRONES = 0
	mz_splitq_m(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park, drone_count, keep_max_drones)
	serve_status, gold_goal = mz_serve_r(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park)
	if MAZE_SPAWNED_HELPER_DRONE:
		wait_for(MAZE_SPAWNED_HELPER_DRONE)
		MAZE_SPAWNED_HELPER_DRONE = None
	mz_hclr()
	MAZE_MAP_IS_COMPLETE = False
	MAZE_LOST_WAIT_SECS = 3.0
	if serve_status:
		if num_items(ITEM_GOLD) < gold_goal:
			if get_time() < stop_time:
				treasures_needed = (gold_goal - num_items(ITEM_GOLD)) // gold_per_treasure + 1
				if num_items(ITEM_WEIRD_SUBSTANCE) >= substance_cost * (min(treasures_needed, 300) + 1):
					maze_round(maze_size, gold_goal)
	return serve_status
def maze_round(requested_size, gold_goal):
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_STARTING_GOLD
	global MAZE_START_TIME
	global MAZE_MAP_IS_COMPLETE
	stop_time = get_time() + MAZE_MAX_SECONDS
	maze_size = get_world_size()
	drone_count = min(max_drones(), maze_size * maze_size)
	should_park = drone_count >= 2
	start_tiles = mz_starts(maze_size, drone_count)
	start_distances = []
	for drone_index in range(len(start_tiles)):
		start_x = start_tiles[drone_index] % maze_size
		start_y = start_tiles[drone_index] // maze_size
		start_distances.append(min(start_x, maze_size - start_x) + min(start_y, maze_size - start_y))
	spawn_order = []
	for drone_index in range(1, len(start_tiles)):
		spawn_order.append(drone_index)
	for outer_index in range(len(spawn_order)):
		for inner_index in range(outer_index + 1, len(spawn_order)):
			if start_distances[spawn_order[inner_index]] > start_distances[spawn_order[outer_index]]:
				swap_index = spawn_order[outer_index]
				spawn_order[outer_index] = spawn_order[inner_index]
				spawn_order[inner_index] = swap_index
	step_seconds = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
	if drone_count == 1 or drone_count > 4:
		MAZE_MAP_IS_COMPLETE = False
		MAZE_KNOWN_MAX_DRONES = 0
		if MAZE_MIDRUN_BUY_GOLD > 0:
			MAZE_KNOWN_MAX_DRONES = max_drones()
		clear()
		if num_items(Items.Power) > 0:
			step_seconds = step_seconds * 0.55
		spawn_start_time = get_time()
		maze_ready_time = spawn_start_time
		worker_handles = []
		for order_index in range(len(spawn_order)):
			if not order_index:
				if num_items(Items.Power) > 0:
					step_seconds = step_seconds * 0.927
			drone_index = spawn_order[order_index]
			worker_handle = spawn_drone(mz_life, drone_index, gold_goal, stop_time, start_tiles, 0, should_park)
			if worker_handle:
				worker_handles.append(worker_handle)
			maze_ready_time = max(maze_ready_time, spawn_start_time + step_seconds * (order_index + 1.5 + start_distances[drone_index]))
		maze_ready_time = max(maze_ready_time, get_time() + step_seconds * (start_distances[0] + 2))
		mz_life(0, gold_goal, stop_time, start_tiles, maze_ready_time, should_park)
		for worker_handle in worker_handles:
			if num_unlocked(Unlocks.Leaderboard):
				return
			wait_for(worker_handle)
		mz_hclr()
		return
	maze_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Mazes)]
	substance_cost = maze_size * maze_multiplier
	start_tile_owners = {}
	for drone_index in range(len(start_tiles)):
		start_tile_owners[start_tiles[drone_index]] = drone_index
	clear()
	if num_items(Items.Power) > 0:
		step_seconds = step_seconds * 0.50
	spawn_start_time = get_time()
	maze_ready_time = spawn_start_time
	worker_handles = []
	for order_index in range(len(spawn_order)):
		drone_index = spawn_order[order_index]
		worker_handle = spawn_drone(mz_exp_worker, drone_index, start_tiles, maze_size, substance_cost, gold_goal)
		if worker_handle:
			worker_handles.append((worker_handle, False))
		maze_ready_time = max(maze_ready_time, spawn_start_time + step_seconds * (order_index + 0.5 + start_distances[drone_index]))
	maze_ready_time = max(maze_ready_time, get_time() + step_seconds * start_distances[0])
	root_tile = start_tiles[0]
	go_n(root_tile % maze_size, root_tile // maze_size, maze_size)
	plant(Entities.Bush)
	while get_time() < maze_ready_time:
		continue
	use_item(Items.Weird_Substance, substance_cost)
	MAZE_STARTING_GOLD = num_items(Items.Gold)
	MAZE_START_TIME = get_time()
	main_explore_result = mz_explore_edges(0, start_tile_owners, maze_size, substance_cost, gold_goal, True)
	mz_after_exp_live(main_explore_result, worker_handles, gold_goal, stop_time, drone_count, should_park)
SNAKE_FREE_PATH_MAX_LEN = 30
SNAKE_LINEAR_CHECK_STEP = 32
SNAKE_EXTRA_SAFE_TILES = 1
SNAKE_BOARD_SIZE = 0
SNAKE_TOTAL_TILES = 0
SNAKE_BLOCK_MODE_MIN_LEN = 86
SNAKE_LOOP_INDEX_GRID = []
SNAKE_TILE_X_LIST = []
SNAKE_TILE_Y_LIST = []
SNAKE_TILE_NEIGHBORS = []
SNAKE_LOOP_NEXT_DIRS = []
SNAKE_TILE_OCCUPIED_UNTIL = []
SNAKE_VISITED_HISTORY = []
SNAKE_NEIGHBORS_PADDED = []
SNAKE_CORNER_NEIGHBORS = []
SNAKE_WALL_MASK_TO_SIDE = []
SNAKE_DIR_PRIORITY_ORDERS = []
SNAKE_FLOOD_VISITED_STAMP = []
SNAKE_BLOCKED_TILE_STAMP = []
LAST_SNAKE_CACTUS_STOCK = 0
LAST_SNAKE_POWER_STOCK = 0
def mz_explore3(si):
	global MAZE_PARENT_DIR
	global MAZE_TILE_DEPTH
	global MAZE_TILE_OWNER
	global MAZE_ROOT_TILE
	global MAZE_WAITING_TILE
	global MAZE_CURRENT_TILE
	global MAZE_SHORTEST_PATHS
	global MAZE_OPEN_NEIGHBORS
	global MAZE_WALLS_TO_CHECK
	global MAZE_HAS_SHORTCUT_WALL
	global MAZE_PATHS_NEED_REBUILD
	n = MAZE_SIZE
	global DIR_TILE_INDEX_OFFSET
	dd = [n, 1, -n, -1]
	DIR_TILE_INDEX_OFFSET = dd
	dirs = ALL_DIRECTIONS
	rdirs = OPPOSITE_DIRECTIONS
	me = MAZE_MY_DRONE_ID
	c = get_pos_x() + get_pos_y() * n
	root = c
	if len(si) == 1:
		if max_drones() == 1:
			nn = n * n
			nn_n = nn - n
			n1 = n - 1
			ac = []
			pr = []
			pnd = (None, North, North, c, c, pr, pr, 0, ac)
			pd = {c: pnd}
			d0 = (n, North, South, nn_n, n1, 0, 1)
			d1 = (1, East, West, nn_n, n1, 1, 0)
			d2 = (-n, South, North, -1, n1, 1, 1)
			d3 = (-1, West, East, nn_n, -1, 1, 1)
			t0 = measure()
			tc0 = -1
			tx0 = -1
			ty0 = -1
			used = False
			if t0:
				tx0, ty0 = t0
				tc0 = tx0 + ty0 * n
				if c == tc0:
					use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
					used = True
					t0 = measure()
					if t0:
						tx0, ty0 = t0
						tc0 = tx0 + ty0 * n
					else:
						tc0 = -1
			ks = None
			ks2 = None
			cx = c % n
			cy = c // n
			for ok0, f0, loc_d0, p0 in ((c < nn_n, North, d0, cy < ty0), (cx < n1, East, d1, cx < tx0), (cy, South, d2, cy > ty0), (cx, West, d3, cx > tx0)):
				if ok0:
					if can_move(f0):
						if p0:
							ks2 = (loc_d0, ks2)
						else:
							ks = (loc_d0, ks)
					else:
						pr.append(f0)
			rem = nn - 1
			nd = 0
			loc_stk = None
			while True:
				if ks2:
					di, ks2 = ks2
				elif ks:
					di, ks = ks
				else:
					ks2, ks, c, rd, ac, pr, pnd, loc_stk = loc_stk
					move(rd)
					nd -= 1
					if c == tc0:
						used = True
						tc0, tx0, ty0 = mz1d_fch(pnd, c, pd, n, 2, True)
					continue
				dk, fd, rd, bn, be, bs, bw = di
				nc = c + dk
				if used:
					if nc in pd:
						continue
				move(fd)
				if nc == tc0:
					used = True
					tc0, tx0, ty0 = mz1d_fch((pnd, rd, fd, c, nc, None, None, nd + 1, None), nc, pd, n, 2, rem > 1)
				nd += 1
				npr = []
				oac = ac
				oc = c
				opr = pr
				opnd = pnd
				ac = [(fd, rd, c, npr, pr, oac)]
				oac.append((rd, fd, nc, pr, npr, ac))
				pnd = (opnd, rd, fd, c, nc, pr, npr, nd, ac)
				pd[nc] = pnd
				c = nc
				pr = npr
				rem -= 1
				if not rem:
					break
				nks = None
				nks2 = None
				cx = c % n
				cy = c // n
				if c < bn:
					if can_move(North):
						if used:
							if (c + n) in pd:
								pr.append(North)
							elif cy < ty0:
								nks2 = (d0, nks2)
							else:
								nks = (d0, nks)
						elif cy < ty0:
							nks2 = (d0, nks2)
						else:
							nks = (d0, nks)
					else:
						pr.append(North)
				if cx < be:
					if can_move(East):
						if used:
							if (c + 1) in pd:
								pr.append(East)
							elif cx < tx0:
								nks2 = (d1, nks2)
							else:
								nks = (d1, nks)
						elif cx < tx0:
							nks2 = (d1, nks2)
						else:
							nks = (d1, nks)
					else:
						pr.append(East)
				if bs:
					if cy:
						if can_move(South):
							if used:
								if c - n in pd:
									pr.append(South)
								elif cy > ty0:
									nks2 = (d2, nks2)
								else:
									nks = (d2, nks)
							elif cy > ty0:
								nks2 = (d2, nks2)
							else:
								nks = (d2, nks)
						else:
							pr.append(South)
				if bw:
					if cx:
						if can_move(West):
							if used:
								if c - 1 in pd:
									pr.append(West)
								elif cx > tx0:
									nks2 = (d3, nks2)
								else:
									nks = (d3, nks)
							elif cx > tx0:
								nks2 = (d3, nks2)
							else:
								nks = (d3, nks)
						else:
							pr.append(West)
				if nks2:
					loc_stk = (ks2, ks, oc, rd, oac, opr, opnd, loc_stk)
					ks2 = nks2
					ks = nks
				elif nks:
					loc_stk = (ks2, ks, oc, rd, oac, opr, opnd, loc_stk)
					ks2 = None
					ks = nks
				else:
					move(rd)
					c = oc
					ac = oac
					pr = opr
					pnd = opnd
					nd -= 1
			MAZE_PARENT_DIR = pd
			MAZE_CURRENT_TILE = c
			MAZE_ROOT_TILE = root
			MAZE_WAITING_TILE = root
			return
	rx0 = c % n
	rlo = c - rx0
	rhi = rlo + n
	till()
	if get_entity_type() == ENTITY_TREASURE:
		if num_items(ITEM_GOLD) < MAZE_GOLD_GOAL:
			use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
	pd = {c: (North, North, c)}
	dp = {}
	for sc in si:
		dp[sc] = -1
	dp[c] = 0
	own = {c: True}
	ac = []
	adj = {c: ac}
	order = []
	stk = None
	kids = []
	o0 = []
	o1 = []
	o2 = []
	o3 = []
	d0 = (0, n, North, South, o2)
	d1 = (1, 1, East, West, o3)
	d2 = (2, -n, South, North, o0)
	d3 = (3, -1, West, East, o1)
	o0 += (d1, d2, d3)
	o1 += (d0, d2, d3)
	o2 += (d0, d1, d3)
	o3 += (d0, d1, d2)
	ks = None
	pending = 0
	for dt in (d0, d1, d2, d3):
		k, dk, fd, rd, loc_b = dt
		if can_move(fd):
			nc = c + dk
			if nc in si or get_ground_type(fd) == GROUND_SOIL:
				pd[nc] = (rd, fd, c)
				dp[nc] = 1
				ac.append(nc)
				adj[nc] = [c]
			else:
				ks = (dt, ks)
				pending += 1
	kids.append(ks)
	nd = 0
	fk = 0
	cap16 = False
	def_e = []
	xlo = rx0 - 2
	xhi = rx0 + 2
	ylo = rlo - 2 * n
	yhi = rhi + 2 * n
	if len(si) == 16:
		fk = 1
		cap16 = True
	sk1 = {}
	loc_tc = -1
	cur_di = None
	cur_nc = 0
	while True:
		if cur_di:
			di = cur_di
			k, dk, fd, rd, b = di
			nc = cur_nc
			cur_di = None
			if nc in dp:
				continue
			if cap16:
				if nc < ylo:
					def_e.append((c, di))
					continue
				if nc >= yhi:
					def_e.append((c, di))
					continue
				ncx = nc % n
				if ncx < xlo:
					def_e.append((c, di))
					continue
				if ncx > xhi:
					def_e.append((c, di))
					continue
			if get_ground_type(fd) == GROUND_SOIL:
				if nc not in adj:
					pd[nc] = (rd, fd, c)
					dp[nc] = nd + 1
					ac.append(nc)
					adj[nc] = [c]
				elif nc not in ac:
					ac.append(nc)
					adj[nc].append(c)
				continue
		else:
			if not pending:
				if not def_e:
					break
				if cap16:
					cap16 = False
				fnd_d = False
				while def_e:
					du, ddi = def_e.pop()
					dnc = du + ddi[1]
					if dnc in dp:
						continue
					if c != du:
						xx = c
						yy = du
						dxx = dp[xx]
						dyy = dp[yy]
						ddn = []
						while dxx > dyy:
							rx, fx, xx = pd[xx]
							move(rx)
							dxx -= 1
						while dyy > dxx:
							ry_, fy, yy = pd[yy]
							ddn.append(fy)
							dyy -= 1
						while xx != yy:
							rx, fx, xx = pd[xx]
							move(rx)
							ry_, fy, yy = pd[yy]
							ddn.append(fy)
						for mv_d in ddn[::-1]:
							move(mv_d)
						c = du
						ac = adj[c]
						nd = dp[c]
					stk = None
					kids = [None]
					ks = None
					cur_di = ddi
					cur_nc = dnc
					fnd_d = True
					break
				if fnd_d:
					continue
				break
			if ks:
				di, ks = ks
				pending -= 1
				k, dk, fd, rd, b = di
				nc = c + dk
				if nc in dp:
					continue
				if cap16:
					if nc < ylo:
						def_e.append((c, di))
						continue
					if nc >= yhi:
						def_e.append((c, di))
						continue
					ncx = nc % n
					if ncx < xlo:
						def_e.append((c, di))
						continue
					if ncx > xhi:
						def_e.append((c, di))
						continue
				if get_ground_type(fd) == GROUND_SOIL:
					if nc not in adj:
						pd[nc] = (rd, fd, c)
						dp[nc] = nd + 1
						ac.append(nc)
						adj[nc] = [c]
					elif nc not in ac:
						ac.append(nc)
						adj[nc].append(c)
					continue
			else:
				kids.pop()
				ks = kids[-1]
				rd, c, ac, stk = stk
				move(rd)
				nd -= 1
				continue
		tm = measure()
		if tm not in sk1:
			sk1 = {tm: 1}
			if tm:
				tc = tm[0] + tm[1] * n
				loc_tc = tc
				if tc in own:
					if fk:
						cur_f = c
						while tc in own:
							x = cur_f
							y = tc
							up = []
							down = []
							df = dp[x] - dp[y]
							if df > 0:
								for iter_idx in range(df):
									rx, fx, x = pd[x]
									up.append((rx, x))
							elif df < 0:
								for iter_idx in range(-df):
									ny = y
									ry, fy, y = pd[y]
									down.append((fy, ny))
							while x != y:
								rx, fx, x = pd[x]
								up.append((rx, x))
								ny = y
								ry, fy, y = pd[y]
								down.append((fy, ny))
							abt_f = False
							for mv_f, nx_f in up:
								move(mv_f)
								cur_f = nx_f
								if measure() != tm:
									abt_f = True
									break
							if not abt_f:
								for mv_f, nx_f in down[::-1]:
									move(mv_f)
									cur_f = nx_f
									if measure() != tm:
										abt_f = True
										break
							if not abt_f and get_entity_type() == ENTITY_TREASURE:
								if num_items(ITEM_GOLD) < MAZE_GOLD_GOAL:
									use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
							tm = measure()
							sk1 = {tm: 1}
							if not tm:
								loc_tc = -1
								break
							tc = tm[0] + tm[1] * n
							loc_tc = tc
						if cur_f != c:
							xx = cur_f
							yy = c
							dxx = dp[xx]
							dyy = dp[yy]
							ddn = []
							while dxx > dyy:
								rx, fx, xx = pd[xx]
								move(rx)
								dxx -= 1
							while dyy > dxx:
								ry_, fy, yy = pd[yy]
								ddn.append(fy)
								dyy -= 1
							while xx != yy:
								rx, fx, xx = pd[xx]
								move(rx)
								ry_, fy, yy = pd[yy]
								ddn.append(fy)
							for mv_d in ddn[::-1]:
								move(mv_d)
					elif tc == c:
						if get_entity_type() == ENTITY_TREASURE:
							if num_items(ITEM_GOLD) < MAZE_GOLD_GOAL:
								use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
			else:
				loc_tc = -1
		move(fd)
		if nc == loc_tc:
			if get_entity_type() == ENTITY_TREASURE:
				if num_items(ITEM_GOLD) < MAZE_GOLD_GOAL:
					use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
		if get_ground_type() == GROUND_SOIL:
			if nc not in adj:
				pd[nc] = (rd, fd, c)
				dp[nc] = nd + 1
				ac.append(nc)
				adj[nc] = [c]
			elif nc not in ac:
				ac.append(nc)
				adj[nc].append(c)
			move(rd)
			continue
		stk = (rd, c, ac, stk)
		nd0 = nd
		nd += 1
		ac.append(nc)
		ac = [c]
		adj[nc] = ac
		own[nc] = True
		order.append((nc, c))
		pd[nc] = (rd, fd, c)
		c = nc
		dp[c] = nd
		k1 = None
		k2 = None
		k3 = None
		for dt in b:
			k0, dk0, f0, r0, b0 = dt
			if can_move(f0):
				nc0 = c + dk0
				if nc0 not in dp:
					if get_ground_type(f0) == GROUND_SOIL:
						pd[nc0] = (r0, f0, c)
						dp[nc0] = nd + 1
						ac.append(nc0)
						adj[nc0] = [c]
					elif k1:
						if k2:
							k3 = dt
						else:
							k2 = dt
					else:
						k1 = dt
						nc1 = nc0
				elif dp[nc0] < 0:
					pd[nc0] = (r0, f0, c)
					dp[nc0] = nd + 1
					ac.append(nc0)
					adj[nc0] = [c]
		if k1:
			cx = c % n
			if not (cx + c // n) % 2:
				if get_ground_type() != GROUND_SOIL:
					till()
			if k2:
				nks = None
				nks2 = None
				if k3:
					cl = (k1, k2, k3)
					pending += 3
				else:
					cl = (k1, k2)
					pending += 2
				for dt in cl:
					k0, dk0, f0, r0, b0 = dt
					if not k0:
						if c < rlo:
							nks2 = (dt, nks2)
						else:
							nks = (dt, nks)
					elif k0 == 1:
						if cx < rx0:
							nks2 = (dt, nks2)
						else:
							nks = (dt, nks)
					elif k0 == 2:
						if c >= rhi:
							nks2 = (dt, nks2)
						else:
							nks = (dt, nks)
					elif cx > rx0:
						nks2 = (dt, nks2)
					else:
						nks = (dt, nks)
				if nks2:
					if not nks:
						nks = nks2
					else:
						x0, r1 = nks2
						if r1:
							x1, r2 = r1
							nks = (x0, (x1, nks))
						else:
							nks = (x0, nks)
				kids[-1] = ks
				kids.append(nks)
				ks = nks
			else:
				kids[-1] = ks
				kids.append(None)
				ks = None
				cur_di = k1
				cur_nc = nc1
		elif pending:
			rd, c, ac, stk = stk
			move(rd)
			nd -= 1
	for sc in si:
		if dp[sc] < 0:
			dp.pop(sc)
	cnt = {root: 1}
	ro = None
	for x, px in order:
		cnt[x] = 1
		ro = (x, px, ro)
	half = len(own) // 2
	park = root
	while ro:
		x, px, ro = ro
		cx = cnt[x]
		if cx > half:
			park = x
			break
		cnt[px] += cx
	MAZE_OPEN_NEIGHBORS = adj
	MAZE_TILE_OWNER = own
	MAZE_HAS_SHORTCUT_WALL = False
	MAZE_WALLS_TO_CHECK = {}
	MAZE_PATHS_NEED_REBUILD = True
	MAZE_SHORTEST_PATHS = {}
	MAZE_PARENT_DIR = pd
	MAZE_TILE_DEPTH = dp
	MAZE_ROOT_TILE = root
	MAZE_WAITING_TILE = park
	MAZE_CURRENT_TILE = c
SNAKE_SHORTCUT_JUMP_TABLE = None
SNAKE_SHORTCUT_DIR_TABLE = None
SNAKE_BACKGROUND_TABLES_DRONE = None
def cyc_rep(base_list):
	repeated_list = base_list + base_list
	repeated_list += repeated_list
	repeated_list += repeated_list
	repeated_list += repeated_list
	repeated_list += repeated_list
	return repeated_list
def cyc_chunk(start_tile, end_tile):
	total_tiles = SNAKE_TOTAL_TILES
	neighbor_table = SNAKE_NEIGHBORS_PADDED
	corner_table = SNAKE_CORNER_NEIGHBORS
	all_dirs = ALL_DIRECTIONS
	turn_dir_indices = ((3, 0, 1), (0, 1, 2), (1, 2, 3), (2, 3, 0))
	edges_per_tile = []
	next_loop_dirs = []
	longest_jump_dists = []
	longest_jump_dirs = []
	shortest_jump_dists = []
	shortest_jump_dirs = []
	for tile_index in range(start_tile, end_tile):
		tile_neighbors = neighbor_table[tile_index]
		sorted_moves = []
		for dir_index in range(4):
			neighbor_tile = tile_neighbors[dir_index]
			if neighbor_tile < 256:
				loop_jump = neighbor_tile - tile_index
				if loop_jump < 0:
					loop_jump += total_tiles
				insert_pos = len(sorted_moves)
				sorted_moves.append((loop_jump, all_dirs[dir_index], neighbor_tile, dir_index))
				while insert_pos > 0 and sorted_moves[insert_pos][0] > sorted_moves[insert_pos - 1][0]:
					prev_pos = insert_pos - 1
					sorted_moves[insert_pos], sorted_moves[prev_pos] = sorted_moves[prev_pos], sorted_moves[insert_pos]
					insert_pos = prev_pos
				if loop_jump == 1:
					next_loop_dirs.append(all_dirs[dir_index])
		tile_edges = []
		max_jump_dist = 1000000
		max_jump_dir = 0
		min_jump_dist = 1000000
		min_jump_dir = 0
		for jump_dist, move_dir, target_tile, move_dir_index in sorted_moves:
			left_dir_index, straight_dir_index, right_dir_index = turn_dir_indices[move_dir_index]
			target_neighbors = neighbor_table[target_tile]
			target_corners = corner_table[target_tile]
			tile_edges.append((jump_dist, target_tile, move_dir, target_neighbors[left_dir_index], target_neighbors[straight_dir_index], target_neighbors[right_dir_index], target_corners[left_dir_index], target_corners[straight_dir_index]))
			if jump_dist != 1 and jump_dist != total_tiles - 1:
				if max_jump_dist == 1000000:
					max_jump_dist = jump_dist
					max_jump_dir = move_dir
				min_jump_dist = jump_dist
				min_jump_dir = move_dir
		edges_per_tile.append(tile_edges)
		if max_jump_dist == min_jump_dist:
			max_jump_dist = 256
		longest_jump_dists.append(max_jump_dist)
		longest_jump_dirs.append(max_jump_dir)
		shortest_jump_dists.append(min_jump_dist)
		shortest_jump_dirs.append(min_jump_dir)
	return [next_loop_dirs, longest_jump_dists, longest_jump_dirs, shortest_jump_dists, shortest_jump_dirs, edges_per_tile]
def cyc_tables(a, b):
	if a >= 5:
		dg = a - 5
		hp = None
		if not dg:
			hp = spawn_drone(dino_mk_pxy, 0)
		h1 = spawn_drone(dino_mk_tbl, 1, dg, 1)
		h0b = spawn_drone(dino_mk_tbl, 0, dg, 2)
		t0 = dino_mk_tbl(0, dg, 0)
		if h0b != None:
			t0 += wait_for(h0b)
		else:
			t0 += dino_mk_tbl(0, dg, 2)
		if h1 != None:
			t0 += wait_for(h1)
		else:
			t0 += dino_mk_tbl(1, dg, 1)
		if not dg:
			if hp != None:
				return (t0, wait_for(hp))
			return (t0, dino_mk_pxy(0))
		return t0
	if a >= 3:
		lo_lp, n_lp, base_r = b
		hi_lp = lo_lp + n_lp
		base_u = lo_lp * 256
		n = [None]
		for iter_idx in range(8):
			n += n
		out = n + n
		for iter_idx in range(n_lp):
			out += n
		out.append(None)
		nm = SNAKE_EMPTY_DIR_LIST
		d_off = 2 * (a - 3)
		nxt_e = None
		if a == 3:
			for lp in range(hi_lp, lo_lp - 1, -1):
				b0 = lp * 256
				off = b0 - base_u
				for ii, d_nx, u1, sd2, swm, d_sw2, st2, sd1, d_sw1, st1, kg2, ksw2, i2, i3 in base_r:
					nxt_e = (nm, d_nx, u1 + b0, sd2 + b0, swm + b0, d_sw2, st2 + b0, sd1 + b0, d_sw1, st1 + b0, kg2 + b0, ksw2 + b0, nxt_e, out[off + i2], out[off + i3])
					out[off + ii] = nxt_e
		else:
			for lp in range(hi_lp, lo_lp - 1, -1):
				b0 = lp * 256
				b2 = b0 + 2
				off = b0 - base_u
				for ii, d_nx, u1, sd2, swm, d_sw2, st2, sd1, d_sw1, st1, kg2, ksw2, i2, i3 in base_r:
					nxt_e = (nm, d_nx, u1 + b0, sd2 + b2, swm + b2, d_sw2, st2 + b0, sd1 + b2, d_sw1, st1 + b0, 0, 0, nxt_e, out[off + i2], out[off + i3])
					out[off + ii] = nxt_e
		return out[:n_lp * 256]
	if a == 2:
		nbd = ([], [], [], [])
		nv = []
		anv = nv.append
		a0, a1, a2, a3 = nbd[0].append, nbd[1].append, nbd[2].append, nbd[3].append
		for e0, e1, e2, e3 in SNAKE_NEIGHBORS_PADDED:
			a0(e0)
			a1(e1)
			a2(e2)
			a3(e3)
			loc_r = []
			if e0 < 256:
				loc_r.append(e0)
			if e1 < 256:
				loc_r.append(e1)
			if e2 < 256:
				loc_r.append(e2)
			if e3 < 256:
				loc_r.append(e3)
			anv(loc_r)
		pxy = []
		apxy = pxy.append
		px = SNAKE_TILE_X_LIST
		py = SNAKE_TILE_Y_LIST
		for loc_i in range(256):
			apxy((px[loc_i], py[loc_i]))
		return (nv, nbd, pxy)
	S = SNAKE_TOTAL_TILES
	q = S // 8
	hcs = []
	for a0, b0 in ((q, 2 * q), (2 * q, 3 * q), (3 * q, 4 * q), (4 * q, 5 * q), (5 * q, 6 * q), (6 * q, 7 * q), (7 * q, S)):
		hcs.append((spawn_drone(cyc_chunk, a0, b0), a0, b0))
	cs = [cyc_chunk(0, q)]
	for hc, a0, b0 in hcs:
		if hc != None:
			cs.append(wait_for(hc))
		else:
			cs.append(cyc_chunk(a0, b0))
	nx, d1, w1, d2, w2, ed = [], [], [], [], [], []
	for c in cs:
		nx += c[0]
		d1 += c[1]
		w1 += c[2]
		d2 += c[3]
		w2 += c[4]
		ed += c[5]
	g = [0]
	for iter_idx in range(8):
		g += g
	m = 1000000
	for q in range(2 * S - 1, -1, -1):
		i = q % S
		m += 1
		if d2[i] < m:
			m = d2[i]
		g[i] = m
	s8 = [256]
	for iter_idx in range(3):
		s8 += s8
	sw = s8 + []
	for r in range(7):
		b0 = 231 - 32 * r
		sw += (b0, b0 - 1, b0 - 2, b0 - 3, b0 - 4, b0 - 5, b0 - 6, 241, b0 - 8, 247, 246, 245, 244, 243, 242, 256)
	sw += s8
	swm = sw + sw
	base_r = []
	br_a = base_r.append
	for loc_i in range(255, -1, -1):
		st2 = loc_i + d2[loc_i]
		i2 = st2
		if i2 >= 512:
			i2 = 512
		st1 = loc_i + d1[loc_i]
		i3 = st1
		if i3 >= 512:
			i3 = 512
		swi = loc_i + swm[loc_i]
		br_a((loc_i, nx[loc_i], loc_i + 1, st2 - 256, swi - 256, w2[loc_i], st2, st1 - 256, w1[loc_i], st1, loc_i + g[loc_i], swi, i2, i3))
	hs = []
	for k in (3, 4):
		for a0, nl in ((1, 4), (5, 4), (9, 3)):
			if k == 3 and a0 == 9:
				continue
			hs.append((k, a0, nl, spawn_drone(cyc_tables, k, (a0, nl, base_r))))
	c3_9 = cyc_tables(3, (9, 3, base_r))
	nx_m = cyc_rep([nx[255]] + nx[:255])
	nx_m.append(nx[255])
	o = [-1]
	s = [-258]
	loc_b = [-5]
	for iter_idx in range(8):
		o += o
		s += s
		loc_b += loc_b
	o2 = o + [1000000000]
	o.append(1000000000)
	s.append(1000000000)
	loc_b.append(-5)
	dre = []
	idx = SNAKE_LOOP_INDEX_GRID
	for y in range(16):
		loc_r = []
		for x in range(16):
			loc_r.append(idx[x][y])
		dre.append(loc_r)
	dch = []
	dca = []
	ach = dch.append
	aca = dca.append
	loc_px = SNAKE_TILE_X_LIST
	loc_py = SNAKE_TILE_Y_LIST
	nb2 = SNAKE_NEIGHBORS_PADDED
	for loc_i in range(256):
		x = loc_px[loc_i]
		y = loc_py[loc_i]
		dhy = dre[y]
		if loc_i < 128:
			ry = y + 1
			ryo = ry <= 15
			dry = None
			ihr = 0
			if ryo:
				dry = dre[ry]
				ihr = dry[x]
			ach((x, y, 0, ry, ryo, 2, 0, 0, 7, ihr, nb2[loc_i], loc_i + 8, dhy, dry, (184, 1000000)[loc_i >= 72], South, North, nb2[loc_i][0]))
			aca((x, y, 0, 8 * y, y > 0))
		else:
			ry = y - 1
			ryo = ry >= 0
			dry = None
			ihr = 0
			if ryo:
				dry = dre[ry]
				ihr = dry[x]
			ach((x, y, 1, ry, ryo, 0, 2, 8, 15, ihr, nb2[loc_i], loc_i + 8, dhy, dry, (56, 1000000)[loc_i >= 200], North, South, nb2[loc_i][2]))
			aca((x, y, 1, 248 - 8 * y, y < 15))
	z0 = [None]
	for iter_idx in range(8):
		z0 += z0
	ut = [z0, z0 + []]
	for k, a0, nl, h in hs:
		if h:
			ut[k - 3] += wait_for(h)
		else:
			ut[k - 3] += cyc_tables(k, (a0, nl, base_r))
	ut[0] += c3_9
	u_tab, u_tab_d = ut
	return [u_tab, nx_m, None, None, ed, u_tab_d, [[o, o2], [s, loc_b], dch, dca]]
def get_tables():
	global SNAKE_BACKGROUND_TABLES_DRONE
	global SNAKE_SHORTCUT_JUMP_TABLE
	if SNAKE_BACKGROUND_TABLES_DRONE != None:
		table_result = wait_for(SNAKE_BACKGROUND_TABLES_DRONE)
		SNAKE_BACKGROUND_TABLES_DRONE = None
		global SNAKE_NEXT_LOOP_DIR
		global SNAKE_LOOP_NEXT_DIRS
		global SNAKE_SHORTCUT_DIR_TABLE
		SNAKE_SHORTCUT_JUMP_TABLE = table_result[0]
		SNAKE_SHORTCUT_DIR_TABLE = table_result[5]
		SNAKE_NEXT_LOOP_DIR = table_result[1]
		SNAKE_LOOP_NEXT_DIRS = table_result[4]
		global SNAKE_WRAP_256_TABLE
		SNAKE_WRAP_256_TABLE = table_result[6]
		global SNAKE_NEIGHBOR_BUILD_DRONE
		if SNAKE_NEIGHBOR_BUILD_DRONE != None:
			global SNAKE_NEIGHBOR_DIRS
			global SNAKE_TILE_NEIGHBORS
			global SNAKE_TILE_COORDS_PAIR
			SNAKE_TILE_NEIGHBORS, SNAKE_NEIGHBOR_DIRS, SNAKE_TILE_COORDS_PAIR = wait_for(SNAKE_NEIGHBOR_BUILD_DRONE)
			SNAKE_NEIGHBOR_BUILD_DRONE = None
		if SNAKE_BLOCK_ROW_MODES == None and SNAKE_BLOCK_BUILD_DRONE == None:
			global SNAKE_BLOCK_BUILD_DRONE
			SNAKE_BLOCK_BUILD_DRONE = spawn_drone(m6_blk_setup)
SNAKE_BACKGROUND_STARTED_FLAG = [False]
SNAKE_BLOCK_BUILD_DRONE = None
SNAKE_BLOCK_ROW_MODES = None
SNAKE_BLOCK_ROW_POSITIONS = None
SNAKE_BLOCK_COL_MODES = None
SNAKE_BLOCK_COL_POSITIONS = None
SNAKE_TILE_TO_BLOCK_INFO = None
def m6_path_to_dirs(dir_list):
	path_length = len(dir_list)
	suffix_slices = []
	append_suffix = suffix_slices.append
	step_offset = 16
	while step_offset < path_length:
		append_suffix(dir_list[step_offset:])
		step_offset += 16
	append_suffix(SNAKE_EMPTY_DIR_LIST)
	return suffix_slices
def m6_mk_pf(encoded_specs):
	pos_chars = '!#$%&()*+,-./0123456789:<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]^_`abcdefghijklmnopqrstuvwxyz{|}~¡¢£¤¥¦§¨©ª«¬®¯°±²³´µ¶·¸¹º»¼½¾¿ÀÁÂÃÄÅÆÇ'
	val_chars = 'ÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóô'
	fill_chars = 'õö÷øùúûüýþÿĀāĂăĄąĆćĈĉĊċČčĎďĐđĒēĔĕĖėĘęĚěĜĝĞğĠġ'
	copy_chars = 'ĢģĤĥĦħĨĩĪīĬĭĮįİıĲĳĴĵĶķĸĹĺĻļĽľĿŀŁłŃńŅņŇňŉŊŋŌōŎ'
	char_to_code = {';': -100}
	for char_index in range(128):
		char_to_code[pos_chars[char_index]] = char_index
	for char_index in range(45):
		char_to_code[val_chars[char_index]] = -1 - char_index
		char_to_code[fill_chars[char_index]] = -101 - char_index
		char_to_code[copy_chars[char_index]] = -201 - char_index
	fill_row_cache = {}
	decoded_tables = []
	for table_kind, size_tier, row_length, encoded_str in encoded_specs:
		table_rows = []
		append_row = table_rows.append
		current_row = None
		current_val = 0
		for encoded_char in encoded_str:
			char_code = char_to_code[encoded_char]
			if char_code >= 0:
				current_row[char_code] = current_val
			elif char_code >= -45:
				current_val = -2 - char_code
			elif char_code == -100:
				append_row(current_row)
			elif char_code >= -145:
				fill_value = -102 - char_code
				if not (fill_value in fill_row_cache):
					fill_buffer = [fill_value, fill_value, fill_value, fill_value, fill_value, fill_value, fill_value, fill_value]
					for double_step in range(4):
						fill_buffer += fill_buffer
					fill_row_cache[fill_value] = fill_buffer
				current_row = fill_row_cache[fill_value][:row_length]
			else:
				current_row = table_rows[-201 - char_code][:row_length]
		append_row(current_row)
		decoded_tables.append((table_kind, size_tier, table_rows))
	return decoded_tables
def m6_mk_exact_sf(dir_list):
	path_length = len(dir_list)
	suffix_list = [dir_list]
	append_suffix = suffix_list.append
	for start_step in range(1, path_length):
		append_suffix(dir_list[start_step:])
	append_suffix(SNAKE_EMPTY_DIR_LIST)
	return suffix_list
def m6_mk_exact_pf(dir_list):
	path_length = len(dir_list)
	prefix_list = [SNAKE_EMPTY_DIR_LIST]
	append_prefix = prefix_list.append
	for end_step in range(1, path_length):
		append_prefix(dir_list[:end_step])
	append_prefix(dir_list)
	return prefix_list
def m6_mk_str(move_string, tile_step_map, local_tile, char_dir_map):
	primary_dirs = []
	mirror_dirs = []
	append_primary = primary_dirs.append
	append_mirror = mirror_dirs.append
	step_index = 0
	for move_char in move_string:
		tile_delta, primary_dir, mirror_dir = char_dir_map[move_char]
		local_tile += tile_delta
		step_index += 1
		append_primary(primary_dir)
		append_mirror(mirror_dir)
		tile_step_map[local_tile] = step_index
	return (primary_dirs, mirror_dirs, tile_step_map)
def m6_blk_worker(worker_tasks):
	row_dir_maps = []
	corner_dir_maps = []
	for strip_height in (4, 8, 12):
		row_dir_maps.append({'E':(strip_height,West,East),'W':(-strip_height,East,West),'N':(1,North,South),'S':(-1,South,North)})
		corner_dir_maps.append({'E':(strip_height,East,West),'W':(-strip_height,West,East),'N':(1,North,South),'S':(-1,South,North)})
	zeros_16 = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
	zeros_32 = zeros_16 + zeros_16
	zeros_64 = zeros_32 + zeros_32
	zeros_96 = zeros_64 + zeros_32
	zeros_128 = zeros_64 + zeros_64
	row_zero_templates = (zeros_32, zeros_64, zeros_96)
	corner_zero_templates = (zeros_64, zeros_128, zeros_128)
	corner_start_tiles = (28, 56, 60)
	worker_results = []
	append_result = worker_results.append
	for task_item in worker_tasks:
		task_kind = task_item[0]
		if task_kind == 0:
			span_tier = task_item[1]
			mode_index = task_item[2]
			left_half_dirs, right_half_dirs, tile_step_map = m6_mk_str(task_item[3], row_zero_templates[span_tier] + [], 0, row_dir_maps[span_tier])
			block_span = span_tier + 1
			tile_count = 32 * block_span
			if span_tier == 0:
				left_suffixes = m6_mk_exact_sf(left_half_dirs)
				right_suffixes = m6_mk_exact_sf(right_half_dirs)
				left_prefixes = m6_mk_exact_pf(left_half_dirs)
				right_prefixes = m6_mk_exact_pf(right_half_dirs)
				corner_kind = 0
			else:
				left_suffixes = m6_path_to_dirs(left_half_dirs)
				right_suffixes = m6_path_to_dirs(right_half_dirs)
				left_prefixes = []
				right_prefixes = []
				for chunk_offset in range(0, len(left_half_dirs), 8):
					left_prefixes.append(left_half_dirs[chunk_offset:chunk_offset + 8])
					right_prefixes.append(right_half_dirs[chunk_offset:chunk_offset + 8])
				corner_kind = -span_tier
			append_result((0, span_tier, mode_index, (left_half_dirs, left_suffixes, left_prefixes, tile_step_map, North, tile_count, block_span, corner_kind, mode_index), (left_half_dirs, left_suffixes, left_prefixes, tile_step_map, East, tile_count, block_span, corner_kind, mode_index), (right_half_dirs, right_suffixes, right_prefixes, tile_step_map, South, tile_count, block_span, corner_kind, mode_index), (right_half_dirs, right_suffixes, right_prefixes, tile_step_map, West, tile_count, block_span, corner_kind, mode_index), tile_step_map))
		elif task_kind == 1:
			corner_tier = task_item[1]
			mode_index = task_item[2]
			corner_dir_map = corner_dir_maps[0]
			if corner_tier > 0:
				corner_dir_map = corner_dir_maps[1]
			south_exit_dirs, north_exit_dirs, tile_step_map = m6_mk_str(task_item[3], corner_zero_templates[corner_tier] + [], corner_start_tiles[corner_tier], corner_dir_map)
			block_span = 2
			tile_count = 64
			if corner_tier > 0:
				block_span = 3
				tile_count = 96
			south_corner_id = 2 * corner_tier + 1
			north_corner_id = south_corner_id + 1
			south_dir_chunks = []
			north_dir_chunks = []
			for chunk_offset in range(0, len(south_exit_dirs), 8):
				south_dir_chunks.append(south_exit_dirs[chunk_offset:chunk_offset + 8])
				north_dir_chunks.append(north_exit_dirs[chunk_offset:chunk_offset + 8])
			append_result((1, corner_tier, mode_index, (south_exit_dirs, m6_path_to_dirs(south_exit_dirs), south_dir_chunks, tile_step_map, South, tile_count, block_span, south_corner_id, mode_index), (north_exit_dirs, m6_path_to_dirs(north_exit_dirs), north_dir_chunks, tile_step_map, North, tile_count, block_span, north_corner_id, mode_index), tile_step_map))
		else:
			append_result((2, m6_mk_pf(task_item[1])))
	return worker_results
def m6_blk_setup():
	global SNAKE_BEST_BLOCK_MODES
	global SNAKE_BLOCK_SINGLE_DIRS
	global SNAKE_BLOCK_SINGLE_POS
	global SNAKE_BLOCK_COMBO_DIRS
	global SNAKE_BLOCK_COMBO_POS
	global SNAKE_BEST_COMBO_MODES
	global SNAKE_BLOCK_WRAP_8_TABLE
	global SNAKE_BLOCK_PAIR_LOOKUP
	SNAKE_BLOCK_WRAP_8_TABLE = (0,1,2,3,4,5,6,7,0,1,2,3,4,5,6,7)
	SNAKE_BLOCK_PAIR_LOOKUP = ((0,-1,-1,-1,-1,-1,13,11),(1,0,-1,-1,-1,-1,-1,15),(2,1,0,-1,-1,-1,-1,-1),(-1,2,1,0,-1,-1,-1,-1),(-1,-1,12,10,0,-1,-1,-1),(-1,-1,-1,14,1,0,-1,-1),(-1,-1,-1,-1,2,1,0,-1),(-1,-1,-1,-1,-1,2,1,0))
	tasks = [
	 [2, [(0, 0, 32, 'öË#$)-159>Ò(Ê*.26:?BCÕ,à0Ì4Ð8â=;ĢÝ#$()-å159>;ģÕ#$()á-;Ĥà#$(),;ĢÌ#$(),-0Ï159Ð>;ĦÑ#$(),-01Ð459;öÊ*.26:?BCÖ-Ø1Í5Û9Ô>;÷Ô#$(,048=>Ö-Ø1Í5Û9;ĩÛ#$(,048=>;ĩÍ#$(,0489=>;ĩØ#$(,04589=>;ĩÖ#$(,014589=>;øÒ&(*+.0Î,×/37<@Aæ26:?BCÓ4Ù8;ĮÚ&(+/37<@AË*.Ü0ã26:?BC;øÎ&(+,/37<@AÜ0Ó4Ù8;İÜ&(+,/37<@A;İÓ&(+,/037<@A;İÙ&(+,/0347<@A;üÌ!#$%&()+,-/034;ħÐ!%&+/37â*.26:<?@ABC;ýÑ#$(),-01;ĮÒ!#$%),48>×-1=Þ59;ÿÞ579<=@A;āß.12569:;đÕ!#$%&()+,-1;Ąæ26:?BC;ćã269:>?BC;Ēà!#$%&()+,/0á-347<@A;Ďà!#$%&()+,/0'), (0, 1, 64, 'ĂÉ!#$%&*,-./Ï()1ã08Ê4567Ð9Ë=>?@æAÑBÚEFÌGHåIÒJàMUVYâNÍOP×QÓRÎWXÔZ;ĢÉ+3<DLT]^Ú2:èCKSê[_`abcd;ģæ()0189BÚCKS[cdåJRZëNÉ_`ab;ĤÊ!#$%&*+,-./3<DLT]^_`ab;ĤË!#$%&*+,-./34567<DLT]^_`ab;ùì()0189ABÚ2:=CEFKS[cdåIJRZàMUVYóNÍOP×QÎWX;ú×()0189ABIJQRZÚ2:=CEFKS[cdàMUVYóNÎWX;ûÚ+,234:<=>CDEFKLST[]^cd;üã028:Ð49è5>CEKSí6=ê7[_`abcdÑ?Bé@òAIâFGHNÒJÞMUVÙOPWXÓQRÔYZ;ĪÏ02:Ð68é7ð=ÑAÒIß[_`abcd;īè4=FMNUVé6?GHIJOPQRWXYZß89AB;Ĭé89ABè[abcdÏ_`;ĭÏ6789?@AGHIOPQWXYèBJRZ;ýð=>Ñ?ABÝ@KS[abcdÙEOPWXâFGHNÒIJÞMUVÓQRÔYZ;ýÝ=>?@EFGHJKRSZ[abcd;þä+,3ð4=>ÙEOPSWX[cdâFGHNÒIJÞMUVÓQRÔYZ;þÙEFGHIMNOPQSUVWXZ[cd;ÿä+,-.3ð45<=>?@DâFGHNOPÞMUVWXÓQRÔYZ;ÿâFGHMNOPQRUVWXYZ;Āä+,-.3ð456<=>?@DÞEFMNOUVWXÔYZ;Āð+,3456<=>?@D;āä+,-.3456<DLT]^Þ=>EFGMNOPUVWX;ķä=Ô>EFGMNOPUVWX;Ăç#$%&(),4=EMUVWXYÜ-./0Ø5678>?ABñ@áFGHINOPQÖJRïZ;Ĺï#$%&(),4=EMUVWXY;ĹÖ#$%&(),4=EMUVWXYZ;Ĺî#$%&(),4=EJMRUVWXYZñFØGHNOPÕIQ;ĂÛ#$%&,4=EMUVWXÜ-./05678ñ>?@AFGHN;ĽÛ-.5Õ/0678;ľÛ>FNÕ?@AGH;ăá6789:>?@ABCFGHINOPQ;č×!#$%&()*/01789@ABHIJPQRZó+,-.3456<?DGLNO;ąî#$%&(),-./014=EJMRUVWXYZ;čó()+,-.034568<?ADGIJLNO;Đê+,-./37<CDKLT[]^_`abcdí456=EMSUòAGIJORVWXYZ;Ēì()+,01389<ABDLT]^;Ęæ!#$%&()*/01789@ABJPQRXYZ;ėí456=>?@AEFGHIMSU'), (0, 2, 96, 'ĂÉ!#$%&()*+.01234567IUÏ,-89Ê=?@ABCDô>JéEQ^ÐFËKLMNOPÑRáVWXÙYZÌ[]Ò_æbnvÜcopqrsídefgÍhi×jÓkÎtuÔw;ĢÉ/<HTamyzì:GSë`lx{|}~¡¢£¤¥¦;ģ×,-89Ê>îFRËJíVWXÌYZé_kw;öëPQ]^_`ijklstuvwx{|}~¡¢£¤¥¦;ĤÊ!#$%&()*+.1234567ì/0<HT`almxyz{|}~¡¢£¤¥¦ËIÜU;÷ß9:FGRS[]^_`hijkltuvwx{|}~¡¢£¤¥¦;ĦË!#$%&()*+.567=>?@ABCDì1234×EFQR^_kwÜVdeÌWXÍfïg;ĨÌ!#$%&()*+.567=>?@ABCDJKLMNOPÜI;ĩÌ,-8EIQUV^bcdefghijnopqì9FR_krstuvw;ú×,-89EFQR^_jkwï/0<HTagmyzÜ:GIJSUVWX`cdelopqrsx¥¦æbnvÎtu;ûÜ/0:<=GHIJKSTUVWX`acdefklopqrswx¥¦;üÐ=?@ABCEFô>JKåDâLÑMQRÙNOPYZfqrÛS`lx{|}~¡¢£¤¥¦áVWX[]cÒ^_èbnoÞdipstuãeghÓjkÔvw;ĭÏ=bnpô?@ABCLMVWXcdåEFNOPQRYZ[]^_fghijkrstuvwÛeoq;ĮôDEFNOPQRYZ[]^_jkÛfghirstuvw;įÏ>?@ABCDEFJKLMNOWXYZ[dÛPQRV]^_cjk;ýÙIJNOPUYZfqrÑKMQRâLáVWX[]cÒ^_èbnoÞdipstuãeghlÓjkÔvwäx}~¡¢£¤¥¦;ýâLMNOPQRXYZ[]^_efghijkqrstuvw;ıÑ!#$%&()*+,-.56789:>?@ABCDEFGLS`ä/01234<HTamyz{|Ý=;þÙIJNOPUVWYZcdfopqrvwx¡¢£¤¥¦ãX[]^eghijl;ĳÒ!#$%&()*+,-.789:@BDEFGLMNOQRS`lä56CPÝ>Að?IJKUáYZÞefgqrÓh;ĵä=IUbnÒ>?AJKádefghijkopqrstuvw;ĀÝ/0123456<=>ABCHTamyz{|}~¡¢ð?@IJKLUVWXèbcnoÞdefgipqrstuÔvw;ķÞ/01234<=>Ó56ABCHTamvwyz{|}~¡¢ðbcno;āÝ/0123456<=>?@ABCHIJKLTamyz{|}~¡¢èUVWXYbcdefgnopqrstu;ĹÝUVWbcdnoÔXYefgpqrstu;ąÕ!./9:<EGHST`ajlmxyz{|}~¡¢£¤¥¦ê123>?@Ú45678ABCDçFR_kàJKLMNOPQòY^fñZ[]ghi;Ļç#$%&()*+,-0=IUbnopqrstuvwàVWòXZ[]egÖcdhi;ļÖ#$%&()*+0=IUbefgnopqrstuÕ,-FR]^_kvwàXYZ[;ĽÖ12>?Õ345678@ABCD;ľÖJKVWÕLMNOPQXYZ[;Ĝ×!#$%&()*+,-.789DEFPQR]^_ijkwæ>IJUVWX`bcdeflnopqrstuvx~¡¢£¤¥¦;ąñ9:ABCDEFGMNOPQRSYZ[]^_`fghijkl;ćê123>?@JV^_jkvw;ċð?@ABIJKLMNOUVWXYZbcno;Ķá!#$%&()*+,-.9:?@ABFGJKLMNORS^_`lä78>DEQ;ŀæ!#$%&()*+,-.78DEPQR]^_ijkwï9F;ĔòXYZ[]^efghij;Ėî/0123456<=CFHIORTUabmnoxyz{|}~¡¢£¤¥¦ó>?@ABíJKLMNPVWXYZ]cdefghi;Ňí/0<=HITUabmyz{|}~¡¢£¤ó123456COnoéFRx¥¦;ňó/0<=HIJLMPTUV]abcmyz{|}~¡¢éKNWXYZdefghi£¤'), (2, 0, 32, 'õÉ!Ê#Ë$Ì%Í&Î(Ï)*+;ĢÐ,-.Ñ/Ò0Ó1Ô2;õÉ!Õ#Ö$%×&Ø(Ù)Ú*;ĢÛ()È*+;ģÈ12;ĤÈ()*;ĥ;ĢÜ)Ý*È+;ĩ;ĤÞ$%&ß()*+;ĤÈ*;Ħà/01;õÉ!Ê#Ë$á%;ģ;īâ()*+,-;ģÈ2;Ĥ;Ĥã&()*+,-./;ĦÈ0;ħØ(;õÉ!Ê#;ī;ĭ;ĥä&å(È);Ĺ;ĩÈ*;ĳ;Į;ĹÈ(;İ'), (2, 1, 64, 'õÉ!Ê#$%&Ë(;ĢÌ);ģÍ*;ĤÎ+;ĥÏ,;ĦÐ-./0;ĢÑ(Ò)*Ó+Ô,Õ-.;ĨÖ+×,-./;ĨÖ+Ø,Ù-È.;ĪÚ-Û.;īÜ.Ý/01;ĬÞ/0ß123456;Ģà#$%&()*+,-./á012â34ã5ä678å9:æ<=>?;Įç5È6789:<=>?;Ħè-;įã5é6;Ī;ħ;Į;ıä678;ĩ;īÜ.Þ/0;ĨÈ,-.;İê./01;į;ī;ĢÑ(ë)*;ĭ;ĥì,;Ĥí+;įÈ012345;Ĩ;ĸÔ,;ļî+,-;Ŀ;ľ;Ń;ı;įÈ345;Ĭ;ĵå9:;ļ;Ĺ'), (2, 2, 96, 'õÉ!Ê#$%&()*+Ë,Ì-./0123456789:<;ĢÍ-Î./0123456789:<=>?@ABCD;õÉ!Ê#$%&()*+Ë,Í-Ï.;ĤÐ/Ñ01234;ĤÐ/Ò0;ĦÓ12;ĢÔ,-.Õ/0Ö123456×789:<=>?@ABC;ĢÔ,-.Ø/Ù0123456789:<;ĤÔ,-.Ø/Ú0Û1;ĪÜ1Ý2;īÞ2ß3;Ĭà34á56789:<;Ģâ#$%&()*+,-./0123456ã789:ä<=å>?æ@ABCD;Į;Ħç1;Įè789È:<=>?@ABCD;Ī;Įé>?@ABÈCD;Ĩ;ħ;ĭ;Ĭê456789:<;ģ;ĮÈ@ABCD;īë3;ĩ;Ī;ĺ;ĪÕ/0È1;İì2345;Ĺí<=>È?;Ĭà34;Ĥî.ï/ð0123456;ĳ;Ģ;ĥ;Ĥî.ï/;Ĥî.;Ŀ;ķ;ı;ŀ;ł;ľÖ123456')]],
	 [2, [(1, 0, 64, 'öÊIJËMNÌQRÍUVÎYZÏ^_;÷Ð!#$%&*+./2367<=ËMNÌQRÍUVÎYZÏ^_;øÐ!#$%&*+./2367<=ÌQRÍUVÎYZÏ^_;ùÐ!#$%&*+./2367<=ÍUVÎYZÏ^_;úÐ!#$%&*+./2367<=ÎYZÏ^_;ûÐ!#$%&*+./2367<=Ï^_;ħÎ^_'), (1, 1, 128, 'öÔ!#$%&()*+23<£«´¼ÄÅÓ,4=>DEFLMNTUVWXYÕ-5Ñ:CKÊrsËz{Ì¤¥Í¬®Îµ¶Ï½¾;÷Ô!#$%&()*+23<£«´¼ÄÅÓ,4=>DEFLMNTUVWXYÕ-5Ñ:CKËz{Ì¤¥Í¬®Îµ¶Ï½¾;ģÓ-5:Cz{¤¥¬®µÊK¶½¾;øÑ!#$%&()*+23:<CDKLTUVWXYÕ,-45=>FNÒEMÌ¤¥Í¬®Îµ¶Ï½¾;ùÑ!#$%&()*+23:<CDKLTUVWXYÕ,-45=>FNÒEMÍ¬®Îµ¶Ï½¾;ĦÌ,-45=>EFMN¬®µ¶½¾;úÐ!#$%&()*+23<DLTUVWXYÕ,-45=>FNÒ:CEKMÎµ¶Ï½¾;ûÐ!#$%&()*+23<DLTUVWXYÕ,-45=>FNÒ:CEKMÏ½¾;ĩÐ,-4=EMÎ5:>CFKN½¾;üÒ!#$%&()*+23:<CDEKLMTUVWXYÕ,-45=>FN;ÿÕ,-./4567=>?@FGHNOPQR;ĀÔ!#$%&()*+./0123<IJQR£¦«¯´·¼¿ÄÅÆÇ'), (1, 2, 128, 'öÏ&()*/2:@hipx¢ª³´»¼Ö7CHIKPQSXY[muy£«Þo¥×vw~¨±¹ÐzÊ{Ó}§°¸ÀÁÂÃÄÅÛ¡Õ¤¬®µ¶½¾Ô©²Üº;öÊvwxy{ÐzÓ}§°¸ÀÁÂÃÄÅË~¡£¤¥Ñ¢»Ì¨©ª«¬Ù®³´µ¶¼½¾Í±²Î¹º;ģÐvwxy{~¡¢£¤¥¨©ª«¬®±²³´µ¶¹º»¼½¾;öÓ}~¡§¨©°±²¸¹ºÀÁÂÃÄÅ;÷Ò&()*/27:@CHKPXYË~¡£¤¥Ñ¢§°¸»ÀÁÌ¨©ª«¬Ù®³´µ¶¼½¾Í±²Î¹º;÷Ñ¡¢£¤§©ª«¬°²³´µ¸º»¼½ÀÁ;øÒ&()*/27:@CHKPXYØ0189ABIJQRSZ[cdklst|¦¯·¿ÆÇÌ¨©ª«¬Ù®³´µ¶»¼½¾Í±²Î¹º;øÙ¨©ª«¬®±²³´µ¶¹º»¼½¾;ùÒ&()*/27:@CHKPXYØ0189ABIJQRSZ[cdklqrst|¦¯·¿ÆÇÍ±²³´µ¶Î¹º»¼½¾;úÒ&()*/27:@CHKPXYØ0189ABIJQRSZ[cdklqrst|¦¯·¿ÆÇÎ¹º»¼½¾;īØ&()*/27:@CHKPXY»¼¾Í¹º½;ûÒ&()*/012789:@ABCHIJKPQSXYZ[cdklqrst|¦¯·¿ÆÇ;üÖ0179ABCHIJKPQRSXY[bdjlmqrtuy|}£¦§«¯°·¸¿ÀÁÂÃÄÅÆÇÜZcksºÞfgno{¥×vw~¨±¹Õz¤¬®µ¶½¾Û¡Ô©²;ĮÔfgnovw~¡¨±¹Õ{¥;üÜ9BJRZcksºÔfgnovw~¡¨©±²¹Õmuz{}¤¥§¬®°µ¶¸½¾ÀÁ;İÏ9Bfgnovw~¡¨©±²¹ºÕJRZcks;āÜ&(/01789@ABHIJPQRSXYZ[bcdjklmqrstuy|}£¦§«¯°´·¸º»¼¿ÀÁÂÃÄÅÆÇß)*2:CK;āß&()*/012789:@ABCHJKPSXY[bdjlt|¦¯·¿ÆÇ;ăÝfgnovwz{~¡¤¥¨©¬®±²³´µ¶¹º»¼½¾;ĄÛ&()*/012789:@ABCHIJKPQRSXY[bdjlqrty|¡¢£¦¯°·¸¿ÀÁÂÃÄÅÆÇÞZcfgknosz{¤¥;ĵ×Zcfgknosz{¤¥;ĄÚ&()*/012789:@ABCHIJKPQRSXY[bdjlqrty|£¦¯·¿ÄÅÆÇ'), (3, 0, 64, 'õÉ!#$;ĢÊ%;ģË&;ĤÌ(;ĥÍ);ĦÎ*Ï+,-./012;ĦÎ*;ħ'), (3, 1, 96, 'õÉ!#$%&();ĢÊ*Ë+,-.;ĢÊ*Ì+;ĤÍ,Î-./012;ĤÍ,Ï-;ĦÐ.Ñ/0123456;ħÒ/012345678;ħ;ĥ;ĨÓ9:<=;ģÔ/0123456;Ĭ;ī'), (3, 2, 96, 'õÉ!Ê#$%&()*Ë+,-.Ì/0123456789:<=>?@ABCDEFGHIJKLMNOPQRSTUVWX;õÉ!Ê#$%&()*Í+Î,-./;ģÏ,Ð-È./;ĤÑ-;ĥÒ.Ó/01234;ĦÔ/0123456;ģÕ#$%&Ö()×*Ø+,-./012;ĤË+,-.;ģ;ħ;Ģ;ĨÙ+Ú,-./0123456789:<=>?@A;Ĩ;ĨÛ*+,-./0123456789:<=>?@ABCDEFGHIJKLMNOPQRST;ĨÜ(Ý)*Þ+,-./012;Ħ;Ĥ;İ;õÉ!Õ#$%&Ü(Ý)*;ĴÖ()×*Ù+;į;ĴÈ)*;ĭ'), (4, 0, 32, 'öË#$)-159>Ò(Ê*.26:?BCÕ,à0Ì4Ð8â='), (4, 1, 64, 'ĂÉ!#$%&*,-./Ï()1ã08Ê4567Ð9Ë=>?@æAÑBÚEFÌGHåIÒJàMUVYâNÍOP×QÓRÎWXÔZ'), (4, 2, 96, 'ĂÉ!#$%&()*+.01234567IUÏ,-89Ê=?@ABCDô>JéEQ^ÐFËKLMNOPÑRáVWXÙYZÌ[]Ò_æbnvÜcopqrsídefgÍhi×jÓkÎtuÔw'), (5, 0, 64, 'õÉEFÊIJËMNÌQRÍUVÎYZÏ^_'), (5, 1, 128, 'õÉjkÊrsËz{Ì¤¥Í¬®Îµ¶Ï½¾'), (5, 2, 128, 'õÉfgnÏhpx¢ª³»Þo×vw~¨±¹Û¡Ô©²Üº')]],
	]
	m6_rstr = (('EEEEEEENWWWWWWWNEEEEEEENWWWWWWW', 'EEEEEEENNNWWWWWWSEEEEESWWWWWWNN', 'NNEEEEEESWWWWWSEEEEEENNNWWWWWWW', 'EEEENWWWWNEEEEESSEENWNENWWWWWWW', 'EEEEEEENNNWWWSEESWWWWWWNEEENWWW', 'NNEESWSEEEEEENWWWWNEEEENWWWWWWW', 'EEEENWNEESSEENWNENWWWWWWSESWWNN', 'EEEEENWNEESSENNNWWWWWWSEESWWWNN', 'EEEEENWWWWWNEEEEEESSENNNWWWWWWW', 'NESENESENESEENWNENWWSWNWSWNWSWN', 'NNEEEESWWWSEEEEEENWWNEENWWWWWWW', 'EEEEEEENNNWSSWWWWWWNEEEEENWWWWW', 'EENWWNEEESSEEEENWWWNEEENWWWWWWW', 'EEEEEEENNNWWWWWSEEEESWWWWWWNENW', 'NESEEEEEENWWWWWNEEEEENWWWWWWSWN', 'EEEEEEENNNWWWWSEEESWWWWWWNEENWW', 'NNEEEEESWWWWSEEEEEENWNENWWWWWWW', 'NNESSEEEEEENWWWWWNEEEEENWWWWWWW', 'EEEEEEENNNWWSESWWWWWWNEEEENWWWW', 'NNEEESWWSEEEEEENWWWNEEENWWWWWWW', 'ENWNEESSEEEEENWWWWNEEEENWWWWWWW', 'NESENESEEEENWWWNEEENWWWWSWNWSWN', 'EEEEEEENNNWSSWNNWSSWNNWSSWWNENW', 'EEENWWWNEEEESSEEENWWNEENWWWWWWW', 'EEENWNEESSEEENWWNEENWWWWWWSSWNN', 'EEEEENESENNNWSWNWWWWSEEESWWWWNN', 'NNESSEEEEEENNNWSSWNNWWSESWWNNWW', 'EENESEEEENNNWSSWWNENWWSWNWSSWNN', 'EEENNEEESWWSEEENNNWWWWWWSESWWNN', 'NESEEEEEENNNWWWWSEEESWWWWNNWSWN'), ('NNNNESSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNESSSSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWW', 'NNNNNNEESWSESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWWWW', 'NNNNNNEEESWWSEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWNEEENWWWWWWW', 'NNNNNNEEEESWWWSEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWNEENWWWWWWW', 'NNNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWNENWWWWWWW', 'NNNNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWWWW', 'EEEEEEENNNNNNNWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNN', 'EEEEEEENNNNNNNWWWSEESSSSSWWWWWWNNNNNESSSSEEEENNNWSSWWNENWNENWWW', 'NNNNEEEEENWWWWWNEEEEEESSSWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWWWW', 'EEEEEEENNNNNNNWWWWSSWSSSENNESSENNNWNEESSSSSWWWWWWNENWNENWNEENWW', 'NNNNNNEEESEESESWSESWWNNNWSSSWNNNNWSSSSSEEEEEENNNNNWNENWWSWNWWWW', 'NNNNEEEEEESWWSSWNNWWSESWSEEEEEENWWNEENNNNNWWWWWWSEEEEESWWWWWWNN', 'EEEEEEENNNNNNNWWWWWWSEEEEESSSSSWWWWWWNNNESSEEEENNNWWSESWWNNWWNN', 'EEEEEEENNNNNNNWWWWWWSSSSSENNNNESSSSENNNNEESWSESWSESWWWWWWNNNNNN', 'NNNNNNEESWSEEESWWWSEEESWWWSEEEEEENWWNEENNNNNWWWSEESSSWNNWWNNWWW', 'NNNNNNEEEEEESSSSSWNNNNWSSSSWNNNNWWSESWSESWSEEEEEENNNNNNNWWWWWWW', 'NNNNNNESENESSWWSSSSEEEEEENNNNNNNWSSSSSSWWWWNNESEENWNENWNENWWWWW', 'NNNNEEEEENESSSSWNNWSSWNNWWSESWSEEEEEENNNNNNNWSWNWWWWSEEESWWWWNN', 'EEEEEEENNNNNNNWWWSSSSSENNNNESSSSSWWWNNNNNNWSSSSSSWWNENWNENWNENW', 'NNNNNNEEEESSSSENNNNESSSSSWWWNNNNWWSESWSESWSEEEEEENNNNNNNWWWWWWW', 'NNNNNEENESENESSWWWWSEEEESWWWWSSENESENESEENWNENWNENWNENWWWWWWSWN', 'NNNNNNEEEEEESWWWWWSSSSSENNNNEEEESWWWSSSEEEENWWWNEEENNNNNWWWWWWW', 'NNNNEEEENNEESWSESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWSSWNNWSSWNN', 'NNNNEEENWWWNEEEESSENNESSSWWWWWSSSENNESSENNESSEENWNENNNNNWWWWWWW', 'EEEEEEENNNNNWSSSSWWWWWWNNNNNESSSSENNNNESSSSEENWNENWNEEENWWWWWWW', 'NNNNNNESSSSEEEEESWWWWWSEEEEEENNNNNNNWWWWSEEESSSWNNWWSESWWNNNNWW', 'NNNNNNESSEEEENWWWNEEEESSSWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWWWW', 'NNNNNEESWSSSSEEEEEENNNNNNNWSSWSESWSESWWNWSWNNEENWNENENWWSWNWSWN', 'NNNNEEENESSEESWWWNWWSESWSEENESENESENNNNWWNEENNWSWNWSWNWWSESWWNN', 'NNNNEEEENWWWWNEEEEESSSWWWWSSSEEEEEENWWWWWNEEEEENWNENWNENWWWWWWW', 'NNNNNEESWSESWSSENESEEEENWWWNWNNNEESWSESEENWNENWNENWWSWNWSWNWSWN', 'EEEEEEENNNNNNNWWWWSEEESSSSSWWWWWWNNNNNESSSSENNESSEENWNENWWWNNWW', 'EEEEEEENNNNNNNWSSSSSSWWWWWWNNNNNESSSSENNNNESSSSEENWNENWNENWWWWW', 'NNNNNNEEEEESWWSSSSWNNNNWSSSSSEEENNNNESSSSEENWNENWNENWNENWWWWWWW', 'EEEEEEENNNNNNNWWWWWWSEESSSSENNNNEESWSESWSESWWWWWWNEENWWNEENWWNN', 'NNNNNEEEENEESWSESWWNWWWSEESEEESWWWWNWSSEEEEEENNNNNNNWWWWSWNWSWN', 'NNNNEEEEENESSSWNWWWWSEEESWWWSEEEENESENNNNNNNWSWNWSSWWWWNEEENWWW'), ('NNNNNNNNESSSSSSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEESWSESWSESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEESWWSEESWWSEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWNEEENWWWNEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEEESWWWSEEESWWWSEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWNEENWWNEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWNENWNENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNNNESSSSSSSSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWW', 'NNNNNNNNNNEESWSESWSESWSESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWWWW', 'NNNNNNNNNNEEESWWSEESWWSEESWWSEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWNEEENWWWNEEENWWWNEEENWWWWWWW', 'NNNNNNNNNNEEEESWWWSEEESWWWSEEESWWWSEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWNEENWWNEENWWNEENWWWWWWW', 'NNNNNNNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWNENWNENWNENWWWWWWW', 'NNNNNNNNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWWWW', 'EEEEEEENNNNNNNNNNNWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNNNN', 'EEEEEEENNNNNNNNNNNWWWWWWSEEEEESWSESWSESWSESSSWNNWSSWNNWSSWWNENWNEEEENWWWWNNNESSEEENWWNEENWWWWNN', 'NNNNNNNNEEEEENWWWWWNEEEEEESSSWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWWWW', 'EEEEEEENNNNNNNNNNNWSSSSSSSWWSEESSWNWSWWWWNNNNNNNNNESSSSSSSSEENWNENWNNNNNESSSSESENNWNENWNENWWWWW', 'NNNNNNNNNNEEESSSSESEESWWSEESWWSWNNNNWNNNNWSSSSSESWSESWSEEEENESENNNNNNNNNNNWSSSSSWNWNENWNENWWWWW', 'EEEEEEENNNNNNNNNNNWWWWWWSSSSSSENNNNNESSSSSSWWSEEENNNNNNNEESWSESWSESWSESWSESWWNWSWNWSWNNNNNNNNNN', 'NNNNNNNNNNESSSSSSSSSSEEEEEENWWWNEEENNNNNWSSSSWNNNNNEENNNWWWWSEEESWWWSESSSSSWSSWNNNENWNENWNNNNWW', 'NNNNNNNNEEEEEESSSSSSWNNNNNWSSSSSSWNNNNNNWWSESWSESWSESWSEEEENESENNNNNNNNNNNWSSWNNWWWWSEEESWWWWNN', 'NNNNNNNNNNEEEEEESWWWWWSESWSESWSSSSSENNNNESSSSENNNNESSSSEENWNENWNENWWWWNEEEENWWWWNEEEENNNWWWWWWW', 'NNNNNNNNNNEEEEESSESSSSSWNNNNWNNWWWSSSSSSSSSENNNNNNNNESSESWSESWSSSEEEENWWWNEEENNNNNNNWNENWWWWWWW', 'NNNNNNNNEESWSESWSESWSESWSEEEEEENNNNNNNNNNNWWWWWWSEEEEESWWSEESWWSEESWWSEESWWSEESWWWNNNNNNNNWWWNN', 'EEEEEEENNNNNNNNNNNWWWWWWSEESSSSSSSSENNNNNNNNEESWSESWSESWSESWSESWWWWWWNNNNNNNESSSSSSENNNNNNNWWNN', 'NNNNNNNNNNEEEESSSSSSSSENNNNNNNNESSSSSSSSSWWWNNNNNNNNWWSESWSESWSESWSESWSEEEEEENNNNNNNNNNNWWWWWWW', 'NNNNNNNNNNEESWSESWSESWSEENNNNNNESSSSSSENNNNNNESSSSSSSWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWWWW', 'NNNNNNNNNNEEESEESSSSSWNNNNWSSSSWNNNNNWSSSSSSEEEESWWWWSSENESENESEENWNENWNENWNENWNENWNENWWSWNWWWW', 'NNNNNNNNNNEEEESSWNWWSESWSSSSSSSEEEEEENWWWWWNEEEEENNNNNNNNNWSSSSSSSSWWWWNEEENWWWNENESENNNNNWWWWW', 'NNNNNNNNNNESSEENWNEESSENNESSSWWWWWSEEEEESWWWWWSSSSSEEEEEENWWWWWNNNESSEEEENWWWNEEENNNNNNNWWWWWWW', 'NNNNNNNNEEEEENESSSSSSSSWNNNNNNWSSSSSSWNNNNNNWWSESWSESWSESWSEEEEEENNNNNNNNNNNWSWNWSSWNNWSSWWNENW', 'EEEEEEENNNNNNNNNNNWWWWWSEEEESSSSSSSSSWWWWWWNEEEEENWWWWWNNNNNESSSSENNNNESSSSEENWNENWNENWWWWWNENW', 'NNNNNNNNNNEEEEEESSSSSSSSSWNNNNNNNNWSSSSSSSSWNNNNNNNNWWSESWSESWSESWSESWSEEEEEENNNNNNNNNNNWWWWWWW', 'NNNNNNNNEENEENEESWSESWWNWSWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWSWNWSSWNN', 'EEEEEEENNNNNNNNNNNWWWWWWSSSSSSSSSENNNNNNNNEEEESWWWSSSSSSSENNNNNNEESWSESWSESWSESWWWWWWNNNNNNNNNN', 'NNNNNNNNESSSSSSSSEEEEEENNNNNNNNNWWNEENWWWSSWSEEESSSSSSSWWWWNEEENWWWNEEENNNWSSWWNENWNNWWNEEENWWW', 'NNNNNNNNEEEESWWWSSSSSSSEEEEEENNNNNNNNNNNWWWWWWSEEEEESSSSSSSSSWNNNNWSSSSWWNENWNENWNEEENNNWWWWWNN', 'NNNNNNNNEENESEESSSSSSWNNNNNWSSSSSWNNNNNWSSSSSSSENESENESEENWNENWNENWNENWNENWWWNEEENWWWWSWNWSSWNN', 'NNNNNNNNEENNESSSWWSSSSSSSEEEEEENWWWWWNEEEEENNNNNNNNNWSSSSSSSSWNNWSSWWNENWNEEENWNENWNENWWWWSSWNN', 'NNNNNNNNEEEEENESSSWNWWWWSEEESWWWSEEESWWWSSSEEEEEENWWWWWNEEEEENNWSWNNEENNNNNNWSWNWWWWSEEESWWWWNN', 'NNNNNNNNNNEEEEESSESSSSSWWSEESWWWNNWNEEENWWWNEEENWWWNEENWWWSSSSSSSESWSEEEEEENNNNNNNNNWNENWWWWWWW', 'EEEEEEENNNNNNNNNNNWSSSWWSEESWWWNNNEENNWSWNWWSESSSSSEEEESSSSWNNNWWWSEESSWNWSWWNENWNENWNENWNENWNN', 'EEEEEEENNNNNNNNNNNWWWWWSEESSSSSSENNNNNNESSSSSSSSSWWWWWWNEEEEENWWWWWNNNNNESSSSEENWNENWNENWWWNENW', 'NNNNNNNNEENEENEESWSWWSWWSESWSSSENNENNENESESWWSEESWWWSEEESWWWWWSEEEEEENNNNNNNWNENNNWWWWSWNWSSWNN', 'NNNNNNNNNNESSSSSSSSEEEENWWWNNNNNNNESSSSSSENNNNNNESSSSSSESSSWWWWWSEEEEEENNNNNWNENWNENWNENWWWWWWW'))
	m6_cstr = (('NENWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWWSEEEEEESWWWWWWW', 'NEENWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWSEEEEESWWWWWWW', 'NEEENWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWSEEEESWWWWWWW', 'NEEEENWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWSEEESWWWWWWW', 'NEEEEENWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWSEESWWWWWWW', 'NEEEEEENWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWSESWWWWWWW', 'NEEEEEEENWWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESSSWWWWWWW', 'NEEEEEENWWWWWWWSSWWWWWWNNNEEEESWWWSEEEENNEEEEEEEEEESWSESWWWWWWW'), ('NNNNNENWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWWWWSEEEEEESWWWWWWW', 'NNNNNEENWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWWWSEEEEESWWWWWWW', 'NNNNNEEENWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWWSEEEESWWWWWWW', 'NNNNNEEEENWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWSEEESWWWWWWW', 'NNNNNEEEEENWWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWSEESWWWWWWW', 'NNNNNEEEEEENWWWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWSESWWWWWWW', 'NNNNNEEEEEEENWWWWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESSSWWWWWWW', 'NNNNNEEEEEENWWWWWWWSSSSSSWWWWWWNNNNNNNESSSSSSEEEENNNNNWSSSSWWNENWNENWNEEEEEEEEEEEEESWSESWWWWWWW', 'NNNNNEEEENWWWWWSSSSSSWWWWWWNNNNNNNEEEESWWWSEEESWWWSSSENNESSEENWNENNNNEEEEEEEEEESWWWSEEESWWWWWWW', 'NNNNNEEEEEEENWWWWWWWWSSSSSSWNWSWWWWNNNNNNNEEEESWWWSEEESWWWSESWSEENNESENNNNNEEEEEEEEEESSSWWWWWWW', 'NNNNNEENWWWSSSSSSWWNENWWSSWWWNEENWWNEEEEENWWWWWNNNESSENNESSEENWNEEEEEESSENNESSENNEESWSESWWWWWWW', 'NNNNNEENWWWSSSSSSWWWWWWNNNNNNNESSSSSSEEEENNNNNWSSSSWWNENWNENWNEEEEEEEEEEEEESSSWWWWNEEENWWWWSSWW', 'NNNNNEEEEEEENWWWWWWWWSSSSWWWWWSEEEEESWWWWWWNNNEEEEENWWWWWNNNESSENNESSEENWNEEEEEEEEEEESSSWWWWWWW'), ('NESSSSENNNNNWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWW', 'NESSSSEENWNENWNENWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWWWW', 'NESSSSEEENWWNEENWWNEENWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWSEEESWWWSEEESWWWSEEESWWWWWWW', 'NESSSSEEEENWWWNEEENWWWNEEENWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWSEESWWSEESWWSEESWWWWWWW', 'NESSSSEEEEENWWWWNEEEENWWWWNEEEENWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWSESWSESWSESWWWWWWW', 'NESSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'ESEEEEEENWWWWWNWWWSWNWSWNWSWWNENWNEESENESENESENESENEEEEEESWWWWWSEEEEESSSWWWWWWWSEEEEEEESWWWWWWW', 'NESSSSENNNNESSSSEEEENWWWNEEENWWWNEEENWWWWWWWWSSWWWWWWNEEEEENWWWWWNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'NESSSSEENWNEESEEENWWNEENWWWSWWNENWWWWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEEESENESENESSSSSSSWNWSWNWSWWW', 'NESSSSEEEEEENWWWWWNNNNWWWSSWWWWWWNNNEEEESWWWSEEEENNEEEEESSSSEEEENWWWNNNEEEESWWWSEEESSSSSWWWWWWW', 'NESSSSENNNNNWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESSSSSSSWWWWNEEENWWWNEEENNNWWWWSEEESWWWSSSSWW', 'ESEEEEESWWWWWSEEEEEENNNWWWWWNEEEEENWWWWWWSWNWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'ESEEEEEENWWWWWNEEEEENWWWWWWSWNWSSWNNWSSWWWWNEEENWWWNEEEEEEEEEEEEEEESSSSSSSWWWWWWNEEEEENWWWWWWSS', 'ESEEEENWWWNWWWSWWNENWWSSWNNWSSWNNNEEEEEESENESENEEEEEESSSSSSSWWWWWWNEEEEENNNNNWWWWSEEESSSWWWWWSS', 'ESEESSEEEENWWWNEEENWWWWWNEEEEENWWWWWWSWNWSSWWWWWWNNNESSENNESSEENWNEEEEEEEEEEESSSSSSSWWWWWWNNWSS', 'NESSSSEEEEENWWWWNNNNWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWSSSEEEENWWWNEEEESSSWSESWWWWWWW', 'NESSSSEEENESEENWNENWNENWWSSSWNNNWSSSSWNNNNWWWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'ESEESSEEEENWWWNNWWNWWWSWNWSWNWSWWNENWNEESENESENESENESENEEEEEESWWWWWSEEEEESWWWSEEESSSWWWWWWNNWSS', 'ESEESSENNNWWNWWWSWNNWSSWNNWSSWWNENWNEEEEEESENESENEEEEEESSSSSSSWWNENWNENNNWWWWSEEESWSSSSWWWNNWSS', 'ESEEEEESENNWWWWWNNWSWNWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEESSEEEENWWWNEEEESSSSSSSWNWSWNNWSSWWNENWWSS', 'ESEEEENWWWNWWWSWWNENWWSSWNNWSSWNNNEEEEEESENESENESSEEESSSWWWWWSEEEEEENNNNNWWWNEEEESSSSSSSWWWWWWW', 'ESEESWWSEEENNNWWNEENWWWSWNWSSWWWWWWNEEEEENWWWWWNEEEEEEEEEEEESSSSSSENNNNNNEESWSESWSESWSESWWWWWWW', 'ESEEEEESWWWWWSEEEEEENNNWWWWWNWWWSWWWWWWNNNEEEESWWWSEEEENNESENESENESSENNESSENNEESWSESSSSSWWWWWWW'))
	for j in range(3):
		rsj = m6_rstr[j]
		for m in range(len(rsj)):
			tasks.append([0, j, m, rsj[m]])
	for ct in range(3):
		csj = m6_cstr[ct]
		for m in range(len(csj)):
			tasks.append([1, ct, m, csj[m]])
	nw = 14
	qs = []
	for loc_w in range(nw):
		qs.append([])
	for i in range(len(tasks)):
		qs[i % nw].append(tasks[i])
	hs = []
	inline_q = []
	for w in range(1, nw):
		hw = spawn_drone(m6_blk_worker, qs[w])
		if hw != None:
			hs.append(hw)
		else:
			inline_q.append(qs[w])
	rs = [m6_blk_worker(qs[0])]
	for iq in inline_q:
		hw = spawn_drone(m6_blk_worker, iq)
		if hw != None:
			hs.append(hw)
		else:
			rs.append(m6_blk_worker(iq))
	for h in hs:
		rs.append(wait_for(h))
	z64 = [0]
	for iter_idx in range(6):
		z64 += z64
	r_ln, r_le, r_rs, r_rw, rpos = [], [], [], [], []
	for j in range(3):
		lj = len(m6_rstr[j])
		for a in (r_ln, r_le, r_rs, r_rw, rpos):
			a.append(z64[:lj])
	cby = []
	cpos = []
	for ct in range(3):
		lc = len(m6_cstr[ct])
		cby.append(z64[:lc])
		cby.append(z64[:lc])
		cpos.append(z64[:lc])
	SNAKE_BLOCK_SINGLE_DIRS = [0, 0, 0]
	SNAKE_BLOCK_COMBO_DIRS = [0, 0, 0]
	SNAKE_BLOCK_SINGLE_POS = [0, 0, 0]
	SNAKE_BLOCK_COMBO_POS = [0, 0, 0]
	SNAKE_BEST_BLOCK_MODES = [0, 0, 0]
	SNAKE_BEST_COMBO_MODES = [0, 0, 0]
	for r in rs:
		for e in r:
			if e[0] == 0:
				j1 = e[1]
				m1 = e[2]
				r_ln[j1][m1] = e[3]
				r_le[j1][m1] = e[4]
				r_rs[j1][m1] = e[5]
				r_rw[j1][m1] = e[6]
				rpos[j1][m1] = e[7]
			elif e[0] == 1:
				ct = e[1]
				m1 = e[2]
				cby[2 * ct][m1] = e[3]
				cby[2 * ct + 1][m1] = e[4]
				cpos[ct][m1] = e[5]
			else:
				mt = (SNAKE_BLOCK_SINGLE_POS, SNAKE_BLOCK_COMBO_POS, SNAKE_BLOCK_SINGLE_DIRS, SNAKE_BLOCK_COMBO_DIRS)
				for k2, i2, v2 in e[1]:
					if k2 < 4:
						mt[k2][i2] = v2
					elif k2 == 4:
						SNAKE_BEST_BLOCK_MODES[i2] = v2[0]
					else:
						SNAKE_BEST_COMBO_MODES[i2] = v2[0]
	rby = []
	for sg in range(8):
		row = []
		for p in range(3):
			if sg < 4:
				if sg + p == 3:
					row.append(r_le[p])
				else:
					row.append(r_ln[p])
			else:
				if sg + p == 7:
					row.append(r_rw[p])
				else:
					row.append(r_rs[p])
		rby.append(row)
	m6s = []
	for loc_i in range(256):
		if SNAKE_TILE_X_LIST[loc_i] < 8:
			m6s.append(SNAKE_TILE_Y_LIST[loc_i] // 4)
		else:
			m6s.append(7 - SNAKE_TILE_Y_LIST[loc_i] // 4)
	rp0_l = rpos[0]
	tb0_pr = []
	for row_t in SNAKE_BLOCK_SINGLE_POS[0]:
		tr = []
		for la in range(len(row_t)):
			m2 = row_t[la]
			tr.append((m2, rp0_l[m2][la]))
		tb0_pr.append(tr)
	dv0_m = []
	for row_d in SNAKE_BLOCK_SINGLE_DIRS[0]:
		dr = []
		for bid in row_d:
			if bid >= 0:
				dr.append(tb0_pr[bid])
			else:
				dr.append(None)
		dv0_m.append(dr)
	SNAKE_BLOCK_SINGLE_DIRS[0] = dv0_m
	g8t = []
	m8s = []
	m8s_rst = []
	for loc_sg in range(8):
		loc_row = []
		loc_r2 = []
		for sp in range(8):
			bs = []
			for of in range(sp):
				bs.append((loc_sg + of) % 8)
			loc_row.append(bs)
			loc_r2.append(bs[1:])
		loc_r2 += (None, None, None)
		rst = [None]
		for sl in (1, 2, 3):
			loc_rs = []
			for sp in range(8):
				loc_rs.append(loc_row[sp][sl:])
			rst.append(loc_rs)
		m8s.append(loc_row)
		g8t.append(loc_r2)
		m8s_rst.append(rst)
	c_nxt_bl = [None]
	for sl in (1, 2, 3):
		rbl = []
		for loc_sg in range(8):
			rbl.append(((loc_sg + sl) % 8, m8s[loc_sg][sl]))
		c_nxt_bl.append(rbl)
	for loc_p in (0, 1, 2):
		dvp = SNAKE_BLOCK_SINGLE_DIRS[loc_p]
		nbp = c_nxt_bl[loc_p + 1]
		tbp = SNAKE_BLOCK_SINGLE_POS[loc_p]
		rpp = rpos[loc_p]
		for arr in (r_ln[loc_p], r_le[loc_p], r_rs[loc_p], r_rw[loc_p]):
			for loc_m in range(len(arr)):
				arr[loc_m] = arr[loc_m] + (dvp[loc_m], nbp, tbp, rpp, arr)
	for loc_ct in (0, 1, 2):
		dvc = SNAKE_BLOCK_COMBO_DIRS[loc_ct]
		nbc = c_nxt_bl[2]
		if loc_ct > 0:
			nbc = c_nxt_bl[3]
		tbc = SNAKE_BLOCK_COMBO_POS[loc_ct]
		cpp = cpos[loc_ct]
		for arr in (cby[2 * loc_ct], cby[2 * loc_ct + 1]):
			for loc_m in range(len(arr)):
				arr[loc_m] = arr[loc_m] + (dvc[loc_m], nbc, tbc, cpp, arr)
	r0 = []
	r1 = []
	r2 = []
	base_t = []
	for q in rby:
		r0.append(q[0])
		r1.append(q[1])
		r2.append(q[2])
		base_t.append(q[0][0])
	bm0_l = SNAKE_BEST_BLOCK_MODES[0]
	bm1_l = SNAKE_BEST_BLOCK_MODES[1]
	bm2_l = SNAKE_BEST_BLOCK_MODES[2]
	rp0_l = rpos[0]
	rp1_l = rpos[1]
	rp2_l = rpos[2]
	sg_info = []
	for _sg in range(8):
		_b1 = (_sg + 1) % 8
		_b2 = (_sg + 2) % 8
		sg_info.append((_b1, _b2, _sg * 4, base_t[_b1], base_t[_b2]))
	cellt = []
	for x in range(16):
		r_c = []
		rc_a = r_c.append
		x_lt8 = x < 8
		if x_lt8:
			cx = 7 - x
		else:
			cx = x - 8
		cx4 = cx * 4
		cx8_0 = cx * 8
		cx8 = cx8_0 + 4
		cx12_0 = cx * 12
		cx12 = cx12_0 + 8
		x4 = x * 4
		x8 = x * 8
		r4b = (15 - x) * 4 + 3
		r8b = (15 - x) * 8 + 7
		for y in range(16):
			sb = y // 4
			if x_lt8:
				ab = sb
				cy = y - 4 * sb
			else:
				ab = 7 - sb
				cy = 4 * sb + 3 - y
			l0 = cx4 + cy
			bm = bm0_l[l0]
			if y >= 8:
				c4 = x4 + y - 12
				c8 = x8 + y - 8
			else:
				c4 = r4b - y
				c8 = r8b - y
			la1 = cx8 + cy
			la2 = cx12 + cy
			p_row = SNAKE_BLOCK_PAIR_LOOKUP[ab]
			pt = []
			pt_a = pt.append
			for loc_sg in range(8):
				pv = p_row[loc_sg]
				if pv < 0:
					pt_a(None)
				else:
					_pb1, _pb2, _ps4, _pbt1, _pbt2 = sg_info[loc_sg]
					if pv == 0:
						dt = r0[loc_sg][bm]
						ia = rp0_l[bm][l0]
						pt_a((0, dt, ia, dt[2][ia], SNAKE_EMPTY_DIR_LIST, _pb1, _pb2, _ps4, _pbt1, _pbt2))
					elif pv == 1:
						b1 = bm1_l[la1]
						dt = rby[loc_sg][1][b1]
						ia = rp1_l[b1][la1]
						pt_a((1, dt, ia, dt[0][:ia], g8t[loc_sg][2], _pb1, _pb2, _ps4, _pbt1, _pbt2))
					elif pv == 2:
						b2 = bm2_l[la2]
						dt = rby[loc_sg][2][b2]
						ia = rp2_l[b2][la2]
						pt_a((2, dt, ia, dt[0][:ia], g8t[loc_sg][3], _pb1, _pb2, _ps4, _pbt1, _pbt2))
					else:
						ck = pv - 9
						loc_ct = (ck - 1) // 2
						cla = c4
						if ck > 2:
							cla = c8
						bc = SNAKE_BEST_COMBO_MODES[loc_ct][cla]
						if bc >= 0:
							cln = 2
							if ck > 2:
								cln = 3
							dt = cby[ck - 1][bc]
							ia = cpos[loc_ct][bc][cla]
							pt_a((pv, dt, ia, dt[0][:ia], g8t[loc_sg][cln], _pb1, _pb2, _ps4, _pbt1, _pbt2))
						else:
							pt_a((-1, None, 0, SNAKE_EMPTY_DIR_LIST, SNAKE_EMPTY_DIR_LIST, 0, 0, 0, None, None))
			ab4 = 4 * ab + cy
			rc_a((ab, l0, c4, c8, cx8_0 + ab4, cx12_0 + ab4, pt))
		cellt.append(r_c)
	btei = [(0, 0, 0)]
	bhi = [(0, 0)]
	blo = [(0, 0)]
	for loc_q in range(1, 96):
		g_q = (loc_q - 1) // 16
		e16 = (g_q + 1) * 16
		m8 = e16 - 8
		if loc_q <= m8:
			btei.append((m8, 2 * g_q + 1, g_q))
		else:
			btei.append((e16, 0, g_q))
		g_h = (loc_q + 7) // 8
		bhi.append((g_h * 8, g_h))
		g_l = loc_q // 8
		blo.append((g_l * 8, g_l))
	return [[r1, r2], rpos, [None] + cby, cpos, m6s, r0, base_t, (btei, bhi, blo), g8t, m8s_rst, cellt, SNAKE_BEST_BLOCK_MODES, SNAKE_BLOCK_SINGLE_DIRS, SNAKE_BLOCK_SINGLE_POS, SNAKE_BLOCK_COMBO_DIRS, SNAKE_BLOCK_COMBO_POS, SNAKE_BEST_COMBO_MODES, SNAKE_BLOCK_WRAP_8_TABLE, SNAKE_BLOCK_PAIR_LOOKUP]
def m6_get_4x8():
	global SNAKE_BLOCK_BUILD_DRONE
	global SNAKE_BLOCK_ROW_MODES
	global SNAKE_BLOCK_ROW_POSITIONS
	global SNAKE_BLOCK_COL_MODES
	global SNAKE_BLOCK_COL_POSITIONS
	global SNAKE_BLOCK_ROW_ENTRY_DIRS
	global SNAKE_BLOCK_BASE_TYPES
	global SNAKE_BLOCK_EXIT_INDEX
	global SNAKE_BLOCK_GROUP_TABLE
	global SNAKE_BLOCK_MASK_TABLE
	global SNAKE_TILE_TO_BLOCK_INFO
	if SNAKE_BLOCK_BUILD_DRONE != None:
		block_tables = wait_for(SNAKE_BLOCK_BUILD_DRONE)
		SNAKE_BLOCK_BUILD_DRONE = None
		SNAKE_BLOCK_ROW_MODES = block_tables[0]
		SNAKE_BLOCK_ROW_POSITIONS = block_tables[1]
		SNAKE_BLOCK_COL_MODES = block_tables[2]
		SNAKE_BLOCK_COL_POSITIONS = block_tables[3]
		SNAKE_BLOCK_ROW_ENTRY_DIRS = block_tables[5]
		SNAKE_BLOCK_BASE_TYPES = block_tables[6]
		SNAKE_BLOCK_EXIT_INDEX = block_tables[7]
		SNAKE_BLOCK_GROUP_TABLE = block_tables[8]
		SNAKE_BLOCK_MASK_TABLE = block_tables[9]
		SNAKE_TILE_TO_BLOCK_INFO = block_tables[10]
		global SNAKE_BEST_BLOCK_MODES
		global SNAKE_BLOCK_SINGLE_DIRS
		global SNAKE_BLOCK_SINGLE_POS
		global SNAKE_BLOCK_COMBO_DIRS
		global SNAKE_BLOCK_COMBO_POS
		global SNAKE_BEST_COMBO_MODES
		global SNAKE_BLOCK_WRAP_8_TABLE
		global SNAKE_BLOCK_PAIR_LOOKUP
		SNAKE_BEST_BLOCK_MODES = block_tables[11]
		SNAKE_BLOCK_SINGLE_DIRS = block_tables[12]
		SNAKE_BLOCK_SINGLE_POS = block_tables[13]
		SNAKE_BLOCK_COMBO_DIRS = block_tables[14]
		SNAKE_BLOCK_COMBO_POS = block_tables[15]
		SNAKE_BEST_COMBO_MODES = block_tables[16]
		SNAKE_BLOCK_WRAP_8_TABLE = block_tables[17]
		SNAKE_BLOCK_PAIR_LOOKUP = block_tables[18]
def dino_bg():
	global SNAKE_BACKGROUND_TABLES_DRONE
	global SNAKE_NEIGHBOR_BUILD_DRONE
	global SNAKE_TILE_NEIGHBORS
	global SNAKE_NEIGHBOR_DIRS
	global SNAKE_WRAP_256_TABLE
	SNAKE_BACKGROUND_STARTED_FLAG[0] = True
	SNAKE_TILE_NEIGHBORS = SNAKE_NEIGHBORS_PADDED
	SNAKE_NEIGHBOR_DIRS = None
	SNAKE_WRAP_256_TABLE = None
	SNAKE_NEIGHBOR_BUILD_DRONE = spawn_drone(cyc_tables, 2, 0)
	SNAKE_BACKGROUND_TABLES_DRONE = spawn_drone(cyc_tables, 0, 0)
SNAKE_SETUP_WORKER_DRONES = None
def dino_mk_tbl(half, diag, part):
	h2 = None
	if part == 1:
		h2 = spawn_drone(dino_mk_tbl, half, diag, 2)
	p = SNAKE_LOOP_INDEX_GRID
	c0 = []
	if half:
		for x in (15, 14, 13, 12, 11, 10, 9, 8):
			c0.append((p[x], p[x + 1], p[x - 1]))
		if part == 2:
			ys = range(7, -1, -1)
		else:
			ys = range(15, 7, -1)
	else:
		for x in (7, 6, 5, 4, 3, 2, 1, 0):
			c0.append((p[x], p[x + 1], p[x - 1]))
		if part == 2:
			ys = range(8, 16)
		else:
			ys = range(8)
	c1 = (c0[7], c0[6], c0[5], c0[4], c0[3], c0[2], c0[1], c0[0])
	out = []
	ap = out.append
	if diag:
		for y in ys:
			cs = c0
			if y % 2:
				cs = c1
			yp = y + 1
			ym = y - 1
			for px, pp, pm in cs:
				ap((pp[yp], pp[ym], pm[ym], pm[yp]))
	else:
		for y in ys:
			cs = c0
			if y % 2:
				cs = c1
			yp = y + 1
			ym = y - 1
			for px, pp, pm in cs:
				ap((px[yp], pp[y], px[ym], pm[y]))
	if part == 1:
		if h2 != None:
			out += wait_for(h2)
		else:
			out += dino_mk_tbl(half, diag, 2)
	return out
def dino_mk_pxy(mode=0):
	if mode == 0:
		hz = spawn_drone(dino_mk_pxy, 1)
		a = [7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7]
		c = [8, 9, 10, 11, 12, 13, 14, 15, 15, 14, 13, 12, 11, 10, 9, 8]
		for iter_idx in range(3):
			a += a
			c += c
		a += c
		PY = []
		for y in range(16):
			PY += (y, y, y, y, y, y, y, y)
		for y in range(15, -1, -1):
			PY += (y, y, y, y, y, y, y, y)
		if hz != None:
			o, z, b = wait_for(hz)
		else:
			o, z, b = dino_mk_pxy(1)
		return (a, PY, o, SNAKE_EMPTY_DIR_LIST, z, b)
	z = [0, 0, 0, 0, 0, 0, 0, 0]
	o = [-258, -258, -258, -258, -258, -258, -258, -258]
	b = [-5, -5, -5, -5, -5, -5, -5, -5]
	for iter_idx in range(5):
		z += z
		o += o
		b += b
	o.append(1000000000)
	z.append(0)
	b.append(-5)
	return (o, z, b)
def dino_wait_setup():
	global SNAKE_SETUP_WORKER_DRONES
	global SNAKE_NEIGHBORS_PADDED
	global SNAKE_CORNER_NEIGHBORS
	global SNAKE_TILE_X_LIST
	global SNAKE_TILE_Y_LIST
	global SNAKE_TILE_OCCUPIED_UNTIL
	global SNAKE_VISITED_HISTORY
	global SNAKE_FLOOD_VISITED_STAMP
	global SNAKE_BLOCKED_TILE_STAMP
	if SNAKE_SETUP_WORKER_DRONES != None:
		neighbor_setup_drone, corner_setup_drone = SNAKE_SETUP_WORKER_DRONES
		SNAKE_SETUP_WORKER_DRONES = None
		if neighbor_setup_drone != None:
			SNAKE_NEIGHBORS_PADDED, coord_and_state_tables = wait_for(neighbor_setup_drone)
		else:
			SNAKE_NEIGHBORS_PADDED, coord_and_state_tables = cyc_tables(5, 0)
		SNAKE_TILE_X_LIST, SNAKE_TILE_Y_LIST, SNAKE_TILE_OCCUPIED_UNTIL, SNAKE_VISITED_HISTORY, SNAKE_FLOOD_VISITED_STAMP, SNAKE_BLOCKED_TILE_STAMP = coord_and_state_tables
		if corner_setup_drone != None:
			SNAKE_CORNER_NEIGHBORS = wait_for(corner_setup_drone)
		else:
			SNAKE_CORNER_NEIGHBORS = cyc_tables(6, 0)
def dino_setup():
	global SNAKE_BOARD_SIZE
	global SNAKE_TOTAL_TILES
	global SNAKE_LOOP_INDEX_GRID
	global SNAKE_TILE_X_LIST
	global SNAKE_TILE_Y_LIST
	global SNAKE_TILE_OCCUPIED_UNTIL
	global SNAKE_VISITED_HISTORY
	global SNAKE_NEIGHBORS_PADDED
	global SNAKE_CORNER_NEIGHBORS
	global SNAKE_DIR_PRIORITY_ORDERS
	global SNAKE_FLOOD_VISITED_STAMP
	global SNAKE_BLOCKED_TILE_STAMP
	global SNAKE_BACKGROUND_TABLES_DRONE
	SNAKE_BOARD_SIZE = get_world_size()
	SNAKE_TOTAL_TILES = SNAKE_BOARD_SIZE * SNAKE_BOARD_SIZE
	# the tables below for 16x16, written out (the loops cost ~1.4 s of the main drone)
	global SNAKE_SETUP_WORKER_DRONES
	g_l = []
	g_r = []
	for x in range(8):
		cl = []
		cr = []
		a = 7 - x
		b = 8 + x
		c = 255 - x
		d = 240 + x
		for y in range(0, 128, 16):
			cl.append(y + a)
			cl.append(y + b)
			cr.append(c - y)
			cr.append(d - y)
		cl.append(256)
		cr.append(256)
		g_l.append(cl)
		g_r.append(cr)
	p256 = [256]
	for iter_idx in range(4):
		p256 += p256
	p256.append(256)
	SNAKE_LOOP_INDEX_GRID = g_l + g_r + [p256]
	SNAKE_SETUP_WORKER_DRONES = (spawn_drone(cyc_tables, 5, 0), spawn_drone(cyc_tables, 6, 0))
	SNAKE_DIR_PRIORITY_ORDERS = ((1,0,2,3),(0,1,3,2),(1,2,0,3),(2,1,3,0),(1,0,2,3),(1,0,2,3),(3,0,2,1),(0,3,1,2),(3,2,0,1),(2,3,1,0),(3,0,2,1),(3,0,2,1),(0,1,3,2),(0,1,3,2),(2,1,3,0),(2,1,3,0),(0,1,2,3),(0,1,2,3))
	SNAKE_BACKGROUND_STARTED_FLAG[0] = False
SNAKE_EMPTY_DIR_LIST = []
def a1(head_tile, first_open_tile, tail_free_step, needed_free_tiles):
	return alive_f({head_tile, first_open_tile}, [first_open_tile], tail_free_step, needed_free_tiles, 1)
def a2(head_tile, first_open_tile, second_open_tile, tail_free_step, needed_free_tiles):
	return alive_f({head_tile, first_open_tile, second_open_tile}, [first_open_tile, second_open_tile], tail_free_step, needed_free_tiles, 2)
def a3(head_tile, first_open_tile, second_open_tile, third_open_tile, tail_free_step, needed_free_tiles):
	return alive_f({head_tile, first_open_tile, second_open_tile, third_open_tile}, [first_open_tile, second_open_tile, third_open_tile], tail_free_step, needed_free_tiles, 3)
def chk(head_tile, tail_free_step, needed_free_tiles):
	head_neighbors = SNAKE_NEIGHBORS_PADDED[head_tile]
	north_tile, east_tile, south_tile, west_tile = head_neighbors
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	if body_step_table[north_tile] >= tail_free_step:
		if body_step_table[east_tile] >= tail_free_step:
			if body_step_table[south_tile] >= tail_free_step:
				if body_step_table[west_tile] < tail_free_step:
					return a1(head_tile, west_tile, tail_free_step, needed_free_tiles)
			elif body_step_table[west_tile] >= tail_free_step:
				return a1(head_tile, south_tile, tail_free_step, needed_free_tiles)
			else:
				northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
				if body_step_table[southwest_tile] < tail_free_step:
					return SNAKE_EMPTY_DIR_LIST
				return sides2(head_tile, south_tile, west_tile, tail_free_step, needed_free_tiles)
		elif body_step_table[south_tile] >= tail_free_step:
			if body_step_table[west_tile] >= tail_free_step:
				return a1(head_tile, east_tile, tail_free_step, needed_free_tiles)
			return sides2(head_tile, east_tile, west_tile, tail_free_step, needed_free_tiles)
		elif body_step_table[west_tile] >= tail_free_step:
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[southeast_tile] < tail_free_step:
				return SNAKE_EMPTY_DIR_LIST
			return sides2(head_tile, east_tile, south_tile, tail_free_step, needed_free_tiles)
		else:
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[southeast_tile] < tail_free_step:
				if body_step_table[southwest_tile] < tail_free_step:
					return SNAKE_EMPTY_DIR_LIST
	elif body_step_table[east_tile] >= tail_free_step:
		if body_step_table[south_tile] >= tail_free_step:
			if body_step_table[west_tile] >= tail_free_step:
				return a1(head_tile, north_tile, tail_free_step, needed_free_tiles)
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[northwest_tile] < tail_free_step:
				return SNAKE_EMPTY_DIR_LIST
			return sides2(head_tile, north_tile, west_tile, tail_free_step, needed_free_tiles)
		if body_step_table[west_tile] >= tail_free_step:
			return sides2(head_tile, north_tile, south_tile, tail_free_step, needed_free_tiles)
		northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
		if body_step_table[southwest_tile] < tail_free_step:
			if body_step_table[northwest_tile] < tail_free_step:
				return SNAKE_EMPTY_DIR_LIST
	elif body_step_table[south_tile] >= tail_free_step:
		if body_step_table[west_tile] >= tail_free_step:
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[northeast_tile] < tail_free_step:
				return SNAKE_EMPTY_DIR_LIST
			return sides2(head_tile, north_tile, east_tile, tail_free_step, needed_free_tiles)
		northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
		if body_step_table[northwest_tile] < tail_free_step:
			if body_step_table[northeast_tile] < tail_free_step:
				return SNAKE_EMPTY_DIR_LIST
	elif body_step_table[west_tile] >= tail_free_step:
		northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
		if body_step_table[northeast_tile] < tail_free_step:
			if body_step_table[southeast_tile] < tail_free_step:
				return SNAKE_EMPTY_DIR_LIST
	return sides(head_tile, head_neighbors, tail_free_step, needed_free_tiles)
def chk_plan(head_tile, tail_free_step, needed_free_tiles):
	head_neighbors = SNAKE_NEIGHBORS_PADDED[head_tile]
	north_tile, east_tile, south_tile, west_tile = head_neighbors
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	if body_step_table[north_tile] >= tail_free_step:
		if body_step_table[east_tile] >= tail_free_step:
			if body_step_table[south_tile] >= tail_free_step:
				if body_step_table[west_tile] < tail_free_step:
					return a1(head_tile, west_tile, tail_free_step, needed_free_tiles)
			elif body_step_table[west_tile] >= tail_free_step:
				return a1(head_tile, south_tile, tail_free_step, needed_free_tiles)
			else:
				northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
				if body_step_table[southwest_tile] < tail_free_step:
					return a2(head_tile, south_tile, west_tile, tail_free_step, needed_free_tiles)
				return sides2(head_tile, south_tile, west_tile, tail_free_step, needed_free_tiles)
		elif body_step_table[south_tile] >= tail_free_step:
			if body_step_table[west_tile] >= tail_free_step:
				return a1(head_tile, east_tile, tail_free_step, needed_free_tiles)
			return sides2(head_tile, east_tile, west_tile, tail_free_step, needed_free_tiles)
		elif body_step_table[west_tile] >= tail_free_step:
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[southeast_tile] < tail_free_step:
				return a2(head_tile, east_tile, south_tile, tail_free_step, needed_free_tiles)
			return sides2(head_tile, east_tile, south_tile, tail_free_step, needed_free_tiles)
		else:
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[southeast_tile] < tail_free_step:
				if body_step_table[southwest_tile] < tail_free_step:
					return a3(head_tile, east_tile, south_tile, west_tile, tail_free_step, needed_free_tiles)
	elif body_step_table[east_tile] >= tail_free_step:
		if body_step_table[south_tile] >= tail_free_step:
			if body_step_table[west_tile] >= tail_free_step:
				return a1(head_tile, north_tile, tail_free_step, needed_free_tiles)
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[northwest_tile] < tail_free_step:
				return a2(head_tile, north_tile, west_tile, tail_free_step, needed_free_tiles)
			return sides2(head_tile, north_tile, west_tile, tail_free_step, needed_free_tiles)
		if body_step_table[west_tile] >= tail_free_step:
			return sides2(head_tile, north_tile, south_tile, tail_free_step, needed_free_tiles)
		northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
		if body_step_table[southwest_tile] < tail_free_step:
			if body_step_table[northwest_tile] < tail_free_step:
				return a3(head_tile, north_tile, south_tile, west_tile, tail_free_step, needed_free_tiles)
	elif body_step_table[south_tile] >= tail_free_step:
		if body_step_table[west_tile] >= tail_free_step:
			northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
			if body_step_table[northeast_tile] < tail_free_step:
				return a2(head_tile, north_tile, east_tile, tail_free_step, needed_free_tiles)
			return sides2(head_tile, north_tile, east_tile, tail_free_step, needed_free_tiles)
		northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
		if body_step_table[northwest_tile] < tail_free_step:
			if body_step_table[northeast_tile] < tail_free_step:
				return a3(head_tile, north_tile, east_tile, west_tile, tail_free_step, needed_free_tiles)
	elif body_step_table[west_tile] >= tail_free_step:
		northeast_tile, southeast_tile, southwest_tile, northwest_tile = SNAKE_CORNER_NEIGHBORS[head_tile]
		if body_step_table[northeast_tile] < tail_free_step:
			if body_step_table[southeast_tile] < tail_free_step:
				return a3(head_tile, north_tile, east_tile, south_tile, tail_free_step, needed_free_tiles)
	return sides(head_tile, head_neighbors, tail_free_step, needed_free_tiles)
SNAKE_FLOOD_STAMP_STEP = 0
SNAKE_APPLE_TILE = -1
def alive_f(visited_tiles, search_frontier, tail_free_step, needed_free_tiles, initial_open_count):
	is_narrow_check = needed_free_tiles < 0
	if is_narrow_check:
		needed_free_tiles = -needed_free_tiles
	neighbor_lists = SNAKE_TILE_NEIGHBORS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	mark_visited = visited_tiles.add
	remaining_needed = needed_free_tiles - initial_open_count
	vacated_step_limit = tail_free_step
	while search_frontier:
		vacated_step_limit += 1
		next_frontier = []
		append_next = next_frontier.append
		for current_tile in search_frontier:
			for neighbor_tile in neighbor_lists[current_tile]:
				if neighbor_tile not in visited_tiles:
					tile_body_step = body_step_table[neighbor_tile]
					if tile_body_step < tail_free_step:
						mark_visited(neighbor_tile)
						remaining_needed -= 1
						if not remaining_needed:
							if not is_narrow_check:
								return SNAKE_EMPTY_DIR_LIST
							if len(search_frontier) > 2:
								return SNAKE_EMPTY_DIR_LIST
							if needed_free_tiles >= 24:
								return SNAKE_EMPTY_DIR_LIST
							remaining_needed = 24 - needed_free_tiles
							needed_free_tiles = 24
						append_next(neighbor_tile)
					elif tile_body_step < vacated_step_limit:
						return SNAKE_EMPTY_DIR_LIST
		search_frontier = next_frontier
	return None
def sides2(head_tile, first_side_tile, second_side_tile, tail_free_step, needed_free_tiles):
	is_narrow_check = needed_free_tiles < 0
	if is_narrow_check:
		needed_free_tiles = -needed_free_tiles
	neighbor_lists = SNAKE_TILE_NEIGHBORS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	side0_visited = {head_tile, first_side_tile}
	side1_visited = {head_tile, second_side_tile}
	mark_side0_visited = side0_visited.add
	mark_side1_visited = side1_visited.add
	side0_frontier = [first_side_tile]
	side1_frontier = [second_side_tile]
	side0_area = 1
	side1_area = 1
	side0_state = 0
	side1_state = 0
	vacated_step_limit = tail_free_step - 1
	while True:
		vacated_step_limit += 1
		if not side0_state:
			next_frontier = []
			append_next = next_frontier.append
			side0_target_area = needed_free_tiles
			if is_narrow_check:
				if len(side0_frontier) <= 2:
					side0_target_area = 24
			side0_remaining = side0_target_area - side0_area
			for current_tile in side0_frontier:
				for neighbor_tile in neighbor_lists[current_tile]:
					if neighbor_tile not in side0_visited:
						tile_body_step = body_step_table[neighbor_tile]
						if tile_body_step < tail_free_step:
							if neighbor_tile not in side1_visited:
								mark_side0_visited(neighbor_tile)
								side0_remaining -= 1
								if not side0_remaining:
									side0_state = 1
									if side1_state:
										if side1_state == 1:
											return SNAKE_EMPTY_DIR_LIST
										return (second_side_tile,)
									break
								append_next(neighbor_tile)
							else:
								if side1_state == 1:
									return SNAKE_EMPTY_DIR_LIST
								if side0_target_area - side0_remaining + side1_area >= needed_free_tiles:
									return SNAKE_EMPTY_DIR_LIST
								if is_narrow_check:
									return a2(head_tile, first_side_tile, second_side_tile, tail_free_step, -needed_free_tiles)
								return a2(head_tile, first_side_tile, second_side_tile, tail_free_step, needed_free_tiles)
						elif tile_body_step < vacated_step_limit:
							side0_state = 1
							if side1_state:
								if side1_state == 1:
									return SNAKE_EMPTY_DIR_LIST
								return (second_side_tile,)
							break
				if side0_state:
					break
			if not side0_state:
				if not next_frontier:
					side0_state = 2
					if side1_state:
						if side1_state == 1:
							return (first_side_tile,)
						return None
				else:
					side0_area = side0_target_area - side0_remaining
					side0_frontier = next_frontier
					if is_narrow_check:
						if side0_area >= needed_free_tiles:
							if len(next_frontier) > 2:
								side0_state = 1
								if side1_state:
									if side1_state == 1:
										return SNAKE_EMPTY_DIR_LIST
									return (second_side_tile,)
		if not side1_state:
			next_frontier = []
			append_next = next_frontier.append
			side1_target_area = needed_free_tiles
			if is_narrow_check:
				if len(side1_frontier) <= 2:
					side1_target_area = 24
			side1_remaining = side1_target_area - side1_area
			for current_tile in side1_frontier:
				for neighbor_tile in neighbor_lists[current_tile]:
					if neighbor_tile not in side1_visited:
						tile_body_step = body_step_table[neighbor_tile]
						if tile_body_step < tail_free_step:
							if neighbor_tile not in side0_visited:
								mark_side1_visited(neighbor_tile)
								side1_remaining -= 1
								if not side1_remaining:
									side1_state = 1
									if side0_state:
										if side0_state == 1:
											return SNAKE_EMPTY_DIR_LIST
										return (first_side_tile,)
									break
								append_next(neighbor_tile)
							else:
								if side0_state == 1:
									return SNAKE_EMPTY_DIR_LIST
								if side0_area + side1_target_area - side1_remaining >= needed_free_tiles:
									return SNAKE_EMPTY_DIR_LIST
								if is_narrow_check:
									return a2(head_tile, first_side_tile, second_side_tile, tail_free_step, -needed_free_tiles)
								return a2(head_tile, first_side_tile, second_side_tile, tail_free_step, needed_free_tiles)
						elif tile_body_step < vacated_step_limit:
							side1_state = 1
							if side0_state:
								if side0_state == 1:
									return SNAKE_EMPTY_DIR_LIST
								return (first_side_tile,)
							break
				if side1_state:
					break
			if not side1_state:
				if not next_frontier:
					side1_state = 2
					if side0_state:
						if side0_state == 1:
							return (second_side_tile,)
						return None
				else:
					side1_area = side1_target_area - side1_remaining
					side1_frontier = next_frontier
					if is_narrow_check:
						if side1_area >= needed_free_tiles:
							if len(next_frontier) > 2:
								side1_state = 1
								if side0_state:
									if side0_state == 1:
										return SNAKE_EMPTY_DIR_LIST
									return (first_side_tile,)
def sides(head_tile, head_neighbors, tail_free_step, needed_free_tiles):
	neighbor_lists = SNAKE_TILE_NEIGHBORS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	open_sides = []
	append_open_side = open_sides.append
	for neighbor_tile in head_neighbors:
		if body_step_table[neighbor_tile] < tail_free_step:
			append_open_side(neighbor_tile)
	open_side_count = len(open_sides)
	if not open_side_count:
		if head_tile == SNAKE_APPLE_TILE:
			# on the apple the next step grows the snake: the tail's last cell stays
			return None
		for neighbor_tile in head_neighbors:
			if body_step_table[neighbor_tile] < tail_free_step + 1:
				return SNAKE_EMPTY_DIR_LIST
		return None
	if open_side_count == 2:
		first_side_tile, second_side_tile = open_sides
		return sides2(head_tile, first_side_tile, second_side_tile, tail_free_step, needed_free_tiles)
	is_narrow_check = needed_free_tiles < 0
	if is_narrow_check:
		needed_free_tiles = -needed_free_tiles
	global SNAKE_FLOOD_STAMP_STEP
	SNAKE_FLOOD_STAMP_STEP += 4
	visit_stamp = SNAKE_FLOOD_STAMP_STEP
	visited_table = SNAKE_FLOOD_VISITED_STAMP
	visited_table[head_tile] = visit_stamp
	side_frontiers = []
	side_stamps = []
	side_groups = []
	group_area_counts = []
	group_states = []
	append_frontier = side_frontiers.append
	append_stamp = side_stamps.append
	append_group = side_groups.append
	append_area_count = group_area_counts.append
	append_group_state = group_states.append
	for side_index in range(open_side_count):
		neighbor_tile = open_sides[side_index]
		visited_table[neighbor_tile] = visit_stamp + side_index + 1
		append_frontier([neighbor_tile])
		append_stamp(visit_stamp + side_index + 1)
		append_group(side_index)
		append_area_count(1)
		append_group_state(0)
	active_group_count = open_side_count
	vacated_step_limit = tail_free_step - 1
	has_active_group = True
	while has_active_group:
		vacated_step_limit += 1
		for side_index in range(open_side_count):
			group_id = side_groups[side_index]
			if not group_states[group_id]:
				side_frontier = side_frontiers[side_index]
				if side_frontier:
					own_stamp = side_stamps[side_index]
					next_frontier = []
					append_next = next_frontier.append
					for current_tile in side_frontier:
						for neighbor_tile in neighbor_lists[current_tile]:
							seen_stamp = visited_table[neighbor_tile]
							if seen_stamp != own_stamp:
								if seen_stamp < visit_stamp:
									tile_body_step = body_step_table[neighbor_tile]
									if tile_body_step < tail_free_step:
										visited_table[neighbor_tile] = own_stamp
										append_next(neighbor_tile)
									elif tile_body_step < vacated_step_limit:
										group_states[group_id] = 1
										if active_group_count == 1:
											return SNAKE_EMPTY_DIR_LIST
								elif seen_stamp != visit_stamp:
									other_group_id = side_groups[seen_stamp - visit_stamp - 1]
									if other_group_id != group_id:
										for merge_index in range(open_side_count):
											if side_groups[merge_index] == other_group_id:
												side_groups[merge_index] = group_id
										group_area_counts[group_id] += group_area_counts[other_group_id]
										if group_states[other_group_id] == 1:
											group_states[group_id] = 1
										active_group_count -= 1
										if active_group_count == 1:
											if group_states[group_id] == 1:
												return SNAKE_EMPTY_DIR_LIST
											if group_area_counts[group_id] + len(next_frontier) >= needed_free_tiles:
												return SNAKE_EMPTY_DIR_LIST
					group_area_counts[group_id] += len(next_frontier)
					if active_group_count == 1:
						if group_area_counts[group_id] >= needed_free_tiles:
							return SNAKE_EMPTY_DIR_LIST
					side_frontiers[side_index] = next_frontier
		has_active_group = False
		for group_id in range(open_side_count):
			if not group_states[group_id]:
				if side_groups[group_id] == group_id:
					group_is_safe = False
					if group_area_counts[group_id] >= needed_free_tiles:
						if not is_narrow_check:
							group_is_safe = True
						elif group_area_counts[group_id] >= 24:
							group_is_safe = True
						elif len(side_frontiers[group_id]) > 2:
							group_is_safe = True
					if group_is_safe:
						group_states[group_id] = 1
					else:
						group_has_frontier = False
						for merge_index in range(open_side_count):
							if side_groups[merge_index] == group_id:
								if side_frontiers[merge_index]:
									group_has_frontier = True
									break
						if group_has_frontier:
							has_active_group = True
						else:
							group_states[group_id] = 2
	has_safe_side = False
	dead_end_tiles = []
	append_dead_end = dead_end_tiles.append
	for side_index in range(open_side_count):
		if group_states[side_groups[side_index]] == 2:
			append_dead_end(open_sides[side_index])
		else:
			has_safe_side = True
	if has_safe_side:
		return dead_end_tiles
	return None
def plan(head_tile, apple_x, apple_y, step_count, tail_free_step, needed_free_tiles, is_fast_mode=False):
	delta_x = apple_x - SNAKE_TILE_X_LIST[head_tile]
	delta_y = apple_y - SNAKE_TILE_Y_LIST[head_tile]
	horiz_dir_index = 1
	if delta_x < 0:
		horiz_dir_index = 3
		delta_x = -delta_x
	vert_dir_index = 0
	if delta_y < 0:
		vert_dir_index = 2
		delta_y = -delta_y
	if delta_x:
		if delta_y:
			if is_fast_mode:
				candidate_routes = [(horiz_dir_index, delta_x, vert_dir_index, delta_y, 0, 0), (vert_dir_index, delta_y, horiz_dir_index, delta_x, 0, 0)]
				append_route = candidate_routes.append
				if delta_y > 1:
					half_dist = delta_y // 2
					append_route((vert_dir_index, half_dist, horiz_dir_index, delta_x, vert_dir_index, delta_y - half_dist))
				if delta_x > 1:
					half_dist = delta_x // 2
					append_route((horiz_dir_index, half_dist, vert_dir_index, delta_y, horiz_dir_index, delta_x - half_dist))
				if delta_y > 2:
					append_route((vert_dir_index, 1, horiz_dir_index, delta_x, vert_dir_index, delta_y - 1))
				if delta_x > 2:
					append_route((horiz_dir_index, 1, vert_dir_index, delta_y, horiz_dir_index, delta_x - 1))
			else:
				candidate_routes = ((horiz_dir_index, delta_x, vert_dir_index, delta_y, 0, 0), (vert_dir_index, delta_y, horiz_dir_index, delta_x, 0, 0))
		else:
			candidate_routes = ((horiz_dir_index, delta_x, vert_dir_index, delta_y, 0, 0),)
	else:
		candidate_routes = ((vert_dir_index, delta_y, 0, 0, 0, 0),)
	neighbor_table = SNAKE_NEIGHBORS_PADDED
	head_neighbors = neighbor_table[head_tile]
	neighbors_by_dir = SNAKE_NEIGHBOR_DIRS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	bad_tile_step = SNAKE_BLOCKED_TILE_STAMP
	all_dirs = ALL_DIRECTIONS
	check_room = needed_free_tiles
	if check_room > 14:
		if is_fast_mode:
			check_room = -14
		else:
			check_room = 14
	use_simple_check = 0 <= check_room <= 10
	next_tail_free_step = tail_free_step + 1
	extra_routes_built = is_fast_mode
	while True:
		for part1_dir, part1_steps, part2_dir, part2_steps, part3_dir, part3_steps in candidate_routes:
			first_tile = head_neighbors[part1_dir]
			if body_step_table[first_tile] >= tail_free_step:
				continue
			if bad_tile_step[first_tile] == step_count:
				continue
			sim_tile = first_tile
			sim_tail_limit = next_tail_free_step
			path_tiles = [first_tile]
			append_tile = path_tiles.append
			saved_body_steps = None
			route_clear = True
			if neighbors_by_dir:
				if part1_steps > 1:
					dir_or_dead_tiles = neighbors_by_dir[part1_dir]
					part_end_limit = tail_free_step + part1_steps
					for step_tail_limit in range(sim_tail_limit, part_end_limit):
						sim_tile = dir_or_dead_tiles[sim_tile]
						tile_body_step = body_step_table[sim_tile]
						if tile_body_step >= tail_free_step:
							if tile_body_step >= step_tail_limit:
								route_clear = False
								break
							if not saved_body_steps:
								saved_body_steps = []
							saved_body_steps.append((sim_tile, tile_body_step))
						append_tile(sim_tile)
					if not route_clear:
						continue
					sim_tail_limit = part_end_limit
				if part2_steps:
					dir_or_dead_tiles = neighbors_by_dir[part2_dir]
					part_end_limit = sim_tail_limit + part2_steps
					for step_tail_limit in range(sim_tail_limit, part_end_limit):
						sim_tile = dir_or_dead_tiles[sim_tile]
						tile_body_step = body_step_table[sim_tile]
						if tile_body_step >= tail_free_step:
							if tile_body_step >= step_tail_limit:
								route_clear = False
								break
							if not saved_body_steps:
								saved_body_steps = []
							saved_body_steps.append((sim_tile, tile_body_step))
						append_tile(sim_tile)
					if not route_clear:
						continue
					sim_tail_limit = part_end_limit
				if part3_steps:
					dir_or_dead_tiles = neighbors_by_dir[part3_dir]
					part_end_limit = sim_tail_limit + part3_steps
					for step_tail_limit in range(sim_tail_limit, part_end_limit):
						sim_tile = dir_or_dead_tiles[sim_tile]
						tile_body_step = body_step_table[sim_tile]
						if tile_body_step >= tail_free_step:
							if tile_body_step >= step_tail_limit:
								route_clear = False
								break
							if not saved_body_steps:
								saved_body_steps = []
							saved_body_steps.append((sim_tile, tile_body_step))
						append_tile(sim_tile)
					if not route_clear:
						continue
					sim_tail_limit = part_end_limit
			else:
				if part1_steps > 1:
					part_end_limit = tail_free_step + part1_steps
					for step_tail_limit in range(sim_tail_limit, part_end_limit):
						sim_tile = neighbor_table[sim_tile][part1_dir]
						tile_body_step = body_step_table[sim_tile]
						if tile_body_step >= tail_free_step:
							if tile_body_step >= step_tail_limit:
								route_clear = False
								break
							if not saved_body_steps:
								saved_body_steps = []
							saved_body_steps.append((sim_tile, tile_body_step))
						append_tile(sim_tile)
					if not route_clear:
						continue
					sim_tail_limit = part_end_limit
				if part2_steps:
					part_end_limit = sim_tail_limit + part2_steps
					for step_tail_limit in range(sim_tail_limit, part_end_limit):
						sim_tile = neighbor_table[sim_tile][part2_dir]
						tile_body_step = body_step_table[sim_tile]
						if tile_body_step >= tail_free_step:
							if tile_body_step >= step_tail_limit:
								route_clear = False
								break
							if not saved_body_steps:
								saved_body_steps = []
							saved_body_steps.append((sim_tile, tile_body_step))
						append_tile(sim_tile)
					if not route_clear:
						continue
					sim_tail_limit = part_end_limit
				if part3_steps:
					part_end_limit = sim_tail_limit + part3_steps
					for step_tail_limit in range(sim_tail_limit, part_end_limit):
						sim_tile = neighbor_table[sim_tile][part3_dir]
						tile_body_step = body_step_table[sim_tile]
						if tile_body_step >= tail_free_step:
							if tile_body_step >= step_tail_limit:
								route_clear = False
								break
							if not saved_body_steps:
								saved_body_steps = []
							saved_body_steps.append((sim_tile, tile_body_step))
						append_tile(sim_tile)
					if not route_clear:
						continue
					sim_tail_limit = part_end_limit
			sim_tail_limit -= 1
			sim_step = step_count
			for visited_tile in path_tiles:
				sim_step += 1
				body_step_table[visited_tile] = sim_step
			if use_simple_check:
				dir_or_dead_tiles = chk(sim_tile, sim_tail_limit, check_room)
			else:
				dir_or_dead_tiles = chk_plan(sim_tile, sim_tail_limit, check_room)
			if dir_or_dead_tiles != None:
				if dir_or_dead_tiles:
					arrival_step = sim_step
					for dead_tile in dir_or_dead_tiles:
						bad_tile_step[dead_tile] = arrival_step
				if is_fast_mode:
					return (path_tiles, all_dirs[part1_dir], part1_steps, all_dirs[part2_dir], part2_steps, all_dirs[part3_dir], part3_steps)
				path_dirs = []
				append_dir = path_dirs.append
				segment_dir = all_dirs[part1_dir]
				for step_index in range(part1_steps):
					append_dir(segment_dir)
				if part2_steps:
					segment_dir = all_dirs[part2_dir]
					for step_index in range(part2_steps):
						append_dir(segment_dir)
				if part3_steps:
					segment_dir = all_dirs[part3_dir]
					for step_index in range(part3_steps):
						append_dir(segment_dir)
				return (path_tiles, path_dirs)
			for visited_tile in path_tiles:
				body_step_table[visited_tile] = -258
			if saved_body_steps:
				for saved_tile, saved_step in saved_body_steps:
					body_step_table[saved_tile] = saved_step

		if extra_routes_built:
			return None
		extra_routes_built = True
		candidate_routes = []
		append_route = candidate_routes.append
		if delta_x:
			if delta_y:
				for split_steps in range(1, min(delta_y, 5)):
					append_route((vert_dir_index, split_steps, horiz_dir_index, delta_x, vert_dir_index, delta_y - split_steps))
				for split_steps in range(1, min(delta_x, 5)):
					append_route((horiz_dir_index, split_steps, vert_dir_index, delta_y, horiz_dir_index, delta_x - split_steps))
				opposite_vert_dir_index = (vert_dir_index + 2) % 4
				opposite_horiz_dir_index = (horiz_dir_index + 2) % 4
				for detour_steps in (1, 2):
					append_route((opposite_vert_dir_index, detour_steps, horiz_dir_index, delta_x, vert_dir_index, delta_y + detour_steps))
					append_route((vert_dir_index, delta_y + detour_steps, horiz_dir_index, delta_x, opposite_vert_dir_index, detour_steps))
					append_route((opposite_horiz_dir_index, detour_steps, vert_dir_index, delta_y, horiz_dir_index, delta_x + detour_steps))
					append_route((horiz_dir_index, delta_x + detour_steps, vert_dir_index, delta_y, opposite_horiz_dir_index, detour_steps))
			else:
				for detour_steps in (1, 2):
					append_route((0, detour_steps, horiz_dir_index, delta_x, 2, detour_steps))
					append_route((2, detour_steps, horiz_dir_index, delta_x, 0, detour_steps))
		elif delta_y:
			for detour_steps in (1, 2):
				append_route((1, detour_steps, vert_dir_index, delta_y, 3, detour_steps))
				append_route((3, detour_steps, vert_dir_index, delta_y, 1, detour_steps))
def free_step(head_tile, apple_x, apple_y, tail_free_step, needed_free_tiles, step_count):
	head_x, head_y = SNAKE_TILE_COORDS_PAIR[head_tile]
	delta_x = apple_x - head_x
	delta_y = apple_y - head_y
	if delta_x > 0:
		order_index = 0
		abs_delta_x = delta_x
	elif delta_x < 0:
		order_index = 6
		abs_delta_x = -delta_x
	else:
		order_index = 12
		abs_delta_x = 0
	if delta_y < 0:
		order_index += 2
		abs_delta_y = -delta_y
	elif delta_y:
		abs_delta_y = delta_y
	else:
		order_index += 4
		abs_delta_y = 0
	if abs_delta_x < abs_delta_y:
		order_index += 1
	head_neighbors = SNAKE_NEIGHBORS_PADDED[head_tile]
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	bad_tile_step = SNAKE_BLOCKED_TILE_STAMP
	fallback_dir_index = -1
	open_move_count = 0
	dir_priority_order = SNAKE_DIR_PRIORITY_ORDERS[order_index]
	for dir_index in dir_priority_order:
		candidate_tile = head_neighbors[dir_index]
		if body_step_table[candidate_tile] < tail_free_step:
			if bad_tile_step[candidate_tile] != step_count:
				if fallback_dir_index < 0:
					fallback_dir_index = dir_index
				open_move_count += 1
				dead_end_tiles = chk(candidate_tile, tail_free_step, needed_free_tiles)
				if dead_end_tiles != None:
					return (dir_index, dead_end_tiles)
	if open_move_count <= 1:
		if fallback_dir_index < 0:
			for dir_index in dir_priority_order:
				if body_step_table[head_neighbors[dir_index]] < tail_free_step:
					return (dir_index, SNAKE_EMPTY_DIR_LIST)
		return (fallback_dir_index, SNAKE_EMPTY_DIR_LIST)
	best_dir_index = fallback_dir_index
	best_move_score = -1
	neighbor_lists = SNAKE_TILE_NEIGHBORS
	for dir_index in dir_priority_order:
		candidate_tile = head_neighbors[dir_index]
		if body_step_table[candidate_tile] < tail_free_step:
			if bad_tile_step[candidate_tile] != step_count:
				visited_tiles = {candidate_tile}
				mark_visited = visited_tiles.add
				search_frontier = [candidate_tile]
				reachable_tiles = 0
				vacated_step_limit = tail_free_step
				reached_tail_flag = 0
				while search_frontier:
					vacated_step_limit += 1
					next_frontier = []
					append_next = next_frontier.append
					for current_tile in search_frontier:
						for neighbor_tile in neighbor_lists[current_tile]:
							if neighbor_tile not in visited_tiles:
								tile_body_step = body_step_table[neighbor_tile]
								if tile_body_step < tail_free_step:
									mark_visited(neighbor_tile)
									append_next(neighbor_tile)
									reachable_tiles += 1
								elif tile_body_step < vacated_step_limit:
									reached_tail_flag = 1
					search_frontier = next_frontier
					if reachable_tiles >= 40:
						break
				move_score = reached_tail_flag * 1000 + reachable_tiles
				if move_score > best_move_score:
					best_move_score = move_score
					best_dir_index = dir_index
	return (best_dir_index, SNAKE_EMPTY_DIR_LIST)
SNAKE_HELPER_MAX_LEN = 25
SNAKE_HELPER_CHAIN_LEN = 25
def leg(head_tile, apple_tile, step_count, snake_length):
	global SNAKE_HELPER_CHAIN_LEN
	global SNAKE_APPLE_TILE
	SNAKE_APPLE_TILE = apple_tile
	apple_x = SNAKE_TILE_X_LIST[apple_tile]
	apple_y = SNAKE_TILE_Y_LIST[apple_tile]
	tail_free_step = step_count + 1 - snake_length
	needed_free_tiles = snake_length + SNAKE_EXTRA_SAFE_TILES
	if needed_free_tiles > 14:
		needed_free_tiles = 14
	planned_path = plan(head_tile, apple_x, apple_y, step_count, tail_free_step, needed_free_tiles)
	if planned_path:
		planned_tiles, planned_dirs = planned_path
		return (planned_tiles, planned_dirs, True)
	path_tiles = []
	path_dirs = []
	append_tile = path_tiles.append
	append_dir = path_dirs.append
	tile_x_table = SNAKE_TILE_X_LIST
	tile_y_table = SNAKE_TILE_Y_LIST
	neighbor_table = SNAKE_NEIGHBORS_PADDED
	dir_order_table = SNAKE_DIR_PRIORITY_ORDERS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	bad_tile_step = SNAKE_BLOCKED_TILE_STAMP
	all_dirs = ALL_DIRECTIONS
	check_step_budget = 2 * snake_length + 40
	while head_tile != apple_tile:
		delta_x = apple_x - tile_x_table[head_tile]
		delta_y = apple_y - tile_y_table[head_tile]
		if delta_x > 0:
			order_index = 0
			abs_delta_x = delta_x
		elif delta_x < 0:
			order_index = 6
			abs_delta_x = -delta_x
		else:
			order_index = 12
			abs_delta_x = 0
		if delta_y < 0:
			order_index += 2
			abs_delta_y = -delta_y
		elif delta_y:
			abs_delta_y = delta_y
		else:
			order_index += 4
			abs_delta_y = 0
		if abs_delta_x < abs_delta_y:
			order_index += 1
		head_neighbors = neighbor_table[head_tile]
		chosen_dir_index = -1
		fallback_dir_index = -1
		dead_end_tiles = SNAKE_EMPTY_DIR_LIST
		for dir_index in dir_order_table[order_index]:
			candidate_tile = head_neighbors[dir_index]
			if body_step_table[candidate_tile] < tail_free_step:
				if bad_tile_step[candidate_tile] != step_count:
					if fallback_dir_index < 0:
						fallback_dir_index = dir_index
						if check_step_budget < 0:
							break
					check_result = chk(candidate_tile, tail_free_step, needed_free_tiles)
					if check_result != None:
						chosen_dir_index = dir_index
						dead_end_tiles = check_result
						break
		if chosen_dir_index < 0:
			chosen_dir_index = fallback_dir_index
			if chosen_dir_index < 0:
				# the snake cannot go on from here and will end: the helper that gets this
				# leg must not send a next helper off (it would have no apple to plan to)
				SNAKE_HELPER_CHAIN_LEN = 0
				return (path_tiles, path_dirs, False)
		head_tile = head_neighbors[chosen_dir_index]
		step_count += 1
		tail_free_step += 1
		body_step_table[head_tile] = step_count
		if dead_end_tiles:
			for dead_tile in dead_end_tiles:
				bad_tile_step[dead_tile] = step_count
		append_tile(head_tile)
		append_dir(all_dirs[chosen_dir_index])
		check_step_budget -= 1
	return (path_tiles, path_dirs, True)
def fly(tx, ty):
	n = SNAKE_BOARD_SIZE
	gx = FAST_MOVE_X_STEPS[n]
	gy = FAST_MOVE_Y_STEPS[n]
	dx = tx - get_pos_x()
	ok_f = True
	if dx:
		for loc_d in gx[dx]:
			if not move(loc_d):
				ok_f = False
				break
	if ok_f:
		dy = ty - get_pos_y()
		if dy:
			for loc_d in gy[dy]:
				if not move(loc_d):
					ok_f = False
					break
		if ok_f:
			return True
	else:
		ok_f = True
		dy = ty - get_pos_y()
		if dy:
			for loc_d in gy[dy]:
				if not move(loc_d):
					ok_f = False
					break
		if ok_f:
			dx = tx - get_pos_x()
			if dx:
				for loc_d in gx[dx]:
					if not move(loc_d):
						ok_f = False
						break
				if ok_f:
					return True
	h = SNAKE_BOARD_SIZE // 2
	x = get_pos_x()
	y = get_pos_y()
	last_opp = None
	last_fb = False
	for i in range(12):
		if x == tx:
			if y == ty:
				return True
		dx = (tx - x) % SNAKE_BOARD_SIZE
		dy = (ty - y) % SNAKE_BOARD_SIZE
		if dx > h:
			dx -= SNAKE_BOARD_SIZE
			adx = -dx
		else:
			adx = dx
		if dy > h:
			dy -= SNAKE_BOARD_SIZE
			ady = -dy
		else:
			ady = dy
		cx = None
		if dx > 0:
			cx = (East, 1, 0, West)
		elif dx < 0:
			cx = (West, -1, 0, East)
		cy = None
		if dy > 0:
			cy = (North, 0, 1, South)
		elif dy < 0:
			cy = (South, 0, -1, North)
		if adx >= ady:
			cs = (cx, cy)
		else:
			cs = (cy, cx)
		moved = False
		for c0 in cs:
			if c0:
				d0, sx0, sy0, op0 = c0
				if not last_fb or last_opp != d0:
					if move(d0):
						x = (x + sx0) % SNAKE_BOARD_SIZE
						y = (y + sy0) % SNAKE_BOARD_SIZE
						last_opp = op0
						last_fb = False
						moved = True
						break
		if moved:
			continue
		for d in ALL_DIRECTIONS:
			if d != last_opp:
				if move(d):
					if d == North:
						y = (y + 1) % SNAKE_BOARD_SIZE
						last_opp = South
					elif d == South:
						y = (y - 1) % SNAKE_BOARD_SIZE
						last_opp = North
					elif d == East:
						x = (x + 1) % SNAKE_BOARD_SIZE
						last_opp = West
					else:
						x = (x - 1) % SNAKE_BOARD_SIZE
						last_opp = East
					moved = True
					last_fb = True
					break
		if not moved:
			if last_opp:
				if move(last_opp):
					x = get_pos_x()
					y = get_pos_y()
					last_opp = None
					last_fb = False
				else:
					return False
			else:
				return False
	return x == tx and y == ty
def helper(start_tile, apple_tile, step_count, snake_length, incoming_path):
	# flies to apple x, works out the snake's moves to it (as the drone that sent it did),
	# sends the next helper off from x (it waits there with this drone), reads the next apple
	# off x as soon as it is there and returns the snake's moves from x to that next apple.
	# The next helper reads the same apple at the same moment and flies straight on, so no
	# spawn is on either drone's way once the apple is up. p: the path to w when this drone
	# was sent off at w before w's apple was there (x then still to be read off w).
	# The game picks the next apple again when the snake steps off it, so a next apple on the
	# way to x is not final: None. None too when the snake's body keeps it from reaching x
	# (the snake may be waiting on x), and when the snake has ended (its bones came in)
	# before x was an apple.
	global SNAKE_BLOCKED_TILE_STAMP
	global SNAKE_HELPER_CHAIN_LEN
	SNAKE_HELPER_CHAIN_LEN = 25
	if incoming_path == 0:
		next_leg_tiles, next_leg_dirs, next_leg_result = leg(start_tile, apple_tile, step_count, snake_length)
		return (next_leg_tiles, next_leg_dirs, next_leg_result, None, SNAKE_HELPER_CHAIN_LEN, SNAKE_BLOCKED_TILE_STAMP)
	plan_drone = None
	if incoming_path:
		initial_bones = num_items(ITEM_BONE)
		while get_entity_type() != ENTITY_APPLE:
			if num_items(ITEM_BONE) != initial_bones:
				return (None, None, None, None, None, None)
		next_xy = measure()
		if next_xy == None:
			return (None, None, None, None, None, None)
		measured_x, measured_y = next_xy
		apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
		if apple_tile in incoming_path:
			first_apple_tile = apple_tile
			retry_deadline = get_time() + len(incoming_path) * 0.038
			while apple_tile == first_apple_tile and get_time() < retry_deadline:
				if num_items(ITEM_BONE) != initial_bones:
					return (None, None, None, None, None, None)
				next_xy = measure()
				if next_xy == None:
					return (None, None, None, None, None, None)
				measured_x, measured_y = next_xy
				apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
			if apple_tile in incoming_path:
				return (None, None, None, None, None, None)
		if snake_length >= 6:
			plan_drone = spawn_drone(helper, start_tile, apple_tile, step_count, snake_length, 0)
	else:
		if snake_length >= 6:
			plan_drone = spawn_drone(helper, start_tile, apple_tile, step_count, snake_length, 0)
	if not fly(SNAKE_TILE_X_LIST[apple_tile], SNAKE_TILE_Y_LIST[apple_tile]):
		return (None, None, None, None, None, None)
	if plan_drone:
		arrival_leg_tiles, arrival_leg_dirs, arrival_leg_ok, unused_next_drone, SNAKE_HELPER_CHAIN_LEN, SNAKE_BLOCKED_TILE_STAMP = wait_for(plan_drone)
		body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
		for path_tile in arrival_leg_tiles:
			step_count += 1
			body_step_table[path_tile] = step_count
	else:
		arrival_leg_tiles, arrival_leg_dirs, arrival_leg_ok = leg(start_tile, apple_tile, step_count, snake_length)
		step_count += len(arrival_leg_tiles)
	next_helper_drone = None
	if snake_length + 2 <= SNAKE_HELPER_CHAIN_LEN:
		next_helper_drone = spawn_drone(helper, apple_tile, -1, step_count, snake_length + 1, arrival_leg_tiles)
	initial_bones = num_items(ITEM_BONE)
	tile_entity = get_entity_type()
	while tile_entity != ENTITY_APPLE:
		if tile_entity == ENTITY_DINOSAUR:
			return (None, None, None, None, None, None)
		if num_items(ITEM_BONE) != initial_bones:
			return (None, None, None, None, None, None)
		tile_entity = get_entity_type()
	next_xy = measure()
	if next_xy == None:
		return (None, None, None, None, None, None)
	measured_x, measured_y = next_xy
	next_apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
	if next_apple_tile in arrival_leg_tiles:
		first_next_tile = next_apple_tile
		retry_deadline = get_time() + len(arrival_leg_tiles) * 0.038
		while next_apple_tile == first_next_tile and get_time() < retry_deadline:
			if num_items(ITEM_BONE) != initial_bones:
				return (None, None, None, None, None, SNAKE_BLOCKED_TILE_STAMP)
			next_xy = measure()
			if next_xy == None:
				return (None, None, None, None, None, SNAKE_BLOCKED_TILE_STAMP)
			measured_x, measured_y = next_xy
			next_apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
		if next_apple_tile in arrival_leg_tiles:
			return (None, None, None, None, None, SNAKE_BLOCKED_TILE_STAMP)
	next_leg_tiles, next_leg_dirs, next_leg_result = leg(apple_tile, next_apple_tile, step_count, snake_length + 1)
	return (next_leg_tiles, next_leg_dirs, next_leg_result, next_helper_drone, next_apple_tile, SNAKE_BLOCKED_TILE_STAMP)
LS_PW = 0
def dino_geo_z(head_tile, leg1_dir, leg1_steps, leg2_dir, leg2_steps, return_dir, return_steps, tail_clear_step):
	neighbors_by_dir = SNAKE_NEIGHBOR_DIRS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	sim_tile = head_tile
	leg1_neighbors = neighbors_by_dir[leg1_dir]
	if leg1_steps:
		leg_end_step = tail_clear_step + leg1_steps
		for step_clear_limit in range(tail_clear_step, leg_end_step):
			sim_tile = leg1_neighbors[sim_tile]
			if body_step_table[sim_tile] >= step_clear_limit:
				return False
		tail_clear_step = leg_end_step
	if leg2_steps:
		leg_neighbors = neighbors_by_dir[leg2_dir]
		leg_end_step = tail_clear_step + leg2_steps
		for step_clear_limit in range(tail_clear_step, leg_end_step):
			sim_tile = leg_neighbors[sim_tile]
			if body_step_table[sim_tile] >= step_clear_limit:
				return False
		tail_clear_step = leg_end_step
	sim_tile = leg1_neighbors[sim_tile]
	if body_step_table[sim_tile] >= tail_clear_step:
		return False
	tail_clear_step -= 1
	leg_neighbors = neighbors_by_dir[return_dir]
	for step_clear_limit in range(tail_clear_step, tail_clear_step + return_steps):
		sim_tile = leg_neighbors[sim_tile]
		if body_step_table[sim_tile] >= step_clear_limit:
			return False
	return True
def dino_geo_l(head_tile, leg1_dir, leg1_steps, leg2_dir, leg2_steps, turn_dir, return_dir, return_steps, tail_clear_step):
	neighbors_by_dir = SNAKE_NEIGHBOR_DIRS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	sim_tile = head_tile
	if leg1_steps:
		leg_neighbors = neighbors_by_dir[leg1_dir]
		leg_end_step = tail_clear_step + leg1_steps
		for step_clear_limit in range(tail_clear_step, leg_end_step):
			sim_tile = leg_neighbors[sim_tile]
			if body_step_table[sim_tile] >= step_clear_limit:
				return False
		tail_clear_step = leg_end_step
	if leg2_steps:
		leg_neighbors = neighbors_by_dir[leg2_dir]
		leg_end_step = tail_clear_step + leg2_steps
		for step_clear_limit in range(tail_clear_step, leg_end_step):
			sim_tile = leg_neighbors[sim_tile]
			if body_step_table[sim_tile] >= step_clear_limit:
				return False
		tail_clear_step = leg_end_step
	tail_clear_step -= 2
	sim_tile = neighbors_by_dir[turn_dir][sim_tile]
	if body_step_table[sim_tile] >= tail_clear_step:
		return False
	tail_clear_step += 1
	leg_neighbors = neighbors_by_dir[return_dir]
	for step_clear_limit in range(tail_clear_step, tail_clear_step + return_steps):
		sim_tile = leg_neighbors[sim_tile]
		if body_step_table[sim_tile] >= step_clear_limit:
			return False
	return True
def dino_geo_chk4(head_tile, leg1_dir, leg1_steps, leg2_dir, leg2_steps, leg3_dir, leg3_steps, turn_dir, turn_steps, return_dir, return_steps, tail_clear_step, final_dir=0, final_steps=0):
	neighbor_by_dir = SNAKE_NEIGHBOR_DIRS
	occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
	current_tile = head_tile
	if leg1_steps:
		dir_neighbors = neighbor_by_dir[leg1_dir]
		end_step_limit = tail_clear_step + leg1_steps
		for step_limit in range(tail_clear_step, end_step_limit):
			current_tile = dir_neighbors[current_tile]
			if occupied_steps[current_tile] >= step_limit:
				return False
		tail_clear_step = end_step_limit
	if leg2_steps:
		dir_neighbors = neighbor_by_dir[leg2_dir]
		end_step_limit = tail_clear_step + leg2_steps
		for step_limit in range(tail_clear_step, end_step_limit):
			current_tile = dir_neighbors[current_tile]
			if occupied_steps[current_tile] >= step_limit:
				return False
		tail_clear_step = end_step_limit
	if leg3_steps:
		if leg3_steps == 1:
			current_tile = neighbor_by_dir[leg3_dir][current_tile]
			if occupied_steps[current_tile] >= tail_clear_step:
				return False
			tail_clear_step += 1
		else:
			dir_neighbors = neighbor_by_dir[leg3_dir]
			end_step_limit = tail_clear_step + leg3_steps
			for step_limit in range(tail_clear_step, end_step_limit):
				current_tile = dir_neighbors[current_tile]
				if occupied_steps[current_tile] >= step_limit:
					return False
			tail_clear_step = end_step_limit
	tail_clear_step -= 2
	if turn_steps:
		if turn_steps == 1:
			current_tile = neighbor_by_dir[turn_dir][current_tile]
			if occupied_steps[current_tile] >= tail_clear_step:
				return False
			tail_clear_step += 1
		else:
			dir_neighbors = neighbor_by_dir[turn_dir]
			end_step_limit = tail_clear_step + turn_steps
			for step_limit in range(tail_clear_step, end_step_limit):
				current_tile = dir_neighbors[current_tile]
				if occupied_steps[current_tile] >= step_limit:
					return False
			tail_clear_step = end_step_limit
	dir_neighbors = neighbor_by_dir[return_dir]
	end_step_limit = tail_clear_step + return_steps
	for step_limit in range(tail_clear_step, end_step_limit):
		current_tile = dir_neighbors[current_tile]
		if occupied_steps[current_tile] >= step_limit:
			return False
	tail_clear_step = end_step_limit
	if final_steps:
		dir_neighbors = neighbor_by_dir[final_dir]
		end_step_limit = tail_clear_step + final_steps
		for step_limit in range(tail_clear_step, end_step_limit):
			current_tile = dir_neighbors[current_tile]
			if occupied_steps[current_tile] >= step_limit:
				return False
	return True
SNAKE_OCCUPIED_SYNC_INDEX = 0
def dino_sync_occ(tail_history_index, history_len, loop_history):
	global SNAKE_OCCUPIED_SYNC_INDEX
	start_index = SNAKE_OCCUPIED_SYNC_INDEX
	if tail_history_index > start_index:
		start_index = tail_history_index
	occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
	for step_index in range(start_index, history_len):
		occupied_steps[loop_history[step_index] % 256] = step_index
	SNAKE_OCCUPIED_SYNC_INDEX = history_len
def dino_dip_t(ch, ca_m, tail1, tt, n_ch, ch_h, k, ub, umin, ry, d0, n0, d1, n1, ld, ln, rd, st, col, ay, e0, e1, e2, e3, left, d0d, e0d, e1d):
	tot = n0 + n1 + ln + st
	ck = tt + tot + 1
	if ck >= n_ch:
		return None
	if ch_h[ck] > ca_m:
		return None
	reju = ub + col[ry]
	if reju > umin - k + 253:
		return None
	tta = ck - 2
	if reju - 252 > ch_h[tta]:
		return None
	uns = SNAKE_OCCUPIED_SYNC_INDEX < n_ch
	if can_move(d0d):
		if uns:
			dino_sync_occ(tt, n_ch, ch_h)
			uns = False
		if dino_geo_chk4(ch, d0, n0, d1, n1, 0, 0, ld, ln, rd, st, tt):
			return (((d0, n0), (d1, n1), (ld, ln), (rd, st)), reju, umin)
	if ln:
		return None
	if left:
		ok_x = ay <= 14
		ay2 = ay + 1
	else:
		ok_x = ay >= 1
		ay2 = ay - 1
	if ok_x:
		ck_x = ck + 1
		if ck_x < n_ch:
			if ch_h[ck_x] <= ca_m:
				umin_x = umin - 8
				if umin_x > tail1:
					reju_x = ub + col[ay2]
					if reju_x <= umin_x - k + 253:
						if reju_x - 252 <= ch_h[tta + 1]:
							fd = e0d
							if not n1:
								fd = e1d
							if can_move(fd):
								if uns:
									dino_sync_occ(tt, n_ch, ch_h)
								if dino_geo_l(ch, e0, n1, e1, n0, e2, e3, st, tt):
									return (((e0, n1), (e1, n0), (e2, 1), (e3, st)), reju_x, umin_x)
	return None
def dino_find_dip(ch, ca, ca_m, ub, tail, tt, n_ch, ch_h, k, dch, dca):
	hx, hy, chh, ry, ry_ok, vdir, rdir, xlo, xhi, ihr, nbch, ch8, dhy, dry, cmin, vdd, rdd, c1 = dch[ch]
	ax, ay, cah, uo, ay2_ok = dca[ca]
	if chh != cah:
		if ca < cmin:
			return None
		if not chh:
			n0 = ax - hx
			d0 = 1
			d0d = East
			d1 = 0
			ld = 0
			if ay > hy:
				ry = ay
				n1 = ay - hy
				ln = 0
			elif ay == hy:
				ry = ay + 1
				n1 = 0
				ln = 1
			else:
				n1 = n0
				n0 = hy - ay
				ln = ry - ay
				d0 = 2
				d0d = South
				d1 = 1
			umin = ub - 8 - 8 * ry
			tail1 = tail + 1
			if umin <= tail1:
				return None
			return dino_dip_t(ch, ca_m, tail1, tt, n_ch, ch_h, k, ub, umin, ry, d0, n0, d1, n1, ld, ln, 3, ax - 7, SNAKE_LOOP_INDEX_GRID[7], ay, 0, 1, 0, 3, True, d0d, North, East)
		n0 = hx - ax
		d0 = 3
		d0d = West
		d1 = 2
		ld = 2
		if ay < hy:
			ry = ay
			n1 = hy - ay
			ln = 0
		elif ay == hy:
			ry = ay - 1
			n1 = 0
			ln = 1
		else:
			n1 = n0
			n0 = ay - hy
			ln = ay - ry
			d0 = 0
			d0d = North
			d1 = 3
		umin = ub + 8 * ry
		tail1 = tail + 1
		if umin <= tail1:
			return None
		return dino_dip_t(ch, ca_m, tail1, tt, n_ch, ch_h, k, ub, umin, ry, d0, n0, d1, n1, ld, ln, 1, 8 - ax, SNAKE_LOOP_INDEX_GRID[8], ay, 2, 3, 2, 1, False, d0d, South, West)
	if ca >= ch8:
		return None
	if not chh:
		ady = hy - ay
	else:
		ady = ay - hy
	if ady < 0:
		return None
	umin = ub + uo
	tail1 = tail + 1
	if umin <= tail1:
		return None
	dx = ax - hx
	if dx < 0:
		hd = 3
		hdd = West
		adx = -dx
	else:
		hd = 1
		hdd = East
		adx = dx
	tot0 = 2 * ady + adx
	ck0 = tt + tot0 + 1
	if ck0 >= n_ch:
		return None
	h_ck0 = ch_h[ck0]
	if h_ck0 > ca_m:
		return None
	uns = SNAKE_OCCUPIED_SYNC_INDEX < n_ch
	vd_ok = can_move(vdd)
	tn_u = uo - k + 253
	ub252 = ub - 252
	if adx:
		hd_ok = can_move(hdd)
		f1 = False
		adxm = adx - 1
		h1_ok = hd_ok
		if adx == 1:
			if ady:
				h1_ok = vd_ok
		if ady:
			if h1_ok:
				ixh = dhy[ax]
				if ch < ixh <= tn_u:
					if ub252 + ixh <= ch_h[ck0 - 2]:
						if uns:
							dino_sync_occ(tt, n_ch, ch_h)
							uns = False
						if dino_geo_z(ch, hd, adxm, vdir, ady, rdir, ady, tt):
							return (((hd, adxm), (vdir, ady), (hd, 1), (rdir, ady)), ub + ixh, umin)
						f1 = True
		if ry_ok:
			ck1 = ck0 + 1
			if ck1 >= n_ch:
				return None
			h_ck1 = ch_h[ck1]
			if h_ck1 > ca_m:
				return None
			if h1_ok:
				if not f1:
					ix2 = dry[ax]
					if ix2 <= tn_u:
						if ub252 + ix2 <= ch_h[ck0 - 1]:
							if uns:
								dino_sync_occ(tt, n_ch, ch_h)
								uns = False
							if dino_geo_z(ch, hd, adxm, vdir, ady, rdir, ady + 1, tt):
								return (((hd, adxm), (vdir, ady), (hd, 1), (rdir, ady + 1)), ub + ix2, umin)
	if not ry_ok:
		return None
	ck2 = ck0 + 2
	if ck2 < n_ch:
		h_ck2 = ch_h[ck2]
		if h_ck2 <= ca_m:
			tn = h_ck0 - ub252
			if tn_u < tn:
				tn = tn_u
			if adx:
				if dx > 0:
					ax2 = ax + 1
					ld2 = 1
					ax2_ok = ax2 <= xhi
				else:
					ax2 = ax - 1
					ld2 = 3
					ax2_ok = ax2 >= xlo
				if hd_ok:
					if ax2_ok:
						ix3 = dry[ax2]
						if ix3 <= tn:
							if uns:
								dino_sync_occ(tt, n_ch, ch_h)
								uns = False
							if dino_geo_l(ch, hd, adx, vdir, ady, ld2, rdir, ady + 1, tt):
								return (((hd, adx), (vdir, ady), (ld2, 1), (rdir, ady + 1)), ub + ix3, umin)
				if can_move(rdd):
					ck3 = ck0 + 3
					if ck3 < n_ch:
						if ch_h[ck3] <= ca_m:
							ixr = dry[ax]
							if ixr > ihr:
								if adx >= 2:
									if ixr <= tn_u:
										if ub252 + ixr <= h_ck1:
											if uns:
												dino_sync_occ(tt, n_ch, ch_h)
												uns = False
											if SNAKE_TILE_OCCUPIED_UNTIL[c1] < tt:
												if dino_geo_z(c1, hd, adxm, vdir, ady + 1, rdir, ady + 1, tt + 1):
													return (((rdir, 1), (hd, adxm), (vdir, ady + 1), (hd, 1), (rdir, ady + 1)), ub + ixr, umin)
								if ax2_ok:
									ck4 = ck0 + 4
									if ck4 < n_ch:
										if ch_h[ck4] <= ca_m:
											ix4 = dry[ax2]
											if ix4 <= tn_u:
												if ub252 + ix4 <= h_ck2:
													if uns:
														dino_sync_occ(tt, n_ch, ch_h)
														uns = False
													if SNAKE_TILE_OCCUPIED_UNTIL[c1] < tt:
														if dino_geo_l(c1, hd, adx, vdir, ady + 1, ld2, rdir, ady + 1, tt + 1):
															return (((rdir, 1), (hd, adx), (vdir, ady + 1), (ld2, 1), (rdir, ady + 1)), ub + ix4, umin)
			else:
				if vd_ok or not ady:
					if ax < xhi:
						ix3 = dry[ax + 1]
						if ix3 <= tn:
							if uns:
								dino_sync_occ(tt, n_ch, ch_h)
								uns = False
							if dino_geo_l(ch, vdir, ady, 0, 0, 1, rdir, ady + 1, tt):
								return (((vdir, ady), (1, 1), (rdir, ady + 1)), ub + ix3, umin)
					if ax > xlo:
						ix3 = dry[ax - 1]
						if ix3 <= tn:
							if uns:
								dino_sync_occ(tt, n_ch, ch_h)
								uns = False
							if dino_geo_l(ch, vdir, ady, 0, 0, 3, rdir, ady + 1, tt):
								return (((vdir, ady), (3, 1), (rdir, ady + 1)), ub + ix3, umin)
	if ady:
		if ay2_ok:
			umin_v = umin - 8
			if umin_v > tail1:
				tn_vu = tn_u - 8
				if adx:
					if vd_ok:
						if dx > 0:
							bx = hx - 1
							bd = 3
							bx_ok = bx >= xlo
						else:
							bx = hx + 1
							bd = 1
							bx_ok = bx <= xhi
						if bx_ok:
							ck_s = ck0 + adx + 3
							if ck_s < n_ch:
								if ch_h[ck_s] <= ca_m:
									ibh = dhy[bx]
									if ch < ibh <= tn_vu:
										if ub252 + ibh <= ch_h[ck_s - 2]:
											if uns:
												dino_sync_occ(tt, n_ch, ch_h)
												uns = False
											if SNAKE_TILE_OCCUPIED_UNTIL[SNAKE_NEIGHBOR_DIRS[vdir][ca]] < tt + ady + adx - 2:
												if dino_geo_chk4(ch, vdir, ady, hd, adx, vdir, 1, bd, adx + 1, rdir, ady + 1, tt):
													return (((vdir, ady), (hd, adx), (vdir, 1), (bd, adx + 1), (rdir, ady + 1)), ub + ibh, umin_v)
				ck_g = ck0 + 11
				if ck_g < n_ch:
					if ch_h[ck_g] <= ca_m:
						a22 = 2 * ady + 2
						if xlo:
							pairs = ((14, 15, 1, East, 3, 1), (9, 8, 3, West, 1, 3))
						else:
							pairs = ((1, 0, 3, West, 1, 3), (6, 7, 1, East, 3, 1))
						for xo, xr, loc_d1, loc_dd1, d3, d5 in pairs:
							if xr < xo:
								if hx < xo:
									continue
								if ax < xo:
									continue
								loc_n1 = hx - xo
								n3 = ax - xo
								n5 = ax - xr
							else:
								if hx > xo:
									continue
								if ax > xo:
									continue
								loc_n1 = xo - hx
								n3 = xo - ax
								n5 = xr - ax
							if loc_n1:
								if not can_move(loc_dd1):
									continue
							elif not vd_ok:
								continue
							tot_c = loc_n1 + n3 + n5 + a22
							ck_c = tt + tot_c + 9
							if ck_c >= n_ch:
								continue
							if ch_h[ck_c] > ca_m:
								continue
							fc = False
							c_hy = dhy[xr]
							if ch < c_hy <= tn_vu:
								if ub252 + c_hy <= ch_h[ck_c - 10]:
									if uns:
										dino_sync_occ(tt, n_ch, ch_h)
										uns = False
									if dino_geo_chk4(ch, loc_d1, loc_n1, vdir, ady, d3, n3, vdir, 1, d5, n5, tt, rdir, ady + 1):
										return (((loc_d1, loc_n1), (vdir, ady), (d3, n3), (vdir, 1), (d5, n5), (rdir, ady + 1)), ub + c_hy, umin_v)
									fc = True
							if not fc:
								ck_c += 1
								if ck_c < n_ch:
									if ch_h[ck_c] <= ca_m:
										c_ry = dry[xr]
										if c_ry <= tn_vu:
											if ub252 + c_ry <= ch_h[ck_c - 10]:
												if uns:
													dino_sync_occ(tt, n_ch, ch_h)
													uns = False
												if dino_geo_chk4(ch, loc_d1, loc_n1, vdir, ady, d3, n3, vdir, 1, d5, n5, tt, rdir, ady + 2):
													return (((loc_d1, loc_n1), (vdir, ady), (d3, n3), (vdir, 1), (d5, n5), (rdir, ady + 2)), ub + c_ry, umin_v)
	return None
def play():
	S = SNAKE_TOTAL_TILES
	e_apple = ENTITY_APPLE
	change_hat(HAT_DINOSAUR)
	x0 = get_pos_x()
	y0 = get_pos_y()
	ch = SNAKE_LOOP_INDEX_GRID[x0][y0]
	if get_entity_type() != e_apple:
		change_hat(HAT_STRAW)
		return 0
	nxt = measure()
	lim = 6 + (abs(2 * x0 + 1 - SNAKE_BOARD_SIZE) // 2 + abs(2 * y0 + 1 - SNAKE_BOARD_SIZE) // 2) // 3
	q = 0
	while nxt != None and abs(nxt[0] - x0) + abs(nxt[1] - y0) > lim and q < 40:
		change_hat(HAT_DINOSAUR)
		nxt = measure()
		q += 1
	global SNAKE_BLOCKED_TILE_STAMP
	pw = None
	if SNAKE_SETUP_WORKER_DRONES != None:
	 # a 1-cell snake cannot block itself: walk the first leg while the setup drones finish
		pw = []
		pwa = pw.append
		nx0, ny0 = nxt
		idx0 = SNAKE_LOOP_INDEX_GRID
		px0 = x0
		py0 = y0
		while px0 != nx0:
			if px0 < nx0:
				move(East)
				px0 += 1
			else:
				move(West)
				px0 -= 1
			pwa(idx0[px0][py0])
		col0 = idx0[px0]
		while py0 != ny0:
			if py0 < ny0:
				move(North)
				py0 += 1
			else:
				move(South)
				py0 -= 1
			pwa(col0[py0])
		nxt = measure()
		dino_wait_setup()
		if not SNAKE_BACKGROUND_STARTED_FLAG[0]:
			dino_bg()
	else:
		if not SNAKE_BACKGROUND_STARTED_FLAG[0]:
			dino_bg()
		elif SNAKE_WRAP_256_TABLE != None and SNAKE_WRAP_256_TABLE[1]:
			global SNAKE_TILE_OCCUPIED_UNTIL
			SNAKE_BLOCKED_TILE_STAMP = SNAKE_WRAP_256_TABLE[1].pop()
			SNAKE_TILE_OCCUPIED_UNTIL = SNAKE_WRAP_256_TABLE[1].pop()
		else:
			v = -S - 2
			for i in range(S):
				SNAKE_TILE_OCCUPIED_UNTIL[i] = v
				SNAKE_BLOCKED_TILE_STAMP[i] = -5
	t = 0
	SNAKE_TILE_OCCUPIED_UNTIL[ch] = 0
	global SNAKE_VISITED_HISTORY
	h_segs = [[ch]]
	h_ap = h_segs.append
	k = 0
	if pw:
		for c in pw:
			t += 1
			SNAKE_TILE_OCCUPIED_UNTIL[c] = t
		h_ap(pw)
		ch = pw[-1]
		k = 1
	ca = ch
	ax = 0
	ay = 0
	last = False
	done = False
	global LAST_SNAKE_CACTUS_STOCK
	global LAST_SNAKE_POWER_STOCK
	LAST_SNAKE_CACTUS_STOCK = 0
	LAST_SNAKE_POWER_STOCK = 0
	global SNAKE_BLOCKED_TILE_STAMP
	if SNAKE_HELPER_MAX_LEN >= 2:
		k += 1
		nx, ny = nxt
		ca = SNAKE_LOOP_INDEX_GRID[nx][ny]
		h = spawn_drone(helper, ch, ca, t, k, None)
		cells, ds, rok = leg(ch, ca, t, k)
		global SNAKE_NEIGHBOR_BUILD_DRONE
		global SNAKE_NEIGHBOR_DIRS
		global SNAKE_TILE_NEIGHBORS
		global SNAKE_TILE_COORDS_PAIR
		p1_idx = SNAKE_LOOP_INDEX_GRID
		p1_oc = SNAKE_TILE_OCCUPIED_UNTIL
		while True:
			if SNAKE_NEIGHBOR_BUILD_DRONE:
				if has_finished(SNAKE_NEIGHBOR_BUILD_DRONE):
					SNAKE_TILE_NEIGHBORS, SNAKE_NEIGHBOR_DIRS, SNAKE_TILE_COORDS_PAIR = wait_for(SNAKE_NEIGHBOR_BUILD_DRONE)
					SNAKE_NEIGHBOR_BUILD_DRONE = None
			if rok:
				for d_j in ds:
					move(d_j)
				t += len(ds)
				h_ap(cells)
			else:
				for d_j in ds:
					if not move(d_j):
						break
					t += 1
				done = True
				break
			ch = ca
			if get_entity_type() != e_apple:
				done = True
				break
			if h:
				cells, ds, rok, h, ca, r5 = wait_for(h)
				if r5:
					SNAKE_BLOCKED_TILE_STAMP = r5
				if cells:
					k += 1
					continue
			nxt = measure()
			if k >= SNAKE_HELPER_MAX_LEN:
				break
			q0 = max(0, t - k)
			qt = t + 1
			si = len(h_segs) - 1
			while qt > q0:
				sg = h_segs[si]
				si -= 1
				qb = qt - len(sg)
				if qb < q0:
					sg = sg[q0 - qb:]
					qb = q0
				qi = qb
				for loc_cc in sg:
					p1_oc[loc_cc] = qi
					qi += 1
				qt = qb
			k += 1
			nx, ny = nxt
			ca = p1_idx[nx][ny]
			h = spawn_drone(helper, ch, ca, t, k, None)
			cells, ds, rok = leg(ch, ca, t, k)
	if done:
		get_tables()
		change_hat(HAT_STRAW)
		LAST_SNAKE_POWER_STOCK = num_items(ITEM_POWER)
		LAST_SNAKE_CACTUS_STOCK = num_items(ITEM_CACTUS)
		return k
	SNAKE_VISITED_HISTORY = []
	h_base = 0
	if t > 0:
		q0 = max(0, t - k)
		qt = t + 1
		si = len(h_segs) - 1
		ps = []
		while qt > q0:
			sg = h_segs[si]
			si -= 1
			ps.append(sg)
			qt -= len(sg)
		h_base = qt
		for si in range(len(ps) - 1, -1, -1):
			SNAKE_VISITED_HISTORY += ps[si]
		qi = q0
		for loc_cc in SNAKE_VISITED_HISTORY[q0 - h_base:]:
			SNAKE_TILE_OCCUPIED_UNTIL[loc_cc] = qi
			qi += 1
	else:
		SNAKE_VISITED_HISTORY = [ch]
	f_idx = SNAKE_LOOP_INDEX_GRID
	global SNAKE_APPLE_TILE
	get_tables()
	if not done:
		while k < SNAKE_FREE_PATH_MAX_LEN:
			k += 1
			ax, ay = nxt
			ca = f_idx[ax][ay]
			SNAKE_APPLE_TILE = ca
			low = t + 1 - k
			need = k + SNAKE_EXTRA_SAFE_TILES
			pl = plan(ch, ax, ay, t, low, need, True)
			if pl:
				cells, w0, n1, w1, n2, w2, n3 = pl
				for iter_idx in range(n1):
					move(w0)
				if n2:
					for iter_idx in range(n2):
						move(w1)
				if n3:
					for iter_idx in range(n3):
						move(w2)
				t += len(cells)
				SNAKE_VISITED_HISTORY += cells
				ch = ca
				nxt = measure()
				if nxt:
					continue
				done = True
			break
	# from here on the move history is kept by move count: the last k moves copied over

	m = 0
	cum = 0
	cur_c = ch
	t_hs = t - h_base
	qq = t_hs - 1
	qmin = t_hs - k
	sm2 = S - 2
	lim_c = sm2 - k + 1
	while qq >= qmin:
		cc = SNAKE_VISITED_HISTORY[qq]
		dd = cur_c - cc
		if dd < 0:
			dd += S
		if dd:
			if cum + dd - m <= lim_c:
				m += 1
				cum += dd
				cur_c = cc
				qq -= 1
				continue
		break
	l_idx = SNAKE_LOOP_INDEX_GRID
	l_ed = SNAKE_LOOP_NEXT_DIRS
	l_oc = SNAKE_TILE_OCCUPIED_UNTIL
	l_bd = SNAKE_BLOCKED_TILE_STAMP
	l_nb2 = SNAKE_NEIGHBORS_PADDED
	l_nb = SNAKE_TILE_NEIGHBORS
	l_dr = ALL_DIRECTIONS
	l_st = SNAKE_LINEAR_CHECK_STEP
	sm2_k = sm2 - k
	room = sm2_k - cum + m
	low = t + 1 - k
	low_hs = t_hs + 1 - k
	l_hs = SNAKE_VISITED_HISTORY
	hs_ap = l_hs.append
	p3f = False
	qb1 = -1
	if not done and m < k:
		p3f = True
		for loc_q in range(t_hs - 1, t_hs - k - 1, -1):
			qbc = l_hs[loc_q]
			if (qbc - ch) % 256 < loc_q - low_hs + 12:
				p3f = False
				qb1 = loc_q + 1
				qb12 = loc_q + 12
				break
	rs = 0
	while True:
		if not done:
			if not p3f:
				while True:
					if ch == ca:
						k += 1
						sm2_k -= 1
						room -= 1
						low -= 1
						low_hs -= 1
						ax, ay = nxt
						ca = l_idx[ax][ay]
						SNAKE_APPLE_TILE = ca
					d = 0
					mk = None
					lim = ca - ch
					if lim < 0:
						lim += S
					if room < lim:
						lim = room
					if lim > l_st:
						lim = l_st
					for dj, c, wj, u1, u2, u3, q1, q2 in l_ed[ch]:
						if dj <= lim:
							if l_oc[c] < low:
								if l_bd[c] != t:
									if l_oc[u2] < low:
										if l_oc[u1] < low:
											if l_oc[u3] < low:
												if l_oc[q1] < low:
													if l_oc[q2] < low:
														d = dj
														way = wj
														ch = c
														break
											else:
												if l_oc[q1] < low:
													d = dj
													way = wj
													ch = c
													break
										elif l_oc[u3] < low:
											if l_oc[q2] < low:
												d = dj
												way = wj
												ch = c
												break
										else:
											r = a1(c, u2, low, -12)
											if r != None:
												d = dj
												way = wj
												ch = c
												mk = r
												break
											continue
										r = sides(c, l_nb[c], low, -12)
										if r != None:
											d = dj
											way = wj
											ch = c
											mk = r
											break
									else:
										if l_oc[u1] < low:
											if l_oc[u3] < low:
												r = sides2(c, u1, u3, low, -12)
											else:
												r = a1(c, u1, low, -12)
										elif l_oc[u3] < low:
											r = a1(c, u3, low, -12)
										else:
											r = sides(c, l_nb[c], low, -12)
										if r != None:
											d = dj
											way = wj
											ch = c
											mk = r
											break
					if d:
						m += 1
						room += 1 - d
					else:
						m = 0
						room = sm2_k
						e, mk = free_step(ch, ax, ay, low, -14, t)
						if e < 0:
							done = True
							break
						way = l_dr[e]
						ch = l_nb2[ch][e]
					if not move(way):
						done = True
						break
					t += 1
					t_hs += 1
					low += 1
					low_hs += 1
					hs_ap(ch)
					l_oc[ch] = t
					if mk:
						for x in mk:
							l_bd[x] = t
					if ch == ca:
						nxt = measure()
						if not nxt:
							done = True
							break
					if m >= k:
						break
					if qb1 >= low_hs:
						if (qbc - ch) % 256 < qb12 - low_hs:
							continue
					lu = ch + 11
					loc_cc = l_hs[low_hs - 1]
					if not (ch <= loc_cc < lu):
						loc_lim = lu + k
						p3f = True
						if loc_lim <= 256:
							for loc_q in range(t_hs - 1, low_hs - 1, -1):
								loc_lim -= 1
								loc_cc = l_hs[loc_q]
								if ch <= loc_cc < loc_lim:
									p3f = False
									qb = loc_q
									break
						else:
							lim2 = loc_lim - 256
							qs = t_hs - lim2
							if qs < low_hs - 2:
								qs = low_hs - 2
							for loc_q in range(t_hs - 1, qs, -1):
								lim2 -= 1
								loc_cc = l_hs[loc_q]
								if not (lim2 <= loc_cc < ch):
									p3f = False
									qb = loc_q
									break
							if p3f:
								if qs >= low_hs - 1:
									loc_lim = 256
									for loc_q in range(qs, low_hs - 2, -1):
										loc_lim -= 1
										loc_cc = l_hs[loc_q]
										if ch <= loc_cc < loc_lim:
											p3f = False
											qb = loc_q
											break
						if p3f:
							break
					else:
						qb = low_hs - 1
					qb1 = qb + 1
					qb12 = qb + 12
					qbc = loc_cc
		tu = SNAKE_SHORTCUT_JUMP_TABLE
		tu_d = SNAKE_SHORTCUT_DIR_TABLE
		p4_oc = SNAKE_TILE_OCCUPIED_UNTIL
		p4_nbd = SNAKE_NEIGHBOR_DIRS
		nxm = SNAKE_NEXT_LOOP_DIR
		c_idx = SNAKE_LOOP_INDEX_GRID
		u = ch + 512
		cur_u = u
		z = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
		z += z
		while len(z) <= k:
			z += z
		ch_h = z[:k + 1]
		ch_h[k] = cur_u
		global SNAKE_TILE_OCCUPIED_UNTIL
		if SNAKE_WRAP_256_TABLE[0]:
			SNAKE_TILE_OCCUPIED_UNTIL = SNAKE_WRAP_256_TABLE[0].pop()
			p4_oc = SNAKE_TILE_OCCUPIED_UNTIL
		else:
			for loc_q in range(256):
				p4_oc[loc_q] = -1
		p4_oc[ch] = k
		ht_off = t - k
		ht_hs = t_hs - k
		if p3f:
			qi = k - 1
			for loc_q in range(t_hs - 1, ht_hs - 1, -1):
				loc_cc = l_hs[loc_q]
				p4_oc[loc_cc] = qi
				if loc_cc < ch:
					uj = 512 + loc_cc
				else:
					uj = 256 + loc_cc
				if uj < cur_u:
					cur_u = uj
				else:
					cur_u -= 1
				ch_h[qi] = cur_u
				qi -= 1
			dip_exp = k + k + 6
		else:
			qi = k - 1
			for loc_q in range(t_hs - 1, ht_hs - 1, -1):
				loc_c = l_hs[loc_q]
				p4_oc[loc_c] = qi
				loc_d = (cur_u - loc_c) % 256
				if loc_d == 0:
					loc_d = 256
				cur_u -= loc_d
				ch_h[qi] = cur_u
				qi -= 1
			dip_exp = 0
		ap = ch_h.append
		global SNAKE_OCCUPIED_SYNC_INDEX
		SNAKE_OCCUPIED_SYNC_INDEX = len(ch_h)
		p4_di = ((ALL_DIRECTIONS[0], p4_nbd[0], SNAKE_TILE_X_LIST), (ALL_DIRECTIONS[1], p4_nbd[1], SNAKE_TILE_Y_LIST), (ALL_DIRECTIONS[2], p4_nbd[2], SNAKE_TILE_X_LIST), (ALL_DIRECTIONS[3], p4_nbd[3], SNAKE_TILE_Y_LIST))
		dch = SNAKE_WRAP_256_TABLE[2]
		dca = SNAKE_WRAP_256_TABLE[3]
		if not done and k < SNAKE_BLOCK_MODE_MIN_LEN:
			if ch == ca:
				k += 1
				loc_ax, loc_ay = nxt
				ca = c_idx[loc_ax][loc_ay]
			else:
				loc_ax, loc_ay = SNAKE_TILE_COORDS_PAIR[ca]
			while True:
				n_ch = len(ch_h)
				if u >= 2816:
					u -= 2560
					for loc_q in range(n_ch - k - 1, n_ch):
						ch_h[loc_q] -= 2560
				ub = u - ch
				if ca < ch:
					ca_m = ub + ca
					ca_u = ca_m + 256
				else:
					ca_u = ub + ca
					ca_m = ca_u - 256
				tt = n_ch - k
				tail = ch_h[tt]
				if ca_m >= tail:
					if u - tail >= 255:
						if not rs:
							rs = 1
							dino_sync_occ(tt - 1, n_ch, ch_h)
							l_hs = [-1] + ch_h[tt:]
							t = ht_off + n_ch - 1
							tt -= 1
							for q in range(256):
								qi = p4_oc[q]
								if qi >= tt:
									l_hs[qi - tt] = q
								p4_oc[q] = qi + ht_off
							t_hs = k
							low = t + 1 - k
							low_hs = 1
							hs_ap = l_hs.append
							l_oc = p4_oc
							m = 0
							sm2_k = sm2 - k
							room = sm2_k
							p3f = False
							qb1 = -1
							ax = loc_ax
							ay = loc_ay
						break
					if ca_m >= ch_h[tt + 3]:
						found = dino_find_dip(ch, ca, ca_m, ub, tail, tt, n_ch, ch_h, k, dch, dca)
						if found:
							legs, rejoin_u, u_min = found
							ti = n_ch
							for loc_dd, nn in legs:
								if nn:
									ww, nb, ax_c = p4_di[loc_dd]
									te = ti + nn
									if ax_c[ch] != ax_c[ca]:
										for tq in range(ti, te):
											move(ww)
											ch = nb[ch]
											p4_oc[ch] = tq
									else:
										for tq in range(ti, te):
											move(ww)
											ch = nb[ch]
											p4_oc[ch] = tq
											if ch == ca:
												nxt = measure()
												if nxt:
													loc_ax, loc_ay = nxt
													ca = c_idx[loc_ax][loc_ay]
													k += 1
												else:
													last = True
													done = True
													break
										if done:
											break
									ti = te
							if done:
								break
							dt = ti - n_ch
							v0 = u_min - dt + 2
							off = v0 - n_ch
							if u >= v0:
								bh = n_ch - 1
								if ch_h[bh - 1] <= v0 - 2:
									ch_h[bh] = v0 - 1
								else:
									bl = ti - k - 2
									if bl < 0:
										bl = 0
									if ch_h[bl] <= bl + off:
										while bl < bh:
											bm = (bl + bh) // 2
											if ch_h[bm] <= bm + off:
												bl = bm + 1
											else:
												bh = bm
									for ib in range(bl, n_ch):
										ch_h[ib] = ib + off
							ch_h += range(v0, u_min + 1)
							ap(rejoin_u)
							SNAKE_OCCUPIED_SYNC_INDEX = ti
							u = rejoin_u
							dip_exp = ti + k + 5
							if k >= SNAKE_BLOCK_MODE_MIN_LEN:
								break
							continue
						nd = n_ch < dip_exp
						if nd:
							e = tu_d[u]
						else:
							e = tu[u]
						t15 = tt + 15
						while ca_m >= ch_h[t15]:
							t16 = t15 + 1
							for tail in ch_h[tt:t16]:
								nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
								if k_sd2 >= tail:
									move(d_nx)
									u = k_u1
									e = e1
								elif tail <= k_sw2m:
									move(d_sw2)
									u = k_st2
									e = e2
								elif k_sd1 < tail:
									move(d_sw1)
									u = k_st1
									e = e3
								else:
									move(d_nx)
									u = k_u1
									e = e1
								ap(u)
							tt = t16
							t15 += 16
						if ca_m >= ch_h[tt + 7]:
							t8 = tt + 8
							for tail in ch_h[tt:t8]:
								nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
								if k_sd2 >= tail:
									move(d_nx)
									u = k_u1
									e = e1
								elif tail <= k_sw2m:
									move(d_sw2)
									u = k_st2
									e = e2
								elif k_sd1 < tail:
									move(d_sw1)
									u = k_st1
									e = e3
								else:
									move(d_nx)
									u = k_u1
									e = e1
								ap(u)
							tt = t8
						if ca_m >= ch_h[tt + 3]:
							t4 = tt + 4
							for tail in ch_h[tt:t4]:
								nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
								if k_sd2 >= tail:
									move(d_nx)
									u = k_u1
									e = e1
								elif tail <= k_sw2m:
									move(d_sw2)
									u = k_st2
									e = e2
								elif k_sd1 < tail:
									move(d_sw1)
									u = k_st1
									e = e3
								else:
									move(d_nx)
									u = k_u1
									e = e1
								ap(u)
							tt = t4
						tail = ch_h[tt]
					else:
						nd = n_ch < dip_exp
						if nd:
							e = tu_d[u]
						else:
							e = tu[u]
					while ca_m >= tail:
						nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
						if k_sd2 >= tail:
							move(d_nx)
							u = k_u1
							e = e1
						elif tail <= k_sw2m:
							move(d_sw2)
							u = k_st2
							e = e2
						elif k_sd1 < tail:
							move(d_sw1)
							u = k_st1
							e = e3
						else:
							move(d_nx)
							u = k_u1
							e = e1
						ap(u)
						tt += 1
						tail = ch_h[tt]
				else:
					nd = n_ch < dip_exp
					if not nd:
						e = tu[u]
				if nd:
					ca250 = ca_u - 250
					if tail <= ca250:
						q = u
						for q in range(u + 1, ca_u):
							move(nxm[q])
							ap(q)
							tt += 1
							if ch_h[tt] > ca250:
								break
						u = q
					e = tu[u]
				nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
				while True:
					while k_st2 <= ca_u:
						if ca_u < k_sw2u:
							move(d_sw2)
							ap(k_st2)
							e = e2
						elif k_st1 <= ca_u:
							move(d_sw1)
							ap(k_st1)
							e = e3
						else:
							move(d_nx)
							ap(k_u1)
							e = e1
						nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
					if ca_u < k_g2:
						for q in range(k_u1, ca_u + 1):
							move(nxm[q])
							ap(q)
						break
					move(d_nx)
					ap(k_u1)
					nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e1
					while k_st2 > ca_u:
						move(d_nx)
						ap(k_u1)
						nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e1
				u = ca_u
				ch = ca
				nxt = measure()
				if not nxt:
					done = True
					break
				if k >= SNAKE_BLOCK_MODE_MIN_LEN:
					break
				k += 1
				loc_ax, loc_ay = nxt
				ca = c_idx[loc_ax][loc_ay]
		if rs != 1:
			break
		rs = 2
	t = ht_off + len(ch_h) - 1
	if not done:
		m6_get_4x8()
		r0 = SNAKE_BLOCK_ROW_ENTRY_DIRS
		r1, r2 = SNAKE_BLOCK_ROW_MODES
		cby = SNAKE_BLOCK_COL_MODES
		base_t = SNAKE_BLOCK_BASE_TYPES
		btei, bhi, blo = SNAKE_BLOCK_EXIT_INDEX
		m8s2 = SNAKE_BLOCK_GROUP_TABLE
		m8s_rst = SNAKE_BLOCK_MASK_TABLE
		base_p0 = SNAKE_BLOCK_ROW_POSITIONS[0][0]
		mod8 = SNAKE_BLOCK_WRAP_8_TABLE
		cellt = SNAKE_TILE_TO_BLOCK_INFO
		c_nxt1 = (1, 2, 3, 4, 5, 6, 7, 0)
		c_nxt2 = (2, 3, 4, 5, 6, 7, 0, 1)
		s4 = (0, 4, 8, 12, 16, 20, 24, 28)
		blast = [-257, -257, -257, -257, -257, -257, -257, -257]
		sst = [0, 1, 2, 3, 4, 5, 6, 7]
		ssl = [1, 1, 1, 1, 1, 1, 1, 1]
		sdat = base_t + []
		n_ch = len(ch_h)
		if n_ch < dip_exp:
			min_t = n_ch - 1 - k
			dino_sync_occ(min_t, n_ch, ch_h)
			oc5 = SNAKE_TILE_OCCUPIED_UNTIL
			oc5[ch] = -1
			hv = ht_off + 1
			a = 0
			for sg in range(8):
				loc_b = a + 32
				ot = max(oc5[a:loc_b])
				if ot >= min_t:
					blast[sg] = ot + hv
				a = loc_b
		else:
			lo = n_ch - 1 - k
			hi = n_ch - 2
			hv = ht_off + 1
			while hi >= lo:
				uh = ch_h[hi]
				sg = (uh // 32) % 8
				if blast[sg] < 0:
					blast[sg] = hv + hi
				r32 = uh % 32
				bu = uh - r32
				if ch_h[lo] >= bu:
					break
				a = hi - r32
				if a < lo:
					a = lo
				if ch_h[a] < bu:
					loc_b = hi
					while a < loc_b:
						loc_m = (a + loc_b) // 2
						if ch_h[loc_m] < bu:
							a = loc_m + 1
						else:
							loc_b = loc_m
				hi = a - 1
		hx, hy = SNAKE_TILE_COORDS_PAIR[ch]
		if hx < 8:
			seg = hy // 4
			i = base_p0[(7 - hx) * 4 + (hy - 4 * seg)]
		else:
			sb = hy // 4
			seg = 7 - sb
			i = base_p0[(hx - 8) * 4 + (4 * sb + 3 - hy)]
		t -= i
		c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = sdat[seg]
		seg4 = s4[seg]
		fr = False
		ktm1 = SNAKE_TARGET_LENGTH - 2
		k -= 1
		if ch != ca:
			nxt = SNAKE_TILE_COORDS_PAIR[ca]
			k -= 1
		if not last:
			k_hi = ktm1
			if LS_ARM:
				k_hi = ktm1 - 4
			while True:
				for k in range(k + 1, k_hi + 1):
					ax, ay = nxt
					ab, la0, cla0, cla1, c_l10, c_l20, p_tbl = cellt[ax][ay]
					sa = sst[ab]
					if sa == seg:
						if not c_sk:
							ia = c_pos[la0]
							if ia > i:
								if fr:
									tb = c_dv[i]
									if tb:
										m2, ia2 = tb[la0]
										if ia2 < ia:
											dt_n = c_mod[m2]
											sdat[seg] = dt_n
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_n
											ia = ia2
								for q in c_dir[i:ia]:
									move(q)
								i = ia
								nxt = measure()
								if not nxt:
									last = True
									break
								continue
						else:
							if c_sk == -1:
								la = c_l10 - seg4
							elif c_sk == -2:
								la = c_l20 - seg4
							elif c_sk <= 2:
								la = cla0
							else:
								la = cla1
							ia = c_pos[la]
							if ia > i:
								if fr:
									bid = c_dv[i]
									if bid >= 0:
										m2 = c_tb[bid][la]
										if m2 != c_sm:
											ia2 = c_rp[m2][la]
											if ia2 < ia:
												dt_n = c_mod[m2]
												sdat[seg] = dt_n
												c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_n
												ia = ia2
								if ia - i > 14:
									be_i, bi_i = bhi[i]
									bs_a, bi_a = blo[ia]
									for q in c_dir[i:be_i]:
										move(q)
									for ck in c_pref[bi_i:bi_a]:
										for q in ck:
											move(q)
									for q in c_dir[bs_a:ia]:
										move(q)
								else:
									for q in c_dir[i:ia]:
										move(q)
								i = ia
								nxt = measure()
								if not nxt:
									last = True
									break
								continue
					while True:
						if not c_sk:
							for q in c_suf[i]:
								move(q)
							move(c_ex)
							t += 32
							blast[seg] = t
							seg = c_nxt1[seg]
						else:
							if i:
								be_i, mid_ck, bi_i = btei[i]
								for q in c_dir[i:be_i]:
									move(q)
								if mid_ck:
									for q in c_pref[mid_ck]:
										move(q)
								for q in c_suf[bi_i]:
									move(q)
							else:
								for q in c_dir:
									move(q)
							move(c_ex)
							t += c_s32
							c_nxt, c_bl = c_nb[seg]
							for b in c_bl:
								blast[b] = t
							seg = c_nxt
						i = 0
						fr = False
						pe = p_tbl[seg]
						if not pe:
							c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = sdat[seg]
							while not c_sk:
								for q in c_dir:
									move(q)
								move(c_ex)
								t += 32
								blast[seg] = t
								seg = c_nxt1[seg]
								pe = p_tbl[seg]
								if pe:
									break
								c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = sdat[seg]
							if not pe:
								low = t - k
								if blast[seg] <= low:
									s2 = c_nxt1[seg]
									if blast[s2] <= low:
										s3 = -1
										ok3 = True
										if c_sl != 2:
											s3 = c_nxt2[seg]
											ok3 = blast[s3] <= low
										if ok3:
											bt = base_t[seg]
											sst[seg] = seg
											ssl[seg] = 1
											sdat[seg] = bt
											sst[s2] = s2
											ssl[s2] = 1
											sdat[s2] = base_t[s2]
											if s3 >= 0:
												sst[s3] = s3
												ssl[s3] = 1
												sdat[s3] = base_t[s3]
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = bt
								continue
						p, dt_p, ia_p, pf_p, sst_bs, pb1, pb2, pseg4, pbt1, pbt2 = pe
						if not p:
							low = t - k
							c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = sdat[seg]
							if not c_sk:
								if blast[seg] <= low:
									sdat[seg] = dt_p
									c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_p
									for q in pf_p:
										move(q)
									i = ia_p
									fr = True
								else:
									ia = c_pos[la0]
									for q in c_pref[ia]:
										move(q)
									i = ia
								break
							if blast[seg] <= low:
								if blast[pb1] <= low:
									if c_sl == 2:
										sdat[seg] = dt_p
										ssl[seg] = 1
										c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_p
										sst[pb1] = pb1
										ssl[pb1] = 1
										sdat[pb1] = pbt1
										fr = True
										for q in pf_p:
											move(q)
										i = ia_p
										break
									elif blast[pb2] <= low:
										sdat[seg] = dt_p
										ssl[seg] = 1
										c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_p
										sst[pb1] = pb1
										ssl[pb1] = 1
										sdat[pb1] = pbt1
										sst[pb2] = pb2
										ssl[pb2] = 1
										sdat[pb2] = pbt2
										fr = True
										for q in pf_p:
											move(q)
										i = ia_p
										break
						else:
							if dt_p:
								low = t - k
								if blast[seg] <= low:
									if blast[pb1] <= low:
										end_span = mod8[sa - seg] + ssl[sa]
										if end_span == 2:
											sdat[seg] = dt_p
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_p
											ssl[seg] = 2
											sst[pb1] = seg
											fr = True
											for q in pf_p:
												move(q)
											i = ia_p
											seg4 = pseg4
											break
										elif end_span == 3:
											if blast[pb2] <= low:
												sdat[seg] = dt_p
												c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_p
												ssl[seg] = c_sl
												sst[pb1] = seg
												if c_sl == 3:
													sst[pb2] = seg
												else:
													sst[pb2] = pb2
													ssl[pb2] = 1
													sdat[pb2] = pbt2
												fr = True
												for q in pf_p:
													move(q)
												i = ia_p
												seg4 = pseg4
												break
										else:
											bs2 = m8s2[seg][end_span]
											if bs2:
												free = True
												for b in bs2:
													if blast[b] > low:
														free = False
														break
												if free:
													sdat[seg] = dt_p
													c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = dt_p
													ssl[seg] = c_sl
													if end_span > c_sl:
														for b in m8s_rst[seg][c_sl][end_span]:
															sst[b] = b
															ssl[b] = 1
															sdat[b] = base_t[b]
													fr = True
													for b in sst_bs:
														sst[b] = seg
													for q in pf_p:
														move(q)
													i = ia_p
													seg4 = pseg4
													break
							c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb, c_tb, c_rp, c_mod = sdat[seg]
						if seg == sa:
							if c_sk < 0:
								seg4 = s4[seg]
								if c_sk == -1:
									la = c_l10 - seg4
								else:
									la = c_l20 - seg4
								ia = c_pos[la]
							else:
								if c_sk <= 2:
									cla = cla0
								else:
									cla = cla1
								ia = c_pos[cla]
							if ia:
								bs_a, bi_a = blo[ia]
								for ck in c_pref[:bi_a]:
									for q in ck:
										move(q)
								for q in c_dir[bs_a:ia]:
									move(q)
								i = ia
							break
					nxt = measure()
					if not nxt:
						last = True
						break
				if last or k_hi == ktm1:
					break
				ls_go()
				k_hi = ktm1
			if not nxt:
				last = True
		k += 1
		if last or k >= ktm1 + 1:
			if i < len(c_dir):
				move(c_dir[i])
			else:
				move(c_ex)
	change_hat(HAT_STRAW)
	LAST_SNAKE_POWER_STOCK = num_items(ITEM_POWER)
	LAST_SNAKE_CACTUS_STOCK = num_items(ITEM_CACTUS)
	return k
SNAKE_BONE_GOAL = 0
SNAKE_TARGET_LENGTH = 1000000000
def dino_round():
	# a snake of k cells pays k * k * 2 ** (Dinosaurs - 1) bones: it stops at the length that
	# covers what the purchase still needs (DINO_GOAL, set by farm), when that is under a full field
	global SNAKE_TARGET_LENGTH
	if SNAKE_BOARD_SIZE != get_world_size() or num_items(Items.Power) > LAST_SNAKE_POWER_STOCK or num_items(Items.Cactus) > LAST_SNAKE_CACTUS_STOCK:
		# no other round since the last snake (it made no power or cactus): its field is empty,
		# and the next snake starts where it ended rather than in the corner
		clear()
	if SNAKE_BOARD_SIZE != get_world_size():
		dino_setup()
	SNAKE_TARGET_LENGTH = 1000000000
	bones_needed = SNAKE_BONE_GOAL - num_items(Items.Bone)
	if bones_needed > 0:
		SNAKE_TARGET_LENGTH = (bones_needed / UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Dinosaurs)]) ** 0.5 + 0.000001
	global LS_ARM
	LS_ARM = LS_H == None and ls_arm()
	snake_length = play()
def carrots_for(carrot_goal):
	# make sure n carrots are on hand (seeds for pumpkins / sunflowers)
	while num_items(ITEM_CARROT) < carrot_goal:
		carrot_overshoot_mult = 2
		if num_unlocked(UNLOCK_CARROTS) >= 6:
			carrot_overshoot_mult = 1.4
			if get_world_size() >= 16:
				carrot_overshoot_mult = 1.0
		crop_goals = with_seeds({ITEM_CARROT: carrot_goal * carrot_overshoot_mult})
		world_size = get_world_size()
		if num_unlocked(UNLOCK_POLYCULTURE) and max_drones() > world_size:
			carrots_before = num_items(ITEM_CARROT)
			total_drones = min(max_drones(), world_size * world_size)
			spawn_node_v(0, total_drones, total_drones, (mixed_job, (crop_goals, crop_goals, {ITEM_CARROT: carrot_goal}), (False, False)))
			if num_items(ITEM_CARROT) == carrots_before and num_items(ITEM_POWER) < MIN_POWER_BEFORE_REFILL:
				power_check()
		else:
			mixed_round((crop_goals, crop_goals, {ITEM_CARROT: carrot_goal}, 0))
PUMPKIN_TO_CACTUS_ARGS = None
PUMPKIN_TO_CACTUS_12X12_ARGS = None
PK12_CARROT_FLOOR = 3400
PUMPKIN_CHAIN_ROUNDS_LEFT = 0
PUMPKIN_ALREADY_CHAINED = False
SUNFLOWER_DRONE_ORDER = None
SUNFLOWER_PREBUILT_ROUND = None
STOP_MIXED_ON_CARROT_GOAL = False
SUNFLOWER_NEXT_CARROT_GOAL = None
SUNFLOWER_CHAIN_MIXED_GOAL = None
SUNFLOWER_CHAIN_PLAN_INDEX = -1
SUNFLOWER_CHAIN_MIXED_DONE = False
CACTUS_MIDBATCH_UNLOCKS = [(Unlocks.Dinosaurs, 1), (Unlocks.Dinosaurs, 2), (Unlocks.Dinosaurs, 3), (Unlocks.Dinosaurs, 4), (Unlocks.Mazes, 4), (Unlocks.Dinosaurs, 5)]
PUMPKIN_16_DRONE_TILE_ORDER = [15, 0, 11, 9, 2, 5, 6, 10, 13, 4, 1, 8, 3, 12, 7, 14]
def pk_chain_setup(pumpkin_rounds):
	global PUMPKIN_TO_CACTUS_ARGS
	global PUMPKIN_CHAIN_ROUNDS_LEFT
	make_weird_cactus = num_unlocked(Unlocks.Mazes) >= 3 and num_items(ITEM_WEIRD_SUBSTANCE) < 60000
	if pumpkin_rounds >= 2 and num_items(ITEM_WEIRD_SUBSTANCE) >= 480 and (make_weird_cactus or num_items(ITEM_WEIRD_SUBSTANCE) >= 4000):
		b3_init()
		cactus_grid_tiles = bd_cells_n()
		cactus_per_round = cactus_grid_tiles * cactus_grid_tiles * UNLOCK_LEVEL_MULTIPLIERS[3]
		PUMPKIN_TO_CACTUS_ARGS = (make_weird_cactus, min((cac_need(0, make_weird_cactus) - num_items(ITEM_CACTUS) + cactus_per_round - 1) // cactus_per_round, 65000 // (cactus_grid_tiles * 2 * UNLOCK_LEVEL_MULTIPLIERS[3])), True, True, True, 0.0)
		PUMPKIN_CHAIN_ROUNDS_LEFT = pumpkin_rounds
		global SUNFLOWER_DRONE_ORDER
		SUNFLOWER_DRONE_ORDER = PUMPKIN_16_DRONE_TILE_ORDER
		global STOP_MIXED_ON_CARROT_GOAL
		STOP_MIXED_ON_CARROT_GOAL = True
def mixed_pk(drone_index, total_drones, needed_items, pumpkin_rounds):
	mixed_job(drone_index, total_drones, needed_items, (False, False))
	pk_job(drone_index, total_drones, pumpkin_rounds)
	# then on to this drone's flower block of the power round after Expand 7
	wait_deadline = get_time() + 6.0
	if drone_index == 1:
		go_n(0, 0, 12)
		while not (can_harvest() and measure() == measure(South)):
			if get_time() > wait_deadline:
				return None
		harvest()
		if not buy(UNLOCK_EXPAND):
			return None
	else:
		while num_unlocked(UNLOCK_EXPAND) < 7:
			if get_time() > wait_deadline:
				return None
	world_size = get_world_size()
	sunflower_water_plan = sun_wet(world_size * world_size, total_drones, world_size)
	return sun_plant2(drone_index, total_drones, sunflower_water_plan[0], sunflower_water_plan[1])
def pk_chain12(c, r):
 # Expand 7's 12x12 batch: the carrot drones go straight on to their pumpkin blocks (the
 # same 3x3 blocks, in PK_T16's order like everything up to the cactus rounds), and after
 # the last round the drone on block 0 cuts the field and buys Expand 7, and every drone
 # plants its block of the power round's flowers (power_round2 takes their plans,
 # SUN_RES). A carrot drone stops once the stock falls (CAR_STOP: the others have started
 # planting pumpkins). 2: Expand 7 bought, 1: batch done, False: not chained
	global PUMPKIN_TO_CACTUS_ARGS
	global LAST_CACTUS_12X12_TIME
	n = get_world_size()
	if r < 2 or n != 12 or max_drones() < 16:
		return False
	PUMPKIN_TO_CACTUS_ARGS = None
	global SUNFLOWER_DRONE_ORDER
	global SUNFLOWER_PREBUILT_ROUND
	global STOP_MIXED_ON_CARROT_GOAL
	SUNFLOWER_DRONE_ORDER = PUMPKIN_16_DRONE_TILE_ORDER
	STOP_MIXED_ON_CARROT_GOAL = True
	d = min(max_drones(), n * n)
	c = c * 1.15
	sun_get_dxt2(16)
	pk_tab(3)
	res = spawn_node(0, d, d, (mixed_pk, ({ITEM_CARROT: c * 1.4}, {ITEM_CARROT: c * 1.4}, {ITEM_CARROT: c}), r))
	if num_unlocked(UNLOCK_EXPAND) >= 7:
		ok = len(res) == d
		for q in res:
			if q == None:
				ok = False
		if ok:
			SUNFLOWER_PREBUILT_ROUND = res
		return 2
	if get_entity_type() == ENTITY_PUMPKIN:
		p0 = num_items(ITEM_PUMPKIN)
		harvest()
		if num_items(ITEM_PUMPKIN) - p0 >= 5000:
			LAST_CACTUS_12X12_TIME = get_time()
	return 1
MIXED_FARM_ITEM_SET = {ITEM_HAY, ITEM_WOOD, ITEM_CARROT}
def farm(target_item, target_amount):
	global SNAKE_BONE_GOAL
	global PUMPKIN_TO_CACTUS_ARGS
	global SUNFLOWER_NEXT_CARROT_GOAL
	global PUMPKIN_CHAIN_ROUNDS_LEFT
	global PUMPKIN_ALREADY_CHAINED
	global LAST_CACTUS_16X16_TIME
	if target_item == ITEM_PUMPKIN:
		if num_unlocked(UNLOCK_CACTUS) == 2:
			if num_unlocked(UNLOCK_EXPAND) >= 7:
				if get_world_size() == 16:
					if drones() == 16:
						unlock_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)]
						rounds_needed = (target_amount + 65000 - num_items(ITEM_PUMPKIN) + 1536 * unlock_multiplier - 1) // (1536 * unlock_multiplier)
						carrot_goal = max(512 * unlock_multiplier, rounds_needed * 256 * unlock_multiplier * 1.24 + 256)
						if num_items(ITEM_CARROT) < carrot_goal:
							SUNFLOWER_NEXT_CARROT_GOAL = ({ITEM_CARROT: carrot_goal}, {ITEM_CARROT: carrot_goal}, {ITEM_CARROT: carrot_goal})
							pk_chain_setup(rounds_needed)
	if target_item != ITEM_GOLD:
		power_check()
	SUNFLOWER_NEXT_CARROT_GOAL = None
	PUMPKIN_CHAIN_ROUNDS_LEFT = 0
	global SUNFLOWER_DRONE_ORDER
	SUNFLOWER_DRONE_ORDER = None
	global STOP_MIXED_ON_CARROT_GOAL
	STOP_MIXED_ON_CARROT_GOAL = False
	global SUNFLOWER_PREBUILT_ROUND
	SUNFLOWER_PREBUILT_ROUND = None
	if PUMPKIN_ALREADY_CHAINED:
		PUMPKIN_ALREADY_CHAINED = False
		if PUMPKIN_TO_CACTUS_ARGS == 0:
			if get_entity_type() != ENTITY_CACTUS:
				go_n(0, 0, get_world_size())
			harvest()
			LAST_CACTUS_16X16_TIME = get_time()
		elif get_entity_type() == ENTITY_PUMPKIN:
			harvest()
		PUMPKIN_TO_CACTUS_ARGS = None
		return
	PUMPKIN_TO_CACTUS_ARGS = None
	world_size = get_world_size()
	field_tiles = world_size * world_size
	if target_item in MIXED_FARM_ITEM_SET:
		goal_or_size = with_seeds({target_item: target_amount})
		mixed_round((goal_or_size, goal_or_size))
	elif target_item == ITEM_PUMPKIN:
		if num_unlocked(UNLOCK_CACTUS) == 0 and num_unlocked(UNLOCK_PUMPKINS) >= 5:
			target_amount += 20000
		if num_unlocked(UNLOCK_EXPAND) == 6 and num_unlocked(UNLOCK_MEGAFARM) >= 4:
			target_amount += 10000
		unlock_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)]
		carrot_goal = field_tiles * 2 * unlock_multiplier
		if num_items(ITEM_CARROT) < carrot_goal or num_unlocked(UNLOCK_EXPAND) >= 6:
			# the seeds of every round this purchase still needs in one go: carrot passes between
			# pumpkin rounds start on a cleared field
			rounds_needed = (target_amount - num_items(ITEM_PUMPKIN)) // (field_tiles * min(get_world_size(), 6) * unlock_multiplier) + 1
			carrot_seed_factor = 1.1
			if get_world_size() == 8 and drones() == 4:
				carrot_seed_factor = 1.26
				if num_unlocked(UNLOCK_PUMPKINS) == 2:
					carrot_seed_factor = 0.88
			carrot_goal = max(carrot_goal, rounds_needed * field_tiles * unlock_multiplier * carrot_seed_factor)
		global PUMPKIN_EXTRA_CARROT_CREDIT
		chain_status = False
		if num_unlocked(UNLOCK_EXPAND) == 6 and num_unlocked(UNLOCK_MEGAFARM) >= 4 and num_items(ITEM_CARROT) < carrot_goal:
			pumpkins_per_round = field_tiles * 6 * unlock_multiplier
			chain_status = pk_chain12(carrot_goal, (target_amount - num_items(ITEM_PUMPKIN) + pumpkins_per_round - 1) // pumpkins_per_round)
			if chain_status == 2:
				return
			if not chain_status:
				carrots_for(carrot_goal)
			PUMPKIN_EXTRA_CARROT_CREDIT = 3500
		elif get_world_size() == 8 and drones() == 4 and num_unlocked(UNLOCK_PUMPKINS) == 2:
			carrots_for(carrot_goal)
			PUMPKIN_EXTRA_CARROT_CREDIT = 220
		elif get_world_size() == 12 and drones() == 4 and num_unlocked(UNLOCK_PUMPKINS) == 5:
			carrots_for(PK12_CARROT_FLOOR)
			PUMPKIN_EXTRA_CARROT_CREDIT = 5000
			if num_unlocked(UNLOCK_CACTUS) == 0 and num_items(ITEM_WEIRD_SUBSTANCE) >= 10:
				b3_init()
				global PUMPKIN_TO_CACTUS_12X12_ARGS
				PUMPKIN_TO_CACTUS_12X12_ARGS = ((2, 1, 1, 1), True, True)
		else:
			carrots_for(carrot_goal)
		if not chain_status:
			pumpkin_round(target_amount)
		PUMPKIN_TO_CACTUS_ARGS = None
		PUMPKIN_TO_CACTUS_12X12_ARGS = None
		PUMPKIN_EXTRA_CARROT_CREDIT = 0
		expand7_pumpkin_cost = get_cost(UNLOCK_EXPAND)[ITEM_PUMPKIN]
		if num_unlocked(UNLOCK_EXPAND) == 6 and num_items(ITEM_PUMPKIN) >= expand7_pumpkin_cost and num_items(ITEM_PUMPKIN) < expand7_pumpkin_cost + 10000:
			# Expand 7 is affordable: first the pumpkins for the cactus seeds after it, made here
			# on the 12x12 field (6,900 in ~5 s) instead of in a 16x16 round later (~20 s with
			# the carrots for its seeds)
			carrots_for(field_tiles * 2 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)])
			pumpkin_round(expand7_pumpkin_cost + 10000)
	elif target_item == ITEM_WEIRD_SUBSTANCE and num_unlocked(UNLOCK_CACTUS) == 0:
		weird_round(target_amount)
	elif target_item == ITEM_CACTUS or target_item == ITEM_WEIRD_SUBSTANCE:
		pumpkin_per_cactus_tile = 2 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_CACTUS)]
		while num_items(ITEM_PUMPKIN) < field_tiles * pumpkin_per_cactus_tile:
			farm(ITEM_PUMPKIN, field_tiles * pumpkin_per_cactus_tile)
		# from Mazes 3 on, cactus rounds also make weird substance (an extra pass over 1 cell in 5) until
		# WSB is banked, so the last maze needs no weird round of its own
		make_weird_cactus = target_item == ITEM_WEIRD_SUBSTANCE or (num_unlocked(Unlocks.Mazes) >= 3 and num_items(ITEM_WEIRD_SUBSTANCE) < 60000)
		cactus_rounds = 1
		if (not make_weird_cactus or (num_unlocked(UNLOCK_CACTUS) >= 3 and num_items(ITEM_WEIRD_SUBSTANCE) >= 80)):
			# every round this purchase needs, with the drones staying out between them
			cactus_grid_tiles = bd_cells_n()
			cactus_per_round = cactus_grid_tiles * cactus_grid_tiles * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_CACTUS)]
			if num_unlocked(UNLOCK_CACTUS) >= 3:
				target_amount = cac_need(target_amount, make_weird_cactus)
			power_round_limit = (num_items(ITEM_POWER) - 100) // drones()
			if drones() >= 16 and num_items(ITEM_POWER) >= 220:
				power_round_limit = 999
			weird_round_limit = num_items(ITEM_WEIRD_SUBSTANCE) // (2 * drones())
			if make_weird_cactus:
				weird_round_limit = 999
			cactus_rounds = min((target_amount - num_items(ITEM_CACTUS) + cactus_per_round - 1) // cactus_per_round, num_items(ITEM_PUMPKIN) // (cactus_grid_tiles * pumpkin_per_cactus_tile), power_round_limit, weird_round_limit)
			if cactus_rounds < 1:
				cactus_rounds = 1
		cactus_round(make_weird_cactus, cactus_rounds)
	elif target_item == ITEM_GOLD:
		global SUNFLOWER_CHAIN_MAZE_DONE
		goal_or_size = get_world_size()
		unlock_multiplier = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Mazes)]
		maze_weird_cost = goal_or_size * unlock_multiplier
		treasures_needed = (target_amount - num_items(ITEM_GOLD) + goal_or_size * goal_or_size * unlock_multiplier - 1) // (goal_or_size * goal_or_size * unlock_multiplier)
		if max_drones() > 1:
			treasures_needed += 1
		weird_needed = min(treasures_needed, 300) * maze_weird_cost
		if max_drones() == 1 and num_unlocked(UNLOCK_SUNFLOWERS) > 0 and num_items(ITEM_POWER) < 25:
			power_round()
		if num_items(ITEM_WEIRD_SUBSTANCE) < weird_needed:
			if goal_or_size == 8 and max_drones() == 2 and num_unlocked(UNLOCK_SUNFLOWERS) > 0 and num_items(ITEM_POWER) < 2 * (min(treasures_needed, 600) * 0.22 + 12):
				# one weird lap only; what it leaves short is made by the power round
				global WEIRD_FARM_ONE_LAP_ONLY
				global SUNFLOWER_PREPLANT_TREES
				WEIRD_FARM_ONE_LAP_ONLY = True
				farm(ITEM_WEIRD_SUBSTANCE, weird_needed)
				WEIRD_FARM_ONE_LAP_ONLY = False
				rounds_needed = weird_needed - num_items(ITEM_WEIRD_SUBSTANCE)
				if rounds_needed > 0:
					rounds_needed = (rounds_needed + 24) // 25 + 0
					SUNFLOWER_PREPLANT_TREES = (SUNFLOWER_PREPLANT_TREE_SPOTS[0][:min(12, (rounds_needed + 1) // 2)], SUNFLOWER_PREPLANT_TREE_SPOTS[1][:min(12, rounds_needed // 2)])
					power_round()
					SUNFLOWER_PREPLANT_TREES = None
				elif num_items(ITEM_POWER) < 68:
					power_round()
			else:
				farm(ITEM_WEIRD_SUBSTANCE, weird_needed)
		else:
			# the maze drones spend about one power a second each: make sure it lasts the round
			power_needed = min(max_drones(), goal_or_size * goal_or_size) * (min(treasures_needed, 600) * 0.22 + 12)
			if MAZE_MIDRUN_BUY_GOLD > 0:
				pre_buy_treasures = (MAZE_MIDRUN_BUY_GOLD - num_items(ITEM_GOLD)) // (goal_or_size * goal_or_size * unlock_multiplier) + 1
				power_needed = min(max_drones(), goal_or_size * goal_or_size) * (pre_buy_treasures * 0.22 + 12) + 2 * min(max_drones(), goal_or_size * goal_or_size) * ((treasures_needed - pre_buy_treasures) * 0.22 + 12)
			if max_drones() == 1:
				power_needed = max(power_needed, 25)
			min_power_threshold = power_needed
			if num_unlocked(Unlocks.Mazes) >= 4:
				global LS_H
				if LS_H != None:
					if not has_finished(LS_H):
						LS_H = None
						ls_main()
						return
					LS_H = None
				global MAZE_RACE_DISTANCE
				MAZE_RACE_DISTANCE = 9
				min_power_threshold = power_needed * 0.7
			if goal_or_size == 8 and max_drones() == 2:
				min_power_threshold = 25
			if num_unlocked(UNLOCK_SUNFLOWERS) and num_items(ITEM_POWER) < min_power_threshold:
				global SUNFLOWER_POWER_TARGET
				global SUNFLOWER_CHAIN_MAZE_DATA
				if num_unlocked(Unlocks.Mazes) >= 4:
					SUNFLOWER_POWER_TARGET = power_needed * 0.6
					if not MAZE_MIDRUN_BUY_GOLD:
						SUNFLOWER_CHAIN_MAZE_DATA = mz_prep(target_amount)
				elif goal_or_size == 12 and max_drones() == 4:
					SUNFLOWER_CHAIN_MAZE_DATA = mz_prep(target_amount)
				power_round()
				SUNFLOWER_POWER_TARGET = 0
				SUNFLOWER_CHAIN_MAZE_DATA = None
			if SUNFLOWER_CHAIN_MAZE_DONE:
				SUNFLOWER_CHAIN_MAZE_DONE = False
			else:
				maze_round(goal_or_size, target_amount)
	elif target_item == ITEM_BONE:
		SNAKE_BONE_GOAL = target_amount
		cactus_for_apples = 2 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Dinosaurs)] * get_world_size() * get_world_size()
		if num_items(ITEM_CACTUS) < cactus_for_apples:
			farm(ITEM_CACTUS, cactus_for_apples)
		else:
			dino_round()
	else:
		mixed_round(({ITEM_HAY: 100}, {}))
def cac_need(target_amount, make_weird_cactus):
	# cactus for every Dinosaurs and Mazes level up to 5, the snake's apples and (w) the weird
	# substance the rounds make
	total_cactus_needed = 16384
	dino_level = num_unlocked(Unlocks.Dinosaurs)
	dino_cactus_cost = get_cost(Unlocks.Dinosaurs)[ITEM_CACTUS]
	while dino_level < 5:
		total_cactus_needed += dino_cactus_cost
		dino_cactus_cost = dino_cactus_cost * 6
		dino_level += 1
	maze_level = num_unlocked(Unlocks.Mazes)
	maze_cactus_cost = get_cost(Unlocks.Mazes)[ITEM_CACTUS]
	while maze_level < 5:
		total_cactus_needed += maze_cactus_cost
		maze_cactus_cost = maze_cactus_cost * 6
		maze_level += 1
	if make_weird_cactus:
		total_cactus_needed += 68000
	return max(target_amount, total_cactus_needed)
def add_cost(needed_items, unlock_item):
	unlock_cost = get_cost(unlock_item)
	for cost_item in unlock_cost:
		if cost_item in needed_items:
			needed_items[cost_item] += unlock_cost[cost_item]
		else:
			needed_items[cost_item] = unlock_cost[cost_item]
def set_need(unlock_plan, step_index):
	next_unlock_cost = get_cost(unlock_plan[step_index][0])
	lookahead_need = {}
	for cost_item in next_unlock_cost:
		lookahead_need[cost_item] = next_unlock_cost[cost_item]
	plan_length = len(unlock_plan)
	if step_index + 1 < plan_length:
		add_cost(lookahead_need, unlock_plan[step_index + 1][0])
		if step_index + 2 < plan_length:
			add_cost(lookahead_need, unlock_plan[step_index + 2][0])
	if num_unlocked(UNLOCK_POLYCULTURE):
		return (next_unlock_cost, lookahead_need, next_unlock_cost)
	current_need = {}
	for cost_item in next_unlock_cost:
		current_need[cost_item] = next_unlock_cost[cost_item]
	return (with_seeds(current_need), with_seeds(lookahead_need), next_unlock_cost)
def with_seeds(needed_items):
	if num_unlocked(UNLOCK_POLYCULTURE):
		return needed_items
	if ITEM_CARROT in needed_items:
		seed_cost = needed_items[ITEM_CARROT] // (UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_CARROTS)] * 10)
		if ITEM_WOOD in needed_items:
			needed_items[ITEM_WOOD] += seed_cost
		else:
			needed_items[ITEM_WOOD] = seed_cost
		if ITEM_HAY in needed_items:
			needed_items[ITEM_HAY] += seed_cost
		else:
			needed_items[ITEM_HAY] = seed_cost
	return needed_items
def run_plan(unlock_plan):
	global ACTIVE_UNLOCK_PLAN
	ACTIVE_UNLOCK_PLAN = unlock_plan
	start_step_index = 0
	if num_unlocked(UNLOCK_SUNFLOWERS):
		start_step_index = 16
	for step_index in range(start_step_index, len(unlock_plan)):
		unlock_item, target_level = unlock_plan[step_index]
		while num_unlocked(unlock_item) < target_level:
			if unlock(unlock_item):
				continue
			unlock_cost = get_cost(unlock_item)
			target_item = None
			missing_amount = 0
			for cost_item in unlock_cost:
				required_amount = unlock_cost[cost_item]
				if num_items(cost_item) < required_amount:
					target_item = cost_item
					missing_amount = required_amount
					break
			if target_item in MIXED_FARM_ITEM_SET:
				power_check()
				mixed_round(set_need(unlock_plan, step_index), step_index)
			elif target_item == ITEM_WEIRD_SUBSTANCE:
				if not num_unlocked(UNLOCK_CACTUS):
					power_check()
					weird_goal = missing_amount
					if unlock_item == Unlocks.Mazes:
						if not num_unlocked(unlock_item):
							if step_index + 2 < len(unlock_plan):
								if UNLOCK_MEGAFARM in (unlock_plan[step_index + 1][0], unlock_plan[step_index + 2][0]):
									world_size = get_world_size()
									weird_goal += ((get_cost(UNLOCK_MEGAFARM)[ITEM_GOLD] - num_items(ITEM_GOLD) + world_size * world_size - 1) // (world_size * world_size)) * world_size + 0
					weird_round(weird_goal)
				else:
					farm(target_item, missing_amount)
			elif target_item == ITEM_GOLD:
				buy_next_megafarm_midmaze = False
				if unlock_item == UNLOCK_MEGAFARM:
					if step_index + 1 < len(unlock_plan):
						if unlock_plan[step_index + 1][0] == UNLOCK_MEGAFARM:
							if num_unlocked(UNLOCK_MEGAFARM) >= 2:
								buy_next_megafarm_midmaze = True
				if buy_next_megafarm_midmaze:
					global MAZE_MIDRUN_BUY_GOLD
					global MAZE_MIDRUN_SPENT_GOLD
					MAZE_MIDRUN_BUY_GOLD = missing_amount
					MAZE_MIDRUN_SPENT_GOLD = missing_amount
					global MAZE_BRANCH_SIZES
					global MAZE_PARENT_TILE
					global MAZE_TILE_VISIT_ORDER
					MAZE_BRANCH_SIZES = None
					MAZE_PARENT_TILE = None
					MAZE_TILE_VISIT_ORDER = None
					global MAZE_PATHS_NEED_REBUILD
					MAZE_PATHS_NEED_REBUILD = False
					farm(target_item, missing_amount * 5)
					MAZE_MIDRUN_BUY_GOLD = 0
					MAZE_MIDRUN_SPENT_GOLD = 0
				else:
					farm(target_item, missing_amount)
			else:
				farm(target_item, missing_amount)
UNLOCK_PLAN = (
 (Unlocks.Speed, 1),
 (Unlocks.Plant, 1),
 (Unlocks.Expand, 1),
 (Unlocks.Speed, 2),
 (Unlocks.Expand, 2),
 (Unlocks.Carrots, 1),
 (Unlocks.Speed, 3),
 (Unlocks.Grass, 2),
 (Unlocks.Trees, 1),
 (Unlocks.Trees, 2),
 (Unlocks.Watering, 2),
 (Unlocks.Carrots, 2),
 (Unlocks.Expand, 3),
 (Unlocks.Carrots, 3),
 (Unlocks.Grass, 3),
 (Unlocks.Sunflowers, 1),
 (Unlocks.Expand, 4),
 (Unlocks.Speed, 4),
 (Unlocks.Fertilizer, 1),
 (Unlocks.Trees, 3),
 (Unlocks.Mazes, 1),
 (Unlocks.Watering, 3),
 (Unlocks.Megafarm, 1),
 (Unlocks.Watering, 4),
 (Unlocks.Grass, 4),
 (Unlocks.Speed, 5),
 (Unlocks.Pumpkins, 1),
 (Unlocks.Expand, 5),
 (Unlocks.Trees, 4),
 (Unlocks.Megafarm, 2),
 (Unlocks.Carrots, 4),
 (Unlocks.Pumpkins, 2),
 (Unlocks.Polyculture, 1),
 (Unlocks.Grass, 5),
 (Unlocks.Trees, 5),
 (Unlocks.Watering, 5),
 (Unlocks.Carrots, 5),
 (Unlocks.Watering, 6),
 (Unlocks.Pumpkins, 3),
 (Unlocks.Pumpkins, 4),
 (Unlocks.Fertilizer, 3),
 (Unlocks.Expand, 6),
 (Unlocks.Carrots, 6),
 (Unlocks.Pumpkins, 5),
 (Unlocks.Cactus, 1),
 (Unlocks.Cactus, 2),
 (Unlocks.Mazes, 2),
 (Unlocks.Mazes, 3),
 (Unlocks.Megafarm, 3),
 (Unlocks.Megafarm, 4),
 (Unlocks.Expand, 7),
 (Unlocks.Cactus, 3),
 (Unlocks.Dinosaurs, 1),
 (Unlocks.Dinosaurs, 2),
 (Unlocks.Dinosaurs, 3),
 (Unlocks.Dinosaurs, 4),
 (Unlocks.Mazes, 4),
 (Unlocks.Dinosaurs, 5),
 (Unlocks.Mazes, 5),
 (Unlocks.Leaderboard, 1),
)
run_plan(UNLOCK_PLAN)
