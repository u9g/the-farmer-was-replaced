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


def lvl_mult(u):
	n = num_unlocked(u)
	if n <= 1:
		return 1
	return 2 ** (n - 1)


def go_n(tx, ty, n):
	dx = (tx - get_pos_x()) % n
	if dx:
		if dx == 1:
			move(East)
		elif dx == n - 1:
			move(West)
		elif dx + dx <= n:
			for _ in range(dx):
				move(East)
		else:
			for _ in range(n - dx):
				move(West)
	dy = (ty - get_pos_y()) % n
	if dy:
		if dy == 1:
			move(North)
		elif dy == n - 1:
			move(South)
		elif dy + dy <= n:
			for _ in range(dy):
				move(North)
		else:
			for _ in range(n - dy):
				move(South)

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


def opening():
	# the first unlocks with tight loops: grass on 1x1, then a 1x3 strip, then bushes for wood
	# Plant before Expand 1 and Speed 1: a 1x1 grass cell gives 2 hay/s at any speed, and on
	# the 1x3 strip the grass can then want one of the bushes as its companion (x5 hay)
	# 1x1 grass regrows in exactly one harvest's time (0.5 s at speed 0): cut it blind
	while not can_harvest():
		pass
	for _ in range(50):
		harvest()
	unlock(Unlocks.Plant)
	for _ in range(30):
		harvest()
	unlock(Unlocks.Expand)
	# 1x3: bushes at y 0 and 1; the drone sits on the grass at y 2 while they grow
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
				# 1x3 strip: bushes on y 0 and 1 are cut the moment they ripen (the strip is
				# growth-bound), and the drone sits on the grass at y 2 cutting hay in between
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
						# kept as grass and cut on the way past: cheap hay for Grass 2 and the carrot seeds, and a
						# companion for the bushes that want grass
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


def open_grass(x, y, w, n):
	if w == 1:
		return y == OG1
	return (x + y) % OG_M == 0 and OG_M > 0


OG1 = 2
# strip: how long after planting the y 0 bush the drone leaves the grass (bushes ripen in 3.2-4.8 s)
SW_ON = True
SW_T = 3.6
OG_H = True
OG_M = 2
# Speed 2 on the 1x3 strip, before Expand 2: the strip is growth-bound (two bushes), so the
# speed costs it little, and the 3x3 farm runs at Speed 2 from its start (~6 s a run)
OPENING_WOOD = [(Unlocks.Expand, 2), (Unlocks.Speed, 2), (Unlocks.Carrots, 1)]



if num_unlocked(Unlocks.Carrots) == 0:
	opening()

WET_LO = 0.5
WET_N = 3


def wet():
	# top the cell up with water when it has run low and water is in stock
	if get_water() < WET_LO and num_items(Items.Water) >= WET_N:
		use_item(Items.Water, WET_N)


def soil():
	if get_ground_type() != Grounds.Soil:
		till()


def clear_cell():
	# harvest whatever stands here, so something else can be planted
	if get_entity_type() != None:
		harvest()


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
	job = pack[0]
	res = [job(lo, d, pack[1], pack[2])]
	k = len(hs) - 1
	while k >= 0:
		res = res + wait_for(hs[k])
		k -= 1
	return res


def all_drones(job, a, b):
	# job(i, d, a, b) runs on drone i of d; returns the list of results
	return spawn_node(0, drones(), drones(), (job, a, b))


