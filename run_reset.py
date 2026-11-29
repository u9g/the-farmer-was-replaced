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


def short(item):
	# NEED = (current unlock's cost, the next few unlocks' cost); the current one comes first
	r = 0
	have = num_items(item) + PEND[item]
	cur = NEED[0]
	if item in cur and cur[item] > have:
		r = 10 + (cur[item] - have) / cur[item]
	look = NEED[1]
	if item in look and look[item] > have:
		r += (look[item] - have) / look[item]
	return r


def choose(even):
	best = Entities.Grass
	bs = short(Items.Hay)
	if num_unlocked(Unlocks.Plant) > 0:
		s = max(short(Items.Wood), short(Items.Weird_Substance))
		if s > bs:
			if num_unlocked(Unlocks.Trees) == 0:
				bs = s
				best = Entities.Bush
			elif even:
				bs = s
				best = Entities.Tree
	if num_unlocked(Unlocks.Carrots) > 0:
		s = short(Items.Carrot)
		if s > bs:
			c = get_cost(Entities.Carrot)
			ok = True
			for it in c:
				if num_items(it) < c[it]:
					ok = False
			if ok:
				best = Entities.Carrot
	return best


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

def tend_fm_blk(pos, cdef, x0, x1, y0, y1):
	e = get_entity_type()
	w = pos in WANT
	if e != None and e != Entities.Grass and not can_harvest():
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
				if cp[0] >= x0 and cp[0] < x1 and cp[1] >= y0 and cp[1] < y1 and cp != pos and not (cp in WANT):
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
		if cp[0] >= x0 and cp[0] < x1 and cp[1] >= y0 and cp[1] < y1 and cp != pos:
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
	pts = []
	par = []
	ds = []
	for t in range(N):
		pts.append((px[t], py[t]))
		par.append((px[t] + py[t]) % 2)
		u = (t + 1) % N
		dx = px[u] - px[t]
		dy = py[u] - py[t]
		if dx == 1 and dy == 0:
			ds.append(East)
		elif dx == -1 and dy == 0:
			ds.append(West)
		elif dy == 1 and dx == 0:
			ds.append(North)
		elif dy == -1 and dx == 0:
			ds.append(South)
		else:
			ds.append(None)
	go_n(px[0], py[0], n)
	j = 0
	global F_CE
	global F_CO
	while True:
		if lp and j > 0:
			done = True
			for it in goal:
				if num_items(it) < goal[it]:
					done = False
			if done or num_items(Items.Power) < LP_PW:
				return (0, True)
		for it in PEND:
			PEND[it] = 0
		p3 = choose3()
		ce = p3[0]
		co = p3[1]
		F_CE = ce
		F_CO = co
		cs = [ce, co]
		for q in range(N):
			tend_fm_blk(pts[q], cs[par[q]], x0, x1, y0, y1)
			mv = ds[q]
			if mv != None:
				move(mv)
			else:
				u = (q + 1) % N
				go_n(px[u], py[u], n)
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
	if POLY and d >= 16 and not flags[0] and not flags[1]:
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
	# my columns walked as one closed loop (up the first column, then a snake back down the
	# others): every cell once a lap with no steps back west; segment k is cells k*n..k*n+n-1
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
	pts = []
	par = []
	ds = []
	N = m * n
	for t in range(N):
		pts.append((px[t], py[t]))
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
	if not fm:
		for ct in [Entities.Carrot, Entities.Tree, Entities.Bush, Entities.Grass]:
			YLD[ct] = yield_of(ct)
	j = 0
	t = k * n
	go_n(px[t], py[t], n)
	while True:
		if lp and j > 0:
			if pi >= 0:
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
				if k == 0 and num_items(Items.Power) < LP_PW:
					return (k, POLY)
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
		if POLY and NV[2] >= 100000 and NV[6] == 0 and num_items(Items.Hay) < 10000:
			co = Entities.Grass
		if ce == co and not POLY and FL[0]:
			if ce == Entities.Grass and FL[2]:
				ce = Entities.Tree
			elif ce == Entities.Grass:
				co = Entities.Bush
			else:
				co = Entities.Grass
		cs = [ce, co]
		if fm:
			for q in range(t, t + n):
				pos = pts[q]
				e = get_entity_type()
				w_in = pos in WANT
				if e != None and e != Entities.Grass and not can_harvest():
					if not w_in or WANT[pos][0] == e:
						move(ds[q])
						continue
				if e != None:
					harvest()
				if pos in REQ:
					rc = REQ.pop(pos)
					if rc in WANT and WANT[rc][1] == pos:
						WANT.pop(rc)
				if w_in:
					c = WANT[pos][0]
				else:
					c = cs[par[q]]
				planted = True
				if c == Entities.Grass:
					if get_ground_type() == Grounds.Soil:
						plant(Entities.Grass)
				else:
					if c == Entities.Carrot and get_ground_type() != Grounds.Soil:
						till()
					if not plant(c):
						planted = False
					else:
						PEND[IT[c]] += YLD[c]
						if not w_in and get_water() < WM_LO and num_items(Items.Water) >= 1:
							use_item(Items.Water)
				if planted:
					if w_in:
						if c == ce or c == co or (c == Entities.Bush and ce == Entities.Tree):
							comp = get_companion()
							if comp != None:
								cp = comp[1]
								if cp[0] >= c0_col and cp[0] < c1_col and cp != pos and not (cp in WANT):
									if comp[0] != Entities.Tree or ce != Entities.Tree or (cp[0] + cp[1]) % 2 == 0:
										WANT[cp] = (comp[0], pos)
										REQ[pos] = cp
					else:
						for r2 in range(rrk):
							comp = get_companion()
							if comp == None:
								break
							cp = comp[1]
							if cp[0] >= c0_col and cp[0] < c1_col and cp != pos:
								if comp[0] != Entities.Tree or ce != Entities.Tree or (cp[0] + cp[1]) % 2 == 0:
									WANT[cp] = (comp[0], pos)
									REQ[pos] = cp
									break
							if r2 == rrk - 1 or (c == Entities.Grass and get_ground_type() != Grounds.Soil):
								break
							harvest()
							if c != Entities.Grass or get_ground_type() == Grounds.Soil:
								if not plant(c):
									break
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
				if c == Entities.Grass:
					if get_ground_type() == Grounds.Soil:
						till()
				else:
					if c == Entities.Carrot and get_ground_type() != Grounds.Soil:
						till()
					if plant(c):
						PEND[IT[c]] += YLD[c]
						if c == Entities.Tree or c == Entities.Carrot:
							wt = get_water()
							if (wt < WT_LO and num_items(Items.Water) >= 1) or (wt < 0.5 and num_items(Items.Water) >= 4):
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


def sh(have, c, l):
	r = 0
	if c > have:
		r = 10 + (c - have) / c
	if l > have:
		r += (l - have) / l
	return r


def third(ce, co):
	# the most needed crop type that is neither ce nor co (co if nothing else is needed)
	best = co
	bs = 0
	have = [ce, co]
	if Entities.Grass not in have:
		s = sh(num_items(Items.Hay) + PEND[Items.Hay], NV[0], NV[1])
		if s > bs:
			bs = s
			best = Entities.Grass
	if FL[0] and not (Entities.Bush in have or Entities.Tree in have):
		s = sh(num_items(Items.Wood) + PEND[Items.Wood], NV[2], NV[3])
		if s > bs:
			bs = s
			best = Entities.Bush
			if FL[2] and ce != Entities.Tree:
				best = Entities.Tree
	if FL[3] and Entities.Carrot not in have:
		s = sh(num_items(Items.Carrot) + PEND[Items.Carrot], NV[6], NV[7])
		if s > bs and num_items(Items.Wood) >= FL[4] and num_items(Items.Hay) >= FL[5]:
			best = Entities.Carrot
	return best


def need_vars():
	# what choose3() reads instead of NEED and num_unlocked, set once per round
	global NV
	global FL
	cur = NEED[0]
	look = NEED[1]
	NV = []
	for it in [Items.Hay, Items.Wood, Items.Weird_Substance, Items.Carrot]:
		for d in [cur, look]:
			if it in d:
				NV.append(d[it])
			else:
				NV.append(0)
	c = get_cost(Entities.Carrot)
	FL = [num_unlocked(Unlocks.Plant) > 0, NV[4] > 0 or NV[5] > 0, num_unlocked(Unlocks.Trees) > 0, num_unlocked(Unlocks.Carrots) > 0, c[Items.Wood], c[Items.Hay]]


NV = []
FL = []


def choose3():
	be = Entities.Grass
	bo = be
	sd = 0
	chv = -1
	if POLY and NV[6] > 0:
		chv = num_items(Items.Carrot) + PEND[Items.Carrot]
		if NV[6] > chv:
			sd = (NV[6] - chv) // 8
	hay = num_items(Items.Hay)
	hv = hay + PEND[Items.Hay]
	c0 = NV[0]
	l0 = NV[1]
	if sd > 0:
		if hay < FL[5] * 40:
			c0 += sd
		else:
			l0 += sd
	bs = 0
	if c0 > hv:
		bs = 10 + (c0 - hv) / c0
	if l0 > hv:
		bs += (l0 - hv) / l0
	so = bs
	wood = 0
	if FL[0]:
		wood = num_items(Items.Wood)
		hv = wood + PEND[Items.Wood]
		c0 = NV[2]
		l0 = NV[3]
		if sd > 0:
			if wood < FL[4] * 40:
				c0 += sd
			else:
				l0 += sd
		s = 0
		if c0 > hv:
			s = 10 + (c0 - hv) / c0
		if l0 > hv:
			s += (l0 - hv) / l0
		if FL[1]:
			hv = num_items(Items.Weird_Substance) + PEND[Items.Weird_Substance]
			s2 = 0
			if NV[4] > hv:
				s2 = 10 + (NV[4] - hv) / NV[4]
			if NV[5] > hv:
				s2 += (NV[5] - hv) / NV[5]
			if s2 > s:
				s = s2
		if s > bs:
			bs = s
			if FL[2]:
				be = Entities.Tree
			else:
				so = s
				be = Entities.Bush
				bo = be
	if FL[3] and wood >= FL[4] and hay >= FL[5]:
		if chv < 0:
			chv = num_items(Items.Carrot) + PEND[Items.Carrot]
		s = 0
		if NV[6] > chv:
			s = 10 + (NV[6] - chv) / NV[6]
		if NV[7] > chv:
			s += (NV[7] - chv) / NV[7]
		if s > bs:
			be = Entities.Carrot
		if s > so:
			bo = Entities.Carrot
	return (be, bo)


YC = {Entities.Grass: 0}
IT = {Entities.Carrot: Items.Carrot, Entities.Grass: Items.Hay, Entities.Bush: Items.Wood, Entities.Tree: Items.Wood}


def mz_serve_1d(goal, per, cost, g0):
	# ultra-lean 1-drone server (Maze #1): zero multi-drone checks
	global MZ_CUR
	n = MZ_N
	dd = DD
	dirs = DIRS
	bk = BACK
	pd = MZ_PD
	dp = MZ_DP
	lim = g0 + 300 * per
	cur = MZ_CUR
	while True:
		t = measure()
		if t == None:
			MZ_CUR = cur
			if num_items(Items.Gold) >= goal:
				return 0
			return 1
		c = t[0] + t[1] * n
		a = cur
		b = c
		da = dp[a]
		db = dp[b]
		up = []
		down = []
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
		for k in up:
			move(dirs[k])
		for i in range(len(down) - 1, -1, -1):
			move(dirs[down[i]])
		cur = c
		if num_items(Items.Gold) >= goal:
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
	t = measure()
	if t == None or not ((t[0] + t[1] * n) in own):
		mz_walk(cur, home, 9999)
		cur = home
	last = -1
	seen = 0
	adopt = -1
	pend_wk = []
	pref_c = -1
	pref_t = None
	while True:
		if MZ_MD > 0:
			if MZ_BUY > 0 and MZ_ME == 0 and num_items(Items.Gold) >= MZ_BUY:
				unlock(Unlocks.Megafarm)
				log("MZ bought " + str(num_unlocked(Unlocks.Megafarm)))
			if max_drones() > MZ_MD:
				MZ_CUR = cur
				return 3
		if pref_c >= 0:
			c = pref_c
			t = pref_t
			pref_c = -1
		else:
			t = measure()
			if t == None:
				MZ_CUR = cur
				if num_items(Items.Gold) >= goal:
					return 0
				return 1
			c = t[0] + t[1] * n
		go_for = False
		adj_k = -1
		if c != last:
			last = c
			if num_items(Items.Gold) > lim:
				MZ_CUR = cur
				return 1
			if c in own:
				go_for = True
			else:
				seen = get_time()
				# O(1) 1-step adjacent grab (even across borders or when cur != home)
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
						MZ_LAZY = False
						MZ_PATH = mz_paths(home)
						paths = MZ_PATH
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
						while j < len(q):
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
						pend_wk = []
					if num_items(Items.Gold) >= goal:
						return 0
					go_for = cur == home and c in paths and len(paths[c]) <= race
		elif MZ_LOST > 0 and not (c in known) and (c % n) * MZ_GX // n + ((c // n) * MZ_GY // n) * MZ_GX == MZ_ME:
			deadline = seen + MZ_LOST
			while c == last and get_time() < deadline:
				t = measure()
				if t == None:
					c = -2
				else:
					c = t[0] + t[1] * n
			if c == last:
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
			elif c >= 0:
				pref_c = c
				pref_t = t
		elif c in known:
			deadline = seen + MZ_RESCUE
			is_early = seen < MZ_UP + MZ_EARLY
			if is_early:
				deadline = seen + MZ_RESCUE_E
			while c == last and get_time() < deadline:
				t = measure()
				if t == None:
					c = -2
				else:
					c = t[0] + t[1] * n
			go_for = c == last
			if go_for and MZ_ADOPT > 0 and not is_early and c in MZ_ADJ:
				adopt = c
			elif not go_for and c >= 0:
				pref_c = c
				pref_t = t
		else:
			while c == last:
				t = measure()
				if t == None:
					c = -2
				else:
					c = t[0] + t[1] * n
			if c >= 0:
				pref_c = c
				pref_t = t
		if go_for:
			aborted = False
			abt_t = None
			abt_y = -1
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
				if not (c in own):
					# racing: abort immediately if another drone solves c first
					x = cur
					step = 0
					for k in pc:
						if step > 0:
							t2 = measure()
							if t2 == None:
								aborted = True
								break
							y2 = t2[0] + t2[1] * n
							if y2 != c:
								aborted = True
								abt_t = t2
								abt_y = y2
								break
						move(dirs[k])
						x += dd[k]
						step += 1
					cur = x
				else:
					for k in pc:
						move(dirs[k])
					cur = c
			elif MZ_VIA and cur in paths and c in paths:
				p = paths[cur]
				q = paths[c]
				j = 0
				m = min(len(p), len(q))
				while j < m and p[j] == q[j]:
					j += 1
				if not (MZ_SC and mz_walk(cur, c, len(p) + len(q) - 2 * j)):
					if not (c in own):
						x = cur
						step = 0
						for i in range(len(p) - 1, j - 1, -1):
							if step > 0:
								t2 = measure()
								if t2 == None:
									aborted = True
									break
								y2 = t2[0] + t2[1] * n
								if y2 != c:
									aborted = True
									abt_t = t2
									abt_y = y2
									break
							k = p[i]
							move(rdirs[k])
							x -= dd[k]
							step += 1
						if not aborted:
							for i in range(j, len(q)):
								if step > 0:
									t2 = measure()
									if t2 == None:
										aborted = True
										break
									y2 = t2[0] + t2[1] * n
									if y2 != c:
										aborted = True
										abt_t = t2
										abt_y = y2
										break
								k = q[i]
								move(dirs[k])
								x += dd[k]
								step += 1
						cur = x
					else:
						for i in range(len(p) - 1, j - 1, -1):
							move(rdirs[p[i]])
						for i in range(j, len(q)):
							move(dirs[q[i]])
						cur = c
				else:
					cur = c
			else:
				mz_walk(cur, c, 9999)
				cur = c
			if aborted:
				if abt_y >= 0 and abt_y in own:
					pref_c = abt_y
					pref_t = abt_t
				elif cur in paths and cur != home:
					p = paths[cur]
					x = cur
					got = False
					if not (x in prb) or len(prb[x]) > 0:
						got = mz_try(x)
					wk = [x]
					for i in range(len(p) - 1, -1, -1):
						t2 = measure()
						if t2 != None:
							y = t2[0] + t2[1] * n
							if y in own:
								pref_c = y
								pref_t = t2
								break
						else:
							break
						k = p[i]
						move(rdirs[k])
						x -= dd[k]
						wk.append(x)
						if not (x in prb) or len(prb[x]) > 0:
							if mz_try(x):
								got = True
					if got:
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
			if adopt >= 0:
				mz_adopt(adopt)
				adopt = -1
			if not ok:
				g = num_items(Items.Gold)
				if (g >= lim or num_items(Items.Weird_Substance) < cost) and get_entity_type() == Entities.Treasure:
					harvest()
					if num_items(Items.Gold) > g:
						MZ_CUR = cur
						return 2
			nxt = -1
			nt = None
			if ok:
				nt = measure()
				while nt != None and nt[0] + nt[1] * n == c:
					nt = measure()
				if nt != None:
					nxt = nt[0] + nt[1] * n
			if nxt in own:
				pref_c = nxt
				pref_t = nt
			elif adj_k >= 0 and not (c in paths):
				move(rdirs[adj_k])
				cur = prev_cur
			elif c in paths:
				p = paths[c]
				x = c
				got = False
				if not (x in prb) or len(prb[x]) > 0:
					got = mz_try(x)
				wk = [x]
				brk = False
				lp1 = len(p) - 1
				for i in range(lp1, -1, -1):
					if i < lp1:
						t2 = measure()
						if t2 != None:
							y = t2[0] + t2[1] * n
							if y != nxt and y in own:
								brk = True
								pref_c = y
								pref_t = t2
								break
						else:
							brk = True
							break
					k = p[i]
					move(rdirs[k])
					x -= dd[k]
					wk.append(x)
					if not (x in prb) or len(prb[x]) > 0:
						if mz_try(x):
							got = True
				if got:
					if brk:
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


def pw_item(e):
	if e == Entities.Carrot:
		return Items.Carrot
	if e == Entities.Grass:
		return Items.Hay
	return Items.Wood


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


def pw_make(e, t):
	# make the entity here type t (t is never None)
	if e == t:
		return
	if t == Entities.Grass:
		if e != None:
			harvest()
		if get_ground_type() == Grounds.Soil:
			plant(Entities.Grass)
		return
	if e != None and e != Entities.Grass:
		harvest()
	if t == Entities.Carrot and get_ground_type() != Grounds.Soil:
		till()
	plant(t)


def mz_kidq(goal, per, cost, g0, park, q, w):
	global MZ_MD
	MZ_MD = max_drones()
	if q > 1:
		mz_splitq(goal, per, cost, g0, park, q)
	else:
		mz_park()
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


def mixed_seg(i, d, need, flags):
	# mixed_job for more drones than columns: drone i tends cells i*N//d.. of the whole field's
	# snake path (up column 0, down column 1, ...) and claims companions only inside that stretch
	# (PW_C0[0]..PW_C1[0] as path indices)
	global NEED
	global POLY
	NEED = need
	POLY = True
	for k in PEND:
		PEND[k] = 0
	n = get_world_size()
	w = width()
	N = w * n
	lo = i * N // d
	hi = (i + 1) * N // d
	PW_C0[0] = lo
	PW_C1[0] = hi
	COLS[0] = 0
	COLS[1] = w
	cx = -1
	cs = []
	need_vars()
	todo = range(lo, hi)
	if len(need) > 2:
		# whole passes until the goal is on hand, checked every column
		todo = []
		for k in range(40):
			for t in range(lo, hi):
				todo.append(t)
	for t in todo:
		if t == lo or t % n == 0:
			if len(need) > 2 and num_items(Items.Carrot) >= need[2][Items.Carrot]:
				break
			if t == lo:
				cx = -1
				for k in PEND:
					PEND[k] = 0
		x = t // n
		y = t % n
		if x % 2 == 1:
			y = n - 1 - y
		if x != cx:
			cx = x
			go_n(x, y, n)
			p3 = choose3()
			ce = p3[0]
			co = p3[1]
			if x % 2 == 0:
				cs = [ce, co]
			else:
				cs = [co, ce]
		mixed_cell(False, flags[1], cs[y % 2])
		if t < hi - 1 and (t + 1) // n == x:
			if x % 2 == 0:
				move(North)
			else:
				move(South)
	PW_C1[0] = 0
	return 0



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


