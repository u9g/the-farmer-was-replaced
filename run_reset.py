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



def opening():
	while not can_harvest():
		continue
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
	# 1x3 strip (bush A, bush B, grass G): first 2 bushes give <= 10 wood < 20
	move(North)
	while not can_harvest():
		continue
	harvest()
	move(North)
	while not can_harvest():
		continue
	harvest()
	plant(e_bush)
	due = get_time() + 3.0
	move(South)
	plant(e_bush)
	move(South)
	while True:
		harvest()
		while get_time() < due:
			while not can_harvest():
				continue
			harvest()
		move(South)
		while not can_harvest():
			continue
		harvest()
		if unlock(u_exp):
			break
		move(South)
		while not can_harvest():
			continue
		harvest()
		if unlock(u_exp):
			break
		plant(e_bush)
		due = get_time() + 3.0
		move(North)
		plant(e_bush)
		move(North)
		harvest()
		while get_time() < due:
			while not can_harvest():
				continue
			harvest()
		move(North)
		while not can_harvest():
			continue
		harvest()
		if unlock(u_exp):
			break
		move(North)
		while not can_harvest():
			continue
		harvest()
		if unlock(u_exp):
			break
		plant(e_bush)
		due = get_time() + 3.0
		move(South)
		plant(e_bush)
		move(South)
	if num_unlocked(Unlocks.Carrots) < 1:
		u_wat = Unlocks.Watering
		u_car = Unlocks.Carrots
		y = get_pos_y()
		if not y:
			_cyc = (North, East, North, West, North)
			_cyc2 = (North, East, North, West)
		elif y == 1:
			_cyc = (East, North, West, North, North)
			_cyc2 = (East, North, West)
		else:
			_cyc = (North, North, East, North, West)
			_cyc2 = None
		for d in _cyc:
			plant(e_bush)
			move(d)
		if _cyc2:
			for d in _cyc2:
				while not can_harvest():
					continue
				harvest()
				plant(e_bush)
				move(d)
		while True:
			while not can_harvest():
				continue
			harvest()
			if unlock(u_spd):
				_m0 = North
				_rem5 = (North, East, North, West)
				break
			plant(e_bush)
			move(North)
			while not can_harvest():
				continue
			harvest()
			if unlock(u_spd):
				_m0 = North
				_rem5 = (East, North, West)
				break
			plant(e_bush)
			move(North)
			while not can_harvest():
				continue
			harvest()
			if unlock(u_spd):
				_m0 = East
				_rem5 = (North, West)
				break
			plant(e_bush)
			move(East)
			while not can_harvest():
				continue
			harvest()
			if unlock(u_spd):
				_m0 = North
				_rem5 = (West,)
				break
			plant(e_bush)
			move(North)
			while not can_harvest():
				continue
			harvest()
			if unlock(u_spd):
				_m0 = West
				_rem5 = ()
				break
			plant(e_bush)
			move(West)
		plant(e_bush)
		move(_m0)
		for _mv2 in _rem5:
			while not can_harvest():
				continue
			harvest()
			plant(e_bush)
			move(_mv2)
		_cy6 = (North, North, East, South, South)
		_w1 = True
		_ut = u_wat
		while True:
			if num_items(i_wood) < 20:
				for _mv in _cy6:
					while not can_harvest():
						continue
					harvest()
					plant(e_bush)
					move(_mv)
				while not can_harvest():
					continue
				harvest()
				plant(e_bush)
				move(East)
				harvest()
				move(East)
			else:
				while not can_harvest():
					continue
				harvest()
				if unlock(_ut):
					_rem6 = _cy6
				else:
					plant(e_bush)
					move(North)
					while not can_harvest():
						continue
					harvest()
					if unlock(_ut):
						_rem6 = (North, East, South, South)
					else:
						plant(e_bush)
						move(North)
						while not can_harvest():
							continue
						harvest()
						if unlock(_ut):
							_rem6 = (East, South, South)
						else:
							plant(e_bush)
							move(East)
							while not can_harvest():
								continue
							harvest()
							if unlock(_ut):
								_rem6 = (South, South)
							else:
								plant(e_bush)
								move(South)
								while not can_harvest():
									continue
								harvest()
								if unlock(_ut):
									_rem6 = (South,)
								else:
									plant(e_bush)
									move(South)
									while not can_harvest():
										continue
									harvest()
									if unlock(_ut):
										_rem6 = ()
									else:
										plant(e_bush)
										move(East)
										harvest()
										move(East)
										continue
				plant(e_bush)
				for _mv2 in _rem6:
					move(_mv2)
					while not can_harvest():
						continue
					harvest()
					plant(e_bush)
				if _w1:
					_w1 = False
					_ut = u_car
					move(East)
					harvest()
					move(East)
				else:
					return


if not num_unlocked(Unlocks.Carrots):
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

# 3x3 hay bursts (column 2 grass, after each carrot/bush pass until Grass 2 and 320 hay): stand on
# one grass cell watered to HB_W (up to HB_WQ tanks, idle before Grass 2) and harvest it as it
# regrows (0.5 s / (1 + 4 * water)) instead of walking between two dry cells (-9 s whole run).
# The burst cell is (2, 2), a 5-Tree cycle tree (and 4x4 D0 tree) later, so the burst water feeds
# those trees too; column 2 is walked bush (2, 0) -> South -> burst cell without backtracking.
HB_W = 0.5
HB_N1 = 20
HB_N2 = 8


E3_C0C = 0

E3_C0S = False

def e_3_go(tx, ty):
	dx = (tx - get_pos_x()) % 3
	if dx == 1:
		move(East)
	elif dx == 2:
		move(West)
	dy = (ty - get_pos_y()) % 3
	if dy == 1:
		move(North)
	elif dy == 2:
		move(South)

def e_3_c1_s3(_m_sse):
	_s3 = False
	for _mv in _m_sse:
		if can_harvest():
			harvest()
			if not _s3:
				if unlock(Unlocks.Speed):
					_s3 = True
			plant(E_BUSH)
		else:
			_e = get_entity_type()
			if _e == E_BUSH:
				while not can_harvest():
					continue
				harvest()
				if not _s3:
					if unlock(Unlocks.Speed):
						_s3 = True
				plant(E_BUSH)
			elif _e == E_GRASS:
				harvest()
				plant(E_BUSH)
			elif not _e:
				plant(E_BUSH)
		move(_mv)
	return _s3

def e_3_c1_g2(_m_nne):
	for _mv in _m_nne:
		if can_harvest():
			harvest()
			plant(E_BUSH)
		else:
			e = get_entity_type()
			if e == E_GRASS:
				harvest()
				plant(E_BUSH)
			elif not e:
				plant(E_BUSH)
		move(_mv)

def e_3_pc0(_w3):
	global E3_C0C
	global E3_C0S
	if not E3_C0S:
		if get_ground_type() != G_SOIL:
			till()
		E3_C0C += 1
		if E3_C0C >= 3:
			E3_C0S = True
	plant(E_CAR)
	if get_water() < _w3:
		use_item(I_WAT)

def e_3_c0_unr(_w3):
	_e = get_entity_type()
	if _e == E_BUSH:
		while not can_harvest():
			continue
		harvest()
		plant(E_CAR)
		if get_water() < _w3:
			use_item(I_WAT)
	elif _e == E_CAR:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			harvest()
			plant(E_CAR)
		if get_water() < _w3:
			use_item(I_WAT)
	elif not _e or _e == E_GRASS:
		if _e:
			harvest()
		plant(E_CAR)
		if get_water() < _w3:
			use_item(I_WAT)

def e_3_c0_lo_unr(_w3, _clim):
	global E3_C0C
	global E3_C0S
	_e = get_entity_type()
	_do = False
	if _e == E_BUSH:
		while not can_harvest():
			continue
		harvest()
		_do = True
	elif _e == E_CAR:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			harvest()
			_do = True
		else:
			if get_water() < _w3:
				use_item(I_WAT)
			if not E3_C0S:
				E3_C0C += 1
				if E3_C0C >= 3:
					E3_C0S = True
			return
	elif not _e or _e == E_GRASS:
		if _e:
			harvest()
		_do = True
	elif not E3_C0S:
		E3_C0C = 0
	if _do:
		if num_items(I_CAR) >= _clim:
			plant(E_BUSH)
			if not E3_C0S:
				E3_C0C = 0
		else:
			e_3_pc0(_w3)

def e_3_c0_hi_unr(_w3, _clim):
	_e = get_entity_type()
	if _e == E_BUSH:
		while not can_harvest():
			continue
		return True
	if _e == E_CAR:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			return True
		if get_water() < _w3:
			use_item(I_WAT)
	elif not _e or _e == E_GRASS:
		if _e:
			harvest()
		if num_items(I_CAR) >= _clim and num_items(I_WOOD) < 50:
			plant(E_BUSH)
		else:
			plant(E_CAR)
			if get_water() < _w3:
				use_item(I_WAT)
	return False

def e_3_c0_g2_unr(_w3, _chk_w):
	e = get_entity_type()
	if e == E_CAR:
		if get_water() < _w3:
			use_item(I_WAT)
	elif not e or e == E_GRASS:
		if e:
			harvest()
		_pb = False
		if num_items(I_CAR) >= 64:
			if not _chk_w:
				_pb = True
			elif num_items(I_WOOD) < 50:
				_pb = True
		if _pb:
			plant(E_BUSH)
		else:
			if not E3_C0S:
				if get_ground_type() != G_SOIL:
					till()
			plant(E_CAR)
			if get_water() < _w3:
				use_item(I_WAT)

def e_3_b20(_c70, _b20):
	if can_harvest():
		harvest()
		if _c70:
			if unlock(U_TREES):
				return True
		plant(E_BUSH)
		return False
	if not _b20:
		_e = get_entity_type()
		if _e != E_BUSH:
			if _e:
				harvest()
			plant(E_BUSH)
	return False

def e_3_pl_c(_do_w):
	if not E3_C0S:
		if get_ground_type() != G_SOIL:
			till()
	plant(E_CAR)
	if _do_w:
		if num_items(I_WAT):
			if get_water() < 0.25:
				use_item(I_WAT)

def e_3_c2_car(_e3):
	if can_harvest():
		harvest()
		if _e3:
			if unlock(U_EXP):
				return True
		if num_items(I_CAR) < 20:
			if num_items(I_HAY) >= 4:
				if num_items(I_WOOD) >= 4:
					e_3_pl_c(True)
	else:
		if num_items(I_CAR) < 20:
			_e = get_entity_type()
			if _e != E_CAR:
				if num_items(I_HAY) >= 4:
					if num_items(I_WOOD) >= 4:
						if _e:
							harvest()
						e_3_pl_c(False)
	return False

def e_3_e3_u():
	_e = get_entity_type()
	if _e != E_TREE:
		if _e:
			harvest()
		plant(E_TREE)
	if num_items(I_WAT):
		if get_water() < 0.7:
			use_item(I_WAT)

def e_3_e3_01(_wt):
	_want_c = False
	if num_items(I_CAR) < 20:
		if num_items(I_HAY) >= 4:
			if num_items(I_WOOD) >= 4:
				_want_c = True
	if can_harvest():
		harvest()
		if unlock(U_EXP):
			return True
		if _want_c:
			e_3_pl_c(True)
		else:
			plant(E_TREE)
			if _wt:
				if num_items(I_WAT):
					if get_water() < 0.7:
						use_item(I_WAT)
	else:
		_e = get_entity_type()
		if _want_c:
			if _e != E_CAR:
				if _e != E_TREE:
					if _e:
						harvest()
					e_3_pl_c(True)
		elif _e != E_TREE:
			if _e:
				harvest()
			plant(E_TREE)
			if _wt:
				if num_items(I_WAT):
					if get_water() < 0.7:
						use_item(I_WAT)
		elif _wt:
			if num_items(I_WAT):
				if get_water() < 0.7:
					use_item(I_WAT)
	return False

def _run_3x3():
	global E3_C0C
	global E3_C0S
	x = get_pos_x()
	move(East)
	x = (x + 1) % 3
	_s3 = num_unlocked(Unlocks.Speed) >= 3
	_g2 = num_unlocked(U_GRASS) >= 2
	_clim = 44
	_w3 = 0.01
	if _s3:
		_clim = 64
		if _g2:
			_w3 = 0.2
	E3_C0C = 0
	E3_C0S = False
	_m_nne = (North, North, East)
	_m_sse = (South, South, East)
	if not _s3:
		if x == 1:
			_s3 = e_3_c1_s3(_m_sse)
			if _s3:
				_clim = 64
				_w3 = 0.01
			x = 2
		if not _s3:
			if x == 2:
				_yb = get_pos_y()
				if _yb == 1:
					if can_harvest():
						harvest()
					move(North)
				elif _yb == 0:
					if can_harvest():
						harvest()
					move(South)
				if can_harvest():
					harvest()
				move(East)
				x = 0
	while not _s3:
		if E3_C0S:
			_ic = num_items(I_CAR)
			if _ic < 29:
				for _mv in _m_nne:
					if can_harvest():
						harvest()
						plant(E_CAR)
						if get_water() < _w3:
							use_item(I_WAT)
					else:
						e_3_c0_unr(_w3)
					move(_mv)
			else:
				if num_items(I_WOOD) < 35:
					for _mv in _m_nne:
						if can_harvest():
							harvest()
							if num_items(I_CAR) >= _clim:
								plant(E_BUSH)
							else:
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
						else:
							e_3_c0_lo_unr(_w3, _clim)
						move(_mv)
				else:
					for _mv in _m_nne:
						if can_harvest() or e_3_c0_hi_unr(_w3, _clim):
							harvest()
							if num_items(I_WOOD) >= 50:
								if not _s3:
									if unlock(Unlocks.Speed):
										_s3 = True
										_clim = 64
										_w3 = 0.01
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
							elif num_items(I_CAR) >= _clim:
								plant(E_BUSH)
							else:
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
						move(_mv)
					if _s3:
						x = 1
						break
				if _ic >= 35:
					if num_items(I_CAR) >= 50:
						if num_items(I_WOOD) >= 35:
							_s3 = e_3_c1_s3(_m_sse)
							if _s3:
								_clim = 64
								_w3 = 0.01
								x = 2
								break
							harvest()
							move(East)
							continue
		else:
			for _mv in _m_nne:
				if can_harvest():
					harvest()
					if num_items(I_CAR) >= _clim:
						plant(E_BUSH)
						E3_C0C = 0
					else:
						e_3_pc0(_w3)
				else:
					e_3_c0_lo_unr(_w3, _clim)
				move(_mv)
		for _mv in _m_sse:
			if can_harvest():
				harvest()
				plant(E_BUSH)
			else:
				_e = get_entity_type()
				if _e == E_BUSH:
					while not can_harvest():
						continue
					harvest()
					plant(E_BUSH)
				elif _e == E_GRASS:
					harvest()
					plant(E_BUSH)
				elif not _e:
					plant(E_BUSH)
			move(_mv)
		harvest()
		move(East)
	_p2 = (2, 0, 1)
	_y = get_pos_y()
	_t1 = num_unlocked(U_TREES) >= 1
	_c1b = False
	_b20 = False
	_skip01 = False
	if not _t1:
		if x == 1:
			_c1_chk = False
			if num_items(I_CAR) >= 70:
				if num_items(I_WOOD) >= 35:
					_c1_chk = True
			for _mv in _m_nne:
				if can_harvest():
					harvest()
					if _c1_chk:
						if unlock(U_TREES):
							_t1 = True
							break
					plant(E_BUSH)
				else:
					e = get_entity_type()
					if e == E_GRASS:
						harvest()
						plant(E_BUSH)
					elif not e:
						plant(E_BUSH)
				move(_mv)
			_c1b = True
			_y = _p2[_y]
			_skip01 = True
		elif x == 2:
			_skip01 = True
	_ym = (1, 2, 0)
	_hbw2 = HB_W - 0.25
	_hbn1 = HB_N1 - 1
	_hbn2 = HB_N2 - 1
	while not _t1:
		if _skip01:
			_skip01 = False
			_c70 = num_items(I_CAR) >= 70
		else:
			_c70 = False
			_ic = num_items(I_CAR)
			_c0lo = False
			if E3_C0S:
				if _ic < 49:
					_c0lo = True
					for _mv in _m_nne:
						if can_harvest():
							harvest()
							plant(E_CAR)
							if get_water() < _w3:
								use_item(I_WAT)
						else:
							e = get_entity_type()
							if e == E_CAR:
								if get_water() < _w3:
									use_item(I_WAT)
							elif not e or e == E_GRASS:
								if e:
									harvest()
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
						move(_mv)
			if not _c0lo:
				_u_hit = False
				if num_items(I_WOOD) < 35:
					for _mv in _m_nne:
						if can_harvest():
							harvest()
							if num_items(I_CAR) >= 64:
								plant(E_BUSH)
							elif E3_C0S:
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
							else:
								e_3_pc0(_w3)
						else:
							e_3_c0_g2_unr(_w3, False)
						move(_mv)
				else:
					for _mv in _m_nne:
						if can_harvest():
							harvest()
							if num_items(I_WOOD) >= 50:
								if unlock(U_TREES):
									_u_hit = True
									break
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
							elif num_items(I_CAR) >= 64:
								plant(E_BUSH)
							else:
								plant(E_CAR)
								if get_water() < _w3:
									use_item(I_WAT)
						else:
							e_3_c0_g2_unr(_w3, True)
						move(_mv)
					if _u_hit:
						break
				if _ic >= 55:
					_c70 = num_items(I_CAR) >= 70
			if _c70:
				if num_items(I_WOOD) >= 35:
					_u_hit = False
					for _mv in _m_nne:
						if can_harvest():
							harvest()
							if unlock(U_TREES):
								_u_hit = True
								break
							plant(E_BUSH)
						elif not _c1b:
							e = get_entity_type()
							if e == E_GRASS:
								harvest()
								plant(E_BUSH)
							elif not e:
								plant(E_BUSH)
						move(_mv)
					if _u_hit:
						break
				else:
					for _mv in _m_nne:
						if can_harvest():
							harvest()
							plant(E_BUSH)
						move(_mv)
			elif _c1b:
				for _mv in _m_nne:
					if can_harvest():
						harvest()
						plant(E_BUSH)
					move(_mv)
			else:
				e_3_c1_g2(_m_nne)
			_c1b = True
			_y = _ym[_y]
		if not _y:
			if not _c70:
				if _b20:
					if can_harvest():
						harvest()
						plant(E_BUSH)
				else:
					e_3_b20(False, False)
					_b20 = True
			elif e_3_b20(True, _b20):
				break
			else:
				_b20 = True
			move(South)
		elif _y == 1:
			harvest()
			move(South)
			if e_3_b20(_c70, _b20):
				break
			_b20 = True
			move(South)
			_y = 0
		if not _g2:
			_wv = get_water()
			if _wv < HB_W:
				use_item(I_WAT)
				if _wv < _hbw2:
					use_item(I_WAT)
			_ih = num_items(I_HAY)
			_sk = (299 - _ih) // 5
			if _sk >= HB_N1:
				harvest()
				for _ in range(_hbn1):
					while not can_harvest():
						continue
					harvest()
			else:
				if _sk > 0:
					for _ in range(_sk):
						while not can_harvest():
							continue
						harvest()
					_rem_n = HB_N1 - _sk
				else:
					_rem_n = HB_N1
				for _ in range(_rem_n):
					while not can_harvest():
						continue
					harvest()
					if unlock(U_GRASS):
						_g2 = True
						_w3 = 0.2
						while num_items(I_HAY) < 4:
							while not can_harvest():
								continue
							harvest()
						break
		else:
			_ih = num_items(I_HAY)
			if _ih < 320:
				_wv = get_water()
				if _wv < HB_W:
					use_item(I_WAT)
					if _wv < _hbw2:
						use_item(I_WAT)
				_sk = (319 - _ih) // 10
				if _sk >= HB_N2:
					harvest()
					for _ in range(_hbn2):
						while not can_harvest():
							continue
						harvest()
				else:
					if _sk > 0:
						for _ in range(_sk):
							while not can_harvest():
								continue
							harvest()
						_rem_n = HB_N2 - _sk
					else:
						_rem_n = HB_N2
					for _ in range(_rem_n):
						while not can_harvest():
							continue
						harvest()
						if num_items(I_HAY) >= 320:
							break
			elif can_harvest():
				harvest()
		if _y:
			move(North)
			if e_3_b20(_c70, _b20):
				break
			_b20 = True
			_y = 0
		else:
			_y = 2
		move(East)
	if not _g2:
		if unlock(U_GRASS):
			_g2 = True
	if _g2:
		unlock(U_TREES)
	if num_unlocked(U_TREES) < 2:
		e_3_go(2, 2)
		if get_ground_type() == G_SOIL:
			till()
		while True:
			_rh = 300 - num_items(I_HAY)
			if _rh <= 0:
				if not _g2:
					unlock(U_GRASS)
					_g2 = True
				else:
					unlock(U_TREES)
					break
			elif not _g2:
				for _ in range((_rh + 4) // 5):
					while not can_harvest():
						continue
					harvest()
			else:
				for _ in range((_rh + 9) // 10):
					while not can_harvest():
						continue
					harvest()
	e_3_go(0, 0)
	_w2 = num_unlocked(Unlocks.Watering) >= 2
	_c2 = num_unlocked(U_CAR) >= 2
	_st = 0
	if not _c2:
		for _mv, _do_w in ((South, True), (West, False), (South, True)):
			_e = get_entity_type()
			if _e != E_TREE:
				if _e:
					harvest()
				plant(E_TREE)
			if _do_w:
				if num_items(I_WAT):
					if get_water() < 0.7:
						use_item(I_WAT)
			move(_mv)
		if can_harvest():
			harvest()
		move(West)
		_e = get_entity_type()
		if _e != E_TREE:
			if _e:
				harvest()
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(West)
		e_3_c2_car(False)
		move(South)
	while not _w2:
		if can_harvest():
			harvest()
			if unlock(Unlocks.Watering):
				_w2 = True
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(South)
		if can_harvest():
			harvest()
			if not _w2:
				if unlock(Unlocks.Watering):
					_w2 = True
			elif unlock(U_CAR):
				_c2 = True
				_st = 2
				break
			plant(E_TREE)
		move(West)
		if can_harvest():
			harvest()
			if not _w2:
				if unlock(Unlocks.Watering):
					_w2 = True
			elif unlock(U_CAR):
				_c2 = True
				_st = 3
				break
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(South)
		if can_harvest():
			harvest()
		move(West)
		if can_harvest():
			harvest()
			if not _w2:
				if unlock(Unlocks.Watering):
					_w2 = True
			elif unlock(U_CAR):
				_c2 = True
				_st = 5
				break
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(West)
		e_3_c2_car(False)
		move(South)
	while not _c2:
		if can_harvest():
			harvest()
			if unlock(U_CAR):
				_st = 1
				break
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(South)
		if can_harvest():
			harvest()
			if unlock(U_CAR):
				_st = 2
				break
			plant(E_TREE)
		move(West)
		if can_harvest():
			harvest()
			if unlock(U_CAR):
				_st = 3
				break
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(South)
		if can_harvest():
			harvest()
		move(West)
		if can_harvest():
			harvest()
			if unlock(U_CAR):
				_st = 5
				break
			plant(E_TREE)
		if num_items(I_WAT):
			if get_water() < 0.7:
				use_item(I_WAT)
		move(West)
		e_3_c2_car(False)
		move(South)
	if _st:
		plant(E_TREE)
		if _st != 2:
			if num_items(I_WAT):
				if get_water() < 0.7:
					use_item(I_WAT)
		if _st == 1 or _st == 3:
			move(South)
		else:
			move(West)
	while True:
		if _st <= 0:
			if e_3_e3_01(True):
				return
			move(South)
		if _st <= 1:
			if e_3_e3_01(False):
				return
			move(West)
		if _st <= 2:
			if can_harvest():
				harvest()
				if unlock(U_EXP):
					return
				plant(E_TREE)
				if num_items(I_WAT):
					if get_water() < 0.7:
						use_item(I_WAT)
			else:
				e_3_e3_u()
			move(South)
		if _st <= 3:
			if can_harvest():
				harvest()
			move(West)
		if _st <= 4:
			if can_harvest():
				harvest()
				if unlock(U_EXP):
					return
				plant(E_TREE)
				if num_items(I_WAT):
					if get_water() < 0.7:
						use_item(I_WAT)
			else:
				e_3_e3_u()
			move(West)
		if e_3_c2_car(True):
			return
		move(South)
		_st = 0

if num_unlocked(Unlocks.Expand) < 3:
	_run_3x3()

def log(msg):
	return


def width():
	return get_world_size()


def lacking(u):
	cost = get_cost(u)
	for item in cost:
		if num_items(item) < cost[item]:
			return item
	return None


def buy(u):
	return unlock(u)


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


# ---- running a job on every drone ------------------------------------------------------------

PM_D4 = (0, 1, 2, 1, 2, 3, 2, 1, 2, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 3, 2, 1, 2, 3, 2, 2, 3, 2, 1, 2, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 3, 2, 1, 2, 3, 2, 1, 2, 1)

PM_X = 0

PM_Y = 0

PM_C = 0

def e_pm_step(b, dtab, gx, gy, brp):
	global PM_X
	global PM_Y
	global PM_C
	c = PM_C
	if len(b) == 1:
		for mc in b:
			break
	elif brp:
		bd = 999
		for qc in b:
			dd = dtab[qc - c]
			if dd < bd:
				bd = dd
				mc = qc
	else:
		now = get_time()
		bd = 999
		br = 999999999
		_nr = True
		brp = True
		for qc in b:
			_qx, _qy, r = b[qc]
			if r <= now:
				dd = dtab[qc - c]
				if dd < bd:
					bd = dd
					mc = qc
					_nr = False
			else:
				brp = False
				if _nr:
					if r < br:
						br = r
						mc = qc
	mx, my, _mr = b.pop(mc)
	for _d in gx[mx - PM_X]:
		move(_d)
	for _d in gy[my - PM_Y]:
		move(_d)
	PM_X = mx
	PM_Y = my
	PM_C = mc
	if not can_harvest():
		use_item(I_WAT)
		while not can_harvest():
			continue
	harvest()
	return brp

def power_mini():
	global PM_X
	global PM_Y
	global PM_C
	n = get_world_size()
	bk = (None, None, None, None, None, None, None, {}, {}, {}, {}, {}, {}, {}, {}, {})
	cnt = 0
	miss = []
	nw = n * n
	PM_X = get_pos_x()
	PM_Y = get_pos_y()
	if n == 4 and num_items(I_PWR) < 1:
		_p4 = (1, 2, 3, 0)
		_m4 = (3, 0, 1, 2)
		_d01 = (PM_Y - PM_X) % 4
		_bt0 = False
		if not _d01:
			_p1 = (North, East, North, East, North, East, North)
			_ret = East
			_p2 = (East, South, West, South, West, South, West, South)
		else:
			_p1 = (East, North, East, North, East, North, East)
			_ret = North
			_p2 = (North, West, South, West, South, West, South, West)
		if get_entity_type():
			harvest()
		if get_ground_type() != G_SOIL:
			till()
		if num_items(I_CAR):
			if plant(E_SUN):
				cnt += 1
				_bt0 = True
				if get_water() < 0.28:
					use_item(I_WAT)
		_iy = not _d01
		_bx4 = PM_X * 7
		for _d in _p1:
			move(_d)
			if _iy:
				PM_Y = _p4[PM_Y]
			else:
				PM_X = _p4[PM_X]
				_bx4 = PM_X * 7
			_iy = not _iy
			if get_entity_type():
				harvest()
			if num_items(I_CAR):
				if get_ground_type() != G_SOIL:
					till()
				if plant(E_SUN):
					cnt += 1
					bk[measure()][_bx4 + PM_Y] = (PM_X, PM_Y, get_time() + 1.75 / (0.25 + get_water()))
			else:
				miss.append((PM_X, PM_Y))
		move(_ret)
		if not _d01:
			PM_X = _p4[PM_X]
			_bx4 = PM_X * 7
		else:
			PM_Y = _p4[PM_Y]
		if _bt0:
			while not can_harvest():
				continue
			harvest()
			cnt -= 1
			if num_items(I_CAR):
				if plant(E_SUN):
					cnt += 1
					bk[measure()][_bx4 + PM_Y] = (PM_X, PM_Y, get_time() + 1.75 / (0.25 + get_water()))
		for _d in _p2:
			move(_d)
			if _d == South:
				PM_Y = _m4[PM_Y]
			elif _d == West:
				PM_X = _m4[PM_X]
				_bx4 = PM_X * 7
			elif _d == East:
				PM_X = _p4[PM_X]
				_bx4 = PM_X * 7
			else:
				PM_Y = _p4[PM_Y]
			e = get_entity_type()
			if num_items(I_CAR):
				if get_ground_type() != G_SOIL:
					till()
				elif e:
					harvest()
				if plant(E_SUN):
					m = measure()
					cnt += 1
					wv = get_water()
					if m >= 12:
						if wv < 0.01:
							if use_item(I_WAT):
								wv += 0.25
					bk[m][_bx4 + PM_Y] = (PM_X, PM_Y, get_time() + 1.75 / (0.25 + wv))
			else:
				miss.append((PM_X, PM_Y))
	elif n == 6 and num_items(I_CAR) >= 36:
		_ny = (1, 2, 3, 4, 5, 0)
		_r5 = (0, 1, 2, 3, 4)
		for _ in (0, 1, 2):
			bx = PM_X * 11
			for _ in _r5:
				e_pm6_p0(bk, bx)
				move(North)
				PM_Y = _ny[PM_Y]
			e_pm6_p0(bk, bx)
			move(East)
			PM_X = _ny[PM_X]
		bx = PM_X * 11
		for _ in (0, 1, 2):
			e_pm6_p0(bk, bx)
			move(North)
			PM_Y = _ny[PM_Y]
		for _ in (0, 1):
			e_pm6_p1(bk, bx)
			move(North)
			PM_Y = _ny[PM_Y]
		e_pm6_p1(bk, bx)
		move(East)
		PM_X = _ny[PM_X]
		for _me in (1, 0):
			bx = PM_X * 11
			for _ in _r5:
				e_pm6_p1(bk, bx)
				move(North)
				PM_Y = _ny[PM_Y]
			e_pm6_p1(bk, bx)
			if _me:
				move(East)
				PM_X = _ny[PM_X]
		cnt = 36
	else:
		nw14 = nw - 14
		_ny = (1, 2, 3, 4, 5, 0)
		_r6 = (1, 1, 1, 1, 1, 0)
		for _me in _r6:
			bx = PM_X * 11
			for _mn in _r6:
				if num_items(I_CAR) or get_entity_type() == E_SUN:
					if cnt >= nw14:
						e_pm6_p1(bk, bx)
					else:
						e_pm6_p0(bk, bx)
					cnt += 1
				else:
					if get_entity_type():
						harvest()
					miss.append((PM_X, PM_Y))
				if _mn:
					move(North)
					PM_Y = _ny[PM_Y]
			if _me:
				move(East)
				PM_X = _ny[PM_X]
	if n == 4:
		dtab = PM_D4
		st = 7
		_rep = 1
		gx = ((), (East,), (East, East), (West,))
		gy = ((), (North,), (North, North), (South,))
	else:
		dtab = PM_D6
		st = 11
		_rep = 3
		gx = GO_X[6]
		gy = GO_Y[6]
	if miss:
		if cnt < nw:
			for mx, my in miss:
				if cnt >= nw or not num_items(I_CAR):
					break
				for _d in gx[mx - PM_X]:
					move(_d)
				for _d in gy[my - PM_Y]:
					move(_d)
				PM_X = mx
				PM_Y = my
				if get_ground_type() != G_SOIL:
					till()
				if plant(E_SUN):
					cnt += 1
					bk[measure()][mx * st + my] = (mx, my, get_time() + 1.75 / (0.25 + get_water()))
	PM_C = PM_X * st + PM_Y
	m = 15
	while _rep:
		if cnt < PM_MIN:
			return
		b = bk[m]
		while not b:
			m -= 1
			b = bk[m]
		e_pm_step(b, dtab, gx, gy, False)
		cnt -= 1
		if num_items(I_CAR):
			if plant(E_SUN):
				_rep -= 1
				_m2 = measure()
				cnt += 1
				if _m2 > m:
					m = _m2
				_wv2 = get_water()
				if _m2 >= 12:
					if _wv2 < 0.45:
						if use_item(I_WAT):
							_wv2 += 0.25
				bk[_m2][PM_C] = (PM_X, PM_Y, get_time() + 1.75 / (0.25 + _wv2))
			else:
				break
		else:
			break
	if cnt >= PM_MIN:
		_brp = False
		b = bk[m]
		for _ in range(cnt - PM_MIN + 1):
			while not b:
				m -= 1
				b = bk[m]
				_brp = False
			_brp = e_pm_step(b, dtab, gx, gy, _brp)

PM_LO = 10
PM_MIN = 10



E4_SUN = False

def e_4_d3_set():
	_e = get_entity_type()
	if _e == E_GRASS:
		if can_harvest():
			harvest()
	elif _e:
		harvest()
		if get_ground_type() == G_SOIL:
			till()
	elif get_ground_type() == G_SOIL:
		till()

def e_4_post_g3():
	global E4_SUN
	if num_items(I_CAR) >= 500:
		unlock(U_SUN)
		E4_SUN = True
		return True
	return num_items(I_WOOD) * 10 + num_items(I_CAR) * 6 >= 4351

def e_4_m_hay(_g3, _d3c):
	_done_m = False
	for _s4 in (0, 1, 2, 3):
		if can_harvest():
			harvest()
			if not _g3:
				if unlock(U_GRASS):
					_g3 = True
			if _g3:
				if e_4_post_g3():
					_done_m = True
					break
			plant(E_TREE)
		move(East)
		if _d3c:
			harvest()
		else:
			e_4_d3_set()
		move(North)
	if not _done_m:
		_d3c = True
	return (_g3, _done_m, _d3c)

def e_4_m_fb(_g3, _d1a, _d1pa):
	global E4_SUN
	_done_m = False
	_all1 = True
	for _s4 in (0, 1, 2, 3):
		if can_harvest():
			harvest()
			if not _g3:
				if unlock(U_GRASS):
					_g3 = True
			if _g3:
				if e_4_post_g3():
					_done_m = True
					break
			plant(E_TREE)
		move(North)
		if num_items(I_HAY) >= 4 and num_items(I_WOOD) >= 4:
			if can_harvest():
				harvest()
				if _g3:
					if num_items(I_CAR) >= 540:
						unlock(U_SUN)
						E4_SUN = True
						_done_m = True
						break
				if not _d1a:
					if get_ground_type() != G_SOIL:
						till()
				plant(E_CAR)
			elif not _d1pa:
				_e = get_entity_type()
				if _e != E_CAR:
					if _e:
						harvest()
					if not _d1a:
						if get_ground_type() != G_SOIL:
							till()
					plant(E_CAR)
			if get_water() < 0.3:
				use_item(I_WAT)
		else:
			_all1 = False
		move(East)
	if not _done_m and _all1:
		_d1a = True
		_d1pa = True
	return (_g3, _done_m, _d1a, _d1pa)

def e_4_sun_unr():
	_e = get_entity_type()
	if _e != E_CAR:
		if _e:
			harvest()
		plant(E_CAR)

def e_4_sun_d0_u(_d0a, _chk_h):
	_e = get_entity_type()
	if _e != E_CAR:
		_iw = num_items(I_WOOD)
		if _e != E_TREE or _iw >= 4:
			if _e:
				harvest()
			if _iw < 4:
				plant(E_TREE)
				return False
			elif not _chk_h or num_items(I_HAY) >= 4:
				if not _d0a:
					if get_ground_type() != G_SOIL:
						till()
				plant(E_CAR)
				return True
		return False
	return True

def _run_4x4():
	global E4_SUN
	if num_unlocked(U_SUN) == 0:
		_gy4 = ((), (North,), (North, North), (South,))
		for _d in _gy4[(get_pos_x() + 2 - get_pos_y()) % 4]:
			move(_d)
		for _s in (0, 1, 2, 3):
			_e = get_entity_type()
			if _e != E_BUSH:
				if _e:
					harvest()
				plant(E_BUSH)
			if _s < 3:
				move(North)
				move(East)
		for _d in _gy4[(get_pos_x() - get_pos_y()) % 4]:
			move(_d)
		_c3 = num_unlocked(U_CAR) >= 3
		_g3 = num_unlocked(U_GRASS) >= 3
		_d0a = False
		_d1a = False
		_d1pa = False
		_d3c = False
		_last_d3 = True
		_lim_h = 10
		_r4s = (0, 1, 2, 3)
		while not _c3:
			if _d0a:
				if _d3c:
					if _d1pa:
						break
			if num_items(I_HAY) < _lim_h:
				_lim_h = 220
				_last_d3 = True
				for _s4 in _r4s:
					if can_harvest():
						harvest()
						if not _c3:
							if unlock(U_CAR):
								_c3 = True
						plant(E_TREE)
					elif not _d0a:
						_e = get_entity_type()
						if _e != E_TREE:
							if _e:
								harvest()
							plant(E_TREE)
					if not _c3:
						if get_water() < 0.55:
							use_item(I_WAT)
					move(East)
					if _d3c:
						harvest()
					else:
						e_4_d3_set()
					move(North)
				_d0a = True
				_d3c = True
			else:
				_lim_h = 220
				_last_d3 = False
				_all1 = True
				for _s4 in _r4s:
					if can_harvest():
						harvest()
						if not _c3:
							if unlock(U_CAR):
								_c3 = True
						plant(E_TREE)
					elif not _d0a:
						_e = get_entity_type()
						if _e != E_TREE:
							if _e:
								harvest()
							plant(E_TREE)
					if not _c3:
						if get_water() < 0.55:
							use_item(I_WAT)
					move(North)
					_sc = 2
					if _c3:
						_sc = 4
					if num_items(I_HAY) >= _sc:
						if num_items(I_WOOD) >= _sc:
							if can_harvest():
								harvest()
								if not _d1a:
									if get_ground_type() != G_SOIL:
										till()
								plant(E_CAR)
							elif not _d1pa:
								_e = get_entity_type()
								if _e != E_CAR:
									if _e:
										harvest()
									if not _d1a:
										if get_ground_type() != G_SOIL:
											till()
									plant(E_CAR)
							if _c3:
								if get_water() < 0.3:
									use_item(I_WAT)
						else:
							_all1 = False
					else:
						_all1 = False
					move(East)
				_d0a = True
				if _all1:
					_d1a = True
					_d1pa = True
		while not _c3:
			if num_items(I_HAY) < 220:
				_last_d3 = True
				if num_items(I_WOOD) < 1040:
					for _s4 in _r4s:
						if can_harvest():
							harvest()
							plant(E_TREE)
						if get_water() < 0.55:
							use_item(I_WAT)
						move(East)
						harvest()
						move(North)
				else:
					for _s4 in _r4s:
						if can_harvest():
							harvest()
							if not _c3:
								if unlock(U_CAR):
									_c3 = True
							plant(E_TREE)
						if not _c3:
							if get_water() < 0.55:
								use_item(I_WAT)
						move(East)
						harvest()
						move(North)
			else:
				_last_d3 = False
				_iw = num_items(I_WOOD)
				if _iw < 1040:
					if _iw >= 10:
						for _s4 in _r4s:
							if can_harvest():
								harvest()
								plant(E_TREE)
							if get_water() < 0.55:
								use_item(I_WAT)
							move(North)
							if can_harvest():
								harvest()
								plant(E_CAR)
							move(East)
					else:
						for _s4 in _r4s:
							if can_harvest():
								harvest()
								plant(E_TREE)
							if get_water() < 0.55:
								use_item(I_WAT)
							move(North)
							if num_items(I_WOOD) >= 2:
								if can_harvest():
									harvest()
									plant(E_CAR)
							move(East)
				else:
					for _s4 in _r4s:
						if can_harvest():
							harvest()
							if not _c3:
								if unlock(U_CAR):
									_c3 = True
							plant(E_TREE)
						if not _c3:
							if get_water() < 0.55:
								use_item(I_WAT)
						move(North)
						if not _c3:
							if can_harvest():
								harvest()
								plant(E_CAR)
						elif num_items(I_WOOD) >= 4:
							if can_harvest():
								harvest()
								plant(E_CAR)
							if get_water() < 0.3:
								use_item(I_WAT)
						move(East)
		_done_m = False
		E4_SUN = False
		while not _g3:
			_ih = num_items(I_HAY)
			if _ih < 12:
				_last_d3 = True
				_g3, _done_m, _d3c = e_4_m_hay(False, _d3c)
			else:
				_last_d3 = False
				if _d1pa:
					if _ih >= 20:
						_iw = num_items(I_WOOD)
						if _iw >= 20:
							if _iw < 290:
								for _s4 in _r4s:
									if can_harvest():
										harvest()
										plant(E_TREE)
									move(North)
									if can_harvest():
										harvest()
										plant(E_CAR)
									if get_water() < 0.3:
										use_item(I_WAT)
									move(East)
							else:
								for _s4 in _r4s:
									if can_harvest():
										harvest()
										if _g3:
											if e_4_post_g3():
												_done_m = True
												break
										elif unlock(U_GRASS):
											_g3 = True
											if e_4_post_g3():
												_done_m = True
												break
										plant(E_TREE)
									move(North)
									if _g3:
										if num_items(I_WOOD) >= 4:
											if can_harvest():
												harvest()
												if num_items(I_CAR) >= 540:
													unlock(U_SUN)
													E4_SUN = True
													_done_m = True
													break
												plant(E_CAR)
											if get_water() < 0.3:
												use_item(I_WAT)
									else:
										if can_harvest():
											harvest()
											plant(E_CAR)
										if get_water() < 0.3:
											use_item(I_WAT)
									move(East)
							continue
				_g3, _done_m, _d1a, _d1pa = e_4_m_fb(False, _d1a, _d1pa)
		while not _done_m:
			if _last_d3:
				_hlim = 12
			else:
				_hlim = 80
			_ih = num_items(I_HAY)
			if _ih < _hlim:
				_last_d3 = True
				_g3, _done_m, _d3c = e_4_m_hay(True, _d3c)
			else:
				_last_d3 = False
				_iw = num_items(I_WOOD)
				if _d1pa:
					if _ih >= 20:
						if _iw >= 20:
							_ic = num_items(I_CAR)
							_wneed = 435.2 - _ic * 0.6
							if _ic < 415:
								if _iw < _wneed - 250.2:
									for _s4 in _r4s:
										if can_harvest():
											harvest()
											plant(E_TREE)
										move(North)
										if can_harvest():
											harvest()
											plant(E_CAR)
										if get_water() < 0.3:
											use_item(I_WAT)
										move(East)
									continue
							if _ic < 440:
								for _s4 in _r4s:
									if can_harvest():
										harvest()
										if num_items(I_WOOD) >= _wneed:
											_done_m = True
											break
										plant(E_TREE)
									move(North)
									if can_harvest():
										harvest()
										_wneed = 435.2 - num_items(I_CAR) * 0.6
										plant(E_CAR)
									if get_water() < 0.3:
										use_item(I_WAT)
									move(East)
								continue
				_g3, _done_m, _d1a, _d1pa = e_4_m_fb(True, _d1a, _d1pa)
		if not E4_SUN:
			_d0a = False
			while not E4_SUN:
				if num_items(I_HAY) < 32:
					_all0 = True
					for _s4 in _r4s:
						if can_harvest():
							harvest()
							_ic = num_items(I_CAR)
							_iw = num_items(I_WOOD)
							if _ic >= 500:
								if _ic >= 540 or _iw < 4:
									unlock(U_SUN)
									E4_SUN = True
									break
							if _iw < 4:
								plant(E_TREE)
								_all0 = False
							elif num_items(I_HAY) >= 4:
								if not _d0a:
									if get_ground_type() != G_SOIL:
										till()
								plant(E_CAR)
							else:
								_all0 = False
						else:
							if not e_4_sun_d0_u(_d0a, True):
								_all0 = False
						move(East)
						if _d3c:
							harvest()
						else:
							_e = get_entity_type()
							if _e == E_GRASS:
								if can_harvest():
									harvest()
							elif _e:
								if can_harvest():
									harvest()
									if get_ground_type() == G_SOIL:
										till()
							elif get_ground_type() == G_SOIL:
								till()
						move(North)
					_d3c = True
					if not E4_SUN and _all0:
						_d0a = True
				else:
					if _d0a:
						if _d1a:
							if num_items(I_WOOD) >= 36:
								for _ in (0, 1):
									if num_items(I_CAR) < 460:
										for _s4 in (0, 1):
											if can_harvest():
												harvest()
												plant(E_CAR)
											else:
												e_4_sun_unr()
											move(North)
											if can_harvest():
												harvest()
												plant(E_CAR)
											else:
												e_4_sun_unr()
											move(East)
									else:
										for _s4 in (0, 1):
											if can_harvest():
												harvest()
												if num_items(I_CAR) >= 540:
													unlock(U_SUN)
													E4_SUN = True
													break
												plant(E_CAR)
											else:
												e_4_sun_unr()
											move(North)
											if can_harvest():
												harvest()
												if num_items(I_CAR) >= 540:
													unlock(U_SUN)
													E4_SUN = True
													break
												plant(E_CAR)
											else:
												e_4_sun_unr()
											move(East)
										if E4_SUN:
											break
								continue
					_all0 = True
					_all1 = True
					for _s4 in _r4s:
						if can_harvest():
							harvest()
							_ic = num_items(I_CAR)
							_iw = num_items(I_WOOD)
							if _ic >= 500:
								if _ic >= 540 or _iw < 4:
									unlock(U_SUN)
									E4_SUN = True
									break
							if _iw < 4:
								plant(E_TREE)
								_all0 = False
							else:
								if not _d0a:
									if get_ground_type() != G_SOIL:
										till()
								plant(E_CAR)
						else:
							if not e_4_sun_d0_u(_d0a, False):
								_all0 = False
						move(North)
						if can_harvest():
							harvest()
							_ic = num_items(I_CAR)
							_iw = num_items(I_WOOD)
							if _ic >= 500:
								if _ic >= 540 or _iw < 4:
									unlock(U_SUN)
									E4_SUN = True
									break
							if _iw >= 4:
								if not _d1a:
									if get_ground_type() != G_SOIL:
										till()
								plant(E_CAR)
							else:
								_all1 = False
						else:
							_e = get_entity_type()
							if _e != E_CAR:
								if num_items(I_WOOD) >= 4:
									if _e:
										harvest()
									if not _d1a:
										if get_ground_type() != G_SOIL:
											till()
									plant(E_CAR)
								else:
									_all1 = False
						move(East)
					if not E4_SUN:
						if _all0:
							_d0a = True
						if _all1:
							_d1a = True
	if num_unlocked(U_SUN) > 0:
		if num_unlocked(U_EXP) < 4:
			if num_items(I_PWR) < PM_LO:
				power_mini()
if num_unlocked(U_EXP) == 3:
	if not num_unlocked(U_SUN) or num_items(I_PWR) < PM_LO:
		_run_4x4()
LVL_M = (1, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024)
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

def e_pm6_p0(bk, bx):
	e = get_entity_type()
	if e == E_SUN:
		bk[measure()][bx + PM_Y] = (PM_X, PM_Y, 0)
		return
	if e:
		harvest()
	if get_ground_type() != G_SOIL:
		till()
	plant(E_SUN)
	bk[measure()][bx + PM_Y] = (PM_X, PM_Y, get_time() + 1.75 / (0.25 + get_water()))

def e_pm6_p1(bk, bx):
	e = get_entity_type()
	if e == E_SUN:
		bk[measure()][bx + PM_Y] = (PM_X, PM_Y, 0)
		return
	if e:
		harvest()
	if get_ground_type() != G_SOIL:
		till()
	plant(E_SUN)
	m = measure()
	wv = get_water()
	if m >= 12:
		if wv < 0.01:
			if use_item(I_WAT):
				wv += 0.25
	bk[m][bx + PM_Y] = (PM_X, PM_Y, get_time() + 1.75 / (0.25 + wv))
PM_D6 = (0, 1, 2, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 6, 5, 4, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 2, 1)

def drones():
	return min(max_drones(), get_world_size())


def spawn_node(lo, hi, d, pack):
	# drone lo runs job for drones lo..hi-1: it hands the upper half of its range to a new drone,
	# again and again, so the drones are spawned in a tree (log2(d) spawns before any drone works)
	hs = []
	while hi - lo > 1:
		mid = (lo + hi + 1) // 2
		h = spawn_drone(spawn_node, mid, hi, d, pack)
		if not h:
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
		if not h:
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
	w = get_world_size()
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


def pk_pl_c(cc, fl4, fl5):
	if cc == E_GRASS:
		if get_ground_type() == G_SOIL:
			plant(E_GRASS)
	elif cc != E_CAR or (num_items(I_WOOD) >= fl4 and num_items(I_HAY) >= fl5):
		if cc == E_CAR and get_ground_type() != G_SOIL:
			till()
		plant(cc)

def pk_mb_comp(comp, n):
	cc, (cx, cy) = comp
	go_n(cx, cy, n)
	e2 = get_entity_type()
	if e2 != cc and e2 != E_PK and e2 != E_DP and (e2 != E_CAR or (cx + cy) % 2 == 1):
		if e2 and e2 != E_GRASS:
			harvest()
		pk_pl_c(cc, FL4, FL5)

def _blk_box(i, d, n, w):
	if d == 16:
		_bi = i
		if SUN_PERM != None:
			_bi = SUN_PERM[i]
		bx = _bi % 4
		bj = _bi // 4
		return (_bi, bx * w // 4, (bx + 1) * w // 4, bj * n // 4, (bj + 1) * n // 4)
	gy = 1
	while (gy + 1) * (gy + 1) <= d:
		gy += 1
	while d % gy != 0:
		gy -= 1
	gx = d // gy
	bx = i % gx
	bj = i // gx
	return (i, bx * w // gx, (bx + 1) * w // gx, bj * n // gy, (bj + 1) * n // gy)

def mixed_blk(i, d, n, w, lp, goal):
	_bi, x0, x1, y0, y1 = _blk_box(i, d, n, w)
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
	_cl = -1
	while num_items(I_CAR) < v0 and num_items(I_PWR) >= LP_PW:
		if num_items(I_WOOD) < FL4 * 20 or num_items(I_HAY) < FL5 * 20:
			if num_items(I_CAR) < _cl:
				return (0, True)
			_nh = num_items(I_HAY) < FL5 * 20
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
				if num_items(I_WAT) and get_water() < 0.25:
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
				pk_mb_comp(_cp, n)
				go_n(rx, ry, n)
			while not can_harvest():
				if not get_entity_type() or num_items(I_CAR) >= v0 or num_items(I_CAR) < _cl:
					break
			if can_harvest():
				harvest()
			continue
		todo = []
		for rx, ry in cells:
			_cn = num_items(I_CAR)
			if _cn >= v0 or _cn < _cl:
				return (0, True)
			if CAR_STOP and _cn - 48 > _cl:
				_cl = _cn - 48
			go_n(rx, ry, n)
			e = get_entity_type()
			if e == E_CAR:
				todo.append((0.0, rx, ry, get_companion()))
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
					wv += 0.25
					if wv > 1.0:
						wv = 1.0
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
					todo.append((get_time() + 6.0 / (1.0 + 4.0 * wv), rx, ry, comp))
			else:
				break
		for _si in range(1, len(todo)):
			_cur = todo[_si]
			_sj = _si - 1
			while _sj >= 0 and todo[_sj][0] > _cur[0]:
				todo[_sj + 1] = todo[_sj]
				_sj -= 1
			todo[_sj + 1] = _cur
		for _tr, rx, ry, comp in todo:
			_cn = num_items(I_CAR)
			if _cn >= v0 or _cn < _cl:
				return (0, True)
			if CAR_STOP and _cn - 48 > _cl:
				_cl = _cn - 48
			if comp:
				pk_mb_comp(comp, n)
			go_n(rx, ry, n)
			if get_entity_type() == E_CAR:
				while not can_harvest():
					if num_items(I_CAR) >= v0 or num_items(I_CAR) < _cl:
						return (0, True)
				harvest()
				if CAR_STOP and n == 12 and num_items(I_CAR) >= 16:
					plant(E_PK)
				if num_items(I_CAR) >= v0:
					return (0, True)
	return (0, True)

YLD = {}

P_PLAN = None



MJ_CA = False

MJ_CC = 0

MJ_CS = None

def e_mj_c(_mv):
	if can_harvest():
		harvest()
		plant(E_CAR)
	else:
		_e = get_entity_type()
		if _e != E_CAR:
			if not _e or _e == E_GRASS:
				if _e:
					harvest()
				plant(E_CAR)
	move(_mv)

def e_mj_till(_ci):
	global MJ_CA
	global MJ_CC
	if not MJ_CS[_ci]:
		if get_ground_type() != G_SOIL:
			till()
		MJ_CS[_ci] = True
		MJ_CC += 1
		if MJ_CC >= 12:
			MJ_CA = True

def e_mj_c_pl(_ci, _hw_ok):
	if MJ_CA:
		if _hw_ok:
			plant(E_CAR)
		elif num_items(I_HAY) >= FL5:
			if num_items(I_WOOD) >= FL4:
				plant(E_CAR)
	elif _hw_ok:
		e_mj_till(_ci)
		plant(E_CAR)
	elif num_items(I_HAY) >= FL5:
		if num_items(I_WOOD) >= FL4:
			e_mj_till(_ci)
			plant(E_CAR)

def e_mj_c_unr(_ci, _hw_ok):
	_e = get_entity_type()
	if _e != E_CAR:
		if not _e or _e == E_GRASS:
			_gc = _hw_ok
			if not _gc:
				if num_items(I_HAY) >= FL5:
					if num_items(I_WOOD) >= FL4:
						_gc = True
			if _gc:
				if _e:
					harvest()
				if not MJ_CA:
					e_mj_till(_ci)
				plant(E_CAR)

def e_mj_t(_mv):
	if can_harvest():
		harvest()
		plant(E_TREE)
		if get_water() < WT_LO:
			use_item(I_WAT)
	else:
		_e = get_entity_type()
		if _e != E_TREE:
			if not _e or _e == E_GRASS:
				if _e:
					harvest()
				if plant(E_TREE):
					if get_water() < WT_LO:
						use_item(I_WAT)
	move(_mv)

def e_mj_t_f1():
	if can_harvest():
		harvest()
		if unlock(Unlocks.Fertilizer):
			return True
		plant(E_TREE)
		if get_water() < WT_LO:
			use_item(I_WAT)
	else:
		_e = get_entity_type()
		if _e != E_TREE:
			if not _e or _e == E_GRASS:
				if _e:
					harvest()
				if plant(E_TREE):
					if get_water() < WT_LO:
						use_item(I_WAT)
	return False

def e_mj_g(_mv):
	if can_harvest():
		harvest()
	move(_mv)

def e_mj_f0():
	e_mj_t(North)
	e_mj_c(North)
	e_mj_t(North)
	e_mj_c(East)
	e_mj_t(South)
	e_mj_c(South)
	e_mj_c(South)
	e_mj_c(East)
	e_mj_c(North)
	e_mj_c(North)
	e_mj_t(North)
	e_mj_c(East)

def e_mj_f1():
	e_mj_c(South)
	e_mj_c(South)
	e_mj_t(South)
	e_mj_c(East)
	e_mj_g(North)
	e_mj_g(North)
	e_mj_g(North)
	e_mj_c(East)
	e_mj_t(South)
	e_mj_g(South)
	e_mj_g(South)
	e_mj_g(East)

def mixed_job(i, d, need, flags):
	global PEND_W
	global PEND_C
	global NEED
	global POLY
	NEED = need
	POLY = num_unlocked(U_POLY) > 0
	n = get_world_size()
	w = n
	PEND_W = 0
	PEND_C = 0
	lp = len(NEED) > 2
	goal = NEED[0]
	if lp:
		goal = NEED[2]
	need_vars()
	if POLY:
		if d >= 16:
			return mixed_blk(i, d, n, w, lp, goal)
		if d == 4:
			if n == 8:
				if lp:
					if len(goal) == 1:
						if I_CAR in goal:
							return mixed_blk(i, d, n, w, lp, goal)
	if POLY or d > 1:
		cl = my_cols(i, d)
		m = len(cl)
		if d < 2:
			lp = False
		set_yld()
		k = 0
		if lp:
			if len(flags) > 2:
				_f2 = flags[2]
				if _f2:
					if len(_f2) == d:
						if _f2[i][1] == POLY:
							k = _f2[i][0]
		pi = -1
		if lp:
			if len(flags) > 3:
				pi = flags[3]
		return mixed_ham(cl, m, n, k, lp, goal, POLY, pi, i, d)
	if n == 6:
		if w == 6:
			if NV6 == 500:
				global MJ_CA
				global MJ_CC
				global MJ_CS
				move(East)
				go_n(0, 0, 6)
				_wk = ((0, 1, North, E_TREE, 0, 1), (1, 0, North, E_BUSH, 0, 2), (0, 1, North, E_TREE, 0, 3), (1, 0, East, E_BUSH, 1, 4), (0, 1, South, E_TREE, 0, 5), (1, 0, South, E_BUSH, 2, 6), (1, 0, South, E_TREE, 3, 7), (1, 0, East, E_BUSH, 4, 8), (1, 0, North, E_TREE, 5, 9), (1, 0, North, E_BUSH, 6, 10), (0, 1, North, E_TREE, 0, 11), (1, 0, East, E_BUSH, 7, 12), (1, 0, South, E_TREE, 8, 13), (1, 0, South, E_BUSH, 9, 14), (0, 1, South, E_TREE, 0, 15), (1, 0, East, E_BUSH, 10, 16), (0, 0, North, E_TREE, 0, 17), (0, 0, North, E_BUSH, 0, 18), (0, 0, North, E_TREE, 0, 19), (1, 0, East, E_BUSH, 11, 20), (0, 1, South, E_TREE, 0, 21), (0, 0, South, E_BUSH, 0, 22), (0, 0, South, E_TREE, 0, 23), (0, 0, East, E_BUSH, 0, 24))
				MJ_CS = [False, False, False, False, False, False, False, False, False, False, False, False]
				MJ_CC = 0
				MJ_CA = False
				_s4d = False
				_f1d = False
				_rem = _wk
				_fl5_12 = FL5 * 12
				_fl4_12 = FL4 * 12
				_wk2 = _wk[12:]
				while not _s4d:
					_hw_ok = False
					if num_items(I_HAY) >= _fl5_12:
						if num_items(I_WOOD) >= _fl4_12:
							_hw_ok = True
					_ic = num_items(I_CAR)
					_swk = _wk
					if MJ_CA:
						if _hw_ok:
							if _ic < 340:
								e_mj_f0()
								if num_items(I_CAR) < 420:
									e_mj_f1()
									continue
								_swk = _wk2
								_ic = 420
					if _ic < 260:
						for _is_c, _is_t, _mv, _pl, _ci, _nx in _swk:
							if _is_c:
								if can_harvest():
									harvest()
									e_mj_c_pl(_ci, _hw_ok)
								else:
									e_mj_c_unr(_ci, _hw_ok)
								move(_mv)
							elif _is_t:
								e_mj_t(_mv)
							else:
								e_mj_g(_mv)
					else:
						_fp = MJ_CA and _hw_ok
						for _is_c, _is_t, _mv, _pl, _ci, _nx in _swk:
							if _is_c:
								if can_harvest():
									harvest()
									if unlock(Unlocks.Speed):
										_s4d = True
										if unlock(Unlocks.Fertilizer):
											_f1d = True
											break
										move(_mv)
										_rem = _wk[_nx:]
										break
									if _fp:
										plant(E_CAR)
									else:
										e_mj_c_pl(_ci, _hw_ok)
								else:
									e_mj_c_unr(_ci, _hw_ok)
								move(_mv)
							elif _is_t:
								e_mj_t(_mv)
							else:
								e_mj_g(_mv)
				while not _f1d:
					for _is_c, _is_t, _mv, _pl, _ci, _nx in _rem:
						if _is_c:
							if can_harvest():
								harvest()
								plant(_pl)
						elif _is_t:
							if e_mj_t_f1():
								_f1d = True
								break
						else:
							if can_harvest():
								harvest()
						move(_mv)
					_rem = _wk
				go_n(1, 1, 6)
				for _cc, _ms in ((E_TREE, (East, South)), (E_TREE, _E2), (E_TREE, (East, North)), (E_TREE, _N1), (E_BUSH, _W1), (E_TREE, _N2), (E_TREE, (East, North)), (E_TREE, _W2), (E_TREE, _W1), (E_BUSH, _W1), (E_TREE, (West, South)), (E_TREE, _E1), (E_BUSH, _E1), (E_TREE, _E1), (E_BUSH, _S1), (E_TREE, _W1)):
					_e = get_entity_type()
					if _e != _cc:
						if _e:
							harvest()
						plant(_cc)
					for _d in _ms:
						move(_d)
				_m22 = (West, South, East, North)
				for _d22 in _m22:
					_e = get_entity_type()
					if _e:
						if _e != E_GRASS:
							harvest()
					if get_ground_type() == G_SOIL:
						till()
					move(_d22)
				while True:
					_rem_h = 1200 - num_items(I_HAY)
					if _rem_h <= 0:
						break
					_laps = (_rem_h - 1) // 80
					if _laps:
						for _ in range(_laps):
							if can_harvest():
								harvest()
							move(West)
							if can_harvest():
								harvest()
							move(South)
							if can_harvest():
								harvest()
							move(East)
							if can_harvest():
								harvest()
							move(North)
					else:
						for _d22 in _m22:
							if can_harvest():
								harvest()
								if num_items(I_HAY) >= 1200:
									break
							move(_d22)
				buy(U_TREES)
				if (get_pos_x() + get_pos_y()) % 2 == 0:
					if get_entity_type() != E_TREE:
						move(North)
				return 0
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
	x = get_pos_x()
	y = get_pos_y()
	if not small:
		move(East)
		x = (x + 1) % w
	if (n == 4 or n == 6):
		if w == n:
			par0 = (x + y) % 2 == 0
			pi1 = -1
			if len(flags) > 3:
				pi1 = flags[3]
			is4 = n == 4
			col_it = CI_6
			if is4:
				col_it = CI_4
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
									if unlock(u0):
										pi1 += 1
										continue
									break
								if pi1 >= len(P_PLAN) or get_world_size() != n:
									return 0
								if num_unlocked(U_SUN) > 0:
									if num_items(I_PWR) < PM_LO:
										return 0
								it0 = lacking(P_PLAN[pi1][0])
								if it0 != I_HAY:
									if it0 != I_WOOD:
										if it0 != I_CAR:
											return 0
								NEED = set_need(P_PLAN, pi1)
								goal = NEED[2]
								need_vars()
								lt = LVL_M[num_unlocked(U_TREES)]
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
						ce, co = choose3()
						if ce == co:
							if plant_on:
								if ce == E_GRASS:
									if FL2:
										ce = E_TREE
									else:
										co = E_BUSH
								else:
									co = E_GRASS
						if par0:
							f_col = (COL_J[ce], COL_J[co])
						else:
							f_col = (COL_J[co], COL_J[ce])
					col_ab(f_col[0], f_col[1], n)

MH_R9 = (1, 1, 1, 1, 1, 1, 1, 1, 1, 0)
MH_R10 = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
MH_B8C = {}
MH_S12C = {}
MH_GC = {}
MH_Z17 = None
MH_N17 = None
MH_F17 = None
MH_Z37 = None
MH_N37 = None
MH_R8_0 = None
MH_R8_1 = None
MH_R12_0 = None
MH_R12_1 = None

def mh_init_8(di):
	global MH_N17
	global MH_Z17
	global MH_F17
	global MH_R8_0
	global MH_R8_1
	if not MH_R8_0:
		_ab = ((0, 0), (0, 1))
		_ba = ((0, 1), (0, 0))
		MH_R8_0 = _ab + _ab + _ab + _ab
		MH_R8_1 = _ba + _ba + _ba + _ba
		_n4 = (None, None, None, None)
		MH_N17 = (True,) + _n4 + _n4 + _n4 + _n4
		_z4 = (0, 0, 0, 0)
		MH_Z17 = (0,) + _z4 + _z4 + _z4 + _z4
		_f4 = (False, False, False, False)
		MH_F17 = (False,) + _f4 + _f4 + _f4 + _f4
	bx0 = (di % 2) * 4
	by0 = (di // 2) * 4
	loc = [MH_R8_0, MH_R8_1, MH_R8_0, MH_R8_1, MH_R8_0, MH_R8_1, MH_R8_0, MH_R8_1]
	loc_o = list(loc)
	for _r in (0, 2):
		loc[by0 + _r] = list(MH_R8_0)
		loc[by0 + _r + 1] = list(MH_R8_1)
		loc_o[by0 + _r] = list(MH_R8_0)
		loc_o[by0 + _r + 1] = list(MH_R8_1)
	s0 = []
	s1 = []
	_li = 1
	for _dst, _pts in (
		(s0, ((0, 0, North, 0), (0, 1, North, 1), (0, 2, North, 0), (0, 3, East, 1), (1, 3, East, 0), (2, 3, East, 1), (3, 3, South, 0), (3, 2, West, 1))),
		(s1, ((2, 2, West, 0), (1, 2, South, 1), (1, 1, East, 0), (2, 1, East, 1), (3, 1, South, 0), (3, 0, West, 1), (2, 0, West, 0), (1, 0, West, 1))),
	):
		for _ox, _oy, _mv, _pr in _pts:
			_gx = bx0 + _ox
			_gy = by0 + _oy
			_t = (_li, _pr)
			loc[_gy][_gx] = _t
			if _pr:
				loc_o[_gy][_gx] = _t
			_dst.append((_li, _gx, _gy, _mv, _pr))
			_li += 1
	MH_B8C[di] = ((s0, s1), ((bx0, by0), (bx0 + 2, by0 + 2)), loc, loc_o, bx0, by0)

def mh_init_12(c0):
	global MH_N37
	global MH_Z37
	global MH_R12_0
	global MH_R12_1
	if not MH_R12_0:
		_ab = ((0, 0), (0, 1))
		_ba = ((0, 1), (0, 0))
		_ab4 = _ab + _ab
		_ba4 = _ba + _ba
		MH_R12_0 = _ab4 + _ab4 + _ab4
		MH_R12_1 = _ba4 + _ba4 + _ba4
		_n4 = (None, None, None, None)
		_n16 = _n4 + _n4 + _n4 + _n4
		MH_N37 = (True,) + _n16 + _n16 + _n4
		_z4 = (0, 0, 0, 0)
		_z16 = _z4 + _z4 + _z4 + _z4
		MH_Z37 = (0,) + _z16 + _z16 + _z4
	c1 = c0 + 1
	c2 = c0 + 2
	p0 = c0 % 2
	p1 = 1 - p0
	loc = [MH_R12_0, MH_R12_1, MH_R12_0, MH_R12_1, MH_R12_0, MH_R12_1, MH_R12_0, MH_R12_1, MH_R12_0, MH_R12_1, MH_R12_0, MH_R12_1]
	col0 = list(loc[c0])
	col1 = list(loc[c1])
	col2 = list(loc[c2])
	loc[c0] = col0
	loc[c1] = col1
	loc[c2] = col2
	_li = 1
	s0 = []
	for _y in range(11):
		_pr = (_y + p0) % 2
		col0[_y] = (_li, _pr)
		s0.append((_li, North, _pr))
		_li += 1
	col0[11] = (_li, p1)
	s0.append((_li, East, p1))
	_li += 1
	s12 = ([], [])
	for _si, _rs in ((0, (11, 9, 7)), (1, (5, 3, 1))):
		_sd = s12[_si]
		for _r in _rs:
			col1[_r] = (_li, p0)
			_sd.append((_li, East, p0))
			_li += 1
			col2[_r] = (_li, p1)
			_sd.append((_li, South, p1))
			_li += 1
			_r1 = _r - 1
			col2[_r1] = (_li, p0)
			_sd.append((_li, West, p0))
			_li += 1
			col1[_r1] = (_li, p1)
			_sd.append((_li, South, p1))
			_li += 1
	s12[1][11] = (36, West, p1)
	MH_S12C[c0] = ((s0, s12[0], s12[1]), ((c0, 0), (c1, 11), (c1, 5)), loc)

MH_R2 = (1, 0)
def mh_wat(cap):
	wt2 = get_water()
	if wt2 < cap:
		_iw = num_items(I_WAT)
		if _iw:
			if _iw >= 4:
				use_item(I_WAT)
			elif wt2 < WT_LO:
				use_item(I_WAT)

def mh_pt(y_tree):
	global PEND_W
	if plant(E_TREE):
		PEND_W += y_tree
		mh_wat(0.3)
		return True
	return False

def mh_pc(y_car, _wc_c):
	global PEND_C
	if get_ground_type() != G_SOIL:
		till()
	if plant(E_CAR):
		PEND_C += y_car
		mh_wat(_wc_c)
		return True
	return False

def mh_s2_tc(seg, _s2_t, m, chk1, g0, v0, y_tree, y_car, _wc_c):
	global PEND_W
	global PEND_C
	if _s2_t > m:
		if chk1:
			for m0, m1 in seg:
				if can_harvest():
					harvest()
					plant(E_TREE)
					PEND_W += y_tree
					mh_wat(0.3)
				move(m0)
				if can_harvest():
					harvest()
					if num_items(g0) >= v0:
						return 0
					if plant(E_CAR):
						PEND_C += y_car
						mh_wat(_wc_c)
					else:
						_s2_t = 1
				move(m1)
		else:
			for m0, m1 in seg:
				if can_harvest():
					harvest()
					plant(E_TREE)
					PEND_W += y_tree
					wt2 = get_water()
					if wt2 < 0.3:
						_iw = num_items(I_WAT)
						if _iw:
							if _iw >= 4:
								use_item(I_WAT)
							elif wt2 < WT_LO:
								use_item(I_WAT)
				move(m0)
				if can_harvest():
					harvest()
					if plant(E_CAR):
						PEND_C += y_car
						wt2 = get_water()
						if wt2 < _wc_c:
							_iw = num_items(I_WAT)
							if _iw:
								if _iw >= 4:
									use_item(I_WAT)
								elif wt2 < WT_LO:
									use_item(I_WAT)
					else:
						_s2_t = 1
				move(m1)
		return _s2_t
	_seg_ok = True
	for m0, m1 in seg:
		if can_harvest():
			harvest()
			if not mh_pt(y_tree):
				_seg_ok = False
		else:
			e = get_entity_type()
			if e != E_TREE:
				if not e or e == E_GRASS:
					if not mh_pt(y_tree):
						_seg_ok = False
				else:
					_seg_ok = False
		move(m0)
		if can_harvest():
			harvest()
			if chk1:
				if num_items(g0) >= v0:
					return 0
			if not mh_pc(y_car, _wc_c):
				_seg_ok = False
		else:
			e = get_entity_type()
			if e != E_CAR:
				if not e or e == E_GRASS:
					if not mh_pc(y_car, _wc_c):
						_seg_ok = False
				else:
					_seg_ok = False
		move(m1)
	if _seg_ok:
		return _s2_t + 1
	return 1

def mh_upd(lp, gn, _has_pi, g0, pf_v, n, fm, wc_off, _is12_4, u0, u0_lvl, has_s2):
	hy_chk = POLY and NV2 >= 100000 and NV6 == 0
	chk1 = lp and gn == 1 and not _has_pi
	chk1_c = chk1 and g0 == I_CAR
	_wc_c = 0.25
	if g0 == I_WOOD:
		_wc_c = 0.15
	_pk8_ok = pf_v > 100 and n == 8 and num_unlocked(U_PK) == 2
	pf_v_100 = pf_v - 100
	_need_h = HAS_H or HAS_C or hy_chk
	_tw_iw = 10
	if num_unlocked(Unlocks.Watering) < 6:
		_tw_iw = 2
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
	h_lim = NV0
	if H_CUT and H_CUT < h_lim:
		h_lim = H_CUT
	w_cut_lim = 999999999
	if fm and W_CUT:
		w_cut_lim = W_CUT + wc_off
	_pk12_a = _is12_4 and pf_v >= 1000
	_pk12_b = _is12_4 and u0 == U_PK and u0_lvl == 5
	_pk12_any = _pk12_a or _pk12_b
	pf_v_m = pf_v - 1500
	_nv6_pos = NV6 > 0
	_f_tc = has_s2 and (not chk1_c) and (not NV0) and (not NV6) and NV2 > 0 and NV7 > 0 and (NV3 == 0 or NV3 >= NV2)
	_h_min = FL5
	if NV1 > _h_min:
		_h_min = NV1
	return (hy_chk, chk1, chk1_c, _wc_c, _pk8_ok, pf_v_100, _need_h, _tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, _pk12_a, _pk12_any, pf_v_m, _nv6_pos, _f_tc, _h_min)

def mixed_ham(cl, m, n, k, lp, goal, fm, pi, di=0, dd=1):
	global PEND_W
	global PEND_C
	use_blk = fm and dd == 4 and n == 8
	segs2 = None
	segs2_f = None
	if use_blk:
		if di not in MH_B8C:
			mh_init_8(di)
		segs, starts, loc, loc_o, bx0, by0 = MH_B8C[di]
		m = 2
		if k >= 2:
			k = 0
	elif not fm and m == 3 and n == 6:
		c0 = cl[0]
		if not c0 % 2:
			segs2 = (
				((North, North), (North, North), (North, East)),
				((East, South), (West, South), (East, South)),
				((West, South), (East, South), (West, West)),
			)
			starts = ((c0, 0), (c0 + 1, 5), (c0 + 2, 2))
		else:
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
		if c0 not in MH_S12C:
			mh_init_12(c0)
		segs, starts, loc = MH_S12C[c0]
	else:
		c0 = cl[0]
		_gk = (n, c0, m, fm)
		if _gk in MH_GC:
			segs, starts, loc = MH_GC[_gk]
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
					seg.append((qx + qy * n + 1, mv, (qx + qy) % 2))
				segs.append(seg)
			loc = None
			if fm:
				loc = []
				for _x in range(n):
					_col = []
					for _y in range(n):
						if c0 <= _x < c0 + m:
							_col.append((_x + _y * n + 1, (_x + _y) % 2))
						else:
							_col.append((0, (_x + _y) % 2))
					loc.append(_col)
			MH_GC[_gk] = (segs, starts, loc)
	wc_off = 0
	if fm:
		m4 = m == 4 or use_blk
		if use_blk:
			wt = list(MH_N17)
			req = list(MH_Z17)
			reqc = list(MH_N17)
			det = list(MH_F17)
		elif m == 3 and n == 12:
			wc_off = (1 - di) * 6000
			wt = list(MH_N37)
			req = list(MH_Z37)
			reqc = list(MH_N37)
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
	y_car = YLD[E_CAR]
	y_tree = YLD[E_TREE]
	y_bush = YLD[E_BUSH]
	u0 = None
	u0_lvl = 0
	gn = 0
	g0 = None
	v0 = 0
	g1 = None
	v1 = 0
	pf_v = 0
	len_pp = len(P_PLAN)
	if pi >= 0:
		while pi < len_pp and num_unlocked(P_PLAN[pi][0]) >= P_PLAN[pi][1]:
			pi += 1
		if pi < len_pp:
			u0, u0_lvl = P_PLAN[pi]
			uc = get_cost(u0)
			for it in uc:
				if not gn:
					g0 = it
					v0 = uc[it]
				elif gn == 1:
					g1 = it
					v1 = uc[it]
				gn += 1
	else:
		for it in goal:
			if not gn:
				g0 = it
				v0 = goal[it]
			elif gn == 1:
				g1 = it
				v1 = goal[it]
			gn += 1
		if gn == 1 and g0 == I_CAR and lp:
			pf_v = v0
	_has_pi = lp and pi >= 0
	if n == 8 and dd == 2 and not fm and u0 == U_TREES:
		c0 = cl[0]
		_x = get_pos_x()
		_y0 = 3
		if not c0:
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
		if not c0:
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
	go_n(starts[k][0], starts[k][1], n)
	gx = GO_X[n]
	gy = GO_Y[n]
	has_s2 = segs2 != None
	_s2_t = 1
	_s2_cg = 0
	_pk_c = 1
	_pk_lap = 0
	_s5 = n == 6 and num_unlocked(Unlocks.Speed) == 4
	_is12_4 = n == 12 and dd == 4
	_ks_src = segs2
	if not _ks_src:
		_ks_src = segs
	_ks_full = []
	for _qi in range(m):
		_ks_full.append((_qi, (_qi + 1) % m, _ks_src[_qi]))
	_ks = _ks_full
	if k:
		_ks = _ks_full[k:]
	hy_chk, chk1, chk1_c, _wc_c, _pk8_ok, pf_v_100, _need_h, _tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, _pk12_a, _pk12_any, pf_v_m, _nv6_pos, _f_tc, _h_min = mh_upd(lp, gn, _has_pi, g0, pf_v, n, fm, wc_off, _is12_4, u0, u0_lvl, has_s2)
	while True:
		_did_b = False
		for k, nk, _seg_k in _ks:
			if fm:
				ce = E_GRASS
				co = E_GRASS
				hay = 0
				if _need_h:
					hay = num_items(I_HAY)
				wood = num_items(I_WOOD)
				sd = 0
				if _nv6_pos:
					chv = num_items(I_CAR) + PEND_C
					if NV6 > chv:
						sd = (NV6 - chv) // 16
				bs = 0
				if sd:
					c0 = NV0
					l0 = NV1
					if H_CUT:
						if hay >= H_CUT:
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
					if W_CUT:
						if wood >= W_CUT:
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
					if hay < h_lim:
						bs = 12 - hay * i01
					elif hay < NV1:
						bs = 1 - hay * i1
					so = bs
					hv = wood + PEND_W
					if hv < NV2:
						if wood < w_cut_lim:
							s = 12 - hv * i23
						elif hv < NV3:
							s = 1 - hv * i3
						else:
							s = 0
						if s > bs:
							bs = s
							ce = E_TREE
					elif hv < NV3:
						s = 1 - hv * i3
						if s > bs:
							bs = s
							ce = E_TREE
				if HAS_C:
					if wood >= FL4:
						if hay >= FL5:
							if NV6:
								if NV6 > chv:
									s = 12 - chv * i67
								elif NV7 > chv:
									s = 1 - chv * i7
								else:
									s = 0
							else:
								chv = num_items(I_CAR) + PEND_C
								if NV7 > chv:
									s = 1 - chv * i7
								else:
									s = 0
							if s > bs:
								ce = E_CAR
							if s > so:
								co = E_CAR
				if hy_chk:
					if hay < 3000:
						co = E_GRASS
				cs = (ce, co)
				co_g = co == E_GRASS
				ce_t = ce == E_TREE
				if _nv6_pos:
					cw_ok = True
				else:
					cw_ok = not ce_t
				if use_blk:
					gr_q = False
					if HAS_H:
						gr_q = ce == E_GRASS
					if gr_q:
						if u0 == U_TREES:
							_m4 = ((East, East), (North, North), (West, West), (South, South))
							go_n(bx0 + 1, by0, 8)
							for _d0, _d1 in _m4:
								e = get_entity_type()
								if e:
									if e != E_GRASS:
										harvest()
								if get_ground_type() == G_SOIL:
									till()
								for _rr in MH_R10:
									_cmp = get_companion()
									if not _cmp:
										break
									_cc, (_cx, _cy) = _cmp
									if _cc == E_TREE:
										if not (_cx + _cy) % 2:
											break
									plant(E_GRASS)
								move(_d0)
								move(_d1)
							v0_2k = v0 + 2000
							while num_items(I_HAY) < v0_2k and num_unlocked(U_TREES) < 5:
								for _d0, _d1 in _m4:
									while not can_harvest():
										if num_items(I_HAY) >= v0_2k or num_unlocked(U_TREES) >= 5:
											break
									if num_items(I_HAY) >= v0_2k or num_unlocked(U_TREES) >= 5:
										break
									harvest()
									if num_items(I_HAY) >= v0:
										if buy(U_TREES):
											break
									if num_items(I_HAY) >= v0_2k:
										break
									for _rr in MH_R10:
										_cmp = get_companion()
										if not _cmp:
											break
										_cc, (_cx, _cy) = _cmp
										if _cc == E_TREE:
											if not (_cx + _cy) % 2:
												break
										plant(E_GRASS)
									move(_d0)
									move(_d1)
							for _seg_s in segs:
								for _si, _sx, _sy, _smv, _spr in _seg_s:
									if not _spr:
										_rs = req[_si]
										if _rs:
											if reqc[_si] != E_GRASS:
												if _rs == 6 or _rs == 8 or _rs == 10 or _rs == 14 or _rs == 16:
													det[_si] = True
													req[_si] = 0
									else:
										wt[_si] = None
							go_n(starts[k][0], starts[k][1], 8)
							nk = k
							_did_b = True
					if not _did_b:
						if ce == E_CAR:
							car_q_all = True
						else:
							car_q_all = co == E_CAR
						for idx, ix, iy, mv, pr in _seg_k:
							wc = wt[idx]
							if can_harvest():
								if det[idx]:
									det[idx] = False
									_cmp = get_companion()
									if _cmp:
										cc, (cx, cy) = _cmp
										_dx = cx - ix
										_dy = cy - iy
										if _dx:
											for _d in gx[_dx]:
												move(_d)
										if _dy:
											for _d in gy[_dy]:
												move(_d)
										e2 = get_entity_type()
										if e2 != cc:
											_ok_d = True
											if cc == E_TREE:
												if (cx + cy) % 2:
													_ok_d = False
											if _ok_d:
												if e2:
													if e2 != E_GRASS:
														harvest()
												if cc == E_GRASS:
													if get_ground_type() == G_SOIL:
														plant(E_GRASS)
												elif cc == E_CAR:
													if num_items(I_WOOD) >= FL4:
														if num_items(I_HAY) >= FL5:
															if get_ground_type() != G_SOIL:
																till()
															plant(E_CAR)
												else:
													plant(cc)
										if _dx:
											for _d in gx[-_dx]:
												move(_d)
										if _dy:
											for _d in gy[-_dy]:
												move(_d)
								harvest()
								if pf_v:
									if num_items(I_CAR) >= pf_v:
										return (k, POLY)
							else:
								e = get_entity_type()
								if e:
									if e != E_GRASS:
										_kp = False
										if not wc:
											_kp = True
										elif wc == e:
											wt[idx] = None
											_kp = True
										elif e == ce:
											_kp = True
										if _kp:
											rc = req[idx]
											if not wt[rc]:
												wt[rc] = reqc[idx]
											move(mv)
											continue
									harvest()
									if pf_v:
										if num_items(I_CAR) >= pf_v:
											return (k, POLY)
								if det[idx]:
									det[idx] = False
							if wc:
								wt[idx] = None
								c = wc
							else:
								c = cs[pr]
							if c == E_GRASS:
								if get_ground_type() == G_SOIL:
									if co_g:
										till()
									else:
										plant(E_GRASS)
								if gr_q:
									for _rr in MH_R9:
										_cmp = get_companion()
										if not _cmp:
											req[idx] = 0
											break
										cc, (cx, cy) = _cmp
										li, pc = loc[cy][cx]
										if li:
											wci = wt[li]
											if not wci or wci == cc:
												if not pc or cc != E_TREE:
													wt[li] = cc
													req[idx] = li
													reqc[idx] = cc
													break
										elif cc == cs[pc]:
											req[idx] = 0
											break
										if not _rr:
											req[idx] = 0
											break
										plant(E_GRASS)
								else:
									req[idx] = 0
							elif c == E_CAR:
								if get_ground_type() != G_SOIL:
									till()
								if plant(E_CAR):
									PEND_C += y_car
									_mc = False
									_do_c = car_q_all
									if not _do_c:
										if not wc:
											_do_c = True
									if _do_c:
										for _rr in MH_R2:
											_cmp = get_companion()
											if not _cmp:
												req[idx] = 0
												break
											cc, (cx, cy) = _cmp
											li, pc = loc[cy][cx]
											if li:
												if not (pc and cc == E_TREE):
													wci = wt[li]
													if not wci or wci == cc:
														wt[li] = cc
														req[idx] = li
														reqc[idx] = cc
														_mc = True
														break
											if pc:
												if cc != E_TREE:
													req[idx] = 0
													det[idx] = True
													_mc = True
													break
											elif not ce_t:
												req[idx] = 0
												det[idx] = True
												_mc = True
												break
											if cc == cs[pc]:
												req[idx] = 0
												_mc = True
												break
											if not _rr:
												req[idx] = 0
												break
											if num_items(I_WOOD) < FL4_15:
												req[idx] = 0
												break
											if num_items(I_HAY) < FL5_15:
												req[idx] = 0
												break
											harvest()
											if not plant(E_CAR):
												req[idx] = 0
												break
									else:
										req[idx] = 0
									if _mc:
										if cw_ok:
											if car_q_all:
												wv = get_water()
												if wv < 0.5:
													_iw = num_items(I_WAT)
													if _iw:
														if _iw >= 10:
															use_item(I_WAT)
														elif wv < WM_LO:
															use_item(I_WAT)
								else:
									req[idx] = 0
							elif c == E_TREE:
								if plant(E_TREE):
									PEND_W += y_tree
									if ce_t:
										wv = get_water()
										if wv < 0.35:
											_iw = num_items(I_WAT)
											if _iw:
												if _iw >= _tw_iw:
													use_item(I_WAT)
												elif wv < WM_LO:
													use_item(I_WAT)
									for _rr in MH_R9:
										_cmp = get_companion()
										if not _cmp:
											req[idx] = 0
											break
										cc, (cx, cy) = _cmp
										li, pc = loc_o[cy][cx]
										if li:
											wci = wt[li]
											if not wci:
												wt[li] = cc
												req[idx] = li
												reqc[idx] = cc
												break
											if wci == cc:
												req[idx] = li
												reqc[idx] = cc
												break
										elif pc:
											if cc == co:
												req[idx] = 0
												if not HAS_H:
													det[idx] = True
												break
										elif cc == ce:
											req[idx] = 0
											break
										if not _rr:
											req[idx] = 0
											if not li and pc:
												det[idx] = True
											break
										harvest()
										plant(E_TREE)
								else:
									req[idx] = 0
							else:
								req[idx] = 0
								if plant(c):
									PEND_W += y_bush
							move(mv)
				else:
					_do_pk12 = False
					if _pk12_any:
						if _pk_c:
							if _pk12_a:
								_do_pk12 = True
							elif num_items(I_CAR) >= 59000:
								_do_pk12 = True
					if _do_pk12:
						if not k:
							_pk_lap = 0
						for idx, mv, pr in _seg_k:
							wc = wt[idx]
							e = get_entity_type()
							if e == E_PK:
								move(mv)
								continue
							if e == E_CAR:
								_pk_lap += 1
								if not can_harvest():
									move(mv)
									continue
								harvest()
								if plant(E_PK):
									if get_water() < PK_WLO:
										if num_items(I_WAT):
											use_item(I_WAT)
								if pf_v:
									if num_items(I_CAR) >= pf_v:
										return (k, POLY)
								move(mv)
								continue
							if e != E_DP:
								if wc:
									if not pf_v or num_items(I_CAR) < pf_v_m:
										if e != wc:
											if e:
												if e != E_GRASS:
													harvest()
											if wc == E_GRASS:
												if get_ground_type() == G_SOIL:
													plant(E_GRASS)
											else:
												if wc == E_CAR:
													if get_ground_type() != G_SOIL:
														till()
												plant(wc)
										wt[idx] = None
										move(mv)
										continue
								if e:
									if e != E_GRASS:
										harvest()
								if get_ground_type() != G_SOIL:
									till()
							if plant(E_PK):
								if get_water() < PK_WLO:
									if num_items(I_WAT):
										use_item(I_WAT)
							move(mv)
						if not _pk_lap:
							if not nk:
								_pk_c = 0
					else:
						if not nk:
							_pk_c = 1
						_cc_f = False
						if not m4:
							if ce == E_CAR:
								if co == E_CAR:
									_cc_f = True
						if _cc_f:
							for idx, mv, pr in _seg_k:
								wc = wt[idx]
								if can_harvest():
									harvest()
									if pf_v:
										if num_items(I_CAR) >= pf_v:
											return (k, POLY)
								else:
									e = get_entity_type()
									if e:
										if e != E_GRASS:
											if not wc:
												rc = req[idx]
												if not wt[rc]:
													wt[rc] = reqc[idx]
												move(mv)
												continue
											if wc == e:
												wt[idx] = None
												rc = req[idx]
												if not wt[rc]:
													wt[rc] = reqc[idx]
												move(mv)
												continue
										harvest()
										if pf_v:
											if num_items(I_CAR) >= pf_v:
												return (k, POLY)
								if wc:
									wt[idx] = None
									if wc == E_GRASS:
										if get_ground_type() == G_SOIL:
											plant(E_GRASS)
										move(mv)
										continue
									if wc == E_TREE:
										req[idx] = 0
										if plant(E_TREE):
											PEND_W += y_tree
										move(mv)
										continue
									if wc != E_CAR:
										req[idx] = 0
										if plant(wc):
											PEND_W += y_bush
										move(mv)
										continue
								if get_ground_type() != G_SOIL:
									till()
								if plant(E_CAR):
									PEND_C += y_car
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
										if get_water() < WM_LO:
											if num_items(I_WAT):
												use_item(I_WAT)
									else:
										req[idx] = 0
								else:
									req[idx] = 0
								move(mv)
						else:
							tr_q = ce_t or m4
							for idx, mv, pr in _seg_k:
								wc = wt[idx]
								if can_harvest():
									harvest()
									if pf_v:
										if num_items(I_CAR) >= pf_v:
											return (k, POLY)
								else:
									e = get_entity_type()
									if e:
										if e != E_GRASS:
											_kp = False
											if not wc:
												_kp = True
											elif wc == e:
												wt[idx] = None
												_kp = True
											elif ce_t:
												if e == E_TREE:
													_kp = True
											if _kp:
												rc = req[idx]
												if not wt[rc]:
													wt[rc] = reqc[idx]
												move(mv)
												continue
										harvest()
										if pf_v:
											if num_items(I_CAR) >= pf_v:
												return (k, POLY)
								if wc:
									wt[idx] = None
									c = wc
								else:
									c = cs[pr]
								if c == E_CAR:
									if get_ground_type() != G_SOIL:
										till()
									if plant(E_CAR):
										PEND_C += y_car
										cc, (cx, cy) = get_companion()
										li, pc = loc[cx][cy]
										if li:
											wci = wt[li]
											if wci:
												if wci != cc:
													req[idx] = 0
													move(mv)
													continue
											if cc == E_TREE:
												if pc:
													if tr_q:
														req[idx] = 0
														move(mv)
														continue
											wt[li] = cc
											req[idx] = li
											reqc[idx] = cc
											if cw_ok:
												if get_water() < WM_LO:
													if num_items(I_WAT):
														use_item(I_WAT)
										else:
											req[idx] = 0
									else:
										req[idx] = 0
								elif c == E_GRASS:
									if get_ground_type() == G_SOIL:
										if co_g:
											till()
										else:
											plant(E_GRASS)
								elif c == E_TREE:
									req[idx] = 0
									if plant(E_TREE):
										PEND_W += y_tree
										if tr_q:
											_mt = False
											for _rr in MH_R9:
												cc, (cx, cy) = get_companion()
												li, pc = loc[cx][cy]
												if li:
													wci = wt[li]
													if not wci:
														wt[li] = cc
														req[idx] = li
														reqc[idx] = cc
														_mt = True
														break
													if wci == cc:
														req[idx] = li
														reqc[idx] = cc
														_mt = True
														break
												elif cc == cs[pc]:
													_mt = True
													break
												if not _rr:
													break
												harvest()
												plant(E_TREE)
											if _mt:
												if get_water() < WM_LO:
													if num_items(I_WAT):
														use_item(I_WAT)
								else:
									req[idx] = 0
									if plant(c):
										PEND_W += y_bush
								move(mv)
			else:
				_did_f = False
				if _f_tc:
					wood = num_items(I_WOOD)
					if wood >= FL4:
						if wood + PEND_W < NV2:
							if num_items(I_HAY) >= _h_min:
								if num_items(I_CAR) + PEND_C < NV7:
									_s2_cg = 0
									_s2_t = mh_s2_tc(_seg_k, _s2_t, m, chk1, g0, v0, y_tree, y_car, _wc_c)
									if not _s2_t:
										return (k, POLY)
									_did_f = True
				if not _did_f:
					ce = None
					if chk1_c:
						if num_items(I_WOOD) >= FL4:
							if num_items(I_HAY) >= FL5:
								ce = E_CAR
								co = E_GRASS
					if not ce:
						ce = E_TREE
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
						if HAS_W:
							wood = num_items(I_WOOD)
							hv = wood + PEND_W
							if NV2 > hv:
								if _nv6_pos:
									s = 12 - hv * i23
									if s > bs:
										bs = s
								else:
									bs = 12
							elif NV3 > hv:
								s = 1 - hv * i3
								if s > bs:
									bs = s
						elif HAS_C:
							wood = num_items(I_WOOD)
						if HAS_C:
							if wood >= FL4:
								if hay >= FL5:
									chv = num_items(I_CAR) + PEND_C
									if NV6 > chv:
										s = 12 - chv * i67
										if s > bs:
											ce = E_CAR
										elif s > so:
											co = E_CAR
									elif NV7 > chv:
										if bs < 1:
											s = 1 - chv * i7
											if s > bs:
												ce = E_CAR
											elif s > so:
												co = E_CAR
										elif not so:
											co = E_CAR
										elif so < 1:
											if 1 - chv * i7 > so:
												co = E_CAR
					_did_s2 = False
					if segs2:
						if ce == E_TREE:
							if co == E_CAR:
								_did_s2 = True
								_s2_cg = 0
								_s2_t = mh_s2_tc(_seg_k, _s2_t, m, chk1, g0, v0, y_tree, y_car, _wc_c)
								if not _s2_t:
									return (k, POLY)
						elif ce == E_CAR:
							if co == E_GRASS:
								_did_s2 = True
								_s2_t = 1
								_do_pk8 = False
								if _pk8_ok:
									if _pk_c:
										if num_items(I_PWR) >= 180:
											if num_items(I_CAR) >= pf_v_100:
												_do_pk8 = True
								if _do_pk8:
									_s2_cg = 0
									if not k:
										_pk_lap = 0
									for m0, m1 in _seg_k:
										e = get_entity_type()
										if e == E_CAR:
											_pk_lap += 1
											if can_harvest():
												harvest()
												plant(E_PK)
												if num_items(g0) >= v0:
													return (k, POLY)
										elif e == E_DP:
											plant(E_PK)
										elif e != E_PK:
											if e:
												if can_harvest():
													harvest()
											if not e or e == E_GRASS or not get_entity_type():
												if get_ground_type() != G_SOIL:
													till()
												plant(E_PK)
										move(m0)
										e = get_entity_type()
										if e != E_PK:
											if e == E_DP:
												plant(E_PK)
											elif e == E_GRASS or not e or can_harvest():
												if e:
													if can_harvest():
														harvest()
												if get_ground_type() != G_SOIL:
													till()
												plant(E_PK)
										move(m1)
									if not _pk_lap:
										if not nk:
											_pk_c = 0
								elif _s2_cg >= m:
									for m0, m1 in _seg_k:
										if can_harvest():
											harvest()
											if chk1:
												if num_items(g0) >= v0:
													return (k, POLY)
											if plant(E_CAR):
												PEND_C += y_car
												wt2 = get_water()
												if wt2 < _wc_c:
													_iw = num_items(I_WAT)
													if _iw:
														if _iw >= 4:
															use_item(I_WAT)
														elif wt2 < WT_LO:
															use_item(I_WAT)
											else:
												_s2_cg = 0
										move(m0)
										if can_harvest():
											harvest()
										move(m1)
								else:
									if not nk:
										_pk_c = 1
									_seg_ok = True
									for m0, m1 in _seg_k:
										if can_harvest():
											harvest()
											if chk1:
												if num_items(g0) >= v0:
													return (k, POLY)
											if not mh_pc(y_car, _wc_c):
												_seg_ok = False
										else:
											e = get_entity_type()
											if e != E_CAR:
												if not e or e == E_GRASS:
													if not mh_pc(y_car, _wc_c):
														_seg_ok = False
												else:
													_seg_ok = False
										move(m0)
										e = get_entity_type()
										if e == E_GRASS:
											if can_harvest():
												harvest()
										elif e:
											if not _pk_c and e == E_PK:
												_seg_ok = False
											elif can_harvest():
												harvest()
												if chk1:
													if num_items(g0) >= v0:
														return (k, POLY)
												if get_ground_type() == G_SOIL:
													till()
											else:
												_seg_ok = False
										elif get_ground_type() == G_SOIL:
											till()
										move(m1)
									if _seg_ok:
										_s2_cg += 1
									else:
										_s2_cg = 0
					if not _did_s2:
						_s2_t = 1
						_s2_cg = 0
						cs = (ce, co)
						if segs2:
							if not segs2_f:
								segs2_f = []
								for _ss in segs2:
									_sf = []
									for _m0, _m1 in _ss:
										_sf.append((0, _m0, 0))
										_sf.append((0, _m1, 1))
									segs2_f.append(_sf)
							_seg = segs2_f[k]
						else:
							_seg = _seg_k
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
								if chk1:
									if num_items(g0) >= v0:
										return (k, POLY)
							if c == E_GRASS:
								if get_ground_type() == G_SOIL:
									till()
							else:
								if c == E_CAR:
									if get_ground_type() != G_SOIL:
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
									mh_wat(_wc)
							move(mv)
			if _has_pi:
				if _s5:
					if num_items(I_CAR) >= 1000:
						unlock(Unlocks.Speed)
						_s5 = False
				if num_items(g0) < v0:
					_trig = num_unlocked(u0) >= u0_lvl
				elif gn == 1:
					_trig = True
				elif gn == 2:
					_trig = num_items(g1) >= v1 or num_unlocked(u0) >= u0_lvl
				else:
					_trig = lacking(u0) == None or num_unlocked(u0) >= u0_lvl
				if _trig:
					adv = False
					while pi < len_pp:
						u0, u0_lvl = P_PLAN[pi]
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
							return (nk, POLY)
						it0 = lacking(P_PLAN[pi][0])
						if it0 == I_PK and (num_unlocked(U_PK) == 1 or (num_unlocked(U_PK) == 4 or num_unlocked(U_PK) == 2) or (num_unlocked(U_PK) == 5 and m == 3)):
							u_pk = P_PLAN[pi][0]
							pk_amt = get_cost(u_pk)[I_PK]
							if not num_unlocked(U_CAC) and num_unlocked(U_PK) >= 5:
								pk_amt += 20000
							pk_need = pk_amt - num_items(I_PK)
							per_pk = n * n * min(n, 6) * LVL_M[num_unlocked(U_PK)]
							r_pk = (pk_need + per_pk - 1) // per_pk
							if r_pk >= 2:
								pf_c = (r_pk * n * n * get_cost(E_PK)[I_CAR] * PK_PERS_C) // 1 + 16
								if n == 8 and num_unlocked(U_PK) == 2:
									pf_c -= 120
								elif n == 12 and num_unlocked(U_PK) == 5:
									pf_c = 4400
							else:
								pf_c = n * n * 2 * LVL_M[num_unlocked(U_PK)]
							if num_items(I_CAR) < pf_c:
								pi = -1
								_has_pi = False
								goal = {I_CAR: pf_c}
								gn = 1
								g0 = I_CAR
								v0 = pf_c
								pf_v = pf_c
								global NEED
								NEED = ({I_CAR: pf_c * 2}, {I_CAR: pf_c * 2}, goal)
								need_vars()
								PEND_W = 0
								PEND_C = 0
								hy_chk, chk1, chk1_c, _wc_c, _pk8_ok, pf_v_100, _need_h, _tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, _pk12_a, _pk12_any, pf_v_m, _nv6_pos, _f_tc, _h_min = mh_upd(lp, gn, _has_pi, g0, pf_v, n, fm, wc_off, _is12_4, u0, u0_lvl, has_s2)
							else:
								return (nk, POLY)
						elif it0 not in RP_MIX:
							return (nk, POLY)
						if _has_pi:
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
							u0, u0_lvl = P_PLAN[pi]
							uc = get_cost(u0)
							gn = 0
							for it in uc:
								if not gn:
									g0 = it
									v0 = uc[it]
								elif gn == 1:
									g1 = it
									v1 = uc[it]
								gn += 1
							hy_chk, chk1, chk1_c, _wc_c, _pk8_ok, pf_v_100, _need_h, _tw_iw, i1, i01, i3, i23, i7, i67, h_lim, w_cut_lim, _pk12_a, _pk12_any, pf_v_m, _nv6_pos, _f_tc, _h_min = mh_upd(lp, gn, _has_pi, g0, pf_v, n, fm, wc_off, _is12_4, u0, u0_lvl, has_s2)
			elif lp:
				if gn == 1:
					done = num_items(g0) >= v0
				elif gn == 2:
					done = num_items(g0) >= v0 and num_items(g1) >= v1
				else:
					done = True
					for it in goal:
						if num_items(it) < goal[it]:
							done = False
				if done:
					return (nk, POLY)
			if _did_b:
				break
		_ks = _ks_full
		if _did_b and nk:
			_ks = _ks_full[nk:]
		elif lp:
			if num_items(I_PWR) < LP_PW:
				return (0, POLY)
			PEND_W = 0
			PEND_C = 0
		else:
			return (0, POLY)

def need_vars():
	global NV0
	global NV1
	global NV2
	global NV3
	global NV6
	global NV7
	global FL2
	global FL4
	global FL5
	global FL4_15
	global FL4_25
	global FL5_15
	global FL5_25
	global HAS_H
	global HAS_W
	global HAS_C
	global H_CUT
	global W_CUT
	cur = NEED[0]
	look = NEED[1]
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
	NV6 = 0
	if I_CAR in cur:
		NV6 = cur[I_CAR]
	NV7 = 0
	if I_CAR in look:
		NV7 = look[I_CAR]
	c = get_cost(E_CAR)
	FL2 = num_unlocked(U_TREES) > 0
	FL4 = c[I_WOOD]
	FL5 = c[I_HAY]
	FL4_15 = FL4 * 15
	FL4_25 = FL4 * 25
	FL5_15 = FL5 * 15
	FL5_25 = FL5 * 25
	HAS_H = NV0 or NV1
	HAS_W = NV2 or NV3
	HAS_C = NV6 or NV7
	H_CUT = 0
	if NV0 >= 15000:
		H_CUT = NV0 - 2000
	W_CUT = 0
	if NV2 >= 50000:
		if NV2 >= 100000:
			W_CUT = NV2 - 26000
		elif NV3 == NV2:
			if max_drones() <= 2:
				W_CUT = NV2 - 28000
			else:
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


def mz_ph1d(cell, c, pr, pt, new_us, _pm):
	hit_c = False
	_rml = []
	_u0, _u1, _u2, _u3, _u4, _u5, _u6, _u7, ac_c = pt[cell]
	for _d0 in pr:
		if can_move(_d0):
			rd2, _df = _pm[_d0]
			y = cell + _df
			_u0, _u1, _u2, _u3, _u4, _u5, py_p, _u7, ac_y = pt[y]
			ac_c.append((rd2, _d0, y, pr, py_p, ac_y))
			ac_y.append((_d0, rd2, cell, py_p, pr, ac_c))
			new_us.append(cell)
			_rml.append(_d0)
			if rd2 in py_p:
				py_p.remove(rd2)
			if y == c:
				hit_c = True
				_hd = _d0
	for _d0 in _rml:
		pr.remove(_d0)
	if hit_c:
		move(_hd)
	return hit_c

def mz_w1d(cur, c, da, db, has_lms, lms, _ea0, _eb0):
	_ea = _ea0
	_eb = _eb0
	_dif = da - db
	_dif2 = _dif
	if has_lms:
		best_d = da + db
		_got_lm = False
		if best_d > 1:
			for _d2 in lms:
				_ea2 = _d2[cur]
				_eb2 = _d2[c]
				_u0, _u1, _u2, _u3, _u4, _u5, _u6, _da2, _u8 = _ea2
				_u0, _u1, _u2, _u3, _u4, _u5, _u6, _db2, _u8 = _eb2
				dv = _da2 + _db2
				if dv < best_d:
					best_d = dv
					_dif2 = _da2 - _db2
					_ea = _ea2
					_eb = _eb2
					_got_lm = True
		if _got_lm:
			if _dif > 0:
				_rem = best_d - _dif
			else:
				_rem = best_d + _dif
			if _rem >= 0:
				a = cur
				b = c
				_ta = _ea0
				_tb = _eb0
				up = []
				down = None
				if _dif:
					if _dif > 0:
						for _ in range(_dif):
							_ta, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ta
							up.append(_rm)
					else:
						for _ in range(-_dif):
							_tb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _tb
							down = (_fm, down)
				_ok0 = a == b
				if not _ok0:
					if _rem >= 2:
						for _ in range(_rem // 2):
							_ta, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ta
							up.append(_rm)
							_tb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _tb
							down = (_fm, down)
							if a == b:
								_ok0 = True
								break
				if _ok0:
					for _d in up:
						move(_d)
					while down:
						_mv, down = down
						move(_mv)
					return
	down = None
	a = cur
	b = c
	if _dif2:
		if _dif2 > 0:
			for _ in range(_dif2):
				_ea, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ea
				move(_rm)
		else:
			for _ in range(-_dif2):
				_eb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _eb
				down = (_fm, down)
	while a != b:
		_ea, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ea
		move(_rm)
		_eb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _eb
		down = (_fm, down)
	while down:
		_mv, down = down
		move(_mv)

def mz_serve_1d(goal, per, cost, g0):
	global MZ_CUR
	n = MZ_N
	pt = MZ_PD
	lim = g0 + 300 * per
	cur = MZ_CUR
	rem_s = (goal - num_items(I_GOLD) + per - 1) // per
	if rem_s < 1:
		rem_s = 1
	_ea0 = pt[cur]
	_u0, _u1, _u2, _u3, _u4, _u5, _u6, da, _u8 = _ea0
	lms = []
	has_lms = False
	rr_cnt = 0
	_pm = {North: (South, n), East: (West, 1), South: (North, -n), West: (East, -1)}
	_pseq = (0,0,0,0,0,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0)
	if rem_s < 55:
		_pseq = _pseq[:rem_s - 1]
	elif rem_s > 55:
		_pseq = list(_pseq)
		for _ in range(rem_s - 55):
			_pseq.append(0)
	for do_prb in _pseq:
		t = measure()
		if not t:
			MZ_CUR = cur
			if num_items(I_GOLD) >= goal:
				return 0
			return 1
		tx, ty = t
		c = tx + ty * n
		_eb0 = pt[c]
		_u0, _u1, _u2, _u3, _u4, _u5, _u6, db, _u8 = _eb0
		if do_prb:
			use_g0 = False
			_ea = _ea0
			_eb = _eb0
			_dif = da - db
			_dif2 = _dif
			if has_lms:
				best_d = da + db
				_got_lm = False
				if best_d > 1:
					for _d2 in lms:
						_ea2 = _d2[cur]
						_eb2 = _d2[c]
						_u0, _u1, _u2, _u3, _u4, _u5, _u6, _da2, _u8 = _ea2
						_u0, _u1, _u2, _u3, _u4, _u5, _u6, _db2, _u8 = _eb2
						dv = _da2 + _db2
						if dv < best_d:
							best_d = dv
							_dif2 = _da2 - _db2
							_ea = _ea2
							_eb = _eb2
							_got_lm = True
				if _got_lm:
					if _dif > 0:
						_rem = best_d - _dif
					else:
						_rem = best_d + _dif
					if _rem >= 0:
						a = cur
						b = c
						_ta = _ea0
						_tb = _eb0
						up = []
						down = None
						if _dif:
							if _dif > 0:
								for _ in range(_dif):
									up.append(_ta)
									_ta, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ta
							else:
								for _ in range(-_dif):
									down = (_tb, down)
									_tb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _tb
						if a == b:
							use_g0 = True
						elif _rem >= 2:
							for _ in range(_rem // 2):
								up.append(_ta)
								_ta, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ta
								down = (_tb, down)
								_tb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _tb
								if a == b:
									use_g0 = True
									break
			new_us = []
			_hit_c = False
			if not use_g0:
				down = None
				a = cur
				b = c
				if _dif2:
					if _dif2 > 0:
						for _ in range(_dif2):
							_ea, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ea
							move(_rm)
							for _d0 in _pa:
								if can_move(_d0):
									_hit_c = mz_ph1d(a, c, _pa, pt, new_us, _pm)
									break
							if _hit_c:
								break
					else:
						for _ in range(-_dif2):
							down = (_eb, down)
							_eb, _rm, _fm, b, _x, _pa, _pb, _dd, _u8 = _eb
				if not _hit_c:
					while a != b:
						_ea, _rm, _fm, a, _x, _pa, _pb, _dd, _u8 = _ea
						move(_rm)
						down = (_eb, down)
						_eb, _rm2, _fm2, b, _x2, _pa2, _pb2, _dd, _u8 = _eb
						for _d0 in _pa:
							if can_move(_d0):
								if mz_ph1d(a, c, _pa, pt, new_us, _pm):
									_hit_c = True
									a = b
								break
			else:
				for _e0, _mv, _fm, cur, _x, _pa, _pb, _dd, _u8 in up:
					move(_mv)
					for _d0 in _pa:
						if can_move(_d0):
							_hit_c = mz_ph1d(cur, c, _pa, pt, new_us, _pm)
							break
					if _hit_c:
						break
			if not _hit_c:
				while down:
					_e, down = down
					_e0, _rm, _mv, _p0, cur, _pa, _pc, _dd, _u8 = _e
					move(_mv)
					for _d0 in _pc:
						if can_move(_d0):
							if mz_ph1d(cur, c, _pc, pt, new_us, _pm):
								down = None
							break
			cur = c
			if new_us:
				for _nu in new_us:
					if rr_cnt < 10:
						rr_cnt += 1
						_u0, _u1, _u2, _u3, _u4, _u5, _rp0, _u7, _ac0 = pt[_nu]
						_rn = (None, North, North, _nu, _nu, _rp0, _rp0, 0, _ac0)
						dp2 = {_nu: _rn}
						q = (_rn, _ac0, None)
						d1 = 1
						while q:
							nq = None
							while q:
								_xn, ax, q = q
								_u0, _u1, _u2, _u3, _xc, _u5, _u6, _u7, _u8 = _xn
								for _rd, _fd, y, _px, _py, ay in ax:
									if y not in dp2:
										_yn = (_xn, _rd, _fd, _xc, y, _px, _py, d1, ay)
										dp2[y] = _yn
										nq = (_yn, ay, nq)
							q = nq
							d1 += 1
						lms.append(dp2)
						has_lms = True
		else:
			mz_w1d(cur, c, da, db, has_lms, lms, _ea0, _eb0)
			cur = c
		da = db
		_ea0 = _eb0
		if not use_item(I_WS, cost):
			if mz_endh(lim, cost):
				MZ_CUR = cur
				return 2
	t = measure()
	if not t:
		MZ_CUR = cur
		if num_items(I_GOLD) >= goal:
			return 0
		return 1
	tx, ty = t
	c = tx + ty * n
	_eb0 = pt[c]
	_u0, _u1, _u2, _u3, _u4, _u5, _u6, db, _u8 = _eb0
	mz_w1d(cur, c, da, db, has_lms, lms, _ea0, _eb0)
	if get_entity_type() == E_TR:
		harvest()
	return 0

def mz_endh(lim, cost):
	g = num_items(I_GOLD)
	if (g >= lim or num_items(I_WS) < cost) and can_harvest() and get_entity_type() == E_TR:
		harvest()
		return num_items(I_GOLD) > g
	return False

def mz_hclr():
	_e0 = get_entity_type()
	if _e0 == E_HEDGE or _e0 == E_TR:
		harvest()

def mz_open_dirs(x, cand, prb, _tm, adj, ax):
	got = False
	keep = []
	for d in cand:
		if can_move(d):
			got = True
			k, _df, bd = _tm[d]
			y = x + _df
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
				if y not in MZ_DP:
					MZ_DP[y] = MZ_DP[x] + 1
					MZ_PD[y] = k
				if x in MZ_PATH:
					_px, _rx, _lx = MZ_PATH[x]
					if _lx < MZ_RACE:
						MZ_PATH[y] = (_px + [d], (bd, x, _rx), _lx + 1)
		else:
			keep.append(d)
	prb[x] = keep
	return got

def mz_try_cell(x, prb, _tm, n, n1, nn_n):
	adj = MZ_ADJ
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
	if opened:
		mz_open_dirs(x, opened + keep, prb, _tm, adj, ax)
		return True
	prb[x] = keep
	return False


def mz_relax_bfs(wk, paths, race, own_t, d2mv, fast_p=None, race_p=None):
	global MZ_PATH
	global MZ_SC
	adj = MZ_ADJ
	own = MZ_OWN
	n = MZ_N
	unlim = not MZ_FULL and n != 8
	rlim = MZ_RACE
	has_fp = fast_p != None
	has_rp = race_p != None
	q = []
	for x2 in wk:
		if x2 in paths:
			px2, rx2, lx2 = paths[x2]
			lx1 = lx2 + 1
			lxm = lx2 - 1
			for y in adj[x2]:
				_upd = False
				if y not in paths:
					if unlim or lx2 < race:
						_upd = True
				else:
					_py0, _ry0, ly = paths[y]
					if lx1 < ly:
						_upd = True
					elif ly < lxm:
						_fd, _rd = d2mv[x2 - y]
						px2 = _py0 + [_fd]
						rx2 = (_rd, y, _ry0)
						lx2 = ly + 1
						paths[x2] = (px2, rx2, lx2)
						lx1 = lx2 + 1
						lxm = ly
						if has_fp:
							if x2 in own:
								if lx2 <= 11:
									fast_p[(x2 % n, x2 // n)] = (x2, px2, rx2)
							elif has_rp:
								if lx2 <= rlim:
									race_p[(x2 % n, x2 // n)] = px2
						q.append(x2)
				if _upd:
					_fd, _rd = d2mv[y - x2]
					_py = px2 + [_fd]
					_ry = (_rd, x2, rx2)
					paths[y] = (_py, _ry, lx1)
					if has_fp:
						if y in own:
							if lx2 < 11:
								fast_p[(y % n, y // n)] = (y, _py, _ry)
						elif has_rp:
							if lx2 < rlim:
								race_p[(y % n, y // n)] = _py
					q.append(y)
	pref = None
	_mi = True
	for x2 in q:
		if _mi:
			t3 = measure()
			if t3 in own_t:
				pref = t3
				break
		_mi = not _mi
		px, rx, _lpx = paths[x2]
		L = _lpx + 1
		for y in adj[x2]:
			if y not in paths:
				_ok = unlim or L <= race
			else:
				_p0, _r0, _ly = paths[y]
				_ok = L < _ly
			if _ok:
				_fd, _rd = d2mv[y - x2]
				_py = px + [_fd]
				_ry = (_rd, x2, rx)
				paths[y] = (_py, _ry, L)
				if has_fp:
					if y in own:
						if L <= 11:
							fast_p[(y % n, y // n)] = (y, _py, _ry)
					elif has_rp:
						if L <= rlim:
							race_p[(y % n, y // n)] = _py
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
	_dif = dp_w[a_w] - dp_w[b_w]
	dn_w = None
	if _dif < 0:
		for _ in range(-_dif):
			k_w = pd_w[b_w]
			dn_w = (dirs[k_w], b_w, dn_w)
			b_w -= dd[k_w]
	if skip_t == None:
		if _dif > 0:
			for _ in range(_dif):
				k_w = pd_w[a_w]
				move(rdirs[k_w])
				a_w -= dd[k_w]
				t_w = measure()
				if not t_w:
					return (a_w, None)
				if t_w in own_t:
					return (a_w, t_w)
		while a_w != b_w:
			k_w = pd_w[a_w]
			move(rdirs[k_w])
			a_w -= dd[k_w]
			t_w = measure()
			if not t_w:
				return (a_w, None)
			if t_w in own_t:
				return (a_w, t_w)
			k_w = pd_w[b_w]
			dn_w = (dirs[k_w], b_w, dn_w)
			b_w -= dd[k_w]
		while dn_w:
			_mv, a_w, dn_w = dn_w
			move(_mv)
			t_w = measure()
			if not t_w:
				return (a_w, None)
			if t_w in own_t:
				return (a_w, t_w)
	else:
		_s1 = {skip_t: 1}
		if _dif > 0:
			for _ in range(_dif):
				k_w = pd_w[a_w]
				move(rdirs[k_w])
				a_w -= dd[k_w]
				t_w = measure()
				if t_w not in _s1:
					if not t_w:
						return (a_w, None)
					if t_w in own_t:
						return (a_w, t_w)
		while a_w != b_w:
			k_w = pd_w[a_w]
			move(rdirs[k_w])
			a_w -= dd[k_w]
			t_w = measure()
			if t_w not in _s1:
				if not t_w:
					return (a_w, None)
				if t_w in own_t:
					return (a_w, t_w)
			k_w = pd_w[b_w]
			dn_w = (dirs[k_w], b_w, dn_w)
			b_w -= dd[k_w]
		while dn_w:
			_mv, a_w, dn_w = dn_w
			move(_mv)
			t_w = measure()
			if t_w not in _s1:
				if not t_w:
					return (a_w, None)
				if t_w in own_t:
					return (a_w, t_w)
	return (a_w, None)


def mz_gprobe(cur, c, t, md, dx, dy, own_t, paths, _tm, goal_h, goal, lim, cost, pend_wk):
	global MZ_SC
	n = MZ_N
	dd = DD
	dirs = DIRS
	rdirs = RDIRS
	bk = BACK
	adg = MZ_ADJ
	known = MZ_DP
	if dx >= 0:
		hx = East
		rhx = West
		dhx = 1
		khx = 1
	else:
		dx = -dx
		hx = West
		rhx = East
		dhx = -1
		khx = 3
	if dy >= 0:
		hy = North
		rhy = South
		dhy = n
		khy = 0
	else:
		dy = -dy
		hy = South
		rhy = North
		dhy = -n
		khy = 2
	gx = cur
	gstk = None
	gab = False
	gat = None
	grem = md
	_t1 = {t: 1}
	while grem:
		if dx >= dy:
			if can_move(hx):
				_mv = hx
				_rd = rhx
				gy = gx + dhx
				gk = khx
				dx -= 1
			elif dy:
				if can_move(hy):
					_mv = hy
					_rd = rhy
					gy = gx + dhy
					gk = khy
					dy -= 1
				else:
					break
			else:
				break
		else:
			if can_move(hy):
				_mv = hy
				_rd = rhy
				gy = gx + dhy
				gk = khy
				dy -= 1
			elif dx:
				if can_move(hx):
					_mv = hx
					_rd = rhx
					gy = gx + dhx
					gk = khx
					dx -= 1
				else:
					break
			else:
				break
		if gstk:
			gt2 = measure()
			if gt2 not in _t1:
				gab = True
				gat = gt2
				break
		move(_mv)
		if gx in adg:
			_agx = adg[gx]
			if gy not in _agx:
				_agx.append(gy)
				if gx in paths:
					_pgx, _rgx, _lgx = paths[gx]
					_lgx1 = _lgx + 1
					if gy in paths:
						_p0, _r0, _lgy0 = paths[gy]
						if _lgx1 < _lgy0:
							paths[gy] = (_pgx + [_mv], (_rd, gx, _rgx), _lgx1)
					else:
						paths[gy] = (_pgx + [_mv], (_rd, gx, _rgx), _lgx1)
				if gy in adg:
					adg[gy].append(gx)
				else:
					_bgk = bk[gk]
					_agy = [gx]
					adg[gy] = _agy
					if gy not in known:
						known[gy] = known[gx] + 1
						MZ_PD[gy] = gk
					if gy in paths:
						_pgy, _rgy, _lgy = paths[gy]
						_lgy1 = _lgy + 1
						if _lgy1 <= MZ_RACE:
							for _pk2 in (0, 1, 2, 3):
								if _pk2 != _bgk:
									_d2 = dirs[_pk2]
									if can_move(_d2):
										_gz = gy + dd[_pk2]
										_agy.append(_gz)
										if _gz in adg:
											if gy not in adg[_gz]:
												adg[_gz].append(gy)
										else:
											adg[_gz] = [gy]
											if _gz not in known:
												known[_gz] = known[gy] + 1
												MZ_PD[_gz] = _pk2
										if _gz in paths:
											_p0, _r0, _lgz0 = paths[_gz]
											if _lgy1 < _lgz0:
												paths[_gz] = (_pgy + [_d2], (rdirs[_pk2], gy, _rgy), _lgy1)
										else:
											paths[_gz] = (_pgy + [_d2], (rdirs[_pk2], gy, _rgy), _lgy1)
							pend_wk.append(gy)
				pend_wk.append(gx)
				MZ_SC = True
		gstk = (_rd, gx, gstk)
		gx = gy
		grem -= 1
	if not grem:
		if num_items(I_GOLD) >= goal_h:
			if can_harvest() and get_entity_type() == E_TR:
				harvest()
			if num_items(I_GOLD) >= goal:
				return (c, None, 0)
		if use_item(I_WS, cost):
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
	elif gstk:
		if gab:
			if gat in own_t:
				return (gx, gat, 11)
		_rc = 11
	else:
		return (gx, None, -1)
	_gpr = MZ_PROBE
	_gn1 = n - 1
	_gnn = n * _gn1
	while gstk:
		_rd, _pgx, gstk = gstk
		gt2 = measure()
		if not gt2:
			break
		if gt2 in own_t:
			return (gx, gt2, _rc)
		if gx in adg:
			_gg = False
			if gx in _gpr:
				_gp = _gpr[gx]
				for _gd in _gp:
					if can_move(_gd):
						mz_open_dirs(gx, _gp, _gpr, _tm, adg, adg[gx])
						_gg = True
						break
			elif mz_try_cell(gx, _gpr, _tm, n, _gn1, _gnn):
				_gg = True
			if _gg:
				pend_wk.append(gx)
				MZ_SC = True
		move(_rd)
		gx = _pgx
	if _rc == 10 or gab:
		return (gx, None, _rc)
	return (gx, None, -1)


def mz_do_race(rpk, t, cost):
	_rab = False
	_rat = None
	_rms = False
	_rt1 = {t: 1}
	for _d in rpk:
		if _rms:
			_rt2 = measure()
			if _rt2 not in _rt1:
				_rab = True
				_rat = _rt2
				break
		move(_d)
		_rms = True
	if not _rab:
		return (False, None, use_item(I_WS, cost))
	return (True, _rat, False)

def mz_try_harv(goal_h, goal):
	if num_items(I_GOLD) >= goal_h:
		if can_harvest() and get_entity_type() == E_TR:
			harvest()
		if num_items(I_GOLD) >= goal:
			return 0
		return 1
	return 2

def mz_wait_md(_lt1, deadline, buy_md, cur):
	global MZ_CUR
	if buy_md:
		while measure() in _lt1 and get_time() < deadline and num_items(I_GOLD) < MZ_BUY:
			continue
		if num_items(I_GOLD) >= MZ_BUY:
			unlock(U_MF)
			MZ_CUR = cur
			return True
	else:
		while measure() in _lt1 and get_time() < deadline and max_drones() <= MZ_MD:
			continue
		if max_drones() > MZ_MD:
			MZ_CUR = cur
			return True
	return False

def mz_wh_prb(x, _rp, nt, own_t, prb, _tm, n, n1, nn_n):
	adj = MZ_ADJ
	wk = None
	if x in prb:
		pr = prb[x]
		for _d in pr:
			if can_move(_d):
				mz_open_dirs(x, pr, prb, _tm, adj, adj[x])
				wk = [x]
				break
	elif mz_try_cell(x, prb, _tm, n, n1, nn_n):
		wk = [x]
	brk = False
	_ow2 = None
	_nt1 = {nt: 1}
	while _rp:
		_rd, x, _rp = _rp
		move(_rd)
		t2 = measure()
		if t2 not in _nt1:
			if not t2:
				brk = True
				break
			if t2 in own_t:
				brk = True
				_ow2 = t2
				break
			nt = t2
			_nt1 = {nt: 1}
		if x in prb:
			pr = prb[x]
			for _d in pr:
				if can_move(_d):
					mz_open_dirs(x, pr, prb, _tm, adj, adj[x])
					if wk == None:
						wk = [x]
					else:
						wk.append(x)
					break
		elif mz_try_cell(x, prb, _tm, n, n1, nn_n):
			if wk == None:
				wk = [x]
			else:
				wk.append(x)
	return (x, wk, brk, _ow2)

def mz_wh_ab(x, own_t, prb, _tm, _rp, n, n1, nn_n):
	adj = MZ_ADJ
	wk = None
	if x in prb:
		pr = prb[x]
		for _d in pr:
			if can_move(_d):
				mz_open_dirs(x, pr, prb, _tm, adj, adj[x])
				wk = [x]
				break
	elif mz_try_cell(x, prb, _tm, n, n1, nn_n):
		wk = [x]
	_ow = None
	while _rp:
		t2 = measure()
		if not t2:
			break
		if t2 in own_t:
			_ow = t2
			break
		_rd, x, _rp = _rp
		move(_rd)
		if x in prb:
			pr = prb[x]
			for _d in pr:
				if can_move(_d):
					mz_open_dirs(x, pr, prb, _tm, adj, adj[x])
					if wk == None:
						wk = [x]
					else:
						wk.append(x)
					break
		elif mz_try_cell(x, prb, _tm, n, n1, nn_n):
			if wk == None:
				wk = [x]
			else:
				wk.append(x)
	return (x, wk, _ow)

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
	n1 = n - 1
	nn_n = n * n1
	dd = DD
	dirs = DIRS
	rdirs = RDIRS
	bk = BACK
	dmv = {n: North, 1: East, -n: South, -1: West}
	d2mv = {n: (North, South), 1: (East, West), -n: (South, North), -1: (West, East)}
	_tm = {North: (0, n, South), East: (1, 1, West), South: (2, -n, North), West: (3, -1, East)}
	_up_e = MZ_UP + MZ_EARLY
	_up_35 = MZ_UP + 3.5
	_up_75 = MZ_UP + 7.5
	own = MZ_OWN
	known = MZ_DP
	paths = MZ_PATH
	home = MZ_PARK
	hx = home % n
	hy = home // n
	race = MZ_RACE
	prb = MZ_PROBE
	lim = g0 + 300 * per
	_gmin = goal
	if lim + 1 < _gmin:
		_gmin = lim + 1
	_gmin4 = _gmin - 4 * per
	cur = MZ_CUR
	own_t = {}
	for ox_i in own:
		own_t[(ox_i % n, ox_i // n)] = ox_i
	pref_t = None
	t = measure()
	if t == None or not (t in own_t):
		if cur != home:
			cur, pref_t = mz_walk_home(cur, home, own_t, None)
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
	goal_h4 = goal_h - 4 * per
	goal_h8 = goal_h - 8 * per
	g_now = num_items(I_GOLD)
	_sx0 = 99
	_sx1 = -1
	_sy0 = 99
	_sy1 = -1
	if MZ_GX > 0:
		_mex = MZ_ME % MZ_GX
		_mey = MZ_ME // MZ_GX
		_sx0 = (_mex * n + MZ_GX - 1) // MZ_GX
		_sx1 = ((_mex + 1) * n - 1) // MZ_GX
		_sy0 = (_mey * n + MZ_GY - 1) // MZ_GY
		_sy1 = ((_mey + 1) * n - 1) // MZ_GY
	if is_m2:
		fast_p = None
		race_p = None
	else:
		fast_p = {(hx, hy): (home, [], None)}
		race_p = {}
	lim_h4 = goal_h4
	if lim - 4 * per < lim_h4:
		lim_h4 = lim - 4 * per
	_pno = None
	_rbfs = race
	_plim = 11
	if is_m2:
		_rbfs = 7
		_plim = 9999
	_can_med = len(own) >= 4
	_hp12 = n == 12 or is_m4
	_g20 = goal - 20 * per
	chk_md = MZ_MD > 0
	buy_md = chk_md and MZ_BUY > 0 and MZ_ME == 0
	sp_chk = False
	if is_m2:
		lm8 = []
		lm8_pend = []
		lm_cap = 12
		lm_rot = 0
		lm_q = None
		med_cnt = 0
		med_st = 0
		med_q = None
		med_best_v = home
		ap_p = {}
	else:
		if not chk_md and n == 12 and max_drones() == 8 and len(own) >= 24:
			sp_chk = True
			sp_t = get_time() + 0.5 + max(0, 60 - len(own)) * 0.02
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
		tx, ty = t
		c = tx + ty * n
		if c in own:
			while True:
				_oab = False
				_oat = None
				_crp = -1
				if cur == home and c in paths:
					_pk, _crp, _lpk = paths[c]
					if _lpk <= _plim:
						for _d in _pk:
							move(_d)
						cur = c
					else:
						_st0 = 3
						_t1 = {t: 1}
						for _d in _pk:
							if not _st0:
								_st0 = 3
								_t2 = measure()
								if _t2 not in _t1:
									_oab = True
									_oat = _t2
									break
							move(_d)
							_st0 -= 1
						if _oab:
							cur = get_pos_x() + get_pos_y() * n
						else:
							cur = c
				else:
					_walked = False
					if ap_p:
						if c in ap_p:
							_ap = ap_p[c]
							if cur in _ap:
								_walked = True
								_z = cur
								while _z != c:
									_p = _ap[_z]
									move(dmv[_p - _z])
									_z = _p
								cur = c
						if not _walked:
							if cur in ap_p:
								_ap = ap_p[cur]
								if c in _ap:
									_walked = True
									_st = None
									_z = c
									while _z != cur:
										_p = _ap[_z]
										_st = (dmv[_z - _p], _st)
										_z = _p
									while _st:
										_mv, _st = _st
										move(_mv)
									cur = c
					if not _walked:
						if cur in paths and c in paths:
							p, _rp_cur, lp = paths[cur]
							q, _crp, lq = paths[c]
							j = 0
							if lp <= lq:
								for _d in p:
									if _d != q[j]:
										break
									j += 1
							else:
								for _d in q:
									if _d != p[j]:
										break
									j += 1
							if j:
								via_d = lp + lq - j - j
							else:
								via_d = lp + lq
							best_d8 = None
							if is_m2:
								if via_d > 3:
									if lm8:
										bd8 = via_d
										if cur in own:
											for d8, p8 in lm8:
												_da8 = d8[cur]
												_db8 = d8[c]
												dv8 = _da8 + _db8
												if dv8 < bd8:
													bd8 = dv8
													_dif8 = _da8 - _db8
													best_d8 = d8
													best_p8 = p8
										else:
											for d8, p8 in lm8:
												if cur in d8:
													_da8 = d8[cur]
													_db8 = d8[c]
													dv8 = _da8 + _db8
													if dv8 < bd8:
														bd8 = dv8
														_dif8 = _da8 - _db8
														best_d8 = d8
														best_p8 = p8
							if best_d8:
								a8 = cur
								b8 = c
								dw8 = None
								if _dif8 > 0:
									for _ in range(_dif8):
										_p = best_p8[a8]
										move(dmv[_p - a8])
										a8 = _p
								elif _dif8 < 0:
									for _ in range(-_dif8):
										_p = best_p8[b8]
										dw8 = (dmv[b8 - _p], dw8)
										b8 = _p
								while a8 != b8:
									_p = best_p8[a8]
									move(dmv[_p - a8])
									a8 = _p
									_p = best_p8[b8]
									dw8 = (dmv[b8 - _p], dw8)
									b8 = _p
								while dw8:
									_mv, dw8 = dw8
									move(_mv)
								cur = c
							else:
								if via_d <= _plim:
									if j < lp:
										_rp = _rp_cur
										if j:
											for _ in range(lp - j):
												_rd, _nx, _rp = _rp
												move(_rd)
										else:
											while _rp:
												_rd, _nx, _rp = _rp
												move(_rd)
									if j:
										for _d in q[j:]:
											move(_d)
									else:
										for _d in q:
											move(_d)
									cur = c
								else:
									_st0 = 3
									_t1 = {t: 1}
									_rp = _rp_cur
									for _ in range(lp - j):
										if not _st0:
											_st0 = 3
											_t2 = measure()
											if _t2 not in _t1:
												_oab = True
												_oat = _t2
												break
										_rd, _nx, _rp = _rp
										move(_rd)
										_st0 -= 1
									if not _oab:
										for _d in q[j:]:
											if not _st0:
												_st0 = 3
												_t2 = measure()
												if _t2 not in _t1:
													_oab = True
													_oat = _t2
													break
											move(_d)
											_st0 -= 1
									if _oab:
										cur = get_pos_x() + get_pos_y() * n
									else:
										cur = c
						else:
							mz_walk(cur, c, 9999)
							cur = c
				if _oab:
					if _oat in own_t:
						pref_t = _oat
					elif cur != home and cur in paths:
						_x = cur
						_p0, _rp, _l0 = paths[cur]
						while _rp:
							_t2 = measure()
							if not _t2:
								break
							if _t2 in own_t:
								pref_t = _t2
								break
							_rd, _x, _rp = _rp
							move(_rd)
						cur = _x
					break
				if g_now >= goal_h8:
					_hr = mz_try_harv(goal_h, goal)
					if _hr < 2:
						if not _hr:
							return 0
						break
				if use_item(I_WS, cost):
					g_now += per
					_pno = None
					last = -1
					if chk_md:
						if buy_md:
							if num_items(I_GOLD) >= MZ_BUY:
								unlock(U_MF)
								MZ_CUR = cur
								return 3
						if max_drones() > MZ_MD:
							MZ_CUR = cur
							return 3
					nt = measure()
					if nt in own_t:
						_cg = False
						if c in prb:
							_cpr = prb[c]
							for _cd in _cpr:
								if can_move(_cd):
									mz_open_dirs(c, _cpr, prb, _tm, MZ_ADJ, MZ_ADJ[c])
									_cg = True
									break
						elif mz_try_cell(c, prb, _tm, n, n1, nn_n):
							_cg = True
						if _cg:
							pend_wk.append(c)
							if not med_st and _can_med:
								med_st = 1
							if is_m2:
								lm8_pend.append(c)
							MZ_SC = True
						t = nt
						c = own_t[nt]
						continue
				else:
					nt = -1
					if mz_endh(lim, cost):
						MZ_CUR = cur
						return 2
				if _crp == -1 and c in paths:
					_p0, _crp, _l0 = paths[c]
				if _crp != -1:
					x, wk, brk, _ow2 = mz_wh_prb(c, _crp, nt, own_t, prb, _tm, n, n1, nn_n)
					if wk:
						if not med_st and _can_med:
							med_st = 1
						if is_m2:
							lm8_pend.append(wk[-1])
						if brk or (measure() in own_t):
							pend_wk += wk
							MZ_SC = True
						else:
							_pr = mz_relax_bfs(wk, paths, _rbfs, own_t, d2mv, fast_p, race_p)
							if _pr:
								pend_wk += wk
								pref_t = _pr
					cur = x
					if _ow2:
						if not chk_md:
							t = _ow2
							c = own_t[_ow2]
							continue
						pref_t = _ow2
				else:
					cur, _p = mz_walk_home(cur, home, own_t, nt)
					if _p != None:
						pref_t = _p
				break
			continue
		# NON-OWN TREASURE PATH
		go_for = False
		adj_k = -1
		_did_f = False
		_did_r = False
		_cfr = False
		if c != last:
			last = c
			w2g_tried = -1
			_old_pno = _pno
			_pno = t
			g_now = num_items(I_GOLD)
			if g_now >= _gmin:
				if g_now >= goal:
					return 0
				if g_now > lim:
					MZ_CUR = cur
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
				if MZ_LAZY:
					adj = MZ_ADJ
					if lp_q == None:
						lp_race = _rbfs
						if not MZ_FULL and (not is_m2 or len(own) < MZ_PRX):
							lp_race = 999
						lp_p = {home: ([], None, 0)}
						if not is_m2:
							lp_fp = {(hx, hy): (home, [], None)}
							lp_rp = {}
						lp_q = [home]
						lp_i = 0
					intr_p = False
					if lp_i > 0:
						lp_q = lp_q[lp_i:]
						lp_i = 0
					_lmi = True
					for x in lp_q:
						if _lmi:
							t3 = measure()
							if t3 in own_t:
								pref_t = t3
								intr_p = True
								break
						_lmi = not _lmi
						lp_i += 1
						px, rx, _lpx = lp_p[x]
						_axl = adj[x]
						if x in own:
							if x not in prb:
								if len(_axl) == 4:
									prb[x] = ()
								else:
									_pr0 = []
									_px0 = x % n
									if x < nn_n:
										if (x + n) not in _axl:
											_pr0.append(North)
									if _px0 < n1:
										if (x + 1) not in _axl:
											_pr0.append(East)
									if x >= n:
										if (x - n) not in _axl:
											_pr0.append(South)
									if _px0:
										if (x - 1) not in _axl:
											_pr0.append(West)
									if _pr0:
										prb[x] = _pr0
									else:
										prb[x] = ()
								_lmi = True
						elif _lpx >= lp_race:
							continue
						_lpx1 = _lpx + 1
						for y in _axl:
							if y not in lp_p:
								_fd, _rd = d2mv[y - x]
								_py = px + [_fd]
								_ry = (_rd, x, rx)
								lp_p[y] = (_py, _ry, _lpx1)
								if not is_m2:
									if y in own:
										if _lpx < 11:
											lp_fp[(y % n, y // n)] = (y, _py, _ry)
									elif _lpx < race:
										lp_rp[(y % n, y // n)] = _py
								lp_q.append(y)
					if intr_p:
						continue
					MZ_LAZY = False
					MZ_PATH = lp_p
					paths = lp_p
					if not is_m2:
						fast_p = lp_fp
						race_p = lp_rp
					lp_q = None
				if pend_wk:
					_pr = mz_relax_bfs(pend_wk, paths, _rbfs, own_t, d2mv, fast_p, race_p)
					if _pr != None:
						pref_t = _pr
						continue
					pend_wk = []
				if cur == home:
					if c in paths:
						_p0, _r0, _lp = paths[c]
						if _lp <= race:
							go_for = True
						elif is_m2:
							if _old_pno:
								if _lp <= 7:
									_ox, _oy = _old_pno
									if _lp < abs(tx - _ox) + abs(ty - _oy):
										go_for = True
					elif not MZ_FULL:
						if not is_m2:
							_gdx = tx - hx
							if _gdx <= 4:
								if _gdx >= -4:
									_gdy = ty - hy
									if _gdy <= 4:
										if _gdy >= -4:
											_adx = _gdx
											if _adx < 0:
												_adx = -_adx
											_ady = _gdy
											if _ady < 0:
												_ady = -_ady
											_gmd = _adx + _ady
											if _gmd >= 2:
												if _gmd <= 4:
													w2g_tried = c
													cur, _gpt, _gr = mz_gprobe(cur, c, t, _gmd, _gdx, _gdy, own_t, paths, _tm, goal_h, goal, lim, cost, pend_wk)
													if _gr == 0:
														return 0
													if _gr == 2:
														MZ_CUR = cur
														return 2
													if _gr >= 10:
														if _gr == 10:
															last = -1
														pref_t = _gpt
														continue
				if not go_for:
					_do_med = True
					if is_m2:
						if lm_q or lm8_pend:
							adj8 = MZ_ADJ
							if not lm_q:
								src8 = lm8_pend.pop()
								if src8 in adj8:
									lm_src = src8
									lm_d = {src8: 0}
									lm_p = {src8: -1}
									lm_q = (src8, None)
									lm_i = 1
									lm_rem = len(own)
									if src8 in own:
										lm_rem -= 1
							if lm_q:
								intr8 = False
								_t8_1 = {t: 1}
								while lm_q:
									_t8 = measure()
									if _t8 not in _t8_1:
										pref_t = _t8
										intr8 = True
										break
									_ln8 = None
									while lm_q:
										x8, lm_q = lm_q
										for y8 in adj8[x8]:
											if y8 not in lm_d:
												lm_d[y8] = lm_i
												lm_p[y8] = x8
												_ln8 = (y8, _ln8)
												if y8 in own:
													lm_rem -= 1
									if not lm_rem:
										break
									lm_q = _ln8
									lm_i += 1
								if intr8:
									continue
								else:
									ap_p[lm_src] = lm_p
									if not lm_rem:
										if len(lm8) < lm_cap:
											lm8.append((lm_d, lm_p))
										else:
											lm8[lm_rot] = (lm_d, lm_p)
											lm_rot = (lm_rot + 1) % lm_cap
									lm_q = None
						if lm_q or lm8_pend:
							_do_med = False
					if _do_med:
						if sp_chk:
							if num_drones() >= 8:
								sp_chk = False
							elif get_time() >= sp_t:
								MZ_CUR = cur
								return 4
						if med_st:
							if cur == home:
								if med_st < 2:
									if g_now >= _g20:
										med_st = 0
								if med_st == 1:
									_ad = MZ_ADJ
									med_home_s = 0
									_ok_h = True
									med_cands = []
									_mc2 = []
									for _v in own:
										if _v in paths:
											_p0, _r0, _lv = paths[_v]
											med_home_s += _lv
											if _v != home:
												_dv = len(_ad[_v])
												if _dv >= 3:
													med_cands.append(_v)
												elif _dv == 2:
													_mc2.append(_v)
										else:
											_ok_h = False
											break
									if _ok_h:
										if _mc2:
											med_cands += _mc2
										med_ci = 0
										med_q = None
										med_best_v = home
										med_best_s = med_home_s
										med_st = 2
									else:
										med_st = 0
								if med_st == 2:
									_ad = MZ_ADJ
									_intr = False
									_med_chg = False
									_own_m1 = len(own) - 1
									_mc_n = len(med_cands)
									_t1 = {t: 1}
									_m_cont = not is_m2 and MZ_FULL and not chk_md and not sp_chk
									while med_ci < _mc_n:
										_pruned = False
										if not med_q:
											med_v0 = med_cands[med_ci]
											med_par = {med_v0: 0}
											med_lb = _own_m1
											med_rem = _own_m1
											if med_lb >= med_best_s:
												_pruned = True
											elif is_m2:
												med_q = None
												for _y in _ad[med_v0]:
													med_par[_y] = med_v0
													med_q = (_y, med_q)
													if _y in own:
														med_rem -= 1
												if med_rem:
													med_lb += med_rem
													if med_lb >= med_best_s:
														_pruned = True
												else:
													med_q = None
												med_nq2 = None
											else:
												med_q = (med_v0, None)
												med_nq2 = None
										if not _pruned:
											if is_m2:
												while med_q:
													_t3 = measure()
													if _t3 not in _t1:
														pref_t = _t3
														_intr = True
														break
													while med_q:
														_x, med_q = med_q
														for _y in _ad[_x]:
															if _y not in med_par:
																med_par[_y] = _x
																med_nq2 = (_y, med_nq2)
																if _y in own:
																	med_rem -= 1
																	if not med_rem:
																		med_q = None
																		break
													if not med_rem:
														break
													med_lb += med_rem
													if med_lb >= med_best_s:
														_pruned = True
														break
													med_q = med_nq2
													med_nq2 = None
											else:
												while med_q:
													while med_q:
														_t3 = measure()
														if _t3 not in _t1:
															if _m_cont and _t3 and _t3 not in own_t and _t3 not in race_p:
																t = _t3
																_t1 = {_t3: 1}
																_med_chg = True
															else:
																pref_t = _t3
																_intr = True
																break
														_x, med_q = med_q
														for _y in _ad[_x]:
															if _y not in med_par:
																med_par[_y] = _x
																med_nq2 = (_y, med_nq2)
																if _y in own:
																	med_rem -= 1
													if _intr:
														break
													if not med_rem:
														break
													med_lb += med_rem
													if med_lb >= med_best_s:
														_pruned = True
														break
													med_q = med_nq2
													med_nq2 = None
											if _intr:
												break
										ap_p[med_v0] = med_par
										if not _pruned:
											if not med_rem:
												if med_lb < med_best_s:
													med_best_s = med_lb
													med_best_v = med_v0
										med_q = None
										med_ci += 1
									if _intr:
										continue
									if _med_chg:
										pref_t = t
										continue
									_min_g = len(own) // 5
									if not is_m2:
										_min_g = len(own) // 10
									if _min_g < 1:
										_min_g = 1
									if med_best_v != home and med_best_v in paths and med_home_s - med_best_s >= _min_g:
										med_np = {med_best_v: ([], None, 0)}
										if not is_m2:
											med_fp = {(med_best_v % n, med_best_v // n): (med_best_v, [], None)}
											med_rp = {}
										med_nq = [med_best_v]
										med_ni = 0
										med_st = 3
									else:
										med_st = 0
								if med_st == 3:
									_ad = MZ_ADJ
									_mr = _rbfs
									if not MZ_FULL and (not is_m2 or len(own) < MZ_PRX):
										_mr = 999
									_intr = False
									_med_chg = False
									if med_ni:
										med_nq = med_nq[med_ni:]
										med_ni = 0
									_m3i = True
									_t1 = {t: 1}
									for _x in med_nq:
										if _m3i:
											_t3 = measure()
											if _t3 not in _t1:
												pref_t = _t3
												_intr = True
												break
										_m3i = not _m3i
										med_ni += 1
										_px, _rx, _lpx = med_np[_x]
										if _lpx >= _mr:
											if _x not in own:
												continue
										_lpx1 = _lpx + 1
										for _y in _ad[_x]:
											if _y not in med_np:
												_fd, _rd = d2mv[_y - _x]
												_py = _px + [_fd]
												_ry = (_rd, _x, _rx)
												med_np[_y] = (_py, _ry, _lpx1)
												if not is_m2:
													if _y in own:
														if _lpx < 11:
															med_fp[(_y % n, _y // n)] = (_y, _py, _ry)
													elif _lpx < race:
														med_rp[(_y % n, _y // n)] = _py
												med_nq.append(_y)
									if _intr:
										continue
									if _med_chg:
										pref_t = t
										continue
									med_st = 4
								if med_st == 4:
									if med_best_v in paths and measure() == t:
										_wp, _wr0, _wl0 = paths[med_best_v]
										_ab = False
										for _d in _wp:
											move(_d)
											_t2 = measure()
											if _t2 == None or _t2 in own_t:
												if _t2 in own_t:
													pref_t = _t2
												_ab = True
												break
											if chk_md and max_drones() > MZ_MD:
												_ab = True
												break
										if _ab:
											cur = get_pos_x() + get_pos_y() * n
										else:
											cur = med_best_v
										home = med_best_v
										hx = home % n
										hy = home // n
										MZ_PARK = home
										paths = med_np
										MZ_PATH = paths
										if not is_m2:
											fast_p = med_fp
											race_p = med_rp
										med_st = 0
										med_cnt += 1
										if med_cnt >= 12:
											_can_med = False
										continue
									elif not (med_best_v in paths):
										med_st = 0

					if _hp12:
						if cur == home:
							if not MZ_LAZY:
								if not pend_wk:
									_hgot = False
									if home in prb:
										_hpr = prb[home]
										for _hd in _hpr:
											if can_move(_hd):
												mz_open_dirs(home, _hpr, prb, _tm, MZ_ADJ, MZ_ADJ[home])
												_hgot = True
												break
									elif mz_try_cell(home, prb, _tm, n, n1, nn_n):
										_hgot = True
									if _hgot:
										if not med_st and _can_med:
											med_st = 1
										_pr = mz_relax_bfs([home], paths, race, own_t, d2mv, fast_p, race_p)
										if _pr != None:
											pend_wk.append(home)
											pref_t = _pr
											continue
		if not go_for:
			if MZ_FULL:
				lt_p = t
				_lt1 = {lt_p: 1}
				if chk_md:
					t = measure()
					if buy_md:
						while num_items(I_GOLD) < MZ_BUY:
							if t not in _lt1:
								break
							t = measure()
							if t not in _lt1:
								break
							t = measure()
						if num_items(I_GOLD) >= MZ_BUY:
							unlock(U_MF)
							MZ_CUR = cur
							return 3
					else:
						while max_drones() <= MZ_MD:
							if t not in _lt1:
								break
							t = measure()
							if t not in _lt1:
								break
							t = measure()
						if max_drones() > MZ_MD:
							MZ_CUR = cur
							return 3
					if cur == home:
						_cfr = True
					else:
						pref_t = t
						continue
				elif cur == home:
					if is_m2:
						t = measure()
						while t in _lt1:
							t = measure()
						if t in own_t:
							_c0 = own_t[t]
							if _c0 in paths:
								c = _c0
								_fpk, _frp, _fl0 = paths[_c0]
								for _d in _fpk:
									move(_d)
								if g_now >= goal_h4:
									_hr = mz_try_harv(goal_h, goal)
									if _hr < 2:
										cur = c
										if not _hr:
											return 0
										continue
								_fok = use_item(I_WS, cost)
								_did_f = True
							else:
								pref_t = t
								continue
						else:
							pref_t = t
							continue
					else:
						_can_stay = False
						if not sp_chk:
							if not MZ_LAZY:
								if not pend_wk:
									if not med_st:
										if home in prb:
											_hp0 = prb[home]
											_can_stay = True
						t = measure()
						while True:
							while t in _lt1:
								t = measure()
							if t in fast_p:
								c, _fpk, _frp = fast_p[t]
								for _d in _fpk:
									move(_d)
								if g_now >= goal_h4:
									_hr = mz_try_harv(goal_h, goal)
									if _hr < 2:
										cur = c
										if not _hr:
											return 0
										break
								_fok = use_item(I_WS, cost)
								_did_f = True
								break
							if t in race_p:
								if g_now < lim_h4:
									_rab, _rat, _rok = mz_do_race(race_p[t], t, cost)
									_did_r = True
									break
							if _can_stay:
								if t:
									if t not in own_t:
										g_now += per
										if g_now < _gmin4:
											_hb = False
											for _d0 in _hp0:
												if can_move(_d0):
													_hb = True
													break
											if not _hb:
												_lt1 = {t: 1}
												t = measure()
												continue
							pref_t = t
							break
						if not _did_f:
							if not _did_r:
								continue
				else:
					t = measure()
					while t in _lt1:
						t = measure()
					pref_t = t
					continue
			elif c in known:
				deadline = seen + MZ_RESCUE
				is_early = seen < _up_e
				_is_w2 = False
				if not is_m2 and cur == home and c in paths and w2g_tried != c:
					_p0, _r0, _lp2 = paths[c]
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
				if is_early:
					deadline = seen + MZ_RESCUE_E
				elif is_m4 and not _is_w2:
					if c in paths:
						_p0, _r0, _rd = paths[c]
					else:
						_rd = abs(cur % n - tx) + abs(cur // n - ty)
					if _rd > 12:
						_rd = 12
					deadline = seen + 0.55 + 0.04 * _rd
				lt_p = t
				_lt1 = {lt_p: 1}
				if chk_md:
					if mz_wait_md(_lt1, deadline, buy_md, cur):
						return 3
					go_for = measure() in _lt1
					if go_for and not _is_w2 and MZ_ADOPT > 0 and not is_early and (not is_m4 or seen >= _up_75) and c in MZ_ADJ:
						adopt = c
				elif cur == home:
					_chg = False
					t = measure()
					while True:
						if t not in _lt1:
							_chg = True
							break
						t = measure()
						if t not in _lt1:
							_chg = True
							break
						t = measure()
						if t not in _lt1:
							_chg = True
							break
						t = measure()
						if t not in _lt1:
							_chg = True
							break
						if get_time() >= deadline:
							break
						t = measure()
					if _chg:
						if not is_m2:
							_cfr = True
						else:
							pref_t = t
							continue
					else:
						go_for = True
						if not _is_w2 and MZ_ADOPT > 0 and not is_early and (not is_m4 or seen >= _up_75) and c in MZ_ADJ:
							adopt = c
				else:
					while measure() in _lt1 and get_time() < deadline:
						continue
					go_for = measure() in _lt1
					if go_for and not _is_w2 and MZ_ADOPT > 0 and not is_early and (not is_m4 or seen >= _up_75) and c in MZ_ADJ:
						adopt = c
			else:
				_do_lost = False
				_in_sec = False
				if MZ_LOST > 0:
					if _sx0 <= tx <= _sx1:
						if _sy0 <= ty <= _sy1:
							_in_sec = True
							_do_lost = True
					if not _do_lost:
						if is_m4:
							if seen >= _up_35:
								if (c + n) in known:
									_do_lost = True
								elif (c - n) in known:
									_do_lost = True
								elif tx < n1:
									if (c + 1) in known:
										_do_lost = True
								if not _do_lost:
									if tx:
										if (c - 1) in known:
											_do_lost = True
				if _do_lost:
					_lw = MZ_LOST
					if is_m4 and seen >= _up_35:
						if _in_sec:
							_lw = 0.65
						else:
							_lw = 1.1
					deadline = seen + _lw
					lt_p = t
					_lt1 = {lt_p: 1}
					_lgo = False
					if chk_md:
						if mz_wait_md(_lt1, deadline, buy_md, cur):
							return 3
						_lgo = measure() in _lt1
					elif cur == home:
						_chg = False
						t = measure()
						while True:
							if t not in _lt1:
								_chg = True
								break
							t = measure()
							if t not in _lt1:
								_chg = True
								break
							t = measure()
							if t not in _lt1:
								_chg = True
								break
							t = measure()
							if t not in _lt1:
								_chg = True
								break
							if get_time() >= deadline:
								break
							t = measure()
						if _chg:
							if not is_m2:
								_cfr = True
							else:
								pref_t = t
								continue
						else:
							_lgo = True
					else:
						while measure() in _lt1 and get_time() < deadline:
							continue
						_lgo = measure() in _lt1
					if _lgo:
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
									_pre = None
									_rp_m = {North: South, East: West, South: North, West: East}
									_pbv, _rbv, _lbv = paths[_bv]
									for _pk in _pbv:
										if measure() not in _lt1:
											break
										move(_pk)
										_pre = (_rp_m[_pk], _pre)
								else:
									mz_walk(cur, _bv, 9999)
									_used_w = True
						x = get_pos_x() + get_pos_y() * n
						p = mz_seek(c, True)
						if get_pos_x() + get_pos_y() * n == c:
							use_item(I_WS, cost)
							if x in known:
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
									if y not in adj[x]:
										adj[x].append(y)
										adj[y].append(x)
									own[y] = True
									own_t[(y % n, y // n)] = y
									if x in paths:
										_px0, _rx0, _lx0 = paths[x]
										_lx1 = _lx0 + 1
										_su = y not in paths
										if not _su:
											_p0, _r0, _ly0 = paths[y]
											_su = _lx1 < _ly0
										if _su:
											paths[y] = (_px0 + [dirs[k]], (rdirs[k], x, _rx0), _lx1)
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
										adj[x].append(y)
										adj[y] = [x]
										own[y] = True
										own_t[(y % n, y // n)] = y
										if x in paths:
											_px0, _rx0, _lx0 = paths[x]
											paths[y] = (_px0 + [dirs[k]], (rdirs[k], x, _rx0), _lx0 + 1)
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
								if not is_m2:
									race_p = {}
								if not med_st and _can_med:
									med_st = 1
						for _k in p[::-1]:
							move(rdirs[_k])
						if is_m4:
							if _pre != None:
								while _pre:
									_mv, _pre = _pre
									move(_mv)
							elif _used_w:
								mz_walk(_bv, cur, 9999)
				else:
					lt_p = t
					_lt1 = {lt_p: 1}
					if chk_md:
						if buy_md:
							while measure() in _lt1 and num_items(I_GOLD) < MZ_BUY:
								continue
						else:
							while measure() in _lt1 and max_drones() <= MZ_MD:
								continue
						continue
					elif cur == home:
						t = measure()
						while t in _lt1:
							t = measure()
						if not is_m2:
							_cfr = True
						else:
							pref_t = t
							continue
					else:
						t = measure()
						while t in _lt1:
							t = measure()
						pref_t = t
						continue
		if _cfr:
			if t in fast_p:
				c, _fpk, _frp = fast_p[t]
				for _d in _fpk:
					move(_d)
				if g_now >= goal_h4:
					_hr = mz_try_harv(goal_h, goal)
					if _hr < 2:
						cur = c
						if not _hr:
							return 0
						continue
				_fok = use_item(I_WS, cost)
				_did_f = True
			elif t in race_p:
				if g_now < lim_h4:
					_rab, _rat, _rok = mz_do_race(race_p[t], t, cost)
					_did_r = True
				else:
					pref_t = t
					continue
			else:
				pref_t = t
				continue
		if _did_r:
			cur = get_pos_x() + get_pos_y() * n
			if not _rab:
				if _rok:
					g_now += per
					_pno = None
					last = -1
					_rnt = measure()
					if _rnt in own_t:
						pref_t = _rnt
						continue
					_rat = _rnt
			if _rat in own_t:
				pref_t = _rat
			elif cur != home and cur in paths:
				_p0, _rrp, _l0 = paths[cur]
				cur, _rwk, _ow0 = mz_wh_ab(cur, own_t, prb, _tm, _rrp, n, n1, nn_n)
				if _ow0:
					pref_t = _ow0
				if _rwk:
					if not med_st and _can_med:
						med_st = 1
					pend_wk += _rwk
					MZ_SC = True
			continue
		if _did_f or go_for:
			_wh_r = None
			_has_wh = False
			if _did_f:
				cur = c
				if _fok:
					g_now += per
					_pno = None
					last = -1
					if chk_md:
						if buy_md and num_items(I_GOLD) >= MZ_BUY:
							unlock(U_MF)
							MZ_CUR = cur
							return 3
						if max_drones() > MZ_MD:
							MZ_CUR = cur
							return 3
					nt = measure()
					if nt in own_t:
						_cg = False
						if c in prb:
							_cpr = prb[c]
							for _cd in _cpr:
								if can_move(_cd):
									mz_open_dirs(c, _cpr, prb, _tm, MZ_ADJ, MZ_ADJ[c])
									_cg = True
									break
						elif mz_try_cell(c, prb, _tm, n, n1, nn_n):
							_cg = True
						if _cg:
							pend_wk.append(c)
							if not med_st and _can_med:
								med_st = 1
							MZ_SC = True
						pref_t = nt
						continue
				else:
					nt = -1
					if mz_endh(lim, cost):
						MZ_CUR = cur
						return 2
				_wh_r = _frp
				_has_wh = True
			else:
				aborted = False
				abt_t = None
				if adj_k >= 0:
					move(dirs[adj_k])
					adj = MZ_ADJ
					if not (c in known):
						known[c] = known[cur] + 1
						MZ_PD[c] = adj_k
					if cur in adj and c not in adj[cur]:
						adj[cur].append(c)
						if c in adj:
							adj[c].append(cur)
						else:
							adj[c] = [cur]
						if cur in paths and not (c in paths):
							_pc0, _rc0, _lc0 = paths[cur]
							if _lc0 < race:
								paths[c] = (_pc0 + [dirs[adj_k]], (rdirs[adj_k], cur, _rc0), _lc0 + 1)
					prev_cur = cur
					cur = c
				elif cur == home and c in paths:
					_gms = False
					_t1 = {t: 1}
					_pc1, _rc1, _lc1 = paths[c]
					for _d in _pc1:
						if _gms:
							t2 = measure()
							if t2 not in _t1:
								aborted = True
								abt_t = t2
								break
						move(_d)
						_gms = True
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
						_p0, _rrp, _l0 = paths[cur]
						cur, wk, _ow0 = mz_wh_ab(cur, own_t, prb, _tm, _rrp, n, n1, nn_n)
						if _ow0:
							pref_t = _ow0
						if wk:
							if not med_st and _can_med:
								med_st = 1
							pend_wk += wk
							MZ_SC = True
					continue
				if g_now >= goal_h8:
					_hr = mz_try_harv(goal_h, goal)
					if _hr < 2:
						if not _hr:
							return 0
						continue
				ok = use_item(I_WS, cost)
				if ok:
					g_now += per
					_pno = None
					last = -1
				if ok and adopt >= 0:
					mz_adopt(adopt)
					_can_med = len(own) >= 4 and med_cnt < 12
					MZ_LAZY = True
					lp_q = None
					if not is_m2:
						race_p = {}
					if not med_st and _can_med:
						med_st = 1
					for ox_i in own:
						ot_k = (ox_i % n, ox_i // n)
						if not (ot_k in own_t):
							own_t[ot_k] = ox_i
					adopt = -1
				if not ok:
					if mz_endh(lim, cost):
						MZ_CUR = cur
						return 2
				nt = -1
				if ok:
					nt = measure()
					if nt in own_t:
						pref_t = nt
						continue
				if adj_k >= 0 and not (c in paths):
					move(rdirs[adj_k])
					cur = prev_cur
				elif c in paths:
					_p0, _wh_r, _l0 = paths[c]
					_has_wh = True
				else:
					mz_walk(cur, home, 9999)
					cur = home
			if _has_wh:
				x, wk, brk, _ow2 = mz_wh_prb(c, _wh_r, nt, own_t, prb, _tm, n, n1, nn_n)
				if _ow2:
					pref_t = _ow2
				if wk:
					if not med_st and _can_med:
						med_st = 1
					if is_m2:
						lm8_pend.append(wk[-1])
					if brk or (measure() in own_t):
						pend_wk += wk
						MZ_SC = True
					else:
						_pr = mz_relax_bfs(wk, paths, _rbfs, own_t, d2mv, fast_p, race_p)
						if _pr:
							pend_wk += wk
							pref_t = _pr
				cur = x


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


def col_ab(a, b, n):
	a()
	move(North)
	b()
	move(North)
	a()
	move(North)
	b()
	if n == 6:
		move(North)
		a()
		move(North)
		b()

COL_J = {E_GRASS: tg, E_TREE: tt, E_BUSH: tb, E_CAR: tc}
CI_4 = ((0, True), (1, False), (2, False), (3, False))
CI_6 = ((0, True), (1, False), (2, True), (3, False), (4, True), (5, False))


def mixed_round(need, pi=-1):
	global LPS
	_md = drones()
	if _md == 1:
		mixed_job(0, 1, need, (False, False, LPS, pi))
		LPS = None
	else:
		global SUN_MIX_DONE
		if SUN_MIX_DONE:
			SUN_MIX_DONE = False
			return
		LPS = spawn_node(0, _md, _md, (mixed_job, need, (False, False, LPS, pi)))


# ---- polyculture farm ----------------------------------------------------------------------------
# Crops grow on the cells where (x + y) is even, servants on the odd cells. A crop's companion
# wish is claimed when it is planted: an odd cell in the drone's own columns that nobody else has
# claimed for another type. A wish that cannot be claimed is rerolled (cut and replant). Servant
# cells are made into the wished type when the drone passes them, which is always before the crop
# is cut again. Free servant cells stay grass and give hay.





def mz_park():
	global MZ_PARK
	global MZ_PATH
	global MZ_LAZY
	own = MZ_OWN
	root = MZ_ROOT
	cn = MZ_CNT
	pb = root
	no = len(own)
	if cn:
		if root in cn:
			if cn[root] == no:
				half = no // 2
				ord_l = MZ_ORD
				if len(ord_l) == no:
					for x in ord_l:
						if cn[x] > half:
							pb = x
				else:
					dp = MZ_DP
					pdp = dp[root]
					for x in own:
						if cn[x] > half:
							dx = dp[x]
							if dx > pdp:
								pdp = dx
								pb = x
	MZ_PARK = pb
	MZ_LAZY = True
	MZ_PATH = {}





# ---- weird substance before cactus ------------------------------------------------------------
# Trees on one checkerboard colour, grass on the other. Plus shapes centred where (x + 2y) % 5 == 0
# tile the field, so one weird substance per centre turns every plant weird once a pass; a weird
# plant gives half its yield as weird substance. Fertilizer starts it off (it only marks its own
# cell).

def e_ws_g0(wst, gnb, gn4):
	if gn4:
		t0, t1, t2, t3 = gnb
		_ok = wst[t0] + wst[t1] + wst[t2] + wst[t3] <= 1
	else:
		t0, t1, t2 = gnb
		_ok = not (wst[t0] + wst[t1] + wst[t2])
	if _ok:
		if not get_entity_type():
			if get_ground_type() == G_SOIL:
				till()
		if get_entity_type():
			if use_item(I_WS):
				for t in gnb:
					wst[t] = not wst[t]

def e_ws_gtog(wst, gnb, gn4):
	if gn4:
		t0, t1, t2, t3 = gnb
		if wst[t0] + wst[t1] + wst[t2] + wst[t3] <= 1:
			if use_item(I_WS):
				wst[t0] = not wst[t0]
				wst[t1] = not wst[t1]
				wst[t2] = not wst[t2]
				wst[t3] = not wst[t3]
	else:
		t0, t1, t2 = gnb
		if not (wst[t0] + wst[t1] + wst[t2]):
			if use_item(I_WS):
				wst[t0] = not wst[t0]
				wst[t1] = not wst[t1]
				wst[t2] = not wst[t2]

def wsub_job(i, d, goal, b):
	n = get_world_size()
	if d == 1:
		if num_items(I_WS) >= goal:
			return 0
		x = get_pos_x()
		y = get_pos_y()
		tp = (x + y) % 2
		_st_t = get_entity_type() == E_TREE
		if not _st_t:
			tp = 1 - tp
		if not tp:
			gctrs = {8: ((7, 9, 2, 14), 1), 17: ((16, 11, 23), 0), 25: ((24, 26, 19, 31), 1), 34: ((33, 35, 28), 0)}
		else:
			gctrs = {9: ((8, 10, 3, 15), 1), 12: ((13, 6, 18), 0), 28: ((27, 29, 22, 34), 1), 31: ((30, 32, 25), 0)}
		wst = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
		_n6 = (1, 2, 3, 4, 5, 0)
		_y6 = (0, 6, 12, 18, 24, 30)
		_w3_need = num_unlocked(Unlocks.Watering) < 3
		_h0 = []
		_h1 = []
		_halves = (_h0, _h1)
		_g0 = None
		if not _st_t:
			_gi0 = x + _y6[y]
			if _gi0 in gctrs:
				_g0 = gctrs[_gi0]
			else:
				_g0 = (None, 0)
			y = _n6[y]
		_k9 = (1, 1, 0, 1, 1, 0, 1, 1, 0)
		for _hf in _halves:
			for _k in _k9:
				_ti = x + _y6[y]
				if _k:
					_tm = North
					y = _n6[y]
					_gi = x + _y6[y]
					_gm = North
					y = _n6[y]
				elif _st_t:
					_tm = North
					y = _n6[y]
					_gi = x + _y6[y]
					_gm = East
					x = _n6[x]
				else:
					_tm = East
					x = _n6[x]
					_gi = x + _y6[y]
					_gm = North
					y = _n6[y]
				if _gi in gctrs:
					_nb, _n4 = gctrs[_gi]
				else:
					_nb = None
					_n4 = 0
				_hf.append((_ti, _tm, _gm, _nb, _n4))
		_mg = (5 * LVL_M[num_unlocked(U_GRASS)]) // 2
		_mt = (25 * LVL_M[num_unlocked(U_TREES)]) // 2
		_g_g = goal - _mg
		_g_half = goal - 9 * (_mt + _mg)
		_chk_l1 = num_items(I_WS) >= goal - 18 * (_mt + _mg)
		if _g0:
			gnb, gn4 = _g0
			if gnb:
				e_ws_g0(wst, gnb, gn4)
			if can_harvest():
				harvest()
				if _chk_l1:
					if num_items(I_WS) >= goal:
						return 0
			if get_ground_type() == G_SOIL:
				till()
			move(North)
		for _hf in _halves:
			for idx, _mv, gmv, gnb, gn4 in _hf:
				if can_harvest():
					if get_entity_type() == E_TREE:
						if wst[idx]:
							wst[idx] = 0
						else:
							if not use_item(I_WS):
								use_item(I_FRT)
						harvest()
						if _w3_need:
							if unlock(Unlocks.Watering):
								_w3_need = False
						if _chk_l1:
							if num_items(I_WS) >= goal:
								return 0
					else:
						harvest()
						wst[idx] = 0
					plant(E_TREE)
					if get_water() < 0.01:
						use_item(I_WAT)
				else:
					e = get_entity_type()
					if e != E_TREE:
						if e:
							harvest()
						plant(E_TREE)
						if get_water() < 0.01:
							use_item(I_WAT)
						wst[idx] = 0
				move(_mv)
				if gnb:
					e_ws_g0(wst, gnb, gn4)
				if can_harvest():
					harvest()
					if _chk_l1:
						if num_items(I_WS) >= goal:
							return 0
				if get_ground_type() == G_SOIL:
					till()
				move(gmv)
		while True:
			for _hf in _halves:
				_ws = num_items(I_WS)
				if _ws < _g_half:
					for idx, _mv, gmv, gnb, gn4 in _hf:
						if can_harvest():
							if wst[idx]:
								wst[idx] = 0
							else:
								if not use_item(I_WS):
									use_item(I_FRT)
							harvest()
							if _w3_need:
								if unlock(Unlocks.Watering):
									_w3_need = False
							plant(E_TREE)
						move(_mv)
						if gnb:
							e_ws_gtog(wst, gnb, gn4)
						harvest()
						move(gmv)
				else:
					_chk_g = _ws >= _g_g
					for idx, _mv, gmv, gnb, gn4 in _hf:
						if can_harvest():
							if wst[idx]:
								wst[idx] = 0
							else:
								if not use_item(I_WS):
									use_item(I_FRT)
							harvest()
							if _w3_need:
								if unlock(Unlocks.Watering):
									_w3_need = False
							_ws = num_items(I_WS)
							if _ws >= _g_g:
								if _ws >= goal:
									return 0
								_chk_g = True
							plant(E_TREE)
						move(_mv)
						if gnb:
							e_ws_gtog(wst, gnb, gn4)
						harvest()
						if _chk_g:
							if num_items(I_WS) >= goal:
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
	if n == 8:
		_mn = (1, 1, 1, 1, 1, 1, 1, 0)
	elif n == 6:
		_mn = (1, 1, 1, 1, 1, 0)
	else:
		_mn = []
		for _q in range(n - 1):
			_mn.append(1)
		_mn.append(0)
	lap = 0
	g16 = goal - 16
	while num_items(I_WS) < goal:
		if WS_L0 and lap:
			return 0
		for x in cols:
			if num_items(I_WS) >= goal:
				return 0
			if get_pos_x() != x:
				go_n(x, get_pos_y(), n)
			_par = (x + get_pos_y()) % 2 == 0
			for _mv in _mn:
				ws = num_items(I_WS)
				if ws >= goal:
					return 0
				e = get_entity_type()
				if e:
					if can_harvest():
						if e == E_TREE or ws >= g16:
							if ws:
								use_item(I_WS)
							elif num_items(I_FRT):
								use_item(I_FRT)
							harvest()
							if num_items(I_WS) >= goal:
								return 0
							if lap:
								if _par:
									plant(E_TREE)
						elif e == E_CAR or e == E_GRASS or e == E_BUSH:
							harvest()
							if lap:
								if _par:
									plant(E_TREE)
						elif lap:
							if _par:
								harvest()
								plant(E_TREE)
					elif lap:
						if _par:
							if e != E_TREE:
								harvest()
								plant(E_TREE)
				elif lap:
					if _par:
						plant(E_TREE)
				if _mv:
					move(North)
					_par = not _par
		lap += 1
	return 0


def weird_round(goal):
	all_drones_v(wsub_job, goal, 0)


# ---- power -------------------------------------------------------------------------------------







def power_round():
	_ws = get_world_size()
	n = _ws * _ws
	if max_drones() == 1:
		if n >= 12:
			if n >= 36 and num_items(I_CAR) < n:
				carrots_for(n)
			power_mini()
		return
	if num_items(I_CAR) < n and SUN_RES == None:
		global LP_PW
		_lp = LP_PW
		LP_PW = 0
		carrots_for(n)
		LP_PW = _lp
		if num_items(I_CAR) < n:
			return
	power_round2(n)


WS_L0 = False
SUN_RT = None
# Megafarm 2's weird trees left short after one weird lap: fresh weird trees on these lattice tree
# cells (wet ones first), planted before the power round's sunflowers and cut in their growth wait
SUN_RTC = (((1, 1), (1, 3), (1, 5), (3, 1), (3, 3), (3, 5), (0, 0), (0, 4), (2, 0), (2, 4), (1, 7), (3, 7)), ((5, 1), (5, 3), (5, 5), (4, 0), (4, 4), (7, 1), (7, 3), (7, 5), (6, 0), (6, 4), (5, 7), (7, 7)))
# the last power round (nothing else needs water after it): water by petal count, see sun_water
# the snake's neighbour tables are built during a power round's wait for its flowers
# the cut drones' schedule counts actions at their exact length (-3.4 s ± 0.9 on 64 seeds against
# 1.04, faster on 44 of 64; 0.96 and 1.02 both slower)
# a sunflower's petals are drawn anew at every planting: in the last power round (carrots to
# spare) one planted with fewer than SUN_MINP is cut at once (not grown: nothing lost but its
# seed) and planted again, so the round has fewer petal levels and fewer passes of its drones.
# Earlier rounds do not: the extra plantings cost them what the passes save.
# carrots a round leaves alone when it plants again




SUN_DXT = {4: (0, 1, 2, 1), 6: (0, 1, 2, 3, 2, 1), 8: (0, 1, 2, 3, 4, 3, 2, 1), 12: (0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1), 16: (0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1)}
def sun_near(a, b, s, m):
	return min((a - s) % m, (s - a) % m) < min((b - s) % m, (s - b) % m)

def sun_plant2(i, d, wet, b):
	n = get_world_size()
	w = n
	by = (None, None, None, None, None, None, None, [], [], [], [], [], [], [], [], [])
	by_mt = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	ready = 0
	_need_rd = SUN_TARGET > 0
	gm = 8.1
	_c4 = n == 8 and d == 4 and num_unlocked(Unlocks.Carrots) < 4
	_c3 = n == 16 and d == 16 and num_unlocked(U_CAC) < 3
	_pa = 1
	if _c4 or _c3:
		_pa = 2
		gm = 8.4
	elif num_unlocked(Unlocks.Mazes) >= 4:
		gm = 8.4
	is_blk = d >= 16 or PK_CHAIN > 0
	cl = []
	if is_blk:
		_bi, x0, x1, y0, y1 = _blk_box(i, d, n, w)
		sx = get_pos_x()
		sy = get_pos_y()
		fx = i > 0 and sun_near(x1 - 1, x0, sx, w)
		fy = i > 0 and sun_near(y1 - 1, y0, sy, n)
		xr = range(x0, x1)
		_dxm = East
		if fx:
			xr = range(x1 - 1, x0 - 1, -1)
			_dxm = West
		k_col = 0
		_mv = None
		for x in xr:
			if (k_col % 2 == 0) != fy:
				for y in range(y0, y1):
					cl.append((x, y, _mv))
					_mv = North
			else:
				for y in range(y1 - 1, y0 - 1, -1):
					cl.append((x, y, _mv))
					_mv = South
			_mv = _dxm
			k_col += 1
		if b > 0 and len(cl) > b:
			cl = cl[:b]
		if wet[0] == 3 and wet[4] and b <= 5:
			# fertilized flowers on a plus inside the block: one weird substance at its centre
			# turns them all back (a weird flower gives half its power)
			cl = []
			_pc = ((1, 0), (1, 1), (1, 2), (2, 1), (0, 1))[:b]
			if b == 1:
				_pc = ((1, 1),)
			for lx, ly in _pc:
				if fx:
					lx = x1 - x0 - 1 - lx
				if fy:
					ly = y1 - y0 - 1 - ly
				cl.append((x0 + lx, y0 + ly, None))
			_fc = cl[1 % len(cl)]
			fz_c = (_fc[0], _fc[1])
	elif d <= w:
		cs = my_cols(i, d)
		x0 = cs[0]
		x1 = cs[-1]
		sx = get_pos_x()
		sy = get_pos_y()
		fx = (d == 2 and n == 8 and i == 1) or (i > 0 and min((x1 - sx) % w, (sx - x1) % w) < min((x0 - sx) % w, (sx - x0) % w))
		xr = range(x0, x1 + 1)
		_dxm = East
		if fx:
			xr = range(x1, x0 - 1, -1)
			_dxm = West
		k_col = 0
		_mv = None
		if i > 0:
			for x in xr:
				if k_col % 2 == 0:
					for _dy in range(n):
						cl.append((x, (sy + _dy) % n, _mv))
						_mv = North
				else:
					for _dy in range(n - 1, -1, -1):
						cl.append((x, (sy + _dy) % n, _mv))
						_mv = South
				_mv = _dxm
				k_col += 1
		elif d == 2 and n == 8:
			for y in range(7, -1, -1):
				if y % 2 == 1:
					for x in range(x0, x1 + 1):
						cl.append((x, y, _mv))
						_mv = East
				else:
					for x in range(x1, x0 - 1, -1):
						cl.append((x, y, _mv))
						_mv = West
				_mv = South
		else:
			for x in xr:
				if (x - x0) % 2 == 0:
					for y in range(n):
						cl.append((x, y, _mv))
						_mv = North
				else:
					for y in range(n - 1, -1, -1):
						cl.append((x, y, _mv))
						_mv = South
				_mv = _dxm
		if b > 0 and len(cl) > b:
			cl = cl[:b]
	act_p = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
	act_c = (act_p / 2) * 1.03
	if num_items(I_PWR) > 0:
		act_p = act_p / 2
	act_pm = act_p * 1.03
	_pa_t = _pa * act_pm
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
	mine = []
	_rs = {}
	_rl = []
	if SUN_RT != None and d == 2:
		_rl = SUN_RT[i]
		for _rx, _ry in _rl:
			_rs[(_rx, _ry)] = True
			go_n(_rx, _ry, n)
			_e = get_entity_type()
			if _e:
				if _e == E_TREE and can_harvest():
					use_item(I_WS)
				harvest()
			plant(E_TREE)
			use_item(I_WS)
			_iw = num_items(I_WAT)
			if _iw and get_water() < 0.2:
				use_item(I_WAT, min(_iw, 2))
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
		if _rs:
			if (x, y) in _rs:
				continue
		_e = get_entity_type()
		if _e != E_SUN:
			if get_ground_type() != G_SOIL:
				if _e:
					if _c4:
						if _e != E_GRASS or num_items(I_HAY) < 350:
							harvest()
					else:
						harvest()
				till()
			elif _e:
				harvest()
			plant(E_SUN)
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
						if num_items(I_WAT) >= k:
							use_item(I_WAT, k)
							w_cur = get_water()
			elif w0 == 2:
				ci -= 1
				if ci < 17:
					if m >= 11:
						if w_cur < 0.2:
							if num_items(I_WAT):
								use_item(I_WAT, 1)
								w_cur = get_water()
			if fz:
				if fz == 2:
					while m != None and m > 7 and m in mine:
						harvest()
						plant(E_SUN)
						m = measure()
					mine.append(m)
				if m:
					use_item(I_FRT)
					by[m].append((x, y, 0))
			else:
				t = get_time() + gm4 / (0.25 + w_cur)
				if _need_rd:
					if t > ready:
						ready = t
				by[m].append((x, y, t))
				if t > by_mt[m]:
					by_mt[m] = t
		else:
			if fz == 2:
				mine.append(m)
			t = get_time() + gm4 / (0.25 + w_cur)
			if t > ready:
				ready = t
	if fz:
		go_n(fz_c[0], fz_c[1], n)
		use_item(I_WS)
		t = get_time()
		ready = t
		for v in range(7, 16):
			_bv = by[v]
			by_mt[v] = t
			for j in range(len(_bv)):
				_bx, _by, _bt = _bv[j]
				_bv[j] = (_bx, _by, t)
		cl.append((fz_c[0], fz_c[1], None))
		if fz == 2:
			# every drone cuts its own flowers, one petal level per slot after the last toggle
			# (no plan, no new drones), then goes straight on to its start of the maze
			seq = []
			for v in range(15, 7, -1):
				for _bx, _by, _bt in by[v]:
					seq.append((v, _bx, _by))
			if seq:
				go_n(seq[0][1], seq[0][2], n)
			tw = get_time() + 1.5
			while num_items(I_WS) > FZ_W0 - d and get_time() < tw:
				continue
			t0 = get_time() + act_p * 1.5
			fd = act_p * 2.7
			for v, _bx, _by in seq:
				if v < 9:
					break
				go_n(_bx, _by, n)
				tv = t0 + (15 - v) * fd
				if get_time() > tv + fd - act_p * 0.6:
					# too late for this level's slot: cutting it now could come after a lower level
					continue
				while get_time() < tv:
					continue
				harvest()
			mz_life(_bi, SUN_MZ[0], SUN_MZ[1], SUN_MZ[2], t0 + 6 * fd + act_p * 5, SUN_MZ[3])
			return None
	cx, cy, _mv0 = cl[-1]
	for _rx, _ry in _rl:
		go_n(_rx, _ry, n)
		while get_entity_type() == E_TREE and not can_harvest():
			continue
		harvest()
		cx = _rx
		cy = _ry
	dxt = SUN_DXT[w]
	dyt = SUN_DXT[n]
	plan = []
	nz = []
	tot_i = 0
	last_xy = (0, 0)
	cur_est = get_time() + 0.1
	li = 0
	_pa_c = _pa * act_c
	for v in (15, 14, 13, 12, 11, 10, 9, 8, 7):
		left = by[v]
		nl = len(left)
		if not nl:
			plan.append(None)
		elif nl == 1:
			lx, ly, lt = left[0]
			dd = dxt[lx - cx] + dyt[ly - cy]
			arr = cur_est + dd * act_pm
			if lt > arr:
				arr = lt
			cur_est = arr + _pa_t
			cx = lx
			cy = ly
			last_xy = (lx, ly)
			plan.append((last_xy,))
			nz.append((li, 1, (i, dd * act_c + _pa_c, _pa_c, lt + _pa_t)))
			tot_i += 1
		else:
			route = []
			walk = 0
			work = nl * _pa
			rend = 0
			tot_i += nl
			_mt = by_mt[v]
			rem_l = nl - 1
			while rem_l:
				if cur_est >= _mt:
					bj = 0
					bd = 999
					j = 0
					for lx, ly, _lt in left:
						dd = dxt[lx - cx] + dyt[ly - cy]
						if dd < bd:
							bd = dd
							bj = j
							if dd == 1:
								if route:
									break
						j += 1
					lx, ly, lt = left.pop(bj)
					_bdt = bd * act_pm
					bf = cur_est + _bdt
				else:
					bj = 0
					bd = 999
					bf = 999999999
					bf_lo = 999999998
					bf_hi = 999999999
					j = 0
					for lx, ly, _lt in left:
						dd = dxt[lx - cx] + dyt[ly - cy]
						arr = cur_est + dd * act_pm
						if _lt > arr:
							arr = _lt
						if arr < bf_hi:
							if arr < bf_lo or dd < bd:
								bf = arr
								bf_lo = arr - 0.001
								bf_hi = arr + 0.001
								bd = dd
								bj = j
						j += 1
					lx, ly, lt = left.pop(bj)
					_bdt = bd * act_pm
				cur_est = bf + _pa_t
				_lt_p = lt + _pa_t
				if route:
					work += bd
					rend = rend + _bdt + _pa_t
					if _lt_p > rend:
						rend = _lt_p
				else:
					walk = bd
					rend = _lt_p
				route.append((lx, ly))
				cx = lx
				cy = ly
				rem_l -= 1
			lx, ly, lt = left[0]
			bd = dxt[lx - cx] + dyt[ly - cy]
			_bdt = bd * act_pm
			bf = cur_est + _bdt
			if lt > bf:
				bf = lt
			cur_est = bf + _pa_t
			work += bd
			rend = rend + _bdt + _pa_t
			_lt_p = lt + _pa_t
			if _lt_p > rend:
				rend = _lt_p
			last_xy = (lx, ly)
			route.append(last_xy)
			cx = lx
			cy = ly
			plan.append(route)
			_c2 = work * act_c
			nz.append((li, nl, (i, walk * act_c + _c2, _c2, rend)))
		li += 1
	return (plan, ready, nz, tot_i, last_xy)


def sun_wait(until, _pt, br_b):
	_tn = get_time()
	while _tn < until:
		if num_items(I_PWR) + _tn * br_b >= _pt:
			break
		_tn = get_time()
	return _tn

def sun_wc(st, _wcc, _wx, _wy, n):
	_wpos = (_wx, _wy)
	if st[_wpos] != 2:
		return False
	if _wcc == E_CAR and (num_items(I_HAY) < 32 or num_items(I_WOOD) < 32):
		return False
	go_n(_wx, _wy, n)
	if get_entity_type() == None and plant(_wcc):
		st[_wpos] = _wcc
	return True

def sun_wt_e():
	e = get_entity_type()
	while e == E_SUN:
		if can_harvest():
			return True
		e = get_entity_type()
	return False

def sun_cut2(i, d, a):
	n = get_world_size()
	plans, T, L_c, mz, P, t0_b, br_b = a
	plan = plans[i]
	t0_br = t0_b * br_b
	pw_off = 0.0
	_sn = SUN_NEXT != None and mz == None
	_plain = mz == None and SUN_NEXT == None
	_c4m = _plain and n == 8 and d == 4 and num_unlocked(Unlocks.Carrots) < 4
	_e6p = _plain and n == 8 and d == 4 and num_unlocked(U_PK) == 4 and num_unlocked(U_EXP) == 5
	if _c4m:
		_c4_sd = get_cost(E_CAR)[I_HAY]
	elif _e6p:
		_pk_sd = get_cost(E_PK)[I_CAR]
		cut_c = []
	if _sn:
		pre_car = []
		st = {}
		want = {}
		wait_comp = []
		for _wli in range(L_c):
			_wr = plan[_wli]
			if _wr != None:
				for _wxy in _wr:
					st[_wxy] = 1
	gx = GO_X[n]
	gy = GO_Y[n]
	px_c = get_pos_x()
	py_c = get_pos_y()
	for li in range(L_c):
		route = plan[li]
		if not route:
			continue
		until = T[li]
		pw_t = P[li]
		first_r = True
		for cx, cy in route:
			for _d in gx[cx - px_c]:
				move(_d)
			px_c = cx
			for _d in gy[cy - py_c]:
				move(_d)
			py_c = cy
			if first_r:
				first_r = False
				if li > 0:
					_tn = sun_wait(until, pw_t - pw_off + t0_br, br_b)
					if _tn >= until:
						if d >= 4:
							_pe = num_items(I_PWR) + (_tn - t0_b) * br_b
							if _pe < pw_t:
								pw_off = pw_t - _pe
				else:
					while get_time() < until:
						continue
			if _plain:
				if _e6p:
					if not sun_wt_e():
						continue
					harvest()
					cut_c.append((cx, cy))
				else:
					while not can_harvest():
						continue
					harvest()
					if _c4m:
						if (cx + cy) % 2 == 0:
							plant(E_TREE)
						elif num_items(I_HAY) >= _c4_sd and num_items(I_WOOD) >= _c4_sd:
							plant(E_CAR)
			else:
				if sun_wt_e():
					harvest()
					if _sn:
						_cpos = (cx, cy)
						st[_cpos] = 2
						_pc = None
						_in_w = _cpos in want
						if _in_w:
							_pc = want[_cpos]
						elif len(pre_car) < 8:
							_pc = E_CAR
						if _pc != None:
							if _pc != E_CAR or (num_items(I_HAY) >= 32 and num_items(I_WOOD) >= 32):
								if plant(_pc):
									if _in_w:
										st[_cpos] = _pc
									if _pc == E_CAR:
										_wv = get_water()
										_cp = get_companion()
										if not _in_w:
											st[_cpos] = 3
										pre_car.append((get_time() + 6.0 / (1.0 + 4.0 * _wv), cx, cy, _cp))
										if _cp:
											_cc, _tpos = _cp
											if _tpos in st:
												_ts = st[_tpos]
												if _ts == 1:
													if _tpos not in want:
														want[_tpos] = _cc
												elif _ts == 2:
													wait_comp.append((_cc, _tpos[0], _tpos[1]))
		if _e6p:
			if cut_c:
				_ex, _ey = cut_c.pop()
				if _ex == cx and _ey == cy:
					if num_items(I_CAR) >= _pk_sd:
						plant(E_PK)
				else:
					cut_c.append((_ex, _ey))
		if _sn and wait_comp:
			_nxl = li + 1
			while _nxl < L_c and plan[_nxl] == None:
				_nxl += 1
			_nu = T[_nxl] - 0.14
			_npt = P[_nxl] - pw_off + t0_br - 16
			while wait_comp:
				_nt = get_time()
				if _nt >= _nu or num_items(I_PWR) + _nt * br_b >= _npt:
					break
				_wcc, _wx, _wy = wait_comp.pop()
				if sun_wc(st, _wcc, _wx, _wy, n):
					cx = _wx
					cy = _wy
					px_c = _wx
					py_c = _wy
	if _sn:
		_pt = P[L_c] - pw_off + t0_br
		_tlc = T[L_c]
		_has_unb = False
		for li in range(L_c, 9):
			if plan[li] != None:
				_has_unb = True
				break
		while wait_comp:
			_wcc, _wx, _wy = wait_comp.pop()
			if sun_wc(st, _wcc, _wx, _wy, n):
				px_c = _wx
				py_c = _wy
		_need_m = True
		if pre_car:
			for _si in range(1, len(pre_car)):
				_cur = pre_car[_si]
				_sj = _si - 1
				while _sj >= 0 and pre_car[_sj][0] > _cur[0]:
					pre_car[_sj + 1] = pre_car[_sj]
					_sj -= 1
				pre_car[_sj + 1] = _cur
			_v0 = SUN_NEXT[2][I_CAR]
			_ccost = get_cost(E_CAR)
			_fl4 = _ccost[I_WOOD]
			_fl5 = _ccost[I_HAY]
			_cl = -1
			_work = []
			for _item in pre_car:
				_tr, _rx, _ry, _cp = _item
				if _cp and _cp[1] in st and st[_cp[1]] == _cp[0]:
					_cn = num_items(I_CAR)
					if _cn >= _v0 or _cn < _cl:
						_need_m = False
						break
					if CAR_STOP and _cn - 48 > _cl:
						_cl = _cn - 48
					go_n(_rx, _ry, n)
					if get_entity_type() == E_CAR:
						if can_harvest():
							harvest()
							if num_items(I_CAR) >= _v0:
								_need_m = False
								break
						else:
							_work.append(_item)
				else:
					_work.append(_item)
			for _pass in (0, 1, 2):
				if not _work or not _need_m:
					break
				_retry = []
				for _tr, _rx, _ry, _cp in _work:
					_cn = num_items(I_CAR)
					if _cn >= _v0 or _cn < _cl:
						_need_m = False
						break
					if CAR_STOP and _cn - 48 > _cl:
						_cl = _cn - 48
					_blk = False
					if _cp:
						_cc, (_qx, _qy) = _cp
						go_n(_qx, _qy, n)
						_e2 = get_entity_type()
						_do_pl = False
						if _e2 == E_CAR and _cc != E_CAR:
							if _pass < 2:
								_blk = True
						elif _e2 == E_SUN and _e2 != _cc:
							_tn = get_time()
							if _tn < _tlc and num_items(I_PWR) + _tn * br_b < _pt:
								if _pass < 2:
									_blk = True
								else:
									sun_wait(_tlc, _pt, br_b)
							if not _blk:
								harvest()
								_do_pl = True
						elif _e2 != _cc and _e2 != E_PK and _e2 != E_DP:
							if _e2 and _e2 != E_GRASS:
								harvest()
							_do_pl = True
						if _do_pl:
							pk_pl_c(_cc, _fl4, _fl5)
					if _blk:
						_retry.append((_tr, _rx, _ry, _cp))
						continue
					go_n(_rx, _ry, n)
					if get_entity_type() == E_CAR:
						while not can_harvest():
							_cn = num_items(I_CAR)
							if _cn >= _v0 or _cn < _cl:
								_need_m = False
								break
							if get_entity_type() != E_CAR:
								break
						if not _need_m:
							break
						if can_harvest() and get_entity_type() == E_CAR:
							harvest()
							if num_items(I_CAR) >= _v0:
								_need_m = False
								break
				_work = _retry
		if _has_unb:
			sun_wait(_tlc, _pt, br_b)
		if _need_m and num_items(I_CAR) < SUN_NEXT[2][I_CAR]:
			mixed_job(i, d, SUN_NEXT, (False, False))
		if PK_CHAIN > 0:
			pk_job(i, d, PK_CHAIN)
			if i == 0:
				global PK_CHAINED
				PK_CHAINED = True
		return None
	if _c4m and SUN_MIX != None:
		for li in range(L_c, 9):
			if plan[li] != None:
				sun_wait(T[L_c], P[L_c] - pw_off + t0_br, br_b)
				break
		_k0 = 0
		if py_c >= 4:
			_k0 = 1
		mixed_job(i, d, SUN_MIX, (False, False, ((_k0, False), (_k0, False), (_k0, False), (_k0, False)), SUN_PI))
		if i == 0:
			global SUN_MIX_DONE
			SUN_MIX_DONE = True
		return None
	if _e6p and PK_CHAIN > 0:
		_pt = P[L_c] - pw_off + t0_br
		_tlc = T[L_c]
		_tlc14 = _tlc - 0.14
		_pt24 = _pt - 24
		_tn = get_time()
		while _tn < _tlc:
			if num_items(I_PWR) + _tn * br_b >= _pt:
				break
			if cut_c:
				if _tn < _tlc14 and num_items(I_PWR) + _tn * br_b < _pt24:
					_ex, _ey = cut_c.pop()
					go_n(_ex, _ey, n)
					if num_items(I_CAR) >= _pk_sd:
						plant(E_PK)
			_tn = get_time()
		pk_job(i, d, PK_CHAIN)
		if i == 0:
			global PK_CHAINED
			PK_CHAINED = True
		return None
	if mz != None:
		if d <= 4:
			return mz_sun_exp(mz[0][i], mz[1], mz[2], mz[3], mz[4], mz[5])
		mz_life(mz[0][i], mz[1], mz[2], mz[3], mz[4], mz[5])
	return None


def sun_wet(n, d, ws):
	b = 0
	nf = n
	per_pw = 8 * LVL_M[num_unlocked(U_SUN)]
	if SUN_TARGET > 0:
		k = (SUN_TARGET - num_items(I_PWR) + d * 4) // per_pw + 10
		b = (k + d - 1) // d
		nf = min(n, b * d)
	w_av = num_items(I_WAT)
	if w_av <= 32 and d == 2:
		wet = [2]
	else:
		av = w_av
		u_cac = num_unlocked(U_CAC)
		if ws == 8 and d == 4:
			g_t = 2.4
			if num_unlocked(Unlocks.Carrots) < 4:
				g_t = 3.6
		elif ws == 12 and d == 4 and u_cac >= 2:
			g_t = 3.0
		elif ws == 12 and d == 4 and av >= 35:
			g_t = 1.62
		elif av >= nf * 0.8:
			g_t = 1.62
		elif av >= nf * 0.45:
			g_t = 2.15
			if ws >= 16 and u_cac < 3 and av < 190:
				g_t = 2.75
		elif av >= nf * 0.2:
			g_t = 2.9
		else:
			g_t = 3.8
		w_fl = 0.0
		u_dino = num_unlocked(Unlocks.Dinosaurs)
		if u_dino >= 5 and av >= nf * 3.5:
			w_fl = 1.0
		elif d >= 16 and u_dino == 0 and ws < 16 and av >= nf * 2.2:
			w_fl = 0.5
		fz = 0
		if w_fl == 1.0 and SUN_TARGET > 0 and d >= 16 and ws >= 16 and 0 < b and b <= 5 and num_items(I_FRT) >= b * d and num_items(I_WS) >= d:
			fz = 1
			global FZ_W0
			FZ_W0 = num_items(I_WS)
			if SUN_MZ != None and len(SUN_MZ[2]) == d and d == MZ_GXS * MZ_GXS and d >= 16:
				fz = 2
		wet = [3, g_t, 0, w_fl, fz]
	return (wet, b)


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
	_pl, ready, _nz, tot, _lx = r0
	plans = [_pl]
	lxs = [_lx]
	cnt = [0, 0, 0, 0, 0, 0, 0, 0, 0]
	b0, b1, b2, b3, b4, b5, b6, b7, b8 = [], [], [], [], [], [], [], [], []
	by_l = (b0, b1, b2, b3, b4, b5, b6, b7, b8)
	for li, _lc, _rec in _nz:
		cnt[li] = _lc
		by_l[li].append(_rec)
	c0, c1, c2, c3, c4, c5, c6, c7, c8 = cnt
	k = len(hs) - 1
	while k >= 0:
		_rp, _rr, (_r0, _r1, _r2, _r3, _r4, _r5, _r6, _r7, _r8), (_q0, _q1, _q2, _q3, _q4, _q5, _q6, _q7, _q8), _rt, _rlx = wait_for(hs[k])
		plans += _rp
		lxs += _rlx
		if _rr > ready:
			ready = _rr
		tot += _rt
		c0 += _r0
		c1 += _r1
		c2 += _r2
		c3 += _r3
		c4 += _r4
		c5 += _r5
		c6 += _r6
		c7 += _r7
		c8 += _r8
		b0 += _q0
		b1 += _q1
		b2 += _q2
		b3 += _q3
		b4 += _q4
		b5 += _q5
		b6 += _q6
		b7 += _q7
		b8 += _q8
		k -= 1
	return (plans, ready, (c0, c1, c2, c3, c4, c5, c6, c7, c8), by_l, tot, lxs)

def power_round2(n):
	ws = get_world_size()
	w_cur = ws
	d = min(max_drones(), ws * ws)
	per_pw = 8 * LVL_M[num_unlocked(U_SUN)]
	global SUN_RES
	if SUN_RES != None:
		res = SUN_RES
		SUN_RES = None
		plans = []
		lxs = []
		ready = 0
		cnt = [0, 0, 0, 0, 0, 0, 0, 0, 0]
		by_l = ([], [], [], [], [], [], [], [], [])
		tot = 0
		for _pl, _rd, _nz, _ti, _lx in res:
			plans.append(_pl)
			lxs.append(_lx)
			if _rd > ready:
				ready = _rd
			tot += _ti
			for li, _lc, _rec in _nz:
				cnt[li] += _lc
				by_l[li].append(_rec)
	else:
		wb = sun_wet(n, d, ws)
		agg = sun_spawn(0, d, d, wb[0], wb[1])
		if wb[0][0] == 3 and wb[0][4] == 2:
			global SUN_MZ_DONE
			SUN_MZ_DONE = True
			return
		plans, ready, cnt, by_l, tot, lxs = agg
	if SUN_TARGET == 0 and ws >= 16 and SN != ws:
		dino_setup()
	d = len(plans)
	spd_r = 400 * 1.5 ** num_unlocked(Unlocks.Speed)
	act0_b = 200 / spd_r
	_p0_zero = num_items(I_PWR) < 1.0
	act = (act0_b / 2) * 1.03
	L = 9
	if SUN_TARGET > 0:
		gain = num_items(I_PWR) - d * 0.5 * (ready - get_time() + 3)
		L = 0
		while L < 9 and gain < SUN_TARGET:
			gain += per_pw * cnt[L]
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
		st = SUN_MZ[2]
		if L == 9:
			mz_last = lxs
		else:
			mz_last = []
			for i in range(d):
				c = (0, 0)
				_pl = plans[i]
				li = L - 1
				while li >= 0:
					_r = _pl[li]
					if _r != None:
						c = _r[-1]
						break
					li -= 1
				mz_last.append(c)
		gx = MZ_GXS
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
	if d >= 16 and SUN_TARGET > 0:
		est = 0.14
	if DINO_SH != None:
		dino_wait_setup()
	t_ref = get_time()
	T = [0]
	d_pad = 4
	if d <= 4:
		d_pad = 2
	now = t_ref + est + d_pad * act
	ts = []
	for _ in range(d):
		ts.append(now)
	tv = 0
	if L > 0:
		bl0 = by_l[0]
		if bl0:
			for i, c12, c2, c3 in bl0:
				ts[i] = max(now + c12, c3)
			tv = max(ts)
		T.append(tv)
		for li in range(1, L):
			bl = by_l[li]
			if bl:
				for i, c12, c2, c3 in bl:
					ts[i] = max(ts[i] + c12, tv + c2, c3)
				tv = max(ts)
			T.append(tv)
	mz = None
	if mz_asg != None:
		start_at = 0
		act0 = act0_b / 2
		_dxt = SUN_DXT[w_cur]
		_dyt = SUN_DXT[ws]
		for i in range(d):
			x = st[mz_asg[i]]
			lx, ly = mz_last[i]
			t = ts[i] + act0 * (_dxt[x % ws - lx] + _dyt[x // ws - ly])
			if t > start_at:
				start_at = t
	rem = get_time() - (t_ref + est)
	if rem > 0:
		for li in range(1, len(T)):
			T[li] = T[li] + rem
		if mz_asg != None:
			start_at = start_at + rem
	if mz_asg != None:
		mz = (mz_asg, SUN_MZ[0], SUN_MZ[1], st, start_at, SUN_MZ[3])
	P = [0]
	t0_b = get_time()
	p_acc = num_items(I_PWR) - 2.0
	if _p0_zero and by_l[0]:
		_m0 = by_l[0][0][3]
		for _b0 in by_l[0]:
			if _b0[3] < _m0:
				_m0 = _b0[3]
		if _m0 > t0_b:
			t0_b = _m0
	br_b = d * spd_r / 3000.0
	for li in range(L):
		p_acc += cnt[li] * per_pw
		P.append(p_acc)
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
FZ_W0 = 0


_PI_C4 = -1
def power_check():
	if not num_unlocked(U_SUN):
		return
	ws = get_world_size()
	md = max_drones()
	if md == 1:
		if ws >= 4:
			if num_items(I_PWR) < PM_LO:
				power_mini()
		return
	if ws < 6:
		return
	dr = md
	if ws < dr:
		dr = ws
	lim = 50 * dr
	if dr <= 2:
		lim = 20 * dr
	elif dr == 4:
		if ws == 8:
			lim = 140
			_upk = num_unlocked(U_PK)
			if _upk == 2 or _upk >= 4:
				lim = 180
			global PK_PERS_C
			PK_PERS_C = 1.26
			if _upk >= 4:
				if num_unlocked(Unlocks.Fertilizer) == 2:
					unlock(Unlocks.Fertilizer)
		elif ws == 12:
			lim = 120
			global PK_PERS_C
			PK_PERS_C = 1.4
			if num_unlocked(U_CAC) >= 2:
				lim = 100
	elif md >= 16:
		lim = 360
	_umz = num_unlocked(Unlocks.Mazes)
	if ws >= 16 and num_unlocked(U_CAC) < 3:
		lim = 1500
	elif _umz >= 4 or num_unlocked(Unlocks.Dinosaurs) >= 1:
		lim = 100
	if _umz >= 5:
		if num_items(I_BONE):
			lim = 115
		else:
			lim = 145
	if num_items(I_PWR) < lim:
		global SUN_TARGET
		global SUN_MIX
		global SUN_PI
		global PK_CHAIN
		if _umz >= 5:
			if num_items(I_BONE):
				SUN_TARGET = 1020
			else:
				SUN_TARGET = 1160
		elif dr == 4 and ws == 8:
			if num_unlocked(U_CAR) < 4 and P_PLAN != None:
				global _PI_C4
				if _PI_C4 < 0:
					for _pi in range(len(P_PLAN)):
						if P_PLAN[_pi][0] == U_CAR and P_PLAN[_pi][1] == 4:
							_PI_C4 = _pi
							break
				if _PI_C4 >= 0:
					SUN_PI = _PI_C4
					SUN_MIX = set_need(P_PLAN, _PI_C4)
			elif num_unlocked(U_PK) == 4 and num_unlocked(U_EXP) == 5 and PK_CHAIN == 0:
				_m6 = LVL_M[4]
				_e6a = get_cost(Unlocks.Expand)[Items.Pumpkin]
				_k6 = (_e6a - num_items(Items.Pumpkin) + 64 * 6 * _m6 - 1) // (64 * 6 * _m6)
				_c6 = max(64 * 2 * _m6, _k6 * 64 * _m6 * 1.26)
				if _k6 >= 2 and num_items(Items.Carrot) >= _c6:
					PK_CHAIN = _k6
		power_round()
		SUN_TARGET = 0
		SUN_MIX = None
		SUN_PI = -1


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






# One pumpkin over the whole field. Every drone plants its columns, then walks over just the cells
# of its columns that have not grown yet, replanting the dead ones, and is done once all of them
# have grown (a grown pumpkin cannot die any more). Once column
# 0: measure() there equals measure(North), which wraps round to (0, 0), only once one pumpkin
# spans the whole height, so it harvests the moment the field has merged.
# Water: a cell below PK_WLO gets one water whenever there is any. Water stays in the soil (it
# loses about 1% a second), so it is spread thin over many cells rather than poured on a few.

PK_WLO = 0.2
PK_PERS_C = 1.4
PK_STC = 0




PK_TABS = None
PK_SL = {}
def pk_tab(k):
	global PK_TABS
	if PK_TABS == None:
		PK_TABS = [None, None, None, None, None]
	t = PK_TABS[k]
	if t != None:
		return t
	if k == 2:
		_pd = (North, North, North, North, North, East, East, East, East, East, South, West, West, West, West, South, East, East, East, East, South, West, West, West, West, South, East, East, East, East, South, West, West, West, West, West)
		_at = ((0, 0, North), (1, 1, North), (2, 2, North), (3, 3, North), (4, 4, North), (5, 5, East), (6, 13, East), (7, 21, East), (8, 29, East), (9, 37, East), (10, 45, South), (11, 44, West), (12, 36, West), (13, 28, West), (14, 20, West), (15, 12, South), (16, 11, East), (17, 19, East), (18, 27, East), (19, 35, East), (20, 43, South), (21, 42, West), (22, 34, West), (23, 26, West), (24, 18, West), (25, 10, South), (26, 9, East), (27, 17, East), (28, 25, East), (29, 33, East), (30, 41, South), (31, 40, West), (32, 32, West), (33, 24, West), (34, 16, West), (35, 8, West))
		t = (36, 8, ((0, 1, 2, 3, 4, 5), (35, 26, 25, 16, 15, 6), (34, 27, 24, 17, 14, 7), (33, 28, 23, 18, 13, 8), (32, 29, 22, 19, 12, 9), (31, 30, 21, 20, 11, 10)), _pd + _pd, _at + _at, None, False)
	else:
		_gs = PK_TABS[4]
		if _gs == None:
			_m0 = (East, South, South)
			_m1 = (East, South)
			_m2 = (East, North)
			_m3 = (East, North, North)
			_m4 = (East, North, North, North)
			_m5 = (East, East, South, South)
			_m6 = (East, East, South)
			_m7 = (East, East, North)
			_m8 = (East, East, North, North)
			_m9 = (East, East, North, North, North)
			_m10 = (West, West, South, South)
			_m11 = (West, West, South)
			_m12 = (West, West, North)
			_m13 = (West, West, North, North)
			_m14 = (West, West, North, North, North)
			_m15 = (West, South, South)
			_m16 = (West, South)
			_m17 = (West, North)
			_m18 = (West, North, North)
			_m19 = (West, North, North, North)
			g49 = ((), _N1, _N2, _N3, (East, South, South, South), _m0, _m1, _E1, _m2, _m3, _m4, (East, East, South, South, South), _m5, _m6, _E2, _m7, _m8, _m9, (East, East, East, South, South, South), (East, East, East, South, South), (East, East, East, South), _E3, (East, East, East, North), (East, East, East, North, North), (East, East, East, North, North, North), (West, West, West, South, South, South), (West, West, West, South, South), (West, West, West, South), _W3, (West, West, West, North), (West, West, West, North, North), (West, West, West, North, North, North), (West, West, South, South, South), _m10, _m11, _W2, _m12, _m13, _m14, (West, South, South, South), _m15, _m16, _W1, _m17, _m18, _m19, _S3, _S2, _S1)
			g55 = ((), _N1, _N2, _N3, _S2, _S1, _m2, _m3, _m4, _m0, _m1, _E1, _m2, _m3, _m4, _m0, _m1, _m7, _m8, _m9, _m5, _m6, _E2, _m7, _m8, _m9, _m5, _m6, _m12, _m13, _m14, _m10, _m11, _W2, _m12, _m13, _m14, _m10, _m11, _m17, _m18, _m19, _m15, _m16, _W1, _m17, _m18, _m19, _m15, _m16, _N1, _N2, _N3, _S2, _S1)
			_gs = (g49, g55)
			PK_TABS[4] = _gs
		g49, g55 = _gs
		if k == 0:
			_pd = (North, North, North, North, North, East, East, South, West, South, East, South, West, South, East, South, West, West)
			_at = ((0, 0, North), (1, 1, North), (2, 2, North), (3, 3, North), (4, 4, North), (5, 5, East), (6, 16, East), (7, 27, South), (8, 26, West), (9, 15, South), (10, 14, East), (11, 25, South), (12, 24, West), (13, 13, South), (14, 12, East), (15, 23, South), (16, 22, West), (17, 11, West))
			t = (18, 11, ((0, 1, 2, 3, 4, 5), (17, 14, 13, 10, 9, 6), (16, 15, 12, 11, 8, 7)), _pd + _pd, _at + _at, g55, False)
		elif k == 1:
			_pd = (North, North, North, East, East, East, South, West, West, South, East, East, South, West, West, West)
			_at = ((0, 0, North), (1, 1, North), (2, 2, North), (3, 3, East), (4, 10, East), (5, 17, East), (6, 24, South), (7, 23, West), (8, 16, West), (9, 9, South), (10, 8, East), (11, 15, East), (12, 22, South), (13, 21, West), (14, 14, West), (15, 7, West))
			t = (16, 7, ((0, 1, 2, 3), (15, 10, 9, 4), (14, 11, 8, 5), (13, 12, 7, 6)), _pd + _pd, _at + _at, g49, False)
		else:
			t = (
				(9, 7, None, (North, North, East, East, South, South, West, North), ((0, 0, North), (1, 1, North), (2, 2, East), (3, 9, East), (4, 16, South), (5, 15, South), (6, 14, West), (7, 7, North), (8, 8, None)), g49, True),
				(9, 7, None, (South, South, East, East, North, North, West, South), ((0, 2, South), (1, 1, South), (2, 0, East), (3, 7, East), (4, 14, North), (5, 15, North), (6, 16, West), (7, 9, South), (8, 8, None)), g49, True),
				(9, 7, None, (North, North, West, West, South, South, East, North), ((0, 14, North), (1, 15, North), (2, 16, West), (3, 9, West), (4, 2, South), (5, 1, South), (6, 0, East), (7, 7, North), (8, 8, None)), g49, True),
				(9, 7, None, (South, South, West, West, North, North, East, South), ((0, 16, South), (1, 15, South), (2, 14, West), (3, 7, West), (4, 0, North), (5, 1, North), (6, 2, East), (7, 9, South), (8, 8, None)), g49, True),
			)
	PK_TABS[k] = t
	return t

def pk_wait(md, seed, dt, do_hv):
	tw_t = get_time() + dt
	tw_25 = tw_t + 25.0
	while True:
		if can_harvest():
			if measure() == measure(md):
				harvest()
				return True
		if get_time() > tw_t:
			if num_items(I_CAR) < seed:
				if do_hv and get_entity_type() == E_PK:
					harvest()
				return False
			if get_time() > tw_25:
				return False

def pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, do_frt):
	if e != E_DP:
		if a_pos:
			_npk = num_items(I_PK)
			if not (p0 <= _npk < pk_hi):
				return 0
		if e:
			harvest()
		if get_ground_type() != G_SOIL:
			till()
	if plant(E_PK):
		_w = get_water()
		if do_frt:
			if num_items(I_FRT):
				if _w < 0.225:
					if num_items(I_WAT) >= wwg:
						use_item(I_WAT)
				use_item(I_FRT)
				return 2
		if _w < w_rep:
			if w_lt16:
				if num_items(I_WAT) >= wwg:
					use_item(I_WAT)
			else:
				_s = num_items(I_WAT)
				if _s >= 12:
					use_item(I_WAT)
				elif _s:
					if _w < 0.25:
						use_item(I_WAT)
		if nt != None:
			nt.append(item)
		return 1
	return -1

def pk_job(i, d, a):
	global PK_CX
	global PK_CX12
	n = get_world_size()
	loop_mode = 1
	hv = 0
	if d == 2:
		tw = 3
		th = 6
		x0 = i * 3
		y0 = 0
		L, st, r_idx, pdir_init, all_t2, gxy, nosl = pk_tab(0)
	elif d == 4:
		if n == 8:
			tw = 4
			th = 4
			L, st, r_idx, pdir_init, all_t2, gxy, nosl = pk_tab(1)
		else:
			tw = 6
			th = 6
			L, st, r_idx, pdir_init, all_t2, gxy, nosl = pk_tab(2)
		x0 = (i % 2) * tw
		y0 = (i // 2) * th
	elif n == 16:
		tw = 4
		th = 4
		t16 = PK_T16[i]
		x0 = (t16 % 4) * 4
		y0 = (t16 // 4) * 4
		hv = 1
		L, st, r_idx, pdir_init, all_t2, gxy, nosl = pk_tab(1)
	else:
		_bi = i
		if SUN_PERM != None:
			_bi = SUN_PERM[i]
			hv = 1
		x0 = (_bi % 4) * 3
		y0 = (_bi // 4) * 3
		sx = get_pos_x()
		sy = get_pos_y()
		_ti = 0
		if i != hv:
			if sun_near(x0 + 2, x0, sx, 12):
				_ti = 2
			if sun_near(y0 + 2, y0, sy, 12):
				_ti += 1
		L, st, r_idx, pdir_init, all_t2, gxy, nosl = pk_tab(3)[_ti]
		loop_mode = 2
	seed = get_cost(E_PK)[I_CAR]
	start_at = 0
	if loop_mode == 1:
		sx = get_pos_x()
		sy = get_pos_y()
		_dx0 = (sx - x0) % n
		if _dx0 < tw:
			_brx = _dx0
		elif _dx0 - tw + 1 < n - _dx0:
			_brx = tw - 1
		else:
			_brx = 0
		_dy0 = (sy - y0) % n
		if _dy0 < th:
			_bry = _dy0
		elif _brx == 0:
			if _dy0 - th + 1 < n - _dy0:
				_bry = th - 1
			else:
				_bry = 0
		else:
			if _dy0 - th + 1 <= n - _dy0:
				_bry = th - 1
			else:
				_bry = 0
		start_at = r_idx[_brx][_bry]
	_s0 = all_t2[start_at][1]
	go_n(x0 + _s0 // st, y0 + _s0 % st, n)
	Lm1 = L - 1
	wwg = 1
	if n == 12:
		if num_unlocked(U_MF) >= 4:
			if num_unlocked(U_EXP) == 6:
				wwg = 125
	first = True
	while True:
		at = pk_pass(L, Lm1, wwg, seed, i, n, a, first, pdir_init, all_t2, start_at, gxy, nosl)
		first = False
		if a <= 1:
			if PK_CX12 != None:
				_pre12 = b3_d12(i, True)
				if i == 0:
					go_n(1, 0, n)
					if not pk_wait(South, seed, 4.0, False):
						return 0
					if not buy(U_CAC):
						return 0
					if not buy(U_CAC):
						return 0
				else:
					if i == 1:
						go_n(3, 2, n)
					elif i == 2:
						go_n(3, 10, n)
					else:
						go_n(8, 5, n)
					tw_t = get_time() + 12.0
					while num_unlocked(U_CAC) < 2:
						if get_time() > tw_t:
							return 0
				if b3_job12(i, d, (PK_CX12[0], PK_CX12[1], PK_CX12[2], _pre12)) == 0 and i == 0:
					PK_CX12 = 0
				return 0
			if PK_CX == None:
				return 0
			if i == hv:
				go_n(3, 0, n)
				if not pk_wait(South, seed, 2.5, False):
					return 0
				if num_items(I_PK) < 121544 or not buy(U_CAC):
					return 0
			if b3_job16(i, d, PK_CX) == 0 and i == 0:
				PK_CX = 0
			return 0
		a -= 1
		if i == hv:
			md = South
			start_at = 0
			if loop_mode != 1 or at < 0:
				go_n(0, 0, n)
			else:
				_ca = all_t2[at][1]
				cx = _ca // st
				cy = _ca % st
				if cx == 0 and cy > 0:
					md = West
				elif cy > 0:
					if cx <= cy:
						go_n(0, cy, n)
						at = r_idx[0][cy]
						md = West
					else:
						go_n(cx, 0, n)
						at = r_idx[cx][0]
				start_at = at
			if not pk_wait(md, seed, 2.5, True):
				return 0
		else:
			if loop_mode == 1 and at >= 0:
				start_at = at
			else:
				_p0 = all_t2[0][1]
				go_n(x0 + _p0 // st, y0 + _p0 % st, n)
				start_at = 0
			tw_t = get_time() + 2.5
			tw_25 = tw_t + 25.0
			while get_entity_type() == E_PK:
				if get_time() > tw_t:
					if num_items(I_CAR) < seed or get_time() > tw_25:
						return 0


def pk_pass(L, Lm1, wwg, seed, i, n, a, first, pdir_init, all_t2, start_at, gxy, nosl):
	p0 = num_items(I_PK)
	if nosl:
		_ts = all_t2
		_ps = pdir_init
	else:
		_sk = L * 64 + start_at
		if _sk in PK_SL:
			_ts, _ps = PK_SL[_sk]
		else:
			_ts = all_t2[start_at:start_at + L]
			_ps = pdir_init[start_at:start_at + Lm1]
			PK_SL[_sk] = (_ts, _ps)
	if first:
		todo = []
		_rem = Lm1
		for item in _ts:
			e = get_entity_type()
			if e != E_PK:
				if e == E_DP:
					if not plant(E_PK):
						return -1
				else:
					if e and (not POLY or e != E_GRASS):
						harvest()
					if num_items(I_CAR) < seed:
						return -1
					if get_ground_type() != G_SOIL:
						till()
					if not plant(E_PK):
						harvest()
						plant(E_PK)
				if get_water() < PK_WLO:
					if num_items(I_WAT) >= wwg:
						use_item(I_WAT)
				todo.append(item)
			elif not can_harvest():
				todo.append(item)
			if _rem:
				_a, _b, _dm = item
				move(_dm)
				_rem -= 1
	else:
		for d_m in _ps:
			if not plant(E_PK):
				return -1
			if get_water() < PK_WLO:
				if num_items(I_WAT) >= wwg:
					use_item(I_WAT)
			move(d_m)
		if not plant(E_PK):
			return -1
		if get_water() < PK_WLO:
			if num_items(I_WAT) >= wwg:
				use_item(I_WAT)
		todo = _ts
	at, ax, d_at = _ts[Lm1]
	if gxy == None:
		ay = ax % 8
		ax = ax // 8
		gx = GO_X[n]
		gy = GO_Y[n]
	t0 = get_time()
	w_rep = 0.42
	if n >= 16:
		if a <= 1:
			ft = 2.8
		else:
			ft = 3.6 - min(1.0, num_items(I_FRT) / (a * 5.0))
	elif n == 12:
		if L > 16:
			ft = 3.0
			w_rep = 0.25
		else:
			_r = a
			if _r < 1:
				_r = 1
			ft = 2.95 - min(1.1, max(0, num_items(I_FRT) - 24) / (_r * 4.0))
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
				_a0, _c0, d_at = item
				if can_harvest():
					continue
				e = get_entity_type()
				if e == E_PK:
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
				for _d in gxy[tc - ax]:
					move(_d)
				ax = tc
				if can_harvest():
					continue
				e = get_entity_type()
				if e == E_PK:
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
				at, _tc, d_at = item
				tx = _tc // 8
				ty = _tc % 8
				for _d in gx[tx - ax]:
					move(_d)
				for _d in gy[ty - ay]:
					move(_d)
				ax = tx
				ay = ty
				if can_harvest():
					continue
				e = get_entity_type()
				if e == E_PK:
					nt.append(item)
				elif pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, False) < 0:
					return -1
			todo = nt
			lt = len(todo)
	while lt > 1:
		nt = []
		for item in todo:
			if gxy != None:
				at, tc, d_at = item
				for _d in gxy[tc - ax]:
					move(_d)
				ax = tc
			else:
				at, _tc, d_at = item
				tx = _tc // 8
				ty = _tc % 8
				for _d in gx[tx - ax]:
					move(_d)
				for _d in gy[ty - ay]:
					move(_d)
				ax = tx
				ay = ty
			while True:
				if can_harvest():
					break
				e = get_entity_type()
				if e == E_PK:
					if num_items(I_FRT):
						if get_water() < 0.225:
							if num_items(I_WAT) >= wwg:
								use_item(I_WAT)
						use_item(I_FRT)
						continue
					nt.append(item)
					break
				_rc = pk_replant(e, nt, item, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, True)
				if _rc == 2:
					continue
				if _rc < 0:
					return -1
				break
		todo = nt
		lt = len(todo)
	if lt == 1:
		item = todo[0]
		if gxy != None:
			at, tc, d_at = item
			for _d in gxy[tc - ax]:
				move(_d)
		else:
			at, _tc, d_at = item
			tx = _tc // 8
			ty = _tc % 8
			for _d in gx[tx - ax]:
				move(_d)
			for _d in gy[ty - ay]:
				move(_d)
		while True:
			if can_harvest():
				return at
			e = get_entity_type()
			if e == E_PK:
				if get_time() >= tf:
					if num_items(I_FRT):
						use_item(I_FRT)
			else:
				_rc = pk_replant(e, None, None, a_pos, p0, pk_hi, w_rep, w_lt16, wwg, get_time() >= tf)
				if _rc < 0:
					return -1
				if _rc == 0:
					return at
	return at


def pumpkin_round(goal):
	global PK_CX
	global PK_CX12
	global SUN_RES
	global B3_LT_12
	global B3_LT_16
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
		pk_tab(1)
	else:
		pk_tab(3)
	r = 0
	if d >= 2 and n >= 6:
		# several rounds with the same drones: drone 0 harvests once the field has merged and
		# the others replant as soon as their cells are cut
		per = n * n * 6 * lvl_mult(U_PK)
		pc = PK_PERS_C
		if n >= 16:
			pc = 0.92
		elif n == 8 and d == 4:
			pc = 1.26
		elif n == 8 and d == 2:
			pc = 1.26
		elif n == 6:
			pc = 1.50
		r = (goal - num_items(I_PK) + per - 1) // per
		rc = (num_items(I_CAR) + PK_STC) // (n * n * get_cost(E_PK)[I_CAR] * pc)
		if rc < r:
			r = rc
			PK_CX = None
			PK_CX12 = None
	if r < 2:
		PK_CX = None
		PK_CX12 = None
	if r >= 2:
		fan(pk_job, 0, d, d, r)
	else:
		fan(pk_job, 0, d, d, 0)
	if PK_CX12 == 0:
		if get_entity_type() != B3_E_CAC:
			go_n(0, 0, n)
		harvest()
		B3_LT_12 = get_time()
	elif PK_CX == 0:
		# the cactus rounds ran on in pk_job: their last harvest, once every drone is back
		if get_entity_type() != B3_E_CAC:
			go_n(0, 0, n)
		harvest()
		B3_LT_16 = get_time()
	elif get_entity_type() == E_PK:
		p0 = num_items(I_PK)
		harvest()
		if n == 16 and num_items(I_PK) - p0 >= 10000:
			B3_LT_16 = get_time()
		elif n == 12 and num_items(I_PK) - p0 >= 5000:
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

def b3_mk_fj(m, s, n):
	h = B3_H
	dm = B3_DM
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
	pts = []
	m2 = m + m
	m3 = m2 + m
	m4 = m3 + m
	m5 = m4 + m
	m6 = m5 + m
	m7 = m6 + m
	m8 = m7 + m
	m9 = m8 + m
	m10 = m9 + m
	for i in range(m):
		L0.append(h[s[i]])
		L1.append(h[s[m + i]])
		LD0.append(dm[s[m2 + i]])
		LD1.append(dm[s[m3 + i]])
		NL.append(h[s[m4 + i]])
		U0.append(h[s[m5 + i]])
		U1.append(h[s[m6 + i]])
		UD0.append(dm[s[m7 + i]])
		UD1.append(dm[s[m8 + i]])
		NU.append(h[s[m9 + i]])
		pi = m10 + i + i
		pts.append((h[s[pi]] - 4, h[s[pi + 1]] - 4))
	EXT = None
	m12 = m10 + m2
	if len(s) > m12:
		EXT = []
		for i in range(m):
			EXT.append(s[m12 + i] == '1')
	gx = GO_X[n]
	gy = GO_Y[n]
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
	_ws1 = (West, South)
	_ws2 = (West, South, South)
	_ws3 = (West, South, South, South)
	_w2s = (West, West, South)
	_w2s2 = (West, West, South, South)
	_w3s = (West, West, West, South)
	_wn1 = (West, North)
	_wn2 = (West, North, North)
	_w2n = (West, West, North)
	_w2n2 = (West, West, North, North)
	_en1 = (East, North)
	_en2 = (East, North, North)
	_en3 = (East, North, North, North)
	_e2n = (East, East, North)
	_e2n2 = (East, East, North, North)
	_e3n = (East, East, East, North)
	_es1 = (East, South)
	_es2 = (East, South, South)
	_e2s = (East, East, South)
	_e2s2 = (East, East, South, South)
	_d6 = ((0, 1, 2, 3, 4, 4), (1, 0, 1, 2, 3, 3), (2, 1, 0, 1, 2, 2), (3, 2, 1, 0, 1, 1), (4, 3, 2, 1, 0, 2), (4, 3, 2, 1, 2, 0))
	_b6 = (True, False, False, False, True, True)
	_s8 = (South, South, South, South, South, South, South, South)
	_n8 = (North, North, North, North, North, North, North, North)
	if i == 0:
		fjs = (((6, 2, 3, 4, 8), (1, 2, 3, 4, 8), (South, West, South, South, South), (West, West, South, South, South), (2, 1, 1, 1, 1), (5, 0, 1, 2, 3), (5, 0, 1, 2, 7), (East, East, East, North, North), (East, East, East, North, East), (1, 1, 1, 1, 2), ((0, 1, 2, 3, 4), (1, 0, 1, 2, 3), (2, 1, 0, 1, 2), (3, 2, 1, 0, 1), (4, 3, 2, 1, 0)), (True, False, False, False, True), (((), _W1, _W2, _w2s, _w2s2), (_E1, (), _W1, _ws1, _ws2), (_E2, _E1, (), _S1, _S2), (_e2n, _en1, _N1, (), _S1), (_e2n2, _en2, _N2, _N1, ()))), ((7, 2, 3, 5, 8, 10), (1, 2, 3, 4, 9, 8), (South, West, West, South, South, South), (West, West, West, West, West, West), (2, 1, 1, 2, 2, 2), (6, 0, 1, 2, 3, 3), (6, 0, 1, 2, 3, 3), (East, East, East, East, East, North), (East, East, East, East, East, North), (1, 1, 1, 1, 1, 1), _d6, _b6, (((), _W1, _W2, _W3, _W4, _w3s), (_E1, (), _W1, _W2, _W3, _w2s), (_E2, _E1, (), _W1, _W2, _ws1), (_E3, _E2, _E1, (), _W1, _S1), (_E4, _E3, _E2, _E1, (), _es1), (_e3n, _e2n, _en1, _N1, _wn1, ()))))
		wf = (1, 11, (_N1,))
		sx = 7
		sy = 10
	elif i == 1:
		fjs = (((7, 0, 1, 2, 3, 3), (7, 0, 1, 2, 3, 3), (West, West, West, West, South, West), (West, West, West, West, South, West), (1, 1, 1, 1, 1, 1), (6, 2, 3, 4, 8, 9), (1, 2, 3, 5, 9, 10), (North, East, East, North, North, North), (East, East, East, East, East, East), (2, 1, 1, 2, 2, 2), _d6, _b6, (((), _E1, _E2, _E3, _e3n, _E4), (_W1, (), _E1, _E2, _e2n, _E3), (_W2, _W1, (), _E1, _en1, _E2), (_W3, _W2, _W1, (), _N1, _E1), (_w3s, _w2s, _ws1, _S1, (), _es1), (_W4, _W3, _W2, _W1, _wn1, ()))),)
		wf = (3, 2, ())
		sx = 9
		sy = 0
	elif i == 2:
		fjs = (((4, 12, 3, 5, 5, 6, 7, 14), (4, 3, 4, 5, 5, 6, 7, 14), (South, South, South, West, South, South, South, South), (South, West, West, West, South, South, South, South), (1, 2, 2, 1, 1, 1, 1, 1), (8, 10, 9, 2, 0, 4, 5, 6), (9, 11, 10, 1, 2, 3, 5, 13), _n8, (East, East, East, East, East, East, North, East), (2, 2, 2, 2, 2, 2, 1, 2), ((0, 4, 2, 3, 1, 2, 3, 4), (4, 0, 2, 1, 3, 2, 3, 4), (2, 2, 0, 1, 1, 2, 3, 4), (3, 1, 1, 0, 2, 1, 2, 3), (1, 3, 1, 2, 0, 1, 2, 3), (2, 2, 2, 1, 1, 0, 1, 2), (3, 3, 3, 2, 2, 1, 0, 1), (4, 4, 4, 3, 3, 2, 1, 0)), (True, True, True, False, False, False, False, True), (((), _e2s2, _es1, _es2, _S1, _S2, _S3, _S4), (_w2n2, (), _wn1, _W1, _w2n, _W2, _w2s, _w2s2), (_wn1, _es1, (), _S1, _W1, _ws1, _ws2, _ws3), (_wn2, _E1, _N1, (), _wn1, _W1, _ws1, _ws2), (_N1, _e2s, _E1, _es1, (), _S1, _S2, _S3), (_N2, _E2, _en1, _E1, _N1, (), _S1, _S2), (_N3, _e2n, _en2, _en1, _N2, _N1, (), _S1), (_N4, _e2n2, _en3, _en2, _N3, _N2, _N1, ()))),)
		wf = (1, 4, (_N4, _e2n2))
		sx = 0
		sy = 1
	else:
		fjs = (((1, 2, 5, 11, 7, 6, 13, 14), (9, 2, 4, 12, 3, 7, 14, 11), _s8, (West, South, West, West, West, West, West, West), (2, 1, 2, 2, 2, 2, 2, 2), (8, 0, 1, 10, 2, 2, 5, 4), (8, 0, 1, 4, 2, 2, 5, 5), (North, North, North, North, East, North, North, North), (North, North, North, East, East, North, North, East), (1, 1, 1, 2, 1, 1, 1, 2), ((0, 1, 2, 4, 3, 3, 4, 4), (1, 0, 1, 3, 2, 2, 3, 3), (2, 1, 0, 2, 1, 1, 2, 2), (4, 3, 2, 0, 1, 3, 4, 2), (3, 2, 1, 1, 0, 2, 3, 1), (3, 2, 1, 3, 2, 0, 1, 1), (4, 3, 2, 4, 3, 1, 0, 2), (4, 3, 2, 2, 1, 1, 2, 0)), (True, False, False, True, False, False, True, True), (((), _S1, _S2, _w2s2, _ws2, _S3, _S4, _ws3), (_N1, (), _S1, _w2s, _ws1, _S2, _S3, _ws2), (_N2, _N1, (), _W2, _W1, _S1, _S2, _ws1), (_e2n2, _e2n, _E2, (), _E1, _e2s, _e2s2, _es1), (_en2, _en1, _E1, _W1, (), _es1, _es2, _S1), (_N3, _N2, _N1, _w2n, _wn1, (), _S1, _W1), (_N4, _N3, _N2, _w2n2, _wn2, _N1, (), _wn1), (_en3, _en2, _en1, _wn1, _N1, _E1, _es1, ()))),)
		wf = (8, 5, ())
		sx = 10
		sy = 3
	if cl0:
		return (None, None, None, fjs, sx, sy, wf, wf)
	ax, ay, acs, ms, jm = ((1, 1, 'SS,E,N,W,W,S,W,S,E,S,W,WN,N,W,W,W,WW,E,S,E,S,E,E,WS', '891011;981111ES;ba0111EENN;101110EENN', ((2, 11, 9, 5), (10, 11, 11, 6))), (7, 3, 'W,S,E,E,S,E,S,E,WW,W,W,WW,E,N,W,W,N,E,NN,ES,N,E,WN,W,W,N,E,WW,EN', '451111;541111ES;631111ES;721110ES;321111WWWW;411111ES', ((5, 0, 11, 6),)), (0, 1, 'N,EE,EN,W,N,WW,S,E,N,N,W,N,EN,E,N,WW,E,N,EN,EN,S,E,SS,EN,W,W', '491111;3a1111WN;181111WWSS;271111ES;361111ES', ((0, 5, 15, 8),)), (11, 1, 'WN,E,N,W,W,N,N,W,N,W,N,W,W,N,E,SS,ES,ES,EE,E,N,N,W,N,W,N,E,ES', 'a71111;671111WWWW;581111WN;761111EESS;851111ES', ((11, 6, 15, 8),)))[i]
	ac_l, mids = b3_dec(acs, ms)
	return ((ax, ay, ac_l), mids, jm, fjs, sx, sy, wf, wf)
# a cactus pre-round route: moves between plant stops (',') and the mid stops (6 chars + moves, ';')
def b3_dec(acs, ms):
	dm = B3_DM
	h = B3_H
	ac_l = []
	c = []
	for ch in acs:
		if ch == ',':
			ac_l.append(c)
			c = []
		else:
			c.append(dm[ch])
	ac_l.append(c)
	mids = []
	k = 0
	ml = len(ms)
	while k < ml:
		mx = h[ms[k]]
		my = h[ms[k + 1]]
		b0 = ms[k + 2] == '1'
		b1 = ms[k + 3] == '1'
		b2 = ms[k + 4] == '1'
		b3 = ms[k + 5] == '1'
		k += 6
		dt = []
		while k < ml and ms[k] != ';':
			dt.append(dm[ms[k]])
			k += 1
		k += 1
		mids.append((mx, my, b0, b1, b2, b3, dt))
	return (ac_l, mids)
def b3_r0_16(i):
	ax, ay, acs, ms, jm = ((14, 10, 'N,E,NN,N,N,WS,WS,W,S,E,E,WS', 'dc1111;cd1011WN;eb1111EESS;fe0111ENNN', None), (4, 1, 'E,WS,WW,W,W,EN,ENN,E,WS,E,E,WS', '321111;231101WN;411111EESS;101110WWWS;c11111WWWWWN', None), (1, 9, 'WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS,E', '541111;451111WN;361111WN;271111WN;181111WN', None), (2, 11, 'E,WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS', '671111;581111WN;491111WN;3a1111WN;2b1101WN', None), (11, 1, 'NE,W,W,NE,W,W,NE,W,W,NE,W,W,NE,W', '761111;851111ES;941111ES;a31111ES;b21111ES', None), (4, 13, 'E,WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS', '891111;7a1111WN;6b1111WN;5c1111WN;4d1011WN', None), (13, 3, 'NE,WW,E,N,WW,E,N,WW,E,N,WW,E,N,W', '981111;a71111ES;b61111ES;c51111ES;d41111ES', None), (9, 13, 'WS,E,E,WS,E,E,WS,E,E,WS,E,E,WS,E', 'd80111;c91111WN;ba1111WN;ab1111WN;9c1111WN', None), (8, 13, 'W,EN,W,W,EN,NNN,W,EN,W,W,EN', '631111;721110ES;7e1111SSSS;8d1111ES', None), (0, 6, 'S,E,S,E,WW,S,S,S', '', (0, 1, 11, 6)), (10, 0, 'W,N,W,N,SS,W,W,W', '', (5, 0, 11, 6)), (0, 14, 'S,E,S,E,WW,S,S,S', '', (0, 9, 11, 6)), (14, 3, 'E,S,W,ES,S,W,W,WN,E,WS', 'e31111', (15, 2, 9, 5)), (1, 15, 'E,S,E,S,NN,E,E,E', '', (6, 15, 11, 6)), (15, 5, 'N,W,N,W,EE,N,N,N', '', (15, 10, 11, 6)), (9, 15, 'E,S,E,S,NN,E,E,E', '', (14, 15, 11, 6)))[i]
	ac_l, mids = b3_dec(acs, ms)
	return ((ax, ay, ac_l), mids, jm)

def b3_wc_16(i):
	h = B3_H
	s = ('dcfd', '3220', '183644', '3a58', '7694a2', '5c7a', '98b6c4', '9cbac8', '637e', '01042415', '50808291', '0c0a2c1d', 'c1e3e0f1', '2f3d5f', 'e7faf5', 'afefbd')[i]
	out = []
	k = 0
	while k < len(s):
		out.append((h[s[k]], h[s[k + 1]]))
		k += 2
	return out

def b3_fj16(t):
	m, s = ((6, '701233701233SSSSWSSSSSWS11111112358a623498NNNNNNENNEEE211222444546475748'), (6, '701233701233WWWWSWWWWWSW11111162348912359aNEENNNEEEEEE211222445464747584'), (5, '1234862348SSWWWWSWWW211115012750123NNNENNNNEE111124443423222'), (6, '72358a123498SWWSSSWWWWWW211222601233601233EEEEENEEEEEN111111443424140413'), (6, '12348972359aSSSSSSWSSWWW211222601233601233NNNNNENNNNNE111111444342414031'))[t]
	return b3_mk_fj(m, s, 16)
def b3_gtc(dt, gt):
	t = get_time() + dt
	if t > gt:
		return t
	return gt

def b3_gt1(w, gt):
	t = get_time() + 0.2631578947368421 / (0.2631578947368421 + w)
	if t > gt:
		return t
	return gt

def b3_gt(w, wm, gt):
	if w < wm:
		wm = w
	t = get_time() + 0.2631578947368421 / (0.2631578947368421 + wm)
	if t > gt:
		return t
	return gt

def b3_pk_gt(need_w, wt, wm, gt):
	if need_w:
		w = get_water()
		if w < wt:
			if num_items(I_WAT):
				use_item(I_WAT)
				w = get_water()
		if w < wm:
			wm = w
		t = get_time() + 0.2631578947368421 / (0.2631578947368421 + wm)
	else:
		t = get_time() + 1.0
	if t > gt:
		return t
	return gt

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
				gt = b3_pk_gt(need_w, wt, wm, gt)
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
			gt = b3_pk_gt(need_w, wt, wm, gt)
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
			gt = b3_pk_gt(need_w, wt, wm, gt)
			if not last:
				move(d_lo)
			elif end_m == 1:
				move(d_hb)
			elif end_m == 2:
				move(d_lo)
		else:
			move(d_lo)
			plant(e_cac)
			gt = b3_pk_gt(need_w, wt, wm, gt)
			move(d_hi)
			pd = True
	return gt

def b3_pk_f5(d_hi, d_lo, d_bk):
	e_cac = B3_E_CAC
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
	plant(e_cac)
	v = measure()
	dp1 = False
	if pd:
		if v <= 3:
			swap(d_lo)
			plant(e_cac)
			swap(d_bk)
			plant(e_cac)
			swap(d_hi)
			plant(e_cac)
			dp1 = True
		else:
			swap(d_bk)
			plant(e_cac)
			v = measure()
	if not dp1:
		if v >= 5:
			swap(d_hi)
			plant(e_cac)
			swap(d_lo)
			plant(e_cac)
		else:
			swap(d_lo)
			plant(e_cac)
			swap(d_hi)
			plant(e_cac)

def b3_f3_u2(t2, go_after, x0, y0):
	while get_time() < t2:
		pass
	c_pre = num_items(I_CAC)
	use_item(I_WS, 2)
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
		ws_now = num_items(I_WS)
		t1 = gt + 0.015
		if ws_now < 102000:
			if get_time() > t1:
				dw = w0_r - ws_now
				if dw >= 28:
					return b3_f3_u2(gt + 0.048, go_after, x0, y0)
				if ws_now < 95000:
					if dw >= 27:
						return b3_f3_u2(gt + 0.048, go_after, x0, y0)
					if dw >= 25:
						if ws_now < 85000:
							if ws_now < 2500 * r + 12000:
								return b3_f3_u2(gt + 0.048, go_after, x0, y0)
			if ws_now < 95000:
				if rl < 2:
					if r < 9:
						if not wf_sh:
							return b3_f3_u2(gt + 0.048, go_after, x0, y0)
					elif r >= 34:
						if ws_now < 73000:
							return b3_f3_u2(gt + 0.048, go_after, x0, y0)
				elif r >= 37:
					if ws_now < 73000:
						return b3_f3_u2(gt + 0.048, go_after, x0, y0)
		while get_time() < t1:
			pass
		use_item(I_WS)
		t2 = gt + 0.048
		while get_time() < t2:
			pass
		c_pre = num_items(I_CAC)
		use_item(I_WS)
		if go_after:
			go_n(x0, y0, 16)
		return c_pre
	t3 = gt + 0.062
	while get_time() < t3:
		pass
	return 0

def b3_f2w(wt):
	w = get_water()
	if w < wt:
		return b3_wt(w)
	return w

def b3_pk_f2(gt, d_hi, d_lo, d_bk, d_hb):
	pd = False
	wt = 0.0
	if num_items(I_WAT) >= 3:
		wt = 0.25
	plant(B3_E_CAC)
	wm = b3_f2w(wt)
	v = measure()
	if v >= 6:
		swap(d_hi)
		plant(B3_E_CAC)
		move(d_lo)
		plant(B3_E_CAC)
		_end = d_hi
	elif v <= 3:
		swap(d_lo)
		plant(B3_E_CAC)
		move(d_hi)
		plant(B3_E_CAC)
		_end = d_lo
	else:
		move(d_lo)
		plant(B3_E_CAC)
		_end = d_hi
		pd = True
	gt = b3_gt(b3_f2w(wt), wm, gt)
	move(_end)
	wt = 0.0
	st = num_items(I_WAT)
	if st >= 4:
		wt = 0.44
	elif st >= 3:
		wt = 0.25
	plant(B3_E_CAC)
	wm = b3_f2w(wt)
	v = measure()
	if pd:
		if v <= 3:
			swap(d_lo)
			plant(B3_E_CAC)
			swap(d_bk)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			gt = b3_gt(b3_f2w(wt), wm, gt)
			move(d_hb)
			return gt
		swap(d_bk)
		plant(B3_E_CAC)
		v = measure()
	if v >= 5:
		swap(d_hi)
		plant(B3_E_CAC)
		move(d_lo)
		plant(B3_E_CAC)
		_end = d_bk
	else:
		swap(d_lo)
		plant(B3_E_CAC)
		move(d_hi)
		plant(B3_E_CAC)
		_end = d_hb
	gt = b3_gt(b3_f2w(wt), wm, gt)
	move(_end)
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

def b3_srt(h, w, s, e, nn):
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
			if w > s:
				if w > h:
					swap(West)
					t = h
					h = w
					w = t
					if nn < h:
						swap(North)
						t = h
						h = nn
						nn = t
						if s > h:
							swap(South)
							t = h
							h = s
							s = t
			elif s > h:
				swap(South)
				t = h
				h = s
				s = t
				if nn < h:
					swap(North)
					t = h
					h = nn
					nn = t
					if w > h:
						swap(West)
						t = h
						h = w
						w = t
	elif nn < h:
		swap(North)
		t = h
		h = nn
		nn = t
		if w > s:
			if w > h:
				swap(West)
				t = h
				h = w
				w = t
				if e < h:
					swap(East)
					t = h
					h = e
					e = t
					if s > h:
						swap(South)
						t = h
						h = s
						s = t
		elif s > h:
			swap(South)
			t = h
			h = s
			s = t
			if e < h:
				swap(East)
				t = h
				h = e
				e = t
				if w > h:
					swap(West)
					t = h
					h = w
					w = t
	return (h, w, s, e, nn)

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
	b3_srt(h, w, s, e, nn)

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
	h = measure()
	while True:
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
					if l > c:
						swap(dl)
						t = c
						c = l
						l = t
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
				if l > c:
					swap(dl)
					t = c
					c = l
					l = t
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
					if l < c:
						swap(dl)
						t = c
						c = l
						l = t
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
				if l < c:
					swap(dl)
					t = c
					c = l
					l = t
	return (c, l, u1, u2)

def b3_jc_rep(d_hi, d_lo, d_in, d_out, mv0, va, vb, vc, vd, ve, vf, vg, vh, zdx, v6, v7, neg):
	if not (vh <= vg <= vf):
		move(d_hi)
		cur = 1
	elif ve < vf:
		move(d_hi)
		move(d_hi)
		cur = 2
	elif not (vb >= ve <= vd):
		move(d_hi)
		move(d_hi)
		move(d_hi)
		cur = 0
	elif not (vc >= vd <= zdx):
		move(d_hi)
		move(d_hi)
		move(d_hi)
		move(d_in)
		cur = 3
	elif not (va >= vb <= vc):
		move(d_hi)
		move(d_hi)
		move(d_hi)
		move(d_hi)
		cur = 4
	elif mv0:
		cur = 5
	else:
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
				if not (v7 <= vh <= v6):
					move(d_lo)
					cur = 5
				elif ve < vf:
					move(d_hi)
					cur = 2
				elif not (vb >= ve <= vd):
					move(d_hi)
					move(d_hi)
					cur = 0
				elif not (vc >= vd <= zdx):
					move(d_hi)
					move(d_hi)
					move(d_in)
					cur = 3
				elif not (va >= vb <= vc):
					move(d_hi)
					move(d_hi)
					move(d_hi)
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
					move(d_lo)
					move(d_lo)
					cur = 1
				elif not (v7 <= vh <= v6):
					move(d_lo)
					move(d_lo)
					move(d_lo)
					cur = 5
				elif mv0:
					move(d_lo)
					move(d_lo)
					move(d_lo)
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
				elif not (v7 <= vh <= v6):
					move(d_lo)
					move(d_lo)
					cur = 5
				elif not (vc >= vd <= zdx):
					move(d_hi)
					move(d_in)
					cur = 3
				elif not (va >= vb <= vc):
					move(d_hi)
					move(d_hi)
					cur = 4
				elif mv0:
					move(d_lo)
					move(d_lo)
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
					move(d_lo)
					move(d_lo)
					cur = 1
				elif not (v7 <= vh <= v6):
					move(d_out)
					move(d_lo)
					move(d_lo)
					move(d_lo)
					cur = 5
				elif mv0:
					move(d_out)
					move(d_lo)
					move(d_lo)
					move(d_lo)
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
					move(d_lo)
					move(d_lo)
					cur = 2
				elif not (vc >= vd <= zdx):
					move(d_lo)
					move(d_in)
					cur = 3
				elif vh > vg:
					move(d_lo)
					move(d_lo)
					move(d_lo)
					cur = 1
				elif not (v7 <= vh <= v6):
					move(d_lo)
					move(d_lo)
					move(d_lo)
					move(d_lo)
					cur = 5
				elif mv0:
					move(d_lo)
					move(d_lo)
					move(d_lo)
					move(d_lo)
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
						v7 = measure(d_lo)
						v6 = measure(d_in)
						if neg:
							v7 = -v7
							v6 = -v6
						continue
					if vg <= v6:
						if vg < vh:
							swap(d_hi)
							tmp = vh
							vh = vg
							vg = tmp
							v7 = measure(d_lo)
							v6 = measure(d_in)
							if neg:
								v7 = -v7
								v6 = -v6
							continue
					elif v6 < vh:
						swap(d_in)
						vh = v6
						v7 = measure(d_lo)
						v6 = measure(d_in)
						if neg:
							v7 = -v7
							v6 = -v6
						continue
					break
				if vf < vg:
					move(d_hi)
					cur = 1
				elif ve < vf:
					move(d_hi)
					move(d_hi)
					cur = 2
				elif not (vb >= ve <= vd):
					move(d_hi)
					move(d_hi)
					move(d_hi)
					cur = 0
				elif not (vc >= vd <= zdx):
					move(d_hi)
					move(d_hi)
					move(d_hi)
					move(d_in)
					cur = 3
				elif not (va >= vb <= vc):
					move(d_hi)
					move(d_hi)
					move(d_hi)
					move(d_hi)
					cur = 4
				else:
					return


def b3_jw1(can_wat, gt):
	w = get_water()
	if w < 0.12:
		if can_wat:
			if num_items(I_WAT) >= 14:
				use_item(I_WAT, 2)
				w = get_water()
	t = get_time() + 0.2631578947368421 / (0.2631578947368421 + w)
	if t > gt:
		return t
	return gt

def b3_jw2(can_wat, gt):
	w = get_water()
	if w < 0.20:
		if can_wat:
			if num_items(I_WAT) >= 14:
				use_item(I_WAT, 2)
				w = get_water()
	if w > 0.30:
		t = get_time() + 0.4672897196261682
	else:
		t = get_time() + 0.2631578947368421 / (0.2631578947368421 + w)
	if t > gt:
		return t
	return gt

def b3_jw3(can_wat, gt):
	w = get_water()
	if w < 0.28:
		if can_wat:
			if num_items(I_WAT) >= 14:
				use_item(I_WAT, 2)
				w = get_water()
			elif w < 0.22:
				if num_items(I_WAT) >= 3:
					use_item(I_WAT)
					w = get_water()
	if w > 0.22:
		t = get_time() + 0.5446623093681917
	else:
		t = get_time() + 0.2631578947368421 / (0.2631578947368421 + w)
	if t > gt:
		return t
	return gt

def b3_jc_fast_hi(d_hi, d_lo, d_in, d_out, gt, can_wat):
	f_done = False
	g_done = False
	plant(B3_E_CAC)
	v1 = measure()
	if v1 <= 4:
		ve = v1
		swap(d_out)
		plant(B3_E_CAC)
		v1 = measure()
		if v1 >= 5:
			zdx = v1
			swap(d_in)
			plant(B3_E_CAC)
			vc = measure()
			swap(d_hi)
		else:
			vc = v1
			swap(d_hi)
			plant(B3_E_CAC)
			zdx = measure()
			swap(d_in)
	else:
		zdx = v1
		swap(d_in)
		plant(B3_E_CAC)
		v1 = measure()
		if v1 <= 4:
			ve = v1
			swap(d_out)
			plant(B3_E_CAC)
			vc = measure()
			swap(d_hi)
		else:
			vc = v1
			swap(d_hi)
			plant(B3_E_CAC)
			ve = measure()
			swap(d_out)
	t = get_time() + 1.0
	if t > gt:
		gt = t
	plant(B3_E_CAC)
	vd = measure()
	vd, ve, vc, zdx = b3_1l2u_hi(d_out, d_hi, d_in, vd, ve, vc, zdx)
	move(d_out)
	if ve <= 3:
		vf = ve
		swap(d_lo)
		f_done = True
		plant(B3_E_CAC)
		ve = measure()
	move(d_hi)
	plant(B3_E_CAC)
	va = measure()
	swap(d_hi)
	plant(B3_E_CAC)
	vb = measure()
	vb, ve, va, vc = b3_1l2u_hi(d_lo, d_hi, d_in, vb, ve, va, vc)
	move(d_lo)
	if f_done:
		ve, vf, vb, vd = b3_1l2u_hi(d_lo, d_hi, d_in, ve, vf, vb, vd)
	elif vb <= vd:
		if vb < ve:
			swap(d_hi)
			tmp = vb
			vb = ve
			ve = tmp
	elif vd < ve:
		swap(d_in)
		tmp = vd
		vd = ve
		ve = tmp
	move(d_lo)
	if not f_done:
		plant(B3_E_CAC)
		v1 = measure()
		if v1 <= 2:
			vg = v1
			swap(d_lo)
			g_done = True
			plant(B3_E_CAC)
			vf = measure()
		else:
			vf = v1
	elif vf <= 2:
		vg = vf
		swap(d_lo)
		g_done = True
		plant(B3_E_CAC)
		vf = measure()
	gt = b3_jw1(can_wat, gt)
	if vf > ve:
		swap(d_hi)
		tmp = ve
		ve = vf
		vf = tmp
	move(d_lo)
	if not g_done:
		plant(B3_E_CAC)
		vg = measure()
	gt = b3_jw2(can_wat, gt)
	if vg > vf:
		swap(d_hi)
		tmp = vf
		vf = vg
		vg = tmp
	move(d_lo)
	plant(B3_E_CAC)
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
					v7 = measure(d_lo)
					v6 = measure(d_in)
					continue
				if vg <= v6:
					if vg < vh:
						swap(d_hi)
						tmp = vh
						vh = vg
						vg = tmp
						v7 = measure(d_lo)
						v6 = measure(d_in)
						continue
				elif v6 < vh:
					swap(d_in)
					vh = v6
					v7 = measure(d_lo)
					v6 = measure(d_in)
					continue
				break
	if mv0:
		v7 = -1
		v6 = 10
	b3_jc_rep(d_hi, d_lo, d_in, d_out, mv0, va, vb, vc, vd, ve, vf, vg, vh, zdx, v6, v7, False)
	return gt

def b3_jc_fast_lo(d_hi, d_lo, d_in, d_out, gt, can_wat):
	f_done = False
	g_done = False
	plant(B3_E_CAC)
	v1 = measure()
	if v1 >= 5:
		ve = v1
		swap(d_out)
		plant(B3_E_CAC)
		v1 = measure()
		if v1 <= 4:
			zdx = v1
			swap(d_in)
			plant(B3_E_CAC)
			vc = measure()
			swap(d_lo)
		else:
			vc = v1
			swap(d_lo)
			plant(B3_E_CAC)
			zdx = measure()
			swap(d_in)
	else:
		zdx = v1
		swap(d_in)
		plant(B3_E_CAC)
		v1 = measure()
		if v1 >= 5:
			ve = v1
			swap(d_out)
			plant(B3_E_CAC)
			vc = measure()
			swap(d_lo)
		else:
			vc = v1
			swap(d_lo)
			plant(B3_E_CAC)
			ve = measure()
			swap(d_out)
	t = get_time() + 1.0
	if t > gt:
		gt = t
	plant(B3_E_CAC)
	vd = measure()
	vd, ve, vc, zdx = b3_1l2u_lo(d_out, d_lo, d_in, vd, ve, vc, zdx)
	move(d_out)
	if ve >= 6:
		vf = ve
		swap(d_hi)
		f_done = True
		plant(B3_E_CAC)
		ve = measure()
	move(d_lo)
	plant(B3_E_CAC)
	va = measure()
	swap(d_lo)
	plant(B3_E_CAC)
	vb = measure()
	vb, ve, va, vc = b3_1l2u_lo(d_hi, d_lo, d_in, vb, ve, va, vc)
	move(d_hi)
	if f_done:
		ve, vf, vb, vd = b3_1l2u_lo(d_hi, d_lo, d_in, ve, vf, vb, vd)
	elif vb >= vd:
		if vb > ve:
			swap(d_lo)
			tmp = vb
			vb = ve
			ve = tmp
	elif vd > ve:
		swap(d_in)
		tmp = vd
		vd = ve
		ve = tmp
	move(d_hi)
	if not f_done:
		plant(B3_E_CAC)
		v1 = measure()
		if v1 >= 7:
			vg = v1
			swap(d_hi)
			g_done = True
			plant(B3_E_CAC)
			vf = measure()
		else:
			vf = v1
	elif vf >= 7:
		vg = vf
		swap(d_hi)
		g_done = True
		plant(B3_E_CAC)
		vf = measure()
	gt = b3_jw1(can_wat, gt)
	if vf < ve:
		swap(d_lo)
		tmp = ve
		ve = vf
		vf = tmp
	move(d_hi)
	if not g_done:
		plant(B3_E_CAC)
		vg = measure()
	gt = b3_jw2(can_wat, gt)
	if vg < vf:
		swap(d_lo)
		tmp = vf
		vf = vg
		vg = tmp
	move(d_hi)
	plant(B3_E_CAC)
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
						v7 = measure(d_in)
						v6 = measure(d_hi)
						continue
				elif vg > vh:
					swap(d_lo)
					tmp = vh
					vh = vg
					vg = tmp
					v7 = measure(d_in)
					v6 = measure(d_hi)
					continue
				if v6 < vh:
					swap(d_hi)
					vh = v6
					v7 = measure(d_in)
					v6 = measure(d_hi)
					continue
				break
	if mv0:
		v7 = -1
		v6 = 10
	b3_jc_rep(d_lo, d_hi, d_in, d_out, mv0, -va, -vb, -vc, -vd, -ve, -vf, -vg, -vh, -zdx, -v7, -v6, True)
	return gt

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

def b3_wg0(gt):
	t = get_time() + 0.2564102564102564 / (0.2564102564102564 + get_water())
	if t > gt:
		return t
	return gt

def b3_wgw(gt, thr):
	w = get_water()
	if w < thr:
		if num_items(I_WAT) >= 4:
			use_item(I_WAT)
			w = get_water()
	t = get_time() + 0.2564102564102564 / (0.2564102564102564 + w)
	if t > gt:
		return t
	return gt

def b3_s3_12(v, l0, l1, u0):
	if l0 > l1:
		if l0 > v:
			swap(South)
			t = v
			v = l0
			l0 = t
	elif l1 > v:
		swap(West)
		t = v
		v = l1
		l1 = t
	if u0 < v:
		swap(North)
		t = v
		v = u0
		u0 = t
		if l0 > l1:
			if l0 > v:
				swap(South)
				t = v
				v = l0
				l0 = t
		elif l1 > v:
			swap(West)
			t = v
			v = l1
			l1 = t
	return (v, l0, l1, u0)

def b3_p2_12(dh, dl):
	plant(B3_E_CAC)
	if measure() >= 5:
		swap(dh)
		plant(B3_E_CAC)
		swap(dl)
	else:
		swap(dl)
		plant(B3_E_CAC)
		swap(dh)

def b3_wl12_fn(m, fj, ks, V, wl, cur, use_ext):
	L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, JLEN, EXT, JMOVD = fj
	wdir = False
	while True:
		best = -1
		bd = 999
		row_l = JLEN[cur]
		if wdir:
			for k, l0k, l1k, u0k, u1k in ks:
				if wl[k]:
					dd = row_l[k]
					if dd < bd:
						if k < cur:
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
		else:
			for k, l0k, l1k, u0k, u1k in ks:
				if wl[k]:
					dd = row_l[k]
					if dd < bd:
						if k > cur:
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
		_do_ext = False
		if use_ext:
			if EXT[cur]:
				_do_ext = True
		if _do_ext:
			b3_cj_fix_r0(cur, L0, L1, LD0, LD1, NL, U0, U1, UD0, UD1, NU, m, V, wl)
		else:
			h = V[cur]
			nl2 = NL[cur] > 1
			lj0 = L0[cur]
			dl0 = LD0[cur]
			if nl2:
				lj1 = L1[cur]
				dl1 = LD1[cur]
			nu2 = NU[cur] > 1
			uj0 = U0[cur]
			du0 = UD0[cur]
			if nu2:
				uj1 = U1[cur]
				du1 = UD1[cur]
			while True:
				if nl2:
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
				else:
					z0 = V[lj0]
					if z0 > h:
						swap(dl0)
						V[lj0] = h
						h = z0
						if lj0 < m:
							wl[lj0] = True
				if nu2:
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
				else:
					v0 = V[uj0]
					if v0 < h:
						swap(du0)
						V[uj0] = h
						h = v0
						if uj0 < m:
							wl[uj0] = True
						continue
				break
			V[cur] = h

def b3_pl_cac():
	e = get_entity_type()
	if e != B3_E_CAC:
		if get_ground_type() != G_SOIL:
			till()
		elif e != None:
			till()
			till()
		plant(B3_E_CAC)

def b3_12_sw(a, b, d):
	if a > b:
		swap(d)
		return (b, a)
	return (a, b)

def b3_12_mn(c, a, b, da, db):
	if a < b:
		if a < c:
			swap(da)
			return (a, c, b)
	elif b < c:
		swap(db)
		return (b, a, c)
	return (c, a, b)

def b3_12_c3(da, db, dc, hi_a):
	a_d = False
	b_d = False
	c_d = False
	for _ in (0, 1, 2):
		plant(B3_E_CAC)
		v = measure()
		if hi_a:
			_ta = v >= 6
			_tb = v <= 4
		else:
			_ta = v <= 3
			_tb = v >= 5
		if not a_d and _ta:
			swap(da)
			a_d = True
		elif not b_d and (_tb or (a_d and c_d)):
			swap(db)
			b_d = True
		elif not c_d:
			swap(dc)
			c_d = True
		else:
			swap(da)
			a_d = True
	plant(B3_E_CAC)

def b3_job12(i, d, a):
	n = 12
	if len(a) == 4:
		wmodes, cl0, buy_m2, _pre12 = a
		ac, mids, jmeta, fjs, sx, sy, wf, wp = _pre12
	else:
		wmodes, cl0, buy_m2 = a
		ac, mids, jmeta, fjs, sx, sy, wf, wp = b3_d12(i, cl0)
	ks0 = None
	if fjs:
		_f0 = fjs[0]
		_f0_0, _f0_1, _f0_2, _f0_3, _f0_4, _f0_5, _f0_6, _f0_7, _f0_8, _f0_9 = _f0[0], _f0[1], _f0[2], _f0[3], _f0[4], _f0[5], _f0[6], _f0[7], _f0[8], _f0[9]
		ks0 = []
		for _k in range(len(_f0_0)):
			ks0.append((_k, _f0_0[_k], _f0_1[_k], _f0_5[_k], _f0_6[_k]))
	R = len(wmodes)
	e_cac = B3_E_CAC
	i_wat = I_WAT
	i_ws = I_WS
	i_cac = I_CAC
	w0 = num_items(i_ws)
	if i == 0:
		x0 = 1
		y0 = 0
	elif i == 1:
		x0 = 3
		y0 = 2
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
					continue
		wm = wmodes[r]
		gt = 0.0
		if cl0 or r > 0:
			if i == 0:
				if r == 0:
					go_n(1, 0, n)
				b3_12_c3(West, East, North, False)
				b3_fm_ns()
				move(West)
				move(West)
				move(South)
				move(South)
				b3_12_c3(North, West, South, True)
				b3_fm_ne()
				move(West)
				move(West)
				move(West)
				move(South)
				b3_p2_12(East, South)
				plant(e_cac)
				move(West)
				move(North)
				gt = b3_jc_fast_lo(East, West, South, North, gt, False)
				go_n(8, 9, n)
				b3_fm_nn()
				move(East)
				move(East)
				move(East)
				move(East)
				plant(e_cac)
				gt = b3_wg0(gt)
				v4 = measure()
				move(North)
				plant(e_cac)
				gt = b3_wg0(gt)
				v3 = measure()
				v4, v3 = b3_12_sw(v4, v3, South)
				move(North)
				plant(e_cac)
				gt = b3_wg0(gt)
				v2 = measure()
				v3, v2 = b3_12_sw(v3, v2, South)
				move(East)
				plant(e_cac)
				gt = b3_wgw(gt, 0.15)
				v1 = measure()
				v2, v1 = b3_12_sw(v2, v1, West)
				move(East)
				plant(e_cac)
				gt = b3_wgw(gt, 0.22)
				v0 = measure()
				v1, v0 = b3_12_sw(v1, v0, West)
				V = [v0, v1, v2, v3, v4, -1, 10, -1, 10]
				wl = [False, True, True, True, True]
				b3_cj_fix_r0(0, _f0_0, _f0_1, _f0_2, _f0_3, _f0_4, _f0_5, _f0_6, _f0_7, _f0_8, _f0_9, 5, V, wl)
				b3_wl12_fn(5, _f0, ks0, V, wl, 0, True)
			elif i == 1:
				if r == 0:
					go_n(3, 2, n)
				b3_pk_f5(East, South, North)
				b3_fm2()
				move(West)
				move(North)
				move(North)
				move(North)
				move(North)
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
				for _ in range(3):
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
				move(East)
				move(South)
				plant(e_cac)
				gt = get_time() + 1.0
				move(East)
				move(South)
				gt = b3_jc_fast_hi(East, West, North, South, gt, False)
				go_n(7, 2, n)
				b3_fm_ns()
				move(West)
				move(West)
				move(West)
				move(West)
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
				move(West)
				move(South)
				move(South)
				move(South)
				b3_pk_f5(North, West, East)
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
				b3_cj_fix_r0(7, _f0_0, _f0_1, _f0_2, _f0_3, _f0_4, _f0_5, _f0_6, _f0_7, _f0_8, _f0_9, 8, V, wl)
				b3_wl12_fn(8, _f0, ks0, V, wl, 7, True)
			else:
				if r == 0:
					go_n(8, 5, n)
				b3_p2_12(East, South)
				b3_p2_12(North, West)
				plant(e_cac)
				b3_fm3()
				move(West)
				move(North)
				b3_p2_12(North, West)
				plant(e_cac)
				b3_fm2()
				move(West)
				move(North)
				b3_p2_12(North, West)
				plant(e_cac)
				b3_fm2()
				move(West)
				move(North)
				plant(e_cac)
				b3_fm3()
				move(East)
				move(East)
				move(East)
				move(East)
				b3_p2_12(East, South)
				plant(e_cac)
				b3_fm3()
				move(East)
				move(South)
				b3_p2_12(East, South)
				plant(e_cac)
				t = get_time() + 0.99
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
				move(North)
				move(North)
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
				move(North)
				plant(e_cac)
				gt = b3_wg0(gt)
				v1 = measure()
				v2, v1 = b3_12_sw(v2, v1, South)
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
		gt += 0.025
		wh = None
		if wm == 2:
			wh = wf
		elif wm == 1 and not (r == rm1 and i == 1):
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
				_w_lim = w0 - ws_drop
				while num_items(i_ws) > _w_lim:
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
			_gt3 = gt + 0.062
			while get_time() < _gt3:
				continue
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
	hi_mode, d_hi, d_lo, d_in, d_out, _ic, _id = cfg
	if hi_mode:
		return b3_jc_fast_hi(d_hi, d_lo, d_in, d_out, gt, can_wat)
	return b3_jc_fast_lo(d_hi, d_lo, d_in, d_out, gt, can_wat)

def b3_cw(can_wat, hi, st):
	w = get_water()
	if can_wat:
		if w < 0.25 and num_items(I_WAT) >= 3:
			use_item(I_WAT)
			w = get_water()
		elif w < hi and num_items(I_WAT) >= st:
			use_item(I_WAT)
			w = get_water()
	return w

def b3_d12_run2(can_wat, is_r0, is_f):
	b3_p2_12(East, South)
	plant(B3_E_CAC)
	gt = get_time() + 1.0
	b3_fm3()
	move(South)
	move(East)
	v8 = measure(West)
	v7 = measure(North)
	n3_done = False
	n2_done = False
	n1_done = False
	plant(B3_E_CAC)
	v4 = measure()
	if v4 >= 8:
		v3 = v4
		swap(East)
		n3_done = True
		plant(B3_E_CAC)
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
	gt = get_time() + 1.0
	move(East)
	if not n3_done:
		plant(B3_E_CAC)
		v3 = measure()
	if v3 >= 8:
		v2 = v3
		swap(East)
		n2_done = True
		plant(B3_E_CAC)
		v3 = measure()
	if v4 > v3:
		swap(West)
		tmp = v4
		v4 = v3
		v3 = tmp
	move(East)
	if not n2_done:
		plant(B3_E_CAC)
		v2 = measure()
	if v2 >= 8:
		v1 = v2
		swap(North)
		n1_done = True
		plant(B3_E_CAC)
		v2 = measure()
	gt = b3_gt1(get_water(), gt)
	if v3 > v2:
		swap(West)
		tmp = v3
		v3 = v2
		v2 = tmp
	move(North)
	if not n1_done:
		plant(B3_E_CAC)
		v1 = measure()
	gt = b3_gt1(get_water(), gt)
	if v2 > v1:
		swap(South)
		tmp = v2
		v2 = v1
		v1 = tmp
	move(North)
	plant(B3_E_CAC)
	v0 = measure()
	if is_f:
		w = get_water()
		if w < 0.30:
			if w < 0.25:
				if num_items(I_WAT) >= 3:
					use_item(I_WAT)
					w = get_water()
			elif num_items(I_WAT) >= 14:
				use_item(I_WAT, 2)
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
	plant(B3_E_CAC)
	if is_f:
		w6 = b3_w34()
	else:
		w6 = b3_cw(can_wat, 0.55, 15)
	gt = b3_gt1(w6, gt)
	move(North)
	plant(B3_E_CAC)
	if is_f:
		w = b3_w34()
	else:
		w = b3_cw(can_wat, 0.55, 15)
	swap(East)
	plant(B3_E_CAC)
	t_p = get_time()
	wc = w
	if w6 < wc:
		wc = w6
	if is_f:
		if wc > 0.4:
			t = t_p + 0.3968253968253968
		else:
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
				move(South)
				move(South)
				cur = 2
			elif v4 > v3:
				move(South)
				move(South)
				move(West)
				cur = 3
			elif not (v8 <= v4 <= v7):
				move(South)
				move(South)
				move(West)
				move(West)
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
				move(West)
				move(West)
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
				move(North)
				move(North)
				cur = 0
			elif not (v8 <= v4 <= v7):
				move(West)
				move(West)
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
				move(North)
				move(North)
				cur = 0
			else:
				return gt
		elif cur == 4:
			v4, v8, v7, v3 = b3_1l2u_hi(West, North, East, v4, v8, v7, v3)
			if v2 < v3:
				move(East)
				cur = 3
			elif v1 < v2:
				move(East)
				move(East)
				cur = 2
			elif v0 < v1:
				move(East)
				move(East)
				move(North)
				cur = 1
			elif not (v6 <= v0 <= v5):
				move(East)
				move(East)
				move(North)
				move(North)
				cur = 0
			else:
				return gt

def b3_wt(w):
	return b3_wt2(w, num_items(I_WAT))

def b3_wt2(w, st_w):
	if w < 0.24:
		if st_w >= 18:
			use_item(I_WAT, 3)
			return get_water()
	if st_w >= 14:
		use_item(I_WAT, 2)
		return get_water()
	if st_w:
		use_item(I_WAT)
		return get_water()
	return w

def b3_w34():
	w = get_water()
	if w < 0.34:
		if w < 0.25:
			if num_items(I_WAT) >= 3:
				use_item(I_WAT)
				return get_water()
		elif num_items(I_WAT) >= 14:
			use_item(I_WAT, 2)
			return get_water()
	return w

def b3_s3(pd, gt, d_hi, d_lo, d_bk, d_e0, d_e1):
	plant(B3_E_CAC)
	wm = get_water()
	v = measure()
	_end = None
	if pd:
		pd = False
		if v <= 3:
			swap(d_lo)
			plant(B3_E_CAC)
			swap(d_bk)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			_end = d_lo
		else:
			swap(d_bk)
			plant(B3_E_CAC)
			v = measure()
	if not _end:
		if v >= 6:
			swap(d_hi)
			plant(B3_E_CAC)
			move(d_lo)
			plant(B3_E_CAC)
			_end = d_hi
		elif v <= 3:
			swap(d_lo)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			_end = d_lo
		else:
			move(d_lo)
			plant(B3_E_CAC)
			_end = d_hi
			pd = True
	gt = b3_gt(get_water(), wm, gt)
	move(_end)
	plant(B3_E_CAC)
	wm = get_water()
	if wm < 0.14:
		st = num_items(I_WAT)
		if st >= 16:
			wm = b3_wt2(wm, st)
	v = measure()
	_end = None
	if pd:
		pd = False
		if v <= 3:
			swap(d_lo)
			plant(B3_E_CAC)
			swap(d_bk)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			_end = d_lo
		else:
			swap(d_bk)
			plant(B3_E_CAC)
			v = measure()
	if not _end:
		if v >= 6:
			swap(d_hi)
			plant(B3_E_CAC)
			move(d_lo)
			plant(B3_E_CAC)
			_end = d_hi
		elif v <= 3:
			swap(d_lo)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			_end = d_lo
		else:
			move(d_lo)
			plant(B3_E_CAC)
			_end = d_hi
			pd = True
	w = get_water()
	if w < 0.14:
		st = num_items(I_WAT)
		if st >= 16:
			w = b3_wt2(w, st)
	gt = b3_gt(w, wm, gt)
	move(_end)
	plant(B3_E_CAC)
	wm = get_water()
	if wm < 0.34:
		st = num_items(I_WAT)
		if st >= 12:
			wm = b3_wt2(wm, st)
		elif wm < 0.22:
			if st >= 3:
				wm = b3_wt2(wm, st)
	v = measure()
	_end = None
	if pd:
		if v <= 3:
			swap(d_lo)
			plant(B3_E_CAC)
			swap(d_bk)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			_end = d_e0
		else:
			swap(d_bk)
			plant(B3_E_CAC)
			v = measure()
	if not _end:
		if v >= 5:
			swap(d_hi)
			plant(B3_E_CAC)
			move(d_lo)
			plant(B3_E_CAC)
			_end = d_e1
		else:
			swap(d_lo)
			plant(B3_E_CAC)
			move(d_hi)
			plant(B3_E_CAC)
			_end = d_e0
	w = get_water()
	if w < 0.34:
		st = num_items(I_WAT)
		if st >= 12:
			w = b3_wt2(w, st)
		elif w < 0.22:
			if st >= 3:
				w = b3_wt2(w, st)
	gt = b3_gt(w, wm, gt)
	move(_end)
	return gt

def b3_rl0_step(v):
	if v >= 6:
		swap(East)
		plant(B3_E_CAC)
		move(South)
		plant(B3_E_CAC)
		move(East)
		return False
	if v <= 3:
		swap(South)
		plant(B3_E_CAC)
		move(East)
		plant(B3_E_CAC)
		move(South)
		return False
	move(South)
	plant(B3_E_CAC)
	move(East)
	return True

def b3_rl1_cross(dh0, dl0, dh1, dl1):
	plant(B3_E_CAC)
	if measure() >= 5:
		swap(dh0)
		plant(B3_E_CAC)
		if measure() >= 5:
			swap(dh1)
			plant(B3_E_CAC)
			swap(dl0)
			plant(B3_E_CAC)
			move(dl1)
			plant(B3_E_CAC)
			gt = get_time() + 1.0
			move(dh1)
			return gt
		swap(dl0)
	else:
		swap(dl0)
		plant(B3_E_CAC)
		if measure() < 5:
			swap(dl1)
			plant(B3_E_CAC)
			swap(dh0)
			plant(B3_E_CAC)
			move(dh1)
			plant(B3_E_CAC)
			gt = get_time() + 1.0
			move(dl1)
			return gt
		swap(dh0)
	plant(B3_E_CAC)
	if measure() >= 5:
		swap(dh1)
		plant(B3_E_CAC)
		move(dl1)
		plant(B3_E_CAC)
		gt = get_time() + 1.0
		move(dh1)
	else:
		swap(dl1)
		plant(B3_E_CAC)
		move(dh1)
		plant(B3_E_CAC)
		gt = get_time() + 1.0
		move(dl1)
	return gt

def b3_job16(i, d, a):
	n = 16
	wd, R, can_wat, cl0, wf_sh, t_r0 = a
	w0 = num_items(I_WS)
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
	elif i in B3_JC_CFG:
		rl = 2
		x0, y0, sx, sy, _fj = {9: (1, 4, 0, 5, 0), 10: (8, 1, 9, 0, 1), 11: (1, 12, 0, 13, 0), 13: (3, 14, 3, 14, 3), 14: (14, 7, 14, 7, 4), 15: (11, 14, 11, 14, 3)}[i]
		jc_cfg = B3_JC_CFG[i]
		if not cl0:
			fj = b3_fj16(_fj)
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
			e = get_entity_type()
			if e != B3_E_CAC:
				if get_ground_type() != G_SOIL:
					till()
				elif e != None:
					till()
					till()
				plant(B3_E_CAC)
			w = get_water()
			if can_wat:
				st = num_items(I_WAT)
				if i == 4 and ci < 3 and w < 0.72 and st >= 2:
					nw = (0.72 - w) // 0.25 + 1
					if nw > st - 1:
						nw = st - 1
					if nw >= 1:
						use_item(I_WAT, nw)
						w = get_water()
				elif ((i == 0 or i == 1) and ci >= 7 and w < 0.50 and st >= 2) or ((i == 2 or i == 4 or i == 6 or i == 7) and ci >= nac - 3 and w < 0.50 and st >= 2) or ((i == 3 or i == 5 or i == 8) and ci >= nac - 2 and w < 0.50 and st >= 2):
					nw = (0.50 - w) // 0.25 + 1
					if nw > st - 1:
						nw = st - 1
					if nw >= 1:
						use_item(I_WAT, nw)
						w = get_water()
				elif w < 0.12 and st >= 1:
					use_item(I_WAT)
					w = get_water()
				elif w < 0.25 and st > 18:
					use_item(I_WAT)
					w = get_water()
			gt = b3_gt1(w, gt)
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
		gt += 0.132
		if wd:
			if not w_fast:
				for cx, cy in b3_wc_16(i):
					go_n(cx, cy, n)
					if num_items(I_WS) >= 1:
						if get_entity_type() == B3_E_CAC:
							use_item(I_WS)
		if rm1 > 0:
			if i == 0:
				go_n(x0, y0, n)
				while get_time() < gt:
					pass
				w_drop = 30
				if not w_fast and wd:
					w_drop = 77
				_w_lim = w0 - w_drop
				while num_items(I_WS) > _w_lim:
					pass
				while not can_harvest():
					pass
				harvest()
				w0 = num_items(I_WS)
			else:
				go_after = True
				if get_time() < gt + 0.002:
					go_n(x0, y0, n)
					go_after = False
				elif get_entity_type() != B3_E_CAC:
					go_n(sx, sy, n)
				while get_time() < gt + 0.007:
					pass
				if w_fast and (not wf_sh and rl <= 1 or num_items(I_WS) <= w0 - 26):
					while get_time() < gt:
						pass
					c_pre = num_items(I_CAC)
					use_item(I_WS, 2)
				else:
					use_item(I_WS)
					while get_time() < gt:
						pass
					c_pre = num_items(I_CAC)
					use_item(I_WS)
				if go_after:
					go_n(x0, y0, n)
		else:
			while get_time() < gt:
				pass
		r_start = 1
	r_end = R
	if can_wat and w_fast:
		r_end = 1
	for r in range(r_start, r_end):
		if r > 0:
			if i != 0:
				while num_items(I_CAC) == c_pre:
					pass
				w0_r = num_items(I_WS)
		else:
			go_n(x0, y0, n)
			if PK_CX != None:
				tw = get_time() + 30.0
				# (out of carrots: the harvester has given up on the last pumpkin)
				tc = get_time() + 6.0
				sc = get_cost(E_PK)[I_CAR]
				while num_unlocked(U_CAC) < 3:
					_tq = get_time()
					if _tq > tw or (_tq > tc and num_items(I_CAR) < sc):
						return -1
				w0 = num_items(I_WS)
			w0_r = num_items(I_WS)
		if rl == 0:
			if r == 0:
				gt = b3_pk(15, 0.0, can_wat, True, d_hi, d_lo, d_bk)
			else:
				gt = b3_pk(15, 0.0, can_wat, False, d_hi, d_lo, d_bk)
			b3_fm3()
			for _ in range(3):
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
			if r == 0:
				gt = b3_pk(23, gt, can_wat, True, d_hi, d_lo, d_bk)
			else:
				gt = b3_pk(23, gt, can_wat, False, d_hi, d_lo, d_bk)
			plant(B3_E_CAC)
			w = b3_cw(can_wat, 0.55, 12)
			wc = w
			if r >= 2:
				if num_items(I_WAT) >= 8:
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
			for _ in range(3):
				move(d1)
				move(d2)
				b3_fm2()
			move(d1)
			move(d2)
			b3_fm3()
			if can_wat and i == 6 and num_items(I_WAT) >= 5:
				if r == 1 or r == 14 or r == 28:
					move(dh0)
					wx = get_water()
					if wx < 0.75:
						use_item(I_WAT, (0.75 - wx) // 0.25 + 1)
					move(dl1)
				elif r == 2 or r == 15 or r == 29:
					move(dl0)
					wx = get_water()
					if wx < 0.75:
						use_item(I_WAT, (0.75 - wx) // 0.25 + 1)
					move(dh1)
		elif rl == 2:
			gt = b3_jc_plant_sort(jc_cfg, fj, 0.0, can_wat)
			if can_wat and i == 14 and r % 10 == 1:
				go_n(x0, y0, n)
				move(West)
				ws_d14 = get_water()
				if ws_d14 < 0.85 and num_items(I_WAT) >= 4:
					nw = (0.85 - ws_d14) // 0.25 + 1
					if nw > 3:
						nw = 3
					use_item(I_WAT, nw)
		elif rl == 3:
			gt = b3_d12_run2(can_wat, r == 0, False)
		elif rl == 4:
			if r == 0:
				gt = b3_pk(1, 0.0, can_wat, True, East, South, North)
			elif r % 12 == 0:
				gt = b3_pk(1, 0.0, can_wat, False, East, South, North)
			else:
				b3_p2_12(East, South)
				plant(B3_E_CAC)
				gt = get_time() + 1.0
			go_n(op1_x, op1_y, n)
			plant(B3_E_CAC)
			w = get_water()
			gt = b3_gt1(w, gt)
			move(op2_d)
			b3_p2_12(North, West)
			plant(B3_E_CAC)
			w = get_water()
			if w > 0.18:
				w = 0.18
			gt = b3_gt1(w, gt)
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
						if num_items(I_WS) >= 1:
							if get_entity_type() == B3_E_CAC:
								use_item(I_WS)
		if r < rm1:
			if i == 0:
				_gt16 = gt + 0.048
				while get_time() < _gt16:
					pass
				w_drop = 30
				if not w_fast and wd and r == 0:
					w_drop = 77
				_w_lim = w0 - w_drop
				while num_items(I_WS) > _w_lim:
					pass
				while not can_harvest():
					pass
				if r == 0:
					R = min(R, 1 + num_items(I_PK) // 1544)
					rm1 = R - 1
				harvest()
				w0 = num_items(I_WS)
			else:
				go_after = need_go
				if need_go and gt - get_time() >= 0.05:
					go_n(x0, y0, n)
					go_after = False
				ws_now = num_items(I_WS)
				want_1 = False
				if w_fast and ws_now < 95000:
					if get_time() > gt + 0.015:
						if ws_now <= w0_r - 28 or (ws_now <= w0_r - 26 and ws_now < 2500 * r + 12000):
							want_1 = True
					if (not wf_sh and r < 9 and rl <= 1) or (r >= 34 and ws_now < 73000 and rl <= 1) or (r >= 37 and ws_now < 73000):
						want_1 = True
				if want_1:
					_gt16 = gt + 0.048
					while get_time() < _gt16:
						pass
					if r == 0:
						R = min(R, 1 + num_items(I_PK) // 1544)
						rm1 = R - 1
					c_pre = num_items(I_CAC)
					use_item(I_WS, 2)
				else:
					_gt17 = gt + 0.015
					while get_time() < _gt17:
						pass
					use_item(I_WS)
					_gt16 = gt + 0.048
					while get_time() < _gt16:
						pass
					if r == 0:
						R = min(R, 1 + num_items(I_PK) // 1544)
						rm1 = R - 1
					c_pre = num_items(I_CAC)
					use_item(I_WS)
				if go_after:
					go_n(x0, y0, n)
		else:
			_gt3 = gt + 0.062
			while get_time() < _gt3:
				pass
	if can_wat and w_fast and R > 1:
		if rl == 0:
			is_i3 = i == 3
			for r in range(1, R):
				while num_items(I_CAC) == c_pre:
					pass
				w0_r = num_items(I_WS)
				pd = False
				plant(B3_E_CAC)
				v = measure()
				pd = b3_rl0_step(v)
				plant(B3_E_CAC)
				v = measure()
				if pd:
					if v <= 3:
						swap(South)
						plant(B3_E_CAC)
						swap(North)
						plant(B3_E_CAC)
						pd = False
						move(East)
						plant(B3_E_CAC)
						move(South)
					else:
						swap(North)
						plant(B3_E_CAC)
						v = measure()
						pd = False
						pd = b3_rl0_step(v)
				else:
					pd = b3_rl0_step(v)
				gt = get_time() + 0.99
				gt = b3_s3(pd, gt, d_hi, d_lo, d_bk, d_hb, d_bk)
				b3_fm3()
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
				if is_i3:
					b3_fm_nw()
				else:
					b3_fm_nn()
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 0, False, x0, y0)
		elif rl == 1:
			is_i7 = i == 7
			is_i6 = i == 6
			is_wn = d1 == West
			_i6w = (0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
			for r in range(1, R):
				while num_items(I_CAC) == c_pre:
					pass
				w0_r = num_items(I_WS)
				gt = b3_rl1_cross(dh0, dl0, dh1, dl1)
				gt = b3_s3(False, gt, d_hi, d_lo, d_bk, d_lo, d_hi)
				plant(B3_E_CAC)
				w = get_water()
				if w < 0.36:
					st_w = num_items(I_WAT)
					if w < 0.24:
						if st_w >= 18:
							use_item(I_WAT, 3)
							w = get_water()
						elif st_w >= 12:
							use_item(I_WAT, 2)
							w = get_water()
						elif w < 0.22:
							if st_w >= 3:
								use_item(I_WAT)
								w = get_water()
					elif st_w >= 12:
						use_item(I_WAT, 2)
						w = get_water()
				if w <= 0.28:
					gt = b3_gt1(w, gt)
				elif r >= 2:
					if w <= 0.36:
						gt = b3_gt1(w, gt)
					elif num_items(I_WAT) >= 8:
						if w > 0.42:
							gt = b3_gtc(0.3852080123266564, gt)
						else:
							gt = b3_gt1(w, gt)
					else:
						gt = b3_gtc(0.4222972972972973, gt)
				else:
					gt = b3_gtc(0.4844961240310078, gt)
				if is_i7:
					b3_fm_ne()
				else:
					b3_fm3()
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
				h = measure()
				if is_wn:
					s = w
					e = nn
					w = measure(West)
					nn = measure(North)
				else:
					w = s
					nn = e
					s = measure(South)
					e = measure(East)
				h, w, s, e, nn = b3_srt(h, w, s, e, nn)
				move(d1)
				move(d2)
				h = measure()
				if is_wn:
					s = w
					e = nn
					w = measure(West)
					nn = measure(North)
				else:
					w = s
					nn = e
					s = measure(South)
					e = measure(East)
				b3_srt(h, w, s, e, nn)
				move(d1)
				move(d2)
				b3_fm3()
				if is_i6:
					_iw6 = _i6w[r]
					if _iw6:
						if num_items(I_WAT) >= 5:
							if _iw6 == 1:
								move(dh0)
								wx = get_water()
								if wx < 0.75:
									use_item(I_WAT, (0.75 - wx) // 0.25 + 1)
								move(dl1)
							else:
								move(dl0)
								wx = get_water()
								if wx < 0.75:
									use_item(I_WAT, (0.75 - wx) // 0.25 + 1)
								move(dh1)
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 0, False, x0, y0)
		elif rl == 2:
			is_i14 = i == 14
			hi_mode, d_hi, d_lo, d_in, d_out, _ic, _id = jc_cfg
			if hi_mode:
				for r in range(1, R):
					while num_items(I_CAC) == c_pre:
						pass
					w0_r = num_items(I_WS)
					gt = b3_jc_fast_hi(d_hi, d_lo, d_in, d_out, 0.0, True)
					c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, True, x0, y0)
			else:
				for r in range(1, R):
					while num_items(I_CAC) == c_pre:
						pass
					w0_r = num_items(I_WS)
					gt = b3_jc_fast_lo(d_hi, d_lo, d_in, d_out, 0.0, True)
					if is_i14:
						if r == 1 or r == 21:
							go_n(x0, y0, n)
							move(West)
							ws_d14 = get_water()
							if ws_d14 < 0.85:
								if num_items(I_WAT) >= 4:
									nw = (0.85 - ws_d14) // 0.25 + 1
									if nw > 3:
										nw = 3
									use_item(I_WAT, nw)
					c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, True, x0, y0)
		elif rl == 3:
			for r in range(1, R):
				while num_items(I_CAC) == c_pre:
					pass
				w0_r = num_items(I_WS)
				gt = b3_d12_run2(True, False, True)
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, True, x0, y0)
		elif rl == 4:
			is_i0 = i == 0
			_bi = 0
			_bn = len(B3_BUYS)
			for r in range(1, R):
				if not is_i0:
					while num_items(I_CAC) == c_pre:
						pass
					w0_r = num_items(I_WS)
					while _bi < _bn:
						_bu, _bl = B3_BUYS[_bi]
						if num_unlocked(_bu) < _bl:
							if buy(_bu):
								if num_unlocked(_bu) >= _bl:
									_bi += 1
							break
						_bi += 1
				if r % 12 == 0:
					gt = b3_pk(1, 0.0, True, False, East, South, North)
					go_n(op1_x, op1_y, 16)
				else:
					b3_p2_12(East, South)
					plant(B3_E_CAC)
					gt = get_time() + 1.0
					if is_i0:
						move(East)
						move(North)
						move(North)
					else:
						move(West)
						move(West)
						move(South)
				plant(B3_E_CAC)
				w = get_water()
				gt = b3_gt1(w, gt)
				move(op2_d)
				b3_p2_12(North, West)
				plant(B3_E_CAC)
				w = get_water()
				if w > 0.18:
					gt = b3_gtc(0.5938242280285036, gt)
				else:
					gt = b3_gt1(w, gt)
				if is_i0:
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
				gt = b3_pk_f2(gt, East, South, North, West)
				h = measure()
				w = measure(West)
				s = measure(South)
				e = measure(East)
				nn = measure(North)
				b3_srt(h, w, s, e, nn)
				move(West)
				move(North)
				if is_i0:
					b3_fm_nn()
				else:
					b3_fm_nw()
				move(East)
				move(East)
				move(South)
				move(South)
				b3_fm3()
				if is_i0:
					if r < rm1:
						_gt16 = gt + 0.048
						while get_time() < _gt16:
							pass
						_w30 = w0 - 30
						while num_items(I_WS) > _w30:
							pass
						while not can_harvest():
							pass
						harvest()
						w0 = num_items(I_WS)
					else:
						_gt3 = gt + 0.062
						while get_time() < _gt3:
							pass
				else:
					c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, False, x0, y0)
		else:
			for r in range(1, R):
				while num_items(I_CAC) == c_pre:
					pass
				w0_r = num_items(I_WS)
				gt = b3_pk(2, 0.0, False, False, North, West, East)
				go_n(7, 2, n)
				gt = b3_pk_f2(gt, North, West, East, South)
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
				c_pre = b3_pk_f3(r, rm1, gt, w0_r, wf_sh, 5, False, x0, y0)
	return 0

def b3_init():
	global B3_H
	global B3_DM
	B3_H = {'0':0,'1':1,'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'a':10,'b':11,'c':12,'d':13,'e':14,'f':15}
	B3_DM = {'N':North,'E':East,'S':South,'W':West}

def cactus_round(weird, R):
	b3_init()
	global B3_LT_12
	global B3_LT_16
	d = drones()
	n = get_world_size()
	if n == 12 and d == 4:
		cl0 = get_time() - B3_LT_12 < 1.0
		if num_unlocked(U_CAC) == 2 and num_items(I_PK) >= 4 * B3_CELLS_12 * 4 and num_items(I_WS) >= 60:
			fan(b3_job12, 0, d, d, ((2, 1, 1, 1), cl0, True))
		else:
			fan(b3_job12, 0, d, d, ((0,), cl0, False))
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
MZ_RESCUE = 1.0
MZ_PARK_MIN = 2
MZ_COST = 0
MZ_GOAL = 0
MZ_UP = 0
MZ_EARLY = 4
MZ_RESCUE_E = 0.2
MZ_ADOPT = 4
SUN_MZ = None
SUN_MZ_DONE = False
MZ_GXS = 4
# a maze that pays for two Megafarm levels: the main drone buys the first one mid-maze (MZ_BUY gold),
# then every drone hands half of its cells to a new drone instead of a new maze being made
MZ_BUY = 0
MZ_SPENT = 0
MZ_MD = 0
MZ_KID = None
# a wall on my map has come down: its shortest ways may leave the tree
MZ_SC = False
MZ_HEALN = 24
# with at least this many cells of my own, ways only to my cells and those a race takes me to
MZ_PRX = 24
# for these drone counts (bits: 2, 4, 8, 16) half the drones map the maze, then each hands half
# of its cells (cut at one tree edge, so the halves are even) to a new drone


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
	down = None
	_dif = dp[a] - dp[b]
	if _dif > 0:
		for _ in range(_dif):
			k = pd[a]
			move(rdirs[k])
			a -= dd[k]
	elif _dif < 0:
		for _ in range(-_dif):
			k = pd[b]
			down = (dirs[k], down)
			b -= dd[k]
	while a != b:
		k = pd[a]
		move(rdirs[k])
		a -= dd[k]
		k = pd[b]
		down = (dirs[k], down)
		b -= dd[k]
	while down:
		_d, down = down
		move(_d)
	return True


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
			if nc not in seen and can_move(DIRS[k]):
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
		for y in adj[x]:
			if y not in own and y in adj and (n != 16 or y not in MZ_SI):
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
		mz_serve3(goal, per, cost, g0, park)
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
	park = d >= MZ_PARK_MIN
	return (goal, stop, st, park)


MZ_G0 = 0
MZ_FULL = False
MZ_FK = 8


MZ_DOORS = []


def mz_explore_edges4(me, si, n, cost, goal, ret_state):
	global DD
	dd = [n, 1, -n, -1]
	DD = dd
	cx = get_pos_x()
	cy = get_pos_y()
	c = cx + cy * n
	if get_entity_type() == E_TR:
		if num_items(I_GOLD) < goal:
			use_item(I_WS, cost)
	exp_dl = get_time() + 3.4
	h2 = n // 2
	x0 = (me % 2) * h2
	y0 = (me // 2) * h2
	y1 = y0 + h2
	in_q = {}
	for _r in range(y0 * n + x0, y1 * n + x0, n):
		for _c in range(_r, _r + h2):
			in_q[_c] = True
	dp = {c: 0}
	ost = []
	for _sc in si:
		if si[_sc] != me:
			ost.append((_sc % n, _sc // n, _sc))
			dp[_sc] = -1
	hit_s = {}
	tx_hi = -1
	tx_lo = 99
	ty_hi = -1
	ty_lo = 99
	bd = 999
	for _ox, _oy, _osc in ost:
		_d = abs(cx - _ox) + abs(cy - _oy)
		if _d < bd:
			bd = _d
			tx_hi = _ox
			tx_lo = _ox
			ty_hi = _oy
			ty_lo = _oy
	d0 = (0, n, North, South, 2)
	d1 = (1, 1, East, West, 3)
	d2 = (2, -n, South, North, 0)
	d3 = (3, -1, West, East, 1)
	_od = ((d1, d2, d3), (d0, d2, d3), (d0, d1, d3), (d0, d1, d2))
	if ret_state:
		pd = {c: -1}
		par = {c: c}
		order = [c]
		ac = []
		adj = {c: ac}
	else:
		edges = []
	stk = None
	nodes = [c]
	ks = None
	ks2 = None
	ks3 = None
	pending = 0
	for _dt in (d0, d1, d2, d3):
		k, dk, _fd, _rd, b = _dt
		if can_move(_fd):
			nc = c + dk
			if nc in si:
				dp[nc] = 1
				hit_s[nc] = True
				if ret_state:
					pd[nc] = k
					par[nc] = c
					order.append(nc)
					ac.append(nc)
					adj[nc] = [c]
				else:
					edges.append((c, k, nc, b))
			else:
				pending += 1
				if nc in in_q:
					ks3 = (_dt, ks3)
				elif (k == 0 and cy < ty_hi) or (k == 1 and cx < tx_hi) or (k == 2 and cy > ty_lo) or (k == 3 and cx > tx_lo):
					ks2 = (_dt, ks2)
				else:
					ks = (_dt, ks)
	kids_prev = None
	nd = 0
	_cur_di = None
	_cur_nc = 0
	doors = []
	while True:
		if _cur_di:
			if get_time() >= exp_dl:
				_k, _dk, _fd, _rd, _b = _cur_di
				if _cur_nc not in dp:
					doors.append((c, _k, _cur_nc, _b))
				break
			k, dk, _fd, _rd, b = _cur_di
			nc = _cur_nc
			_cur_di = None
		else:
			if not pending:
				break
			if get_time() >= exp_dl:
				break
			if ks3:
				_di, ks3 = ks3
			elif ks2:
				_di, ks2 = ks2
			elif ks:
				_di, ks = ks
			else:
				ks3, ks2, ks, kids_prev = kids_prev
				nodes.pop()
				_u_t = nodes[-1]
				while c != _u_t:
					if get_time() >= exp_dl:
						break
					_rd, c, stk = stk
					move(_rd)
					if ret_state:
						nd -= 1
				if ret_state:
					ac = adj[c]
				continue
			pending -= 1
			k, dk, _fd, _rd, b = _di
			nc = c + dk
			if nc in dp:
				continue
		move(_fd)
		if get_entity_type() == E_TR:
			if num_items(I_GOLD) < goal:
				use_item(I_WS, cost)
		if ret_state:
			ac.append(nc)
			ac = [c]
			adj[nc] = ac
			pd[nc] = k
			par[nc] = c
			order.append(nc)
			nd += 1
			dp[nc] = nd
		else:
			edges.append((c, k, nc, b))
			dp[nc] = 1
		stk = (_rd, c, stk)
		c = nc
		_k1 = None
		_k2 = None
		_k3 = None
		for _dt in _od[b]:
			_k0, _dk0, _f0, _r0, _b0 = _dt
			if can_move(_f0):
				_nc0 = c + _dk0
				if _nc0 not in dp:
					if _k1:
						if _k2:
							_k3 = _dt
							_nc3 = _nc0
						else:
							_k2 = _dt
							_nc2 = _nc0
					else:
						_k1 = _dt
						_nc1 = _nc0
				elif dp[_nc0] < 0:
					if ret_state:
						dp[_nc0] = nd + 1
						pd[_nc0] = _k0
						par[_nc0] = c
						order.append(_nc0)
						ac.append(_nc0)
						adj[_nc0] = [c]
					else:
						dp[_nc0] = 1
						edges.append((c, _k0, _nc0, _b0))
					hit_s[_nc0] = True
					cx = c % n
					cy = c // n
					tx_hi = -1
					tx_lo = 99
					ty_hi = -1
					ty_lo = 99
					bd = 999
					for _ox, _oy, _osc in ost:
						if _osc not in hit_s:
							_d = abs(cx - _ox) + abs(cy - _oy)
							if _d < bd:
								bd = _d
								tx_hi = _ox
								tx_lo = _ox
								ty_hi = _oy
								ty_lo = _oy
		if _k1:
			if _k2:
				cx = c % n
				cy = c // n
				nks = None
				nks2 = None
				nks3 = None
				if _k3:
					_cl = ((_k1, _nc1), (_k2, _nc2), (_k3, _nc3))
					pending += 3
				else:
					_cl = ((_k1, _nc1), (_k2, _nc2))
					pending += 2
				for _dt, _ncx in _cl:
					_k0, _dk0, _f0, _r0, _b0 = _dt
					if _ncx in in_q:
						nks3 = (_dt, nks3)
					elif _k0 < 2:
						if (_k0 == 0 and cy < ty_hi) or (_k0 == 1 and cx < tx_hi):
							nks2 = (_dt, nks2)
						else:
							nks = (_dt, nks)
					elif (_k0 == 2 and cy > ty_lo) or (_k0 == 3 and cx > tx_lo):
						nks2 = (_dt, nks2)
					else:
						nks = (_dt, nks)
				kids_prev = (ks3, ks2, ks, kids_prev)
				nodes.append(c)
				ks3 = nks3
				ks2 = nks2
				ks = nks
			else:
				_cur_di = _k1
				_cur_nc = _nc1
		elif pending:
			_u_t = nodes[-1]
			while c != _u_t:
				if get_time() >= exp_dl:
					break
				_rd, c, stk = stk
				move(_rd)
				if ret_state:
					nd -= 1
			if ret_state:
				ac = adj[c]
	if ret_state:
		for _ox, _oy, _osc in ost:
			if _osc not in hit_s:
				dp.pop(_osc)
	if pending:
		_dl_stk = [(nodes[-1], ks3, ks2, ks)]
		while kids_prev:
			_k3, _k2, _k1, kids_prev = kids_prev
			nodes.pop()
			_u = nodes[-1]
			if _k3 or _k2 or _k1:
				_dl_stk.append((_u, _k3, _k2, _k1))
		for _u, _k3, _k2, _k1 in _dl_stk:
			for _kl in (_k1, _k2, _k3):
				while _kl:
					_di, _kl = _kl
					_k, _dk, _fd, _rd, _b = _di
					_y = _u + _dk
					if _y not in dp or dp[_y] < 0:
						doors.append((_u, _k, _y, _b))
	if ret_state:
		return (adj, dp, pd, par, order, c, doors)
	return (edges, doors)


def mz_explore_edges(me, si, n, cost, goal, ret_state):
	if len(si) == 4:
		return mz_explore_edges4(me, si, n, cost, goal, ret_state)
	global DD
	dd = [n, 1, -n, -1]
	DD = dd
	c = get_pos_x() + get_pos_y() * n
	if get_entity_type() == E_TR:
		if num_items(I_GOLD) < goal:
			use_item(I_WS, cost)
	dp = {}
	for _sc in si:
		dp[_sc] = -1
	dp[c] = 0
	if ret_state:
		pd = {c: -1}
		par = {c: c}
		order = [c]
		ac = []
		adj = {c: ac}
	else:
		edges = []
	stk = None
	kids = []
	d0 = (0, n, North, South, 2)
	d1 = (1, 1, East, West, 3)
	d2 = (2, -n, South, North, 0)
	d3 = (3, -1, West, East, 1)
	_od = ((d1, d2, d3), (d0, d2, d3), (d0, d1, d3), (d0, d1, d2))
	ks = None
	pending = 0
	for _dt in (d0, d1, d2, d3):
		k, dk, _fd, _rd, b = _dt
		if can_move(_fd):
			nc = c + dk
			if nc in si:
				dp[nc] = 1
				if ret_state:
					pd[nc] = k
					par[nc] = c
					order.append(nc)
					ac.append(nc)
					adj[nc] = [c]
				else:
					edges.append((c, k, nc, b))
			else:
				ks = (_dt, ks)
				pending += 1
	kids.append(ks)
	nd = 0
	_cur_di = None
	_cur_nc = 0
	while True:
		if _cur_di:
			k, dk, _fd, _rd, b = _cur_di
			nc = _cur_nc
			_cur_di = None
		else:
			if not pending:
				break
			if ks:
				_di, ks = ks
				pending -= 1
				k, dk, _fd, _rd, b = _di
				nc = c + dk
				if nc in dp:
					continue
			else:
				kids.pop()
				ks = kids[-1]
				_rd, c, stk = stk
				move(_rd)
				nd -= 1
				if ret_state:
					ac = adj[c]
				continue
		move(_fd)
		if get_entity_type() == E_TR:
			if num_items(I_GOLD) < goal:
				use_item(I_WS, cost)
		if ret_state:
			ac.append(nc)
			ac = [c]
			adj[nc] = ac
			pd[nc] = k
			par[nc] = c
			order.append(nc)
		else:
			edges.append((c, k, nc, b))
		stk = (_rd, c, stk)
		nd0 = nd
		nd += 1
		c = nc
		dp[c] = nd
		_k1 = None
		_k2 = None
		_k3 = None
		for _dt in _od[b]:
			_k, _dk, _f2, _r2, _b2 = _dt
			if can_move(_f2):
				_nc0 = c + _dk
				if _nc0 not in dp:
					if _k1:
						if _k2:
							_k3 = _dt
						else:
							_k2 = _dt
					else:
						_k1 = _dt
						_nc1 = _nc0
				elif dp[_nc0] < 0:
					dp[_nc0] = nd + 1
					if ret_state:
						pd[_nc0] = _k
						par[_nc0] = c
						order.append(_nc0)
						ac.append(_nc0)
						adj[_nc0] = [c]
					else:
						edges.append((c, _k, _nc0, _b2))
					if si[_nc0] < me:
						_ls = nd // 2
					else:
						_ls = (nd + 1) // 2
					kids[nd0] = ks
					L = nd0
					while L > _ls:
						_kl = kids[L]
						if _kl:
							while _kl:
								_x0, _kl = _kl
								pending -= 1
							kids[L] = None
						L -= 1
					ks = kids[nd0]
					if nd > _ls:
						_k1 = None
						_k2 = None
						break
		if _k1:
			if _k2:
				if _k3:
					nks = (_k3, (_k2, (_k1, None)))
					pending += 3
				else:
					nks = (_k2, (_k1, None))
					pending += 2
				kids[nd0] = ks
				kids.append(nks)
				ks = nks
			else:
				kids[nd0] = ks
				kids.append(None)
				ks = None
				_cur_di = _k1
				_cur_nc = _nc1
		elif pending:
			_rd, c, stk = stk
			move(_rd)
			nd -= 1
			if ret_state:
				ac = adj[c]
	if ret_state:
		for _sc in si:
			if dp[_sc] < 0:
				dp.pop(_sc)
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
	if not el:
		return False
	_c0 = el[0][0]
	if _c0 not in adj:
		adj[_c0] = []
	has_sc = False
	q = []
	for c, k, nc, b in el:
		ac = adj[c]
		if nc not in adj:
			adj[nc] = [c]
			ac.append(nc)
			if c in dp:
				dp[nc] = dp[c] + 1
				pd[nc] = k
				par[nc] = c
				order.append(nc)
		elif nc not in ac:
			ac.append(nc)
			adj[nc].append(c)
			has_sc = True
			if c in dp:
				if nc not in dp:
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
				if len(ac) > 1:
					q.append(c)
	if q:
		_n0 = dd[0]
		dk = {_n0: 0, 1: 1, -_n0: 2, -1: 3}
		for x in q:
			dx = dp[x] + 1
			for y in adj[x]:
				if y not in dp:
					dp[y] = dx
					pd[y] = dk[y - x]
					par[y] = x
					order.append(y)
					q.append(y)
	return has_sc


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
		for k in (0, 1, 2, 3):
			if can_move(dirs[k]):
				if (u + dd[k]) not in dp:
					ks0.append(k)
		todo = [ks0]
	pend_n = len(todo[0])
	x = u
	added = 0
	_n0 = dd[0]
	dk_p = None
	while pend_n:
		_tk = todo[-1]
		if _tk:
			k = _tk.pop()
			pend_n -= 1
			y = x + dd[k]
			if y in dp:
				continue
			if not move(dirs[k]):
				continue
			if get_entity_type() == E_TR:
				if num_items(I_GOLD) < goal:
					use_item(I_WS, cost)
			if x in adj:
				ax = adj[x]
			else:
				ax = []
				adj[x] = ax
			if y in adj:
				ay = adj[y]
				if y not in ax:
					ax.append(y)
					ay.append(x)
			else:
				ax.append(y)
				ay = [x]
				adj[y] = ay
			dp[y] = dp[x] + 1
			pd[y] = k
			par[y] = x
			order.append(y)
			if own:
				own[y] = True
			if cnt:
				cnt[y] = 1
			added += 1
			if flood:
				if len(ay) > 1:
					if not dk_p:
						dk_p = {_n0: 0, 1: 1, -_n0: 2, -1: 3}
					q = [y]
					for qx in q:
						qdx = dp[qx] + 1
						for qy in adj[qx]:
							if qy not in dp:
								dp[qy] = qdx
								pd[qy] = dk_p[qy - qx]
								par[qy] = qx
								order.append(qy)
								q.append(qy)
			stk.append(k)
			x = y
			_bk = bk[k]
			ks = []
			for k2 in (0, 1, 2, 3):
				if k2 != _bk:
					if can_move(dirs[k2]):
						if (x + dd[k2]) not in dp:
							ks.append(k2)
			if ks:
				todo.append(ks)
				pend_n += len(ks)
			elif pend_n:
				k = stk.pop()
				move(rdirs[k])
				x -= dd[k]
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
		if u in own:
			if y not in dp:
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
	while my_d:
		best_i = -1
		best_dist = 999999
		cx0 = cur % n
		cy0 = cur // n
		for i in range(len(my_d)):
			u, k, y = my_d[i]
			if y not in dp:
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
	if added_any:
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
	has_sc = False
	all_doors = doors[:]
	pend = []
	for _hp in hs_sc:
		pend.append(_hp[0])
	_lt1 = {}
	while pend:
		_chg = False
		for h in pend:
			if has_finished(h):
				_chg = True
				break
		if _chg:
			next_p = []
			for h in pend:
				if has_finished(h):
					res = wait_for(h)
					if res:
						el, drs = res
						if mz_merge_ext(adj, dp, pd, par, order, el, dd):
							has_sc = True
						if drs:
							all_doors += drs
				else:
					next_p.append(h)
			pend = next_p
			if not pend:
				break
			_lt1 = {}
		t = measure()
		if not t:
			for h in pend:
				res = wait_for(h)
				if res:
					el, drs = res
					if mz_merge_ext(adj, dp, pd, par, order, el, dd):
							has_sc = True
					if drs:
						all_doors += drs
			break
		if t in _lt1:
			continue
		_lt1 = {t: 1}
		tx, ty = t
		tc = tx + ty * n
		if tc in dp:
			a = cur
			b = tc
			_df = dp[a] - dp[b]
			up = []
			dn = None
			_dl = 0
			if _df > 0:
				for _ in range(_df):
					k = pd[a]
					up.append(k)
					a -= dd[k]
			elif _df < 0:
				for _ in range(-_df):
					k = pd[b]
					_dk = dd[k]
					dn = (dirs[k], _dk, dn)
					_dl += 1
					b -= _dk
			while a != b:
				k = pd[a]
				up.append(k)
				a -= dd[k]
				k = pd[b]
				_dk = dd[k]
				dn = (dirs[k], _dk, dn)
				_dl += 1
				b -= _dk
			abt = False
			_rem_st = len(up) + _dl
			for k in up:
				if measure() not in _lt1:
					abt = True
					break
				if _rem_st > 3:
					abt = True
					for _h0 in pend:
						if not has_finished(_h0):
							abt = False
							break
					if abt:
						break
				_rem_st -= 1
				move(rdirs[k])
				cur -= dd[k]
			if not abt:
				while dn:
					if measure() not in _lt1:
						abt = True
						break
					if _rem_st > 3:
						abt = True
						for _h0 in pend:
							if not has_finished(_h0):
								abt = False
								break
						if abt:
							break
					_rem_st -= 1
					_mv, _dk, dn = dn
					move(_mv)
					cur += _dk
			if cur == tc:
				if measure() in _lt1:
					if num_items(I_GOLD) < goal:
						use_item(I_WS, cost)
	bridges = []
	open_d = []
	for _dr in all_doors:
		u, k, y, b = _dr
		if u in adj:
			if y in adj:
				bridges.append(_dr)
			else:
				open_d.append(_dr)
		else:
			open_d.append(_dr)
	if bridges:
		if mz_merge_ext(adj, dp, pd, par, order, bridges, dd):
			has_sc = True
	return (adj, dp, pd, par, order, cur, has_sc, open_d)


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
	adj, dp, pd, par, order, cur, has_sc, open_d = st_m
	MZ_N = n
	DD = [n, 1, -n, -1]
	nn = n * n
	root = order[0]
	_tlen = len(adj)
	rem_d = None
	if n == 8:
		_tlen = nn
	else:
		rem_d = []
		_sd0 = {}
		for _dr in open_d:
			_u0, _k0, _y0, _b0 = _dr
			if _y0 not in dp:
				if _u0 in dp:
					if _y0 not in _sd0:
						_sd0[_y0] = True
						rem_d.append(_dr)
		_dc = len(rem_d)
		if _dc < 1:
			_dc = 1
		_need_t = nn - 14 * _dc
		if _need_t > 128:
			_need_t = 128
		if _tlen < _need_t:
			_tlen = _need_t
	if len(order) < _tlen:
		rem_d = None
		MZ_PD = pd
		MZ_DP = dp
		while len(order) < _tlen:
			best_u = -1
			best_k = -1
			best_d = 999999
			cx0 = cur % n
			cy0 = cur // n
			for u, k, y, b in open_d:
				if y not in dp:
					if u in dp:
						_d = abs(u % n - cx0) + abs(u // n - cy0)
						if _d < best_d:
							best_d = _d
							best_u = u
							best_k = k
			if best_u < 0:
				break
			cur, _a = mz_dfs_pocket(cur, best_u, best_k, adj, dp, pd, par, order, None, None, cost, goal, True)
		if len(order) < _tlen:
			tried = {}
			repaired = True
			while repaired:
				if len(order) >= _tlen:
					break
				repaired = False
				for u in order:
					if u in tried:
						continue
					ux = u % n
					uy = u // n
					if (uy < n - 1 and (u + n) not in dp) or (ux < n - 1 and (u + 1) not in dp) or (uy > 0 and (u - n) not in dp) or (ux > 0 and (u - 1) not in dp):
						tried[u] = True
						cur, _a = mz_dfs_pocket(cur, u, -1, adj, dp, pd, par, order, None, None, cost, goal, True)
						if _a > 0:
											repaired = True
						if len(order) >= _tlen:
							break
	if rem_d == None:
		rem_d = []
		seen_d = {}
		for _dr in open_d:
			u, k, y, b = _dr
			if y not in dp:
				if u in dp:
					if y not in seen_d:
						seen_d[y] = True
						rem_d.append(_dr)
	cnt = {}
	for x in order:
		cnt[x] = 1
	for x in order[:0:-1]:
		cnt[par[x]] += cnt[x]
	MZ_DOORS = rem_d
	MZ_ADJ = adj
	MZ_OWN = dp
	MZ_SC = has_sc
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
	_own_ok = True
	while q > 1:
		f = max_drones() - num_drones() + 1
		if q > f:
			q = f
			if q <= 1:
				break
		cn = MZ_CNT
		tot = len(ord_l)
		if tot < 2:
			break
		j0 = q // 2
		targ = j0 * tot // q
		best = ord_l[1]
		bi = 1
		bc = cn[best]
		bv = abs(bc - targ)
		if bv:
			lo = targ - bv
			hi = targ + bv
			for _oi in range(2, tot):
				x = ord_l[_oi]
				cx = cn[x]
				if lo < cx < hi:
					best = x
					bi = _oi
					bc = cx
					bv = abs(cx - targ)
					if not bv:
						break
					lo = targ - bv
					hi = targ + bv
		bj = j0
		if q > 2:
			if bv * 10 > tot:
				q2 = 2 * q
				t2 = 2 * tot
				qm = q - 1
				bv2 = abs(q * bc - j0 * tot) * 32 + abs(2 * j0 - q) + 1
				c_min = (tot - bv2 // 32) // q
				for _oi in range(1, tot):
					x = ord_l[_oi]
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
							bi = _oi
							bc = c
							bj = jc
							c_min = (tot - bv2 // 32) // q
		ts = bc
		rest_ord = ord_l[:bi]
		if ts == 1:
			sub = {best: True}
			sub_ord = [best]
			rest_ord += ord_l[bi + 1:]
		elif bi + ts == tot:
			sub_ord = ord_l[bi:]
			sub = {}
			for x in sub_ord:
				sub[x] = True
		else:
			sub = {best: True}
			sub_ord = [best]
			_rem_s = ts - 1
			for _oi in range(bi + 1, tot):
				x = ord_l[_oi]
				if par[x] in sub:
					sub[x] = True
					sub_ord.append(x)
					_rem_s -= 1
					if not _rem_s:
						rest_ord += ord_l[_oi + 1:]
						break
				else:
					rest_ord.append(x)
		y = par[best]
		while y != root:
			cn[y] -= ts
			y = par[y]
		cn[root] -= ts
		side = True
		if q == 2:
			ts2 = measure()
			if ts2:
				_t2x, _t2y = ts2
				if (_t2x + _t2y * n) in sub:
					side = False
		elif MZ_CUR in sub:
			side = False
		if side:
			if bj == 1:
				MZ_OWN = sub
			else:
				MZ_OWN = None
			MZ_ORD = sub_ord
			MZ_ROOT = best
			j_kid = bj
		else:
			if q - bj == 1:
				rest = {}
				for _rx in rest_ord:
					rest[_rx] = True
				MZ_OWN = rest
			else:
				MZ_OWN = None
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
		if not h:
			MZ_KID = w
			MZ_ORD = ord_l
			_own_ok = False
			break
		MZ_KID = h
		if side:
			ord_l = rest_ord
			MZ_ORD = rest_ord
			q -= bj
			_own_ok = False
		else:
			MZ_OWN = sub
			ord_l = sub_ord
			MZ_ORD = sub_ord
			MZ_ROOT = best
			root = best
			q = bj
			_own_ok = True
	if not _own_ok:
		_fo = {}
		for _fx in ord_l:
			_fo[_fx] = True
		MZ_OWN = _fo
	mz_park()


def mz_serve_r(goal, per, cost, g0, park):
	global MZ_MD
	global MZ_RACE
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
		r = mz_serve3(goal, per, cost, g0, park)
	return (r, goal)

def mz_kidq_m(goal, per, cost, g0, park, q, w, keep_md):
	global MZ_MD
	if not keep_md:
		MZ_MD = 0
	if q > 1:
		mz_splitq_m(goal, per, cost, g0, park, q, keep_md)
	else:
		mz_park()
	r = mz_serve_r(goal, per, cost, g0, park)[0]
	if MZ_KID:
		wait_for(MZ_KID)
	if w:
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
		mz_hclr()
		return 0
	mz_finalize_merged(st_m, n, cost, goal)
	keep_md = MZ_BUY > 0
	if keep_md:
		MZ_MD = max_drones()
	else:
		MZ_MD = 0
	mz_splitq_m(goal, per, cost, g0, park, d, keep_md)
	r, goal = mz_serve_r(goal, per, cost, g0, park)
	if MZ_KID:
		wait_for(MZ_KID)
		MZ_KID = None
	mz_hclr()
	MZ_FULL = False
	MZ_LOST = 3.0
	if r:
		if num_items(I_GOLD) < goal:
			if get_time() < stop:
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
			if not j:
				if num_items(Items.Power) > 0:
					act = act * 0.927
			i = idx[j]
			h = spawn_drone(mz_life, i, goal, stop, st, 0, park)
			if h:
				hs.append(h)
			ready = max(ready, t + act * (j + 1.5 + dist[i]))
		ready = max(ready, get_time() + act * (dist[0] + 2))
		mz_life(0, goal, stop, st, ready, park)
		for h in hs:
			wait_for(h)
		mz_hclr()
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
		if h:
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
M6_LIN_STEP = 32

ROOM = 1
SN = 0
SS = 0
K2 = 86
IDX = []
PX = []
PY = []
NB = []
EDGES = []
occ = []
hist = []
NB2 = []
COR = []
MT = []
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
	n = MZ_N
	global DD
	dd = [n, 1, -n, -1]
	DD = dd
	dirs = DIRS
	rdirs = RDIRS
	me = MZ_ME
	c = get_pos_x() + get_pos_y() * n
	root = c
	if len(si) == 1:
		if max_drones() == 1:
			nn = n * n
			nn_n = nn - n
			n1 = n - 1
			ac = []
			pr = []
			_pnd = (None, North, North, c, c, pr, pr, 0, ac)
			pd = {c: _pnd}
			d0 = (n, North, South, (1, 1, 0, 1))
			d1 = (1, East, West, (1, 1, 1, 0))
			d2 = (-n, South, North, (0, 1, 1, 1))
			d3 = (-1, West, East, (1, 0, 1, 1))
			_t0 = measure()
			_tc0 = -1
			_tx0 = -1
			_ty0 = -1
			_used = False
			if _t0:
				_tx0, _ty0 = _t0
				_tc0 = _tx0 + _ty0 * n
				if c == _tc0:
					use_item(I_WS, MZ_COST)
					_used = True
					_t0 = measure()
					if _t0:
						_tx0, _ty0 = _t0
						_tc0 = _tx0 + _ty0 * n
					else:
						_tc0 = -1
			ks = None
			ks2 = None
			_cx = c % n
			_cy = c // n
			if c < nn_n:
				if can_move(North):
					if _cy < _ty0:
						ks2 = (d0, ks2)
					else:
						ks = (d0, ks)
				else:
					pr.append(North)
			if _cx < n1:
				if can_move(East):
					if _cx < _tx0:
						ks2 = (d1, ks2)
					else:
						ks = (d1, ks)
				else:
					pr.append(East)
			if _cy:
				if can_move(South):
					if _cy > _ty0:
						ks2 = (d2, ks2)
					else:
						ks = (d2, ks)
				else:
					pr.append(South)
			if _cx:
				if can_move(West):
					if _cx > _tx0:
						ks2 = (d3, ks2)
					else:
						ks = (d3, ks)
				else:
					pr.append(West)
			rem = nn - 1
			nd = 0
			_stk = None
			while True:
				if ks2:
					_di, ks2 = ks2
				elif ks:
					_di, ks = ks
				else:
					ks2, ks, c, _rd, ac, pr, _pnd, _stk = _stk
					move(_rd)
					nd -= 1
					continue
				dk, _fd, _rd, _bm = _di
				nc = c + dk
				if _used:
					if nc in pd:
						continue
				move(_fd)
				if nc == _tc0:
					use_item(I_WS, MZ_COST)
					_used = True
					_t0 = measure()
					if _t0:
						_tx0, _ty0 = _t0
						_tc0 = _tx0 + _ty0 * n
					else:
						_tc0 = -1
						_tx0 = -1
				nd += 1
				npr = []
				_oac = ac
				_oc = c
				_opr = pr
				_opnd = _pnd
				ac = [(_fd, _rd, c, npr, pr, _oac)]
				_oac.append((_rd, _fd, nc, pr, npr, ac))
				_pnd = (_opnd, _rd, _fd, c, nc, pr, npr, nd, ac)
				pd[nc] = _pnd
				c = nc
				pr = npr
				rem -= 1
				if not rem:
					break
				nks = None
				nks2 = None
				_cx = c % n
				_cy = c // n
				_bn, _be, _bs, _bw = _bm
				if _bn:
					if c < nn_n:
						if can_move(North):
							if _used and c + n in pd:
								pr.append(North)
							elif _cy < _ty0:
								nks2 = (d0, nks2)
							else:
								nks = (d0, nks)
						else:
							pr.append(North)
				if _be:
					if _cx < n1:
						if can_move(East):
							if _used and c + 1 in pd:
								pr.append(East)
							elif _cx < _tx0:
								nks2 = (d1, nks2)
							else:
								nks = (d1, nks)
						else:
							pr.append(East)
				if _bs:
					if _cy:
						if can_move(South):
							if _used and c - n in pd:
								pr.append(South)
							elif _cy > _ty0:
								nks2 = (d2, nks2)
							else:
								nks = (d2, nks)
						else:
							pr.append(South)
				if _bw:
					if _cx:
						if can_move(West):
							if _used and c - 1 in pd:
								pr.append(West)
							elif _cx > _tx0:
								nks2 = (d3, nks2)
							else:
								nks = (d3, nks)
						else:
							pr.append(West)
				if nks2:
					_stk = (ks2, ks, _oc, _rd, _oac, _opr, _opnd, _stk)
					ks2 = nks2
					ks = nks
				elif nks:
					_stk = (ks2, ks, _oc, _rd, _oac, _opr, _opnd, _stk)
					ks2 = None
					ks = nks
				else:
					move(_rd)
					c = _oc
					ac = _oac
					pr = _opr
					_pnd = _opnd
					nd -= 1
			MZ_PD = pd
			MZ_CUR = c
			MZ_ROOT = root
			MZ_PARK = root
			return
	_rx0 = c % n
	_rlo = c - _rx0
	_rhi = _rlo + n
	pd = {c: -1}
	dp = {}
	for _sc in si:
		dp[_sc] = -1
	dp[c] = 0
	par = {c: c}
	ac = []
	adj = {c: ac}
	order = [c]
	found = []
	stk = None
	kids = []
	d0 = (0, n, North, South, 2)
	d1 = (1, 1, East, West, 3)
	d2 = (2, -n, South, North, 0)
	d3 = (3, -1, West, East, 1)
	_od = ((d1, d2, d3), (d0, d2, d3), (d0, d1, d3), (d0, d1, d2))
	ks = None
	pending = 0
	for _dt in (d0, d1, d2, d3):
		k, dk, _fd, _rd, _b = _dt
		if can_move(_fd):
			nc = c + dk
			if nc in si:
				pd[nc] = k
				dp[nc] = 1
				par[nc] = c
				ac.append(nc)
				adj[nc] = [c]
				found.append(nc)
			else:
				ks = (_dt, ks)
				pending += 1
	kids.append(ks)
	nd = 0
	fk = 0
	if len(si) == 16:
		fk = MZ_FK
	_sk1 = {}
	_tc = -1
	_cur_di = None
	_cur_nc = 0
	while True:
		if _cur_di:
			k, dk, _fd, _rd, b = _cur_di
			nc = _cur_nc
			_cur_di = None
		else:
			if not pending:
				break
			if ks:
				_di, ks = ks
				pending -= 1
				k, dk, _fd, _rd, b = _di
				nc = c + dk
				if nc in dp:
					continue
			else:
				kids.pop()
				ks = kids[-1]
				_rd, c, ac, stk = stk
				move(_rd)
				nd -= 1
				continue
		if fk:
			tm = measure()
			if tm not in _sk1:
				_sk1 = {tm: 1}
				if tm:
					_tmx, _tmy = tm
					tc = _tmx + _tmy * n
					_tc = tc
					if tc in par:
						x = c
						y = tc
						dxx = dp[x]
						dyy = dp[y]
						up = []
						down = []
						_df = dxx - dyy
						if _df > 0:
							for _ in range(_df):
								up.append(pd[x])
								x = par[x]
						elif _df < 0:
							for _ in range(-_df):
								down.append(pd[y])
								y = par[y]
						_rem_f = fk - len(up) - len(down)
						if x != y and _rem_f >= 2:
							for _ in range(_rem_f // 2):
								up.append(pd[x])
								x = par[x]
								down.append(pd[y])
								y = par[y]
								if x == y:
									break
						if x == y and len(up) + len(down) <= fk:
							for _fk in up:
								move(rdirs[_fk])
							for _fk in down[::-1]:
								move(dirs[_fk])
							if get_entity_type() == E_TR:
								if num_items(I_GOLD) < MZ_GOAL:
									use_item(I_WS, MZ_COST)
							for _fk in down:
								move(rdirs[_fk])
							for _fk in up[::-1]:
								move(dirs[_fk])
				else:
					_tc = -1
		move(_fd)
		if nc == _tc:
			if get_entity_type() == E_TR:
				if num_items(I_GOLD) < MZ_GOAL:
					use_item(I_WS, MZ_COST)
		stk = (_rd, c, ac, stk)
		nd0 = nd
		nd += 1
		ac.append(nc)
		ac = [c]
		adj[nc] = ac
		par[nc] = c
		c = nc
		pd[c] = k
		dp[c] = nd
		order.append(c)
		_k1 = None
		_k2 = None
		_k3 = None
		for _dt in _od[b]:
			_k0, _dk0, _f0, _r0, _b0 = _dt
			if can_move(_f0):
				_nc0 = c + _dk0
				if _nc0 not in dp:
					if _k1:
						if _k2:
							_k3 = _dt
						else:
							_k2 = _dt
					else:
						_k1 = _dt
						_nc1 = _nc0
				elif dp[_nc0] < 0:
					pd[_nc0] = _k0
					dp[_nc0] = nd + 1
					par[_nc0] = c
					ac.append(_nc0)
					adj[_nc0] = [c]
					found.append(_nc0)
					if si[_nc0] < me:
						_ls = nd // 2
					else:
						_ls = (nd + 1) // 2
					kids[nd0] = ks
					L = nd0
					while L > _ls:
						_kl = kids[L]
						if _kl:
							while _kl:
								_x0, _kl = _kl
								pending -= 1
							kids[L] = None
						L -= 1
					ks = kids[nd0]
					if nd > _ls:
						_k1 = None
						_k2 = None
						break
		if _k1:
			if _k2:
				_cx = c % n
				nks = None
				nks2 = None
				if _k3:
					_cl = (_k1, _k2, _k3)
					pending += 3
				else:
					_cl = (_k1, _k2)
					pending += 2
				for _dt in _cl:
					_k0, _dk0, _f0, _r0, _b0 = _dt
					if _k0 < 2:
						if (_k0 == 0 and c < _rlo) or (_k0 == 1 and _cx < _rx0):
							nks2 = (_dt, nks2)
						else:
							nks = (_dt, nks)
					elif (_k0 == 2 and c >= _rhi) or (_k0 == 3 and _cx > _rx0):
						nks2 = (_dt, nks2)
					else:
						nks = (_dt, nks)
				if nks2:
					if not nks:
						nks = nks2
					else:
						_x0, _r1 = nks2
						if _r1:
							_x1, _r2 = _r1
							nks = (_x0, (_x1, nks))
						else:
							nks = (_x0, nks)
				kids[nd0] = ks
				kids.append(nks)
				ks = nks
			else:
				kids[nd0] = ks
				kids.append(None)
				ks = None
				_cur_di = _k1
				_cur_nc = _nc1
		elif pending:
			_rd, c, ac, stk = stk
			move(_rd)
			nd -= 1
	for _sc in si:
		if dp[_sc] < 0:
			dp.pop(_sc)
	cut = {}
	for f in found:
		cut[f] = True
		j = si[f]
		h = dp[f]
		if j < me:
			_hl = (h - 1) // 2
		else:
			_hl = h // 2
		x = par[f]
		_cn = h - 1 - _hl
		if _cn > 0:
			for _ in range(_cn):
				cut[x] = True
				x = par[x]
	cut[root] = True
	own = {root: True}
	cnt = {root: 1}
	_ro = None
	for x in order:
		_px = par[x]
		if _px in own:
			if x not in cut:
				own[x] = True
				cnt[x] = 1
				_ro = (x, _px, _ro)
	half = len(own) // 2
	park = root
	while _ro:
		x, _px, _ro = _ro
		_cx = cnt[x]
		if _cx > half:
			park = x
			break
		cnt[_px] += _cx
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








U_TAB = None
U_TAB_D = None
BGT = None


def cyc_rep(arr):
	a = arr + arr
	a += a
	a += a
	a += a
	a += a
	return a

def cyc_chunk(lo, hi):
	S = SS
	nb = NB2
	cor = COR
	drs = DIRS
	kmap = ((3, 0, 1), (0, 1, 2), (1, 2, 3), (2, 3, 0))
	ed = []
	nx = []
	d1 = []
	w1 = []
	d2 = []
	w2 = []
	for i in range(lo, hi):
		row = nb[i]
		items = []
		for k in range(4):
			c = row[k]
			if c < 256:
				d = c - i
				if d < 0:
					d += S
				pos = len(items)
				items.append((d, drs[k], c, k))
				while pos > 0 and items[pos][0] > items[pos - 1][0]:
					p1 = pos - 1
					items[pos], items[p1] = items[p1], items[pos]
					pos = p1
				if d == 1:
					nx.append(drs[k])
		e_l = []
		b1 = 1000000
		b1w = 0
		b2 = 1000000
		b2w = 0
		for dv, tw, tc, kk in items:
			m1, m2, m3 = kmap[kk]
			nb_c = nb[tc]
			cor_c = cor[tc]
			e_l.append((dv, tc, tw, nb_c[m1], nb_c[m2], nb_c[m3], cor_c[m1], cor_c[m2]))
			if dv != 1 and dv != S - 1:
				if b1 == 1000000:
					b1 = dv
					b1w = tw
				b2 = dv
				b2w = tw
		ed.append(e_l)
		if b1 == b2:
			b1 = 256
		d1.append(b1)
		w1.append(b1w)
		d2.append(b2)
		w2.append(b2w)
	return [nx, d1, w1, d2, w2, ed]


def cyc_tables(a, b):
	if a >= 5:
		dg = a - 5
		h1 = spawn_drone(dino_mk_tbl, 1, dg)
		hp = None
		if not dg:
			hp = spawn_drone(dino_mk_pxy)
		t0 = dino_mk_tbl(0, dg)
		if h1 != None:
			t0 += wait_for(h1)
		else:
			t0 += dino_mk_tbl(1, dg)
		if not dg:
			if hp != None:
				return (t0, wait_for(hp))
			return (t0, dino_mk_pxy())
		return t0
	if a >= 3:
		lo_lp, n_lp, base_r = b
		hi_lp = lo_lp + n_lp
		base_u = lo_lp * 256
		_n = [None]
		for _ in range(8):
			_n += _n
		out = _n + _n
		for _ in range(n_lp):
			out += _n
		out.append(None)
		nm = NOM
		d_off = 2 * (a - 3)
		nxt_e = None
		for lp in range(hi_lp, lo_lp - 1, -1):
			b0 = lp * 256
			b2 = b0 + d_off
			off = b0 - base_u
			for ii, d_nx, u1, sd2, swm, d_sw2, st2, sd1, d_sw1, st1, kg2, ksw2, i2, i3 in base_r:
				nxt_e = (nm, d_nx, u1 + b0, sd2 + b2, swm + b2, d_sw2, st2 + b0, sd1 + b2, d_sw1, st1 + b0, kg2 + b0, ksw2 + b0, nxt_e, out[off + i2], out[off + i3])
				out[off + ii] = nxt_e
		return out[:n_lp * 256]
	if a == 2:
		nbd = ([], [], [], [])
		nv = []
		anv = nv.append
		a0, a1, a2, a3 = nbd[0].append, nbd[1].append, nbd[2].append, nbd[3].append
		for e0, e1, e2, e3 in NB2:
			a0(e0)
			a1(e1)
			a2(e2)
			a3(e3)
			_r = []
			if e0 < 256:
				_r.append(e0)
			if e1 < 256:
				_r.append(e1)
			if e2 < 256:
				_r.append(e2)
			if e3 < 256:
				_r.append(e3)
			anv(_r)
		pxy = []
		apxy = pxy.append
		px = PX
		py = PY
		for _i in range(256):
			apxy((px[_i], py[_i]))
		return (nv, nbd, pxy)
	S = SS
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
	for _ in range(8):
		g += g
	m = 1000000
	for q in range(2 * S - 1, -1, -1):
		i = q % S
		m += 1
		if d2[i] < m:
			m = d2[i]
		g[i] = m
	s8 = [256]
	for _ in range(3):
		s8 += s8
	sw = s8 + []
	for r in range(7):
		b0 = 231 - 32 * r
		sw += (b0, b0 - 1, b0 - 2, b0 - 3, b0 - 4, b0 - 5, b0 - 6, 241, b0 - 8, 247, 246, 245, 244, 243, 242, 256)
	sw += s8
	swm = sw + sw
	base_r = []
	br_a = base_r.append
	for _i in range(255, -1, -1):
		st2 = _i + d2[_i]
		i2 = st2
		if i2 >= 512:
			i2 = 512
		st1 = _i + d1[_i]
		i3 = st1
		if i3 >= 512:
			i3 = 512
		swi = _i + swm[_i]
		br_a((_i, nx[_i], _i + 1, st2 - 256, swi - 256, w2[_i], st2, st1 - 256, w1[_i], st1, _i + g[_i], swi, i2, i3))
	_z0 = [None]
	for _ in range(8):
		_z0 += _z0
	_ut = [_z0, _z0 + []]
	_hs = []
	for _k in (3, 4):
		for a0, nl in ((1, 4), (5, 4), (9, 3)):
			if _k == 3 and a0 == 1:
				continue
			_hs.append((_k, a0, nl, spawn_drone(cyc_tables, _k, (a0, nl, base_r))))
	_ut[0] += cyc_tables(3, (1, 4, base_r))
	nx_m = cyc_rep([nx[255]] + nx[:255])
	nx_m.append(nx[255])
	for _k, a0, nl, h in _hs:
		if h:
			_ut[_k - 3] += wait_for(h)
		else:
			_ut[_k - 3] += cyc_tables(_k, (a0, nl, base_r))
	u_tab, u_tab_d = _ut
	_o = [-1]
	_s = [-258]
	_b = [-5]
	for _ in range(8):
		_o += _o
		_s += _s
		_b += _b
	_o2 = _o + [1000000000]
	_o.append(1000000000)
	_s.append(1000000000)
	_b.append(-5)
	return [u_tab, nx_m, None, None, ed, u_tab_d, [[_o, _o2], [_s, _b]]]


def get_tables():
	global BGT
	global U_TAB
	if BGT != None:
		r = wait_for(BGT)
		BGT = None
		global NXM_E
		global EDGES
		global U_TAB_D
		U_TAB = r[0]
		U_TAB_D = r[5]
		NXM_E = r[1]
		EDGES = r[4]
		global MOD256
		MOD256 = r[6]
		global H_NB
		if H_NB != None:
			global NB_D
			global NB
			global PXY
			NB, NB_D, PXY = wait_for(H_NB)
			H_NB = None
		if M6_RBY == None and M6_BLK_BG == None:
			global M6_BLK_BG
			M6_BLK_BG = spawn_drone(m6_blk_setup)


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
	ap = bt.append
	b = 16
	while b < nn:
		ap(arr[b:])
		b += 16
	ap(NOM)
	return bt

def m6_mk_pf(specs):
	p_s = '!#$%&()*+,-./0123456789:<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]^_`abcdefghijklmnopqrstuvwxyz{|}~¡¢£¤¥¦§¨©ª«¬®¯°±²³´µ¶·¸¹º»¼½¾¿ÀÁÂÃÄÅÆÇ'
	v_s = 'ÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóô'
	f_s = 'õö÷øùúûüýþÿĀāĂăĄąĆćĈĉĊċČčĎďĐđĒēĔĕĖėĘęĚěĜĝĞğĠġ'
	c_s = 'ĢģĤĥĦħĨĩĪīĬĭĮįİıĲĳĴĵĶķĸĹĺĻļĽľĿŀŁłŃńŅņŇňŉŊŋŌōŎ'
	m = {';': -100}
	for i in range(128):
		m[p_s[i]] = i
	for i in range(45):
		m[v_s[i]] = -1 - i
		m[f_s[i]] = -101 - i
		m[c_s[i]] = -201 - i
	fill = {}
	res = []
	for kind, idx, rlen, s in specs:
		out = []
		o_ap = out.append
		row = None
		v = 0
		for ch in s:
			x = m[ch]
			if x >= 0:
				row[x] = v
			elif x >= -45:
				v = -2 - x
			elif x == -100:
				o_ap(row)
			elif x >= -145:
				mv = -102 - x
				if not (mv in fill):
					f = [mv, mv, mv, mv, mv, mv, mv, mv]
					for _ in range(4):
						f += f
					fill[mv] = f
				row = fill[mv][:rlen]
			else:
				row = out[-201 - x][:rlen]
		o_ap(row)
		res.append((kind, idx, out))
	return res

def m6_mk_exact_sf(arr):
	nn = len(arr)
	bt = [arr]
	ap = bt.append
	for b in range(1, nn):
		ap(arr[b:])
	ap(NOM)
	return bt

def m6_mk_exact_pf(arr):
	nn = len(arr)
	pf = [NOM]
	ap = pf.append
	for b in range(1, nn):
		ap(arr[:b])
	ap(arr)
	return pf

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
	dmr = []
	dmc = []
	for k in (4, 8, 12):
		dmr.append({'E':(k,West,East),'W':(-k,East,West),'N':(1,North,South),'S':(-1,South,North)})
		dmc.append({'E':(k,East,West),'W':(-k,West,East),'N':(1,North,South),'S':(-1,South,North)})
	z16 = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
	z32 = z16 + z16
	z64 = z32 + z32
	z96 = z64 + z32
	z128 = z64 + z64
	zr = (z32, z64, z96)
	zc = (z64, z128, z128)
	ci_c = (28, 56, 60)
	out = []
	oap = out.append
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
				pfl = []
				pfr = []
				for _b in range(0, len(dl), 8):
					pfl.append(dl[_b:_b + 8])
					pfr.append(dr[_b:_b + 8])
				sk = -j
			oap((0, j, m, (dl, sfl, pfl, rp, North, s32, sl, sk, m), (dl, sfl, pfl, rp, East, s32, sl, sk, m), (dr, sfr, pfr, rp, South, s32, sl, sk, m), (dr, sfr, pfr, rp, West, s32, sl, sk, m), rp))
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
			c1 = []
			c2 = []
			for _b in range(0, len(d1), 8):
				c1.append(d1[_b:_b + 8])
				c2.append(d2[_b:_b + 8])
			oap((1, ct, m, (d1, m6_path_to_dirs(d1), c1, rp, South, s32, sl, ck1, m), (d2, m6_path_to_dirs(d2), c2, rp, North, s32, sl, ck2, m), rp))
		else:
			oap((2, m6_mk_pf(tk[1])))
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
	M6_MOD8 = (0,1,2,3,4,5,6,7,0,1,2,3,4,5,6,7)
	M6_PAIR2 = ((0,-1,-1,-1,-1,-1,13,11),(1,0,-1,-1,-1,-1,-1,15),(2,1,0,-1,-1,-1,-1,-1),(-1,2,1,0,-1,-1,-1,-1),(-1,-1,12,10,0,-1,-1,-1),(-1,-1,-1,14,1,0,-1,-1),(-1,-1,-1,-1,2,1,0,-1),(-1,-1,-1,-1,-1,2,1,0))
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
	z64 = [0]
	for _ in range(6):
		z64 += z64
	r_ln, r_le, r_rs, r_rw, rpos = [], [], [], [], []
	for j in range(3):
		lj = len(m6_rstr[j])
		for _a in (r_ln, r_le, r_rs, r_rw, rpos):
			_a.append(z64[:lj])
	cby = []
	cpos = []
	for ct in range(3):
		lc = len(m6_cstr[ct])
		cby.append(z64[:lc])
		cby.append(z64[:lc])
		cpos.append(z64[:lc])
	M6_DVS = [0, 0, 0]
	M6_DVC = [0, 0, 0]
	M6_TBS = [0, 0, 0]
	M6_TBC = [0, 0, 0]
	M6_BEST_M = [0, 0, 0]
	M6_CBEST = [0, 0, 0]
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
				_mt = (M6_TBS, M6_TBC, M6_DVS, M6_DVC)
				for k2, i2, v2 in e[1]:
					if k2 < 4:
						_mt[k2][i2] = v2
					elif k2 == 4:
						M6_BEST_M[i2] = v2[0]
					else:
						M6_CBEST[i2] = v2[0]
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
	rp0_l = rpos[0]
	tb0_pr = []
	for row_t in M6_TBS[0]:
		_tr = []
		for _la in range(len(row_t)):
			_m2 = row_t[_la]
			_tr.append((_m2, rp0_l[_m2][_la]))
		tb0_pr.append(_tr)
	dv0_m = []
	for row_d in M6_DVS[0]:
		_dr = []
		for _bid in row_d:
			if _bid >= 0:
				_dr.append(tb0_pr[_bid])
			else:
				_dr.append(None)
		dv0_m.append(_dr)
	M6_DVS[0] = dv0_m
	g8t = []
	m8s = []
	m8s_rst = []
	for _sg in range(8):
		_row = []
		_r2 = []
		for _sp in range(8):
			_bs = []
			for _of in range(_sp):
				_bs.append((_sg + _of) % 8)
			_row.append(_bs)
			_r2.append(_bs[1:])
		_r2 += (None, None, None)
		_rst = [None]
		for _sl in (1, 2, 3):
			_rs = []
			for _sp in range(8):
				_rs.append(_row[_sp][_sl:])
			_rst.append(_rs)
		m8s.append(_row)
		g8t.append(_r2)
		m8s_rst.append(_rst)
	c_nxt_bl = [None]
	for _sl in (1, 2, 3):
		_rbl = []
		for _sg in range(8):
			_rbl.append(((_sg + _sl) % 8, m8s[_sg][_sl]))
		c_nxt_bl.append(_rbl)
	for _p in (0, 1, 2):
		_dvp = M6_DVS[_p]
		_nbp = c_nxt_bl[_p + 1]
		for _arr in (r_ln[_p], r_le[_p], r_rs[_p], r_rw[_p]):
			for _m in range(len(_arr)):
				_arr[_m] = _arr[_m] + (_dvp[_m], _nbp)
	for _ct in (0, 1, 2):
		_dvc = M6_DVC[_ct]
		_nbc = c_nxt_bl[2]
		if _ct > 0:
			_nbc = c_nxt_bl[3]
		for _arr in (cby[2 * _ct], cby[2 * _ct + 1]):
			for _m in range(len(_arr)):
				_arr[_m] = _arr[_m] + (_dvc[_m], _nbc)
	r0 = []
	r1 = []
	r2 = []
	base_t = []
	for q in rby:
		r0.append(q[0])
		r1.append(q[1])
		r2.append(q[2])
		base_t.append(q[0][0])
	bm0_l = M6_BEST_M[0]
	bm1_l = M6_BEST_M[1]
	bm2_l = M6_BEST_M[2]
	rp0_l = rpos[0]
	rp1_l = rpos[1]
	rp2_l = rpos[2]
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
			p_row = M6_PAIR2[ab]
			pt = []
			pt_a = pt.append
			for _sg in range(8):
				_pv = p_row[_sg]
				if _pv < 0:
					pt_a(None)
				elif _pv == 0:
					_dt = r0[_sg][bm]
					_ia = rp0_l[bm][l0]
					pt_a((0, _dt, _ia, _dt[2][_ia], NOM))
				elif _pv == 1:
					_b1 = bm1_l[la1]
					_dt = rby[_sg][1][_b1]
					_ia = rp1_l[_b1][la1]
					pt_a((1, _dt, _ia, _dt[0][:_ia], g8t[_sg][2]))
				elif _pv == 2:
					_b2 = bm2_l[la2]
					_dt = rby[_sg][2][_b2]
					_ia = rp2_l[_b2][la2]
					pt_a((2, _dt, _ia, _dt[0][:_ia], g8t[_sg][3]))
				else:
					_ck = _pv - 9
					_ct = (_ck - 1) // 2
					_cla = c4
					if _ck > 2:
						_cla = c8
					_bc = M6_CBEST[_ct][_cla]
					if _bc >= 0:
						_cln = 2
						if _ck > 2:
							_cln = 3
						_dt = cby[_ck - 1][_bc]
						_ia = cpos[_ct][_bc][_cla]
						pt_a((_pv, _dt, _ia, _dt[0][:_ia], g8t[_sg][_cln]))
					else:
						pt_a((-1, None, 0, NOM, NOM))
			ab4 = 4 * ab + cy
			rc_a((ab, l0, c4, c8, cx8_0 + ab4, cx12_0 + ab4, pt))
		cellt.append(r_c)
	btei = [(0, 0, 0)]
	bhi = [(0, 0)]
	blo = [(0, 0)]
	for _q in range(1, 96):
		g_q = (_q - 1) // 16
		e16 = (g_q + 1) * 16
		m8 = e16 - 8
		if _q <= m8:
			btei.append((m8, 2 * g_q + 1, g_q))
		else:
			btei.append((e16, 0, g_q))
		g_h = (_q + 7) // 8
		bhi.append((g_h * 8, g_h))
		g_l = _q // 8
		blo.append((g_l * 8, g_l))
	return [[r1, r2], rpos, [None] + cby, cpos, m6s, r0, base_t, (btei, bhi, blo), g8t, m8s_rst, cellt, M6_BEST_M, M6_DVS, M6_TBS, M6_DVC, M6_TBC, M6_CBEST, M6_MOD8, M6_PAIR2]

def m6_get_4x8():
	global M6_BLK_BG
	global M6_RBY
	global M6_RPOS
	global M6_CBY
	global M6_CPOS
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
	global BGT
	global H_NB
	global NB
	global NB_D
	global MOD256
	DINO_BG[0] = True
	NB = NB2
	NB_D = None
	MOD256 = None
	H_NB = spawn_drone(cyc_tables, 2, 0)
	BGT = spawn_drone(cyc_tables, 0, 0)


DINO_SH = None

def dino_mk_tbl(half, diag):
	p = [None, None, None, None]
	p += p
	p += p
	p.append((256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256))
	_lo = 0
	_hi = 9
	if half:
		_lo = 7
		_hi = 16
	for _c in range(_lo, _hi):
		p[_c] = IDX[_c] + (256,)
	out = []
	ap = out.append
	x0 = (7, 6, 5, 4, 3, 2, 1, 0)
	x1 = (0, 1, 2, 3, 4, 5, 6, 7)
	ys = range(16)
	if half:
		x0 = (15, 14, 13, 12, 11, 10, 9, 8)
		x1 = (8, 9, 10, 11, 12, 13, 14, 15)
		ys = range(15, -1, -1)
	for y in ys:
		xs = x0
		if y % 2:
			xs = x1
		if diag:
			for x in xs:
				ap((p[x + 1][y + 1], p[x + 1][y - 1], p[x - 1][y - 1], p[x - 1][y + 1]))
		else:
			for x in xs:
				ap((p[x][y + 1], p[x + 1][y], p[x][y - 1], p[x - 1][y]))
	return out

def dino_mk_pxy():
	a = [7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7]
	c = [8, 9, 10, 11, 12, 13, 14, 15, 15, 14, 13, 12, 11, 10, 9, 8]
	for _ in range(3):
		a += a
		c += c
	a += c
	PY = []
	for y in range(16):
		PY += (y, y, y, y, y, y, y, y)
	for y in range(15, -1, -1):
		PY += (y, y, y, y, y, y, y, y)
	z = [0, 0, 0, 0, 0, 0, 0, 0]
	o = [-258, -258, -258, -258, -258, -258, -258, -258]
	b = [-5, -5, -5, -5, -5, -5, -5, -5]
	for _ in range(5):
		z += z
		o += o
		b += b
	o.append(1000000000)
	z.append(0)
	b.append(-5)
	return (a, PY, o, NOM, z, b)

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
		h1, h2 = DINO_SH
		DINO_SH = None
		if h1 != None:
			NB2, _px = wait_for(h1)
		else:
			NB2, _px = cyc_tables(5, 0)
		PX, PY, occ, hist, vis2, bad = _px
		if h2 != None:
			COR = wait_for(h2)
		else:
			COR = cyc_tables(6, 0)

def dino_setup():
	global SN
	global SS
	global IDX
	global PX
	global PY
	global occ
	global hist
	global NB2
	global COR
	global ORD
	global vis2
	global bad
	global BGT
	SN = get_world_size()
	SS = SN * SN
	# the tables below for 16x16, written out (the loops cost ~1.4 s of the main drone)
	global DINO_SH
	IDX = ((7,8,23,24,39,40,55,56,71,72,87,88,103,104,119,120),(6,9,22,25,38,41,54,57,70,73,86,89,102,105,118,121),(5,10,21,26,37,42,53,58,69,74,85,90,101,106,117,122),(4,11,20,27,36,43,52,59,68,75,84,91,100,107,116,123),(3,12,19,28,35,44,51,60,67,76,83,92,99,108,115,124),(2,13,18,29,34,45,50,61,66,77,82,93,98,109,114,125),(1,14,17,30,33,46,49,62,65,78,81,94,97,110,113,126),(0,15,16,31,32,47,48,63,64,79,80,95,96,111,112,127),(255,240,239,224,223,208,207,192,191,176,175,160,159,144,143,128),(254,241,238,225,222,209,206,193,190,177,174,161,158,145,142,129),(253,242,237,226,221,210,205,194,189,178,173,162,157,146,141,130),(252,243,236,227,220,211,204,195,188,179,172,163,156,147,140,131),(251,244,235,228,219,212,203,196,187,180,171,164,155,148,139,132),(250,245,234,229,218,213,202,197,186,181,170,165,154,149,138,133),(249,246,233,230,217,214,201,198,185,182,169,166,153,150,137,134),(248,247,232,231,216,215,200,199,184,183,168,167,152,151,136,135))
	DINO_SH = (spawn_drone(cyc_tables, 5, 0), spawn_drone(cyc_tables, 6, 0))
	ORD = ((1,0,2,3),(0,1,3,2),(1,2,0,3),(2,1,3,0),(1,0,2,3),(1,0,2,3),(3,0,2,1),(0,3,1,2),(3,2,0,1),(2,3,1,0),(3,0,2,1),(3,0,2,1),(0,1,3,2),(0,1,3,2),(2,1,3,0),(2,1,3,0),(0,1,2,3),(0,1,2,3))
	DINO_BG[0] = False


NOM = []


def a1(c, s0, low, need):
	return alive_f({c, s0}, [s0], low, need, 1)

def a2(c, s0, s1, low, need):
	return alive_f({c, s0, s1}, [s0, s1], low, need, 2)

def a3(c, s0, s1, s2, low, need):
	return alive_f({c, s0, s1, s2}, [s0, s1, s2], low, need, 3)

def chk(c, low, need):
	o = NB2[c]
	o0, o1, o2, o3 = o
	oc = occ
	if oc[o0] >= low:
		if oc[o1] >= low:
			if oc[o2] >= low:
				if oc[o3] < low:
					return a1(c, o3, low, need)
			elif oc[o3] >= low:
				return a1(c, o2, low, need)
			else:
				q0, q1, q2, q3 = COR[c]
				if oc[q2] < low:
					return NOM
				return sides2(c, o2, o3, low, need)
		elif oc[o2] >= low:
			if oc[o3] >= low:
				return a1(c, o1, low, need)
			return sides2(c, o1, o3, low, need)
		elif oc[o3] >= low:
			q0, q1, q2, q3 = COR[c]
			if oc[q1] < low:
				return NOM
			return sides2(c, o1, o2, low, need)
		else:
			q0, q1, q2, q3 = COR[c]
			if oc[q1] < low:
				if oc[q2] < low:
					return NOM
	elif oc[o1] >= low:
		if oc[o2] >= low:
			if oc[o3] >= low:
				return a1(c, o0, low, need)
			q0, q1, q2, q3 = COR[c]
			if oc[q3] < low:
				return NOM
			return sides2(c, o0, o3, low, need)
		if oc[o3] >= low:
			return sides2(c, o0, o2, low, need)
		q0, q1, q2, q3 = COR[c]
		if oc[q2] < low:
			if oc[q3] < low:
				return NOM
	elif oc[o2] >= low:
		if oc[o3] >= low:
			q0, q1, q2, q3 = COR[c]
			if oc[q0] < low:
				return NOM
			return sides2(c, o0, o1, low, need)
		q0, q1, q2, q3 = COR[c]
		if oc[q3] < low:
			if oc[q0] < low:
				return NOM
	elif oc[o3] >= low:
		q0, q1, q2, q3 = COR[c]
		if oc[q0] < low:
			if oc[q1] < low:
				return NOM
	return sides(c, o, low, need)

def chk_plan(c, low, need):
	o = NB2[c]
	o0, o1, o2, o3 = o
	oc = occ
	if oc[o0] >= low:
		if oc[o1] >= low:
			if oc[o2] >= low:
				if oc[o3] < low:
					return a1(c, o3, low, need)
			elif oc[o3] >= low:
				return a1(c, o2, low, need)
			else:
				q0, q1, q2, q3 = COR[c]
				if oc[q2] < low:
					return a2(c, o2, o3, low, need)
				return sides2(c, o2, o3, low, need)
		elif oc[o2] >= low:
			if oc[o3] >= low:
				return a1(c, o1, low, need)
			return sides2(c, o1, o3, low, need)
		elif oc[o3] >= low:
			q0, q1, q2, q3 = COR[c]
			if oc[q1] < low:
				return a2(c, o1, o2, low, need)
			return sides2(c, o1, o2, low, need)
		else:
			q0, q1, q2, q3 = COR[c]
			if oc[q1] < low:
				if oc[q2] < low:
					return a3(c, o1, o2, o3, low, need)
	elif oc[o1] >= low:
		if oc[o2] >= low:
			if oc[o3] >= low:
				return a1(c, o0, low, need)
			q0, q1, q2, q3 = COR[c]
			if oc[q3] < low:
				return a2(c, o0, o3, low, need)
			return sides2(c, o0, o3, low, need)
		if oc[o3] >= low:
			return sides2(c, o0, o2, low, need)
		q0, q1, q2, q3 = COR[c]
		if oc[q2] < low:
			if oc[q3] < low:
				return a3(c, o0, o2, o3, low, need)
	elif oc[o2] >= low:
		if oc[o3] >= low:
			q0, q1, q2, q3 = COR[c]
			if oc[q0] < low:
				return a2(c, o0, o1, low, need)
			return sides2(c, o0, o1, low, need)
		q0, q1, q2, q3 = COR[c]
		if oc[q3] < low:
			if oc[q0] < low:
				return a3(c, o0, o1, o3, low, need)
	elif oc[o3] >= low:
		q0, q1, q2, q3 = COR[c]
		if oc[q0] < low:
			if oc[q1] < low:
				return a3(c, o0, o1, o2, low, need)
	return sides(c, o, low, need)


DINO_F2 = 0

def alive_f(vis, front, low, need, nf):
	p3m = need < 0
	if p3m:
		need = -need
	nb2 = NB
	oc = occ
	va = vis.add
	rem = need - nf
	lim = low
	while front:
		lim += 1
		ahead = []
		aa = ahead.append
		for x in front:
			for e in nb2[x]:
				if e not in vis:
					o = oc[e]
					if o < low:
						va(e)
						rem -= 1
						if not rem:
							if not p3m:
								return NOM
							if len(front) > 2:
								return NOM
							if need >= 24:
								return NOM
							rem = 24 - need
							need = 24
						aa(e)
					elif o < lim:
						return NOM
		front = ahead
	return None

def alive(c, low, need):
	nb2 = NB
	oc = occ
	vis = {c}
	va = vis.add
	front = []
	fa = front.append
	for e in nb2[c]:
		if oc[e] < low:
			va(e)
			fa(e)
	return alive_f(vis, front, low, need, len(front))

def sides2(c, s0, s1, low, need):
	p3m = need < 0
	if p3m:
		need = -need
	nb2_l = NB
	occ_l = occ
	v0 = {c, s0}
	v1 = {c, s1}
	v0a = v0.add
	v1a = v1.add
	f0 = [s0]
	f1 = [s1]
	c0 = 1
	c1 = 1
	st0 = 0
	st1 = 0
	gone = low - 1
	while True:
		gone += 1
		if not st0:
			ahead = []
			aa = ahead.append
			lim0 = need
			if p3m:
				if len(f0) <= 2:
					lim0 = 24
			r0 = lim0 - c0
			for x in f0:
				for e in nb2_l[x]:
					if e not in v0:
						oc = occ_l[e]
						if oc < low:
							if e not in v1:
								v0a(e)
								r0 -= 1
								if not r0:
									st0 = 1
									if st1:
										if st1 == 1:
											return NOM
										return (s1,)
									break
								aa(e)
							else:
								if st1 == 1:
									return NOM
								if lim0 - r0 + c1 >= need:
									return NOM
								if p3m:
									return a2(c, s0, s1, low, -need)
								return a2(c, s0, s1, low, need)
						elif oc < gone:
							st0 = 1
							if st1:
								if st1 == 1:
									return NOM
								return (s1,)
							break
				if st0:
					break
			if not st0:
				if not ahead:
					st0 = 2
					if st1:
						if st1 == 1:
							return (s0,)
						return None
				else:
					c0 = lim0 - r0
					f0 = ahead
					if p3m:
						if c0 >= need:
							if len(ahead) > 2:
								st0 = 1
								if st1:
									if st1 == 1:
										return NOM
									return (s1,)
		if not st1:
			ahead = []
			aa = ahead.append
			lim1 = need
			if p3m:
				if len(f1) <= 2:
					lim1 = 24
			r1 = lim1 - c1
			for x in f1:
				for e in nb2_l[x]:
					if e not in v1:
						oc = occ_l[e]
						if oc < low:
							if e not in v0:
								v1a(e)
								r1 -= 1
								if not r1:
									st1 = 1
									if st0:
										if st0 == 1:
											return NOM
										return (s0,)
									break
								aa(e)
							else:
								if st0 == 1:
									return NOM
								if c0 + lim1 - r1 >= need:
									return NOM
								if p3m:
									return a2(c, s0, s1, low, -need)
								return a2(c, s0, s1, low, need)
						elif oc < gone:
							st1 = 1
							if st0:
								if st0 == 1:
									return NOM
								return (s0,)
							break
				if st1:
					break
			if not st1:
				if not ahead:
					st1 = 2
					if st0:
						if st0 == 1:
							return (s1,)
						return None
				else:
					c1 = lim1 - r1
					f1 = ahead
					if p3m:
						if c1 >= need:
							if len(ahead) > 2:
								st1 = 1
								if st0:
									if st0 == 1:
										return NOM
									return (s0,)

def sides(c, o, low, need):
	nb2_l = NB
	occ_l = occ
	sc = []
	sa = sc.append
	for e in o:
		if occ_l[e] < low:
			sa(e)
	ns = len(sc)
	if not ns:
		for e in o:
			if occ_l[e] < low + 1:
				return NOM
		return None
	if ns == 2:
		s0, s1 = sc
		return sides2(c, s0, s1, low, need)
	p3m = need < 0
	if p3m:
		need = -need
	global DINO_F2
	DINO_F2 += 4
	f = DINO_F2
	v2_l = vis2
	v2_l[c] = f
	fr = []
	lb = []
	grp = []
	cnt = []
	st = []
	a_fr = fr.append
	a_lb = lb.append
	a_gr = grp.append
	a_cn = cnt.append
	a_st = st.append
	for i in range(ns):
		e = sc[i]
		v2_l[e] = f + i + 1
		a_fr([e])
		a_lb(f + i + 1)
		a_gr(i)
		a_cn(1)
		a_st(0)
	ng = ns
	gone = low - 1
	opn = True
	while opn:
		gone += 1
		for i in range(ns):
			g = grp[i]
			if not st[g]:
				fi = fr[i]
				if fi:
					me = lb[i]
					ahead = []
					aa = ahead.append
					for x in fi:
						for e in nb2_l[x]:
							w = v2_l[e]
							if w != me:
								if w < f:
									oc = occ_l[e]
									if oc < low:
										v2_l[e] = me
										aa(e)
									elif oc < gone:
										st[g] = 1
										if ng == 1:
											return NOM
								elif w != f:
									h = grp[w - f - 1]
									if h != g:
										for j in range(ns):
											if grp[j] == h:
												grp[j] = g
										cnt[g] += cnt[h]
										if st[h] == 1:
											st[g] = 1
										ng -= 1
										if ng == 1:
											if st[g] == 1:
												return NOM
											if cnt[g] + len(ahead) >= need:
												return NOM
					cnt[g] += len(ahead)
					if ng == 1:
						if cnt[g] >= need:
							return NOM
					fr[i] = ahead
		opn = False
		for g in range(ns):
			if not st[g]:
				if grp[g] == g:
					_ok_g = False
					if cnt[g] >= need:
						if not p3m:
							_ok_g = True
						elif cnt[g] >= 24:
							_ok_g = True
						elif len(fr[g]) > 2:
							_ok_g = True
					if _ok_g:
						st[g] = 1
					else:
						live = False
						for j in range(ns):
							if grp[j] == g:
								if fr[j]:
									live = True
									break
						if live:
							opn = True
						else:
							st[g] = 2
	good = False
	bl = []
	a_bl = bl.append
	for i in range(ns):
		if st[grp[i]] == 2:
			a_bl(sc[i])
		else:
			good = True
	if good:
		return bl
	return None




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
	if dx:
		if dy:
			if fast:
				cs = [(hd, dx, vd, dy, 0, 0), (vd, dy, hd, dx, 0, 0)]
				cs_a = cs.append
				if dy > 1:
					m1 = dy // 2
					cs_a((vd, m1, hd, dx, vd, dy - m1))
				if dx > 1:
					m1 = dx // 2
					cs_a((hd, m1, vd, dy, hd, dx - m1))
				if dy > 2:
					cs_a((vd, 1, hd, dx, vd, dy - 1))
				if dx > 2:
					cs_a((hd, 1, vd, dy, hd, dx - 1))
			else:
				cs = ((hd, dx, vd, dy, 0, 0), (vd, dy, hd, dx, 0, 0))
		else:
			cs = ((hd, dx, vd, dy, 0, 0),)
	else:
		cs = ((vd, dy, 0, 0, 0, 0),)
	nb2 = NB2
	nb2_ch = nb2[ch]
	nbd = NB_D
	oc = occ
	bd = bad
	drs = DIRS
	nc = need
	if nc > 14:
		if fast:
			nc = -14
		else:
			nc = 14
	_c_lo = 0 <= nc <= 10
	low1 = low + 1
	built = fast
	while True:
		for d0, n1, d1, n2, d2, n3 in cs:
			_c0 = nb2_ch[d0]
			if oc[_c0] >= low:
				continue
			if bd[_c0] == t:
				continue
			c = _c0
			lim = low1
			cells = [_c0]
			ca_p = cells.append
			sv = None
			ok = True
			if nbd:
				if n1 > 1:
					nb = nbd[d0]
					e0 = low + n1
					for lm in range(lim, e0):
						c = nb[c]
						_o = oc[c]
						if _o >= low:
							if _o >= lm:
								ok = False
								break
							if not sv:
								sv = []
							sv.append((c, _o))
						ca_p(c)
					if not ok:
						continue
					lim = e0
				if n2:
					nb = nbd[d1]
					e0 = lim + n2
					for lm in range(lim, e0):
						c = nb[c]
						_o = oc[c]
						if _o >= low:
							if _o >= lm:
								ok = False
								break
							if not sv:
								sv = []
							sv.append((c, _o))
						ca_p(c)
					if not ok:
						continue
					lim = e0
				if n3:
					nb = nbd[d2]
					e0 = lim + n3
					for lm in range(lim, e0):
						c = nb[c]
						_o = oc[c]
						if _o >= low:
							if _o >= lm:
								ok = False
								break
							if not sv:
								sv = []
							sv.append((c, _o))
						ca_p(c)
					if not ok:
						continue
					lim = e0
			else:
				if n1 > 1:
					e0 = low + n1
					for lm in range(lim, e0):
						c = nb2[c][d0]
						_o = oc[c]
						if _o >= low:
							if _o >= lm:
								ok = False
								break
							if not sv:
								sv = []
							sv.append((c, _o))
						ca_p(c)
					if not ok:
						continue
					lim = e0
				if n2:
					e0 = lim + n2
					for lm in range(lim, e0):
						c = nb2[c][d1]
						_o = oc[c]
						if _o >= low:
							if _o >= lm:
								ok = False
								break
							if not sv:
								sv = []
							sv.append((c, _o))
						ca_p(c)
					if not ok:
						continue
					lim = e0
				if n3:
					e0 = lim + n3
					for lm in range(lim, e0):
						c = nb2[c][d2]
						_o = oc[c]
						if _o >= low:
							if _o >= lm:
								ok = False
								break
							if not sv:
								sv = []
							sv.append((c, _o))
						ca_p(c)
					if not ok:
						continue
					lim = e0
			lim -= 1
			i = t
			for cc in cells:
				i += 1
				oc[cc] = i
			if _c_lo:
				nb = chk(c, lim, nc)
			else:
				nb = chk_plan(c, lim, nc)
			if nb != None:
				if nb:
					tn = i
					for x in nb:
						bd[x] = tn
				if fast:
					return (cells, drs[d0], n1, drs[d1], n2, drs[d2], n3)
				ds = []
				da_p = ds.append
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
				return (cells, ds)
			for cc in cells:
				oc[cc] = -258
			if sv:
				for _sc, _so in sv:
					oc[_sc] = _so

		if built:
			return None
		built = True
		cs = []
		cs_a = cs.append
		if dx:
			if dy:
				for a in range(1, min(dy, 5)):
					cs_a((vd, a, hd, dx, vd, dy - a))
				for a in range(1, min(dx, 5)):
					cs_a((hd, a, vd, dy, hd, dx - a))
				vd2 = (vd + 2) % 4
				hd2 = (hd + 2) % 4
				for e in (1, 2):
					cs_a((vd2, e, hd, dx, vd, dy + e))
					cs_a((vd, dy + e, hd, dx, vd2, e))
					cs_a((hd2, e, vd, dy, hd, dx + e))
					cs_a((hd, dx + e, vd, dy, hd2, e))
			else:
				for e in (1, 2):
					cs_a((0, e, hd, dx, 2, e))
					cs_a((2, e, hd, dx, 0, e))
		elif dy:
			for e in (1, 2):
				cs_a((1, e, vd, dy, 3, e))
				cs_a((3, e, vd, dy, 1, e))


def free_step(ch, ax, ay, low, need, t):
	hx, hy = PXY[ch]
	dx = ax - hx
	dy = ay - hy
	if dx > 0:
		s = 0
		adx = dx
	elif dx < 0:
		s = 6
		adx = -dx
	else:
		s = 12
		adx = 0
	if dy < 0:
		s += 2
		ady = -dy
	elif dy:
		ady = dy
	else:
		s += 4
		ady = 0
	if adx < ady:
		s += 1
	nbs = NB2[ch]
	oc = occ
	bd = bad
	fallback = -1
	nfb = 0
	ord_s = ORD[s]
	for e in ord_s:
		c = nbs[e]
		if oc[c] < low:
			if bd[c] != t:
				if fallback < 0:
					fallback = e
				nfb += 1
				r = chk(c, low, need)
				if r != None:
					return (e, r)
	if nfb <= 1:
		if fallback < 0:
			for e in ord_s:
				if oc[nbs[e]] < low:
					return (e, NOM)
		return (fallback, NOM)
	best_e = fallback
	best_sc = -1
	nb_l = NB
	for e in ord_s:
		c = nbs[e]
		if oc[c] < low:
			if bd[c] != t:
				vis = {c}
				va = vis.add
				front = [c]
				cnt = 0
				lim = low
				hit = 0
				while front:
					lim += 1
					ahead = []
					aa = ahead.append
					for x in front:
						for nb in nb_l[x]:
							if nb not in vis:
								o = oc[nb]
								if o < low:
									va(nb)
									aa(nb)
									cnt += 1
								elif o < lim:
									hit = 1
					front = ahead
					if cnt >= 40:
						break
				sc = hit * 1000 + cnt
				if sc > best_sc:
					best_sc = sc
					best_e = e
	return (best_e, NOM)


HL = 25


def leg(ch, ca, t, k):
	ax = PX[ca]
	ay = PY[ca]
	low = t + 1 - k
	need = k + ROOM
	if need > 14:
		need = 14
	pl = plan(ch, ax, ay, t, low, need)
	if pl:
		p0, p1 = pl
		return (p0, p1, True)
	cells = []
	ds = []
	ca_p = cells.append
	da_p = ds.append
	px = PX
	py = PY
	nb2 = NB2
	ord_l = ORD
	oc = occ
	bd = bad
	drs = DIRS
	lp_rem = 2 * k + 40
	while ch != ca:
		dx = ax - px[ch]
		dy = ay - py[ch]
		if dx > 0:
			s = 0
			adx = dx
		elif dx < 0:
			s = 6
			adx = -dx
		else:
			s = 12
			adx = 0
		if dy < 0:
			s += 2
			ady = -dy
		elif dy:
			ady = dy
		else:
			s += 4
			ady = 0
		if adx < ady:
			s += 1
		nbs = nb2[ch]
		e = -1
		fb = -1
		mk = NOM
		for d in ord_l[s]:
			c = nbs[d]
			if oc[c] < low:
				if bd[c] != t:
					if fb < 0:
						fb = d
						if lp_rem < 0:
							break
					r = chk(c, low, need)
					if r != None:
						e = d
						mk = r
						break
		if e < 0:
			e = fb
			if e < 0:
				return (cells, ds, False)
		ch = nbs[e]
		t += 1
		low += 1
		oc[ch] = t
		if mk:
			for x in mk:
				bd[x] = t
		ca_p(ch)
		da_p(drs[e])
		lp_rem -= 1
	return (cells, ds, True)


def fly(tx, ty):
	n = SN
	gx = GO_X[n]
	gy = GO_Y[n]
	dx = tx - get_pos_x()
	ok_f = True
	if dx:
		for _d in gx[dx]:
			if not move(_d):
				ok_f = False
				break
	if ok_f:
		dy = ty - get_pos_y()
		if dy:
			for _d in gy[dy]:
				if not move(_d):
					ok_f = False
					break
		if ok_f:
			return True
	else:
		ok_f = True
		dy = ty - get_pos_y()
		if dy:
			for _d in gy[dy]:
				if not move(_d):
					ok_f = False
					break
		if ok_f:
			dx = tx - get_pos_x()
			if dx:
				for _d in gx[dx]:
					if not move(_d):
						ok_f = False
						break
				if ok_f:
					return True
	h = SN // 2
	x = get_pos_x()
	y = get_pos_y()
	last_opp = None
	last_fb = False
	for _i in range(20):
		if x == tx:
			if y == ty:
				return True
		dx = (tx - x) % SN
		dy = (ty - y) % SN
		if dx > h:
			dx -= SN
			adx = -dx
		else:
			adx = dx
		if dy > h:
			dy -= SN
			ady = -dy
		else:
			ady = dy
		_cx = None
		if dx > 0:
			_cx = (East, 1, 0, West)
		elif dx < 0:
			_cx = (West, -1, 0, East)
		_cy = None
		if dy > 0:
			_cy = (North, 0, 1, South)
		elif dy < 0:
			_cy = (South, 0, -1, North)
		if adx >= ady:
			_cs = (_cx, _cy)
		else:
			_cs = (_cy, _cx)
		moved = False
		for _c0 in _cs:
			if _c0:
				_d0, _sx0, _sy0, _op0 = _c0
				if not last_fb or last_opp != _d0:
					if move(_d0):
						x = (x + _sx0) % SN
						y = (y + _sy0) % SN
						last_opp = _op0
						last_fb = False
						moved = True
						break
		if moved:
			continue
		for d in DIRS:
			if d != last_opp:
				if move(d):
					if d == North:
						y = (y + 1) % SN
						last_opp = South
					elif d == South:
						y = (y - 1) % SN
						last_opp = North
					elif d == East:
						x = (x + 1) % SN
						last_opp = West
					else:
						x = (x - 1) % SN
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
		r0, r1, r2 = leg(w, x, t, k)
		return (r0, r1, r2, None, None, bad)
	b = None
	if p:
		b0 = num_items(I_BONE)
		while get_entity_type() != E_APPLE:
			if num_items(I_BONE) != b0:
				return (None, None, None, None, None, None)
		nx0, ny0 = measure()
		x = IDX[nx0][ny0]
		if x in p:
			x0 = x
			until = get_time() + len(p) * 0.038
			while x == x0 and get_time() < until:
				if num_items(I_BONE) != b0 or get_entity_type() != E_APPLE:
					return (None, None, None, None, None, None)
				nx0, ny0 = measure()
				x = IDX[nx0][ny0]
			if x in p:
				return (None, None, None, None, None, None)
		if k >= 6:
			b = spawn_drone(helper, w, x, t, k, 0)
	else:
		if k >= 6:
			b = spawn_drone(helper, w, x, t, k, 0)
	if not fly(PX[x], PY[x]):
		return (None, None, None, None, None, None)
	if b:
		_r0, _r1, _r2, _r3, _r4, bad = wait_for(b)
		oc_h = occ
		for _ci in _r0:
			t += 1
			oc_h[_ci] = t
	else:
		_r0, _r1, _r2 = leg(w, x, t, k)
		t += len(_r0)
	h = None
	if k + 2 <= HL:
		h = spawn_drone(helper, x, -1, t, k + 1, _r0)
	b0 = num_items(I_BONE)
	_et = get_entity_type()
	while _et != E_APPLE:
		if _et == E_DINO:
			return (None, None, None, None, None, None)
		if num_items(I_BONE) != b0:
			return (None, None, None, None, None, None)
		_et = get_entity_type()
	nx0, ny0 = measure()
	y = IDX[nx0][ny0]
	if y in _r0:
		y0 = y
		until = get_time() + len(_r0) * 0.038
		while y == y0 and get_time() < until:
			if num_items(I_BONE) != b0 or get_entity_type() != E_APPLE:
				return (None, None, None, None, None, bad)
			nx0, ny0 = measure()
			y = IDX[nx0][ny0]
		if y in _r0:
			return (None, None, None, None, None, bad)
	r0, r1, r2 = leg(x, y, t, k + 1)
	return (r0, r1, r2, h, y, bad)




DIP_K_MAX = 85

def dino_geo_z(ch, d0, n0, d1, n1, rd, st, low0):
	nbd = NB_D
	oc = occ
	c = ch
	nb0 = nbd[d0]
	if n0:
		e0 = low0 + n0
		for lim in range(low0, e0):
			c = nb0[c]
			if oc[c] >= lim:
				return False
		low0 = e0
	if n1:
		nb = nbd[d1]
		e0 = low0 + n1
		for lim in range(low0, e0):
			c = nb[c]
			if oc[c] >= lim:
				return False
		low0 = e0
	c = nb0[c]
	if oc[c] >= low0:
		return False
	low0 -= 1
	nb = nbd[rd]
	for lim in range(low0, low0 + st):
		c = nb[c]
		if oc[c] >= lim:
			return False
	return True

def dino_geo_l(ch, d0, n0, d1, n1, ld, rd, st, low0):
	nbd = NB_D
	oc = occ
	c = ch
	if n0:
		nb = nbd[d0]
		e0 = low0 + n0
		for lim in range(low0, e0):
			c = nb[c]
			if oc[c] >= lim:
				return False
		low0 = e0
	if n1:
		nb = nbd[d1]
		e0 = low0 + n1
		for lim in range(low0, e0):
			c = nb[c]
			if oc[c] >= lim:
				return False
		low0 = e0
	low0 -= 2
	c = nbd[ld][c]
	if oc[c] >= low0:
		return False
	low0 += 1
	nb = nbd[rd]
	for lim in range(low0, low0 + st):
		c = nb[c]
		if oc[c] >= lim:
			return False
	return True

def dino_geo_chk4(ch, d0, n0, d1, n1, d2, n2, ld, ln, rd, st, low0, d5=0, n5=0):
	nbd = NB_D
	oc = occ
	c = ch
	if n0:
		nb = nbd[d0]
		e0 = low0 + n0
		for lim in range(low0, e0):
			c = nb[c]
			if oc[c] >= lim:
				return False
		low0 = e0
	if n1:
		nb = nbd[d1]
		e0 = low0 + n1
		for lim in range(low0, e0):
			c = nb[c]
			if oc[c] >= lim:
				return False
		low0 = e0
	if n2:
		if n2 == 1:
			c = nbd[d2][c]
			if oc[c] >= low0:
				return False
			low0 += 1
		else:
			nb = nbd[d2]
			e0 = low0 + n2
			for lim in range(low0, e0):
				c = nb[c]
				if oc[c] >= lim:
					return False
			low0 = e0
	low0 -= 2
	if ln:
		if ln == 1:
			c = nbd[ld][c]
			if oc[c] >= low0:
				return False
			low0 += 1
		else:
			nb = nbd[ld]
			e0 = low0 + ln
			for lim in range(low0, e0):
				c = nb[c]
				if oc[c] >= lim:
					return False
			low0 = e0
	nb = nbd[rd]
	e0 = low0 + st
	for lim in range(low0, e0):
		c = nb[c]
		if oc[c] >= lim:
			return False
	low0 = e0
	if n5:
		nb = nbd[d5]
		e0 = low0 + n5
		for lim in range(low0, e0):
			c = nb[c]
			if oc[c] >= lim:
				return False
	return True

DINO_OCC_I = 0

def dino_sync_occ(tt, n_ch, ch_h):
	global DINO_OCC_I
	s_i = DINO_OCC_I
	if tt > s_i:
		s_i = tt
	oc = occ
	for tq in range(s_i, n_ch):
		oc[ch_h[tq] % 256] = tq
	DINO_OCC_I = n_ch

def dino_dip_t(ch, ca_m, tail1, tt, n_ch, ch_h, k, ub, umin, ry, d0, n0, d1, n1, ld, ln, rd, st, col_i, ay, e0, e1, e2, e3, left):
	tot = n0 + n1 + ln + st
	ck = tt + tot + 1
	if ck >= n_ch:
		return None
	if ch_h[ck] > ca_m:
		return None
	col = IDX[col_i]
	reju = ub + col[ry]
	if reju > umin - k + 253:
		return None
	tta = ck - 2
	if reju - 252 > ch_h[tta]:
		return None
	_nbch = NB2[ch]
	_uns = DINO_OCC_I < n_ch
	if _uns:
		_nk = ch_h[n_ch - 2] % 256
	else:
		_nk = -1
	if _nbch[d0] != _nk:
		if _uns:
			dino_sync_occ(tt, n_ch, ch_h)
			_uns = False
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
							_fd = e0
							if not n1:
								_fd = e1
							if _nbch[_fd] != _nk:
								if _uns:
									dino_sync_occ(tt, n_ch, ch_h)
								if dino_geo_l(ch, e0, n1, e1, n0, e2, e3, st, tt):
									return (((e0, n1), (e1, n0), (e2, 1), (e3, st)), reju_x, umin_x)
	return None

def dino_find_dip(ch, ca, ax, ay, ca_m, ub, tail, tt, n_ch, ch_h, k):
	if ch < 128:
		if ca >= 128:
			if ch >= 72:
				return None
			if ca < 184:
				return None
			hx, hy = PXY[ch]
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
			umin = ub - 8 - 8 * ry
			tail1 = tail + 1
			if umin <= tail1:
				return None
			return dino_dip_t(ch, ca_m, tail1, tt, n_ch, ch_h, k, ub, umin, ry, d0, n0, d1, n1, ld, ln, 3, ax - 7, 7, ay, 0, 1, 0, 3, True)
		if ca >= ch + 8:
			return None
		hx, hy = PXY[ch]
		if ay > hy:
			return None
		_uo = 8 * ay
		umin = ub + _uo
		tail1 = tail + 1
		if umin <= tail1:
			return None
		vdir = 2
		rdir = 0
		ady = hy - ay
		ry = hy + 1
		_ry_ok = ry <= 15
		xlo = 0
		xhi = 7
	else:
		if ca < 128:
			if ch >= 200:
				return None
			if ca < 56:
				return None
			hx, hy = PXY[ch]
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
			umin = ub + 8 * ry
			tail1 = tail + 1
			if umin <= tail1:
				return None
			return dino_dip_t(ch, ca_m, tail1, tt, n_ch, ch_h, k, ub, umin, ry, d0, n0, d1, n1, ld, ln, 1, 8 - ax, 8, ay, 2, 3, 2, 1, False)
		if ca >= ch + 8:
			return None
		hx, hy = PXY[ch]
		if ay < hy:
			return None
		_uo = 248 - 8 * ay
		umin = ub + _uo
		tail1 = tail + 1
		if umin <= tail1:
			return None
		vdir = 0
		rdir = 2
		ady = ay - hy
		ry = hy - 1
		_ry_ok = ry >= 0
		xlo = 8
		xhi = 15
	dx = ax - hx
	if dx < 0:
		hd = 3
		adx = -dx
	else:
		hd = 1
		adx = dx
	tot0 = 2 * ady + adx
	ck0 = tt + tot0 + 1
	if ck0 >= n_ch:
		return None
	h_ck0 = ch_h[ck0]
	if h_ck0 > ca_m:
		return None
	idx_l = IDX
	_nbch = NB2[ch]
	_uns = DINO_OCC_I < n_ch
	if _uns:
		_nk = ch_h[n_ch - 2] % 256
		_vd_ok = _nbch[vdir] != _nk
	else:
		_nk = -1
		_oc_l = occ
		_vd_ok = _oc_l[_nbch[vdir]] < tt
	tn_u = _uo - k + 253
	ub252 = ub - 252
	if adx:
		if _uns:
			_hd_ok = _nbch[hd] != _nk
		else:
			_hd_ok = _oc_l[_nbch[hd]] < tt
		idx_ax = idx_l[ax]
		_f1 = False
		adxm = adx - 1
		_h1_ok = _hd_ok
		if adx == 1:
			if ady:
				_h1_ok = _vd_ok
		if ady:
			if _h1_ok:
				_ixh = idx_ax[hy]
				if ch < _ixh <= tn_u:
					if ub252 + _ixh <= ch_h[ck0 - 2]:
						if _uns:
							dino_sync_occ(tt, n_ch, ch_h)
							_uns = False
						if dino_geo_z(ch, hd, adxm, vdir, ady, rdir, ady, tt):
							return (((hd, adxm), (vdir, ady), (hd, 1), (rdir, ady)), ub + _ixh, umin)
						_f1 = True
		if _ry_ok:
			ck1 = ck0 + 1
			if ck1 >= n_ch:
				return None
			h_ck1 = ch_h[ck1]
			if h_ck1 > ca_m:
				return None
			if _h1_ok:
				if not _f1:
					_ix2 = idx_ax[ry]
					if _ix2 <= tn_u:
						if ub252 + _ix2 <= ch_h[ck0 - 1]:
							if _uns:
								dino_sync_occ(tt, n_ch, ch_h)
								_uns = False
							if dino_geo_z(ch, hd, adxm, vdir, ady, rdir, ady + 1, tt):
								return (((hd, adxm), (vdir, ady), (hd, 1), (rdir, ady + 1)), ub + _ix2, umin)
	if not _ry_ok:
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
					_ax2_ok = ax2 <= xhi
				else:
					ax2 = ax - 1
					ld2 = 3
					_ax2_ok = ax2 >= xlo
				if _hd_ok:
					if _ax2_ok:
						_ix3 = idx_l[ax2][ry]
						if _ix3 <= tn:
							if _uns:
								dino_sync_occ(tt, n_ch, ch_h)
								_uns = False
							if dino_geo_l(ch, hd, adx, vdir, ady, ld2, rdir, ady + 1, tt):
								return (((hd, adx), (vdir, ady), (ld2, 1), (rdir, ady + 1)), ub + _ix3, umin)
				c1 = _nbch[rdir]
				if _uns:
					_rd_ok = c1 != _nk
				else:
					_rd_ok = occ[c1] < tt
				if _rd_ok:
					ck3 = ck0 + 3
					if ck3 < n_ch:
						if ch_h[ck3] <= ca_m:
							_ixr = idx_ax[ry]
							if _ixr > idx_l[hx][ry]:
								if adx >= 2:
									if _ixr <= tn_u:
										if ub252 + _ixr <= h_ck1:
											if _uns:
												dino_sync_occ(tt, n_ch, ch_h)
												_uns = False
											if occ[c1] < tt:
												if dino_geo_z(c1, hd, adxm, vdir, ady + 1, rdir, ady + 1, tt + 1):
													return (((rdir, 1), (hd, adxm), (vdir, ady + 1), (hd, 1), (rdir, ady + 1)), ub + _ixr, umin)
								if _ax2_ok:
									ck4 = ck0 + 4
									if ck4 < n_ch:
										if ch_h[ck4] <= ca_m:
											_ix4 = idx_l[ax2][ry]
											if _ix4 <= tn_u:
												if ub252 + _ix4 <= h_ck2:
													if _uns:
														dino_sync_occ(tt, n_ch, ch_h)
														_uns = False
													if occ[c1] < tt:
														if dino_geo_l(c1, hd, adx, vdir, ady + 1, ld2, rdir, ady + 1, tt + 1):
															return (((rdir, 1), (hd, adx), (vdir, ady + 1), (ld2, 1), (rdir, ady + 1)), ub + _ix4, umin)
			else:
				if _vd_ok or not ady:
					if ax < xhi:
						_ix3 = idx_l[ax + 1][ry]
						if _ix3 <= tn:
							if _uns:
								dino_sync_occ(tt, n_ch, ch_h)
								_uns = False
							if dino_geo_l(ch, vdir, ady, 0, 0, 1, rdir, ady + 1, tt):
								return (((vdir, ady), (1, 1), (rdir, ady + 1)), ub + _ix3, umin)
					if ax > xlo:
						_ix3 = idx_l[ax - 1][ry]
						if _ix3 <= tn:
							if _uns:
								dino_sync_occ(tt, n_ch, ch_h)
								_uns = False
							if dino_geo_l(ch, vdir, ady, 0, 0, 3, rdir, ady + 1, tt):
								return (((vdir, ady), (3, 1), (rdir, ady + 1)), ub + _ix3, umin)
	if ady:
		if (xlo and ay < 15) or (not xlo and ay > 0):
			umin_v = umin - 8
			if umin_v > tail1:
				tn_vu = tn_u - 8
				if adx:
					if _vd_ok:
						if dx > 0:
							bx = hx - 1
							bd = 3
							_bx_ok = bx >= xlo
						else:
							bx = hx + 1
							bd = 1
							_bx_ok = bx <= xhi
						if _bx_ok:
							ck_s = ck0 + adx + 3
							if ck_s < n_ch:
								if ch_h[ck_s] <= ca_m:
									_ibh = idx_l[bx][hy]
									if ch < _ibh <= tn_vu:
										if ub252 + _ibh <= ch_h[ck_s - 2]:
											if _uns:
												dino_sync_occ(tt, n_ch, ch_h)
												_uns = False
											if occ[NB_D[vdir][ca]] < tt + ady + adx - 2:
												if dino_geo_chk4(ch, vdir, ady, hd, adx, vdir, 1, bd, adx + 1, rdir, ady + 1, tt):
													return (((vdir, ady), (hd, adx), (vdir, 1), (bd, adx + 1), (rdir, ady + 1)), ub + _ibh, umin_v)
				_ck_g = ck0 + 11
				if _ck_g < n_ch:
					if ch_h[_ck_g] <= ca_m:
						_a22 = 2 * ady + 2
						if xlo:
							_pairs = ((14, 15, 1, 3, 1), (9, 8, 3, 1, 3))
						else:
							_pairs = ((1, 0, 3, 1, 3), (6, 7, 1, 3, 1))
						for _xo, _xr, _d1, _d3, _d5 in _pairs:
							if _xr < _xo:
								if hx < _xo:
									continue
								if ax < _xo:
									continue
								_n1 = hx - _xo
								_n3 = ax - _xo
								_n5 = ax - _xr
							else:
								if hx > _xo:
									continue
								if ax > _xo:
									continue
								_n1 = _xo - hx
								_n3 = _xo - ax
								_n5 = _xr - ax
							if _n1:
								if _nbch[_d1] == _nk:
									continue
							elif not _vd_ok:
								continue
							_tot_c = _n1 + _n3 + _n5 + _a22
							_ck_c = tt + _tot_c + 9
							if _ck_c >= n_ch:
								continue
							if ch_h[_ck_c] > ca_m:
								continue
							_fc = False
							_ixr = idx_l[_xr]
							_c_hy = _ixr[hy]
							if ch < _c_hy <= tn_vu:
								if ub252 + _c_hy <= ch_h[_ck_c - 10]:
									if _uns:
										dino_sync_occ(tt, n_ch, ch_h)
										_uns = False
									if dino_geo_chk4(ch, _d1, _n1, vdir, ady, _d3, _n3, vdir, 1, _d5, _n5, tt, rdir, ady + 1):
										return (((_d1, _n1), (vdir, ady), (_d3, _n3), (vdir, 1), (_d5, _n5), (rdir, ady + 1)), ub + _c_hy, umin_v)
									_fc = True
							if not _fc:
								_ck_c += 1
								if _ck_c < n_ch:
									if ch_h[_ck_c] <= ca_m:
										_c_ry = _ixr[ry]
										if _c_ry <= tn_vu:
											if ub252 + _c_ry <= ch_h[_ck_c - 10]:
												if _uns:
													dino_sync_occ(tt, n_ch, ch_h)
													_uns = False
												if dino_geo_chk4(ch, _d1, _n1, vdir, ady, _d3, _n3, vdir, 1, _d5, _n5, tt, rdir, ady + 2):
													return (((_d1, _n1), (vdir, ady), (_d3, _n3), (vdir, 1), (_d5, _n5), (rdir, ady + 2)), ub + _c_ry, umin_v)
	return None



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
	global bad
	pw = None
	if DINO_SH != None:
		# a 1-cell snake cannot block itself: walk the first leg while the setup drones finish
		pw = []
		pwa = pw.append
		_nx0, _ny0 = nxt
		_idx0 = IDX
		px0 = x0
		py0 = y0
		while px0 != _nx0:
			if px0 < _nx0:
				move(East)
				px0 += 1
			else:
				move(West)
				px0 -= 1
			pwa(_idx0[px0][py0])
		_col0 = _idx0[px0]
		while py0 != _ny0:
			if py0 < _ny0:
				move(North)
				py0 += 1
			else:
				move(South)
				py0 -= 1
			pwa(_col0[py0])
		nxt = measure()
		dino_wait_setup()
		if not DINO_BG[0]:
			dino_bg()
	else:
		if not DINO_BG[0]:
			dino_bg()
		elif MOD256 != None and MOD256[1]:
			global occ
			bad = MOD256[1].pop()
			occ = MOD256[1].pop()
		else:
			v = -S - 2
			for i in range(S):
				occ[i] = v
				bad[i] = -5
	t = 0
	occ[ch] = 0
	global hist
	h_segs = [[ch]]
	h_ap = h_segs.append
	k = 0
	if pw:
		for c in pw:
			t += 1
			occ[c] = t
		h_ap(pw)
		ch = pw[-1]
		k = 1
	ca = ch
	ax = 0
	ay = 0
	last = False
	done = False
	global SPLITS
	global FALLS
	SPLITS = 0
	FALLS = 0
	global bad
	if HL >= 2:
		k += 1
		_nx, _ny = nxt
		ca = IDX[_nx][_ny]
		h = spawn_drone(helper, ch, ca, t, k, None)
		cells, ds, rok = leg(ch, ca, t, k)
		global H_NB
		global NB_D
		global NB
		global PXY
		p1_idx = IDX
		p1_oc = occ
		while True:
			if H_NB:
				if has_finished(H_NB):
					NB, NB_D, PXY = wait_for(H_NB)
					H_NB = None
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
					bad = r5
				if cells:
					k += 1
					continue
			nxt = measure()
			if k >= HL:
				break
			_q0 = max(0, t - k)
			_qt = t + 1
			_si = len(h_segs) - 1
			while _qt > _q0:
				_sg = h_segs[_si]
				_si -= 1
				_qb = _qt - len(_sg)
				if _qb < _q0:
					_sg = _sg[_q0 - _qb:]
					_qb = _q0
				_qi = _qb
				for _cc in _sg:
					p1_oc[_cc] = _qi
					_qi += 1
				_qt = _qb
			k += 1
			_nx, _ny = nxt
			ca = p1_idx[_nx][_ny]
			h = spawn_drone(helper, ch, ca, t, k, None)
			cells, ds, rok = leg(ch, ca, t, k)
	if done:
		get_tables()
		change_hat(H_STRAW)
		FALLS = num_items(I_PWR)
		SPLITS = num_items(I_CAC)
		return k
	hist = []
	_h_base = 0
	if t > 0:
		_q0 = max(0, t - k)
		_qt = t + 1
		_si = len(h_segs) - 1
		_ps = []
		while _qt > _q0:
			_sg = h_segs[_si]
			_si -= 1
			_ps.append(_sg)
			_qt -= len(_sg)
		_h_base = _qt
		for _si in range(len(_ps) - 1, -1, -1):
			hist += _ps[_si]
		_qi = _q0
		for _cc in hist[_q0 - _h_base:]:
			occ[_cc] = _qi
			_qi += 1
	else:
		hist = [ch]
	f_idx = IDX
	if not done:
		while k < FREE_LIMIT:
			k += 1
			ax, ay = nxt
			ca = f_idx[ax][ay]
			low = t + 1 - k
			need = k + ROOM
			pl = plan(ch, ax, ay, t, low, need, True)
			if pl:
				cells, _w0, _n1, _w1, _n2, _w2, _n3 = pl
				for _ in range(_n1):
					move(_w0)
				if _n2:
					for _ in range(_n2):
						move(_w1)
				if _n3:
					for _ in range(_n3):
						move(_w2)
				t += len(cells)
				hist += cells
				ch = ca
				nxt = measure()
				if nxt:
					continue
				done = True
			break
	get_tables()
	# from here on the move history is kept by move count: the last k moves copied over

	m = 0
	cum = 0
	cur_c = ch
	t_hs = t - _h_base
	qq = t_hs - 1
	qmin = t_hs - k
	sm2 = S - 2
	lim_c = sm2 - k + 1
	while qq >= qmin:
		cc = hist[qq]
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
	l_idx = IDX
	l_ed = EDGES
	l_oc = occ
	l_bd = bad
	l_nb2 = NB2
	l_nb = NB
	l_dr = DIRS
	l_st = M6_LIN_STEP
	sm2_k = sm2 - k
	room = sm2_k - cum + m
	low = t + 1 - k
	low_hs = t_hs + 1 - k
	l_hs = hist
	hs_ap = l_hs.append
	_p3f = False
	_qb1 = -1
	if not done and m < k:
		_p3f = True
		for _q in range(t_hs - 1, t_hs - k - 1, -1):
			_qbc = l_hs[_q]
			if (_qbc - ch) % 256 < _q - low_hs + 12:
				_p3f = False
				_qb1 = _q + 1
				_qb12 = _q + 12
				break
	if not done:
		if not _p3f:
			while True:
				if ch == ca:
					k += 1
					sm2_k -= 1
					room -= 1
					low -= 1
					low_hs -= 1
					ax, ay = nxt
					ca = l_idx[ax][ay]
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
				if _qb1 >= low_hs:
					if (_qbc - ch) % 256 < _qb12 - low_hs:
						continue
				_lu = ch + 11
				_cc = l_hs[low_hs - 1]
				if not (ch <= _cc < _lu):
					_lim = _lu + k
					_p3f = True
					if _lim <= 256:
						for _q in range(t_hs - 1, low_hs - 1, -1):
							_lim -= 1
							_cc = l_hs[_q]
							if ch <= _cc < _lim:
								_p3f = False
								_qb = _q
								break
					else:
						_lim2 = _lim - 256
						_qs = t_hs - _lim2
						if _qs < low_hs - 2:
							_qs = low_hs - 2
						for _q in range(t_hs - 1, _qs, -1):
							_lim2 -= 1
							_cc = l_hs[_q]
							if not (_lim2 <= _cc < ch):
								_p3f = False
								_qb = _q
								break
						if _p3f:
							if _qs >= low_hs - 1:
								_lim = 256
								for _q in range(_qs, low_hs - 2, -1):
									_lim -= 1
									_cc = l_hs[_q]
									if ch <= _cc < _lim:
										_p3f = False
										_qb = _q
										break
					if _p3f:
						break
				else:
					_qb = low_hs - 1
				_qb1 = _qb + 1
				_qb12 = _qb + 12
				_qbc = _cc
	tu = U_TAB
	tu_d = U_TAB_D
	p4_oc = occ
	p4_nbd = NB_D
	nxm = NXM_E
	c_idx = IDX
	u = ch + 512
	cur_u = u
	_z = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	_z += _z
	while len(_z) <= k:
		_z += _z
	ch_h = _z[:k + 1]
	ch_h[k] = cur_u
	global occ
	if MOD256[0]:
		occ = MOD256[0].pop()
		p4_oc = occ
	else:
		for _q in range(256):
			p4_oc[_q] = -1
	p4_oc[ch] = k
	ht_off = t - k
	ht_hs = t_hs - k
	if _p3f:
		_qi = k - 1
		for _q in range(t_hs - 1, ht_hs - 1, -1):
			_cc = l_hs[_q]
			p4_oc[_cc] = _qi
			if _cc < ch:
				_uj = 512 + _cc
			else:
				_uj = 256 + _cc
			if _uj < cur_u:
				cur_u = _uj
			else:
				cur_u -= 1
			ch_h[_qi] = cur_u
			_qi -= 1
		dip_exp = k + k + 6
	else:
		_qi = k - 1
		for _q in range(t_hs - 1, ht_hs - 1, -1):
			_c = l_hs[_q]
			p4_oc[_c] = _qi
			_d = (cur_u - _c) % 256
			if _d == 0:
				_d = 256
			cur_u -= _d
			ch_h[_qi] = cur_u
			_qi -= 1
		dip_exp = 0
	ap = ch_h.append
	global DINO_OCC_I
	DINO_OCC_I = len(ch_h)
	p4_di = ((DIRS[0], p4_nbd[0], PX), (DIRS[1], p4_nbd[1], PY), (DIRS[2], p4_nbd[2], PX), (DIRS[3], p4_nbd[3], PY))
	if not done and k < K2:
		if ch == ca:
			k += 1
			_ax, _ay = nxt
			ca = c_idx[_ax][_ay]
		else:
			_ax, _ay = PXY[ca]
		while True:
			n_ch = len(ch_h)
			if u >= 2816:
				u -= 2560
				for _q in range(n_ch - k - 1, n_ch):
					ch_h[_q] -= 2560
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
					break
				if ca_m >= ch_h[tt + 3]:
					if k <= DIP_K_MAX:
						_found = dino_find_dip(ch, ca, _ax, _ay, ca_m, ub, tail, tt, n_ch, ch_h, k)
						if _found:
							_legs, rejoin_u, u_min = _found
							_ti = n_ch
							for _dd, _nn in _legs:
								if _nn:
									_ww, _nb, _ax_c = p4_di[_dd]
									_te = _ti + _nn
									if _ax_c[ch] != _ax_c[ca]:
										for _tq in range(_ti, _te):
											move(_ww)
											ch = _nb[ch]
											p4_oc[ch] = _tq
									else:
										for _tq in range(_ti, _te):
											move(_ww)
											ch = _nb[ch]
											p4_oc[ch] = _tq
											if ch == ca:
												nxt = measure()
												if nxt:
													_ax, _ay = nxt
													ca = c_idx[_ax][_ay]
													k += 1
												else:
													last = True
													done = True
													break
										if done:
											break
									_ti = _te
							if done:
								break
							_dt = _ti - n_ch
							_v0 = u_min - _dt + 2
							_off = _v0 - n_ch
							if u >= _v0:
								_bl = _ti - k - 2
								if _bl < 0:
									_bl = 0
								if ch_h[_bl] <= _bl + _off:
									_bh = n_ch - 1
									while _bl < _bh:
										_bm = (_bl + _bh) // 2
										if ch_h[_bm] <= _bm + _off:
											_bl = _bm + 1
										else:
											_bh = _bm
								for _ib in range(_bl, n_ch):
									ch_h[_ib] = _ib + _off
							ch_h += range(_v0, u_min + 1)
							ap(rejoin_u)
							DINO_OCC_I = _ti
							u = rejoin_u
							dip_exp = _ti + k + 5
							if k >= K2:
								break
							continue
					_nd = n_ch < dip_exp
					if _nd:
						e = tu_d[u]
					else:
						e = tu[u]
					_did = False
					t16 = tt + 16
					while ca_m >= ch_h[t16]:
						_did = True
						for tail in ch_h[tt:t16]:
							_nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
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
						t16 += 16
					if ca_m >= ch_h[tt + 7]:
						_did = True
						t8 = tt + 8
						for tail in ch_h[tt:t8]:
							_nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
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
					if not _did or ca_m >= ch_h[tt + 3]:
						t4 = tt + 4
						for tail in ch_h[tt:t4]:
							_nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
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
					_nd = n_ch < dip_exp
					if _nd:
						e = tu_d[u]
					else:
						e = tu[u]
				while ca_m >= tail:
					_nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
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
				_nd = n_ch < dip_exp
				if not _nd:
					e = tu[u]
			if _nd:
				_ca250 = ca_u - 250
				if tail <= _ca250:
					_ca1 = ca_u - 1
					while u < _ca1:
						u += 1
						move(nxm[u])
						ap(u)
						tt += 1
						tail = ch_h[tt]
						if tail > _ca250:
							break
				e = tu[u]
			_nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
			if k_st2 > ca_u:
				if ca_u < k_g2:
					for q in range(k_u1, ca_u + 1):
						move(nxm[q])
						ap(q)
					u = ca_u
					ch = ca
					nxt = measure()
					if not nxt:
						done = True
						break
					if k >= K2:
						break
					k += 1
					_ax, _ay = nxt
					ca = c_idx[_ax][_ay]
					continue
				move(d_nx)
				u = k_u1
				e = e1
			elif ca_u < k_sw2u:
				move(d_sw2)
				u = k_st2
				e = e2
			elif k_st1 <= ca_u:
				move(d_sw1)
				u = k_st1
				e = e3
			else:
				move(d_nx)
				u = k_u1
				e = e1
			ap(u)
			while u < ca_u:
				_nm, d_nx, k_u1, k_sd2, k_sw2m, d_sw2, k_st2, k_sd1, d_sw1, k_st1, k_g2, k_sw2u, e1, e2, e3 = e
				if k_st2 > ca_u:
					if ca_u < k_g2:
						for q in range(k_u1, ca_u + 1):
							move(nxm[q])
							ap(q)
						u = ca_u
						break
					move(d_nx)
					u = k_u1
					e = e1
				elif ca_u < k_sw2u:
					move(d_sw2)
					u = k_st2
					e = e2
				elif k_st1 <= ca_u:
					move(d_sw1)
					u = k_st1
					e = e3
				else:
					move(d_nx)
					u = k_u1
					e = e1
				ap(u)
			ch = ca
			nxt = measure()
			if not nxt:
				done = True
				break
			if k >= K2:
				break
			k += 1
			_ax, _ay = nxt
			ca = c_idx[_ax][_ay]
	t = ht_off + len(ch_h) - 1
	if not done:
		m6_get_4x8()
		r0 = M6_R0
		r1, r2 = M6_RBY
		cby = M6_CBY
		base_t = M6_BASE_T
		btei, bhi, blo = M6_BTEI
		m8s2 = M6_G8T
		m8s_rst = M6_M8S
		tbs1 = M6_TBS[1]
		tbs2 = M6_TBS[2]
		rp1 = M6_RPOS[1]
		rp2 = M6_RPOS[2]
		base_p0 = M6_RPOS[0][0]
		tbc = M6_TBC
		cpos = M6_CPOS
		mod8 = M6_MOD8
		cellt = M6_CELLT
		c_nxt1 = (1, 2, 3, 4, 5, 6, 7, 0)
		c_nxt2 = (2, 3, 4, 5, 6, 7, 0, 1)
		s4 = (0, 4, 8, 12, 16, 20, 24, 28)
		blast = [-257, -257, -257, -257, -257, -257, -257, -257]
		sst = [0, 1, 2, 3, 4, 5, 6, 7]
		ssl = [1, 1, 1, 1, 1, 1, 1, 1]
		sdat = base_t + []
		n_ch = len(ch_h)
		if n_ch < dip_exp:
			_min_t = n_ch - 1 - k
			dino_sync_occ(_min_t, n_ch, ch_h)
			_oc5 = occ
			_oc5[ch] = -1
			_hv = ht_off + 1
			_a = 0
			for _sg in range(8):
				_b = _a + 32
				_ot = max(_oc5[_a:_b])
				if _ot >= _min_t:
					blast[_sg] = _ot + _hv
				_a = _b
		else:
			_lo = n_ch - 1 - k
			_hi = n_ch - 2
			_hv = ht_off + 1
			while _hi >= _lo:
				_uh = ch_h[_hi]
				_sg = (_uh // 32) % 8
				if blast[_sg] < 0:
					blast[_sg] = _hv + _hi
				_bu = _uh - (_uh % 32)
				if ch_h[_lo] >= _bu:
					break
				_a = _hi - 32
				if _a < _lo:
					_a = _lo
				_b = _hi
				while _a < _b:
					_m = (_a + _b) // 2
					if ch_h[_m] < _bu:
						_a = _m + 1
					else:
						_b = _m
				_hi = _a - 1
		hx, hy = PXY[ch]
		if hx < 8:
			seg = hy // 4
			i = base_p0[(7 - hx) * 4 + (hy - 4 * seg)]
		else:
			sb = hy // 4
			seg = 7 - sb
			i = base_p0[(hx - 8) * 4 + (4 * sb + 3 - hy)]
		t -= i
		c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = sdat[seg]
		seg4 = s4[seg]
		fr = False
		ktm1 = DINO_KT - 2
		k -= 1
		if ch != ca:
			nxt = PXY[ca]
			k -= 1
		if not last:
			for k in range(k + 1, ktm1 + 1):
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
										dt_n = r0[seg][m2]
										sdat[seg] = dt_n
										c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_n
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
							ia = c_pos[la]
							if ia > i:
								if fr:
									bid = c_dv[i]
									if bid >= 0:
										m2 = tbs1[bid][la]
										if m2 != c_sm:
											ia2 = rp1[m2][la]
											if ia2 < ia:
												dt_n = r1[seg][m2]
												sdat[seg] = dt_n
												c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_n
												ia = ia2
								if ia - i > 14:
									be_i, bi_i = bhi[i]
									bs_a, bi_a = blo[ia]
									for q in c_dir[i:be_i]:
										move(q)
									for _ck in c_pref[bi_i:bi_a]:
										for q in _ck:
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
							ia = 0
						elif c_sk == -2:
							la = c_l20 - seg4
							ia = c_pos[la]
							if ia <= i:
								ia = 0
							elif fr:
								bid = c_dv[i]
								if bid >= 0:
									m2 = tbs2[bid][la]
									if m2 != c_sm:
										ia2 = rp2[m2][la]
										if ia2 < ia:
											dt_n = r2[seg][m2]
											sdat[seg] = dt_n
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_n
											ia = ia2
						else:
							if c_sk <= 2:
								cla = cla0
							else:
								cla = cla1
							ia = c_pos[cla]
							if ia <= i:
								ia = 0
							elif fr:
								bid = c_dv[i]
								if bid >= 0:
									ct = (c_sk - 1) // 2
									m2 = tbc[ct][bid][cla]
									if m2 != c_sm:
										ia2 = cpos[ct][m2][cla]
										if ia2 < ia:
											dt_n = cby[c_sk][m2]
											sdat[seg] = dt_n
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_n
											ia = ia2
						if ia:
							if ia - i > 14:
								be_i, bi_i = bhi[i]
								bs_a, bi_a = blo[ia]
								for q in c_dir[i:be_i]:
									move(q)
								for _ck in c_pref[bi_i:bi_a]:
									for q in _ck:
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
						c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = sdat[seg]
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
							c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = sdat[seg]
						if not pe:
							low = t - k
							if blast[seg] <= low:
								_s2 = c_nxt1[seg]
								if blast[_s2] <= low:
									_s3 = -1
									if c_sl != 2:
										_s3 = c_nxt2[seg]
									if _s3 < 0 or blast[_s3] <= low:
										_bt = base_t[seg]
										sst[seg] = seg
										ssl[seg] = 1
										sdat[seg] = _bt
										sst[_s2] = _s2
										ssl[_s2] = 1
										sdat[_s2] = base_t[_s2]
										if _s3 >= 0:
											sst[_s3] = _s3
											ssl[_s3] = 1
											sdat[_s3] = base_t[_s3]
										c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = _bt
							continue
					p, dt_p, ia_p, pf_p, sst_bs = pe
					if not p:
						low = t - k
						c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = sdat[seg]
						if not c_sk:
							if blast[seg] <= low:
								sdat[seg] = dt_p
								c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_p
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
							_b1 = c_nxt1[seg]
							if blast[_b1] <= low:
								_b2 = -1
								if c_sl != 2:
									_b2 = c_nxt2[seg]
								if _b2 < 0 or blast[_b2] <= low:
									sdat[seg] = dt_p
									ssl[seg] = 1
									c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_p
									sst[_b1] = _b1
									ssl[_b1] = 1
									sdat[_b1] = base_t[_b1]
									if _b2 >= 0:
										sst[_b2] = _b2
										ssl[_b2] = 1
										sdat[_b2] = base_t[_b2]
									fr = True
									for q in pf_p:
										move(q)
									i = ia_p
									break
					else:
						if dt_p:
							low = t - k
							if blast[seg] <= low:
								end_span = mod8[sa - seg] + ssl[sa]
								if end_span == 2:
									_b1 = c_nxt1[seg]
									if blast[_b1] <= low:
										sdat[seg] = dt_p
										c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_p
										ssl[seg] = 2
										sst[_b1] = seg
										fr = True
										for q in pf_p:
											move(q)
										i = ia_p
										seg4 = s4[seg]
										break
								elif end_span == 3:
									_b1 = c_nxt1[seg]
									if blast[_b1] <= low:
										_b2 = c_nxt2[seg]
										if blast[_b2] <= low:
											sdat[seg] = dt_p
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_p
											ssl[seg] = c_sl
											sst[_b1] = seg
											if c_sl == 3:
												sst[_b2] = seg
											else:
												sst[_b2] = _b2
												ssl[_b2] = 1
												sdat[_b2] = base_t[_b2]
											fr = True
											for q in pf_p:
												move(q)
											i = ia_p
											seg4 = s4[seg]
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
											c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = dt_p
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
											seg4 = s4[seg]
											break
						c_dir, c_suf, c_pref, c_pos, c_ex, c_s32, c_sl, c_sk, c_sm, c_dv, c_nb = sdat[seg]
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
							for _ck in c_pref[:bi_a]:
								for q in _ck:
									move(q)
							for q in c_dir[bs_a:ia]:
								move(q)
							i = ia
						break
				nxt = measure()
				if not nxt:
					last = True
					break
			if not nxt:
				last = True
		k += 1
		if last or k >= ktm1 + 1:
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


# ---- what to do for a missing item -------------------------------------------------------------

def carrots_for(n):
	# make sure n carrots are on hand (seeds for pumpkins / sunflowers)
	while num_items(I_CAR) < n:
		cm = 2
		if num_unlocked(U_CAR) >= 6:
			cm = 1.4
			if get_world_size() >= 16:
				cm = 1.0
		c = with_seeds({I_CAR: n * cm})
		_ws = get_world_size()
		if num_unlocked(U_POLY) and max_drones() > _ws:
			before_c = num_items(I_CAR)
			d = min(max_drones(), _ws * _ws)
			spawn_node_v(0, d, d, (mixed_job, (c, c, {I_CAR: n}), (False, False)))
			if num_items(I_CAR) == before_c and num_items(I_PWR) < LP_PW:
				power_check()
		else:
			mixed_round((c, c, {I_CAR: n}, 0))


PK_CX = None
PK_CX12 = None
PK_CHAIN = 0
PK_CHAINED = False
SUN_PERM = None
SUN_RES = None
CAR_STOP = False
SUN_NEXT = None
SUN_MIX = None
SUN_PI = -1
SUN_MIX_DONE = False
B3_BUYS = [(Unlocks.Dinosaurs, 1), (Unlocks.Dinosaurs, 2), (Unlocks.Dinosaurs, 3), (Unlocks.Dinosaurs, 4), (Unlocks.Mazes, 4), (Unlocks.Dinosaurs, 5)]
PK_T16 = [15, 0, 11, 9, 2, 5, 6, 10, 13, 4, 1, 8, 3, 12, 7, 14]


def pk_chain_setup(k):
	global PK_CX
	global PK_CHAIN
	w = num_unlocked(Unlocks.Mazes) >= 3 and num_items(I_WS) < 60000
	if k >= 2 and num_items(I_WS) >= 480 and (w or num_items(I_WS) >= 4000):
		b3_init()
		b = bd_cells_n()
		y = b * b * LVL_M[3]
		PK_CX = (w, min((cac_need(0, w) - num_items(I_CAC) + y - 1) // y, 65000 // (b * 2 * LVL_M[3])), True, True, True, 0.0)
		PK_CHAIN = k
		global SUN_PERM
		SUN_PERM = PK_T16
		global CAR_STOP
		CAR_STOP = True


def mixed_pk(i, d, need, r):
	mixed_job(i, d, need, (False, False))
	pk_job(i, d, r)
	# then on to this drone's flower block of the power round after Expand 7
	tw = get_time() + 6.0
	if i == 1:
		go_n(0, 0, 12)
		while not (can_harvest() and measure() == measure(South)):
			if get_time() > tw:
				return None
		harvest()
		if not buy(U_EXP):
			return None
	else:
		while num_unlocked(U_EXP) < 7:
			if get_time() > tw:
				return None
	n = get_world_size()
	wb = sun_wet(n * n, d, n)
	return sun_plant2(i, d, wb[0], wb[1])


def pk_chain12(c, r):
	# Expand 7's 12x12 batch: the carrot drones go straight on to their pumpkin blocks (the
	# same 3x3 blocks, in PK_T16's order like everything up to the cactus rounds), and after
	# the last round the drone on block 0 cuts the field and buys Expand 7, and every drone
	# plants its block of the power round's flowers (power_round2 takes their plans,
	# SUN_RES). A carrot drone stops once the stock falls (CAR_STOP: the others have started
	# planting pumpkins). 2: Expand 7 bought, 1: batch done, False: not chained
	global PK_CX
	global B3_LT_12
	n = get_world_size()
	if r < 2 or n != 12 or max_drones() < 16:
		return False
	PK_CX = None
	global SUN_PERM
	global SUN_RES
	global CAR_STOP
	SUN_PERM = PK_T16
	CAR_STOP = True
	d = min(max_drones(), n * n)
	c = c * 1.15
	pk_tab(3)
	res = spawn_node(0, d, d, (mixed_pk, ({I_CAR: c * 1.4}, {I_CAR: c * 1.4}, {I_CAR: c}), r))
	if num_unlocked(U_EXP) >= 7:
		ok = len(res) == d
		for q in res:
			if q == None:
				ok = False
		if ok:
			SUN_RES = res
		return 2
	if get_entity_type() == E_PK:
		p0 = num_items(I_PK)
		harvest()
		if num_items(I_PK) - p0 >= 5000:
			B3_LT_12 = get_time()
	return 1


RP_MIX = {I_HAY, I_WOOD, I_CAR}
def farm(item, amount):
	global DINO_GOAL
	global PK_CX
	global SUN_NEXT
	global PK_CHAIN
	global PK_CHAINED
	global B3_LT_16
	if item == I_PK:
		if num_unlocked(U_CAC) == 2:
			if num_unlocked(U_EXP) >= 7:
				if get_world_size() == 16:
					if drones() == 16:
						m = LVL_M[num_unlocked(U_PK)]
						k = (amount + 65000 - num_items(I_PK) + 1536 * m - 1) // (1536 * m)
						c = max(512 * m, k * 256 * m * 1.24 + 256)
						if num_items(I_CAR) < c:
							SUN_NEXT = ({I_CAR: c}, {I_CAR: c}, {I_CAR: c})
							pk_chain_setup(k)
	if item != I_GOLD:
		power_check()
	SUN_NEXT = None
	PK_CHAIN = 0
	global SUN_PERM
	SUN_PERM = None
	global CAR_STOP
	CAR_STOP = False
	global SUN_RES
	SUN_RES = None
	if PK_CHAINED:
		PK_CHAINED = False
		if PK_CX == 0:
			if get_entity_type() != B3_E_CAC:
				go_n(0, 0, get_world_size())
			harvest()
			B3_LT_16 = get_time()
		elif get_entity_type() == E_PK:
			harvest()
		PK_CX = None
		return
	PK_CX = None
	_ws = get_world_size()
	cells = _ws * _ws
	if item in RP_MIX:
		n = with_seeds({item: amount})
		mixed_round((n, n))
	elif item == I_PK:
		if num_unlocked(U_CAC) == 0 and num_unlocked(U_PK) >= 5:
			amount += 20000
		if num_unlocked(U_EXP) == 6 and num_unlocked(U_MF) >= 4:
			amount += 10000
		m = LVL_M[num_unlocked(U_PK)]
		c = cells * 2 * m
		if num_items(I_CAR) < c or num_unlocked(U_EXP) >= 6:
			# the seeds of every round this purchase still needs in one go: carrot passes between
			# pumpkin rounds start on a cleared field
			k = (amount - num_items(I_PK)) // (cells * min(get_world_size(), 6) * m) + 1
			fm_c = 1.1
			if get_world_size() == 8 and drones() == 4:
				fm_c = 1.26
				if num_unlocked(U_PK) == 2:
					fm_c = 0.88
			c = max(c, k * cells * m * fm_c)
		global PK_STC
		_ch = False
		if num_unlocked(U_EXP) == 6 and num_unlocked(U_MF) >= 4 and num_items(I_CAR) < c:
			_per = cells * 6 * m
			_ch = pk_chain12(c, (amount - num_items(I_PK) + _per - 1) // _per)
			if _ch == 2:
				return
			if not _ch:
				carrots_for(c)
			PK_STC = 3500
		elif get_world_size() == 8 and drones() == 4 and num_unlocked(U_PK) == 2:
			carrots_for(c)
			PK_STC = 220
		elif get_world_size() == 12 and drones() == 4 and num_unlocked(U_PK) == 5:
			carrots_for(4400)
			PK_STC = 5000
			if num_unlocked(U_CAC) == 0 and num_items(I_WS) >= 60:
				b3_init()
				global PK_CX12
				PK_CX12 = ((2, 1, 1, 1), True, True)
		else:
			carrots_for(c)
		if not _ch:
			pumpkin_round(amount)
		PK_CX = None
		PK_CX12 = None
		PK_STC = 0
		e7 = get_cost(U_EXP)[I_PK]
		if num_unlocked(U_EXP) == 6 and num_items(I_PK) >= e7 and num_items(I_PK) < e7 + 10000:
			# Expand 7 is affordable: first the pumpkins for the cactus seeds after it, made here
			# on the 12x12 field (6,900 in ~5 s) instead of in a 16x16 round later (~20 s with
			# the carrots for its seeds)
			carrots_for(cells * 2 * LVL_M[num_unlocked(U_PK)])
			pumpkin_round(e7 + 10000)
	elif item == I_WS and num_unlocked(U_CAC) == 0:
		weird_round(amount)
	elif item == I_CAC or item == I_WS:
		pc = 2 * LVL_M[num_unlocked(U_CAC)]
		while num_items(I_PK) < cells * pc:
			farm(I_PK, cells * pc)
		# from Mazes 3 on, cactus rounds also make weird substance (an extra pass over 1 cell in 5) until
		# WSB is banked, so the last maze needs no weird round of its own
		w = item == I_WS or (num_unlocked(Unlocks.Mazes) >= 3 and num_items(I_WS) < 60000)
		R = 1
		if (not w or (num_unlocked(U_CAC) >= 3 and num_items(I_WS) >= 80)):
			# every round this purchase needs, with the drones staying out between them
			b = bd_cells_n()
			y = b * b * LVL_M[num_unlocked(U_CAC)]
			if num_unlocked(U_CAC) >= 3:
				amount = cac_need(amount, w)
			pcap = (num_items(I_PWR) - 100) // drones()
			if drones() >= 16 and num_items(I_PWR) >= 220:
				pcap = 999
			wcap = num_items(I_WS) // (2 * drones())
			if w:
				wcap = 999
			R = min((amount - num_items(I_CAC) + y - 1) // y, num_items(I_PK) // (b * pc), pcap, wcap)
			if R < 1:
				R = 1
		cactus_round(w, R)
	elif item == I_GOLD:
		global SUN_MZ_DONE
		n = get_world_size()
		m = LVL_M[num_unlocked(Unlocks.Mazes)]
		cost = n * m
		finds = (amount - num_items(I_GOLD) + n * n * m - 1) // (n * n * m)
		if max_drones() > 1:
			finds += 1
		s_need = min(finds, 300) * cost
		if max_drones() == 1 and num_unlocked(U_SUN) > 0 and num_items(I_PWR) < 60:
			power_round()
		if num_items(I_WS) < s_need:
			if n == 8 and max_drones() == 2 and num_unlocked(U_SUN) > 0 and num_items(I_PWR) < 2 * (min(finds, 600) * 0.22 + 12):
				# one weird lap only; what it leaves short is made by the power round
				global WS_L0
				global SUN_RT
				WS_L0 = True
				farm(I_WS, s_need)
				WS_L0 = False
				k = s_need - num_items(I_WS)
				if k > 0:
					k = (k + 24) // 25 + 0
					SUN_RT = (SUN_RTC[0][:min(12, (k + 1) // 2)], SUN_RTC[1][:min(12, k // 2)])
					power_round()
					SUN_RT = None
			else:
				farm(I_WS, s_need)
		else:
			# the maze drones spend about one power a second each: make sure it lasts the round
			pw = min(max_drones(), n * n) * (min(finds, 600) * 0.22 + 12)
			if MZ_BUY > 0:
				f1 = (MZ_BUY - num_items(I_GOLD)) // (n * n * m) + 1
				pw = min(max_drones(), n * n) * (f1 * 0.22 + 12) + 2 * min(max_drones(), n * n) * ((finds - f1) * 0.22 + 12)
			if max_drones() == 1:
				pw = max(pw, 60)
			pw_chk = pw
			if num_unlocked(Unlocks.Mazes) >= 4:
				global MZ_RACE
				MZ_RACE = 9
				pw_chk = pw * 0.7
			if n == 8 and max_drones() == 2:
				pw_chk = 25
			if num_unlocked(U_SUN) and num_items(I_PWR) < pw_chk:
				global SUN_TARGET
				global SUN_MZ
				if num_unlocked(Unlocks.Mazes) >= 4:
					SUN_TARGET = pw * 0.7
					if not MZ_BUY:
						SUN_MZ = mz_prep(amount)
				elif n == 12 and max_drones() == 4:
					SUN_MZ = mz_prep(amount)
				power_round()
				SUN_TARGET = 0
				SUN_MZ = None
			if SUN_MZ_DONE:
				SUN_MZ_DONE = False
			else:
				maze_round(n, amount)
	elif item == I_BONE:
		DINO_GOAL = amount
		ac = 2 * LVL_M[num_unlocked(Unlocks.Dinosaurs)] * get_world_size() * get_world_size()
		if num_items(I_CAC) < ac:
			farm(I_CAC, ac)
		else:
			dino_round()
	else:
		mixed_round(({I_HAY: 100}, {}))


def cac_need(amount, w):
	# cactus for every Dinosaurs and Mazes level up to 5, the snake's apples and (w) the weird
	# substance the rounds make
	a2 = 16384
	dl = num_unlocked(Unlocks.Dinosaurs)
	cc = get_cost(Unlocks.Dinosaurs)[I_CAC]
	while dl < 5:
		a2 += cc
		cc = cc * 6
		dl += 1
	ml = num_unlocked(Unlocks.Mazes)
	mc = get_cost(Unlocks.Mazes)[I_CAC]
	while ml < 5:
		a2 += mc
		mc = mc * 6
		ml += 1
	if w:
		a2 += 68000
	return max(amount, a2)


def add_cost(need, u):
	cost = get_cost(u)
	for it in cost:
		if it in need:
			need[it] += cost[it]
		else:
			need[it] = cost[it]


def set_need(plan, i):
	c0 = get_cost(plan[i][0])
	look = {}
	for it in c0:
		look[it] = c0[it]
	lp = len(plan)
	if i + 1 < lp:
		add_cost(look, plan[i + 1][0])
		if i + 2 < lp:
			add_cost(look, plan[i + 2][0])
	if num_unlocked(U_POLY):
		return (c0, look, c0)
	cur = {}
	for it in c0:
		cur[it] = c0[it]
	return (with_seeds(cur), with_seeds(look), c0)


def with_seeds(need):
	if num_unlocked(U_POLY):
		return need
	if I_CAR in need:
		seeds = need[I_CAR] // (LVL_M[num_unlocked(U_CAR)] * 10)
		if I_WOOD in need:
			need[I_WOOD] += seeds
		else:
			need[I_WOOD] = seeds
		if I_HAY in need:
			need[I_HAY] += seeds
		else:
			need[I_HAY] = seeds
	return need


def run_plan(plan):
	global P_PLAN
	P_PLAN = plan
	_i0 = 0
	if num_unlocked(U_SUN):
		_i0 = 16
	for i in range(_i0, len(plan)):
		u, _lvl = plan[i]
		while num_unlocked(u) < _lvl:
			if unlock(u):
				continue
			_uc = get_cost(u)
			item = None
			_amt = 0
			for _it in _uc:
				_cv = _uc[_it]
				if num_items(_it) < _cv:
					item = _it
					_amt = _cv
					break
			if item in RP_MIX:
				power_check()
				mixed_round(set_need(plan, i), i)
			elif item == I_WS:
				if not num_unlocked(U_CAC):
					power_check()
					g = _amt
					if u == Unlocks.Mazes:
						if not num_unlocked(u):
							if i + 2 < len(plan):
								if U_MF in (plan[i + 1][0], plan[i + 2][0]):
									n = get_world_size()
									g += ((get_cost(U_MF)[I_GOLD] - num_items(I_GOLD) + n * n - 1) // (n * n)) * n - 58
					weird_round(g)
				else:
					farm(item, _amt)
			elif item == I_GOLD:
				_do_mz5 = False
				if u == U_MF:
					if i + 1 < len(plan):
						if plan[i + 1][0] == U_MF:
							if num_unlocked(U_MF) >= 2:
								_do_mz5 = True
				if _do_mz5:
					global MZ_BUY
					global MZ_SPENT
					MZ_BUY = _amt
					MZ_SPENT = _amt
					global MZ_CNT
					global MZ_PAR
					global MZ_ORD
					MZ_CNT = None
					MZ_PAR = None
					MZ_ORD = None
					global MZ_LAZY
					MZ_LAZY = False
					farm(item, _amt * 5)
					MZ_BUY = 0
					MZ_SPENT = 0
				else:
					farm(item, _amt)
			else:
				farm(item, _amt)


PLAN = (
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

run_plan(PLAN)