def my_cols(i, d):
	w = width()
	return range(i * w // d, (i + 1) * w // d)


# ---- mixed farm (hay, wood, carrots) -----------------------------------------------------------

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






def sun_max():
	m = 0
	for k in SUN:
		if SUN[k] > m:
			m = SUN[k]
	return m


def sun_cell():
	# sunflower strip: only the highest-numbered sunflower is cut (8x power)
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


def mixed_cell(strip, weird, c):
	if strip and get_pos_x() < 2:
		sun_cell()
		return
	if POLY:
		tend_mixed(c)
	else:
		tend_plain(c)
	# plus shapes centred where (x + 2y) % 5 == 0 tile the field: the west and south arms were
	# just replanted, the north and east arms are cut later in this same pass
	if weird and (get_pos_x() + 2 * get_pos_y()) % 5 == 0:
		if num_items(Items.Weird_Substance) >= 1:
			use_item(Items.Weird_Substance)
		elif num_items(Items.Fertilizer) >= 1:
			use_item(Items.Fertilizer)


def tend_plain(c):
	# no companions yet: cut what is ripe and plant this cell's crop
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
# polyculture farm: a crop (not a companion cell) planted on soil below WM_LO gets one water
WM_LO = 0.25
# companion checks per planting (a failed check rerolls the plant), fewer while drones own few columns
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
		# a growing plant stays, unless a neighbour needs another type here as its companion
		if pos not in WANT or WANT[pos][0] == e:
			return
	if e != None:
		harvest()
	if pos in REQ:
		# this plant's companion claim ends with its harvest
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
		# claim the companion's cell (a companion planted for another plant claims none: its own
		# claim could make the farm cut a growing crop, and so on down a chain); if it is taken by
		# another type, replant for a new companion
		# (with two drones a wish often falls in the other drone's columns: one reroll, then keep it)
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
				if cp not in WANT:
					WANT[cp] = (comp[0], pos)
					REQ[pos] = cp
					return
				# taken: the newest plant holds the cell (for its type)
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
	# tend_mixed for mixed_job's own columns, with the round's yields and reroll count cached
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
	gi = []
	gv = []
	for it in goal:
		gi.append(it)
		gv.append(goal[it])
	gn = len(gi)
	g0 = gi[0]
	v0 = gv[0]
	e_grass = Entities.Grass
	e_car = Entities.Carrot
	e_tree = Entities.Tree
	g_soil = Grounds.Soil
	i_wat = Items.Water
	i_pw = Items.Power
	rrk = RRK[0]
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


YLD = {}
RRK = [1]

F_CE = None
F_CO = None
P_PLAN = None



def mixed_job(i, d, need, flags):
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
	n = get_world_size()
	w = width()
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
		# two or more drones on an unlock's round: pass after pass until it is affordable, checked every
		# column (as one drone does), each drone carrying on from the column it stopped at last round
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
				# a mix of crop types lets some plants find their companion (x5 even before polyculture)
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
	# one drone, no polyculture: pass after pass until the current unlock is affordable;
	# a torus walk (n - 1 steps north per column, then east) visits n * n cells in n * n moves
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
			# Call third(ce, co) ONCE per pass instead of 3x!
			cl = [ce, co, third(ce, co)]
			f0 = TF[cl[0]]
			f1 = TF[cl[1]]
			f2 = TF[cl[2]]
			fs = [f0, f1, f2]
			fa = fs[y]
			fb = fs[(y + 1) % 3]
			fc = fs[(y + 2) % 3]
			fa()
			move(North)
			fb()
			move(North)
			fc()
			if gn == 1:
				if num_items(g0) >= v0:
					return 0
			elif gn == 2:
				if num_items(g0) >= v0 and num_items(g1) >= v1:
					return 0
			else:
				done = True
				for q in range(gn):
					if num_items(gi[q]) < gv[q]:
						done = False
				if done:
					return 0
			move(East)
			fc()
			move(North)
			fa()
			move(North)
			fb()
			if gn == 1:
				if num_items(g0) >= v0:
					return 0
			elif gn == 2:
				if num_items(g0) >= v0 and num_items(g1) >= v1:
					return 0
			else:
				done = True
				for q in range(gn):
					if num_items(gi[q]) < gv[q]:
						done = False
				if done:
					return 0
			move(East)
			fb()
			move(North)
			fc()
			move(North)
			fa()
			if gn == 1:
				if num_items(g0) >= v0:
					return 0
			elif gn == 2:
				if num_items(g0) >= v0 and num_items(g1) >= v1:
					return 0
			else:
				done = True
				for q in range(gn):
					if num_items(gi[q]) < gv[q]:
						done = False
				if done:
					return 0
			move(East)
			PEND[Items.Hay] = 0
			PEND[Items.Wood] = 0
			PEND[Items.Carrot] = 0
	if (n == 4 or n == 6) and w == n:
		y0 = y % 2
		pi1 = -1
		if len(flags) > 3:
			pi1 = flags[3]
		e_grass = Entities.Grass
		e_tree = Entities.Tree
		e_bush = Entities.Bush
		e_car = Entities.Carrot
		g_soil = Grounds.Soil
		i_wood = Items.Wood
		i_car = Items.Carrot
		i_hay = Items.Hay
		i_wat = Items.Water
		pend = PEND
		wt_lo = WT_LO
		yc_t = YC[e_tree]
		yc_b = YC[e_bush]
		yc_c = YC[e_car]
		has_sun = num_unlocked(Unlocks.Sunflowers) > 0
		while True:
			p = choose3()
			ce = p[0]
			co = p[1]
			if ce == co and plant_on:
				if ce == e_grass and FL[2]:
					ce = e_tree
				elif ce == e_grass:
					co = e_bush
				else:
					co = e_grass
			fe = TF[ce]
			fo = TF[co]
			for i in range(n):
				if i > 0:
					done = False
					if gn == 1:
						done = num_items(g0) >= v0
					elif gn == 2:
						done = num_items(g0) >= v0 and num_items(g1) >= v1
					else:
						done = True
						for q in range(gn):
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
						if num_unlocked(Unlocks.Sunflowers) > 0 and num_items(Items.Power) < PM_LO:
							return 0
						it0 = lacking(P_PLAN[pi1][0])
						if it0 != i_hay and it0 != i_wood and it0 != i_car:
							return 0
						NEED = set_need(P_PLAN, pi1)
						goal = NEED[2]
						need_vars()
						lt = lvl_mult(Unlocks.Trees)
						lc = lvl_mult(Unlocks.Carrots)
						yc_t = 5 * lt * 2
						yc_b = lt * 2
						yc_c = lc * 2
						YC[e_tree] = yc_t
						YC[e_bush] = yc_b
						YC[e_car] = yc_c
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
						pend[i_hay] = 0
						pend[i_wood] = 0
						pend[i_car] = 0
						p = choose3()
						ce = p[0]
						co = p[1]
						if ce == co and plant_on:
							if ce == e_grass and FL[2]:
								ce = e_tree
							elif ce == e_grass:
								co = e_bush
							else:
								co = e_grass
						fe = TF[ce]
						fo = TF[co]
					move(East)
					x = (x + 1) % n
					if i % 2 == 0 and not done:
						p = choose3()
						ce = p[0]
						co = p[1]
						if ce == co and plant_on:
							if ce == e_grass and FL[2]:
								ce = e_tree
							elif ce == e_grass:
								co = e_bush
							else:
								co = e_grass
						fe = TF[ce]
						fo = TF[co]
				ev_first = (x + y0) % 2 == 0
				if co == e_grass and (ce == e_tree or ce == e_car):
					if ce == e_tree:
						for _k in range(n // 2):
							if ev_first:
								e = get_entity_type()
								if e != None:
									if e == e_grass or can_harvest():
										harvest()
										if plant(e_tree):
											pend[i_wood] += yc_t
											if get_water() < wt_lo and num_items(i_wat) >= 1:
												use_item(i_wat)
								elif plant(e_tree):
									pend[i_wood] += yc_t
									if get_water() < wt_lo and num_items(i_wat) >= 1:
										use_item(i_wat)
								move(North)
								e = get_entity_type()
								if e == e_grass:
									if can_harvest():
										harvest()
								elif e != None:
									if can_harvest():
										harvest()
										if get_ground_type() == g_soil:
											till()
								elif get_ground_type() == g_soil:
									till()
							else:
								e = get_entity_type()
								if e == e_grass:
									if can_harvest():
										harvest()
								elif e != None:
									if can_harvest():
										harvest()
										if get_ground_type() == g_soil:
											till()
								elif get_ground_type() == g_soil:
									till()
								move(North)
								e = get_entity_type()
								if e != None:
									if e == e_grass or can_harvest():
										harvest()
										if plant(e_tree):
											pend[i_wood] += yc_t
											if get_water() < wt_lo and num_items(i_wat) >= 1:
												use_item(i_wat)
								elif plant(e_tree):
									pend[i_wood] += yc_t
									if get_water() < wt_lo and num_items(i_wat) >= 1:
										use_item(i_wat)
							if _k < n // 2 - 1:
								move(North)
					else:
						for _k in range(n // 2):
							if ev_first:
								e = get_entity_type()
								if e != None:
									if e == e_grass or can_harvest():
										harvest()
										if get_ground_type() != g_soil:
											till()
										if plant(e_car):
											pend[i_car] += yc_c
								else:
									if get_ground_type() != g_soil:
										till()
									if plant(e_car):
										pend[i_car] += yc_c
								move(North)
								e = get_entity_type()
								if e == e_grass:
									if can_harvest():
										harvest()
								elif e != None:
									if can_harvest():
										harvest()
										if get_ground_type() == g_soil:
											till()
								elif get_ground_type() == g_soil:
									till()
							else:
								e = get_entity_type()
								if e == e_grass:
									if can_harvest():
										harvest()
								elif e != None:
									if can_harvest():
										harvest()
										if get_ground_type() == g_soil:
											till()
								elif get_ground_type() == g_soil:
									till()
								move(North)
								e = get_entity_type()
								if e != None:
									if e == e_grass or can_harvest():
										harvest()
										if get_ground_type() != g_soil:
											till()
										if plant(e_car):
											pend[i_car] += yc_c
								else:
									if get_ground_type() != g_soil:
										till()
									if plant(e_car):
										pend[i_car] += yc_c
							if _k < n // 2 - 1:
								move(North)
				else:
					if ev_first:
						fa = fe
						fb = fo
					else:
						fa = fo
						fb = fe
					if n == 4:
						fa()
						move(North)
						fb()
						move(North)
						fa()
						move(North)
						fb()
					else:
						fa()
						move(North)
						fb()
						move(North)
						fa()
						move(North)
						fb()
						move(North)
						fa()
						move(North)
						fb()
				y0 = 1 - y0
			done = False
			if gn == 1:
				done = num_items(g0) >= v0
			elif gn == 2:
				done = num_items(g0) >= v0 and num_items(g1) >= v1
			else:
				done = True
				for q in range(gn):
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
				if num_unlocked(Unlocks.Sunflowers) > 0 and num_items(Items.Power) < PM_LO:
					return 0
				it0 = lacking(P_PLAN[pi1][0])
				if it0 != i_hay and it0 != i_wood and it0 != i_car:
					return 0
				NEED = set_need(P_PLAN, pi1)
				goal = NEED[2]
				need_vars()
				lt = lvl_mult(Unlocks.Trees)
				lc = lvl_mult(Unlocks.Carrots)
				yc_t = 5 * lt * 2
				yc_b = lt * 2
				yc_c = lc * 2
				YC[e_tree] = yc_t
				YC[e_bush] = yc_b
				YC[e_car] = yc_c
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
			move(East)
			x = (x + 1) % n
			pend[i_hay] = 0
			pend[i_wood] = 0
			pend[i_car] = 0
	# Fallback for small / other sizes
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


def mixed_ham(cl, m, n, k, lp, goal, strip, weird, fm, pi):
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
	while True:
		if lp and j > 0:
			if pi >= 0:
				can_buy = False
				if gn == 1:
					can_buy = num_items(g0) >= v0
				elif gn == 2:
					can_buy = num_items(g0) >= v0 and num_items(g1) >= v1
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
				if done or (k == 0 and num_items(Items.Power) < LP_PW):
					return (k, POLY)
			if k == 0:
				PEND[Items.Hay] = 0
				PEND[Items.Wood] = 0
				PEND[Items.Carrot] = 0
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
		if fm and rrk == 1:
			for q in range(t, t + n):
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
				if c == Entities.Grass:
					if get_ground_type() == Grounds.Soil:
						if co == Entities.Grass:
							till()
						else:
							plant(Entities.Grass)
					if (wc == None or c == ce or c == co) and (NV0 > 0 or NV1 > 0 or num_items(Items.Hay) < 12000):
						mx = 6
						if c != ce and c != co:
							mx = 1
						for _r in range(mx):
							comp = get_companion()
							if comp == None:
								break
							cc = comp[0]
							cp = comp[1]
							cx = cp[0]
							cy = cp[1]
							if cx >= c0_col and cx < c1_col:
								ci = cx + cy * n
								if ci != idx and (wt[ci] == None or wt[ci] == cc) and (cc != Entities.Tree or (ce != Entities.Tree and not m4) or (cx + cy) % 2 == 0):
									wt[ci] = cc
									req[idx] = ci
									reqc[idx] = cc
									break
							elif (cc == ce and (cx + cy) % 2 == 0) or (cc == co and (cx + cy) % 2 == 1):
								break
							if _r < mx - 1:
								plant(Entities.Grass)
				else:
					if c == Entities.Carrot and get_ground_type() != Grounds.Soil:
						till()
					if plant(c):
						PEND[IT[c]] += YLD[c]
						if wc == None and get_water() < WM_LO and num_items(Items.Water) >= 1:
							use_item(Items.Water)
						if wc == None or c == ce or c == co or (c == Entities.Bush and ce == Entities.Tree) or (m4 and c != Entities.Grass):
							mx = 1
							if c == Entities.Tree:
								if u0 == Unlocks.Watering and num_unlocked(Unlocks.Watering) == 5:
									mx = 1
								elif m == 3:
									mx = 4
								elif co == Entities.Carrot:
									mx = 6
								else:
									mx = 8
							for _r in range(mx):
								comp = get_companion()
								if comp == None:
									break
								cc = comp[0]
								cp = comp[1]
								cx = cp[0]
								cy = cp[1]
								if cx >= c0_col and cx < c1_col:
									ci = cx + cy * n
									if ci != idx and (wt[ci] == None or wt[ci] == cc) and (cc != Entities.Tree or (ce != Entities.Tree and not m4) or (cx + cy) % 2 == 0):
										wt[ci] = cc
										req[idx] = ci
										reqc[idx] = cc
										break
								elif (cc == ce and (cx + cy) % 2 == 0) or (cc == co and (cx + cy) % 2 == 1):
									break
								if _r < mx - 1:
									harvest()
									if not plant(c):
										break
				move(ds[q])
		elif fm:
			for q in range(t, t + n):
				tend_fm((px[q], py[q]), cs[par[q]])
				move(ds[q])
		elif not strip and not weird and not POLY:
			for q in range(t, t + n):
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
		else:
			for q in range(t, t + n):
				mixed_cell(strip, weird, cs[par[q]])
				move(ds[q])
		k = (k + 1) % m
		t = k * n
		j += 1
		if not lp and k == 0:
			return (k, POLY)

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


def mz_serve_1d(goal, per, cost, g0):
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
	while True:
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
		if solves >= 6 and solves < 44 and (solves % 2 == 0):
			for k in up:
				move(rdirs[k])
				cur -= dd[k]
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
			for i in range(len(down) - 1, -1, -1):
				k = down[i]
				move(dirs[k])
				cur += dd[k]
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
		else:
			for k in up:
				move(rdirs[k])
			for i in range(len(down) - 1, -1, -1):
				move(dirs[down[i]])
			cur = c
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
			abt_w = False
			for k_w in up_w:
				move(rdirs[k_w])
				cur -= dd[k_w]
				t_w = measure()
				if t_w == None:
					abt_w = True
					break
				if t_w in own_t:
					pref_t = t_w
					abt_w = True
					break
			if not abt_w:
				for i_w in range(len(dn_w) - 1, -1, -1):
					k_w = dn_w[i_w]
					move(dirs[k_w])
					cur += dd[k_w]
					t_w = measure()
					if t_w == None:
						break
					if t_w in own_t:
						pref_t = t_w
						break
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
	while True:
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
		# ULTRA-FAST PATH: t is in my own territory!
		if t in own_t:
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
					for i8 in range(len(dw8) - 1, -1, -1):
						move(dw8[i8])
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
			if ok:
				nt = measure()
				while nt == t:
					nt = measure()
				if nt in own_t:
					if is_m2:
						if not (c in prb):
							if mz_try(c):
								pend_wk.append(c)
								lm_brk += 1
								sc_re += 1
								if len(lm8) < lm_cap or lm_brk >= 1:
									lm_brk = 0
									lm8_pend.append(c)
								MZ_SC = True
						else:
							prc = prb[c]
							if prc != None:
								for _d in prc:
									if can_move(_d):
										if mz_try(c):
											pend_wk.append(c)
											lm_brk += 1
											sc_re += 1
											if len(lm8) < lm_cap or lm_brk >= 1:
												lm_brk = 0
												lm8_pend.append(c)
											MZ_SC = True
										break
					pref_t = nt
					continue
			if c in paths:
				p = paths[c]
				x = c
				got = False
				got_x = -1
				if not (x in prb):
					if mz_try(x):
						got = True
						got_x = x
				else:
					prx = prb[x]
					if prx != None:
						for _d in prx:
							if can_move(_d):
								if mz_try(x):
									got = True
									got_x = x
								break
				wk = [x]
				brk = False
				lp1 = len(p) - 1
				for i in range(lp1, -1, -1):
					k = p[i]
					move(rdirs[k])
					x -= dd[k]
					wk.append(x)
					t2 = measure()
					if t2 == None:
						brk = True
						break
					if t2 != nt and t2 in own_t:
						brk = True
						pref_t = t2
						break
					if not (x in prb):
						if mz_try(x):
							got = True
							got_x = x
					else:
						prx = prb[x]
						if prx != None:
							for _d in prx:
								if can_move(_d):
									if mz_try(x):
										got = True
										got_x = x
									break
				if got:
					if is_m2:
						if got_x >= 0:
							lm_brk += 1
							sc_re += 1
							if len(lm8) < lm_cap or lm_brk >= 1:
								lm_brk = 0
								lm8_pend.append(got_x)
					else:
						sc_re += 1

					if brk or (measure() in own_t):
						for x2 in wk:
							pend_wk.append(x2)
						MZ_SC = True
					else:
						adj = MZ_ADJ
						q = []
						for x2 in wk:
							if x2 in paths:
								lx2 = len(paths[x2])
								for k in adj[x2]:
									y = x2 + dd[k]
									if not (y in paths):
										if lx2 < race:
											paths[y] = paths[x2] + [k]
											q.append(y)
									elif lx2 + 1 < len(paths[y]):
										paths[y] = paths[x2] + [k]
										q.append(y)
									elif len(paths[y]) + 1 < lx2:
										paths[x2] = paths[y] + [bk[k]]
										lx2 = len(paths[x2])
										q.append(x2)
						j = 0
						while j < len(q):
							if j % 2 == 0:
								t3 = measure()
								if t3 in own_t:
									for x2 in wk:
										pend_wk.append(x2)
									pref_t = t3
									break
							x2 = q[j]
							j += 1
							px = paths[x2]
							L = len(px) + 1
							for k in adj[x2]:
								y = x2 + dd[k]
								if not (y in paths):
									if L <= race:
										paths[y] = px + [k]
										q.append(y)
								elif L < len(paths[y]):
									paths[y] = px + [k]
									q.append(y)
						MZ_PATH = paths
						MZ_SC = True
				cur = x
			else:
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
				abt_w = False
				for k_w in up_w:
					move(rdirs[k_w])
					cur -= dd[k_w]
					t_w = measure()
					if t_w == None:
						abt_w = True
						break
					if t_w != nt and t_w in own_t:
						pref_t = t_w
						abt_w = True
						break
				if not abt_w:
					for i_w in range(len(dn_w) - 1, -1, -1):
						k_w = dn_w[i_w]
						move(dirs[k_w])
						cur += dd[k_w]
						t_w = measure()
						if t_w == None:
							break
						if t_w != nt and t_w in own_t:
							pref_t = t_w
							break
			continue
		# NON-OWN TREASURE PATH
		c = t[0] + t[1] * n
		go_for = False
		adj_k = -1
		if c != last:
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
			if adj_k >= 0:
				go_for = True
			else:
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
				if len(pend_wk) > 0:
					adj = MZ_ADJ
					q = []
					for x2 in pend_wk:
						if x2 in paths:
							lx2 = len(paths[x2])
							for k in adj[x2]:
								y = x2 + dd[k]
								if not (y in paths):
									if lx2 < race:
										paths[y] = paths[x2] + [k]
										q.append(y)
								elif lx2 + 1 < len(paths[y]):
									paths[y] = paths[x2] + [k]
									q.append(y)
								elif len(paths[y]) + 1 < lx2:
									paths[x2] = paths[y] + [bk[k]]
									lx2 = len(paths[x2])
									q.append(x2)
					j = 0
					intr_p = False
					while j < len(q):
						if j % 2 == 0:
							t3 = measure()
							if t3 in own_t:
								pref_t = t3
								intr_p = True
								break
						x2 = q[j]
						j += 1
						px = paths[x2]
						L = len(px) + 1
						for k in adj[x2]:
							y = x2 + dd[k]
							if not (y in paths):
								if L <= race:
									paths[y] = px + [k]
									q.append(y)
							elif L < len(paths[y]):
								paths[y] = px + [k]
								q.append(y)
					MZ_PATH = paths
					MZ_SC = True
					if intr_p:
						continue
					pend_wk = []
				go_for = cur == home and c in paths and len(paths[c]) <= race
				if not go_for:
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
					if (not is_m2) or len(lm8_pend) == 0:
						if sp_chk:
							if num_drones() >= 8:
								sp_chk = False
							elif get_time() >= sp_t:
								MZ_CUR = cur
								return 4
						if cur == home:
							if True:
								hp_cnt += 1
								if hp_cnt >= 2:
									hp_cnt = 0
									if not (home in prb):
										if mz_try(home):
											sc_re += 1
											pend_wk.append(home)
											if is_m2:
												lm8_pend.append(home)
											MZ_SC = True
									else:
										prh = prb[home]
										if prh != None:
											for _dh in prh:
												if can_move(_dh):
													if mz_try(home):
														sc_re += 1
														pend_wk.append(home)
														MZ_SC = True
													break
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

		elif MZ_LOST > 0 and not (c in known) and (c % n) * MZ_GX // n + ((c // n) * MZ_GY // n) * MZ_GX == MZ_ME:
			deadline = seen + MZ_LOST
			lt_p = t
			if chk_md:
				if buy_md:
					while measure() == lt_p and get_time() < deadline and num_items(Items.Gold) < MZ_BUY:
						pass
					if num_items(Items.Gold) >= MZ_BUY:
						unlock(Unlocks.Megafarm)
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
		elif c in known:
			deadline = seen + MZ_RESCUE
			is_early = seen < MZ_UP + MZ_EARLY
			if is_early:
				deadline = seen + MZ_RESCUE_E
			lt_p = t
			if chk_md:
				if buy_md:
					while measure() == lt_p and get_time() < deadline and num_items(Items.Gold) < MZ_BUY:
						pass
					if num_items(Items.Gold) >= MZ_BUY:
						unlock(Unlocks.Megafarm)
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
			go_for = measure() == lt_p
			if go_for and MZ_ADOPT > 0 and not is_early and c in MZ_ADJ:
				adopt = c
		else:
			lt_p = t
			if chk_md:
				if buy_md:
					while measure() == lt_p and num_items(Items.Gold) < MZ_BUY:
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
			if aborted:
				if abt_t in own_t:
					pref_t = abt_t
				elif cur in paths and cur != home:
					p = paths[cur]
					x = cur
					got = False
					if not (x in prb):
						got = mz_try(x)
					else:
						prx = prb[x]
						if prx != None:
							for _d in prx:
								if can_move(_d):
									got = mz_try(x)
									break
					wk = [x]
					for i in range(len(p) - 1, -1, -1):
						t2 = measure()
						if t2 == None:
							break
						if t2 in own_t:
							pref_t = t2
							break
						k = p[i]
						move(rdirs[k])
						x -= dd[k]
						wk.append(x)
						if not (x in prb):
							if mz_try(x):
								got = True
						else:
							prx = prb[x]
							if prx != None:
								for _d in prx:
									if can_move(_d):
										if mz_try(x):
											got = True
										break
					if got:
						if use_med:
							sc_re += 1
						for x2 in wk:
							pend_wk.append(x2)
						MZ_SC = True
					cur = x
				continue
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
			elif c in paths:
				p = paths[c]
				x = c
				got = False
				got_x = -1
				if not (x in prb):
					if mz_try(x):
						got = True
						got_x = x
				else:
					prx = prb[x]
					if prx != None:
						for _d in prx:
							if can_move(_d):
								if mz_try(x):
									got = True
									got_x = x
								break
				wk = [x]
				brk = False
				lp1 = len(p) - 1
				for i in range(lp1, -1, -1):
					k = p[i]
					move(rdirs[k])
					x -= dd[k]
					wk.append(x)
					t2 = measure()
					if t2 == None:
						brk = True
						break
					if t2 != nt and t2 in own_t:
						brk = True
						pref_t = t2
						break
					if not (x in prb):
						if mz_try(x):
							got = True
							got_x = x
					else:
						prx = prb[x]
						if prx != None:
							for _d in prx:
								if can_move(_d):
									if mz_try(x):
										got = True
										got_x = x
									break
				if got:
					if is_m2:
						if got_x >= 0:
							lm_brk += 1
							sc_re += 1
							if len(lm8) < lm_cap or lm_brk >= 1:
								lm_brk = 0
								lm8_pend.append(got_x)
					else:
						sc_re += 1

					if brk or (measure() in own_t):
						for x2 in wk:
							pend_wk.append(x2)
						MZ_SC = True
					else:
						adj = MZ_ADJ
						q = []
						for x2 in wk:
							if x2 in paths:
								lx2 = len(paths[x2])
								for k in adj[x2]:
									y = x2 + dd[k]
									if not (y in paths):
										if lx2 < race:
											paths[y] = paths[x2] + [k]
											q.append(y)
									elif lx2 + 1 < len(paths[y]):
										paths[y] = paths[x2] + [k]
										q.append(y)
									elif len(paths[y]) + 1 < lx2:
										paths[x2] = paths[y] + [bk[k]]
										lx2 = len(paths[x2])
										q.append(x2)
						j = 0
						while j < len(q):
							if j % 2 == 0:
								t3 = measure()
								if t3 in own_t:
									for x2 in wk:
										pend_wk.append(x2)
									pref_t = t3
									break
							x2 = q[j]
							j += 1
							px = paths[x2]
							L = len(px) + 1
							for k in adj[x2]:
								y = x2 + dd[k]
								if not (y in paths):
									if L <= race:
										paths[y] = px + [k]
										q.append(y)
								elif L < len(paths[y]):
									paths[y] = px + [k]
									q.append(y)
						MZ_PATH = paths
						MZ_SC = True
				cur = x
			else:
				mz_walk(cur, home, 9999)
				cur = home


def tend_fast(c):
	# tend_plain with the yields cached for the pass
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
			# one water at planting ripens the tree within a pass on a small farm, and the
			# soil keeps enough for the next tree as long as it is above WT_LO
			use_item(Items.Water)


def tg():
	e = get_entity_type()
	if e == Entities.Grass:
		if can_harvest():
			harvest()
		return
	if e != None:
		if not can_harvest():
			return
		harvest()
	if get_ground_type() == Grounds.Soil:
		till()


def tt():
	e = get_entity_type()
	if e != None:
		if e != Entities.Grass and not can_harvest():
			return
		harvest()
	if plant(Entities.Tree):
		PEND[Items.Wood] += YC[Entities.Tree]
		if get_water() < WT_LO and num_items(Items.Water) >= 1:
			use_item(Items.Water)


def tb():
	e = get_entity_type()
	if e != None:
		if e != Entities.Grass and not can_harvest():
			return
		harvest()
	if plant(Entities.Bush):
		PEND[Items.Wood] += YC[Entities.Bush]


def tc():
	e = get_entity_type()
	if e != None:
		if e != Entities.Grass and not can_harvest():
			return
		harvest()
	if get_ground_type() != Grounds.Soil:
		till()
	if plant(Entities.Carrot):
		PEND[Items.Carrot] += YC[Entities.Carrot]


TF = {Entities.Grass: tg, Entities.Tree: tt, Entities.Bush: tb, Entities.Carrot: tc}


def tend_wait(c):
	# small farm, growth-bound: wait for the crop here instead of walking past it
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


# ---- polyculture farm ----------------------------------------------------------------------------
# Crops grow on the cells where (x + y) is even, servants on the odd cells. A crop's companion
# wish is claimed when it is planted: an odd cell in the drone's own columns that nobody else has
# claimed for another type. A wish that cannot be claimed is rerolled (cut and replant). Servant
# cells are made into the wished type when the drone passes them, which is always before the crop
# is cut again. Free servant cells stay grass and give hay.

PW_T = []
PW_BY = []
PW_C0 = [0]
PW_C1 = [0]




def mz_splitq(goal, per, cost, g0, park, q):
	# my cells are worth q drones (q 0: my share of the field's cells times the drone limit): cut
	# them at tree edges into parts of about 1/q each, and hand q - 1 of them to new drones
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
		# never plan for more drones than there are left to spawn
		f = max_drones() - num_drones() + 1
		if q > f:
			q = f
			if q <= 1:
				break
		cn = MZ_CNT
		if cn != None and root in cn and cn[root] == len(MZ_OWN):
			# my cells are still those of my mapping walk: its subtree counts give the cut at once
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
			# a cut with j parts on one side and q - j on the other; the new drone takes the j side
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
		# I emptied the maze: make the next one here once the others can be on their starts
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





# ---- weird substance before cactus ------------------------------------------------------------
# Trees on one checkerboard colour, grass on the other. Plus shapes centred where (x + 2y) % 5 == 0
# tile the field, so one weird substance per centre turns every plant weird once a pass; a weird
# plant gives half its yield as weird substance. Fertilizer starts it off (it only marks its own
# cell).

def wsub_job(i, d, goal, b):
	n = get_world_size()
	if d == 1:
		# one drone: unripe trees are walked past instead of waited for, each ripe tree is made weird
		# just before it is cut, and the grass between them is cut on every pass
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
						# made weird just before it is cut (it and its four grass neighbours flip): every ripe
						# tree yields weird substance in the same pass, from the first pass on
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
					# back to grassland, so grass stands here and regrows by itself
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


# ---- power -------------------------------------------------------------------------------------

def sun_plant_job(i, d, a, b):
	n = get_world_size()
	cells = []
	for x in my_cols(i, d):
		go(x, 0)
		for y in range(n):
			if get_entity_type() != Entities.Sunflower:
				clear_cell()
				soil()
				plant(Entities.Sunflower)
			v = measure()
			sun_water(v)
			cells.append((x, y, v))
			move(North)
	return cells


# soil water a sunflower gets at planting, by petal count: the flowers cut first wait for growth
# (7 s dry, 1 / (1 + 4 * water) of that when wet); later levels have grown by their turn anyway
SUN_WT = {15: 0.7, 14: 0.45, 13: 0.2, 12: 0.05, 11: 0.01}




def sun_cut_job(i, d, lists, v):
	for c in lists[i]:
		go(c[0], c[1])
		while not can_harvest():
			pass
		harvest()
	return 0


SUN_PER = 1


def power_round():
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
	if SUN_NEW:
		power_round2(n)
		return
	d = drones()
	cells = all_drones(sun_plant_job, 0, 0)
	for v in range(15, 6, -1):
		if SUN_TARGET > 0 and num_items(Items.Power) >= SUN_TARGET:
			break
		# this petal count's cells, in field order, shared out evenly in runs of neighbours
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


SUN_STRIP = False
SUN_COLS = 2

SUN_WET = 1.0
SUN_WN = 4
SUN_WRES = 0
# the last power round (nothing else needs water after it): water by petal count, see sun_water
SUN_GRADED = True
SUN_WSAFE = 1.06
# the snake's neighbour tables are built during a power round's wait for its flowers
SUN_DINO = True
# the cut drones' schedule counts actions at their exact length (-3.4 s ± 0.9 on 64 seeds against
# 1.04, faster on 44 of 64; 0.96 and 1.02 both slower)
SUN_MARGIN = 1.03
SUN_SLACK = 0
SUN_GROW = 0.05
SUN_NEW = True
SUN_BLK = 16
# a sunflower's petals are drawn anew at every planting: in the last power round (carrots to
# spare) one planted with fewer than SUN_MINP is cut at once (not grown: nothing lost but its
# seed) and planted again, so the round has fewer petal levels and fewer passes of its drones.
# Earlier rounds do not: the extra plantings cost them what the passes save.
SUN_MINP = 0
# carrots a round leaves alone when it plants again
SUN_SEEDS = 100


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
	minp = 0
	gm = 8.1
	if num_unlocked(Unlocks.Mazes) >= 4:
		minp = SUN_MINP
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


def sun_cut2(i, d, a):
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
				# the maze may already be up if this flower was slow: never harvest a hedge
				e = get_entity_type()
				while e == Entities.Sunflower and not can_harvest():
					e = get_entity_type()
				if e == Entities.Sunflower:
					harvest()
	if mz != None:
		# straight on to my start in the maze that follows
		mz_life(mz[0][i], mz[1], mz[2], mz[3], mz[4], mz[5])


def sun_water(nf, fl, lv):
	# waters (0.25 each) a flower gets at planting, by petal count (entry 0 marks the list), for
	# nf flowers (fl a drone) on lv petal levels and the water in stock. The flowers are cut from
	# 15 petals down, a pass of the drones per level, and a dry one takes up to 8.4 s to grow: a
	# level that is watered is cut while the dry ones still grow. So the 15s get the most and
	# every level after them enough to be grown when its turn comes (a turn taken as short as it
	# can be, so no level is ever late), and the richest such plan the stock covers is taken.
	# With less than a water a flower the top levels get one each.
	act = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
	if num_items(Items.Power) > 0:
		act = act / 2
	step = act * (fl * 2 / lv + 3)
	have = (num_items(Items.Water) - SUN_WRES) * lv / nf
	us = None
	for u in [1, 2, 3, 4]:
		g = 8.4 / (1 + 0.95 * u)
		vs = [u]
		cost = u
		for j in range(1, lv):
			need = (8.4 / (g + j * step) - 1.08) / 0.95
			k = 1
			while k < need and k < u:
				k += 1
			vs.append(k)
			cost += k
		if cost < lv * u:
			# uneven: the stock must also cover more flowers than usual on the watered levels
			cost = cost * SUN_WSAFE
		if cost > have:
			if u == 1:
				us = vs
				for j in range(lv):
					if us[j] > have:
						us[j] = 0
					have -= us[j]
			break
		us = vs
	wl = [1]
	for v in range(1, 16):
		wl.append(0)
	for j in range(lv):
		wl[15 - j] = us[j]
	return wl


def power_round2(n):
	d = drones()
	if width() > 1:
		d = min(max_drones(), width() * get_world_size())
	b = 0
	nf = n
	if SUN_TARGET > 0 and SUN_PART:
		# plant only what the target needs: 8 power a cut, the drones' own use meanwhile, and the
		# last 9 flowers (cut once fewer than 10 are left) give almost nothing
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
		# the snake's neighbour tables, built by every drone while the sunflowers grow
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
	fast_pr5 = True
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
	if not fast_pr5:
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
		if fast_pr5:
			rem = get_time() - (t_ref + est)
			if rem != 0:
				for li in range(1, len(T)):
					T[li] = T[li] + rem
				start_at = start_at + rem
		else:
			dt2 = get_time() - (t_ref + dt)
			if dt2 > 0:
				for li in range(1, len(T)):
					T[li] = T[li] + dt2
				start_at = start_at + dt2
		mz = (mz_asg, SUN_MZ[0], SUN_MZ[1], st, start_at, SUN_MZ[3])
	elif fast_pr5:
		rem = get_time() - (t_ref + est)
		if rem != 0:
			for li in range(1, len(T)):
				T[li] = T[li] + rem
	fan(sun_cut2, 0, d, d, (plans, T, L, mz))





MZ_TPF = 0.21
SUN_PAD = 150
SUN_TARGET = 0
SUN_PART = True
SUN_PDR = 4
PW_LATE = 100
PW_MARGIN = 0.74


def mz_split0(goal, per, cost, g0, park):
	mz_splitq(goal, per, cost, g0, park, 0)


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
	while cnt >= PM_MIN:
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
		dx = (mx - cx) % w
		if dx:
			if dx == 1:
				move(East)
			elif dx == w - 1:
				move(West)
			elif dx + dx <= w:
				for _ in range(dx):
					move(East)
			else:
				for _ in range(w - dx):
					move(West)
		dy = (my - cy) % n
		if dy:
			if dy == 1:
				move(North)
			elif dy == n - 1:
				move(South)
			elif dy + dy <= n:
				for _ in range(dy):
					move(North)
			else:
				for _ in range(n - dy):
					move(South)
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




def snake(i, d):
	# path through drone i's columns: up the first, down the next, ...
	n = get_world_size()
	if d > n:
		# more drones than columns: drone i takes cells i*N//d.. of the whole field's path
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
PK_PERS_MIN = 4
PK_PERS_C = 1.4
PK_STC = 0




def pk_wet2(i):
	w = get_water()
	s = num_items(Items.Water)
	if get_world_size() == 12 and num_unlocked(Unlocks.Megafarm) >= 4 and num_unlocked(Unlocks.Expand) == 6 and s < 150:
		return
	if w < 0.5:
		if s >= 4:
			use_item(Items.Water, 3 - w // 0.25)
		elif s >= 1 + (i % 3):
			use_item(Items.Water)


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
			# the field is one pumpkin once (0, 0) and (0, n - 1) (south of it, round the edge) match
			go_n(0, 0, n)
			tw = get_time() + 2.5
			while not (can_harvest() and measure() == measure(South)):
				if num_items(Items.Carrot) < seed and get_time() > tw:
					if get_entity_type() == Entities.Pumpkin:
						harvest()
					return 0
			harvest()
		else:
			# pre-position at the start of the next pass during the idle harvest wait
			if get_pos_x() != px[0] or get_pos_y() != py[0]:
				go_n(px[0], py[0], n)
			if True:
				tw = get_time() + 2.5
				while get_entity_type() == Entities.Pumpkin:
					if num_items(Items.Carrot) < seed and get_time() > tw:
						return 0
			else:
				while get_entity_type() == Entities.Pumpkin:
					pass


def pk_pass(px, py, L, seed, i, n, a, pdir, first, loop_mode):
	t0 = get_time()
	todo = []
	p0 = num_items(Items.Pumpkin)
	e_pk = Entities.Pumpkin
	e_dp = Entities.Dead_Pumpkin
	g_soil = Grounds.Soil
	i_car = Items.Carrot
	i_wat = Items.Water
	i_frt = Items.Fertilizer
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
	if loop_mode > 0 and len(todo) == L:
		if loop_mode == 1:
			move(pdir[Lm1])
		else:
			move(pdir[Lm1])
			move(pdir[L])
		nt = []
		for t in range(L):
			e = get_entity_type()
			if e == e_pk:
				if not can_harvest():
					nt.append(t)
			else:
				if e != e_dp:
					if e == None and a > 0 and num_items(Items.Pumpkin) > p0:
						return 0
					if e != None:
						harvest()
					if get_ground_type() != g_soil:
						till()
				if not plant(e_pk):
					return 0
				_w = get_water()
				if _w < 0.5:
					_s = num_items(i_wat)
					if _s >= wwg:
						if _s >= 4:
							if (n >= 16 and _s < 25) or wwg == 125:
								use_item(i_wat, 2 - _w // 0.25)
							else:
								use_item(i_wat, 3 - _w // 0.25)
						else:
							use_item(i_wat)
				nt.append(t)
			if t < Lm1:
				move(pdir[t])
		todo = nt
		at = Lm1
		pn = 1
	if n >= 12 and L <= 16:
		ft = 4.2
		while len(todo) > 0:
			nt = []
			alone = len(todo) == 1
			fert = len(todo) <= 2 and get_time() - t0 >= ft
			for t in todo:
				if t == at + 1 or (loop_mode == 1 and at == Lm1 and t == 0):
					move(pdir[at])
				else:
					go_n(px[t], py[t], n)
				at = t
				while True:
					e = get_entity_type()
					if e == e_pk:
						if can_harvest():
							break
						if not fert and alone and get_time() - t0 >= ft:
							fert = True
						if fert and num_items(i_frt) >= wg:
							use_item(i_frt)
							continue
						if not alone:
							nt.append(t)
							break
					else:
						if e != e_dp:
							if e == None and a > 0 and num_items(Items.Pumpkin) > p0:
								break
							if e != None:
								harvest()
							if get_ground_type() != g_soil:
								till()
						if not plant(e_pk):
							return 0
						_w = get_water()
						if _w < 0.5:
							_s = num_items(i_wat)
							if _s >= wwg:
								if _s >= 4:
									if _s < 40 or wwg == 125:
										use_item(i_wat, 2 - _w // 0.25)
									else:
										use_item(i_wat, 3 - _w // 0.25)
								else:
									use_item(i_wat)
						if not fert and alone and get_time() - t0 >= ft:
							fert = True
						if fert and num_items(i_frt) >= wg:
							use_item(i_frt)
							continue
						if not alone:
							nt.append(t)
							break
			todo = nt
			pn += 1
	else:
		while len(todo) > 0:
			nt = []
			if pn > 0 and loop_mode == 0 and abs(at - todo[len(todo) - 1]) < abs(at - todo[0]):
				r = []
				for qi in range(len(todo) - 1, -1, -1):
					r.append(todo[qi])
				todo = r
			alone = len(todo) == 1
			fert = len(todo) <= PK_FA and get_time() - t0 >= PK_FT
			for t in todo:
				if t == at + 1 or (loop_mode == 1 and at == Lm1 and t == 0):
					move(pdir[at])
				else:
					go_n(px[t], py[t], n)
				at = t
				while True:
					e = get_entity_type()
					if e == e_pk:
						if can_harvest():
							break
						if not fert and alone and n <= 8 and get_time() - t0 >= PK_FT:
							fert = True
						if fert and num_items(i_frt) >= wg:
							use_item(i_frt)
							continue
						if not alone:
							nt.append(t)
							break
					else:
						if e != e_dp:
							if e == None and a > 0 and num_items(Items.Pumpkin) > p0:
								break
							if e != None:
								harvest()
							if get_ground_type() != g_soil:
								till()
						if not plant(e_pk):
							return 0
						_w = get_water()
						if _w < 0.5:
							_s = num_items(i_wat)
							if _s >= wwg:
								if _s >= 4:
									if _s < 40 or wwg == 125:
										use_item(i_wat, 2 - _w // 0.25)
									else:
										use_item(i_wat, 3 - _w // 0.25)
								else:
									use_item(i_wat)
						if not fert and alone and n <= 8 and get_time() - t0 >= PK_FT:
							fert = True
						if fert and num_items(i_frt) >= wg:
							use_item(i_frt)
							continue
						if not alone:
							nt.append(t)
							break
			todo = nt
			pn += 1
	return 0


def pumpkin_round(goal):
	# every drone returns once its columns have grown, so the field is one pumpkin by then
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
B3_PLAN_12_C = None
B3_CELLS_12 = 111
B3_LT_12 = -99.0
B3_PLAN_16_C = None
B3_LT_16 = -99.0

def b3_get_plan12():
	global B3_PLAN_12_C
	if B3_PLAN_12_C == None:
		B3_PLAN_12_C = (((),((2,0),(1,0),(1,1),(0,0),(0,11),(1,11),(2,11),(11,11),(11,10),(0,10),(0,9),(11,9),(10,10),(10,11),(9,11),(8,11),(7,11),(6,11),(5,11),(6,10),(7,10),(7,9),(8,9),(9,9),(8,8)),((8,9,True,False,True,True,()),(11,10,False,True,True,True,(1,1,1,0)),(1,0,True,True,True,False,(1,1,0,0))),((((2,11),(1,11),(0,11),(0,10),(0,9),(3,11),(2,10),(1,9),(0,8)),([(1,5,False),(2,6,True),(3,1,True)],[(1,0,False),(3,2,True)],[(1,1,False),(2,3,True)],[(0,2,False),(2,4,True)],[(0,3,False),(1,7,False),(2,8,True)]),5,(((2,6),(3,1)),((3,2),),((2,3),),((2,4),),((2,8),)),(((1,5),),((1,0),),((1,1),),((0,2),),((0,3),(1,7))),(((),(3,),(3,3),(3,3,2),(3,3,2,2)),((1,),(),(3,),(3,2),(3,2,2)),((1,1),(1,),(),(2,),(2,2)),((1,1,0),(1,0),(0,),(),(2,)),((1,1,0,0),(1,0,0),(0,0),(0,),()))),(((10,11),(9,11),(8,11),(7,11),(6,11),(7,10),(11,11),(10,10),(6,10),(5,11),(7,9)),([(1,6,False),(2,7,True),(3,1,True)],[(1,0,False),(3,2,True)],[(1,1,False),(3,3,True)],[(1,2,False),(2,5,True),(3,4,True)],[(1,3,False),(2,8,True),(3,9,True)],[(0,3,False),(2,10,True),(3,8,True)]),6,(((2,7),(3,1)),((3,2),),((3,3),),((2,5),(3,4)),((2,8),(3,9)),((2,10),(3,8))),(((1,6),),((1,0),),((1,1),),((1,2),),((1,3),),((0,3),)),(((),(3,),(3,3),(3,3,3),(3,3,3,3),(3,3,3,2)),((1,),(),(3,),(3,3),(3,3,3),(3,3,2)),((1,1),(1,),(),(3,),(3,3),(3,2)),((1,1,1),(1,1),(1,),(),(3,),(2,)),((1,1,1,1),(1,1,1),(1,1),(1,),(),(1,2)),((1,1,1,0),(1,1,0),(1,0),(0,),(3,0),())))),(),(),(7,10)),((),((3,2),(4,2),(4,1),(3,1),(5,1),(5,0),(4,0),(6,0),(7,0),(8,0),(8,1),(8,2),(7,2),(6,2),(6,3),(5,3),(5,4),(4,4),(4,5),(3,5),(3,6),(4,6),(5,5),(6,4),(7,3),(9,1),(9,0),(10,0),(3,7),(2,6)),((3,6,True,True,True,True,()),(4,5,True,True,True,True,(1,2)),(5,4,True,True,True,True,(1,2)),(6,3,True,True,True,True,(1,2)),(7,2,True,True,True,False,(1,2)),(4,1,True,True,True,True,(3,3,3,2)),(3,2,True,True,True,True,(3,0))),((((5,0),(6,0),(7,0),(8,0),(8,1),(9,0),(5,1),(4,0),(8,2),(9,1),(10,0)),([(0,6,False),(1,1,False),(3,7,True)],[(1,2,False),(3,0,True)],[(1,3,False),(3,1,True)],[(0,4,False),(1,5,False),(3,2,True)],[(0,8,False),(1,9,False),(2,3,True)],[(0,9,False),(1,10,False),(3,3,True)]),6,(((3,7),),((3,0),),((3,1),),((3,2),),((2,3),),((3,3),)),(((0,6),(1,1)),((1,2),),((1,3),),((0,4),(1,5)),((0,8),(1,9)),((0,9),(1,10))),(((),(1,),(1,1),(1,1,1),(1,1,1,0),(1,1,1,1)),((3,),(),(1,),(1,1),(1,1,0),(1,1,1)),((3,3),(3,),(),(1,),(1,0),(1,1)),((3,3,3),(3,3),(3,),(),(0,),(1,)),((3,3,3,2),(3,3,2),(3,2),(2,),(),(1,2)),((3,3,3,3),(3,3,3),(3,3),(3,),(3,0),()))),),(),(),(9,0)),((),((0,6),(0,5),(1,5),(1,4),(0,4),(0,3),(0,2),(0,1),(1,3),(2,3),(2,4),(3,3),(2,2),(2,10),(3,10),(3,9),(4,9),(4,8),(2,8),(2,7),(1,7),(1,8),(0,8),(1,9),(3,11),(4,10),(5,9)),((4,9,True,True,True,True,()),(3,10,True,True,True,True,(3,0)),(1,8,True,True,True,True,(3,3,2,2)),(2,7,True,True,True,True,(1,2))),((((0,5),(2,3),(1,4),(1,3),(0,4),(0,3),(0,2),(0,1),(0,6),(1,5),(2,4),(3,3),(2,2),(1,1),(0,0)),([(0,8,False),(1,9,False),(2,4,True)],[(0,10,False),(1,11,False),(2,12,True),(3,3,True)],[(0,9,False),(1,10,False),(2,3,True),(3,4,True)],[(0,2,False),(1,1,False),(3,5,True)],[(0,0,False),(1,2,False),(2,5,True)],[(0,4,False),(1,3,False),(2,6,True)],[(0,5,False),(2,7,True)],[(0,6,False),(1,13,False),(2,14,True)]),8,(((2,4),),((2,12),(3,3)),((2,3),(3,4)),((3,5),),((2,5),),((2,6),),((2,7),),((2,14),)),(((0,8),(1,9)),((0,10),(1,11)),((0,9),(1,10)),((0,2),(1,1)),((0,0),(1,2)),((0,4),(1,3)),((0,5),),((0,6),(1,13))),(((),(1,1,2,2),(1,2),(1,2,2),(2,),(2,2),(2,2,2),(2,2,2,2)),((3,3,0,0),(),(3,0),(3,),(3,3,0),(3,3),(3,3,2),(3,3,2,2)),((3,0),(1,2),(),(2,),(3,),(3,2),(3,2,2),(3,2,2,2)),((3,0,0),(1,),(0,),(),(3,0),(3,),(3,2),(3,2,2)),((0,),(1,1,2),(1,),(1,2),(),(2,),(2,2),(2,2,2)),((0,0),(1,1),(1,0),(1,),(0,),(),(2,),(2,2)),((0,0,0),(1,1,0),(1,0,0),(1,0),(0,0),(0,),(),(2,)),((0,0,0,0),(1,1,0,0),(1,0,0,0),(1,0,0),(0,0,0),(0,0),(0,),()))),),(),(),(0,1)),((),((5,8),(6,8),(6,7),(5,7),(7,7),(7,6),(6,6),(8,6),(8,5),(7,5),(9,5),(9,4),(8,4),(9,3),(10,3),(10,4),(11,4),(11,5),(11,6),(11,7),(10,7),(10,8),(9,8),(9,7),(10,6),(11,3),(11,2),(10,2),(11,1)),((10,7,True,True,True,True,()),(9,8,True,True,True,True,(3,0)),(8,5,True,True,True,True,(3,2,2,2)),(7,6,True,True,True,True,(3,0)),(6,7,True,True,True,True,(3,0)),(5,8,True,True,True,True,(3,0))),((((11,6),(11,5),(11,4),(9,4),(10,4),(11,3),(11,2),(10,3),(11,7),(10,6),(9,5),(9,3),(8,4),(11,1),(10,2)),([(0,8,False),(2,1,True),(3,9,True)],[(0,0,False),(2,2,True)],[(0,1,False),(2,5,True),(3,4,True)],[(0,10,False),(1,4,False),(2,11,True),(3,12,True)],[(1,2,False),(2,7,True),(3,3,True)],[(0,2,False),(2,6,True),(3,7,True)],[(0,5,False),(2,13,True),(3,14,True)],[(0,4,False),(1,5,False),(2,14,True),(3,11,True)]),8,(((2,1),(3,9)),((2,2),),((2,5),(3,4)),((2,11),(3,12)),((2,7),(3,3)),((2,6),(3,7)),((2,13),(3,14)),((2,14),(3,11))),(((0,8),),((0,0),),((0,1),),((0,10),(1,4)),((1,2),),((0,2),),((0,5),),((0,4),(1,5))),(((),(2,),(2,2),(3,3,2,2),(3,2,2),(2,2,2),(2,2,2,2),(3,2,2,2)),((0,),(),(2,),(3,3,2),(3,2),(2,2),(2,2,2),(3,2,2)),((0,0),(0,),(),(3,3),(3,),(2,),(2,2),(3,2)),((1,1,0,0),(1,1,0),(1,1),(),(1,),(1,1,2),(1,1,2,2),(1,2)),((1,0,0),(1,0),(1,),(3,),(),(1,2),(1,2,2),(2,)),((0,0,0),(0,0),(0,),(3,3,0),(3,0),(),(2,),(3,)),((0,0,0,0),(0,0,0),(0,0),(3,3,0,0),(3,0,0),(0,),(),(3,0)),((1,0,0,0),(1,0,0),(1,0),(3,0),(0,),(1,),(1,2),()))),),(),(),(10,3)))
	return B3_PLAN_12_C

def b3_get_plan16():
	global B3_PLAN_16_C
	if B3_PLAN_16_C == None:
		B3_PLAN_16_C = ((((1,14,11,1,None),(0,15,13,None),(2,15,14,1,(0,)),(1,12,13,2,None)),((14,11),(15,11),(14,10),(15,13),(15,14),(14,14),(15,15),(12,13),(13,13),(12,12),(13,12),(14,12),(13,11)),((13,12,True,True,True,True,()),(12,13,True,False,True,True,(3,0)),(14,11,True,True,True,True,(1,1,2,2)),(15,14,False,True,True,True,(1,0,0,0))),(),((13,12),(15,13)),(14,11)),(((1,4,1,1,None),(0,2,0,None),(2,1,0,1,(3,)),(1,2,3,2,None)),((4,1),(5,1),(4,0),(2,0),(1,0),(0,0),(1,1),(2,3),(3,3),(2,2),(3,2),(4,2),(3,1)),((3,2,True,True,True,True,()),(2,3,True,True,False,True,(3,0)),(4,1,True,True,True,True,(1,1,2,2)),(1,0,True,True,True,False,(3,3,3,2))),(),((3,2),(2,0)),(4,1)),(((1,1,8,4,None),),((5,4),(4,4),(5,5),(4,5),(3,5),(4,6),(3,6),(2,6),(3,7),(2,7),(1,7),(2,8),(1,8),(0,8),(1,9)),((5,4,True,True,True,True,()),(4,5,True,True,True,True,(3,0)),(3,6,True,True,True,True,(3,0)),(2,7,True,True,True,True,(3,0)),(1,8,True,True,True,True,(3,0))),(),((1,8),(3,6),(4,4)),(1,8)),(((1,2,11,5,None),),((2,11),(3,11),(2,10),(3,10),(4,10),(3,9),(4,9),(5,9),(4,8),(5,8),(6,8),(5,7),(6,7),(7,7),(6,6)),((6,7,True,True,True,True,()),(5,8,True,True,True,True,(3,0)),(4,9,True,True,True,True,(3,0)),(3,10,True,True,True,True,(3,0)),(2,11,True,True,False,True,(3,0))),(),((3,10),(5,8)),(2,11)),(((2,11,2,4,None),),((7,6),(8,6),(7,5),(8,5),(9,5),(8,4),(9,4),(10,4),(9,3),(10,3),(11,3),(10,2),(11,2),(12,2),(11,1)),((7,6,True,True,True,True,()),(8,5,True,True,True,True,(1,2)),(9,4,True,True,True,True,(1,2)),(10,3,True,True,True,True,(1,2)),(11,2,True,True,True,True,(1,2))),(),((7,6),(9,4),(10,2)),(11,2)),(((1,4,13,5,None),),((4,13),(5,13),(4,12),(5,12),(6,12),(5,11),(6,11),(7,11),(6,10),(7,10),(8,10),(7,9),(8,9),(9,9),(8,8)),((8,9,True,True,True,True,()),(7,10,True,True,True,True,(3,0)),(6,11,True,True,True,True,(3,0)),(5,12,True,True,True,True,(3,0)),(4,13,True,False,True,True,(3,0))),(),((5,12),(7,10)),(4,13)),(((2,13,4,4,None),),((9,8),(10,8),(10,7),(9,7),(11,7),(11,6),(10,6),(12,6),(12,5),(11,5),(13,5),(13,4),(12,4),(14,4),(13,3)),((9,8,True,True,True,True,()),(10,7,True,True,True,True,(1,2)),(11,6,True,True,True,True,(1,2)),(12,5,True,True,True,True,(1,2)),(13,4,True,True,True,True,(1,2))),(),((9,8),(11,6),(12,4)),(13,4)),(((2,13,8,5,None),),((13,8),(12,8),(13,9),(12,9),(11,9),(12,10),(11,10),(10,10),(11,11),(10,11),(9,11),(10,12),(9,12),(8,12),(9,13)),((9,12,True,True,True,True,()),(10,11,True,True,True,True,(1,2)),(11,10,True,True,True,True,(1,2)),(12,9,True,True,True,True,(1,2)),(13,8,False,True,True,True,(1,2))),(),((9,12),(11,10),(12,8)),(13,8)),(((2,8,13,2,None),(2,7,2,2,None)),((8,13),(7,13),(8,14),(7,14),(6,14),(7,15),(7,2),(6,2),(7,3),(6,3),(5,3),(6,4)),((6,3,True,True,True,True,()),(7,2,True,True,True,False,(1,2)),(7,14,True,True,True,True,(2,2,2,2)),(8,13,True,True,True,True,(1,2))),(),((6,3),(7,14)),(8,13)),(((0,0,6,None),(0,1,5,(1,2)),(0,1,4,(2,)),(0,0,4,(3,)),(0,0,5,(0,)),(0,0,3,(2,2)),(0,0,2,(2,)),(0,0,1,(2,)),(0,2,4,None)),((0,6),(1,5),(1,4),(0,4),(0,5),(0,3),(0,2),(0,1),(2,4)),(),((((0,1),(0,2),(0,3),(0,4),(1,4),(0,5),(1,1),(0,0),(1,5),(2,4),(0,6)),([(0,1,False),(1,6,False),(2,7,True)],[(0,2,False),(2,0,True)],[(0,3,False),(2,1,True)],[(0,5,False),(1,4,False),(2,2,True)],[(0,8,False),(1,9,False),(3,3,True)],[(0,10,False),(1,8,False),(2,3,True)]),6,(((2,7),),((2,0),),((2,1),),((2,2),),((3,3),),((2,3),)),(((0,1),(1,6)),((0,2),),((0,3),),((0,5),(1,4)),((0,8),(1,9)),((0,10),(1,8))),(((),(0,),(0,0),(0,0,0),(1,0,0,0),(0,0,0,0)),((2,),(),(0,),(0,0),(1,0,0),(0,0,0)),((2,2),(2,),(),(0,),(1,0),(0,0)),((2,2,2),(2,2),(2,),(),(1,),(0,)),((3,2,2,2),(3,2,2),(3,2),(3,),(),(3,0)),((2,2,2,2),(2,2,2),(2,2),(2,),(1,2),()))),),((0,1),(0,4),(2,4),(1,5)),(0,5)),(((0,10,0,None),(0,9,1,(3,0)),(0,8,1,(3,)),(0,8,0,(2,)),(0,9,0,(1,)),(0,7,0,(3,3)),(0,6,0,(3,)),(0,5,0,(3,)),(0,8,2,None)),((10,0),(9,1),(8,1),(8,0),(9,0),(7,0),(6,0),(5,0),(8,2)),(),((((5,0),(6,0),(7,0),(8,0),(8,1),(9,0),(5,1),(4,0),(8,2),(9,1),(10,0)),([(0,6,False),(1,1,False),(3,7,True)],[(1,2,False),(3,0,True)],[(1,3,False),(3,1,True)],[(0,4,False),(1,5,False),(3,2,True)],[(0,8,False),(1,9,False),(2,3,True)],[(0,9,False),(1,10,False),(3,3,True)]),6,(((3,7),),((3,0),),((3,1),),((3,2),),((2,3),),((3,3),)),(((0,6),(1,1)),((1,2),),((1,3),),((0,4),(1,5)),((0,8),(1,9)),((0,9),(1,10))),(((),(1,),(1,1),(1,1,1),(1,1,1,0),(1,1,1,1)),((3,),(),(1,),(1,1),(1,1,0),(1,1,1)),((3,3),(3,),(),(1,),(1,0),(1,1)),((3,3,3),(3,3),(3,),(),(0,),(1,)),((3,3,3,2),(3,3,2),(3,2),(2,),(),(1,2)),((3,3,3,3),(3,3,3),(3,3),(3,),(3,0),()))),),((5,0),(8,0),(8,2),(9,1)),(9,0)),(((0,0,14,None),(0,1,13,(1,2)),(0,1,12,(2,)),(0,0,12,(3,)),(0,0,13,(0,)),(0,0,11,(2,2)),(0,0,10,(2,)),(0,0,9,(2,)),(0,2,12,None)),((0,14),(1,13),(1,12),(0,12),(0,13),(0,11),(0,10),(0,9),(2,12)),(),((((0,9),(0,10),(0,11),(0,12),(1,12),(0,13),(1,9),(0,8),(1,13),(2,12),(0,14)),([(0,1,False),(1,6,False),(2,7,True)],[(0,2,False),(2,0,True)],[(0,3,False),(2,1,True)],[(0,5,False),(1,4,False),(2,2,True)],[(0,8,False),(1,9,False),(3,3,True)],[(0,10,False),(1,8,False),(2,3,True)]),6,(((2,7),),((2,0),),((2,1),),((2,2),),((3,3),),((2,3),)),(((0,1),(1,6)),((0,2),),((0,3),),((0,5),(1,4)),((0,8),(1,9)),((0,10),(1,8))),(((),(0,),(0,0),(0,0,0),(1,0,0,0),(0,0,0,0)),((2,),(),(0,),(0,0),(1,0,0),(0,0,0)),((2,2),(2,),(),(0,),(1,0),(0,0)),((2,2,2),(2,2),(2,),(),(1,),(0,)),((3,2,2,2),(3,2,2),(3,2),(3,),(),(3,0)),((2,2,2,2),(2,2,2),(2,2),(2,),(1,2),()))),),((0,12),(0,10),(2,12),(1,13)),(0,13)),(((1,14,3,1,None),(0,15,2,None),(0,15,1,(2,)),(0,15,0,(2,)),(0,14,0,(3,)),(0,13,0,(3,)),(1,12,1,1,None)),((14,3),(15,3),(15,2),(14,2),(15,1),(15,0),(14,0),(13,0),(12,1),(13,1),(12,0)),((14,3,True,True,True,True,()),(12,1,True,True,True,True,(3,3,2,2))),((((15,2),(15,1),(15,0),(14,0),(13,0),(15,3),(14,2),(13,1),(12,0)),([(0,5,False),(2,1,True),(3,6,True)],[(0,0,False),(2,2,True)],[(0,1,False),(3,3,True)],[(1,2,False),(3,4,True)],[(0,7,False),(1,3,False),(3,8,True)]),5,(((2,1),(3,6)),((2,2),),((3,3),),((3,4),),((3,8),)),(((0,5),),((0,0),),((0,1),),((1,2),),((0,7),(1,3))),(((),(2,),(2,2),(3,2,2),(3,3,2,2)),((0,),(),(2,),(3,2),(3,3,2)),((0,0),(0,),(),(3,),(3,3)),((1,0,0),(1,0),(1,),(),(3,)),((1,1,0,0),(1,1,0),(1,1),(1,),()))),),((12,1),(14,3),(14,0),(15,1)),(13,0)),(((0,1,15,None),(0,2,14,(1,2)),(0,3,14,(1,)),(0,3,15,(0,)),(0,2,15,(3,)),(0,4,15,(1,1)),(0,5,15,(1,)),(0,6,15,(1,)),(0,3,13,None)),((1,15),(2,14),(3,14),(3,15),(2,15),(4,15),(5,15),(6,15),(3,13)),(),((((6,15),(5,15),(4,15),(3,15),(2,15),(3,14),(7,15),(6,14),(2,14),(1,15),(3,13)),([(1,6,False),(2,7,True),(3,1,True)],[(1,0,False),(3,2,True)],[(1,1,False),(3,3,True)],[(1,2,False),(2,5,True),(3,4,True)],[(1,3,False),(2,8,True),(3,9,True)],[(0,3,False),(2,10,True),(3,8,True)]),6,(((2,7),(3,1)),((3,2),),((3,3),),((2,5),(3,4)),((2,8),(3,9)),((2,10),(3,8))),(((1,6),),((1,0),),((1,1),),((1,2),),((1,3),),((0,3),)),(((),(3,),(3,3),(3,3,3),(3,3,3,3),(3,3,3,2)),((1,),(),(3,),(3,3),(3,3,3),(3,3,2)),((1,1),(1,),(),(3,),(3,3),(3,2)),((1,1,1),(1,1),(1,),(),(3,),(2,)),((1,1,1,1),(1,1,1),(1,1),(1,),(),(1,2)),((1,1,1,0),(1,1,0),(1,0),(0,),(3,0),()))),),((2,15),(3,13),(5,15)),(3,14)),(((0,15,5,None),(0,14,6,(3,0)),(0,14,7,(0,)),(0,15,7,(1,)),(0,15,6,(2,)),(0,15,8,(0,0)),(0,15,9,(0,)),(0,15,10,(0,)),(0,13,7,None)),((15,5),(14,6),(14,7),(15,7),(15,6),(15,8),(15,9),(15,10),(13,7)),(),((((15,10),(15,9),(15,8),(15,7),(15,6),(14,7),(15,11),(14,10),(15,5),(14,6),(13,7)),([(0,6,False),(2,1,True),(3,7,True)],[(0,0,False),(2,2,True)],[(0,1,False),(2,3,True)],[(0,2,False),(2,4,True),(3,5,True)],[(0,3,False),(2,8,True),(3,9,True)],[(1,3,False),(2,9,True),(3,10,True)]),6,(((2,1),(3,7)),((2,2),),((2,3),),((2,4),(3,5)),((2,8),(3,9)),((2,9),(3,10))),(((0,6),),((0,0),),((0,1),),((0,2),),((0,3),),((1,3),)),(((),(2,),(2,2),(2,2,2),(2,2,2,2),(3,2,2,2)),((0,),(),(2,),(2,2),(2,2,2),(3,2,2)),((0,0),(0,),(),(2,),(2,2),(3,2)),((0,0,0),(0,0),(0,),(),(2,),(3,)),((0,0,0,0),(0,0,0),(0,0),(0,),(),(3,0)),((1,0,0,0),(1,0,0),(1,0),(1,),(1,2),()))),),((14,7),(15,10),(15,5)),(14,7)),(((0,9,15,None),(0,10,14,(1,2)),(0,11,14,(1,)),(0,11,15,(0,)),(0,10,15,(3,)),(0,12,15,(1,1)),(0,13,15,(1,)),(0,14,15,(1,)),(0,11,13,None)),((9,15),(10,14),(11,14),(11,15),(10,15),(12,15),(13,15),(14,15),(11,13)),(),((((14,15),(13,15),(12,15),(11,15),(10,15),(11,14),(15,15),(14,14),(10,14),(9,15),(11,13)),([(1,6,False),(2,7,True),(3,1,True)],[(1,0,False),(3,2,True)],[(1,1,False),(3,3,True)],[(1,2,False),(2,5,True),(3,4,True)],[(1,3,False),(2,8,True),(3,9,True)],[(0,3,False),(2,10,True),(3,8,True)]),6,(((2,7),(3,1)),((3,2),),((3,3),),((2,5),(3,4)),((2,8),(3,9)),((2,10),(3,8))),(((1,6),),((1,0),),((1,1),),((1,2),),((1,3),),((0,3),)),(((),(3,),(3,3),(3,3,3),(3,3,3,3),(3,3,3,2)),((1,),(),(3,),(3,3),(3,3,3),(3,3,2)),((1,1),(1,),(),(3,),(3,3),(3,2)),((1,1,1),(1,1),(1,),(),(3,),(2,)),((1,1,1,1),(1,1,1),(1,1),(1,),(),(1,2)),((1,1,1,0),(1,1,0),(1,0),(0,),(3,0),()))),),((10,15),(14,15),(11,13)),(11,14)))
	return B3_PLAN_16_C

def b3_pk_se(cnt, gt, can_wat, is_r0):
	e_cac = Entities.Cactus
	i_wat = Items.Water
	pd = False
	for s in range(cnt):
		last = s == cnt - 1
		need_w = is_r0 or cnt > 5 or s >= cnt - 3
		wat_ok = last or (cnt <= 5 and s >= cnt - 2)
		plant(e_cac)
		if need_w:
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
				use_item(i_wat)
				w = get_water()
			wm = w
		v = measure()
		if pd:
			if v <= 3:
				swap(South)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					if w < wm:
						wm = w
				swap(North)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					if w < wm:
						wm = w
				pd = False
				move(East)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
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
					move(South)
				continue
			else:
				swap(North)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					if w < wm:
						wm = w
				v = measure()
				pd = False
		if v >= 6 or (last and v >= 5):
			swap(East)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
			move(South)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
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
				move(East)
		elif v <= 3 or last:
			swap(South)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
			move(East)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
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
				move(South)
		else:
			move(South)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif wat_ok and can_wat and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)):
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			else:
				t = get_time() + 1.03
			if t > gt:
				gt = t
			move(East)
			pd = True
	return gt

def b3_pk_nw(cnt, gt, can_wat, is_r0):
	e_cac = Entities.Cactus
	i_wat = Items.Water
	pd = False
	for s in range(cnt):
		last = s == cnt - 1
		need_w = is_r0 or cnt > 5 or s >= cnt - 3
		wat_ok = last or (cnt <= 5 and s >= cnt - 2)
		plant(e_cac)
		if need_w:
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
				use_item(i_wat)
				w = get_water()
			wm = w
		v = measure()
		if pd:
			if v <= 3:
				swap(West)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					if w < wm:
						wm = w
				swap(East)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					if w < wm:
						wm = w
				pd = False
				move(North)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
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
					move(West)
				continue
			else:
				swap(East)
				plant(e_cac)
				if need_w:
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					if w < wm:
						wm = w
				v = measure()
				pd = False
		if v >= 6 or (last and v >= 5):
			swap(North)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
			move(West)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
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
				move(North)
		elif v <= 3 or last:
			swap(West)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
			move(North)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif wat_ok and can_wat and ((last and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and (num_items(i_wat) >= 15 or (cnt == 2 and num_items(i_wat) >= 4))))) or (not last and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)))):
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
				move(West)
		else:
			move(West)
			plant(e_cac)
			if need_w:
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif wat_ok and can_wat and ((cnt == 2 and w < 0.35 and num_items(i_wat) >= 3) or (w < 0.28 and num_items(i_wat) >= 20)):
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			else:
				t = get_time() + 1.03
			if t > gt:
				gt = t
			move(North)
			pd = True
	return gt

def b3_fix_mid(f0, f1, f2, f3):
	if f0 == 2:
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
					continue
			elif s > h:
				swap(South)
				t = h
				h = s
				s = t
				continue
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
		return
	if f0 == 3:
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
					h = w
					continue
			elif s > h:
				swap(South)
				h = s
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
					h = e
					continue
			elif nn < h:
				swap(North)
				h = nn
				continue
			break
		return
	if f0 and f1 and f2 and f3:
		while True:
			h = measure()
			if h == None:
				plant(Entities.Cactus)
				h = measure()
			while h == None or h > 9:
				h = measure()
			w = measure(West)
			while w == None or w > 9:
				w = measure(West)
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
			e = measure(East)
			while e == None or e > 9:
				e = measure(East)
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
		return
	while True:
		h = measure()
		if h == None:
			plant(Entities.Cactus)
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

def b3_cj_fix(k, lo_nb, up_nb, m, V, wl):
	ds = DIRS
	nl = len(lo_nb)
	nu = len(up_nb)
	if nl == 1:
		dl0 = ds[lo_nb[0][0]]
		jl0 = lo_nb[0][1]
	else:
		dl0 = ds[lo_nb[0][0]]
		jl0 = lo_nb[0][1]
		dl1 = ds[lo_nb[1][0]]
		jl1 = lo_nb[1][1]
	if nu == 1:
		du0 = ds[up_nb[0][0]]
		ju0 = up_nb[0][1]
	else:
		du0 = ds[up_nb[0][0]]
		ju0 = up_nb[0][1]
		du1 = ds[up_nb[1][0]]
		ju1 = up_nb[1][1]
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

def b3_cj_sort(ch, n):
	R = ch[0]
	NB = ch[1]
	m = ch[2]
	LO_J = ch[3]
	UP_J = ch[4]
	JMOV = ch[5]
	ds = DIRS
	V = []
	wl = []
	for _ in R:
		V.append(-1)
	for _ in range(m):
		wl.append(False)
	go_n(R[0][0], R[0][1], n)
	b3_cj_fix(0, LO_J[0], UP_J[0], m, V, wl)
	cur = 0
	for k in range(1, m):
		for md in JMOV[cur][k]:
			move(ds[md])
		cur = k
		b3_cj_fix(k, LO_J[k], UP_J[k], m, V, wl)
	while True:
		best = -1
		bd = 999
		row_m = JMOV[cur]
		for k in range(m):
			if wl[k]:
				dd = len(row_m[k])
				if dd < bd:
					h = V[k]
					bad = False
					for e in LO_J[k]:
						if V[e[1]] > h:
							bad = True
							break
					if not bad:
						for e in UP_J[k]:
							if V[e[1]] < h:
								bad = True
								break
					if bad:
						bd = dd
						best = k
					else:
						wl[k] = False
		if best < 0:
			break
		wl[best] = False
		for md in row_m[best]:
			move(ds[md])
		cur = best
		b3_cj_fix(best, LO_J[best], UP_J[best], m, V, wl)

def b3_job12(i, d, a):
	def b3_wl12(ch, fj, V, wl, cur, use_ext):
		m = ch[2]
		LO_J = ch[3]
		UP_J = ch[4]
		JMOV = ch[5]
		L0 = fj[0]
		L1 = fj[1]
		LD0 = fj[2]
		LD1 = fj[3]
		NL = fj[4]
		U0 = fj[5]
		U1 = fj[6]
		UD0 = fj[7]
		UD1 = fj[8]
		NU = fj[9]
		JLEN = fj[10]
		EXT = fj[11]
		ds = DIRS
		wdir = -1
		while True:
			best = -1
			bd = 999
			row_l = JLEN[cur]
			for k in range(m):
				if wl[k]:
					h = V[k]
					if V[L0[k]] > h or V[L1[k]] > h or V[U0[k]] < h or V[U1[k]] < h:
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
			for md in JMOV[cur][best]:
				move(ds[md])
			cur = best
			if use_ext and EXT[best]:
				b3_cj_fix(best, LO_J[best], UP_J[best], m, V, wl)
			else:
				lj0 = L0[best]
				lj1 = L1[best]
				dl0 = LD0[best]
				dl1 = LD1[best]
				nl = NL[best]
				uj0 = U0[best]
				uj1 = U1[best]
				du0 = UD0[best]
				du1 = UD1[best]
				nu = NU[best]
				h = V[best]
				while True:
					if nl == 1:
						z0 = V[lj0]
						if z0 > h:
							swap(dl0)
							V[best] = z0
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
								V[best] = z0
								V[lj0] = h
								h = z0
								if lj0 < m:
									wl[lj0] = True
								continue
						elif z1 > h:
							swap(dl1)
							V[best] = z1
							V[lj1] = h
							h = z1
							if lj1 < m:
								wl[lj1] = True
							continue
					if nu == 1:
						v0 = V[uj0]
						if v0 < h:
							swap(du0)
							V[best] = v0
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
								V[best] = v0
								V[uj0] = h
								h = v0
								if uj0 < m:
									wl[uj0] = True
								continue
						elif v1 < h:
							swap(du1)
							V[best] = v1
							V[uj1] = h
							h = v1
							if uj1 < m:
								wl[uj1] = True
							continue
					break

	n = get_world_size()
	dat = a[0][i]
	acells = dat[1]
	mids = dat[2]
	jcs = dat[3]
	sync_c = dat[6]
	wmodes = a[1]
	R = len(wmodes)
	cl0 = a[2]
	buy_m2 = a[3]
	e_cac = Entities.Cactus
	g_soil = Grounds.Soil
	i_wat = Items.Water
	i_ws = Items.Weird_Substance
	i_cac = Items.Cactus
	ds = DIRS
	w0 = num_items(i_ws)
	wfull = (((1, 11), (0, 0), (0, 10), (10, 10), (10, 0), (5, 11), (3, 10), (1, 8)), ((3, 2), (6, 2), (5, 0), (2, 4)), ((9, 3), (8, 1), (8, 11), (7, 9), (9, 8), (6, 7), (4, 8), (3, 6), (5, 4), (8, 5)), ((0, 5), (11, 4), (0, 3), (11, 2), (11, 7)))[i]
	wpart = (((3, 2), (5, 4)), (), ((1, 4), (2, 7), (3, 10), (5, 8)), ())[i]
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
		x0 = 5
		y0 = 8
	fjs = []
	for ch in jcs:
		m = ch[2]
		LO_J = ch[3]
		UP_J = ch[4]
		JMOV = ch[5]
		L0 = []
		L1 = []
		LD0 = []
		LD1 = []
		NL = []
		U0 = []
		U1 = []
		UD0 = []
		UD1 = []
		NU = []
		JLEN = []
		EXT = []
		for k in range(m):
			lo = LO_J[k]
			up = UP_J[k]
			nl = len(lo)
			nu = len(up)
			NL.append(nl)
			L0.append(lo[0][1])
			LD0.append(ds[lo[0][0]])
			if nl > 1:
				L1.append(lo[1][1])
				LD1.append(ds[lo[1][0]])
			else:
				L1.append(lo[0][1])
				LD1.append(ds[lo[0][0]])
			NU.append(nu)
			U0.append(up[0][1])
			UD0.append(ds[up[0][0]])
			if nu > 1:
				U1.append(up[1][1])
				UD1.append(ds[up[1][0]])
			else:
				U1.append(up[0][1])
				UD1.append(ds[up[0][0]])
			EXT.append(L0[k] >= m or L1[k] >= m or U0[k] >= m or U1[k] >= m)
			rw = []
			rm = JMOV[k]
			for j in range(m):
				rw.append(len(rm[j]))
			JLEN.append(rw)
		fjs.append((L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, EXT))
	c_pre = 0
	for r in range(R):
		if r > 0 and i != 0:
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
				b3_fix_mid(True, True, True, False)
				go_n(11, 10, n)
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
				b3_fix_mid(False, True, True, True)
				go_n(8, 9, n)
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
				gt = b3_jc_plant_sort(B3_JC_CFG[13], jcs[1], fjs[1], n, gt, True, False)
				go_n(8, 9, n)
				b3_fix_mid(True, False, True, True)
				ch0 = jcs[0]
				go_n(0, 9, n)
				plant(e_cac)
				w = get_water()
				if w < 0.50 and num_items(i_wat) >= 4:
					use_item(i_wat)
					w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v4 = measure()
				move(North)
				plant(e_cac)
				w = get_water()
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.55 and num_items(i_wat) >= 4:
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
				b3_cj_fix(0, ch0[3][0], ch0[4][0], 5, V, wl)
				b3_wl12(ch0, fjs[0], V, wl, 0, True)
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
				b3_pk_se(4, 0.0, False, False)
				go_n(7, 2, n)
				plant(e_cac)
				go_n(3, 2, n)
				gt = b3_pk_se(2, 0.0, False, False)
				go_n(8, 1, n)
				gt = b3_jc_plant_sort(B3_JC_CFG[10], jcs[0], fjs[0], n, gt, True, False)
				go_n(4, 1, n)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(3, False, False, False)
				go_n(7, 2, n)
				b3_fix_mid(True, True, True, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(3, False, False, False)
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
				b3_pk_se(2, 0.0, False, False)
				go_n(4, 9, n)
				b3_fix_mid(3, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(3, False, False, False)
				go_n(2, 7, n)
				b3_pk_nw(2, 0.0, False, False)
				go_n(1, 8, n)
				b3_fix_mid(3, False, False, False)
				move(East)
				move(South)
				b3_fix_mid(3, False, False, False)
				go_n(0, 5, n)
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
				t = get_time() + 1.03
				if t > gt:
					gt = t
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
				if w < 0.45 and num_items(i_wat) >= 4:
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
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.55 and num_items(i_wat) >= 4:
					use_item(i_wat)
					w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
				v7 = measure()
				V = [v0, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, -1, -1]
				wl = [True, True, True, True, True, True, True, False]
				b3_cj_fix(7, jcs[0][3][7], jcs[0][4][7], 8, V, wl)
				b3_wl12(jcs[0], fjs[0], V, wl, 7, True)
			else:
				if r == 0:
					go_n(5, 8, n)
				b3_pk_se(4, 0.0, False, False)
				go_n(9, 8, n)
				b3_pk_se(2, 0.0, False, False)
				go_n(10, 7, n)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(3, False, False, False)
				go_n(8, 5, n)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(3, False, False, False)
				go_n(9, 4, n)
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
				t = get_time() + 1.03
				if t > gt:
					gt = t
				move(South)
				w = get_water()
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.50 and num_items(i_wat) >= 4:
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
				if w < 0.55 and num_items(i_wat) >= 4:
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
				b3_wl12(jcs[0], fjs[0], V, wl, 0, False)
		else:
			for c in acells:
				go_n(c[0], c[1], n)
				e = get_entity_type()
				if e != e_cac:
					if e != None:
						harvest()
					if get_ground_type() != g_soil:
						till()
					plant(e_cac)
			gt = get_time() + 1.03
			if len(mids) > 0:
				m0 = mids[0]
				go_n(m0[0], m0[1], n)
				b3_fix_mid(m0[2], m0[3], m0[4], m0[5])
				for km in range(1, len(mids)):
					m = mids[km]
					for md in m[6]:
						move(ds[md])
					b3_fix_mid(m[2], m[3], m[4], m[5])
			for ch in jcs:
				b3_cj_sort(ch, n)
		if wm == 2:
			for c in wfull:
				go_n(c[0], c[1], n)
				if num_items(i_ws) >= 1 and get_entity_type() == e_cac:
					use_item(i_ws)
		elif wm == 1:
			for c in wpart:
				go_n(c[0], c[1], n)
				if num_items(i_ws) >= 1 and get_entity_type() == e_cac:
					use_item(i_ws)
		if r < R - 1:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					pass
				ws_drop = 2 * (d - 1)
				if wm == 2:
					ws_drop += 27
				elif wm == 1:
					ws_drop += 6
				while num_items(i_ws) > w0 - ws_drop:
					pass
				while not can_harvest():
					pass
				harvest()
				if buy_m2 and r == 0:
					unlock(Unlocks.Mazes)
				w0 = num_items(i_ws)
			else:
				if get_time() < gt - 0.03:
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
						go_n(sync_c[0], sync_c[1], n)
					use_item(i_ws)
					use_item(i_ws)
					go_n(x0, y0, n)
		else:
			while get_time() < gt:
				pass
	return 0

# Fast online-swap planting + known-V junction sorting for D9,D10,D11,D13,D14,D15
B3_JC_CFG = {
	9: (1, 0, 2, 1, 3, 10, 5, 8, 4, 9, 3, 2, 1, 0, 6, 7, True),
	10: (1, 1, 3, 0, 2, 10, 5, 9, 4, 8, 3, 2, 1, 0, 6, 7, True),
	11: (1, 0, 2, 1, 3, 10, 5, 8, 4, 9, 3, 2, 1, 0, 6, 7, True),
	13: (0, 1, 3, 2, 0, 9, 4, 8, 5, 10, 3, 2, 1, 0, 6, 7, True),
	14: (0, 0, 2, 3, 1, 8, 4, 9, 5, 10, 3, 2, 1, 0, 6, 7, True),
	15: (0, 1, 3, 2, 0, 9, 4, 8, 5, 10, 3, 2, 1, 0, 6, 7, True),
}

def b3_jc_plant_sort(cfg, ch, fj, n, gt, can_wat, is_r0):
	ds = DIRS
	e_cac = Entities.Cactus
	i_wat = Items.Water
	hi_mode = cfg[0]
	d_hi = ds[cfg[1]]
	d_lo = ds[cfg[2]]
	d_in = ds[cfg[3]]
	d_out = ds[cfg[4]]
	i_a = cfg[5]
	i_b = cfg[6]
	i_c = cfg[7]
	i_d = cfg[8]
	i_dx = cfg[9]
	i_e = cfg[10]
	i_f = cfg[11]
	i_g = cfg[12]
	i_h = cfg[13]
	V = [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1]
	wl = [False, False, False, False, False, False]
	if hi_mode:
		# Start at d=(1,4): neighbors dx(d_in,HI), c(d_hi,HI), e(d_out,LO) ALL EMPTY!
		e_done = False
		c_done = False
		dx_done = False
		f_done = False
		g_done = False
		for _ in range(3):
			plant(e_cac)
			v1 = measure()
			if not e_done and v1 <= 4:
				ve = v1
				swap(d_out)
				e_done = True
			elif not dx_done and (v1 >= 5 or (e_done and c_done)):
				zdx = v1
				swap(d_in)
				dx_done = True
			elif not c_done:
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
		V[i_dx] = zdx
		# Move d -> e (1): if ve <= 3, push down to f!
		move(d_out)
		if ve <= 3:
			vf = ve
			swap(d_lo)
			f_done = True
			plant(e_cac)
			ve = measure()
		# Move e -> b (1): remote-plant a!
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
		# Move b -> e (1): sort e with f(if f_done), b, d!
		move(d_lo)
		while True:
			if f_done and vf > ve:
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
		# Move e -> f (1)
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
		if can_wat and w < 0.28 and num_items(i_wat) >= 20:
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
		# Move f -> g (1)
		move(d_lo)
		if not g_done:
			plant(e_cac)
			vg = measure()
		w = get_water()
		if can_wat and w < 0.50 and num_items(i_wat) >= 20:
			use_item(i_wat)
			w = get_water()
		t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
		if t > gt:
			gt = t
		if vg > vf:
			swap(d_hi)
			tmp = vf
			vf = vg
			vg = tmp
		# Move g -> h (1)
		move(d_lo)
		plant(e_cac)
		vh = measure()
		w = get_water()
		if can_wat and w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		wc = w
		if wc > 0.42:
			wc = 0.42
		t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
		if t > gt:
			gt = t
		V[i_a] = va
		V[i_b] = vb
		V[i_c] = vc
		V[i_d] = vd
		V[i_e] = ve
		V[i_f] = vf
		V[i_g] = vg
		V[i_h] = vh
	else:
		# lo_mode: Start at d=(3,14): neighbors dx(d_in,LO), c(d_lo,LO), e(d_out,HI) ALL EMPTY!
		e_done = False
		c_done = False
		dx_done = False
		f_done = False
		g_done = False
		for _ in range(3):
			plant(e_cac)
			v1 = measure()
			if not e_done and v1 >= 5:
				ve = v1
				swap(d_out)
				e_done = True
			elif not dx_done and (v1 <= 4 or (e_done and c_done)):
				zdx = v1
				swap(d_in)
				dx_done = True
			elif not c_done:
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
		V[i_dx] = zdx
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
			if f_done and vf < ve:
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
		if can_wat and w < 0.28 and num_items(i_wat) >= 20:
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
		if can_wat and w < 0.50 and num_items(i_wat) >= 20:
			use_item(i_wat)
			w = get_water()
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
		if can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15)):
			use_item(i_wat)
			w = get_water()
		wc = w
		if wc > 0.42:
			wc = 0.42
		t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
		if t > gt:
			gt = t
		V[i_a] = va
		V[i_b] = vb
		V[i_c] = vc
		V[i_d] = vd
		V[i_e] = ve
		V[i_f] = vf
		V[i_g] = vg
		V[i_h] = vh
	# Now standing at R[0]! Fix R[0] immediately, then run ultra-fast flat known-V worklist!
	m = ch[2]
	LO_J = ch[3]
	UP_J = ch[4]
	JMOV = ch[5]
	L0 = fj[0]
	L1 = fj[1]
	LD0 = fj[2]
	LD1 = fj[3]
	NL = fj[4]
	U0 = fj[5]
	U1 = fj[6]
	UD0 = fj[7]
	UD1 = fj[8]
	NU = fj[9]
	JLEN = fj[10]
	r0_rdy = True
	if L0[0] >= m:
		zx = measure(LD0[0])
		if zx == None or zx > 9:
			r0_rdy = False
	if r0_rdy and NL[0] > 1 and L1[0] >= m:
		zx = measure(LD1[0])
		if zx == None or zx > 9:
			r0_rdy = False
	if r0_rdy and U0[0] >= m:
		zx = measure(UD0[0])
		if zx == None or zx > 9:
			r0_rdy = False
	if r0_rdy and NU[0] > 1 and U1[0] >= m:
		zx = measure(UD1[0])
		if zx == None or zx > 9:
			r0_rdy = False
	wl[1] = True
	wl[2] = True
	wl[3] = True
	wl[4] = True
	wl[5] = True
	if r0_rdy:
		b3_cj_fix(0, LO_J[0], UP_J[0], m, V, wl)
		mv0 = False
	else:
		wl[0] = True
		mv0 = True
	l00, l01, l02, l03, l04, l05 = L0[0], L0[1], L0[2], L0[3], L0[4], L0[5]
	l10, l11, l12, l13, l14, l15 = L1[0], L1[1], L1[2], L1[3], L1[4], L1[5]
	u00, u01, u02, u03, u04, u05 = U0[0], U0[1], U0[2], U0[3], U0[4], U0[5]
	u10, u11, u12, u13, u14, u15 = U1[0], U1[1], U1[2], U1[3], U1[4], U1[5]
	cur = 0
	while True:
		best = -1
		bd = 999
		row_l = JLEN[cur]
		if wl[0]:
			dd = row_l[0]
			if mv0:
				dd += 50
			h = V[0]
			if mv0 or V[l00] > h or V[l10] > h or V[u00] < h or V[u10] < h:
				bd = dd
				best = 0
			else:
				wl[0] = False
		if wl[1] and row_l[1] < bd:
			h = V[1]
			if V[l01] > h or V[l11] > h or V[u01] < h or V[u11] < h:
				bd = row_l[1]
				best = 1
			else:
				wl[1] = False
		if wl[2] and row_l[2] < bd:
			h = V[2]
			if V[l02] > h or V[l12] > h or V[u02] < h or V[u12] < h:
				bd = row_l[2]
				best = 2
			else:
				wl[2] = False
		if wl[3] and row_l[3] < bd:
			h = V[3]
			if V[l03] > h or V[l13] > h or V[u03] < h or V[u13] < h:
				bd = row_l[3]
				best = 3
			else:
				wl[3] = False
		if wl[4] and row_l[4] < bd:
			h = V[4]
			if V[l04] > h or V[l14] > h or V[u04] < h or V[u14] < h:
				bd = row_l[4]
				best = 4
			else:
				wl[4] = False
		if wl[5] and row_l[5] < bd:
			h = V[5]
			if V[l05] > h or V[l15] > h or V[u05] < h or V[u15] < h:
				bd = row_l[5]
				best = 5
			else:
				wl[5] = False
		if best < 0:
			break
		wl[best] = False
		if best == 0:
			mv0 = False
		for md in JMOV[cur][best]:
			move(ds[md])
		cur = best
		if best == 0 or best == i_d:
			b3_cj_fix(best, LO_J[best], UP_J[best], m, V, wl)
		else:
			lj0 = L0[best]
			lj1 = L1[best]
			dl0 = LD0[best]
			dl1 = LD1[best]
			nl = NL[best]
			uj0 = U0[best]
			uj1 = U1[best]
			du0 = UD0[best]
			du1 = UD1[best]
			nu = NU[best]
			h = V[best]
			while True:
				if nl == 1:
					z0 = V[lj0]
					if z0 > h:
						swap(dl0)
						V[best] = z0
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
							V[best] = z0
							V[lj0] = h
							h = z0
							if lj0 < m:
								wl[lj0] = True
							continue
					elif z1 > h:
						swap(dl1)
						V[best] = z1
						V[lj1] = h
						h = z1
						if lj1 < m:
							wl[lj1] = True
						continue
				if nu == 1:
					v0 = V[uj0]
					if v0 < h:
						swap(du0)
						V[best] = v0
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
							V[best] = v0
							V[uj0] = h
							h = v0
							if uj0 < m:
								wl[uj0] = True
							continue
					elif v1 < h:
						swap(du1)
						V[best] = v1
						V[uj1] = h
						h = v1
						if uj1 < m:
							wl[uj1] = True
						continue
				break
	return gt

def b3_d12_run2(ch, fj, m0, m1, n, gt, can_wat, is_r0):
	ds = DIRS
	e_cac = Entities.Cactus
	i_wat = Items.Water
	# Already at (14,3)! 2-remote plant (15,3)[E] and (14,2)[S], then plant (14,3) and fix (14,3) RIGHT NOW!
	plant(e_cac)
	v1 = measure()
	if v1 >= 5:
		swap(East)
		plant(e_cac)
		swap(South)
	else:
		swap(South)
		plant(e_cac)
		swap(East)
	plant(e_cac)
	t = get_time() + 1.03
	if t > gt:
		gt = t
	b3_fix_mid(3, False, False, False)
	# Move (14,3) -> (15,2): East, South (2 moves!)
	move(East)
	move(South)
	# (15,2)=R[0]: upper N=(15,3)[5], lower W=(14,2)[6] — smart push small (<=3) to (15,1)!
	n1_done = False
	n2_done = False
	n3_done = False
	plant(e_cac)
	v1 = measure()
	if v1 <= 3:
		v1_s = v1
		swap(South)
		n1_done = True
		plant(e_cac)
		v0 = measure()
	else:
		v0 = v1
	t = get_time() + 1.03
	if t > gt:
		gt = t
	v5 = measure(North)
	v6 = measure(West)
	if v6 > v0:
		swap(West)
		tmp = v6
		v6 = v0
		v0 = tmp
	if v0 > v5:
		swap(North)
		tmp = v5
		v5 = v0
		v0 = tmp
		if v6 > v0:
			swap(West)
			tmp = v6
			v6 = v0
			v0 = tmp
	# (15,1)=R[1]: upper N=(15,2)[0] — smart push small (<=2) to (15,0)!
	move(South)
	if not n1_done:
		plant(e_cac)
		v1_s = measure()
	if v1_s <= 2:
		v2 = v1_s
		swap(South)
		n2_done = True
		plant(e_cac)
		v1_s = measure()
	v1 = v1_s
	if v1 > v0:
		swap(North)
		tmp = v0
		v0 = v1
		v1 = tmp
	# (15,0)=R[2]: upper N=(15,1)[1] — smart push small (<=2) to (14,0)!
	move(South)
	if not n2_done:
		plant(e_cac)
		v2 = measure()
	if v2 <= 2:
		v3 = v2
		swap(West)
		n3_done = True
		plant(e_cac)
		v2 = measure()
	w = get_water()
	t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	if v2 > v1:
		swap(North)
		tmp = v1
		v1 = v2
		v2 = tmp
	# (14,0)=R[3]: upper E=(15,0)[2]
	move(West)
	if not n3_done:
		plant(e_cac)
		v3 = measure()
	w = get_water()
	if can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15)):
		use_item(i_wat)
		w = get_water()
	t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
	if t > gt:
		gt = t
	if v3 > v2:
		swap(East)
		tmp = v2
		v2 = v3
		v3 = tmp
	# (13,0)=R[4]: upper E=(14,0)[3], N=(13,1)[7]; lower W=(12,0)[8]
	move(West)
	plant(e_cac)
	v4 = measure()
	w = get_water()
	if can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15)):
		use_item(i_wat)
		w = get_water()
	wc = w
	if wc > 0.42:
		wc = 0.42
	t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
	if t > gt:
		gt = t
	move(West)
	move(North)
	gt = b3_pk_se(1, gt, can_wat, is_r0)
	go_n(12, 1, n)
	b3_fix_mid(3, False, False, False)
	move(South)
	move(East)
	V = [v0, v1, v2, v3, v4, v5, v6, -1, -1]
	wl = [True, True, True, True, False]
	m = ch[2]
	LO_J = ch[3]
	UP_J = ch[4]
	JMOV = ch[5]
	L0 = fj[0]
	L1 = fj[1]
	LD0 = fj[2]
	LD1 = fj[3]
	NL = fj[4]
	U0 = fj[5]
	U1 = fj[6]
	UD0 = fj[7]
	UD1 = fj[8]
	NU = fj[9]
	JLEN = fj[10]
	b3_cj_fix(4, LO_J[4], UP_J[4], m, V, wl)
	l00 = L0[0]
	l01 = L0[1]
	l02 = L0[2]
	l03 = L0[3]
	l04 = L0[4]
	l10 = L1[0]
	l11 = L1[1]
	l12 = L1[2]
	l13 = L1[3]
	l14 = L1[4]
	u00 = U0[0]
	u01 = U0[1]
	u02 = U0[2]
	u03 = U0[3]
	u04 = U0[4]
	u10 = U1[0]
	u11 = U1[1]
	u12 = U1[2]
	u13 = U1[3]
	u14 = U1[4]
	cur = 4
	while True:
		best = -1
		bd = 999
		row_l = JLEN[cur]
		if wl[0]:
			h = V[0]
			if V[l00] > h or V[l10] > h or V[u00] < h or V[u10] < h:
				bd = row_l[0]
				best = 0
			else:
				wl[0] = False
		if wl[1] and row_l[1] < bd:
			h = V[1]
			if V[l01] > h or V[l11] > h or V[u01] < h or V[u11] < h:
				bd = row_l[1]
				best = 1
			else:
				wl[1] = False
		if wl[2] and row_l[2] < bd:
			h = V[2]
			if V[l02] > h or V[l12] > h or V[u02] < h or V[u12] < h:
				bd = row_l[2]
				best = 2
			else:
				wl[2] = False
		if wl[3] and row_l[3] < bd:
			h = V[3]
			if V[l03] > h or V[l13] > h or V[u03] < h or V[u13] < h:
				bd = row_l[3]
				best = 3
			else:
				wl[3] = False
		if wl[4] and row_l[4] < bd:
			h = V[4]
			if V[l04] > h or V[l14] > h or V[u04] < h or V[u14] < h:
				bd = row_l[4]
				best = 4
			else:
				wl[4] = False
		if best < 0:
			break
		wl[best] = False
		for md in JMOV[cur][best]:
			move(ds[md])
		cur = best
		lj0 = L0[best]
		lj1 = L1[best]
		dl0 = LD0[best]
		dl1 = LD1[best]
		nl = NL[best]
		uj0 = U0[best]
		uj1 = U1[best]
		du0 = UD0[best]
		du1 = UD1[best]
		nu = NU[best]
		h = V[best]
		while True:
			if nl == 1:
				z0 = V[lj0]
				if z0 > h:
					swap(dl0)
					V[best] = z0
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
						V[best] = z0
						V[lj0] = h
						h = z0
						if lj0 < m:
							wl[lj0] = True
						continue
				elif z1 > h:
					swap(dl1)
					V[best] = z1
					V[lj1] = h
					h = z1
					if lj1 < m:
						wl[lj1] = True
					continue
			if nu == 1:
				v0 = V[uj0]
				if v0 < h:
					swap(du0)
					V[best] = v0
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
						V[best] = v0
						V[uj0] = h
						h = v0
						if uj0 < m:
							wl[uj0] = True
						continue
				elif v1 < h:
					swap(du1)
					V[best] = v1
					V[uj1] = h
					h = v1
					if uj1 < m:
						wl[uj1] = True
					continue
			break
	return gt