def bd_settle(k, a, f, b, dfr, LO, UP, MX, path, wf):
	# insert cell k: fix it against the cells already in place. Planting forwards (dfr False) those
	# are the indices up to k; on the walk back (dfr True) the indices from k to b - 1 and those
	# before f. A mixed cell's neighbours all lie in its own stretch (cuts are between pure cells).
	# A swap moves a pure cell's value the safe way; a mixed cell can be broken on one side only
	# (the side it moved towards), so it goes back on the work list for that side.
	# 0: lower, 1: upper, 2: both. wf: the stretch's weird flags (index - a), or None
	work = [(k, 2)]
	cur = k
	while len(work) > 0:
		it = work.pop()
		c = it[0]
		sd = it[1]
		if c != cur:
			if abs(path[cur][0] - path[c][0]) + abs(path[cur][1] - path[c][1]) == 1:
				move(step_dir(path[cur][0], path[cur][1], path[c][0], path[c][1]))
			else:
				go(path[c][0], path[c][1])
			cur = c
		v = measure()
		bd = None
		bq = -1
		bv = 0
		bl = False
		if sd != 1:
			for e in LO[c]:
				q = e[1]
				if (dfr and ((q >= k and q < b) or q < f)) or (not dfr and q <= k):
					w = measure(e[0])
					if w - v > bv:
						bv = w - v
						bd = e[0]
						bq = q
						bl = True
		if sd != 0:
			for e in UP[c]:
				q = e[1]
				if (dfr and ((q >= k and q < b) or q < f)) or (not dfr and q <= k):
					w = measure(e[0])
					if v - w > bv:
						bv = v - w
						bd = e[0]
						bq = q
						bl = False
		if bd != None:
			swap(bd)
			if wf != None:
				t = wf[c - a]
				wf[c - a] = wf[bq - a]
				wf[bq - a] = t
			# swapped with a lower neighbour: this cell got bigger (check its uppers), the
			# neighbour smaller (check its lowers); the other way round for an upper one
			if bl:
				if MX[bq]:
					work.append((bq, 0))
				if MX[c]:
					work.append((c, 1))
			else:
				if MX[bq]:
					work.append((bq, 1))
				if MX[c]:
					work.append((c, 0))
	if cur != k:
		go_n(path[k][0], path[k][1], get_world_size())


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
SUN_MINP = 7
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
	if num_unlocked(Unlocks.Mazes) >= 4:
		minp = SUN_MINP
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
		y0 = bj * n // gy
		y1 = (bj + 1) * n // gy
		for x in range(bx * w // gx, (bx + 1) * w // gx):
			if (x - bx * w // gx) % 2 == 0:
				for y in range(y0, y1):
					cl.append((x, y))
			else:
				for y in range(y1 - 1, y0 - 1, -1):
					cl.append((x, y))
		if b > 0 and len(cl) > b:
			cl = cl[:b]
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
		t = get_time() + 8.1 / (1 + 4.0 * w_cur)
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
	if d > w and cx % 2 == 1:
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
	if num_unlocked(Unlocks.Dinosaurs) > 0 or num_unlocked(Unlocks.Mazes) >= 4:
		w_r = SUN_WRES
	if w_av <= w_r + 12 and d == 2:
		wet = [2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	else:
		av = w_av - w_r
		if av < 0:
			av = 0
		if av >= nf * 0.8:
			g_t = 1.62
		elif av >= nf * 0.45:
			g_t = 2.15
		elif av >= nf * 0.2:
			g_t = 2.9
		else:
			g_t = 3.8
		w_fl = 0.0
		if d >= 16 and num_unlocked(Unlocks.Dinosaurs) == 0 and av >= nf * 2.2:
			w_fl = 0.5
		wet = [3, g_t, w_r, w_fl]
	res = spawn_node(0, d, d, (sun_plant2, wet, b))
	if SUN_DINO and SUN_TARGET == 0 and num_unlocked(Unlocks.Dinosaurs) > 0 and SN != get_world_size():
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
	t_ref = get_time()
	T = [0]
	now = t_ref + 8 * act
	ts = []
	for i in range(d):
		ts.append(now)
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
			T.append(f + SUN_SLACK * act)
		else:
			T.append(tv)
	mz = None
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
	fan(sun_cut2, 0, d, d, (plans, T, L, mz))





MZ_TPF = 0.21
SUN_PAD = 150
SUN_TARGET = 0
SUN_PART = True
SUN_PDR = 4
PW_LATE = 100
PW_MARGIN = 0.78


def mz_split0(goal, per, cost, g0, park):
	mz_splitq(goal, per, cost, g0, park, 0)


def power_mini():
	# one drone on a small farm: every cell a sunflower, then the highest cut while at least 10
	# stand (8x power each); the rest are left for the next farm pass
	n = get_world_size()
	w = width()
	sf = {}
	for i in range(w):
		for k in range(n):
			e = get_entity_type()
			pos = (get_pos_x(), get_pos_y())
			if e == Entities.Sunflower:
				sf[pos] = measure()
			else:
				if e != None:
					harvest()
				soil()
				if plant(Entities.Sunflower):
					m = measure()
					sf[pos] = m
					if m >= 12 and len(sf) >= n * w - 14 and get_water() < 0.25 and num_items(Items.Water) >= 5:
						use_item(Items.Water)
			if k < n - 1:
				move(North)
		move(East)
	while len(sf) >= PM_MIN:
		mp = None
		m = 0
		bd = 999
		cx = get_pos_x()
		cy = get_pos_y()
		for q in sf:
			v = sf[q]
			if v >= m:
				dx = (q[0] - cx) % w
				if dx > w - dx:
					dx = w - dx
				dy = (q[1] - cy) % n
				if dy > n - dy:
					dy = n - dy
				dd = dx + dy
				if v > m or dd < bd:
					m = v
					bd = dd
					mp = q
		go(mp[0], mp[1])
		if not can_harvest() and num_items(Items.Water) >= 1:
			use_item(Items.Water)
		while not can_harvest():
			pass
		harvest()
		sf.pop(mp)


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
	if num_unlocked(Unlocks.Dinosaurs) >= 2 and num_unlocked(Unlocks.Cactus) < 3:
		lim = 1500
	elif get_world_size() >= 16 and num_unlocked(Unlocks.Dinosaurs) < 2:
		lim = 20
	elif num_unlocked(Unlocks.Dinosaurs) >= 1 or num_unlocked(Unlocks.Mazes) >= 4:
		lim = PW_LATE
	if num_items(Items.Power) < lim:
		global SUN_TARGET
		if drones() == 4 and get_world_size() == 12:
			# the 4-drone 12x12 round (before the Mazes 3 cactus and the Megafarm 3+4 maze): a
			# part round up to 1000 power instead of the whole field (~1200): fewer flowers to
			# plant and cut; the 16-drone rounds after Megafarm 4 make the rest faster
			SUN_TARGET = 1000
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


def pk_wet(i):
	if get_water() < PK_WLO and num_items(Items.Water) >= 1 + (i % 3):
		use_item(Items.Water)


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
		px = [x0, x0, x0, x0 + 1, x0 + 2, x0 + 2, x0 + 2, x0 + 1, x0 + 1]
		py = [y0, y0 + 1, y0 + 2, y0 + 2, y0 + 2, y0 + 1, y0, y0, y0 + 1]
		loop_mode = 2
	else:
		p = snake(i, d)
		px = p[0]
		py = p[1]
	L = len(px)
	seed = get_cost(Entities.Pumpkin)[Items.Carrot]
	go_n(px[0], py[0], n)
	while get_pos_x() != px[0] or get_pos_y() != py[0]:
		# a maze still stands (its walls stopped a move): cut it down from where this drone is
		e = get_entity_type()
		if e == Entities.Hedge or e == Entities.Treasure:
			harvest()
		go_n(px[0], py[0], n)
	pdir = []
	for t in range(L - 1):
		pdir.append(step_dir(px[t], py[t], px[t + 1], py[t + 1]))
	first = True
	while True:
		pk_pass(px, py, L, seed, i, n, a, pdir, first, loop_mode)
		first = False
		if a <= 1:
			return 0
		a -= 1
		if i == 0:
			# the field is one pumpkin once (0, n - 1) and (0, 0) (north of it, round the edge) match
			go_n(0, n - 1, n)
			while not (can_harvest() and measure() == measure(North)):
				pass
			harvest()
			move(North)
		else:
			# pre-position at the start of the next pass during the idle harvest wait
			if get_pos_x() != px[0] or get_pos_y() != py[0]:
				go_n(px[0], py[0], n)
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
	wwg = wg
	if n == 12 and num_unlocked(Unlocks.Megafarm) >= 4 and num_unlocked(Unlocks.Expand) == 6:
		wwg = 150
	if first:
		for t in range(L):
			e = get_entity_type()
			if e != e_pk:
				if e == e_dp:
					if num_items(i_car) < seed:
						return 0
					plant(e_pk)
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
			if num_items(i_car) < seed:
				return 0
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
			move(West)
		else:
			move(South)
			move(West)
		nt = []
		for t in range(L):
			e = get_entity_type()
			if e == e_pk:
				if not can_harvest():
					nt.append(t)
			else:
				if e == None and a > 0 and num_items(Items.Pumpkin) > p0:
					return 0
				if num_items(i_car) < seed:
					return 0
				if e != e_dp:
					if e != None:
						harvest()
					if get_ground_type() != g_soil:
						till()
				plant(e_pk)
				pk_wet2(i)
				nt.append(t)
			if t < Lm1:
				move(pdir[t])
		todo = nt
		at = Lm1
		pn = 1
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
			if t == at + 1:
				move(pdir[at])
			else:
				go_n(px[t], py[t], n)
			at = t
			while True:
				e = get_entity_type()
				if e == e_pk:
					if can_harvest():
						break
					if fert and num_items(i_frt) >= wg:
						use_item(i_frt)
						continue
					if not alone:
						nt.append(t)
						break
				else:
					if e == None and a > 0 and num_items(Items.Pumpkin) > p0:
						break
					if e != e_dp and e != None:
						harvest()
					if num_items(i_car) < seed:
						return 0
					if get_ground_type() != g_soil:
						till()
					plant(e_pk)
					pk_wet2(i)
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
	if PK_PERS and ((d >= PK_PERS_MIN and n >= 6) or (d >= 2 and n >= 8)):
		# several rounds with the same drones: drone 0 harvests once the field has merged and
		# the others replant as soon as their cells are cut
		per = n * n * 6 * lvl_mult(Unlocks.Pumpkins)
		pc = PK_PERS_C
		if n >= 16:
			pc = 1.26
		r = min((goal - num_items(Items.Pumpkin) + per - 1) // per, num_items(Items.Carrot) // (n * n * get_cost(Entities.Pumpkin)[Items.Carrot] * pc))
	if r >= 2:
		fan(pk_job, 0, d, d, r)
	else:
		fan(pk_job, 0, d, d, 0)
	if get_entity_type() == Entities.Pumpkin:
		harvest()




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

BANDS = {}
BD_OFF = 0
BD_GROW = 1.0


def bd_cuts():
	# n * 1000 + drones: (first cell of each stretch, cells fixed on the walk back). A function, so
	# the table costs nothing until the first cactus round
	return {12004: ([0, 24, 44, 72, 97], [9, 14, 5, 5]), 12008: ([0, 10, 20, 37, 53, 65, 73, 87, 97], [5, 4, 7, 5, 10, 2, 5, 5]), 16008: ([0, 20, 43, 66, 88, 112, 134, 159, 172], [8, 13, 15, 10, 8, 8, 8, 7]), 16016: ([0, 10, 19, 33, 46, 53, 69, 82, 97, 110, 126, 139, 146, 153, 159, 166, 172], [8, 3, 8, 11, 1, 14, 8, 13, 8, 14, 8, 5, 1, 4, 1, 1])}


def bd_cells(n, s):
	# the band on diagonals s and s + 1, as a staircase from the top-left end
	r = []
	for i in range(n):
		if 0 <= s + 1 - i and s + 1 - i < n:
			r.append((i, s + 1 - i))
		if 0 <= s - i and s - i < n:
			r.append((i, s - i))
	return r


def bd_path(n, o):
	# the snake: bands on s = o - 3, o, o + 3, ..., every other one walked backwards, each joined
	# to the next by a connector on s + 2 (dropping up to two cells at the band ends to reach it)
	path = []
	j = 0
	ps = 0
	s = o - 3
	while s <= 2 * n - 2:
		b = bd_cells(n, s)
		if len(b) > 0:
			if j % 2 == 1:
				r = []
				for k in range(len(b) - 1, -1, -1):
					r.append(b[k])
				b = r
			if len(path) == 0:
				path = b
			else:
				best = None
				for da in range(3):
					for db in range(3):
						if da < len(path) and db < len(b):
							E = path[len(path) - 1 - da]
							F = b[db]
							if E[0] + E[1] == ps + 1 and F[0] + F[1] == ps + 3:
								for C in [(E[0] + 1, E[1]), (E[0], E[1] + 1)]:
									if C[0] < n and C[1] < n and abs(C[0] - F[0]) + abs(C[1] - F[1]) == 1:
										if best == None or da + db < best[0]:
											best = (da + db, da, db, C)
				if best == None:
					return path
				for _ in range(best[1]):
					path.pop()
				path.append(best[3])
				for k in range(best[2], len(b)):
					path.append(b[k])
			ps = s
			j += 1
		s += 3
	return path


def bd_plan(n, d):
	# (path, F, B, NB, MX, (cuts, walk backs), SP, LW, SQ, LO, UP), built once per size
	key = n * 1000 + d
	if key in BANDS:
		return BANDS[key]
	path = bd_path(n, BD_OFF)
	L = len(path)
	idx = {}
	for k in range(L):
		idx[path[k]] = k
	F = [None]
	B = [None]
	NB = []
	MX = []
	for k in range(L):
		x = path[k][0]
		y = path[k][1]
		if k < L - 1:
			F.append(step_dir(x, y, path[k + 1][0], path[k + 1][1]))
			B.append(step_dir(path[k + 1][0], path[k + 1][1], x, y))
		# neighbours: (dir, index, is_lower)
		nb = []
		lo = 0
		up = 0
		if (x, y - 1) in idx:
			nb.append((South, idx[(x, y - 1)], True))
			lo += 1
		if (x - 1, y) in idx:
			nb.append((West, idx[(x - 1, y)], True))
			lo += 1
		if (x, y + 1) in idx:
			nb.append((North, idx[(x, y + 1)], False))
			up += 1
		if (x + 1, y) in idx:
			nb.append((East, idx[(x + 1, y)], False))
			up += 1
		NB.append(nb)
		MX.append(lo > 0 and up > 0)
	cuts = bd_cuts()
	if key in cuts:
		cut = cuts[key]
	else:
		# even stretches, cut away from mixed cells and their neighbours, nothing deferred
		near = []
		for k in range(L):
			near.append(MX[k])
		for k in range(L):
			if MX[k]:
				for e in NB[k]:
					near[e[1]] = True
		cs = [0]
		cm = []
		for i in range(1, d):
			t = i * L // d
			k = t
			while k < L - 1 and (near[k] or near[k - 1]):
				k += 1
			k2 = t
			while k2 > 1 and (near[k2] or near[k2 - 1]):
				k2 -= 1
			if t - k2 < k - t and not (near[k2] or near[k2 - 1]):
				k = k2
			if k <= cs[len(cs) - 1]:
				k = cs[len(cs) - 1] + 1
			cs.append(k)
			cm.append(0)
		cs.append(L)
		cm.append(0)
		cut = (cs, cm)
	# SP / SQ: a pure cell whose only neighbour fixed before it is the previous cell (planting
	# forwards) / the next cell (walking back), neither mixed: one compare-and-swap with it.
	# LW: is cell k + 1 an upper neighbour of cell k? LO / UP: lower / upper neighbours (dir, index)
	SP = []
	SQ = []
	LW = []
	LO = []
	UP = []
	for k in range(L):
		ear = []
		lat = []
		lo = []
		up = []
		lw = False
		for e in NB[k]:
			if e[1] < k:
				ear.append(e)
			else:
				lat.append(e)
			if e[2]:
				lo.append((e[0], e[1]))
			else:
				up.append((e[0], e[1]))
			if e[1] == k + 1:
				lw = not e[2]
		sp = None
		if not MX[k] and len(ear) == 1 and ear[0][1] == k - 1 and not MX[k - 1]:
			sp = (ear[0][0], ear[0][2])
		sq = None
		if not MX[k] and len(lat) == 1 and lat[0][1] == k + 1 and not MX[k + 1]:
			sq = (lat[0][0], lat[0][2])
		SP.append(sp)
		SQ.append(sq)
		LW.append(lw)
		LO.append(lo)
		UP.append(up)
	plan = (path, F, B, NB, MX, cut, SP, LW, SQ, LO, UP)
	BANDS[key] = plan
	return plan


def cactus3_job(i, d, a):
	# Band layout: the antidiagonals x + y = 3 mod 4 stay empty but for one connector cell each
	# (at a field edge), so the field is a chain of 3-wide bands. In a band the low and high
	# diagonals only touch the middle one: fixing a middle cell (swap with its largest lower or
	# smallest upper neighbour until it fits) only ever improves the other cells, so one pass over
	# the middles sorts a band. Each connector, with the cells either side of it along the edge,
	# is a short chain (one cell beside it is left empty for that), sorted by one drone.
	# The tables come from cactus_round.
	n = get_world_size()
	CN = CJ_S[0]
	DR = CJ_S[1]
	JC = CJ_S[2]
	px = []
	py = []
	for g in range(CJ_S[3][i], CJ_S[3][i + 1]):
		x = g // n
		y = g % n
		if x % 2 == 1:
			y = n - 1 - y
		if CJ_S[4][i]:
			px.insert(0, x)
			py.insert(0, y)
		else:
			px.append(x)
			py.append(y)
	L = len(px)
	wd = a[0]
	R = a[1]
	w0 = num_items(Items.Weird_Substance)
	k1 = 0
	while not (((px[k1] + py[k1]) % 4 != 3 and not (px[k1], py[k1]) in DR) or (px[k1], py[k1]) in CN):
		k1 += 1
	# sunflowers on my path's empty cells (a few ballast ones with fewer than 12 petals that
	# stay, so 10 always stand)
	sfi = {}
	if a[2]:
		for k in range(L):
			x = px[k]
			y = py[k]
			if not (((x + y) % 4 != 3 and not (x, y) in DR) or (x, y) in CN):
				sfi[k] = (x + 4 * y) % 6 == 0
	is_cac = []
	is_mid = []
	is_wd = []
	fdir = []
	bdir = []
	mid_f = []
	for k in range(L):
		x = px[k]
		y = py[k]
		cc = ((x + y) % 4 != 3 and not (x, y) in DR) or (x, y) in CN
		is_cac.append(cc)
		mm = (x + y) % 4 == 1 and not (x, y) in JC and not (x, y) in DR
		is_mid.append(mm)
		is_wd.append(wd and (x + 2 * y) % 5 == 0)
		if mm:
			mid_f.append((x < n - 1 and not (x + 1, y) in DR, y < n - 1 and not (x, y + 1) in DR, x > 0 and not (x - 1, y) in DR, y > 0 and not (x, y - 1) in DR))
		else:
			mid_f.append(None)
		if k < L - 1:
			fdir.append(step_dir(x, y, px[k + 1], py[k + 1]))
		else:
			fdir.append(None)
		if k > 0:
			bdir.append(step_dir(x, y, px[k - 1], py[k - 1]))
		else:
			bdir.append(None)
	for r in range(R):
		if r > 0:
			# the harvest pops my cell
			while get_entity_type() == Entities.Cactus:
				pass
		act = 0
		if len(sfi) > 0:
			p = (a[3] + r) % 7
			if p == 0:
				if a[4] - a[3] - r - 1 >= 2 + 4:
					act = 1
			elif p > 2:
				act = 2
				lv = 15 - (p - 2 - 1)
		go_n(px[0], py[0], n)
		tl = get_time()
		e_cac = Entities.Cactus
		e_sun = Entities.Sunflower
		g_soil = Grounds.Soil
		Lm1 = L - 1
		if r > 0 and not wd:
			for k in range(L):
				if is_cac[k]:
					plant(e_cac)
					tl = get_time()
				if k < Lm1:
					move(fdir[k])
		else:
			for k in range(L):
				if is_cac[k]:
					e = get_entity_type()
					if e != e_cac:
						if e != None:
							harvest()
						if get_ground_type() != g_soil:
							till()
						plant(e_cac)
						tl = get_time()
				else:
					e = get_entity_type()
					if e != None and (wd or not k in sfi or e != e_sun):
						harvest()
				if k < Lm1:
					move(fdir[k])
		# back along the path: fix the middles
		k = L - 1
		while k >= 0:
			if act > 0 and k in sfi:
				if act == 1:
					if get_entity_type() == None and num_items(Items.Carrot) > 2000:
						soil()
						plant(Entities.Sunflower)
						if sfi[k]:
							while measure() >= 12:
								harvest()
								plant(Entities.Sunflower)
						else:
							while measure() < 12:
								harvest()
								plant(Entities.Sunflower)
				elif get_entity_type() == Entities.Sunflower and measure() >= lv and can_harvest():
					harvest()
			if is_mid[k]:
				f = mid_f[k]
				while True:
					h = measure()
					if h == None:
						break
					e = h
					if f[0]:
						e = measure(East)
						while e == None:
							e = measure(East)
					nn = h
					if f[1]:
						nn = measure(North)
						while nn == None:
							nn = measure(North)
					w = h
					if f[2]:
						w = measure(West)
						while w == None:
							w = measure(West)
					s = h
					if f[3]:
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
					if e < nn:
						if e < h:
							swap(East)
							continue
					elif nn < h:
						swap(North)
						continue
					break
			if is_wd[k] and num_items(Items.Weird_Substance) >= 1 and get_entity_type() == Entities.Cactus:
				# a weird round: weird substance turns this cactus and its neighbours (the centres
				# cover the field once)
				use_item(Items.Weird_Substance)
			if k > 0:
				move(bdir[k])
			k -= 1
		for ch in CJ_S[5][i]:
			cj_sort(ch)
		tl += 1.0
		while get_time() < tl:
			pass
		if r < R - 1:
			# done: drone 0 harvests once every other drone has used two weird substance (the
			# second use undoes the first's weird cactus), then all go on with the next round
			if i == 0:
				if len(sfi) > 0:
					# a sunflower toggled weird by a drone's signal and cut (4 weird substance)
					# would keep the count up: go on once it has stood still for a while
					c0 = num_items(Items.Weird_Substance)
					t0 = get_time()
					while c0 > w0 - 2 * (d - 1):
						c = num_items(Items.Weird_Substance)
						if c != c0:
							c0 = c
							t0 = get_time()
						elif get_time() > t0 + 2.5 and (c0 - w0 + 2 * (d - 1)) % 4 == 0:
							break
				else:
					while num_items(Items.Weird_Substance) > w0 - 2 * (d - 1):
						pass
				if get_entity_type() != Entities.Cactus:
					go(0, 0)
				harvest()
				w0 = num_items(Items.Weird_Substance)
			else:
				if get_entity_type() != Entities.Cactus:
					go_n(px[k1], py[k1], n)
				use_item(Items.Weird_Substance)
				use_item(Items.Weird_Substance)
	return 0


def bd_job(i, d, x):
	# stretch i: walk to its first cell a, plant forwards to b - 1 (fixing the cells before f as
	# they are planted), fix the edge to the next stretch, walk back to f fixing the rest, then
	# wait until the last cactus planted here has grown. x = (plan, weird)
	pl = x[0]
	wd = x[1]
	path = pl[0]
	F = pl[1]
	B = pl[2]
	MX = pl[4]
	SP = pl[6]
	SQ = pl[8]
	LO = pl[9]
	UP = pl[10]
	a = pl[5][0][i]
	b = pl[5][0][i + 1]
	f = b - pl[5][1][i]
	go_n(path[a][0], path[a][1], get_world_size())
	tl = get_time()
	wmin = 1.0
	wf = None
	if wd:
		# weird flags of this stretch's cactus, kept through the swaps (index - a)
		wf = []
		for k in range(a, b):
			wf.append(False)
	for k in range(a, b):
		if k > a:
			move(F[k])
		if get_entity_type() != Entities.Cactus:
			clear_cell()
			soil()
			plant(Entities.Cactus)
			wc = get_water()
			if wc < wmin:
				wmin = wc
			tl = get_time()
		if k > a and k < f:
			sp = SP[k]
			if sp == None:
				bd_settle(k, a, f, b, False, LO, UP, MX, path, wf)
			else:
				v = measure()
				w = measure(sp[0])
				if sp[1]:
					if w > v:
						swap(sp[0])
						if wd:
							t = wf[k - a]
							wf[k - a] = wf[k - a - 1]
							wf[k - a - 1] = t
				elif w < v:
					swap(sp[0])
					if wd:
						t = wf[k - a]
						wf[k - a] = wf[k - a - 1]
						wf[k - a - 1] = t
		if wd and k > a and not wf[k - a - 1]:
			# weird substance turns this cactus and its planted neighbours. Used whenever the
			# cactus before this one is not weird yet: everything behind stays weird, and a
			# cactus left plain here (it was weird, or a swap moved a weird one in) is paired
			# with the next one
			if num_items(Items.Weird_Substance) >= 1:
				use_item(Items.Weird_Substance)
			elif num_items(Items.Fertilizer) >= 1:
				use_item(Items.Fertilizer)
			wf[k - a] = not wf[k - a]
			for e in LO[k]:
				if e[1] >= a and e[1] < k:
					wf[e[1] - a] = not wf[e[1] - a]
			for e in UP[k]:
				if e[1] >= a and e[1] < k:
					wf[e[1] - a] = not wf[e[1] - a]
	if b < len(path):
		# the edge to the next stretch's first cell, planted when its drone arrived
		v = measure()
		dd = F[b]
		w = measure(dd)
		if w != None:
			if pl[7][b - 1]:
				if w < v:
					swap(dd)
			elif w > v:
				swap(dd)
	k = b - 1
	while k >= f:
		sp = SQ[k]
		if sp == None or k == f or k == b - 1:
			bd_settle(k, a, f, b, True, LO, UP, MX, path, wf)
		else:
			v = measure()
			w = measure(sp[0])
			if sp[1]:
				if w > v:
					swap(sp[0])
			elif w < v:
				swap(sp[0])
			# (the flags are not needed after the forward pass: swaps keep the count)
		if k > f:
			move(B[k])
		k -= 1
	# soil still carries water from the pumpkin rounds before this: scale the 1 s growth wait by it
	t = tl + BD_GROW / (1.0 + 3.6 * wmin) + 0.04
	while get_time() < t:
		pass
	return 0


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


def cj_fix(k, ch, V, wl):
	NB = ch[1][k]
	while True:
		h = measure()
		while h == None:
			h = measure()
		V[k] = h
		ml = -1
		mu = 10
		el = None
		eu = None
		for e in NB:
			z = measure(DIRS[e[0]])
			while z == None:
				z = measure(DIRS[e[0]])
			V[e[1]] = z
			if e[2]:
				if z > ml:
					ml = z
					el = e
			elif z < mu:
				mu = z
				eu = e
		if ml > h:
			if mu < h and h - mu >= ml - h:
				el = eu
		elif mu < h:
			el = eu
		else:
			break
		swap(DIRS[el[0]])
		V[k] = V[el[1]]
		V[el[1]] = h
		if el[1] < ch[2]:
			wl[el[1]] = True


def cj_sort(ch):
	# one junction chain: every cell fixed in order, then (values kept in V) the nearest cell a
	# swap may have put out of order, until none is
	R = ch[0]
	NB = ch[1]
	m = ch[2]
	V = []
	wl = []
	for _ in R:
		V.append(-1)
	for k in range(m):
		wl.append(False)
	for k in range(m):
		go_n(R[k][0], R[k][1], get_world_size())
		cj_fix(k, ch, V, wl)
	while True:
		x0 = get_pos_x()
		y0 = get_pos_y()
		best = -1
		bd = 999
		for k in range(m):
			if wl[k]:
				h = V[k]
				bad = False
				for e in NB[k]:
					z = V[e[1]]
					if e[2]:
						if z > h:
							bad = True
					elif z < h:
						bad = True
				if bad:
					dd = abs(R[k][0] - x0) + abs(R[k][1] - y0)
					if dd < bd:
						bd = dd
						best = k
				else:
					wl[k] = False
		if best < 0:
			break
		wl[best] = False
		go_n(R[best][0], R[best][1], get_world_size())
		cj_fix(best, ch, V, wl)


# ---- m3 unified 3-wide cactus engine v22 (m3_v22_orig.py) ----
B3_PLAN_12_C = None
B3_CELLS_12 = 111
B3_LT_12 = -99.0
B3_PLAN_16_C = None
B3_LT_16 = -99.0

def b3_get_plan12():
	global B3_PLAN_12_C
	if B3_PLAN_12_C == None:
		B3_PLAN_12_C = ((((0, 2, 0, None), (2, 1, 0, 1, (3,)), (0, 11, 9, None), (2, 11, 10, 1, (0,)), (0, 0, 10, None), (0, 0, 9, (2,)), (0, 0, 11, (0, 0)), (0, 1, 11, (1,)), (0, 2, 11, (1,)), (0, 5, 11, (1, 1, 1)), (0, 6, 10, (1, 2)), (0, 7, 9, (1, 2)), (1, 8, 9, 1, (1,)), (0, 7, 10, None), (0, 7, 11, (0,)), (0, 8, 11, (1,)), (0, 9, 11, (1,)), (0, 10, 11, (1,)), (0, 6, 11, (3, 3, 3, 3))), ((2, 0), (1, 0), (1, 1), (0, 0), (0, 11), (1, 11), (2, 11), (11, 11), (11, 10), (0, 10), (0, 9), (11, 9), (10, 10), (10, 11), (9, 11), (8, 11), (7, 11), (6, 11), (5, 11), (6, 10), (7, 10), (7, 9), (8, 9), (9, 9), (8, 8)), ((8, 9, True, False, True, True, ()), (11, 10, False, True, True, True, (1, 1, 1, 0)), (1, 0, True, True, True, False, (1, 1, 0, 0))), ((((2, 11), (1, 11), (0, 11), (0, 10), (0, 9), (3, 11), (2, 10), (1, 9), (0, 8)), ([(1, 5, False), (2, 6, True), (3, 1, True)], [(1, 0, False), (3, 2, True)], [(1, 1, False), (2, 3, True)], [(0, 2, False), (2, 4, True)], [(0, 3, False), (1, 7, False), (2, 8, True)]), 5, (((2, 6), (3, 1)), ((3, 2),), ((2, 3),), ((2, 4),), ((2, 8),)), (((1, 5),), ((1, 0),), ((1, 1),), ((0, 2),), ((0, 3), (1, 7))), (((), (3,), (3, 3), (3, 3, 2), (3, 3, 2, 2)), ((1,), (), (3,), (3, 2), (3, 2, 2)), ((1, 1), (1,), (), (2,), (2, 2)), ((1, 1, 0), (1, 0), (0,), (), (2,)), ((1, 1, 0, 0), (1, 0, 0), (0, 0), (0,), ()))), (((10, 11), (9, 11), (8, 11), (7, 11), (6, 11), (7, 10), (11, 11), (10, 10), (6, 10), (5, 11), (7, 9)), ([(1, 6, False), (2, 7, True), (3, 1, True)], [(1, 0, False), (3, 2, True)], [(1, 1, False), (3, 3, True)], [(1, 2, False), (2, 5, True), (3, 4, True)], [(1, 3, False), (2, 8, True), (3, 9, True)], [(0, 3, False), (2, 10, True), (3, 8, True)]), 6, (((2, 7), (3, 1)), ((3, 2),), ((3, 3),), ((2, 5), (3, 4)), ((2, 8), (3, 9)), ((2, 10), (3, 8))), (((1, 6),), ((1, 0),), ((1, 1),), ((1, 2),), ((1, 3),), ((0, 3),)), (((), (3,), (3, 3), (3, 3, 3), (3, 3, 3, 3), (3, 3, 3, 2)), ((1,), (), (3,), (3, 3), (3, 3, 3), (3, 3, 2)), ((1, 1), (1,), (), (3,), (3, 3), (3, 2)), ((1, 1, 1), (1, 1), (1,), (), (3,), (2,)), ((1, 1, 1, 1), (1, 1, 1), (1, 1), (1,), (), (1, 2)), ((1, 1, 1, 0), (1, 1, 0), (1, 0), (0,), (3, 0), ())))), ((7, 9, None), (8, 11, (1, 0, 0)), (5, 11, (3, 3, 3)), (1, 11, (3, 3, 3, 3)), (0, 10, (3, 2)), (10, 10, (3, 3)), (0, 0, (1, 1, 0, 0))), (), (7, 10)), (((1, 3, 2, 2, None), (0, 5, 0, None), (0, 6, 0, (1,)), (0, 7, 0, (1,)), (0, 8, 0, (1,)), (0, 8, 1, (0,)), (0, 9, 1, (1,)), (0, 9, 0, (2,)), (0, 10, 0, (1,)), (0, 8, 2, (3, 3, 0, 0)), (2, 7, 2, 5, (3,))), ((3, 2), (4, 2), (4, 1), (3, 1), (5, 1), (5, 0), (4, 0), (6, 0), (7, 0), (8, 0), (8, 1), (8, 2), (7, 2), (6, 2), (6, 3), (5, 3), (5, 4), (4, 4), (4, 5), (3, 5), (3, 6), (4, 6), (5, 5), (6, 4), (7, 3), (9, 1), (9, 0), (10, 0), (3, 7), (2, 6)), ((3, 6, True, True, True, True, ()), (4, 5, True, True, True, True, (1, 2)), (5, 4, True, True, True, True, (1, 2)), (6, 3, True, True, True, True, (1, 2)), (7, 2, True, True, True, False, (1, 2)), (4, 1, True, True, True, True, (3, 3, 3, 2)), (3, 2, True, True, True, True, (3, 0))), ((((5, 0), (6, 0), (7, 0), (8, 0), (8, 1), (9, 0), (5, 1), (4, 0), (8, 2), (9, 1), (10, 0)), ([(0, 6, False), (1, 1, False), (3, 7, True)], [(1, 2, False), (3, 0, True)], [(1, 3, False), (3, 1, True)], [(0, 4, False), (1, 5, False), (3, 2, True)], [(0, 8, False), (1, 9, False), (2, 3, True)], [(0, 9, False), (1, 10, False), (3, 3, True)]), 6, (((3, 7),), ((3, 0),), ((3, 1),), ((3, 2),), ((2, 3),), ((3, 3),)), (((0, 6), (1, 1)), ((1, 2),), ((1, 3),), ((0, 4), (1, 5)), ((0, 8), (1, 9)), ((0, 9), (1, 10))), (((), (1,), (1, 1), (1, 1, 1), (1, 1, 1, 0), (1, 1, 1, 1)), ((3,), (), (1,), (1, 1), (1, 1, 0), (1, 1, 1)), ((3, 3), (3,), (), (1,), (1, 0), (1, 1)), ((3, 3, 3), (3, 3), (3,), (), (0,), (1,)), ((3, 3, 3, 2), (3, 3, 2), (3, 2), (2,), (), (1, 2)), ((3, 3, 3, 3), (3, 3, 3), (3, 3), (3,), (3, 0), ()))),), ((10, 0, None), (8, 1, (3, 3, 0)), (6, 2, (3, 3, 0)), (5, 0, (3, 2, 2)), (5, 4, (0, 0, 0, 0)), (3, 2, (3, 3, 2, 2)), (3, 6, (0, 0, 0, 0))), ((5, 4, None), (3, 2, (3, 3, 2, 2))), (9, 0)), (((0, 0, 6, None), (0, 0, 5, (2,)), (0, 1, 5, (1,)), (0, 1, 4, (2,)), (0, 2, 4, (1,)), (0, 2, 3, (2,)), (0, 3, 3, (1,)), (0, 2, 2, (3, 2)), (0, 0, 2, (3, 3)), (0, 0, 1, (2,)), (0, 0, 3, (0, 0)), (0, 0, 4, (0,)), (0, 1, 3, (1, 2)), (2, 2, 7, 2, (1, 0, 0, 0, 0)), (0, 2, 10, None), (0, 3, 11, (1, 0)), (1, 3, 10, 2, (2,))), ((0, 6), (0, 5), (1, 5), (1, 4), (0, 4), (0, 3), (0, 2), (0, 1), (1, 3), (2, 3), (2, 4), (3, 3), (2, 2), (2, 10), (3, 10), (3, 9), (4, 9), (4, 8), (2, 8), (2, 7), (1, 7), (1, 8), (0, 8), (1, 9), (3, 11), (4, 10), (5, 9)), ((4, 9, True, True, True, True, ()), (3, 10, True, True, True, True, (3, 0)), (1, 8, True, True, True, True, (3, 3, 2, 2)), (2, 7, True, True, True, True, (1, 2))), ((((0, 5), (2, 3), (1, 4), (1, 3), (0, 4), (0, 3), (0, 2), (0, 1), (0, 6), (1, 5), (2, 4), (3, 3), (2, 2), (1, 1), (0, 0)), ([(0, 8, False), (1, 9, False), (2, 4, True)], [(0, 10, False), (1, 11, False), (2, 12, True), (3, 3, True)], [(0, 9, False), (1, 10, False), (2, 3, True), (3, 4, True)], [(0, 2, False), (1, 1, False), (3, 5, True)], [(0, 0, False), (1, 2, False), (2, 5, True)], [(0, 4, False), (1, 3, False), (2, 6, True)], [(0, 5, False), (2, 7, True)], [(0, 6, False), (1, 13, False), (2, 14, True)]), 8, (((2, 4),), ((2, 12), (3, 3)), ((2, 3), (3, 4)), ((3, 5),), ((2, 5),), ((2, 6),), ((2, 7),), ((2, 14),)), (((0, 8), (1, 9)), ((0, 10), (1, 11)), ((0, 9), (1, 10)), ((0, 2), (1, 1)), ((0, 0), (1, 2)), ((0, 4), (1, 3)), ((0, 5),), ((0, 6), (1, 13))), (((), (1, 1, 2, 2), (1, 2), (1, 2, 2), (2,), (2, 2), (2, 2, 2), (2, 2, 2, 2)), ((3, 3, 0, 0), (), (3, 0), (3,), (3, 3, 0), (3, 3), (3, 3, 2), (3, 3, 2, 2)), ((3, 0), (1, 2), (), (2,), (3,), (3, 2), (3, 2, 2), (3, 2, 2, 2)), ((3, 0, 0), (1,), (0,), (), (3, 0), (3,), (3, 2), (3, 2, 2)), ((0,), (1, 1, 2), (1,), (1, 2), (), (2,), (2, 2), (2, 2, 2)), ((0, 0), (1, 1), (1, 0), (1,), (0,), (), (2,), (2, 2)), ((0, 0, 0), (1, 1, 0), (1, 0, 0), (1, 0), (0, 0), (0,), (), (2,)), ((0, 0, 0, 0), (1, 1, 0, 0), (1, 0, 0, 0), (1, 0, 0), (0, 0, 0), (0, 0), (0,), ()))),), ((0, 3, None), (0, 5, (0, 0)), (2, 4, (1, 1, 2)), (1, 8, (3, 0, 0, 0, 0)), (4, 8, (1, 1, 1)), (3, 10, (3, 0, 0))), ((1, 8, None), (3, 10, (1, 1, 0, 0))), (0, 1)), (((1, 5, 8, 4, None), (0, 9, 4, None), (0, 9, 3, (2,)), (0, 10, 3, (1,)), (0, 10, 4, (0,)), (0, 11, 4, (1,)), (0, 11, 3, (2,)), (0, 11, 2, (2,)), (0, 10, 2, (3,)), (0, 11, 1, (1, 2)), (0, 11, 5, (0, 0, 0, 0)), (0, 11, 6, (0,)), (1, 9, 8, 2, (3, 3, 0, 0))), ((5, 8), (6, 8), (6, 7), (5, 7), (7, 7), (7, 6), (6, 6), (8, 6), (8, 5), (7, 5), (9, 5), (9, 4), (8, 4), (9, 3), (10, 3), (10, 4), (11, 4), (11, 5), (11, 6), (11, 7), (10, 7), (10, 8), (9, 8), (9, 7), (10, 6), (11, 3), (11, 2), (10, 2), (11, 1)), ((10, 7, True, True, True, True, ()), (9, 8, True, True, True, True, (3, 0)), (8, 5, True, True, True, True, (3, 2, 2, 2)), (7, 6, True, True, True, True, (3, 0)), (6, 7, True, True, True, True, (3, 0)), (5, 8, True, True, True, True, (3, 0))), ((((11, 6), (11, 5), (11, 4), (9, 4), (10, 4), (11, 3), (11, 2), (10, 3), (11, 7), (10, 6), (9, 5), (9, 3), (8, 4), (11, 1), (10, 2)), ([(0, 8, False), (2, 1, True), (3, 9, True)], [(0, 0, False), (2, 2, True)], [(0, 1, False), (2, 5, True), (3, 4, True)], [(0, 10, False), (1, 4, False), (2, 11, True), (3, 12, True)], [(1, 2, False), (2, 7, True), (3, 3, True)], [(0, 2, False), (2, 6, True), (3, 7, True)], [(0, 5, False), (2, 13, True), (3, 14, True)], [(0, 4, False), (1, 5, False), (2, 14, True), (3, 11, True)]), 8, (((2, 1), (3, 9)), ((2, 2),), ((2, 5), (3, 4)), ((2, 11), (3, 12)), ((2, 7), (3, 3)), ((2, 6), (3, 7)), ((2, 13), (3, 14)), ((2, 14), (3, 11))), (((0, 8),), ((0, 0),), ((0, 1),), ((0, 10), (1, 4)), ((1, 2),), ((0, 2),), ((0, 5),), ((0, 4), (1, 5))), (((), (2,), (2, 2), (3, 3, 2, 2), (3, 2, 2), (2, 2, 2), (2, 2, 2, 2), (3, 2, 2, 2)), ((0,), (), (2,), (3, 3, 2), (3, 2), (2, 2), (2, 2, 2), (3, 2, 2)), ((0, 0), (0,), (), (3, 3), (3,), (2,), (2, 2), (3, 2)), ((1, 1, 0, 0), (1, 1, 0), (1, 1), (), (1,), (1, 1, 2), (1, 1, 2, 2), (1, 2)), ((1, 0, 0), (1, 0), (1,), (3,), (), (1, 2), (1, 2, 2), (2,)), ((0, 0, 0), (0, 0), (0,), (3, 3, 0), (3, 0), (), (2,), (3,)), ((0, 0, 0, 0), (0, 0, 0), (0, 0), (3, 3, 0, 0), (3, 0, 0), (0,), (), (3, 0)), ((1, 0, 0, 0), (1, 0, 0), (1, 0), (3, 0), (0,), (1,), (1, 2), ()))),), ((9, 3, None), (11, 2, (1, 1, 2)), (11, 4, (0, 0)), (11, 7, (0, 0, 0)), (9, 8, (3, 3, 0)), (8, 5, (3, 2, 2, 2)), (6, 7, (3, 3, 0, 0))), ((9, 8, None), (6, 7, (3, 3, 3, 2))), (10, 3)))
	return B3_PLAN_12_C

def b3_get_plan16():
	global B3_PLAN_16_C
	if B3_PLAN_16_C == None:
		B3_PLAN_16_C = ((((0, 15, 13, None), (2, 15, 14, 1, (0,)), (2, 1, 0, 1, None), (0, 2, 0, None), (0, 2, 4, (0, 0, 0, 0)), (1, 2, 3, 2, (2,))), ((15, 13), (15, 14), (15, 15), (14, 14), (0, 0), (1, 0), (1, 1), (2, 0), (2, 2), (2, 3), (2, 4), (3, 3), (3, 2), (3, 1), (4, 2)), ((3, 2, True, True, True, True, ()), (2, 3, True, True, False, True, (3, 0)), (1, 0, True, True, True, False, (3, 2, 2, 2)), (15, 14, False, True, True, True, (3, 3, 2, 2))), (), ((15, 15), (0, 0), (3, 1), (2, 4)), (15, 14)), (((1, 4, 1, 1, None), (0, 8, 2, None), (2, 7, 2, 4, (3,))), ((4, 1), (5, 1), (4, 0), (6, 2), (7, 2), (8, 2), (7, 3), (6, 3), (5, 3), (5, 4), (4, 4), (4, 5), (5, 5), (6, 4), (4, 6), (3, 5)), ((4, 5, True, True, True, True, ()), (5, 4, True, True, True, True, (1, 2)), (6, 3, True, True, True, True, (1, 2)), (7, 2, True, True, True, False, (1, 2)), (4, 1, True, True, True, True, (3, 3, 3, 2))), (), ((6, 2), (5, 5)), (4, 1)), (((2, 3, 6, 3, None), (0, 2, 12, None), (1, 2, 11, 1, (2,))), ((3, 6), (3, 7), (2, 7), (2, 6), (2, 8), (1, 8), (1, 7), (1, 9), (0, 8), (2, 10), (2, 11), (3, 11), (2, 12)), ((2, 11, True, True, False, True, ()), (1, 8, True, True, True, True, (3, 2, 2, 2)), (2, 7, True, True, True, True, (1, 2)), (3, 6, True, True, True, True, (1, 2))), (), ((3, 6), (1, 7), (3, 11)), (3, 6)), (((1, 3, 10, 5, None),), ((3, 10), (4, 10), (4, 9), (3, 9), (5, 9), (5, 8), (4, 8), (6, 8), (6, 7), (5, 7), (7, 7), (7, 6), (6, 6), (8, 6), (7, 5)), ((7, 6, True, True, True, True, ()), (6, 7, True, True, True, True, (3, 0)), (5, 8, True, True, True, True, (3, 0)), (4, 9, True, True, True, True, (3, 0)), (3, 10, True, True, True, True, (3, 0))), (), ((4, 8), (6, 7), (8, 6)), (3, 10)), (((1, 8, 5, 5, None),), ((8, 5), (9, 5), (9, 4), (8, 4), (10, 4), (10, 3), (9, 3), (11, 3), (11, 2), (10, 2), (12, 2), (12, 1), (11, 1), (13, 1), (12, 0)), ((12, 1, True, True, True, True, ()), (11, 2, True, True, True, True, (3, 0)), (10, 3, True, True, True, True, (3, 0)), (9, 4, True, True, True, True, (3, 0)), (8, 5, True, True, True, True, (3, 0))), (), ((9, 3), (11, 2), (13, 1)), (8, 5)), (((0, 3, 13, None), (1, 4, 13, 5, (1,))), ((3, 13), (4, 13), (5, 13), (5, 12), (4, 12), (6, 12), (6, 11), (5, 11), (7, 11), (7, 10), (6, 10), (8, 10), (8, 9), (7, 9), (9, 9), (8, 8)), ((8, 9, True, True, True, True, ()), (7, 10, True, True, True, True, (3, 0)), (6, 11, True, True, True, True, (3, 0)), (5, 12, True, True, True, True, (3, 0)), (4, 13, True, False, True, True, (3, 0))), (), ((4, 13), (6, 12), (7, 9)), (4, 13)), (((1, 9, 8, 5, None),), ((9, 8), (10, 8), (10, 7), (9, 7), (11, 7), (11, 6), (10, 6), (12, 6), (12, 5), (11, 5), (13, 5), (13, 4), (12, 4), (14, 4), (13, 3)), ((13, 4, True, True, True, True, ()), (12, 5, True, True, True, True, (3, 0)), (11, 6, True, True, True, True, (3, 0)), (10, 7, True, True, True, True, (3, 0)), (9, 8, True, True, True, True, (3, 0))), (), ((9, 8), (11, 7), (12, 4)), (9, 8)), (((1, 14, 11, 1, None), (0, 13, 7, None), (2, 13, 8, 4, (0,))), ((14, 11), (15, 11), (14, 10), (13, 9), (13, 8), (13, 7), (12, 8), (12, 9), (12, 10), (11, 10), (11, 11), (10, 11), (10, 10), (11, 9), (10, 12), (9, 11)), ((10, 11, True, True, True, True, ()), (11, 10, True, True, True, True, (1, 2)), (12, 9, True, True, True, True, (1, 2)), (13, 8, False, True, True, True, (1, 2)), (14, 11, True, True, True, True, (1, 0, 0, 0))), (), ((12, 9), (10, 10)), (14, 11)), (((2, 9, 12, 3, None), (0, 11, 13, None), (1, 12, 13, 2, (1,))), ((9, 12), (9, 13), (8, 13), (8, 12), (8, 14), (7, 14), (7, 13), (7, 15), (6, 14), (11, 13), (12, 13), (12, 12), (13, 12), (13, 13), (14, 12), (13, 11)), ((13, 12, True, True, True, True, ()), (12, 13, True, False, True, True, (3, 0)), (7, 14, True, True, True, True, (3, 3, 3, 3, 3, 0)), (8, 13, True, True, True, True, (1, 2)), (9, 12, True, True, True, True, (1, 2))), (), ((9, 13), (7, 14), (13, 11)), (9, 12)), (((0, 0, 6, None), (0, 1, 5, (1, 2)), (0, 1, 4, (2,)), (0, 0, 4, (3,)), (0, 0, 5, (0,)), (0, 0, 3, (2, 2)), (0, 0, 2, (2,)), (0, 0, 1, (2,))), ((0, 6), (0, 5), (1, 5), (1, 4), (0, 4), (0, 3), (0, 2), (0, 1)), (), ((((0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (0, 5), (1, 1), (0, 0), (1, 5), (2, 4), (0, 6)), ([(0, 1, False), (1, 6, False), (2, 7, True)], [(0, 2, False), (2, 0, True)], [(0, 3, False), (2, 1, True)], [(0, 5, False), (1, 4, False), (2, 2, True)], [(0, 8, False), (1, 9, False), (3, 3, True)], [(0, 10, False), (1, 8, False), (2, 3, True)]), 6, (((2, 7),), ((2, 0),), ((2, 1),), ((2, 2),), ((3, 3),), ((2, 3),)), (((0, 1), (1, 6)), ((0, 2),), ((0, 3),), ((0, 5), (1, 4)), ((0, 8), (1, 9)), ((0, 10), (1, 8))), (((), (0,), (0, 0), (0, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0)), ((2,), (), (0,), (0, 0), (1, 0, 0), (0, 0, 0)), ((2, 2), (2,), (), (0,), (1, 0), (0, 0)), ((2, 2, 2), (2, 2), (2,), (), (1,), (0,)), ((3, 2, 2, 2), (3, 2, 2), (3, 2), (3,), (), (3, 0)), ((2, 2, 2, 2), (2, 2, 2), (2, 2), (2,), (1, 2), ()))),), ((0, 5),), (0, 5)), (((0, 10, 0, None), (0, 9, 1, (3, 0)), (0, 8, 1, (3,)), (0, 8, 0, (2,)), (0, 9, 0, (1,)), (0, 7, 0, (3, 3)), (0, 6, 0, (3,)), (0, 5, 0, (3,))), ((10, 0), (9, 0), (9, 1), (8, 1), (8, 0), (7, 0), (6, 0), (5, 0)), (), ((((5, 0), (6, 0), (7, 0), (8, 0), (8, 1), (9, 0), (5, 1), (4, 0), (8, 2), (9, 1), (10, 0)), ([(0, 6, False), (1, 1, False), (3, 7, True)], [(1, 2, False), (3, 0, True)], [(1, 3, False), (3, 1, True)], [(0, 4, False), (1, 5, False), (3, 2, True)], [(0, 8, False), (1, 9, False), (2, 3, True)], [(0, 9, False), (1, 10, False), (3, 3, True)]), 6, (((3, 7),), ((3, 0),), ((3, 1),), ((3, 2),), ((2, 3),), ((3, 3),)), (((0, 6), (1, 1)), ((1, 2),), ((1, 3),), ((0, 4), (1, 5)), ((0, 8), (1, 9)), ((0, 9), (1, 10))), (((), (1,), (1, 1), (1, 1, 1), (1, 1, 1, 0), (1, 1, 1, 1)), ((3,), (), (1,), (1, 1), (1, 1, 0), (1, 1, 1)), ((3, 3), (3,), (), (1,), (1, 0), (1, 1)), ((3, 3, 3), (3, 3), (3,), (), (0,), (1,)), ((3, 3, 3, 2), (3, 3, 2), (3, 2), (2,), (), (1, 2)), ((3, 3, 3, 3), (3, 3, 3), (3, 3), (3,), (3, 0), ()))),), ((10, 0), (8, 1), (5, 0)), (9, 0)), (((0, 0, 14, None), (0, 1, 13, (1, 2)), (0, 1, 12, (2,)), (0, 0, 12, (3,)), (0, 0, 13, (0,)), (0, 0, 11, (2, 2)), (0, 0, 10, (2,)), (0, 0, 9, (2,))), ((0, 14), (0, 13), (1, 13), (1, 12), (0, 12), (0, 11), (0, 10), (0, 9)), (), ((((0, 9), (0, 10), (0, 11), (0, 12), (1, 12), (0, 13), (1, 9), (0, 8), (1, 13), (2, 12), (0, 14)), ([(0, 1, False), (1, 6, False), (2, 7, True)], [(0, 2, False), (2, 0, True)], [(0, 3, False), (2, 1, True)], [(0, 5, False), (1, 4, False), (2, 2, True)], [(0, 8, False), (1, 9, False), (3, 3, True)], [(0, 10, False), (1, 8, False), (2, 3, True)]), 6, (((2, 7),), ((2, 0),), ((2, 1),), ((2, 2),), ((3, 3),), ((2, 3),)), (((0, 1), (1, 6)), ((0, 2),), ((0, 3),), ((0, 5), (1, 4)), ((0, 8), (1, 9)), ((0, 10), (1, 8))), (((), (0,), (0, 0), (0, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0)), ((2,), (), (0,), (0, 0), (1, 0, 0), (0, 0, 0)), ((2, 2), (2,), (), (0,), (1, 0), (0, 0)), ((2, 2, 2), (2, 2), (2,), (), (1,), (0,)), ((3, 2, 2, 2), (3, 2, 2), (3, 2), (3,), (), (3, 0)), ((2, 2, 2, 2), (2, 2, 2), (2, 2), (2,), (1, 2), ()))),), ((1, 12), (0, 10)), (0, 13)), (((1, 14, 3, 1, None), (0, 15, 2, None), (0, 15, 1, (2,)), (0, 15, 0, (2,)), (0, 14, 0, (3,)), (0, 13, 0, (3,))), ((14, 3), (15, 3), (15, 2), (14, 2), (15, 1), (15, 0), (14, 0), (13, 0)), ((14, 3, True, True, True, True, ()),), ((((15, 2), (15, 1), (15, 0), (14, 0), (13, 0), (15, 3), (14, 2), (13, 1), (12, 0)), ([(0, 5, False), (2, 1, True), (3, 6, True)], [(0, 0, False), (2, 2, True)], [(0, 1, False), (3, 3, True)], [(1, 2, False), (3, 4, True)], [(0, 7, False), (1, 3, False), (3, 8, True)]), 5, (((2, 1), (3, 6)), ((2, 2),), ((3, 3),), ((3, 4),), ((3, 8),)), (((0, 5),), ((0, 0),), ((0, 1),), ((1, 2),), ((0, 7), (1, 3))), (((), (2,), (2, 2), (3, 2, 2), (3, 3, 2, 2)), ((0,), (), (2,), (3, 2), (3, 3, 2)), ((0, 0), (0,), (), (3,), (3, 3)), ((1, 0, 0), (1, 0), (1,), (), (3,)), ((1, 1, 0, 0), (1, 1, 0), (1, 1), (1,), ()))),), ((15, 0), (14, 3)), (13, 0)), (((0, 1, 15, None), (0, 2, 14, (1, 2)), (0, 3, 14, (1,)), (0, 3, 15, (0,)), (0, 2, 15, (3,)), (0, 4, 15, (1, 1)), (0, 5, 15, (1,)), (0, 6, 15, (1,))), ((1, 15), (2, 15), (2, 14), (3, 14), (3, 15), (4, 15), (5, 15), (6, 15)), (), ((((6, 15), (5, 15), (4, 15), (3, 15), (2, 15), (3, 14), (7, 15), (6, 14), (2, 14), (1, 15), (3, 13)), ([(1, 6, False), (2, 7, True), (3, 1, True)], [(1, 0, False), (3, 2, True)], [(1, 1, False), (3, 3, True)], [(1, 2, False), (2, 5, True), (3, 4, True)], [(1, 3, False), (2, 8, True), (3, 9, True)], [(0, 3, False), (2, 10, True), (3, 8, True)]), 6, (((2, 7), (3, 1)), ((3, 2),), ((3, 3),), ((2, 5), (3, 4)), ((2, 8), (3, 9)), ((2, 10), (3, 8))), (((1, 6),), ((1, 0),), ((1, 1),), ((1, 2),), ((1, 3),), ((0, 3),)), (((), (3,), (3, 3), (3, 3, 3), (3, 3, 3, 3), (3, 3, 3, 2)), ((1,), (), (3,), (3, 3), (3, 3, 3), (3, 3, 2)), ((1, 1), (1,), (), (3,), (3, 3), (3, 2)), ((1, 1, 1), (1, 1), (1,), (), (3,), (2,)), ((1, 1, 1, 1), (1, 1, 1), (1, 1), (1,), (), (1, 2)), ((1, 1, 1, 0), (1, 1, 0), (1, 0), (0,), (3, 0), ()))),), ((2, 14), (5, 15)), (3, 14)), (((0, 15, 5, None), (0, 14, 6, (3, 0)), (0, 14, 7, (0,)), (0, 15, 7, (1,)), (0, 15, 6, (2,)), (0, 15, 8, (0, 0)), (0, 15, 9, (0,)), (0, 15, 10, (0,))), ((15, 5), (15, 6), (14, 6), (14, 7), (15, 7), (15, 8), (15, 9), (15, 10)), (), ((((15, 10), (15, 9), (15, 8), (15, 7), (15, 6), (14, 7), (15, 11), (14, 10), (15, 5), (14, 6), (13, 7)), ([(0, 6, False), (2, 1, True), (3, 7, True)], [(0, 0, False), (2, 2, True)], [(0, 1, False), (2, 3, True)], [(0, 2, False), (2, 4, True), (3, 5, True)], [(0, 3, False), (2, 8, True), (3, 9, True)], [(1, 3, False), (2, 9, True), (3, 10, True)]), 6, (((2, 1), (3, 7)), ((2, 2),), ((2, 3),), ((2, 4), (3, 5)), ((2, 8), (3, 9)), ((2, 9), (3, 10))), (((0, 6),), ((0, 0),), ((0, 1),), ((0, 2),), ((0, 3),), ((1, 3),)), (((), (2,), (2, 2), (2, 2, 2), (2, 2, 2, 2), (3, 2, 2, 2)), ((0,), (), (2,), (2, 2), (2, 2, 2), (3, 2, 2)), ((0, 0), (0,), (), (2,), (2, 2), (3, 2)), ((0, 0, 0), (0, 0), (0,), (), (2,), (3,)), ((0, 0, 0, 0), (0, 0, 0), (0, 0), (0,), (), (3, 0)), ((1, 0, 0, 0), (1, 0, 0), (1, 0), (1,), (1, 2), ()))),), ((15, 5), (15, 10)), (14, 7)), (((0, 9, 15, None), (0, 10, 14, (1, 2)), (0, 11, 14, (1,)), (0, 11, 15, (0,)), (0, 10, 15, (3,)), (0, 12, 15, (1, 1)), (0, 13, 15, (1,)), (0, 14, 15, (1,))), ((9, 15), (10, 15), (10, 14), (11, 14), (11, 15), (12, 15), (13, 15), (14, 15)), (), ((((14, 15), (13, 15), (12, 15), (11, 15), (10, 15), (11, 14), (15, 15), (14, 14), (10, 14), (9, 15), (11, 13)), ([(1, 6, False), (2, 7, True), (3, 1, True)], [(1, 0, False), (3, 2, True)], [(1, 1, False), (3, 3, True)], [(1, 2, False), (2, 5, True), (3, 4, True)], [(1, 3, False), (2, 8, True), (3, 9, True)], [(0, 3, False), (2, 10, True), (3, 8, True)]), 6, (((2, 7), (3, 1)), ((3, 2),), ((3, 3),), ((2, 5), (3, 4)), ((2, 8), (3, 9)), ((2, 10), (3, 8))), (((1, 6),), ((1, 0),), ((1, 1),), ((1, 2),), ((1, 3),), ((0, 3),)), (((), (3,), (3, 3), (3, 3, 3), (3, 3, 3, 3), (3, 3, 3, 2)), ((1,), (), (3,), (3, 3), (3, 3, 3), (3, 3, 2)), ((1, 1), (1,), (), (3,), (3, 3), (3, 2)), ((1, 1, 1), (1, 1), (1,), (), (3,), (2,)), ((1, 1, 1, 1), (1, 1, 1), (1, 1), (1,), (), (1, 2)), ((1, 1, 1, 0), (1, 1, 0), (1, 0), (0,), (3, 0), ()))),), ((10, 15),), (11, 14)))
	return B3_PLAN_16_C

def b3_pk_se(cnt, gt, can_wat, is_r0):
	e_cac = Entities.Cactus
	i_wat = Items.Water
	pd = False
	for s in range(cnt):
		last = s == cnt - 1
		plant(e_cac)
		w = get_water()
		if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
			use_item(i_wat)
			w = get_water()
		elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		v = measure()
		if pd:
			if v <= 3:
				swap(South)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				swap(North)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				pd = False
				move(East)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				if not last:
					move(South)
				continue
			else:
				swap(North)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				v = measure()
				pd = False
		if v >= 6 or (last and v >= 5):
			swap(East)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			move(South)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			if not last:
				move(East)
		elif v <= 3 or last:
			swap(South)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			move(East)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			if not last:
				move(South)
		else:
			move(South)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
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
		plant(e_cac)
		w = get_water()
		if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
			use_item(i_wat)
			w = get_water()
		elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
			use_item(i_wat)
			w = get_water()
		wm = w
		t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
		if t > gt:
			gt = t
		v = measure()
		if pd:
			if v <= 3:
				swap(West)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				swap(East)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				pd = False
				move(North)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				if not last:
					move(West)
				continue
			else:
				swap(East)
				plant(e_cac)
				w = get_water()
				if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
					use_item(i_wat)
					w = get_water()
				if w < wm:
					wm = w
				t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
				if t > gt:
					gt = t
				v = measure()
				pd = False
		if v >= 6 or (last and v >= 5):
			swap(North)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			move(West)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			if not last:
				move(North)
		elif v <= 3 or last:
			swap(West)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			move(North)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			elif last and can_wat and w < 0.25 and num_items(i_wat) >= 3:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			if not last:
				move(West)
		else:
			move(West)
			plant(e_cac)
			w = get_water()
			if is_r0 and can_wat and w < 0.14 and num_items(i_wat) >= 1:
				use_item(i_wat)
				w = get_water()
			if w < wm:
				wm = w
			t = get_time() + 1.0 / (1.0 + 3.8 * wm) + 0.03
			if t > gt:
				gt = t
			move(North)
			pd = True
	return gt

def b3_fix_mid(f0, f1, f2, f3):
	while True:
		h = measure()
		if h == None:
			plant(Entities.Cactus)
			h = measure()
		while h == None or h > 9:
			h = measure()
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
	while True:
		h = measure()
		if h == None:
			plant(Entities.Cactus)
			h = measure()
		while h == None or h > 9:
			h = measure()
		V[k] = h
		ml = -1
		el = -1
		ej = -1
		for e in lo_nb:
			z = measure(ds[e[0]])
			while z == None or z > 9:
				z = measure(ds[e[0]])
			V[e[1]] = z
			if z > ml:
				ml = z
				el = e[0]
				ej = e[1]
		if ml > h:
			if swap(ds[el]):
				V[k] = ml
				V[ej] = h
				if ej < m:
					wl[ej] = True
			continue
		mu = 10
		eu = -1
		uj = -1
		for e in up_nb:
			z = measure(ds[e[0]])
			while z == None or z > 9:
				z = measure(ds[e[0]])
			V[e[1]] = z
			if z < mu:
				mu = z
				eu = e[0]
				uj = e[1]
		if mu < h:
			if swap(ds[eu]):
				V[k] = mu
				V[uj] = h
				if uj < m:
					wl[uj] = True
			continue
		break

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
				h = V[k]
				bad = False
				for e in NB[k]:
					z = V[e[1]]
					if e[2]:
						if z > h:
							bad = True
							break
					elif z < h:
						bad = True
						break
				if bad:
					dd = len(row_m[k])
					if dd < bd:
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
	n = get_world_size()
	dat = a[0][i]
	ops = dat[0]
	acells = dat[1]
	mids = dat[2]
	jcs = dat[3]
	wfull = dat[4]
	wpart = dat[5]
	sync_c = dat[6]
	wmodes = a[1]
	R = len(wmodes)
	cl0 = a[2]
	e_cac = Entities.Cactus
	g_soil = Grounds.Soil
	i_wat = Items.Water
	i_ws = Items.Weird_Substance
	ds = DIRS
	w0 = num_items(i_ws)
	nops = len(ops)
	for r in range(R):
		if r > 0:
			while get_entity_type() == e_cac:
				pass
			w0 = num_items(i_ws)
		wm = wmodes[r]
		gt = 0.0
		if cl0 or r > 0:
			for oi in range(nops):
				op = ops[oi]
				oc = op[0]
				if oc == 0:
					mv = op[3]
					if mv != None:
						for md in mv:
							move(ds[md])
					else:
						go_n(op[1], op[2], n)
					plant(e_cac)
					w = get_water()
					if w < 0.14 and num_items(i_wat) >= 2:
						use_item(i_wat)
						w = get_water()
					elif oi >= nops - 2 and w < 0.25 and num_items(i_wat) >= 3:
						use_item(i_wat)
						w = get_water()
					t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
					if t > gt:
						gt = t
				else:
					mv = op[4]
					if mv != None:
						for md in mv:
							move(ds[md])
					else:
						go_n(op[1], op[2], n)
					is_lw = oi >= nops - 2
					if oc == 1:
						gt = b3_pk_se(op[3], gt, is_lw, False)
					else:
						gt = b3_pk_nw(op[3], gt, is_lw, False)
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
				w = get_water()
				if w < 0.25 and num_items(i_wat) >= 2:
					use_item(i_wat)
					w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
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
				if c[2] != None:
					for md in c[2]:
						move(ds[md])
				else:
					go_n(c[0], c[1], n)
				if num_items(i_ws) >= 1 and get_entity_type() == e_cac:
					use_item(i_ws)
		elif wm == 1:
			for c in wpart:
				if c[2] != None:
					for md in c[2]:
						move(ds[md])
				else:
					go_n(c[0], c[1], n)
				if num_items(i_ws) >= 1 and get_entity_type() == e_cac:
					use_item(i_ws)
		while get_time() < gt:
			pass
		if r < R - 1:
			if i == 0:
				ws_drop = 2 * (d - 1)
				if wm == 2:
					ws_drop += 27
				elif wm == 1:
					ws_drop += 6
				while num_items(i_ws) > w0 - ws_drop:
					pass
				if get_entity_type() != e_cac:
					go_n(sync_c[0], sync_c[1], n)
				harvest()
			else:
				if get_entity_type() != e_cac:
					go_n(sync_c[0], sync_c[1], n)
				use_item(i_ws)
				use_item(i_ws)
	return 0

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
	ds = DIRS
	w0 = num_items(i_ws)
	nops = len(ops)
	for r in range(R):
		if r > 0:
			while get_entity_type() == e_cac:
				pass
		gt = 0.0
		is_r0 = r == 0
		if r > 0 and not wd:
			for oi in range(nops):
				op = ops[oi]
				oc = op[0]
				if oc == 0:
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
			for c in acells:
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
					if w < 0.12 and st >= 1:
						use_item(i_wat)
						w = get_water()
					elif w < 0.25 and st > 18:
						use_item(i_wat)
						w = get_water()
				t = get_time() + 1.0 / (1.0 + 3.8 * w) + 0.03
				if t > gt:
					gt = t
			if len(jcs) > 0:
				while get_time() < t0_r0 + 0.85:
					pass
		if len(mids) > 0:
			m0 = mids[0]
			go_n(m0[0], m0[1], n)
			b3_fix_mid(m0[2], m0[3], m0[4], m0[5])
			for km in range(1, len(mids)):
				m = mids[km]
				for md in m[6]:
					move(ds[md])
				b3_fix_mid(m[2], m[3], m[4], m[5])
		if wd:
			wc_lim = len(wcells)
			if num_unlocked(Unlocks.Cactus) >= 3 and wc_lim >= 3:
				wc_lim -= 1
			for wk in range(wc_lim):
				c = wcells[wk]
				go_n(c[0], c[1], n)
				if num_items(i_ws) >= 1 and get_entity_type() == e_cac:
					use_item(i_ws)
		for ch in jcs:
			b3_cj_sort(ch, n)
		while get_time() < gt:
			pass
		if r < R - 1:
			if i == 0:
				while num_items(i_ws) > w0 - 2 * (d - 1):
					pass
				if get_entity_type() != e_cac:
					go_n(sync_c[0], sync_c[1], n)
				harvest()
				w0 = num_items(i_ws)
			else:
				if get_entity_type() != e_cac:
					go_n(sync_c[0], sync_c[1], n)
				use_item(i_ws)
				use_item(i_ws)
	return 0

def cactus_round_orig(weird, R):
	global CJ_N
	global CJ_S
	d = drones()
	n = get_world_size()
	if d <= 4 and n * 1000 + d in bd_cuts():
		if n * 1000 + d == 12004 and not 12004 in BANDS:
			# bd_plan(12, 4) written out (saves 3 s of compute)
			BANDS[12004] = ([(0,1),(0,0),(1,0),(2,0),(3,0),(3,1),(2,1),(2,2),(1,2),(1,3),(0,3),(0,4),(0,5),(0,6),(1,6),(1,5),(2,5),(2,4),(3,4),(3,3),(4,3),(4,2),(5,2),(5,1),(6,1),(6,0),(7,0),(8,0),(9,0),(9,1),(8,1),(8,2),(7,2),(7,3),(6,3),(6,4),(5,4),(5,5),(4,5),(4,6),(3,6),(3,7),(2,7),(2,8),(1,8),(1,9),(0,9),(0,10),(1,10),(1,11),(2,11),(2,10),(3,10),(3,9),(4,9),(4,8),(5,8),(5,7),(6,7),(6,6),(7,6),(7,5),(8,5),(8,4),(9,4),(9,3),(10,3),(10,2),(11,2),(11,3),(11,4),(11,5),(10,5),(10,6),(9,6),(9,7),(8,7),(8,8),(7,8),(7,9),(6,9),(6,10),(5,10),(5,11),(6,11),(7,11),(8,11),(8,10),(9,10),(9,9),(10,9),(10,8),(11,8),(11,9),(11,10),(11,11),(10,11)],[None,South,East,East,East,North,West,North,West,North,West,North,North,North,East,South,East,South,East,South,East,South,East,South,East,South,East,East,East,North,West,North,West,North,West,North,West,North,West,North,West,North,West,North,West,North,West,North,East,North,East,South,East,South,East,South,East,South,East,South,East,South,East,South,East,South,East,South,East,North,North,North,West,North,West,North,West,North,West,North,West,North,West,North,East,East,East,South,East,South,East,South,East,North,North,North,West],[None,North,West,West,West,South,East,South,East,South,East,South,South,South,West,North,West,North,West,North,West,North,West,North,West,North,West,West,West,South,East,South,East,South,East,South,East,South,East,South,East,South,East,South,East,South,East,South,West,South,West,North,West,North,West,North,West,North,West,North,West,North,West,North,West,North,West,North,West,South,South,South,East,South,East,South,East,South,East,South,East,South,East,South,West,West,West,North,West,North,West,North,West,South,South,South,East],[[(South,1,True)],[(North,0,False),(East,2,False)],[(West,1,True),(East,3,False)],[(West,2,True),(North,6,False),(East,4,False)],[(West,3,True),(North,5,False)],[(South,4,True),(West,6,True)],[(South,3,True),(North,7,False),(East,5,False)],[(South,6,True),(West,8,True)],[(North,9,False),(East,7,False)],[(South,8,True),(West,10,True)],[(North,11,False),(East,9,False)],[(South,10,True),(North,12,False)],[(South,11,True),(North,13,False),(East,15,False)],[(South,12,True),(East,14,False)],[(South,15,True),(West,13,True)],[(West,12,True),(North,14,False),(East,16,False)],[(South,17,True),(West,15,True)],[(North,16,False),(East,18,False)],[(South,19,True),(West,17,True)],[(North,18,False),(East,20,False)],[(South,21,True),(West,19,True)],[(North,20,False),(East,22,False)],[(South,23,True),(West,21,True)],[(North,22,False),(East,24,False)],[(South,25,True),(West,23,True)],[(North,24,False),(East,26,False)],[(West,25,True),(East,27,False)],[(West,26,True),(North,30,False),(East,28,False)],[(West,27,True),(North,29,False)],[(South,28,True),(West,30,True)],[(South,27,True),(North,31,False),(East,29,False)],[(South,30,True),(West,32,True)],[(North,33,False),(East,31,False)],[(South,32,True),(West,34,True)],[(North,35,False),(East,33,False)],[(South,34,True),(West,36,True)],[(North,37,False),(East,35,False)],[(South,36,True),(West,38,True)],[(North,39,False),(East,37,False)],[(South,38,True),(West,40,True)],[(North,41,False),(East,39,False)],[(South,40,True),(West,42,True)],[(North,43,False),(East,41,False)],[(South,42,True),(West,44,True)],[(North,45,False),(East,43,False)],[(South,44,True),(West,46,True),(North,48,False)],[(North,47,False),(East,45,False)],[(South,46,True),(East,48,False)],[(South,45,True),(West,47,True),(North,49,False),(East,51,False)],[(South,48,True),(East,50,False)],[(South,51,True),(West,49,True)],[(West,48,True),(North,50,False),(East,52,False)],[(South,53,True),(West,51,True)],[(North,52,False),(East,54,False)],[(South,55,True),(West,53,True)],[(North,54,False),(East,56,False)],[(South,57,True),(West,55,True)],[(North,56,False),(East,58,False)],[(South,59,True),(West,57,True)],[(North,58,False),(East,60,False)],[(South,61,True),(West,59,True)],[(North,60,False),(East,62,False)],[(South,63,True),(West,61,True)],[(North,62,False),(East,64,False)],[(South,65,True),(West,63,True)],[(North,64,False),(East,66,False)],[(South,67,True),(West,65,True),(East,69,False)],[(North,66,False),(East,68,False)],[(West,67,True),(North,69,False)],[(South,68,True),(West,66,True),(North,70,False)],[(South,69,True),(North,71,False)],[(South,70,True),(West,72,True)],[(North,73,False),(East,71,False)],[(South,72,True),(West,74,True)],[(North,75,False),(East,73,False)],[(South,74,True),(West,76,True)],[(North,77,False),(East,75,False)],[(South,76,True),(West,78,True)],[(North,79,False),(East,77,False)],[(South,78,True),(West,80,True)],[(North,81,False),(East,79,False)],[(South,80,True),(West,82,True),(North,84,False)],[(North,83,False),(East,81,False)],[(South,82,True),(East,84,False)],[(South,81,True),(West,83,True),(East,85,False)],[(West,84,True),(East,86,False)],[(South,87,True),(West,85,True)],[(North,86,False),(East,88,False)],[(South,89,True),(West,87,True)],[(North,88,False),(East,90,False)],[(South,91,True),(West,89,True),(East,93,False)],[(North,90,False),(East,92,False)],[(West,91,True),(North,93,False)],[(South,92,True),(West,90,True),(North,94,False)],[(South,93,True),(North,95,False)],[(South,94,True),(West,96,True)],[(East,95,False)]],[False,False,True,True,True,False,True,False,False,False,False,True,True,True,False,True,False,False,False,False,False,False,False,False,False,False,True,True,True,False,True,False,False,False,False,False,False,False,False,False,False,False,False,False,False,True,False,True,True,True,False,True,False,False,False,False,False,False,False,False,False,False,False,False,False,False,True,False,True,True,True,False,False,False,False,False,False,False,False,False,False,True,False,True,True,True,False,False,False,False,True,False,True,True,True,False,False],([0,24,44,72,97],[9,14,5,5]),[None,(North,False),None,None,None,None,None,None,(East,False),(South,True),(East,False),None,None,None,None,None,None,(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),None,None,None,None,None,None,(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),None,None,None,None,None,None,None,None,(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),None,None,None,None,None,None,(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),None,None,None,None,None,None,(North,False),(West,True),(North,False),None,None,None,None,None,None,(East,False)],[False,True,True,True,True,False,True,False,True,False,True,True,True,True,False,True,False,True,False,True,False,True,False,True,False,True,True,True,True,False,True,False,True,False,True,False,True,False,True,False,True,False,True,False,True,False,True,True,True,True,False,True,False,True,False,True,False,True,False,True,False,True,False,True,False,True,False,True,True,True,True,False,True,False,True,False,True,False,True,False,True,False,True,True,True,True,False,True,False,True,False,True,True,True,True,False,False],[(South,True),None,None,None,None,None,None,(West,True),(North,False),(West,True),None,None,None,None,None,None,(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),None,None,None,None,None,None,(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),None,None,None,None,None,None,None,None,(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),(East,False),(South,True),None,None,None,None,None,None,(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),(North,False),(West,True),None,None,None,None,None,None,(South,True),(East,False),(South,True),None,None,None,None,None,None,(West,True),None],[[(South,1)],[],[(West,1)],[(West,2)],[(West,3)],[(South,4),(West,6)],[(South,3)],[(South,6),(West,8)],[],[(South,8),(West,10)],[],[(South,10)],[(South,11)],[(South,12)],[(South,15),(West,13)],[(West,12)],[(South,17),(West,15)],[],[(South,19),(West,17)],[],[(South,21),(West,19)],[],[(South,23),(West,21)],[],[(South,25),(West,23)],[],[(West,25)],[(West,26)],[(West,27)],[(South,28),(West,30)],[(South,27)],[(South,30),(West,32)],[],[(South,32),(West,34)],[],[(South,34),(West,36)],[],[(South,36),(West,38)],[],[(South,38),(West,40)],[],[(South,40),(West,42)],[],[(South,42),(West,44)],[],[(South,44),(West,46)],[],[(South,46)],[(South,45),(West,47)],[(South,48)],[(South,51),(West,49)],[(West,48)],[(South,53),(West,51)],[],[(South,55),(West,53)],[],[(South,57),(West,55)],[],[(South,59),(West,57)],[],[(South,61),(West,59)],[],[(South,63),(West,61)],[],[(South,65),(West,63)],[],[(South,67),(West,65)],[],[(West,67)],[(South,68),(West,66)],[(South,69)],[(South,70),(West,72)],[],[(South,72),(West,74)],[],[(South,74),(West,76)],[],[(South,76),(West,78)],[],[(South,78),(West,80)],[],[(South,80),(West,82)],[],[(South,82)],[(South,81),(West,83)],[(West,84)],[(South,87),(West,85)],[],[(South,89),(West,87)],[],[(South,91),(West,89)],[],[(West,91)],[(South,92),(West,90)],[(South,93)],[(South,94),(West,96)],[]],[[],[(North,0),(East,2)],[(East,3)],[(North,6),(East,4)],[(North,5)],[],[(North,7),(East,5)],[],[(North,9),(East,7)],[],[(North,11),(East,9)],[(North,12)],[(North,13),(East,15)],[(East,14)],[],[(North,14),(East,16)],[],[(North,16),(East,18)],[],[(North,18),(East,20)],[],[(North,20),(East,22)],[],[(North,22),(East,24)],[],[(North,24),(East,26)],[(East,27)],[(North,30),(East,28)],[(North,29)],[],[(North,31),(East,29)],[],[(North,33),(East,31)],[],[(North,35),(East,33)],[],[(North,37),(East,35)],[],[(North,39),(East,37)],[],[(North,41),(East,39)],[],[(North,43),(East,41)],[],[(North,45),(East,43)],[(North,48)],[(North,47),(East,45)],[(East,48)],[(North,49),(East,51)],[(East,50)],[],[(North,50),(East,52)],[],[(North,52),(East,54)],[],[(North,54),(East,56)],[],[(North,56),(East,58)],[],[(North,58),(East,60)],[],[(North,60),(East,62)],[],[(North,62),(East,64)],[],[(North,64),(East,66)],[(East,69)],[(North,66),(East,68)],[(North,69)],[(North,70)],[(North,71)],[],[(North,73),(East,71)],[],[(North,75),(East,73)],[],[(North,77),(East,75)],[],[(North,79),(East,77)],[],[(North,81),(East,79)],[(North,84)],[(North,83),(East,81)],[(East,84)],[(East,85)],[(East,86)],[],[(North,86),(East,88)],[],[(North,88),(East,90)],[(East,93)],[(North,90),(East,92)],[(North,93)],[(North,94)],[(North,95)],[],[(East,95)]])
		pl = bd_plan(n, d)
		if R == 0:
			return
		for r in range(R):
			fan(bd_job, 0, d, d, (pl, weird))
			if get_entity_type() != Entities.Cactus:
				go_n(pl[0][0][0], pl[0][0][1], n)
			harvest()
		return
	if CJ_N != n * 100 + d and n * 100 + d == 1616:
		# the 16x16 layout for 16 drones as worked out below, written out (saves 2.5 s of compute)
		CJ_N = 1616
		CJ_S = ({(0,3):True,(7,0):True,(0,11):True,(15,0):True,(4,15):True,(15,8):True,(12,15):True},{(1,3):True,(7,1):True,(1,11):True,(4,14):True,(14,8):True,(12,14):True},{(0,1):True,(0,2):True,(0,3):True,(0,4):True,(1,4):True,(0,5):True,(5,0):True,(6,0):True,(7,0):True,(8,0):True,(8,1):True,(9,0):True,(0,9):True,(0,10):True,(0,11):True,(0,12):True,(1,12):True,(0,13):True,(13,0):True,(14,0):True,(15,0):True,(15,1):True,(15,2):True,(3,14):True,(2,15):True,(3,15):True,(4,15):True,(5,15):True,(6,15):True,(14,7):True,(15,6):True,(15,7):True,(15,8):True,(15,9):True,(15,10):True,(11,14):True,(10,15):True,(11,15):True,(12,15):True,(13,15):True,(14,15):True},[0,10,18,41,62,85,90,98,120,141,162,183,203,225,237,247,256],[False,False,False,False,False,False,True,False,False,False,False,False,False,False,False,False],[[([(0,1),(0,2),(0,3),(0,4),(1,4),(0,5),(1,1),(0,0),(1,5),(2,4),(0,6)],[[(0,1,False),(1,6,False),(2,7,True)],[(0,2,False),(2,0,True)],[(0,3,False),(2,1,True)],[(0,5,False),(1,4,False),(2,2,True)],[(0,8,False),(1,9,False),(3,3,True)],[(0,10,False),(1,8,False),(2,3,True)]],6)],[([(0,9),(0,10),(0,11),(0,12),(1,12),(0,13),(1,9),(0,8),(1,13),(2,12),(0,14)],[[(0,1,False),(1,6,False),(2,7,True)],[(0,2,False),(2,0,True)],[(0,3,False),(2,1,True)],[(0,5,False),(1,4,False),(2,2,True)],[(0,8,False),(1,9,False),(3,3,True)],[(0,10,False),(1,8,False),(2,3,True)]],6)],[],[],[],[([(5,0),(6,0),(7,0),(8,0),(8,1),(9,0),(5,1),(4,0),(8,2),(9,1),(10,0)],[[(0,6,False),(1,1,False),(3,7,True)],[(1,2,False),(3,0,True)],[(1,3,False),(3,1,True)],[(0,4,False),(1,5,False),(3,2,True)],[(0,8,False),(1,9,False),(2,3,True)],[(0,9,False),(1,10,False),(3,3,True)]],6)],[([(6,15),(5,15),(4,15),(3,15),(2,15),(3,14),(7,15),(6,14),(2,14),(1,15),(3,13)],[[(1,6,False),(2,7,True),(3,1,True)],[(1,0,False),(3,2,True)],[(1,1,False),(3,3,True)],[(1,2,False),(2,5,True),(3,4,True)],[(1,3,False),(2,8,True),(3,9,True)],[(0,3,False),(2,10,True),(3,8,True)]],6)],[],[],[],[],[],[],[([(13,0),(14,0),(15,0),(15,1),(15,2),(13,1),(12,0),(15,3),(14,2)],[[(0,5,False),(1,1,False),(3,6,True)],[(1,2,False),(3,0,True)],[(0,3,False),(3,1,True)],[(0,4,False),(2,2,True)],[(0,7,False),(2,3,True),(3,8,True)]],5)],[([(14,15),(13,15),(12,15),(11,15),(10,15),(11,14),(15,15),(14,14),(10,14),(9,15),(11,13)],[[(1,6,False),(2,7,True),(3,1,True)],[(1,0,False),(3,2,True)],[(1,1,False),(3,3,True)],[(1,2,False),(2,5,True),(3,4,True)],[(1,3,False),(2,8,True),(3,9,True)],[(0,3,False),(2,10,True),(3,8,True)]],6)],[([(14,7),(15,6),(15,7),(15,8),(15,9),(15,10),(14,6),(13,7),(15,5),(15,11),(14,10)],[[(1,2,False),(2,6,True),(3,7,True)],[(0,2,False),(2,8,True),(3,6,True)],[(0,3,False),(2,1,True),(3,0,True)],[(0,4,False),(2,2,True)],[(0,5,False),(2,3,True)],[(0,9,False),(2,4,True),(3,10,True)]],6)]])
	if CJ_N != n * 100 + d:
		# the band layout, worked out once per field size: connectors, the cells left empty beside
		# them, the junction chains and each drone's path with what to do on every cell
		CJ_N = n * 100 + d
		CN = {}
		DR = {}
		CH = []
		q = 3
		while q <= 2 * n - 2:
			if (q // 4) % 2 == 0:
				if q < n - 1:
					c = (0, q)
					DR[(1, q)] = True
					ch = [(0, q - 2), (0, q - 1), c, (0, q + 1), (1, q + 1), (0, q + 2)]
				elif q == n - 1:
					c = (0, q)
					ch = [(0, q - 2), (0, q - 1), c, (1, q), (2, q)]
				else:
					x0 = q - n + 1
					c = (x0, n - 1)
					DR[(x0, n - 2)] = True
					ch = [(x0 - 1, n - 2), (x0 - 2, n - 1), (x0 - 1, n - 1), c, (x0 + 1, n - 1), (x0 + 2, n - 1)]
			else:
				if q < n - 1:
					c = (q, 0)
					DR[(q, 1)] = True
					ch = [(q - 2, 0), (q - 1, 0), c, (q + 1, 0), (q + 1, 1), (q + 2, 0)]
				elif q == n - 1:
					c = (q, 0)
					ch = [(q - 2, 0), (q - 1, 0), c, (q, 1), (q, 2)]
				else:
					y0 = q - n + 1
					c = (n - 1, y0)
					DR[(n - 2, y0)] = True
					ch = [(n - 2, y0 - 1), (n - 1, y0 - 2), (n - 1, y0 - 1), c, (n - 1, y0 + 1), (n - 1, y0 + 2)]
			CN[c] = True
			CH.append(ch)
			q += 4
		JC = {}
		for ch in CH:
			for b in ch:
				JC[b] = True
		# paths: the field's column-by-column snake (cell g is column g // n) cut into one stretch
		# per drone; each drone ends where its stretch started (plant out, fix back), or walks it
		# the other way round to end next to its junction. Junction drones get shorter stretches.
		N = n * n
		CUT = []
		for t in range(d + 1):
			CUT.append(t * N // d)
		HAS = []
		CO = []
		for it in range(2):
			RV = []
			OWN = []
			for t in range(d):
				RV.append(False)
				OWN.append([])
			for c in range(len(CH)):
				ch = CH[c]
				best = None
				for e in [0, len(ch) - 1]:
					cx = ch[e][0]
					cy = ch[e][1]
					if it > 0:
						t0 = CO[c]
						ts = [t0]
					else:
						g = cx * n + cy
						if cx % 2 == 1:
							g = cx * n + n - 1 - cy
						t0 = g * d // N
						ts = range(max(0, t0 - 1), min(d, t0 + 2))
					for t in ts:
						for r in [False, True]:
							if len(OWN[t]) > 0 and r != RV[t]:
								continue
							g = CUT[t]
							if r:
								g = CUT[t + 1] - 1
							ex = g // n
							ey = g % n
							if ex % 2 == 1:
								ey = n - 1 - ey
							ax = abs(cx - ex)
							ay = abs(cy - ey)
							cost = min(ax, n - ax) + min(ay, n - ay) + 1000 * len(OWN[t])
							if best == None or cost < best[0]:
								best = (cost, t, r, e)
				t = best[1]
				RV[t] = best[2]
				if it == 0:
					CO.append(t)
				cells = ch
				if best[3] > 0:
					cells = []
					for b in ch:
						cells.insert(0, b)
				OWN[t].append(cells)
			if it > 0:
				break
			# junction drones get CJ_D cells less per junction
			k = len(CH)
			acc = 0
			adj = []
			for t in range(d):
				adj.append(0)
			ad = {1616: [1, -1, 2, 0, 2, -4, -1, 0, 0, 0, 0, -1, 1, 3, 1, 0], 1204: [3, -2, -1, 0]}
			if n * 100 + d in ad:
				adj = ad[n * 100 + d]
			ma = 0
			for t in range(d):
				ma += adj[t] / d
			cd = CJ_D
			if d < 8:
				cd = CJ_D4
			for t in range(d):
				acc += (N + cd * k) / d - cd * len(OWN[t]) + adj[t] - ma
				CUT[t + 1] = min(N, (acc + 0.5) // 1)
			CUT[d] = N
		for t in range(d):
			cl2 = []
			for cells in OWN[t]:
				# R: the chain's cells, then the band cells next to them; NB[k]: (dir, index in R,
				# is lower) for chain cell k's cactus neighbours
				RC = []
				for b in cells:
					RC.append(b)
				m = len(RC)
				NB = []
				for b in cells:
					v = []
					for dd in range(4):
						x2 = b[0] + DX[dd]
						y2 = b[1] + DY[dd]
						if x2 >= 0 and x2 < n and y2 >= 0 and y2 < n and (((x2 + y2) % 4 != 3 and not (x2, y2) in DR) or (x2, y2) in CN):
							if not (x2, y2) in RC:
								RC.append((x2, y2))
							j = 0
							while RC[j] != (x2, y2):
								j += 1
							v.append((dd, j, dd >= 2))
					NB.append(v)
				cl2.append((RC, NB, m))
			OWN[t] = cl2
		CJ_S = (CN, DR, JC, CUT, RV, OWN)
	sf = not weird and d >= 16
	R0 = R
	if R > 1:
		# the first round on its own: plants it clears could yield weird substance, which the
		# drones of the rounds after it count to tell they are done
		fan(cactus3_job, 0, d, d, (weird, 1, sf, 0, R0))
		go(0, 0)
		harvest()
		R -= 1
	fan(cactus3_job, 0, d, d, (weird, R, sf, R0 - R, R0))
	if get_entity_type() != Entities.Cactus:
		go(0, 0)
	harvest()


def cactus_round(weird, R):
	global B3_LT_12
	global B3_LT_16
	d = drones()
	n = get_world_size()
	if n == 12 and d == 4:
		pl12 = b3_get_plan12()
		cl0 = get_time() - B3_LT_12 < 1.0
		if not weird and num_unlocked(Unlocks.Mazes) == 1 and R == 1:
			fan(b3_job12, 0, d, d, (pl12, (0,), False))
			if get_entity_type() != Entities.Cactus:
				go_n(0, 0, n)
			harvest()
			B3_LT_12 = get_time()
			return
		if weird and num_unlocked(Unlocks.Mazes) == 2 and num_items(Items.Cactus) < 30000 and num_items(Items.Pumpkin) >= 3 * B3_CELLS_12 * 2 * lvl_mult(Unlocks.Cactus) and num_items(Items.Weird_Substance) >= 40:
			fan(b3_job12, 0, d, d, (pl12, (2, 1, 0), cl0))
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
		fan(b3_job12, 0, d, d, (pl12, tuple(wmodes), cl0))
		if get_entity_type() != Entities.Cactus:
			go_n(0, 0, n)
		harvest()
		B3_LT_12 = get_time()
		return
	if n == 16 and d == 16:
		pl16 = b3_get_plan16()
		can_wat = (not weird) and num_unlocked(Unlocks.Cactus) >= 3
		cl0 = (not weird) and num_unlocked(Unlocks.Cactus) >= 3 and (get_time() - B3_LT_16 < 1.0)
		fan(b3_job16, 0, d, d, (pl16, weird, R, can_wat, cl0))
		if get_entity_type() != Entities.Cactus:
			go_n(0, 0, n)
		harvest()
		B3_LT_16 = get_time()
		return
	cactus_round_orig(weird, R)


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
MZ_SUNW = 1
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
	adj = MZ_ADJ
	prb = MZ_PROBE
	if x in prb:
		pr = prb[x]
	else:
		n = MZ_N
		px = x % n
		py = x // n
		ax = adj[x]
		pr = []
		if py < n - 1 and not (0 in ax):
			pr.append((0, North, 2, x + n))
		if px < n - 1 and not (1 in ax):
			pr.append((1, East, 3, x + 1))
		if py > 0 and not (2 in ax):
			pr.append((2, South, 0, x - n))
		if px > 0 and not (3 in ax):
			pr.append((3, West, 1, x - 1))
		prb[x] = pr
	if len(pr) == 0:
		return False
	got = False
	for e in pr:
		if can_move(e[1]):
			got = True
			k = e[0]
			y = e[3]
			adj[x].append(k)
			if y in adj:
				adj[y].append(e[2])
				if y in prb:
					py = prb[y]
					b = e[2]
					for j in range(len(py)):
						if py[j][0] == b:
							py.pop(j)
							break
			else:
				adj[y] = [e[2]]
				if not (y in MZ_DP):
					MZ_DP[y] = MZ_DP[x] + 1
					MZ_PD[y] = k
				if x in MZ_PATH and len(MZ_PATH[x]) < MZ_RACE:
					MZ_PATH[y] = MZ_PATH[x] + [k]
	if got:
		keep = []
		ax = adj[x]
		for e in pr:
			if not (e[0] in ax):
				keep.append(e)
		prb[x] = keep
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


def mz_explore(si):
	# si: start cell -> drone index. Depth first from here, never into another start.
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
	n = MZ_N
	global DD
	DD = [n, 1, -n, -1]
	me = MZ_ME
	c = get_pos_x() + get_pos_y() * n
	root = c
	rx = c % n
	ry = c // n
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
		if can_move(DIRS[k]):
			nc = c + DX[k] + DY[k] * n
			if nc in dp:
				pass
			elif nc in si:
				pd[nc] = k
				dp[nc] = 1
				found.append(nc)
			else:
				ks.append(k)
	kids.append(ks)
	pending = len(ks)
	nd = 0
	while pending > 0:
		ks = kids[-1]
		if len(ks) > 0:
			k = ks.pop()
			pending -= 1
			nc = c + DD[k]
			if nc in dp:
				continue
			move(DIRS[k])
			if len(si) <= MZ_EXP_USE and get_entity_type() == Entities.Treasure and num_items(Items.Gold) < MZ_GOAL:
				use_item(Items.Weird_Substance, MZ_COST)
			stack.append(k)
			nd = dp[c] + 1
			adj[c].append(k)
			par[nc] = c
			c = nc
			pd[c] = k
			dp[c] = nd
			order.append(c)
			b = BACK[k]
			adj[c] = [b]
			ks = []
			ks2 = []
			hit = False
			tie = False
			# with MZ_ORDER -1 the sides back toward my start's row or column go last on the list
			# (explored first); tw[k] is (DX[k] * cx + DY[k] * cy) * MZ_ORDER > 0
			cx = c % n - rx
			cy = c // n - ry
			if MZ_ORDER < 0:
				tw = [cy < 0, cx < 0, cy > 0, cx > 0]
			elif MZ_ORDER > 0:
				tw = [cy > 0, cx > 0, cy < 0, cx < 0]
			else:
				tw = [False, False, False, False]
			for k2 in range(4):
				if k2 != b and can_move(DIRS[k2]):
					nc = c + DD[k2]
					if nc in dp:
						pass
					elif nc in si:
						pd[nc] = k2
						dp[nc] = nd + 1
						found.append(nc)
						hit = True
						if si[nc] < me:
							tie = True
					elif tw[k2]:
						ks2.append(k2)
					else:
						ks.append(k2)
			if len(ks2) > 0:
				ks = ks + ks2
			kids.append(ks)
			pending += len(ks)
			if MZ_PRUNE and hit and len(si) >= MZ_PRUNE_MIN:
				# whatever hangs off this path past its middle is the other drone's: skip it
				h = nd + 1
				L = nd
				while L >= 0 and (2 * L > h or (2 * L == h and tie)):
					pending -= len(kids[L])
					kids[L] = []
					L -= 1
		else:
			kids.pop()
			k = stack.pop()
			move(RDIRS[k])
			c = c - DD[k]
	# cut every path to another start at its middle (ties to the lower index)
	cut = {}
	for f in found:
		j = si[f]
		h = dp[f]
		k = pd[f]
		x = f - DX[k] - DY[k] * n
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
	# adj: the open sides of every cell walked (tree edges for now; walls only ever come down)
	MZ_ADJ = adj
	MZ_OWN = own
	MZ_SC = False
	MZ_PROBE = {}
	path = mz_paths(park)
	MZ_PATH = path
	MZ_PD = pd
	MZ_DP = dp
	MZ_OWN = own
	MZ_ROOT = root
	MZ_PARK = park
	MZ_CUR = c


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


def mz_serve(goal, per, cost, g0, park):
	# 0: done, 1: the maze's uses are spent, 2: I harvested the spent maze
	global MZ_CUR
	global MZ_PATH
	global MZ_SC
	n = MZ_N
	own = MZ_OWN
	known = MZ_DP
	paths = MZ_PATH
	dd = [n, 1, -n, -1]
	dirs = DIRS
	rdirs = RDIRS
	home = MZ_PARK
	race = MZ_RACE
	rep = 0
	lim = g0 + 300 * per
	cur = MZ_CUR
	if park:
		mz_walk(cur, home, 9999)
		cur = home
	last = -1
	seen = 0
	adopt = -1
	while True:
		if MZ_MD > 0:
			if MZ_BUY > 0 and MZ_ME == 0 and num_items(Items.Gold) >= MZ_BUY:
				unlock(Unlocks.Megafarm)
				log("MZ bought " + str(num_unlocked(Unlocks.Megafarm)))
			if max_drones() > MZ_MD:
				MZ_CUR = cur
				return 3
		t = measure()
		if t == None:
			MZ_CUR = cur
			if num_items(Items.Gold) >= goal:
				return 0
			return 1
		c = t[0] + t[1] * n
		go_for = False
		if c != last:
			# a new spot: mine, or close enough to my park to race its owner for it
			last = c
			seen = get_time()
			if num_items(Items.Gold) > lim:
				# this is the next maze already: my map is stale
				MZ_CUR = cur
				return 1
			if c in own:
				go_for = True
			else:
				if num_items(Items.Gold) >= goal:
					return 0
				if park:
					go_for = cur == home and c in paths and len(paths[c]) <= race
				else:
					go_for = c in known and mz_dist(cur, c) <= MZ_RACE2
		elif MZ_LOST > 0 and not (c in known) and (c % n) * MZ_GX // n + ((c // n) * MZ_GY // n) * MZ_GX == MZ_ME:
			# in my block but on nobody's map I know of: after a long wait, search the maze for it
			deadline = seen + MZ_LOST
			while c == last and get_time() < deadline:
				t = measure()
				if t == None:
					c = -2
				else:
					c = t[0] + t[1] * n
			if c == last:
				x = get_pos_x() + get_pos_y() * n
				p = mz_seek(c, True)
				if get_pos_x() + get_pos_y() * n == c:
					use_item(Items.Weird_Substance, cost)
					if MZ_HEAL and x in known:
						# nobody maps this spot: the way I found to it becomes mine, so the next
						# treasure there is fetched at once instead of after another search
						pd = MZ_PD
						adj = MZ_ADJ
						if not (x in adj):
							adj[x] = []
						for k in p:
							y = x + DX[k] + DY[k] * n
							if not (y in known):
								pd[y] = k
								known[y] = known[x] + 1
							if not (y in adj):
								adj[y] = []
							if not (k in adj[x]):
								adj[x].append(k)
								adj[y].append(BACK[k])
							own[y] = True
							if x in paths:
								if not (y in paths) or len(paths[x]) + 1 < len(paths[y]):
									paths[y] = paths[x] + [k]
							x = y
						# and the cells round it that nobody I know of maps, depth first
						st2 = []
						todo = [[]]
						for k in range(4):
							if can_move(DIRS[k]) and not ((x + DX[k] + DY[k] * n) in known):
								todo[0].append(k)
						left = MZ_HEALN
						while len(todo) > 0:
							if len(todo[-1]) > 0 and left > 0:
								k = todo[-1].pop()
								y = x + DX[k] + DY[k] * n
								if y in known or not move(DIRS[k]):
									continue
								left -= 1
								pd[y] = k
								known[y] = known[x] + 1
								adj[x].append(k)
								adj[y] = [BACK[k]]
								own[y] = True
								if x in paths:
									paths[y] = paths[x] + [k]
								st2.append(k)
								x = y
								ks = []
								for k2 in range(4):
									if k2 != BACK[k] and can_move(DIRS[k2]) and not ((x + DX[k2] + DY[k2] * n) in known):
										ks.append(k2)
								todo.append(ks)
							else:
								todo.pop()
								if len(st2) > 0 and len(todo) > 0:
									k = st2.pop()
									move(RDIRS[k])
									x = x - DX[k] - DY[k] * n
				for i in range(len(p) - 1, -1, -1):
					move(RDIRS[p[i]])
		elif c in known:
			# not mine, but on my map: fetch it if its owner has not come for a while
			deadline = seen + MZ_RESCUE
			if seen < MZ_UP + MZ_EARLY:
				# the maze is new: its owner is likely still mapping its cells
				deadline = seen + MZ_RESCUE_E
			while c == last and get_time() < deadline:
				t = measure()
				if t == None:
					c = -2
				else:
					c = t[0] + t[1] * n
			go_for = c == last
			if go_for and MZ_ADOPT > 0 and c in MZ_ADJ:
				adopt = c
		else:
			# wait for it to move (skippable: only reads the farm)
			while c == last:
				t = measure()
				if t == None:
					c = -2
				else:
					c = t[0] + t[1] * n
		if go_for:
			if cur == home and c in paths:
				for k in paths[c]:
					move(dirs[k])
			elif MZ_VIA and cur in paths and c in paths:
				# from where I stand: back to where my way from the park and its way to the
				# spot part, then on (shorter than the map's tree once walls have come down)
				p = paths[cur]
				q = paths[c]
				j = 0
				m = min(len(p), len(q))
				while j < m and p[j] == q[j]:
					j += 1
				if not (MZ_SC and mz_walk(cur, c, len(p) + len(q) - 2 * j)):
					# (while no wall has come down on my map, the ways are its tree: this is its path)
					for i in range(len(p) - 1, j - 1, -1):
						move(rdirs[p[i]])
					for i in range(j, len(q)):
						move(dirs[q[i]])
			else:
				mz_walk(cur, c, 9999)
			cur = c
			if num_items(Items.Gold) >= goal:
				if get_entity_type() == Entities.Treasure:
					harvest()
				return 0
			ok = use_item(Items.Weird_Substance, cost)
			if ok:
				# the treasure can come back to this cell after a find elsewhere: see it as new
				last = -1
			if adopt >= 0:
				mz_adopt(adopt)
				adopt = -1
			if not ok:
				g = num_items(Items.Gold)
				# out of weird substance (a short final maze): cash the treasure in rather than spin
				if (g >= lim or num_items(Items.Weird_Substance) < cost) and get_entity_type() == Entities.Treasure:
					harvest()
					if num_items(Items.Gold) > g:
						MZ_CUR = cur
						return 2
			until = get_time() + rep
			if park:
				nxt = -1
				if ok and MZ_NEXT:
					# where the treasure goes next: if it is mine, go straight there
					t = measure()
					while t != None and t[0] + t[1] * n == c:
						t = measure()
					if t != None:
						nxt = t[0] + t[1] * n
				if nxt in own:
					pass
				elif c in paths:
					p = paths[c]
					# on the way back, look for walls that came down, then re-plan
					x = c
					got = mz_try(x)
					wk = [x]
					for i in range(len(p) - 1, -1, -1):
						if MZ_NEXT2:
							t = measure()
							if t != None:
								y = t[0] + t[1] * n
								if y != nxt and y in own:
									break
							elif MZ_HOME:
								# the maze is gone: off to my start for the next one, the short way
								break
						k = p[i]
						move(rdirs[k])
						x = x - dd[k]
						wk.append(x)
						if mz_try(x):
							got = True
					if got:
						# every side found open is next to a cell I walked: shorten the ways over
						# those sides and pass the gain on (cheaper than a new search from the park)
						adj = MZ_ADJ
						q = []
						for x2 in wk:
							if not (x2 in paths):
								continue
							for k in adj[x2]:
								y = x2 + dd[k]
								if not (y in paths):
									if len(paths[x2]) < race:
										paths[y] = paths[x2] + [k]
										if y in adj:
											q.append(y)
								elif len(paths[x2]) + 1 < len(paths[y]):
									paths[y] = paths[x2] + [k]
									q.append(y)
								elif len(paths[y]) + 1 < len(paths[x2]):
									paths[x2] = paths[y] + [BACK[k]]
									q.append(x2)
						j = 0
						while j < len(q):
							x2 = q[j]
							j += 1
							px = paths[x2]
							L = len(px) + 1
							for k in adj[x2]:
								y = x2 + dd[k]
								if y in paths:
									if L < len(paths[y]):
										paths[y] = px + [k]
										q.append(y)
								elif L <= race:
									paths[y] = px + [k]
									if y in adj:
										q.append(y)
						MZ_PATH = paths
						MZ_SC = True
					cur = x
				else:
					mz_walk(cur, home, 9999)
					cur = home
			while get_time() < until:
				pass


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
		MZ_ADOPT = 0
	if max_drones() == 2:
		MZ_RACE = 8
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
		while r == 3:
			# the next Megafarm level is bought: its gold is gone, and there are drones to spare
			sp = MZ_SPENT
			goal -= sp
			g0 -= sp
			MZ_MD = max_drones()
			mz_split(goal, per, cost, g0, park)
			MZ_MD = max_drones()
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
		i = idx[j]
		h = spawn_drone(mz_life, i, goal, stop, st, 0, park)
		if h != None:
			hs.append(h)
		ready = max(ready, t + act * (j + 2 + dist[i]))
	ready = max(ready, get_time() + act * (dist[0] + 2))
	mz_life(0, goal, stop, st, ready, park)
	for h in hs:
		wait_for(h)



# ---- dinosaur snake (dinosaurs.py, whole field) ------------------------------------------------

FREE_LIMIT = 26
PLAN = True
MARGIN = 1
ROOM = 1
SN = 0
SS = 0
SHORTCUT_LIMIT = 0
K2 = 80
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


def dir_to(a, b):
	if b[0] > a[0]:
		return East
	if b[0] < a[0]:
		return West
	if b[1] > a[1]:
		return North
	return South


def mk_path(j, m, N):
	# cells (x, y) of segment route j (0: one block, mode m; j > 0: j skipped blocks + the
	# apple block, detour into the skipped area at column 2 + 2m), y relative to the segment
	W = N - 1
	p = []
	if j == 0 and m >= 3:
		# a route that reaches some of the block's cells early (found offline: the shortest way
		# to each cell that still leaves a way through the rest, and the routes a search made
		# from them most often when the apple came up inside the block)
		ws = ['ENWNEESSEEEEEEEEEEEENWWWWWWWWWWWNEEEEEEEEEEENWWWWWWWWWWWWWW', 'EENWWNEEESSEEEEEEEEEEENWWWWWWWWWWNEEEEEEEEEENWWWWWWWWWWWWWW', 'EENNESSEEEEEEEEEEENWWWWWWWWWWNEEEEEEEEEENWWWWWWWWWWWWWSSWNN', 'EEENWWWNEEEESSEEEEEEEEEENWWWWWWWWWNEEEEEEEEENWWWWWWWWWWWWWW', 'EEENNESSEEEEEEEEEENWWWWWWWWWNEEEEEEEEENWWWWWWWWWWWWWSESWWNN', 'EEEENWWWWNEEEEESSEEEEEEEEENWWWWWWWWNEEEEEEEENWWWWWWWWWWWWWW', 'EEEENNESSEEEEEEEEENWWWWWWWWNEEEEEEEENWWWWWWWWWWWWWSEESWWWNN', 'EEEEENWWWWWNEEEEEESSEEEEEEEENWWWWWWWNEEEEEEENWWWWWWWWWWWWWW', 'EEEEENNESSEEEEEEEENWWWWWWWNEEEEEEENWWWWWWWWWWWWWSEEESWWWWNN', 'EEEEEENWWWWWWNEEEEEEESSEEEEEEENWWWWWWNEEEEEENWWWWWWWWWWWWWW', 'EEEEEENNESSEEEEEEENWWWWWWNEEEEEENWWWWWWWWWWWWWSEEEESWWWWWNN', 'EEEEEEENWWWWWWWNEEEEEEEESSEEEEEENWWWWWNEEEEENWWWWWWWWWWWWWW', 'EEEEEEENNESSEEEEEENWWWWWNEEEEENWWWWWWWWWWWWWSEEEEESWWWWWWNN', 'EEEEEEEENWWWWWWWWNEEEEEEEEESSEEEEENWWWWNEEEENWWWWWWWWWWWWWW', 'EEEEEEEENNESSEEEEENWWWWNEEEENWWWWWWWWWWWWWSEEEEEESWWWWWWWNN', 'EEEEEEEEENWWWWWWWWWNEEEEEEEEEESSEEEENWWWNEEENWWWWWWWWWWWWWW', 'EEEEEEEEENNESSEEEENWWWNEEENWWWWWWWWWWWWWSEEEEEEESWWWWWWWWNN', 'EEEEEEEEEEEEEENNNWWWWWWWWWWWWWSEEEEEEEEEEEESWWWWWWWWWWWWWNN', 'EEEEEEEEEENWWWWWWWWWWNEEEEEEEEEEESSEEENWWNEENWWWWWWWWWWWWWW', 'EEEEEEEEEENNESSEEENWWNEENWWWWWWWWWWWWWSEEEEEEEESWWWWWWWWWNN', 'EEEEEEEEEEENWWWWWWWWWWWNEEEEEEEEEEEESSEENWNENWWWWWWWWWWWWWW', 'EEEEEEEEEEENNESSEENWNENWWWWWWWWWWWWWSEEEEEEEEESWWWWWWWWWWNN', 'EEEEEEEEEEEENWWWWWWWWWWWWNEEEEEEEEEEEEESSENNNWWWWWWWWWWWWWW', 'EEEEEEEEEEEENNESSENNNWWWWWWWWWWWWWSEEEEEEEEEESWWWWWWWWWWWNN', 'EEEEEEEEEEEENESENNNWSWNWWWWWWWWWWWSEEEEEEEEEESWWWWWWWWWWWNN', 'EEEEEEEEEEEEEENNNWWWWWWWWWSEEEEEEEESWWWWWWWWWWWWWNEEEENWWWW', 'EEEEEEEEEEEEEENNNWWWWWWWWWWWWSEEEEEEEEEEESWWWWWWWWWWWWWNENW', 'EEEEEEEEEEEEEENNNWWWWWWWWSEEEEEEESWWWWWWWWWWWWWNEEEEENWWWWW', 'EEEEEEEEEEEEEENNNWSSWWWWWWWWWWWWWNEEEEEEEEEEEENWWWWWWWWWWWW', 'EEEEEEEEEEEEEENNNWWWWWWWWWWSEEEEEEEEESWWWWWWWWWWWWWNEEENWWW', 'EEEEEEEEEEEEEENNNWWWWSEEESWWWWWWWWWWWWWNEEEEEEEEENWWWWWWWWW', 'EEEEEEEEEEEEEENNNWWWWWWWWWWWSEEEEEEEEEESWWWWWWWWWWWWWNEENWW', 'EENNEEEEEEEEEEESWWWWWWWWWWSEEEEEEEEEEENNNWWWWWWWWWWWWWSSWNN', 'NNESSEEEEEEEEEEEEENWWWWWWWWWWWWNEEEEEEEEEEEENWWWWWWWWWWWWWW', 'EEEEEEEEEEEEEENNNWWWSEESWWWWWWWWWWWWWNEEEEEEEEEENWWWWWWWWWW', 'NNEEEEEEEEEEEEESWWWWWWWWWWWWSEEEEEEEEEEEEENNNWWWWWWWWWWWWWW', 'EEEEEEEEEEEEEENNNWWWWWWWSEEEEEESWWWWWWWWWWWWWNEEEEEENWWWWWW']
		x = 1
		y = 0
		p.append((x, y))
		for c in ws[m - 3]:
			if c == "E":
				x += 1
			elif c == "W":
				x -= 1
			elif c == "N":
				y += 1
			else:
				y -= 1
			p.append((x, y))
		return p
	if j == 0:
		if m == 0:
			for y in range(4):
				if y % 2 == 0:
					xs = range(1, W + 1)
				else:
					xs = range(W, 0, -1)
				for x in xs:
					p.append((x, y))
		elif m == 1:
			for x in range(1, W + 1):
				p.append((x, 0))
			i = 0
			for x in range(W, 0, -1):
				if i % 2 == 0:
					ys = range(1, 4)
				else:
					ys = range(3, 0, -1)
				for y in ys:
					p.append((x, y))
				i += 1
		else:
			i = 0
			for x in range(1, W + 1):
				if i % 2 == 0:
					ys = range(0, 3)
				else:
					ys = range(2, -1, -1)
				for y in ys:
					p.append((x, y))
				i += 1
			for x in range(W, 0, -1):
				p.append((x, 3))
		return p
	a = 2 + 2 * m
	r0 = 4 * j
	for y in range(r0 + 1):
		p.append((1, y))
	for x in range(1, W + 1):
		if x % 2 == 1:
			ys = range(r0, r0 + 3)
		else:
			ys = range(r0 + 2, r0 - 1, -1)
		for y in ys:
			if x != 1 or y != r0:
				p.append((x, y))
		if x == a:
			for ri in range(r0):
				y = r0 - 1 - ri
				if ri % 2 == 0:
					xs = range(a, 1, -1)
				else:
					xs = range(2, a + 1)
				for xx in xs:
					p.append((xx, y))
			for ri in range(r0):
				if ri % 2 == 0:
					xs = range(a + 1, W + 1)
				else:
					xs = range(W, a, -1)
				for xx in xs:
					p.append((xx, ri))
	for x in range(W, 0, -1):
		p.append((x, r0 + 3))
	return p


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
		pd = {c: -1}
		dp = {c: 0}
		stack = []
		kids = []
		ks = []
		for k in range(4):
			if can_move(dirs[k]):
				ks.append(k)
		kids.append(ks)
		pending = len(ks)
		if max_drones() == 1:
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
					nd = dp[c] + 1
					c = nc
					pd[c] = k
					dp[c] = nd
					b = bk[k]
					ks = []
					for k2 in range(4):
						if k2 != b and can_move(dirs[k2]):
							if not ((c + dd[k2]) in dp):
								ks.append(k2)
					kids.append(ks)
					pending += len(ks)
				else:
					kids.pop()
					k = stack.pop()
					move(rdirs[k])
					c -= dd[k]
			MZ_PD = pd
			MZ_DP = dp
			MZ_CUR = c
			MZ_ROOT = root
			MZ_PARK = root
			return
		par = {c: c}
		adj = {c: []}
		order = [c]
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
				nd = dp[c] + 1
				adj[c].append(k)
				par[nc] = c
				c = nc
				pd[c] = k
				dp[c] = nd
				order.append(c)
				b = bk[k]
				adj[c] = [b]
				ks = []
				for k2 in range(4):
					if k2 != b and can_move(dirs[k2]):
						if not ((c + dd[k2]) in dp):
							ks.append(k2)
				kids.append(ks)
				pending += len(ks)
			else:
				kids.pop()
				k = stack.pop()
				move(rdirs[k])
				c -= dd[k]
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
	rx = c % n
	ry = c // n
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
				found.append(nc)
			else:
				ks.append(k)
	kids.append(ks)
	pending = len(ks)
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
			nd = dp[c] + 1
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
			cx = c % n - rx
			cy = c // n - ry
			tw = [cy < 0, cx < 0, cy > 0, cx > 0]
			for k2 in range(4):
				if k2 != b and can_move(dirs[k2]):
					nc = c + dd[k2]
					if nc in dp:
						pass
					elif nc in si:
						pd[nc] = k2
						dp[nc] = nd + 1
						found.append(nc)
						hit = True
						if si[nc] < me:
							tie = True
					elif tw[k2]:
						ks2.append(k2)
					else:
						ks.append(k2)
			if len(ks2) > 0:
				ks = ks + ks2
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
	cut = {}
	for f in found:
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


def block_setup(N):
	# rows 4s..4s+3, columns 1..N-1 form block s; column 0 is the way back down.
	# A segment is one block walked in one of NMODES ways, or j skipped blocks plus the block
	# after them; every route enters at (1, 4s) and leaves at the segment's top left corner.
	# The routes are worked out on BG_BLK drones of their own while the first snake runs
	# (the block phase comes 40 s in); get_blocks() collects them.
	NBLK = N // 4
	# the block routes form a tree (routes that start alike share a branch). DV[m]: pairs
	# DV[m][i]: the branch route m is on at its cell i; TB[branch][x * 4 + y]:
	# the route of that branch that reaches cell (x, y) of the block soonest (a letter)
	TB = ['AAAAACCAADCUAEFUAGFUAIHUAKJUAMLUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAADDAADDUAEFUAGFUAIHUAKJUAMLUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAEEAAEEUAEFUAGFUAIHUAKJUAMLUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAGGAAGGUAGGUAGHUAIHUAKJUAMLUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAIIAAIIUAIIUAIIUAIJUAKJUAMLUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAKKAAKKUAKKUAKKUAKKUAKLUAMLUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAMMAAMMUAMMUAMMUAMMUAMMUAMNUAONUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAOOAAOOUAOOUAOOUAOOUAOOUAOOUAOPUAQPUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAAQQAAQQUAQQUAQQUAQQUAQQUAQQUAQQUAQRUASRUAVTUAXWUAZYUAbaBAABB', 'AAAAASSAASSUASSUASSUASSUASSUASSUASnUASnUASTUAVTUAXWUAZYUAbaBAABB', 'AAAAAVVAAVVUAVVUAVVUAVVUAVVUAVeUAVnUAVnUAVnUAVWUAXWUAZYUAbaBAABB', 'AAAAAXXAAXXUAXXUAXXUAXXUAXcUAXeUAXnUAXnUAXnUAXhUAXYUAZYUAbaBAABB', 'AAAAAZZAAZZUAZZUAZZUAZgUAZcUAZeUAZnUAZnUAZnUAZhUAZlUAZaUAbaBAABB', 'AAAAAAAAAAAUAAdUAAiUAAgUAAcUAAeUAAnUAAnUAAnUAAhUAAlUAABUAABBAABB', 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA', 'AAAABffBBfUUBfdUBfiUBfgUBfcUBfeUBfnUBfnUBfnUBfhUBflUBBBUBBBBBBBB', 'AAAABffBBffBBffBBffBBffBBffBBfBBBfBBBfBBBfBBBfBBBfBBBBBBBBBBBBBB', 'AAAABBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB', 'AAAACCCCCCCCCCmCkCmCkCmCkCmCkCmCkCmCkmmCkmmCkmmCkmmCkmmCkmmCkkCC', 'AAAACCCCCCCCCCCCkCCCkCCCkCCCkCCCkCCCkCCCkkCCkkCCkkCCkkCCkkCCkkCC', 'AAAACCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC', 'AAAADDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD', 'AAAAEEEEEEEFEEFFFFFFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFFFF', 'AAAAEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE', 'AAAAFFFFFFFFFFFFFFFFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFjjFFFFF', 'AAAAFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF', 'AAAAGGGGGGGHGGGHGGHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH', 'AAAAGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG', 'AAAAHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH', 'AAAAIIIIIIIJIIIJIIIJIIJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJ', 'AAAAIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII', 'AAAAJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJ', 'AAAAKKKKKKKLKKKLKKKLKKKLKKLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL', 'AAAAKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK', 'AAAALLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL', 'AAAAMMMMMMMNMMMNMMMNMMMNMMMNMMNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNN', 'AAAAMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM', 'AAAANNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNN', 'AAAAOOOOOOOPOOOPOOOPOOOPOOOPOOOPOOPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP', 'AAAAOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO', 'AAAAPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP', 'AAAAQQQQQQQRQQQRQQQRQQQRQQQRQQQRQQQRQQRRRRRRRRRRRRRRRRRRRRRRRRRR', 'AAAAQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ', 'AAAARRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR', 'AAAASSSSSSSTSSSTSSSTSSSTSSSTSSSTSSSTSSSTSSTTTTTTTTTTTTTTTTTTTTTT', 'AAAASSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS', 'AAAATTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT', 'AAAAUllUUlUUUldUUliUUlgUUlcUUleUUlnUUlnUUlnUUlhUUllUUllUUllUUUUU', 'AAAAUhhUUhUUUhdUUhiUUhgUUhcUUheUUhnUUhnUUhnUUhhUUhhUUhhUUhhUUUUU', 'AAAAUnnUUnUUUndUUniUUngUUncUUneUUnnUUnnUUnnUUnnUUnnUUnnUUnnUUUUU', 'AAAAUeeUUeUUUedUUeiUUegUUecUUeeUUeeUUeeUUeeUUeeUUeeUUeeUUeeUUUUU', 'AAAAUccUUcUUUcdUUciUUcgUUccUUccUUccUUccUUccUUccUUccUUccUUccUUUUU', 'AAAAUggUUgUUUgdUUgiUUggUUggUUggUUggUUggUUggUUggUUggUUggUUggUUUUU', 'AAAAUiiUUiUUUidUUiiUUiiUUiiUUiiUUiiUUiiUUiiUUiiUUiiUUiiUUiiUUUUU', 'AAAAUddUUdUUUddUUddUUddUUddUUddUUddUUddUUddUUddUUddUUddUUddUUUUU', 'AAAAUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUU', 'AAAAVVVVVVVWVVVWVVVWVVVWVVVWVVVWVVVWVVVWVVVWVVWWWWWWWWWWWWWWWWWW', 'AAAAVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV', 'AAAAWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW', 'AAAAXXXXXXXYXXXYXXXYXXXYXXXYXXXYXXXYXXXYXXXYXXXYXXYYYYYYYYYYYYYY', 'AAAAXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX', 'AAAAYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY', 'AAAAZZZZZZZaZZZaZZZaZZZaZZZaZZZaZZZaZZZaZZZaZZZaZZZaZZaabbabbbbb', 'AAAAZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ', 'AAAAaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'AAAAbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'AAAAcccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc', 'AAAAdddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd', 'AAAAeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee', 'AAAAffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff', 'AAAAgggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg', 'AAAAhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh', 'AAAAiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii', 'AAAAjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjj', 'AAAAkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk', 'AAAAllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll', 'AAAAmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm', 'AAAAnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn']
	DV = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 16, 16, 16, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17], [0, 18, 18, 18, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20], [0, 1, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21], [0, 1, 2, 22, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23], [0, 1, 2, 22, 24, 24, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25], [0, 1, 2, 3, 26, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27], [0, 1, 2, 3, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28], [0, 1, 2, 3, 4, 29, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30], [0, 1, 2, 3, 4, 29, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31], [0, 1, 2, 3, 4, 5, 32, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33], [0, 1, 2, 3, 4, 5, 32, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34], [0, 1, 2, 3, 4, 5, 6, 35, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36], [0, 1, 2, 3, 4, 5, 6, 35, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37], [0, 1, 2, 3, 4, 5, 6, 7, 38, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39], [0, 1, 2, 3, 4, 5, 6, 7, 38, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40], [0, 1, 2, 3, 4, 5, 6, 7, 8, 41, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42], [0, 1, 2, 3, 4, 5, 6, 7, 8, 41, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 44, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 44, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 50, 51, 52, 53, 54, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55, 55], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 56, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57, 57], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 56, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58, 58], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 59, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 59, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 62, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63, 63], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 62, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64, 64], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 62, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65, 65], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 50, 51, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66, 66], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 50, 51, 52, 53, 54, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 50, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 16, 16, 16, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69, 69], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 50, 51, 52, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70, 70], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71, 71], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 50, 51, 52, 53, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72, 72], [0, 1, 2, 22, 24, 24, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73], [0, 18, 18, 18, 19, 19, 19, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74, 74], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75, 75], [0, 18, 18, 18, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76, 76], [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 15, 15, 15, 47, 47, 48, 49, 49, 49, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77, 77]]
	CH = {}
	for q in range(40):
		CH["ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmn"[q]] = q
	tasks = []
	RDIR = []
	RPOS = []
	for j in range(JMAX + 1):
		RDIR.append([])
		RPOS.append([])
		if j == 0:
			n = NMODES
		else:
			n = (N - 2) // 2
		for m in range(n):
			tasks.append([j, m])
			RDIR[j].append(0)
			RPOS[j].append(0)
	# biggest routes first, each to the drone with the least work so far
	qs = []
	load = []
	for b in range(BG_BLK):
		qs.append([])
		load.append(0)
	q = len(tasks) - 1
	while q >= 0:
		b = 0
		for c in range(BG_BLK):
			if load[c] < load[b]:
				b = c
		qs[b].append(q)
		load[b] += tasks[q][0] + 1
		q -= 1
	hs = []
	for b in range(1, BG_BLK):
		hs.append(spawn_drone(blk_job, qs[b], tasks, N))
	rs = [blk_job(qs[0], tasks, N)]
	for h in hs:
		rs.append(wait_for(h))
	for r in rs:
		for e in r:
			RDIR[e[0]][e[1]] = e[2]
			RPOS[e[0]][e[1]] = e[3]
	return [NBLK, TB, DV, CH, RDIR, RPOS]


