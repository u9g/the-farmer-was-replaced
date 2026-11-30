# Fastest reset: from a 1x1 farm to unlocking the leaderboard again (1M gold, 2M bone).
# Run with run_reset_lb.py (leaderboard_run(Leaderboards.Fastest_Reset, "run_reset", 256)).
#
# Opening: tight loops for the first unlocks (grass on 1x1, a 1x3 strip, then bushes for wood).
# Early game: one drone on a mixed farm, pass after pass until the next unlock is affordable.
# Every column grows the crops the next few unlocks are shortest of, always two types on the
# two checkerboard colours, since a plant next to the companion it wants gives 5x even before
# polyculture. Megafarm 1 comes before polyculture: weird substance from a checkerboard of
# weird trees, then gold from one maze. Once polyculture is bought, crops grow on one
# checkerboard colour and the other colour holds the companion each crop asks for.
# After that the script works through PLAN: for each unlock it cannot afford yet it runs a round
# for the first item it lacks, using every drone (pumpkin field watered for faster growth, cactus
# on sorted antidiagonal bands, one maze shared by all drones and mapped by drones splitting at its forks, the
# dinosaur snake), with a sunflower round whenever power runs low.

T0 = get_time()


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


LVL_M = (1, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024)


def lvl_mult(u):
	return LVL_M[num_unlocked(u)]


def go_n(tx, ty, n):
	dx = tx - get_pos_x()
	if dx:
		for _d in GO_X[n][dx]:
			move(_d)
	dy = ty - get_pos_y()
	if dy:
		for _d in GO_Y[n][dy]:
			move(_d)

def opening():
	while not can_harvest():
		pass
	for _ in range(50):
		harvest()
	unlock(Unlocks.Plant)
	for _ in range(30):
		harvest()
	u_exp = Unlocks.Expand
	u_spd = Unlocks.Speed
	e_bush = Entities.Bush
	i_hay = Items.Hay
	i_wood = Items.Wood
	unlock(u_exp)
	harvest()
	plant(e_bush)
	move(North)
	harvest()
	plant(e_bush)
	move(North)
	while num_items(i_hay) < 20:
		while not can_harvest():
			pass
		harvest()
	unlock(u_spd)
	due = 0
	while True:
		while get_time() < due:
			while not can_harvest():
				pass
			harvest()
		move(North)
		while not can_harvest():
			pass
		harvest()
		if num_items(i_wood) >= 20:
			plant(e_bush)
			unlock(u_exp)
			move(North)
			break
		plant(e_bush)
		due = get_time() + 3.5
		move(North)
		while not can_harvest():
			pass
		harvest()
		if num_items(i_wood) >= 20:
			plant(e_bush)
			unlock(u_exp)
			move(North)
			break
		plant(e_bush)
		move(North)
	if num_unlocked(Unlocks.Carrots) < 1:
		_gw = 20
		_s2 = True
		while True:
			for _d in (North, North, East, South, South, West):
				if get_entity_type() == e_bush:
					while not can_harvest():
						pass
					harvest()
					if num_items(i_wood) >= _gw:
						if _s2:
							unlock(u_spd)
							_s2 = False
							_gw = 50
						else:
							unlock(Unlocks.Carrots)
							break
					plant(e_bush)
				else:
					plant(e_bush)
				move(_d)
			if not _s2 and num_unlocked(Unlocks.Carrots) > 0:
				break
OG1 = 2
# strip: how long after planting the y 0 bush the drone leaves the grass (bushes ripen in 3.2-4.8 s)
# Speed 2 on the 1x3 strip, before Expand 2: the strip is growth-bound (two bushes), so the
# speed costs it little, and the 3x3 farm runs at Speed 2 from its start (~6 s a run)
OPENING_WOOD = [(Unlocks.Speed, 2), (Unlocks.Carrots, 1)]



if num_unlocked(Unlocks.Carrots) == 0:
	opening()

E_GRASS = Entities.Grass
E_TREE = Entities.Tree
E_BUSH = Entities.Bush
E_CAR = Entities.Carrot
E_PK = Entities.Pumpkin
E_DP = Entities.Dead_Pumpkin
E_SUN = Entities.Sunflower
E_TR = Entities.Treasure
E_HEDGE = Entities.Hedge
E_APPLE = Entities.Apple
E_DINO = Entities.Dinosaur
G_SOIL = Grounds.Soil
I_HAY = Items.Hay
I_WOOD = Items.Wood
I_CAR = Items.Carrot
I_WAT = Items.Water
I_FRT = Items.Fertilizer
I_WS = Items.Weird_Substance
I_PK = Items.Pumpkin
I_GOLD = Items.Gold
I_PWR = Items.Power
I_CAC = Items.Cactus
I_BONE = Items.Bone
U_GRASS = Unlocks.Grass
U_PLANT = Unlocks.Plant
U_TREES = Unlocks.Trees
U_CAR = Unlocks.Carrots
U_SUN = Unlocks.Sunflowers
U_PK = Unlocks.Pumpkins
U_CAC = Unlocks.Cactus
U_MF = Unlocks.Megafarm
U_EXP = Unlocks.Expand
U_POLY = Unlocks.Polyculture
H_DINO = Hats.Dinosaur_Hat
H_STRAW = Hats.Straw_Hat

_E1 = (East,)
_E2 = (East, East)
_E3 = (East, East, East)
_E4 = (East, East, East, East)
_E5 = (East, East, East, East, East)
_E6 = (East, East, East, East, East, East)
_E7 = (East, East, East, East, East, East, East)
_E8 = (East, East, East, East, East, East, East, East)
_W1 = (West,)
_W2 = (West, West)
_W3 = (West, West, West)
_W4 = (West, West, West, West)
_W5 = (West, West, West, West, West)
_W6 = (West, West, West, West, West, West)
_W7 = (West, West, West, West, West, West, West)
_N1 = (North,)
_N2 = (North, North)
_N3 = (North, North, North)
_N4 = (North, North, North, North)
_N5 = (North, North, North, North, North)
_N6 = (North, North, North, North, North, North)
_N7 = (North, North, North, North, North, North, North)
_N8 = (North, North, North, North, North, North, North, North)
_S1 = (South,)
_S2 = (South, South)
_S3 = (South, South, South)
_S4 = (South, South, South, South)
_S5 = (South, South, South, South, South)
_S6 = (South, South, South, South, South, South)
_S7 = (South, South, South, South, South, South, South)
GO_X = {1: ((),), 3: ((), _E1, _W1), 4: ((), _E1, _E2, _W1), 6: ((), _E1, _E2, _E3, _W2, _W1), 8: ((), _E1, _E2, _E3, _E4, _W3, _W2, _W1), 12: ((), _E1, _E2, _E3, _E4, _E5, _E6, _W5, _W4, _W3, _W2, _W1), 16: ((), _E1, _E2, _E3, _E4, _E5, _E6, _E7, _E8, _W7, _W6, _W5, _W4, _W3, _W2, _W1)}
GO_Y = {1: ((),), 3: ((), _N1, _S1), 4: ((), _N1, _N2, _S1), 6: ((), _N1, _N2, _N3, _S2, _S1), 8: ((), _N1, _N2, _N3, _N4, _S3, _S2, _S1), 12: ((), _N1, _N2, _N3, _N4, _N5, _N6, _S5, _S4, _S3, _S2, _S1), 16: ((), _N1, _N2, _N3, _N4, _N5, _N6, _N7, _N8, _S7, _S6, _S5, _S4, _S3, _S2, _S1)}


# ---- running a job on every drone ------------------------------------------------------------

def drones():
	return min(max_drones(), width())


def spawn_node(lo, hi, d, pack):
	# drone lo runs job for drones lo..hi-1: it hands the upper half of its range to a new drone,
	# again and again, so the drones are spawned in a tree (log2(d) spawns before any drone works)
	hs = []
	while hi - lo > 1:
		mid = (lo + hi + 1) // 2
		h = spawn_drone(spawn_node, mid, hi, d, pack)
		if h == None:
			break
		hs.append(h)
		hi = mid
	job, pa, pb = pack
	res = [job(lo, d, pa, pb)]
	k = len(hs) - 1
	while k >= 0:
		res += wait_for(hs[k])
		k -= 1
	return res


def spawn_node_v(lo, hi, d, pack):
	hs = []
	while hi - lo > 1:
		mid = (lo + hi + 1) // 2
		h = spawn_drone(spawn_node_v, mid, hi, d, pack)
		if h == None:
			break
		hs.append(h)
		hi = mid
	job, pa, pb = pack
	job(lo, d, pa, pb)
	for h in hs:
		wait_for(h)


def all_drones_v(job, a, b):
	d = drones()
	if d == 1:
		job(0, 1, a, b)
		return
	spawn_node_v(0, d, d, (job, a, b))


def my_cols(i, d):
	w = width()
	return range(i * w // d, (i + 1) * w // d)


# ---- mixed farm (hay, wood, carrots) -----------------------------------------------------------

NEED = ({}, {})
POLY = False
PEND_W = 0
PEND_C = 0


def set_yld():
	f = 1
	if POLY:
		f = 3 * 2 ** num_unlocked(U_POLY)
		if num_unlocked(Unlocks.Fertilizer) == 1 and num_unlocked(U_TREES) >= 5:
			buy(Unlocks.Fertilizer)
	lt = LVL_M[num_unlocked(U_TREES)] * f
	YLD[E_TREE] = 5 * lt
	YLD[E_BUSH] = lt
	YLD[E_CAR] = LVL_M[num_unlocked(U_CAR)] * f
	YLD[E_GRASS] = 0


WT_LO = 0.12
LPS = None
LP_PW = 10
# polyculture farm: a crop (not a companion cell) planted on soil below WM_LO gets one water
WM_LO = 0.25
# companion checks per planting (a failed check rerolls the plant), fewer while drones own few columns


def mixed_blk(i, d, n, w, lp, goal):
	gy = 1
	while (gy + 1) * (gy + 1) <= d:
		gy += 1
	while d % gy != 0:
		gy -= 1
	gx = d // gy
	bx = i % gx
	by = i // gx
	x0 = bx * w // gx
	x1 = (bx + 1) * w // gx
	y0 = by * n // gy
	y1 = (by + 1) * n // gy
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
	v0 = goal[I_CAR]
	while num_items(I_CAR) < v0 and num_items(I_PWR) >= LP_PW:
		if num_items(I_WOOD) < FL4_40 or num_items(I_HAY) < FL5_40:
			_nh = num_items(I_HAY) < FL5_40
			rx, ry = cells[0]
			go_n(rx, ry, n)
			e = get_entity_type()
			if e:
				harvest()
			if _nh:
				if get_ground_type() == G_SOIL:
					plant(E_GRASS)
				_cp = None
				for _r in (1, 1, 1, 1, 0):
					_cp = get_companion()
					if not _cp or ((_cp[1][0] + _cp[1][1]) % 2 == 1 and _cp[0] != E_TREE):
						break
					if _r:
						plant(E_GRASS)
			else:
				plant(E_TREE)
				if get_water() < 0.25 and num_items(I_WAT) >= 1:
					use_item(I_WAT)
				_cp = None
				for _r in (1, 1, 1, 1, 0):
					_cp = get_companion()
					if not _cp or (_cp[1][0] + _cp[1][1]) % 2 == 1:
						break
					if _r:
						harvest()
						plant(E_TREE)
			if _cp:
				cc, (cx, cy) = _cp
				go_n(cx, cy, n)
				e2 = get_entity_type()
				if e2 != cc and (e2 != E_CAR or (cx + cy) % 2 == 1):
					if e2 and e2 != E_GRASS:
						harvest()
					if cc == E_GRASS:
						if get_ground_type() == G_SOIL:
							plant(E_GRASS)
					elif cc != E_CAR or (num_items(I_WOOD) >= FL4 and num_items(I_HAY) >= FL5):
						if cc == E_CAR and get_ground_type() != G_SOIL:
							till()
						plant(cc)
				go_n(rx, ry, n)
			while not can_harvest():
				if not get_entity_type() or num_items(I_CAR) >= v0:
					break
			if can_harvest():
				harvest()
			continue
		todo = []
		for rx, ry in cells:
			if num_items(I_CAR) >= v0:
				return (0, True)
			go_n(rx, ry, n)
			e = get_entity_type()
			if e == E_CAR:
				if can_harvest():
					harvest()
					if num_items(I_CAR) >= v0:
						return (0, True)
				else:
					todo.append((rx, ry, get_companion()))
					continue
			elif e and e != E_GRASS:
				harvest()
			if num_items(I_WOOD) < FL4 or num_items(I_HAY) < FL5:
				break
			if get_ground_type() != G_SOIL:
				till()
			if plant(E_CAR):
				wv = get_water()
				if (wv < 0.25 and num_items(I_WAT) >= 1) or (wv < 0.65 and num_items(I_WAT) >= 45):
					use_item(I_WAT)
				comp = None
				for _r in (1, 1, 1, 1, 0):
					comp = get_companion()
					if not comp or (comp[1][0] + comp[1][1]) % 2 == 1:
						break
					if _r:
						if num_items(I_WOOD) < FL4 or num_items(I_HAY) < FL5:
							break
						harvest()
						if not plant(E_CAR):
							comp = False
							break
				if comp != False:
					todo.append((rx, ry, comp))
			else:
				break
		for rx, ry, comp in todo:
			if num_items(I_CAR) >= v0:
				return (0, True)
			if comp:
				cc, (cx, cy) = comp
				go_n(cx, cy, n)
				e2 = get_entity_type()
				if e2 != cc and (e2 != E_CAR or (cx + cy) % 2 == 1):
					if e2 and e2 != E_GRASS:
						harvest()
					if cc == E_GRASS:
						if get_ground_type() == G_SOIL:
							plant(E_GRASS)
					elif cc != E_CAR or (num_items(I_WOOD) >= FL4 and num_items(I_HAY) >= FL5):
						if cc == E_CAR and get_ground_type() != G_SOIL:
							till()
						plant(cc)
			go_n(rx, ry, n)
			if get_entity_type() == E_CAR:
				while not can_harvest():
					if num_items(I_CAR) >= v0:
						return (0, True)
				harvest()
				if num_items(I_CAR) >= v0:
					return (0, True)
	return (0, True)

YLD = {}

P_PLAN = None



def mixed_job(i, d, need, flags):
	global PEND_W
	global PEND_C
	global NEED
	global POLY
	NEED = need
	POLY = num_unlocked(U_POLY) > 0
	n = get_world_size()
	w = width()
	PEND_W = 0
	PEND_C = 0
	lp = len(NEED) > 2
	goal = NEED[0]
	if lp:
		goal = NEED[2]
	need_vars()
	if POLY and (d >= 16 or (d == 4 and n == 8 and lp and len(goal) == 1 and I_CAR in goal)):
		return mixed_blk(i, d, n, w, lp, goal)
	if POLY or d > 1:
		cl = my_cols(i, d)
		m = len(cl)
		lp = d >= 2 and lp
		set_yld()
		k = 0
		if lp and len(flags) > 2 and flags[2] != None and len(flags[2]) == d and flags[2][i][1] == POLY:
			k = flags[2][i][0]
		pi = -1
		if lp and len(flags) > 3:
			pi = flags[3]
		return mixed_ham(cl, m, n, k, lp, goal, POLY, pi, i, d)
	# one drone, no polyculture: pass after pass until the current unlock is affordable;
	# a torus walk (n - 1 steps north per column, then east) visits n * n cells in n * n moves
	small = w * n <= 3
	lt = LVL_M[num_unlocked(Unlocks.Trees)]
	lc = LVL_M[num_unlocked(Unlocks.Carrots)]
	global YC_T
	global YC_B
	global YC_C
	YC_T = 10 * lt
	YC_B = 2 * lt
	YC_C = 2 * lc
	plant_on = num_unlocked(Unlocks.Plant) > 0
	# Unpack goal dict once to avoid dict iteration on every column!
	gi = []
	gv = []
	for it in goal:
		gi.append(it)
		gv.append(goal[it])
	gn = len(gi)
	g0 = gi[0]
	v0 = gv[0]
	g1 = None
	v1 = 0
	if gn == 2:
		g1 = gi[1]
		v1 = gv[1]
	# carry on from the column after the one the last round ended on
	x = get_pos_x()
	y = get_pos_y()
	if not small:
		move(East)
		x = (x + 1) % w
	# Fast paths for n == 3, 4, 6 (99% of 1-drone time!)
	if n == 3 and not small:
		while True:
			if x == 0:
				for _k in (1, 1, 0):
					if can_harvest():
						harvest()
						if num_items(g0) >= v0 and (gn == 1 or num_items(g1) >= v1):
							if num_unlocked(Unlocks.Speed) < 3:
								unlock(Unlocks.Speed)
								g0 = I_WOOD
								v0 = 30
								g1 = I_CAR
								v1 = 20
								gn = 2
							else:
								if num_unlocked(U_GRASS) < 2:
									go_n(2, get_pos_y(), 3)
									while num_items(I_HAY) < 300:
										if can_harvest():
											harvest()
											if num_items(I_HAY) >= 300:
												break
										move(North)
									unlock(U_GRASS)
								return 0
						if get_ground_type() != G_SOIL:
							till()
						plant(E_CAR)
					else:
						e = get_entity_type()
						if e == E_GRASS:
							harvest()
							if get_ground_type() != G_SOIL:
								till()
							plant(E_CAR)
						elif not e:
							if get_ground_type() != G_SOIL:
								till()
							plant(E_CAR)
					if _k:
						move(North)
				x = 1
			elif x == 1:
				for _k in (1, 1, 0):
					if can_harvest():
						harvest()
						if num_items(g0) >= v0 and (gn == 1 or num_items(g1) >= v1):
							if num_unlocked(Unlocks.Speed) < 3:
								unlock(Unlocks.Speed)
								g0 = I_WOOD
								v0 = 30
								g1 = I_CAR
								v1 = 20
								gn = 2
							else:
								if num_unlocked(U_GRASS) < 2:
									go_n(2, get_pos_y(), 3)
									while num_items(I_HAY) < 300:
										if can_harvest():
											harvest()
											if num_items(I_HAY) >= 300:
												break
										move(North)
									unlock(U_GRASS)
								return 0
						plant(E_BUSH)
					else:
						e = get_entity_type()
						if e == E_GRASS:
							harvest()
							plant(E_BUSH)
						elif not e:
							plant(E_BUSH)
					if _k:
						move(North)
				x = 2
			else:
				if can_harvest():
					harvest()
				move(North)
				if can_harvest():
					harvest()
				move(North)
				if can_harvest():
					harvest()
				if num_unlocked(Unlocks.Speed) >= 3:
					if num_unlocked(U_GRASS) < 2:
						for _ in range(9):
							if num_items(I_HAY) >= 300:
								unlock(U_GRASS)
								while num_items(I_HAY) < 4:
									move(North)
									if can_harvest():
										harvest()
								break
							move(North)
							if can_harvest():
								harvest()
						if num_unlocked(U_GRASS) < 2 and num_items(I_HAY) >= 300:
							unlock(U_GRASS)
							while num_items(I_HAY) < 4:
								move(North)
								if can_harvest():
									harvest()
					else:
						for _ in range(3):
							move(North)
							if can_harvest():
								harvest()
				x = 0
			move(East)
	if (n == 4 or n == 6) and w == n:
		par0 = (x + y) % 2 == 0
		pi1 = -1
		if len(flags) > 3:
			pi1 = flags[3]
		is4 = n == 4
		u_g2 = num_unlocked(U_GRASS) >= 2
		do_r4 = is4 and not FL2 and u_g2
		do_s4 = is4 and lt >= 2 and pi1 >= 0 and num_unlocked(U_SUN) == 0
		col_tbl = COL6
		col_it = CI_6
		if is4:
			col_tbl = COL4
			col_it = CI_4
		elif NV6 == 500:
			_ty6 = (0, 5, 2, 1, 4, 3)
			while num_items(I_CAR) < 420 and num_items(I_WOOD) < 560 and num_items(I_HAY) >= FL5:
				_tk = (_ty6[get_pos_x()] - get_pos_y()) % 6
				_p = par0
				for _s in (0, 1, 2, 3, 4, 5):
					if _s == _tk:
						tt()
					elif _p:
						tc()
					else:
						tg()
					if _s < 5:
						move(North)
						_p = not _p
				if num_items(g0) >= v0:
					return 0
				move(East)
			PEND_W = 0
			PEND_C = 0
		first_col = True
		while True:
			for i, need_c3 in col_it:
				if first_col:
					first_col = False
				else:
					if num_items(g0) >= v0:
						done = True
						if gn == 2:
							done = num_items(g1) >= v1
						elif gn > 2:
							for q in range(1, gn):
								if num_items(gi[q]) < gv[q]:
									done = False
						if done:
							if pi1 < 0:
								return 0
							while pi1 < len(P_PLAN):
								u0 = P_PLAN[pi1][0]
								if num_unlocked(u0) >= P_PLAN[pi1][1]:
									pi1 += 1
									continue
								if lacking(u0) == None:
									buy(u0)
									pi1 += 1
									continue
								break
							if pi1 >= len(P_PLAN) or get_world_size() != n:
								return 0
							if num_unlocked(U_SUN) > 0 and num_items(I_PWR) < PM_LO:
								return 0
							it0 = lacking(P_PLAN[pi1][0])
							if it0 != I_HAY and it0 != I_WOOD and it0 != I_CAR:
								return 0
							NEED = set_need(P_PLAN, pi1)
							goal = NEED[2]
							need_vars()
							u_g2 = num_unlocked(U_GRASS) >= 2
							do_r4 = is4 and not FL2 and u_g2
							lt = LVL_M[num_unlocked(U_TREES)]
							do_s4 = is4 and lt >= 2 and pi1 >= 0 and num_unlocked(U_SUN) == 0
							lc = LVL_M[num_unlocked(U_CAR)]
							YC_T = 10 * lt
							YC_B = 2 * lt
							YC_C = 2 * lc
							gi = []
							gv = []
							for it in goal:
								gi.append(it)
								gv.append(goal[it])
							gn = len(gi)
							g0 = gi[0]
							v0 = gv[0]
							if gn == 2:
								g1 = gi[1]
								v1 = gv[1]
							PEND_W = 0
							PEND_C = 0
							need_c3 = True
					move(East)
					if i == 0:
						PEND_W = 0
						PEND_C = 0
				if need_c3:
					if do_s4:
						def _adv4(p):
							while p < len(P_PLAN):
								u0 = P_PLAN[p][0]
								if num_unlocked(u0) >= P_PLAN[p][1]:
									p += 1
									continue
								if lacking(u0) == None:
									buy(u0)
									p += 1
									continue
								break
							uc = get_cost(P_PLAN[p][0])
							gi0 = I_WOOD
							gv0 = 0
							for it in uc:
								gi0 = it
								gv0 = uc[it]
							return (p, gi0, gv0)
						pi1, _gi0, _gv0 = _adv4(pi1)
						while num_unlocked(U_CAR) < 2:
							_x = get_pos_x()
							_y = get_pos_y()
							for _s in (0, 1, 2, 3):
								if (_x + _y) % 2 == 0:
									if can_harvest():
										harvest()
										plant(E_TREE)
									else:
										_e = get_entity_type()
										if _e != E_TREE:
											if _e:
												harvest()
											plant(E_TREE)
									if _x == _y and get_water() < 0.42 and num_items(I_WAT) >= 1:
										use_item(I_WAT)
								else:
									tg()
								if _s < 3:
									move(North)
									_y = (_y + 1) % 4
							if num_items(_gi0) >= _gv0:
								pi1, _gi0, _gv0 = _adv4(pi1)
							move(East)
						_x0 = get_pos_x()
						go_n(_x0, (_x0 + 2) % 4, 4)
						for _s in (0, 1, 2, 3):
							_e = get_entity_type()
							if _e == E_TREE or not _e:
								if _e:
									harvest()
								plant(E_BUSH)
							if _s < 3:
								move(North)
								move(East)
						_x0 = get_pos_x()
						go_n(_x0, _x0, 4)
						_c2 = num_unlocked(U_CAR) >= 2
						_c3 = num_unlocked(U_CAR) >= 3
						_g3 = num_unlocked(U_GRASS) >= 3
						while True:
							if can_harvest():
								harvest()
								if num_items(_gi0) >= _gv0:
									pi1, _gi0, _gv0 = _adv4(pi1)
									_c2 = num_unlocked(U_CAR) >= 2
									_c3 = num_unlocked(U_CAR) >= 3
									_g3 = num_unlocked(U_GRASS) >= 3
									if num_unlocked(U_SUN) > 0:
										return 0
								if _g3 and num_items(I_WOOD) >= 100 + ((560 - num_items(I_CAR)) * 6) // 10:
									break
								plant(E_TREE)
							else:
								_e = get_entity_type()
								if _e != E_TREE:
									if _e:
										harvest()
									plant(E_TREE)
							if get_water() < 0.42 and num_items(I_WAT) >= 1:
								use_item(I_WAT)
							move(North)
							_sc = 4
							if not _c3:
								_sc = 2
							if _c2 and num_items(I_HAY) >= _sc + 8 and num_items(I_WOOD) >= _sc:
								if can_harvest():
									harvest()
									if _g3 and num_items(I_CAR) >= 524:
										buy(U_SUN)
										return 0
									if get_ground_type() != G_SOIL:
										till()
									plant(E_CAR)
								else:
									_e = get_entity_type()
									if _e != E_CAR:
										if _e:
											harvest()
										if get_ground_type() != G_SOIL:
											till()
										plant(E_CAR)
								if _c3 and get_water() < 0.42 and num_items(I_WAT) >= 1:
									use_item(I_WAT)
							else:
								tg()
							move(East)
						while True:
							if can_harvest():
								harvest()
								if num_items(I_CAR) >= 524 or (num_items(I_CAR) >= 500 and num_items(I_WOOD) < 4):
									buy(U_SUN)
									return 0
								if num_items(I_WOOD) < 4:
									plant(E_TREE)
								elif num_items(I_HAY) >= 4:
									if get_ground_type() != G_SOIL:
										till()
									plant(E_CAR)
							else:
								_e = get_entity_type()
								if _e != E_CAR and (_e != E_TREE or num_items(I_WOOD) >= 4):
									if _e:
										harvest()
									if num_items(I_WOOD) < 4:
										plant(E_TREE)
									elif num_items(I_HAY) >= 4:
										if get_ground_type() != G_SOIL:
											till()
										plant(E_CAR)
							move(North)
							if num_items(I_HAY) >= 12 and num_items(I_WOOD) >= 4:
								if can_harvest():
									harvest()
									if num_items(I_CAR) >= 524 or (num_items(I_CAR) >= 500 and num_items(I_WOOD) < 4):
										buy(U_SUN)
										return 0
									if get_ground_type() != G_SOIL:
										till()
									plant(E_CAR)
								else:
									_e = get_entity_type()
									if _e != E_CAR:
										if _e:
											harvest()
										if get_ground_type() != G_SOIL:
											till()
										plant(E_CAR)
							else:
								tg()
							move(East)
					ce, co = choose3()
					if ce == co and plant_on:
						if ce == E_GRASS:
							if FL2:
								ce = E_TREE
							else:
								co = E_BUSH
						else:
							co = E_GRASS
					if par0:
						f_col = col_tbl[ce][co]
					else:
						f_col = col_tbl[co][ce]
				if do_r4:
					if num_items(I_CAR) < 65 and num_items(I_WOOD) < 55:
						r4 = (get_pos_x() + get_pos_y()) % 4
						if r4 == 0:
							tc()
							move(North)
							tg()
							move(North)
							tb()
							move(North)
							tg()
						elif r4 == 1:
							tg()
							move(North)
							tb()
							move(North)
							tg()
							move(North)
							tc()
						elif r4 == 2:
							tb()
							move(North)
							tg()
							move(North)
							tc()
							move(North)
							tg()
						else:
							tg()
							move(North)
							tc()
							move(North)
							tg()
							move(North)
							tb()
						continue
				f_col()

def mixed_ham(cl, m, n, k, lp, goal, fm, pi, di=0, dd=1):
	global PEND_W
	global PEND_C
	use_blk = fm and dd == 4 and n == 8
	segs2 = None
	if use_blk:
		bx0 = (di % 2) * 4
		by0 = (di // 2) * 4
		b0 = bx0 + by0 * 8
		m = 2
		if k >= 2:
			k = 0
		s0 = []
		for _o, _mv, _pr in ((0, North, 0), (8, North, 1), (16, North, 0), (24, East, 1), (25, East, 0), (26, East, 1), (27, South, 0), (19, West, 1)):
			s0.append((b0 + _o, _mv, _pr))
		s1 = []
		for _o, _mv, _pr in ((18, West, 0), (17, South, 1), (9, East, 0), (10, East, 1), (11, South, 0), (3, West, 1), (2, West, 0), (1, West, 1)):
			s1.append((b0 + _o, _mv, _pr))
		segs = (s0, s1)
		starts = ((bx0, by0), (bx0 + 2, by0 + 2))
		_p2 = [0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0]
		_p4 = _p2 + _p2
		par = _p4 + _p4
		_z4 = [False, False, False, False, False, False, False, False]
		_z4 = _z4 + _z4
		_z4 = _z4 + _z4
		if bx0 == 0:
			_a2 = [True, True, True, True, False, False, False, False]
			_a2 = _a2 + _a2
			_o2 = [False, True, False, True, False, False, False, False, True, False, True, False, False, False, False, False]
		else:
			_a2 = [False, False, False, False, True, True, True, True]
			_a2 = _a2 + _a2
			_o2 = [False, False, False, False, False, True, False, True, False, False, False, False, True, False, True, False]
		_a4 = _a2 + _a2
		_o4 = _o2 + _o2
		if by0 == 0:
			in_dom = _a4 + _z4
			in_dom_odd = _o4 + _z4
		else:
			in_dom = _z4 + _a4
			in_dom_odd = _z4 + _o4
	elif not fm and m == 3 and n == 6:
		c0 = cl[0]
		if c0 % 2 == 0:
			segs2 = (
				((North, North), (North, North), (North, East)),
				((East, South), (West, South), (East, South)),
				((West, South), (East, South), (West, West)),
			)
			starts = ((c0, 0), (c0 + 1, 5), (c0 + 2, 2))
		else:
			# Cyclic 1-step shift so Drone 1 (c0=3) also starts every segment on EVEN parity!
			segs2 = (
				((North, North), (North, North), (East, East)),
				((South, West), (South, East), (South, West)),
				((South, East), (South, West), (West, North)),
			)
			starts = ((c0, 1), (c0 + 2, 5), (c0 + 1, 2))
	elif not fm and m == 2 and n == 8:
		c0 = cl[0]
		segs2 = (
			((North, North), (North, North), (North, North), (North, East)),
			((South, South), (South, South), (South, South), (South, West)),
		)
		starts = ((c0, 0), (c0 + 1, 7))
	elif fm and m == 3 and n == 12:
		c0 = cl[0]
		c1 = c0 + 1
		c2 = c0 + 2
		p0 = c0 % 2
		p1 = 1 - p0
		s0 = []
		for _y in range(11):
			s0.append((c0 + _y * 12, North, (_y + p0) % 2))
		s0.append((c0 + 132, East, p1))
		s1 = []
		for _r in (11, 9, 7):
			_b = _r * 12
			s1.append((c1 + _b, East, p0))
			s1.append((c2 + _b, South, p1))
			_b -= 12
			s1.append((c2 + _b, West, p0))
			s1.append((c1 + _b, South, p1))
		s2 = []
		for _r in (5, 3, 1):
			_b = _r * 12
			s2.append((c1 + _b, East, p0))
			s2.append((c2 + _b, South, p1))
			_b -= 12
			s2.append((c2 + _b, West, p0))
			s2.append((c1 + _b, South, p1))
		s2[11] = (c1, West, p1)
		segs = (s0, s1, s2)
		starts = ((c0, 0), (c1, 11), (c1, 5))
		_p2 = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0]
		_p4 = _p2 + _p2
		par = _p4 + _p4 + _p4
		_ra = []
		for _x in range(12):
			_ra.append(c0 <= _x < c0 + 3)
		_r4 = _ra + _ra + _ra + _ra
		in_dom = _r4 + _r4 + _r4
	else:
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
		segs = []
		starts = []
		for _kk in range(m):
			seg = []
			_t0 = _kk * n
			starts.append((px[_t0], py[_t0]))
			for q in range(_t0, _t0 + n):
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
				seg.append((qx + qy * n, mv, (qx + qy) % 2))
			segs.append(seg)
		if fm:
			par = []
			in_dom = []
			for _y in range(n):
				for _x in range(n):
					par.append((_x + _y) % 2)
					in_dom.append(c0 <= _x < c0 + m)
	if fm:
		m4 = m == 4 or use_blk
		nn = n * n
		wt = [None]
		req = [-1]
		while len(wt) < nn:
			wt += wt
			req += req
		reqc = list(wt)
		r_t = (1, 1, 1, 1, 1, 1, 1, 1, 1, 0)
		r_g = r_t
	y_car = YLD[E_CAR]
	y_tree = YLD[E_TREE]
	y_bush = YLD[E_BUSH]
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
	if n == 8 and dd == 2 and not fm and u0 == U_TREES:
		# Trees 4 (hay): plant even=Tree / odd=Bush on 3 filler rows, then loop on 1 pure Grass row
		# (y=2 for d0, y=6 for d1 where y=6 is already 100% grassland; leaves 3 standing Trees per col for wsub_job)
		c0 = cl[0]
		_x = get_pos_x()
		_y0 = 3
		if c0 == 0:
			_y0 = 7
		go_n(_x, _y0, n)
		_par = (_x + _y0) % 2 == 0
		for _fc in (0, 1, 2):
			for _s in (1, 1, 1, 1, 1, 1, 1, 0):
				e = get_entity_type()
				if e:
					if can_harvest():
						harvest()
						if num_items(g0) >= v0:
							return (0, POLY)
					elif e != E_GRASS:
						harvest()
				if _par:
					plant(E_TREE)
				else:
					plant(E_BUSH)
				if _s:
					move(East)
					_par = not _par
			move(North)
			_par = not _par
		if c0 == 0:
			for _s in (1, 1, 1, 1, 1, 1, 1, 1):
				e = get_entity_type()
				if e == E_GRASS:
					if can_harvest():
						harvest()
						if num_items(g0) >= v0:
							return (0, POLY)
				else:
					if e:
						harvest()
						if num_items(g0) >= v0:
							return (0, POLY)
					if get_ground_type() == G_SOIL:
						till()
				move(East)
		while num_items(g0) < v0:
			harvest()
			move(East)
		return (0, POLY)
	j = 0
	go_n(starts[k][0], starts[k][1], n)
	gx = GO_X[n]
	gy = GO_Y[n]
	upd_i = True
	while True:
		if lp and j > 0:
			if pi >= 0:
				can_buy = False
				if num_items(g0) >= v0:
					if gn == 1:
						can_buy = True
					elif gn == 2:
						can_buy = num_items(g1) >= v1
					else:
						can_buy = lacking(u0) == None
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
						if it0 == Items.Pumpkin and (num_unlocked(Unlocks.Pumpkins) == 1 or (num_unlocked(Unlocks.Pumpkins) == 4 or num_unlocked(Unlocks.Pumpkins) == 2) or (num_unlocked(Unlocks.Pumpkins) == 5 and m == 3)):
							u_pk = P_PLAN[pi][0]
							pk_amt = get_cost(u_pk)[Items.Pumpkin]
							if num_unlocked(Unlocks.Cactus) == 0 and num_unlocked(Unlocks.Pumpkins) >= 5:
								pk_amt += 20000
							pk_need = pk_amt - num_items(Items.Pumpkin)
							per_pk = n * n * min(n, 6) * LVL_M[num_unlocked(Unlocks.Pumpkins)]
							r_pk = (pk_need + per_pk - 1) // per_pk
							if r_pk >= 2:
								pf_c = (r_pk * n * n * get_cost(Entities.Pumpkin)[Items.Carrot] * PK_PERS_C) // 1 + 16
							else:
								pf_c = n * n * 2 * LVL_M[num_unlocked(Unlocks.Pumpkins)]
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
								PEND_W = 0
								PEND_C = 0
								upd_i = True
							else:
								return (k, POLY)
						elif it0 != Items.Hay and it0 != Items.Wood and it0 != Items.Carrot:
							return (k, POLY)
						if pi >= 0:
							global NEED
							NEED = set_need(P_PLAN, pi)
							goal = NEED[2]
							need_vars()
							set_yld()
							y_car = YLD[E_CAR]
							y_tree = YLD[E_TREE]
							y_bush = YLD[E_BUSH]
							PEND_W = 0
							PEND_C = 0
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
							upd_i = True
				if k == 0 and num_items(I_PWR) < LP_PW:
					return (k, POLY)
			else:
				if gn == 1:
					done = num_items(g0) >= v0
				elif gn == 2:
					done = num_items(g0) >= v0 and num_items(g1) >= v1
				else:
					done = True
					for it in goal:
						if num_items(it) < goal[it]:
							done = False
				if done or (k == 0 and num_items(I_PWR) < LP_PW):
					return (k, POLY)
			if k == 0:
				PEND_W = 0
				PEND_C = 0
		if upd_i:
			hy_chk = POLY and NV2 >= 100000 and NV6 == 0
			pk_chk = fm and m4 and u0 == U_PK and 0 < NV6 <= 5000
			pk_cut = NV6 - 2500
			chk1 = lp and gn == 1 and pi < 0
			i1 = 0.0
			if NV1:
				i1 = 1.0 / NV1
			i01 = 0.0
			if NV0:
				i01 = 1.0 / NV0 + i1
			i3 = 0.0
			if NV3:
				i3 = 1.0 / NV3
			i23 = 0.0
			if NV2:
				i23 = 1.0 / NV2 + i3
			i7 = 0.0
			if NV7:
				i7 = 1.0 / NV7
			i67 = 0.0
			if NV6:
				i67 = 1.0 / NV6 + i7
			upd_i = False
		if fm:
			ce = E_GRASS
			co = E_GRASS
			hay = num_items(I_HAY)
			wood = num_items(I_WOOD)
			sd = 0
			chv = -1
			if NV6:
				chv = num_items(I_CAR) + PEND_C
				if NV6 > chv:
					sd = (NV6 - chv) // 16
			bs = 0
			if sd:
				c0 = NV0
				l0 = NV1
				if H_CUT and hay >= H_CUT:
					c0 = 0
				if hay < FL5_15:
					if sd < FL5_25:
						c0 += sd
					else:
						c0 += FL5_25
				else:
					l0 += sd
				if c0 > hay:
					bs = 11 - hay / c0
				if l0 > hay:
					bs += (l0 - hay) / l0
				so = bs
				hv = wood + PEND_W
				c0 = NV2
				l0 = NV3
				if W_CUT and wood >= W_CUT:
					c0 = 0
				if wood < FL4_15:
					if sd < FL4_25:
						c0 += sd
					else:
						c0 += FL4_25
				else:
					l0 += sd
				s = 0
				if c0 > hv:
					s = 11 - hv / c0
				if l0 > hv:
					s += (l0 - hv) / l0
				if s > bs:
					bs = s
					ce = E_TREE
			else:
				if HAS_H:
					if NV0 > hay and (not H_CUT or hay < H_CUT):
						bs = 12 - hay * i01
					elif NV1 > hay:
						bs = 1 - hay * i1
				so = bs
				if HAS_W:
					hv = wood + PEND_W
					if NV2 > hv and (not W_CUT or wood < W_CUT):
						s = 12 - hv * i23
					elif NV3 > hv:
						s = 1 - hv * i3
					else:
						s = 0
					if s > bs:
						bs = s
						ce = E_TREE
			if HAS_C and wood >= FL4 and hay >= FL5:
				if chv < 0:
					chv = num_items(I_CAR) + PEND_C
				if NV6 > chv:
					s = 12 - chv * i67
				elif NV7 > chv:
					s = 1 - chv * i7
				else:
					s = 0
				if s > bs:
					ce = E_CAR
				if s > so:
					co = E_CAR
			if hy_chk and hay < 3000:
				co = E_GRASS
			if pk_chk and num_items(I_CAR) >= pk_cut:
				ce = E_TREE
		elif chk1 and g0 == I_CAR and num_items(I_WOOD) >= FL4 and num_items(I_HAY) >= FL5:
			ce = E_CAR
			co = E_GRASS
		else:
			ce = E_GRASS
			co = E_GRASS
			bs = 0
			if HAS_H:
				hay = num_items(I_HAY)
				if NV0 > hay:
					bs = 12 - hay * i01
				elif NV1 > hay:
					bs = 1 - hay * i1
			elif HAS_C:
				hay = num_items(I_HAY)
			so = bs
			s = 0
			if HAS_W:
				wood = num_items(I_WOOD)
				hv = wood + PEND_W
				if NV2 > hv:
					s = 12 - hv * i23
				elif NV3 > hv:
					s = 1 - hv * i3
			elif HAS_C:
				wood = num_items(I_WOOD)
			if FL1:
				hv = num_items(I_WS)
				s2 = 0
				if NV4 > hv:
					s2 = 11 - hv / NV4
				if NV5 > hv:
					s2 += (NV5 - hv) / NV5
				if s2 > s:
					s = s2
			if s > bs:
				bs = s
				if FL2:
					ce = E_TREE
				else:
					so = s
					ce = E_BUSH
					co = ce
			if HAS_C and wood >= FL4 and hay >= FL5:
				chv = num_items(I_CAR) + PEND_C
				if NV6 > chv:
					s = 12 - chv * i67
				elif NV7 > chv:
					s = 1 - chv * i7
				else:
					s = 0
				if s > bs:
					ce = E_CAR
				if s > so:
					co = E_CAR
			if ce == co and FL0:
				if ce == E_GRASS:
					if FL2:
						ce = E_TREE
					else:
						co = E_BUSH
				else:
					co = E_GRASS
		cs = (ce, co)
		if fm:
			co_g = co == E_GRASS
			gr_q = ce == E_GRASS and HAS_H
			cw_ok = ce != E_TREE or NV6 > 0
			if use_blk:
				car_q_all = ce == E_CAR or co == E_CAR
				ce_nt = ce != E_TREE
				for idx, mv, pr in segs[k]:
					wc = wt[idx]
					if can_harvest():
						if req[idx] == -2:
							_cmp = get_companion()
							if _cmp:
								cc, (cx, cy) = _cmp
								_dx = cx - idx % 8
								_dy = cy - idx // 8
								if _dx:
									for _d in gx[_dx]:
										move(_d)
								if _dy:
									for _d in gy[_dy]:
										move(_d)
								e2 = get_entity_type()
								if e2 != cc and (cc != E_TREE or not par[cx + cy * 8]):
									if e2 and e2 != E_GRASS:
										harvest()
									if cc == E_GRASS:
										if get_ground_type() == G_SOIL:
											plant(E_GRASS)
									elif cc != E_CAR or (num_items(I_WOOD) >= FL4 and num_items(I_HAY) >= FL5):
										if cc == E_CAR and get_ground_type() != G_SOIL:
											till()
										plant(cc)
								if _dx:
									for _d in gx[-_dx]:
										move(_d)
								if _dy:
									for _d in gy[-_dy]:
										move(_d)
						harvest()
						if pf_v and num_items(I_CAR) >= pf_v:
							return (k, POLY)
					else:
						e = get_entity_type()
						if e:
							if e != E_GRASS:
								if not wc or wc == e or e == ce:
									if wc and wc == e:
										wt[idx] = None
									rc = req[idx]
									if rc >= 0 and not wt[rc]:
										wt[rc] = reqc[idx]
									move(mv)
									continue
							harvest()
							if pf_v and num_items(I_CAR) >= pf_v:
								return (k, POLY)
					req[idx] = -1
					if wc:
						wt[idx] = None
						c = wc
					else:
						c = cs[pr]
					if c == E_TREE:
						if plant(E_TREE):
							PEND_W += y_tree
							wv = get_water()
							if wv < 0.5:
								if num_items(I_WAT) >= 10 or (wv < WM_LO and num_items(I_WAT) >= 1):
									use_item(I_WAT)
							for _rr in r_t:
								_cmp = get_companion()
								if not _cmp:
									break
								cc, (cx, cy) = _cmp
								ci = cx + cy * 8
								if in_dom_odd[ci]:
									wci = wt[ci]
									if not wci or wci == cc:
										wt[ci] = cc
										req[idx] = ci
										reqc[idx] = cc
										break
								elif not _rr and par[ci]:
									req[idx] = -2
									break
								elif cc == cs[par[ci]]:
									break
								if _rr:
									harvest()
									plant(E_TREE)
					elif c == E_CAR:
						if get_ground_type() != G_SOIL:
							till()
						if plant(E_CAR):
							PEND_C += y_car
							if cw_ok:
								wv = get_water()
								if wv < 0.5:
									if num_items(I_WAT) >= 10 or (wv < WM_LO and num_items(I_WAT) >= 1):
										use_item(I_WAT)
							if car_q_all or not wc:
								for _rr in (1, 0):
									_cmp = get_companion()
									if not _cmp:
										break
									cc, (cx, cy) = _cmp
									ci = cx + cy * 8
									pc = par[ci]
									if in_dom[ci]:
										wci = wt[ci]
										if not wci or wci == cc:
											if cc != E_TREE or not pc:
												wt[ci] = cc
												req[idx] = ci
												reqc[idx] = cc
												break
									if (ce_nt or pc) and (cc != E_TREE or not pc):
										req[idx] = -2
										break
									elif cc == cs[pc]:
										break
									if _rr and num_items(I_WOOD) >= FL4_15 and num_items(I_HAY) >= FL5_15:
										harvest()
										if not plant(E_CAR):
											break
									else:
										break
					elif c == E_GRASS:
						if get_ground_type() == G_SOIL:
							if co_g:
								till()
							else:
								plant(E_GRASS)
						if gr_q:
							for _rr in r_g:
								_cmp = get_companion()
								if not _cmp:
									break
								cc, (cx, cy) = _cmp
								ci = cx + cy * 8
								pc = par[ci]
								if in_dom[ci]:
									wci = wt[ci]
									if not wci or wci == cc:
										if cc != E_TREE or not pc:
											wt[ci] = cc
											req[idx] = ci
											reqc[idx] = cc
											break
								elif cc == cs[pc]:
									break
								if _rr:
									plant(E_GRASS)
					else:
						if plant(c):
							PEND_W += y_bush
					move(mv)
			else:
				tr_ok = ce != E_TREE and not m4
				tr_q = ce == E_TREE or m4
				for idx, mv, pr in segs[k]:
					wc = wt[idx]
					if can_harvest():
						harvest()
						if pf_v and num_items(I_CAR) >= pf_v:
							return (k, POLY)
					else:
						e = get_entity_type()
						if e:
							if e != E_GRASS:
								if not wc or wc == e or e == ce:
									if wc and wc == e:
										wt[idx] = None
									rc = req[idx]
									if rc >= 0 and not wt[rc]:
										wt[rc] = reqc[idx]
									move(mv)
									continue
							harvest()
							if pf_v and num_items(I_CAR) >= pf_v:
								return (k, POLY)
					req[idx] = -1
					if wc:
						wt[idx] = None
						c = wc
					else:
						c = cs[pr]
					if c == E_TREE:
						if plant(E_TREE):
							PEND_W += y_tree
							if get_water() < WM_LO and num_items(I_WAT) >= 1:
								use_item(I_WAT)
							if tr_q:
								for _rr in r_t:
									_cmp = get_companion()
									if not _cmp:
										break
									cc, (cx, cy) = _cmp
									ci = cx + cy * n
									if in_dom[ci]:
										wci = wt[ci]
										if not wci or wci == cc:
											wt[ci] = cc
											req[idx] = ci
											reqc[idx] = cc
											break
									elif cc == cs[par[ci]]:
										break
									if _rr:
										harvest()
										plant(E_TREE)
					elif c == E_CAR:
						if get_ground_type() != G_SOIL:
							till()
						if plant(E_CAR):
							PEND_C += y_car
							if cw_ok and get_water() < WM_LO and num_items(I_WAT) >= 1:
								use_item(I_WAT)
							_cmp = get_companion()
							if _cmp:
								cc, (cx, cy) = _cmp
								ci = cx + cy * n
								if in_dom[ci]:
									wci = wt[ci]
									if not wci or wci == cc:
										if cc != E_TREE or tr_ok or not par[ci]:
											wt[ci] = cc
											req[idx] = ci
											reqc[idx] = cc
					elif c == E_GRASS:
						if get_ground_type() == G_SOIL:
							if co_g:
								till()
							else:
								plant(E_GRASS)
						if gr_q:
							for _rr in r_g:
								_cmp = get_companion()
								if not _cmp:
									break
								cc, (cx, cy) = _cmp
								ci = cx + cy * n
								if in_dom[ci]:
									wci = wt[ci]
									if not wci or wci == cc:
										if cc != E_TREE or tr_ok or not par[ci]:
											wt[ci] = cc
											req[idx] = ci
											reqc[idx] = cc
											break
								elif cc == cs[par[ci]]:
									break
								if _rr:
									plant(E_GRASS)
					else:
						if plant(c):
							PEND_W += y_bush
					move(mv)
		else:
			_wc_c = 0.25
			if g0 == I_WOOD:
				_wc_c = 0.15
			if segs2 and ce == E_TREE and co == E_CAR:
				for m0, m1 in segs2[k]:
					if can_harvest():
						harvest()
						_go = True
					else:
						e = get_entity_type()
						_go = not e or e == E_GRASS
					if _go and plant(E_TREE):
						PEND_W += y_tree
						wt2 = get_water()
						if wt2 < 0.3:
							if num_items(I_WAT) >= 4 or (wt2 < WT_LO and num_items(I_WAT) >= 1):
								use_item(I_WAT)
					move(m0)
					if can_harvest():
						harvest()
						if chk1 and num_items(g0) >= v0:
							return (k, POLY)
						_go = True
					else:
						e = get_entity_type()
						_go = not e or e == E_GRASS
					if _go:
						if get_ground_type() != G_SOIL:
							till()
						if plant(E_CAR):
							PEND_C += y_car
							wt2 = get_water()
							if wt2 < _wc_c:
								if num_items(I_WAT) >= 4 or (wt2 < WT_LO and num_items(I_WAT) >= 1):
									use_item(I_WAT)
					move(m1)
			elif segs2 and ce == E_CAR and co == E_GRASS:
				for m0, m1 in segs2[k]:
					if can_harvest():
						harvest()
						if chk1 and num_items(g0) >= v0:
							return (k, POLY)
						_go = True
					else:
						e = get_entity_type()
						_go = not e or e == E_GRASS
					if _go:
						if get_ground_type() != G_SOIL:
							till()
						if plant(E_CAR):
							PEND_C += y_car
							wt2 = get_water()
							if wt2 < _wc_c:
								if num_items(I_WAT) >= 4 or (wt2 < WT_LO and num_items(I_WAT) >= 1):
									use_item(I_WAT)
					move(m0)
					e = get_entity_type()
					if e == E_GRASS:
						if can_harvest():
							harvest()
					elif e:
						if can_harvest():
							harvest()
							if chk1 and num_items(g0) >= v0:
								return (k, POLY)
							if get_ground_type() == G_SOIL:
								till()
					elif get_ground_type() == G_SOIL:
						till()
					move(m1)
			else:
				if segs2:
					_seg = []
					for m0, m1 in segs2[k]:
						_seg.append((0, m0, 0))
						_seg.append((0, m1, 1))
				else:
					_seg = segs[k]
				for idx, mv, pr in _seg:
					c = cs[pr]
					e = get_entity_type()
					if e == E_GRASS:
						if c == E_GRASS:
							if can_harvest():
								harvest()
							move(mv)
							continue
						if can_harvest():
							harvest()
					elif e:
						if not can_harvest():
							move(mv)
							continue
						harvest()
						if chk1 and num_items(g0) >= v0:
							return (k, POLY)
					if c == E_GRASS:
						if get_ground_type() == G_SOIL:
							till()
					else:
						if c == E_CAR and get_ground_type() != G_SOIL:
							till()
						if plant(c):
							if c == E_CAR:
								PEND_C += y_car
								_wc = _wc_c
							elif c == E_TREE:
								PEND_W += y_tree
								_wc = 0.3
							else:
								PEND_W += y_bush
								_wc = _wc_c
							wt2 = get_water()
							if wt2 < _wc:
								if num_items(I_WAT) >= 4 or (wt2 < WT_LO and num_items(I_WAT) >= 1):
									use_item(I_WAT)
					move(mv)
		k = (k + 1) % m
		j += 1
		if not lp and k == 0:
			return (k, POLY)





def need_vars():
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
	global FL4_15
	global FL4_25
	global FL5_15
	global FL5_25
	global HAS_H
	global HAS_W
	global HAS_C
	global H_CUT
	global W_CUT
	cur, look = NEED[0], NEED[1]
	NV0 = 0
	if I_HAY in cur:
		NV0 = cur[I_HAY]
	NV1 = 0
	if I_HAY in look:
		NV1 = look[I_HAY]
	NV2 = 0
	if I_WOOD in cur:
		NV2 = cur[I_WOOD]
	NV3 = 0
	if I_WOOD in look:
		NV3 = look[I_WOOD]
	NV4 = 0
	if I_WS in cur:
		NV4 = cur[I_WS]
	NV5 = 0
	if I_WS in look:
		NV5 = look[I_WS]
	NV6 = 0
	if I_CAR in cur:
		NV6 = cur[I_CAR]
	NV7 = 0
	if I_CAR in look:
		NV7 = look[I_CAR]
	c = get_cost(E_CAR)
	FL0 = num_unlocked(U_PLANT) > 0
	FL1 = NV4 > 0 or NV5 > 0
	FL2 = num_unlocked(U_TREES) > 0
	FL3 = num_unlocked(U_CAR) > 0
	FL4 = c[I_WOOD]
	FL5 = c[I_HAY]
	FL4_40 = FL4 * 40
	FL5_40 = FL5 * 40
	FL4_15 = FL4 * 15
	FL4_25 = FL4 * 25
	FL5_15 = FL5 * 15
	FL5_25 = FL5 * 25
	HAS_H = NV0 > 0 or NV1 > 0
	HAS_W = NV2 > 0 or NV3 > 0
	HAS_C = NV6 > 0 or NV7 > 0
	H_CUT = 0
	if NV0 >= 15000:
		H_CUT = NV0 - 2000
	W_CUT = 0
	if NV2 >= 100000:
		W_CUT = NV2 - 26000
	elif NV2 >= 50000:
		if NV3 == NV2:
			if drones() <= 2:
				W_CUT = NV2 - 28000
			else:
				W_CUT = NV2 - 8000
	elif 10000 <= NV2 < 20000 and NV1 >= 15000:
		W_CUT = NV2 - 8000


def choose3():
	be = E_GRASS
	bo = be
	if POLY:
		return (be, bo)
	bs = 0
	if HAS_H:
		hay = num_items(I_HAY)
		if NV0 > hay:
			bs = 11 - hay / NV0
		if NV1 > hay:
			bs += (NV1 - hay) / NV1
	elif HAS_C:
		hay = num_items(I_HAY)
	so = bs
	s = 0
	if HAS_W:
		wood = num_items(I_WOOD)
		hv = wood + PEND_W
		if NV2 > hv:
			s = 11 - hv / NV2
		if NV3 > hv:
			s += (NV3 - hv) / NV3
	elif HAS_C:
		wood = num_items(I_WOOD)
	if FL1:
		hv = num_items(I_WS)
		s2 = 0
		if NV4 > hv:
			s2 = 11 - hv / NV4
		if NV5 > hv:
			s2 += (NV5 - hv) / NV5
		if s2 > s:
			s = s2
	if s > bs:
		bs = s
		if FL2:
			be = E_TREE
		else:
			so = s
			be = E_BUSH
			bo = be
	if HAS_C:
		if wood >= FL4:
			if hay >= FL5:
				chv = num_items(I_CAR) + PEND_C
				s = 0
				if NV6 > chv:
					s = 11 - chv / NV6
				if NV7 > chv:
					s += (NV7 - chv) / NV7
				if s > bs:
					be = E_CAR
				if s > so:
					bo = E_CAR
	return (be, bo)
YC_T = 0
YC_B = 0
YC_C = 0


def mz_serve_1d(goal, per, cost, g0):
	global MZ_CUR
	n = MZ_N
	nn = n * n
	dd = DD
	dirs = DIRS
	bk = BACK
	pd = MZ_PD
	dp = MZ_DP
	adj = MZ_ADJ
	prb = MZ_PROBE
	rdirs = RDIRS
	lim = g0 + 300 * per
	cur = MZ_CUR
	solves = 0
	need_s = (goal - num_items(I_GOLD) + per - 1) // per
	m36 = []
	for _i in range(nn):
		m36.append(-1)
	rr_cnt = 0
	lms = []
	has_lms = False
	pt = pd
	while True:
		t = measure()
		if t == None:
			MZ_CUR = cur
			if num_items(I_GOLD) >= goal:
				return 0
			return 1
		tx, ty = t
		c = tx + ty * n
		new_us = None
		a = cur
		b = c
		da = dp[a]
		db = dp[b]
		do_prb = False
		if solves < 44:
			if solves >= 6:
				if solves % 2 == 0:
					do_prb = True
		if not has_lms:
			if not do_prb:
				down = []
				while da > db:
					a, _rm, _fm = pt[a]
					move(_rm)
					da -= 1
				while db > da:
					b, _rm, _fm = pt[b]
					down.append(_fm)
					db -= 1
				while a != b:
					a, _rm, _fm = pt[a]
					move(_rm)
					b, _rm, _fm = pt[b]
					down.append(_fm)
				for _d in down[::-1]:
					move(_d)
				cur = c
				solves += 1
				if solves >= need_s:
					if get_entity_type() == E_TR:
						harvest()
					return 0
				if not use_item(I_WS, cost):
					g = num_items(I_GOLD)
					if (g >= lim or num_items(I_WS) < cost) and can_harvest() and get_entity_type() == E_TR:
						harvest()
						if num_items(I_GOLD) > g:
							MZ_CUR = cur
							return 2
				continue
		if do_prb:
			best_d = 999
			best_lm = None
			if has_lms:
				for d2, pt2 in lms:
					dv = d2[cur] + d2[c]
					if dv < best_d:
						best_d = dv
						best_lm = (d2, pt2)
			use_g0 = False
			if abs(da - db) < best_d:
				up = []
				down = []
				while da > db:
					a, _rm, _fm = pt[a]
					up.append((_rm, a))
					da -= 1
				while db > da:
					_bp = b
					b, _rm, _fm = pt[b]
					down.append((_fm, _bp))
					db -= 1
				while a != b:
					a, _rm, _fm = pt[a]
					up.append((_rm, a))
					_bp = b
					b, _rm, _fm = pt[b]
					down.append((_fm, _bp))
				if len(up) + len(down) <= best_d:
					use_g0 = True
			if not use_g0:
				d2, pt2 = best_lm
				up = []
				down = []
				a = cur
				b = c
				da = d2[a]
				db = d2[b]
				while da > db:
					a, _rm, _fm = pt2[a]
					up.append((_rm, a))
					da -= 1
				while db > da:
					_bp = b
					b, _rm, _fm = pt2[b]
					down.append((_fm, _bp))
					db -= 1
				while a != b:
					a, _rm, _fm = pt2[a]
					up.append((_rm, a))
					_bp = b
					b, _rm, _fm = pt2[b]
					down.append((_fm, _bp))
			for _mv, cur in up + down[::-1]:
				move(_mv)
				pr = prb[cur]
				if pr:
					got = False
					for e in pr:
						if can_move(e[0]):
							if not got:
								got = True
								keep = []
								for e0 in pr:
									if e0 == e:
										break
									keep.append(e0)
							d2, rd2, y = e
							adj[cur].append((y, rd2, d2))
							adj[y].append((cur, d2, rd2))
							if new_us == None:
								new_us = [cur]
							else:
								new_us.append(cur)
							py_p = prb[y]
							if py_p:
								for j2 in range(len(py_p)):
									if py_p[j2][0] == rd2:
										py_p.pop(j2)
										break
								if not py_p:
									prb[y] = None
						elif got:
							keep.append(e)
					if got:
						if keep:
							prb[cur] = keep
						else:
							prb[cur] = None
			if new_us != None:
				for _nu in new_us:
					if rr_cnt < 8:
						rr_cnt += 1
						dp2 = m36[:]
						pt2 = m36[:]
						dp2[_nu] = 0
						pt2[_nu] = (_nu, North, North)
						q = [_nu]
						for x in q:
							d1 = dp2[x] + 1
							for y, _rm, _fm in adj[x]:
								if dp2[y] < 0:
									dp2[y] = d1
									pt2[y] = (x, _rm, _fm)
									q.append(y)
						lms.append((dp2, pt2))
						has_lms = True
		else:
			best_d = 999
			best_lm = None
			for d2, pt2 in lms:
				dv = d2[cur] + d2[c]
				if dv < best_d:
					best_d = dv
					best_lm = (d2, pt2)
			use_g0 = False
			if abs(da - db) < best_d:
				up = []
				down = []
				while da > db:
					a, _rm, _fm = pt[a]
					up.append(_rm)
					da -= 1
				while db > da:
					b, _rm, _fm = pt[b]
					down.append(_fm)
					db -= 1
				while a != b:
					a, _rm, _fm = pt[a]
					up.append(_rm)
					b, _rm, _fm = pt[b]
					down.append(_fm)
				if len(up) + len(down) <= best_d:
					use_g0 = True
			if use_g0:
				for _d in up:
					move(_d)
				for _d in down[::-1]:
					move(_d)
			else:
				d2, pt2 = best_lm
				down = []
				a = cur
				b = c
				da = d2[a]
				db = d2[b]
				while da > db:
					a, _rm, _fm = pt2[a]
					move(_rm)
					da -= 1
				while db > da:
					b, _rm, _fm = pt2[b]
					down.append(_fm)
					db -= 1
				while a != b:
					a, _rm, _fm = pt2[a]
					move(_rm)
					b, _rm, _fm = pt2[b]
					down.append(_fm)
				for _d in down[::-1]:
					move(_d)
			cur = c
		solves += 1
		if solves >= need_s:
			if get_entity_type() == E_TR:
				harvest()
			return 0
		if not use_item(I_WS, cost):
			g = num_items(I_GOLD)
			if (g >= lim or num_items(I_WS) < cost) and can_harvest() and get_entity_type() == E_TR:
				harvest()
				if num_items(I_GOLD) > g:
					MZ_CUR = cur
					return 2


def mz_try_cell(x, prb):
	if x in prb:
		pr = prb[x]
		if not pr:
			return False
	else:
		ax = MZ_ADJ[x]
		n = MZ_N
		n1 = n - 1
		px = x % n
		py = x // n
		pr = []
		if py < n1:
			if not (0 in ax):
				pr.append(North)
		if px < n1:
			if not (1 in ax):
				pr.append(East)
		if py > 0:
			if not (2 in ax):
				pr.append(South)
		if px > 0:
			if not (3 in ax):
				pr.append(West)
		if not pr:
			prb[x] = None
			return False
		prb[x] = pr
	got = False
	for d in pr:
		if can_move(d):
			if not got:
				got = True
				adj = MZ_ADJ
				ax = adj[x]
				keep = []
				for d0 in pr:
					if d0 == d:
						break
					keep.append(d0)
			if d == North:
				k = 0
				y = x + MZ_N
				b = 2
				bd = South
			elif d == East:
				k = 1
				y = x + 1
				b = 3
				bd = West
			elif d == South:
				k = 2
				y = x - MZ_N
				b = 0
				bd = North
			else:
				k = 3
				y = x - 1
				b = 1
				bd = East
			ax.append(k)
			if y in adj:
				adj[y].append(b)
				if y in prb:
					py = prb[y]
					if py:
						if bd in py:
							py.remove(bd)
						if not py:
							prb[y] = None
			else:
				adj[y] = [b]
				if not (y in MZ_DP):
					MZ_DP[y] = MZ_DP[x] + 1
					MZ_PD[y] = k
				if x in MZ_PATH:
					if len(MZ_PATH[x]) < MZ_RACE:
						MZ_PATH[y] = MZ_PATH[x] + [k]
		elif got:
			keep.append(d)
	if got:
		if keep:
			prb[x] = keep
		else:
			prb[x] = None
	return got

def mz_relax_bfs(wk, paths, race, own_t):
	global MZ_PATH
	global MZ_SC
	adj = MZ_ADJ
	dd = DD
	bk = BACK
	unlim = not MZ_FULL and MZ_N != 8
	q = []
	for x2 in wk:
		if x2 in paths:
			lx2 = len(paths[x2])
			for k in adj[x2]:
				y = x2 + dd[k]
				if not (y in paths):
					if unlim or lx2 < race:
						paths[y] = paths[x2] + [k]
						q.append(y)
				elif lx2 + 1 < len(paths[y]):
					paths[y] = paths[x2] + [k]
					q.append(y)
				elif len(paths[y]) + 1 < lx2:
					paths[x2] = paths[y] + [bk[k]]
					lx2 = len(paths[x2])
					q.append(x2)
	pref = None
	_mi = 0
	for x2 in q:
		if _mi % 2 == 0:
			t3 = measure()
			if t3 in own_t:
				pref = t3
				break
		_mi += 1
		px = paths[x2]
		L = len(px) + 1
		for k in adj[x2]:
			y = x2 + dd[k]
			if not (y in paths):
				if unlim or L <= race:
					paths[y] = px + [k]
					q.append(y)
			elif L < len(paths[y]):
				paths[y] = px + [k]
				q.append(y)
	MZ_PATH = paths
	MZ_SC = True
	return pref


def mz_walk_home(cur, home, own_t, skip_t):
	dd = DD
	dirs = DIRS
	rdirs = RDIRS
	pd_w = MZ_PD
	dp_w = MZ_DP
	a_w = cur
	b_w = home
	da_w = dp_w[a_w]
	db_w = dp_w[b_w]
	up_w = []
	dn_w = []
	while da_w > db_w:
		k_w = pd_w[a_w]
		up_w.append(k_w)
		a_w -= dd[k_w]
		da_w -= 1
	while db_w > da_w:
		k_w = pd_w[b_w]
		dn_w.append(k_w)
		b_w -= dd[k_w]
		db_w -= 1
	while a_w != b_w:
		k_w = pd_w[a_w]
		up_w.append(k_w)
		a_w -= dd[k_w]
		k_w = pd_w[b_w]
		dn_w.append(k_w)
		b_w -= dd[k_w]
	for k_w in up_w:
		move(rdirs[k_w])
		cur -= dd[k_w]
		t_w = measure()
		if t_w != skip_t:
			if t_w == None:
				return (cur, None)
			if t_w in own_t:
				return (cur, t_w)
	for k_w in dn_w[::-1]:
		move(dirs[k_w])
		cur += dd[k_w]
		t_w = measure()
		if t_w != skip_t:
			if t_w == None:
				return (cur, None)
			if t_w in own_t:
				return (cur, t_w)
	return (cur, None)


def mz_gprobe(cur, tx, ty, c, t, md, own_t, paths, goal_h, goal, lim, cost, is_m4, pend_wk):
	global MZ_SC
	n = MZ_N
	dd = DD
	dirs = DIRS
	rdirs = RDIRS
	bk = BACK
	adg = MZ_ADJ
	known = MZ_DP
	gx = cur
	gstk = []
	gok = False
	gab = False
	gat = None
	grem = md
	while grem > 0:
		dx = tx - gx % n
		dy = ty - gx // n
		gk = -1
		if abs(dx) >= abs(dy):
			if dx > 0 and can_move(East):
				gk = 1
			elif dx < 0 and can_move(West):
				gk = 3
			elif dy > 0 and can_move(North):
				gk = 0
			elif dy < 0 and can_move(South):
				gk = 2
		else:
			if dy > 0 and can_move(North):
				gk = 0
			elif dy < 0 and can_move(South):
				gk = 2
			elif dx > 0 and can_move(East):
				gk = 1
			elif dx < 0 and can_move(West):
				gk = 3
		if gk < 0:
			break
		if len(gstk) > 0:
			gt2 = measure()
			if gt2 != t:
				gab = True
				gat = gt2
				break
		move(dirs[gk])
		gy = gx + dd[gk]
		if gx in adg and not (gk in adg[gx]):
			adg[gx].append(gk)
			if gx in paths and (not (gy in paths) or len(paths[gx]) + 1 < len(paths[gy])):
				paths[gy] = paths[gx] + [gk]
			if gy in adg:
				adg[gy].append(bk[gk])
			else:
				_bgk = bk[gk]
				_agy = [_bgk]
				adg[gy] = _agy
				if not (gy in known):
					known[gy] = known[gx] + 1
					MZ_PD[gy] = gk
				if gy in paths and len(paths[gy]) < MZ_RACE:
					_pgy = paths[gy]
					_lgy1 = len(_pgy) + 1
					for _pk2 in (0, 1, 2, 3):
						if _pk2 != _bgk and can_move(dirs[_pk2]):
							_gz = gy + dd[_pk2]
							_agy.append(_pk2)
							if _gz in adg:
								if not (bk[_pk2] in adg[_gz]):
									adg[_gz].append(bk[_pk2])
							else:
								adg[_gz] = [bk[_pk2]]
								if not (_gz in known):
									known[_gz] = known[gy] + 1
									MZ_PD[_gz] = _pk2
							if not (_gz in paths) or _lgy1 < len(paths[_gz]):
								paths[_gz] = _pgy + [_pk2]
					pend_wk.append(gy)
			pend_wk.append(gx)
			MZ_SC = True
		gx = gy
		gstk.append(gk)
		grem -= 1
		if gx == c:
			gok = True
			break
	if gok:
		if num_items(I_GOLD) >= goal_h:
			if can_harvest() and get_entity_type() == E_TR:
				harvest()
			if num_items(I_GOLD) >= goal:
				return (c, None, 0)
		if use_item(I_WS, cost):
			nt2 = measure()
			while nt2 == t:
				nt2 = measure()
			if nt2 in own_t:
				return (c, nt2, 10)
		else:
			g2 = num_items(I_GOLD)
			if (g2 >= lim or num_items(I_WS) < cost) and can_harvest() and get_entity_type() == E_TR:
				harvest()
				if num_items(I_GOLD) > g2:
					return (c, None, 2)
		_rc = 10
	elif len(gstk) > 0:
		if gab and gat in own_t:
			return (gx, gat, 11)
		_rc = 11
	else:
		return (gx, None, -1)
	_gpr = MZ_PROBE
	for gk in gstk[::-1]:
		gt2 = measure()
		if gt2 == None:
			break
		if gt2 in own_t:
			return (gx, gt2, _rc)
		if gx in adg:
			if gx in _gpr:
				_pr0 = _gpr[gx]
				if _pr0:
					for _d0 in _pr0:
						if can_move(_d0):
							mz_try_cell(gx, _gpr)
							pend_wk.append(gx)
							MZ_SC = True
							break
			elif mz_try_cell(gx, _gpr):
				pend_wk.append(gx)
				MZ_SC = True
		move(rdirs[gk])
		gx -= dd[gk]
	if _rc == 10 or gab:
		return (gx, None, _rc)
	return (gx, None, -1)


def mz_serve3(goal, per, cost, g0, park):
	# 0: done, 1: the maze's uses are spent, 2: I harvested the spent maze, 3: megafarm split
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
	if t == None or not (t in own_t):
		if cur != home:
			cur, pref_t = mz_walk_home(cur, home, own_t, None)
	last_t = None
	last = -1
	seen = 0
	adopt = -1
	w2g_tried = -1
	pend_wk = []
	lp_q = None
	lp_i = 0
	lp_p = None
	lp_race = race
	is_m2 = n == 8
	is_m4 = n == 16
	goal_h = goal - per
	_pno = None
	_rbfs = race
	if is_m2:
		_rbfs = 7
	use_med = True
	chk_md = MZ_MD > 0
	buy_md = chk_md and MZ_BUY > 0 and MZ_ME == 0
	sp_chk = False
	if is_m2:
		lm8 = []
		lm8_pend = []
		lm_cap = 12
		lm_rot = 0
		lm_brk = 0
		lm_q = None
		sc_re = 0
		med_cnt = 0
		med_st = 0
		med_q = None
		med_best_v = home
		ap_p = {}
	else:
		if not chk_md and n == 12 and max_drones() == 8 and len(own) >= 24:
			sp_chk = True
			sp_t = get_time() + 0.5 + max(0, 60 - len(own)) * 0.02
		sc_re = 0
		med_cnt = 0
		med_st = 0
		if MZ_SC and n == 12 and len(own) >= 6:
			med_st = 1
		med_q = None
		med_best_v = home
		ap_p = {}
	while True:
		if chk_md:
			if buy_md:
				if num_items(I_GOLD) >= MZ_BUY:
					unlock(U_MF)
					log("MZ bought " + str(num_unlocked(U_MF)))
			if max_drones() > MZ_MD:
				MZ_CUR = cur
				return 3
		if pref_t:
			t = pref_t
			pref_t = None
		else:
			t = measure()
			if not t:
				MZ_CUR = cur
				if num_items(I_GOLD) >= goal:
					return 0
				return 1
		# ULTRA-FAST PATH: t is in my own territory!
		if t in own_t:
			c = own_t[t]
			_oab = False
			_oat = None
			if cur == home and c in paths:
				_pk = paths[c]
				if is_m2 or len(_pk) <= 11:
					for k in _pk:
						move(dirs[k])
					cur = c
				else:
					_x = cur
					_st0 = 0
					for k in _pk:
						if _st0 > 0 and _st0 % 3 == 0:
							_t2 = measure()
							if _t2 != t:
								_oab = True
								_oat = _t2
								break
						move(dirs[k])
						_x += dd[k]
						_st0 += 1
					cur = _x
			elif c in ap_p and cur in ap_p[c]:
				_ap = ap_p[c]
				_z = cur
				while _z != c:
					_kk = _ap[_z]
					move(rdirs[_kk])
					_z -= dd[_kk]
				cur = c
			elif cur in ap_p and c in ap_p[cur]:
				_ap = ap_p[cur]
				_st = []
				_z = c
				while _z != cur:
					_kk = _ap[_z]
					_st.append(_kk)
					_z -= dd[_kk]
				for _kk in _st[::-1]:
					move(dirs[_kk])
				cur = c
			elif MZ_VIA and cur in paths and c in paths:
				p = paths[cur]
				q = paths[c]
				lp = len(p)
				lq = len(q)
				j = 0
				m = lp
				if lq < m:
					m = lq
				while j < m and p[j] == q[j]:
					j += 1
				via_d = lp + lq - 2 * j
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
					d8 = best_lm[0]
					p8 = best_lm[1]
					a8 = cur
					b8 = c
					da8 = d8[a8]
					db8 = d8[b8]
					u8 = []
					dw8 = []
					while da8 > db8:
						k8 = p8[a8]
						u8.append(rdirs[k8])
						a8 -= dd[k8]
						da8 -= 1
					while db8 > da8:
						k8 = p8[b8]
						dw8.append(dirs[k8])
						b8 -= dd[k8]
						db8 -= 1
					while a8 != b8:
						k8 = p8[a8]
						u8.append(rdirs[k8])
						a8 -= dd[k8]
						k8 = p8[b8]
						dw8.append(dirs[k8])
						b8 -= dd[k8]
					for d_m in u8:
						move(d_m)
					for d_m in dw8[::-1]:
						move(d_m)
					cur = c
				else:
					if is_m2 or via_d <= 11:
						for _k in p[j:][::-1]:
							move(rdirs[_k])
						for _k in q[j:]:
							move(dirs[_k])
						cur = c
					else:
						_x = cur
						_st0 = 0
						for _k in p[j:][::-1]:
							if _st0 > 0 and _st0 % 3 == 0:
								_t2 = measure()
								if _t2 != t:
									_oab = True
									_oat = _t2
									break
							move(rdirs[_k])
							_x -= dd[_k]
							_st0 += 1
						if not _oab:
							for _k in q[j:]:
								if _st0 > 0 and _st0 % 3 == 0:
									_t2 = measure()
									if _t2 != t:
										_oab = True
										_oat = _t2
										break
								move(dirs[_k])
								_x += dd[_k]
								_st0 += 1
						cur = _x
			else:
				mz_walk(cur, c, 9999)
				cur = c
			if _oab:
				if _oat in own_t:
					pref_t = _oat
				elif cur in paths and cur != home:
					_x = cur
					for _kw in paths[cur][::-1]:
						_t2 = measure()
						if _t2 == None:
							break
						if _t2 in own_t:
							pref_t = _t2
							break
						move(rdirs[_kw])
						_x -= dd[_kw]
					cur = _x
				continue
			if num_items(I_GOLD) >= goal_h:
				if can_harvest() and get_entity_type() == E_TR:
					harvest()
				if num_items(I_GOLD) >= goal:
					return 0
				continue
			ok = use_item(I_WS, cost)
			if ok:
				_pno = None
				last = -1
				last_t = None
				if chk_md:
					if buy_md and num_items(I_GOLD) >= MZ_BUY:
						unlock(U_MF)
						MZ_CUR = cur
						return 3
					if max_drones() > MZ_MD:
						MZ_CUR = cur
						return 3
			else:
				g = num_items(I_GOLD)
				if (g >= lim or num_items(I_WS) < cost) and can_harvest() and get_entity_type() == E_TR:
					harvest()
					if num_items(I_GOLD) > g:
						MZ_CUR = cur
						return 2
			nt = -1
			if ok:
				nt = measure()
				while nt == t:
					nt = measure()
				if nt in own_t:
					_cg = False
					if c in prb:
						_pr = prb[c]
						if _pr:
							for _d in _pr:
								if can_move(_d):
									mz_try_cell(c, prb)
									_cg = True
									break
					elif mz_try_cell(c, prb):
						_cg = True
					if _cg:
						pend_wk.append(c)
						sc_re += 1
						if is_m2:
							lm_brk = 0
							lm8_pend.append(c)
						MZ_SC = True
					pref_t = nt
					continue
			if c in paths:
				p = paths[c]
				x = c
				got = False
				got_x = -1
				if x in prb:
					_pr = prb[x]
					if _pr:
						for _d in _pr:
							if can_move(_d):
								mz_try_cell(x, prb)
								got = True
								got_x = x
								break
				elif mz_try_cell(x, prb):
					got = True
					got_x = x
				wk = [x]
				brk = False
				for k in p[::-1]:
					move(rdirs[k])
					x -= dd[k]
					wk.append(x)
					t2 = measure()
					if t2 != nt:
						if t2 == None:
							brk = True
							break
						if t2 in own_t:
							brk = True
							pref_t = t2
							break
					if x in prb:
						_pr = prb[x]
						if _pr:
							for _d in _pr:
								if can_move(_d):
									mz_try_cell(x, prb)
									got = True
									got_x = x
									break
					elif mz_try_cell(x, prb):
						got = True
						got_x = x
				if got:
					sc_re += 1
					if is_m2 and got_x >= 0:
						lm8_pend.append(got_x)

					if brk or (measure() in own_t):
						for x2 in wk:
							pend_wk.append(x2)
						MZ_SC = True
					else:
						_pr = mz_relax_bfs(wk, paths, _rbfs, own_t)
						if _pr != None:
							for x2 in wk:
								pend_wk.append(x2)
							pref_t = _pr
				cur = x
			else:
				cur, _p = mz_walk_home(cur, home, own_t, nt)
				if _p != None:
					pref_t = _p
			continue
		# NON-OWN TREASURE PATH
		tx, ty = t
		c = tx + ty * n
		go_for = False
		adj_k = -1
		if c != last:
			last = c
			w2g_tried = -1
			_old_pno = _pno
			_pno = t
			last_t = t
			g_now = num_items(I_GOLD)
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
				if tx > 0 and can_move(East):
					adj_k = 1
			elif df == -1:
				if tx < n - 1 and can_move(West):
					adj_k = 3
			if adj_k >= 0:
				go_for = True
			else:
				if MZ_LAZY:
					adj = MZ_ADJ
					if lp_q == None:
						lp_race = _rbfs
						if not MZ_FULL and (not is_m2 or len(own) < MZ_PRX):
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
				if len(pend_wk) > 0:
					_pr = mz_relax_bfs(pend_wk, paths, _rbfs, own_t)
					if _pr != None:
						pref_t = _pr
						continue
					pend_wk = []
				go_for = cur == home and c in paths and len(paths[c]) <= race
				if not go_for and is_m2 and cur == home and _old_pno != None and c in paths:
					_lp = len(paths[c])
					if _lp <= 7 and _lp < abs(tx - _old_pno[0]) + abs(ty - _old_pno[1]):
						go_for = True
				if not go_for and cur == home and not MZ_FULL and not is_m2 and not (c in paths):
					_gmd = abs(tx - cur % n) + abs(ty - cur // n)
					if _gmd >= 2 and _gmd <= 4:
						w2g_tried = c
						cur, _gpt, _gr = mz_gprobe(cur, tx, ty, c, t, _gmd, own_t, paths, goal_h, goal, lim, cost, is_m4, pend_wk)
						if _gr == 0:
							return 0
						if _gr == 2:
							MZ_CUR = cur
							return 2
						if _gr >= 10:
							if _gr == 10:
								last = -1
								last_t = None
							pref_t = _gpt
							continue
				if not go_for:
					if is_m2:
						if lm_q != None or len(lm8_pend) > 0:
							adj8 = MZ_ADJ
							if lm_q == None:
								src8 = lm8_pend.pop()
								if src8 in adj8:
									lm_src = src8
									lm_d = {src8: 0}
									lm_p = {src8: -1}
									lm_q = [src8]
									lm_i = 0
									lm_rem = len(own)
									if src8 in own:
										lm_rem -= 1
							if lm_q != None:
								intr8 = False
								while lm_i < len(lm_q) and lm_rem > 0:
									_t8 = measure()
									if _t8 != t:
										if _t8 in own_t:
											pref_t = _t8
										intr8 = True
										break
									x8 = lm_q[lm_i]
									lm_i += 1
									dd8 = lm_d[x8] + 1
									for k8 in adj8[x8]:
										y8 = x8 + dd[k8]
										if not (y8 in lm_d):
											if y8 in adj8:
												lm_d[y8] = dd8
												lm_p[y8] = k8
												lm_q.append(y8)
												if y8 in own:
													lm_rem -= 1
								if not intr8:
									ap_p[lm_src] = lm_p
									if len(lm8) < lm_cap:
										lm8.append((lm_d, lm_p))
									else:
										lm8[lm_rot] = (lm_d, lm_p)
										lm_rot = (lm_rot + 1) % lm_cap
									lm_q = None
					if (not is_m2) or (lm_q == None and len(lm8_pend) == 0):
						if sp_chk:
							if num_drones() >= 8:
								sp_chk = False
							elif get_time() >= sp_t:
								MZ_CUR = cur
								return 4
						if cur == home:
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
										while med_qi < len(med_q):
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
												if not (_y in med_d):
													if _y in _ad:
														med_d[_y] = _dx
														med_par[_y] = _k
														med_q.append(_y)
														if _y in own:
															med_sm += _dx
															med_rem -= 1
															if med_rem == 0:
																break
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
									_mr = _rbfs
									if not MZ_FULL and (not is_m2 or len(own) < MZ_PRX):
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
											if not (_y in med_np):
												if _y in _ad:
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

					if (n == 12 or is_m4) and cur == home and not MZ_LAZY and len(pend_wk) == 0:
						_hg = False
						if home in prb:
							_pr0 = prb[home]
							if _pr0:
								for _d0 in _pr0:
									if can_move(_d0):
										mz_try_cell(home, prb)
										_hg = True
										break
						elif mz_try_cell(home, prb):
							_hg = True
						if _hg:
							sc_re += 1
							_pr = mz_relax_bfs([home], paths, race, own_t)
							if _pr != None:
								pend_wk.append(home)
								pref_t = _pr
								continue
		elif MZ_LOST > 0 and not (c in known) and ((c % n) * MZ_GX // n + ((c // n) * MZ_GY // n) * MZ_GX == MZ_ME or (is_m4 and seen >= MZ_UP + 3.5 and ((ty < n - 1 and (c + n) in known) or (ty > 0 and (c - n) in known) or (tx < n - 1 and (c + 1) in known) or (tx > 0 and (c - 1) in known)))):
			_lw = MZ_LOST
			if is_m4 and seen >= MZ_UP + 3.5:
				if (c % n) * MZ_GX // n + ((c // n) * MZ_GY // n) * MZ_GX == MZ_ME:
					_lw = 0.8
				else:
					_lw = 1.1
			deadline = seen + _lw
			lt_p = t
			if chk_md:
				if buy_md:
					while measure() == lt_p and get_time() < deadline and num_items(I_GOLD) < MZ_BUY:
						pass
					if num_items(I_GOLD) >= MZ_BUY:
						unlock(U_MF)
						MZ_CUR = cur
						return 3
				else:
					while measure() == lt_p and get_time() < deadline and max_drones() <= MZ_MD:
						pass
					if max_drones() > MZ_MD:
						MZ_CUR = cur
						return 3
			else:
				while measure() == lt_p and get_time() < deadline:
					pass
			if measure() == lt_p:
				_pre = None
				_used_w = False
				_bv = cur
				if is_m4:
					_bd = abs(cur % n - tx) + abs(cur // n - ty)
					for _kv in known:
						_kd = abs(_kv % n - tx) + abs(_kv // n - ty)
						if _kd < _bd:
							_bd = _kd
							_bv = _kv
							if _bd == 1:
								break
					if _bv != cur:
						if cur == home and _bv in paths:
							_pre = []
							for _pk in paths[_bv]:
								if measure() != lt_p:
									break
								move(dirs[_pk])
								_pre.append(_pk)
						else:
							mz_walk(cur, _bv, 9999)
							_used_w = True
				x = get_pos_x() + get_pos_y() * n
				p = mz_seek(c, True)
				if get_pos_x() + get_pos_y() * n == c:
					use_item(I_WS, cost)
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
						MZ_LAZY = True
						lp_q = None
						if use_med:
							sc_re += 1
				for _k in p[::-1]:
					move(rdirs[_k])
				if is_m4:
					if _pre != None:
						for _k in _pre[::-1]:
							move(rdirs[_k])
					elif _used_w:
						mz_walk(_bv, cur, 9999)
		elif c in known:
			deadline = seen + MZ_RESCUE
			is_early = (not MZ_FULL) and seen < MZ_UP + MZ_EARLY
			_is_w2 = False
			if not MZ_FULL and not is_m2 and cur == home and c in paths and w2g_tried != c:
				_lp2 = len(paths[c])
				if _lp2 <= race + 7:
					_wd0 = 0.18
					if is_m4:
						_wd0 = 0.16
					elif chk_md:
						_wd0 = 0.28
					_w2d = seen + _wd0 + 0.03 * (_lp2 - race)
					if _w2d < deadline:
						deadline = _w2d
						_is_w2 = True
			if MZ_FULL:
				deadline = seen + 5.0
			elif is_early:
				deadline = seen + MZ_RESCUE_E
			elif is_m4 and not _is_w2:
				if c in paths:
					_rd = len(paths[c])
				else:
					_rd = abs(cur % n - tx) + abs(cur // n - ty)
				if _rd > 12:
					_rd = 12
				deadline = seen + 0.55 + 0.04 * _rd
			lt_p = t
			if chk_md:
				if buy_md:
					if MZ_FULL and seen >= MZ_UP + 10.0:
						while measure() == lt_p and num_items(I_GOLD) < MZ_BUY:
							pass
					else:
						while measure() == lt_p and get_time() < deadline and num_items(I_GOLD) < MZ_BUY:
							pass
					if num_items(I_GOLD) >= MZ_BUY:
						unlock(U_MF)
						MZ_CUR = cur
						return 3
				else:
					if MZ_FULL and seen >= MZ_UP + 10.0:
						while measure() == lt_p and max_drones() <= MZ_MD:
							pass
					else:
						while measure() == lt_p and get_time() < deadline and max_drones() <= MZ_MD:
							pass
					if max_drones() > MZ_MD:
						MZ_CUR = cur
						return 3
			elif MZ_FULL and seen >= MZ_UP + 10.0:
				while measure() == lt_p:
					pass
			else:
				while measure() == lt_p and get_time() < deadline:
					pass
			go_for = measure() == lt_p
			if go_for and not _is_w2 and MZ_ADOPT > 0 and not is_early and (not is_m4 or seen >= MZ_UP + 7.5) and c in MZ_ADJ:
				adopt = c
		else:
			lt_p = t
			if is_m4 and cur == home and w2g_tried != c:
				_gmd2 = abs(tx - cur % n) + abs(ty - cur // n)
				if _gmd2 >= 2 and _gmd2 <= 6:
					_wd2 = seen + 0.12 + 0.02 * (_gmd2 - 2)
					while measure() == lt_p and get_time() < _wd2:
						pass
					if measure() == lt_p:
						w2g_tried = c
						cur, _gpt, _gr = mz_gprobe(cur, tx, ty, c, t, _gmd2, own_t, paths, goal_h, goal, lim, cost, is_m4, pend_wk)
						if _gr == 0:
							return 0
						if _gr == 2:
							MZ_CUR = cur
							return 2
						if _gr >= 10:
							if _gr == 10:
								last = -1
								last_t = None
							pref_t = _gpt
							continue
			if chk_md:
				if buy_md:
					while measure() == lt_p and num_items(I_GOLD) < MZ_BUY:
						pass
				else:
					while measure() == lt_p and max_drones() <= MZ_MD:
						pass
			else:
				while measure() == lt_p:
					pass
			continue
		if go_for:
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
				lp = len(p)
				lq = len(q)
				j = 0
				m = lp
				if lq < m:
					m = lq
				while j < m and p[j] == q[j]:
					j += 1
				x = cur
				step = 0
				for k in p[j:][::-1]:
					if step > 0:
						t2 = measure()
						if t2 != t:
							aborted = True
							abt_t = t2
							break
					move(rdirs[k])
					x -= dd[k]
					step += 1
				if not aborted:
					for k in q[j:]:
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
			else:
				mz_walk(cur, c, 9999)
				cur = c
			if aborted:
				if abt_t in own_t:
					pref_t = abt_t
				elif cur in paths and cur != home:
					p = paths[cur]
					x = cur
					got = False
					got = mz_try_cell(x, prb)
					wk = [x]
					for k in p[::-1]:
						t2 = measure()
						if t2 == None:
							break
						if t2 in own_t:
							pref_t = t2
							break
						move(rdirs[k])
						x -= dd[k]
						wk.append(x)
						if mz_try_cell(x, prb):
							got = True
					if got:
						if use_med:
							sc_re += 1
						for x2 in wk:
							pend_wk.append(x2)
						MZ_SC = True
					cur = x
				continue
			if num_items(I_GOLD) >= goal_h:
				if can_harvest() and get_entity_type() == E_TR:
					harvest()
				if num_items(I_GOLD) >= goal:
					return 0
				continue
			ok = use_item(I_WS, cost)
			if ok:
				_pno = None
				last = -1
				last_t = None
			if ok and adopt >= 0:
				mz_adopt(adopt)
				MZ_LAZY = True
				lp_q = None
				if use_med:
					sc_re += 1
				for ox_i in own:
					ot_k = (ox_i % n, ox_i // n)
					if not (ot_k in own_t):
						own_t[ot_k] = ox_i
				adopt = -1
			if not ok:
				g = num_items(I_GOLD)
				if (g >= lim or num_items(I_WS) < cost) and can_harvest() and get_entity_type() == E_TR:
					harvest()
					if num_items(I_GOLD) > g:
						MZ_CUR = cur
						return 2
			nt = -1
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
			elif c in paths:
				p = paths[c]
				x = c
				got = False
				got_x = -1
				if x in prb:
					_pr = prb[x]
					if _pr:
						for _d in _pr:
							if can_move(_d):
								mz_try_cell(x, prb)
								got = True
								got_x = x
								break
				elif mz_try_cell(x, prb):
					got = True
					got_x = x
				wk = [x]
				brk = False
				for k in p[::-1]:
					move(rdirs[k])
					x -= dd[k]
					wk.append(x)
					t2 = measure()
					if t2 != nt:
						if t2 == None:
							brk = True
							break
						if t2 in own_t:
							brk = True
							pref_t = t2
							break
					if x in prb:
						_pr = prb[x]
						if _pr:
							for _d in _pr:
								if can_move(_d):
									mz_try_cell(x, prb)
									got = True
									got_x = x
									break
					elif mz_try_cell(x, prb):
						got = True
						got_x = x
				if got:
					sc_re += 1
					if is_m2 and got_x >= 0:
						lm8_pend.append(got_x)

					if brk or (measure() in own_t):
						for x2 in wk:
							pend_wk.append(x2)
						MZ_SC = True
					else:
						_pr = mz_relax_bfs(wk, paths, _rbfs, own_t)
						if _pr != None:
							for x2 in wk:
								pend_wk.append(x2)
							pref_t = _pr
				cur = x
			else:
				mz_walk(cur, home, 9999)
				cur = home


def tg():
	e = get_entity_type()
	if e == E_GRASS:
		if can_harvest():
			harvest()
		return
	if e:
		if can_harvest():
			harvest()
		else:
			return
	if get_ground_type() == G_SOIL:
		till()


def tt():
	global PEND_W
	if can_harvest():
		harvest()
	else:
		e = get_entity_type()
		if e:
			if e != E_GRASS:
				return
			harvest()
	if plant(E_TREE):
		PEND_W += YC_T
		if get_water() < WT_LO:
			if num_items(I_WAT) >= 1:
				use_item(I_WAT)


def tb():
	global PEND_W
	if can_harvest():
		harvest()
	else:
		e = get_entity_type()
		if e:
			if e != E_GRASS:
				return
			harvest()
	if plant(E_BUSH):
		PEND_W += YC_B


def tc():
	global PEND_C
	if can_harvest():
		harvest()
	else:
		e = get_entity_type()
		if e:
			if e != E_GRASS:
				return
			harvest()
	if get_ground_type() != G_SOIL:
		till()
	if plant(E_CAR):
		PEND_C += YC_C


def c4_gt():
	tg()
	move(North)
	tt()
	move(North)
	tg()
	move(North)
	tt()

def c4_tg():
	tt()
	move(North)
	tg()
	move(North)
	tt()
	move(North)
	tg()

def c4_gb():
	tg()
	move(North)
	tb()
	move(North)
	tg()
	move(North)
	tb()

def c4_bg():
	tb()
	move(North)
	tg()
	move(North)
	tb()
	move(North)
	tg()

def c4_gc():
	tg()
	move(North)
	tc()
	move(North)
	tg()
	move(North)
	tc()

def c4_cg():
	tc()
	move(North)
	tg()
	move(North)
	tc()
	move(North)
	tg()

def c4_tc():
	tt()
	move(North)
	tc()
	move(North)
	tt()
	move(North)
	tc()

def c4_ct():
	tc()
	move(North)
	tt()
	move(North)
	tc()
	move(North)
	tt()

def c4_bc():
	tb()
	move(North)
	tc()
	move(North)
	tb()
	move(North)
	tc()

def c4_cb():
	tc()
	move(North)
	tb()
	move(North)
	tc()
	move(North)
	tb()

def c6_gt():
	tg()
	move(North)
	tt()
	move(North)
	tg()
	move(North)
	tt()
	move(North)
	tg()
	move(North)
	tt()

def c6_tg():
	tt()
	move(North)
	tg()
	move(North)
	tt()
	move(North)
	tg()
	move(North)
	tt()
	move(North)
	tg()

def c6_gc():
	tg()
	move(North)
	tc()
	move(North)
	tg()
	move(North)
	tc()
	move(North)
	tg()
	move(North)
	tc()

def c6_cg():
	tc()
	move(North)
	tg()
	move(North)
	tc()
	move(North)
	tg()
	move(North)
	tc()
	move(North)
	tg()

def c6_tc():
	tt()
	move(North)
	tc()
	move(North)
	tt()
	move(North)
	tc()
	move(North)
	tt()
	move(North)
	tc()

def c6_ct():
	tc()
	move(North)
	tt()
	move(North)
	tc()
	move(North)
	tt()
	move(North)
	tc()
	move(North)
	tt()

COL4 = {E_GRASS: {E_TREE: c4_gt, E_BUSH: c4_gb, E_CAR: c4_gc}, E_TREE: {E_GRASS: c4_tg, E_CAR: c4_tc}, E_BUSH: {E_GRASS: c4_bg, E_CAR: c4_bc}, E_CAR: {E_GRASS: c4_cg, E_TREE: c4_ct, E_BUSH: c4_cb}}
COL6 = {E_GRASS: {E_TREE: c6_gt, E_CAR: c6_gc}, E_TREE: {E_GRASS: c6_tg, E_CAR: c6_tc}, E_CAR: {E_GRASS: c6_cg, E_TREE: c6_ct}}
CI_4 = ((0, True), (1, False), (2, False), (3, False))
CI_6 = ((0, True), (1, False), (2, True), (3, False), (4, True), (5, False))


def mixed_round(need, pi=-1):
	global LPS
	_md = drones()
	if _md == 1:
		mixed_job(0, 1, need, (False, False, LPS, pi))
		LPS = None
	else:
		LPS = spawn_node(0, _md, _md, (mixed_job, need, (False, False, LPS, pi)))


# ---- polyculture farm ----------------------------------------------------------------------------
# Crops grow on the cells where (x + y) is even, servants on the odd cells. A crop's companion
# wish is claimed when it is planted: an odd cell in the drone's own columns that nobody else has
# claimed for another type. A wish that cannot be claimed is rerolled (cut and replant). Servant
# cells are made into the wished type when the drone passes them, which is always before the crop
# is cut again. Free servant cells stay grass and give hay.





def mz_splitq():
	pass
def mz_kidq():
	pass
def mz_park():
	# park at the middle of my cells (the deepest cell over half of them), ways from there
	global MZ_PARK
	global MZ_PATH
	n = MZ_N
	pd = MZ_PD
	dp = MZ_DP
	own = MZ_OWN
	root = MZ_ROOT
	cn = MZ_CNT
	if cn != None and root in cn and cn[root] == len(own):
		half = len(own) // 2
		pb = root
		pdp = dp[root]
		for x in own:
			if cn[x] > half:
				dx = dp[x]
				if dx > pdp:
					pdp = dx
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
					y = x - DD[k]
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





# ---- weird substance before cactus ------------------------------------------------------------
# Trees on one checkerboard colour, grass on the other. Plus shapes centred where (x + 2y) % 5 == 0
# tile the field, so one weird substance per centre turns every plant weird once a pass; a weird
# plant gives half its yield as weird substance. Fertilizer starts it off (it only marks its own
# cell).

def wsub_job(i, d, goal, b):
	n = get_world_size()
	if d == 1:
		if num_items(I_WS) >= goal:
			return 0
		par = (get_pos_x() + get_pos_y()) % 2 == 0
		nm1 = n - 1
		for _c in range(n):
			for k in range(n):
				if par:
					e = get_entity_type()
					if e != E_TREE or can_harvest():
						if e == E_TREE:
							if num_items(I_WS) >= 1:
								use_item(I_WS)
							elif num_items(I_FRT) >= 1:
								use_item(I_FRT)
						if e:
							harvest()
							if num_items(I_WS) >= goal:
								return 0
						if get_water() < 0.1 and num_items(I_WAT) >= 1:
							use_item(I_WAT)
						plant(E_TREE)
				else:
					if can_harvest():
						harvest()
						if num_items(I_WS) >= goal:
							return 0
					if get_ground_type() == G_SOIL:
						till()
				if k < nm1:
					move(North)
					par = not par
			move(East)
			par = not par
		if par:
			while True:
				for _p in (0, 1, 2):
					if can_harvest():
						if num_items(I_WS) >= 1:
							use_item(I_WS)
						elif num_items(I_FRT) >= 1:
							use_item(I_FRT)
						harvest()
						if num_items(I_WS) >= goal:
							return 0
						if get_water() < 0.1 and num_items(I_WAT) >= 1:
							use_item(I_WAT)
						plant(E_TREE)
					move(North)
					if can_harvest():
						harvest()
						if num_items(I_WS) >= goal:
							return 0
					if _p < 2:
						move(North)
				move(East)
		while True:
			for _p in (0, 1, 2):
				if can_harvest():
					harvest()
					if num_items(I_WS) >= goal:
						return 0
				move(North)
				if can_harvest():
					if num_items(I_WS) >= 1:
						use_item(I_WS)
					elif num_items(I_FRT) >= 1:
						use_item(I_FRT)
					harvest()
					if num_items(I_WS) >= goal:
						return 0
					if get_water() < 0.1 and num_items(I_WAT) >= 1:
						use_item(I_WAT)
					plant(E_TREE)
				if _p < 2:
					move(North)
			move(East)
	cols = list(my_cols(i, d))
	sx = get_pos_x()
	if sx in cols:
		ci = sx - cols[0]
		cols = cols[ci:] + cols[:ci]
	elif min((cols[-1] - sx) % n, (sx - cols[-1]) % n) < min((cols[0] - sx) % n, (sx - cols[0]) % n):
		cols = range(cols[-1], cols[0] - 1, -1)
	lap = 0
	while num_items(I_WS) < goal:
		for x in cols:
			if num_items(I_WS) >= goal:
				return 0
			if get_pos_x() != x:
				go_n(x, get_pos_y(), n)
			for k in range(n):
				ws = num_items(I_WS)
				if ws >= goal:
					return 0
				e = get_entity_type()
				repl = False
				if e and can_harvest() and (e == E_TREE or ws + 16 >= goal):
					if num_items(I_WS) >= 1:
						use_item(I_WS)
					elif num_items(I_FRT) >= 1:
						use_item(I_FRT)
					harvest()
					if num_items(I_WS) >= goal:
						return 0
					repl = lap and (x + get_pos_y()) % 2 == 0
				elif (e == E_CAR or e == E_GRASS) and can_harvest():
					harvest()
					repl = lap and (x + get_pos_y()) % 2 == 0
				elif lap and (x + get_pos_y()) % 2 == 0 and e != E_TREE:
					if e != None:
						harvest()
					repl = True
				if repl:
					while get_water() < 0.75 and num_items(I_WAT) >= 1:
						use_item(I_WAT)
					plant(E_TREE)
				if k + 1 < n:
					move(North)
		lap += 1
	return 0


def weird_round(goal):
	all_drones_v(wsub_job, goal, 0)


# ---- power -------------------------------------------------------------------------------------







def power_round():
	n = width() * get_world_size()
	if max_drones() == 1:
		if n >= 12:
			if n >= 36 and num_items(Items.Carrot) < n:
				carrots_for(n)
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
	power_round2(n)

SUN_STRIP = False

SUN_WRES = 0
# the last power round (nothing else needs water after it): water by petal count, see sun_water
# the snake's neighbour tables are built during a power round's wait for its flowers
SUN_DINO = True
# the cut drones' schedule counts actions at their exact length (-3.4 s ± 0.9 on 64 seeds against
# 1.04, faster on 44 of 64; 0.96 and 1.02 both slower)
SUN_MARGIN = 1.03
SUN_SLACK = 0
SUN_BLK = 16
# a sunflower's petals are drawn anew at every planting: in the last power round (carrots to
# spare) one planted with fewer than SUN_MINP is cut at once (not grown: nothing lost but its
# seed) and planted again, so the round has fewer petal levels and fewer passes of its drones.
# Earlier rounds do not: the extra plantings cost them what the passes save.
# carrots a round leaves alone when it plants again


def sun_dist(x0, y0, x1, y1, w, n):
	dx = (x1 - x0) % w
	if dx > w - dx:
		dx = w - dx
	dy = (y1 - y0) % n
	if dy > n - dy:
		dy = n - dy
	return dx + dy


def sun_plant2(i, d, wet, b):
	# plant my columns, water them when stock allows, then plan my cuts level by level from the
	# main drone's end cell (where every cut drone is spawned)
	n = get_world_size()
	w = width()
	by = []
	for v in range(16):
		by.append([])
	ready = 0
	gm = 8.1
	if num_unlocked(Unlocks.Mazes) >= 4:
		gm = 8.4
	# my cells: whole columns, or with more drones than columns a stretch of the whole field's
	# snake path (up column 0, down column 1, ...)
	N = w * n
	lo = i * N // d
	hi = (i + 1) * N // d
	if d <= w:
		cs = my_cols(i, d)
		lo = cs[0] * n
		hi = lo + len(cs) * n
	if b > 0 and hi > lo + b:
		# a part round: only the first b cells
		hi = lo + b
	cl = []
	if SUN_BLK > 0 and d >= SUN_BLK and w == n:
		# square-ish blocks: my level-by-level cuts stay close together
		gy = 1
		while (gy + 1) * (gy + 1) <= d:
			gy += 1
		while d % gy != 0:
			gy -= 1
		gx = d // gy
		bx = i % gx
		bj = i // gx
		x0 = bx * w // gx
		x1 = (bx + 1) * w // gx
		y0 = bj * n // gy
		y1 = (bj + 1) * n // gy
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
	else:
		if d <= w:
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
			if b > 0 and len(cl) > b:
				cl = cl[:b]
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
	if ci > 0:
		go_n(cl[0][0], cl[0][1], n)
		px_c, py_c = cl[0]
	for x, y in cl:
		if x != px_c:
			if x == px_c + 1:
				move(East)
			elif x == px_c - 1:
				move(West)
			else:
				go_n(x, y, n)
				px_c = x
				py_c = y
		if y != py_c:
			if y == py_c + 1 or (py_c == n - 1 and y == 0):
				move(North)
			elif y == py_c - 1 or (py_c == 0 and y == n - 1):
				move(South)
			else:
				go_n(x, y, n)
		px_c = x
		py_c = y
		ci -= 1
		_e = get_entity_type()
		if _e != E_SUN:
			if _e:
				harvest()
			if get_ground_type() != G_SOIL:
				till()
			plant(E_SUN)
		m = measure()
		w_cur = get_water()
		if wet[0] == 2:
			if m != None and ci < 17 and m >= 11 and w_cur < 0.2 and num_items(I_WAT) >= 1:
				use_item(I_WAT, 1)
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
				if k >= 1 and num_items(I_WAT) >= k + wet[2]:
					use_item(I_WAT, k)
					w_cur = get_water()
		t = get_time() + gm / (1 + 4.0 * w_cur)
		if t > ready:
			ready = t
		if m != None:
			by[m].append((x, y, t))
	# the main drone's end cell, where every cut drone is spawned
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
		# drone 0's block ends where its snake ends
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
	dxt = []
	for _q in range(w):
		dxt.append(min(_q, w - _q))
	dyt = []
	for _q in range(n):
		dyt.append(min(_q, n - _q))
	plan = []
	cur_est = get_time() + 0.1
	for v in range(15, 6, -1):
		left = by[v]
		route = []
		walk = 0
		work = 0
		rend = 0
		while left:
			bj = 0
			bd = 999
			bf = 999999999
			for j in range(len(left)):
				lx, ly, _lt = left[j]
				dd = dxt[lx - cx] + dyt[ly - cy]
				arr = cur_est + dd * act_pm
				if _lt > arr:
					arr = _lt
				if arr < bf - 0.001 or (arr < bf + 0.001 and dd < bd):
					bf = arr
					bd = dd
					bj = j
			cur_est = bf + act_pm
			lx, ly, lt = left.pop(bj)
			if not route:
				walk = bd
				rend = lt + act_pm
			else:
				work += bd
				rend = rend + (bd + 1) * act_pm
				if lt + act_pm > rend:
					rend = lt + act_pm
			work += 1
			route.append((lx, ly))
			cx = lx
			cy = ly
		plan.append((route, walk, work, rend))
	return (plan, ready)


def sun_cut2(i, d, a):
	n = get_world_size()
	plans = a[0]
	T = a[1]
	plan = plans[i]
	mz = a[3]
	P = a[4]
	t0_b = a[5]
	br_b = a[6]
	pw_off = 0.0
	for li in range(a[2]):
		route = plan[li][0]
		until = T[li]
		pw_t = P[li]
		first_r = True
		for cx, cy in route:
			go_n(cx, cy, n)
			if first_r:
				first_r = False
				if li > 0:
					_pt = pw_t - pw_off + t0_b * br_b
					_tn = get_time()
					while _tn < until and num_items(I_PWR) + _tn * br_b < _pt:
						_tn = get_time()
					if d >= 4 and _tn >= until:
						_pe = num_items(I_PWR) + (_tn - t0_b) * br_b
						if _pe < pw_t:
							pw_off = pw_t - _pe
				else:
					while get_time() < until:
						pass
			if mz == None:
				while not can_harvest():
					pass
				harvest()
			else:
				# the maze may already be up if this flower was slow: never harvest a hedge
				e = get_entity_type()
				while e == E_SUN and not can_harvest():
					e = get_entity_type()
				if e == E_SUN:
					harvest()
	if mz != None:
		if d <= 4:
			return mz_sun_exp(mz[0][i], mz[1], mz[2], mz[3], mz[4], mz[5])
		mz_life(mz[0][i], mz[1], mz[2], mz[3], mz[4], mz[5])
	return None


def power_round2(n):
	d = drones()
	if width() > 1:
		d = min(max_drones(), width() * get_world_size())
	b = 0
	nf = n
	if SUN_TARGET > 0 and SUN_PART:
		# plant only what the target needs: 8 power a cut, the drones' own use meanwhile, and the
		# last 9 flowers (cut once fewer than 10 are left) give almost nothing
		k = (SUN_TARGET - num_items(Items.Power) + d * SUN_PDR) // (8 * LVL_M[num_unlocked(Unlocks.Sunflowers)]) + 12
		b = k // d + 1
		nf = min(n, b * d)
	w_av = num_items(Items.Water)
	w_r = SUN_WRES
	if w_av <= 32 and d == 2:
		wet = [2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	else:
		av = w_av - w_r
		if av < 0:
			av = 0
		if get_world_size() == 8 and d == 4:
			g_t = 2.4
		elif get_world_size() == 12 and d == 4 and num_unlocked(Unlocks.Cactus) >= 2:
			g_t = 3.0
		elif get_world_size() == 12 and d == 4 and av >= 35:
			g_t = 1.62
		elif av >= nf * 0.8:
			g_t = 1.62
		elif av >= nf * 0.45:
			g_t = 2.15
			if get_world_size() >= 16 and num_unlocked(Unlocks.Cactus) < 3:
				if av < 190:
					g_t = 2.75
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
		# the snake's neighbour tables, built by every drone while the sunflowers grow
		dino_setup()
	d = len(res)
	spd_r = 400 * 1.5 ** num_unlocked(Unlocks.Speed)
	act0_b = 200 / spd_r
	act = act0_b
	if num_items(Items.Power) > 0:
		act = act / 2
	act = act * SUN_MARGIN
	plans = []
	ready = 0
	cnt = [0, 0, 0, 0, 0, 0, 0, 0, 0]
	tot = 0
	for r in res:
		_pl = r[0]
		plans.append(_pl)
		if r[1] > ready:
			ready = r[1]
		for li in range(9):
			_lc = len(_pl[li][0])
			cnt[li] += _lc
			tot += _lc
	L = 9
	if SUN_TARGET > 0:
		gain = num_items(Items.Power) - d * 0.5 * (ready - get_time() + 3)
		per = 8 * LVL_M[num_unlocked(Unlocks.Sunflowers)]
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
	if SUN_MZ != None and d == len(SUN_MZ[2]) and (d == MZ_GXS * MZ_GXS or d == 4):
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
		if d == 4:
			gx = 2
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
	if d >= 16 and SUN_TARGET > 0:
		est = 0.3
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
			c0, c1, c2, c3 = plans[i][li]
			if c0:
				some = True
				ti = ts[i] + c1 * act
				if ti < tv:
					ti = tv
				ti = ti + c2 * act
				if c3 > ti:
					ti = c3
				ts[i] = ti
				if ti > f:
					f = ti
		if some:
			T.append(f + slack_t)
		else:
			T.append(tv)
	mz = None
	if mz_asg != None:
		start_at = 0
		act0 = act0_b / 2
		for i in range(d):
			x = st[mz_asg[i]]
			_sw = MZ_SUNW
			if d == 4:
				_sw = 2
			t = ts[i] + act0 * (sun_dist(mz_last[i][0], mz_last[i][1], x % n2, x // n2, w, n2) + _sw)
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
	P = [0]
	t0_b = get_time()
	p0_pw = num_items(Items.Power)
	br_b = d * spd_r / 3000.0
	cum_c = 0
	per_pw = 8 * LVL_M[num_unlocked(Unlocks.Sunflowers)]
	for li in range(L):
		cum_c += cnt[li]
		P.append(p0_pw + cum_c * per_pw - 2.0)
	if mz != None and d <= 4:
		a_sc = (plans, T, L, mz, P, t0_b, br_b)
		hs_sc = []
		for _si in range(1, d):
			_h = spawn_drone(sun_cut2, _si, d, a_sc)
			if _h != None:
				hs_sc.append((_h, False))
		_r0 = sun_cut2(0, d, a_sc)
		mz_after_exp_live(_r0, hs_sc, mz[1], mz[2], d, mz[5])
	else:
		fan(sun_cut2, 0, d, d, (plans, T, L, mz, P, t0_b, br_b))





SUN_TARGET = 0
SUN_PART = True
SUN_PDR = 4
PW_LATE = 100
PW_MARGIN = 0.70


def power_mini():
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
			if e == E_SUN:
				m = measure()
				bk[m].append((cx, cy, 0))
				cnt += 1
			else:
				if e:
					harvest()
				if num_items(I_CAR) >= 1:
					if get_ground_type() != G_SOIL:
						till()
					if plant(E_SUN):
						m = measure()
						cnt += 1
						wv = get_water()
						if m >= 12 and cnt >= nw - 14 and wv < 0.25 and num_items(I_WAT) >= 5:
							use_item(I_WAT)
							wv += 0.25
						bk[m].append((cx, cy, get_time() + 7.0 / (1 + 4 * wv)))
				else:
					miss.append((cx, cy))
			if k < n - 1:
				move(North)
				cy = (cy + 1) % n
		move(East)
		cx = (cx + 1) % w
	if miss and cnt < nw:
		for mx, my in miss:
			if cnt >= nw or num_items(I_CAR) < 1:
				break
			go_n(mx, my, n)
			cx = mx
			cy = my
			if get_ground_type() != G_SOIL:
				till()
			if plant(E_SUN):
				m = measure()
				cnt += 1
				wv = get_water()
				bk[m].append((cx, cy, get_time() + 7.0 / (1 + 4 * wv)))
	dxt = []
	for _q in range(w):
		dxt.append(min(_q, w - _q))
	dyt = []
	for _q in range(n):
		dyt.append(min(_q, n - _q))
	m = 15
	while cnt >= PM_MIN:
		while not bk[m]:
			m -= 1
		b = bk[m]
		now = get_time()
		bi = 0
		bd = 999
		br = 999999999
		have_ripe = False
		for j in range(len(b)):
			qx, qy, r = b[j]
			if r <= now:
				dd = dxt[qx - cx] + dyt[qy - cy]
				if (not have_ripe) or dd < bd:
					have_ripe = True
					bd = dd
					bi = j
			elif not have_ripe:
				if r < br:
					br = r
					bi = j
		mx, my, _mr = b.pop(bi)
		go_n(mx, my, n)
		cx = mx
		cy = my
		if not can_harvest() and num_items(Items.Water) >= 1:
			use_item(Items.Water)
		while not can_harvest():
			pass
		harvest()
		cnt -= 1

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
	elif drones() == 4 and get_world_size() == 8:
		lim = 80
		global PK_PERS_C
		PK_PERS_C = 1.26
		if num_unlocked(Unlocks.Fertilizer) == 2 and num_unlocked(U_PK) >= 4:
			buy(Unlocks.Fertilizer)
	elif drones() == 4 and get_world_size() == 12:
		lim = 120
		global PK_PERS_C
		PK_PERS_C = 1.4
		if num_unlocked(Unlocks.Cactus) >= 2:
			lim = 100
	elif max_drones() >= 16:
		lim = 360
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
		if num_unlocked(Unlocks.Mazes) >= 5:
			if num_items(Items.Bone) > 0:
				SUN_TARGET = 1020
			else:
				SUN_TARGET = 1160
		power_round()
		SUN_TARGET = 0


# ---- pumpkins ----------------------------------------------------------------------------------
# Entry points: pumpkin_round() (one whole-field pumpkin, harvested), pumpkin_until(goal).
# Helpers shared with the cactus section: fan, snake, step_dir.

def fan(job, lo, hi, d, a):
	# job(i, d, a) on drones lo..hi-1: each drone hands the upper half of its range to a new drone,
	# so the last one starts after log2(d) spawns instead of d - 1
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




def step_dir(x0, y0, x1, y1):
	if x1 > x0:
		return East
	if x1 < x0:
		return West
	if y1 > y0:
		return North
	return South


# One pumpkin over the whole field. Every drone plants its columns, then walks over just the cells
# of its columns that have not grown yet, replanting the dead ones, and is done once all of them
# have grown (a grown pumpkin cannot die any more). Once column
# 0: measure() there equals measure(North), which wraps round to (0, 0), only once one pumpkin
# spans the whole height, so it harvests the moment the field has merged.
# Water: a cell below PK_WLO gets one water whenever there is any. Water stays in the soil (it
# loses about 1% a second), so it is spread thin over many cells rather than poured on a few.

PK_WLO = 0.2
PK_FA = 1
PK_FT = 2.0
PK_RES = 10000
PK_ALL = True
PK_PERS = True
PK_PERS_C = 1.4
PK_STC = 0




def pk_job(i, d, a):
	n = get_world_size()
	# Closed 2D Hamiltonian loops (cell L-1 is 1 step West from cell 0!) so FIFO revisits oldest cells first!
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
	pdir = []
	next_t = []
	all_t = []
	for t in range(L - 1):
		pdir.append(step_dir(px[t], py[t], px[t + 1], py[t + 1]))
		next_t.append(t + 1)
		all_t.append(t)
	all_t.append(L - 1)
	pdir_init = pdir + []
	if loop_mode == 1:
		pdir.append(step_dir(px[L - 1], py[L - 1], px[0], py[0]))
		next_t.append(0)
	else:
		next_t.append(-1)
	first = True
	while True:
		pk_pass(px, py, L, seed, i, n, a, pdir, first, next_t, pdir_init, all_t)
		first = False
		if a <= 1:
			return 0
		a -= 1
		if i == 0:
			go_n(0, 0, n)
			tw = get_time() + 2.5
			while not (can_harvest() and measure() == measure(South)):
				if num_items(I_CAR) < seed:
					if get_time() > tw:
						if get_entity_type() == E_PK:
							harvest()
						return 0
			harvest()
		else:
			if get_pos_x() != px[0] or get_pos_y() != py[0]:
				go_n(px[0], py[0], n)
			tw = get_time() + 2.5
			while get_entity_type() == E_PK:
				if num_items(I_CAR) < seed:
					if get_time() > tw:
						return 0


def pk_pass(px, py, L, seed, i, n, a, pdir, first, next_t, pdir_init, all_t):
	p0 = num_items(I_PK)
	Lm1 = L - 1
	wwg = 1
	if n == 12 and num_unlocked(U_MF) >= 4 and num_unlocked(U_EXP) == 6:
		wwg = 125
	if first:
		todo = []
		for t in range(L):
			e = get_entity_type()
			if e != E_PK:
				if e == E_DP:
					if not plant(E_PK):
						return 0
				else:
					if e:
						harvest()
					if num_items(I_CAR) < seed:
						return 0
					if get_ground_type() != G_SOIL:
						till()
					plant(E_PK)
				if get_water() < PK_WLO:
					if num_items(I_WAT) >= wwg:
						use_item(I_WAT)
				todo.append(t)
			elif not can_harvest():
				todo.append(t)
			if t < Lm1:
				move(pdir[t])
	else:
		for d_m in pdir_init:
			if not plant(E_PK):
				return 0
			if get_water() < PK_WLO:
				if num_items(I_WAT) >= wwg:
					use_item(I_WAT)
			move(d_m)
		if not plant(E_PK):
			return 0
		if get_water() < PK_WLO:
			if num_items(I_WAT) >= wwg:
				use_item(I_WAT)
		todo = all_t + []
	at = Lm1
	gx = GO_X[n]
	gy = GO_Y[n]
	t0 = get_time()
	fa = 2
	allow_f = True
	_fr = num_items(I_FRT)
	_r = a
	if _r < 1:
		_r = 1
	if n < 8:
		ft = 2.0
	elif n == 8 and L == 16:
		ft = 2.2
	elif n == 12 and L > 16:
		ft = 3.0
	elif n == 12 and L <= 16:
		ft = 3.2 - min(1.1, max(0, _fr - 18) / (_r * 4.0))
	elif n >= 16:
		if a <= 1:
			ft = 1.4
		else:
			ft = 3.6 - min(1.0, _fr / (a * 5.0))
	else:
		ft = 1.8
	tf = t0 + ft
	w_lt16 = n < 16
	w_hi = 4
	if not w_lt16:
		w_hi = 12
	w_cap = 40
	if wwg == 125:
		w_cap = 999999
	a_pos = a > 0
	while todo:
		nt = []
		lt = len(todo)
		alone = lt == 1
		fert = False
		if allow_f:
			if lt <= fa:
				if get_time() >= tf:
					fert = True
		if not alone and not fert:
			chk_w = lt <= 6
			for t in todo:
				if t == next_t[at]:
					move(pdir[at])
				else:
					dx = px[t] - px[at]
					if dx:
						for _d in gx[dx]:
							move(_d)
					dy = py[t] - py[at]
					if dy:
						for _d in gy[dy]:
							move(_d)
				at = t
				if can_harvest():
					continue
				e = get_entity_type()
				if e == E_PK:
					if chk_w:
						if get_water() < 0.25:
							if num_items(I_WAT) >= wwg:
								use_item(I_WAT)
					nt.append(t)
				else:
					if e != E_DP:
						if not e:
							if a_pos:
								if num_items(I_PK) > p0:
									continue
						else:
							harvest()
						if get_ground_type() != G_SOIL:
							till()
					if not plant(E_PK):
						return 0
					_w = get_water()
					if _w < 0.5:
						_s = num_items(I_WAT)
						if _s >= wwg:
							if _s >= w_hi:
								if _s < w_cap:
									if _w < 0.25:
										use_item(I_WAT, 2)
									else:
										use_item(I_WAT)
								else:
									if _w < 0.25:
										use_item(I_WAT, 3)
									else:
										use_item(I_WAT, 2)
							elif w_lt16 or _w < 0.25:
								use_item(I_WAT)
					nt.append(t)
		else:
			for t in todo:
				if t == next_t[at]:
					move(pdir[at])
				else:
					dx = px[t] - px[at]
					if dx:
						for _d in gx[dx]:
							move(_d)
					dy = py[t] - py[at]
					if dy:
						for _d in gy[dy]:
							move(_d)
				at = t
				while True:
					if can_harvest():
						break
					e = get_entity_type()
					if e == E_PK:
						if alone:
							if get_water() < 0.25:
								if num_items(I_WAT) >= wwg:
									use_item(I_WAT)
							if not fert:
								if allow_f:
									if get_time() >= tf:
										fert = True
							if fert:
								if num_items(I_FRT) >= 1:
									use_item(I_FRT)
						else:
							if fert:
								if num_items(I_FRT) >= 1:
									if get_water() < 0.25 and num_items(I_WAT) >= wwg:
										use_item(I_WAT)
									use_item(I_FRT)
									continue
							nt.append(t)
							break
					else:
						if e != E_DP:
							if not e:
								if a_pos:
									if num_items(I_PK) > p0:
										break
							else:
								harvest()
							if get_ground_type() != G_SOIL:
								till()
						if not plant(E_PK):
							return 0
						_w = get_water()
						if fert and num_items(I_FRT) >= 1:
							if _w < 0.25 and num_items(I_WAT) >= wwg:
								use_item(I_WAT)
						elif _w < 0.5:
							_s = num_items(I_WAT)
							if _s >= wwg:
								if _s >= w_hi:
									if _s < w_cap:
										if _w < 0.25:
											use_item(I_WAT, 2)
										else:
											use_item(I_WAT)
									else:
										if _w < 0.25:
											use_item(I_WAT, 3)
										else:
											use_item(I_WAT, 2)
								elif w_lt16 or _w < 0.25:
									use_item(I_WAT)
						if alone:
							if not fert:
								if allow_f:
									if get_time() >= tf:
										fert = True
							if fert:
								if num_items(I_FRT) >= 1:
									use_item(I_FRT)
						else:
							if fert:
								if num_items(I_FRT) >= 1:
									use_item(I_FRT)
									continue
							nt.append(t)
							break
		todo = nt
	return 0


def pumpkin_round(goal):
	# every drone returns once its columns have grown, so the field is one pumpkin by then
	_e0 = get_entity_type()
	if _e0 == E_HEDGE or _e0 == E_TR:
		harvest()
	d = drones()
	if PK_ALL and width() > 1:
		d = min(max_drones(), width() * get_world_size())
	n = get_world_size()
	r = 0
	if PK_PERS and d >= 2 and n >= 6:
		# several rounds with the same drones: drone 0 harvests once the field has merged and
		# the others replant as soon as their cells are cut
		per = n * n * 6 * lvl_mult(Unlocks.Pumpkins)
		pc = PK_PERS_C
		if n >= 16:
			pc = 0.92
		elif n == 8 and d == 4:
			pc = 1.26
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




# ---- cactus ------------------------------------------------------------------------------------
# Entry point: cactus_round(weird). weird=True makes the cactus weird as they are planted (each
# drone tracks its cactus' weird flags through its swaps, see bd_job).
# The field is not sorted whole. Cactus go on 2-wide antidiagonal bands (cells with x + y = s or
# s + 1) separated by an empty diagonal, the bands joined into one snake by a connector cell in
# each empty diagonal, at the field edge. A band cell's band neighbours all lie on the other
# diagonal of its band, so a cell on s is "pure low" (it only has to be no bigger than its
# neighbours) and one on s + 1 "pure high": swapping an out-of-order pair of pure cells moves both
# values the safe way and never breaks another pair, so each edge is fixed once, by one
# compare-and-swap. Only the connectors and the cells next to them are "mixed" (smaller and bigger
# neighbours both), a chain over five diagonals that is settled with a short work list. The harvest
# pops the whole snake: about 45% of the cells (97 on 12x12, 172 on 16x16) for 45% of a full
# field's yield, in a quarter of the time a full sort takes.
# Every drone takes a stretch of the snake: it walks there, plants it forwards fixing each cell
# against the ones before it, then walks back over the last part of the stretch fixing it while
# the cactus grow (the 1 s growth wait is otherwise idle). Where two stretches meet, the earlier
# drone fixes the shared edge once it has planted its last cell. BD_CUTS holds stretches and walk
# backs planned offline for the field sizes and drone counts the run uses (a cost model of
# travel, planting, fixes and connectors, fitted to the simulator, in bd_cuts); any other size cuts the snake
# evenly, away from the connectors, and fixes everything while planting.















def bd_cells_n():
	if get_world_size() == 12 and drones() == 4:
		return B3_CELLS_12
	# cactus in one round of the 3-wide band layout, for yield estimates (cells squared times the
	# cactus multiplier): the field less the empty diagonals, plus a connector in each and less
	# the cell left empty beside each connector that is not in a corner
	n = get_world_size()
	c = n * n
	q = 3
	while q <= 2 * n - 2:
		if q <= n - 1:
			c -= q
		else:
			c -= 2 * n - 2 - q
		if q != n - 1:
			c -= 1
		q += 4
	return c






# ---- m3 unified 3-wide cactus engine v22 (m3_v22_orig.py) ----
B3_E_CAC = Entities.Cactus
B3_CELLS_12 = 111
B3_LT_12 = -99.0
B3_LT_16 = -99.0

def b3_mk_fj(L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, EXT, pts, n):
	gx = GO_X[n]
	gy = GO_Y[n]
	m = len(pts)
	jl = []
	jm = []
	for a in range(m):
		ax, ay = pts[a]
		rl = []
		rm = []
		for b in range(m):
			bx, by = pts[b]
			mv = gx[bx - ax] + gy[by - ay]
			rl.append(len(mv))
			rm.append(mv)
		jl.append(rl)
		jm.append(rm)
	return (L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, jl, EXT, jm)

def b3_d12(i, cl0):
	if i == 0:
		fjs = (b3_mk_fj((6,2,3,4,8),(1,2,3,4,8),(South,West,South,South,South),(West,West,South,South,South),(2,1,1,1,1),(5,0,1,2,3),(5,0,1,2,7),(East,East,East,North,North),(East,East,East,North,East),(1,1,1,1,2),(True,False,False,False,True),((0,0),(-1,0),(-2,0),(-2,-1),(-2,-2)),12),b3_mk_fj((7,2,3,5,8,10),(1,2,3,4,9,8),(South,West,West,South,South,South),(West,West,West,West,West,West),(2,1,1,2,2,2),(6,0,1,2,3,3),(6,0,1,2,3,3),(East,East,East,East,East,North),(East,East,East,East,East,North),(1,1,1,1,1,1),(True,False,False,False,True,True),((0,0),(-1,0),(-2,0),(-3,0),(-4,0),(-3,-1)),12))
		wf = (11,10,((East,East,North,North),))
		wp = (1,11,((South,South,South),(North,North,North,North)))
		if cl0:
			return (None, None, None, fjs, 7, 10, wf, wp)
		return ((1,1,((South,South),(East,),(North,),(West,),(West,),(South,),(West,),(South,),(East,),(South,),(West,),(West,North),(North,),(West,),(West,),(West,),(West,West),(East,),(South,),(East,),(South,),(East,),(East,),(West,South))), ((8,9,True,False,True,True,()),(11,10,False,True,True,True,(East,East,East,North)),(9,8,True,True,True,True,(West,West,South,South)),(1,0,True,True,True,False,(East,East,East,East,North,North,North,North))), ((2,11,9,5),(10,11,11,6)), fjs, 7, 10, wf, wp)
	elif i == 1:
		fjs = (b3_mk_fj((7,0,1,2,3,3),(7,0,1,2,3,3),(West,West,West,West,South,West),(West,West,West,West,South,West),(1,1,1,1,1,1),(6,2,3,4,8,9),(1,2,3,5,9,10),(North,East,East,North,North,North),(East,East,East,East,East,East),(2,1,1,2,2,2),(True,False,False,False,True,True),((0,0),(1,0),(2,0),(3,0),(3,1),(4,0)),12),)
		wf = (6,0,())
		wp = (3,6,())
		if cl0:
			return (None, None, None, fjs, 9, 0, wf, wp)
		return ((7,3,((West,),(South,),(East,),(East,),(South,),(East,),(South,),(East,),(West,West),(West,),(West,),(West,West),(East,),(North,),(West,),(West,),(North,),(East,),(North,North),(East,South),(North,),(East,),(West,North),(West,),(West,),(North,),(East,),(West,West),(East,North))), ((4,5,True,True,True,True,()),(5,4,True,True,True,True,(East,South)),(6,3,True,True,True,True,(East,South)),(7,2,True,True,True,False,(East,South)),(3,2,True,True,True,True,(West,West,West,West)),(4,1,True,True,True,True,(East,South))), ((5,0,11,6),), fjs, 9, 0, wf, wp)
	elif i == 2:
		fjs = (b3_mk_fj((4,12,3,5,5,6,7,14),(4,3,4,5,5,6,7,14),(South,South,South,West,South,South,South,South),(South,West,West,West,South,South,South,South),(1,2,2,1,1,1,1,1),(8,10,9,2,0,4,5,6),(9,11,10,1,2,3,5,13),(North,North,North,North,North,North,North,North),(East,East,East,East,East,East,North,East),(2,2,2,2,2,2,1,2),(True,True,True,False,False,False,False,True),((0,0),(2,-2),(1,-1),(1,-2),(0,-1),(0,-2),(0,-3),(0,-4)),12),)
		wf = (1,4,((East,North,North,North),(East,North,North,North)))
		wp = (0,3,((East,East,East,South),(South,South,South,South)))
		if cl0:
			return (None, None, None, fjs, 0, 1, wf, wp)
		return ((0,1,((North,),(East,East),(East,North),(West,),(North,),(West,West),(South,),(East,),(North,),(North,),(West,),(North,),(East,North),(East,),(North,),(West,West),(East,),(North,),(East,North),(East,North),(South,),(East,),(South,South),(East,North),(West,),(West,))), ((4,9,True,True,True,True,()),(3,10,True,True,True,True,(West,North)),(1,8,True,True,True,True,(West,West,South,South)),(2,7,True,True,True,True,(East,South)),(3,6,True,True,True,True,(East,South))), ((0,5,15,8),), fjs, 0, 1, wf, wp)
	else:
		fjs = (b3_mk_fj((1,2,5,11,7,6,13,14),(9,2,4,12,3,7,14,11),(South,South,South,South,South,South,South,South),(West,South,West,West,West,West,West,West),(2,1,2,2,2,2,2,2),(8,0,1,10,2,2,5,4),(8,0,1,4,2,2,5,5),(North,North,North,North,East,North,North,North),(North,North,North,East,East,North,North,East),(1,1,1,2,1,1,1,2),(True,False,False,True,False,False,True,True),((0,0),(0,-1),(0,-2),(-2,-2),(-1,-2),(0,-3),(0,-4),(-1,-3)),12),)
		wf = (10,3,())
		wp = (11,4,())
		if cl0:
			return (None, None, None, fjs, 10, 3, wf, wp)
		return ((11,1,((West,North),(East,),(North,),(West,),(West,),(North,),(North,),(West,),(North,),(West,),(North,),(West,),(West,),(North,),(East,),(South,South),(East,South),(East,South),(East,East),(East,),(North,),(North,),(West,),(North,),(West,),(North,),(East,),(East,South))), ((10,7,True,True,True,True,()),(6,7,True,True,True,True,(West,West,West,West)),(7,6,True,True,True,True,(East,South)),(8,5,True,True,True,True,(East,South)),(5,8,True,True,True,True,(West,West,West,North,North,North))), ((11,6,15,8),), fjs, 10, 3, wf, wp)
def b3_r0_16(i):
	if i == 0:
		return ((14,10,((North,),(East,),(North,North),(North,),(North,),(West,South),(West,South),(West,),(South,),(East,),(East,),(West,South))), ((13,12,True,True,True,True,()),(12,13,True,False,True,True,(West,North)),(14,11,True,True,True,True,(East,East,South,South)),(15,14,False,True,True,True,(East,North,North,North))), None)
	elif i == 1:
		return ((4,1,((East,),(West,South),(West,West),(West,),(West,),(East,North),(East,North,North),(East,),(West,South),(East,),(East,),(West,South))), ((3,2,True,True,True,True,()),(2,3,True,True,False,True,(West,North)),(4,1,True,True,True,True,(East,East,South,South)),(1,0,True,True,True,False,(West,West,West,South)),(12,1,True,True,True,True,(West,West,West,West,West,North))), None)
	elif i == 2:
		return ((1,9,((West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,))), ((5,4,True,True,True,True,()),(4,5,True,True,True,True,(West,North)),(3,6,True,True,True,True,(West,North)),(2,7,True,True,True,True,(West,North)),(1,8,True,True,True,True,(West,North))), None)
	elif i == 3:
		return ((2,11,((East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South))), ((6,7,True,True,True,True,()),(5,8,True,True,True,True,(West,North)),(4,9,True,True,True,True,(West,North)),(3,10,True,True,True,True,(West,North)),(2,11,True,True,False,True,(West,North))), None)
	elif i == 4:
		return ((11,1,((North,East),(West,),(West,),(North,East),(West,),(West,),(North,East),(West,),(West,),(North,East),(West,),(West,),(North,East),(West,))), ((7,6,True,True,True,True,()),(8,5,True,True,True,True,(East,South)),(9,4,True,True,True,True,(East,South)),(10,3,True,True,True,True,(East,South)),(11,2,True,True,True,True,(East,South))), None)
	elif i == 5:
		return ((4,13,((East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South))), ((8,9,True,True,True,True,()),(7,10,True,True,True,True,(West,North)),(6,11,True,True,True,True,(West,North)),(5,12,True,True,True,True,(West,North)),(4,13,True,False,True,True,(West,North))), None)
	elif i == 6:
		return ((13,3,((North,East),(West,West),(East,),(North,),(West,West),(East,),(North,),(West,West),(East,),(North,),(West,West),(East,),(North,),(West,))), ((9,8,True,True,True,True,()),(10,7,True,True,True,True,(East,South)),(11,6,True,True,True,True,(East,South)),(12,5,True,True,True,True,(East,South)),(13,4,True,True,True,True,(East,South))), None)
	elif i == 7:
		return ((9,13,((West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,),(East,),(West,South),(East,))), ((13,8,False,True,True,True,()),(12,9,True,True,True,True,(West,North)),(11,10,True,True,True,True,(West,North)),(10,11,True,True,True,True,(West,North)),(9,12,True,True,True,True,(West,North))), None)
	elif i == 8:
		return ((8,13,((West,),(East,North),(West,),(West,),(East,North),(North,North,North),(West,),(East,North),(West,),(West,),(East,North))), ((6,3,True,True,True,True,()),(7,2,True,True,True,False,(East,South)),(7,14,True,True,True,True,(South,South,South,South)),(8,13,True,True,True,True,(East,South))), None)
	elif i == 9:
		return ((0,6,((South,),(East,),(South,),(East,),(West,West),(South,),(South,),(South,))), (), (0,1,11,6))
	elif i == 10:
		return ((10,0,((West,),(North,),(West,),(North,),(South,South),(West,),(West,),(West,))), (), (5,0,11,6))
	elif i == 11:
		return ((0,14,((South,),(East,),(South,),(East,),(West,West),(South,),(South,),(South,))), (), (0,9,11,6))
	elif i == 12:
		return ((14,3,((East,),(South,),(West,),(East,South),(South,),(West,),(West,),(West,North),(East,),(West,South))), ((14,3,True,True,True,True,()),), (15,2,9,5))
	elif i == 13:
		return ((1,15,((East,),(South,),(East,),(South,),(North,North),(East,),(East,),(East,))), (), (6,15,11,6))
	elif i == 14:
		return ((15,5,((North,),(West,),(North,),(West,),(East,East),(North,),(North,),(North,))), (), (15,10,11,6))
	else:
		return ((9,15,((East,),(South,),(East,),(South,),(North,North),(East,),(East,),(East,))), (), (14,15,11,6))

def b3_wc_16(i):
	if i == 0:
		return ((13, 12), (15, 13))
	elif i == 1:
		return ((3, 2), (2, 0))
	elif i == 2:
		return ((1, 8), (3, 6), (4, 4))
	elif i == 3:
		return ((3, 10), (5, 8))
	elif i == 4:
		return ((7, 6), (9, 4), (10, 2))
	elif i == 5:
		return ((5, 12), (7, 10))
	elif i == 6:
		return ((9, 8), (11, 6), (12, 4))
	elif i == 7:
		return ((9, 12), (11, 10), (12, 8))
	elif i == 8:
		return ((6, 3), (7, 14))
	elif i == 9:
		return ((0, 1), (0, 4), (2, 4), (1, 5))
	elif i == 10:
		return ((5, 0), (8, 0), (8, 2), (9, 1))
	elif i == 11:
		return ((0, 12), (0, 10), (2, 12), (1, 13))
	elif i == 12:
		return ((12, 1), (14, 3), (14, 0), (15, 1))
	elif i == 13:
		return ((2, 15), (3, 13), (5, 15))
	elif i == 14:
		return ((14, 7), (15, 10), (15, 5))
	else:
		return ((10, 15), (14, 15), (11, 13))

def b3_fj16(t):
	if t == 0:
		return b3_mk_fj((7,0,1,2,3,3),(7,0,1,2,3,3),(South,South,South,South,West,South),(South,South,South,South,West,South),(1,1,1,1,1,1),(1,2,3,5,8,10),(6,2,3,4,9,8),(North,North,North,North,North,North),(East,North,North,East,East,East),(2,1,1,2,2,2),None,((0,0),(0,1),(0,2),(0,3),(1,3),(0,4)),16)
	elif t == 1:
		return b3_mk_fj((7,0,1,2,3,3),(7,0,1,2,3,3),(West,West,West,West,South,West),(West,West,West,West,South,West),(1,1,1,1,1,1),(6,2,3,4,8,9),(1,2,3,5,9,10),(North,East,East,North,North,North),(East,East,East,East,East,East),(2,1,1,2,2,2),None,((0,0),(1,0),(2,0),(3,0),(3,1),(4,0)),16)
	elif t == 2:
		return b3_mk_fj((1,2,3,4,8),(6,2,3,4,8),(South,South,West,West,West),(West,South,West,West,West),(2,1,1,1,1),(5,0,1,2,7),(5,0,1,2,3),(North,North,North,East,North),(North,North,North,East,East),(1,1,1,1,2),None,((0,0),(0,-1),(0,-2),(-1,-2),(-2,-2)),16)
	elif t == 3:
		return b3_mk_fj((7,2,3,5,8,10),(1,2,3,4,9,8),(South,West,West,South,South,South),(West,West,West,West,West,West),(2,1,1,2,2,2),(6,0,1,2,3,3),(6,0,1,2,3,3),(East,East,East,East,East,North),(East,East,East,East,East,North),(1,1,1,1,1,1),None,((0,0),(-1,0),(-2,0),(-3,0),(-4,0),(-3,-1)),16)
	else:
		return b3_mk_fj((1,2,3,4,8,9),(7,2,3,5,9,10),(South,South,South,South,South,South),(West,South,South,West,West,West),(2,1,1,2,2,2),(6,0,1,2,3,3),(6,0,1,2,3,3),(North,North,North,North,North,East),(North,North,North,North,North,East),(1,1,1,1,1,1),None,((0,0),(0,-1),(0,-2),(0,-3),(0,-4),(-1,-3)),16)
def b3_pk(cnt, gt, can_wat, is_r0, d_hi, d_lo, d_bk):
	e_cac = B3_E_CAC
	i_wat = I_WAT
	end_m = 0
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
				if need_w:
					w = get_water()
					if w < wm:
						wm = w
				swap(d_bk)
				plant(e_cac)
				if need_w:
					w = get_water()
					if w < wm:
						wm = w
				pd = False
				move(d_hi)
				plant(e_cac)
				if need_w:
					w = get_water()
					if wt > 0.0:
						if w < wt:
							if num_items(i_wat) >= 1:
								use_item(i_wat)
								w = get_water()
					if w < wm:
						wm = w
					t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				else:
					t = get_time() + 1.03
				if t > gt:
					gt = t
				if not last:
					move(d_lo)
				elif end_m == 1:
					move(d_hb)
				elif end_m == 2:
					move(d_lo)
				continue
			else:
				swap(d_bk)
				plant(e_cac)
				if need_w:
					w = get_water()
					if w < wm:
						wm = w
				v = measure()
				pd = False
		if last:
			hi_t = 5
			lo_t = 9
		elif cnt == 2:
			hi_t = 6
			lo_t = 3
		elif cnt == 3:
			hi_t = 6
			lo_t = 3
		else:
			hi_t = 6
			lo_t = 3
		if v >= hi_t:
			swap(d_hi)
			plant(e_cac)
			if need_w:
				w = get_water()
				if w < wm:
					wm = w
			move(d_lo)
			plant(e_cac)
			if need_w:
				w = get_water()
				if wt > 0.0:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			else:
				t = get_time() + 1.03
			if t > gt:
				gt = t
			if not last:
				move(d_hi)
			elif end_m == 1:
				move(d_bk)
			elif end_m == 2:
				move(d_hi)
		elif v <= lo_t:
			swap(d_lo)
			plant(e_cac)
			if need_w:
				w = get_water()
				if w < wm:
					wm = w
			move(d_hi)
			plant(e_cac)
			if need_w:
				w = get_water()
				if wt > 0.0:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			else:
				t = get_time() + 1.03
			if t > gt:
				gt = t
			if not last:
				move(d_lo)
			elif end_m == 1:
				move(d_hb)
			elif end_m == 2:
				move(d_lo)
		else:
			move(d_lo)
			plant(e_cac)
			if need_w:
				w = get_water()
				if wt > 0.0:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			else:
				t = get_time() + 1.03
			if t > gt:
				gt = t
			move(d_hi)
			pd = True
	return gt

def b3_pk_f5(d_hi, d_lo, d_bk, d_hb):
	e_cac = B3_E_CAC
	i_wat = I_WAT
	pd = False
	for _ in range(2):
		plant(e_cac)
		v = measure()
		if pd:
			if v <= 3:
				swap(d_lo)
				plant(e_cac)
				swap(d_bk)
				plant(e_cac)
				pd = False
				move(d_hi)
				plant(e_cac)
				move(d_lo)
				continue
			else:
				swap(d_bk)
				plant(e_cac)
				v = measure()
				pd = False
		if v >= 6:
			swap(d_hi)
			plant(e_cac)
			move(d_lo)
			plant(e_cac)
			move(d_hi)
		elif v <= 3:
			swap(d_lo)
			plant(e_cac)
			move(d_hi)
			plant(e_cac)
			move(d_lo)
		else:
			move(d_lo)
			plant(e_cac)
			move(d_hi)
			pd = True
	gt = get_time() + 1.02
	for s in range(3):
		wt = 0.0
		if s == 2:
			st = num_items(i_wat)
			if st >= 12:
				wt = 0.60
			elif st >= 3:
				wt = 0.25
		elif s == 1:
			if num_items(i_wat) >= 20:
				wt = 0.28
		plant(e_cac)
		w = get_water()
		if wt:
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
				w = get_water()
				if w < wm:
					wm = w
				swap(d_bk)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				pd = False
				move(d_hi)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				if s < 2:
					move(d_lo)
				else:
					move(d_hb)
				continue
			else:
				swap(d_bk)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				v = measure()
				pd = False
		if s < 2:
			if v >= 6:
				swap(d_hi)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_lo)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_hi)
			elif v <= 3:
				swap(d_lo)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_hi)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_lo)
			else:
				move(d_lo)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_hi)
				pd = True
		else:
			if v >= 5:
				swap(d_hi)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_lo)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_bk)
			else:
				swap(d_lo)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_hi)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_hb)
	return gt

def b3_pk_f3(gt, d_hi, d_lo, d_bk):
	e_cac = B3_E_CAC
	i_wat = I_WAT
	pd = False
	for s in range(3):
		wt = 0.0
		if s == 2:
			st = num_items(i_wat)
			if st >= 12:
				wt = 0.55
			elif st >= 3:
				wt = 0.25
		elif s == 1:
			if num_items(i_wat) >= 16:
				wt = 0.30
		plant(e_cac)
		w = get_water()
		if wt:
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
				w = get_water()
				if w < wm:
					wm = w
				swap(d_bk)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				pd = False
				move(d_hi)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_lo)
				continue
			else:
				swap(d_bk)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				v = measure()
				pd = False
		if s < 2:
			if v >= 6:
				swap(d_hi)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_lo)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_hi)
			elif v <= 3:
				swap(d_lo)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_hi)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_lo)
			else:
				move(d_lo)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_hi)
				pd = True
		else:
			if v >= 5:
				swap(d_hi)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_lo)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_hi)
			else:
				swap(d_lo)
				plant(e_cac)
				w = get_water()
				if w < wm:
					wm = w
				move(d_hi)
				plant(e_cac)
				w = get_water()
				if wt:
					if w < wt:
						if num_items(i_wat) >= 1:
							use_item(i_wat)
							w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				move(d_lo)
	return gt

def b3_pk_f2(gt, d_hi, d_lo, d_bk, d_hb):
	e_cac = B3_E_CAC
	i_wat = I_WAT
	pd = False
	wt = 0.0
	if num_items(i_wat) >= 3:
		wt = 0.35
	plant(e_cac)
	w = get_water()
	if wt:
		if w < wt:
			if num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
	wm = w
	v = measure()
	if v >= 6:
		swap(d_hi)
		plant(e_cac)
		w = get_water()
		if w < wm:
			wm = w
		move(d_lo)
		plant(e_cac)
		w = get_water()
		if wt:
			if w < wt:
				if num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
		if w < wm:
			wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		move(d_hi)
	elif v <= 3:
		swap(d_lo)
		plant(e_cac)
		w = get_water()
		if w < wm:
			wm = w
		move(d_hi)
		plant(e_cac)
		w = get_water()
		if wt:
			if w < wt:
				if num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
		if w < wm:
			wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		move(d_lo)
	else:
		move(d_lo)
		plant(e_cac)
		w = get_water()
		if wt:
			if w < wt:
				if num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
		if w < wm:
			wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		move(d_hi)
		pd = True
	wt = 0.0
	st = num_items(i_wat)
	if st >= 4:
		wt = 0.55
	elif st >= 3:
		wt = 0.25
	plant(e_cac)
	w = get_water()
	if wt:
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
			w = get_water()
			if w < wm:
				wm = w
			swap(d_bk)
			plant(e_cac)
			w = get_water()
			if w < wm:
				wm = w
			move(d_hi)
			plant(e_cac)
			w = get_water()
			if wt:
				if w < wt:
					if num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			move(d_hb)
			return gt
		else:
			swap(d_bk)
			plant(e_cac)
			w = get_water()
			if w < wm:
				wm = w
			v = measure()
	if v >= 5:
		swap(d_hi)
		plant(e_cac)
		w = get_water()
		if w < wm:
			wm = w
		move(d_lo)
		plant(e_cac)
		w = get_water()
		if wt:
			if w < wt:
				if num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
		if w < wm:
			wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		move(d_bk)
	else:
		swap(d_lo)
		plant(e_cac)
		w = get_water()
		if w < wm:
			wm = w
		move(d_hi)
		plant(e_cac)
		w = get_water()
		if wt:
			if w < wt:
				if num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
		if w < wm:
			wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		move(d_hb)
	return gt

def b3_fix_mid(f0, f1, f2, f3):
	while True:
		h = measure()
		if h == None:
			plant(B3_E_CAC)
			h = measure()
		while h == None or h > 9:
			h = measure()
		w = h
		if f2:
			w = measure(West)
			while w == None or w > 9:
				w = measure(West)
		s = h
		if f3:
			s = measure(South)
			while s == None or s > 9:
				s = measure(South)
		if w > s:
			if w > h:
				swap(West)
				continue
		elif s > h:
			swap(South)
			continue
		e = h
		if f0:
			e = measure(East)
			while e == None or e > 9:
				e = measure(East)
		nn = h
		if f1:
			nn = measure(North)
			while nn == None or nn > 9:
				nn = measure(North)
		if e < nn:
			if e < h:
				swap(East)
				continue
		elif nn < h:
			swap(North)
			continue
		break

def b3_fm2():
	h = measure()
	w = measure(West)
	while w == None:
		w = measure(West)
	s = measure(South)
	while s == None:
		s = measure(South)
	e = measure(East)
	while e == None:
		e = measure(East)
	nn = measure(North)
	while nn == None:
		nn = measure(North)
	while True:
		if w > s:
			if w > h:
				swap(West)
				t = h
				h = w
				w = t
		elif s > h:
			swap(South)
			t = h
			h = s
			s = t
		if e < nn:
			if e < h:
				swap(East)
				t = h
				h = e
				e = t
				continue
		elif nn < h:
			swap(North)
			t = h
			h = nn
			nn = t
			continue
		break

def b3_fm3():
	while True:
		h = measure()
		w = measure(West)
		while w == None:
			w = measure(West)
		s = measure(South)
		while s == None:
			s = measure(South)
		if w > s:
			if w > h:
				swap(West)
				continue
		elif s > h:
			swap(South)
			continue
		e = measure(East)
		while e == None:
			e = measure(East)
		nn = measure(North)
		while nn == None:
			nn = measure(North)
		if e < nn:
			if e < h:
				swap(East)
				continue
		elif nn < h:
			swap(North)
			continue
		break

def b3_fm_nw():
	while True:
		h = measure()
		s = measure(South)
		while s == None:
			s = measure(South)
		if s > h:
			swap(South)
			continue
		e = measure(East)
		while e == None:
			e = measure(East)
		nn = measure(North)
		while nn == None:
			nn = measure(North)
		if e < nn:
			if e < h:
				swap(East)
				continue
		elif nn < h:
			swap(North)
			continue
		break

def b3_fm_nn():
	while True:
		h = measure()
		w = measure(West)
		while w == None:
			w = measure(West)
		s = measure(South)
		while s == None:
			s = measure(South)
		if w > s:
			if w > h:
				swap(West)
				continue
		elif s > h:
			swap(South)
			continue
		e = measure(East)
		while e == None:
			e = measure(East)
		if e < h:
			swap(East)
			continue
		break

def b3_fm_ne():
	while True:
		h = measure()
		w = measure(West)
		while w == None:
			w = measure(West)
		s = measure(South)
		while s == None:
			s = measure(South)
		if w > s:
			if w > h:
				swap(West)
				continue
		elif s > h:
			swap(South)
			continue
		nn = measure(North)
		while nn == None:
			nn = measure(North)
		if nn < h:
			swap(North)
			continue
		break

def b3_fm_ns():
	while True:
		h = measure()
		w = measure(West)
		while w == None:
			w = measure(West)
		if w > h:
			swap(West)
			continue
		e = measure(East)
		while e == None:
			e = measure(East)
		nn = measure(North)
		while nn == None:
			nn = measure(North)
		if e < nn:
			if e < h:
				swap(East)
				continue
		elif nn < h:
			swap(North)
			continue
		break

def b3_cj_fix_r0(k, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl):
	nl = NL[k]
	jl0 = L0[k]
	dl0 = LD0[k]
	if nl > 1:
		jl1 = L1[k]
		dl1 = LD1[k]
	nu = NU[k]
	ju0 = U0[k]
	du0 = UD0[k]
	if nu > 1:
		ju1 = U1[k]
		du1 = UD1[k]
	while True:
		h = measure()
		if nl == 1:
			z0 = measure(dl0)
			while z0 == None or z0 > 9:
				z0 = measure(dl0)
			V[jl0] = z0
			if z0 > h:
				swap(dl0)
				V[jl0] = h
				h = z0
				if jl0 < m:
					wl[jl0] = True
				continue
		else:
			z0 = measure(dl0)
			while z0 == None or z0 > 9:
				z0 = measure(dl0)
			z1 = measure(dl1)
			while z1 == None or z1 > 9:
				z1 = measure(dl1)
			V[jl0] = z0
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
		if nu == 1:
			v0 = measure(du0)
			while v0 == None or v0 > 9:
				v0 = measure(du0)
			V[ju0] = v0
			if v0 < h:
				swap(du0)
				V[ju0] = h
				h = v0
				if ju0 < m:
					wl[ju0] = True
				continue
		else:
			v0 = measure(du0)
			while v0 == None or v0 > 9:
				v0 = measure(du0)
			v1 = measure(du1)
			while v1 == None or v1 > 9:
				v1 = measure(du1)
			V[ju0] = v0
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

def b3_cj_fix_fj(k, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl):
	nl = NL[k]
	jl0 = L0[k]
	dl0 = LD0[k]
	if nl > 1:
		jl1 = L1[k]
		dl1 = LD1[k]
	nu = NU[k]
	ju0 = U0[k]
	du0 = UD0[k]
	if nu > 1:
		ju1 = U1[k]
		du1 = UD1[k]
	h = measure()
	while True:
		if nl == 1:
			z0 = measure(dl0)
			while z0 == None:
				z0 = measure(dl0)
			V[jl0] = z0
			if z0 > h:
				swap(dl0)
				V[jl0] = h
				h = z0
				if jl0 < m:
					wl[jl0] = True
				continue
		else:
			z0 = measure(dl0)
			while z0 == None:
				z0 = measure(dl0)
			z1 = measure(dl1)
			while z1 == None:
				z1 = measure(dl1)
			V[jl0] = z0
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
		if nu == 1:
			v0 = measure(du0)
			while v0 == None:
				v0 = measure(du0)
			V[ju0] = v0
			if v0 < h:
				swap(du0)
				V[ju0] = h
				h = v0
				if ju0 < m:
					wl[ju0] = True
				continue
		else:
			v0 = measure(du0)
			while v0 == None:
				v0 = measure(du0)
			v1 = measure(du1)
			while v1 == None:
				v1 = measure(du1)
			V[ju0] = v0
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

def b3_cj_fix_hi(k, L0, LD0, U0, U1, UD0, UD1, m, V, wl):
	jl0 = L0[k]
	dl0 = LD0[k]
	ju0 = U0[k]
	du0 = UD0[k]
	ju1 = U1[k]
	du1 = UD1[k]
	h = measure()
	while True:
		z0 = measure(dl0)
		while z0 == None:
			z0 = measure(dl0)
		V[jl0] = z0
		if z0 > h:
			swap(dl0)
			V[jl0] = h
			h = z0
			if jl0 < m:
				wl[jl0] = True
			continue
		v0 = measure(du0)
		while v0 == None:
			v0 = measure(du0)
		v1 = measure(du1)
		while v1 == None:
			v1 = measure(du1)
		V[ju0] = v0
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

def b3_cj_fix_lo(k, L0, L1, LD0, LD1, U0, UD0, m, V, wl):
	jl0 = L0[k]
	dl0 = LD0[k]
	jl1 = L1[k]
	dl1 = LD1[k]
	ju0 = U0[k]
	du0 = UD0[k]
	h = measure()
	while True:
		z0 = measure(dl0)
		while z0 == None:
			z0 = measure(dl0)
		z1 = measure(dl1)
		while z1 == None:
			z1 = measure(dl1)
		V[jl0] = z0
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
		v0 = measure(du0)
		while v0 == None:
			v0 = measure(du0)
		V[ju0] = v0
		if v0 < h:
			swap(du0)
			V[ju0] = h
			h = v0
			if ju0 < m:
				wl[ju0] = True
			continue
		break
	V[k] = h

def b3_cj_sort_fj(jm, fj, n):
	r0x, r0y, nV, m = jm
	L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, _ext, JMOVD = fj
	V = []
	wl = []
	for _ in range(nV):
		V.append(-1)
	for _ in range(m):
		wl.append(False)
	go_n(r0x, r0y, n)
	b3_cj_fix_r0(0, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl)
	cur = 0
	for k in range(1, m):
		for md in JMOVD[cur][k]:
			move(md)
		cur = k
		b3_cj_fix_r0(k, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl)
	while True:
		best = -1
		bd = 999
		row_l = JLEN[cur]
		for k in range(m):
			if wl[k]:
				dd = row_l[k]
				if dd < bd:
					h = V[k]
					if V[L0[k]] > h:
						bd = dd
						best = k
					elif V[L1[k]] > h:
						bd = dd
						best = k
					elif V[U0[k]] < h:
						bd = dd
						best = k
					elif V[U1[k]] < h:
						bd = dd
						best = k
					else:
						wl[k] = False
		if best < 0:
			break
		wl[best] = False
		for md in JMOVD[cur][best]:
			move(md)
		cur = best
		b3_cj_fix_r0(best, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl)

def b3_job12(i, d, a):
	def b3_wl12(m, fj, V, wl, cur, use_ext):
		L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, EXT, JMOVD = fj
		wdir = -1
		while True:
			best = -1
			bd = 999
			row_l = JLEN[cur]
			for k in range(m):
				if wl[k]:
					h = V[k]
					if V[L0[k]] > h:
						bad = True
					elif V[L1[k]] > h:
						bad = True
					elif V[U0[k]] < h:
						bad = True
					elif V[U1[k]] < h:
						bad = True
					else:
						bad = False
					if bad:
						dd = row_l[k]
						if wdir == 1:
							if k < cur:
								dd += 20
						else:
							if k > cur:
								dd += 20
						if dd < bd:
							bd = dd
							best = k
					else:
						wl[k] = False
			if best < 0:
				break
			if best > cur:
				wdir = 1
			elif best < cur:
				wdir = -1
			wl[best] = False
			for md in JMOVD[cur][best]:
				move(md)
			cur = best
			if use_ext and EXT[best]:
				b3_cj_fix_fj(best, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl)
			else:
				lj0 = L0[best]
				dl0 = LD0[best]
				nl = NL[best]
				uj0 = U0[best]
				du0 = UD0[best]
				nu = NU[best]
				if nl > 1:
					lj1 = L1[best]
					dl1 = LD1[best]
				if nu > 1:
					uj1 = U1[best]
					du1 = UD1[best]
				h = V[best]
				while True:
					if nl == 1:
						z0 = V[lj0]
						if z0 > h:
							swap(dl0)
							V[lj0] = h
							h = z0
							if lj0 < m:
								wl[lj0] = True
							continue
					else:
						z0 = V[lj0]
						z1 = V[lj1]
						if z0 >= z1:
							if z0 > h:
								swap(dl0)
								V[lj0] = h
								h = z0
								if lj0 < m:
									wl[lj0] = True
								continue
						elif z1 > h:
							swap(dl1)
							V[lj1] = h
							h = z1
							if lj1 < m:
								wl[lj1] = True
							continue
					if nu == 1:
						v0 = V[uj0]
						if v0 < h:
							swap(du0)
							V[uj0] = h
							h = v0
							if uj0 < m:
								wl[uj0] = True
							continue
					else:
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
				V[best] = h

	n = 12
	wmodes, cl0, buy_m2 = a
	ac, mids, jmeta, fjs, sx, sy, wf, wp = b3_d12(i, cl0)
	R = len(wmodes)
	e_cac = B3_E_CAC
	g_soil = G_SOIL
	i_wat = I_WAT
	i_ws = I_WS
	i_cac = I_CAC
	w0 = num_items(i_ws)
	if i == 0:
		x0 = 1
		y0 = 0
	elif i == 1:
		x0 = 3
		y0 = 6
	elif i == 2:
		x0 = 3
		y0 = 10
	else:
		x0 = 8
		y0 = 5
	c_pre = 0
	rm1 = R - 1
	for r in range(R):
		if r > 0:
			if i != 0:
				while num_items(i_cac) == c_pre:
					pass
		wm = wmodes[r]
		gt = 0.0
		if cl0 or r > 0:
			if i == 0:
				if r == 0:
					go_n(1, 0, n)
				e_d = False
				n_d = False
				w_d = False
				for _ in range(3):
					plant(e_cac)
					v = measure()
					if not w_d and v <= 3:
						swap(West)
						w_d = True
					elif not e_d and (v >= 5 or (w_d and n_d)):
						swap(East)
						e_d = True
					elif not n_d:
						swap(North)
						n_d = True
					else:
						swap(West)
						w_d = True
				plant(e_cac)
				b3_fm_ns()
				move(West)
				move(West)
				move(South)
				move(South)
				n_d = False
				w_d = False
				s_d = False
				for _ in range(3):
					plant(e_cac)
					v = measure()
					if not n_d and v >= 6:
						swap(North)
						n_d = True
					elif not w_d and (v <= 4 or (n_d and s_d)):
						swap(West)
						w_d = True
					elif not s_d:
						swap(South)
						s_d = True
					else:
						swap(North)
						n_d = True
				plant(e_cac)
				b3_fm_ne()
				move(West)
				move(West)
				move(West)
				move(South)
				plant(e_cac)
				if measure() >= 5:
					swap(East)
					plant(e_cac)
					swap(South)
				else:
					swap(South)
					plant(e_cac)
					swap(East)
				plant(e_cac)
				move(West)
				move(North)
				gt = b3_jc_plant_sort(B3_JC_CFG[13], fjs[1], gt, True)
				go_n(8, 9, n)
				b3_fm_nn()
				move(East)
				move(East)
				move(East)
				move(East)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v4 = measure()
				move(North)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v3 = measure()
				if v4 > v3:
					swap(South)
					t = v3
					v3 = v4
					v4 = t
				move(North)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v2 = measure()
				if v3 > v2:
					swap(South)
					t = v2
					v2 = v3
					v3 = t
				move(East)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v1 = measure()
				if v2 > v1:
					swap(West)
					t = v1
					v1 = v2
					v2 = t
				move(East)
				plant(e_cac)
				w = get_water()
				if w < 0.55:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v0 = measure()
				if v1 > v0:
					swap(West)
					t = v0
					v0 = v1
					v1 = t
				V = [v0, v1, v2, v3, v4, -1, 10, -1, 10]
				wl = [False, True, True, True, True]
				fj0 = fjs[0]
				b3_cj_fix_fj(0, fj0[0], fj0[1], fj0[2], fj0[3], fj0[4], fj0[5], fj0[6], fj0[7], fj0[8], fj0[9], 5, V, wl)
				b3_wl12(5, fj0, V, wl, 0, True)
			elif i == 1:
				if r == 0:
					go_n(3, 6, n)
				plant(e_cac)
				if measure() >= 5:
					swap(North)
					plant(e_cac)
					swap(West)
				else:
					swap(West)
					plant(e_cac)
					swap(North)
				for _k1 in range(4):
					plant(e_cac)
					if measure() >= 5:
						swap(East)
						plant(e_cac)
						swap(South)
					else:
						swap(South)
						plant(e_cac)
						swap(East)
					plant(e_cac)
					if _k1 == 0:
						b3_fm3()
					else:
						b3_fm2()
					move(East)
					move(South)
				plant(e_cac)
				move(West)
				move(West)
				move(West)
				move(West)
				gt = b3_pk(2, 0.0, False, False, East, South, North)
				go_n(8, 1, n)
				gt = b3_jc_plant_sort(B3_JC_CFG[10], fjs[0], gt, True)
				go_n(7, 2, n)
				b3_fm_ns()
				move(West)
				move(West)
				move(West)
				move(South)
				b3_fm2()
				move(West)
				move(North)
				b3_fm3()
			elif i == 2:
				if r == 0:
					go_n(3, 10, n)
				plant(e_cac)
				if measure() >= 5:
					swap(North)
					plant(e_cac)
					swap(West)
				else:
					swap(West)
					plant(e_cac)
					swap(North)
				b3_pk(2, 0.0, False, False, East, South, North)
				go_n(4, 9, n)
				b3_fm3()
				move(West)
				move(North)
				b3_fm3()
				move(West)
				move(South)
				move(South)
				move(South)
				b3_pk(2, 0.0, False, False, North, West, East)
				go_n(1, 8, n)
				if r == rm1:
					move(North)
					if get_water() < 0.50 and num_items(i_wat) >= 2:
						use_item(i_wat)
					move(South)
					move(West)
					if get_water() < 0.50 and num_items(i_wat) >= 2:
						use_item(i_wat)
					move(East)
				b3_fm3()
				move(East)
				move(South)
				b3_fm3()
				move(West)
				move(West)
				move(South)
				move(South)
				plant(e_cac)
				v8 = measure()
				swap(North)
				plant(e_cac)
				v9 = measure()
				swap(East)
				plant(e_cac)
				v0 = measure()
				if v8 < v9:
					if v8 < v0:
						swap(North)
						t = v0
						v0 = v8
						v8 = t
				elif v9 < v0:
					swap(East)
					t = v0
					v0 = v9
					v9 = t
				move(South)
				plant(e_cac)
				v4 = measure()
				if v4 > v0:
					swap(North)
					t = v0
					v0 = v4
					v4 = t
				move(East)
				plant(e_cac)
				v10 = measure()
				swap(East)
				plant(e_cac)
				v2 = measure()
				if v4 > v2:
					swap(West)
					t = v2
					v2 = v4
					v4 = t
				if v9 < v10:
					if v9 < v2:
						swap(North)
						t = v2
						v2 = v9
						v9 = t
				elif v10 < v2:
					swap(East)
					t = v2
					v2 = v10
					v10 = t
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
				gt = get_time() + 1.03
				while True:
					if v12 > v1:
						swap(South)
						t = v1
						v1 = v12
						v12 = t
						continue
					if v10 < v11:
						if v10 < v1:
							swap(North)
							t = v1
							v1 = v10
							v10 = t
							continue
					elif v11 < v1:
						swap(East)
						t = v1
						v1 = v11
						v11 = t
						continue
					break
				move(West)
				plant(e_cac)
				w = get_water()
				if w < 0.45:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v3 = measure()
				if v2 < v1:
					if v2 < v3:
						swap(North)
						t = v3
						v3 = v2
						v2 = t
				elif v1 < v3:
					swap(East)
					t = v3
					v3 = v1
					v1 = t
				move(West)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v5 = measure()
				if v4 < v3:
					if v4 < v5:
						swap(North)
						t = v5
						v5 = v4
						v4 = t
				elif v3 < v5:
					swap(East)
					t = v5
					v5 = v3
					v3 = t
				move(South)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v6 = measure()
				if v6 > v5:
					swap(North)
					t = v5
					v5 = v6
					v6 = t
				move(South)
				plant(e_cac)
				w = get_water()
				if w < 0.55:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v7 = measure()
				V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, -1, -1]
				wl = [True, True, True, True, True, True, True, False]
				fj0 = fjs[0]
				b3_cj_fix_fj(7, fj0[0], fj0[1], fj0[2], fj0[3], fj0[4], fj0[5], fj0[6], fj0[7], fj0[8], fj0[9], 8, V, wl)
				b3_wl12(8, fj0, V, wl, 7, True)
			else:
				if r == 0:
					go_n(8, 5, n)
				plant(e_cac)
				if measure() >= 5:
					swap(East)
					plant(e_cac)
					swap(South)
				else:
					swap(South)
					plant(e_cac)
					swap(East)
				for _k3 in range(3):
					plant(e_cac)
					if measure() >= 5:
						swap(North)
						plant(e_cac)
						swap(West)
					else:
						swap(West)
						plant(e_cac)
						swap(North)
					plant(e_cac)
					if _k3 == 0:
						b3_fm3()
					else:
						b3_fm2()
					move(West)
					move(North)
				plant(e_cac)
				b3_fm3()
				move(East)
				move(East)
				move(East)
				move(East)
				plant(e_cac)
				if measure() >= 5:
					swap(East)
					plant(e_cac)
					swap(South)
				else:
					swap(South)
					plant(e_cac)
					swap(East)
				plant(e_cac)
				b3_fm3()
				move(East)
				move(South)
				plant(e_cac)
				if measure() >= 5:
					swap(East)
					plant(e_cac)
					swap(South)
				else:
					swap(South)
					plant(e_cac)
					swap(East)
				plant(e_cac)
				t = get_time() + 1.02
				if t > gt:
					gt = t
				b3_fm2()
				move(West)
				move(South)
				move(South)
				move(South)
				v10 = measure(North)
				v12 = measure(West)
				plant(e_cac)
				v11 = measure()
				swap(South)
				plant(e_cac)
				v3 = measure()
				while True:
					if v11 > v12:
						if v11 > v3:
							swap(South)
							t = v3
							v3 = v11
							v11 = t
							continue
					elif v12 > v3:
						swap(West)
						t = v3
						v3 = v12
						v12 = t
						continue
					if v10 < v3:
						swap(North)
						t = v3
						v3 = v10
						v10 = t
						continue
					break
				move(East)
				plant(e_cac)
				v4 = measure()
				if v3 > v4:
					swap(West)
					t = v4
					v4 = v3
					v3 = t
				move(South)
				plant(e_cac)
				v14 = measure()
				swap(South)
				plant(e_cac)
				v7 = measure()
				while True:
					if v14 > v11:
						if v14 > v7:
							swap(South)
							t = v7
							v7 = v14
							v14 = t
							continue
					elif v11 > v7:
						swap(West)
						t = v7
						v7 = v11
						v11 = t
						continue
					if v4 < v7:
						swap(North)
						t = v7
						v7 = v4
						v4 = t
						continue
					break
				move(East)
				plant(e_cac)
				v5 = measure()
				if v7 > v5:
					swap(West)
					t = v5
					v5 = v7
					v7 = t
				gt = get_time() + 1.03
				move(South)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				plant(e_cac)
				v13 = measure()
				swap(South)
				plant(e_cac)
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v6 = measure()
				while True:
					if v13 > v14:
						if v13 > v6:
							swap(South)
							t = v6
							v6 = v13
							v13 = t
							continue
					elif v14 > v6:
						swap(West)
						t = v6
						v6 = v14
						v14 = t
						continue
					if v5 < v6:
						swap(North)
						t = v6
						v6 = v5
						v5 = t
						continue
					break
				move(North)
				move(North)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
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
				move(North)
				plant(e_cac)
				w = get_water()
				if w < 0.50:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v1 = measure()
				if v2 > v1:
					swap(South)
					t = v1
					v1 = v2
					v2 = t
				move(North)
				v8 = measure(North)
				v9 = measure(West)
				plant(e_cac)
				w = get_water()
				if w < 0.55:
					if num_items(i_wat) >= 4:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v0 = measure()
				while True:
					if v1 > v9:
						if v1 > v0:
							swap(South)
							t = v0
							v0 = v1
							v1 = t
							continue
					elif v9 > v0:
						swap(West)
						t = v0
						v0 = v9
						v9 = t
						continue
					if v8 < v0:
						swap(North)
						t = v0
						v0 = v8
						v8 = t
						continue
					break
				V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, v13, v14]
				wl = [False, True, True, True, True, True, True, True]
				b3_wl12(8, fjs[0], V, wl, 0, False)
		else:
			go_n(ac[0], ac[1], n)
			e = get_entity_type()
			if e != e_cac:
				if get_ground_type() != g_soil:
					till()
				elif e != None:
					till()
					till()
				plant(e_cac)
			for mvs in ac[2]:
				for md in mvs:
					move(md)
				e = get_entity_type()
				if e != e_cac:
					if get_ground_type() != g_soil:
						till()
					elif e != None:
						till()
						till()
					plant(e_cac)
			gt = get_time() + 1.03
			m0 = mids[0]
			go_n(m0[0], m0[1], n)
			b3_fix_mid(m0[2], m0[3], m0[4], m0[5])
			for km in range(1, len(mids)):
				m = mids[km]
				for md in m[6]:
					move(md)
				b3_fix_mid(m[2], m[3], m[4], m[5])
			for kj in range(len(fjs)):
				b3_cj_sort_fj(jmeta[kj], fjs[kj], n)
		wh = None
		if wm == 2:
			wh = wf
		elif wm == 1 and not (r == rm1 and (i == 1 or i == 3)):
			wh = wp
		if wh != None:
			go_n(wh[0], wh[1], n)
			while get_entity_type() != e_cac:
				pass
			mv_l = wh[2]
			n_mv = len(mv_l)
			if n_mv == 0 and r < rm1 and i != 0:
				while get_time() < gt:
					pass
				c_pre = num_items(i_cac)
			if num_items(i_ws) >= 1:
				use_item(i_ws)
			for ki in range(n_mv):
				for md in mv_l[ki]:
					move(md)
				while get_entity_type() != e_cac:
					pass
				if ki == n_mv - 1 and r < rm1 and i != 0:
					while get_time() < gt:
						pass
					c_pre = num_items(i_cac)
				if num_items(i_ws) >= 1:
					use_item(i_ws)
		if r < rm1:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					pass
				ws_drop = 6
				if wm == 2:
					ws_drop = 7
				elif wm == 1:
					ws_drop = 8
				while num_items(i_ws) > w0 - ws_drop:
					pass
				while not can_harvest():
					pass
				harvest()
				if buy_m2:
					if r == 0:
						unlock(Unlocks.Mazes)
				w0 = num_items(i_ws)
			else:
				if wh != None:
					go_n(x0, y0, n)
				elif get_time() < gt - 0.03:
					go_n(x0, y0, n)
					while get_time() < gt:
						pass
					c_pre = num_items(i_cac)
					use_item(i_ws)
					use_item(i_ws)
				else:
					while get_time() < gt:
						pass
					c_pre = num_items(i_cac)
					if get_entity_type() != e_cac:
						go_n(sx, sy, n)
					use_item(i_ws)
					use_item(i_ws)
					go_n(x0, y0, n)
		else:
			while get_time() < gt + 0.03:
				pass
	return 0

B3_JC_CFG = {
	9: (1, North, South, East, West, 8, 4),
	10: (1, East, West, North, South, 9, 4),
	11: (1, North, South, East, West, 8, 4),
	13: (0, East, West, South, North, 8, 5),
	14: (0, North, South, West, East, 9, 5),
	15: (0, East, West, South, North, 8, 5),
}

def b3_jc_plant_sort(cfg, fj, gt, can_wat):
	e_cac = B3_E_CAC
	i_wat = I_WAT
	hi_mode, d_hi, d_lo, d_in, d_out, i_c, i_d = cfg
	L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, _ext, JMOVD = fj
	l00, l01, l02, l03, l04, l05 = L0
	u00, u01, u02, u03, u04, u05 = U0
	if hi_mode:
		e_done = False
		c_done = False
		dx_done = False
		f_done = False
		g_done = False
		for _ in range(3):
			plant(e_cac)
			v1 = measure()
			if not e_done:
				if v1 <= 4:
					ve = v1
					swap(d_out)
					e_done = True
					continue
			if not dx_done:
				if v1 >= 5:
					zdx = v1
					swap(d_in)
					dx_done = True
					continue
				if e_done:
					if c_done:
						zdx = v1
						swap(d_in)
						dx_done = True
						continue
			if not c_done:
				vc = v1
				swap(d_hi)
				c_done = True
			else:
				ve = v1
				swap(d_out)
				e_done = True
		t = get_time() + 1.03
		if t > gt:
			gt = t
		plant(e_cac)
		vd = measure()
		while True:
			if ve > vd:
				swap(d_out)
				tmp = ve
				ve = vd
				vd = tmp
				continue
			if vc <= zdx:
				if vc < vd:
					swap(d_hi)
					tmp = vc
					vc = vd
					vd = tmp
					continue
			elif zdx < vd:
				swap(d_in)
				tmp = zdx
				zdx = vd
				vd = tmp
				continue
			break
		move(d_out)
		if ve <= 3:
			vf = ve
			swap(d_lo)
			f_done = True
			plant(e_cac)
			ve = measure()
		move(d_hi)
		plant(e_cac)
		va = measure()
		swap(d_hi)
		plant(e_cac)
		vb = measure()
		while True:
			if ve > vb:
				swap(d_lo)
				tmp = ve
				ve = vb
				vb = tmp
				continue
			if va <= vc:
				if va < vb:
					swap(d_hi)
					tmp = va
					va = vb
					vb = tmp
					continue
			elif vc < vb:
				swap(d_in)
				tmp = vc
				vc = vb
				vb = tmp
				continue
			break
		move(d_lo)
		while True:
			if f_done:
				if vf > ve:
					swap(d_lo)
					tmp = vf
					vf = ve
					ve = tmp
					continue
			if vb <= vd:
				if vb < ve:
					swap(d_hi)
					tmp = vb
					vb = ve
					ve = tmp
					continue
			elif vd < ve:
				swap(d_in)
				tmp = vd
				vd = ve
				ve = tmp
				continue
			break
		move(d_lo)
		if not f_done:
			plant(e_cac)
			v1 = measure()
			if v1 <= 2:
				vg = v1
				swap(d_lo)
				g_done = True
				plant(e_cac)
				vf = measure()
			else:
				vf = v1
		elif vf <= 2:
			vg = vf
			swap(d_lo)
			g_done = True
			plant(e_cac)
			vf = measure()
		w = get_water()
		if can_wat:
			if w < 0.28:
				if num_items(i_wat) >= 20:
					use_item(i_wat)
					w = get_water()
		t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
		if t > gt:
			gt = t
		if vf > ve:
			swap(d_hi)
			tmp = ve
			ve = vf
			vf = tmp
		move(d_lo)
		if not g_done:
			plant(e_cac)
			vg = measure()
		w = get_water()
		if can_wat:
			if w < 0.50:
				if num_items(i_wat) >= 20:
					use_item(i_wat)
					w = get_water()
		if w > 0.30:
			w = 0.30
		t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
		if t > gt:
			gt = t
		if vg > vf:
			swap(d_hi)
			tmp = vf
			vf = vg
			vg = tmp
		move(d_lo)
		plant(e_cac)
		vh = measure()
		w = get_water()
		if can_wat:
			if w < 0.25 and num_items(i_wat) >= 3:
				use_item(i_wat)
				w = get_water()
			elif w < 0.50 and num_items(i_wat) >= 18:
				use_item(i_wat)
				w = get_water()
		wc = w
		if wc > 0.22:
			wc = 0.22
		t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
		if t > gt:
			gt = t
		if i_c == 8:
			V = [vh, vg, vf, ve, vd, vb, -1, -1, vc, zdx, va]
		else:
			V = [vh, vg, vf, ve, vd, vb, -1, -1, zdx, vc, va]
		wl = [False, True, True, True, True, True]
		u10, u11, u12, u13, u14, u15 = U1
		r0_rdy = True
		if measure(LD0[0]) == None:
			r0_rdy = False
		elif measure(UD1[0]) == None:
			r0_rdy = False
		if r0_rdy:
			b3_cj_fix_hi(0, L0, LD0, U0, U1, UD0, UD1, 6, V, wl)
			mv0 = False
		else:
			wl[0] = True
			mv0 = True
		cur = 0
		while True:
			best = -1
			bd = 999
			row_l = JLEN[cur]
			if wl[0]:
				dd = row_l[0]
				if mv0:
					bd = dd + 50
					best = 0
				else:
					h = V[0]
					if V[l00] > h:
						bd = dd
						best = 0
					elif V[u00] < h:
						bd = dd
						best = 0
					elif V[u10] < h:
						bd = dd
						best = 0
					else:
						wl[0] = False
			if wl[1]:
				dd = row_l[1]
				if dd < bd:
					h = V[1]
					if V[l01] > h:
						bd = dd
						best = 1
					elif V[u01] < h:
						bd = dd
						best = 1
					else:
						wl[1] = False
			if wl[2]:
				dd = row_l[2]
				if dd < bd:
					h = V[2]
					if V[l02] > h:
						bd = dd
						best = 2
					elif V[u02] < h:
						bd = dd
						best = 2
					else:
						wl[2] = False
			if wl[3]:
				dd = row_l[3]
				if dd < bd:
					h = V[3]
					if V[l03] > h:
						bd = dd
						best = 3
					elif V[u03] < h:
						bd = dd
						best = 3
					elif V[u13] < h:
						bd = dd
						best = 3
					else:
						wl[3] = False
			if wl[4]:
				dd = row_l[4]
				if dd < bd:
					h = V[4]
					if V[l04] > h:
						bd = dd
						best = 4
					elif V[u04] < h:
						bd = dd
						best = 4
					elif V[u14] < h:
						bd = dd
						best = 4
					else:
						wl[4] = False
			if wl[5]:
				dd = row_l[5]
				if dd < bd:
					h = V[5]
					if V[l05] > h:
						bd = dd
						best = 5
					elif V[u05] < h:
						bd = dd
						best = 5
					elif V[u15] < h:
						bd = dd
						best = 5
					else:
						wl[5] = False
			if best < 0:
				break
			wl[best] = False
			for md in JMOVD[cur][best]:
				move(md)
			cur = best
			if best == 0:
				mv0 = False
				b3_cj_fix_hi(0, L0, LD0, U0, U1, UD0, UD1, 6, V, wl)
			elif best == i_d:
				b3_cj_fix_hi(best, L0, LD0, U0, U1, UD0, UD1, 6, V, wl)
			else:
				lj0 = L0[best]
				dl0 = LD0[best]
				uj0 = U0[best]
				du0 = UD0[best]
				h = V[best]
				if best <= 2:
					while True:
						z0 = V[lj0]
						if z0 > h:
							swap(dl0)
							V[lj0] = h
							h = z0
							wl[lj0] = True
						v0 = V[uj0]
						if v0 < h:
							swap(du0)
							V[uj0] = h
							h = v0
							wl[uj0] = True
							continue
						break
				else:
					uj1 = U1[best]
					du1 = UD1[best]
					while True:
						z0 = V[lj0]
						if z0 > h:
							swap(dl0)
							V[lj0] = h
							h = z0
							if lj0 < 6:
								wl[lj0] = True
						v0 = V[uj0]
						v1 = V[uj1]
						if v0 <= v1:
							if v0 < h:
								swap(du0)
								V[uj0] = h
								h = v0
								if uj0 < 6:
									wl[uj0] = True
								continue
						elif v1 < h:
							swap(du1)
							V[uj1] = h
							h = v1
							if uj1 < 6:
								wl[uj1] = True
							continue
						break
				V[best] = h
	else:
		e_done = False
		c_done = False
		dx_done = False
		f_done = False
		g_done = False
		for _ in range(3):
			plant(e_cac)
			v1 = measure()
			if not e_done:
				if v1 >= 5:
					ve = v1
					swap(d_out)
					e_done = True
					continue
			if not dx_done:
				if v1 <= 4:
					zdx = v1
					swap(d_in)
					dx_done = True
					continue
				if e_done:
					if c_done:
						zdx = v1
						swap(d_in)
						dx_done = True
						continue
			if not c_done:
				vc = v1
				swap(d_lo)
				c_done = True
			else:
				ve = v1
				swap(d_out)
				e_done = True
		t = get_time() + 1.03
		if t > gt:
			gt = t
		plant(e_cac)
		vd = measure()
		while True:
			if ve < vd:
				swap(d_out)
				tmp = ve
				ve = vd
				vd = tmp
				continue
			if vc >= zdx:
				if vc > vd:
					swap(d_lo)
					tmp = vc
					vc = vd
					vd = tmp
					continue
			elif zdx > vd:
				swap(d_in)
				tmp = zdx
				zdx = vd
				vd = tmp
				continue
			break
		move(d_out)
		if ve >= 6:
			vf = ve
			swap(d_hi)
			f_done = True
			plant(e_cac)
			ve = measure()
		move(d_lo)
		plant(e_cac)
		va = measure()
		swap(d_lo)
		plant(e_cac)
		vb = measure()
		while True:
			if ve < vb:
				swap(d_hi)
				tmp = ve
				ve = vb
				vb = tmp
				continue
			if va >= vc:
				if va > vb:
					swap(d_lo)
					tmp = va
					va = vb
					vb = tmp
					continue
			elif vc > vb:
				swap(d_in)
				tmp = vc
				vc = vb
				vb = tmp
				continue
			break
		move(d_hi)
		while True:
			if f_done:
				if vf < ve:
					swap(d_hi)
					tmp = vf
					vf = ve
					ve = tmp
					continue
			if vb >= vd:
				if vb > ve:
					swap(d_lo)
					tmp = vb
					vb = ve
					ve = tmp
					continue
			elif vd > ve:
				swap(d_in)
				tmp = vd
				vd = ve
				ve = tmp
				continue
			break
		move(d_hi)
		if not f_done:
			plant(e_cac)
			v1 = measure()
			if v1 >= 7:
				vg = v1
				swap(d_hi)
				g_done = True
				plant(e_cac)
				vf = measure()
			else:
				vf = v1
		elif vf >= 7:
			vg = vf
			swap(d_hi)
			g_done = True
			plant(e_cac)
			vf = measure()
		w = get_water()
		if can_wat:
			if w < 0.28:
				if num_items(i_wat) >= 20:
					use_item(i_wat)
					w = get_water()
		t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
		if t > gt:
			gt = t
		if vf < ve:
			swap(d_lo)
			tmp = ve
			ve = vf
			vf = tmp
		move(d_hi)
		if not g_done:
			plant(e_cac)
			vg = measure()
		w = get_water()
		if can_wat:
			if w < 0.50:
				if num_items(i_wat) >= 20:
					use_item(i_wat)
					w = get_water()
		if w > 0.30:
			w = 0.30
		t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
		if t > gt:
			gt = t
		if vg < vf:
			swap(d_lo)
			tmp = vf
			vf = vg
			vg = tmp
		move(d_hi)
		plant(e_cac)
		vh = measure()
		w = get_water()
		if can_wat:
			if w < 0.25:
				if num_items(i_wat) >= 3:
					use_item(i_wat)
					w = get_water()
			elif w < 0.55:
				if num_items(i_wat) >= 15:
					use_item(i_wat)
					w = get_water()
		wc = w
		if wc > 0.22:
			wc = 0.22
		t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
		if t > gt:
			gt = t
		if i_c == 8:
			V = [vh, vg, vf, ve, vb, vd, -1, -1, vc, va, zdx]
		else:
			V = [vh, vg, vf, ve, vb, vd, -1, -1, va, vc, zdx]
		wl = [False, True, True, True, True, True]
		l10, l11, l12, l13, l14, l15 = L1
		r0_rdy = True
		if measure(LD0[0]) == None:
			r0_rdy = False
		elif measure(UD0[0]) == None:
			r0_rdy = False
		if r0_rdy:
			b3_cj_fix_lo(0, L0, L1, LD0, LD1, U0, UD0, 6, V, wl)
			mv0 = False
		else:
			wl[0] = True
			mv0 = True
		cur = 0
		while True:
			best = -1
			bd = 999
			row_l = JLEN[cur]
			if wl[0]:
				dd = row_l[0]
				if mv0:
					bd = dd + 50
					best = 0
				else:
					h = V[0]
					if V[l00] > h:
						bd = dd
						best = 0
					elif V[l10] > h:
						bd = dd
						best = 0
					elif V[u00] < h:
						bd = dd
						best = 0
					else:
						wl[0] = False
			if wl[1]:
				dd = row_l[1]
				if dd < bd:
					h = V[1]
					if V[l01] > h:
						bd = dd
						best = 1
					elif V[u01] < h:
						bd = dd
						best = 1
					else:
						wl[1] = False
			if wl[2]:
				dd = row_l[2]
				if dd < bd:
					h = V[2]
					if V[l02] > h:
						bd = dd
						best = 2
					elif V[u02] < h:
						bd = dd
						best = 2
					else:
						wl[2] = False
			if wl[3]:
				dd = row_l[3]
				if dd < bd:
					h = V[3]
					if V[l03] > h:
						bd = dd
						best = 3
					elif V[l13] > h:
						bd = dd
						best = 3
					elif V[u03] < h:
						bd = dd
						best = 3
					else:
						wl[3] = False
			if wl[4]:
				dd = row_l[4]
				if dd < bd:
					h = V[4]
					if V[l04] > h:
						bd = dd
						best = 4
					elif V[l14] > h:
						bd = dd
						best = 4
					elif V[u04] < h:
						bd = dd
						best = 4
					else:
						wl[4] = False
			if wl[5]:
				dd = row_l[5]
				if dd < bd:
					h = V[5]
					if V[l05] > h:
						bd = dd
						best = 5
					elif V[l15] > h:
						bd = dd
						best = 5
					elif V[u05] < h:
						bd = dd
						best = 5
					else:
						wl[5] = False
			if best < 0:
				break
			wl[best] = False
			for md in JMOVD[cur][best]:
				move(md)
			cur = best
			if best == 0:
				mv0 = False
				b3_cj_fix_lo(0, L0, L1, LD0, LD1, U0, UD0, 6, V, wl)
			elif best == i_d:
				b3_cj_fix_lo(best, L0, L1, LD0, LD1, U0, UD0, 6, V, wl)
			else:
				lj0 = L0[best]
				dl0 = LD0[best]
				uj0 = U0[best]
				du0 = UD0[best]
				h = V[best]
				if best <= 2:
					while True:
						z0 = V[lj0]
						if z0 > h:
							swap(dl0)
							V[lj0] = h
							h = z0
							wl[lj0] = True
						v0 = V[uj0]
						if v0 < h:
							swap(du0)
							V[uj0] = h
							h = v0
							wl[uj0] = True
							continue
						break
				else:
					lj1 = L1[best]
					dl1 = LD1[best]
					while True:
						z0 = V[lj0]
						z1 = V[lj1]
						if z0 >= z1:
							if z0 > h:
								swap(dl0)
								V[lj0] = h
								h = z0
								if lj0 < 6:
									wl[lj0] = True
						elif z1 > h:
							swap(dl1)
							V[lj1] = h
							h = z1
							if lj1 < 6:
								wl[lj1] = True
						v0 = V[uj0]
						if v0 < h:
							swap(du0)
							V[uj0] = h
							h = v0
							if uj0 < 6:
								wl[uj0] = True
							continue
						break
				V[best] = h
	return gt

def b3_d12_run2(fj, can_wat, is_r0):
	e_cac = B3_E_CAC
	i_wat = I_WAT
	plant(e_cac)
	if measure() >= 5:
		swap(East)
		plant(e_cac)
		swap(South)
	else:
		swap(South)
		plant(e_cac)
		swap(East)
	plant(e_cac)
	gt = get_time() + 1.03
	b3_fm3()
	move(South)
	move(East)
	v8 = measure(West)
	v7 = measure(North)
	n3_done = False
	n2_done = False
	n1_done = False
	plant(e_cac)
	v4 = measure()
	if v4 >= 8:
		v3 = v4
		swap(East)
		n3_done = True
		plant(e_cac)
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
	t = get_time() + 1.03
	if t > gt:
		gt = t
	move(East)
	if not n3_done:
		plant(e_cac)
		v3 = measure()
	if v3 >= 8:
		v2 = v3
		swap(East)
		n2_done = True
		plant(e_cac)
		v3 = measure()
	if v4 > v3:
		swap(West)
		tmp = v4
		v4 = v3
		v3 = tmp
	move(East)
	if not n2_done:
		plant(e_cac)
		v2 = measure()
	if v2 >= 8:
		v1 = v2
		swap(North)
		n1_done = True
		plant(e_cac)
		v2 = measure()
	w = get_water()
	t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	if v3 > v2:
		swap(West)
		tmp = v3
		v3 = v2
		v2 = tmp
	move(North)
	if not n1_done:
		plant(e_cac)
		v1 = measure()
	w = get_water()
	t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	if v2 > v1:
		swap(South)
		tmp = v2
		v2 = v1
		v1 = tmp
	move(North)
	plant(e_cac)
	v0 = measure()
	w = get_water()
	if can_wat:
		if w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		elif w < 0.50 and num_items(i_wat) >= 15:
			use_item(i_wat)
			w = get_water()
	t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	if v1 > v0:
		swap(South)
		tmp = v1
		v1 = v0
		v0 = tmp
	move(West)
	plant(e_cac)
	w = get_water()
	if can_wat:
		if w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		elif w < 0.55 and num_items(i_wat) >= 15:
			use_item(i_wat)
			w = get_water()
	w6 = w
	t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	move(North)
	plant(e_cac)
	w = get_water()
	if can_wat:
		if w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		elif w < 0.55 and num_items(i_wat) >= 15:
			use_item(i_wat)
			w = get_water()
	swap(East)
	plant(e_cac)
	t_p = get_time()
	wc = w
	if w6 < wc:
		wc = w6
	if is_r0:
		if wc > 0.28:
			wc = 0.28
	elif wc > 0.4:
		wc = 0.4
	t = t_p + 1.0 / (1.0 + 3.8 * wc) + 0.03
	if t > gt:
		gt = t
	b3_fm3()
	v6 = measure(South)
	move(East)
	w = get_water()
	if can_wat:
		if w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		elif w < 0.55 and num_items(i_wat) >= 15:
			use_item(i_wat)
			w = get_water()
	t = t_p + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	v5 = measure()
	move(South)
	V = [v0, v1, v2, v3, v4, v5, v6, v7, v8]
	wl = [False, True, True, True, True]
	L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, _ext, JMOVD = fj
	l00, l01, l02, l03, l04 = L0
	l10, l11, l12, l13, l14 = L1
	u00, u01, u02, u03, u04 = U0
	u10, u11, u12, u13, u14 = U1
	h = V[0]
	while True:
		z0 = V[l00]
		z1 = V[l10]
		if z0 >= z1:
			if z0 > h:
				swap(South)
				V[l00] = h
				h = z0
				wl[l00] = True
		elif z1 > h:
			swap(West)
			V[l10] = h
			h = z1
		v0_u = V[u00]
		if v0_u < h:
			swap(North)
			V[u00] = h
			h = v0_u
			continue
		break
	V[0] = h
	cur = 0
	while True:
		best = -1
		bd = 999
		row_l = JLEN[cur]
		if wl[4]:
			h = V[4]
			if V[l04] > h or V[u04] < h or V[u14] < h:
				bd = row_l[4]
				best = 4
			else:
				wl[4] = False
		if wl[3]:
			dd = row_l[3]
			if dd < bd:
				h = V[3]
				if V[l03] > h or V[u03] < h:
					bd = dd
					best = 3
				else:
					wl[3] = False
		if wl[2]:
			dd = row_l[2]
			if dd < bd:
				h = V[2]
				if V[l02] > h or V[u02] < h:
					bd = dd
					best = 2
				else:
					wl[2] = False
		if wl[1]:
			dd = row_l[1]
			if dd < bd:
				h = V[1]
				if V[l01] > h or V[u01] < h:
					bd = dd
					best = 1
				else:
					wl[1] = False
		if wl[0]:
			dd = row_l[0]
			if dd < bd:
				h = V[0]
				if V[l00] > h or V[l10] > h or V[u00] < h:
					bd = dd
					best = 0
				else:
					wl[0] = False
		if best < 0:
			break
		wl[best] = False
		for md in JMOVD[cur][best]:
			move(md)
		cur = best
		lj0 = L0[best]
		dl0 = LD0[best]
		uj0 = U0[best]
		du0 = UD0[best]
		h = V[best]
		if best == 0:
			lj1 = L1[0]
			dl1 = LD1[0]
			while True:
				z0 = V[lj0]
				z1 = V[lj1]
				if z0 >= z1:
					if z0 > h:
						swap(dl0)
						V[lj0] = h
						h = z0
						if lj0 < 5:
							wl[lj0] = True
				elif z1 > h:
					swap(dl1)
					V[lj1] = h
					h = z1
					if lj1 < 5:
						wl[lj1] = True
				v0_u = V[uj0]
				if v0_u < h:
					swap(du0)
					V[uj0] = h
					h = v0_u
					if uj0 < 5:
						wl[uj0] = True
					continue
				break
		elif best == 4:
			uj1 = U1[4]
			du1 = UD1[4]
			while True:
				z0 = V[lj0]
				if z0 > h:
					swap(dl0)
					V[lj0] = h
					h = z0
					if lj0 < 5:
						wl[lj0] = True
				v0_u = V[uj0]
				v1_u = V[uj1]
				if v0_u <= v1_u:
					if v0_u < h:
						swap(du0)
						V[uj0] = h
						h = v0_u
						if uj0 < 5:
							wl[uj0] = True
						continue
				elif v1_u < h:
					swap(du1)
					V[uj1] = h
					h = v1_u
					if uj1 < 5:
						wl[uj1] = True
					continue
				break
		else:
			while True:
				z0 = V[lj0]
				if z0 > h:
					swap(dl0)
					V[lj0] = h
					h = z0
					wl[lj0] = True
				v0_u = V[uj0]
				if v0_u < h:
					swap(du0)
					V[uj0] = h
					h = v0_u
					wl[uj0] = True
					continue
				break
		V[best] = h
	return gt

def b3_job16(i, d, a):
	n = 16
	wd, R, can_wat, cl0, wf_sh, t_r0 = a
	e_cac = B3_E_CAC
	g_soil = G_SOIL
	i_wat = I_WAT
	i_ws = I_WS
	i_cac = I_CAC
	w0 = num_items(i_ws)
	w_fast = wd and R >= 7
	need_go = i > 8
	fj = None
	if i == 3:
		rl = 0
		x0, y0, sx, sy = 2, 11, 2, 11
		d_hi, d_lo, d_bk, d_hb, d1, d2 = East, South, North, West, West, North
	elif i == 5:
		rl = 0
		x0, y0, sx, sy = 4, 13, 4, 13
		d_hi, d_lo, d_bk, d_hb, d1, d2 = East, South, North, West, West, North
	elif i == 7:
		rl = 1
		x0, y0, sx, sy = 9, 12, 9, 12
		dh0, dl0, dh1, dl1 = North, West, East, South
		d_hi, d_lo, d_bk, d1, d2 = East, South, North, West, North
	elif i == 2:
		rl = 1
		x0, y0, sx, sy = 1, 8, 1, 8
		dh0, dl0, dh1, dl1 = North, West, East, South
		d_hi, d_lo, d_bk, d1, d2 = East, South, North, West, North
	elif i == 4:
		rl = 1
		x0, y0, sx, sy = 11, 2, 11, 2
		dh0, dl0, dh1, dl1 = East, South, North, West
		d_hi, d_lo, d_bk, d1, d2 = North, West, East, East, South
	elif i == 6:
		rl = 1
		x0, y0, sx, sy = 13, 4, 13, 4
		dh0, dl0, dh1, dl1 = East, South, North, West
		d_hi, d_lo, d_bk, d1, d2 = North, West, East, East, South
	elif i == 9:
		rl = 2
		x0, y0, sx, sy = 1, 4, 0, 5
		jc_cfg = B3_JC_CFG[9]
		fj = b3_fj16(0)
	elif i == 10:
		rl = 2
		x0, y0, sx, sy = 8, 1, 9, 0
		jc_cfg = B3_JC_CFG[10]
		fj = b3_fj16(1)
	elif i == 11:
		rl = 2
		x0, y0, sx, sy = 1, 12, 0, 13
		jc_cfg = B3_JC_CFG[11]
		fj = b3_fj16(0)
	elif i == 13:
		rl = 2
		x0, y0, sx, sy = 3, 14, 3, 14
		jc_cfg = B3_JC_CFG[13]
		fj = b3_fj16(3)
	elif i == 14:
		rl = 2
		x0, y0, sx, sy = 14, 7, 14, 7
		jc_cfg = B3_JC_CFG[14]
		fj = b3_fj16(4)
	elif i == 15:
		rl = 2
		x0, y0, sx, sy = 11, 14, 11, 14
		jc_cfg = B3_JC_CFG[15]
		fj = b3_fj16(3)
	elif i == 12:
		rl = 3
		x0, y0, sx, sy = 12, 1, 13, 0
		fj = b3_fj16(2)
	elif i == 0:
		rl = 4
		x0, y0, sx, sy = 14, 11, 14, 11
		op1_x, op1_y, op2_d = 15, 13, North
	elif i == 1:
		rl = 4
		x0, y0, sx, sy = 4, 1, 4, 1
		op1_x, op1_y, op2_d = 2, 0, West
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
			e = get_entity_type()
			if e != e_cac:
				if get_ground_type() != g_soil:
					till()
				elif e != None:
					till()
					till()
				plant(e_cac)
			w = get_water()
			if can_wat:
				st = num_items(i_wat)
				if i == 4 and ci < 3 and w < 0.72 and st >= 2:
					nw = (0.72 - w) // 0.25 + 1
					if nw > st - 1:
						nw = st - 1
					if nw >= 1:
						use_item(i_wat, nw)
						w = get_water()
				elif ((i == 0 or i == 1) and ci >= 7 and w < 0.50 and st >= 2) or ((i == 2 or i == 4 or i == 6 or i == 7) and ci >= nac - 3 and w < 0.50 and st >= 2) or ((i == 3 or i == 5 or i == 8) and ci >= nac - 2 and w < 0.50 and st >= 2):
					nw = (0.50 - w) // 0.25 + 1
					if nw > st - 1:
						nw = st - 1
					if nw >= 1:
						use_item(i_wat, nw)
						w = get_water()
				elif w < 0.12 and st >= 1:
					use_item(i_wat)
					w = get_water()
				elif w < 0.25 and st > 18:
					use_item(i_wat)
					w = get_water()
			t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
			if t > gt:
				gt = t
		if jmeta != None:
			if not wd:
				while get_time() < t0_r0 + 0.85:
					pass
		if len(mids) > 0:
			m0 = mids[0]
			go_n(m0[0], m0[1], n)
			b3_fix_mid(m0[2], m0[3], m0[4], m0[5])
			for km in range(1, len(mids)):
				m = mids[km]
				for md in m[6]:
					move(md)
				b3_fix_mid(m[2], m[3], m[4], m[5])
		if jmeta != None:
			if wd:
				while get_time() < t0_r0 + 0.85:
					pass
			b3_cj_sort_fj(jmeta, fj, n)
		gt += 0.10
		if wd:
			if not w_fast:
				for cx, cy in b3_wc_16(i):
					go_n(cx, cy, n)
					if num_items(i_ws) >= 1:
						if get_entity_type() == e_cac:
							use_item(i_ws)
		if rm1 > 0:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					pass
				w_drop = 30
				if not w_fast and wd:
					w_drop = 77
				while num_items(i_ws) > w0 - w_drop:
					pass
				while not can_harvest():
					pass
				harvest()
				w0 = num_items(i_ws)
			else:
				go_after = True
				if get_time() < gt - 0.03:
					go_n(x0, y0, n)
					go_after = False
				elif get_entity_type() != e_cac:
					go_n(sx, sy, n)
				while get_time() < gt - 0.025:
					pass
				if w_fast and (not wf_sh and rl <= 1 or num_items(i_ws) <= w0 - 26):
					while get_time() < gt:
						pass
					c_pre = num_items(i_cac)
					use_item(i_ws, 2)
				else:
					use_item(i_ws)
					while get_time() < gt:
						pass
					c_pre = num_items(i_cac)
					use_item(i_ws)
				if go_after:
					go_n(x0, y0, n)
		else:
			while get_time() < gt:
				pass
		r_start = 1
	for r in range(r_start, R):
		if r > 0:
			if i != 0:
				while num_items(i_cac) == c_pre:
					pass
				w0_r = num_items(i_ws)
		else:
			go_n(x0, y0, n)
			w0_r = num_items(i_ws)
		if rl == 0:
			if r == 0:
				gt = b3_pk(15, 0.0, can_wat, True, d_hi, d_lo, d_bk)
			elif can_wat:
				gt = b3_pk_f5(d_hi, d_lo, d_bk, d_hb)
			else:
				gt = b3_pk(15, 0.0, False, False, d_hi, d_lo, d_bk)
			b3_fm3()
			move(d1)
			move(d2)
			b3_fm2()
			move(d1)
			move(d2)
			b3_fm2()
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
			h0 = False
			l0 = False
			h1 = False
			l1 = False
			for _ in range(3):
				plant(e_cac)
				if measure() >= 5:
					if not h0:
						swap(dh0)
						h0 = True
					elif not h1:
						if not l1:
							swap(dh1)
							h1 = True
						else:
							swap(dl0)
							l0 = True
					else:
						swap(dl0)
						l0 = True
				else:
					if not l0:
						swap(dl0)
						l0 = True
					elif not l1:
						if not h1:
							swap(dl1)
							l1 = True
						else:
							swap(dh0)
							h0 = True
					else:
						swap(dh0)
						h0 = True
			plant(e_cac)
			if h1:
				move(dl1)
				plant(e_cac)
				gt = get_time() + 1.03
				move(dh1)
			else:
				move(dh1)
				plant(e_cac)
				gt = get_time() + 1.03
				move(dl1)
			if r == 0:
				gt = b3_pk(23, gt, can_wat, True, d_hi, d_lo, d_bk)
			elif can_wat:
				gt = b3_pk_f3(gt, d_hi, d_lo, d_bk)
			else:
				gt = b3_pk(23, gt, False, False, d_hi, d_lo, d_bk)
			plant(e_cac)
			w = get_water()
			if can_wat:
				if w < 0.25 and num_items(i_wat) >= 3:
					use_item(i_wat)
					w = get_water()
				elif w < 0.55 and num_items(i_wat) >= 12:
					use_item(i_wat)
					w = get_water()
			wc = w
			if r >= 2:
				if num_items(i_wat) >= 8:
					if wc > 0.42:
						wc = 0.42
				elif wc > 0.36:
					wc = 0.36
			elif wc > 0.28:
				wc = 0.28
			t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
			if t > gt:
				gt = t
			if i == 7:
				b3_fm_ne()
			else:
				b3_fm3()
			move(d1)
			move(d2)
			b3_fm2()
			move(d1)
			move(d2)
			b3_fm2()
			move(d1)
			move(d2)
			b3_fm2()
			move(d1)
			move(d2)
			b3_fm3()
			if can_wat and i == 6 and num_items(i_wat) >= 5:
				if r == 1 or r == 14 or r == 28:
					move(dh0)
					wx = get_water()
					if wx < 0.75:
						use_item(i_wat, (0.75 - wx) // 0.25 + 1)
					move(dl1)
				elif r == 2 or r == 15 or r == 29:
					move(dl0)
					wx = get_water()
					if wx < 0.75:
						use_item(i_wat, (0.75 - wx) // 0.25 + 1)
					move(dh1)
		elif rl == 2:
			gt = b3_jc_plant_sort(jc_cfg, fj, 0.0, can_wat)
			if can_wat and i == 14 and r % 10 == 1:
				go_n(x0, y0, n)
				move(West)
				ws_d14 = get_water()
				if ws_d14 < 0.85 and num_items(i_wat) >= 4:
					nw = (0.85 - ws_d14) // 0.25 + 1
					if nw > 3:
						nw = 3
					use_item(i_wat, nw)
		elif rl == 3:
			gt = b3_d12_run2(fj, can_wat, r == 0)
		elif rl == 4:
			if r == 0:
				gt = b3_pk(1, 0.0, can_wat, True, East, South, North)
			elif r % 12 == 0:
				gt = b3_pk(1, 0.0, can_wat, False, East, South, North)
			else:
				plant(e_cac)
				if measure() >= 5:
					swap(East)
					plant(e_cac)
					swap(South)
				else:
					swap(South)
					plant(e_cac)
					swap(East)
				plant(e_cac)
				gt = get_time() + 1.03
			go_n(op1_x, op1_y, n)
			plant(e_cac)
			w = get_water()
			t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
			if t > gt:
				gt = t
			move(op2_d)
			plant(e_cac)
			if measure() >= 5:
				swap(North)
				plant(e_cac)
				swap(West)
			else:
				swap(West)
				plant(e_cac)
				swap(North)
			plant(e_cac)
			w = get_water()
			if w > 0.18:
				w = 0.18
			t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
			if t > gt:
				gt = t
			if i == 0:
				b3_fm_ne()
				move(West)
				move(West)
				move(West)
				move(South)
			else:
				b3_fm_ns()
				move(East)
				move(North)
				move(North)
				move(North)
			if r == 0:
				gt = b3_pk(12, gt, can_wat, True, East, South, North)
			elif can_wat:
				gt = b3_pk_f2(gt, East, South, North, West)
			else:
				gt = b3_pk(12, gt, False, False, East, South, North)
			b3_fm2()
			move(West)
			move(North)
			if i == 0:
				b3_fm_nn()
			else:
				b3_fm_nw()
			move(East)
			move(East)
			move(South)
			move(South)
			b3_fm3()
		else:
			gt = b3_pk(2, 0.0, False, r == 0, North, West, East)
			go_n(7, 2, n)
			if r == 0:
				gt = b3_pk(12, gt, can_wat, True, North, West, East)
			elif can_wat:
				gt = b3_pk_f2(gt, North, West, East, South)
			else:
				gt = b3_pk(12, gt, False, False, North, West, East)
			b3_fm3()
			move(East)
			move(South)
			b3_fm_ns()
			move(South)
			move(South)
			move(South)
			move(South)
			b3_fm3()
			move(East)
			move(South)
			b3_fm3()
		if r == 0:
			if wd:
				if not w_fast:
					for cx, cy in b3_wc_16(i):
						go_n(cx, cy, n)
						if num_items(i_ws) >= 1:
							if get_entity_type() == e_cac:
								use_item(i_ws)
		if r < rm1:
			if i == 0:
				while get_time() < gt + 0.016:
					pass
				w_drop = 30
				if not w_fast and wd and r == 0:
					w_drop = 77
				while num_items(i_ws) > w0 - w_drop:
					pass
				while not can_harvest():
					pass
				harvest()
				w0 = num_items(i_ws)
			else:
				go_after = need_go
				if need_go and gt - get_time() >= 0.05:
					go_n(x0, y0, n)
					go_after = False
				ws_now = num_items(i_ws)
				want_1 = False
				if w_fast and ws_now < 95000:
					if get_time() > gt - 0.017:
						if ws_now <= w0_r - 28 or (ws_now <= w0_r - 26 and ws_now < 2500 * r + 12000):
							want_1 = True
					if (not wf_sh and r < 9 and rl <= 1) or (r >= 34 and ws_now < 73000 and rl <= 1) or (r >= 37 and ws_now < 73000):
						want_1 = True
				if want_1:
					while get_time() < gt + 0.016:
						pass
					c_pre = num_items(i_cac)
					use_item(i_ws, 2)
				else:
					while get_time() < gt - 0.017:
						pass
					use_item(i_ws)
					while get_time() < gt + 0.016:
						pass
					c_pre = num_items(i_cac)
					use_item(i_ws)
				if go_after:
					go_n(x0, y0, n)
		else:
			while get_time() < gt + 0.03:
				pass
	return 0

def cactus_round(weird, R):
	global B3_LT_12
	global B3_LT_16
	d = drones()
	n = get_world_size()
	if n == 12 and d == 4:
		cl0 = get_time() - B3_LT_12 < 1.0
		if not weird and num_unlocked(Unlocks.Mazes) == 1 and R == 1:
			if num_unlocked(U_CAC) == 2 and num_items(I_PK) >= 4 * B3_CELLS_12 * 4 and num_items(I_WS) >= 60:
				fan(b3_job12, 0, d, d, ((2, 1, 1, 1), cl0, True))
			else:
				fan(b3_job12, 0, d, d, ((0,), cl0, False))
			if get_entity_type() != B3_E_CAC:
				go_n(0, 0, n)
			harvest()
			B3_LT_12 = get_time()
			return
		if weird and num_unlocked(Unlocks.Mazes) == 2 and num_items(I_CAC) < 30000 and num_items(I_PK) >= 3 * B3_CELLS_12 * 2 * lvl_mult(U_CAC) and num_items(I_WS) >= 40:
			fan(b3_job12, 0, d, d, ((2, 1, 0), cl0, False))
			if get_entity_type() != B3_E_CAC:
				go_n(0, 0, n)
			harvest()
			B3_LT_12 = get_time()
			return
		wmodes = []
		wm0 = 0
		if weird:
			wm0 = 2
		for _ in range(R):
			wmodes.append(wm0)
		fan(b3_job12, 0, d, d, (wmodes, cl0, False))
		if get_entity_type() != B3_E_CAC:
			go_n(0, 0, n)
		harvest()
		B3_LT_12 = get_time()
		return
	if n == 16 and d == 16:
		can_wat = num_unlocked(U_CAC) >= 3
		cl0 = can_wat and (get_time() - B3_LT_16 < 2.0)
		fan(b3_job16, 0, d, d, (weird, R, can_wat, cl0, num_items(I_WS) >= 480, 0.0))
		if get_entity_type() != B3_E_CAC:
			go_n(0, 0, n)
		harvest()
		B3_LT_16 = get_time()
		return


# ---- mazes -------------------------------------------------------------------------------------

DIRS = [North, East, South, West]
DX = [0, 1, 0, -1]
DY = [1, 0, -1, 0]
BACK = [2, 3, 0, 1]
RDIRS = [South, West, North, East]
# a step's change of cell index (set for the maze's size in mz_explore)
DD = [0, 1, 0, -1]
MAZE_SECS = 90

# ---- shared mazes --------------------------------------------------------------------------
# One maze over the whole field and one drone per start cell (the centres of a grid of blocks).
# Every drone stands on its start before the maze is made, then maps only its own part: a depth
# first walk from its start that stops at other drones' starts and drops whatever hangs off a
# path past the middle between two starts. A fresh maze is a tree, so the cells nearest a start
# along the maze follow from that walk alone and no drone needs anybody else's map: nothing is
# merged, nobody walks out from a leader, and each drone serves as soon as its own walk is done.
# A drone parks at the middle of its cells, goes for the treasure when it lands there (or close
# to its park, racing the owner), and on the way back tries the walls next to its path, since
# every use knocks a few out, then re-plans its shortest ways. A treasure left lying (a cell no
# map covers, from walls knocked out during the walks) is fetched by a drone that knows the cell
# after MZ_RESCUE s, or found by search by the drone of its block after MZ_LOST s. The gold
# count tells everybody when the 300 uses are spent: the owner of the last spot harvests, walks
# to its start and makes the next maze there once the others are back on theirs.

MZ_N = 0
MZ_ME = 0
MZ_PD = {}
MZ_DP = {}
MZ_OWN = {}
MZ_ROOT = 0
MZ_PARK = 0
MZ_CUR = 0
MZ_PATH = {}
MZ_ADJ = {}
MZ_PROBE = {}
MZ_RACE = 4
MZ_LOST = 3.0
MZ_GX = 1
MZ_GY = 1
MZ_WAIT = 3
MZ_RESCUE = 1.0
MZ_PARKING = True
MZ_PARK_MIN = 2
MZ_COST = 0
MZ_GOAL = 0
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
# a maze that pays for two Megafarm levels: the main drone buys the first one mid-maze (MZ_BUY gold),
# then every drone hands half of its cells to a new drone instead of a new maze being made
MZ_BUY = 0
MZ_SPENT = 0
MZ_MD = 0
MZ_KID = None
MERGE_MF = True
# a wall on my map has come down: its shortest ways may leave the tree
MZ_SC = False
MZ_HEAL = True
MZ_HEALN = 24
# with at least this many cells of my own, ways only to my cells and those a race takes me to
MZ_PRX = 24
# for these drone counts (bits: 2, 4, 8, 16) half the drones map the maze, then each hands half
# of its cells (cut at one tree edge, so the halves are even) to a new drone
MZ_HALF = 2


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
	dirs = DIRS
	rdirs = RDIRS
	up = []
	down = []
	da = dp[a]
	db = dp[b]
	if abs(da - db) >= lim:
		return False
	st = 0
	while da > db:
		k = pd[a]
		up.append(rdirs[k])
		a -= dd[k]
		da -= 1
		st += 1
	while db > da:
		k = pd[b]
		down.append(dirs[k])
		b -= dd[k]
		db -= 1
		st += 1
	while a != b:
		st += 2
		if st >= lim:
			return False
		k = pd[a]
		up.append(rdirs[k])
		a -= dd[k]
		k = pd[b]
		down.append(dirs[k])
		b -= dd[k]
	for _d in up:
		move(_d)
	for _d in down[::-1]:
		move(_d)
	return True


def mz_try():
	pass
def mz_seek(tc, chase):
	# depth first toward cell tc, closer steps first; gives up once the treasure leaves tc.
	# Returns the moves made, a simple path from where it started.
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
	# nobody came for spot c on my map: the maps disagree there (a wall that came down while
	# the drones mapped gives two of them different ways round), so c and up to MZ_ADOPT cells
	# joined to it that are not mine become mine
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
			y = x + DD[k]
			if not (y in own) and y in adj and (n != 16 or not (y in MZ_SI)):
				own[y] = True
				q.append(y)


def mz_life(me, goal, stop, st, start_at, park):
	r = mz_life2(me, goal, stop, st, start_at, park)
	if MZ_KID != None:
		wait_for(MZ_KID)
	return r


def mz_life2(me, goal, stop, st, start_at, park):
	global MZ_FULL
	global MZ_LOST
	MZ_FULL = False
	MZ_LOST = 3.0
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
	si = {}
	for i in range(len(st)):
		si[st[i]] = i
	if len(st) < 16:
		MZ_RESCUE = 2.0
		MZ_ADOPT = 4
	else:
		global MZ_SI
		MZ_SI = si
		MZ_RESCUE = 1.0
		MZ_ADOPT = 12
		MZ_RACE = 7
	if max_drones() == 2:
		MZ_RACE = 4
	elif max_drones() == 4 or max_drones() == 8:
		MZ_RACE = 5
	m = LVL_M[num_unlocked(Unlocks.Mazes)]
	cost = n * m
	MZ_COST = cost
	MZ_GOAL = goal
	per = n * n * m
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
		# wait for the maze on my start cell
		e = get_entity_type()
		while e != Entities.Hedge and e != Entities.Treasure:
			e = get_entity_type()
		g0 = num_items(Items.Gold)
		global MZ_UP
		MZ_UP = get_time()
		if get_pos_x() + get_pos_y() * n != root:
			mz_seek(root, False)
		mz_explore3(si)
		r = mz_serve3(goal, per, cost, g0, park)
		while r >= 3:
			if r == 3:
				sp = MZ_SPENT
				goal -= sp
				g0 -= sp
				MZ_MD = max_drones()
				mz_splitq_m(goal, per, cost, g0, park, 2, False)
				MZ_MD = 0
			else:
				mz_splitq_m(goal, per, cost, g0, park, 2, False)
			r = mz_serve3(goal, per, cost, g0, park)
		if r == 0:
			return 0
		act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
		if r == 2:
			# I emptied the maze: make the next one at my start, once the others stand on theirs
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
			# wait for the harvest, then for the next maze (or give up when none comes)
			while num_items(Items.Gold) < g0 + 301 * per and num_items(Items.Gold) < goal:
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
	# what maze_round sets up, for a maze run by the drones of the power round before it
	global MZ_MD
	if MZ_BUY > 0:
		MZ_MD = max_drones()
	else:
		MZ_MD = 0
	stop = get_time() + MAZE_SECS
	n = get_world_size()
	d = min(max_drones(), n * n)
	st = mz_starts(n, d)
	park = MZ_PARKING and d >= MZ_PARK_MIN
	return (goal, stop, st, park)


MZ_G0 = 0
MZ_FULL = False


MZ_DOORS = []


def mz_explore_edges4(me, si, n, cost, goal, ret_state):
	global DD
	dd = [n, 1, -n, -1]
	DD = dd
	dirs = DIRS
	rdirs = RDIRS
	bk = BACK
	dx_v = (0, 1, 0, -1)
	dy_v = (1, 0, -1, 0)
	cx = get_pos_x()
	cy = get_pos_y()
	c = cx + cy * n
	if get_entity_type() == E_TR and num_items(I_GOLD) < goal:
		use_item(I_WS, cost)
	exp_dl = get_time() + 3.4
	h2 = n // 2
	qx = me % 2
	qy = me // 2
	x0 = qx * h2
	x1 = x0 + h2
	y0 = qy * h2
	y1 = y0 + h2
	ost = []
	for _sc in si:
		if si[_sc] != me:
			ost.append((_sc % n, _sc // n, _sc))
	hit_s = {}
	tx = -1
	ty = -1
	bd = 999
	for _ox, _oy, _osc in ost:
		_d = abs(cx - _ox) + abs(cy - _oy)
		if _d < bd:
			bd = _d
			tx = _ox
			ty = _oy
	dp = {c: 0}
	if ret_state:
		pd = {c: -1}
		par = {c: c}
		order = [c]
		adj = {c: []}
	else:
		edges = []
	stack = []
	nodes = [c]
	kids = []
	ks = []
	ks2 = []
	ks3 = []
	for k in range(4):
		if can_move(dirs[k]):
			nc = c + dd[k]
			if nc in dp:
				pass
			elif nc in si:
				dp[nc] = 1
				hit_s[nc] = True
				b0 = bk[k]
				if ret_state:
					pd[nc] = k
					par[nc] = c
					order.append(nc)
					adj[c].append(k)
					adj[nc] = [b0]
				else:
					edges.append((c, k, nc, b0))
			else:
				nx = cx + dx_v[k]
				ny = cy + dy_v[k]
				if nx >= x0 and nx < x1 and ny >= y0 and ny < y1:
					ks3.append(k)
				elif (k == 0 and cy < ty) or (k == 1 and cx < tx) or (k == 2 and cy > ty) or (k == 3 and cx > tx):
					ks2.append(k)
				else:
					ks.append(k)
	if ks2:
		ks += ks2
	if ks3:
		ks += ks3
	kids.append(ks)
	pending = len(ks)
	nd = 0
	while pending > 0 and get_time() < exp_dl:
		ks = kids[-1]
		if ks:
			k = ks.pop()
			pending -= 1
			nc = c + dd[k]
			if nc in dp:
				continue
			move(dirs[k])
			if get_entity_type() == E_TR:
				if num_items(I_GOLD) < goal:
					use_item(I_WS, cost)
			b = bk[k]
			if ret_state:
				adj[c].append(k)
				adj[nc] = [b]
				pd[nc] = k
				par[nc] = c
				order.append(nc)
			else:
				edges.append((c, k, nc, b))
			stack.append(k)
			nodes.append(nc)
			nd += 1
			c = nc
			cx += dx_v[k]
			cy += dy_v[k]
			dp[c] = nd
			ks = []
			ks2 = []
			ks3 = []
			in_x = (cx // h2) == qx
			in_y = (cy // h2) == qy
			_hs = None
			if b != 0 and can_move(North):
				nc = c + n
				if not (nc in dp):
					if nc in si:
						_hs = [(0, nc, 2)]
					elif in_x and (cy + 1) // h2 == qy:
						ks3.append(0)
					elif tx >= 0 and cy < ty:
						ks2.append(0)
					else:
						ks.append(0)
			if b != 1 and can_move(East):
				nc = c + 1
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(1, nc, 3)]
						else:
							_hs.append((1, nc, 3))
					elif in_y and (cx + 1) // h2 == qx:
						ks3.append(1)
					elif tx >= 0 and cx < tx:
						ks2.append(1)
					else:
						ks.append(1)
			if b != 2 and can_move(South):
				nc = c - n
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(2, nc, 0)]
						else:
							_hs.append((2, nc, 0))
					elif in_x and (cy - 1) // h2 == qy:
						ks3.append(2)
					elif tx >= 0 and cy > ty:
						ks2.append(2)
					else:
						ks.append(2)
			if b != 3 and can_move(West):
				nc = c - 1
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(3, nc, 1)]
						else:
							_hs.append((3, nc, 1))
					elif in_y and (cx - 1) // h2 == qx:
						ks3.append(3)
					elif tx >= 0 and cx > tx:
						ks2.append(3)
					else:
						ks.append(3)
			if _hs:
				for _hk, nc, _hb in _hs:
					dp[nc] = nd + 1
					hit_s[nc] = True
					if ret_state:
						pd[nc] = _hk
						par[nc] = c
						order.append(nc)
						adj[c].append(_hk)
						adj[nc] = [_hb]
					else:
						edges.append((c, _hk, nc, _hb))
				tx = -1
				bd = 999
				for _ox, _oy, _osc in ost:
					if not (_osc in hit_s):
						_d = abs(cx - _ox) + abs(cy - _oy)
						if _d < bd:
							bd = _d
							tx = _ox
							ty = _oy
			if ks2:
				ks += ks2
			if ks3:
				ks += ks3
			kids.append(ks)
			pending += len(ks)
		else:
			kids.pop()
			nodes.pop()
			k = stack.pop()
			move(rdirs[k])
			c -= dd[k]
			cx -= dx_v[k]
			cy -= dy_v[k]
			nd -= 1
	doors = []
	for _i in range(len(kids)):
		_u = nodes[_i]
		for _k in kids[_i]:
			_y = _u + dd[_k]
			if not (_y in dp):
				doors.append((_u, _k, _y, bk[_k]))
	if ret_state:
		return (adj, dp, pd, par, order, c, doors)
	return (edges, doors)


def mz_explore_edges(me, si, n, cost, goal, ret_state):
	if len(si) == 4:
		return mz_explore_edges4(me, si, n, cost, goal, ret_state)
	global DD
	dd = [n, 1, -n, -1]
	DD = dd
	dirs = DIRS
	rdirs = RDIRS
	bk = BACK
	c = get_pos_x() + get_pos_y() * n
	if get_entity_type() == E_TR:
		if num_items(I_GOLD) < goal:
			use_item(I_WS, cost)
	dp = {c: 0}
	if ret_state:
		pd = {c: -1}
		par = {c: c}
		order = [c]
		adj = {c: []}
	else:
		edges = []
	stack = []
	kids = []
	ks = []
	for k in range(4):
		if can_move(dirs[k]):
			nc = c + dd[k]
			if nc in dp:
				pass
			elif nc in si:
				dp[nc] = 1
				b0 = bk[k]
				if ret_state:
					pd[nc] = k
					par[nc] = c
					order.append(nc)
					adj[c].append(k)
					adj[nc] = [b0]
				else:
					edges.append((c, k, nc, b0))
			else:
				ks.append(k)
	kids.append(ks)
	pending = len(ks)
	nd = 0
	while pending > 0:
		ks = kids[-1]
		if ks:
			k = ks.pop()
			pending -= 1
			nc = c + dd[k]
			if nc in dp:
				continue
			move(dirs[k])
			if get_entity_type() == E_TR:
				if num_items(I_GOLD) < goal:
					use_item(I_WS, cost)
			b = bk[k]
			if ret_state:
				adj[c].append(k)
				adj[nc] = [b]
				pd[nc] = k
				par[nc] = c
				order.append(nc)
			else:
				edges.append((c, k, nc, b))
			stack.append(k)
			nd += 1
			c = nc
			dp[c] = nd
			ks = []
			hit = False
			tie = False
			_hs = None
			if b != 0 and can_move(North):
				nc = c + n
				if not (nc in dp):
					if nc in si:
						_hs = [(0, nc, 2)]
					else:
						ks.append(0)
			if b != 1 and can_move(East):
				nc = c + 1
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(1, nc, 3)]
						else:
							_hs.append((1, nc, 3))
					else:
						ks.append(1)
			if b != 2 and can_move(South):
				nc = c - n
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(2, nc, 0)]
						else:
							_hs.append((2, nc, 0))
					else:
						ks.append(2)
			if b != 3 and can_move(West):
				nc = c - 1
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(3, nc, 1)]
						else:
							_hs.append((3, nc, 1))
					else:
						ks.append(3)
			if _hs:
				hit = True
				for _hk, nc, _hb in _hs:
					dp[nc] = nd + 1
					if ret_state:
						pd[nc] = _hk
						par[nc] = c
						order.append(nc)
						adj[c].append(_hk)
						adj[nc] = [_hb]
					else:
						edges.append((c, _hk, nc, _hb))
					if si[nc] < me:
						tie = True
			kids.append(ks)
			pending += len(ks)
			if hit:
				h = nd + 1
				L = nd
				while L >= 0 and (2 * L > h or (2 * L == h and tie)):
					pending -= len(kids[L])
					kids[L] = []
					L -= 1
		else:
			kids.pop()
			k = stack.pop()
			move(rdirs[k])
			c -= dd[k]
			nd -= 1
	if ret_state:
		return (adj, dp, pd, par, order, c, [])
	return (edges, [])

def mz_sun_exp(me, goal, stop, st, start_at, park):
	global MZ_G0
	global MZ_UP
	global MZ_N
	n = get_world_size()
	MZ_N = n
	m = LVL_M[num_unlocked(Unlocks.Mazes)]
	cost = n * m
	si = {}
	for i in range(len(st)):
		si[st[i]] = i
	root = st[me]
	go_n(root % n, root // n, n)
	if me == 0:
		if get_entity_type() != Entities.Grass:
			harvest()
		plant(Entities.Bush)
		while get_time() < start_at:
			pass
		use_item(Items.Weird_Substance, cost)
	e = get_entity_type()
	while e != Entities.Hedge and e != Entities.Treasure:
		e = get_entity_type()
	if me == 0:
		MZ_G0 = num_items(Items.Gold)
		MZ_UP = get_time()
	if get_pos_x() + get_pos_y() * n != root:
		mz_seek(root, False)
	return mz_explore_edges(me, si, n, cost, goal, me == 0)


def mz_exp_worker(me, st, n, cost, goal):
	si = {}
	for i in range(len(st)):
		si[st[i]] = i
	root = st[me]
	go_n(root % n, root // n, n)
	e = get_entity_type()
	while e != Entities.Hedge and e != Entities.Treasure:
		e = get_entity_type()
	return mz_explore_edges(me, si, n, cost, goal, False)


def mz_merge_ext(adj, dp, pd, par, order, el, dd):
	added = 0
	q = []
	for c, k, nc, b in el:
		if c in adj:
			ac = adj[c]
			if k in ac:
				continue
			ac.append(k)
		else:
			adj[c] = [k]
		if nc in adj:
			adj[nc].append(b)
		else:
			adj[nc] = [b]
		added += 1
		if c in dp:
			if not (nc in dp):
				dp[nc] = dp[c] + 1
				pd[nc] = k
				par[nc] = c
				order.append(nc)
				q.append(nc)
		elif nc in dp:
			dp[c] = dp[nc] + 1
			pd[c] = b
			par[c] = nc
			order.append(c)
			q.append(c)
	for x in q:
		dx = dp[x] + 1
		for k in adj[x]:
			y = x + dd[k]
			if not (y in dp):
				dp[y] = dx
				pd[y] = k
				par[y] = x
				order.append(y)
				q.append(y)
	return added


def mz_dfs_pocket(cur, u, k0, adj, dp, pd, par, order, own, cnt, cost, goal, flood):
	dd = DD
	dirs = DIRS
	rdirs = RDIRS
	bk = BACK
	mz_walk(cur, u, 9999)
	stk = []
	if k0 >= 0:
		todo = [[k0]]
	else:
		ks0 = []
		for k in range(4):
			if can_move(dirs[k]) and not ((u + dd[k]) in dp):
				ks0.append(k)
		todo = [ks0]
	pend_n = len(todo[0])
	x = u
	added = 0
	while pend_n > 0:
		if len(todo[-1]) > 0:
			k = todo[-1].pop()
			pend_n -= 1
			y = x + dd[k]
			if y in dp:
				continue
			if not move(dirs[k]):
				continue
			if get_entity_type() == E_TR and num_items(I_GOLD) < goal:
				use_item(I_WS, cost)
			if not (x in adj):
				adj[x] = []
			if not (y in adj):
				adj[y] = []
			if not (k in adj[x]):
				adj[x].append(k)
				adj[y].append(bk[k])
			dp[y] = dp[x] + 1
			pd[y] = k
			par[y] = x
			order.append(y)
			if own != None:
				own[y] = True
			if cnt != None:
				cnt[y] = 1
			added += 1
			if flood and len(adj[y]) > 1:
				q = [y]
				for qx in q:
					qdx = dp[qx] + 1
					for qk in adj[qx]:
						qy = qx + dd[qk]
						if not (qy in dp):
							dp[qy] = qdx
							pd[qy] = qk
							par[qy] = qx
							order.append(qy)
							q.append(qy)
			stk.append(k)
			x = y
			ks = []
			for k2 in range(4):
				if k2 != bk[k] and can_move(dirs[k2]) and not ((x + dd[k2]) in dp):
					ks.append(k2)
			todo.append(ks)
			pend_n += len(ks)
		else:
			todo.pop()
			k = stk.pop()
			move(rdirs[k])
			x -= dd[k]
	return (x, added)


def mz_finish_my_doors(cost, goal):
	global MZ_CUR
	global MZ_DOORS
	if not MZ_DOORS:
		return
	own = MZ_OWN
	dp = MZ_DP
	my_d = []
	for u, k, y, b in MZ_DOORS:
		if u in own and not (y in dp):
			my_d.append((u, k, y))
	MZ_DOORS = []
	if not my_d:
		return
	n = MZ_N
	ord_l = MZ_ORD
	cnt = MZ_CNT
	par = MZ_PAR
	cur = MZ_CUR
	added_any = 0
	while len(my_d) > 0:
		best_i = -1
		best_dist = 999999
		cx0 = cur % n
		cy0 = cur // n
		for i in range(len(my_d)):
			u, k, y = my_d[i]
			if not (y in dp):
				_d = abs(u % n - cx0) + abs(u // n - cy0)
				if _d < best_dist:
					best_dist = _d
					best_i = i
		if best_i < 0:
			break
		u, k0, y0 = my_d.pop(best_i)
		if y0 in dp:
			continue
		cur, _a = mz_dfs_pocket(cur, u, k0, MZ_ADJ, dp, MZ_PD, par, ord_l, own, cnt, cost, goal, False)
		added_any += _a
	MZ_CUR = cur
	if added_any > 0:
		for _cx in ord_l:
			cnt[_cx] = 1
		for _cx in ord_l[:0:-1]:
			_px = par[_cx]
			if _px in cnt:
				cnt[_px] += cnt[_cx]
		mz_park()


def mz_wait_and_solve(r0, hs_sc, n, cost, goal):
	adj, dp, pd, par, order, cur, doors = r0
	dd = DD
	dirs = DIRS
	rdirs = RDIRS
	ecnt = len(order) - 1
	all_doors = doors[:]
	pend = []
	for _hp in hs_sc:
		pend.append(_hp[0])
	while len(pend) > 0:
		next_p = []
		for h in pend:
			if has_finished(h):
				res = wait_for(h)
				if res != None:
					el, drs = res
					ecnt += mz_merge_ext(adj, dp, pd, par, order, el, dd)
					for _dr in drs:
						all_doors.append(_dr)
			else:
				next_p.append(h)
		pend = next_p
		if len(pend) == 0:
			break
		t = measure()
		if t == None:
			for h in pend:
				res = wait_for(h)
				if res != None:
					el, drs = res
					ecnt += mz_merge_ext(adj, dp, pd, par, order, el, dd)
					for _dr in drs:
						all_doors.append(_dr)
			break
		tc = t[0] + t[1] * n
		if tc in dp:
			a = cur
			b = tc
			da = dp[a]
			db = dp[b]
			up = []
			dn = []
			while da > db:
				k = pd[a]
				up.append(k)
				a -= dd[k]
				da -= 1
			while db > da:
				k = pd[b]
				dn.append(k)
				b -= dd[k]
				db -= 1
			while a != b:
				k = pd[a]
				up.append(k)
				a -= dd[k]
				k = pd[b]
				dn.append(k)
				b -= dd[k]
			abt = False
			_rem_st = len(up) + len(dn)
			for k in up:
				if measure() != t:
					abt = True
					break
				if _rem_st > 3:
					_ad = True
					for _h0 in pend:
						if not has_finished(_h0):
							_ad = False
							break
					if _ad:
						abt = True
						break
				_rem_st -= 1
				move(rdirs[k])
				cur -= dd[k]
			if not abt:
				for k in dn[::-1]:
					if measure() != t:
						abt = True
						break
					if _rem_st > 3:
						_ad = True
						for _h0 in pend:
							if not has_finished(_h0):
								_ad = False
								break
						if _ad:
							abt = True
							break
					_rem_st -= 1
					move(dirs[k])
					cur += dd[k]
			if cur == tc and measure() == t:
				if num_items(I_GOLD) < goal:
					use_item(I_WS, cost)
					while measure() == t:
						pass
	bridges = []
	open_d = []
	for u, k, y, b in all_doors:
		if u in adj and y in adj:
			bridges.append((u, k, y, b))
		else:
			open_d.append((u, k, y, b))
	if bridges:
		ecnt += mz_merge_ext(adj, dp, pd, par, order, bridges, dd)
	return (adj, dp, pd, par, order, cur, ecnt, open_d)


def mz_finalize_merged(st_m, n, cost, goal):
	global MZ_N
	global DD
	global MZ_ADJ
	global MZ_OWN
	global MZ_SC
	global MZ_PROBE
	global MZ_LAZY
	global MZ_PATH
	global MZ_PD
	global MZ_DP
	global MZ_ROOT
	global MZ_PARK
	global MZ_CUR
	global MZ_CNT
	global MZ_PAR
	global MZ_ORD
	global MZ_LOST
	global MZ_FULL
	global MZ_DOORS
	adj, dp, pd, par, order, cur, ecnt, open_d = st_m
	MZ_N = n
	DD = [n, 1, -n, -1]
	nn = n * n
	root = order[0]
	_tlen = len(adj)
	if n == 8:
		_tlen = nn
	else:
		_dc = 0
		_sd0 = {}
		for _u0, _k0, _y0, _b0 in open_d:
			if _u0 in dp and not (_y0 in dp) and not (_y0 in _sd0):
				_sd0[_y0] = True
				_dc += 1
		if _dc < 1:
			_dc = 1
		_need_t = nn - 14 * _dc
		if _need_t > 128:
			_need_t = 128
		if _tlen < _need_t:
			_tlen = _need_t
	if len(order) < _tlen:
		MZ_PD = pd
		MZ_DP = dp
		while len(order) < _tlen:
			best_u = -1
			best_k = -1
			best_d = 999999
			cx0 = cur % n
			cy0 = cur // n
			for u, k, y, b in open_d:
				if u in dp and not (y in dp):
					_d = abs(u % n - cx0) + abs(u // n - cy0)
					if _d < best_d:
						best_d = _d
						best_u = u
						best_k = k
			if best_u < 0:
				break
			cur, _a = mz_dfs_pocket(cur, best_u, best_k, adj, dp, pd, par, order, None, None, cost, goal, True)
			ecnt += _a
		if len(order) < _tlen:
			tried = {}
			repaired = True
			while len(order) < _tlen and repaired:
				repaired = False
				for u in order:
					if u in tried:
						continue
					ux = u % n
					uy = u // n
					if (uy < n - 1 and not ((u + n) in dp)) or (ux < n - 1 and not ((u + 1) in dp)) or (uy > 0 and not ((u - n) in dp)) or (ux > 0 and not ((u - 1) in dp)):
						tried[u] = True
						cur, _a = mz_dfs_pocket(cur, u, -1, adj, dp, pd, par, order, None, None, cost, goal, True)
						if _a > 0:
							ecnt += _a
							repaired = True
						if len(order) >= _tlen:
							break
	rem_d = []
	seen_d = {}
	for u, k, y, b in open_d:
		if u in dp and not (y in dp) and not (y in seen_d):
			seen_d[y] = True
			rem_d.append((u, k, y, b))
	cnt = {}
	for x in order:
		cnt[x] = 1
	for x in order[:0:-1]:
		cnt[par[x]] += cnt[x]
	MZ_DOORS = rem_d
	MZ_ADJ = adj
	MZ_OWN = dp
	MZ_SC = ecnt > len(order) - 1
	MZ_PROBE = {}
	MZ_LAZY = True
	MZ_PATH = {}
	MZ_PD = pd
	MZ_DP = dp
	MZ_ROOT = root
	MZ_PARK = root
	MZ_CUR = cur
	MZ_CNT = cnt
	MZ_PAR = par
	MZ_ORD = order
	MZ_LOST = 0
	MZ_FULL = True


def mz_splitq_m(goal, per, cost, g0, park, q, keep_md):
	global MZ_OWN
	global MZ_KID
	global MZ_BUY
	global MZ_ME
	global MZ_MD
	global MZ_LOST
	global MZ_ROOT
	global MZ_CNT
	global MZ_ORD
	n = MZ_N
	par = MZ_PAR
	root = MZ_ROOT
	ord_l = MZ_ORD
	while q > 1:
		f = max_drones() - num_drones() + 1
		if q > f:
			q = f
			if q <= 1:
				break
		cn = MZ_CNT
		tot = len(ord_l)
		best = -1
		bv = 999999999
		j0 = q // 2
		targ = j0 * tot // q
		bi = -1
		_oi = 1
		for x in ord_l[1:]:
			v = abs(cn[x] - targ)
			if v < bv:
				bv = v
				best = x
				bi = _oi
			_oi += 1
		bj = j0
		if q > 2 and bv * 10 > tot:
			q2 = 2 * q
			t2 = 2 * tot
			qm = q - 1
			bv2 = 999999999
			_oi = 1
			for x in ord_l[1:]:
				c = cn[x]
				jc = (q2 * c + tot) // t2
				if jc < 1:
					jc = 1
				elif jc > qm:
					jc = qm
				v = abs(q * c - jc * tot) * 32 + abs(2 * jc - q)
				if v < bv2:
					bv2 = v
					best = x
					bi = _oi
					bj = jc
				_oi += 1
		if best < 0:
			break
		sub = {best: True}
		sub_ord = [best]
		rest_ord = ord_l[:bi]
		for x in ord_l[bi + 1:]:
			if par[x] in sub:
				sub[x] = True
				sub_ord.append(x)
			else:
				rest_ord.append(x)
		ts = len(sub)
		y = par[best]
		while True:
			cn[y] -= ts
			if y == root:
				break
			y = par[y]
		side = True
		if q == 2:
			ts2 = measure()
			if ts2 != None:
				tc2 = ts2[0] + ts2[1] * n
				if tc2 in sub:
					side = False
				else:
					side = True
		elif MZ_CUR in sub:
			side = False
		if side:
			MZ_OWN = sub
			MZ_ORD = sub_ord
			MZ_ROOT = best
			j_kid = bj
		else:
			if q - bj == 1:
				rest = {}
				for _rx in rest_ord:
					rest[_rx] = True
				MZ_OWN = rest
			MZ_ORD = rest_ord
			j_kid = q - bj
		k_buy = MZ_BUY
		k_me = MZ_ME
		k_md = MZ_MD
		MZ_BUY = 0
		MZ_ME = 1
		MZ_LOST = 0
		if not keep_md:
			MZ_MD = 0
		w = MZ_KID
		MZ_KID = None
		h = spawn_drone(mz_kidq_m, goal, per, cost, g0, park, j_kid, w, keep_md)
		MZ_BUY = k_buy
		MZ_ME = k_me
		MZ_MD = k_md
		MZ_ROOT = root
		if h == None:
			MZ_KID = w
			MZ_ORD = ord_l
			break
		MZ_KID = h
		if side:
			ord_l = rest_ord
			MZ_ORD = rest_ord
			q -= bj
		else:
			MZ_OWN = sub
			ord_l = sub_ord
			MZ_ORD = sub_ord
			MZ_ROOT = best
			root = best
			q = bj
	_fo = {}
	for _fx in ord_l:
		_fo[_fx] = True
	MZ_OWN = _fo
	mz_park()


def mz_kidq_m(goal, per, cost, g0, park, q, w, keep_md):
	global MZ_MD
	global MZ_RACE
	if not keep_md:
		MZ_MD = 0
	if q > 1:
		mz_splitq_m(goal, per, cost, g0, park, q, keep_md)
	else:
		mz_park()
	mz_finish_my_doors(cost, goal)
	r = mz_serve3(goal, per, cost, g0, park)
	while r >= 3:
		if r == 3:
			sp = MZ_SPENT
			goal -= sp
			g0 -= sp
			MZ_MD = 0
			MZ_RACE = 4
			mz_splitq_m(goal, per, cost, g0, park, 2, False)
		else:
			mz_splitq_m(goal, per, cost, g0, park, 2, False)
		r = mz_serve3(goal, per, cost, g0, park)
	if MZ_KID != None:
		wait_for(MZ_KID)
	if w != None:
		wait_for(w)
	return r


def mz_after_exp_live(r0, hs_sc, goal, stop, d, park):
	global MZ_FULL
	global MZ_LOST
	global MZ_RESCUE
	global MZ_RACE
	global MZ_ADOPT
	global MZ_MD
	global MZ_ME
	global MZ_COST
	global MZ_GOAL
	global MZ_KID
	n = get_world_size()
	m = LVL_M[num_unlocked(Unlocks.Mazes)]
	cost = n * m
	per = n * n * m
	MZ_COST = cost
	MZ_GOAL = goal
	MZ_ME = 0
	MZ_KID = None
	if d < 16:
		MZ_RESCUE = 2.0
		MZ_ADOPT = 0
	else:
		MZ_RESCUE = 1.2
		MZ_ADOPT = 0
	if max_drones() == 2:
		MZ_RACE = 4
	elif max_drones() == 4:
		MZ_RACE = 7
	elif max_drones() == 8:
		MZ_RACE = 4
	else:
		MZ_RACE = 5
	g0 = MZ_G0
	st_m = mz_wait_and_solve(r0, hs_sc, n, cost, goal)
	if num_items(I_GOLD) >= goal:
		_e0 = get_entity_type()
		if _e0 == E_HEDGE or _e0 == E_TR:
			harvest()
		return 0
	mz_finalize_merged(st_m, n, cost, goal)
	keep_md = MZ_BUY > 0
	if keep_md:
		MZ_MD = max_drones()
	else:
		MZ_MD = 0
	mz_splitq_m(goal, per, cost, g0, park, d, keep_md)
	mz_finish_my_doors(cost, goal)
	r = mz_serve3(goal, per, cost, g0, park)
	while r >= 3:
		if r == 3:
			sp = MZ_SPENT
			goal -= sp
			g0 -= sp
			MZ_MD = 0
			MZ_RACE = 4
			mz_splitq_m(goal, per, cost, g0, park, 2, False)
		else:
			mz_splitq_m(goal, per, cost, g0, park, 2, False)
		r = mz_serve3(goal, per, cost, g0, park)
	if MZ_KID != None:
		wait_for(MZ_KID)
		MZ_KID = None
	_e0 = get_entity_type()
	if _e0 == E_HEDGE or _e0 == E_TR:
		harvest()
	MZ_FULL = False
	MZ_LOST = 3.0
	if r != 0 and num_items(I_GOLD) < goal and get_time() < stop:
		finds = (goal - num_items(I_GOLD)) // per + 1
		if num_items(I_WS) >= cost * (min(finds, 300) + 1):
			maze_round(n, goal)
	return r


def maze_round(s, goal):
	global MZ_MD
	global MZ_G0
	global MZ_UP
	global MZ_FULL
	stop = get_time() + MAZE_SECS
	n = get_world_size()
	d = min(max_drones(), n * n)
	park = d >= 2
	st = mz_starts(n, d)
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
	act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
	if d == 1 or d > 4:
		MZ_FULL = False
		MZ_MD = 0
		if MZ_BUY > 0:
			MZ_MD = max_drones()
		clear()
		if num_items(Items.Power) > 0:
			act = act * 0.55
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
		_e0 = get_entity_type()
		if _e0 == E_HEDGE or _e0 == E_TR:
			harvest()
		return
	m = LVL_M[num_unlocked(Unlocks.Mazes)]
	cost = n * m
	si = {}
	for i in range(len(st)):
		si[st[i]] = i
	clear()
	if num_items(Items.Power) > 0:
		act = act * 0.50
	t = get_time()
	ready = t
	hs = []
	for j in range(len(idx)):
		i = idx[j]
		h = spawn_drone(mz_exp_worker, i, st, n, cost, goal)
		if h != None:
			hs.append((h, False))
		ready = max(ready, t + act * (j + 0.5 + dist[i]))
	ready = max(ready, get_time() + act * dist[0])
	root = st[0]
	go_n(root % n, root // n, n)
	plant(Entities.Bush)
	while get_time() < ready:
		pass
	use_item(Items.Weird_Substance, cost)
	MZ_G0 = num_items(Items.Gold)
	MZ_UP = get_time()
	r0 = mz_explore_edges(0, si, n, cost, goal, True)
	mz_after_exp_live(r0, hs, goal, stop, d, park)

# ---- dinosaur snake (dinosaurs.py, whole field) ------------------------------------------------

FREE_LIMIT = 30
M6_LIN_CAP = 14
M6_LIN_STEP = 32
M6_MAX_FALL = 0
M6_READY = False

PLAN = True
ROOM = 1
SN = 0
SS = 0
K2 = 86
HALVES = False
IDX = []
PX = []
PY = []
NEXT = []
NB = []
WALK = []
EDGES = []
occ = []
hist = []
fills2 = [0]
NB2 = []
COR = []
MT = []
MT2 = []
ORD = []
vis2 = []
bad = []
SPLITS = 0
FALLS = 0








def mz_explore3(si):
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
		if max_drones() == 1:
			nn = n * n
			nn_n = nn - n
			n1 = n - 1
			adj = []
			pd = []
			dp = []
			prb = []
			for i in range(nn):
				adj.append([])
				pd.append(-1)
				dp.append(-1)
				prb.append(None)
			_t0 = measure()
			_tc0 = -1
			_tx0 = -1
			_ty0 = -1
			if _t0 != None:
				_tx0, _ty0 = _t0
				_tc0 = _tx0 + _ty0 * n
				if c == _tc0:
					use_item(I_WS, MZ_COST)
					_t0 = measure()
					if _t0:
						_tx0, _ty0 = _t0
						_tc0 = _tx0 + _ty0 * n
					else:
						_tc0 = -1
			ks = []
			ks2 = []
			pr = []
			_cx = c % n
			_cy = c // n
			for _k in (0, 1, 2, 3):
				_d = dirs[_k]
				if can_move(_d):
					if (_k == 0 and _cy < _ty0) or (_k == 1 and _cx < _tx0) or (_k == 2 and _cy > _ty0) or (_k == 3 and _cx > _tx0):
						ks2.append(_k)
					else:
						ks.append(_k)
				elif (_k == 0 and c < nn_n) or (_k == 1 and _cx < n1) or (_k == 2 and c >= n) or (_k == 3 and _cx > 0):
					pr.append((_d, rdirs[_k], c + dd[_k]))
			if ks2:
				ks += ks2
			if pr:
				prb[c] = pr
			kids.append(ks)
			dp[c] = 0
			pd[c] = (c, North, North)
			vis_n = 1
			nd = 0
			while vis_n < nn:
				ks = kids[-1]
				if ks:
					k = ks.pop()
					nc = c + dd[k]
					if dp[nc] >= 0:
						continue
					_fd = dirs[k]
					move(_fd)
					if nc == _tc0:
						use_item(I_WS, MZ_COST)
						_t0 = measure()
						if _t0:
							_tx0, _ty0 = _t0
							_tc0 = _tx0 + _ty0 * n
						else:
							_tc0 = -1
							_tx0 = -1
					_rd = rdirs[k]
					stack.append((_rd, c))
					nd += 1
					adj[c].append((nc, _rd, _fd))
					b = bk[k]
					adj[nc].append((c, _fd, _rd))
					pd[nc] = (c, _rd, _fd)
					c = nc
					dp[c] = nd
					vis_n += 1
					ks = []
					ks2 = []
					pr = []
					_cx = c % n
					_cy = c // n
					if b != 0:
						if can_move(North):
							if dp[c + n] < 0:
								if _cy < _ty0:
									ks2.append(0)
								else:
									ks.append(0)
							else:
								pr.append((North, South, c + n))
						elif c < nn_n:
							pr.append((North, South, c + n))
					if b != 1:
						if can_move(East):
							if dp[c + 1] < 0:
								if _cx < _tx0:
									ks2.append(1)
								else:
									ks.append(1)
							else:
								pr.append((East, West, c + 1))
						elif _cx < n1:
							pr.append((East, West, c + 1))
					if b != 2:
						if can_move(South):
							if dp[c - n] < 0:
								if _cy > _ty0:
									ks2.append(2)
								else:
									ks.append(2)
							else:
								pr.append((South, North, c - n))
						elif c >= n:
							pr.append((South, North, c - n))
					if b != 3:
						if can_move(West):
							if dp[c - 1] < 0:
								if _cx > _tx0:
									ks2.append(3)
								else:
									ks.append(3)
							else:
								pr.append((West, East, c - 1))
						elif _cx > 0:
							pr.append((West, East, c - 1))
					if ks2:
						ks += ks2
					if pr:
						prb[c] = pr
					kids.append(ks)
				else:
					kids.pop()
					_rd, c = stack.pop()
					move(_rd)
					nd -= 1
			MZ_ADJ = adj
			MZ_PD = pd
			MZ_DP = dp
			MZ_PROBE = prb
			MZ_CUR = c
			MZ_ROOT = root
			MZ_PARK = root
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
	while pending > 0:
		ks = kids[-1]
		if ks:
			k = ks.pop()
			pending -= 1
			nc = c + dd[k]
			if nc in dp:
				continue
			move(dirs[k])
			if get_entity_type() == E_TR:
				if num_items(I_GOLD) < MZ_GOAL:
					use_item(I_WS, MZ_COST)
			stack.append((rdirs[k], c, cx, cy))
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
			_hs = None
			if b != 0 and can_move(North):
				nc = c + n
				if not (nc in dp):
					if nc in si:
						_hs = [(0, nc, 2)]
					elif cy < 0:
						ks2.append(0)
					else:
						ks.append(0)
			if b != 1 and can_move(East):
				nc = c + 1
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(1, nc, 3)]
						else:
							_hs.append((1, nc, 3))
					elif cx < 0:
						ks2.append(1)
					else:
						ks.append(1)
			if b != 2 and can_move(South):
				nc = c - n
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(2, nc, 0)]
						else:
							_hs.append((2, nc, 0))
					elif cy > 0:
						ks2.append(2)
					else:
						ks.append(2)
			if b != 3 and can_move(West):
				nc = c - 1
				if not (nc in dp):
					if nc in si:
						if _hs == None:
							_hs = [(3, nc, 1)]
						else:
							_hs.append((3, nc, 1))
					elif cx > 0:
						ks2.append(3)
					else:
						ks.append(3)
			if _hs:
				hit = True
				for _hk, nc, _hb in _hs:
					pd[nc] = _hk
					dp[nc] = nd + 1
					adj[c].append(_hk)
					adj[nc] = [_hb]
					found.append(nc)
					if si[nc] < me:
						tie = True
			if ks2:
				if away12:
					ks = ks2 + ks
				else:
					ks += ks2
			kids.append(ks)
			pending += len(ks)
			if hit:
				h = nd + 1
				L = nd
				while L >= 0 and (2 * L > h or (2 * L == h and tie)):
					pending -= len(kids[L])
					kids[L] = []
					L -= 1
		else:
			kids.pop()
			_rd, c, cx, cy = stack.pop()
			move(_rd)
			nd -= 1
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
	own_o = []
	for x in order[1:]:
		if par[x] in own and not (x in cut):
			own[x] = True
			cnt[x] = 1
			own_o.append(x)
	for x in own_o[::-1]:
		cnt[par[x]] += cnt[x]
	half = len(own) // 2
	park = root
	pdp = 0
	for x in own_o:
		if cnt[x] > half:
			dx = dp[x]
			if dx > pdp:
				pdp = dx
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
	MZ_ORD = own_o








U_TAB = None
U_TAB_D = None
BGT = None


def cyc_rep(arr):
	a = arr + arr
	a = a + a
	a = a + a
	a = a + a
	return a

def cyc_chunk(lo, hi):
	S = SS
	nb = NB2
	drs = DIRS
	ed = []
	nx = []
	d1 = []
	w1 = []
	d2 = []
	w2 = []
	for i in range(lo, hi):
		row = nb[i]
		ds = []
		ws = []
		ts = []
		for k in range(4):
			c = row[k]
			if c < 256:
				d = c - i
				if d < 0:
					d += S
				pos = len(ds)
				ds.append(d)
				ws.append(drs[k])
				ts.append(c)
				while pos > 0 and ds[pos] > ds[pos - 1]:
					td = ds[pos]
					ds[pos] = ds[pos - 1]
					ds[pos - 1] = td
					tw = ws[pos]
					ws[pos] = ws[pos - 1]
					ws[pos - 1] = tw
					tt = ts[pos]
					ts[pos] = ts[pos - 1]
					ts[pos - 1] = tt
					pos -= 1
				if d == 1:
					nx.append(drs[k])
		e_l = []
		for q in range(len(ds)):
			tc = ts[q]
			tw = ws[q]
			if tw == North:
				d0 = 2
			elif tw == East:
				d0 = 3
			elif tw == South:
				d0 = 0
			else:
				d0 = 1
			nb_c = NB2[tc]
			cor_c = COR[tc]
			e_l.append((ds[q], tc, tw, nb_c[(d0 + 1) % 4], nb_c[(d0 + 2) % 4], nb_c[(d0 + 3) % 4], cor_c[(d0 + 1) % 4], cor_c[(d0 + 2) % 4]))
		ed.append(e_l)
		b1 = 1000000
		b1w = 0
		b2 = 1000000
		b2w = 0
		for q in range(len(ds)):
			dv = ds[q]
			if dv != 1 and dv != S - 1:
				if b1 == 1000000:
					b1 = dv
					b1w = ws[q]
				b2 = dv
				b2w = ws[q]
		if b1 == b2:
			b1 = 256
		d1.append(b1)
		w1.append(b1w)
		d2.append(b2)
		w2.append(b2w)
	return [nx, d1, w1, d2, w2, ed]

def cyc_ut(lo_lp, hi_lp, base):
	out = []
	out_d = []
	ap = out.append
	apd = out_d.append
	for lp in range(lo_lp, hi_lp):
		b = lp * 256
		b2 = b + 2
		for d_nx, u1, sd2, swm, d_sw2, st2, sd1, d_sw1, st1, kg2, ksw2 in base:
			ap((d_nx, u1 + b, sd2 + b, swm + b, d_sw2, st2 + b, sd1 + b, d_sw1, st1 + b, kg2 + b, ksw2 + b))
			apd((d_nx, u1 + b, sd2 + b2, swm + b2, d_sw2, st2 + b, sd1 + b2, d_sw1, st1 + b, 0, 0))
	return (out, out_d)

def cyc_tables(a, b):
	if a == 1:
		return list(range(2048))
	if a == 2:
		nbd = ([], [], [], [])
		for _e in NB2:
			nbd[0].append(_e[0])
			nbd[1].append(_e[1])
			nbd[2].append(_e[2])
			nbd[3].append(_e[3])
		return (None, nbd)
	S = SS
	q = S // 8
	hm = spawn_drone(cyc_tables, 2, 0)
	hcs = []
	for a0, b0 in ((q, 2 * q), (2 * q, 3 * q), (3 * q, 4 * q), (4 * q, 5 * q), (5 * q, 6 * q), (6 * q, 7 * q), (7 * q, S)):
		hcs.append((spawn_drone(cyc_chunk, a0, b0), a0, b0))
	nx, d1, w1, d2, w2, ed = cyc_chunk(0, q)
	for hc, a0, b0 in hcs:
		if hc != None:
			c1 = wait_for(hc)
		else:
			c1 = cyc_chunk(a0, b0)
		nx = nx + c1[0]
		d1 = d1 + c1[1]
		w1 = w1 + c1[2]
		d2 = d2 + c1[3]
		w2 = w2 + c1[4]
		ed = ed + c1[5]
	g = []
	for i in range(S):
		g.append(0)
	m = 1000000
	for q in range(2 * S - 1, -1, -1):
		i = q % S
		m += 1
		if d2[i] < m:
			m = d2[i]
		g[i] = m
	swm = (256,256,256,256,256,256,256,256,231,230,229,228,227,226,225,241,223,247,246,245,244,243,242,256,199,198,197,196,195,194,193,241,191,247,246,245,244,243,242,256,167,166,165,164,163,162,161,241,159,247,246,245,244,243,242,256,135,134,133,132,131,130,129,241,127,247,246,245,244,243,242,256,103,102,101,100,99,98,97,241,95,247,246,245,244,243,242,256,71,70,69,68,67,66,65,241,63,247,246,245,244,243,242,256,39,38,37,36,35,34,33,241,31,247,246,245,244,243,242,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,231,230,229,228,227,226,225,241,223,247,246,245,244,243,242,256,199,198,197,196,195,194,193,241,191,247,246,245,244,243,242,256,167,166,165,164,163,162,161,241,159,247,246,245,244,243,242,256,135,134,133,132,131,130,129,241,127,247,246,245,244,243,242,256,103,102,101,100,99,98,97,241,95,247,246,245,244,243,242,256,71,70,69,68,67,66,65,241,63,247,246,245,244,243,242,256,39,38,37,36,35,34,33,241,31,247,246,245,244,243,242,256,256,256,256,256,256,256,256,256)
	base = []
	for i in range(S):
		base.append((nx[i], i + 1, i + d2[i] - 256, i + swm[i] - 256, w2[i], i + d2[i], i + d1[i] - 256, w1[i], i + d1[i], i + g[i], i + swm[i]))
	hs = []
	for a0, b0 in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)):
		hs.append((spawn_drone(cyc_ut, a0, b0, base), a0, b0))
	u_tab, u_tab_d = cyc_ut(0, 1, base)
	nx_e = cyc_rep(nx)
	nx_m = [nx[255]] + nx_e
	for h, a0, b0 in hs:
		if h != None:
			_r = wait_for(h)
		else:
			_r = cyc_ut(a0, b0, base)
		u_tab = u_tab + _r[0]
		u_tab_d = u_tab_d + _r[1]
	if hm != None:
		m256, nbd = wait_for(hm)
	else:
		m256, nbd = cyc_tables(2, 0)
	return [u_tab, nx_m, nx_e, nx, ed, m256, nbd, u_tab_d]


def get_tables():
	global BGT
	global U_TAB
	global NEXT
	global WALK
	if BGT != None:
		r = wait_for(BGT)
		BGT = None
		global NXM_E
		global NEXT0
		global EDGES
		global U_TAB_D
		U_TAB = r[0]
		U_TAB_D = r[7]
		NXM_E = r[1]
		NEXT = r[2]
		NEXT0 = r[3]
		global MOD256
		global NB_D
		EDGES = r[4]
		MOD256 = r[5]
		NB_D = r[6]
		if not HALVES and M6_RBY == None and M6_BLK_BG == None:
			global M6_BLK_BG
			M6_BLK_BG = spawn_drone(m6_blk_setup)
		if HALVES:
			WALK = []
			for i in range(2 * SS):
				WALK.append(NEXT[i % SS])


DINO_BG = [False]



M6_BLK_BG = None
M6_RBY = None
M6_RPOS = None
M6_CBY = None
M6_CPOS = None
M6_CELLT = None

def m6_path_to_dirs(arr):
	nn = len(arr)
	bt = []
	b = 16
	while b < nn:
		bt.append(arr[b:])
		b += 16
	bt.append(NOM)
	return bt

def m6_mk_pf(arr):
	nn = len(arr)
	pf = [NOM]
	b = 16
	while b <= nn:
		pf.append(arr[:b])
		b += 16
	return pf

def m6_mk_exact_sf(arr):
	nn = len(arr)
	bt = [arr]
	for b in range(1, nn):
		bt.append(arr[b:])
	bt.append(NOM)
	return bt

def m6_mk_exact_pf(arr):
	nn = len(arr)
	pf = [NOM]
	for b in range(1, nn):
		pf.append(arr[:b])
	pf.append(arr)
	return pf

def m6_dec2(s, pad_len):
	d = {'-':-1,'a':0,'b':1,'c':2,'d':3,'e':4,'f':5,'g':6,'h':7,'i':8,'j':9,'k':10,'l':11,'m':12,'n':13,'o':14,'p':15,'q':16,'r':17,'s':18,'t':19,'u':20,'v':21,'w':22,'x':23,'y':24,'z':25,'A':26,'B':27,'C':28,'D':29,'E':30,'F':31,'G':32,'H':33,'I':34,'J':35,'K':36,'L':37,'M':38,'N':39,'O':40,'P':41,'Q':42,'R':43}
	n = {'0':0,'1':1,'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9}
	neg = [-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1]
	neg = neg + neg
	neg = neg + neg + neg
	rw = []
	cur = []
	cnt = 0
	for ch in s:
		if ch in n:
			cnt = cnt * 10 + n[ch]
		elif ch == ';':
			if pad_len and len(cur) < pad_len:
				cur = cur + neg[:pad_len - len(cur)]
			rw.append(cur)
			cur = []
		else:
			v = d[ch]
			if cnt:
				if v == -1:
					cur = cur + neg[:cnt]
				else:
					for _k in range(cnt):
						cur.append(v)
				cnt = 0
			else:
				cur.append(v)
	if pad_len and len(cur) < pad_len:
		cur = cur + neg[:pad_len - len(cur)]
	rw.append(cur)
	return rw

def m6_mk_str(s, pos, ci, dm):
	d1 = []
	d2 = []
	a1 = d1.append
	a2 = d2.append
	idx = 0
	for ch in s:
		dc, w1, w2 = dm[ch]
		ci += dc
		idx += 1
		a1(w1)
		a2(w2)
		pos[ci] = idx
	return [d1, d2, pos]

def m6_blk_worker(tasks):
	dmr = (
		{'E':(4,West,East),'W':(-4,East,West),'N':(1,North,South),'S':(-1,South,North)},
		{'E':(8,West,East),'W':(-8,East,West),'N':(1,North,South),'S':(-1,South,North)},
		{'E':(12,West,East),'W':(-12,East,West),'N':(1,North,South),'S':(-1,South,North)},
	)
	dmc = (
		{'E':(4,East,West),'W':(-4,West,East),'N':(1,North,South),'S':(-1,South,North)},
		{'E':(8,East,West),'W':(-8,West,East),'N':(1,North,South),'S':(-1,South,North)},
	)
	z16 = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
	z32 = z16 + z16
	z64 = z32 + z32
	z96 = z64 + z32
	z128 = z64 + z64
	zr = (z32, z64, z96)
	zc = (z64, z128, z128)
	ci_c = (28, 56, 60)
	out = []
	for tk in tasks:
		knd = tk[0]
		if knd == 0:
			j = tk[1]
			m = tk[2]
			dl, dr, rp = m6_mk_str(tk[3], zr[j] + [], 0, dmr[j])
			sl = j + 1
			s32 = 32 * sl
			if j == 0:
				sfl = m6_mk_exact_sf(dl)
				sfr = m6_mk_exact_sf(dr)
				pfl = m6_mk_exact_pf(dl)
				pfr = m6_mk_exact_pf(dr)
				sk = 0
			else:
				sfl = m6_path_to_dirs(dl)
				sfr = m6_path_to_dirs(dr)
				pfl = None
				pfr = None
				sk = -1
			out.append([0, j, m, (dl, sfl, pfl, rp, North, s32, sl, sk, m), (dl, sfl, pfl, rp, East, s32, sl, sk, m), (dr, sfr, pfr, rp, South, s32, sl, sk, m), (dr, sfr, pfr, rp, West, s32, sl, sk, m), rp])
		elif knd == 1:
			ct = tk[1]
			m = tk[2]
			dm_c = dmc[0]
			if ct > 0:
				dm_c = dmc[1]
			d1, d2, rp = m6_mk_str(tk[3], zc[ct] + [], ci_c[ct], dm_c)
			sl = 2
			s32 = 64
			if ct > 0:
				sl = 3
				s32 = 96
			ck1 = 2 * ct + 1
			ck2 = ck1 + 1
			out.append([1, ct, m, (d1, m6_path_to_dirs(d1), None, rp, South, s32, sl, ck1, m), (d2, m6_path_to_dirs(d2), None, rp, North, s32, sl, ck2, m), rp])
		else:
			out.append([2, tk[1], tk[2], m6_dec2(tk[3], tk[4])])
	return out

def m6_blk_setup():
	global M6_BEST_M
	global M6_DVS
	global M6_TBS
	global M6_DVC
	global M6_TBC
	global M6_CBEST
	global M6_MOD8
	global M6_PAIR2
	M6_BEST_M = ((0,2,2,0,0,9,2,1,0,12,2,1,0,23,2,1,0,3,2,1,0,7,2,1,0,25,2,1,0,0,1,1),(0,0,0,0,0,6,6,0,12,0,0,0,0,26,6,12,12,1,1,1,1,26,7,12,12,2,2,2,2,29,8,12,12,17,17,3,3,28,9,12,12,23,25,4,4,14,10,12,12,23,23,5,5,23,11,12,12,12,12,12,12,12,12,12),(0,0,0,0,0,0,0,0,0,6,6,0,12,0,0,0,0,0,0,0,0,6,6,12,12,1,43,1,1,1,1,1,1,32,7,12,12,0,43,2,2,2,2,2,2,32,8,12,12,0,24,24,24,16,16,3,3,32,9,12,12,29,19,36,36,36,36,4,4,14,10,12,12,29,19,19,19,19,19,5,5,29,11,12,12,12,12,12,12,12,12,12,12,12,12,12))
	M6_TBS = (((0,2,2,0,0,9,2,1,0,12,2,1,0,23,2,1,0,3,2,1,0,7,2,1,0,25,2,1,0,0,1,1),(0,20,20,0,0,20,20,1,0,12,20,1,0,23,28,1,0,3,28,1,0,7,28,1,0,25,28,1,0,0,1,1),(0,12,12,0,0,12,12,1,0,12,24,1,0,23,28,1,0,3,28,1,0,7,28,1,0,25,28,1,0,0,1,1),(0,23,23,0,0,23,23,1,0,23,24,1,0,23,28,1,0,3,28,1,0,7,28,1,0,25,28,1,0,0,1,1),(0,3,3,0,0,3,3,1,0,3,3,1,0,3,6,1,0,3,6,1,0,7,6,1,0,25,7,1,0,0,1,1),(0,8,8,0,0,8,8,1,0,8,8,1,0,8,8,1,0,7,7,1,0,7,7,1,0,25,7,1,0,0,1,1),(0,0,0,0,0,0,0,1,0,0,13,1,0,0,15,1,0,0,4,1,0,0,18,1,0,0,11,1,0,0,1,1),(1,11,11,1,1,11,1,1,1,11,13,1,1,11,15,1,1,11,4,1,1,11,18,1,1,11,11,1,1,1,1,1),(1,18,18,1,1,18,1,1,1,18,13,1,1,18,15,1,1,18,4,1,1,18,18,1,1,18,18,1,1,1,1,1),(1,4,4,1,1,4,1,1,1,4,13,1,1,4,15,1,1,4,4,1,1,4,4,1,1,4,4,1,1,1,1,1),(1,15,15,1,1,15,1,1,1,15,13,1,1,15,15,1,1,15,15,1,1,15,15,1,1,15,15,1,1,1,1,1),(1,13,13,1,1,13,1,1,1,13,13,1,1,13,13,1,1,13,13,1,1,13,13,1,1,13,13,1,1,1,1,1),(2,2,2,2,9,9,2,9,9,5,2,9,14,9,2,29,14,10,2,29,14,16,2,29,14,2,2,29,14,14,29,29),(2,2,2,2,17,17,2,2,17,5,2,2,17,19,2,26,17,10,2,26,17,16,2,26,17,2,2,26,17,17,26,26),(2,2,2,2,5,5,2,2,5,5,2,2,5,19,2,2,5,10,2,2,5,16,2,2,5,2,2,2,5,5,2,2),(2,2,2,2,19,19,2,2,19,19,2,2,19,19,2,2,19,10,2,2,19,16,2,2,19,2,2,2,19,19,2,2),(2,2,2,2,10,10,2,2,10,10,2,2,10,10,2,2,10,10,2,2,10,16,2,2,10,2,2,2,10,10,2,2),(2,2,2,2,16,16,2,2,16,16,2,2,16,16,2,2,16,16,2,2,16,16,2,2,16,2,2,2,16,16,2,2),(3,3,3,3,3,3,3,6,3,3,3,6,3,3,6,6,3,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6),(7,8,8,7,7,8,8,25,7,8,8,25,7,8,8,25,7,7,7,25,7,7,7,25,25,25,7,25,25,25,25,25),(7,8,8,7,7,8,8,7,7,8,8,7,7,8,8,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7),(9,9,9,9,9,9,9,9,9,9,14,9,14,9,14,29,14,9,21,29,14,9,21,29,14,14,9,29,14,14,29,29),(9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,21,9,21,9,21,9,21,21,9,9,21,21,9,9),(11,11,11,11,11,11,11,11,11,11,11,22,11,11,22,22,11,11,22,22,11,11,22,22,11,11,11,11,11,11,11,11),(12,12,12,12,12,12,12,27,12,12,12,27,27,27,12,27,27,27,27,27,27,27,27,27,27,27,27,27,27,27,27,27),(14,14,14,14,14,14,14,14,14,14,14,14,14,14,14,29,14,14,14,29,14,14,14,29,14,14,14,29,14,14,29,29),(17,17,17,17,17,17,17,17,17,17,17,17,17,17,17,26,17,17,17,26,17,17,26,26,17,17,26,26,17,17,26,26),(23,23,23,23,23,23,23,28,23,23,24,28,23,23,28,28,24,24,28,28,24,28,28,28,24,28,28,28,24,24,28,28),(23,23,23,23,23,23,23,24,23,23,24,24,23,23,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24)),((0,0,0,0,0,6,6,0,12,0,0,0,0,26,6,12,12,1,1,1,1,26,7,12,12,2,2,2,2,29,8,12,12,17,17,3,3,28,9,12,12,23,25,4,4,14,10,12,12,23,23,5,5,23,11,12,12,12,12,12,12,12,12,12),(0,0,0,0,0,6,6,0,0,0,0,0,0,26,6,17,0,1,1,1,1,26,7,17,0,2,2,2,2,29,8,31,0,17,17,3,3,28,9,31,0,23,25,4,4,14,10,31,0,23,23,5,5,23,11,33,0,0,33,33,33,33,33,33),(0,0,0,0,0,29,29,0,0,0,0,0,0,29,29,17,0,1,1,1,1,29,29,17,0,2,2,2,2,29,29,17,0,17,17,3,3,28,28,17,0,23,34,4,4,14,28,17,0,23,23,5,5,23,28,17,0,0,0,0,0,0,17,17),(1,1,1,1,1,29,29,1,1,1,1,1,1,29,29,17,1,1,1,1,1,29,29,17,1,2,2,2,2,29,29,17,1,17,17,3,3,28,28,17,1,23,34,4,4,14,28,17,1,23,23,5,5,23,28,17,1,1,1,1,1,1,17,17),(2,2,2,2,2,29,29,2,2,2,2,2,2,29,29,17,2,2,2,2,2,29,29,17,2,2,2,2,2,29,29,17,2,17,17,3,3,28,28,17,2,23,34,4,4,14,28,17,2,23,23,5,5,23,28,17,2,2,2,2,2,2,17,17),(3,3,3,3,3,35,35,3,3,3,3,3,3,35,35,17,3,3,3,3,3,35,35,17,3,17,3,3,3,35,35,17,3,17,17,3,3,28,28,17,3,23,42,4,4,14,28,17,3,23,23,5,5,23,28,17,3,3,3,3,3,3,17,17),(4,4,4,4,4,14,14,4,4,4,4,4,4,14,14,17,4,4,4,4,4,14,14,17,4,17,4,4,4,14,14,17,4,17,17,4,4,14,14,17,4,23,42,4,4,14,14,17,4,23,23,5,5,23,14,17,4,4,4,4,4,4,17,17),(5,5,5,5,5,5,5,5,17,17,5,5,5,5,5,17,17,17,5,5,5,5,5,17,17,17,17,5,5,5,5,17,17,17,17,5,5,5,5,17,17,5,5,5,5,5,5,17,17,5,5,5,5,5,5,17,17,17,5,5,5,5,17,17),(6,6,6,6,6,6,6,6,6,6,6,6,6,26,6,26,6,7,31,36,33,26,7,26,6,36,31,8,32,41,8,31,6,31,25,25,25,41,9,31,6,21,25,16,16,10,10,31,6,21,21,16,16,11,11,33,6,6,33,33,33,33,33,33),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,7,31,7,32,7,7,6,6,39,31,8,32,8,8,31,6,31,25,25,25,9,9,31,6,21,25,16,16,10,10,31,6,21,21,16,16,11,11,22,6,6,22,22,22,22,22,22),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,31,31,32,32,22,22,6,6,31,31,32,32,22,22,31,6,31,31,32,32,32,32,31,6,31,31,32,32,32,32,31,6,31,31,32,32,32,32,22,6,6,22,22,22,22,22,22),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,31,31,32,32,32,32,6,6,31,31,32,32,32,32,31,6,31,31,32,32,32,32,31,6,31,31,32,32,32,32,31,6,31,31,32,32,32,32,31,6,6,6,6,31,31,31,31),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,31,31,6,6,6,6,6,6,31,31,6,6,6,31,31,6,31,31,6,6,6,31,31,6,31,31,6,6,6,31,31,6,31,31,6,6,6,31,31,6,6,6,6,31,31,31,31),(7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,39,39,8,20,8,8,7,7,16,25,25,25,9,9,20,7,21,25,16,16,10,10,20,7,21,21,16,16,11,11,20,7,7,7,7,20,20,20,20),(7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,20,20,20,20,7,7,7,7,20,20,20,20,7,20,20,7,7,7,7,7,7,20,20,7,7,7,7,7,7,20,20,7,7,7,7,20,20,20,20),(8,8,8,8,8,8,8,8,27,27,8,8,8,8,8,8,27,39,8,8,8,8,8,8,8,39,39,8,8,8,8,8,8,16,25,25,25,9,9,8,8,21,25,16,16,10,10,16,8,21,21,16,16,11,11,16,8,8,8,8,8,8,16,16),(8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,16,16,16,16,16,8,8,8,16,16,16,16,16,8,16,8,16,16,16,16,8,16,16,8,8,8,8,8,8,16,16),(9,9,9,9,9,9,9,9,27,27,27,27,9,9,9,9,27,39,39,9,9,9,9,9,39,39,39,39,39,9,9,9,39,9,25,25,25,9,9,9,9,21,25,25,25,10,10,9,9,21,21,21,21,11,11,9,9,9,9,9,9,9,9,9),(9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,25,25,25,9,9,9,9,25,25,25,25,25,25,9,9,25,25,25,25,25,25,9,9,9,9,9,9,9,9,9),(10,10,10,10,10,10,10,10,27,27,27,27,10,10,10,10,27,39,39,39,10,10,10,10,39,39,39,39,39,10,10,10,39,21,21,10,10,10,10,10,10,21,21,21,10,10,10,10,10,21,21,21,21,11,11,10,10,10,10,10,10,10,10,10),(10,10,10,10,10,10,10,10,39,39,10,10,10,10,10,10,39,39,39,39,10,10,10,10,39,39,39,39,39,10,10,10,39,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10),(11,11,11,11,11,11,11,11,27,27,27,27,11,11,11,11,27,27,27,27,11,11,11,11,27,21,21,11,11,11,11,11,27,21,21,21,11,11,11,11,27,21,21,21,21,11,11,11,27,21,21,21,21,11,11,11,27,27,11,11,11,11,11,11),(11,11,11,11,11,11,11,11,27,27,27,27,11,11,11,11,27,27,27,27,11,11,11,11,27,27,11,11,11,11,11,11,27,11,11,11,11,11,11,11,27,11,11,11,11,11,11,11,27,11,11,11,11,11,11,11,27,27,11,11,11,11,11,11),(12,30,30,30,30,30,30,12,12,30,19,19,19,19,12,12,12,30,15,15,15,15,12,12,12,30,15,15,40,15,15,12,12,30,24,24,24,24,13,12,12,30,24,24,24,24,13,12,12,30,30,30,30,30,38,12,12,12,12,12,12,12,12,12),(12,38,38,38,38,38,38,12,12,38,19,19,19,19,12,12,12,38,15,15,15,15,12,12,12,38,15,15,40,15,15,12,12,38,24,24,24,24,13,12,12,38,24,24,24,24,13,12,12,38,38,38,38,38,38,12,12,12,12,12,12,12,12,12),(12,13,13,13,13,13,13,12,12,13,19,19,19,19,12,12,12,13,15,15,15,15,12,12,12,13,15,15,40,15,15,12,12,13,24,24,24,24,13,12,12,13,24,24,24,24,13,12,12,13,13,13,13,13,13,12,12,12,12,12,12,12,12,12),(12,37,37,37,37,37,37,12,12,37,19,19,19,19,12,12,12,37,15,15,15,15,12,12,12,37,15,15,40,15,15,12,12,37,40,15,15,12,37,12,12,37,15,15,15,12,37,12,12,37,37,37,37,37,37,12,12,12,12,12,12,12,12,12),(12,18,18,18,18,12,12,12,12,18,19,19,19,19,12,12,12,18,19,19,19,19,12,12,12,18,40,40,40,40,12,12,12,18,40,40,40,12,12,12,12,18,40,12,12,12,12,12,12,18,18,18,18,12,12,12,12,12,12,12,12,12,12,12),(12,18,18,18,18,12,12,12,12,18,18,18,12,12,12,12,12,18,18,12,12,12,12,12,12,18,40,40,40,40,12,12,12,18,40,40,40,12,12,12,12,18,40,12,12,12,12,12,12,18,18,18,18,12,12,12,12,12,12,12,12,12,12,12),(12,18,18,18,18,12,12,12,12,18,18,18,12,12,12,12,12,18,18,12,12,12,12,12,12,18,18,12,12,12,12,12,12,18,18,12,12,12,12,12,12,18,18,12,12,12,12,12,12,18,18,18,18,12,12,12,12,12,12,12,12,12,12,12),(13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,24,24,24,24,24,13,13,24,24,24,24,24,24,13,13,24,24,24,24,13,13,13,13,24,24,24,24,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13),(14,14,14,14,14,14,14,14,42,42,42,42,14,14,14,23,42,42,42,42,14,14,14,23,42,23,23,42,14,14,14,23,42,23,23,42,14,14,14,23,42,23,42,42,14,14,14,23,23,23,23,23,23,23,14,23,23,23,23,23,23,23,23,23),(15,37,37,37,37,37,37,15,15,37,37,37,37,37,37,15,15,37,15,15,15,15,15,15,15,37,15,15,15,15,15,15,15,37,15,15,15,15,37,15,15,37,15,15,15,15,37,15,15,37,37,37,37,37,37,15,15,15,15,15,15,15,15,15),(23,23,23,23,23,42,42,23,42,42,42,42,23,42,23,23,42,42,42,42,23,42,23,23,42,23,23,42,23,42,23,23,42,23,23,42,23,42,42,23,42,23,42,42,23,23,23,23,23,23,23,23,23,23,23,23,23,23,23,23,23,23,23,23),(26,26,26,26,26,26,26,26,33,33,33,33,33,26,26,26,33,36,36,36,33,26,26,26,33,36,26,26,26,41,26,33,33,36,26,41,26,41,41,33,33,36,26,41,26,26,41,36,33,36,41,41,41,41,41,33,33,33,33,33,33,33,33,33),(28,28,28,28,28,35,35,28,35,35,28,28,28,35,35,28,35,28,28,28,28,35,35,28,35,28,28,28,28,35,35,28,35,28,28,28,28,28,28,28,35,28,28,28,28,28,28,28,35,28,28,28,28,28,28,28,35,35,28,28,28,28,28,28),(29,29,29,29,29,29,29,29,34,34,34,34,29,29,29,34,34,34,34,34,29,29,29,34,34,34,34,34,29,29,29,34,34,34,34,34,34,34,29,34,34,34,34,34,29,29,29,34,34,34,34,34,29,29,29,34,34,34,34,34,34,34,34,34),(33,33,33,33,33,33,33,33,33,33,33,33,33,33,33,33,33,36,36,36,33,33,33,33,33,36,36,36,36,36,33,33,33,36,36,36,36,36,33,33,33,36,33,33,33,33,33,36,33,36,33,33,33,33,33,33,33,33,33,33,33,33,33,33)),((0,0,0,0,0,0,0,0,0,6,6,0,12,0,0,0,0,0,0,0,0,6,6,12,12,1,43,1,1,1,1,1,1,32,7,12,12,0,43,2,2,2,2,2,2,32,8,12,12,0,24,24,24,16,16,3,3,32,9,12,12,29,19,36,36,36,36,4,4,14,10,12,12,29,19,19,19,19,19,5,5,29,11,12,12,12,12,12,12,12,12,12,12,12,12,12),(0,0,0,0,0,0,0,0,0,6,6,0,0,0,0,0,0,0,0,0,0,6,6,35,0,1,43,1,1,1,1,1,1,32,7,35,0,0,43,2,2,2,2,2,2,32,8,35,0,0,24,24,24,16,16,3,3,32,9,34,0,29,19,36,36,36,36,4,4,14,10,34,0,29,19,19,19,19,19,5,5,29,11,34,0,0,34,34,34,34,34,34,34,34,34,34),(0,0,0,0,0,0,0,0,0,14,14,0,0,0,0,0,0,0,0,0,0,14,14,35,0,1,1,1,1,1,1,1,1,32,37,35,0,0,2,2,2,2,2,2,2,32,37,35,0,0,36,36,36,3,3,3,3,32,32,34,0,29,19,36,36,36,36,4,4,14,32,34,0,29,19,19,19,19,19,5,5,29,32,34,0,0,34,34,34,34,34,34,34,34,34,34),(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,34,34,0,0,0,0,0,0,0,0,0,0,34,34,34,34,0,0,0,0,0,0,0,0,34,34,34,34,0,0,0,0,0,0,34,34,34,34,34,34,0,0,34,34,34,34,34,34,34,34,34,34),(1,1,1,1,1,1,1,1,1,14,14,1,35,35,1,1,1,1,1,1,1,14,14,35,35,1,1,1,1,1,1,1,1,32,37,35,35,2,2,2,2,2,2,2,2,32,37,35,35,19,36,36,36,3,3,3,3,32,32,35,35,29,19,36,36,36,36,4,4,14,32,35,35,29,19,19,19,19,19,5,5,29,32,35,35,35,35,35,35,35,35,35,35,35,35,35),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,22,22,1,1,1,1,1,1,1,1,1,1,22,22,1,1,1,1,1,1,1,1,1,1,22,22,1,1,1,1,1,1,1,22,22,22,22,22,1,1,1,1,1,1,1,22,22,22,22,22,1,1,1,1,1,1,1,22,22,22,22,22,1,1,22,22,22,22,22,22,22,22,22,22),(2,2,2,2,2,2,2,2,2,14,14,2,35,35,35,35,35,35,2,2,2,14,14,35,35,2,2,2,2,2,2,2,2,14,14,35,35,2,2,2,2,2,2,2,2,14,14,35,35,19,19,3,3,3,3,3,3,14,14,35,35,29,19,19,19,4,38,4,4,14,14,35,35,29,19,19,19,19,19,5,5,29,14,35,35,35,35,35,35,35,35,35,35,35,35,35),(3,3,3,3,3,3,3,3,3,14,14,3,35,35,35,35,35,35,3,3,3,14,14,35,35,3,3,3,3,3,3,3,3,14,14,35,35,19,3,3,3,3,3,3,3,14,14,35,35,19,19,3,3,3,3,3,3,14,14,35,35,29,19,19,19,4,38,4,4,14,14,35,35,29,19,19,19,19,19,5,5,29,14,35,35,35,35,35,35,35,35,35,35,35,35,35),(3,3,3,3,3,3,3,3,3,3,3,3,35,35,35,35,35,35,3,3,3,3,35,35,35,3,3,3,3,3,3,3,3,3,35,35,35,3,3,3,3,3,3,3,3,3,35,35,35,3,3,3,3,3,3,3,3,3,35,35,35,3,3,3,3,3,3,3,3,3,35,35,35,3,3,3,3,35,35,35,35,35,35,35,35,35,35,35,35,35,35,35,35,35,35,35),(4,4,4,4,4,4,4,4,4,14,14,4,38,38,4,4,4,4,4,4,4,14,14,19,38,4,4,4,4,4,4,4,4,14,14,19,38,19,19,4,4,4,4,4,4,14,14,19,38,19,19,19,19,4,4,4,4,14,14,19,38,29,19,19,19,4,38,4,4,14,14,19,38,29,19,19,19,19,19,5,5,29,14,19,38,38,4,4,4,4,4,4,4,4,19,19),(5,5,5,5,5,5,5,5,5,5,5,5,19,19,5,5,5,5,5,5,5,5,5,19,19,19,5,5,5,5,5,5,5,5,5,19,19,19,19,19,5,5,5,5,5,5,5,19,19,19,19,19,19,5,5,5,5,5,5,19,19,5,19,19,19,19,5,5,5,5,19,19,5,5,19,19,19,19,19,5,5,5,19,19,5,5,5,5,5,5,5,5,5,5,19,19),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,7,43,7,7,7,7,7,28,7,7,6,6,6,43,43,25,8,16,16,16,8,8,18,6,6,24,24,24,16,16,24,24,9,9,18,6,31,24,21,26,16,26,26,21,10,10,18,6,31,31,21,16,16,21,21,21,11,11,18,6,6,18,18,18,18,18,18,18,18,18,18),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,43,43,43,43,43,43,28,28,28,6,6,6,43,43,43,43,28,28,28,28,28,18,6,6,43,43,43,28,28,28,28,28,28,18,6,6,43,43,18,28,28,28,28,28,28,18,6,6,18,6,18,28,28,28,28,28,28,18,6,6,18,18,18,18,18,18,18,18,18,18),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,43,43,43,43,43,43,43,43,43,6,6,6,43,43,43,43,43,43,43,43,43,18,6,6,43,43,43,43,43,43,43,43,43,18,6,6,43,43,18,18,18,18,18,43,43,18,6,6,18,6,18,18,18,18,18,18,18,18,6,6,18,18,18,18,18,18,18,18,18,18),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,18,18,18,18,6,6,18,6,6,6,6,6,18,18,18,18,6,6,18,6,18,18,18,18,18,18,18,18,6,6,18,6,18,18,18,18,18,18,18,18,6,6,18,18,18,18,18,18,18,18,18,18),(7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,16,16,8,25,8,16,16,16,8,8,7,7,16,24,24,24,16,16,24,24,9,9,7,7,31,24,21,26,16,26,26,21,10,10,26,7,31,31,21,16,16,21,21,21,11,11,27,7,7,7,7,27,27,27,27,27,27,27,27),(7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,25,25,25,25,25,25,25,7,7,7,7,7,25,25,25,25,25,25,25,7,7,7,7,7,25,25,25,25,25,25,25,7,7,7,7,7,25,25,25,25,25,25,25,7,7,7,7,7,7,7,7,7,7,7,7,7),(8,8,8,8,8,8,8,8,8,8,8,8,27,27,27,27,27,27,8,8,8,8,8,8,27,20,8,8,8,8,8,8,8,8,8,8,27,16,16,8,8,8,16,16,16,8,8,8,27,16,24,24,24,16,16,24,24,9,9,8,27,31,24,21,26,16,26,26,21,10,10,26,27,31,31,21,16,16,21,21,21,11,11,27,27,27,27,27,27,27,27,27,27,27,27,27),(8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,16,16,8,8,8,16,16,16,8,8,8,8,16,16,16,26,16,16,26,26,26,8,8,8,8,16,16,26,16,26,26,26,26,8,26,8,8,16,16,16,16,8,8,8,16,16,16,8,8,8,8,8,8,16,16,16,16,16,16),(9,9,9,9,9,9,9,9,9,9,9,9,27,27,27,27,27,27,27,27,9,9,9,9,27,20,20,39,9,20,9,27,9,9,9,9,27,39,39,39,9,9,9,9,27,9,9,9,27,39,24,24,24,24,24,24,24,9,9,9,27,31,24,21,21,21,21,10,21,10,10,9,27,31,31,21,21,21,21,21,21,11,11,27,27,27,27,27,27,27,27,27,27,27,27,27),(9,9,9,9,9,9,9,9,9,9,9,9,27,27,27,27,27,27,27,27,9,9,9,9,27,27,9,9,9,9,9,27,9,9,9,9,27,27,9,9,9,9,9,9,27,9,9,9,27,27,24,24,24,24,24,24,24,9,9,9,27,27,24,24,24,24,24,24,24,24,24,9,27,27,24,24,24,24,24,24,24,24,24,27,27,27,27,27,27,27,27,27,27,27,27,27),(10,10,10,10,10,10,10,10,10,10,10,10,20,20,20,20,20,20,20,20,10,10,10,10,20,20,20,39,39,20,20,20,10,10,10,10,20,39,39,39,39,10,10,10,10,10,10,10,20,39,39,39,39,10,10,10,10,10,10,10,20,31,31,21,21,21,21,10,21,10,10,10,20,31,31,21,21,21,21,21,21,11,11,10,20,20,20,20,20,20,20,20,10,10,10,10),(10,10,10,10,10,10,10,10,10,10,10,10,21,21,21,21,21,21,10,10,10,10,10,10,21,21,21,39,39,10,10,10,10,10,10,10,10,39,39,39,39,10,10,10,10,10,10,10,10,39,39,39,39,10,10,10,10,10,10,10,10,39,39,21,21,21,21,10,21,10,10,10,10,39,39,21,21,21,21,21,21,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10),(11,11,11,11,11,11,11,11,11,11,11,11,20,20,20,20,20,20,20,20,11,11,11,11,20,20,20,20,20,20,20,20,11,11,11,11,20,20,20,20,20,11,11,11,11,11,11,11,20,31,31,31,31,31,11,11,11,11,11,11,20,31,31,31,31,31,31,11,11,11,11,11,20,31,31,31,31,31,31,31,31,11,11,11,20,20,20,20,20,20,20,20,11,11,11,11),(11,11,11,11,11,11,11,11,11,11,11,11,20,20,20,20,20,20,20,20,11,11,11,11,20,20,20,20,20,20,20,20,11,11,11,11,20,20,20,20,20,11,11,11,11,11,11,11,20,20,20,20,11,11,11,11,11,11,11,11,20,20,20,20,11,11,11,11,11,11,11,11,20,20,20,11,11,11,11,11,11,11,11,11,20,20,20,20,20,20,20,20,11,11,11,11),(12,15,15,15,15,15,15,15,15,15,15,12,12,15,33,33,33,17,17,17,17,17,12,12,12,15,33,33,33,17,17,17,17,12,30,12,12,15,23,23,23,23,23,23,23,23,30,12,12,15,15,15,15,41,40,40,40,41,30,12,12,15,15,15,15,41,40,40,40,12,30,12,12,15,15,15,15,15,15,15,15,15,15,12,12,12,12,12,12,12,12,12,12,12,12,12),(12,30,30,30,30,30,30,30,30,30,30,12,12,30,33,33,33,17,17,17,17,17,12,12,12,30,33,33,33,17,17,17,17,12,30,12,12,30,23,23,23,23,23,23,23,23,30,12,12,30,23,23,41,41,41,41,41,41,30,12,12,30,13,13,41,41,41,13,13,12,30,12,12,30,30,30,30,30,30,30,30,30,30,12,12,12,12,12,12,12,12,12,12,12,12,12),(12,13,13,13,13,13,13,13,13,12,12,12,12,13,33,33,33,17,17,17,17,17,12,12,12,13,33,33,33,17,17,17,17,12,12,12,12,13,23,23,23,23,23,23,23,23,12,12,12,13,23,23,23,23,23,23,12,12,12,12,12,13,13,13,13,13,13,13,13,12,12,12,12,13,13,13,13,13,13,13,13,12,12,12,12,12,12,12,12,12,12,12,12,12,12,12),(12,13,13,13,13,13,13,13,13,12,12,12,12,13,13,13,12,12,12,12,12,12,12,12,12,13,13,13,12,12,12,12,12,12,12,12,12,13,23,23,23,23,23,23,23,23,12,12,12,13,23,23,23,23,23,23,12,12,12,12,12,13,13,13,13,13,13,13,13,12,12,12,12,13,13,13,13,13,13,13,13,12,12,12,12,12,12,12,12,12,12,12,12,12,12,12),(12,13,13,13,13,13,13,13,13,12,12,12,12,13,13,13,12,12,12,12,12,12,12,12,12,13,13,13,12,12,12,12,12,12,12,12,12,13,13,13,12,12,12,12,12,12,12,12,12,13,13,13,12,12,12,12,12,12,12,12,12,13,13,13,13,13,13,13,13,12,12,12,12,13,13,13,13,13,13,13,13,12,12,12,12,12,12,12,12,12,12,12,12,12,12,12),(14,14,14,14,14,14,14,14,14,14,14,14,38,38,38,38,38,38,38,38,14,14,14,38,38,38,29,38,38,38,38,38,14,14,14,38,38,29,29,38,38,38,38,38,14,14,14,38,38,29,29,29,29,38,38,38,14,14,14,29,38,29,29,29,29,29,38,38,14,14,14,29,38,29,29,29,29,29,29,29,29,29,14,29,38,38,38,38,38,29,29,29,29,29,29,29),(15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,40,40,15,15,15,15,15,40,40,40,40,40,40,40,15,15,15,15,15,40,40,40,40,40,40,40,15,15,15,15,15,40,40,40,40,40,40,40,15,15,15,15,15,40,40,40,40,40,40,40,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15),(17,17,17,17,17,17,17,17,17,17,17,17,17,17,33,33,33,17,17,17,17,17,17,17,17,17,33,33,33,17,17,17,17,17,17,17,17,17,33,17,17,17,17,17,17,17,17,17,17,17,33,17,17,17,17,17,17,33,33,17,17,17,17,17,17,17,17,17,17,33,33,17,17,17,17,17,17,17,17,17,17,33,33,17,17,17,17,17,17,17,17,17,17,17,17,17),(21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,39,39,39,39,21,21,21,21,21,21,39,39,39,39,39,39,39,21,21,21,21,21,39,39,39,39,39,39,21,21,21,21,21,21,39,39,21,21,21,21,21,21,21,21,21,21,39,39,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21,21),(24,24,24,24,24,24,24,24,24,24,24,24,27,27,27,27,27,27,27,27,27,27,24,24,27,27,27,24,24,24,24,27,27,27,24,24,27,27,24,24,24,24,24,24,27,27,24,24,27,27,24,24,24,24,24,24,24,24,24,24,27,27,24,24,24,24,24,24,24,24,24,24,27,27,24,24,24,24,24,24,24,24,24,27,27,27,27,27,27,27,27,27,27,27,27,27),(29,29,29,29,29,29,29,29,29,29,29,29,38,38,38,38,38,38,38,38,29,29,38,38,38,38,29,38,38,38,38,38,29,29,38,38,38,29,29,38,38,38,38,38,29,29,29,38,38,29,29,29,29,38,38,38,29,29,29,29,38,29,29,29,29,29,38,38,29,29,29,29,38,29,29,29,29,29,29,29,29,29,29,29,38,38,38,38,38,29,29,29,29,29,29,29),(30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,41,41,41,41,41,41,30,30,30,30,30,30,41,41,41,41,41,41,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30),(32,32,32,32,32,32,32,32,32,32,32,32,37,37,37,37,37,37,37,37,32,32,32,32,37,37,42,42,42,42,42,37,32,32,37,32,37,37,36,36,36,36,36,37,36,32,37,32,37,37,36,36,36,36,36,32,36,32,32,32,37,37,36,36,36,36,36,36,36,32,32,32,37,37,37,32,32,32,32,32,32,32,32,37,37,37,37,37,37,37,37,37,37,37,37,37),(32,32,32,32,32,32,32,32,32,32,32,32,36,36,42,42,42,42,42,42,32,32,32,32,36,36,42,42,42,42,42,42,32,32,32,32,36,36,36,36,36,36,36,42,36,32,32,32,36,36,36,36,36,36,36,32,36,32,32,32,36,36,36,36,36,36,36,36,36,32,32,32,36,42,42,32,32,32,32,32,32,32,32,32,36,36,36,36,36,36,36,36,36,36,32,32),(32,32,32,32,32,32,32,32,32,32,32,32,42,42,42,42,42,42,42,42,32,32,32,32,42,42,42,42,42,42,42,42,32,32,32,32,42,42,42,32,42,42,32,42,42,32,32,32,42,42,42,32,32,32,32,32,42,32,32,32,42,42,42,32,32,32,32,32,32,32,32,32,42,42,42,32,32,32,32,32,32,32,32,32,42,42,42,42,42,42,42,42,32,32,32,32)))
	M6_TBC = (((0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,2,2,0,0,3,3,0,0,4,4,0,0,5,5,0,0,6,6,0,0,0,0,0),(7,7,7,7,7,1,1,7,7,1,1,7,7,1,1,7,7,1,1,7,7,1,1,1,7,7,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,1,1,3,3,1,1,4,4,1,1,5,5,1,1,6,6,1,1,1,1,1),(7,7,7,7,7,2,2,7,7,2,2,7,7,2,2,7,7,2,2,7,7,2,2,2,7,7,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,2,2,4,4,2,2,5,5,2,2,6,6,2,2,2,2,2),(7,7,7,7,7,3,3,7,7,3,3,7,7,3,3,7,7,3,3,7,7,3,3,3,7,7,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,3,3,5,5,3,3,6,6,3,3,3,3,3),(7,7,7,7,7,4,4,7,7,4,4,7,7,4,4,7,7,4,4,7,7,4,4,4,7,7,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,4,4,6,6,4,4,4,4,4),(7,7,7,7,7,5,5,7,7,5,5,7,7,5,5,7,7,5,5,7,7,5,5,5,7,7,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,6,6,5,5,5,5,5),(7,7,7,7,7,5,5,7,7,5,5,7,7,5,5,7,7,5,5,7,7,5,5,5,7,7,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5)),((11,11,11,11,11,11,11,11,11,10,12,0,0,0,0,11,11,10,12,0,0,0,0,8,11,10,10,0,0,0,0,8,10,10,10,0,0,0,0,8,10,10,10,0,0,0,0,0,10,10,10,10,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,2,2,0,0,0,0,0,11,3,3,0,0,0,0,0,11,4,4,0,0,0,0,0,11,5,5,0,0,0,0,0,11,6,6,0,0,0,0,0,11,11,0,0),(11,11,11,11,11,11,11,11,11,10,12,1,1,1,1,11,11,10,12,1,1,1,1,8,11,10,10,1,1,1,1,8,10,10,10,1,1,1,1,8,10,10,10,1,1,1,1,1,10,10,10,10,10,10,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,1,1,1,1,1,11,3,3,1,1,1,1,1,11,4,4,1,1,1,1,1,11,5,5,1,1,1,1,1,11,6,6,1,1,1,1,1,11,11,1,1),(11,11,11,11,11,11,11,11,11,10,10,1,1,1,1,11,11,10,10,1,1,1,1,10,11,10,10,1,1,1,1,10,10,10,10,1,1,1,1,1,10,10,10,1,1,1,1,1,10,10,10,10,10,10,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,10,10,1,1,1,1,1,11,10,10,1,1,1,1,1,11,10,10,1,1,1,1,1,11,10,1,1,1,1,1,1,11,1,1,1,1,1,1,1,11,11,1,1),(8,8,8,8,8,8,8,8,8,12,12,2,2,2,2,8,8,12,12,2,2,2,2,8,8,12,12,2,2,2,2,8,8,9,12,2,2,2,2,8,8,9,12,2,2,2,2,2,8,8,8,8,8,8,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,2,2,2,2,2,2,4,4,2,2,2,2,2,2,5,5,2,2,2,2,2,2,6,6,2,2,2,2,2,2,2,2,2),(8,8,8,8,8,8,8,8,8,12,12,3,3,3,3,8,8,12,12,3,3,3,3,8,8,12,12,3,3,3,3,8,8,9,12,3,3,3,3,8,8,9,12,3,3,3,3,3,8,8,8,8,8,8,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,3,3,3,3,3,3,5,5,3,3,3,3,3,3,6,6,3,3,3,3,3,3,3,3,3),(8,8,8,8,8,8,8,8,8,3,3,3,3,3,3,8,8,3,3,3,3,3,3,8,8,3,3,3,3,3,3,8,8,3,3,3,3,3,3,8,8,3,3,3,3,3,3,3,8,8,8,8,8,8,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3),(7,7,7,7,7,7,7,7,7,12,12,4,4,4,4,7,7,12,12,4,4,4,4,9,7,12,12,4,4,4,4,9,7,9,12,4,4,4,4,9,7,9,12,4,4,4,4,4,7,7,7,7,7,7,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,4,4,4,4,4,4,6,6,4,4,4,4,4,4,4,4,4),(7,7,7,7,7,7,7,7,7,12,12,5,5,5,5,7,7,12,12,5,5,5,5,9,7,12,12,5,5,5,5,9,7,9,12,5,5,5,5,9,7,9,12,5,5,5,5,5,7,7,7,7,7,7,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,6,6,5,5,5,5,5,5,5,5,5),(7,7,7,7,7,7,7,7,7,7,7,5,5,5,5,7,7,7,5,5,5,5,5,5,7,7,5,5,5,5,5,5,7,7,5,5,5,5,5,5,7,7,5,5,5,5,5,5,7,7,7,7,7,7,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5),(9,9,9,9,9,9,9,9,9,12,12,6,6,6,6,9,9,12,12,6,6,6,6,9,9,12,12,6,6,6,6,9,9,9,12,6,6,6,6,9,9,9,12,6,6,6,6,6,9,9,9,9,9,9,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6),(9,9,9,9,9,9,9,9,9,12,12,12,12,9,9,9,9,12,12,12,12,9,9,9,9,12,12,12,12,9,9,9,9,9,12,12,12,9,9,9,9,9,12,12,12,12,12,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9),(11,11,11,11,11,11,11,11,11,10,10,11,11,11,11,11,11,10,10,10,10,10,10,10,11,10,10,10,10,10,10,10,10,10,10,10,10,11,11,10,10,10,10,10,10,11,11,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,11,10,10,11,10,10,10,10,11,10,10,11,10,10,10,10,11,10,10,11,10,10,10,10,11,10,10,11,10,10,10,10,11,11,11,11)),((0,0,0,0,6,6,6,6,0,0,0,0,6,0,0,6,0,0,0,0,13,0,0,6,0,0,0,0,6,0,0,13,0,0,0,0,13,13,0,13,0,0,0,0,13,13,0,13,0,0,0,0,13,13,0,13,0,0,0,0,0,0,0,0,0,0,0,6,6,0,0,0,13,0,21,6,0,0,0,0,13,14,14,6,13,7,1,0,10,14,18,6,13,12,21,0,10,14,11,6,13,12,12,0,10,14,11,6,6,12,12,0,10,14,19,6,6,12,12,0,10,10,10,10,10,10,0,0),(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,7,1,0,10,2,2,8,2,2,2,0,10,3,3,3,3,3,16,0,10,4,4,16,16,16,16,0,10,5,5,8,16,16,16,0,10,10,10,10,10,10,0,0),(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7,7,7,7,7,7,0,10,7,7,7,7,7,7,0,10,7,7,7,7,7,7,0,10,7,7,7,7,7,7,0,10,7,7,7,7,7,7,0,10,10,10,10,10,10,0,0),(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10,10,10,0,0,0,0,0,10,10,10,0,0,0,0,0,10,10,10,0,0,0,0,0,10,10,10,0,0,0,0,0,10,10,10,10,10,10,0,0),(1,1,1,1,9,9,9,9,1,1,1,1,9,1,1,9,1,1,1,1,9,1,1,9,1,1,1,1,9,1,1,9,1,1,1,1,9,1,1,9,1,1,1,1,9,1,1,1,1,1,1,1,9,9,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,8,2,2,2,1,8,3,3,3,3,3,16,1,8,4,4,16,16,16,16,1,8,5,5,8,16,16,16,1,8,8,1,1,1,1,1,1),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,8,8,8,8,1,1,8,1,8,8,8,8,1,1,8,1,8,8,8,8,1,1,8,1,8,8,8,8,1,1,8,8,1,1,1,1,1,1),(2,2,2,2,9,9,9,9,2,2,2,2,9,15,15,9,2,2,2,2,9,15,15,9,2,2,2,2,9,15,15,9,2,2,2,2,9,15,15,9,2,2,2,2,9,15,15,15,2,2,2,2,9,9,15,15,2,2,2,2,2,2,15,15,2,2,2,2,2,2,15,15,2,2,2,2,2,2,15,15,2,2,2,2,2,2,2,15,2,2,2,2,2,2,2,15,2,3,3,3,3,3,16,15,2,4,4,16,16,16,16,15,2,5,5,16,16,16,16,15,2,2,2,2,2,2,15,15),(2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,16,16,16,16,16,16,2,2,16,16,16,16,16,16,2,2,16,16,16,16,16,16,2,2,2,2,2,2,2,2,2),(3,3,3,3,9,9,9,9,3,3,3,3,9,15,15,9,3,3,3,3,9,15,15,9,3,3,3,3,9,15,15,9,3,3,3,3,9,15,15,9,3,3,3,3,9,15,15,15,3,3,3,3,9,9,15,15,3,3,3,3,3,3,15,15,3,3,3,3,3,3,15,15,3,3,3,3,15,15,15,15,3,3,3,3,3,3,3,15,3,3,3,3,3,3,3,15,3,3,3,3,3,3,3,15,3,4,4,4,4,4,4,15,3,5,5,5,5,5,5,15,3,3,3,3,3,3,15,15),(4,4,4,4,9,9,9,9,4,4,4,4,9,15,15,9,4,4,4,4,9,15,15,9,4,4,4,4,9,15,15,9,4,4,4,4,9,15,15,9,4,4,4,4,9,15,15,15,4,4,4,4,9,9,15,15,4,4,4,4,4,4,15,15,4,4,4,4,4,4,15,15,4,4,4,4,15,15,15,15,4,4,4,4,4,4,4,15,4,4,4,4,4,4,4,15,4,4,4,4,4,4,4,15,4,4,4,4,4,4,4,15,4,5,5,5,5,5,5,15,4,4,4,4,4,4,15,15),(4,4,4,4,15,15,15,15,4,4,4,4,15,15,15,15,4,4,4,4,15,15,15,15,4,4,4,4,15,15,15,15,4,4,4,4,15,15,15,15,4,4,4,4,15,15,15,15,4,4,4,4,15,15,15,15,4,4,4,4,4,4,15,15,4,4,4,4,4,4,15,15,4,4,4,4,15,15,15,15,4,4,4,4,4,4,4,15,4,4,4,4,4,4,4,15,4,4,4,4,4,4,4,15,4,4,4,4,4,4,4,15,4,4,4,15,15,4,15,15,4,4,4,4,4,4,15,15),(5,5,5,5,9,9,9,9,5,5,5,5,9,9,9,9,5,5,5,5,9,9,9,9,5,5,5,5,9,9,9,9,5,5,5,5,9,9,9,9,5,5,5,5,9,9,5,9,5,5,5,5,9,9,9,9,5,5,5,5,5,5,9,9,5,5,5,5,5,5,9,9,5,5,5,5,9,9,9,9,5,5,5,5,5,5,5,9,5,5,5,5,5,5,5,9,5,5,5,5,5,5,5,9,5,5,5,5,5,5,5,9,5,5,5,5,5,5,5,9,5,5,5,5,5,5,9,9),(6,6,6,6,6,6,6,6,6,6,6,6,6,13,13,6,6,6,6,6,13,6,13,6,6,6,6,6,6,13,13,13,6,6,6,6,13,13,13,13,6,6,6,6,13,13,13,13,6,6,6,6,13,13,19,13,6,6,6,6,6,13,19,13,6,21,21,6,6,13,19,13,13,21,21,6,13,13,19,13,13,14,14,6,13,12,21,13,13,14,18,6,13,12,21,13,13,14,11,6,13,12,12,13,13,14,11,6,6,12,12,13,13,14,19,6,6,12,12,13,13,13,13,13,13,13,13,13),(6,6,6,6,6,6,6,6,6,6,6,6,6,13,13,6,6,6,6,6,13,6,13,6,6,6,6,6,6,13,13,13,6,6,6,6,13,13,13,13,6,6,6,6,13,13,13,13,6,6,6,6,13,13,19,13,6,6,6,6,6,13,19,13,6,11,11,6,6,13,19,13,13,11,11,6,13,13,19,13,13,11,11,6,13,12,12,13,13,11,11,6,13,12,12,13,13,11,11,6,13,12,12,13,13,11,11,6,6,12,12,13,13,11,19,6,6,12,12,13,13,13,13,13,13,13,13,13),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,19,6,6,6,6,6,6,6,19,6,6,6,6,6,6,6,19,6,6,6,6,6,6,6,19,6,6,6,6,6,6,6,19,6,6,6,6,6,6,6,19,6,6,11,11,6,6,6,19,6,12,11,11,6,6,6,19,6,12,11,11,6,6,12,12,6,12,11,11,6,6,12,12,6,12,11,11,6,6,12,12,6,12,11,11,6,6,12,12,6,12,11,19,6,6,12,12,6,12,12,6,6,6,6,6,6),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,12,6,6,6,6,6,6,6,12,6,6,6,6,6,6,6,12,6,6,6,6,6,6,6,12,6,6,6,6,6,6,6,12,6,12,6,6,6,6,6,12,6,12,6,6,6,6,12,12,6,12,6,6,6,6,12,12,6,12,6,6,6,6,12,12,6,12,6,6,6,6,12,12,6,12,6,6,6,6,12,12,6,12,12,6,6,6,6,6,6),(11,11,11,11,19,19,22,22,11,11,11,11,19,19,19,22,11,11,11,11,19,19,19,22,11,11,11,11,19,19,19,22,11,11,11,11,19,19,19,22,11,11,11,11,19,19,19,19,11,11,11,11,19,19,19,19,11,11,11,11,11,19,19,19,11,11,11,11,11,19,19,19,19,11,11,11,19,19,19,19,19,11,11,11,19,11,11,19,19,11,11,11,19,11,11,19,19,11,11,11,19,11,11,19,19,11,11,11,19,11,11,19,19,11,19,19,19,11,11,19,19,19,19,19,19,19,19,19),(11,11,11,11,22,22,22,22,11,11,11,11,22,22,22,22,11,11,11,11,22,22,22,22,11,11,11,11,22,22,22,22,11,11,11,11,22,11,22,22,11,11,11,11,22,11,11,22,11,11,11,11,22,22,11,22,11,11,11,11,11,22,11,22,11,11,11,11,11,22,11,22,11,11,11,11,11,11,11,22,11,11,11,11,11,11,11,22,11,11,11,11,11,11,11,22,11,11,11,11,11,11,11,22,11,11,11,11,11,11,11,22,11,11,11,11,11,11,11,22,11,11,11,11,11,11,22,22),(13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,20,20,13,13,13,13,13,13,20,20,13,13,13,13,13,13,20,20,13,13,20,20,13,13,20,20,13,13,20,20,13,13,20,20,13,13,20,20,13,13,20,20,20,20,20,20,13,13,20,20,20,20,20,20,13,13,13,13,13,13,13,13,13),(14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,21,18,14,14,14,14,14,18,21,18,14,21,21,14,14,18,21,18,14,21,21,14,18,18,21,18,14,14,14,14,18,21,21,18,14,14,18,18,18,21,21,18,14,14,14,14,14,14,14,18,18,14,14,14,14,14,14,18,18,14,14,14,14,14,14,18,18,18,18,18,18,18,18,18),(14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,18,18,14,14,14,14,18,18,14,18,14,14,14,14,14,18,14,18,14,14,14,14,14,18,14,18,14,14,14,14,18,18,14,18,14,14,14,14,18,14,14,18,14,14,18,18,18,14,14,18,14,14,14,14,14,14,14,18,18,14,14,14,14,14,14,18,18,14,14,14,14,14,14,18,18,18,18,18,18,18,18,18),(14,14,14,14,17,17,17,17,14,14,14,14,17,17,17,17,14,14,14,14,17,17,17,17,14,14,14,14,17,17,17,17,14,14,14,14,17,17,17,17,14,14,14,14,17,17,17,17,14,14,14,14,17,17,14,17,14,14,14,14,14,17,14,17,14,14,14,14,14,17,14,17,14,14,14,14,17,17,14,17,14,14,14,14,17,14,14,17,14,14,14,14,17,14,14,17,14,14,14,14,14,14,14,17,14,14,14,14,14,14,14,17,14,14,14,14,14,14,14,17,14,14,14,14,17,17,17,17)))
	M6_CBEST = m6_dec2('33-aa--bb--cc--dd--ee--ff--gg5-;69-aa6-bb6-cc6-dd6-ee6-ff6-gg9-;65-aag5-avg5-oog5-osg5-olg5-olg5-otg12-', 0)
	M6_MOD8 = (0,1,2,3,4,5,6,7,0,1,2,3,4,5,6,7)
	M6_PAIR2 = ((0,-1,-1,-1,-1,-1,13,11),(1,0,-1,-1,-1,-1,-1,15),(2,1,0,-1,-1,-1,-1,-1),(-1,2,1,0,-1,-1,-1,-1),(-1,-1,12,10,0,-1,-1,-1),(-1,-1,-1,14,1,0,-1,-1),(-1,-1,-1,-1,2,1,0,-1),(-1,-1,-1,-1,-1,2,1,0))
	tasks = [
		[2, 0, 0, 'abcdef3g;abcdef3g3hijkl;amnnopqr;abcdess;abcdef3g3hij;amnno;abcdess;abcdeftu;abcdeftu;am3v4w;amnnopq;abcdef3g3h3x;abcy;abcdef3g3hijkl;am3v6z;abcdef3g3hijk;amnnopqr;amnn9A;abcdef3g3hi;amnnop;ab;am3v4w;abcdef3g3h3x;abcdBC;abcdBC;abcdeft;amnn9A;abcy;abcdB;am3v6z', 32], [2, 0, 1, 'a4bc;a4bcd;a4bcde;a4bcdef;a4bcdefg;a4bcdefg4h;a4bijjklmm;a4bijjn4o;a4bijjnpq;a4bijjnprs;a4bijjnprt3u;a4bijjnprtvv6w;a12x3yzzA3BCC4D;a12x3yzzE;a4bcdefgF;a12x3yzzAG;a4bijjnpq;a4bcdefg4h;a12x3yzzA3BCC4D;a12x3yzzA3B;a4bijjn4o;a4bijjnprtvv;a4bijjk;a4bcdefgF4H;a12x3yzzE;a4bijjnprs;a4biII;a4bijjnprtvv6w;a4bcdefJ;a4bcdeK;a12x;a4bijjklmm;a4bijjkl;a4biII3L;a4bcdeK;a4bcdefJ;a4biII3L;a12x3yzzAG;a12x3y;a4bijjnprt3u;a12x3yzzA3BCC;a4biII;a4bcdefgF4H', 64], [2, 0, 2, 'a8bc15d;a8bce22f;a8bceg;a8bcegh5i;a8bceghj;a8bceghjkk;a8b3lmm6n12o;a8b3lp12q;a8b3lprs;a8b3lprtu;a8b3lprtvw;a8b3lprtvxx7y;a19z4ABBCC5D;a19z4ABBCC5D;a8bceghjE;a19z3F;a8b3lprs;a19z4ABB5G;a8b3lmm6n12o;a8bceghjkk;a8b3lprtvxx7y;a8b3lprtvw8H;a8bce22f;a19z4ABBCC;a8b3lprtuI;a8b3lp12q;a8b3lprs;a8b3lprtuI;a8b3lmm;a8bceghjE4J;a19z4A3K;a8b3lprtvxx;a8bceLM7N;a19z4ABB5G;a8bc15d;a8bcegh5i;a8bceLM;a8bceL;a8bceghjE4J;a8b3lprtvw8H;a19z3F;a19z4A3K;a8bceLM7N;a8b3lmm6n', 96],
		[2, 2, 0, '3a;3ab;3abc;3abcd;3abcde;3abcdef8g;3abcdef;3abcdef8g', 64], [2, 2, 1, '7a;7ab4c;7abd;7abde6f;7abdeg;7abdegh8i;7abdegh10j;7abdegh8i;7abde6f;7abdegh10j4k;7ab4c8l;7ab4c8l;7abdegh10j4k', 96], [2, 2, 2, 'a7b4c41d;a7be4f;a7begh;a7begi;a7begij6k;a7begij8l;a4mnno8p;a7b4c;a7be4f;a7begij8l;a7b4c41d;a4mnnoq21r;a4mnno8p;a4mnn42s;a4mtuu8v;a7begij6k;a7begh;a4mtuu8v;a4mtuu;a4mnnoq;a4mnn42s;a4mt;a4mnnoq21r', 96],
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
	for _w in range(nw):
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
	r_ln = [[], [], []]
	r_le = [[], [], []]
	r_rs = [[], [], []]
	r_rw = [[], [], []]
	rpos = [[], [], []]
	for j in range(3):
		for _m in range(len(m6_rstr[j])):
			r_ln[j].append(0)
			r_le[j].append(0)
			r_rs[j].append(0)
			r_rw[j].append(0)
			rpos[j].append(0)
	cby = [[], [], [], [], [], []]
	cpos = [[], [], []]
	for ct in range(3):
		for _m in range(len(m6_cstr[ct])):
			cby[2 * ct].append(0)
			cby[2 * ct + 1].append(0)
			cpos[ct].append(0)
	M6_DVS = [0, 0, 0]
	M6_DVC = [0, 0, 0]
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
				tb_k = e[1]
				if tb_k == 0:
					M6_DVS[e[2]] = e[3]
				elif tb_k == 2:
					M6_DVC[e[2]] = e[3]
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
	for _i in range(256):
		if PX[_i] < 8:
			m6s.append(PY[_i] // 4)
		else:
			m6s.append(7 - PY[_i] // 4)
	r0 = (rby[0][0], rby[1][0], rby[2][0], rby[3][0], rby[4][0], rby[5][0], rby[6][0], rby[7][0])
	base_t = (r0[0][0], r0[1][0], r0[2][0], r0[3][0], r0[4][0], r0[5][0], r0[6][0], r0[7][0])
	bm0_l = M6_BEST_M[0]
	rp0_l = rpos[0]
	cellt = []
	for x in range(16):
		r_c = []
		x_lt8 = x < 8
		if x_lt8:
			cx = 7 - x
		else:
			cx = x - 8
		cx4 = cx * 4
		cx8 = cx * 8 + 4
		cx12 = cx * 12 + 8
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
			r_c.append((ab, l0, c4, c8, bm, rp0_l[bm][l0], cx8 + cy, cx12 + cy, cx * 8 + cy, cx * 12 + cy))
		cellt.append(r_c)
	btei = [(0, 0)]
	for _q in range(1, 96):
		g_q = (_q - 1) // 16
		btei.append(((g_q + 1) * 16, g_q))
	g8t = []
	m8s = []
	for _sg in range(8):
		_row = []
		_r2 = []
		for _sp in range(8):
			_bs = []
			for _of in range(_sp):
				_bs.append((_sg + _of) % 8)
			_row.append(_bs)
			_r2.append(_bs[1:])
		m8s.append(_row)
		g8t.append(_r2)
	return [rby, rpos, cby, cpos, m6s, r0, base_t, btei, g8t, m8s, cellt, M6_BEST_M, M6_DVS, M6_TBS, M6_DVC, M6_TBC, M6_CBEST, M6_MOD8, M6_PAIR2]

def m6_get_4x8():
	global M6_BLK_BG
	global M6_RBY
	global M6_RPOS
	global M6_CBY
	global M6_CPOS
	global M6_SEG
	global M6_R0
	global M6_BASE_T
	global M6_BTEI
	global M6_G8T
	global M6_M8S
	global M6_CELLT
	if M6_BLK_BG != None:
		r = wait_for(M6_BLK_BG)
		M6_BLK_BG = None
		M6_RBY = r[0]
		M6_RPOS = r[1]
		M6_CBY = r[2]
		M6_CPOS = r[3]
		M6_SEG = r[4]
		M6_R0 = r[5]
		M6_BASE_T = r[6]
		M6_BTEI = r[7]
		M6_G8T = r[8]
		M6_M8S = r[9]
		M6_CELLT = r[10]
		global M6_BEST_M
		global M6_DVS
		global M6_TBS
		global M6_DVC
		global M6_TBC
		global M6_CBEST
		global M6_MOD8
		global M6_PAIR2
		M6_BEST_M = r[11]
		M6_DVS = r[12]
		M6_TBS = r[13]
		M6_DVC = r[14]
		M6_TBC = r[15]
		M6_CBEST = r[16]
		M6_MOD8 = r[17]
		M6_PAIR2 = r[18]

def dino_bg():
	# the tables the snake needs only later (lining up on the cycle, the block routes), each built
	# on a drone of its own while the first snake runs
	global BGT
	DINO_BG[0] = True
	BGT = spawn_drone(cyc_tables, 0, 0)


DINO_SH = None

def dino_mk_nb2():
	return ((15,255,256,1),(14,0,256,2),(13,1,256,3),(12,2,256,4),(11,3,256,5),(10,4,256,6),(9,5,256,7),(8,6,256,256),(23,9,7,256),(22,10,6,8),(21,11,5,9),(20,12,4,10),(19,13,3,11),(18,14,2,12),(17,15,1,13),(16,240,0,14),(31,239,15,17),(30,16,14,18),(29,17,13,19),(28,18,12,20),(27,19,11,21),(26,20,10,22),(25,21,9,23),(24,22,8,256),(39,25,23,256),(38,26,22,24),(37,27,21,25),(36,28,20,26),(35,29,19,27),(34,30,18,28),(33,31,17,29),(32,224,16,30),(47,223,31,33),(46,32,30,34),(45,33,29,35),(44,34,28,36),(43,35,27,37),(42,36,26,38),(41,37,25,39),(40,38,24,256),(55,41,39,256),(54,42,38,40),(53,43,37,41),(52,44,36,42),(51,45,35,43),(50,46,34,44),(49,47,33,45),(48,208,32,46),(63,207,47,49),(62,48,46,50),(61,49,45,51),(60,50,44,52),(59,51,43,53),(58,52,42,54),(57,53,41,55),(56,54,40,256),(71,57,55,256),(70,58,54,56),(69,59,53,57),(68,60,52,58),(67,61,51,59),(66,62,50,60),(65,63,49,61),(64,192,48,62),(79,191,63,65),(78,64,62,66),(77,65,61,67),(76,66,60,68),(75,67,59,69),(74,68,58,70),(73,69,57,71),(72,70,56,256),(87,73,71,256),(86,74,70,72),(85,75,69,73),(84,76,68,74),(83,77,67,75),(82,78,66,76),(81,79,65,77),(80,176,64,78),(95,175,79,81),(94,80,78,82),(93,81,77,83),(92,82,76,84),(91,83,75,85),(90,84,74,86),(89,85,73,87),(88,86,72,256),(103,89,87,256),(102,90,86,88),(101,91,85,89),(100,92,84,90),(99,93,83,91),(98,94,82,92),(97,95,81,93),(96,160,80,94),(111,159,95,97),(110,96,94,98),(109,97,93,99),(108,98,92,100),(107,99,91,101),(106,100,90,102),(105,101,89,103),(104,102,88,256),(119,105,103,256),(118,106,102,104),(117,107,101,105),(116,108,100,106),(115,109,99,107),(114,110,98,108),(113,111,97,109),(112,144,96,110),(127,143,111,113),(126,112,110,114),(125,113,109,115),(124,114,108,116),(123,115,107,117),(122,116,106,118),(121,117,105,119),(120,118,104,256),(256,121,119,256),(256,122,118,120),(256,123,117,121),(256,124,116,122),(256,125,115,123),(256,126,114,124),(256,127,113,125),(256,128,112,126),(256,129,143,127),(256,130,142,128),(256,131,141,129),(256,132,140,130),(256,133,139,131),(256,134,138,132),(256,135,137,133),(256,256,136,134),(135,256,151,137),(134,136,150,138),(133,137,149,139),(132,138,148,140),(131,139,147,141),(130,140,146,142),(129,141,145,143),(128,142,144,112),(143,145,159,111),(142,146,158,144),(141,147,157,145),(140,148,156,146),(139,149,155,147),(138,150,154,148),(137,151,153,149),(136,256,152,150),(151,256,167,153),(150,152,166,154),(149,153,165,155),(148,154,164,156),(147,155,163,157),(146,156,162,158),(145,157,161,159),(144,158,160,96),(159,161,175,95),(158,162,174,160),(157,163,173,161),(156,164,172,162),(155,165,171,163),(154,166,170,164),(153,167,169,165),(152,256,168,166),(167,256,183,169),(166,168,182,170),(165,169,181,171),(164,170,180,172),(163,171,179,173),(162,172,178,174),(161,173,177,175),(160,174,176,80),(175,177,191,79),(174,178,190,176),(173,179,189,177),(172,180,188,178),(171,181,187,179),(170,182,186,180),(169,183,185,181),(168,256,184,182),(183,256,199,185),(182,184,198,186),(181,185,197,187),(180,186,196,188),(179,187,195,189),(178,188,194,190),(177,189,193,191),(176,190,192,64),(191,193,207,63),(190,194,206,192),(189,195,205,193),(188,196,204,194),(187,197,203,195),(186,198,202,196),(185,199,201,197),(184,256,200,198),(199,256,215,201),(198,200,214,202),(197,201,213,203),(196,202,212,204),(195,203,211,205),(194,204,210,206),(193,205,209,207),(192,206,208,48),(207,209,223,47),(206,210,222,208),(205,211,221,209),(204,212,220,210),(203,213,219,211),(202,214,218,212),(201,215,217,213),(200,256,216,214),(215,256,231,217),(214,216,230,218),(213,217,229,219),(212,218,228,220),(211,219,227,221),(210,220,226,222),(209,221,225,223),(208,222,224,32),(223,225,239,31),(222,226,238,224),(221,227,237,225),(220,228,236,226),(219,229,235,227),(218,230,234,228),(217,231,233,229),(216,256,232,230),(231,256,247,233),(230,232,246,234),(229,233,245,235),(228,234,244,236),(227,235,243,237),(226,236,242,238),(225,237,241,239),(224,238,240,16),(239,241,255,15),(238,242,254,240),(237,243,253,241),(236,244,252,242),(235,245,251,243),(234,246,250,244),(233,247,249,245),(232,256,248,246),(247,256,256,249),(246,248,256,250),(245,249,256,251),(244,250,256,252),(243,251,256,253),(242,252,256,254),(241,253,256,255),(240,254,256,0))

def dino_mk_cor():
	return ((240,256,256,14),(15,256,256,13),(14,256,256,12),(13,256,256,11),(12,256,256,10),(11,256,256,9),(10,256,256,8),(9,256,256,256),(22,6,256,256),(21,5,7,23),(20,4,6,22),(19,3,5,21),(18,2,4,20),(17,1,3,19),(16,0,2,18),(239,255,1,17),(224,240,14,30),(31,15,13,29),(30,14,12,28),(29,13,11,27),(28,12,10,26),(27,11,9,25),(26,10,8,24),(25,9,256,256),(38,22,256,256),(37,21,23,39),(36,20,22,38),(35,19,21,37),(34,18,20,36),(33,17,19,35),(32,16,18,34),(223,239,17,33),(208,224,30,46),(47,31,29,45),(46,30,28,44),(45,29,27,43),(44,28,26,42),(43,27,25,41),(42,26,24,40),(41,25,256,256),(54,38,256,256),(53,37,39,55),(52,36,38,54),(51,35,37,53),(50,34,36,52),(49,33,35,51),(48,32,34,50),(207,223,33,49),(192,208,46,62),(63,47,45,61),(62,46,44,60),(61,45,43,59),(60,44,42,58),(59,43,41,57),(58,42,40,56),(57,41,256,256),(70,54,256,256),(69,53,55,71),(68,52,54,70),(67,51,53,69),(66,50,52,68),(65,49,51,67),(64,48,50,66),(191,207,49,65),(176,192,62,78),(79,63,61,77),(78,62,60,76),(77,61,59,75),(76,60,58,74),(75,59,57,73),(74,58,56,72),(73,57,256,256),(86,70,256,256),(85,69,71,87),(84,68,70,86),(83,67,69,85),(82,66,68,84),(81,65,67,83),(80,64,66,82),(175,191,65,81),(160,176,78,94),(95,79,77,93),(94,78,76,92),(93,77,75,91),(92,76,74,90),(91,75,73,89),(90,74,72,88),(89,73,256,256),(102,86,256,256),(101,85,87,103),(100,84,86,102),(99,83,85,101),(98,82,84,100),(97,81,83,99),(96,80,82,98),(159,175,81,97),(144,160,94,110),(111,95,93,109),(110,94,92,108),(109,93,91,107),(108,92,90,106),(107,91,89,105),(106,90,88,104),(105,89,256,256),(118,102,256,256),(117,101,103,119),(116,100,102,118),(115,99,101,117),(114,98,100,116),(113,97,99,115),(112,96,98,114),(143,159,97,113),(128,144,110,126),(127,111,109,125),(126,110,108,124),(125,109,107,123),(124,108,106,122),(123,107,105,121),(122,106,104,120),(121,105,256,256),(256,118,256,256),(256,117,119,256),(256,116,118,256),(256,115,117,256),(256,114,116,256),(256,113,115,256),(256,112,114,256),(256,143,113,256),(256,142,112,256),(256,141,143,256),(256,140,142,256),(256,139,141,256),(256,138,140,256),(256,137,139,256),(256,136,138,256),(256,256,137,256),(256,256,150,134),(135,151,149,133),(134,150,148,132),(133,149,147,131),(132,148,146,130),(131,147,145,129),(130,146,144,128),(129,145,111,127),(142,158,96,112),(141,157,159,143),(140,156,158,142),(139,155,157,141),(138,154,156,140),(137,153,155,139),(136,152,154,138),(256,256,153,137),(256,256,166,150),(151,167,165,149),(150,166,164,148),(149,165,163,147),(148,164,162,146),(147,163,161,145),(146,162,160,144),(145,161,95,111),(158,174,80,96),(157,173,175,159),(156,172,174,158),(155,171,173,157),(154,170,172,156),(153,169,171,155),(152,168,170,154),(256,256,169,153),(256,256,182,166),(167,183,181,165),(166,182,180,164),(165,181,179,163),(164,180,178,162),(163,179,177,161),(162,178,176,160),(161,177,79,95),(174,190,64,80),(173,189,191,175),(172,188,190,174),(171,187,189,173),(170,186,188,172),(169,185,187,171),(168,184,186,170),(256,256,185,169),(256,256,198,182),(183,199,197,181),(182,198,196,180),(181,197,195,179),(180,196,194,178),(179,195,193,177),(178,194,192,176),(177,193,63,79),(190,206,48,64),(189,205,207,191),(188,204,206,190),(187,203,205,189),(186,202,204,188),(185,201,203,187),(184,200,202,186),(256,256,201,185),(256,256,214,198),(199,215,213,197),(198,214,212,196),(197,213,211,195),(196,212,210,194),(195,211,209,193),(194,210,208,192),(193,209,47,63),(206,222,32,48),(205,221,223,207),(204,220,222,206),(203,219,221,205),(202,218,220,204),(201,217,219,203),(200,216,218,202),(256,256,217,201),(256,256,230,214),(215,231,229,213),(214,230,228,212),(213,229,227,211),(212,228,226,210),(211,227,225,209),(210,226,224,208),(209,225,31,47),(222,238,16,32),(221,237,239,223),(220,236,238,222),(219,235,237,221),(218,234,236,220),(217,233,235,219),(216,232,234,218),(256,256,233,217),(256,256,246,230),(231,247,245,229),(230,246,244,228),(229,245,243,227),(228,244,242,226),(227,243,241,225),(226,242,240,224),(225,241,15,31),(238,254,0,16),(237,253,255,239),(236,252,254,238),(235,251,253,237),(234,250,252,236),(233,249,251,235),(232,248,250,234),(256,256,249,233),(256,256,256,246),(247,256,256,245),(246,256,256,244),(245,256,256,243),(244,256,256,242),(243,256,256,241),(242,256,256,240),(241,256,256,15))

def dino_mk_pxy():
	PX = (7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8)
	PY = (0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,4,4,4,4,4,4,4,4,5,5,5,5,5,5,5,5,6,6,6,6,6,6,6,6,7,7,7,7,7,7,7,7,8,8,8,8,8,8,8,8,9,9,9,9,9,9,9,9,10,10,10,10,10,10,10,10,11,11,11,11,11,11,11,11,12,12,12,12,12,12,12,12,13,13,13,13,13,13,13,13,14,14,14,14,14,14,14,14,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,14,14,14,14,14,14,14,14,13,13,13,13,13,13,13,13,12,12,12,12,12,12,12,12,11,11,11,11,11,11,11,11,10,10,10,10,10,10,10,10,9,9,9,9,9,9,9,9,8,8,8,8,8,8,8,8,7,7,7,7,7,7,7,7,6,6,6,6,6,6,6,6,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,3,3,3,3,3,3,3,3,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0)
	z = [0]
	while len(z) * 2 <= 256:
		z = z + z
	o = [-258]
	while len(o) * 2 <= 256:
		o = o + o
	b = [-5]
	while len(b) * 2 <= 256:
		b = b + b
	return (PX, PY, o + [1000000000], z + [], z + [0], b + [-5])

def dino_wait_setup():
	global DINO_SH
	global NB2
	global COR
	global PX
	global PY
	global occ
	global hist
	global vis2
	global bad
	if DINO_SH != None:
		h1, h2, h3 = DINO_SH
		DINO_SH = None
		if h1 != None:
			NB2 = wait_for(h1)
		else:
			NB2 = dino_mk_nb2()
		if h2 != None:
			COR = wait_for(h2)
		else:
			COR = dino_mk_cor()
		if h3 != None:
			PX, PY, occ, hist, vis2, bad = wait_for(h3)
		else:
			PX, PY, occ, hist, vis2, bad = dino_mk_pxy()

def dino_setup():
	global M6_READY
	global M6_SW2_MAX
	global M6_BEST_M
	global M6_DVS
	global M6_TBS
	global M6_DVC
	global M6_TBC
	global M6_CBEST
	global M6_MOD8
	global M6_J0S
	global M6_PAIR2
	if not M6_READY:
		M6_READY = True
	global SN
	global SS
	global IDX
	global PX
	global PY
	global occ
	global hist
	global NB2
	global COR
	global MT
	global MT2
	global ORD
	global vis2
	global bad
	global BGT
	N = get_world_size()
	S = N * N
	SN = N
	SS = S
	# the tables below for 16x16, written out (the loops cost ~1.4 s of the main drone)
	global DINO_SH
	DINO_SH = (spawn_drone(dino_mk_nb2), spawn_drone(dino_mk_cor), spawn_drone(dino_mk_pxy))
	IDX = ((7,8,23,24,39,40,55,56,71,72,87,88,103,104,119,120),(6,9,22,25,38,41,54,57,70,73,86,89,102,105,118,121),(5,10,21,26,37,42,53,58,69,74,85,90,101,106,117,122),(4,11,20,27,36,43,52,59,68,75,84,91,100,107,116,123),(3,12,19,28,35,44,51,60,67,76,83,92,99,108,115,124),(2,13,18,29,34,45,50,61,66,77,82,93,98,109,114,125),(1,14,17,30,33,46,49,62,65,78,81,94,97,110,113,126),(0,15,16,31,32,47,48,63,64,79,80,95,96,111,112,127),(255,240,239,224,223,208,207,192,191,176,175,160,159,144,143,128),(254,241,238,225,222,209,206,193,190,177,174,161,158,145,142,129),(253,242,237,226,221,210,205,194,189,178,173,162,157,146,141,130),(252,243,236,227,220,211,204,195,188,179,172,163,156,147,140,131),(251,244,235,228,219,212,203,196,187,180,171,164,155,148,139,132),(250,245,234,229,218,213,202,197,186,181,170,165,154,149,138,133),(249,246,233,230,217,214,201,198,185,182,169,166,153,150,137,134),(248,247,232,231,216,215,200,199,184,183,168,167,152,151,136,135))
	MT = (-1,11,12,2,13,-1,3,4,10,1,-1,4,0,4,4,-1)
	MT2 = (0,2,3,0,0,0,0,0,1,0,0,0,0,0,0,0)
	ORD = ((1,0,2,3),(0,1,3,2),(1,2,0,3),(2,1,3,0),(1,0,2,3),(1,0,2,3),(3,0,2,1),(0,3,1,2),(3,2,0,1),(2,3,1,0),(3,0,2,1),(3,0,2,1),(0,1,3,2),(0,1,3,2),(2,1,3,0),(2,1,3,0),(0,1,2,3),(0,1,2,3))
	DINO_BG[0] = False


NOM = []


def chk(c, low, need):
	o = NB2[c]
	o0, o1, o2, o3 = o
	oc = occ
	m = 0
	if oc[o0] >= low:
		m = 1
	if oc[o1] >= low:
		m += 2
	if oc[o2] >= low:
		m += 4
	if oc[o3] >= low:
		m += 8
	v = MT[m]
	if v == 4:
		return alive(c, low, need)
	if v >= 0:
		q = COR[c]
		if v < 4:
			if oc[q[v]] < low:
				return NOM
		elif oc[q[v - 10]] < low:
			if oc[q[MT2[m]]] < low:
				return NOM
	return sides(c, o, low, need)

def chk_plan(c, low, need):
	o = NB2[c]
	o0, o1, o2, o3 = o
	oc = occ
	m = 0
	if oc[o0] >= low:
		m = 1
	if oc[o1] >= low:
		m += 2
	if oc[o2] >= low:
		m += 4
	if oc[o3] >= low:
		m += 8
	v = MT[m]
	if v == 4:
		return alive(c, low, need)
	if v >= 0:
		q = COR[c]
		if v < 4:
			if oc[q[v]] < low:
				if need <= 10:
					return NOM
				return alive(c, low, need)
		elif oc[q[v - 10]] < low:
			if oc[q[MT2[m]]] < low:
				if need <= 10:
					return NOM
				return alive(c, low, need)
	return sides(c, o, low, need)


def alive(c, low, need):
	fills2[0] += 4
	f = fills2[0]
	v2 = vis2
	nb2 = NB2
	oc = occ
	v2[c] = f
	v2[256] = f
	front = []
	rem = need
	for e in nb2[c]:
		if oc[e] < low:
			v2[e] = f
			front.append(e)
			rem -= 1
	if rem <= 0:
		return NOM
	lim = low
	while front:
		lim += 1
		ahead = []
		aa = ahead.append
		for x in front:
			for e in nb2[x]:
				if v2[e] != f:
					o = oc[e]
					if o < lim:
						if o >= low:
							return NOM
						v2[e] = f
						aa(e)
						rem -= 1
						if not rem:
							return NOM
		front = ahead
	return None

def sides(c, o, low, need):
	p3m = need < 0
	if p3m:
		need = -need
	fills2[0] += 4
	f = fills2[0]
	nb2_l = NB2
	occ_l = occ
	v2_l = vis2
	v2_l[c] = f
	sc = []
	for e in o:
		if occ_l[e] < low:
			sc.append(e)
	ns = len(sc)
	if ns == 0:
		for e in o:
			if occ_l[e] < low + 1:
				return NOM
		return None
	if ns == 2:
		s0 = sc[0]
		s1 = sc[1]
		l0 = f + 1
		l1 = f + 2
		v2_l[s0] = l0
		v2_l[s1] = l1
		f0 = [s0]
		f1 = [s1]
		c0 = 1
		c1 = 1
		st0 = 0
		st1 = 0
		dd = 0
		while True:
			dd += 1
			gone = low + dd - 1
			if st0 == 0 and f0:
				ahead = []
				aa = ahead.append
				if p3m and len(f0) <= 3:
					lim0 = 22
				else:
					lim0 = need
				v2_l[c] = l0
				v2_l[256] = l0
				for x in f0:
					for e in nb2_l[x]:
						w = v2_l[e]
						if w != l0:
							oc = occ_l[e]
							if oc < low:
								if w < f:
									v2_l[e] = l0
									aa(e)
									c0 += 1
									if c0 >= lim0:
										st0 = 1
										if st1 == 1:
											return NOM
										break
								elif w == l1:
									if st1 == 1 or c0 + c1 >= need:
										return NOM
									return alive(c, low, need)
							elif oc < gone:
								st0 = 1
								if st1 == 1:
									return NOM
								break
					if st0 == 1:
						break
				f0 = ahead
			if st1 == 0 and f1:
				ahead = []
				aa = ahead.append
				if p3m and len(f1) <= 3:
					lim1 = 22
				else:
					lim1 = need
				v2_l[c] = l1
				v2_l[256] = l1
				for x in f1:
					for e in nb2_l[x]:
						w = v2_l[e]
						if w != l1:
							oc = occ_l[e]
							if oc < low:
								if w < f:
									v2_l[e] = l1
									aa(e)
									c1 += 1
									if c1 >= lim1:
										st1 = 1
										if st0 == 1:
											return NOM
										break
								elif w == l0:
									if st0 == 1 or c0 + c1 >= need:
										return NOM
									return alive(c, low, need)
							elif oc < gone:
								st1 = 1
								if st0 == 1:
									return NOM
								break
					if st1 == 1:
						break
				f1 = ahead
			if st0 == 0:
				if not f0:
					st0 = 2
				elif c0 >= need and (not p3m or len(f0) > 3 or c0 >= 22):
					st0 = 1
			if st1 == 0:
				if not f1:
					st1 = 2
				elif c1 >= need and (not p3m or len(f1) > 3 or c1 >= 22):
					st1 = 1
			if st0 != 0 and st1 != 0:
				break
		if st0 == 1 and st1 == 1:
			return NOM
		if st0 == 1:
			return [s1]
		if st1 == 1:
			return [s0]
		return None
	fr = []
	lb = []
	for i in range(ns):
		e = sc[i]
		v2_l[e] = f + i + 1
		fr.append([e])
		lb.append(f + i + 1)
	grp = []
	cnt = []
	st = []
	for i in range(ns):
		grp.append(i)
		cnt.append(1)
		st.append(0)
	dd = 0
	opn = True
	while opn:
		dd += 1
		gone = low + dd - 1
		for i in range(ns):
			g = grp[i]
			if st[g] == 0 and len(fr[i]) > 0:
				me = lb[i]
				ahead = []
				aa = ahead.append
				for x in fr[i]:
					for e in nb2_l[x]:
						oc = occ_l[e]
						if oc < low:
							w = v2_l[e]
							if w < f:
								v2_l[e] = me
								aa(e)
							elif w != me and w != f:
								h = grp[w - f - 1]
								if h != g:
									for j in range(ns):
										if grp[j] == h:
											grp[j] = g
									cnt[g] += cnt[h]
									if st[h] == 1:
										st[g] = 1
						elif oc < gone and e != c:
							st[g] = 1
				cnt[g] += len(ahead)
				fr[i] = ahead
		opn = False
		for g in range(ns):
			if st[g] == 0 and grp[g] == g:
				if cnt[g] >= need:
					st[g] = 1
				else:
					live = False
					for j in range(ns):
						if grp[j] == g and len(fr[j]) > 0:
							live = True
					if live:
						opn = True
					else:
						st[g] = 2
	good = False
	bl = []
	for i in range(ns):
		if st[grp[i]] == 2:
			bl.append(sc[i])
		else:
			good = True
	if good:
		return bl
	return None


def chk_line(c, low):
	o = NB2[c]
	o0, o1, o2, o3 = o
	oc = occ
	m = 0
	if oc[o0] >= low:
		m = 1
	if oc[o1] >= low:
		m += 2
	if oc[o2] >= low:
		m += 4
	if oc[o3] >= low:
		m += 8
	v = MT[m]
	if v == 4:
		return alive(c, low, 14)
	if v >= 0:
		q = COR[c]
		if v < 4:
			if oc[q[v]] < low:
				return NOM
		elif oc[q[v - 10]] < low and oc[q[MT2[m]]] < low:
			return NOM
	return sides(c, o, low, 14)


def plan(ch, ax, ay, t, low, need, fast=False):
	dx = ax - PX[ch]
	dy = ay - PY[ch]
	hd = 1
	if dx < 0:
		hd = 3
		dx = -dx
	vd = 0
	if dy < 0:
		vd = 2
		dy = -dy
	cs = [(hd, dx, vd, dy, 0, 0)]
	if dx > 0 and dy > 0:
		cs.append((vd, dy, hd, dx, 0, 0))
		if fast:
			if dy > 1:
				m1 = dy // 2
				cs.append((vd, m1, hd, dx, vd, dy - m1))
			if dx > 1:
				m1 = dx // 2
				cs.append((hd, m1, vd, dy, hd, dx - m1))
			if dy > 2:
				cs.append((vd, 1, hd, dx, vd, dy - 1))
			if dx > 2:
				cs.append((hd, 1, vd, dy, hd, dx - 1))
	nb2 = NB2
	oc = occ
	bd = bad
	drs = DIRS
	built = fast
	q = 0
	while True:
		if q >= len(cs):
			if built:
				return None
			built = True
			if dx > 0 and dy > 0:
				for a in range(1, min(dy, 5)):
					cs.append((vd, a, hd, dx, vd, dy - a))
				for a in range(1, min(dx, 5)):
					cs.append((hd, a, vd, dy, hd, dx - a))
			for e in range(1, 3):
				if dx > 0:
					if dy > 0:
						cs.append(((vd + 2) % 4, e, hd, dx, vd, dy + e))
						cs.append((vd, dy + e, hd, dx, (vd + 2) % 4, e))
					else:
						cs.append((0, e, hd, dx, 2, e))
						cs.append((2, e, hd, dx, 0, e))
				if dy > 0:
					if dx > 0:
						cs.append(((hd + 2) % 4, e, vd, dy, hd, dx + e))
						cs.append((hd, dx + e, vd, dy, (hd + 2) % 4, e))
					else:
						cs.append((1, e, vd, dy, 3, e))
						cs.append((3, e, vd, dy, 1, e))
			if q >= len(cs):
				return None
		d0, n1, d1, n2, d2, n3 = cs[q]
		q += 1
		n = n1 + n2 + n3
		if n == 0:
			continue
		f = d2
		if n1 > 0:
			f = d0
		elif n2 > 0:
			f = d1
		if bd[nb2[ch][f]] == t:
			continue
		c = ch
		lim = low - 1
		cells = []
		ca_p = cells.append
		ok = True
		if n1:
			for j in range(n1):
				c = nb2[c][d0]
				lim += 1
				if oc[c] >= lim:
					ok = False
					break
				ca_p(c)
			if not ok:
				continue
		if n2:
			for j in range(n2):
				c = nb2[c][d1]
				lim += 1
				if oc[c] >= lim:
					ok = False
					break
				ca_p(c)
			if not ok:
				continue
		if n3:
			for j in range(n3):
				c = nb2[c][d2]
				lim += 1
				if oc[c] >= lim:
					ok = False
					break
				ca_p(c)
			if not ok:
				continue
		olds = []
		oa_p = olds.append
		i = t
		for cc in cells:
			i += 1
			oa_p(oc[cc])
			oc[cc] = i
		nc = need
		if nc > 14:
			nc = 14
		nb = chk_plan(c, lim, nc)
		if nb != None:
			if nb:
				tn = t + n
				for x in nb:
					bd[x] = tn
			ds = []
			da_p = ds.append
			if n1:
				w = drs[d0]
				for j in range(n1):
					da_p(w)
			if n2:
				w = drs[d1]
				for j in range(n2):
					da_p(w)
			if n3:
				w = drs[d2]
				for j in range(n3):
					da_p(w)
			return [cells, ds]
		for j in range(n):
			oc[cells[j]] = olds[j]


def free_step(ch, ax, ay, low, need, t):
	dx = ax - PX[ch]
	dy = ay - PY[ch]
	if dx > 0:
		s = 0
	elif dx < 0:
		s = 6
	else:
		s = 12
	if dy < 0:
		s += 2
	elif dy == 0:
		s += 4
	if abs(dx) < abs(dy):
		s += 1
	nbs = NB2[ch]
	oc = occ
	bd = bad
	fallback = -1
	for e in ORD[s]:
		c = nbs[e]
		if oc[c] < low and bd[c] != t:
			if fallback < 0:
				fallback = e
			r = chk(c, low, need)
			if r != None:
				return (e, r)
	return (fallback, NOM)


HL = 25


def leg(ch, ca, t, k):
	# the free phase's moves from ch to the apple ca at length k, as play() makes them
	# (a planned path, else greedy steps); writes occ. Returns [cells, dirs, ok].
	ax = PX[ca]
	ay = PY[ca]
	low = t + 1 - k
	need = k + ROOM
	if need > 14:
		need = 14
	pl = plan(ch, ax, ay, t, low, need)
	if pl != None:
		pl.append(True)
		return pl
	cells = []
	ds = []
	while ch != ca:
		low = t + 1 - k
		dx = ax - PX[ch]
		dy = ay - PY[ch]
		if dx > 0:
			s = 0
		elif dx < 0:
			s = 6
		else:
			s = 12
		if dy < 0:
			s += 2
		elif dy == 0:
			s += 4
		if abs(dx) < abs(dy):
			s += 1
		nbs = NB2[ch]
		e = -1
		fb = -1
		mk = NOM
		o = ORD[s]
		lp = len(cells) > 2 * k + 40
		for d in o:
			c = nbs[d]
			if occ[c] < low and bad[c] != t:
				if fb < 0:
					fb = d
					if lp:
						# a long way round: the snake may be going round after its own tail
						# for ever; take the first free way towards the apple
						break
				r = chk(c, low, need)
				if r != None:
					e = d
					mk = r
					break
		if e < 0:
			e = fb
			if e < 0:
				return [cells, ds, False]
		ch = nbs[e]
		t += 1
		occ[ch] = t
		for x in mk:
			bad[x] = t
		cells.append(ch)
		ds.append(DIRS[e])
	return [cells, ds, True]


def fly(tx, ty):
	n = SN
	dx = tx - get_pos_x()
	ok_f = True
	if dx:
		for _d in GO_X[n][dx]:
			if not move(_d):
				ok_f = False
				break
	if ok_f:
		dy = ty - get_pos_y()
		if dy:
			for _d in GO_Y[n][dy]:
				if not move(_d):
					ok_f = False
					break
		if ok_f:
			return True
	else:
		ok_f = True
		dy = ty - get_pos_y()
		if dy:
			for _d in GO_Y[n][dy]:
				if not move(_d):
					ok_f = False
					break
		if ok_f:
			dx = tx - get_pos_x()
			if dx:
				for _d in GO_X[n][dx]:
					if not move(_d):
						ok_f = False
						break
				if ok_f:
					return True
	h = n // 2
	x = get_pos_x()
	y = get_pos_y()
	last_opp = None
	last_fb = False
	for _i in range(20):
		if x == tx and y == ty:
			return True
		dx = (tx - x) % n
		dy = (ty - y) % n
		if dx > h:
			dx -= n
		if dy > h:
			dy -= n
		if abs(dx) >= abs(dy):
			if dx > 0 and (not last_fb or last_opp != East) and move(East):
				x = (x + 1) % n
				last_opp = West
				last_fb = False
				continue
			if dx < 0 and (not last_fb or last_opp != West) and move(West):
				x = (x - 1) % n
				last_opp = East
				last_fb = False
				continue
			if dy > 0 and (not last_fb or last_opp != North) and move(North):
				y = (y + 1) % n
				last_opp = South
				last_fb = False
				continue
			if dy < 0 and (not last_fb or last_opp != South) and move(South):
				y = (y - 1) % n
				last_opp = North
				last_fb = False
				continue
		else:
			if dy > 0 and (not last_fb or last_opp != North) and move(North):
				y = (y + 1) % n
				last_opp = South
				last_fb = False
				continue
			if dy < 0 and (not last_fb or last_opp != South) and move(South):
				y = (y - 1) % n
				last_opp = North
				last_fb = False
				continue
			if dx > 0 and (not last_fb or last_opp != East) and move(East):
				x = (x + 1) % n
				last_opp = West
				last_fb = False
				continue
			if dx < 0 and (not last_fb or last_opp != West) and move(West):
				x = (x - 1) % n
				last_opp = East
				last_fb = False
				continue
		moved = False
		for d in DIRS:
			if d != last_opp and move(d):
				if d == North:
					y = (y + 1) % n
					last_opp = South
				elif d == South:
					y = (y - 1) % n
					last_opp = North
				elif d == East:
					x = (x + 1) % n
					last_opp = West
				else:
					x = (x - 1) % n
					last_opp = East
				moved = True
				last_fb = True
				break
		if not moved:
			if last_opp != None and move(last_opp):
				x = get_pos_x()
				y = get_pos_y()
				last_opp = None
				last_fb = False
			else:
				return False
	return x == tx and y == ty


def helper(w, x, t, k, p):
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
	global bad
	if p == 0:
		r = leg(w, x, t, k)
		return (r[0], r[1], r[2], None, None, bad)
	b = None
	if p != None:
		b0 = num_items(I_BONE)
		while get_entity_type() != E_APPLE:
			if num_items(I_BONE) != b0:
				return (None, None, None, None, None, None)
		nxt = measure()
		x = IDX[nxt[0]][nxt[1]]
		if x in p:
			x0 = x
			until = get_time() + len(p) * 0.038
			while x == x0 and get_time() < until:
				if num_items(I_BONE) != b0 or get_entity_type() != E_APPLE:
					return (None, None, None, None, None, None)
				nxt = measure()
				x = IDX[nxt[0]][nxt[1]]
			if x in p:
				return (None, None, None, None, None, None)
		if k >= 10:
			b = spawn_drone(helper, w, x, t, k, 0)
	else:
		if k >= 10:
			b = spawn_drone(helper, w, x, t, k, 0)
	if not fly(PX[x], PY[x]):
		return (None, None, None, None, None, None)
	if b != None:
		r = wait_for(b)
		oc_h = occ
		for _ci in r[0]:
			t += 1
			oc_h[_ci] = t
		bad = r[5]
	else:
		r = leg(w, x, t, k)
		t += len(r[0])
	h = None
	if k + 2 <= HL:
		h = spawn_drone(helper, x, -1, t, k + 1, r[0])
	b0 = num_items(I_BONE)
	_et = get_entity_type()
	while _et != E_APPLE:
		if _et == E_DINO:
			return (None, None, None, None, None, None)
		if num_items(I_BONE) != b0:
			return (None, None, None, None, None, None)
		_et = get_entity_type()
	nxt = measure()
	y = IDX[nxt[0]][nxt[1]]
	if y in r[0]:
		y0 = y
		until = get_time() + len(r[0]) * 0.038
		while y == y0 and get_time() < until:
			if num_items(I_BONE) != b0 or get_entity_type() != E_APPLE:
				return (None, None, None, None, None, bad)
			nxt = measure()
			y = IDX[nxt[0]][nxt[1]]
		if y in r[0]:
			return (None, None, None, None, None, bad)
	r2 = leg(x, y, t, k + 1)
	return (r2[0], r2[1], r2[2], h, nxt, bad)




DIP_K_MAX = 85
DIP_MIN_SAVE = 2
DIP_BUF = 2

def dino_geo_chk4(ch, d0, n0, d1, n1, d2, n2, ld, ln, rd, st, low0, d5=0, n5=0):
	nbd = NB_D
	oc = occ
	c = ch
	lim = low0
	if n0:
		nb = nbd[d0]
		for _j in range(n0):
			c = nb[c]
			if oc[c] >= lim:
				return False
			lim += 1
	if n1:
		nb = nbd[d1]
		for _j in range(n1):
			c = nb[c]
			if oc[c] >= lim:
				return False
			lim += 1
	if n2:
		if n2 == 1:
			c = nbd[d2][c]
			if oc[c] >= lim:
				return False
			lim += 1
		else:
			nb = nbd[d2]
			for _j in range(n2):
				c = nb[c]
				if oc[c] >= lim:
					return False
				lim += 1
	lim -= 2
	if ln:
		if ln == 1:
			c = nbd[ld][c]
			if oc[c] >= lim:
				return False
			lim += 1
		else:
			nb = nbd[ld]
			for _j in range(ln):
				c = nb[c]
				if oc[c] >= lim:
					return False
				lim += 1
	if st:
		nb = nbd[rd]
		for _j in range(st):
			c = nb[c]
			if oc[c] >= lim:
				return False
			lim += 1
	if n5:
		nb = nbd[d5]
		for _j in range(n5):
			c = nb[c]
			if oc[c] >= lim:
				return False
			lim += 1
	return True

def dino_sync_occ(occ_i, tt, n_ch, ch_h):
	s_i = occ_i
	if tt > s_i:
		s_i = tt
	if s_i < n_ch:
		oc = occ
		for tq in range(s_i, n_ch):
			oc[ch_h[tq] % 256] = tq
	return n_ch


def dino_find_dip(ch, ca, ca_m, u, tail, tt, n_ch, ch_h, ht_off, k, occ_i):
	if ch < 128:
		if ca >= 128:
			if ch >= 72 or ca < 184:
				return (None, occ_i)
			hx = PX[ch]
			ax = PX[ca]
			hy = PY[ch]
			ay = PY[ca]
			ub = u - ch
			idx_l = IDX
			n0 = ax - hx
			d0 = 1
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
				ry = hy + 1
				n1 = n0
				n0 = hy - ay
				ln = ry - ay
				d0 = 2
				d1 = 1
			st = ax - 7
			rd = 3
			umin = ub - 8 - 8 * ry
			if umin <= tail + 1:
				return (None, occ_i)
			tot = n0 + n1 + ln + st
			ck = tt + tot + 1
			if ck >= n_ch or ch_h[ck] > ca_m:
				return (None, occ_i)
			reju = ub + idx_l[7][ry]
			tta = tt + tot - 1
			if reju > umin - k + 253 or (tta < n_ch and reju - 252 > ch_h[tta]):
				return (None, occ_i)
			if occ_i < n_ch:
				occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
			if dino_geo_chk4(ch, d0, n0, d1, n1, 0, 0, ld, ln, rd, st, tt):
				return ((((d0, n0), (d1, n1), (ld, ln), (rd, st)), reju, umin), occ_i)
			if ln == 0:
				ck_x = ck + 1
				if ck_x < n_ch and ch_h[ck_x] <= ca_m and ay <= 14:
					umin_x = umin - 8
					if umin_x > tail + 1:
						tta_x = tta + 1
						reju_x = ub + idx_l[7][ay + 1]
						if reju_x <= umin_x - k + 253 and (tta_x >= n_ch or reju_x - 252 <= ch_h[tta_x]):
							if dino_geo_chk4(ch, 0, n1, 1, n0, 0, 0, 0, 1, 3, st, tt):
								return ((((0, n1), (1, n0), (0, 1), (3, st)), reju_x, umin_x), occ_i)
			return (None, occ_i)
		if ca >= ch + 8:
			return (None, occ_i)
		hy = PY[ch]
		ay = PY[ca]
		if ay > hy:
			return (None, occ_i)
		vdir = 2
		rdir = 0
		ady = hy - ay
		ry = hy + 1
		ub = u - ch
		umin = ub + 8 * ay
		xlo = 0
		xhi = 7
	else:
		if ca < 128:
			if ch >= 200 or ca < 56:
				return (None, occ_i)
			hx = PX[ch]
			ax = PX[ca]
			hy = PY[ch]
			ay = PY[ca]
			ub = u - ch
			idx_l = IDX
			n0 = hx - ax
			d0 = 3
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
				ry = hy - 1
				n1 = n0
				n0 = ay - hy
				ln = ay - ry
				d0 = 0
				d1 = 3
			st = 8 - ax
			rd = 1
			umin = ub + 8 * ry
			if umin <= tail + 1:
				return (None, occ_i)
			tot = n0 + n1 + ln + st
			ck = tt + tot + 1
			if ck >= n_ch or ch_h[ck] > ca_m:
				return (None, occ_i)
			reju = ub + idx_l[8][ry]
			tta = tt + tot - 1
			if reju > umin - k + 253 or (tta < n_ch and reju - 252 > ch_h[tta]):
				return (None, occ_i)
			if occ_i < n_ch:
				occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
			if dino_geo_chk4(ch, d0, n0, d1, n1, 0, 0, ld, ln, rd, st, tt):
				return ((((d0, n0), (d1, n1), (ld, ln), (rd, st)), reju, umin), occ_i)
			if ln == 0:
				ck_x = ck + 1
				if ck_x < n_ch and ch_h[ck_x] <= ca_m and ay >= 1:
					umin_x = umin - 8
					if umin_x > tail + 1:
						tta_x = tta + 1
						reju_x = ub + idx_l[8][ay - 1]
						if reju_x <= umin_x - k + 253 and (tta_x >= n_ch or reju_x - 252 <= ch_h[tta_x]):
							if dino_geo_chk4(ch, 2, n1, 3, n0, 0, 0, 2, 1, 1, st, tt):
								return ((((2, n1), (3, n0), (2, 1), (1, st)), reju_x, umin_x), occ_i)
			return (None, occ_i)
		if ca >= ch + 8:
			return (None, occ_i)
		hy = PY[ch]
		ay = PY[ca]
		if ay < hy:
			return (None, occ_i)
		vdir = 0
		rdir = 2
		ady = ay - hy
		ry = hy - 1
		ub = u - ch
		umin = ub + 248 - 8 * ay
		xlo = 8
		xhi = 15
	if umin <= tail + 1:
		return (None, occ_i)
	hx = PX[ch]
	ax = PX[ca]
	dx = ax - hx
	if dx < 0:
		hd = 3
		adx = -dx
	else:
		hd = 1
		adx = dx
	tot0 = 2 * ady + adx
	ck0 = tt + tot0 + 1
	if ck0 >= n_ch or ch_h[ck0] > ca_m:
		return (None, occ_i)
	idx_l = IDX
	tn_b2 = umin - k + 253
	low0 = tt
	if adx > 0:
		_f1 = False
		if ady > 0 and idx_l[ax][hy] > ch:
			reju = ub + idx_l[ax][hy]
			tta = tt + tot0 - 1
			if reju <= tn_b2 and (tta >= n_ch or reju - 252 <= ch_h[tta]):
				if occ_i < n_ch:
					occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
				if dino_geo_chk4(ch, hd, adx - 1, vdir, ady, hd, 1, 0, 0, rdir, ady, low0):
					return ((((hd, adx - 1), (vdir, ady), (hd, 1), (rdir, ady)), reju, umin), occ_i)
				_f1 = True
		if ry >= 0 and ry <= 15:
			ck1 = ck0 + 1
			if ck1 >= n_ch or ch_h[ck1] > ca_m:
				return (None, occ_i)
			if not _f1:
				reju = ub + idx_l[ax][ry]
				tta = tt + tot0
				if reju <= tn_b2 and (tta >= n_ch or reju - 252 <= ch_h[tta]):
					if occ_i < n_ch:
						occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
					if dino_geo_chk4(ch, hd, adx - 1, vdir, ady, hd, 1, 0, 0, rdir, ady + 1, low0):
						return ((((hd, adx - 1), (vdir, ady), (hd, 1), (rdir, ady + 1)), reju, umin), occ_i)
	if ry < 0 or ry > 15:
		return (None, occ_i)
	ck2 = ck0 + 2
	if ck2 < n_ch and ch_h[ck2] <= ca_m:
		tta = tt + tot0 + 1
		tn = tn_b2
		if tta < n_ch:
			_tv = ch_h[tta] + 252
			if _tv < tn:
				tn = _tv
		if adx > 0:
			if dx > 0:
				ax2 = ax + 1
				ld2 = 1
			else:
				ax2 = ax - 1
				ld2 = 3
			if ax2 >= xlo and ax2 <= xhi:
				reju = ub + idx_l[ax2][ry]
				if reju <= tn:
					if occ_i < n_ch:
						occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
					if dino_geo_chk4(ch, hd, adx, vdir, ady, 0, 0, ld2, 1, rdir, ady + 1, low0):
						return ((((hd, adx), (vdir, ady), (ld2, 1), (rdir, ady + 1)), reju, umin), occ_i)
			ck3 = ck0 + 3
			if ck3 < n_ch and ch_h[ck3] <= ca_m:
				c1 = NB_D[rdir][ch]
				if occ_i < n_ch:
					occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
				if occ[c1] < low0:
					if adx >= 2:
						reju = ub + idx_l[ax][ry]
						tta = tt + tot0 + 2
						if reju <= tn_b2 and (tta >= n_ch or reju - 252 <= ch_h[tta]):
							if dino_geo_chk4(c1, hd, adx - 1, vdir, ady + 1, hd, 1, 0, 0, rdir, ady + 1, low0 + 1):
								return ((((rdir, 1), (hd, adx - 1), (vdir, ady + 1), (hd, 1), (rdir, ady + 1)), reju, umin), occ_i)
					ck4 = ck0 + 4
					if ck4 < n_ch and ch_h[ck4] <= ca_m and ax2 >= xlo and ax2 <= xhi:
						tta = tt + tot0 + 3
						reju = ub + idx_l[ax2][ry]
						if reju <= tn_b2 and (tta >= n_ch or reju - 252 <= ch_h[tta]):
							if dino_geo_chk4(ch, rdir, 1, hd, adx, vdir, ady + 1, ld2, 1, rdir, ady + 1, low0):
								return ((((rdir, 1), (hd, adx), (vdir, ady + 1), (ld2, 1), (rdir, ady + 1)), reju, umin), occ_i)
		else:
			for ax2, ld2 in ((ax + 1, 1), (ax - 1, 3)):
				if ax2 >= xlo and ax2 <= xhi:
					reju = ub + idx_l[ax2][ry]
					if reju <= tn:
						if occ_i < n_ch:
							occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
						if dino_geo_chk4(ch, vdir, ady, 0, 0, 0, 0, ld2, 1, rdir, ady + 1, low0):
							return ((((vdir, ady), (ld2, 1), (rdir, ady + 1)), reju, umin), occ_i)
	if adx > 0 and ady > 0:
		umin_v = umin - 8
		if umin_v > tail + 1:
			if ch < 128:
				ay2 = ay - 1
			else:
				ay2 = ay + 1
			if dx > 0:
				bx = hx - 1
				bd = 3
			else:
				bx = hx + 1
				bd = 1
			if ay2 >= 0 and ay2 <= 15 and bx >= xlo and bx <= xhi:
				tot_s = 2 * ady + 2 * adx + 3
				ck_s = tt + tot_s + 1
				if ck_s < n_ch and ch_h[ck_s] <= ca_m:
					c_a2 = NB_D[vdir][ca]
					_fs = False
					if idx_l[bx][hy] > ch:
						reju_s = ub + idx_l[bx][hy]
						tta_s = tt + tot_s - 1
						if reju_s <= umin_v - k + 253 and (tta_s >= n_ch or reju_s - 252 <= ch_h[tta_s]):
							if occ_i < n_ch:
								occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
							if occ[c_a2] < low0 + ady + adx - 2 and dino_geo_chk4(ch, vdir, ady, hd, adx, vdir, 1, bd, adx + 1, rdir, ady + 1, low0):
								return ((((vdir, ady), (hd, adx), (vdir, 1), (bd, adx + 1), (rdir, ady + 1)), reju_s, umin_v), occ_i)
							_fs = True
					ck_s2 = ck_s + 1
					if not _fs and ck_s2 < n_ch and ch_h[ck_s2] <= ca_m:
						reju_s = ub + idx_l[bx][ry]
						tta_s = tt + tot_s
						if reju_s <= umin_v - k + 253 and (tta_s >= n_ch or reju_s - 252 <= ch_h[tta_s]):
							if occ_i < n_ch:
								occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
							if occ[c_a2] < low0 + ady + adx - 2 and dino_geo_chk4(ch, vdir, ady, hd, adx, vdir, 1, bd, adx + 1, rdir, ady + 2, low0):
								return ((((vdir, ady), (hd, adx), (vdir, 1), (bd, adx + 1), (rdir, ady + 2)), reju_s, umin_v), occ_i)
	if ady > 0:
		_ck_g = tt + 2 * ady + 12
		if _ck_g < n_ch and ch_h[_ck_g] <= ca_m:
			umin_v = umin - 8
			if umin_v > tail + 1:
				if ch < 128:
					_ok2c = ay >= 1
					_pairs = ((1, 0), (6, 7))
				else:
					_ok2c = ay <= 14
					_pairs = ((14, 15), (9, 8))
				if _ok2c:
					for _xo, _xr in _pairs:
						if (_xr < _xo and (hx < _xo or ax < _xo)) or (_xr > _xo and (hx > _xo or ax > _xo)):
							continue
						_dh1 = _xo - hx
						if _dh1 >= 0:
							_d1 = 1
							_n1 = _dh1
						else:
							_d1 = 3
							_n1 = -_dh1
						_dh2 = ax - _xo
						if _dh2 >= 0:
							_d3 = 1
							_n3 = _dh2
						else:
							_d3 = 3
							_n3 = -_dh2
						_dh3 = _xr - ax
						if _dh3 >= 0:
							_d5 = 1
							_n5 = _dh3
						else:
							_d5 = 3
							_n5 = -_dh3
						_base_n = _n1 + ady + _n3 + 1 + _n5
						_fc = False
						if idx_l[_xr][hy] > ch:
							_tot_c = _base_n + ady + 1
							_ck_c = tt + _tot_c + 9
							if _ck_c < n_ch and ch_h[_ck_c] <= ca_m:
								_reju_c = ub + idx_l[_xr][hy]
								_tta_c = tt + _tot_c - 1
								if _reju_c <= umin_v - k + 253 and (_tta_c >= n_ch or _reju_c - 252 <= ch_h[_tta_c]):
									if occ_i < n_ch:
										occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
									if dino_geo_chk4(ch, _d1, _n1, vdir, ady, _d3, _n3, vdir, 1, _d5, _n5, low0, rdir, ady + 1):
										return ((((_d1, _n1), (vdir, ady), (_d3, _n3), (vdir, 1), (_d5, _n5), (rdir, ady + 1)), _reju_c, umin_v), occ_i)
									_fc = True
						if not _fc and ry >= 0 and ry <= 15:
							_tot_c = _base_n + ady + 2
							_ck_c = tt + _tot_c + 9
							if _ck_c < n_ch and ch_h[_ck_c] <= ca_m:
								_reju_c = ub + idx_l[_xr][ry]
								_tta_c = tt + _tot_c - 1
								if _reju_c <= umin_v - k + 253 and (_tta_c >= n_ch or _reju_c - 252 <= ch_h[_tta_c]):
									if occ_i < n_ch:
										occ_i = dino_sync_occ(occ_i, tt, n_ch, ch_h)
									if dino_geo_chk4(ch, _d1, _n1, vdir, ady, _d3, _n3, vdir, 1, _d5, _n5, low0, rdir, ady + 2):
										return ((((_d1, _n1), (vdir, ady), (_d3, _n3), (vdir, 1), (_d5, _n5), (rdir, ady + 2)), _reju_c, umin_v), occ_i)
	return (None, occ_i)

def play():
	S = SS
	e_apple = E_APPLE
	change_hat(H_DINO)
	x0 = get_pos_x()
	y0 = get_pos_y()
	ch = IDX[x0][y0]
	if get_entity_type() != e_apple:
		change_hat(H_STRAW)
		return 0
	nxt = measure()
	lim = 6 + (abs(2 * x0 + 1 - SN) // 2 + abs(2 * y0 + 1 - SN) // 2) // 3
	q = 0
	while nxt != None and abs(nxt[0] - x0) + abs(nxt[1] - y0) > lim and q < 40:
		change_hat(H_STRAW)
		change_hat(H_DINO)
		nxt = measure()
		q += 1
	if DINO_SH != None:
		dino_wait_setup()
		if not DINO_BG[0]:
			dino_bg()
	else:
		if not DINO_BG[0]:
			dino_bg()
		v = -S - 2
		for i in range(S):
			occ[i] = v
			bad[i] = -5
	t = 0
	occ[ch] = 0
	global hist
	hist = [ch]
	ca = ch
	ax = 0
	ay = 0
	k = 0
	m = 0
	cum = 0
	last = False
	done = False
	global SPLITS
	global FALLS
	SPLITS = 0
	FALLS = 0
	tried = -1
	global bad
	if HL >= 2:
		k = 1
		ca = IDX[nxt[0]][nxt[1]]
		h = spawn_drone(helper, ch, ca, t, k, None)
		r = leg(ch, ca, t, k)
		while True:
			cells = r[0]
			ds = r[1]
			if r[2]:
				for d_j in ds:
					move(d_j)
				t += len(ds)
				hist += cells
			else:
				for j in range(len(ds)):
					if not move(ds[j]):
						break
					t += 1
					hist.append(cells[j])
				done = True
				break
			ch = ca
			if get_entity_type() != e_apple:
				done = True
				break
			if h != None:
				r = wait_for(h)
				if r[5] != None:
					bad = r[5]
			if h == None or r[0] == None:
				nxt = measure()
				if k >= HL:
					break
				_q0 = t - k
				if _q0 < 0:
					_q0 = 0
				for _q in range(_q0, t + 1):
					occ[hist[_q]] = _q
				k += 1
				ca = IDX[nxt[0]][nxt[1]]
				h = spawn_drone(helper, ch, ca, t, k, None)
				r = leg(ch, ca, t, k)
			else:
				h = r[3]
				nxt = r[4]
				k += 1
				ca = IDX[nxt[0]][nxt[1]]
	if t > 0 and not done:
		_q0 = t - k
		if _q0 < 0:
			_q0 = 0
		for _q in range(_q0, t + 1):
			occ[hist[_q]] = _q
	fsteps = 0
	f_idx = IDX
	f_px = PX
	f_py = PY
	f_nb2 = NB2
	f_ord = ORD
	f_oc = occ
	f_bd = bad
	f_dr = DIRS
	f_hs = hist
	while k < FREE_LIMIT and not done:
		if ch == ca:
			k += 1
			ax, ay = nxt
			ca = f_idx[ax][ay]
			fsteps = 0
		low = t + 1 - k
		need = k + ROOM
		if PLAN and tried != k:
			tried = k
			if k >= 26:
				pl = plan(ch, ax, ay, t, low, need, True)
				if pl == None and M6_MAX_FALL == 0:
					break
			else:
				pl = plan(ch, ax, ay, t, low, need)
			if pl != None:
				cells = pl[0]
				ds = pl[1]
				for d_j in ds:
					move(d_j)
				t += len(cells)
				hist += cells
				if done:
					break
				ch = ca
				nxt = measure()
				if nxt == None:
					done = True
					break
				continue
		dx = ax - f_px[ch]
		dy = ay - f_py[ch]
		if dx > 0:
			s = 0
		elif dx < 0:
			s = 6
		else:
			s = 12
		if dy < 0:
			s += 2
		elif dy == 0:
			s += 4
		if abs(dx) < abs(dy):
			s += 1
		nbs = f_nb2[ch]
		e = -1
		fb = -1
		mk = NOM
		for d in f_ord[s]:
			c = nbs[d]
			if f_oc[c] < low and f_bd[c] != t:
				if fb < 0:
					fb = d
				if k >= 26:
					r = chk_line(c, low)
				else:
					r = chk(c, low, need)
				if r != None:
					e = d
					mk = r
					break
		if e < 0:
			FALLS += 1
			e = fb
			if e < 0:
				done = True
				break
		ch = nbs[e]
		if not move(f_dr[e]):
			done = True
			break
		t += 1
		hist.append(ch)
		f_oc[ch] = t
		fsteps += 1
		if k >= 26 and fsteps >= M6_MAX_FALL:
			break
		for x in mk:
			f_bd[x] = t
		if ch == ca:
			nxt = measure()
			if nxt == None:
				done = True
				break
	get_tables()
	# from here on the move history is kept by move count: the last k moves copied over

	m = 0
	cum = 0
	cur_c = ch
	qq = t - 1
	qmin = t - k
	while qq >= qmin:
		cc = hist[qq]
		dd = cur_c - cc
		if dd < 0:
			dd += S
		if dd >= 1 and cum + dd + (k - m - 1) <= S - 2:
			m += 1
			cum += dd
			cur_c = cc
			qq -= 1
		else:
			break
	l_idx = IDX
	l_ed = EDGES
	l_oc = occ
	l_bd = bad
	l_nb2 = NB2
	l_dr = DIRS
	l_st = M6_LIN_STEP
	sm2 = S - 2
	sm2_k = sm2 - k
	low = t + 1 - k
	_p3f = False
	if not done and m < k:
		_u0 = ch + 512
		_cu = _u0
		_lu = _u0 - 245
		_ht0 = t - k
		_p3f = True
		for _q in range(k - 1, -1, -1):
			_d0 = (_u0 - hist[_ht0 + _q]) % 256
			if _d0 == 0:
				_d0 = 256
			_uj = _u0 - _d0
			if _uj >= _cu:
				_uj = _cu - 1
			if _uj < _lu:
				_p3f = False
				break
			_cu = _uj
	while not done and not _p3f:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			sm2_k -= 1
			low -= 1
			ax, ay = nxt
			ca = l_idx[ax][ay]
		d = 0
		mk = None
		lim = ca - ch
		if lim < 0:
			lim += S
		room = sm2_k - cum + m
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
								r = alive(c, low, 12)
								if r != None:
									d = dj
									way = wj
									ch = c
									mk = r
									break
								continue
							r = sides(c, l_nb2[c], low, 12)
							if r != None:
								d = dj
								way = wj
								ch = c
								mk = r
								break
						else:
							if l_oc[u1] < low:
								if l_oc[u3] < low:
									r = sides(c, l_nb2[c], low, -12)
								else:
									r = alive(c, low, 12)
							elif l_oc[u3] < low:
								r = alive(c, low, 12)
							else:
								r = sides(c, l_nb2[c], low, 12)
							if r != None:
								d = dj
								way = wj
								ch = c
								mk = r
								break
		if d > 0:
			m += 1
			cum += d
		else:
			m = 0
			cum = 0
			e, mk = free_step(ch, ax, ay, low, 14, t)
			if e < 0:
				done = True
				break
			way = l_dr[e]
			ch = l_nb2[ch][e]
		if not move(way):
			done = True
			break
		t += 1
		low += 1
		hist.append(ch)
		l_oc[ch] = t
		if mk:
			for x in mk:
				l_bd[x] = t
		if ch == ca:
			nxt = measure()
			if nxt == None:
				done = True
				break
		if m >= k:
			break
		_u0 = ch + 512
		_cu = _u0
		_lu = _u0 - 245
		_ht0 = t - k
		_p3f = True
		for _q in range(k - 1, -1, -1):
			_d0 = (_u0 - hist[_ht0 + _q]) % 256
			if _d0 == 0:
				_d0 = 256
			_uj = _u0 - _d0
			if _uj >= _cu:
				_uj = _cu - 1
			if _uj < _lu:
				_p3f = False
				break
			_cu = _uj
		if _p3f:
			break
	tu = U_TAB
	tu_d = U_TAB_D
	p4_oc = occ
	p4_nbd = NB_D
	nxm = NXM_E
	c_idx = IDX
	u = ch + 512
	cur_u = u
	ch_h = []
	for _q in range(k + 1):
		ch_h.append(0)
	ch_h[k] = cur_u
	ht_off = t - k
	if _p3f:
		for _q in range(k - 1, -1, -1):
			_d = (u - hist[ht_off + _q]) % 256
			if _d == 0:
				_d = 256
			_uj = u - _d
			if _uj >= cur_u:
				_uj = cur_u - 1
			cur_u = _uj
			ch_h[_q] = cur_u
		dip_exp = k + k + 6
	else:
		for _q in range(k - 1, -1, -1):
			_c = hist[ht_off + _q]
			_d = (cur_u - _c) % 256
			if _d == 0:
				_d = 256
			cur_u -= _d
			ch_h[_q] = cur_u
		dip_exp = 0
	for _q in range(256):
		p4_oc[_q] = -1
	for _q in range(k + 1):
		p4_oc[hist[ht_off + _q]] = _q
	ap = ch_h.append
	occ_i = len(ch_h)
	p4_dr = DIRS
	while not done and k < K2:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			ca = c_idx[nxt[0]][nxt[1]]
		if u >= 1280:
			sh = u - (u % 256) - 256
			u -= sh
			n_h = len(ch_h)
			for _q in range(n_h - k - 1, n_h):
				ch_h[_q] -= sh
		dc = ca - ch
		if dc < 0:
			dc += 256
		ca_u = u + dc
		ca_m = ca_u - 256
		n_ch = len(ch_h)
		tt = n_ch - k
		tail = ch_h[tt]
		if ca_m >= tail:
			if u - tail >= 255:
				break
			if k <= DIP_K_MAX and ca_m > tail:
				_found, occ_i = dino_find_dip(ch, ca, ca_m, u, tail, tt, n_ch, ch_h, ht_off, k, occ_i)
				if _found != None:
					_legs, rejoin_u, u_min = _found
					_ti = n_ch - 1
					for _dd, _nn in _legs:
						if _nn:
							_ww = p4_dr[_dd]
							_nb = p4_nbd[_dd]
							for _j in range(_nn):
								move(_ww)
								ch = _nb[ch]
								_ti += 1
								p4_oc[ch] = _ti
								ap(u_min)
								if ch == ca:
									nxt = measure()
									if nxt == None:
										last = True
										done = True
										break
									ca = c_idx[nxt[0]][nxt[1]]
									k += 1
							if done:
								break
					if done:
						break
					occ_i = len(ch_h)
					ch_h[occ_i - 1] = rejoin_u
					_ei = occ_i - 2
					ch_h[_ei] = u_min
					_val = u_min - 1
					_ib = _ei - 1
					while _ib >= 0 and ch_h[_ib] > _val:
						ch_h[_ib] = _val
						_val -= 1
						_ib -= 1
					u = rejoin_u
					dip_exp = occ_i + k + 5
					continue
			if n_ch < dip_exp:
				tu_c = tu_d
			else:
				tu_c = tu
			while ca_m >= ch_h[tt + 15]:
				for tail in ch_h[tt:tt + 16]:
					d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u = tu_c[u]
					if k_sd2 >= tail:
						move(d_nx)
						u = k_u1
					elif tail <= k_sw2m:
						move(d_sw2)
						u = k_st2
					elif k_sd1 < tail:
						move(d_sw1)
						u = k_st1
					else:
						move(d_nx)
						u = k_u1
					ap(u)
				tt += 16
			if ca_m >= ch_h[tt + 7]:
				for tail in ch_h[tt:tt + 8]:
					d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u = tu_c[u]
					if k_sd2 >= tail:
						move(d_nx)
						u = k_u1
					elif tail <= k_sw2m:
						move(d_sw2)
						u = k_st2
					elif k_sd1 < tail:
						move(d_sw1)
						u = k_st1
					else:
						move(d_nx)
						u = k_u1
					ap(u)
				tt += 8
			tail = ch_h[tt]
			while ca_m >= tail:
				d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u = tu_c[u]
				if k_sd2 >= tail:
					move(d_nx)
					u = k_u1
				elif tail <= k_sw2m:
					move(d_sw2)
					u = k_st2
				elif k_sd1 < tail:
					move(d_sw1)
					u = k_st1
				else:
					move(d_nx)
					u = k_u1
				ap(u)
				tt += 1
				tail = ch_h[tt]
		if n_ch < dip_exp:
			while u + 1 < ca_u and ca_u >= tail + 250:
				move(tu[u][0])
				u += 1
				ap(u)
				tt += 1
				tail = ch_h[tt]
		while u < ca_u:
			d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u = tu[u]
			if k_st2 > ca_u:
				if ca_u < k_g2:
					for q in range(u + 1, ca_u + 1):
						move(nxm[q])
						ap(q)
					u = ca_u
					break
				move(d_nx)
				u = k_u1
			elif ca_u < k_sw2u:
				move(d_sw2)
				u = k_st2
			elif k_st1 <= ca_u:
				move(d_sw1)
				u = k_st1
			else:
				move(d_nx)
				u = k_u1
			ap(u)
		ch = ca
		nxt = measure()
		if nxt == None:
			done = True
			break
	t = ht_off + len(ch_h) - 1
	if not done:
		m6_get_4x8()
		rby = M6_RBY
		r0 = M6_R0
		cby = M6_CBY
		base_t = M6_BASE_T
		btei = M6_BTEI
		m8s = M6_M8S
		m8s2 = M6_G8T
		rpos = M6_RPOS
		rpos0 = rpos[0]
		best_mt = M6_BEST_M
		dvs = M6_DVS
		tbs = M6_TBS
		dv0 = dvs[0]
		tb0 = tbs[0]
		dvc = M6_DVC
		tbc = M6_TBC
		cpos = M6_CPOS
		cbest = M6_CBEST
		pair2 = M6_PAIR2
		mod8 = M6_MOD8
		cellt = M6_CELLT
		m6_seg = M6_SEG
		c_nxt1 = (1, 2, 3, 4, 5, 6, 7, 0)
		base_p0 = rpos0[0]
		blast = [-257, -257, -257, -257, -257, -257, -257, -257]
		sst = [0, 1, 2, 3, 4, 5, 6, 7]
		sdat = [base_t[0], base_t[1], base_t[2], base_t[3], base_t[4], base_t[5], base_t[6], base_t[7]]
		n_ch = len(ch_h)
		if n_ch < dip_exp:
			dino_sync_occ(occ_i, n_ch - 1 - k, n_ch, ch_h)
			_min_t = n_ch - 1 - k
			for _c in range(256):
				_ot = occ[_c]
				if _ot >= _min_t and _ot < n_ch - 1:
					_sg = m6_seg[_c]
					if ht_off + _ot + 1 > blast[_sg]:
						blast[_sg] = ht_off + _ot + 1
		else:
			for q_i in range(n_ch - 1 - k, n_ch - 1):
				blast[m6_seg[ch_h[q_i] % 256]] = ht_off + q_i + 1
		hx = PX[ch]
		hy = PY[ch]
		if hx < 8:
			seg = hy // 4
			i = base_p0[(7 - hx) * 4 + (hy - 4 * seg)]
		else:
			sb = hy // 4
			seg = 7 - sb
			i = base_p0[(hx - 8) * 4 + (4 * sb + 3 - hy)]
		c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = sdat[seg]
		fr = False
		ktm1 = DINO_KT - 1
		if ch != ca:
			nxt = (PX[ca], PY[ca])
			k -= 1
		if not last:
			while k < ktm1:
				k += 1
				ax, ay = nxt
				ab, la0, cla0, cla1, bm0_c, ia0_c, c_la1, c_la2, c_l10, c_l20 = cellt[ax][ay]
				sa = sst[ab]
				if sa == seg:
					if c_sk == 0:
						ia = c_pos[la0]
						if ia > i:
							if fr:
								bid = dv0[c_sm][i]
								if bid >= 0:
									m2 = tb0[bid][la0]
									if m2 != c_sm:
										ia2 = rpos0[m2][la0]
										if ia2 < ia:
											dt_n = r0[seg][m2]
											sdat[seg] = dt_n
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = dt_n
											ia = ia2
							for q in c_dir[i:ia]:
								move(q)
							t += ia - i
							i = ia
							nxt = measure()
							if nxt == None:
								last = True
								break
							continue
					elif c_sk < 0:
						if c_sl == 2:
							la = c_l10 + 4 * (ab - sa)
						else:
							la = c_l20 + 4 * (ab - sa)
						ia = c_pos[la]
						if ia > i:
							if fr:
								jn_s = c_sl - 1
								bid = dvs[jn_s][c_sm][i]
								if bid >= 0:
									m2 = tbs[jn_s][bid][la]
									if m2 != c_sm:
										ia2 = rpos[jn_s][m2][la]
										if ia2 < ia:
											dt_n = rby[seg][jn_s][m2]
											sdat[seg] = dt_n
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = dt_n
											ia = ia2
							for q in c_dir[i:ia]:
								move(q)
							t += ia - i
							i = ia
							nxt = measure()
							if nxt == None:
								last = True
								break
							continue
					else:
						if c_sk <= 2:
							cla = cla0
						else:
							cla = cla1
						ia = c_pos[cla]
						if ia > i:
							if fr:
								ct = (c_sk - 1) // 2
								bid = dvc[ct][c_sm][i]
								if bid >= 0:
									m2 = tbc[ct][bid][cla]
									if m2 != c_sm:
										ia2 = cpos[ct][m2][cla]
										if ia2 < ia:
											dt_n = cby[c_sk - 1][m2]
											sdat[seg] = dt_n
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = dt_n
											ia = ia2
							for q in c_dir[i:ia]:
								move(q)
							t += ia - i
							i = ia
							nxt = measure()
							if nxt == None:
								last = True
								break
							continue
				p_row = pair2[ab]
				while True:
					if i:
						if c_sk == 0:
							for q in c_suf[i]:
								move(q)
						else:
							be_i, bi_i = btei[i]
							if i < be_i:
								for q in c_dir[i:be_i]:
									move(q)
							for q in c_suf[bi_i]:
								move(q)
						move(c_ex)
						t += c_s32 - i
					else:
						for q in c_dir:
							move(q)
						move(c_ex)
						t += c_s32
					blast[seg] = t
					if c_sl == 1:
						seg = c_nxt1[seg]
					else:
						blast[c_nxt1[seg]] = t
						if c_sl == 3:
							blast[mod8[seg + 2]] = t
						seg = mod8[seg + c_sl]
					i = 0
					fr = False
					c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = sdat[seg]
					p = p_row[seg]
					if p < 0:
						if c_sk == 0:
							while True:
								for q in c_dir:
									move(q)
								move(c_ex)
								t += 32
								blast[seg] = t
								seg = c_nxt1[seg]
								c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = sdat[seg]
								p = p_row[seg]
								if p >= 0 or c_sk != 0:
									break
						if p < 0:
							low = t + 1 - k
							if blast[seg] <= low:
								bs2 = m8s2[seg][c_sl]
								free = True
								for b in bs2:
									if blast[b] > low:
										free = False
										break
								if free:
									sst[seg] = seg
									sdat[seg] = base_t[seg]
									for b in bs2:
										sst[b] = b
										sdat[b] = base_t[b]
									c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = base_t[seg]
							continue
					if p == 0 and c_sk == 0:
						if blast[seg] <= t + 1 - k:
							if bm0_c != c_sm:
								dt_n = r0[seg][bm0_c]
								sdat[seg] = dt_n
								c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = dt_n
							ia = ia0_c
							fr = True
						else:
							ia = c_pos[la0]
						if ia:
							for q in c_pref[ia]:
								move(q)
							t += ia
							i = ia
						break
					low = t + 1 - k
					if blast[seg] <= low:
						ck = 0
						bm = 0
						if p >= 10:
							ck = p - 9
							if ck <= 2:
								cla = cla0
								bm = cbest[0][cla]
							else:
								cla = cla1
								bm = cbest[(ck - 1) // 2][cla]
						if bm >= 0:
							end_span = mod8[sa - seg + 8] + sdat[sa][6]
							if end_span <= 7:
								bs2 = m8s2[seg][end_span]
								free = True
								for b in bs2:
									if blast[b] > low:
										free = False
										break
								if free:
									for b in bs2:
										sst[b] = b
										sdat[b] = base_t[b]
									if ck == 0:
										if p == 1:
											la = c_la1
										elif p == 2:
											la = c_la2
										else:
											la = la0
										bm = best_mt[p][la]
										sst[seg] = seg
										dt_n = rby[seg][p][bm]
										sdat[seg] = dt_n
										c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = dt_n
										sa = seg
										ia = c_pos[la]
										fr = True
										if p > 0:
											sst[seg + 1] = seg
											if p == 2:
												sst[seg + 2] = seg
											for q in c_dir[:ia]:
												move(q)
											t += ia
											i = ia
										elif ia:
											for q in c_pref[ia]:
												move(q)
											t += ia
											i = ia
										break
									clen = 2
									if ck > 2:
										clen = 3
									dt_n = cby[ck - 1][bm]
									sdat[seg] = dt_n
									c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm = dt_n
									for b in m8s[seg][clen]:
										sst[b] = seg
									sa = seg
									ia = c_pos[cla]
									fr = True
									for q in c_dir[:ia]:
										move(q)
									t += ia
									i = ia
									break
					if seg == sa:
						if c_sk < 0:
							if c_sl == 2:
								la = c_l10 + 4 * (ab - sa)
							else:
								la = c_l20 + 4 * (ab - sa)
							ia = c_pos[la]
						else:
							if c_sk <= 2:
								cla = cla0
							else:
								cla = cla1
							ia = c_pos[cla]
						if ia:
							for q in c_dir[:ia]:
								move(q)
							t += ia
							i = ia
						break
				nxt = measure()
				if nxt == None:
					last = True
					break
		if last or k >= ktm1:
			if i < len(c_dir):
				move(c_dir[i])
			else:
				move(c_ex)
	change_hat(H_STRAW)
	FALLS = num_items(I_PWR)
	SPLITS = num_items(I_CAC)
	return k


DINO_GOAL = 0
DINO_KT = 1000000000


def dino_round():
	# a snake of k cells pays k * k * 2 ** (Dinosaurs - 1) bones: it stops at the length that
	# covers what the purchase still needs (DINO_GOAL, set by farm), when that is under a full field
	global DINO_KT
	if SN != get_world_size() or num_items(Items.Power) > FALLS or num_items(Items.Cactus) > SPLITS:
		# no other round since the last snake (it made no power or cactus): its field is empty,
		# and the next snake starts where it ended rather than in the corner
		clear()
	if SN != get_world_size():
		dino_setup()
	DINO_KT = 1000000000
	need = DINO_GOAL - num_items(Items.Bone)
	if need > 0:
		DINO_KT = (need / LVL_M[num_unlocked(Unlocks.Dinosaurs)]) ** 0.5 + 0.000001
	k = play()
	log("snake " + str(k) + " bones " + str(num_items(Items.Bone)))


# ---- what to do for a missing item -------------------------------------------------------------

def carrots_for(n):
	# make sure n carrots are on hand (seeds for pumpkins / sunflowers)
	while num_items(Items.Carrot) < n:
		cm = 2
		if num_unlocked(Unlocks.Carrots) >= 6:
			cm = 1.4
			if get_world_size() >= 16:
				cm = 1.0
		c = with_seeds({Items.Carrot: n * cm})
		if num_unlocked(Unlocks.Polyculture) > 0 and max_drones() > width():
			before_c = num_items(Items.Carrot)
			d = min(max_drones(), width() * get_world_size())
			spawn_node_v(0, d, d, (mixed_job, (c, c, {Items.Carrot: n}), (False, False)))
			if num_items(Items.Carrot) == before_c and num_items(Items.Power) < LP_PW:
				power_check()
		else:
			mixed_round((c, c, {Items.Carrot: n}, 0))


WSB = 60000
CJ_P = 5


def farm(item, amount):
	global DINO_GOAL
	if item != Items.Gold:
		power_check()
	cells = width() * get_world_size()
	if item == Items.Hay or item == Items.Wood or item == Items.Carrot:
		n = with_seeds({item: amount})
		mixed_round((n, n))
	elif item == Items.Pumpkin:
		if num_unlocked(Unlocks.Cactus) == 0 and num_unlocked(Unlocks.Pumpkins) >= 5:
			amount += 20000
		if num_unlocked(Unlocks.Expand) == 6 and num_unlocked(Unlocks.Megafarm) >= 4:
			amount += PK_RES
		if num_unlocked(Unlocks.Cactus) == 2 and num_unlocked(Unlocks.Expand) >= 7:
			# Cactus 3's pumpkins: one more round in the same batch for the seeds of the cactus
			# rounds after it, instead of a pumpkin round of its own between them
			amount += 65000
		m = LVL_M[num_unlocked(Unlocks.Pumpkins)]
		c = cells * 2 * m
		if num_unlocked(Unlocks.Cactus) == 2 and num_unlocked(Unlocks.Expand) >= 7:
			k = (amount - num_items(Items.Pumpkin) + cells * 6 * m - 1) // (cells * 6 * m)
			c = max(c, k * cells * m * 1.24 + 256)
		elif num_items(Items.Carrot) < c or num_unlocked(Unlocks.Expand) >= 6:
			# the seeds of every round this purchase still needs in one go: carrot passes between
			# pumpkin rounds start on a cleared field
			k = (amount - num_items(Items.Pumpkin)) // (cells * min(get_world_size(), 6) * m) + 1
			fm_c = 1.1
			if get_world_size() == 8 and drones() == 4:
				fm_c = 1.26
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
			# Expand 7 is affordable: first the pumpkins for the cactus seeds after it, made here
			# on the 12x12 field (6,900 in ~5 s) instead of in a 16x16 round later (~20 s with
			# the carrots for its seeds)
			carrots_for(cells * 2 * LVL_M[num_unlocked(Unlocks.Pumpkins)])
			pumpkin_round(e7 + PK_RES)
	elif item == Items.Weird_Substance and num_unlocked(Unlocks.Cactus) == 0:
		weird_round(amount)
	elif item == Items.Cactus or item == Items.Weird_Substance:
		pc = 2 * LVL_M[num_unlocked(Unlocks.Cactus)]
		while num_items(Items.Pumpkin) < cells * pc:
			farm(Items.Pumpkin, cells * pc)
		# from Mazes 3 on, cactus rounds also make weird substance (an extra pass over 1 cell in 5) until
		# WSB is banked, so the last maze needs no weird round of its own
		w = item == Items.Weird_Substance or (num_unlocked(Unlocks.Mazes) >= 3 and num_items(Items.Weird_Substance) < WSB)
		R = 1
		if (not w or (num_unlocked(Unlocks.Cactus) >= 3 and num_items(Items.Weird_Substance) >= 80)) and CJ_P > 0:
			# every round this purchase needs, with the drones staying out between them
			b = bd_cells_n()
			y = b * b * LVL_M[num_unlocked(Unlocks.Cactus)]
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
			wcap = num_items(Items.Weird_Substance) // (2 * drones())
			if w:
				wcap = 999
			R = min((amount - num_items(Items.Cactus) + y - 1) // y, num_items(Items.Pumpkin) // (b * pc), pcap, wcap)
			if R < 1:
				R = 1
		cactus_round(w, R)
	elif item == Items.Gold:
		global SUN_MZ_DONE
		n = get_world_size()
		m = LVL_M[num_unlocked(Unlocks.Mazes)]
		cost = n * m
		finds = (amount - num_items(Items.Gold)) // (n * n * m) + 2
		s_need = min(finds, 300) * cost
		if num_items(Items.Weird_Substance) < s_need:
			farm(Items.Weird_Substance, s_need)
		else:
			# the maze drones spend about one power a second each: make sure it lasts the round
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
					if MZ_AFTER_SUN and n == 12 and max_drones() == 4:
						global SUN_MZ
						SUN_MZ = mz_prep(amount)
						power_round()
						SUN_MZ = None
					else:
						power_round()
			if SUN_MZ_DONE:
				SUN_MZ_DONE = False
			else:
				maze_round(n, amount)
	elif item == Items.Bone:
		DINO_GOAL = amount
		ac = 2 * LVL_M[num_unlocked(Unlocks.Dinosaurs)] * get_world_size() * get_world_size()
		if num_items(Items.Cactus) < ac:
			farm(Items.Cactus, ac)
		else:
			dino_round()
	else:
		log("no farm for " + str(item))
		mixed_round(({Items.Hay: 100}, {}))


def add_cost(need, u):
	cost = get_cost(u)
	for it in cost:
		if it in need:
			need[it] += cost[it]
		else:
			need[it] = cost[it]


def set_need(plan, i):
	cur = {}
	add_cost(cur, plan[i][0])
	look = {}
	for j in range(i, min(i + 3, len(plan))):
		add_cost(look, plan[j][0])
	raw = {}
	add_cost(raw, plan[i][0])
	return (with_seeds(cur), with_seeds(look), raw)


def with_seeds(need):
	if num_unlocked(Unlocks.Polyculture) > 0:
		return need
	if Items.Carrot in need:
		seeds = need[Items.Carrot] // (LVL_M[num_unlocked(Unlocks.Carrots)] * 10)
		for it in [Items.Wood, Items.Hay]:
			if it in need:
				need[it] += seeds
			else:
				need[it] = seeds
	return need



WEIRD_EARLY = True


def weird_early(u, mf):
	# make this cactus round weird (about half its yield as the next maze's weird substance) when
	# that does not add a round: rounds left counting the cactus u still lacks and the maze's weird
	# substance, either way
	n = get_world_size()
	y = bd_cells_n() * bd_cells_n() * LVL_M[num_unlocked(Unlocks.Cactus)]
	c = get_cost(u)[Items.Cactus] - num_items(Items.Cactus)
	m = LVL_M[num_unlocked(Unlocks.Mazes)]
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
					# the first maze's own weird substance (one maze cost per treasure) in the same round
					# (Watering 3 sits between Mazes 1 and Megafarm 1 in PLAN, so look two entries ahead)
					n = get_world_size()
					g += ((get_cost(Unlocks.Megafarm)[Items.Gold] - num_items(Items.Gold)) // (n * n) + 2) * n
				weird_round(g)
			elif item == Items.Cactus and WEIRD_EARLY and i + 1 < len(plan) and plan[i + 1][0] == Unlocks.Megafarm and num_unlocked(Unlocks.Mazes) > 0 and weird_early(u, plan[i + 1][0]):
				# the last cactus round before a maze: half its yield as the maze's weird substance
				farm(Items.Weird_Substance, 1)
			elif item == Items.Gold and MERGE_MF and u == Unlocks.Megafarm and i + 1 < len(plan) and plan[i + 1][0] == Unlocks.Megafarm and num_unlocked(Unlocks.Megafarm) >= 2:
				global MZ_BUY
				global MZ_SPENT
				c = get_cost(u)[item]
				MZ_BUY = c
				MZ_SPENT = c
				# this maze's own versions of the maze functions
				global MZ_QN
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
				# (the faster mapping and serving stay on for the mazes that follow)
				MZ_BUY = 0
				MZ_SPENT = 0
			else:
				farm(item, get_cost(u)[item])


PLAN = [
	(Unlocks.Speed, 1),
	(Unlocks.Plant, 1),
	(Unlocks.Expand, 1),
	(Unlocks.Speed, 2),
	(Unlocks.Expand, 2),
	(Unlocks.Carrots, 1),
	(Unlocks.Speed, 3),
	(Unlocks.Expand, 3),
	(Unlocks.Grass, 2),
	(Unlocks.Trees, 1),
	(Unlocks.Trees, 2),
	(Unlocks.Watering, 1),
	(Unlocks.Watering, 2),
	(Unlocks.Carrots, 2),
	(Unlocks.Carrots, 3),
	(Unlocks.Grass, 3),
	(Unlocks.Sunflowers, 1),
	(Unlocks.Expand, 4),
	(Unlocks.Speed, 4),
	(Unlocks.Fertilizer, 1),
	(Unlocks.Trees, 3),
	(Unlocks.Watering, 3),
	(Unlocks.Mazes, 1),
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
	(Unlocks.Pumpkins, 3),
	(Unlocks.Carrots, 5),
	(Unlocks.Watering, 6),
	(Unlocks.Pumpkins, 4),
	(Unlocks.Expand, 6),
	(Unlocks.Fertilizer, 3),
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
]

run_plan(PLAN)
log("done")