def b3_job16(i, d, a):
	n = get_world_size()
	dat = a[0][i]
	ops = dat[0]
	acells = dat[1]
	mids = dat[2]
	jcs = dat[3]
	wcells = dat[4]
	sync_c = dat[5]
	wd = a[1]
	R = a[2]
	can_wat = a[3]
	cl0 = a[4]
	e_cac = Entities.Cactus
	g_soil = Grounds.Soil
	i_wat = Items.Water
	i_ws = Items.Weird_Substance
	i_cac = Items.Cactus
	ds = DIRS
	w0 = num_items(i_ws)
	nops = len(ops)
	x0 = ops[0][1]
	y0 = ops[0][2]
	fj = None
	if len(jcs) > 0:
		m = jcs[0][2]
		LO_J = jcs[0][3]
		UP_J = jcs[0][4]
		JMOV = jcs[0][5]
		L0 = []
		L1 = []
		LD0 = []
		LD1 = []
		NL = []
		U0 = []
		U1 = []
		UD0 = []
		UD1 = []
		NU = []
		JLEN = []
		for k in range(m):
			lo = LO_J[k]
			up = UP_J[k]
			nl = len(lo)
			nu = len(up)
			NL.append(nl)
			L0.append(lo[0][1])
			LD0.append(ds[lo[0][0]])
			if nl > 1:
				L1.append(lo[1][1])
				LD1.append(ds[lo[1][0]])
			else:
				L1.append(lo[0][1])
				LD1.append(ds[lo[0][0]])
			NU.append(nu)
			U0.append(up[0][1])
			UD0.append(ds[up[0][0]])
			if nu > 1:
				U1.append(up[1][1])
				UD1.append(ds[up[1][0]])
			else:
				U1.append(up[0][1])
				UD1.append(ds[up[0][0]])
			rw = []
			rm = JMOV[k]
			for j in range(m):
				rw.append(len(rm[j]))
			JLEN.append(rw)
		fj = (L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN)
	if i in B3_JC_CFG:
		bc = jcs[0][0][B3_JC_CFG[i][8]]
		x0 = bc[0]
		y0 = bc[1]
	c_pre = 0
	for r in range(R):
		if r > 0 and i != 0:
			while num_items(i_cac) == c_pre:
				pass
		gt = 0.0
		is_r0 = r == 0
		did_jc = False
		if (cl0 or r > 0) and i in B3_JC_CFG:
			if is_r0:
				go_n(x0, y0, n)
			gt = b3_jc_plant_sort(B3_JC_CFG[i], jcs[0], fj, n, gt, can_wat, is_r0)
			did_jc = True
		elif (cl0 or r > 0) and i == 12:
			if is_r0:
				go_n(x0, y0, n)
			gt = b3_d12_run2(jcs[0], fj, mids[0], mids[1], n, gt, can_wat, is_r0)
			did_jc = True
		elif (cl0 or r > 0) and (i == 0 or i == 1):
			if is_r0:
				go_n(x0, y0, n)
			gt = b3_pk_se(1, gt, False, is_r0)
			op1 = ops[1]
			go_n(op1[1], op1[2], n)
			plant(e_cac)
			w = get_water()
			t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
			if t > gt:
				gt = t
			move(ds[ops[2][4][0]])
			plant(e_cac)
			v1 = measure()
			if v1 >= 5:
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
			m3 = mids[3]
			b3_fix_mid(m3[2], m3[3], m3[4], m3[5])
			op3 = ops[3]
			go_n(op3[1], op3[2], n)
			gt = b3_pk_se(op3[3], gt, can_wat, is_r0)
			m0 = mids[0]
			go_n(m0[0], m0[1], n)
			b3_fix_mid(2, False, False, False)
			m1 = mids[1]
			for md in m1[6]:
				move(ds[md])
			b3_fix_mid(m1[2], m1[3], m1[4], m1[5])
			m2 = mids[2]
			for md in m2[6]:
				move(ds[md])
			b3_fix_mid(3, False, False, False)
			did_jc = True
		elif (cl0 or r > 0) and (i == 2 or i == 4 or i == 6):
			if is_r0:
				go_n(x0, y0, n)
			m0 = mids[0]
			plant(e_cac)
			v1 = measure()
			if ops[0][0] == 1:
				if v1 >= 5:
					swap(North)
					plant(e_cac)
					swap(West)
				else:
					swap(West)
					plant(e_cac)
					swap(North)
				t = get_time() + 1.03
				if t > gt:
					gt = t
				gt = b3_pk_se(4, gt, can_wat, is_r0)
			else:
				if v1 >= 5:
					swap(East)
					plant(e_cac)
					swap(South)
				else:
					swap(South)
					plant(e_cac)
					swap(East)
				t = get_time() + 1.03
				if t > gt:
					gt = t
				gt = b3_pk_nw(4, gt, can_wat, is_r0)
			go_n(m0[0], m0[1], n)
			plant(e_cac)
			w = get_water()
			if can_wat and ((w < 0.25 and num_items(i_wat) >= 3) or (w < 0.55 and num_items(i_wat) >= 15)):
				use_item(i_wat)
				w = get_water()
			wc = w
			if r >= 2 and num_items(i_wat) >= 12:
				if wc > 0.45:
					wc = 0.45
			elif r >= 2:
				if wc > 0.25:
					wc = 0.25
			elif wc > 0.15:
				wc = 0.15
			t = get_time() + 1.0 / (1.0 + 3.8 * wc) + 0.03
			if t > gt:
				gt = t
			b3_fix_mid(3, False, False, False)
			if ops[0][0] == 1:
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(2, False, False, False)
				move(West)
				move(North)
				b3_fix_mid(3, False, False, False)
			else:
				move(East)
				move(South)
				b3_fix_mid(2, False, False, False)
				move(East)
				move(South)
				b3_fix_mid(2, False, False, False)
				move(East)
				move(South)
				b3_fix_mid(2, False, False, False)
				move(East)
				move(South)
				b3_fix_mid(3, False, False, False)
			did_jc = True
		elif (cl0 or r > 0):
			for oi in range(nops):
				op = ops[oi]
				oc = op[0]
				if oc == 0:
					if oi > 0 or is_r0:
						mv = op[3]
						if mv != None:
							for md in mv:
								move(ds[md])
						else:
							go_n(op[1], op[2], n)
					plant(e_cac)
					w = get_water()
					if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
						use_item(i_wat)
						w = get_water()
					elif oi == nops - 1 and can_wat and w < 0.25 and num_items(i_wat) >= 3:
						use_item(i_wat)
						w = get_water()
					t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
					if t > gt:
						gt = t
				else:
					if oi > 0 or is_r0:
						mv = op[4]
						if mv != None:
							for md in mv:
								move(ds[md])
						else:
							go_n(op[1], op[2], n)
					is_lw = oi == nops - 1
					if oc == 1:
						gt = b3_pk_se(op[3], gt, is_lw and can_wat, is_r0)
					else:
						gt = b3_pk_nw(op[3], gt, is_lw and can_wat, is_r0)
		else:
			t0_r0 = get_time()
			nac = len(acells)
			for ci in range(nac):
				c = acells[ci]
				go_n(c[0], c[1], n)
				e = get_entity_type()
				if e != e_cac:
					if e != None:
						harvest()
					if get_ground_type() != g_soil:
						till()
					plant(e_cac)
				w = get_water()
				if can_wat:
					st = num_items(i_wat)
					if i == 4 and ci < 3 and w < 0.72 and st >= 2:
						while w < 0.72 and st >= 2:
							use_item(i_wat)
							w = get_water()
							st -= 1
					elif ((i == 0 or i == 1) and ci >= 7 and w < 0.50 and st >= 2) or ((i == 2 or i == 4 or i == 6) and ci >= nac - 3 and w < 0.50 and st >= 2) or ((i == 3 or i == 5 or i == 8) and ci >= nac - 2 and w < 0.50 and st >= 2):
						while w < 0.50 and st >= 2:
							use_item(i_wat)
							w = get_water()
							st -= 1
					elif w < 0.12 and st >= 1:
						use_item(i_wat)
						w = get_water()
					elif w < 0.25 and st > 18:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
			if len(jcs) > 0 and not wd:
				while get_time() < t0_r0 + 0.85:
					pass
		if not did_jc and len(mids) > 0:
			m0 = mids[0]
			go_n(m0[0], m0[1], n)
			if (not is_r0) and (i == 3 or i == 5 or i == 7):
				b3_fix_mid(3, False, False, False)
				if ops[0][0] == 1:
					move(West)
					move(North)
					b3_fix_mid(2, False, False, False)
					move(West)
					move(North)
					b3_fix_mid(2, False, False, False)
					move(West)
					move(North)
					b3_fix_mid(2, False, False, False)
					move(West)
					move(North)
				else:
					move(East)
					move(South)
					b3_fix_mid(2, False, False, False)
					move(East)
					move(South)
					b3_fix_mid(2, False, False, False)
					move(East)
					move(South)
					b3_fix_mid(2, False, False, False)
					move(East)
					move(South)
				m = mids[4]
				b3_fix_mid(m[2], m[3], m[4], m[5])
			else:
				if (not is_r0) and m0[2] and m0[3] and m0[4] and m0[5]:
					b3_fix_mid(3, False, False, False)
				else:
					b3_fix_mid(m0[2], m0[3], m0[4], m0[5])
				lm = len(mids)
				for km in range(1, lm):
					m = mids[km]
					for md in m[6]:
						move(ds[md])
					if (not is_r0) and m[2] and m[3] and m[4] and m[5]:
						b3_fix_mid(3, False, False, False)
					else:
						b3_fix_mid(m[2], m[3], m[4], m[5])
		if not did_jc:
			if wd and len(jcs) > 0:
				while get_time() < t0_r0 + 0.85:
					pass
			for ch in jcs:
				b3_cj_sort(ch, n)
		if wd and is_r0:
			for c in wcells:
				go_n(c[0], c[1], n)
				if num_items(i_ws) >= 1 and get_entity_type() == e_cac:
					use_item(i_ws)
		if r < R - 1:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					pass
				w_drop = 2 * (d - 1)
				if wd and is_r0:
					w_drop += 47
				while num_items(i_ws) > w0 - w_drop:
					pass
				while not can_harvest():
					pass
				harvest()
				w0 = num_items(i_ws)
			else:
				if get_time() < gt - 0.03:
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
						go_n(sync_c[0], sync_c[1], n)
					use_item(i_ws)
					use_item(i_ws)
					go_n(x0, y0, n)
		else:
			while get_time() < gt:
				pass
	return 0