def blk_job(qs, tasks, N):
	out = []
	for q in qs:
		j = tasks[q][0]
		m = tasks[q][1]
		p = mk_path(j, m, N)
		h = 4 * (j + 1)
		pos = []
		for c in range(N * h):
			pos.append(0)
		ds = []
		for c in range(len(p)):
			pos[p[c][0] * h + p[c][1]] = c
			if c + 1 < len(p):
				ds.append(dir_to(p[c], p[c + 1]))
		out.append([j, m, ds, pos])
	return out


def get_blocks():
	global BGB
	global NBLK
	global RDIR
	global RPOS
	global TB
	global DV
	global CH
	if BGB != None:
		r = wait_for(BGB)
		BGB = None
		NBLK = r[0]
		TB = r[1]
		DV = r[2]
		CH = r[3]
		RDIR = r[4]
		RPOS = r[5]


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


def cyc_tables(a, b):
	# AHEAD, WAY, TO and NEXT along the cycle, on a drone of its own while the first snake starts
	# (they are first needed when the snake lines up on the cycle); get_tables() collects them
	if a == 1:
		# (a drone of its own) the move history list play() switches to once lined up
		return list(range(16384))
	S = SS
	N = SN
	ah = []
	wy = []
	to = []
	nx = []
	d1 = []
	w1 = []
	t1 = []
	d2 = []
	w2 = []
	t2 = []
	t0 = []
	for i in range(S):
		pairs = []
		px = PX[i]
		py = PY[i]
		for k in range(4):
			x = px + DX[k]
			y = py + DY[k]
			if x >= 0 and x < N and y >= 0 and y < N:
				pairs.append([(IDX[x][y] - i) % S, DIRS[k]])
		ds = []
		ws = []
		ts = []
		while pairs:
			best = pairs[0]
			for p in pairs:
				if p[0] > best[0]:
					best = p
			pairs.remove(best)
			ds.append(best[0])
			ws.append(best[1])
			ts.append((i + best[0]) % S)
			if best[0] == 1:
				nx.append(best[1])
		ah.append(ds)
		wy.append(ws)
		to.append(ts)
		# the shortcuts other than the cycle's next and previous cell, longest first
		e = []
		for q in range(len(ds)):
			if ds[q] != 1 and ds[q] != S - 1:
				e.append(q)
		if len(e) > 0:
			d1.append(ds[e[0]])
			w1.append(ws[e[0]])
			t1.append(ts[e[0]])
		else:
			d1.append(1000000)
			w1.append(0)
			t1.append(0)
		if len(e) > 0:
			# the shorter one (the only one when there is one)
			q = e[len(e) - 1]
			d2.append(ds[q])
			w2.append(ws[q])
			t2.append(ts[q])
		else:
			d2.append(1000000)
			w2.append(0)
			t2.append(0)
		t0.append((i + 1) % S)
	# g[i]: the least d2[i + r] + r, so fewer than g[i] cycle steps from i never meet a shortcut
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
	return [ah, wy, to, nx, d1, w1, t1, d2, w2, t2, t0, g]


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
		global HB
		HB = wait_for(BGH)
		if HALVES:
			WALK = []
			for i in range(2 * SS):
				WALK.append(NEXT[i % SS])