def cactus_round(weird, R):
	global B3_LT_12
	global B3_LT_16
	d = drones()
	n = get_world_size()
	if n == 12 and d == 4:
		pl12 = b3_get_plan12()
		cl0 = get_time() - B3_LT_12 < 1.0
		if not weird and num_unlocked(Unlocks.Mazes) == 1 and R == 1:
			if num_unlocked(Unlocks.Cactus) == 2 and num_items(Items.Pumpkin) >= 4 * B3_CELLS_12 * 4 and num_items(Items.Weird_Substance) >= 60:
				fan(b3_job12, 0, d, d, (pl12, (0, 2, 1, 0), cl0, True))
			else:
				fan(b3_job12, 0, d, d, (pl12, (0,), cl0, False))
			if get_entity_type() != Entities.Cactus:
				go_n(0, 0, n)
			harvest()
			B3_LT_12 = get_time()
			return
		if weird and num_unlocked(Unlocks.Mazes) == 2 and num_items(Items.Cactus) < 30000 and num_items(Items.Pumpkin) >= 3 * B3_CELLS_12 * 2 * lvl_mult(Unlocks.Cactus) and num_items(Items.Weird_Substance) >= 40:
			fan(b3_job12, 0, d, d, (pl12, (2, 1, 0), cl0, False))
			if get_entity_type() != Entities.Cactus:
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
		fan(b3_job12, 0, d, d, (pl12, wmodes, cl0, False))
		if get_entity_type() != Entities.Cactus:
			go_n(0, 0, n)
		harvest()
		B3_LT_12 = get_time()
		return
	if n == 16 and d == 16:
		pl16 = b3_get_plan16()
		can_wat = num_unlocked(Unlocks.Cactus) >= 3
		cl0 = num_unlocked(Unlocks.Cactus) >= 3 and (get_time() - B3_LT_16 < 2.0)
		fan(b3_job16, 0, d, d, (pl16, weird, R, can_wat, cl0))
		if get_entity_type() != Entities.Cactus:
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
POLY_FARM = True
WET_PK = True
WET_POLY = True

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
MZ_HOME = True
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
			y = x + DX[k] + DY[k] * n
			if not (y in own) and y in adj:
				own[y] = True
				q.append(y)


def mz_split(goal, per, cost, g0, park):
	# give the half of my cells under one tree edge to a new drone (it starts where I stand)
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
		# I emptied the maze: make the next one here once the others can be on their starts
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
	# what maze_round sets up, for a maze run by the drones of the power round before it
	global MZ_MD
	MZ_MD = 0
	stop = get_time() + MAZE_SECS
	n = get_world_size()
	d = min(max_drones(), n * n)
	st = mz_starts(n, d)
	park = MZ_PARKING and d >= MZ_PARK_MIN
	return (goal, stop, st, park)


def maze_round(s, goal):
	# s is ignored: the maze always covers the whole field. Keeps making mazes (each good for
	# 300 treasures) until goal gold, MAZE_SECS, or too little weird substance for another maze.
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
	# farthest first, so the walks overlap the spawns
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



# ---- dinosaur snake (dinosaurs.py, whole field) ------------------------------------------------

FREE_LIMIT = 30
M6_LIN_CAP = 14
M6_LIN_STEP = 32
M6_MAX_FALL = 0
M6_READY = False

PLAN = True
MARGIN = 1
ROOM = 1
SN = 0
SS = 0
SHORTCUT_LIMIT = 0
K2 = 86
HALVES = False
IDX = []
PX = []
PY = []
AHEAD = []
WAY = []
NEXT = []
NB = []
WALK = []
TO = []
occ = []
hist = []
vis = []
fills = [0]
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


NBLK = 0
RDIR = []
RPOS = []
NMODES = 40
JMAX = 1
SKIP = True
TB = None
DV = None
CH = None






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
		oth = ((1, 2, 3), (0, 2, 3), (0, 1, 3), (0, 1, 2))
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
	while pending > 0:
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
			if b != 0 and can_move(North):
				nc = c + n
				if not (nc in dp):
					if nc in si:
						pd[nc] = 0
						dp[nc] = nd + 1
						adj[c].append(0)
						adj[nc] = [bk[0]]
						found.append(nc)
						hit = True
						if si[nc] < me:
							tie = True
					elif cy < 0:
						ks2.append(0)
					else:
						ks.append(0)
			if b != 1 and can_move(East):
				nc = c + 1
				if not (nc in dp):
					if nc in si:
						pd[nc] = 1
						dp[nc] = nd + 1
						adj[c].append(1)
						adj[nc] = [bk[1]]
						found.append(nc)
						hit = True
						if si[nc] < me:
							tie = True
					elif cx < 0:
						ks2.append(1)
					else:
						ks.append(1)
			if b != 2 and can_move(South):
				nc = c - n
				if not (nc in dp):
					if nc in si:
						pd[nc] = 2
						dp[nc] = nd + 1
						adj[c].append(2)
						adj[nc] = [bk[2]]
						found.append(nc)
						hit = True
						if si[nc] < me:
							tie = True
					elif cy > 0:
						ks2.append(2)
					else:
						ks.append(2)
			if b != 3 and can_move(West):
				nc = c - 1
				if not (nc in dp):
					if nc in si:
						pd[nc] = 3
						dp[nc] = nd + 1
						adj[c].append(3)
						adj[nc] = [bk[3]]
						found.append(nc)
						hit = True
						if si[nc] < me:
							tie = True
					elif cx > 0:
						ks2.append(3)
					else:
						ks.append(3)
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
		else:
			kids.pop()
			k = stack.pop()
			move(rdirs[k])
			c -= dd[k]
			nd -= 1
			cx -= dx_v[k]
			cy -= dy_v[k]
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








BG_BLK = 3
SD1 = []
SW1 = []
ST1 = []
SD2 = []
SW2 = []
ST2 = []
ST0 = []
G2 = None
BGB = []
BGT = None
CX = [1, 1, -1, -1]
CY = [1, -1, -1, 1]


def dn_rows(j, d, a, b):
	# drone j of d: the neighbour tables the free phase needs, for its slice of the cells
	S = SS
	N = SN
	nb = []
	nb2 = []
	cor = []
	for i in range(j * S // d, (j + 1) * S // d):
		row = []
		r2 = []
		q = []
		px = PX[i]
		py = PY[i]
		for k in range(4):
			x = px + DX[k]
			y = py + DY[k]
			if x >= 0 and x < N and y >= 0 and y < N:
				c = IDX[x][y]
				row.append(c)
				r2.append(c)
			else:
				row.append(-1)
				r2.append(S)
			x = px + CX[k]
			y = py + CY[k]
			if x >= 0 and x < N and y >= 0 and y < N:
				q.append(IDX[x][y])
			else:
				q.append(S)
		nb.append(row)
		nb2.append(r2)
		cor.append(q)
	return [nb, nb2, cor]


def cyc_rep(arr):
	a = arr + arr
	a = a + a
	a = a + a
	a = a + a
	return a

def cyc_chunk(lo, hi):
	S = SS
	nb = NB
	drs = DIRS
	ah = []
	wy = []
	to = []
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
			if c >= 0:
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
		ah.append(ds)
		wy.append(ws)
		to.append(ts)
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
	return [ah, wy, to, nx, d1, w1, d2, w2]

def cyc_u1(arr, off, laps):
	base = []
	for i in range(256):
		base.append(i + arr[i] + off)
	out = []
	ap = out.append
	for lp in range(laps):
		b = lp * 256
		for v in base:
			ap(b + v)
	return out

def cyc_u_pair(a0, a1, off0, off1, laps):
	return [cyc_u1(a0, off0, laps), cyc_u1(a1, off1, laps)]

def cyc_u_tri(a0, a1, a2, off0, off1, off2, laps):
	return [cyc_u1(a0, off0, laps), cyc_u1(a1, off1, laps), cyc_u1(a2, off2, laps)]

def cyc_tables(a, b):
	if a == 1:
		z = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
		while len(z) < 2048:
			z = z + z
		return z
	S = SS
	half = S // 2
	hc = spawn_drone(cyc_chunk, half, S)
	c0 = cyc_chunk(0, half)
	if hc != None:
		c1 = wait_for(hc)
	else:
		c1 = cyc_chunk(half, S)
	ah = c0[0] + c1[0]
	wy = c0[1] + c1[1]
	to = c0[2] + c1[2]
	nx = c0[3] + c1[3]
	d1 = c0[4] + c1[4]
	w1 = c0[5] + c1[5]
	d2 = c0[6] + c1[6]
	w2 = c0[7] + c1[7]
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
	swm = M6_SW2_MAX
	laps = 16
	h1 = spawn_drone(cyc_u_tri, d2, swm, d1, -256, -256, -256, laps)
	h2 = spawn_drone(cyc_u_pair, d2, d1, 0, 0, laps)
	h3 = spawn_drone(cyc_u_pair, g, swm, 0, 0, laps)
	nx_e = cyc_rep(nx)
	w2_e = cyc_rep(w2)
	w1_e = cyc_rep(w1)
	nx_m = [nx[255]] + nx_e
	if h1 != None:
		r1 = wait_for(h1)
	else:
		r1 = cyc_u_tri(d2, swm, d1, -256, -256, -256, laps)
	if h2 != None:
		r2 = wait_for(h2)
	else:
		r2 = cyc_u_pair(d2, d1, 0, 0, laps)
	if h3 != None:
		r3 = wait_for(h3)
	else:
		r3 = cyc_u_pair(g, swm, 0, 0, laps)
	return [ah, wy, to, nx_e, r1[2], w1_e, r2[1], r1[0], w2_e, r2[0], r1[1], r3[0], r3[1], nx_m, nx]


def get_tables():
	global BGT
	global AHEAD
	global WAY
	global TO
	global NEXT
	global WALK
	global SD1
	global SW1
	global ST1
	global SD2
	global SW2
	global ST2
	global ST0
	global G2
	if BGT != None:
		r = wait_for(BGT)
		BGT = None
		AHEAD = r[0]
		WAY = r[1]
		TO = r[2]
		NEXT = r[3]
		SD1 = r[4]
		SW1 = r[5]
		ST1 = r[6]
		SD2 = r[7]
		SW2 = r[8]
		ST2 = r[9]
		ST0 = r[10]
		G2 = r[11]
		global SW2U_E
		global NXM_E
		global NEXT0
		SW2U_E = r[12]
		NXM_E = r[13]
		NEXT0 = r[14]
		global HB
		HB = wait_for(BGH)
		if HALVES:
			WALK = []
			for i in range(2 * SS):
				WALK.append(NEXT[i % SS])


DINO_BG = [False]



M6_BLK_BG = None
M6_RDIR_BY = None
M6_RPOS = None
M6_CDIR = None
M6_CPOS = None
M6_ABT = None
M6_ACXT = None
M6_ACYT = None
M6_LA0T = None
M6_CLA4T = None
M6_CLA8T = None
M6_BM0T = None
M6_IA0T = None
M6_LAT1 = None
M6_LAT2 = None

def m6_path_to_dirs(arr):
	nn = len(arr)
	bt = []
	b = 8
	while b < nn:
		bt.append(arr[b:])
		b += 8
	bt.append(NOM)
	return bt

def m6_mk_4x8(j, m):
	H = 4 * (j + 1)
	nc = 8 * H
	z = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
	while len(z) * 2 <= nc:
		z = z + z
	pos = z + []
	while len(pos) < nc:
		pos = pos + [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
	dl = []
	dr = []
	al = dl.append
	ar = dr.append
	if j == 0:
		x = 0
		y = 0
		idx = 0
		for ch in M6_J0S[m]:
			idx += 1
			if ch == "E":
				x += 1
				al(West)
				ar(East)
			elif ch == "W":
				x -= 1
				al(East)
				ar(West)
			elif ch == "N":
				y += 1
				al(North)
				ar(South)
			else:
				y -= 1
				al(South)
				ar(North)
			pos[x * 4 + y] = idx
		return [dl, dr, pos]
	r0 = 4 * j
	idx = 0
	if m < 6:
		a = m + 1
		for y in range(1, r0 + 1):
			idx += 1
			al(North)
			ar(South)
			pos[y] = idx
		for x in range(1, a + 1):
			idx += 1
			al(West)
			ar(East)
			pos[x * H + r0] = idx
		for ri in range(r0):
			y = r0 - 1 - ri
			idx += 1
			al(South)
			ar(North)
			if ri % 2 == 0:
				pos[a * H + y] = idx
				for x in range(a - 1, 0, -1):
					idx += 1
					al(East)
					ar(West)
					pos[x * H + y] = idx
			else:
				pos[H + y] = idx
				for x in range(2, a + 1):
					idx += 1
					al(West)
					ar(East)
					pos[x * H + y] = idx
		idx += 1
		al(West)
		ar(East)
		pos[(a + 1) * H] = idx
		for x in range(a + 2, 8):
			idx += 1
			al(West)
			ar(East)
			pos[x * H] = idx
		for ri in range(1, r0):
			idx += 1
			al(North)
			ar(South)
			if ri % 2 == 1:
				pos[7 * H + ri] = idx
				for x in range(6, a, -1):
					idx += 1
					al(East)
					ar(West)
					pos[x * H + ri] = idx
			else:
				pos[(a + 1) * H + ri] = idx
				for x in range(a + 2, 8):
					idx += 1
					al(West)
					ar(East)
					pos[x * H + ri] = idx
		idx += 1
		al(North)
		ar(South)
		pos[(a + 1) * H + r0] = idx
		for x in range(a + 2, 8):
			idx += 1
			al(West)
			ar(East)
			pos[x * H + r0] = idx
		idx += 1
		al(North)
		ar(South)
		pos[7 * H + r0 + 1] = idx
		for x in range(6, -1, -1):
			idx += 1
			al(East)
			ar(West)
			pos[x * H + r0 + 1] = idx
		idx += 1
		al(North)
		ar(South)
		pos[r0 + 2] = idx
		for x in range(1, 8):
			idx += 1
			al(West)
			ar(East)
			pos[x * H + r0 + 2] = idx
		idx += 1
		al(North)
		ar(South)
		pos[7 * H + r0 + 3] = idx
		for x in range(6, -1, -1):
			idx += 1
			al(East)
			ar(West)
			pos[x * H + r0 + 3] = idx
		return [dl, dr, pos]
	if m < 12:
		a = m - 5
		for y in range(1, r0 + 3):
			idx += 1
			al(North)
			ar(South)
			pos[y] = idx
		for x in range(1, a + 1):
			idx += 1
			al(West)
			ar(East)
			pos[x * H + r0 + 2] = idx
		idx += 1
		al(South)
		ar(North)
		pos[a * H + r0 + 1] = idx
		for x in range(a - 1, 0, -1):
			idx += 1
			al(East)
			ar(West)
			pos[x * H + r0 + 1] = idx
		idx += 1
		al(South)
		ar(North)
		pos[H + r0] = idx
		for x in range(2, a + 1):
			idx += 1
			al(West)
			ar(East)
			pos[x * H + r0] = idx
		for ri in range(r0):
			y = r0 - 1 - ri
			idx += 1
			al(South)
			ar(North)
			if ri % 2 == 0:
				pos[a * H + y] = idx
				for x in range(a - 1, 0, -1):
					idx += 1
					al(East)
					ar(West)
					pos[x * H + y] = idx
			else:
				pos[H + y] = idx
				for x in range(2, a + 1):
					idx += 1
					al(West)
					ar(East)
					pos[x * H + y] = idx
		idx += 1
		al(West)
		ar(East)
		pos[(a + 1) * H] = idx
		for x in range(a + 2, 8):
			idx += 1
			al(West)
			ar(East)
			pos[x * H] = idx
		for ri in range(1, r0 + 3):
			idx += 1
			al(North)
			ar(South)
			if ri % 2 == 1:
				pos[7 * H + ri] = idx
				for x in range(6, a, -1):
					idx += 1
					al(East)
					ar(West)
					pos[x * H + ri] = idx
			else:
				pos[(a + 1) * H + ri] = idx
				for x in range(a + 2, 8):
					idx += 1
					al(West)
					ar(East)
					pos[x * H + ri] = idx
		idx += 1
		al(North)
		ar(South)
		pos[7 * H + r0 + 3] = idx
		for x in range(6, -1, -1):
			idx += 1
			al(East)
			ar(West)
			pos[x * H + r0 + 3] = idx
		return [dl, dr, pos]
	for x in range(1, 8):
		idx += 1
		al(West)
		ar(East)
		pos[x * H] = idx
	for y in range(1, H):
		idx += 1
		al(North)
		ar(South)
		pos[7 * H + y] = idx
	for x in range(6, 0, -1):
		idx += 1
		al(East)
		ar(West)
		pos[x * H + H - 1] = idx
	for ri in range(H - 2):
		y = H - 2 - ri
		idx += 1
		al(South)
		ar(North)
		if ri % 2 == 0:
			pos[H + y] = idx
			for x in range(2, 7):
				idx += 1
				al(West)
				ar(East)
				pos[x * H + y] = idx
		else:
			pos[6 * H + y] = idx
			for x in range(5, 0, -1):
				idx += 1
				al(East)
				ar(West)
				pos[x * H + y] = idx
	idx += 1
	al(East)
	ar(West)
	pos[1] = idx
	for y in range(2, H):
		idx += 1
		al(North)
		ar(South)
		pos[y] = idx
	return [dl, dr, pos]

def m6_mk_cross(ctype, m):
	H = 4
	if ctype > 0:
		H = 8
	z = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
	z = z + z
	z = z + z
	if H == 8:
		z = z + z
	pos = z + []
	ds = []
	dsr = []
	a1 = ds.append
	a2 = dsr.append
	idx = 0
	if ctype == 0:
		a = 8 + m
		pos[28] = 0
		idx = 1
		a1(North)
		a2(South)
		pos[29] = 1
		for x in range(8, a + 1):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 4 + 1] = idx
		idx += 1
		a1(North)
		a2(South)
		pos[a * 4 + 2] = idx
		for x in range(a - 1, 0, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 4 + 2] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[5] = idx
		for x in range(2, 7):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 4 + 1] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[24] = idx
		for x in range(5, -1, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 4] = idx
		for y in range(1, 4):
			idx += 1
			a1(North)
			a2(South)
			pos[y] = idx
		for x in range(1, 16):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 4 + 3] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[62] = idx
		for x in range(14, a, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 4 + 2] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[(a + 1) * 4 + 1] = idx
		for x in range(a + 2, 16):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 4 + 1] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[60] = idx
		for x in range(14, 7, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 4] = idx
		return [ds, dsr, pos]
	if ctype == 1:
		a = 8 + m
		pos[56] = 0
		for y in range(1, 6):
			idx += 1
			a1(North)
			a2(South)
			pos[56 + y] = idx
		for x in range(8, a + 1):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 8 + 5] = idx
		idx += 1
		a1(North)
		a2(South)
		pos[a * 8 + 6] = idx
		for x in range(a - 1, 0, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 8 + 6] = idx
		ri = 1
		for y in range(5, 0, -1):
			idx += 1
			a1(South)
			a2(North)
			if ri % 2 == 1:
				pos[8 + y] = idx
				for x in range(2, 7):
					idx += 1
					a1(East)
					a2(West)
					pos[x * 8 + y] = idx
			else:
				pos[48 + y] = idx
				for x in range(5, 0, -1):
					idx += 1
					a1(West)
					a2(East)
					pos[x * 8 + y] = idx
			ri += 1
		idx += 1
		a1(South)
		a2(North)
		pos[48] = idx
		for x in range(5, -1, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 8] = idx
		for y in range(1, 8):
			idx += 1
			a1(North)
			a2(South)
			pos[y] = idx
		for x in range(1, 16):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 8 + 7] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[126] = idx
		for x in range(14, a, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 8 + 6] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[(a + 1) * 8 + 5] = idx
		for x in range(a + 2, 16):
			idx += 1
			a1(East)
			a2(West)
			pos[x * 8 + 5] = idx
		idx += 1
		a1(South)
		a2(North)
		pos[124] = idx
		for x in range(14, 7, -1):
			idx += 1
			a1(West)
			a2(East)
			pos[x * 8 + 4] = idx
		return [ds, dsr, pos]
	a = 9 + m
	pos[60] = 0
	idx = 1
	a1(North)
	a2(South)
	pos[61] = 1
	idx = 2
	a1(East)
	a2(West)
	pos[69] = 2
	for y in range(4, 0, -1):
		idx += 1
		a1(South)
		a2(North)
		pos[64 + y] = idx
	for x in range(9, a + 1):
		idx += 1
		a1(East)
		a2(West)
		pos[x * 8 + 1] = idx
	ri = 0
	for y in range(2, 7):
		idx += 1
		a1(North)
		a2(South)
		if ri % 2 == 0:
			pos[a * 8 + y] = idx
			for x in range(a - 1, 8, -1):
				idx += 1
				a1(West)
				a2(East)
				pos[x * 8 + y] = idx
		else:
			pos[72 + y] = idx
			for x in range(10, a + 1):
				idx += 1
				a1(East)
				a2(West)
				pos[x * 8 + y] = idx
		ri += 1
	idx += 1
	a1(West)
	a2(East)
	pos[70] = idx
	for x in range(7, 0, -1):
		idx += 1
		a1(West)
		a2(East)
		pos[x * 8 + 6] = idx
	idx += 1
	a1(South)
	a2(North)
	pos[13] = idx
	for x in range(2, 7):
		idx += 1
		a1(East)
		a2(West)
		pos[x * 8 + 5] = idx
	idx += 1
	a1(South)
	a2(North)
	pos[52] = idx
	for x in range(5, -1, -1):
		idx += 1
		a1(West)
		a2(East)
		pos[x * 8 + 4] = idx
	for y in range(5, 8):
		idx += 1
		a1(North)
		a2(South)
		pos[y] = idx
	for x in range(1, 16):
		idx += 1
		a1(East)
		a2(West)
		pos[x * 8 + 7] = idx
	ri = 0
	for y in range(6, 0, -1):
		idx += 1
		a1(South)
		a2(North)
		if ri % 2 == 0:
			pos[120 + y] = idx
			for x in range(14, a, -1):
				idx += 1
				a1(West)
				a2(East)
				pos[x * 8 + y] = idx
		else:
			pos[(a + 1) * 8 + y] = idx
			for x in range(a + 2, 16):
				idx += 1
				a1(East)
				a2(West)
				pos[x * 8 + y] = idx
		ri += 1
	idx += 1
	a1(South)
	a2(North)
	pos[120] = idx
	for x in range(14, 7, -1):
		idx += 1
		a1(West)
		a2(East)
		pos[x * 8] = idx
	return [ds, dsr, pos]

def m6_blk_worker(tasks):
	out = []
	for tk in tasks:
		if tk[0] == 0:
			j = tk[1]
			m = tk[2]
			r = m6_mk_4x8(j, m)
			dl = r[0]
			dr = r[1]
			ln = dl + [North]
			le = dl + [East]
			rs = dr + [South]
			rw = dr + [West]
			out.append([0, j, m, ln, le, rs, rw, r[2], m6_path_to_dirs(ln), m6_path_to_dirs(le), m6_path_to_dirs(rs), m6_path_to_dirs(rw)])
		else:
			ct = tk[1]
			m = tk[2]
			r = m6_mk_cross(ct, m)
			c0 = r[0] + [South]
			c1 = r[1] + [North]
			out.append([1, ct, m, c0, c1, r[2], m6_path_to_dirs(c0), m6_path_to_dirs(c1)])
	return out