DINO_BG = [False]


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
		BGB = spawn_drone(block_setup, SN)


def dino_setup():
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
		IDX = ((0,255,254,253,252,251,250,249,248,247,246,245,244,243,242,241),(1,30,31,60,61,90,91,120,121,150,151,180,181,210,211,240),(2,29,32,59,62,89,92,119,122,149,152,179,182,209,212,239),(3,28,33,58,63,88,93,118,123,148,153,178,183,208,213,238),(4,27,34,57,64,87,94,117,124,147,154,177,184,207,214,237),(5,26,35,56,65,86,95,116,125,146,155,176,185,206,215,236),(6,25,36,55,66,85,96,115,126,145,156,175,186,205,216,235),(7,24,37,54,67,84,97,114,127,144,157,174,187,204,217,234),(8,23,38,53,68,83,98,113,128,143,158,173,188,203,218,233),(9,22,39,52,69,82,99,112,129,142,159,172,189,202,219,232),(10,21,40,51,70,81,100,111,130,141,160,171,190,201,220,231),(11,20,41,50,71,80,101,110,131,140,161,170,191,200,221,230),(12,19,42,49,72,79,102,109,132,139,162,169,192,199,222,229),(13,18,43,48,73,78,103,108,133,138,163,168,193,198,223,228),(14,17,44,47,74,77,104,107,134,137,164,167,194,197,224,227),(15,16,45,46,75,76,105,106,135,136,165,166,195,196,225,226))
		PX = (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0)
		PY = (0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,9,9,9,9,9,9,9,9,9,9,9,9,9,9,9,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,11,11,11,11,11,11,11,11,11,11,11,11,11,11,11,12,12,12,12,12,12,12,12,12,12,12,12,12,12,12,13,13,13,13,13,13,13,13,13,13,13,13,13,13,13,14,14,14,14,14,14,14,14,14,14,14,14,14,14,14,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1)
		NB = ((255,1,-1,-1),(30,2,-1,0),(29,3,-1,1),(28,4,-1,2),(27,5,-1,3),(26,6,-1,4),(25,7,-1,5),(24,8,-1,6),(23,9,-1,7),(22,10,-1,8),(21,11,-1,9),(20,12,-1,10),(19,13,-1,11),(18,14,-1,12),(17,15,-1,13),(16,-1,-1,14),(45,-1,15,17),(44,16,14,18),(43,17,13,19),(42,18,12,20),(41,19,11,21),(40,20,10,22),(39,21,9,23),(38,22,8,24),(37,23,7,25),(36,24,6,26),(35,25,5,27),(34,26,4,28),(33,27,3,29),(32,28,2,30),(31,29,1,255),(60,32,30,254),(59,33,29,31),(58,34,28,32),(57,35,27,33),(56,36,26,34),(55,37,25,35),(54,38,24,36),(53,39,23,37),(52,40,22,38),(51,41,21,39),(50,42,20,40),(49,43,19,41),(48,44,18,42),(47,45,17,43),(46,-1,16,44),(75,-1,45,47),(74,46,44,48),(73,47,43,49),(72,48,42,50),(71,49,41,51),(70,50,40,52),(69,51,39,53),(68,52,38,54),(67,53,37,55),(66,54,36,56),(65,55,35,57),(64,56,34,58),(63,57,33,59),(62,58,32,60),(61,59,31,253),(90,62,60,252),(89,63,59,61),(88,64,58,62),(87,65,57,63),(86,66,56,64),(85,67,55,65),(84,68,54,66),(83,69,53,67),(82,70,52,68),(81,71,51,69),(80,72,50,70),(79,73,49,71),(78,74,48,72),(77,75,47,73),(76,-1,46,74),(105,-1,75,77),(104,76,74,78),(103,77,73,79),(102,78,72,80),(101,79,71,81),(100,80,70,82),(99,81,69,83),(98,82,68,84),(97,83,67,85),(96,84,66,86),(95,85,65,87),(94,86,64,88),(93,87,63,89),(92,88,62,90),(91,89,61,251),(120,92,90,250),(119,93,89,91),(118,94,88,92),(117,95,87,93),(116,96,86,94),(115,97,85,95),(114,98,84,96),(113,99,83,97),(112,100,82,98),(111,101,81,99),(110,102,80,100),(109,103,79,101),(108,104,78,102),(107,105,77,103),(106,-1,76,104),(135,-1,105,107),(134,106,104,108),(133,107,103,109),(132,108,102,110),(131,109,101,111),(130,110,100,112),(129,111,99,113),(128,112,98,114),(127,113,97,115),(126,114,96,116),(125,115,95,117),(124,116,94,118),(123,117,93,119),(122,118,92,120),(121,119,91,249),(150,122,120,248),(149,123,119,121),(148,124,118,122),(147,125,117,123),(146,126,116,124),(145,127,115,125),(144,128,114,126),(143,129,113,127),(142,130,112,128),(141,131,111,129),(140,132,110,130),(139,133,109,131),(138,134,108,132),(137,135,107,133),(136,-1,106,134),(165,-1,135,137),(164,136,134,138),(163,137,133,139),(162,138,132,140),(161,139,131,141),(160,140,130,142),(159,141,129,143),(158,142,128,144),(157,143,127,145),(156,144,126,146),(155,145,125,147),(154,146,124,148),(153,147,123,149),(152,148,122,150),(151,149,121,247),(180,152,150,246),(179,153,149,151),(178,154,148,152),(177,155,147,153),(176,156,146,154),(175,157,145,155),(174,158,144,156),(173,159,143,157),(172,160,142,158),(171,161,141,159),(170,162,140,160),(169,163,139,161),(168,164,138,162),(167,165,137,163),(166,-1,136,164),(195,-1,165,167),(194,166,164,168),(193,167,163,169),(192,168,162,170),(191,169,161,171),(190,170,160,172),(189,171,159,173),(188,172,158,174),(187,173,157,175),(186,174,156,176),(185,175,155,177),(184,176,154,178),(183,177,153,179),(182,178,152,180),(181,179,151,245),(210,182,180,244),(209,183,179,181),(208,184,178,182),(207,185,177,183),(206,186,176,184),(205,187,175,185),(204,188,174,186),(203,189,173,187),(202,190,172,188),(201,191,171,189),(200,192,170,190),(199,193,169,191),(198,194,168,192),(197,195,167,193),(196,-1,166,194),(225,-1,195,197),(224,196,194,198),(223,197,193,199),(222,198,192,200),(221,199,191,201),(220,200,190,202),(219,201,189,203),(218,202,188,204),(217,203,187,205),(216,204,186,206),(215,205,185,207),(214,206,184,208),(213,207,183,209),(212,208,182,210),(211,209,181,243),(240,212,210,242),(239,213,209,211),(238,214,208,212),(237,215,207,213),(236,216,206,214),(235,217,205,215),(234,218,204,216),(233,219,203,217),(232,220,202,218),(231,221,201,219),(230,222,200,220),(229,223,199,221),(228,224,198,222),(227,225,197,223),(226,-1,196,224),(-1,-1,225,227),(-1,226,224,228),(-1,227,223,229),(-1,228,222,230),(-1,229,221,231),(-1,230,220,232),(-1,231,219,233),(-1,232,218,234),(-1,233,217,235),(-1,234,216,236),(-1,235,215,237),(-1,236,214,238),(-1,237,213,239),(-1,238,212,240),(-1,239,211,241),(-1,240,242,-1),(241,211,243,-1),(242,210,244,-1),(243,181,245,-1),(244,180,246,-1),(245,151,247,-1),(246,150,248,-1),(247,121,249,-1),(248,120,250,-1),(249,91,251,-1),(250,90,252,-1),(251,61,253,-1),(252,60,254,-1),(253,31,255,-1),(254,30,0,-1))
		NB2 = ((255,1,256,256),(30,2,256,0),(29,3,256,1),(28,4,256,2),(27,5,256,3),(26,6,256,4),(25,7,256,5),(24,8,256,6),(23,9,256,7),(22,10,256,8),(21,11,256,9),(20,12,256,10),(19,13,256,11),(18,14,256,12),(17,15,256,13),(16,256,256,14),(45,256,15,17),(44,16,14,18),(43,17,13,19),(42,18,12,20),(41,19,11,21),(40,20,10,22),(39,21,9,23),(38,22,8,24),(37,23,7,25),(36,24,6,26),(35,25,5,27),(34,26,4,28),(33,27,3,29),(32,28,2,30),(31,29,1,255),(60,32,30,254),(59,33,29,31),(58,34,28,32),(57,35,27,33),(56,36,26,34),(55,37,25,35),(54,38,24,36),(53,39,23,37),(52,40,22,38),(51,41,21,39),(50,42,20,40),(49,43,19,41),(48,44,18,42),(47,45,17,43),(46,256,16,44),(75,256,45,47),(74,46,44,48),(73,47,43,49),(72,48,42,50),(71,49,41,51),(70,50,40,52),(69,51,39,53),(68,52,38,54),(67,53,37,55),(66,54,36,56),(65,55,35,57),(64,56,34,58),(63,57,33,59),(62,58,32,60),(61,59,31,253),(90,62,60,252),(89,63,59,61),(88,64,58,62),(87,65,57,63),(86,66,56,64),(85,67,55,65),(84,68,54,66),(83,69,53,67),(82,70,52,68),(81,71,51,69),(80,72,50,70),(79,73,49,71),(78,74,48,72),(77,75,47,73),(76,256,46,74),(105,256,75,77),(104,76,74,78),(103,77,73,79),(102,78,72,80),(101,79,71,81),(100,80,70,82),(99,81,69,83),(98,82,68,84),(97,83,67,85),(96,84,66,86),(95,85,65,87),(94,86,64,88),(93,87,63,89),(92,88,62,90),(91,89,61,251),(120,92,90,250),(119,93,89,91),(118,94,88,92),(117,95,87,93),(116,96,86,94),(115,97,85,95),(114,98,84,96),(113,99,83,97),(112,100,82,98),(111,101,81,99),(110,102,80,100),(109,103,79,101),(108,104,78,102),(107,105,77,103),(106,256,76,104),(135,256,105,107),(134,106,104,108),(133,107,103,109),(132,108,102,110),(131,109,101,111),(130,110,100,112),(129,111,99,113),(128,112,98,114),(127,113,97,115),(126,114,96,116),(125,115,95,117),(124,116,94,118),(123,117,93,119),(122,118,92,120),(121,119,91,249),(150,122,120,248),(149,123,119,121),(148,124,118,122),(147,125,117,123),(146,126,116,124),(145,127,115,125),(144,128,114,126),(143,129,113,127),(142,130,112,128),(141,131,111,129),(140,132,110,130),(139,133,109,131),(138,134,108,132),(137,135,107,133),(136,256,106,134),(165,256,135,137),(164,136,134,138),(163,137,133,139),(162,138,132,140),(161,139,131,141),(160,140,130,142),(159,141,129,143),(158,142,128,144),(157,143,127,145),(156,144,126,146),(155,145,125,147),(154,146,124,148),(153,147,123,149),(152,148,122,150),(151,149,121,247),(180,152,150,246),(179,153,149,151),(178,154,148,152),(177,155,147,153),(176,156,146,154),(175,157,145,155),(174,158,144,156),(173,159,143,157),(172,160,142,158),(171,161,141,159),(170,162,140,160),(169,163,139,161),(168,164,138,162),(167,165,137,163),(166,256,136,164),(195,256,165,167),(194,166,164,168),(193,167,163,169),(192,168,162,170),(191,169,161,171),(190,170,160,172),(189,171,159,173),(188,172,158,174),(187,173,157,175),(186,174,156,176),(185,175,155,177),(184,176,154,178),(183,177,153,179),(182,178,152,180),(181,179,151,245),(210,182,180,244),(209,183,179,181),(208,184,178,182),(207,185,177,183),(206,186,176,184),(205,187,175,185),(204,188,174,186),(203,189,173,187),(202,190,172,188),(201,191,171,189),(200,192,170,190),(199,193,169,191),(198,194,168,192),(197,195,167,193),(196,256,166,194),(225,256,195,197),(224,196,194,198),(223,197,193,199),(222,198,192,200),(221,199,191,201),(220,200,190,202),(219,201,189,203),(218,202,188,204),(217,203,187,205),(216,204,186,206),(215,205,185,207),(214,206,184,208),(213,207,183,209),(212,208,182,210),(211,209,181,243),(240,212,210,242),(239,213,209,211),(238,214,208,212),(237,215,207,213),(236,216,206,214),(235,217,205,215),(234,218,204,216),(233,219,203,217),(232,220,202,218),(231,221,201,219),(230,222,200,220),(229,223,199,221),(228,224,198,222),(227,225,197,223),(226,256,196,224),(256,256,225,227),(256,226,224,228),(256,227,223,229),(256,228,222,230),(256,229,221,231),(256,230,220,232),(256,231,219,233),(256,232,218,234),(256,233,217,235),(256,234,216,236),(256,235,215,237),(256,236,214,238),(256,237,213,239),(256,238,212,240),(256,239,211,241),(256,240,242,256),(241,211,243,256),(242,210,244,256),(243,181,245,256),(244,180,246,256),(245,151,247,256),(246,150,248,256),(247,121,249,256),(248,120,250,256),(249,91,251,256),(250,90,252,256),(251,61,253,256),(252,60,254,256),(253,31,255,256),(254,30,0,256))
		COR = ((30,256,256,256),(29,256,256,255),(28,256,256,30),(27,256,256,29),(26,256,256,28),(25,256,256,27),(24,256,256,26),(23,256,256,25),(22,256,256,24),(21,256,256,23),(20,256,256,22),(19,256,256,21),(18,256,256,20),(17,256,256,19),(16,256,256,18),(256,256,256,17),(256,256,14,44),(45,15,13,43),(44,14,12,42),(43,13,11,41),(42,12,10,40),(41,11,9,39),(40,10,8,38),(39,9,7,37),(38,8,6,36),(37,7,5,35),(36,6,4,34),(35,5,3,33),(34,4,2,32),(33,3,1,31),(32,2,0,254),(59,29,255,253),(58,28,30,60),(57,27,29,59),(56,26,28,58),(55,25,27,57),(54,24,26,56),(53,23,25,55),(52,22,24,54),(51,21,23,53),(50,20,22,52),(49,19,21,51),(48,18,20,50),(47,17,19,49),(46,16,18,48),(256,256,17,47),(256,256,44,74),(75,45,43,73),(74,44,42,72),(73,43,41,71),(72,42,40,70),(71,41,39,69),(70,40,38,68),(69,39,37,67),(68,38,36,66),(67,37,35,65),(66,36,34,64),(65,35,33,63),(64,34,32,62),(63,33,31,61),(62,32,254,252),(89,59,253,251),(88,58,60,90),(87,57,59,89),(86,56,58,88),(85,55,57,87),(84,54,56,86),(83,53,55,85),(82,52,54,84),(81,51,53,83),(80,50,52,82),(79,49,51,81),(78,48,50,80),(77,47,49,79),(76,46,48,78),(256,256,47,77),(256,256,74,104),(105,75,73,103),(104,74,72,102),(103,73,71,101),(102,72,70,100),(101,71,69,99),(100,70,68,98),(99,69,67,97),(98,68,66,96),(97,67,65,95),(96,66,64,94),(95,65,63,93),(94,64,62,92),(93,63,61,91),(92,62,252,250),(119,89,251,249),(118,88,90,120),(117,87,89,119),(116,86,88,118),(115,85,87,117),(114,84,86,116),(113,83,85,115),(112,82,84,114),(111,81,83,113),(110,80,82,112),(109,79,81,111),(108,78,80,110),(107,77,79,109),(106,76,78,108),(256,256,77,107),(256,256,104,134),(135,105,103,133),(134,104,102,132),(133,103,101,131),(132,102,100,130),(131,101,99,129),(130,100,98,128),(129,99,97,127),(128,98,96,126),(127,97,95,125),(126,96,94,124),(125,95,93,123),(124,94,92,122),(123,93,91,121),(122,92,250,248),(149,119,249,247),(148,118,120,150),(147,117,119,149),(146,116,118,148),(145,115,117,147),(144,114,116,146),(143,113,115,145),(142,112,114,144),(141,111,113,143),(140,110,112,142),(139,109,111,141),(138,108,110,140),(137,107,109,139),(136,106,108,138),(256,256,107,137),(256,256,134,164),(165,135,133,163),(164,134,132,162),(163,133,131,161),(162,132,130,160),(161,131,129,159),(160,130,128,158),(159,129,127,157),(158,128,126,156),(157,127,125,155),(156,126,124,154),(155,125,123,153),(154,124,122,152),(153,123,121,151),(152,122,248,246),(179,149,247,245),(178,148,150,180),(177,147,149,179),(176,146,148,178),(175,145,147,177),(174,144,146,176),(173,143,145,175),(172,142,144,174),(171,141,143,173),(170,140,142,172),(169,139,141,171),(168,138,140,170),(167,137,139,169),(166,136,138,168),(256,256,137,167),(256,256,164,194),(195,165,163,193),(194,164,162,192),(193,163,161,191),(192,162,160,190),(191,161,159,189),(190,160,158,188),(189,159,157,187),(188,158,156,186),(187,157,155,185),(186,156,154,184),(185,155,153,183),(184,154,152,182),(183,153,151,181),(182,152,246,244),(209,179,245,243),(208,178,180,210),(207,177,179,209),(206,176,178,208),(205,175,177,207),(204,174,176,206),(203,173,175,205),(202,172,174,204),(201,171,173,203),(200,170,172,202),(199,169,171,201),(198,168,170,200),(197,167,169,199),(196,166,168,198),(256,256,167,197),(256,256,194,224),(225,195,193,223),(224,194,192,222),(223,193,191,221),(222,192,190,220),(221,191,189,219),(220,190,188,218),(219,189,187,217),(218,188,186,216),(217,187,185,215),(216,186,184,214),(215,185,183,213),(214,184,182,212),(213,183,181,211),(212,182,244,242),(239,209,243,241),(238,208,210,240),(237,207,209,239),(236,206,208,238),(235,205,207,237),(234,204,206,236),(233,203,205,235),(232,202,204,234),(231,201,203,233),(230,200,202,232),(229,199,201,231),(228,198,200,230),(227,197,199,229),(226,196,198,228),(256,256,197,227),(256,256,224,256),(256,225,223,256),(256,224,222,256),(256,223,221,256),(256,222,220,256),(256,221,219,256),(256,220,218,256),(256,219,217,256),(256,218,216,256),(256,217,215,256),(256,216,214,256),(256,215,213,256),(256,214,212,256),(256,213,211,256),(256,212,242,256),(256,211,256,256),(240,210,256,256),(211,181,256,256),(210,180,256,256),(181,151,256,256),(180,150,256,256),(151,121,256,256),(150,120,256,256),(121,91,256,256),(120,90,256,256),(91,61,256,256),(90,60,256,256),(61,31,256,256),(60,30,256,256),(31,1,256,256))
		MT = (-1,11,12,2,13,-1,3,4,10,1,-1,4,0,4,4,-1)
		MT2 = (0,2,3,0,0,0,0,0,1,0,0,0,0,0,0,0)
		ORD = ((1,0,2,3),(0,1,3,2),(1,2,0,3),(2,1,3,0),(1,0,2,3),(1,0,2,3),(3,0,2,1),(0,3,1,2),(3,2,0,1),(2,3,1,0),(3,0,2,1),(3,0,2,1),(0,1,3,2),(0,1,3,2),(2,1,3,0),(2,1,3,0),(0,1,2,3),(0,1,2,3))
	else:
		IDX = []
		for x in range(N):
			col = []
			for y in range(N):
				col.append(0)
			IDX.append(col)
		PX = []
		PY = []
		if HALVES:
			h = N // 2
			for y in range(N):
				if y % 2 == 0:
					xs = range(h - 1, -1, -1)
				else:
					xs = range(h)
				for x in xs:
					PX.append(x)
					PY.append(y)
			for c in range(N):
				if c % 2 == 0:
					xs = range(h, N)
				else:
					xs = range(N - 1, h - 1, -1)
				for x in xs:
					PX.append(x)
					PY.append(N - 1 - c)
		else:
			PX.append(0)
			PY.append(0)
			for y in range(N):
				if y % 2 == 0:
					xs = range(1, N)
				else:
					xs = range(N - 1, 0, -1)
				for x in xs:
					PX.append(x)
					PY.append(y)
			for y in range(N - 1, 0, -1):
				PX.append(0)
				PY.append(y)
		for i in range(S):
			IDX[PX[i]][PY[i]] = i
		# the free phase's neighbour tables are built by every drone at once, a slice each (before
		# the background drones below take any of the drone limit)
		NB = []
		NB2 = []
		COR = []
		for r in all_drones(dn_rows, 0, 0):
			for e in r[0]:
				NB.append(e)
			for e in r[1]:
				NB2.append(e)
			for e in r[2]:
				COR.append(e)
		MT = []
		MT2 = []
		PW = [1, 2, 4, 8]
		for m in range(16):
			fr = []
			bl = []
			for k in range(4):
				if (m // PW[k]) % 2 == 0:
					fr.append(k)
				else:
					bl.append(k)
			v = -1
			v2 = 0
			if len(fr) == 1:
				v = 4
			elif len(fr) == 2:
				if (fr[1] - fr[0]) == 1:
					v = fr[0]
				elif fr[0] == 0 and fr[1] == 3:
					v = 3
			elif len(fr) == 3:
				j = bl[0]
				v = 10 + (j + 1) % 4
				v2 = (j + 2) % 4
			MT.append(v)
			MT2.append(v2)
		# ORD[s]: s = sx * 6 + sy * 2 + (|dx| < |dy|); sx/sy: 0 positive, 1 negative, 2 zero
		ORD = []
		for sx in range(3):
			for sy in range(3):
				for mj in range(2):
					hs = [1, 3, -1][sx]
					vs = [0, 2, -1][sy]
					o = []
					if mj == 0:
						if hs >= 0:
							o.append(hs)
						if vs >= 0:
							o.append(vs)
					else:
						if vs >= 0:
							o.append(vs)
						if hs >= 0:
							o.append(hs)
					if len(o) == 0:
						o = [0, 1, 2, 3]
					op = (o[0] + 2) % 4
					for e in [0, 1, 2, 3]:
						if not (e in o) and e != op:
							o.append(e)
					for e in [0, 1, 2, 3]:
						if not (e in o):
							o.append(e)
					ORD.append(o)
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
	# None when moving into c leaves no big enough free side; else the list of c's neighbours
	# that start a small closed side (to keep out of on the next move)
	o = NB2[c]
	m = 0
	if occ[o[0]] >= low:
		m = 1
	if occ[o[1]] >= low:
		m += 2
	if occ[o[2]] >= low:
		m += 4
	if occ[o[3]] >= low:
		m += 8
	v = MT[m]
	if v == 4:
		return alive(c, low, need)
	if v >= 0:
		q = COR[c]
		if v < 4:
			if occ[q[v]] < low:
				return NOM
		elif occ[q[v - 10]] < low and occ[q[MT2[m]]] < low:
			return NOM
	return sides(c, o, low, need)


def alive(c, low, need):
	# c has one way on: grow the free cells beyond it breadth first, a cell at distance D taken
	# once it is free by the time the head could get there (occ < low + D - 1, a step kept for an
	# apple eaten on the way). Good on need cells, or on a body cell left free in time (the head
	# can then follow the tail for ever). None when neither, else NOM.
	fills2[0] += 4
	f = fills2[0]
	vis2[c] = f
	front = [c]
	cnt = 0
	lim = low - 1
	while front:
		lim += 1
		ahead = []
		for x in front:
			for e in NB2[x]:
				o = occ[e]
				if o < lim and vis2[e] != f:
					if o >= low:
						return NOM
					vis2[e] = f
					ahead.append(e)
		cnt += len(ahead)
		if cnt >= need:
			return NOM
		front = ahead
	return None


def sides(c, o, low, need):
	# c splits the free cells around it: grow each side breadth first, a level at a time, until
	# every side is settled. Sides that meet are one region and are judged together. A region is
	# good when it reaches need cells or a body cell that is gone by then. Returns None when no
	# region is good, else the start cells of the sides whose region closed small (every side is
	# grown to the end: one still open when the others are settled may be a dead end too).
	global SPLITS
	SPLITS += 1
	fills2[0] += 4
	f = fills2[0]
	vis2[c] = f
	fr = []
	lb = []
	sc = []
	for e in o:
		if occ[e] < low:
			vis2[e] = f + len(fr) + 1
			fr.append([e])
			lb.append(vis2[e])
			sc.append(e)
	ns = len(fr)
	if ns == 0:
		for e in o:
			if occ[e] < low + 1:
				return NOM
		return None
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
					for e in NB2[x]:
						oc = occ[e]
						if oc < low:
							w = vis2[e]
							if w < f:
								vis2[e] = me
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
		if bad[NB2[ch][f]] == t:
			continue
		# every cell free when it is reached, before any split test
		c = ch
		lim = low - 1
		ok = True
		for j in range(n1):
			c = NB2[c][d0]
			lim += 1
			if occ[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		for j in range(n2):
			c = NB2[c][d1]
			lim += 1
			if occ[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		for j in range(n3):
			c = NB2[c][d2]
			lim += 1
			if occ[c] >= lim:
				ok = False
				break
		if not ok:
			continue
		cells = []
		olds = []
		ds = []
		c = ch
		i = t
		w = DIRS[d0]
		for j in range(n1):
			c = NB2[c][d0]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(occ[c])
			occ[c] = i
		w = DIRS[d1]
		for j in range(n2):
			c = NB2[c][d1]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(occ[c])
			occ[c] = i
		w = DIRS[d2]
		for j in range(n3):
			c = NB2[c][d2]
			i += 1
			cells.append(c)
			ds.append(w)
			olds.append(occ[c])
			occ[c] = i
		nb = chk(c, lim, need)
		if nb != None:
			for x in nb:
				bad[x] = t + n
			return [cells, ds]
		for j in range(n):
			occ[cells[j]] = olds[j]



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
	fallback = -1
	for e in order:
		if e >= 0:
			c = nbs[e]
			if c >= 0 and occ[c] < low and bad[c] != t:
				if fallback < 0:
					fallback = e
				r = chk(c, low, need)
				if r != None:
					return [e, r]
	return [fallback, NOM]


HL = 26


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
	# to (tx, ty) the short way round, stepping around the snake, which blocks drones
	n = SN
	h = n // 2
	for i in range(3 * n):
		x = get_pos_x()
		y = get_pos_y()
		if x == tx and y == ty:
			return True
		dx = (tx - x) % n
		dy = (ty - y) % n
		a = -1
		b = -1
		if dx > 0:
			if dx <= h:
				a = East
			else:
				a = West
		if dy > 0:
			if dy <= h:
				b = North
			else:
				b = South
		if dx < dy:
			c = a
			a = b
			b = c
		if a != -1 and move(a):
			continue
		if b != -1 and move(b):
			continue
		for d in DIRS:
			if move(d):
				break
	return get_pos_x() == tx and get_pos_y() == ty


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
			return [None, None, None, None, None, None]
		if abs(PX[x] - PX[w]) + abs(PY[x] - PY[w]) >= 4:
			# a far apple: a drone of its own works out the moves to it while this one flies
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
		if num_items(Items.Bone) != b0:
			return [None, None, None, None, None, None]
	nxt = measure()
	y = IDX[nxt[0]][nxt[1]]
	if y in r[0]:
		# the snake may step on that cell before it gets here, and the game then picks the
		# next apple again: wait for that (as long as the snake's walk here can take)
		y0 = y
		until = get_time() + len(r[0]) * 0.07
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
	ch = IDX[get_pos_x()][get_pos_y()]
	if get_entity_type() != Entities.Apple:
		change_hat(Hats.Straw_Hat)
		return 0
	nxt = measure()
	# the first apple is under the drone and the next one anywhere, its moves at the full 400
	# ticks: a far one is dropped for another (two hat changes, 400 ticks) while the expected
	# saving beats that (from the corner one of 10 moves or fewer, near the middle 7)
	x0 = get_pos_x()
	y0 = get_pos_y()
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
			for j in range(len(ds)):
				if not move(ds[j]):
					done = True
					break
				t += 1
				hist[t % S] = cells[j]
				occ[cells[j]] = t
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
	while k < FREE_LIMIT and not done:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			ax = nxt[0]
			ay = nxt[1]
			ca = IDX[ax][ay]
		low = t + 1 - k
		need = k + ROOM
		if PLAN and tried != k:
			tried = k
			pl = plan(ch, ax, ay, t, low, need)
			if pl != None:
				cells = pl[0]
				ds = pl[1]
				for j in range(len(cells)):
					if not move(ds[j]):
						done = True
						break
					t += 1
					hist[t % S] = cells[j]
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
		for d in ORD[s]:
			c = nbs[d]
			if occ[c] < low and bad[c] != t:
				if fb < 0:
					fb = d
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
		if not move(DIRS[e]):
			done = True
			break
		t += 1
		hist[t % S] = ch
		occ[ch] = t
		for x in mk:
			bad[x] = t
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
	while not done:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			ax = nxt[0]
			ay = nxt[1]
			ca = IDX[ax][ay]
		low = t + 1 - k
		d = 0
		mk = NOM
		if lining:
			lim = (ca - ch) % S
			room = S - 2 - cum - (k - m)
			if room < lim:
				lim = room
			ds = AHEAD[ch]
			tq = TO[ch]
			for j in range(len(ds)):
				if ds[j] <= lim:
					c = tq[j]
					if occ[c] < low and bad[c] != t:
						r = chk(c, low, k + ROOM)
						if r != None:
							d = ds[j]
							way = WAY[ch][j]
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
			way = DIRS[e]
			ch = NB[ch][e]
		if not move(way):
			done = True
			break
		t += 1
		hist[t] = ch
		occ[ch] = t
		for x in mk:
			bad[x] = t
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
	while not done and k < K2:
		if ch == ca:
			if last:
				done = True
				break
			k += 1
			ca = IDX[nxt[0]][nxt[1]]
		L = (hist[t + 1 - k] - ch - 1) % S + 1 - MARGIN
		ao = (ca - ch) % S
		if ao <= L:
			L = ao
		elif L <= 0:
			done = True
			break
		while L > 0:
			if L < G2[ch]:
				for q in range(L):
					move(NEXT[ch])
					ch = ST0[ch]
					t += 1
					hist[t] = ch
				break
			if SD2[ch] > L:
				move(NEXT[ch])
				ch = ST0[ch]
				L -= 1
			else:
				d = SD1[ch]
				if d <= L:
					move(SW1[ch])
					ch = ST1[ch]
				else:
					d = SD2[ch]
					move(SW2[ch])
					ch = ST2[ch]
				L -= d
			t += 1
			hist[t] = ch
		if ch == ca:
			if get_entity_type() != Entities.Apple:
				done = True
				break
			nxt = measure()
			if nxt == None:
				last = True
	if HALVES:
		while not done:
			if ch == ca:
				if last:
					move(NEXT[ch])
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
		get_blocks()
		N = SN
		W = N - 1
		nb = NBLK
		blast = []
		sst = []
		sj = []
		sm = []
		for b in range(nb):
			blast.append(-S - 2)
			sst.append(b)
			sj.append(0)
			sm.append(0)
		for q in range(t - k, t):
			c = hist[q]
			if PX[c] > 0:
				blast[PY[c] // 4] = q
		x = PX[ch]
		y = PY[ch]
		if x == 0:
			seg = nb
			i = N - 1 - y
		else:
			seg = y // 4
			i = RPOS[0][0][x * 4 + y % 4]
		at = ch == ca
		fr = False
		so_run = []
		for _q in range(N):
			so_run.append(South)
		rpos0 = RPOS[0]
		rdir0 = RDIR[0]
		tb0 = TB[0]
		nbm1 = nb - 1
		Nm1 = N - 1
		ktm1 = DINO_KT - 1
		while True:
			if at:
				if last or k >= ktm1:
					if seg == nb:
						if i < Nm1:
							move(South)
						else:
							move(East)
					else:
						D = RDIR[sj[seg]][sm[seg]]
						if i < len(D):
							move(D[i])
						elif seg + sj[seg] == nbm1:
							move(West)
						else:
							move(North)
					break
				k += 1
				ax = nxt[0]
				ay = nxt[1]
			else:
				ax = PX[ca]
				ay = PY[ca]
			if ax == 0:
				sa = nb
				ia = Nm1 - ay
			else:
				ab = ay // 4
				sa = sst[ab]
				sjsa = sj[sa]
				if sjsa == 0:
					la = ax * 4 + ay - 4 * sa
					ia = rpos0[sm[sa]][la]
					if fr and sa == seg and ia > i:
						m = CH[TB[DV[sm[seg]][i]][la]]
						ia2 = rpos0[m][la]
						if ia2 < ia:
							sm[seg] = m
							ia = ia2
				else:
					ia = RPOS[sjsa][sm[sa]][ax * 4 * (sjsa + 1) + ay - 4 * sa]
			while seg != sa or i > ia:
				if seg == nb:
					for q in so_run[i:Nm1]:
						move(q)
					move(East)
					t += N - i
					seg = 0
				else:
					j = sj[seg]
					if j == 0:
						D = rdir0[sm[seg]]
					else:
						D = RDIR[j][sm[seg]]
					if i == 0:
						for q in D:
							move(q)
					else:
						for q in D[i:]:
							move(q)
					e = seg + j
					if e == nbm1:
						move(West)
					else:
						move(North)
					t += len(D) - i + 1
					if j == 0:
						blast[seg] = t - 1
					else:
						for b in range(seg, e + 1):
							blast[b] = t - 1
					seg = e + 1
				i = 0
				fr = False
				if seg < nb and ax > 0:
					jn = ab - seg
					if jn >= 0:
						e2 = sa + sj[sa]
						low = t + 1 - k
						free = True
						if seg == e2:
							free = blast[seg] < low
						else:
							for b in range(seg, e2 + 1):
								if blast[b] >= low:
									free = False
									break
						if free:
							ry = ay - 4 * ab
							if seg == e2:
								sst[seg] = seg
								sj[seg] = 0
								sm[seg] = CH[tb0[ax * 4 + ry]]
								sa = seg
								ia = rpos0[sm[seg]][ax * 4 + ry]
							else:
								for b in range(seg, e2 + 1):
									sst[b] = b
									sj[b] = 0
									sm[b] = 0
								if SKIP and jn > 0 and ry <= 2 and ax < W:
									sj[seg] = jn
									sm[seg] = (ax - 1) // 2
									for b in range(seg, ab + 1):
										sst[b] = seg
								elif jn == 0:
									sm[seg] = CH[tb0[ax * 4 + ry]]
								sa = sst[ab]
								ia = RPOS[sj[sa]][sm[sa]][ax * 4 * (sj[sa] + 1) + ay - 4 * sa]
							fr = True
			if seg == nb:
				for q in so_run[i:ia]:
					move(q)
			elif sj[seg] == 0:
				for q in rdir0[sm[seg]][i:ia]:
					move(q)
			else:
				for q in RDIR[sj[seg]][sm[seg]][i:ia]:
					move(q)
			t += ia - i
			i = ia
			at = True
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
CJ_N = 0
CJ_S = 0
CJ_D = 12
CJ_D4 = 6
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
			amount += 36000
		m = lvl_mult(Unlocks.Pumpkins)
		c = cells * 2 * m
		if num_unlocked(Unlocks.Cactus) == 2 and num_unlocked(Unlocks.Expand) >= 7:
			k = (amount - num_items(Items.Pumpkin) + cells * 6 * m - 1) // (cells * 6 * m)
			c = max(c, k * cells * m * 1.26 + 256)
		elif num_items(Items.Carrot) < c:
			# the seeds of every round this purchase still needs in one go: carrot passes between
			# pumpkin rounds start on a cleared field
			k = (amount - num_items(Items.Pumpkin)) // (cells * min(get_world_size(), 6) * m) + 1
			c = max(c, k * cells * m * 1.1)
		carrots_for(c)
		pumpkin_round(amount)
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
		if not w and CJ_P > 0:
			# every round this purchase needs, with the drones staying out between them
			b = bd_cells_n()
			y = b * b * lvl_mult(Unlocks.Cactus)
			if num_unlocked(Unlocks.Dinosaurs) >= 3:
				# the cactus of every purchase left (Dinosaurs up to 5, Mazes 4) in one batch, so
				# the drones stay out between them
				a2 = 0
				dl = num_unlocked(Unlocks.Dinosaurs)
				cc = get_cost(Unlocks.Dinosaurs)[Items.Cactus]
				while dl < 5:
					a2 += cc
					cc = cc * 6
					dl += 1
				if num_unlocked(Unlocks.Mazes) < 4:
					a2 += get_cost(Unlocks.Mazes)[Items.Cactus]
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
				pw_chk = pw * PW_MARGIN
			if num_unlocked(Unlocks.Sunflowers) > 0 and num_items(Items.Power) < pw_chk:
				if num_unlocked(Unlocks.Mazes) >= 4 and SUN_PART:
					# the last maze: a power round just big enough for it
					global MZ_RACE
					# (16 drones, 16x16, ~490 finds: racing a spot's owner from a little further pays)
					MZ_RACE = 7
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


def opening():
	# the first unlocks with tight loops: grass on 1x1, then a 1x3 strip, then bushes for wood
	# Plant before Expand 1 and Speed 1: a 1x1 grass cell gives 2 hay/s at any speed, and on
	# the 1x3 strip the grass can then want one of the bushes as its companion (x5 hay)
	# 1x1 grass regrows in exactly one harvest's time (0.5 s at speed 0): cut it blind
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
				global mz_serve
				global mz_explore
				global MZ_LAZY
				k_serve = mz_serve
				k_explore = mz_explore
				mz_serve = mz_serve3
				mz_explore = mz_explore3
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
	(Unlocks.Dinosaurs, 1),
	(Unlocks.Dinosaurs, 2),
	(Unlocks.Cactus, 3),
	(Unlocks.Dinosaurs, 3),
	(Unlocks.Dinosaurs, 4),
	(Unlocks.Mazes, 4),
	(Unlocks.Dinosaurs, 5),
	(Unlocks.Leaderboard, 1),
]

# (skipped when the script is restarted on a farm already past the opening: tfwr-sim --fork-at)
if num_unlocked(Unlocks.Carrots) == 0:
	opening()
run_plan(PLAN)
log("done")