def m6_blk_setup():
	tasks = []
	nm0 = len(M6_J0S)
	for m in range(nm0):
		tasks.append([0, 0, m])
	for j in range(1, 3):
		for m in range(13):
			tasks.append([0, j, m])
	for m in range(7):
		tasks.append([1, 0, m])
	for m in range(7):
		tasks.append([1, 1, m])
	for m in range(6):
		tasks.append([1, 2, m])
	nw = 7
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
		rs.append(m6_blk_worker(iq))
	for h in hs:
		rs.append(wait_for(h))
	rdir_ln = [[], [], []]
	rdir_le = [[], [], []]
	rdir_rs = [[], [], []]
	rdir_rw = [[], [], []]
	rpos = [[], [], []]
	rsuf_ln = [[], [], []]
	rsuf_le = [[], [], []]
	rsuf_rs = [[], [], []]
	rsuf_rw = [[], [], []]
	for _m in range(nm0):
		rdir_ln[0].append(0)
		rdir_le[0].append(0)
		rdir_rs[0].append(0)
		rdir_rw[0].append(0)
		rpos[0].append(0)
		rsuf_ln[0].append(0)
		rsuf_le[0].append(0)
		rsuf_rs[0].append(0)
		rsuf_rw[0].append(0)
	for j in range(1, 3):
		for _m in range(13):
			rdir_ln[j].append(0)
			rdir_le[j].append(0)
			rdir_rs[j].append(0)
			rdir_rw[j].append(0)
			rpos[j].append(0)
			rsuf_ln[j].append(0)
			rsuf_le[j].append(0)
			rsuf_rs[j].append(0)
			rsuf_rw[j].append(0)
	cdir = [[], [], [], [], [], []]
	cpos = [[], [], []]
	csuf = [[], [], [], [], [], []]
	for ct in range(3):
		nc = 7
		if ct == 2:
			nc = 6
		for _m in range(nc):
			cdir[2 * ct].append(0)
			cdir[2 * ct + 1].append(0)
			cpos[ct].append(0)
			csuf[2 * ct].append(0)
			csuf[2 * ct + 1].append(0)
	for r in rs:
		for e in r:
			if e[0] == 0:
				j1 = e[1]
				m1 = e[2]
				rdir_ln[j1][m1] = e[3]
				rdir_le[j1][m1] = e[4]
				rdir_rs[j1][m1] = e[5]
				rdir_rw[j1][m1] = e[6]
				rpos[j1][m1] = e[7]
				rsuf_ln[j1][m1] = e[8]
				rsuf_le[j1][m1] = e[9]
				rsuf_rs[j1][m1] = e[10]
				rsuf_rw[j1][m1] = e[11]
			else:
				ct = e[1]
				m1 = e[2]
				cdir[2 * ct][m1] = e[3]
				cdir[2 * ct + 1][m1] = e[4]
				cpos[ct][m1] = e[5]
				csuf[2 * ct][m1] = e[6]
				csuf[2 * ct + 1][m1] = e[7]
	abt = []
	acxt = []
	acyt = []
	la0t = []
	for x in range(16):
		r_ab = []
		r_cx = []
		r_cy = []
		r_la = []
		for y in range(16):
			if x < 8:
				ab = y // 4
				cx = 7 - x
				cy = y - 4 * ab
			else:
				sb = y // 4
				ab = 7 - sb
				cx = x - 8
				cy = 4 * sb + 3 - y
			r_ab.append(ab)
			r_cx.append(cx)
			r_cy.append(cy)
			r_la.append(cx * 4 + cy)
		abt.append(r_ab)
		acxt.append(r_cx)
		acyt.append(r_cy)
		la0t.append(r_la)
	rdir_by = []
	rsuf_by = []
	for sg in range(8):
		row = []
		srow = []
		for p in range(3):
			if sg < 4:
				if sg + p == 3:
					row.append(rdir_le[p])
					srow.append(rsuf_le[p])
				else:
					row.append(rdir_ln[p])
					srow.append(rsuf_ln[p])
			else:
				if sg + p == 7:
					row.append(rdir_rw[p])
					srow.append(rsuf_rw[p])
				else:
					row.append(rdir_rs[p])
					srow.append(rsuf_rs[p])
		rdir_by.append(row)
		rsuf_by.append(srow)
	m6s = []
	for _i in range(256):
		if PX[_i] < 8:
			m6s.append(PY[_i] // 4)
		else:
			m6s.append(7 - PY[_i] // 4)
	rdir0 = (rdir_by[0][0], rdir_by[1][0], rdir_by[2][0], rdir_by[3][0], rdir_by[4][0], rdir_by[5][0], rdir_by[6][0], rdir_by[7][0])
	base_d = (rdir0[0][0], rdir0[1][0], rdir0[2][0], rdir0[3][0], rdir0[4][0], rdir0[5][0], rdir0[6][0], rdir0[7][0])
	cla4t = []
	cla8t = []
	for x in range(16):
		r4 = []
		r8 = []
		for y in range(16):
			if y >= 8:
				r4.append(x * 4 + (y - 12))
				r8.append(x * 8 + (y - 8))
			else:
				r4.append((15 - x) * 4 + (3 - y))
				r8.append((15 - x) * 8 + (7 - y))
		cla4t.append(r4)
		cla8t.append(r8)
	bm0t = []
	ia0t = []
	lat1 = []
	lat2 = []
	bm0_l = M6_BEST_M[0]
	rp0_l = rpos[0]
	for x in range(16):
		rb = []
		ri = []
		r1 = []
		r2 = []
		for y in range(16):
			l0 = la0t[x][y]
			bm = bm0_l[l0]
			rb.append(bm)
			ri.append(rp0_l[bm][l0])
			cx = acxt[x][y]
			cy = acyt[x][y]
			r1.append(cx * 8 + (4 + cy))
			r2.append(cx * 12 + (8 + cy))
		bm0t.append(rb)
		ia0t.append(ri)
		lat1.append(r1)
		lat2.append(r2)
	rsuf0 = (rsuf_by[0][0], rsuf_by[1][0], rsuf_by[2][0], rsuf_by[3][0], rsuf_by[4][0], rsuf_by[5][0], rsuf_by[6][0], rsuf_by[7][0])
	base_s = (rsuf0[0][0], rsuf0[1][0], rsuf0[2][0], rsuf0[3][0], rsuf0[4][0], rsuf0[5][0], rsuf0[6][0], rsuf0[7][0])
	bte = [0]
	bti = [0]
	for _q in range(1, 96):
		g_q = (_q - 1) // 8
		bte.append((g_q + 1) * 8)
		bti.append(g_q)
	return [rdir_by, rpos, cdir, cpos, abt, acxt, acyt, la0t, m6s, rdir0, base_d, cla4t, cla8t, bm0t, ia0t, lat1, lat2, rsuf_by, csuf, rsuf0, base_s, bte, bti]

def m6_get_4x8():
	global M6_BLK_BG
	global M6_RDIR_BY
	global M6_RPOS
	global M6_CDIR
	global M6_CPOS
	global M6_ABT
	global M6_ACXT
	global M6_ACYT
	global M6_LA0T
	global M6_SEG
	global M6_RDIR0
	global M6_BASE_D
	global M6_CLA4T
	global M6_CLA8T
	global M6_BM0T
	global M6_IA0T
	global M6_LAT1
	global M6_LAT2
	if M6_BLK_BG != None:
		r = wait_for(M6_BLK_BG)
		M6_BLK_BG = None
		M6_RDIR_BY = r[0]
		M6_RPOS = r[1]
		M6_CDIR = r[2]
		M6_CPOS = r[3]
		M6_ABT = r[4]
		M6_ACXT = r[5]
		M6_ACYT = r[6]
		M6_LA0T = r[7]
		M6_SEG = r[8]
		M6_RDIR0 = r[9]
		M6_BASE_D = r[10]
		M6_CLA4T = r[11]
		M6_CLA8T = r[12]
		M6_BM0T = r[13]
		M6_IA0T = r[14]
		M6_LAT1 = r[15]
		M6_LAT2 = r[16]
		global M6_RSUF_BY
		global M6_CSUF
		global M6_RSUF0
		global M6_BASE_S
		global M6_BTE
		global M6_BTI
		M6_RSUF_BY = r[17]
		M6_CSUF = r[18]
		M6_RSUF0 = r[19]
		M6_BASE_S = r[20]
		M6_BTE = r[21]
		M6_BTI = r[22]

def dino_bg():
	# the tables the snake needs only later (lining up on the cycle, the block routes), each built
	# on a drone of its own while the first snake runs
	global BGT
	global BGB
	DINO_BG[0] = True
	BGT = spawn_drone(cyc_tables, 0, 0)
	global BGH
	BGH = spawn_drone(cyc_tables, 1, 0)
	if not HALVES:
		global M6_BLK_BG
		M6_BLK_BG = spawn_drone(m6_blk_setup)


def dino_setup():
	global M6_READY
	global M6_SW2_MAX
	global M6_BEST_M
	global M6_DVS
	global M6_TBS
	global M6_DVC
	global M6_TBC
	global M6_CBEST
	global M6_PAIR
	global M6_MOD8
	global M6_J0S
	global M6_PAIR2
	if not M6_READY:
		M6_READY = True
		M6_SW2_MAX = (256,256,256,256,256,256,256,256,231,230,229,228,227,226,225,241,223,247,246,245,244,243,242,256,199,198,197,196,195,194,193,241,191,247,246,245,244,243,242,256,167,166,165,164,163,162,161,241,159,247,246,245,244,243,242,256,135,134,133,132,131,130,129,241,127,247,246,245,244,243,242,256,103,102,101,100,99,98,97,241,95,247,246,245,244,243,242,256,71,70,69,68,67,66,65,241,63,247,246,245,244,243,242,256,39,38,37,36,35,34,33,241,31,247,246,245,244,243,242,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,256,231,230,229,228,227,226,225,241,223,247,246,245,244,243,242,256,199,198,197,196,195,194,193,241,191,247,246,245,244,243,242,256,167,166,165,164,163,162,161,241,159,247,246,245,244,243,242,256,135,134,133,132,131,130,129,241,127,247,246,245,244,243,242,256,103,102,101,100,99,98,97,241,95,247,246,245,244,243,242,256,71,70,69,68,67,66,65,241,63,247,246,245,244,243,242,256,39,38,37,36,35,34,33,241,31,247,246,245,244,243,242,256,256,256,256,256,256,256,256,256)
		M6_BEST_M = ((0,2,2,0,0,9,2,1,0,12,2,1,0,23,2,1,0,3,2,1,0,7,2,1,0,0,2,1,0,0,1,1),(0,0,0,0,0,6,6,0,12,0,0,0,0,6,6,12,12,1,1,1,1,7,7,12,12,2,2,2,2,8,8,12,12,3,3,3,3,9,9,12,12,0,4,4,4,10,10,12,12,0,5,5,5,11,11,12,12,12,12,12,12,12,12,12),(0,0,0,0,0,0,0,0,0,6,6,0,12,0,0,0,0,0,0,0,0,6,6,12,12,1,1,1,1,1,1,1,1,7,7,12,12,0,2,2,2,2,2,2,2,8,8,12,12,0,0,3,3,3,3,3,3,9,9,12,12,0,0,4,4,4,4,4,4,10,10,12,12,0,0,0,5,5,5,5,5,11,11,12,12,12,12,12,12,12,12,12,12,12,12,12))
		M6_DVS = (((0,1,2,3,4,5,6,6,6,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,8,9,10,11,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,13,13,14,15,16,17,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,18,18,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,8,9,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,13,13,14,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,18,18,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,19,19,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,19,19,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,20,20,20,21,21,21,21,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,13,13,14,15,16,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,22,22,22,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,8,9,10,11,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,20,20,20,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,8,9,10,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,13,13,14,15,16,17,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,13,13,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,8,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,13,13,14,15,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,12,20,20,20,21,21,21,21,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,4,5,6,6,6,7,7,7,22,22,22,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,23,23,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,2,3,23,23,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1)),((0,1,1,1,1,2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,2,3,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,2,3,4,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,2,3,4,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,2,3,4,5,6,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,2,3,4,5,6,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,7,7,7,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,7,7,7,8,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,7,7,7,8,9,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,7,7,7,8,9,10,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,7,7,7,8,9,10,11,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,7,7,7,8,9,10,11,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1)),((0,1,1,1,1,1,1,1,1,2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,2,3,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,2,3,4,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,2,3,4,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,2,3,4,5,6,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,2,3,4,5,6,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,7,7,7,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,7,7,7,8,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,7,7,7,8,9,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,7,7,7,8,9,10,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,7,7,7,8,9,10,11,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,1,1,1,1,1,1,1,1,7,7,7,8,9,10,11,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1)))
		M6_TBS = (((0,2,2,0,0,9,2,1,0,12,2,1,0,23,2,1,0,3,2,1,0,7,2,1,0,0,2,1,0,0,1,1),(0,20,20,0,0,20,20,1,0,12,20,1,0,23,6,1,0,3,6,1,0,7,6,1,0,0,7,1,0,0,1,1),(0,12,12,0,0,12,12,1,0,12,24,1,0,23,6,1,0,3,6,1,0,7,6,1,0,0,7,1,0,0,1,1),(0,23,23,0,0,23,23,1,0,23,24,1,0,23,6,1,0,3,6,1,0,7,6,1,0,0,7,1,0,0,1,1),(0,3,3,0,0,3,3,1,0,3,3,1,0,3,6,1,0,3,6,1,0,7,6,1,0,0,7,1,0,0,1,1),(0,8,8,0,0,8,8,1,0,8,8,1,0,8,8,1,0,7,7,1,0,7,7,1,0,0,7,1,0,0,1,1),(0,0,0,0,0,0,0,1,0,0,13,1,0,0,15,1,0,0,4,1,0,0,18,1,0,0,11,1,0,0,1,1),(1,11,11,1,1,11,1,1,1,11,13,1,1,11,15,1,1,11,4,1,1,11,18,1,1,11,11,1,1,1,1,1),(1,18,18,1,1,18,1,1,1,18,13,1,1,18,15,1,1,18,4,1,1,18,18,1,1,18,18,1,1,1,1,1),(1,4,4,1,1,4,1,1,1,4,13,1,1,4,15,1,1,4,4,1,1,4,4,1,1,4,4,1,1,1,1,1),(1,15,15,1,1,15,1,1,1,15,13,1,1,15,15,1,1,15,15,1,1,15,15,1,1,15,15,1,1,1,1,1),(1,13,13,1,1,13,1,1,1,13,13,1,1,13,13,1,1,13,13,1,1,13,13,1,1,13,13,1,1,1,1,1),(2,2,2,2,9,9,2,9,9,5,2,9,14,9,2,9,14,10,2,9,14,16,2,9,14,2,2,9,14,14,9,9),(2,2,2,2,17,17,2,2,17,5,2,2,17,19,2,2,17,10,2,2,17,16,2,2,17,2,2,2,17,17,2,2),(2,2,2,2,5,5,2,2,5,5,2,2,5,19,2,2,5,10,2,2,5,16,2,2,5,2,2,2,5,5,2,2),(2,2,2,2,19,19,2,2,19,19,2,2,19,19,2,2,19,10,2,2,19,16,2,2,19,2,2,2,19,19,2,2),(2,2,2,2,10,10,2,2,10,10,2,2,10,10,2,2,10,10,2,2,10,16,2,2,10,2,2,2,10,10,2,2),(2,2,2,2,16,16,2,2,16,16,2,2,16,16,2,2,16,16,2,2,16,16,2,2,16,2,2,2,16,16,2,2),(3,3,3,3,3,3,3,6,3,3,3,6,3,3,6,6,3,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6),(7,8,8,7,7,8,8,7,7,8,8,7,7,8,8,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7),(9,9,9,9,9,9,9,9,9,9,14,9,14,9,14,9,14,9,21,9,14,9,21,9,14,14,9,9,14,14,9,9),(9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,21,9,21,9,21,9,21,21,9,9,21,21,9,9),(11,11,11,11,11,11,11,11,11,11,11,22,11,11,22,22,11,11,22,22,11,11,22,22,11,11,11,11,11,11,11,11),(23,23,23,23,23,23,23,24,23,23,24,24,23,23,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24,24)),((0,0,0,0,0,6,6,0,12,0,0,0,0,6,6,12,12,1,1,1,1,7,7,12,12,2,2,2,2,8,8,12,12,3,3,3,3,9,9,12,12,0,4,4,4,10,10,12,12,0,5,5,5,11,11,12,12,12,12,12,12,12,12,12),(0,0,0,0,0,6,6,0,0,0,0,0,0,6,6,0,0,1,1,1,1,7,7,0,0,2,2,2,2,8,8,0,0,3,3,3,3,9,9,0,0,0,4,4,4,10,10,0,0,0,5,5,5,11,11,0,0,0,0,0,0,0,0,0),(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,0,0,0,0,2,2,2,2,0,0,0,0,3,3,3,3,0,0,0,0,0,4,4,4,0,0,0,0,0,5,5,5,0,0,0,0,0,0,0,0,0,0,0),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,1,1,1,1,3,3,3,3,1,1,1,1,4,4,4,4,1,1,1,1,1,5,5,5,1,1,1,1,1,1,1,1,1,1,1),(2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,2,2,2,2,4,4,4,4,2,2,2,2,5,5,5,5,2,2,2,2,2,2,2,2,2,2,2),(3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,4,4,3,3,3,3,5,5,5,5,3,3,3,3,3,3,3,3,3,3,3),(4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,5,5,4,4,4,4,4,4,4,4,4,4,4),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,7,7,7,7,7,7,6,6,8,8,8,8,8,8,6,6,6,9,9,9,9,9,6,6,6,6,10,10,10,10,6,6,6,6,11,11,11,11,6,6,6,6,6,6,6,6,6),(7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8,8,8,8,8,8,7,7,9,9,9,9,9,9,7,7,7,10,10,10,10,10,7,7,7,7,11,11,11,11,7,7,7,7,7,7,7,7,7),(8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,9,9,9,9,9,9,8,8,10,10,10,10,10,10,8,8,8,11,11,11,11,11,8,8,8,8,8,8,8,8,8),(9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,10,10,10,10,10,10,9,9,11,11,11,11,11,11,9,9,9,9,9,9,9,9,9),(10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,11,11,11,11,11,11,10,10,10,10,10,10,10,10,10)),((0,0,0,0,0,0,0,0,0,6,6,0,12,0,0,0,0,0,0,0,0,6,6,12,12,1,1,1,1,1,1,1,1,7,7,12,12,0,2,2,2,2,2,2,2,8,8,12,12,0,0,3,3,3,3,3,3,9,9,12,12,0,0,4,4,4,4,4,4,10,10,12,12,0,0,0,5,5,5,5,5,11,11,12,12,12,12,12,12,12,12,12,12,12,12,12),(0,0,0,0,0,0,0,0,0,6,6,0,0,0,0,0,0,0,0,0,0,6,6,0,0,1,1,1,1,1,1,1,1,7,7,0,0,0,2,2,2,2,2,2,2,8,8,0,0,0,0,3,3,3,3,3,3,9,9,0,0,0,0,4,4,4,4,4,4,10,10,0,0,0,0,0,5,5,5,5,5,11,11,0,0,0,0,0,0,0,0,0,0,0,0,0),(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0,2,2,2,2,2,2,2,0,0,0,0,0,0,3,3,3,3,3,3,0,0,0,0,0,0,4,4,4,4,4,4,0,0,0,0,0,0,0,5,5,5,5,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,1,1,1,1,1,3,3,3,3,3,3,3,1,1,1,1,1,1,4,4,4,4,4,4,1,1,1,1,1,1,5,5,5,5,5,5,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1),(2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,2,2,2,2,2,4,4,4,4,4,4,4,2,2,2,2,2,2,5,5,5,5,5,5,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2),(3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,4,4,4,4,4,4,3,3,3,3,3,5,5,5,5,5,5,5,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3),(4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4),(6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,7,7,7,7,7,7,7,7,7,7,6,6,6,6,8,8,8,8,8,8,8,8,6,6,6,6,9,9,9,9,9,9,9,9,6,6,6,6,6,10,10,10,10,10,10,10,6,6,6,6,6,6,11,11,11,11,11,11,6,6,6,6,6,6,6,6,6,6,6,6,6),(7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8,8,8,8,8,8,8,8,8,8,7,7,7,7,9,9,9,9,9,9,9,9,7,7,7,7,10,10,10,10,10,10,10,10,7,7,7,7,7,11,11,11,11,11,11,11,7,7,7,7,7,7,7,7,7,7,7,7,7),(8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,9,9,9,9,9,9,9,9,9,9,8,8,8,8,10,10,10,10,10,10,10,10,8,8,8,8,11,11,11,11,11,11,11,11,8,8,8,8,8,8,8,8,8,8,8,8,8),(9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,10,10,10,10,10,10,10,10,10,10,9,9,9,9,11,11,11,11,11,11,11,11,9,9,9,9,9,9,9,9,9,9,9,9,9),(10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,11,11,11,11,11,11,11,11,11,11,10,10,10,10,10,10,10,10,10,10,10,10,10)))
		M6_DVC = (((0,0,0,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,1,2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,1,2,3,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,1,2,3,4,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,1,2,3,4,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,1,2,3,4,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1)),((0,0,0,0,0,0,0,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,1,2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,1,2,3,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,1,2,3,4,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,1,2,3,4,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,1,2,3,4,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1)),((0,0,0,0,0,0,0,0,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,0,1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,0,1,2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,0,1,2,3,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,0,1,2,3,4,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),(0,0,0,0,0,0,0,0,1,2,3,4,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1)))
		M6_TBC = (((0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,2,2,0,0,3,3,0,0,4,4,0,0,5,5,0,0,6,6,0,0,0,0,0),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,1,1,3,3,1,1,4,4,1,1,5,5,1,1,6,6,1,1,1,1,1),(2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,2,2,4,4,2,2,5,5,2,2,6,6,2,2,2,2,2),(3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,3,3,5,5,3,3,6,6,3,3,3,3,3),(4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,4,4,6,6,4,4,4,4,4),(5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,6,6,5,5,5,5,5)),((0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,2,2,0,0,0,0,0,0,3,3,0,0,0,0,0,0,4,4,0,0,0,0,0,0,5,5,0,0,0,0,0,0,6,6,0,0,0,0,0,0,0,0,0),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,1,1,1,1,1,1,3,3,1,1,1,1,1,1,4,4,1,1,1,1,1,1,5,5,1,1,1,1,1,1,6,6,1,1,1,1,1,1,1,1,1),(2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,2,2,2,2,2,2,4,4,2,2,2,2,2,2,5,5,2,2,2,2,2,2,6,6,2,2,2,2,2,2,2,2,2),(3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,3,3,3,3,3,3,5,5,3,3,3,3,3,3,6,6,3,3,3,3,3,3,3,3,3),(4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,4,4,4,4,4,4,6,6,4,4,4,4,4,4,4,4,4),(5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,6,6,5,5,5,5,5,5,5,5,5)),((0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,2,2,2,2,2,2,0,0,3,3,3,3,3,3,0,0,4,4,4,4,4,4,0,0,5,5,5,5,5,5,0,0,0,0,0,0,0,0,0),(1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,1,1,3,3,3,3,3,3,1,1,4,4,4,4,4,4,1,1,5,5,5,5,5,5,1,1,1,1,1,1,1,1,1),(2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,2,2,4,4,4,4,4,4,2,2,5,5,5,5,5,5,2,2,2,2,2,2,2,2,2),(3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,4,4,4,4,3,3,5,5,5,5,5,5,3,3,3,3,3,3,3,3,3),(4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,5,5,5,5,4,4,4,4,4,4,4,4,4)))
		M6_CBEST = ((-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,0,0,-1,-1,1,1,-1,-1,2,2,-1,-1,3,3,-1,-1,4,4,-1,-1,5,5,-1,-1,6,6,-1,-1,-1,-1,-1),(-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,0,0,-1,-1,-1,-1,-1,-1,1,1,-1,-1,-1,-1,-1,-1,2,2,-1,-1,-1,-1,-1,-1,3,3,-1,-1,-1,-1,-1,-1,4,4,-1,-1,-1,-1,-1,-1,5,5,-1,-1,-1,-1,-1,-1,6,6,-1,-1,-1,-1,-1,-1,-1,-1,-1),(-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,0,0,0,-1,-1,-1,-1,-1,0,0,0,-1,-1,-1,-1,-1,1,1,1,-1,-1,-1,-1,-1,2,2,2,-1,-1,-1,-1,-1,3,3,3,-1,-1,-1,-1,-1,4,4,4,-1,-1,-1,-1,-1,5,5,5,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1))
		M6_PAIR = (0,1,2,-1,-1,-1,-1,-1,-1,0,1,2,-1,-1,-1,-1,-1,-1,0,1,12,-1,-1,-1,-1,-1,-1,0,10,14,-1,-1,-1,-1,-1,-1,0,1,2,-1,-1,-1,-1,-1,-1,0,1,2,13,-1,-1,-1,-1,-1,0,1,11,15,-1,-1,-1,-1,-1,0)
		M6_MOD8 = (0,1,2,3,4,5,6,7,0,1,2,3,4,5,6,7)
		M6_PAIR2 = ((0,1,2,-1,-1,-1,-1,-1),(-1,0,1,2,-1,-1,-1,-1),(-1,-1,0,1,12,-1,-1,-1),(-1,-1,-1,0,10,14,-1,-1),(-1,-1,-1,-1,0,1,2,-1),(-1,-1,-1,-1,-1,0,1,2),(13,-1,-1,-1,-1,-1,0,1),(11,15,-1,-1,-1,-1,-1,0))
		M6_J0S = ('EEEEEEENWWWWWWWNEEEEEEENWWWWWWW','EEEEEEENNNWWWWWWSEEEEESWWWWWWNN','NNEEEEEESWWWWWSEEEEEENNNWWWWWWW','EEEENWWWWNEEEEESSEENWNENWWWWWWW','EEEEEEENNNWWWSEESWWWWWWNEEENWWW','NNEESWSEEEEEENWWWWNEEEENWWWWWWW','EEEENWNEESSEENWNENWWWWWWSESWWNN','EEEEENWNEESSENNNWWWWWWSEESWWWNN','EEEEENWWWWWNEEEEEESSENNNWWWWWWW','NESENESENESEENWNENWWSWNWSWNWSWN','NNEEEESWWWSEEEEEENWWNEENWWWWWWW','EEEEEEENNNWSSWWWWWWNEEEEENWWWWW','EENWWNEEESSEEEENWWWNEEENWWWWWWW','EEEEEEENNNWWWWWSEEEESWWWWWWNENW','NESEEEEEENWWWWWNEEEEENWWWWWWSWN','EEEEEEENNNWWWWSEEESWWWWWWNEENWW','NNEEEEESWWWWSEEEEEENWNENWWWWWWW','NNESSEEEEEENWWWWWNEEEEENWWWWWWW','EEEEEEENNNWWSESWWWWWWNEEEENWWWW','NNEEESWWSEEEEEENWWWNEEENWWWWWWW','ENWNEESSEEEEENWWWWNEEEENWWWWWWW','NESENESEEEENWWWNEEENWWWWSWNWSWN','EEEEEEENNNWSSWNNWSSWNNWSSWWNENW','EEENWWWNEEEESSEEENWWNEENWWWWWWW','EEENWNEESSEEENWWNEENWWWWWWSSWNN')
	global SN
	global SS
	global SHORTCUT_LIMIT
	global IDX
	global PX
	global PY
	global NB
	global occ
	global hist
	global vis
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
	SHORTCUT_LIMIT = S * 30 // 100
	if N == 16 and not HALVES:
		# the tables below for 16x16, written out (the loops cost ~1.4 s of the main drone)
		IDX = ((7,8,23,24,39,40,55,56,71,72,87,88,103,104,119,120),(6,9,22,25,38,41,54,57,70,73,86,89,102,105,118,121),(5,10,21,26,37,42,53,58,69,74,85,90,101,106,117,122),(4,11,20,27,36,43,52,59,68,75,84,91,100,107,116,123),(3,12,19,28,35,44,51,60,67,76,83,92,99,108,115,124),(2,13,18,29,34,45,50,61,66,77,82,93,98,109,114,125),(1,14,17,30,33,46,49,62,65,78,81,94,97,110,113,126),(0,15,16,31,32,47,48,63,64,79,80,95,96,111,112,127),(255,240,239,224,223,208,207,192,191,176,175,160,159,144,143,128),(254,241,238,225,222,209,206,193,190,177,174,161,158,145,142,129),(253,242,237,226,221,210,205,194,189,178,173,162,157,146,141,130),(252,243,236,227,220,211,204,195,188,179,172,163,156,147,140,131),(251,244,235,228,219,212,203,196,187,180,171,164,155,148,139,132),(250,245,234,229,218,213,202,197,186,181,170,165,154,149,138,133),(249,246,233,230,217,214,201,198,185,182,169,166,153,150,137,134),(248,247,232,231,216,215,200,199,184,183,168,167,152,151,136,135))
		PX = (7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8)
		PY = (0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,4,4,4,4,4,4,4,4,5,5,5,5,5,5,5,5,6,6,6,6,6,6,6,6,7,7,7,7,7,7,7,7,8,8,8,8,8,8,8,8,9,9,9,9,9,9,9,9,10,10,10,10,10,10,10,10,11,11,11,11,11,11,11,11,12,12,12,12,12,12,12,12,13,13,13,13,13,13,13,13,14,14,14,14,14,14,14,14,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,14,14,14,14,14,14,14,14,13,13,13,13,13,13,13,13,12,12,12,12,12,12,12,12,11,11,11,11,11,11,11,11,10,10,10,10,10,10,10,10,9,9,9,9,9,9,9,9,8,8,8,8,8,8,8,8,7,7,7,7,7,7,7,7,6,6,6,6,6,6,6,6,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,3,3,3,3,3,3,3,3,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0)
		NB = ((15,255,-1,1),(14,0,-1,2),(13,1,-1,3),(12,2,-1,4),(11,3,-1,5),(10,4,-1,6),(9,5,-1,7),(8,6,-1,-1),(23,9,7,-1),(22,10,6,8),(21,11,5,9),(20,12,4,10),(19,13,3,11),(18,14,2,12),(17,15,1,13),(16,240,0,14),(31,239,15,17),(30,16,14,18),(29,17,13,19),(28,18,12,20),(27,19,11,21),(26,20,10,22),(25,21,9,23),(24,22,8,-1),(39,25,23,-1),(38,26,22,24),(37,27,21,25),(36,28,20,26),(35,29,19,27),(34,30,18,28),(33,31,17,29),(32,224,16,30),(47,223,31,33),(46,32,30,34),(45,33,29,35),(44,34,28,36),(43,35,27,37),(42,36,26,38),(41,37,25,39),(40,38,24,-1),(55,41,39,-1),(54,42,38,40),(53,43,37,41),(52,44,36,42),(51,45,35,43),(50,46,34,44),(49,47,33,45),(48,208,32,46),(63,207,47,49),(62,48,46,50),(61,49,45,51),(60,50,44,52),(59,51,43,53),(58,52,42,54),(57,53,41,55),(56,54,40,-1),(71,57,55,-1),(70,58,54,56),(69,59,53,57),(68,60,52,58),(67,61,51,59),(66,62,50,60),(65,63,49,61),(64,192,48,62),(79,191,63,65),(78,64,62,66),(77,65,61,67),(76,66,60,68),(75,67,59,69),(74,68,58,70),(73,69,57,71),(72,70,56,-1),(87,73,71,-1),(86,74,70,72),(85,75,69,73),(84,76,68,74),(83,77,67,75),(82,78,66,76),(81,79,65,77),(80,176,64,78),(95,175,79,81),(94,80,78,82),(93,81,77,83),(92,82,76,84),(91,83,75,85),(90,84,74,86),(89,85,73,87),(88,86,72,-1),(103,89,87,-1),(102,90,86,88),(101,91,85,89),(100,92,84,90),(99,93,83,91),(98,94,82,92),(97,95,81,93),(96,160,80,94),(111,159,95,97),(110,96,94,98),(109,97,93,99),(108,98,92,100),(107,99,91,101),(106,100,90,102),(105,101,89,103),(104,102,88,-1),(119,105,103,-1),(118,106,102,104),(117,107,101,105),(116,108,100,106),(115,109,99,107),(114,110,98,108),(113,111,97,109),(112,144,96,110),(127,143,111,113),(126,112,110,114),(125,113,109,115),(124,114,108,116),(123,115,107,117),(122,116,106,118),(121,117,105,119),(120,118,104,-1),(-1,121,119,-1),(-1,122,118,120),(-1,123,117,121),(-1,124,116,122),(-1,125,115,123),(-1,126,114,124),(-1,127,113,125),(-1,128,112,126),(-1,129,143,127),(-1,130,142,128),(-1,131,141,129),(-1,132,140,130),(-1,133,139,131),(-1,134,138,132),(-1,135,137,133),(-1,-1,136,134),(135,-1,151,137),(134,136,150,138),(133,137,149,139),(132,138,148,140),(131,139,147,141),(130,140,146,142),(129,141,145,143),(128,142,144,112),(143,145,159,111),(142,146,158,144),(141,147,157,145),(140,148,156,146),(139,149,155,147),(138,150,154,148),(137,151,153,149),(136,-1,152,150),(151,-1,167,153),(150,152,166,154),(149,153,165,155),(148,154,164,156),(147,155,163,157),(146,156,162,158),(145,157,161,159),(144,158,160,96),(159,161,175,95),(158,162,174,160),(157,163,173,161),(156,164,172,162),(155,165,171,163),(154,166,170,164),(153,167,169,165),(152,-1,168,166),(167,-1,183,169),(166,168,182,170),(165,169,181,171),(164,170,180,172),(163,171,179,173),(162,172,178,174),(161,173,177,175),(160,174,176,80),(175,177,191,79),(174,178,190,176),(173,179,189,177),(172,180,188,178),(171,181,187,179),(170,182,186,180),(169,183,185,181),(168,-1,184,182),(183,-1,199,185),(182,184,198,186),(181,185,197,187),(180,186,196,188),(179,187,195,189),(178,188,194,190),(177,189,193,191),(176,190,192,64),(191,193,207,63),(190,194,206,192),(189,195,205,193),(188,196,204,194),(187,197,203,195),(186,198,202,196),(185,199,201,197),(184,-1,200,198),(199,-1,215,201),(198,200,214,202),(197,201,213,203),(196,202,212,204),(195,203,211,205),(194,204,210,206),(193,205,209,207),(192,206,208,48),(207,209,223,47),(206,210,222,208),(205,211,221,209),(204,212,220,210),(203,213,219,211),(202,214,218,212),(201,215,217,213),(200,-1,216,214),(215,-1,231,217),(214,216,230,218),(213,217,229,219),(212,218,228,220),(211,219,227,221),(210,220,226,222),(209,221,225,223),(208,222,224,32),(223,225,239,31),(222,226,238,224),(221,227,237,225),(220,228,236,226),(219,229,235,227),(218,230,234,228),(217,231,233,229),(216,-1,232,230),(231,-1,247,233),(230,232,246,234),(229,233,245,235),(228,234,244,236),(227,235,243,237),(226,236,242,238),(225,237,241,239),(224,238,240,16),(239,241,255,15),(238,242,254,240),(237,243,253,241),(236,244,252,242),(235,245,251,243),(234,246,250,244),(233,247,249,245),(232,-1,248,246),(247,-1,-1,249),(246,248,-1,250),(245,249,-1,251),(244,250,-1,252),(243,251,-1,253),(242,252,-1,254),(241,253,-1,255),(240,254,-1,0))
		NB2 = ((15,255,256,1),(14,0,256,2),(13,1,256,3),(12,2,256,4),(11,3,256,5),(10,4,256,6),(9,5,256,7),(8,6,256,256),(23,9,7,256),(22,10,6,8),(21,11,5,9),(20,12,4,10),(19,13,3,11),(18,14,2,12),(17,15,1,13),(16,240,0,14),(31,239,15,17),(30,16,14,18),(29,17,13,19),(28,18,12,20),(27,19,11,21),(26,20,10,22),(25,21,9,23),(24,22,8,256),(39,25,23,256),(38,26,22,24),(37,27,21,25),(36,28,20,26),(35,29,19,27),(34,30,18,28),(33,31,17,29),(32,224,16,30),(47,223,31,33),(46,32,30,34),(45,33,29,35),(44,34,28,36),(43,35,27,37),(42,36,26,38),(41,37,25,39),(40,38,24,256),(55,41,39,256),(54,42,38,40),(53,43,37,41),(52,44,36,42),(51,45,35,43),(50,46,34,44),(49,47,33,45),(48,208,32,46),(63,207,47,49),(62,48,46,50),(61,49,45,51),(60,50,44,52),(59,51,43,53),(58,52,42,54),(57,53,41,55),(56,54,40,256),(71,57,55,256),(70,58,54,56),(69,59,53,57),(68,60,52,58),(67,61,51,59),(66,62,50,60),(65,63,49,61),(64,192,48,62),(79,191,63,65),(78,64,62,66),(77,65,61,67),(76,66,60,68),(75,67,59,69),(74,68,58,70),(73,69,57,71),(72,70,56,256),(87,73,71,256),(86,74,70,72),(85,75,69,73),(84,76,68,74),(83,77,67,75),(82,78,66,76),(81,79,65,77),(80,176,64,78),(95,175,79,81),(94,80,78,82),(93,81,77,83),(92,82,76,84),(91,83,75,85),(90,84,74,86),(89,85,73,87),(88,86,72,256),(103,89,87,256),(102,90,86,88),(101,91,85,89),(100,92,84,90),(99,93,83,91),(98,94,82,92),(97,95,81,93),(96,160,80,94),(111,159,95,97),(110,96,94,98),(109,97,93,99),(108,98,92,100),(107,99,91,101),(106,100,90,102),(105,101,89,103),(104,102,88,256),(119,105,103,256),(118,106,102,104),(117,107,101,105),(116,108,100,106),(115,109,99,107),(114,110,98,108),(113,111,97,109),(112,144,96,110),(127,143,111,113),(126,112,110,114),(125,113,109,115),(124,114,108,116),(123,115,107,117),(122,116,106,118),(121,117,105,119),(120,118,104,256),(256,121,119,256),(256,122,118,120),(256,123,117,121),(256,124,116,122),(256,125,115,123),(256,126,114,124),(256,127,113,125),(256,128,112,126),(256,129,143,127),(256,130,142,128),(256,131,141,129),(256,132,140,130),(256,133,139,131),(256,134,138,132),(256,135,137,133),(256,256,136,134),(135,256,151,137),(134,136,150,138),(133,137,149,139),(132,138,148,140),(131,139,147,141),(130,140,146,142),(129,141,145,143),(128,142,144,112),(143,145,159,111),(142,146,158,144),(141,147,157,145),(140,148,156,146),(139,149,155,147),(138,150,154,148),(137,151,153,149),(136,256,152,150),(151,256,167,153),(150,152,166,154),(149,153,165,155),(148,154,164,156),(147,155,163,157),(146,156,162,158),(145,157,161,159),(144,158,160,96),(159,161,175,95),(158,162,174,160),(157,163,173,161),(156,164,172,162),(155,165,171,163),(154,166,170,164),(153,167,169,165),(152,256,168,166),(167,256,183,169),(166,168,182,170),(165,169,181,171),(164,170,180,172),(163,171,179,173),(162,172,178,174),(161,173,177,175),(160,174,176,80),(175,177,191,79),(174,178,190,176),(173,179,189,177),(172,180,188,178),(171,181,187,179),(170,182,186,180),(169,183,185,181),(168,256,184,182),(183,256,199,185),(182,184,198,186),(181,185,197,187),(180,186,196,188),(179,187,195,189),(178,188,194,190),(177,189,193,191),(176,190,192,64),(191,193,207,63),(190,194,206,192),(189,195,205,193),(188,196,204,194),(187,197,203,195),(186,198,202,196),(185,199,201,197),(184,256,200,198),(199,256,215,201),(198,200,214,202),(197,201,213,203),(196,202,212,204),(195,203,211,205),(194,204,210,206),(193,205,209,207),(192,206,208,48),(207,209,223,47),(206,210,222,208),(205,211,221,209),(204,212,220,210),(203,213,219,211),(202,214,218,212),(201,215,217,213),(200,256,216,214),(215,256,231,217),(214,216,230,218),(213,217,229,219),(212,218,228,220),(211,219,227,221),(210,220,226,222),(209,221,225,223),(208,222,224,32),(223,225,239,31),(222,226,238,224),(221,227,237,225),(220,228,236,226),(219,229,235,227),(218,230,234,228),(217,231,233,229),(216,256,232,230),(231,256,247,233),(230,232,246,234),(229,233,245,235),(228,234,244,236),(227,235,243,237),(226,236,242,238),(225,237,241,239),(224,238,240,16),(239,241,255,15),(238,242,254,240),(237,243,253,241),(236,244,252,242),(235,245,251,243),(234,246,250,244),(233,247,249,245),(232,256,248,246),(247,256,256,249),(246,248,256,250),(245,249,256,251),(244,250,256,252),(243,251,256,253),(242,252,256,254),(241,253,256,255),(240,254,256,0))
		COR = ((240,256,256,14),(15,256,256,13),(14,256,256,12),(13,256,256,11),(12,256,256,10),(11,256,256,9),(10,256,256,8),(9,256,256,256),(22,6,256,256),(21,5,7,23),(20,4,6,22),(19,3,5,21),(18,2,4,20),(17,1,3,19),(16,0,2,18),(239,255,1,17),(224,240,14,30),(31,15,13,29),(30,14,12,28),(29,13,11,27),(28,12,10,26),(27,11,9,25),(26,10,8,24),(25,9,256,256),(38,22,256,256),(37,21,23,39),(36,20,22,38),(35,19,21,37),(34,18,20,36),(33,17,19,35),(32,16,18,34),(223,239,17,33),(208,224,30,46),(47,31,29,45),(46,30,28,44),(45,29,27,43),(44,28,26,42),(43,27,25,41),(42,26,24,40),(41,25,256,256),(54,38,256,256),(53,37,39,55),(52,36,38,54),(51,35,37,53),(50,34,36,52),(49,33,35,51),(48,32,34,50),(207,223,33,49),(192,208,46,62),(63,47,45,61),(62,46,44,60),(61,45,43,59),(60,44,42,58),(59,43,41,57),(58,42,40,56),(57,41,256,256),(70,54,256,256),(69,53,55,71),(68,52,54,70),(67,51,53,69),(66,50,52,68),(65,49,51,67),(64,48,50,66),(191,207,49,65),(176,192,62,78),(79,63,61,77),(78,62,60,76),(77,61,59,75),(76,60,58,74),(75,59,57,73),(74,58,56,72),(73,57,256,256),(86,70,256,256),(85,69,71,87),(84,68,70,86),(83,67,69,85),(82,66,68,84),(81,65,67,83),(80,64,66,82),(175,191,65,81),(160,176,78,94),(95,79,77,93),(94,78,76,92),(93,77,75,91),(92,76,74,90),(91,75,73,89),(90,74,72,88),(89,73,256,256),(102,86,256,256),(101,85,87,103),(100,84,86,102),(99,83,85,101),(98,82,84,100),(97,81,83,99),(96,80,82,98),(159,175,81,97),(144,160,94,110),(111,95,93,109),(110,94,92,108),(109,93,91,107),(108,92,90,106),(107,91,89,105),(106,90,88,104),(105,89,256,256),(118,102,256,256),(117,101,103,119),(116,100,102,118),(115,99,101,117),(114,98,100,116),(113,97,99,115),(112,96,98,114),(143,159,97,113),(128,144,110,126),(127,111,109,125),(126,110,108,124),(125,109,107,123),(124,108,106,122),(123,107,105,121),(122,106,104,120),(121,105,256,256),(256,118,256,256),(256,117,119,256),(256,116,118,256),(256,115,117,256),(256,114,116,256),(256,113,115,256),(256,112,114,256),(256,143,113,256),(256,142,112,256),(256,141,143,256),(256,140,142,256),(256,139,141,256),(256,138,140,256),(256,137,139,256),(256,136,138,256),(256,256,137,256),(256,256,150,134),(135,151,149,133),(134,150,148,132),(133,149,147,131),(132,148,146,130),(131,147,145,129),(130,146,144,128),(129,145,111,127),(142,158,96,112),(141,157,159,143),(140,156,158,142),(139,155,157,141),(138,154,156,140),(137,153,155,139),(136,152,154,138),(256,256,153,137),(256,256,166,150),(151,167,165,149),(150,166,164,148),(149,165,163,147),(148,164,162,146),(147,163,161,145),(146,162,160,144),(145,161,95,111),(158,174,80,96),(157,173,175,159),(156,172,174,158),(155,171,173,157),(154,170,172,156),(153,169,171,155),(152,168,170,154),(256,256,169,153),(256,256,182,166),(167,183,181,165),(166,182,180,164),(165,181,179,163),(164,180,178,162),(163,179,177,161),(162,178,176,160),(161,177,79,95),(174,190,64,80),(173,189,191,175),(172,188,190,174),(171,187,189,173),(170,186,188,172),(169,185,187,171),(168,184,186,170),(256,256,185,169),(256,256,198,182),(183,199,197,181),(182,198,196,180),(181,197,195,179),(180,196,194,178),(179,195,193,177),(178,194,192,176),(177,193,63,79),(190,206,48,64),(189,205,207,191),(188,204,206,190),(187,203,205,189),(186,202,204,188),(185,201,203,187),(184,200,202,186),(256,256,201,185),(256,256,214,198),(199,215,213,197),(198,214,212,196),(197,213,211,195),(196,212,210,194),(195,211,209,193),(194,210,208,192),(193,209,47,63),(206,222,32,48),(205,221,223,207),(204,220,222,206),(203,219,221,205),(202,218,220,204),(201,217,219,203),(200,216,218,202),(256,256,217,201),(256,256,230,214),(215,231,229,213),(214,230,228,212),(213,229,227,211),(212,228,226,210),(211,227,225,209),(210,226,224,208),(209,225,31,47),(222,238,16,32),(221,237,239,223),(220,236,238,222),(219,235,237,221),(218,234,236,220),(217,233,235,219),(216,232,234,218),(256,256,233,217),(256,256,246,230),(231,247,245,229),(230,246,244,228),(229,245,243,227),(228,244,242,226),(227,243,241,225),(226,242,240,224),(225,241,15,31),(238,254,0,16),(237,253,255,239),(236,252,254,238),(235,251,253,237),(234,250,252,236),(233,249,251,235),(232,248,250,234),(256,256,249,233),(256,256,256,246),(247,256,256,245),(246,256,256,244),(245,256,256,243),(244,256,256,242),(243,256,256,241),(242,256,256,240),(241,256,256,15))
		MT = (-1,11,12,2,13,-1,3,4,10,1,-1,4,0,4,4,-1)
		MT2 = (0,2,3,0,0,0,0,0,1,0,0,0,0,0,0,0)
		ORD = ((1,0,2,3),(0,1,3,2),(1,2,0,3),(2,1,3,0),(1,0,2,3),(1,0,2,3),(3,0,2,1),(0,3,1,2),(3,2,0,1),(2,3,1,0),(3,0,2,1),(3,0,2,1),(0,1,3,2),(0,1,3,2),(2,1,3,0),(2,1,3,0),(0,1,2,3),(0,1,2,3))
	DINO_BG[0] = False
	z = [0]
	while len(z) * 2 <= S:
		z = z + z
	while len(z) < S:
		z.append(0)
	occ = z + [1000000000]
	hist = z + []
	vis2 = z + [0]
	bad = z + [-5]


NOM = []


def chk(c, low, need):
	o = NB2[c]
	oc = occ
	m = 0
	if oc[o[0]] >= low:
		m = 1
	if oc[o[1]] >= low:
		m += 2
	if oc[o[2]] >= low:
		m += 4
	if oc[o[3]] >= low:
		m += 8
	v = MT[m]
	if v == 4:
		return alive(c, low, need)
	if v >= 0:
		q = COR[c]
		if v < 4:
			if oc[q[v]] < low:
				return NOM
		elif oc[q[v - 10]] < low and oc[q[MT2[m]]] < low:
			return NOM
	return sides(c, o, low, need)

def chk_plan(c, low, need):
	o = NB2[c]
	oc = occ
	m = 0
	if oc[o[0]] >= low:
		m = 1
	if oc[o[1]] >= low:
		m += 2
	if oc[o[2]] >= low:
		m += 4
	if oc[o[3]] >= low:
		m += 8
	v = MT[m]
	if v == 4:
		return alive(c, low, need)
	if v >= 0:
		q = COR[c]
		if v < 4:
			if oc[q[v]] < low:
				return alive(c, low, need)
		elif oc[q[v - 10]] < low and oc[q[MT2[m]]] < low:
			return alive(c, low, need)
	return sides(c, o, low, need)


def alive(c, low, need):
	fills2[0] += 4
	f = fills2[0]
	v2 = vis2
	nb2 = NB2
	oc = occ
	v2[c] = f
	front = []
	cnt = 0
	for e in nb2[c]:
		if oc[e] < low:
			v2[e] = f
			front.append(e)
			cnt += 1
	if cnt >= need:
		return NOM
	lim = low
	while front:
		lim += 1
		ahead = []
		for x in front:
			for e in nb2[x]:
				o = oc[e]
				if o < lim and v2[e] != f:
					if o >= low:
						return NOM
					v2[e] = f
					ahead.append(e)
					cnt += 1
					if cnt >= need:
						return NOM
		front = ahead
	return None

def sides(c, o, low, need):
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
		merged = False
		dd = 0
		while True:
			dd += 1
			gone = low + dd - 1
			if st0 == 0 and f0:
				ahead = []
				for x in f0:
					for e in nb2_l[x]:
						oc = occ_l[e]
						if oc < low:
							w = v2_l[e]
							if w < f:
								v2_l[e] = l0
								ahead.append(e)
								c0 += 1
								if c0 >= need:
									st0 = 1
									if st1 == 1 or merged:
										return NOM
								elif merged and c0 + c1 >= need:
									return NOM
							elif w == l1:
								merged = True
								if st0 == 1 or st1 == 1 or c0 + c1 >= need:
									return NOM
						elif oc < gone and e != c:
							st0 = 1
							if st1 == 1 or merged:
								return NOM
				f0 = ahead
			if merged:
				if st0 == 1 or st1 == 1:
					return NOM
				cnt_m = c0 + c1
				front = f0 + f1
				if f1:
					ahead1 = []
					for x in f1:
						for e in nb2_l[x]:
							oc = occ_l[e]
							if oc < low:
								if v2_l[e] < f:
									v2_l[e] = l0
									ahead1.append(e)
									cnt_m += 1
									if cnt_m >= need:
										return NOM
							elif oc < gone and e != c:
								return NOM
					front = f0 + ahead1
				lim = gone
				while front:
					lim += 1
					ahead = []
					for x in front:
						for e in nb2_l[x]:
							oc = occ_l[e]
							if oc < low:
								if v2_l[e] < f:
									v2_l[e] = l0
									ahead.append(e)
									cnt_m += 1
									if cnt_m >= need:
										return NOM
							elif oc < lim and e != c:
								return NOM
					front = ahead
				return None
			if st1 == 0 and f1:
				ahead = []
				for x in f1:
					for e in nb2_l[x]:
						oc = occ_l[e]
						if oc < low:
							w = v2_l[e]
							if w < f:
								v2_l[e] = l1
								ahead.append(e)
								c1 += 1
								if c1 >= need:
									st1 = 1
									if st0 == 1 or merged:
										return NOM
								elif merged and c0 + c1 >= need:
									return NOM
							elif w == l0:
								merged = True
								if st0 == 1 or st1 == 1 or c0 + c1 >= need:
									return NOM
						elif oc < gone and e != c:
							st1 = 1
							if st0 == 1 or merged:
								return NOM
				f1 = ahead
				if merged:
					if st0 == 1 or st1 == 1 or c0 + c1 >= need:
						return NOM
					cnt_m = c0 + c1
					front = f0 + f1
					lim = gone
					while front:
						lim += 1
						ahead = []
						for x in front:
							for e in nb2_l[x]:
								oc = occ_l[e]
								if oc < low:
									if v2_l[e] < f:
										v2_l[e] = l0
										ahead.append(e)
										cnt_m += 1
										if cnt_m >= need:
											return NOM
								elif oc < lim and e != c:
									return NOM
						front = ahead
					return None
			if st0 == 0:
				if c0 >= need:
					st0 = 1
				elif not f0:
					st0 = 2
			if st1 == 0:
				if c1 >= need:
					st1 = 1
				elif not f1:
					st1 = 2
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
				for x in fr[i]:
					for e in nb2_l[x]:
						oc = occ_l[e]
						if oc < low:
							w = v2_l[e]
							if w < f:
								v2_l[e] = me
								ahead.append(e)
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


def chk_line(c, low, need):
	o = NB2[c]
	oc = occ
	m = 0
	if oc[o[0]] >= low:
		m = 1
	if oc[o[1]] >= low:
		m += 2
	if oc[o[2]] >= low:
		m += 4
	if oc[o[3]] >= low:
		m += 8
	v = MT[m]
	if v >= 0 and v != 4:
		q = COR[c]
		if v < 4:
			if oc[q[v]] < low:
				return NOM
		elif oc[q[v - 10]] < low and oc[q[MT2[m]]] < low:
			return NOM
	cap = need
	if cap > M6_LIN_CAP:
		cap = M6_LIN_CAP
	if v == 4:
		return alive(c, low, cap)
	return sides(c, o, low, cap)


def plan_fast(ch, ax, ay, t, low, need):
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
	cs = [[hd, dx, vd, dy, 0, 0]]
	if dx > 0 and dy > 0:
		cs.append([vd, dy, hd, dx, 0, 0])
		if dy > 1:
			m1 = dy // 2
			cs.append([vd, m1, hd, dx, vd, dy - m1])
		if dx > 1:
			m1 = dx // 2
			cs.append([hd, m1, vd, dy, hd, dx - m1])
		if dy > 2:
			cs.append([vd, 1, hd, dx, vd, dy - 1])
		if dx > 2:
			cs.append([hd, 1, vd, dy, hd, dx - 1])
	nb2 = NB2
	oc = occ
	bd = bad
	drs = DIRS
	for sg in cs:
		d0 = sg[0]
		n1 = sg[1]
		d1 = sg[2]
		n2 = sg[3]
		d2 = sg[4]
		n3 = sg[5]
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
		ok = True
		for _j in range(n1):
			c = nb2[c][d0]
			lim += 1
			if oc[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		for _j in range(n2):
			c = nb2[c][d1]
			lim += 1
			if oc[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		for _j in range(n3):
			c = nb2[c][d2]
			lim += 1
			if oc[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		cells = []
		olds = []
		ds = []
		c = ch
		i = t
		w = drs[d0]
		for _j in range(n1):
			c = nb2[c][d0]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(oc[c])
			oc[c] = i
		w = drs[d1]
		for _j in range(n2):
			c = nb2[c][d1]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(oc[c])
			oc[c] = i
		w = drs[d2]
		for _j in range(n3):
			c = nb2[c][d2]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(oc[c])
			oc[c] = i
		nc = need
		if nc > 14:
			nc = 14
		nb = chk_plan(c, lim, nc)
		if nb != None:
			for x in nb:
				bd[x] = t + n
			return [cells, ds]
		for j in range(n):
			oc[cells[j]] = olds[j]
	return None


def plan(ch, ax, ay, t, low, need):
	# a path to the apple made of up to three straight runs (the two L shapes first, then Z shapes
	# of the same length, then detours a little longer), every cell free when it is reached and
	# passing the split test; the path's cells are written into occ. Returns [cells, dirs].
	# (the L shapes are tried before the other shapes are listed, and every shape is checked
	# run by run: the same paths as checking cell by cell, for fewer ticks)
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
	cs = [[hd, dx, vd, dy, 0, 0]]
	if dx > 0 and dy > 0:
		cs.append([vd, dy, hd, dx, 0, 0])
	nb2 = NB2
	oc = occ
	bd = bad
	drs = DIRS
	built = False
	q = 0
	while True:
		if q >= len(cs):
			if built:
				return None
			built = True
			if dx > 0 and dy > 0:
				for a in range(1, min(dy, 5)):
					cs.append([vd, a, hd, dx, vd, dy - a])
				for a in range(1, min(dx, 5)):
					cs.append([hd, a, vd, dy, hd, dx - a])
			for e in range(1, 3):
				if dx > 0:
					if dy > 0:
						cs.append([(vd + 2) % 4, e, hd, dx, vd, dy + e])
						cs.append([vd, dy + e, hd, dx, (vd + 2) % 4, e])
					else:
						cs.append([0, e, hd, dx, 2, e])
						cs.append([2, e, hd, dx, 0, e])
				if dy > 0:
					if dx > 0:
						cs.append([(hd + 2) % 4, e, vd, dy, hd, dx + e])
						cs.append([hd, dx + e, vd, dy, (hd + 2) % 4, e])
					else:
						cs.append([1, e, vd, dy, 3, e])
						cs.append([3, e, vd, dy, 1, e])
			if q >= len(cs):
				return None
		sg = cs[q]
		q += 1
		d0 = sg[0]
		n1 = sg[1]
		d1 = sg[2]
		n2 = sg[3]
		d2 = sg[4]
		n3 = sg[5]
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
		# every cell free when it is reached, before any split test
		c = ch
		lim = low - 1
		ok = True
		for j in range(n1):
			c = nb2[c][d0]
			lim += 1
			if oc[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		for j in range(n2):
			c = nb2[c][d1]
			lim += 1
			if oc[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		for j in range(n3):
			c = nb2[c][d2]
			lim += 1
			if oc[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		cells = []
		olds = []
		ds = []
		c = ch
		i = t
		w = drs[d0]
		for j in range(n1):
			c = nb2[c][d0]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(oc[c])
			oc[c] = i
		w = drs[d1]
		for j in range(n2):
			c = nb2[c][d1]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(oc[c])
			oc[c] = i
		w = drs[d2]
		for j in range(n3):
			c = nb2[c][d2]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(oc[c])
			oc[c] = i
		nb = chk_plan(c, lim, need)
		if nb != None:
			for x in nb:
				bd[x] = t + n
			return [cells, ds]
		for j in range(n):
			oc[cells[j]] = olds[j]



def free_step(ch, ax, ay, low, need, t):
	# a step towards the apple that passes chk (else the first free one); returns [dir, marks]
	dx = ax - PX[ch]
	dy = ay - PY[ch]
	h = -1
	if dx > 0:
		h = 1
	elif dx < 0:
		h = 3
	v = -1
	if dy > 0:
		v = 0
	elif dy < 0:
		v = 2
	nbs = NB[ch]
	if abs(dx) >= abs(dy):
		order = [h, v, 0, 1, 2, 3]
	else:
		order = [v, h, 0, 1, 2, 3]
	oc = occ
	bd = bad
	fallback = -1
	for e in order:
		if e >= 0:
			c = nbs[e]
			if c >= 0 and oc[c] < low and bd[c] != t:
				if fallback < 0:
					fallback = e
				r = chk(c, low, need)
				if r != None:
					return [e, r]
	return [fallback, NOM]


HL = 25


def leg(ch, ca, t, k):
	# the free phase's moves from ch to the apple ca at length k, as play() makes them
	# (a planned path, else greedy steps); writes occ. Returns [cells, dirs, ok].
	ax = PX[ca]
	ay = PY[ca]
	low = t + 1 - k
	need = k + ROOM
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
	h = n // 2
	x = get_pos_x()
	y = get_pos_y()
	last_opp = None
	last_fb = False
	for _i in range(3 * n):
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
		# only the snake's moves from w to x, for the helper that flies to x meanwhile
		r = leg(w, x, t, k)
		return [r[0], r[1], r[2], None, None, bad]
	b = None
	if p != None:
		b0 = num_items(Items.Bone)
		while get_entity_type() != Entities.Apple:
			if num_items(Items.Bone) != b0:
				return [None, None, None, None, None, None]
		nxt = measure()
		x = IDX[nxt[0]][nxt[1]]
		if x in p:
			x0 = x
			until = get_time() + len(p) * 0.052
			while x == x0 and get_time() < until:
				if num_items(Items.Bone) != b0 or get_entity_type() != Entities.Apple:
					return [None, None, None, None, None, None]
				nxt = measure()
				x = IDX[nxt[0]][nxt[1]]
			if x in p:
				return [None, None, None, None, None, None]
		if abs(PX[x] - PX[w]) + abs(PY[x] - PY[w]) >= 5:
			b = spawn_drone(helper, w, x, t, k, 0)
	elif abs(PX[x] - PX[w]) + abs(PY[x] - PY[w]) >= 5:
		b = spawn_drone(helper, w, x, t, k, 0)
	if not fly(PX[x], PY[x]):
		return [None, None, None, None, None, None]
	if b != None:
		r = wait_for(b)
		c = r[0]
		for i in range(len(c)):
			occ[c[i]] = t + i + 1
		bad = r[5]
	else:
		r = leg(w, x, t, k)
	t += len(r[0])
	h = None
	if k + 2 <= HL:
		h = spawn_drone(helper, x, -1, t, k + 1, r[0])
	b0 = num_items(Items.Bone)
	while get_entity_type() != Entities.Apple:
		if num_items(Items.Bone) != b0 or get_entity_type() == Entities.Dinosaur:
			return [None, None, None, None, None, None]
	nxt = measure()
	y = IDX[nxt[0]][nxt[1]]
	if y in r[0]:
		# the snake may step on that cell before it gets here, and the game then picks the
		# next apple again: wait for that (as long as the snake's walk here can take)
		y0 = y
		until = get_time() + len(r[0]) * 0.052
		while y == y0 and get_time() < until:
			if num_items(Items.Bone) != b0 or get_entity_type() != Entities.Apple:
				return [None, None, None, None, None, bad]
			nxt = measure()
			y = IDX[nxt[0]][nxt[1]]
		if y in r[0]:
			return [None, None, None, None, None, bad]
	r2 = leg(x, y, t, k + 1)
	return [r2[0], r2[1], r2[2], h, nxt, bad]



def play():
	S = SS
	change_hat(Hats.Dinosaur_Hat)
	x0 = get_pos_x()
	y0 = get_pos_y()
	ch = IDX[x0][y0]
	if get_entity_type() != Entities.Apple:
		change_hat(Hats.Straw_Hat)
		return 0
	nxt = measure()
	lim = 6 + (abs(2 * x0 + 1 - SN) // 2 + abs(2 * y0 + 1 - SN) // 2) // 3
	q = 0
	while nxt != None and abs(nxt[0] - x0) + abs(nxt[1] - y0) > lim and q < 40:
		change_hat(Hats.Straw_Hat)
		change_hat(Hats.Dinosaur_Hat)
		nxt = measure()
		q += 1
	v = -S - 2
	for i in range(S):
		occ[i] = v
		bad[i] = -5
	t = 0
	occ[ch] = 0
	hist[0] = ch
	ca = ch
	ax = 0
	ay = 0
	k = 0
	lining = True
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
			p_hs = hist
			p_oc = occ
			for j in range(len(ds)):
				if not move(ds[j]):
					done = True
					break
				t += 1
				c_j = cells[j]
				p_hs[t % S] = c_j
				p_oc[c_j] = t
			if done or not r[2]:
				done = True
				break
			ch = ca
			if get_entity_type() != Entities.Apple:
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
				k += 1
				ca = IDX[nxt[0]][nxt[1]]
				h = spawn_drone(helper, ch, ca, t, k, None)
				r = leg(ch, ca, t, k)
			else:
				h = r[3]
				nxt = r[4]
				k += 1
				ca = IDX[nxt[0]][nxt[1]]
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
			if last:
				done = True
				break
			k += 1
			ax = nxt[0]
			ay = nxt[1]
			ca = f_idx[ax][ay]
			fsteps = 0
		low = t + 1 - k
		need = k + ROOM
		if PLAN and tried != k:
			tried = k
			if k >= 26:
				pl = plan_fast(ch, ax, ay, t, low, need)
				if pl == None and M6_MAX_FALL == 0:
					break
			else:
				pl = plan(ch, ax, ay, t, low, need)
			if pl != None:
				cells = pl[0]
				ds = pl[1]
				for j in range(len(cells)):
					if not move(ds[j]):
						done = True
						break
					t += 1
					f_hs[t % S] = cells[j]
				if done:
					break
				ch = ca
				if get_entity_type() != Entities.Apple:
					done = True
					break
				nxt = measure()
				if nxt == None:
					last = True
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
					r = chk_line(c, low, need)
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
		f_hs[t % S] = ch
		f_oc[ch] = t
		fsteps += 1
		if k >= 26 and fsteps >= M6_MAX_FALL:
			break
		for x in mk:
			f_bd[x] = t
		if ch == ca:
			if get_entity_type() != Entities.Apple:
				done = True
				break
			nxt = measure()
			if nxt == None:
				last = True
	get_tables()
	# from here on the move history is kept by move count: the last k moves copied over
	global hist
	for q in range(t - k, t + 1):
		HB[q] = hist[q % S]
	hist = HB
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
	l_ah = AHEAD
	l_to = TO
	l_wy = WAY
	l_oc = occ
	l_bd = bad
	l_nb = NB
	l_nb2 = NB2
	l_cor = COR
	l_mt = MT
	l_mt2 = MT2
	l_dr = DIRS
	l_hs = hist
	l_st = M6_LIN_STEP
	l_cap = M6_LIN_CAP
	while not done:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			ax = nxt[0]
			ay = nxt[1]
			ca = l_idx[ax][ay]
		low = t + 1 - k
		d = 0
		mk = NOM
		if lining:
			lim = ca - ch
			if lim < 0:
				lim += S
			room = S - 2 - cum - (k - m)
			if room < lim:
				lim = room
			if lim > l_st:
				lim = l_st
			ds = l_ah[ch]
			tq = l_to[ch]
			for j in range(len(ds)):
				if ds[j] <= lim:
					c = tq[j]
					if l_oc[c] < low and l_bd[c] != t:
						o = l_nb2[c]
						bm_l = 0
						if l_oc[o[0]] >= low:
							bm_l = 1
						if l_oc[o[1]] >= low:
							bm_l += 2
						if l_oc[o[2]] >= low:
							bm_l += 4
						if l_oc[o[3]] >= low:
							bm_l += 8
						v_l = l_mt[bm_l]
						r = None
						if v_l >= 0 and v_l != 4:
							q_l = l_cor[c]
							if v_l < 4:
								if l_oc[q_l[v_l]] < low:
									r = NOM
							elif l_oc[q_l[v_l - 10]] < low and l_oc[q_l[l_mt2[bm_l]]] < low:
								r = NOM
						if r == None:
							if v_l == 4:
								r = alive(c, low, l_cap)
							else:
								r = sides(c, o, low, l_cap)
						if r != None:
							d = ds[j]
							way = l_wy[ch][j]
							mk = r
							break
		if d > 0:
			m += 1
			cum += d
			ch += d
			if ch >= S:
				ch -= S
		else:
			m = 0
			cum = 0
			r = free_step(ch, ax, ay, low, k + ROOM, t)
			e = r[0]
			mk = r[1]
			if e < 0:
				done = True
				break
			way = l_dr[e]
			ch = l_nb[ch][e]
		if not move(way):
			done = True
			break
		t += 1
		l_hs[t] = ch
		l_oc[ch] = t
		for x in mk:
			l_bd[x] = t
		if ch == ca:
			if get_entity_type() != Entities.Apple:
				done = True
				break
			nxt = measure()
			if nxt == None:
				last = True
		if lining:
			if m >= k:
				break
		elif k >= FREE_LIMIT:
			lining = True
	sd2u = SD2
	sw2mu = ST0
	sd1u = SD1
	st2 = ST2
	st1 = ST1
	sw2 = SW2
	sw1 = SW1
	nx = NEXT
	nxm = NXM_E
	g2u = G2
	sw2u = SW2U_E
	c_idx = IDX
	u = ch + 256
	cur_u = u
	ch_h = []
	for _q in range(k + 1):
		ch_h.append(0)
	ch_h[k] = cur_u
	for _q in range(k - 1, -1, -1):
		_c = hist[t - k + _q]
		_d = (cur_u - _c) % 256
		if _d == 0:
			_d = 256
		cur_u -= _d
		ch_h[_q] = cur_u
	ht_off = t - k
	ap = ch_h.append
	while not done and k < K2:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			ca = c_idx[nxt[0]][nxt[1]]
		if u >= 3584:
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
		tt = len(ch_h) - k
		tail = ch_h[tt]
		if ca_m >= tail:
			if tail + 256 - u <= 1:
				done = True
				break
			while ca_m >= tail:
				if sd2u[u] >= tail:
					move(nx[u])
					u += 1
				elif tail <= sw2mu[u]:
					move(sw2[u])
					u = st2[u]
				elif sd1u[u] < tail:
					move(sw1[u])
					u = st1[u]
				else:
					move(nx[u])
					u += 1
				ap(u)
				tt += 1
				tail = ch_h[tt]
		while u < ca_u:
			if ca_u < g2u[u]:
				for q in range(u + 1, ca_u + 1):
					move(nxm[q])
					ap(q)
				u = ca_u
				break
			n2 = st2[u]
			if n2 > ca_u:
				move(nx[u])
				u += 1
			elif ca_u < sw2u[u]:
				move(sw2[u])
				u = n2
			else:
				n1 = st1[u]
				if n1 <= ca_u:
					move(sw1[u])
					u = n1
				else:
					move(nx[u])
					u += 1
			ap(u)
		ch = ca
		if get_entity_type() != Entities.Apple:
			done = True
			break
		nxt = measure()
		if nxt == None:
			last = True
	t = ht_off + len(ch_h) - 1
	if HALVES:
		while not done:
			if ch == ca:
				if last:
					move(NEXT0[ch])
					break
				k += 1
				ca = IDX[nxt[0]][nxt[1]]
			far = ca
			if far < ch:
				far += S
			for p in range(ch, far):
				move(WALK[p])
			ch = ca
			if get_entity_type() != Entities.Apple:
				break
			nxt = measure()
			if nxt == None:
				last = True
	elif not done:
		m6_get_4x8()
		rdir_by = M6_RDIR_BY
		rdir0 = M6_RDIR0
		base_d = M6_BASE_D
		rsuf_by = M6_RSUF_BY
		csuf = M6_CSUF
		rsuf0 = M6_RSUF0
		base_s = M6_BASE_S
		bte = M6_BTE
		bti = M6_BTI
		rpos = M6_RPOS
		rpos0 = rpos[0]
		best_mt = M6_BEST_M
		bm0 = best_mt[0]
		dvs = M6_DVS
		tbs = M6_TBS
		dv0 = dvs[0]
		tb0 = tbs[0]
		dvc = M6_DVC
		tbc = M6_TBC
		cdir = M6_CDIR
		cpos = M6_CPOS
		cbest = M6_CBEST
		pair2 = M6_PAIR2
		mod8 = M6_MOD8
		abt = M6_ABT
		acxt = M6_ACXT
		acyt = M6_ACYT
		la0t = M6_LA0T
		cla4t = M6_CLA4T
		cla8t = M6_CLA8T
		bm0t = M6_BM0T
		ia0t = M6_IA0T
		lat1 = M6_LAT1
		lat2 = M6_LAT2
		m6_seg = M6_SEG
		base_p0 = rpos0[0]
		blast = [-258, -258, -258, -258, -258, -258, -258, -258]
		sst = [0, 1, 2, 3, 4, 5, 6, 7]
		slen = [1, 1, 1, 1, 1, 1, 1, 1]
		smode = [0, 0, 0, 0, 0, 0, 0, 0]
		skind = [0, 0, 0, 0, 0, 0, 0, 0]
		sdir = [base_d[0], base_d[1], base_d[2], base_d[3], base_d[4], base_d[5], base_d[6], base_d[7]]
		spos = [base_p0, base_p0, base_p0, base_p0, base_p0, base_p0, base_p0, base_p0]
		ssuf = [base_s[0], base_s[1], base_s[2], base_s[3], base_s[4], base_s[5], base_s[6], base_s[7]]
		n_ch = len(ch_h)
		for q_i in range(n_ch - 1 - k, n_ch - 1):
			blast[m6_seg[ch_h[q_i] % 256]] = ht_off + q_i
		hx = PX[ch]
		hy = PY[ch]
		if hx < 8:
			seg = hy // 4
			i = base_p0[(7 - hx) * 4 + (hy - 4 * seg)]
		else:
			sb = hy // 4
			seg = 7 - sb
			i = base_p0[(hx - 8) * 4 + (4 * sb + 3 - hy)]
		fr = False
		ktm1 = DINO_KT - 1
		if ch != ca:
			nxt = (PX[ca], PY[ca])
			k -= 1
		while True:
			if last or k >= ktm1:
				move(sdir[seg][i])
				break
			k += 1
			ax = nxt[0]
			ay = nxt[1]
			ab = abt[ax][ay]
			la0 = la0t[ax][ay]
			sa = sst[ab]
			ia = -1
			if sa == seg:
				sk = skind[sa]
				if sk == 0:
					ia = spos[sa][la0]
					if fr and ia > i:
						bid = dv0[smode[seg]][i]
						if bid >= 0:
							m2 = tb0[bid][la0]
							rp = rpos0[m2]
							ia2 = rp[la0]
							if ia2 < ia:
								smode[seg] = m2
								sdir[seg] = rdir0[seg][m2]
								ssuf[seg] = rsuf0[seg][m2]
								spos[seg] = rp
								ia = ia2
				elif sk < 0:
					sl_sa = slen[sa]
					if sa < 4:
						la = acxt[ax][ay] * (4 * sl_sa) + (ay - 4 * sa)
					else:
						la = acxt[ax][ay] * (4 * sl_sa) + (4 * (7 - sa) + 3 - ay)
					ia = spos[sa][la]
					if fr and ia > i:
						jn_s = sl_sa - 1
						bid = dvs[jn_s][smode[seg]][i]
						if bid >= 0:
							m2 = tbs[jn_s][bid][la]
							rp = rpos[jn_s][m2]
							ia2 = rp[la]
							if ia2 < ia:
								smode[seg] = m2
								sdir[seg] = rdir_by[seg][jn_s][m2]
								ssuf[seg] = rsuf_by[seg][jn_s][m2]
								spos[seg] = rp
								ia = ia2
				else:
					if sk <= 2:
						cla = cla4t[ax][ay]
					else:
						cla = cla8t[ax][ay]
					ia = spos[sa][cla]
					if fr and ia > i:
						ct = (sk - 1) // 2
						bid = dvc[ct][smode[seg]][i]
						if bid >= 0:
							m2 = tbc[ct][bid][cla]
							rp = cpos[ct][m2]
							ia2 = rp[cla]
							if ia2 < ia:
								smode[seg] = m2
								sdir[seg] = cdir[sk - 1][m2]
								ssuf[seg] = csuf[sk - 1][m2]
								spos[seg] = rp
								ia = ia2
			while seg != sa or (ia >= 0 and i > ia):
				D = sdir[seg]
				sl = slen[seg]
				if i == 0:
					for q in D:
						move(q)
					t += 32 * sl
				else:
					for q in D[i:bte[i]]:
						move(q)
					for q in ssuf[seg][bti[i]]:
						move(q)
					t += 32 * sl - i
				tm1 = t - 1
				blast[seg] = tm1
				if sl > 1:
					blast[mod8[seg + 1]] = tm1
					if sl == 3:
						blast[mod8[seg + 2]] = tm1
				seg = mod8[seg + sl]
				i = 0
				fr = False
				p = pair2[seg][ab]
				if p == 0 and slen[seg] == 1:
					if blast[seg] < t + 1 - k:
						bm = bm0t[ax][ay]
						smode[seg] = bm
						sdir[seg] = rdir0[seg][bm]
						ssuf[seg] = rsuf0[seg][bm]
						spos[seg] = rpos0[bm]
						sa = seg
						ia = ia0t[ax][ay]
						fr = True
				elif p >= 0:
					ck = 0
					bm = 0
					if p >= 10:
						ck = p - 9
						if ck <= 2:
							cla = cla4t[ax][ay]
							bm = cbest[0][cla]
						else:
							cla = cla8t[ax][ay]
							bm = cbest[(ck - 1) // 2][cla]
					if bm >= 0:
						end_span = mod8[sa - seg + 8] + slen[sa]
						if end_span <= 7:
							low = t + 1 - k
							free = True
							for off in range(end_span):
								if blast[mod8[seg + off]] >= low:
									free = False
									break
							if free:
								for off in range(end_span):
									b = mod8[seg + off]
									if slen[b] != 1 or sst[b] != b or smode[b] != 0:
										sst[b] = b
										slen[b] = 1
										smode[b] = 0
										skind[b] = 0
										sdir[b] = base_d[b]
										ssuf[b] = base_s[b]
										spos[b] = base_p0
								if ck == 0:
									if p == 1:
										la = lat1[ax][ay]
									elif p == 2:
										la = lat2[ax][ay]
									else:
										la = la0
									bm = best_mt[p][la]
									slen[seg] = p + 1
									smode[seg] = bm
									if p > 0:
										skind[seg] = -1
									else:
										skind[seg] = 0
									sdir[seg] = rdir_by[seg][p][bm]
									ssuf[seg] = rsuf_by[seg][p][bm]
									sp = rpos[p][bm]
									spos[seg] = sp
									if p > 0:
										for off in range(p + 1):
											sst[seg + off] = seg
									sa = seg
									ia = sp[la]
									fr = True
								else:
									ct = (ck - 1) // 2
									clen = 2
									if ct > 0:
										clen = 3
									slen[seg] = clen
									smode[seg] = bm
									skind[seg] = ck
									sdir[seg] = cdir[ck - 1][bm]
									ssuf[seg] = csuf[ck - 1][bm]
									sp = cpos[ct][bm]
									spos[seg] = sp
									for off in range(clen):
										sst[mod8[seg + off]] = seg
									sa = seg
									ia = sp[cla]
									fr = True
				elif slen[seg] > 1:
					sl_cur = slen[seg]
					low = t + 1 - k
					free = True
					for off in range(sl_cur):
						if blast[mod8[seg + off]] >= low:
							free = False
							break
					if free:
						for off in range(sl_cur):
							b = mod8[seg + off]
							sst[b] = b
							slen[b] = 1
							smode[b] = 0
							skind[b] = 0
							sdir[b] = base_d[b]
							ssuf[b] = base_s[b]
							spos[b] = base_p0
						if sa == seg:
							sa = ab
							ia = base_p0[la0]
			if ia < 0:
				sk = skind[sa]
				if sk == 0:
					ia = spos[sa][la0]
				elif sk < 0:
					sl_sa = slen[sa]
					if sa < 4:
						la = acxt[ax][ay] * (4 * sl_sa) + (ay - 4 * sa)
					else:
						la = acxt[ax][ay] * (4 * sl_sa) + (4 * (7 - sa) + 3 - ay)
					ia = spos[sa][la]
				else:
					if sk <= 2:
						cla = cla4t[ax][ay]
					else:
						cla = cla8t[ax][ay]
					ia = spos[sa][cla]
			if ia > i:
				if ia == i + 1:
					move(sdir[seg][i])
				else:
					for q in sdir[seg][i:ia]:
						move(q)
				t += ia - i
				i = ia
			if get_entity_type() != Entities.Apple:
				break
			nxt = measure()
			if nxt == None:
				last = True
	change_hat(Hats.Straw_Hat)
	FALLS = num_items(Items.Power)
	SPLITS = num_items(Items.Cactus)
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
	if not DINO_BG[0]:
		dino_bg()
	DINO_KT = 1000000000
	need = DINO_GOAL - num_items(Items.Bone)
	if need > 0:
		DINO_KT = (need / lvl_mult(Unlocks.Dinosaurs)) ** 0.5 + 0.000001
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
			d = min(max_drones(), width() * get_world_size())
			spawn_node(0, d, d, (mixed_job, (c, c, {Items.Carrot: n}), (False, False)))
		else:
			mixed_round((c, c, {Items.Carrot: n}, 0))


WSB = 60000
PREP = True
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
		m = lvl_mult(Unlocks.Pumpkins)
		c = cells * 2 * m
		if num_unlocked(Unlocks.Cactus) == 2 and num_unlocked(Unlocks.Expand) >= 7:
			k = (amount - num_items(Items.Pumpkin) + cells * 6 * m - 1) // (cells * 6 * m)
			c = max(c, k * cells * m * 1.26 + 256)
		elif num_items(Items.Carrot) < c or num_unlocked(Unlocks.Expand) >= 6:
			# the seeds of every round this purchase still needs in one go: carrot passes between
			# pumpkin rounds start on a cleared field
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
			# Expand 7 is affordable: first the pumpkins for the cactus seeds after it, made here
			# on the 12x12 field (6,900 in ~5 s) instead of in a 16x16 round later (~20 s with
			# the carrots for its seeds)
			carrots_for(cells * 2 * lvl_mult(Unlocks.Pumpkins))
			pumpkin_round(e7 + PK_RES)
	elif item == Items.Weird_Substance and num_unlocked(Unlocks.Cactus) == 0:
		weird_round(amount)
	elif item == Items.Cactus or item == Items.Weird_Substance:
		pc = 2 * lvl_mult(Unlocks.Cactus)
		while num_items(Items.Pumpkin) < cells * pc:
			farm(Items.Pumpkin, cells * pc)
		# from Mazes 3 on, cactus rounds also make weird substance (an extra pass over 1 cell in 5) until
		# WSB is banked, so the last maze needs no weird round of its own
		w = item == Items.Weird_Substance or (num_unlocked(Unlocks.Mazes) >= 3 and num_items(Items.Weird_Substance) < WSB)
		R = 1
		if (not w or (num_unlocked(Unlocks.Cactus) >= 3 and num_items(Items.Weird_Substance) >= 80)) and CJ_P > 0:
			# every round this purchase needs, with the drones staying out between them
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
		seeds = need[Items.Carrot] // (lvl_mult(Unlocks.Carrots) * 10)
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
	(Unlocks.Megafarm, 2),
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
]

run_plan(PLAN)
log("done")
