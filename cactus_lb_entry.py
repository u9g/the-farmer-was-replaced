WDT = 0.0390625
NSIG = 63

def xcasw(d, up):
	w = measure(d)
	while w == None:
		w = measure(d)
	t = get_time() + 0.05
	while get_time() < t:
		q = 0
	w = measure(d)
	if up:
		if measure() > w:
			swap(d)
	elif measure() < w:
		swap(d)


def xcasq(d, up):
	w = measure(d)
	while w == None:
		w = measure(d)
	if up:
		if measure() <= w:
			return
	elif measure() >= w:
		return
	t = get_time() + 0.05
	while get_time() < t:
		q = 0
	w = measure(d)
	if up:
		if measure() > w:
			swap(d)
	elif measure() < w:
		swap(d)


def xcas(d, up):
	w = measure(d)
	while w == None:
		w = measure(d)
	if up:
		if measure() > w:
			swap(d)
	elif measure() < w:
		swap(d)


PD = False


def pkA(x, y):
	global PD
	plant(Entities.Cactus)
	if PD:
		swap(x)
		plant(Entities.Cactus)
		PD = False
	swap(y)
	plant(Entities.Cactus)


def pkB(x):
	global PD
	plant(Entities.Cactus)
	if PD:
		if measure() <= 3:
			swap(West)
			plant(Entities.Cactus)
			swap(x)
			plant(Entities.Cactus)
			PD = False
			move(North)
			plant(Entities.Cactus)
			move(West)
			return
		swap(x)
		plant(Entities.Cactus)
		PD = False
	v = measure()
	if v >= 6:
		swap(North)
		plant(Entities.Cactus)
		move(West)
		plant(Entities.Cactus)
		move(North)
	elif v <= 3:
		swap(West)
		plant(Entities.Cactus)
		move(North)
		plant(Entities.Cactus)
		move(West)
	else:
		move(West)
		plant(Entities.Cactus)
		move(North)
		PD = True


def pkC(x):
	global PD
	plant(Entities.Cactus)
	if PD:
		if measure() >= 6:
			swap(East)
			plant(Entities.Cactus)
			swap(x)
			plant(Entities.Cactus)
			PD = False
			move(South)
			plant(Entities.Cactus)
			move(East)
			return
		swap(x)
		plant(Entities.Cactus)
		PD = False
	v = measure()
	if v <= 3:
		swap(South)
		plant(Entities.Cactus)
		move(East)
		plant(Entities.Cactus)
		move(South)
	elif v >= 6:
		swap(East)
		plant(Entities.Cactus)
		move(South)
		plant(Entities.Cactus)
		move(East)
	else:
		move(East)
		plant(Entities.Cactus)
		move(South)
		PD = True


SP = (0, 0, 0, 2, 3, 4, 4, 5, 6, 7, 7, 8, 9, 10, 10, 11, 12, 13, 13, 14, 15, 16, 16, 17, 18, 19, 20, 20, 21, 22)


def hlp(FS, d1, d2, j, lo, e):
	while j < lo:
		move(d1)
		move(d2)
		j += 1
	while j < e:
		FS[j]()
		move(d1)
		move(d2)
		j += 1
	FS[e]()


def own(FS, d1, d2, j, e, DL):
	DL -= 0.09
	while j < e:
		r = e - j
		if r >= 2 and get_time() + 0.09 * r > DL:
			a = SP[r + 1]
			h = spawn_drone(hlp, FS, d1, d2, j, j + a, e)
			if h:
				e = j + a - 1
		FS[j]()
		move(d1)
		move(d2)
		j += 1
	FS[e]()



def fsS_NE():
	while True:
		v = measure()
		a = measure(North)
		b = measure(East)
		if not a != None != b:
			continue
		while not a >= v <= b:
			if b < a:
				swap(East)
			else:
				swap(North)
			v = measure()
			a = measure(North)
			b = measure(East)
		a = measure(South)
		if a == None:
			continue
		if a <= v:
			return
		swap(South)
		break
	while True:
		v = measure()
		a = measure(North)
		b = measure(East)
		while not a >= v <= b:
			if b < a:
				swap(East)
			else:
				swap(North)
			v = measure()
			a = measure(North)
			b = measure(East)
		a = measure(South)
		if a <= v:
			return
		swap(South)


def fsSW_E():
	while True:
		v = measure()
		a = measure(South)
		b = measure(West)
		if not a != None != b:
			continue
		while not a <= v >= b:
			if b > a:
				swap(West)
			else:
				swap(South)
			v = measure()
			a = measure(South)
			b = measure(West)
		a = measure(East)
		if a == None:
			continue
		if a >= v:
			return
		swap(East)
		break
	while True:
		v = measure()
		a = measure(South)
		b = measure(West)
		while not a <= v >= b:
			if b > a:
				swap(West)
			else:
				swap(South)
			v = measure()
			a = measure(South)
			b = measure(West)
		a = measure(East)
		if a >= v:
			return
		swap(East)


def fsSW_N():
	while True:
		v = measure()
		a = measure(South)
		b = measure(West)
		if not a != None != b:
			continue
		while not a <= v >= b:
			if b > a:
				swap(West)
			else:
				swap(South)
			v = measure()
			a = measure(South)
			b = measure(West)
		a = measure(North)
		if a == None:
			continue
		if a >= v:
			return
		swap(North)
		break
	while True:
		v = measure()
		a = measure(South)
		b = measure(West)
		while not a <= v >= b:
			if b > a:
				swap(West)
			else:
				swap(South)
			v = measure()
			a = measure(South)
			b = measure(West)
		a = measure(North)
		if a >= v:
			return
		swap(North)


def fSW_NE():
	v = measure()
	s = measure(South)
	w = measure(West)
	a = measure(North)
	b = measure(East)
	if not s <= v >= w:
		if not a < v > b:
			if w > s:
				swap(West)
				q = w
				w = v
				v = q
			else:
				swap(South)
				q = s
				s = v
				v = q
	while not a >= v <= b:
		if b < a:
			swap(East)
			q = b
			b = v
			v = q
		else:
			swap(North)
			q = a
			a = v
			v = q
		if not s <= v >= w:
			if w > s:
				swap(West)
				q = w
				w = v
				v = q
			else:
				swap(South)
				q = s
				s = v
				v = q


def fsSW_NE_t(td):
	h = 0
	f = 1
	while True:
		v = measure()
		s = measure(South)
		w = measure(West)
		a = measure(North)
		b = measure(East)
		if not (s != None != w and a != None != b):
			continue
		if not s <= v >= w:
			if not a < v > b:
				while not s <= v >= w:
					if w > s:
						swap(West)
						if (td == West and f) or td == None:
							h = 1
					else:
						swap(South)
						if (td == South and f) or td == None:
							h = 1
					f = 0
					v = measure()
					s = measure(South)
					w = measure(West)
				a = measure(North)
				b = measure(East)
		if a >= v <= b:
			return h
		if b < a:
			swap(East)
			if (td == East and f) or td == None:
				h = 1
		else:
			swap(North)
			if (td == North and f) or td == None:
				h = 1
		f = 0
		break
	while True:
		v = measure()
		s = measure(South)
		w = measure(West)
		if not s <= v >= w:
			while not s <= v >= w:
				if w > s:
					swap(West)
					if td == None:
						h = 1
				else:
					swap(South)
					if td == None:
						h = 1
				v = measure()
				s = measure(South)
				w = measure(West)
		a = measure(North)
		b = measure(East)
		if a >= v <= b:
			return h
		if b < a:
			swap(East)
			if td == None:
				h = 1
		else:
			swap(North)
			if td == None:
				h = 1


def fsSW_NE():
	while True:
		v = measure()
		s = measure(South)
		w = measure(West)
		a = measure(North)
		b = measure(East)
		if not (s != None != w and a != None != b):
			continue
		if not s <= v >= w:
			if not a < v > b:
				while not s <= v >= w:
					if w > s:
						swap(West)
					else:
						swap(South)
					v = measure()
					s = measure(South)
					w = measure(West)
				a = measure(North)
				b = measure(East)
		if a >= v <= b:
			return
		if b < a:
			swap(East)
		else:
			swap(North)
		break
	while True:
		v = measure()
		a = measure(South)
		b = measure(West)
		while not a <= v >= b:
			if b > a:
				swap(West)
			else:
				swap(South)
			v = measure()
			a = measure(South)
			b = measure(West)
		a = measure(North)
		b = measure(East)
		if a >= v <= b:
			return
		if b < a:
			swap(East)
		else:
			swap(North)


def fsW_NE():
	while True:
		v = measure()
		a = measure(North)
		b = measure(East)
		if not a != None != b:
			continue
		while not a >= v <= b:
			if b < a:
				swap(East)
			else:
				swap(North)
			v = measure()
			a = measure(North)
			b = measure(East)
		a = measure(West)
		if a == None:
			continue
		if a <= v:
			return
		swap(West)
		break
	while True:
		v = measure()
		a = measure(North)
		b = measure(East)
		while not a >= v <= b:
			if b < a:
				swap(East)
			else:
				swap(North)
			v = measure()
			a = measure(North)
			b = measure(East)
		a = measure(West)
		if a <= v:
			return
		swap(West)



def xcas_s(d, up):
	while measure() == None:
		q = 0
	while measure(d) == None:
		q = 0
	if up:
		if measure() > measure(d):
			swap(d)
	elif measure() < measure(d):
		swap(d)

def xcasw_s(d, up):
	while measure() == None:
		q = 0
	while measure(d) == None:
		q = 0
	t = get_time() + 0.05
	while get_time() < t:
		q = 0
	if up:
		if measure() > measure(d):
			swap(d)
	elif measure() < measure(d):
		swap(d)

def fsaSW_NE():
	while True:
		v = measure()
		s = measure(South)
		w = measure(West)
		a = measure(North)
		b = measure(East)
		if v == None or not (s != None != w and a != None != b):
			continue
		if not s <= v >= w:
			if not a < v > b:
				while not s <= v >= w:
					if w > s:
						swap(West)
					else:
						swap(South)
					v = measure()
					s = measure(South)
					w = measure(West)
				a = measure(North)
				b = measure(East)
		if a >= v <= b:
			return
		if b < a:
			swap(East)
		else:
			swap(North)
		break
	while True:
		v = measure()
		a = measure(South)
		b = measure(West)
		while not a <= v >= b:
			if b > a:
				swap(West)
			else:
				swap(South)
			v = measure()
			a = measure(South)
			b = measure(West)
		a = measure(North)
		b = measure(East)
		if a >= v <= b:
			return
		if b < a:
			swap(East)
		else:
			swap(North)


def fsaS_NE():
	while measure() == None:
		q = 0
	fsS_NE()

def fsaSW_E():
	while measure() == None:
		q = 0
	fsSW_E()

def fsaSW_N():
	while measure() == None:
		q = 0
	fsSW_N()

def fsaW_NE():
	while measure() == None:
		q = 0
	fsW_NE()


def faSW_NE():
	v = measure()
	while v == None:
		v = measure()
	s = measure(South)
	while s == None:
		s = measure(South)
	w = measure(West)
	while w == None:
		w = measure(West)
	a = measure(North)
	while a == None:
		a = measure(North)
	b = measure(East)
	while b == None:
		b = measure(East)
	if not s <= v >= w:
		if not a < v > b:
			if w > s:
				swap(West)
				q = w
				w = v
				v = q
			else:
				swap(South)
				q = s
				s = v
				v = q
	while not a >= v <= b:
		if b < a:
			swap(East)
			q = b
			b = v
			v = q
		else:
			swap(North)
			q = a
			a = v
			v = q
		if not s <= v >= w:
			if w > s:
				swap(West)
				q = w
				w = v
				v = q
			else:
				swap(South)
				q = s
				s = v
				v = q


def xcas_u(d):
	v = measure()
	while v == None:
		v = measure()
	w = measure(d)
	while w == None:
		w = measure(d)
	if v > w:
		swap(d)

def xcas_d(d):
	v = measure()
	while v == None:
		v = measure()
	w = measure(d)
	while w == None:
		w = measure(d)
	if v < w:
		swap(d)

def w0():
	def w22():
		def w28():
			def w27():
				def w6():
					move(South)
					move(South)
					move(South)
					move(South)
					def w11():
						move(East)
						move(East)
						move(East)
						move(East)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						move(South)
						till()
						plant(Entities.Cactus)
						move(South)
						move(South)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(South)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(West)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						move(South)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(West)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						tl = get_time()
						move(North)
						fsSW_NE()
						move(West)
						move(North)
						i_v = measure()
						while i_v == None:
							i_v = measure()
						i_s = measure(South)
						while i_s == None:
							i_s = measure(South)
						if i_s > i_v:
							swap(South)
							i_q = i_s
							i_s = i_v
							i_v = i_q
						i_a = measure(North)
						while i_a == None:
							i_a = measure(North)
						i_b = measure(East)
						while i_b == None:
							i_b = measure(East)
						while not i_a >= i_v <= i_b:
							if i_b < i_a:
								swap(East)
								i_q = i_b
								i_b = i_v
								i_v = i_q
							else:
								swap(North)
								i_q = i_a
								i_a = i_v
								i_v = i_q
							if i_s > i_v:
								swap(South)
								i_q = i_s
								i_s = i_v
								i_v = i_q
						move(North)
						move(North)
						move(North)
						move(North)
						v3 = measure()
						while v3 == None:
							v3 = measure()
						v2 = measure(West)
						while v2 == None:
							v2 = measure(West)
						x6 = measure(East)
						while x6 == None:
							x6 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x6 = measure(East)
						if x6 < v3:
							swap(East)
							v3 = measure()
							x6 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
						move(West)
						v1 = measure(South)
						while v1 == None:
							v1 = measure(South)
						x5 = measure(North)
						while x5 == None:
							x5 = measure(North)
						if not x5 >= v2 <= v3:
							if v3 < x5:
								swap(East)
								q = v3
								v3 = v2
								v2 = q
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
						while v1 > v2:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
							if not x5 >= v2 <= v3:
								if v3 < x5:
									swap(East)
									q = v3
									v3 = v2
									v2 = q
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
						move(South)
						v0 = measure(South)
						while v0 == None:
							v0 = measure(South)
						if v0 > v1:
							swap(South)
							q = v0
							v0 = v1
							v1 = q
						if v2 < v1:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
							if v0 > v1:
								swap(South)
								q = v0
								v0 = v1
								v1 = q
						move(South)
						x4 = measure(South)
						while x4 == None:
							x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
						if v1 < v0:
							swap(North)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(South)
							if x4 > v0:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						cur = 0
						while True:
							d0 = x4 > v0 or v0 > v1
							d1 = v0 > v1 or v1 > v2
							d2 = v1 > v2 or v2 > x5 or v2 > v3
							d3 = v2 > v3 or v3 > x6
							if cur == 0:
								if d1:
									move(North)
									cur = 1
								elif d2:
									move(North)
									move(North)
									cur = 2
								elif d3:
									move(East)
									move(North)
									move(North)
									cur = 3
								elif d0:
									q = 0
								else:
									break
							elif cur == 1:
								if d0:
									move(South)
									cur = 0
								elif d2:
									move(North)
									cur = 2
								elif d3:
									move(East)
									move(North)
									cur = 3
								elif d1:
									q = 0
								else:
									break
							elif cur == 2:
								if d1:
									move(South)
									cur = 1
								elif d3:
									move(East)
									cur = 3
								elif d0:
									move(South)
									move(South)
									cur = 0
								elif d2:
									q = 0
								else:
									break
							elif cur == 3:
								if d2:
									move(West)
									cur = 2
								elif d1:
									move(West)
									move(South)
									cur = 1
								elif d0:
									move(West)
									move(South)
									move(South)
									cur = 0
								elif d3:
									q = 0
								else:
									break
							if cur == 0:
								x4 = measure(South)
								if x4 > v0:
									swap(South)
									v0 = measure()
									x4 = measure(South)
								if v1 < v0:
									swap(North)
									q = v1
									v1 = v0
									v0 = q
									x4 = measure(South)
									if x4 > v0:
										swap(South)
										v0 = measure()
										x4 = measure(South)
							elif cur == 1:
								if v0 > v1:
									swap(South)
									q = v0
									v0 = v1
									v1 = q
								if v2 < v1:
									swap(North)
									q = v2
									v2 = v1
									v1 = q
									if v0 > v1:
										swap(South)
										q = v0
										v0 = v1
										v1 = q
							elif cur == 2:
								x5 = measure(North)
								if not x5 >= v2 <= v3:
									if v3 < x5:
										swap(East)
										q = v3
										v3 = v2
										v2 = q
									else:
										swap(North)
										v2 = measure()
										x5 = measure(North)
								while v1 > v2:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
									x5 = measure(North)
									if not x5 >= v2 <= v3:
										if v3 < x5:
											swap(East)
											q = v3
											v3 = v2
											v2 = q
										else:
											swap(North)
											v2 = measure()
											x5 = measure(North)
							elif cur == 3:
								x6 = measure(East)
								if v2 > v3:
									swap(West)
									q = v2
									v2 = v3
									v3 = q
									x6 = measure(East)
								if x6 < v3:
									swap(East)
									v3 = measure()
									x6 = measure(East)
									if v2 > v3:
										swap(West)
										q = v2
										v2 = v3
										v3 = q
						if cur == 0:
							move(East)
							move(East)
							move(North)
						elif cur == 1:
							move(East)
							move(East)
						elif cur == 2:
							move(East)
							move(East)
							move(South)
						else:
							move(East)
							move(South)
						i_v = measure()
						while i_v == None:
							i_v = measure()
						i_s = measure(South)
						while i_s == None:
							i_s = measure(South)
						if i_s > i_v:
							swap(South)
							i_q = i_s
							i_s = i_v
							i_v = i_q
						i_a = measure(North)
						while i_a == None:
							i_a = measure(North)
						i_b = measure(East)
						while i_b == None:
							i_b = measure(East)
						while not i_a >= i_v <= i_b:
							if i_b < i_a:
								swap(East)
								i_q = i_b
								i_b = i_v
								i_v = i_q
							else:
								swap(North)
								i_q = i_a
								i_a = i_v
								i_v = i_q
							if i_s > i_v:
								swap(South)
								i_q = i_s
								i_s = i_v
								i_v = i_q
						move(East)
						move(South)
						fSW_NE()
						move(East)
						move(South)
						fsSW_NE()
						e = tl + 0.9345
						P = []
						if get_time() < e:
							move(East)
							if get_time() < e:
								move(East)
								if get_time() < e:
									move(South)
								else:
									P.append((South,))
							else:
								P.append((East, South,))
						else:
							P.append((East, East, South,))
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
						if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
							if get_entity_type() == Entities.Cactus:
								harvest()
							else:
								use_item(Items.Water)
						else:
							use_item(Items.Water)
						for q in P:
							for d in q:
								move(d)
						hb = 0
						while num_items(Items.Cactus) <= 0:
							hb = get_time()
						plant(Entities.Cactus)
						move(West)
						plant(Entities.Cactus)
						swap(South)
						pkB(None)
						pkB(East)
						pkB(East)
						pkA(East, North)
						move(West)
						move(North)
						plant(Entities.Cactus)
						move(West)
						plant(Entities.Cactus)
						swap(North)
						plant(Entities.Cactus)
						move(South)
						plant(Entities.Cactus)
						move(South)
						plant(Entities.Cactus)
						swap(South)
						plant(Entities.Cactus)
						tl = get_time()
						if hb == 0:
							if use_item(Items.Water, 4):
								tl = get_time() - 0.0988
						move(South)
						xcas(East, 1)
						move(North)
						move(East)
						move(North)
						move(North)
						v3 = measure()
						v2 = measure(West)
						while v2 == None:
							v2 = measure(West)
						x6 = measure(East)
						while x6 == None:
							x6 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x6 = measure(East)
						if x6 < v3:
							swap(East)
							v3 = measure()
							x6 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
						move(West)
						v1 = measure(South)
						while v1 == None:
							v1 = measure(South)
						x5 = measure(North)
						while x5 == None:
							x5 = measure(North)
						if not x5 >= v2 <= v3:
							if v3 < x5:
								swap(East)
								q = v3
								v3 = v2
								v2 = q
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
						while v1 > v2:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
							if not x5 >= v2 <= v3:
								if v3 < x5:
									swap(East)
									q = v3
									v3 = v2
									v2 = q
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
						move(South)
						v0 = measure(South)
						while v0 == None:
							v0 = measure(South)
						if v0 > v1:
							swap(South)
							q = v0
							v0 = v1
							v1 = q
						if v2 < v1:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
							if v0 > v1:
								swap(South)
								q = v0
								v0 = v1
								v1 = q
						move(South)
						x4 = measure(South)
						while x4 == None:
							x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
						if v1 < v0:
							swap(North)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(South)
							if x4 > v0:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						cur = 0
						while True:
							d0 = x4 > v0 or v0 > v1
							d1 = v0 > v1 or v1 > v2
							d2 = v1 > v2 or v2 > x5 or v2 > v3
							d3 = v2 > v3 or v3 > x6
							if cur == 0:
								if d1:
									move(North)
									cur = 1
								elif d2:
									move(North)
									move(North)
									cur = 2
								elif d3:
									move(East)
									move(North)
									move(North)
									cur = 3
								elif d0:
									q = 0
								else:
									break
							elif cur == 1:
								if d0:
									move(South)
									cur = 0
								elif d2:
									move(North)
									cur = 2
								elif d3:
									move(East)
									move(North)
									cur = 3
								elif d1:
									q = 0
								else:
									break
							elif cur == 2:
								if d1:
									move(South)
									cur = 1
								elif d3:
									move(East)
									cur = 3
								elif d0:
									move(South)
									move(South)
									cur = 0
								elif d2:
									q = 0
								else:
									break
							elif cur == 3:
								if d2:
									move(West)
									cur = 2
								elif d1:
									move(West)
									move(South)
									cur = 1
								elif d0:
									move(West)
									move(South)
									move(South)
									cur = 0
								elif d3:
									q = 0
								else:
									break
							if cur == 0:
								x4 = measure(South)
								if x4 > v0:
									swap(South)
									v0 = measure()
									x4 = measure(South)
								if v1 < v0:
									swap(North)
									q = v1
									v1 = v0
									v0 = q
									x4 = measure(South)
									if x4 > v0:
										swap(South)
										v0 = measure()
										x4 = measure(South)
							elif cur == 1:
								if v0 > v1:
									swap(South)
									q = v0
									v0 = v1
									v1 = q
								if v2 < v1:
									swap(North)
									q = v2
									v2 = v1
									v1 = q
									if v0 > v1:
										swap(South)
										q = v0
										v0 = v1
										v1 = q
							elif cur == 2:
								x5 = measure(North)
								if not x5 >= v2 <= v3:
									if v3 < x5:
										swap(East)
										q = v3
										v3 = v2
										v2 = q
									else:
										swap(North)
										v2 = measure()
										x5 = measure(North)
								while v1 > v2:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
									x5 = measure(North)
									if not x5 >= v2 <= v3:
										if v3 < x5:
											swap(East)
											q = v3
											v3 = v2
											v2 = q
										else:
											swap(North)
											v2 = measure()
											x5 = measure(North)
							elif cur == 3:
								x6 = measure(East)
								if v2 > v3:
									swap(West)
									q = v2
									v2 = v3
									v3 = q
									x6 = measure(East)
								if x6 < v3:
									swap(East)
									v3 = measure()
									x6 = measure(East)
									if v2 > v3:
										swap(West)
										q = v2
										v2 = v3
										v3 = q
						if cur == 0:
							move(East)
							move(East)
							move(North)
						elif cur == 1:
							move(East)
							move(East)
						elif cur == 2:
							move(East)
							move(East)
							move(South)
						else:
							move(East)
							move(South)
						fsS_NE()
						move(East)
						move(South)
						fSW_NE()
						move(East)
						move(South)
						fSW_NE()
						move(East)
						move(South)
						fsSW_NE()
						if tl + 0.9676 > hb + 2.50:
							wuT = tl + 0.9676
							while get_time() < wuT:
								q = 0
					spawn_drone(w11)
					till()
					plant(Entities.Cactus)
					move(East)
					move(East)
					move(South)
					move(South)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					move(South)
					move(South)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					move(East)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(South)
					move(South)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					move(North)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					move(South)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					tl = get_time()
					move(North)
					fsSW_NE()
					move(East)
					move(South)
					fSW_NE()
					move(East)
					move(South)
					fSW_NE()
					move(East)
					move(South)
					faSW_NE()
					move(East)
					move(South)
					fSW_NE()
					move(East)
					move(South)
					fSW_NE()
					move(East)
					move(South)
					fSW_NE()
					move(East)
					move(South)
					fsSW_NE()
					e = tl + 0.9345
					P = []
					if get_time() < e:
						move(West)
					else:
						P.append((West,))
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
					if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
						if get_entity_type() == Entities.Cactus:
							harvest()
						else:
							use_item(Items.Water)
					else:
						use_item(Items.Water)
					for q in P:
						for d in q:
							move(d)
					hb = 0
					while num_items(Items.Cactus) <= 0:
						hb = get_time()
					plant(Entities.Cactus)
					move(North)
					pkB(None)
					pkB(East)
					pkB(East)
					pkB(East)
					pkB(East)
					pkB(East)
					pkB(East)
					pkA(East, North)
					move(West)
					tw = 0
					if hb == 0:
						tw = use_item(Items.Water, 4)
					plant(Entities.Cactus)
					move(North)
					plant(Entities.Cactus)
					tl = get_time()
					if use_item(Items.Fertilizer):
						if tw:
							tl = get_time() - 0.1940
						else:
							tl = get_time() - 0.0988
					DL = tl + 0.9676
					if DL < hb + 2.58:
						DL = hb + 2.58
					TFS = (fsS_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
					if get_time() + 0.8100 > DL and spawn_drone(hlp, TFS, East, South, 0, 7, 8):
						own(TFS, East, South, 0, 6, DL)
					else:
						fsS_NE()
						move(East)
						move(South)
						if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, East, South, 1, 7, 8):
							own(TFS, East, South, 1, 6, DL)
						else:
							fSW_NE()
							move(East)
							move(South)
							if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, East, South, 2, 7, 8):
								own(TFS, East, South, 2, 6, DL)
							else:
								fSW_NE()
								move(East)
								move(South)
								if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, East, South, 3, 7, 8):
									own(TFS, East, South, 3, 6, DL)
								else:
									fSW_NE()
									move(East)
									move(South)
									if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, East, South, 4, 8, 8):
										own(TFS, East, South, 4, 7, DL)
									else:
										fSW_NE()
										move(East)
										move(South)
										if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, East, South, 5, 8, 8):
											own(TFS, East, South, 5, 7, DL)
										else:
											fSW_NE()
											move(East)
											move(South)
											if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, East, South, 6, 8, 8):
												own(TFS, East, South, 6, 7, DL)
											else:
												fSW_NE()
												move(East)
												move(South)
												fSW_NE()
												move(East)
												move(South)
												fsSW_NE()
					if tl + 0.9676 > hb + 2.50:
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
				spawn_drone(w6)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				xcas_u(North)
				if measure() > measure(East):
					swap(East)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				move(West)
				xcas_u(East)
				xcas_u(North)
				move(East)
				xcas_d(South)
				move(East)
				move(South)
				v0 = measure()
				while v0 == None:
					v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(East)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(East)
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				v3 = measure(North)
				while v3 == None:
					v3 = measure(North)
				while True:
					if v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(North)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(South)
				x6 = measure(South)
				while x6 == None:
					x6 = measure(South)
				x4 = measure(West)
				while x4 == None:
					x4 = measure(West)
				if not x6 <= v1 >= x4:
					if x4 > x6:
						swap(West)
						v1 = measure()
						x4 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x6 = measure(South)
				while v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
					x6 = measure(South)
					x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
				move(North)
				if not v1 <= v2 >= v0:
					if v0 > v1:
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					else:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
				while v3 < v2:
					swap(North)
					q = v3
					v3 = v2
					v2 = q
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
				move(North)
				x7 = measure(North)
				while x7 == None:
					x7 = measure(North)
				if v2 > v3:
					swap(South)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(North)
				if x7 < v3:
					swap(North)
					v3 = measure()
					x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x6 > v1 or x4 > v1 or v1 > v2
					d2 = v1 > v2 or v0 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(East)
							cur = 2
						elif d1:
							move(East)
							move(South)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(North)
							cur = 2
						elif d0:
							move(West)
							move(North)
							cur = 0
						elif d3:
							move(North)
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d0:
							move(West)
							cur = 0
						elif d1:
							move(South)
							cur = 1
						elif d3:
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(South)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d1:
							move(South)
							move(South)
							cur = 1
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(East)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x6 = measure(South)
						x4 = measure(West)
						if not x6 <= v1 >= x4:
							if x4 > x6:
								swap(West)
								v1 = measure()
								x4 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x6 = measure(South)
						while v2 < v1:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
							x6 = measure(South)
							x4 = measure(West)
							if not x6 <= v1 >= x4:
								if x4 > x6:
									swap(West)
									v1 = measure()
									x4 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x6 = measure(South)
					elif cur == 2:
						if not v1 <= v2 >= v0:
							if v0 > v1:
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							else:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
						while v3 < v2:
							swap(North)
							q = v3
							v3 = v2
							v2 = q
							if not v1 <= v2 >= v0:
								if v0 > v1:
									swap(West)
									q = v0
									v0 = v2
									v2 = q
								else:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(North)
						if v2 > v3:
							swap(South)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(North)
						if x7 < v3:
							swap(North)
							v3 = measure()
							x7 = measure(North)
							if v2 > v3:
								swap(South)
								q = v2
								v2 = v3
								v3 = q
				if cur == 1:
					move(North)
					move(North)
					move(North)
				elif cur == 2:
					move(North)
					move(North)
				elif cur == 3:
					move(North)
				else:
					move(East)
					move(North)
					move(North)
				xcas_d(West)
				move(West)
				xcas_u(North)
				move(North)
				xcas_d(West)
				move(West)
				xcas_u(North)
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(North)
					else:
						P.append((North,))
				else:
					P.append((West, North,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				plant(Entities.Cactus)
				swap(South)
				plant(Entities.Cactus)
				move(South)
				move(South)
				plant(Entities.Cactus)
				swap(South)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				tw = 0
				if hb == 0:
					if use_item(Items.Water, 4):
						tw = 1
				plant(Entities.Cactus)
				tl = get_time()
				if tw:
					tl = tl - 0.0988
				if measure() < measure(South):
					swap(South)
				xcas(West, 0)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(East)
				move(South)
				v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(East)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(East)
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				v3 = measure(North)
				while v3 == None:
					v3 = measure(North)
				while True:
					if v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(North)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(South)
				x6 = measure(South)
				while x6 == None:
					x6 = measure(South)
				x4 = measure(West)
				if not x6 <= v1 >= x4:
					if x4 > x6:
						swap(West)
						v1 = measure()
						x4 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x6 = measure(South)
				while v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
					x6 = measure(South)
					x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
				move(North)
				if not v1 <= v2 >= v0:
					if v0 > v1:
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					else:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
				while v3 < v2:
					swap(North)
					q = v3
					v3 = v2
					v2 = q
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
				move(North)
				x7 = measure(North)
				while x7 == None:
					x7 = measure(North)
				if v2 > v3:
					swap(South)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(North)
				if x7 < v3:
					swap(North)
					v3 = measure()
					x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x6 > v1 or x4 > v1 or v1 > v2
					d2 = v1 > v2 or v0 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(East)
							cur = 2
						elif d1:
							move(East)
							move(South)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(North)
							cur = 2
						elif d0:
							move(West)
							move(North)
							cur = 0
						elif d3:
							move(North)
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d0:
							move(West)
							cur = 0
						elif d1:
							move(South)
							cur = 1
						elif d3:
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(South)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d1:
							move(South)
							move(South)
							cur = 1
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(East)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x6 = measure(South)
						x4 = measure(West)
						if not x6 <= v1 >= x4:
							if x4 > x6:
								swap(West)
								v1 = measure()
								x4 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x6 = measure(South)
						while v2 < v1:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
							x6 = measure(South)
							x4 = measure(West)
							if not x6 <= v1 >= x4:
								if x4 > x6:
									swap(West)
									v1 = measure()
									x4 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x6 = measure(South)
					elif cur == 2:
						if not v1 <= v2 >= v0:
							if v0 > v1:
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							else:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
						while v3 < v2:
							swap(North)
							q = v3
							v3 = v2
							v2 = q
							if not v1 <= v2 >= v0:
								if v0 > v1:
									swap(West)
									q = v0
									v0 = v2
									v2 = q
								else:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(North)
						if v2 > v3:
							swap(South)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(North)
						if x7 < v3:
							swap(North)
							v3 = measure()
							x7 = measure(North)
							if v2 > v3:
								swap(South)
								q = v2
								v2 = v3
								v3 = q
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w27)
			def w31():
				move(South)
				def w5():
					def w30():
						move(South)
						move(South)
						move(South)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(East)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(West)
						move(South)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						move(North)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(West)
						move(West)
						till()
						plant(Entities.Cactus)
						move(South)
						till()
						plant(Entities.Cactus)
						move(West)
						move(West)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						move(North)
						till()
						plant(Entities.Cactus)
						move(West)
						till()
						plant(Entities.Cactus)
						if measure() > measure(East):
							swap(East)
						move(North)
						till()
						plant(Entities.Cactus)
						xcas_d(West)
						if measure() < measure(South):
							swap(South)
						tl = get_time()
						move(East)
						move(North)
						move(North)
						move(North)
						move(North)
						xcas_u(North)
						xcas_u(East)
						move(North)
						xcas_d(West)
						move(West)
						xcas_u(North)
						move(North)
						xcas_d(West)
						move(West)
						xcas_u(North)
						move(West)
						move(West)
						v0 = measure()
						while v0 == None:
							v0 = measure()
						x4 = measure(South)
						while x4 == None:
							x4 = measure(South)
						x5 = measure(West)
						while x5 == None:
							x5 = measure(West)
						v2 = measure(North)
						while v2 == None:
							v2 = measure(North)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(North)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
						move(North)
						v1 = measure(West)
						while v1 == None:
							v1 = measure(West)
						v3 = measure(East)
						while v3 == None:
							v3 = measure(East)
						while True:
							if v1 > v2:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							elif v0 > v2 and not (x4 > v2 or x5 > v2):
								swap(South)
								q = v0
								v0 = v2
								v2 = q
							elif v3 < v2:
								swap(East)
								q = v3
								v3 = v2
								v2 = q
							else:
								break
						move(West)
						x5 = measure(South)
						while x5 == None:
							x5 = measure(South)
						x6 = measure(West)
						while x6 == None:
							x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
						while v2 < v1:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
							x5 = measure(South)
							x6 = measure(West)
							if not x5 <= v1 >= x6:
								if x6 > x5:
									swap(West)
									v1 = measure()
									x6 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x5 = measure(South)
						move(East)
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
						while v3 < v2:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
							if not v0 <= v2 >= v1:
								if v1 > v0:
									swap(West)
									q = v1
									v1 = v2
									v2 = q
								else:
									swap(South)
									q = v0
									v0 = v2
									v2 = q
						move(East)
						x7 = measure(East)
						while x7 == None:
							x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(East)
						if x7 < v3:
							swap(East)
							v3 = measure()
							x7 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
						cur = 3
						while True:
							d0 = x4 > v0 or x5 > v0 or v0 > v2
							d1 = x5 > v1 or x6 > v1 or v1 > v2
							d2 = v0 > v2 or v1 > v2 or v2 > v3
							d3 = v2 > v3 or v3 > x7
							if cur == 0:
								if d2:
									move(North)
									cur = 2
								elif d1:
									move(West)
									move(North)
									cur = 1
								elif d3:
									move(East)
									move(North)
									cur = 3
								elif d0:
									q = 0
								else:
									break
							elif cur == 1:
								if d2:
									move(East)
									cur = 2
								elif d3:
									move(East)
									move(East)
									cur = 3
								elif d0:
									move(East)
									move(South)
									cur = 0
								elif d1:
									q = 0
								else:
									break
							elif cur == 2:
								if d1:
									move(West)
									cur = 1
								elif d3:
									move(East)
									cur = 3
								elif d0:
									move(South)
									cur = 0
								elif d2:
									q = 0
								else:
									break
							elif cur == 3:
								if d2:
									move(West)
									cur = 2
								elif d1:
									move(West)
									move(West)
									cur = 1
								elif d0:
									move(West)
									move(South)
									cur = 0
								elif d3:
									q = 0
								else:
									break
							if cur == 0:
								x4 = measure(South)
								x5 = measure(West)
								if not x4 <= v0 >= x5:
									if x5 > x4:
										swap(West)
										v0 = measure()
										x5 = measure(West)
									else:
										swap(South)
										v0 = measure()
										x4 = measure(South)
								while v2 < v0:
									swap(North)
									q = v2
									v2 = v0
									v0 = q
									x4 = measure(South)
									x5 = measure(West)
									if not x4 <= v0 >= x5:
										if x5 > x4:
											swap(West)
											v0 = measure()
											x5 = measure(West)
										else:
											swap(South)
											v0 = measure()
											x4 = measure(South)
							elif cur == 1:
								x5 = measure(South)
								x6 = measure(West)
								if not x5 <= v1 >= x6:
									if x6 > x5:
										swap(West)
										v1 = measure()
										x6 = measure(West)
									else:
										swap(South)
										v1 = measure()
										x5 = measure(South)
								while v2 < v1:
									swap(East)
									q = v2
									v2 = v1
									v1 = q
									x5 = measure(South)
									x6 = measure(West)
									if not x5 <= v1 >= x6:
										if x6 > x5:
											swap(West)
											v1 = measure()
											x6 = measure(West)
										else:
											swap(South)
											v1 = measure()
											x5 = measure(South)
							elif cur == 2:
								if not v0 <= v2 >= v1:
									if v1 > v0:
										swap(West)
										q = v1
										v1 = v2
										v2 = q
									else:
										swap(South)
										q = v0
										v0 = v2
										v2 = q
								while v3 < v2:
									swap(East)
									q = v3
									v3 = v2
									v2 = q
									if not v0 <= v2 >= v1:
										if v1 > v0:
											swap(West)
											q = v1
											v1 = v2
											v2 = q
										else:
											swap(South)
											q = v0
											v0 = v2
											v2 = q
							elif cur == 3:
								x7 = measure(East)
								if v2 > v3:
									swap(West)
									q = v2
									v2 = v3
									v3 = q
									x7 = measure(East)
								if x7 < v3:
									swap(East)
									v3 = measure()
									x7 = measure(East)
									if v2 > v3:
										swap(West)
										q = v2
										v2 = v3
										v3 = q
						if cur == 1:
							move(East)
							move(South)
						elif cur == 2:
							move(South)
						elif cur == 3:
							move(West)
							move(South)
						move(South)
						xcas_u(East)
						e = tl + 0.9345
						P = []
						if get_time() < e:
							move(East)
							if get_time() < e:
								move(East)
								if get_time() < e:
									move(East)
									if get_time() < e:
										move(East)
										if get_time() < e:
											move(South)
											if get_time() < e:
												move(South)
												if get_time() < e:
													move(South)
												else:
													P.append((South,))
											else:
												P.append((South, South,))
										else:
											P.append((South, South, South,))
									else:
										P.append((East, South, South, South,))
								else:
									P.append((East, East, South, South, South,))
							else:
								P.append((East, East, East, South, South, South,))
						else:
							P.append((East, East, East, East, South, South, South,))
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
						if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
							if get_entity_type() == Entities.Cactus:
								harvest()
							else:
								use_item(Items.Water)
						else:
							use_item(Items.Water)
						for q in P:
							for d in q:
								move(d)
						hb = 0
						while num_items(Items.Cactus) <= 0:
							hb = get_time()
						plant(Entities.Cactus)
						move(South)
						plant(Entities.Cactus)
						if measure() > measure(North):
							swap(North)
						move(East)
						plant(Entities.Cactus)
						if measure() < measure(West):
							swap(West)
						move(South)
						plant(Entities.Cactus)
						if measure() > measure(North):
							swap(North)
						move(East)
						plant(Entities.Cactus)
						if measure() < measure(West):
							swap(West)
						move(South)
						plant(Entities.Cactus)
						if measure() > measure(North):
							swap(North)
						move(East)
						plant(Entities.Cactus)
						if measure() < measure(West):
							swap(West)
						move(South)
						plant(Entities.Cactus)
						if measure() > measure(North):
							swap(North)
						move(East)
						plant(Entities.Cactus)
						move(South)
						plant(Entities.Cactus)
						swap(South)
						plant(Entities.Cactus)
						move(South)
						move(South)
						plant(Entities.Cactus)
						swap(South)
						plant(Entities.Cactus)
						move(West)
						plant(Entities.Cactus)
						move(North)
						plant(Entities.Cactus)
						move(West)
						plant(Entities.Cactus)
						move(North)
						plant(Entities.Cactus)
						move(West)
						plant(Entities.Cactus)
						move(North)
						plant(Entities.Cactus)
						move(West)
						plant(Entities.Cactus)
						move(North)
						tw = 0
						if hb == 0:
							if use_item(Items.Water, 4):
								tw = 1
						plant(Entities.Cactus)
						tl = get_time()
						if tw:
							tl = tl - 0.0988
						if measure() < measure(South):
							swap(South)
						xcas(West, 0)
						move(South)
						if measure() > measure(East):
							swap(East)
						move(East)
						if measure() < measure(South):
							swap(South)
						move(South)
						if measure() > measure(East):
							swap(East)
						move(East)
						if measure() < measure(South):
							swap(South)
						move(East)
						move(South)
						v0 = measure()
						x4 = measure(South)
						while x4 == None:
							x4 = measure(South)
						x5 = measure(West)
						while x5 == None:
							x5 = measure(West)
						v2 = measure(East)
						while v2 == None:
							v2 = measure(East)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(East)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
						move(East)
						v1 = measure(South)
						while v1 == None:
							v1 = measure(South)
						v3 = measure(North)
						while v3 == None:
							v3 = measure(North)
						while True:
							if v1 > v2:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
							elif v0 > v2 and not (x4 > v2 or x5 > v2):
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							elif v3 < v2:
								swap(North)
								q = v3
								v3 = v2
								v2 = q
							else:
								break
						move(South)
						x6 = measure(South)
						while x6 == None:
							x6 = measure(South)
						x4 = measure(West)
						if not x6 <= v1 >= x4:
							if x4 > x6:
								swap(West)
								v1 = measure()
								x4 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x6 = measure(South)
						while v2 < v1:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
							x6 = measure(South)
							x4 = measure(West)
							if not x6 <= v1 >= x4:
								if x4 > x6:
									swap(West)
									v1 = measure()
									x4 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x6 = measure(South)
						move(North)
						if not v1 <= v2 >= v0:
							if v0 > v1:
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							else:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
						while v3 < v2:
							swap(North)
							q = v3
							v3 = v2
							v2 = q
							if not v1 <= v2 >= v0:
								if v0 > v1:
									swap(West)
									q = v0
									v0 = v2
									v2 = q
								else:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
						move(North)
						x7 = measure(North)
						while x7 == None:
							x7 = measure(North)
						if v2 > v3:
							swap(South)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(North)
						if x7 < v3:
							swap(North)
							v3 = measure()
							x7 = measure(North)
							if v2 > v3:
								swap(South)
								q = v2
								v2 = v3
								v3 = q
						cur = 3
						while True:
							d0 = x4 > v0 or x5 > v0 or v0 > v2
							d1 = x6 > v1 or x4 > v1 or v1 > v2
							d2 = v1 > v2 or v0 > v2 or v2 > v3
							d3 = v2 > v3 or v3 > x7
							if cur == 0:
								if d2:
									move(East)
									cur = 2
								elif d1:
									move(East)
									move(South)
									cur = 1
								elif d3:
									move(East)
									move(North)
									cur = 3
								elif d0:
									q = 0
								else:
									break
							elif cur == 1:
								if d2:
									move(North)
									cur = 2
								elif d0:
									move(West)
									move(North)
									cur = 0
								elif d3:
									move(North)
									move(North)
									cur = 3
								elif d1:
									q = 0
								else:
									break
							elif cur == 2:
								if d0:
									move(West)
									cur = 0
								elif d1:
									move(South)
									cur = 1
								elif d3:
									move(North)
									cur = 3
								elif d2:
									q = 0
								else:
									break
							elif cur == 3:
								if d2:
									move(South)
									cur = 2
								elif d0:
									move(West)
									move(South)
									cur = 0
								elif d1:
									move(South)
									move(South)
									cur = 1
								elif d3:
									q = 0
								else:
									break
							if cur == 0:
								x4 = measure(South)
								x5 = measure(West)
								if not x4 <= v0 >= x5:
									if x5 > x4:
										swap(West)
										v0 = measure()
										x5 = measure(West)
									else:
										swap(South)
										v0 = measure()
										x4 = measure(South)
								while v2 < v0:
									swap(East)
									q = v2
									v2 = v0
									v0 = q
									x4 = measure(South)
									x5 = measure(West)
									if not x4 <= v0 >= x5:
										if x5 > x4:
											swap(West)
											v0 = measure()
											x5 = measure(West)
										else:
											swap(South)
											v0 = measure()
											x4 = measure(South)
							elif cur == 1:
								x6 = measure(South)
								x4 = measure(West)
								if not x6 <= v1 >= x4:
									if x4 > x6:
										swap(West)
										v1 = measure()
										x4 = measure(West)
									else:
										swap(South)
										v1 = measure()
										x6 = measure(South)
								while v2 < v1:
									swap(North)
									q = v2
									v2 = v1
									v1 = q
									x6 = measure(South)
									x4 = measure(West)
									if not x6 <= v1 >= x4:
										if x4 > x6:
											swap(West)
											v1 = measure()
											x4 = measure(West)
										else:
											swap(South)
											v1 = measure()
											x6 = measure(South)
							elif cur == 2:
								if not v1 <= v2 >= v0:
									if v0 > v1:
										swap(West)
										q = v0
										v0 = v2
										v2 = q
									else:
										swap(South)
										q = v1
										v1 = v2
										v2 = q
								while v3 < v2:
									swap(North)
									q = v3
									v3 = v2
									v2 = q
									if not v1 <= v2 >= v0:
										if v0 > v1:
											swap(West)
											q = v0
											v0 = v2
											v2 = q
										else:
											swap(South)
											q = v1
											v1 = v2
											v2 = q
							elif cur == 3:
								x7 = measure(North)
								if v2 > v3:
									swap(South)
									q = v2
									v2 = v3
									v3 = q
									x7 = measure(North)
								if x7 < v3:
									swap(North)
									v3 = measure()
									x7 = measure(North)
									if v2 > v3:
										swap(South)
										q = v2
										v2 = v3
										v3 = q
						if cur == 1:
							move(North)
							move(North)
							move(North)
						elif cur == 2:
							move(North)
							move(North)
						elif cur == 3:
							move(North)
						else:
							move(East)
							move(North)
							move(North)
						if measure() < measure(West):
							swap(West)
						if tl + 0.9676 > hb + 2.50:
							wuT = tl + 0.9676
							while get_time() < wuT:
								q = 0
					spawn_drone(w30)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(West)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					move(West)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(South)
					move(South)
					move(South)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					tl = get_time()
					move(South)
					fsSW_NE()
					move(West)
					move(North)
					i_v = measure()
					while i_v == None:
						i_v = measure()
					i_s = measure(South)
					while i_s == None:
						i_s = measure(South)
					if i_s > i_v:
						swap(South)
						i_q = i_s
						i_s = i_v
						i_v = i_q
					i_a = measure(North)
					while i_a == None:
						i_a = measure(North)
					i_b = measure(East)
					while i_b == None:
						i_b = measure(East)
					while not i_a >= i_v <= i_b:
						if i_b < i_a:
							swap(East)
							i_q = i_b
							i_b = i_v
							i_v = i_q
						else:
							swap(North)
							i_q = i_a
							i_a = i_v
							i_v = i_q
						if i_s > i_v:
							swap(South)
							i_q = i_s
							i_s = i_v
							i_v = i_q
					move(North)
					move(North)
					move(North)
					move(North)
					v3 = measure()
					while v3 == None:
						v3 = measure()
					v2 = measure(West)
					while v2 == None:
						v2 = measure(West)
					x6 = measure(East)
					while x6 == None:
						x6 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
						x6 = measure(East)
					if x6 < v3:
						swap(East)
						v3 = measure()
						x6 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
					move(West)
					v1 = measure(South)
					while v1 == None:
						v1 = measure(South)
					x5 = measure(North)
					while x5 == None:
						x5 = measure(North)
					if not x5 >= v2 <= v3:
						if v3 < x5:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						if not x5 >= v2 <= v3:
							if v3 < x5:
								swap(East)
								q = v3
								v3 = v2
								v2 = q
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
					move(South)
					v0 = measure(South)
					while v0 == None:
						v0 = measure(South)
					if v0 > v1:
						swap(South)
						q = v0
						v0 = v1
						v1 = q
					if v2 < v1:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
						if v0 > v1:
							swap(South)
							q = v0
							v0 = v1
							v1 = q
					move(South)
					x4 = measure(South)
					while x4 == None:
						x4 = measure(South)
					if x4 > v0:
						swap(South)
						v0 = measure()
						x4 = measure(South)
					if v1 < v0:
						swap(North)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					cur = 0
					while True:
						d0 = x4 > v0 or v0 > v1
						d1 = v0 > v1 or v1 > v2
						d2 = v1 > v2 or v2 > x5 or v2 > v3
						d3 = v2 > v3 or v3 > x6
						if cur == 0:
							if d1:
								move(North)
								cur = 1
							elif d2:
								move(North)
								move(North)
								cur = 2
							elif d3:
								move(East)
								move(North)
								move(North)
								cur = 3
							elif d0:
								q = 0
							else:
								break
						elif cur == 1:
							if d0:
								move(South)
								cur = 0
							elif d2:
								move(North)
								cur = 2
							elif d3:
								move(East)
								move(North)
								cur = 3
							elif d1:
								q = 0
							else:
								break
						elif cur == 2:
							if d1:
								move(South)
								cur = 1
							elif d3:
								move(East)
								cur = 3
							elif d0:
								move(South)
								move(South)
								cur = 0
							elif d2:
								q = 0
							else:
								break
						elif cur == 3:
							if d2:
								move(West)
								cur = 2
							elif d1:
								move(West)
								move(South)
								cur = 1
							elif d0:
								move(West)
								move(South)
								move(South)
								cur = 0
							elif d3:
								q = 0
							else:
								break
						if cur == 0:
							x4 = measure(South)
							if x4 > v0:
								swap(South)
								v0 = measure()
								x4 = measure(South)
							if v1 < v0:
								swap(North)
								q = v1
								v1 = v0
								v0 = q
								x4 = measure(South)
								if x4 > v0:
									swap(South)
									v0 = measure()
									x4 = measure(South)
						elif cur == 1:
							if v0 > v1:
								swap(South)
								q = v0
								v0 = v1
								v1 = q
							if v2 < v1:
								swap(North)
								q = v2
								v2 = v1
								v1 = q
								if v0 > v1:
									swap(South)
									q = v0
									v0 = v1
									v1 = q
						elif cur == 2:
							x5 = measure(North)
							if not x5 >= v2 <= v3:
								if v3 < x5:
									swap(East)
									q = v3
									v3 = v2
									v2 = q
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
							while v1 > v2:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
								x5 = measure(North)
								if not x5 >= v2 <= v3:
									if v3 < x5:
										swap(East)
										q = v3
										v3 = v2
										v2 = q
									else:
										swap(North)
										v2 = measure()
										x5 = measure(North)
						elif cur == 3:
							x6 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
								x6 = measure(East)
							if x6 < v3:
								swap(East)
								v3 = measure()
								x6 = measure(East)
								if v2 > v3:
									swap(West)
									q = v2
									v2 = v3
									v3 = q
					if cur == 0:
						move(East)
						move(East)
						move(North)
					elif cur == 1:
						move(East)
						move(East)
					elif cur == 2:
						move(East)
						move(East)
						move(South)
					else:
						move(East)
						move(South)
					i_v = measure()
					while i_v == None:
						i_v = measure()
					i_s = measure(South)
					while i_s == None:
						i_s = measure(South)
					if i_s > i_v:
						swap(South)
						i_q = i_s
						i_s = i_v
						i_v = i_q
					i_a = measure(North)
					while i_a == None:
						i_a = measure(North)
					i_b = measure(East)
					while i_b == None:
						i_b = measure(East)
					while not i_a >= i_v <= i_b:
						if i_b < i_a:
							swap(East)
							i_q = i_b
							i_b = i_v
							i_v = i_q
						else:
							swap(North)
							i_q = i_a
							i_a = i_v
							i_v = i_q
						if i_s > i_v:
							swap(South)
							i_q = i_s
							i_s = i_v
							i_v = i_q
					move(East)
					move(South)
					fsSW_NE()
					e = tl + 0.9345
					P = []
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(North)
							if get_time() < e:
								move(North)
							else:
								P.append((North,))
						else:
							P.append((North, North,))
					else:
						P.append((West, North, North,))
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
					if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
						if get_entity_type() == Entities.Cactus:
							harvest()
						else:
							use_item(Items.Water)
					else:
						use_item(Items.Water)
					for q in P:
						for d in q:
							move(d)
					hb = 0
					while num_items(Items.Cactus) <= 0:
						hb = get_time()
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					swap(North)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					swap(South)
					plant(Entities.Cactus)
					move(East)
					move(South)
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					plant(Entities.Cactus)
					swap(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					pkC(None)
					pkC(West)
					pkA(West, South)
					move(East)
					tw = 0
					if hb == 0:
						if use_item(Items.Water, 4):
							tw = 1
					plant(Entities.Cactus)
					tl = get_time()
					if tw:
						tl = tl - 0.0988
					move(West)
					fsSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fsS_NE()
					move(North)
					move(North)
					move(North)
					move(North)
					v3 = measure()
					v2 = measure(West)
					while v2 == None:
						v2 = measure(West)
					x6 = measure(East)
					while x6 == None:
						x6 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
						x6 = measure(East)
					if x6 < v3:
						swap(East)
						v3 = measure()
						x6 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
					move(West)
					v1 = measure(South)
					while v1 == None:
						v1 = measure(South)
					x5 = measure(North)
					while x5 == None:
						x5 = measure(North)
					if not x5 >= v2 <= v3:
						if v3 < x5:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						if not x5 >= v2 <= v3:
							if v3 < x5:
								swap(East)
								q = v3
								v3 = v2
								v2 = q
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
					move(South)
					v0 = measure(South)
					while v0 == None:
						v0 = measure(South)
					if v0 > v1:
						swap(South)
						q = v0
						v0 = v1
						v1 = q
					if v2 < v1:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
						if v0 > v1:
							swap(South)
							q = v0
							v0 = v1
							v1 = q
					move(South)
					x4 = measure(South)
					while x4 == None:
						x4 = measure(South)
					if x4 > v0:
						swap(South)
						v0 = measure()
						x4 = measure(South)
					if v1 < v0:
						swap(North)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					cur = 0
					while True:
						d0 = x4 > v0 or v0 > v1
						d1 = v0 > v1 or v1 > v2
						d2 = v1 > v2 or v2 > x5 or v2 > v3
						d3 = v2 > v3 or v3 > x6
						if cur == 0:
							if d1:
								move(North)
								cur = 1
							elif d2:
								move(North)
								move(North)
								cur = 2
							elif d3:
								move(East)
								move(North)
								move(North)
								cur = 3
							elif d0:
								q = 0
							else:
								break
						elif cur == 1:
							if d0:
								move(South)
								cur = 0
							elif d2:
								move(North)
								cur = 2
							elif d3:
								move(East)
								move(North)
								cur = 3
							elif d1:
								q = 0
							else:
								break
						elif cur == 2:
							if d1:
								move(South)
								cur = 1
							elif d3:
								move(East)
								cur = 3
							elif d0:
								move(South)
								move(South)
								cur = 0
							elif d2:
								q = 0
							else:
								break
						elif cur == 3:
							if d2:
								move(West)
								cur = 2
							elif d1:
								move(West)
								move(South)
								cur = 1
							elif d0:
								move(West)
								move(South)
								move(South)
								cur = 0
							elif d3:
								q = 0
							else:
								break
						if cur == 0:
							x4 = measure(South)
							if x4 > v0:
								swap(South)
								v0 = measure()
								x4 = measure(South)
							if v1 < v0:
								swap(North)
								q = v1
								v1 = v0
								v0 = q
								x4 = measure(South)
								if x4 > v0:
									swap(South)
									v0 = measure()
									x4 = measure(South)
						elif cur == 1:
							if v0 > v1:
								swap(South)
								q = v0
								v0 = v1
								v1 = q
							if v2 < v1:
								swap(North)
								q = v2
								v2 = v1
								v1 = q
								if v0 > v1:
									swap(South)
									q = v0
									v0 = v1
									v1 = q
						elif cur == 2:
							x5 = measure(North)
							if not x5 >= v2 <= v3:
								if v3 < x5:
									swap(East)
									q = v3
									v3 = v2
									v2 = q
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
							while v1 > v2:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
								x5 = measure(North)
								if not x5 >= v2 <= v3:
									if v3 < x5:
										swap(East)
										q = v3
										v3 = v2
										v2 = q
									else:
										swap(North)
										v2 = measure()
										x5 = measure(North)
						elif cur == 3:
							x6 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
								x6 = measure(East)
							if x6 < v3:
								swap(East)
								v3 = measure()
								x6 = measure(East)
								if v2 > v3:
									swap(West)
									q = v2
									v2 = v3
									v3 = q
					if tl + 0.9676 > hb + 2.50:
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
				spawn_drone(w5)
				move(West)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				xcas_u(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				tl = get_time()
				move(North)
				v0 = measure()
				while v0 == None:
					v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(North)
				while v2 == None:
					v2 = measure(North)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(North)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(North)
				v1 = measure(West)
				while v1 == None:
					v1 = measure(West)
				v3 = measure(East)
				while v3 == None:
					v3 = measure(East)
				while True:
					if v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(South)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(West)
				x5 = measure(South)
				while x5 == None:
					x5 = measure(South)
				x6 = measure(West)
				while x6 == None:
					x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
				while v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
				move(East)
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
				while v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
				move(East)
				x7 = measure(East)
				while x7 == None:
					x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(East)
				if x7 < v3:
					swap(East)
					v3 = measure()
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x5 > v1 or x6 > v1 or v1 > v2
					d2 = v0 > v2 or v1 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(North)
							cur = 2
						elif d1:
							move(West)
							move(North)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(East)
							cur = 2
						elif d0:
							move(East)
							move(South)
							cur = 0
						elif d3:
							move(East)
							move(East)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(West)
							cur = 1
						elif d0:
							move(South)
							cur = 0
						elif d3:
							move(East)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(West)
							cur = 2
						elif d1:
							move(West)
							move(West)
							cur = 1
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(North)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
						while v2 < v1:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
							x5 = measure(South)
							x6 = measure(West)
							if not x5 <= v1 >= x6:
								if x6 > x5:
									swap(West)
									v1 = measure()
									x6 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x5 = measure(South)
					elif cur == 2:
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
						while v3 < v2:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
							if not v0 <= v2 >= v1:
								if v1 > v0:
									swap(West)
									q = v1
									v1 = v2
									v2 = q
								else:
									swap(South)
									q = v0
									v0 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(East)
						if x7 < v3:
							swap(East)
							v3 = measure()
							x7 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
				if cur == 1:
					move(East)
					move(East)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
				elif cur == 2:
					move(East)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
				elif cur == 3:
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
				else:
					move(East)
					move(South)
					move(South)
					move(South)
					move(South)
				v0 = measure()
				while v0 == None:
					v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(East)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(East)
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				v3 = measure(North)
				while v3 == None:
					v3 = measure(North)
				while True:
					if v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(North)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(South)
				x6 = measure(South)
				while x6 == None:
					x6 = measure(South)
				x4 = measure(West)
				while x4 == None:
					x4 = measure(West)
				if not x6 <= v1 >= x4:
					if x4 > x6:
						swap(West)
						v1 = measure()
						x4 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x6 = measure(South)
				while v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
					x6 = measure(South)
					x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
				move(North)
				if not v1 <= v2 >= v0:
					if v0 > v1:
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					else:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
				while v3 < v2:
					swap(North)
					q = v3
					v3 = v2
					v2 = q
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
				move(North)
				x7 = measure(North)
				while x7 == None:
					x7 = measure(North)
				if v2 > v3:
					swap(South)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(North)
				if x7 < v3:
					swap(North)
					v3 = measure()
					x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x6 > v1 or x4 > v1 or v1 > v2
					d2 = v1 > v2 or v0 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(East)
							cur = 2
						elif d1:
							move(East)
							move(South)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(North)
							cur = 2
						elif d0:
							move(West)
							move(North)
							cur = 0
						elif d3:
							move(North)
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d0:
							move(West)
							cur = 0
						elif d1:
							move(South)
							cur = 1
						elif d3:
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(South)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d1:
							move(South)
							move(South)
							cur = 1
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(East)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x6 = measure(South)
						x4 = measure(West)
						if not x6 <= v1 >= x4:
							if x4 > x6:
								swap(West)
								v1 = measure()
								x4 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x6 = measure(South)
						while v2 < v1:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
							x6 = measure(South)
							x4 = measure(West)
							if not x6 <= v1 >= x4:
								if x4 > x6:
									swap(West)
									v1 = measure()
									x4 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x6 = measure(South)
					elif cur == 2:
						if not v1 <= v2 >= v0:
							if v0 > v1:
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							else:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
						while v3 < v2:
							swap(North)
							q = v3
							v3 = v2
							v2 = q
							if not v1 <= v2 >= v0:
								if v0 > v1:
									swap(West)
									q = v0
									v0 = v2
									v2 = q
								else:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(North)
						if v2 > v3:
							swap(South)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(North)
						if x7 < v3:
							swap(North)
							v3 = measure()
							x7 = measure(North)
							if v2 > v3:
								swap(South)
								q = v2
								v2 = v3
								v3 = q
				c = cur
				e = tl + 0.9345
				P = []
				if c == 0:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(North)
						else:
							P.append((North,))
					else:
						P.append((West, North,))
				elif c == 1:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(North)
								if get_time() < e:
									move(North)
								else:
									P.append((North,))
							else:
								P.append((North, North,))
						else:
							P.append((West, North, North,))
					else:
						P.append((West, West, North, North,))
				elif c == 2:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(North)
							else:
								P.append((North,))
						else:
							P.append((West, North,))
					else:
						P.append((West, West, North,))
				elif c == 3:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
						else:
							P.append((West,))
					else:
						P.append((West, West,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				swap(West)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				tw = 0
				if hb == 0:
					if use_item(Items.Water, 4):
						tw = 1
				plant(Entities.Cactus)
				tl = get_time()
				if tw:
					tl = tl - 0.0988
				if measure() > measure(North):
					swap(North)
				xcas(East, 1)
				move(North)
				if measure() < measure(West):
					swap(West)
				move(West)
				if measure() > measure(North):
					swap(North)
				move(North)
				if measure() < measure(West):
					swap(West)
				move(West)
				if measure() > measure(North):
					swap(North)
				move(North)
				if measure() < measure(West):
					swap(West)
				move(West)
				move(North)
				v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(North)
				while v2 == None:
					v2 = measure(North)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(North)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(North)
				v1 = measure(West)
				while v1 == None:
					v1 = measure(West)
				v3 = measure(East)
				while v3 == None:
					v3 = measure(East)
				while True:
					if v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(South)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(West)
				x5 = measure(South)
				x6 = measure(West)
				while x6 == None:
					x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
				while v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
				move(East)
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
				while v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
				move(East)
				x7 = measure(East)
				while x7 == None:
					x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(East)
				if x7 < v3:
					swap(East)
					v3 = measure()
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x5 > v1 or x6 > v1 or v1 > v2
					d2 = v0 > v2 or v1 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(North)
							cur = 2
						elif d1:
							move(West)
							move(North)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(East)
							cur = 2
						elif d0:
							move(East)
							move(South)
							cur = 0
						elif d3:
							move(East)
							move(East)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d0:
							move(South)
							cur = 0
						elif d1:
							move(West)
							cur = 1
						elif d3:
							move(East)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(West)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d1:
							move(West)
							move(West)
							cur = 1
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(North)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
						while v2 < v1:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
							x5 = measure(South)
							x6 = measure(West)
							if not x5 <= v1 >= x6:
								if x6 > x5:
									swap(West)
									v1 = measure()
									x6 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x5 = measure(South)
					elif cur == 2:
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
						while v3 < v2:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
							if not v0 <= v2 >= v1:
								if v1 > v0:
									swap(West)
									q = v1
									v1 = v2
									v2 = q
								else:
									swap(South)
									q = v0
									v0 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(East)
						if x7 < v3:
							swap(East)
							v3 = measure()
							x7 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w31)
			def w20():
				move(West)
				move(West)
				move(West)
				move(West)
				move(West)
				move(West)
				move(West)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				xcas_u(North)
				if measure() > measure(East):
					swap(East)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				move(West)
				move(North)
				move(North)
				fsSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fsSW_NE()
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				swap(South)
				pkB(None)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkA(East, North)
				move(West)
				plant(Entities.Cactus)
				move(North)
				tw = 0
				if hb == 0:
					if use_item(Items.Water, 4):
						tw = 1
				plant(Entities.Cactus)
				tl = get_time()
				if tw:
					tl = tl - 0.0988
				DL = tl + 0.9676
				if DL < hb + 2.58:
					DL = hb + 2.58
				TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
				if get_time() + 0.8100 > DL and spawn_drone(hlp, TFS, East, South, 0, 7, 8):
					own(TFS, East, South, 0, 6, DL)
				else:
					fsSW_NE()
					move(East)
					move(South)
					if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, East, South, 1, 7, 8):
						own(TFS, East, South, 1, 6, DL)
					else:
						fSW_NE()
						move(East)
						move(South)
						if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, East, South, 2, 7, 8):
							own(TFS, East, South, 2, 6, DL)
						else:
							fSW_NE()
							move(East)
							move(South)
							if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, East, South, 3, 7, 8):
								own(TFS, East, South, 3, 6, DL)
							else:
								fSW_NE()
								move(East)
								move(South)
								if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, East, South, 4, 8, 8):
									own(TFS, East, South, 4, 7, DL)
								else:
									fSW_NE()
									move(East)
									move(South)
									if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, East, South, 5, 8, 8):
										own(TFS, East, South, 5, 7, DL)
									else:
										fSW_NE()
										move(East)
										move(South)
										if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, East, South, 6, 8, 8):
											own(TFS, East, South, 6, 7, DL)
										else:
											fSW_NE()
											move(East)
											move(South)
											fSW_NE()
											move(East)
											move(South)
											fsSW_NE()
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w20)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(South)
			move(South)
			move(South)
			move(South)
			move(South)
			move(South)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			xcas_u(North)
			move(West)
			move(South)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			till()
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			till()
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			till()
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			till()
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			till()
			use_item(Items.Water, 4)
			plant(Entities.Cactus)
			tl = get_time() - 0.0940
			if measure() < measure(West):
				swap(West)
			xcas_d(South)
			move(South)
			xcas_u(East)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			v0 = measure()
			while v0 == None:
				v0 = measure()
			x4 = measure(South)
			while x4 == None:
				x4 = measure(South)
			x5 = measure(West)
			while x5 == None:
				x5 = measure(West)
			v2 = measure(North)
			while v2 == None:
				v2 = measure(North)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
			while v2 < v0:
				swap(North)
				q = v2
				v2 = v0
				v0 = q
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
			move(North)
			v1 = measure(West)
			while v1 == None:
				v1 = measure(West)
			v3 = measure(East)
			while v3 == None:
				v3 = measure(East)
			while True:
				if v1 > v2:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				elif v0 > v2 and not (x4 > v2 or x5 > v2):
					swap(South)
					q = v0
					v0 = v2
					v2 = q
				elif v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
				else:
					break
			move(West)
			x5 = measure(South)
			while x5 == None:
				x5 = measure(South)
			x6 = measure(West)
			while x6 == None:
				x6 = measure(West)
			if not x5 <= v1 >= x6:
				if x6 > x5:
					swap(West)
					v1 = measure()
					x6 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x5 = measure(South)
			while v2 < v1:
				swap(East)
				q = v2
				v2 = v1
				v1 = q
				x5 = measure(South)
				x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
			move(East)
			if not v0 <= v2 >= v1:
				if v1 > v0:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				else:
					swap(South)
					q = v0
					v0 = v2
					v2 = q
			while v3 < v2:
				swap(East)
				q = v3
				v3 = v2
				v2 = q
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
			move(East)
			x7 = measure(East)
			while x7 == None:
				x7 = measure(East)
			if v2 > v3:
				swap(West)
				q = v2
				v2 = v3
				v3 = q
				x7 = measure(East)
			if x7 < v3:
				swap(East)
				v3 = measure()
				x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
			cur = 3
			while True:
				d0 = x4 > v0 or x5 > v0 or v0 > v2
				d1 = x5 > v1 or x6 > v1 or v1 > v2
				d2 = v0 > v2 or v1 > v2 or v2 > v3
				d3 = v2 > v3 or v3 > x7
				if cur == 0:
					if d2:
						move(North)
						cur = 2
					elif d1:
						move(West)
						move(North)
						cur = 1
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d2:
						move(East)
						cur = 2
					elif d0:
						move(East)
						move(South)
						cur = 0
					elif d3:
						move(East)
						move(East)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d0:
						move(South)
						cur = 0
					elif d1:
						move(West)
						cur = 1
					elif d3:
						move(East)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d2:
						move(West)
						cur = 2
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d1:
						move(West)
						move(West)
						cur = 1
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					while v2 < v0:
						swap(North)
						q = v2
						v2 = v0
						v0 = q
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
				elif cur == 1:
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
					while v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
				elif cur == 2:
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
					while v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
				elif cur == 3:
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
						x7 = measure(East)
					if x7 < v3:
						swap(East)
						v3 = measure()
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
			c = cur
			e = tl + 0.9345
			P = []
			if c == 0:
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(South)
							else:
								P.append((South,))
						else:
							P.append((West, South,))
					else:
						P.append((West, West, South,))
				else:
					P.append((West, West, West, South,))
			elif c == 1:
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(South)
							if get_time() < e:
								move(South)
							else:
								P.append((South,))
						else:
							P.append((South, South,))
					else:
						P.append((West, South, South,))
				else:
					P.append((West, West, South, South,))
			elif c == 2:
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(South)
								if get_time() < e:
									move(South)
								else:
									P.append((South,))
							else:
								P.append((South, South,))
						else:
							P.append((West, South, South,))
					else:
						P.append((West, West, South, South,))
				else:
					P.append((West, West, West, South, South,))
			elif c == 3:
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(West)
								if get_time() < e:
									move(South)
									if get_time() < e:
										move(South)
									else:
										P.append((South,))
								else:
									P.append((South, South,))
							else:
								P.append((West, South, South,))
						else:
							P.append((West, West, South, South,))
					else:
						P.append((West, West, West, South, South,))
				else:
					P.append((West, West, West, West, South, South,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			swap(West)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			plant(Entities.Cactus)
			swap(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			move(South)
			pkC(None)
			pkA(West, South)
			move(East)
			tw = 0
			if hb == 0:
				if use_item(Items.Water, 4):
					tw = 1
			plant(Entities.Cactus)
			tl = get_time()
			if tw:
				tl = tl - 0.0988
			move(West)
			fsSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fsS_NE()
			move(West)
			move(North)
			move(North)
			v0 = measure()
			x4 = measure(South)
			while x4 == None:
				x4 = measure(South)
			x5 = measure(West)
			while x5 == None:
				x5 = measure(West)
			v2 = measure(North)
			while v2 == None:
				v2 = measure(North)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
			while v2 < v0:
				swap(North)
				q = v2
				v2 = v0
				v0 = q
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
			move(North)
			v1 = measure(West)
			while v1 == None:
				v1 = measure(West)
			v3 = measure(East)
			while v3 == None:
				v3 = measure(East)
			while True:
				if v1 > v2:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				elif v0 > v2 and not (x4 > v2 or x5 > v2):
					swap(South)
					q = v0
					v0 = v2
					v2 = q
				elif v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
				else:
					break
			move(West)
			x5 = measure(South)
			x6 = measure(West)
			while x6 == None:
				x6 = measure(West)
			if not x5 <= v1 >= x6:
				if x6 > x5:
					swap(West)
					v1 = measure()
					x6 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x5 = measure(South)
			while v2 < v1:
				swap(East)
				q = v2
				v2 = v1
				v1 = q
				x5 = measure(South)
				x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
			move(East)
			if not v0 <= v2 >= v1:
				if v1 > v0:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				else:
					swap(South)
					q = v0
					v0 = v2
					v2 = q
			while v3 < v2:
				swap(East)
				q = v3
				v3 = v2
				v2 = q
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
			move(East)
			x7 = measure(East)
			while x7 == None:
				x7 = measure(East)
			if v2 > v3:
				swap(West)
				q = v2
				v2 = v3
				v3 = q
				x7 = measure(East)
			if x7 < v3:
				swap(East)
				v3 = measure()
				x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
			cur = 3
			while True:
				d0 = x4 > v0 or x5 > v0 or v0 > v2
				d1 = x5 > v1 or x6 > v1 or v1 > v2
				d2 = v0 > v2 or v1 > v2 or v2 > v3
				d3 = v2 > v3 or v3 > x7
				if cur == 0:
					if d2:
						move(North)
						cur = 2
					elif d1:
						move(West)
						move(North)
						cur = 1
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d2:
						move(East)
						cur = 2
					elif d0:
						move(East)
						move(South)
						cur = 0
					elif d3:
						move(East)
						move(East)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d0:
						move(South)
						cur = 0
					elif d1:
						move(West)
						cur = 1
					elif d3:
						move(East)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d2:
						move(West)
						cur = 2
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d1:
						move(West)
						move(West)
						cur = 1
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					while v2 < v0:
						swap(North)
						q = v2
						v2 = v0
						v0 = q
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
				elif cur == 1:
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
					while v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
				elif cur == 2:
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
					while v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
				elif cur == 3:
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
						x7 = measure(East)
					if x7 < v3:
						swap(East)
						v3 = measure()
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w28)
		def w7():
			move(West)
			def w14():
				def w29():
					move(West)
					move(South)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					move(West)
					move(South)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					till()
					plant(Entities.Cactus)
					if measure() < measure(West):
						swap(West)
					move(South)
					till()
					use_item(Items.Water, 4)
					plant(Entities.Cactus)
					tl = get_time() - 0.0940
					xcas_u(East)
					xcas_u(North)
					move(South)
					move(South)
					v0 = measure()
					while v0 == None:
						v0 = measure()
					x4 = measure(South)
					while x4 == None:
						x4 = measure(South)
					x5 = measure(West)
					while x5 == None:
						x5 = measure(West)
					v2 = measure(East)
					while v2 == None:
						v2 = measure(East)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					while v2 < v0:
						swap(East)
						q = v2
						v2 = v0
						v0 = q
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
					move(East)
					v1 = measure(South)
					while v1 == None:
						v1 = measure(South)
					v3 = measure(North)
					while v3 == None:
						v3 = measure(North)
					while True:
						if v1 > v2:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
						elif v0 > v2 and not (x4 > v2 or x5 > v2):
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						elif v3 < v2:
							swap(North)
							q = v3
							v3 = v2
							v2 = q
						else:
							break
					move(South)
					x6 = measure(South)
					while x6 == None:
						x6 = measure(South)
					x4 = measure(West)
					while x4 == None:
						x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
					while v2 < v1:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
						x6 = measure(South)
						x4 = measure(West)
						if not x6 <= v1 >= x4:
							if x4 > x6:
								swap(West)
								v1 = measure()
								x4 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x6 = measure(South)
					move(North)
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
					while v3 < v2:
						swap(North)
						q = v3
						v3 = v2
						v2 = q
						if not v1 <= v2 >= v0:
							if v0 > v1:
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							else:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
					move(North)
					x7 = measure(North)
					while x7 == None:
						x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
						x7 = measure(North)
					if x7 < v3:
						swap(North)
						v3 = measure()
						x7 = measure(North)
						if v2 > v3:
							swap(South)
							q = v2
							v2 = v3
							v3 = q
					cur = 3
					while True:
						d0 = x4 > v0 or x5 > v0 or v0 > v2
						d1 = x6 > v1 or x4 > v1 or v1 > v2
						d2 = v1 > v2 or v0 > v2 or v2 > v3
						d3 = v2 > v3 or v3 > x7
						if cur == 0:
							if d2:
								move(East)
								cur = 2
							elif d1:
								move(East)
								move(South)
								cur = 1
							elif d3:
								move(East)
								move(North)
								cur = 3
							elif d0:
								q = 0
							else:
								break
						elif cur == 1:
							if d2:
								move(North)
								cur = 2
							elif d3:
								move(North)
								move(North)
								cur = 3
							elif d0:
								move(West)
								move(North)
								cur = 0
							elif d1:
								q = 0
							else:
								break
						elif cur == 2:
							if d1:
								move(South)
								cur = 1
							elif d3:
								move(North)
								cur = 3
							elif d0:
								move(West)
								cur = 0
							elif d2:
								q = 0
							else:
								break
						elif cur == 3:
							if d2:
								move(South)
								cur = 2
							elif d1:
								move(South)
								move(South)
								cur = 1
							elif d0:
								move(West)
								move(South)
								cur = 0
							elif d3:
								q = 0
							else:
								break
						if cur == 0:
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
							while v2 < v0:
								swap(East)
								q = v2
								v2 = v0
								v0 = q
								x4 = measure(South)
								x5 = measure(West)
								if not x4 <= v0 >= x5:
									if x5 > x4:
										swap(West)
										v0 = measure()
										x5 = measure(West)
									else:
										swap(South)
										v0 = measure()
										x4 = measure(South)
						elif cur == 1:
							x6 = measure(South)
							x4 = measure(West)
							if not x6 <= v1 >= x4:
								if x4 > x6:
									swap(West)
									v1 = measure()
									x4 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x6 = measure(South)
							while v2 < v1:
								swap(North)
								q = v2
								v2 = v1
								v1 = q
								x6 = measure(South)
								x4 = measure(West)
								if not x6 <= v1 >= x4:
									if x4 > x6:
										swap(West)
										v1 = measure()
										x4 = measure(West)
									else:
										swap(South)
										v1 = measure()
										x6 = measure(South)
						elif cur == 2:
							if not v1 <= v2 >= v0:
								if v0 > v1:
									swap(West)
									q = v0
									v0 = v2
									v2 = q
								else:
									swap(South)
									q = v1
									v1 = v2
									v2 = q
							while v3 < v2:
								swap(North)
								q = v3
								v3 = v2
								v2 = q
								if not v1 <= v2 >= v0:
									if v0 > v1:
										swap(West)
										q = v0
										v0 = v2
										v2 = q
									else:
										swap(South)
										q = v1
										v1 = v2
										v2 = q
						elif cur == 3:
							x7 = measure(North)
							if v2 > v3:
								swap(South)
								q = v2
								v2 = v3
								v3 = q
								x7 = measure(North)
							if x7 < v3:
								swap(North)
								v3 = measure()
								x7 = measure(North)
								if v2 > v3:
									swap(South)
									q = v2
									v2 = v3
									v3 = q
					if cur == 1:
						move(West)
						move(North)
					elif cur == 2:
						move(West)
					elif cur == 3:
						move(West)
						move(South)
					move(West)
					xcas_u(North)
					move(North)
					xcas_d(West)
					move(West)
					xcas_u(North)
					move(North)
					xcas_d(West)
					move(West)
					xcas_u(North)
					e = tl + 0.9345
					P = []
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(North)
						else:
							P.append((North,))
					else:
						P.append((West, North,))
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
					if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
						if get_entity_type() == Entities.Cactus:
							harvest()
						else:
							use_item(Items.Water)
					else:
						use_item(Items.Water)
					for q in P:
						for d in q:
							move(d)
					hb = 0
					while num_items(Items.Cactus) <= 0:
						hb = get_time()
					plant(Entities.Cactus)
					move(North)
					plant(Entities.Cactus)
					if measure() < measure(South):
						swap(South)
					move(West)
					plant(Entities.Cactus)
					if measure() > measure(East):
						swap(East)
					move(North)
					plant(Entities.Cactus)
					if measure() < measure(South):
						swap(South)
					move(West)
					plant(Entities.Cactus)
					if measure() > measure(East):
						swap(East)
					move(North)
					plant(Entities.Cactus)
					if measure() < measure(South):
						swap(South)
					move(West)
					plant(Entities.Cactus)
					if measure() > measure(East):
						swap(East)
					move(North)
					plant(Entities.Cactus)
					if measure() < measure(South):
						swap(South)
					move(West)
					plant(Entities.Cactus)
					if measure() > measure(East):
						swap(East)
					move(North)
					plant(Entities.Cactus)
					if measure() < measure(South):
						swap(South)
					move(West)
					plant(Entities.Cactus)
					move(North)
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					move(North)
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					move(North)
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					move(West)
					plant(Entities.Cactus)
					swap(West)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					tw = 0
					if hb == 0 or get_time() > hb + 1.50:
						tw = use_item(Items.Water, 4)
					plant(Entities.Cactus)
					tl = get_time()
					if tw:
						tl = tl - 0.0988
					xcas(East, 1)
					move(North)
					v0 = measure()
					x4 = measure(South)
					while x4 == None:
						x4 = measure(South)
					x5 = measure(West)
					while x5 == None:
						x5 = measure(West)
					v2 = measure(North)
					while v2 == None:
						v2 = measure(North)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					while v2 < v0:
						swap(North)
						q = v2
						v2 = v0
						v0 = q
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
					move(North)
					v1 = measure(West)
					while v1 == None:
						v1 = measure(West)
					v3 = measure(East)
					while v3 == None:
						v3 = measure(East)
					while True:
						if v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						elif v0 > v2 and not (x4 > v2 or x5 > v2):
							swap(South)
							q = v0
							v0 = v2
							v2 = q
						elif v3 < v2:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
						else:
							break
					move(West)
					x5 = measure(South)
					x6 = measure(West)
					while x6 == None:
						x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
					while v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
					move(East)
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
					while v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
					move(East)
					x7 = measure(East)
					while x7 == None:
						x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
						x7 = measure(East)
					if x7 < v3:
						swap(East)
						v3 = measure()
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
					cur = 3
					while True:
						d0 = x4 > v0 or x5 > v0 or v0 > v2
						d1 = x5 > v1 or x6 > v1 or v1 > v2
						d2 = v0 > v2 or v1 > v2 or v2 > v3
						d3 = v2 > v3 or v3 > x7
						if cur == 0:
							if d2:
								move(North)
								cur = 2
							elif d1:
								move(West)
								move(North)
								cur = 1
							elif d3:
								move(East)
								move(North)
								cur = 3
							elif d0:
								q = 0
							else:
								break
						elif cur == 1:
							if d2:
								move(East)
								cur = 2
							elif d0:
								move(East)
								move(South)
								cur = 0
							elif d3:
								move(East)
								move(East)
								cur = 3
							elif d1:
								q = 0
							else:
								break
						elif cur == 2:
							if d0:
								move(South)
								cur = 0
							elif d1:
								move(West)
								cur = 1
							elif d3:
								move(East)
								cur = 3
							elif d2:
								q = 0
							else:
								break
						elif cur == 3:
							if d2:
								move(West)
								cur = 2
							elif d0:
								move(West)
								move(South)
								cur = 0
							elif d1:
								move(West)
								move(West)
								cur = 1
							elif d3:
								q = 0
							else:
								break
						if cur == 0:
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
							while v2 < v0:
								swap(North)
								q = v2
								v2 = v0
								v0 = q
								x4 = measure(South)
								x5 = measure(West)
								if not x4 <= v0 >= x5:
									if x5 > x4:
										swap(West)
										v0 = measure()
										x5 = measure(West)
									else:
										swap(South)
										v0 = measure()
										x4 = measure(South)
						elif cur == 1:
							x5 = measure(South)
							x6 = measure(West)
							if not x5 <= v1 >= x6:
								if x6 > x5:
									swap(West)
									v1 = measure()
									x6 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x5 = measure(South)
							while v2 < v1:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
								x5 = measure(South)
								x6 = measure(West)
								if not x5 <= v1 >= x6:
									if x6 > x5:
										swap(West)
										v1 = measure()
										x6 = measure(West)
									else:
										swap(South)
										v1 = measure()
										x5 = measure(South)
						elif cur == 2:
							if not v0 <= v2 >= v1:
								if v1 > v0:
									swap(West)
									q = v1
									v1 = v2
									v2 = q
								else:
									swap(South)
									q = v0
									v0 = v2
									v2 = q
							while v3 < v2:
								swap(East)
								q = v3
								v3 = v2
								v2 = q
								if not v0 <= v2 >= v1:
									if v1 > v0:
										swap(West)
										q = v1
										v1 = v2
										v2 = q
									else:
										swap(South)
										q = v0
										v0 = v2
										v2 = q
						elif cur == 3:
							x7 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
								x7 = measure(East)
							if x7 < v3:
								swap(East)
								v3 = measure()
								x7 = measure(East)
								if v2 > v3:
									swap(West)
									q = v2
									v2 = v3
									v3 = q
					if cur == 1:
						move(East)
						move(East)
						move(East)
					elif cur == 2:
						move(East)
						move(East)
					elif cur == 3:
						move(East)
					else:
						move(East)
						move(East)
						move(North)
					if measure() < measure(South):
						swap(South)
					move(South)
					if measure() > measure(East):
						swap(East)
					move(East)
					if measure() < measure(South):
						swap(South)
					move(South)
					if measure() > measure(East):
						swap(East)
					move(East)
					if measure() < measure(South):
						swap(South)
					move(South)
					if measure() > measure(East):
						swap(East)
					if tl + 0.9676 > hb + 2.50:
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
				spawn_drone(w29)
				def w8():
					move(West)
					move(West)
					move(West)
					move(West)
					move(West)
					move(West)
					move(West)
					move(West)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(West)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(North)
					move(North)
					till()
					plant(Entities.Cactus)
					move(North)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(East)
					move(North)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(West)
					move(South)
					till()
					plant(Entities.Cactus)
					move(South)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					tl = get_time()
					xcas_u(North)
					move(East)
					move(East)
					move(North)
					v3 = measure()
					while v3 == None:
						v3 = measure()
					v1 = measure(South)
					while v1 == None:
						v1 = measure(South)
					x7 = measure(North)
					while x7 == None:
						x7 = measure(North)
					x5 = measure(East)
					while x5 == None:
						x5 = measure(East)
					if not x7 >= v3 <= x5:
						if x5 < x7:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x7 = measure(North)
					while v1 > v3:
						swap(South)
						q = v1
						v1 = v3
						v3 = q
						x7 = measure(North)
						x5 = measure(East)
						if not x7 >= v3 <= x5:
							if x5 < x7:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x7 = measure(North)
					move(South)
					v0 = measure(West)
					while v0 == None:
						v0 = measure(West)
					v2 = measure(East)
					while v2 == None:
						v2 = measure(East)
					while True:
						if v2 < v1:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						elif v3 < v1 and not (x7 < v1 or x5 < v1):
							swap(North)
							q = v3
							v3 = v1
							v1 = q
						elif v0 > v1:
							swap(West)
							q = v0
							v0 = v1
							v1 = q
						else:
							break
					move(East)
					x5 = measure(North)
					while x5 == None:
						x5 = measure(North)
					x6 = measure(East)
					while x6 == None:
						x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
					move(West)
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
					while v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
					move(West)
					x4 = measure(West)
					while x4 == None:
						x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
					if v1 < v0:
						swap(East)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
					cur = 0
					while True:
						d0 = x4 > v0 or v0 > v1
						d1 = v0 > v1 or v1 > v3 or v1 > v2
						d2 = v1 > v2 or v2 > x5 or v2 > x6
						d3 = v1 > v3 or v3 > x7 or v3 > x5
						if cur == 0:
							if d1:
								move(East)
								cur = 1
							elif d2:
								move(East)
								move(East)
								cur = 2
							elif d3:
								move(East)
								move(North)
								cur = 3
							elif d0:
								q = 0
							else:
								break
						elif cur == 1:
							if d2:
								move(East)
								cur = 2
							elif d0:
								move(West)
								cur = 0
							elif d3:
								move(North)
								cur = 3
							elif d1:
								q = 0
							else:
								break
						elif cur == 2:
							if d1:
								move(West)
								cur = 1
							elif d0:
								move(West)
								move(West)
								cur = 0
							elif d3:
								move(West)
								move(North)
								cur = 3
							elif d2:
								q = 0
							else:
								break
						elif cur == 3:
							if d1:
								move(South)
								cur = 1
							elif d2:
								move(East)
								move(South)
								cur = 2
							elif d0:
								move(West)
								move(South)
								cur = 0
							elif d3:
								q = 0
							else:
								break
						if cur == 0:
							x4 = measure(West)
							if x4 > v0:
								swap(West)
								v0 = measure()
								x4 = measure(West)
							if v1 < v0:
								swap(East)
								q = v1
								v1 = v0
								v0 = q
								x4 = measure(West)
								if x4 > v0:
									swap(West)
									v0 = measure()
									x4 = measure(West)
						elif cur == 1:
							if not v3 >= v1 <= v2:
								if v2 < v3:
									swap(East)
									q = v2
									v2 = v1
									v1 = q
								else:
									swap(North)
									q = v3
									v3 = v1
									v1 = q
							while v0 > v1:
								swap(West)
								q = v0
								v0 = v1
								v1 = q
								if not v3 >= v1 <= v2:
									if v2 < v3:
										swap(East)
										q = v2
										v2 = v1
										v1 = q
									else:
										swap(North)
										q = v3
										v3 = v1
										v1 = q
						elif cur == 2:
							x5 = measure(North)
							x6 = measure(East)
							if not x5 >= v2 <= x6:
								if x6 < x5:
									swap(East)
									v2 = measure()
									x6 = measure(East)
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
							while v1 > v2:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
								x5 = measure(North)
								x6 = measure(East)
								if not x5 >= v2 <= x6:
									if x6 < x5:
										swap(East)
										v2 = measure()
										x6 = measure(East)
									else:
										swap(North)
										v2 = measure()
										x5 = measure(North)
						elif cur == 3:
							x7 = measure(North)
							x5 = measure(East)
							if not x7 >= v3 <= x5:
								if x5 < x7:
									swap(East)
									v3 = measure()
									x5 = measure(East)
								else:
									swap(North)
									v3 = measure()
									x7 = measure(North)
							while v1 > v3:
								swap(South)
								q = v1
								v1 = v3
								v3 = q
								x7 = measure(North)
								x5 = measure(East)
								if not x7 >= v3 <= x5:
									if x5 < x7:
										swap(East)
										v3 = measure()
										x5 = measure(East)
									else:
										swap(North)
										v3 = measure()
										x7 = measure(North)
					if cur == 0:
						move(North)
						move(North)
						move(North)
					elif cur == 1:
						move(West)
						move(North)
						move(North)
						move(North)
					elif cur == 2:
						move(West)
						move(West)
						move(North)
						move(North)
						move(North)
					else:
						move(West)
						move(North)
						move(North)
					fsaSW_N()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fsSW_NE()
					e = tl + 0.9345
					P = []
					if get_time() < e:
						move(South)
						if get_time() < e:
							move(South)
							if get_time() < e:
								move(South)
								if get_time() < e:
									move(South)
									if get_time() < e:
										move(South)
										if get_time() < e:
											move(South)
											if get_time() < e:
												move(South)
												if get_time() < e:
													move(South)
													if get_time() < e:
														move(South)
													else:
														P.append((South,))
												else:
													P.append((South, South,))
											else:
												P.append((South, South, South,))
										else:
											P.append((South, South, South, South,))
									else:
										P.append((South, South, South, South, South,))
								else:
									P.append((South, South, South, South, South, South,))
							else:
								P.append((South, South, South, South, South, South, South,))
						else:
							P.append((South, South, South, South, South, South, South, South,))
					else:
						P.append((South, South, South, South, South, South, South, South, South,))
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
					if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
						if get_entity_type() == Entities.Cactus:
							harvest()
						else:
							use_item(Items.Water)
					else:
						use_item(Items.Water)
					for q in P:
						for d in q:
							move(d)
					hb = 0
					while num_items(Items.Cactus) <= 0:
						hb = get_time()
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					if measure() > measure(North):
						swap(North)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					plant(Entities.Cactus)
					move(South)
					plant(Entities.Cactus)
					move(East)
					tw = 0
					if hb == 0:
						if use_item(Items.Water, 4):
							tw = 1
					plant(Entities.Cactus)
					tl = get_time()
					if tw:
						tl = tl - 0.0988
					if measure() < measure(West):
						swap(West)
					xcas(South, 0)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					move(West)
					if measure() > measure(North):
						swap(North)
					move(North)
					if measure() < measure(West):
						swap(West)
					if tl + 0.9676 > hb + 2.50:
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
				spawn_drone(w8)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				fsSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fsSW_NE()
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(East)
						if get_time() < e:
							move(East)
							if get_time() < e:
								move(East)
							else:
								P.append((East,))
						else:
							P.append((East, East,))
					else:
						P.append((East, East, East,))
				else:
					P.append((East, East, East, East,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				swap(South)
				pkB(None)
				pkB(East)
				pkA(East, North)
				move(West)
				plant(Entities.Cactus)
				move(North)
				tw = 0
				if hb == 0:
					if use_item(Items.Water, 4):
						tw = 1
				plant(Entities.Cactus)
				tl = get_time()
				if tw:
					tl = tl - 0.0988
				fsSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fSW_NE()
				move(East)
				move(South)
				fsW_NE()
				move(East)
				move(East)
				move(East)
				v3 = measure()
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				x6 = measure(North)
				while x6 == None:
					x6 = measure(North)
				x5 = measure(East)
				while x5 == None:
					x5 = measure(East)
				if not x6 >= v3 <= x5:
					if x5 < x6:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x6 = measure(North)
				while v1 > v3:
					swap(South)
					q = v1
					v1 = v3
					v3 = q
					x6 = measure(North)
					x5 = measure(East)
					if not x6 >= v3 <= x5:
						if x5 < x6:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x6 = measure(North)
				move(South)
				v0 = measure(West)
				while v0 == None:
					v0 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				while True:
					if v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					elif v3 < v1 and not (x6 < v1 or x5 < v1):
						swap(North)
						q = v3
						v3 = v1
						v1 = q
					elif v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
					else:
						break
				if v1 > v2 or v2 > x5:
					move(East)
					x5 = measure(North)
					if v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
					if x5 < v2:
						swap(North)
						v2 = measure()
						x5 = measure(North)
						if v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
					move(West)
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
				while v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
				move(West)
				x4 = measure(West)
				while x4 == None:
					x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
				if v1 < v0:
					swap(East)
					q = v1
					v1 = v0
					v0 = q
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
				cur = 0
				while True:
					d0 = x4 > v0 or v0 > v1
					d1 = v0 > v1 or v1 > v3 or v1 > v2
					d2 = v1 > v2 or v2 > x5
					d3 = v1 > v3 or v3 > x6 or v3 > x5
					if cur == 0:
						if d1:
							move(East)
							cur = 1
						elif d2:
							move(East)
							move(East)
							cur = 2
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d0:
							move(West)
							cur = 0
						elif d2:
							move(East)
							cur = 2
						elif d3:
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(West)
							cur = 1
						elif d0:
							move(West)
							move(West)
							cur = 0
						elif d3:
							move(West)
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d1:
							move(South)
							cur = 1
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d2:
							move(East)
							move(South)
							cur = 2
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
						if v1 < v0:
							swap(East)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(West)
							if x4 > v0:
								swap(West)
								v0 = measure()
								x4 = measure(West)
					elif cur == 1:
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
						while v0 > v1:
							swap(West)
							q = v0
							v0 = v1
							v1 = q
							if not v3 >= v1 <= v2:
								if v2 < v3:
									swap(East)
									q = v2
									v2 = v1
									v1 = q
								else:
									swap(North)
									q = v3
									v3 = v1
									v1 = q
					elif cur == 2:
						x5 = measure(North)
						if v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
						if x5 < v2:
							swap(North)
							v2 = measure()
							x5 = measure(North)
							if v1 > v2:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
					elif cur == 3:
						x6 = measure(North)
						x5 = measure(East)
						if not x6 >= v3 <= x5:
							if x5 < x6:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x6 = measure(North)
						while v1 > v3:
							swap(South)
							q = v1
							v1 = v3
							v3 = q
							x6 = measure(North)
							x5 = measure(East)
							if not x6 >= v3 <= x5:
								if x5 < x6:
									swap(East)
									v3 = measure()
									x5 = measure(East)
								else:
									swap(North)
									v3 = measure()
									x6 = measure(North)
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w14)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(South)
			move(South)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			tl = get_time()
			fsSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fsaW_NE()
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(North)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			swap(South)
			pkB(None)
			pkB(East)
			pkB(East)
			pkB(East)
			pkB(East)
			pkB(East)
			pkB(East)
			pkA(East, North)
			tl = get_time()
			tw = 0
			if use_item(Items.Water, 4):
				tl = get_time() - 0.0988
				tw = 1
			DL = tl + 0.9676
			if DL < hb + 2.58:
				DL = hb + 2.58
			TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsW_NE)
			if get_time() + 0.8100 > DL and spawn_drone(hlp, TFS, East, South, 0, 7, 8):
				if fsSW_NE_t(North) and tw:
					tl = tl - 0.0320
				move(East)
				move(South)
				own(TFS, East, South, 1, 6, DL)
			else:
				if fsSW_NE_t(North) and tw:
					tl = tl - 0.0320
				move(East)
				move(South)
				if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, East, South, 1, 7, 8):
					own(TFS, East, South, 1, 6, DL)
				else:
					fSW_NE()
					move(East)
					move(South)
					if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, East, South, 2, 7, 8):
						own(TFS, East, South, 2, 6, DL)
					else:
						fSW_NE()
						move(East)
						move(South)
						if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, East, South, 3, 7, 8):
							own(TFS, East, South, 3, 6, DL)
						else:
							fSW_NE()
							move(East)
							move(South)
							if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, East, South, 4, 8, 8):
								own(TFS, East, South, 4, 7, DL)
							else:
								fSW_NE()
								move(East)
								move(South)
								if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, East, South, 5, 8, 8):
									own(TFS, East, South, 5, 7, DL)
								else:
									fSW_NE()
									move(East)
									move(South)
									if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, East, South, 6, 8, 8):
										own(TFS, East, South, 6, 7, DL)
									else:
										fSW_NE()
										move(East)
										move(South)
										fSW_NE()
										move(East)
										move(South)
										fsW_NE()
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w7)
		def w17():
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			def w9():
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				use_item(Items.Water, 4)
				plant(Entities.Cactus)
				tl = get_time() - 0.0940
				move(East)
				fsSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fsSW_NE()
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(East)
						if get_time() < e:
							move(East)
						else:
							P.append((East,))
					else:
						P.append((East, East,))
				else:
					P.append((East, East, East,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(North)
				pkB(None)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkA(East, North)
				move(West)
				tw = 0
				if hb == 0:
					tw = use_item(Items.Water, 4)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				tl = get_time()
				if use_item(Items.Fertilizer):
					if tw:
						tl = get_time() - 0.1940
					else:
						tl = get_time() - 0.0988
				DL = tl + 0.9676
				if DL < hb + 2.58:
					DL = hb + 2.58
				TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
				if get_time() + 0.8100 > DL and spawn_drone(hlp, TFS, East, South, 0, 7, 8):
					own(TFS, East, South, 0, 6, DL)
				else:
					fsSW_NE()
					move(East)
					move(South)
					if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, East, South, 1, 7, 8):
						own(TFS, East, South, 1, 6, DL)
					else:
						fSW_NE()
						move(East)
						move(South)
						if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, East, South, 2, 7, 8):
							own(TFS, East, South, 2, 6, DL)
						else:
							fSW_NE()
							move(East)
							move(South)
							if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, East, South, 3, 7, 8):
								own(TFS, East, South, 3, 6, DL)
							else:
								fSW_NE()
								move(East)
								move(South)
								if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, East, South, 4, 8, 8):
									own(TFS, East, South, 4, 7, DL)
								else:
									fSW_NE()
									move(East)
									move(South)
									if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, East, South, 5, 8, 8):
										own(TFS, East, South, 5, 7, DL)
									else:
										fSW_NE()
										move(East)
										move(South)
										if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, East, South, 6, 8, 8):
											own(TFS, East, South, 6, 7, DL)
										else:
											fSW_NE()
											move(East)
											move(South)
											fSW_NE()
											move(East)
											move(South)
											fsSW_NE()
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w9)
			move(West)
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(East)
			move(South)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			move(South)
			till()
			plant(Entities.Cactus)
			tl = get_time()
			move(South)
			fsSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fsSW_NE()
			e = tl + 0.9345
			P = []
			if get_time() < e:
				move(East)
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(South)
					else:
						P.append((South,))
				else:
					P.append((East, South,))
			else:
				P.append((East, East, South,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(South)
			pkC(None)
			pkC(West)
			pkC(West)
			pkC(West)
			pkC(West)
			pkC(West)
			pkC(West)
			pkA(West, South)
			tl = get_time()
			if hb == 0:
				if use_item(Items.Water, 4):
					tl = get_time() - 0.0988
			DL = tl + 0.9676
			if DL < hb + 2.58:
				DL = hb + 2.58
			TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
			if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, West, North, 0, 6, 7):
				own(TFS, West, North, 0, 5, DL)
			else:
				fsSW_NE()
				move(West)
				move(North)
				if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, West, North, 1, 6, 7):
					own(TFS, West, North, 1, 5, DL)
				else:
					fSW_NE()
					move(West)
					move(North)
					if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, West, North, 2, 6, 7):
						own(TFS, West, North, 2, 5, DL)
					else:
						fSW_NE()
						move(West)
						move(North)
						if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, West, North, 3, 7, 7):
							own(TFS, West, North, 3, 6, DL)
						else:
							fSW_NE()
							move(West)
							move(North)
							if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, West, North, 4, 7, 7):
								own(TFS, West, North, 4, 6, DL)
							else:
								fSW_NE()
								move(West)
								move(North)
								if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, West, North, 5, 7, 7):
									own(TFS, West, North, 5, 6, DL)
								else:
									fSW_NE()
									move(West)
									move(North)
									fSW_NE()
									move(West)
									move(North)
									fsSW_NE()
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w17)
		move(North)
		move(North)
		move(North)
		move(North)
		move(North)
		move(North)
		def w13():
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			move(West)
			move(West)
			move(West)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(South)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(South)
			till()
			use_item(Items.Water, 4)
			plant(Entities.Cactus)
			tl = get_time() - 0.0940
			move(South)
			fsSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fsSW_NE()
			e = tl + 0.9345
			P = []
			if get_time() < e:
				move(South)
				if get_time() < e:
					move(South)
					if get_time() < e:
						move(South)
					else:
						P.append((South,))
				else:
					P.append((South, South,))
			else:
				P.append((South, South, South,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(South)
			pkC(None)
			pkC(West)
			pkC(West)
			pkA(West, South)
			move(East)
			move(South)
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			swap(East)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(North)
			tw = 0
			if hb == 0:
				if use_item(Items.Water, 4):
					tw = 1
			plant(Entities.Cactus)
			tl = get_time()
			if tw:
				tl = tl - 0.0988
			if measure() < measure(South):
				swap(South)
				if tw:
					tl = tl - 0.0320
			move(East)
			move(East)
			v3 = measure()
			v1 = measure(South)
			while v1 == None:
				v1 = measure(South)
			x7 = measure(North)
			while x7 == None:
				x7 = measure(North)
			x5 = measure(East)
			while x5 == None:
				x5 = measure(East)
			if not x7 >= v3 <= x5:
				if x5 < x7:
					swap(East)
					v3 = measure()
					x5 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x7 = measure(North)
			while v1 > v3:
				swap(South)
				q = v1
				v1 = v3
				v3 = q
				x7 = measure(North)
				x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
			move(South)
			v0 = measure(West)
			while v0 == None:
				v0 = measure(West)
			v2 = measure(East)
			while v2 == None:
				v2 = measure(East)
			while True:
				if v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				elif v3 < v1 and not (x7 < v1 or x5 < v1):
					swap(North)
					q = v3
					v3 = v1
					v1 = q
				elif v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
				else:
					break
			move(East)
			x5 = measure(North)
			x6 = measure(East)
			while x6 == None:
				x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
			move(West)
			if not v3 >= v1 <= v2:
				if v2 < v3:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				else:
					swap(North)
					q = v3
					v3 = v1
					v1 = q
			while v0 > v1:
				swap(West)
				q = v0
				v0 = v1
				v1 = q
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
			move(West)
			x4 = measure(West)
			while x4 == None:
				x4 = measure(West)
			if x4 > v0:
				swap(West)
				v0 = measure()
				x4 = measure(West)
			if v1 < v0:
				swap(East)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
			cur = 0
			while True:
				d0 = x4 > v0 or v0 > v1
				d1 = v0 > v1 or v1 > v3 or v1 > v2
				d2 = v1 > v2 or v2 > x5 or v2 > x6
				d3 = v1 > v3 or v3 > x7 or v3 > x5
				if cur == 0:
					if d1:
						move(East)
						cur = 1
					elif d2:
						move(East)
						move(East)
						cur = 2
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d2:
						move(East)
						cur = 2
					elif d0:
						move(West)
						cur = 0
					elif d3:
						move(North)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d1:
						move(West)
						cur = 1
					elif d0:
						move(West)
						move(West)
						cur = 0
					elif d3:
						move(West)
						move(North)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d1:
						move(South)
						cur = 1
					elif d2:
						move(East)
						move(South)
						cur = 2
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
					if v1 < v0:
						swap(East)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
				elif cur == 1:
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
					while v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
				elif cur == 2:
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
				elif cur == 3:
					x7 = measure(North)
					x5 = measure(East)
					if not x7 >= v3 <= x5:
						if x5 < x7:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x7 = measure(North)
					while v1 > v3:
						swap(South)
						q = v1
						v1 = v3
						v3 = q
						x7 = measure(North)
						x5 = measure(East)
						if not x7 >= v3 <= x5:
							if x5 < x7:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x7 = measure(North)
			if cur == 0:
				move(North)
				move(North)
				move(North)
			elif cur == 1:
				move(West)
				move(North)
				move(North)
				move(North)
			elif cur == 2:
				move(West)
				move(West)
				move(North)
				move(North)
				move(North)
			else:
				move(West)
				move(North)
				move(North)
			fsSW_N()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fsSW_NE()
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w13)
		move(West)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		if measure() < measure(South):
			swap(South)
		move(West)
		move(West)
		move(West)
		move(North)
		till()
		plant(Entities.Cactus)
		move(North)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		tl = get_time()
		move(East)
		move(East)
		move(South)
		fsSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		i_v = measure()
		while i_v == None:
			i_v = measure()
		i_w = measure(West)
		while i_w == None:
			i_w = measure(West)
		if i_w > i_v:
			swap(West)
			i_q = i_w
			i_w = i_v
			i_v = i_q
		i_a = measure(North)
		while i_a == None:
			i_a = measure(North)
		i_b = measure(East)
		while i_b == None:
			i_b = measure(East)
		while not i_a >= i_v <= i_b:
			if i_b < i_a:
				swap(East)
				i_q = i_b
				i_b = i_v
				i_v = i_q
			else:
				swap(North)
				i_q = i_a
				i_a = i_v
				i_v = i_q
			if i_w > i_v:
				swap(West)
				i_q = i_w
				i_w = i_v
				i_v = i_q
		move(East)
		move(East)
		move(South)
		v0 = measure()
		while v0 == None:
			v0 = measure()
		x4 = measure(South)
		while x4 == None:
			x4 = measure(South)
		x5 = measure(West)
		while x5 == None:
			x5 = measure(West)
		v2 = measure(East)
		while v2 == None:
			v2 = measure(East)
		if not x4 <= v0 >= x5:
			if x5 > x4:
				swap(West)
				v0 = measure()
				x5 = measure(West)
			else:
				swap(South)
				v0 = measure()
				x4 = measure(South)
		while v2 < v0:
			swap(East)
			q = v2
			v2 = v0
			v0 = q
			x4 = measure(South)
			x5 = measure(West)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
		move(East)
		v1 = measure(South)
		while v1 == None:
			v1 = measure(South)
		v3 = measure(North)
		while v3 == None:
			v3 = measure(North)
		while True:
			if v1 > v2:
				swap(South)
				q = v1
				v1 = v2
				v2 = q
			elif v0 > v2 and not (x4 > v2 or x5 > v2):
				swap(West)
				q = v0
				v0 = v2
				v2 = q
			elif v3 < v2:
				swap(North)
				q = v3
				v3 = v2
				v2 = q
			else:
				break
		move(South)
		x6 = measure(South)
		while x6 == None:
			x6 = measure(South)
		x4 = measure(West)
		while x4 == None:
			x4 = measure(West)
		if not x6 <= v1 >= x4:
			if x4 > x6:
				swap(West)
				v1 = measure()
				x4 = measure(West)
			else:
				swap(South)
				v1 = measure()
				x6 = measure(South)
		while v2 < v1:
			swap(North)
			q = v2
			v2 = v1
			v1 = q
			x6 = measure(South)
			x4 = measure(West)
			if not x6 <= v1 >= x4:
				if x4 > x6:
					swap(West)
					v1 = measure()
					x4 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x6 = measure(South)
		move(North)
		if not v1 <= v2 >= v0:
			if v0 > v1:
				swap(West)
				q = v0
				v0 = v2
				v2 = q
			else:
				swap(South)
				q = v1
				v1 = v2
				v2 = q
		while v3 < v2:
			swap(North)
			q = v3
			v3 = v2
			v2 = q
			if not v1 <= v2 >= v0:
				if v0 > v1:
					swap(West)
					q = v0
					v0 = v2
					v2 = q
				else:
					swap(South)
					q = v1
					v1 = v2
					v2 = q
		move(North)
		x7 = measure(North)
		while x7 == None:
			x7 = measure(North)
		if v2 > v3:
			swap(South)
			q = v2
			v2 = v3
			v3 = q
			x7 = measure(North)
		if x7 < v3:
			swap(North)
			v3 = measure()
			x7 = measure(North)
			if v2 > v3:
				swap(South)
				q = v2
				v2 = v3
				v3 = q
		cur = 3
		while True:
			d0 = x4 > v0 or x5 > v0 or v0 > v2
			d1 = x6 > v1 or x4 > v1 or v1 > v2
			d2 = v1 > v2 or v0 > v2 or v2 > v3
			d3 = v2 > v3 or v3 > x7
			if cur == 0:
				if d2:
					move(East)
					cur = 2
				elif d1:
					move(East)
					move(South)
					cur = 1
				elif d3:
					move(East)
					move(North)
					cur = 3
				elif d0:
					q = 0
				else:
					break
			elif cur == 1:
				if d2:
					move(North)
					cur = 2
				elif d0:
					move(West)
					move(North)
					cur = 0
				elif d3:
					move(North)
					move(North)
					cur = 3
				elif d1:
					q = 0
				else:
					break
			elif cur == 2:
				if d1:
					move(South)
					cur = 1
				elif d0:
					move(West)
					cur = 0
				elif d3:
					move(North)
					cur = 3
				elif d2:
					q = 0
				else:
					break
			elif cur == 3:
				if d2:
					move(South)
					cur = 2
				elif d1:
					move(South)
					move(South)
					cur = 1
				elif d0:
					move(West)
					move(South)
					cur = 0
				elif d3:
					q = 0
				else:
					break
			if cur == 0:
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(East)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
			elif cur == 1:
				x6 = measure(South)
				x4 = measure(West)
				if not x6 <= v1 >= x4:
					if x4 > x6:
						swap(West)
						v1 = measure()
						x4 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x6 = measure(South)
				while v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
					x6 = measure(South)
					x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
			elif cur == 2:
				if not v1 <= v2 >= v0:
					if v0 > v1:
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					else:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
				while v3 < v2:
					swap(North)
					q = v3
					v3 = v2
					v2 = q
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
			elif cur == 3:
				x7 = measure(North)
				if v2 > v3:
					swap(South)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(North)
				if x7 < v3:
					swap(North)
					v3 = measure()
					x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
		if cur == 1:
			move(North)
			move(North)
			move(North)
			move(North)
			move(West)
		elif cur == 2:
			move(North)
			move(North)
			move(North)
			move(West)
		elif cur == 3:
			move(North)
			move(North)
			move(West)
		else:
			move(North)
			move(North)
			move(North)
		fsaSW_N()
		e = tl + 0.9345
		P = []
		if get_time() < e:
			move(East)
			if get_time() < e:
				move(South)
			else:
				P.append((South,))
		else:
			P.append((East, South,))
		wuT = tl + 0.9676
		while get_time() < wuT:
			q = 0
		if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
			if get_entity_type() == Entities.Cactus:
				harvest()
			else:
				use_item(Items.Water)
		else:
			use_item(Items.Water)
		for q in P:
			for d in q:
				move(d)
		hb = 0
		while num_items(Items.Cactus) <= 0:
			hb = get_time()
		plant(Entities.Cactus)
		move(South)
		plant(Entities.Cactus)
		swap(South)
		plant(Entities.Cactus)
		move(South)
		move(South)
		plant(Entities.Cactus)
		swap(South)
		plant(Entities.Cactus)
		move(West)
		plant(Entities.Cactus)
		move(North)
		plant(Entities.Cactus)
		move(West)
		plant(Entities.Cactus)
		move(North)
		plant(Entities.Cactus)
		if measure() < measure(South):
			swap(South)
		move(West)
		plant(Entities.Cactus)
		move(North)
		plant(Entities.Cactus)
		move(West)
		plant(Entities.Cactus)
		swap(South)
		pkB(None)
		pkB(East)
		pkA(East, North)
		tl = get_time()
		if hb == 0:
			if use_item(Items.Water, 4):
				tl = get_time() - 0.0988
		fsSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fsW_NE()
		move(East)
		move(East)
		move(South)
		v0 = measure()
		x4 = measure(South)
		while x4 == None:
			x4 = measure(South)
		x5 = measure(West)
		while x5 == None:
			x5 = measure(West)
		v2 = measure(East)
		while v2 == None:
			v2 = measure(East)
		if not x4 <= v0 >= x5:
			if x5 > x4:
				swap(West)
				v0 = measure()
				x5 = measure(West)
			else:
				swap(South)
				v0 = measure()
				x4 = measure(South)
		while v2 < v0:
			swap(East)
			q = v2
			v2 = v0
			v0 = q
			x4 = measure(South)
			x5 = measure(West)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
		move(East)
		v1 = measure(South)
		while v1 == None:
			v1 = measure(South)
		v3 = measure(North)
		while v3 == None:
			v3 = measure(North)
		while True:
			if v1 > v2:
				swap(South)
				q = v1
				v1 = v2
				v2 = q
			elif v0 > v2 and not (x4 > v2 or x5 > v2):
				swap(West)
				q = v0
				v0 = v2
				v2 = q
			elif v3 < v2:
				swap(North)
				q = v3
				v3 = v2
				v2 = q
			else:
				break
		move(South)
		x6 = measure(South)
		while x6 == None:
			x6 = measure(South)
		x4 = measure(West)
		if not x6 <= v1 >= x4:
			if x4 > x6:
				swap(West)
				v1 = measure()
				x4 = measure(West)
			else:
				swap(South)
				v1 = measure()
				x6 = measure(South)
		while v2 < v1:
			swap(North)
			q = v2
			v2 = v1
			v1 = q
			x6 = measure(South)
			x4 = measure(West)
			if not x6 <= v1 >= x4:
				if x4 > x6:
					swap(West)
					v1 = measure()
					x4 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x6 = measure(South)
		move(North)
		if not v1 <= v2 >= v0:
			if v0 > v1:
				swap(West)
				q = v0
				v0 = v2
				v2 = q
			else:
				swap(South)
				q = v1
				v1 = v2
				v2 = q
		while v3 < v2:
			swap(North)
			q = v3
			v3 = v2
			v2 = q
			if not v1 <= v2 >= v0:
				if v0 > v1:
					swap(West)
					q = v0
					v0 = v2
					v2 = q
				else:
					swap(South)
					q = v1
					v1 = v2
					v2 = q
		move(North)
		x7 = measure(North)
		while x7 == None:
			x7 = measure(North)
		if v2 > v3:
			swap(South)
			q = v2
			v2 = v3
			v3 = q
			x7 = measure(North)
		if x7 < v3:
			swap(North)
			v3 = measure()
			x7 = measure(North)
			if v2 > v3:
				swap(South)
				q = v2
				v2 = v3
				v3 = q
		cur = 3
		while True:
			d0 = x4 > v0 or x5 > v0 or v0 > v2
			d1 = x6 > v1 or x4 > v1 or v1 > v2
			d2 = v1 > v2 or v0 > v2 or v2 > v3
			d3 = v2 > v3 or v3 > x7
			if cur == 0:
				if d2:
					move(East)
					cur = 2
				elif d1:
					move(East)
					move(South)
					cur = 1
				elif d3:
					move(East)
					move(North)
					cur = 3
				elif d0:
					q = 0
				else:
					break
			elif cur == 1:
				if d2:
					move(North)
					cur = 2
				elif d0:
					move(West)
					move(North)
					cur = 0
				elif d3:
					move(North)
					move(North)
					cur = 3
				elif d1:
					q = 0
				else:
					break
			elif cur == 2:
				if d0:
					move(West)
					cur = 0
				elif d1:
					move(South)
					cur = 1
				elif d3:
					move(North)
					cur = 3
				elif d2:
					q = 0
				else:
					break
			elif cur == 3:
				if d2:
					move(South)
					cur = 2
				elif d0:
					move(West)
					move(South)
					cur = 0
				elif d1:
					move(South)
					move(South)
					cur = 1
				elif d3:
					q = 0
				else:
					break
			if cur == 0:
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(East)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
			elif cur == 1:
				x6 = measure(South)
				x4 = measure(West)
				if not x6 <= v1 >= x4:
					if x4 > x6:
						swap(West)
						v1 = measure()
						x4 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x6 = measure(South)
				while v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
					x6 = measure(South)
					x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
			elif cur == 2:
				if not v1 <= v2 >= v0:
					if v0 > v1:
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					else:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
				while v3 < v2:
					swap(North)
					q = v3
					v3 = v2
					v2 = q
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
			elif cur == 3:
				x7 = measure(North)
				if v2 > v3:
					swap(South)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(North)
				if x7 < v3:
					swap(North)
					v3 = measure()
					x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
		if tl + 0.9676 > hb + 2.50:
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
	spawn_drone(w22)
	def w16():
		def w18():
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			move(North)
			def w25():
				move(West)
				move(North)
				def w23():
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					if measure() > measure(East):
						swap(East)
					move(North)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					move(West)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(West)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					move(North)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(North)
					till()
					plant(Entities.Cactus)
					move(West)
					till()
					plant(Entities.Cactus)
					move(East)
					move(East)
					till()
					plant(Entities.Cactus)
					move(East)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					move(South)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					move(South)
					till()
					plant(Entities.Cactus)
					move(East)
					till()
					plant(Entities.Cactus)
					tl = get_time()
					move(East)
					move(South)
					move(South)
					fsSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fsSW_NE()
					e = tl + 0.9345
					P = []
					if get_time() < e:
						move(North)
					else:
						P.append((North,))
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
					if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
						if get_entity_type() == Entities.Cactus:
							harvest()
						else:
							use_item(Items.Water)
					else:
						use_item(Items.Water)
					for q in P:
						for d in q:
							move(d)
					hb = 0
					while num_items(Items.Cactus) <= 0:
						hb = get_time()
					plant(Entities.Cactus)
					move(South)
					pkC(None)
					pkC(West)
					pkC(West)
					pkC(West)
					pkC(West)
					pkC(West)
					pkC(West)
					pkA(West, South)
					tl = get_time()
					if hb == 0:
						if use_item(Items.Water, 4):
							tl = get_time() - 0.0988
					move(South)
					xcas(East, 1)
					move(North)
					fsSW_N()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fSW_NE()
					move(West)
					move(North)
					fsSW_NE()
					if tl + 0.9676 > hb + 2.50:
						wuT = tl + 0.9676
						while get_time() < wuT:
							q = 0
				spawn_drone(w23)
				move(North)
				move(North)
				move(North)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				use_item(Items.Water, 4)
				plant(Entities.Cactus)
				tl = get_time() - 0.0940
				move(West)
				move(West)
				move(West)
				move(West)
				fsSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fsaS_NE()
				move(West)
				move(North)
				move(North)
				v0 = measure()
				while v0 == None:
					v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(North)
				while v2 == None:
					v2 = measure(North)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(North)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(North)
				v1 = measure(West)
				while v1 == None:
					v1 = measure(West)
				v3 = measure(East)
				while v3 == None:
					v3 = measure(East)
				while True:
					if v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(South)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(West)
				x5 = measure(South)
				while x5 == None:
					x5 = measure(South)
				x6 = measure(West)
				while x6 == None:
					x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
				while v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
				move(East)
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
				while v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
				move(East)
				x7 = measure(East)
				while x7 == None:
					x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(East)
				if x7 < v3:
					swap(East)
					v3 = measure()
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x5 > v1 or x6 > v1 or v1 > v2
					d2 = v0 > v2 or v1 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(North)
							cur = 2
						elif d1:
							move(West)
							move(North)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(East)
							cur = 2
						elif d0:
							move(East)
							move(South)
							cur = 0
						elif d3:
							move(East)
							move(East)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d0:
							move(South)
							cur = 0
						elif d1:
							move(West)
							cur = 1
						elif d3:
							move(East)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(West)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d1:
							move(West)
							move(West)
							cur = 1
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(North)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
						while v2 < v1:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
							x5 = measure(South)
							x6 = measure(West)
							if not x5 <= v1 >= x6:
								if x6 > x5:
									swap(West)
									v1 = measure()
									x6 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x5 = measure(South)
					elif cur == 2:
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
						while v3 < v2:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
							if not v0 <= v2 >= v1:
								if v1 > v0:
									swap(West)
									q = v1
									v1 = v2
									v2 = q
								else:
									swap(South)
									q = v0
									v0 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(East)
						if x7 < v3:
							swap(East)
							v3 = measure()
							x7 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
				c = cur
				e = tl + 0.9345
				P = []
				if c == 0:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(West)
								if get_time() < e:
									move(South)
								else:
									P.append((South,))
							else:
								P.append((West, South,))
						else:
							P.append((West, West, South,))
					else:
						P.append((West, West, West, South,))
				elif c == 1:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(South)
								if get_time() < e:
									move(South)
								else:
									P.append((South,))
							else:
								P.append((South, South,))
						else:
							P.append((West, South, South,))
					else:
						P.append((West, West, South, South,))
				elif c == 2:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(West)
								if get_time() < e:
									move(South)
									if get_time() < e:
										move(South)
									else:
										P.append((South,))
								else:
									P.append((South, South,))
							else:
								P.append((West, South, South,))
						else:
							P.append((West, West, South, South,))
					else:
						P.append((West, West, West, South, South,))
				elif c == 3:
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(West)
								if get_time() < e:
									move(West)
									if get_time() < e:
										move(South)
										if get_time() < e:
											move(South)
										else:
											P.append((South,))
									else:
										P.append((South, South,))
								else:
									P.append((West, South, South,))
							else:
								P.append((West, West, South, South,))
						else:
							P.append((West, West, West, South, South,))
					else:
						P.append((West, West, West, West, South, South,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				swap(South)
				plant(Entities.Cactus)
				swap(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				swap(West)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				plant(Entities.Cactus)
				swap(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				swap(South)
				plant(Entities.Cactus)
				tl = get_time()
				if hb == 0:
					if use_item(Items.Water, 4):
						tl = get_time() - 0.0988
				fsSW_NE()
				move(West)
				move(North)
				i_v = measure()
				i_s = measure(South)
				if i_s > i_v:
					swap(South)
					i_q = i_s
					i_s = i_v
					i_v = i_q
				i_a = measure(North)
				i_b = measure(East)
				while not i_a >= i_v <= i_b:
					if i_b < i_a:
						swap(East)
						i_q = i_b
						i_b = i_v
						i_v = i_q
					else:
						swap(North)
						i_q = i_a
						i_a = i_v
						i_v = i_q
					if i_s > i_v:
						swap(South)
						i_q = i_s
						i_s = i_v
						i_v = i_q
				move(West)
				move(North)
				move(North)
				v0 = measure()
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				x5 = measure(West)
				while x5 == None:
					x5 = measure(West)
				v2 = measure(North)
				while v2 == None:
					v2 = measure(North)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(North)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				move(North)
				v1 = measure(West)
				while v1 == None:
					v1 = measure(West)
				v3 = measure(East)
				while v3 == None:
					v3 = measure(East)
				while True:
					if v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					elif v0 > v2 and not (x4 > v2 or x5 > v2):
						swap(South)
						q = v0
						v0 = v2
						v2 = q
					elif v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
					else:
						break
				move(West)
				x5 = measure(South)
				x6 = measure(West)
				while x6 == None:
					x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
				while v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
				move(East)
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
				while v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
				move(East)
				x7 = measure(East)
				while x7 == None:
					x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(East)
				if x7 < v3:
					swap(East)
					v3 = measure()
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
				cur = 3
				while True:
					d0 = x4 > v0 or x5 > v0 or v0 > v2
					d1 = x5 > v1 or x6 > v1 or v1 > v2
					d2 = v0 > v2 or v1 > v2 or v2 > v3
					d3 = v2 > v3 or v3 > x7
					if cur == 0:
						if d2:
							move(North)
							cur = 2
						elif d1:
							move(West)
							move(North)
							cur = 1
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(East)
							cur = 2
						elif d0:
							move(East)
							move(South)
							cur = 0
						elif d3:
							move(East)
							move(East)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(West)
							cur = 1
						elif d0:
							move(South)
							cur = 0
						elif d3:
							move(East)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d2:
							move(West)
							cur = 2
						elif d1:
							move(West)
							move(West)
							cur = 1
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
						while v2 < v0:
							swap(North)
							q = v2
							v2 = v0
							v0 = q
							x4 = measure(South)
							x5 = measure(West)
							if not x4 <= v0 >= x5:
								if x5 > x4:
									swap(West)
									v0 = measure()
									x5 = measure(West)
								else:
									swap(South)
									v0 = measure()
									x4 = measure(South)
					elif cur == 1:
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
						while v2 < v1:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
							x5 = measure(South)
							x6 = measure(West)
							if not x5 <= v1 >= x6:
								if x6 > x5:
									swap(West)
									v1 = measure()
									x6 = measure(West)
								else:
									swap(South)
									v1 = measure()
									x5 = measure(South)
					elif cur == 2:
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
						while v3 < v2:
							swap(East)
							q = v3
							v3 = v2
							v2 = q
							if not v0 <= v2 >= v1:
								if v1 > v0:
									swap(West)
									q = v1
									v1 = v2
									v2 = q
								else:
									swap(South)
									q = v0
									v0 = v2
									v2 = q
					elif cur == 3:
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
							x7 = measure(East)
						if x7 < v3:
							swap(East)
							v3 = measure()
							x7 = measure(East)
							if v2 > v3:
								swap(West)
								q = v2
								v2 = v3
								v3 = q
				if cur == 1:
					move(East)
					move(East)
					move(East)
					move(East)
					move(South)
				elif cur == 2:
					move(East)
					move(East)
					move(East)
					move(South)
				elif cur == 3:
					move(East)
					move(East)
					move(South)
				else:
					move(East)
					move(East)
					move(East)
				i_v = measure()
				i_s = measure(South)
				i_w = measure(West)
				if not i_s <= i_v >= i_w:
					if i_w > i_s:
						swap(West)
						i_q = i_w
						i_w = i_v
						i_v = i_q
					else:
						swap(South)
						i_q = i_s
						i_s = i_v
						i_v = i_q
				i_a = measure(East)
				while i_a < i_v:
					swap(East)
					i_q = i_a
					i_a = i_v
					i_v = i_q
					if not i_s <= i_v >= i_w:
						if i_w > i_s:
							swap(West)
							i_q = i_w
							i_w = i_v
							i_v = i_q
						else:
							swap(South)
							i_q = i_s
							i_s = i_v
							i_v = i_q
				move(East)
				move(South)
				fsSW_NE()
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w25)
			def w4():
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				move(South)
				fsSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fsSW_NE()
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(East)
						if get_time() < e:
							move(South)
							if get_time() < e:
								move(South)
							else:
								P.append((South,))
						else:
							P.append((South, South,))
					else:
						P.append((East, South, South,))
				else:
					P.append((East, East, South, South,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				swap(North)
				pkC(None)
				pkC(West)
				pkC(West)
				pkC(West)
				pkC(West)
				pkC(West)
				pkA(West, South)
				move(East)
				plant(Entities.Cactus)
				move(South)
				if use_item(Items.Water, 4):
					plant(Entities.Cactus)
					tw = get_time() - 0.0988
				else:
					plant(Entities.Cactus)
					tw = 0
				tl = get_time()
				if tw:
					tl = tw
				DL = tl + 0.9676
				if DL < hb + 2.58:
					DL = hb + 2.58
				TFS = (fsSW_N, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
				if get_time() + 0.8100 > DL and spawn_drone(hlp, TFS, West, North, 0, 7, 8):
					own(TFS, West, North, 0, 6, DL)
				else:
					fsSW_N()
					move(West)
					move(North)
					if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, West, North, 1, 7, 8):
						own(TFS, West, North, 1, 6, DL)
					else:
						fSW_NE()
						move(West)
						move(North)
						if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, West, North, 2, 7, 8):
							own(TFS, West, North, 2, 6, DL)
						else:
							fSW_NE()
							move(West)
							move(North)
							if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, West, North, 3, 7, 8):
								own(TFS, West, North, 3, 6, DL)
							else:
								fSW_NE()
								move(West)
								move(North)
								if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, West, North, 4, 8, 8):
									own(TFS, West, North, 4, 7, DL)
								else:
									fSW_NE()
									move(West)
									move(North)
									if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, West, North, 5, 8, 8):
										own(TFS, West, North, 5, 7, DL)
									else:
										fSW_NE()
										move(West)
										move(North)
										if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, West, North, 6, 8, 8):
											own(TFS, West, North, 6, 7, DL)
										else:
											fSW_NE()
											move(West)
											move(North)
											fSW_NE()
											move(West)
											move(North)
											fsSW_NE()
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w4)
			move(East)
			def w15():
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(West)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				move(South)
				move(South)
				move(South)
				move(South)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				move(West)
				move(South)
				move(South)
				fsaW_NE()
				move(East)
				move(East)
				move(East)
				v3 = measure()
				while v3 == None:
					v3 = measure()
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				x6 = measure(North)
				while x6 == None:
					x6 = measure(North)
				x5 = measure(East)
				while x5 == None:
					x5 = measure(East)
				if not x6 >= v3 <= x5:
					if x5 < x6:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x6 = measure(North)
				while v1 > v3:
					swap(South)
					q = v1
					v1 = v3
					v3 = q
					x6 = measure(North)
					x5 = measure(East)
					if not x6 >= v3 <= x5:
						if x5 < x6:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x6 = measure(North)
				move(South)
				v0 = measure(West)
				while v0 == None:
					v0 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				while True:
					if v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					elif v3 < v1 and not (x6 < v1 or x5 < v1):
						swap(North)
						q = v3
						v3 = v1
						v1 = q
					elif v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
					else:
						break
				if v1 > v2 or v2 > x5:
					move(East)
					x5 = measure(North)
					if v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
					if x5 < v2:
						swap(North)
						v2 = measure()
						x5 = measure(North)
						if v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
					move(West)
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
				while v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
				move(West)
				x4 = measure(West)
				while x4 == None:
					x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
				if v1 < v0:
					swap(East)
					q = v1
					v1 = v0
					v0 = q
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
				cur = 0
				while True:
					d0 = x4 > v0 or v0 > v1
					d1 = v0 > v1 or v1 > v3 or v1 > v2
					d2 = v1 > v2 or v2 > x5
					d3 = v1 > v3 or v3 > x6 or v3 > x5
					if cur == 0:
						if d1:
							move(East)
							cur = 1
						elif d2:
							move(East)
							move(East)
							cur = 2
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(East)
							cur = 2
						elif d0:
							move(West)
							cur = 0
						elif d3:
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(West)
							cur = 1
						elif d0:
							move(West)
							move(West)
							cur = 0
						elif d3:
							move(West)
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d1:
							move(South)
							cur = 1
						elif d2:
							move(East)
							move(South)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
						if v1 < v0:
							swap(East)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(West)
							if x4 > v0:
								swap(West)
								v0 = measure()
								x4 = measure(West)
					elif cur == 1:
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
						while v0 > v1:
							swap(West)
							q = v0
							v0 = v1
							v1 = q
							if not v3 >= v1 <= v2:
								if v2 < v3:
									swap(East)
									q = v2
									v2 = v1
									v1 = q
								else:
									swap(North)
									q = v3
									v3 = v1
									v1 = q
					elif cur == 2:
						x5 = measure(North)
						if v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
						if x5 < v2:
							swap(North)
							v2 = measure()
							x5 = measure(North)
							if v1 > v2:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
					elif cur == 3:
						x6 = measure(North)
						x5 = measure(East)
						if not x6 >= v3 <= x5:
							if x5 < x6:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x6 = measure(North)
						while v1 > v3:
							swap(South)
							q = v1
							v1 = v3
							v3 = q
							x6 = measure(North)
							x5 = measure(East)
							if not x6 >= v3 <= x5:
								if x5 < x6:
									swap(East)
									v3 = measure()
									x5 = measure(East)
								else:
									swap(North)
									v3 = measure()
									x6 = measure(North)
				if cur == 0:
					move(North)
					move(North)
					move(North)
				elif cur == 1:
					move(West)
					move(North)
					move(North)
					move(North)
				elif cur == 2:
					move(West)
					move(West)
					move(North)
					move(North)
					move(North)
				else:
					move(West)
					move(North)
					move(North)
				i_v = measure()
				while i_v == None:
					i_v = measure()
				i_s = measure(South)
				while i_s == None:
					i_s = measure(South)
				i_w = measure(West)
				while i_w == None:
					i_w = measure(West)
				if not i_s <= i_v >= i_w:
					if i_w > i_s:
						swap(West)
						i_q = i_w
						i_w = i_v
						i_v = i_q
					else:
						swap(South)
						i_q = i_s
						i_s = i_v
						i_v = i_q
				i_a = measure(North)
				while i_a == None:
					i_a = measure(North)
				while i_a < i_v:
					swap(North)
					i_q = i_a
					i_a = i_v
					i_v = i_q
					if not i_s <= i_v >= i_w:
						if i_w > i_s:
							swap(West)
							i_q = i_w
							i_w = i_v
							i_v = i_q
						else:
							swap(South)
							i_q = i_s
							i_s = i_v
							i_v = i_q
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fsSW_NE()
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
						else:
							P.append((West,))
					else:
						P.append((West, West,))
				else:
					P.append((West, West, West,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				swap(South)
				pkB(None)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkB(East)
				pkA(East, North)
				tl = get_time()
				tw = 0
				if use_item(Items.Water, 4):
					tl = get_time() - 0.0988
					tw = 1
				DL = tl + 0.9676
				if DL < hb + 2.58:
					DL = hb + 2.58
				TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
				if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, East, South, 0, 6, 7):
					if fsSW_NE_t(North) and tw:
						tl = tl - 0.0320
					move(East)
					move(South)
					own(TFS, East, South, 1, 5, DL)
				else:
					if fsSW_NE_t(North) and tw:
						tl = tl - 0.0320
					move(East)
					move(South)
					if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, East, South, 1, 6, 7):
						own(TFS, East, South, 1, 5, DL)
					else:
						fSW_NE()
						move(East)
						move(South)
						if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, East, South, 2, 6, 7):
							own(TFS, East, South, 2, 5, DL)
						else:
							fSW_NE()
							move(East)
							move(South)
							if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, East, South, 3, 7, 7):
								own(TFS, East, South, 3, 6, DL)
							else:
								fSW_NE()
								move(East)
								move(South)
								if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, East, South, 4, 7, 7):
									own(TFS, East, South, 4, 6, DL)
								else:
									fSW_NE()
									move(East)
									move(South)
									if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, East, South, 5, 7, 7):
										own(TFS, East, South, 5, 6, DL)
									else:
										fSW_NE()
										move(East)
										move(South)
										fSW_NE()
										move(East)
										move(South)
										fsSW_NE()
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w15)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			move(East)
			till()
			plant(Entities.Cactus)
			move(East)
			move(East)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			move(East)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			tl = get_time()
			move(North)
			fsSW_NE()
			move(West)
			move(North)
			faSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fsaS_NE()
			e = tl + 0.9345
			P = []
			if get_time() < e:
				move(West)
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(West)
								if get_time() < e:
									move(North)
									if get_time() < e:
										move(North)
									else:
										P.append((North,))
								else:
									P.append((North, North,))
							else:
								P.append((West, North, North,))
						else:
							P.append((West, West, North, North,))
					else:
						P.append((West, West, West, North, North,))
				else:
					P.append((West, West, West, West, North, North,))
			else:
				P.append((West, West, West, West, West, North, North,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			swap(West)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			plant(Entities.Cactus)
			swap(South)
			plant(Entities.Cactus)
			move(South)
			move(South)
			plant(Entities.Cactus)
			swap(South)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(North)
			plant(Entities.Cactus)
			move(West)
			tw = 0
			if hb == 0:
				if use_item(Items.Water, 4):
					tw = 1
			plant(Entities.Cactus)
			tl = get_time()
			if tw:
				tl = tl - 0.0988
			xcas(North, 1)
			move(East)
			v0 = measure()
			x4 = measure(South)
			while x4 == None:
				x4 = measure(South)
			x5 = measure(West)
			while x5 == None:
				x5 = measure(West)
			v2 = measure(East)
			while v2 == None:
				v2 = measure(East)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
			while v2 < v0:
				swap(East)
				q = v2
				v2 = v0
				v0 = q
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
			move(East)
			v1 = measure(South)
			while v1 == None:
				v1 = measure(South)
			v3 = measure(North)
			while v3 == None:
				v3 = measure(North)
			while True:
				if v1 > v2:
					swap(South)
					q = v1
					v1 = v2
					v2 = q
				elif v0 > v2 and not (x4 > v2 or x5 > v2):
					swap(West)
					q = v0
					v0 = v2
					v2 = q
				elif v3 < v2:
					swap(North)
					q = v3
					v3 = v2
					v2 = q
				else:
					break
			move(South)
			x6 = measure(South)
			while x6 == None:
				x6 = measure(South)
			x4 = measure(West)
			if not x6 <= v1 >= x4:
				if x4 > x6:
					swap(West)
					v1 = measure()
					x4 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x6 = measure(South)
			while v2 < v1:
				swap(North)
				q = v2
				v2 = v1
				v1 = q
				x6 = measure(South)
				x4 = measure(West)
				if not x6 <= v1 >= x4:
					if x4 > x6:
						swap(West)
						v1 = measure()
						x4 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x6 = measure(South)
			move(North)
			if not v1 <= v2 >= v0:
				if v0 > v1:
					swap(West)
					q = v0
					v0 = v2
					v2 = q
				else:
					swap(South)
					q = v1
					v1 = v2
					v2 = q
			while v3 < v2:
				swap(North)
				q = v3
				v3 = v2
				v2 = q
				if not v1 <= v2 >= v0:
					if v0 > v1:
						swap(West)
						q = v0
						v0 = v2
						v2 = q
					else:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
			move(North)
			x7 = measure(North)
			while x7 == None:
				x7 = measure(North)
			if v2 > v3:
				swap(South)
				q = v2
				v2 = v3
				v3 = q
				x7 = measure(North)
			if x7 < v3:
				swap(North)
				v3 = measure()
				x7 = measure(North)
				if v2 > v3:
					swap(South)
					q = v2
					v2 = v3
					v3 = q
			cur = 3
			while True:
				d0 = x4 > v0 or x5 > v0 or v0 > v2
				d1 = x6 > v1 or x4 > v1 or v1 > v2
				d2 = v1 > v2 or v0 > v2 or v2 > v3
				d3 = v2 > v3 or v3 > x7
				if cur == 0:
					if d2:
						move(East)
						cur = 2
					elif d1:
						move(East)
						move(South)
						cur = 1
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d2:
						move(North)
						cur = 2
					elif d0:
						move(West)
						move(North)
						cur = 0
					elif d3:
						move(North)
						move(North)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d1:
						move(South)
						cur = 1
					elif d0:
						move(West)
						cur = 0
					elif d3:
						move(North)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d2:
						move(South)
						cur = 2
					elif d1:
						move(South)
						move(South)
						cur = 1
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					while v2 < v0:
						swap(East)
						q = v2
						v2 = v0
						v0 = q
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
				elif cur == 1:
					x6 = measure(South)
					x4 = measure(West)
					if not x6 <= v1 >= x4:
						if x4 > x6:
							swap(West)
							v1 = measure()
							x4 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x6 = measure(South)
					while v2 < v1:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
						x6 = measure(South)
						x4 = measure(West)
						if not x6 <= v1 >= x4:
							if x4 > x6:
								swap(West)
								v1 = measure()
								x4 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x6 = measure(South)
				elif cur == 2:
					if not v1 <= v2 >= v0:
						if v0 > v1:
							swap(West)
							q = v0
							v0 = v2
							v2 = q
						else:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
					while v3 < v2:
						swap(North)
						q = v3
						v3 = v2
						v2 = q
						if not v1 <= v2 >= v0:
							if v0 > v1:
								swap(West)
								q = v0
								v0 = v2
								v2 = q
							else:
								swap(South)
								q = v1
								v1 = v2
								v2 = q
				elif cur == 3:
					x7 = measure(North)
					if v2 > v3:
						swap(South)
						q = v2
						v2 = v3
						v3 = q
						x7 = measure(North)
					if x7 < v3:
						swap(North)
						v3 = measure()
						x7 = measure(North)
						if v2 > v3:
							swap(South)
							q = v2
							v2 = v3
							v3 = q
			if cur == 1:
				move(West)
				move(West)
				move(North)
				move(North)
				move(North)
				move(North)
				move(North)
			elif cur == 2:
				move(West)
				move(West)
				move(North)
				move(North)
				move(North)
				move(North)
			elif cur == 3:
				move(West)
				move(West)
				move(North)
				move(North)
				move(North)
			else:
				move(West)
				move(North)
				move(North)
				move(North)
				move(North)
			v0 = measure()
			x4 = measure(South)
			while x4 == None:
				x4 = measure(South)
			x5 = measure(West)
			while x5 == None:
				x5 = measure(West)
			v2 = measure(North)
			while v2 == None:
				v2 = measure(North)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
			while v2 < v0:
				swap(North)
				q = v2
				v2 = v0
				v0 = q
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
			move(North)
			v1 = measure(West)
			while v1 == None:
				v1 = measure(West)
			v3 = measure(East)
			while v3 == None:
				v3 = measure(East)
			while True:
				if v1 > v2:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				elif v0 > v2 and not (x4 > v2 or x5 > v2):
					swap(South)
					q = v0
					v0 = v2
					v2 = q
				elif v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
				else:
					break
			move(West)
			x5 = measure(South)
			x6 = measure(West)
			while x6 == None:
				x6 = measure(West)
			if not x5 <= v1 >= x6:
				if x6 > x5:
					swap(West)
					v1 = measure()
					x6 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x5 = measure(South)
			while v2 < v1:
				swap(East)
				q = v2
				v2 = v1
				v1 = q
				x5 = measure(South)
				x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
			move(East)
			if not v0 <= v2 >= v1:
				if v1 > v0:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				else:
					swap(South)
					q = v0
					v0 = v2
					v2 = q
			while v3 < v2:
				swap(East)
				q = v3
				v3 = v2
				v2 = q
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
			move(East)
			x7 = measure(East)
			while x7 == None:
				x7 = measure(East)
			if v2 > v3:
				swap(West)
				q = v2
				v2 = v3
				v3 = q
				x7 = measure(East)
			if x7 < v3:
				swap(East)
				v3 = measure()
				x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
			cur = 3
			while True:
				d0 = x4 > v0 or x5 > v0 or v0 > v2
				d1 = x5 > v1 or x6 > v1 or v1 > v2
				d2 = v0 > v2 or v1 > v2 or v2 > v3
				d3 = v2 > v3 or v3 > x7
				if cur == 0:
					if d2:
						move(North)
						cur = 2
					elif d1:
						move(West)
						move(North)
						cur = 1
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d2:
						move(East)
						cur = 2
					elif d0:
						move(East)
						move(South)
						cur = 0
					elif d3:
						move(East)
						move(East)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d0:
						move(South)
						cur = 0
					elif d1:
						move(West)
						cur = 1
					elif d3:
						move(East)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d2:
						move(West)
						cur = 2
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d1:
						move(West)
						move(West)
						cur = 1
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
					while v2 < v0:
						swap(North)
						q = v2
						v2 = v0
						v0 = q
						x4 = measure(South)
						x5 = measure(West)
						if not x4 <= v0 >= x5:
							if x5 > x4:
								swap(West)
								v0 = measure()
								x5 = measure(West)
							else:
								swap(South)
								v0 = measure()
								x4 = measure(South)
				elif cur == 1:
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
					while v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
						x5 = measure(South)
						x6 = measure(West)
						if not x5 <= v1 >= x6:
							if x6 > x5:
								swap(West)
								v1 = measure()
								x6 = measure(West)
							else:
								swap(South)
								v1 = measure()
								x5 = measure(South)
				elif cur == 2:
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
					while v3 < v2:
						swap(East)
						q = v3
						v3 = v2
						v2 = q
						if not v0 <= v2 >= v1:
							if v1 > v0:
								swap(West)
								q = v1
								v1 = v2
								v2 = q
							else:
								swap(South)
								q = v0
								v0 = v2
								v2 = q
				elif cur == 3:
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
						x7 = measure(East)
					if x7 < v3:
						swap(East)
						v3 = measure()
						x7 = measure(East)
						if v2 > v3:
							swap(West)
							q = v2
							v2 = v3
							v3 = q
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w18)
		def w2():
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			def w10():
				move(East)
				move(East)
				move(North)
				move(North)
				move(North)
				move(North)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				move(North)
				fsSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fSW_NE()
				move(West)
				move(North)
				fsSW_NE()
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(North)
							if get_time() < e:
								move(North)
								if get_time() < e:
									move(North)
								else:
									P.append((North,))
							else:
								P.append((North, North,))
						else:
							P.append((North, North, North,))
					else:
						P.append((West, North, North, North,))
				else:
					P.append((West, West, North, North, North,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(South)
				pkC(None)
				pkC(West)
				pkC(West)
				pkC(West)
				pkC(West)
				pkC(West)
				pkC(West)
				pkA(West, South)
				move(East)
				tw = 0
				if hb == 0:
					tw = use_item(Items.Water, 4)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				tl = get_time()
				if use_item(Items.Fertilizer):
					if tw:
						tl = get_time() - 0.1940
					else:
						tl = get_time() - 0.0988
				DL = tl + 0.9676
				if DL < hb + 2.58:
					DL = hb + 2.58
				TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsS_NE)
				if get_time() + 0.8100 > DL and spawn_drone(hlp, TFS, West, North, 0, 7, 8):
					own(TFS, West, North, 0, 6, DL)
				else:
					fsSW_NE()
					move(West)
					move(North)
					if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, West, North, 1, 7, 8):
						own(TFS, West, North, 1, 6, DL)
					else:
						fSW_NE()
						move(West)
						move(North)
						if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, West, North, 2, 7, 8):
							own(TFS, West, North, 2, 6, DL)
						else:
							fSW_NE()
							move(West)
							move(North)
							if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, West, North, 3, 7, 8):
								own(TFS, West, North, 3, 6, DL)
							else:
								fSW_NE()
								move(West)
								move(North)
								if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, West, North, 4, 8, 8):
									own(TFS, West, North, 4, 7, DL)
								else:
									fSW_NE()
									move(West)
									move(North)
									if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, West, North, 5, 8, 8):
										own(TFS, West, North, 5, 7, DL)
									else:
										fSW_NE()
										move(West)
										move(North)
										if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, West, North, 6, 8, 8):
											own(TFS, West, North, 6, 7, DL)
										else:
											fSW_NE()
											move(West)
											move(North)
											fSW_NE()
											move(West)
											move(North)
											fsS_NE()
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w10)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(South)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			use_item(Items.Water, 4)
			plant(Entities.Cactus)
			tl = get_time() - 0.0940
			xcas_d(West)
			xcas_d(South)
			move(North)
			move(North)
			v3 = measure()
			while v3 == None:
				v3 = measure()
			v1 = measure(West)
			while v1 == None:
				v1 = measure(West)
			x6 = measure(North)
			while x6 == None:
				x6 = measure(North)
			x7 = measure(East)
			while x7 == None:
				x7 = measure(East)
			if not x6 >= v3 <= x7:
				if x7 < x6:
					swap(East)
					v3 = measure()
					x7 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x6 = measure(North)
			while v1 > v3:
				swap(West)
				q = v1
				v1 = v3
				v3 = q
				x6 = measure(North)
				x7 = measure(East)
				if not x6 >= v3 <= x7:
					if x7 < x6:
						swap(East)
						v3 = measure()
						x7 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x6 = measure(North)
			move(West)
			v0 = measure(South)
			while v0 == None:
				v0 = measure(South)
			v2 = measure(North)
			while v2 == None:
				v2 = measure(North)
			while True:
				if v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
				elif v3 < v1 and not (x6 < v1 or x7 < v1):
					swap(East)
					q = v3
					v3 = v1
					v1 = q
				elif v0 > v1:
					swap(South)
					q = v0
					v0 = v1
					v1 = q
				else:
					break
			move(North)
			x5 = measure(North)
			while x5 == None:
				x5 = measure(North)
			x6 = measure(East)
			while x6 == None:
				x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(South)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
			move(South)
			if not v2 >= v1 <= v3:
				if v3 < v2:
					swap(East)
					q = v3
					v3 = v1
					v1 = q
				else:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
			while v0 > v1:
				swap(South)
				q = v0
				v0 = v1
				v1 = q
				if not v2 >= v1 <= v3:
					if v3 < v2:
						swap(East)
						q = v3
						v3 = v1
						v1 = q
					else:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
			move(South)
			x4 = measure(South)
			while x4 == None:
				x4 = measure(South)
			if x4 > v0:
				swap(South)
				v0 = measure()
				x4 = measure(South)
			if v1 < v0:
				swap(North)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(South)
				if x4 > v0:
					swap(South)
					v0 = measure()
					x4 = measure(South)
			cur = 0
			while True:
				d0 = x4 > v0 or v0 > v1
				d1 = v0 > v1 or v1 > v2 or v1 > v3
				d2 = v1 > v2 or v2 > x5 or v2 > x6
				d3 = v1 > v3 or v3 > x6 or v3 > x7
				if cur == 0:
					if d1:
						move(North)
						cur = 1
					elif d2:
						move(North)
						move(North)
						cur = 2
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d0:
						move(South)
						cur = 0
					elif d2:
						move(North)
						cur = 2
					elif d3:
						move(East)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d1:
						move(South)
						cur = 1
					elif d0:
						move(South)
						move(South)
						cur = 0
					elif d3:
						move(East)
						move(South)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d1:
						move(West)
						cur = 1
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d2:
						move(West)
						move(North)
						cur = 2
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(South)
					if x4 > v0:
						swap(South)
						v0 = measure()
						x4 = measure(South)
					if v1 < v0:
						swap(North)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				elif cur == 1:
					if not v2 >= v1 <= v3:
						if v3 < v2:
							swap(East)
							q = v3
							v3 = v1
							v1 = q
						else:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
					while v0 > v1:
						swap(South)
						q = v0
						v0 = v1
						v1 = q
						if not v2 >= v1 <= v3:
							if v3 < v2:
								swap(East)
								q = v3
								v3 = v1
								v1 = q
							else:
								swap(North)
								q = v2
								v2 = v1
								v1 = q
				elif cur == 2:
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
				elif cur == 3:
					x6 = measure(North)
					x7 = measure(East)
					if not x6 >= v3 <= x7:
						if x7 < x6:
							swap(East)
							v3 = measure()
							x7 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x6 = measure(North)
					while v1 > v3:
						swap(West)
						q = v1
						v1 = v3
						v3 = q
						x6 = measure(North)
						x7 = measure(East)
						if not x6 >= v3 <= x7:
							if x7 < x6:
								swap(East)
								v3 = measure()
								x7 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x6 = measure(North)
			if cur == 0:
				move(East)
				move(North)
			elif cur == 1:
				move(East)
			elif cur == 2:
				move(East)
				move(South)
			move(East)
			xcas_d(South)
			move(South)
			xcas_u(East)
			move(East)
			xcas_d(South)
			move(South)
			xcas_u(East)
			move(East)
			xcas_d(South)
			e = tl + 0.9345
			P = []
			if get_time() < e:
				move(East)
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(South)
						if get_time() < e:
							move(South)
						else:
							P.append((South,))
					else:
						P.append((South, South,))
				else:
					P.append((East, South, South,))
			else:
				P.append((East, East, South, South,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			move(North)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			swap(South)
			plant(Entities.Cactus)
			move(East)
			move(South)
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			plant(Entities.Cactus)
			if measure() > measure(North):
				swap(North)
			move(East)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			move(East)
			tw = 0
			if hb == 0 or get_time() > hb + 1.55:
				tw = use_item(Items.Water, 4)
			plant(Entities.Cactus)
			tl = get_time()
			if tw:
				tl = tl - 0.0988
			if measure() < measure(West):
				swap(West)
				if tw:
					tl = tl - 0.0320
			move(West)
			if measure() > measure(North):
				swap(North)
			move(North)
			if measure() < measure(West):
				swap(West)
			move(West)
			if measure() > measure(North):
				swap(North)
			move(North)
			if measure() < measure(West):
				swap(West)
			move(West)
			move(North)
			move(North)
			move(North)
			v3 = measure()
			v1 = measure(West)
			while v1 == None:
				v1 = measure(West)
			x5 = measure(North)
			while x5 == None:
				x5 = measure(North)
			x6 = measure(East)
			while x6 == None:
				x6 = measure(East)
			if not x5 >= v3 <= x6:
				if x6 < x5:
					swap(East)
					v3 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x5 = measure(North)
			while v1 > v3:
				swap(West)
				q = v1
				v1 = v3
				v3 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v3 <= x6:
					if x6 < x5:
						swap(East)
						v3 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x5 = measure(North)
			move(West)
			v0 = measure(South)
			while v0 == None:
				v0 = measure(South)
			v2 = measure(North)
			while v2 == None:
				v2 = measure(North)
			while True:
				if v2 < v1:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
				elif v3 < v1 and not (x5 < v1 or x6 < v1):
					swap(East)
					q = v3
					v3 = v1
					v1 = q
				elif v0 > v1:
					swap(South)
					q = v0
					v0 = v1
					v1 = q
				else:
					break
			if v1 > v2 or v2 > x5:
				move(North)
				x5 = measure(East)
				if v1 > v2:
					swap(South)
					q = v1
					v1 = v2
					v2 = q
					x5 = measure(East)
				if x5 < v2:
					swap(East)
					v2 = measure()
					x5 = measure(East)
					if v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
				move(South)
			if not v2 >= v1 <= v3:
				if v3 < v2:
					swap(East)
					q = v3
					v3 = v1
					v1 = q
				else:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
			while v0 > v1:
				swap(South)
				q = v0
				v0 = v1
				v1 = q
				if not v2 >= v1 <= v3:
					if v3 < v2:
						swap(East)
						q = v3
						v3 = v1
						v1 = q
					else:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
			move(South)
			x4 = measure(South)
			while x4 == None:
				x4 = measure(South)
			if x4 > v0:
				swap(South)
				v0 = measure()
				x4 = measure(South)
			if v1 < v0:
				swap(North)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(South)
				if x4 > v0:
					swap(South)
					v0 = measure()
					x4 = measure(South)
			cur = 0
			while True:
				d0 = x4 > v0 or v0 > v1
				d1 = v0 > v1 or v1 > v2 or v1 > v3
				d2 = v1 > v2 or v2 > x5
				d3 = v1 > v3 or v3 > x5 or v3 > x6
				if cur == 0:
					if d1:
						move(North)
						cur = 1
					elif d2:
						move(North)
						move(North)
						cur = 2
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d0:
						move(South)
						cur = 0
					elif d2:
						move(North)
						cur = 2
					elif d3:
						move(East)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d1:
						move(South)
						cur = 1
					elif d0:
						move(South)
						move(South)
						cur = 0
					elif d3:
						move(East)
						move(South)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d1:
						move(West)
						cur = 1
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d2:
						move(West)
						move(North)
						cur = 2
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(South)
					if x4 > v0:
						swap(South)
						v0 = measure()
						x4 = measure(South)
					if v1 < v0:
						swap(North)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
				elif cur == 1:
					if not v2 >= v1 <= v3:
						if v3 < v2:
							swap(East)
							q = v3
							v3 = v1
							v1 = q
						else:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
					while v0 > v1:
						swap(South)
						q = v0
						v0 = v1
						v1 = q
						if not v2 >= v1 <= v3:
							if v3 < v2:
								swap(East)
								q = v3
								v3 = v1
								v1 = q
							else:
								swap(North)
								q = v2
								v2 = v1
								v1 = q
				elif cur == 2:
					x5 = measure(East)
					if v1 > v2:
						swap(South)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(East)
					if x5 < v2:
						swap(East)
						v2 = measure()
						x5 = measure(East)
						if v1 > v2:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
				elif cur == 3:
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v3 <= x6:
						if x6 < x5:
							swap(East)
							v3 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x5 = measure(North)
					while v1 > v3:
						swap(West)
						q = v1
						v1 = v3
						v3 = q
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v3 <= x6:
							if x6 < x5:
								swap(East)
								v3 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x5 = measure(North)
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w2)
		def w3():
			move(East)
			move(East)
			move(East)
			move(East)
			def w1():
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				till()
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				till()
				plant(Entities.Cactus)
				xcas_u(North)
				if measure() > measure(East):
					swap(East)
				tl = get_time()
				move(East)
				move(East)
				move(South)
				move(South)
				move(South)
				move(South)
				xcas_d(South)
				xcas_d(West)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(East)
				move(East)
				v3 = measure()
				while v3 == None:
					v3 = measure()
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				x7 = measure(North)
				while x7 == None:
					x7 = measure(North)
				x5 = measure(East)
				while x5 == None:
					x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
				while v1 > v3:
					swap(South)
					q = v1
					v1 = v3
					v3 = q
					x7 = measure(North)
					x5 = measure(East)
					if not x7 >= v3 <= x5:
						if x5 < x7:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x7 = measure(North)
				move(South)
				v0 = measure(West)
				while v0 == None:
					v0 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				while True:
					if v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					elif v3 < v1 and not (x7 < v1 or x5 < v1):
						swap(North)
						q = v3
						v3 = v1
						v1 = q
					elif v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
					else:
						break
				move(East)
				x5 = measure(North)
				while x5 == None:
					x5 = measure(North)
				x6 = measure(East)
				while x6 == None:
					x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
				while v1 > v2:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
				move(West)
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
				while v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
				move(West)
				x4 = measure(West)
				while x4 == None:
					x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
				if v1 < v0:
					swap(East)
					q = v1
					v1 = v0
					v0 = q
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
				cur = 0
				while True:
					d0 = x4 > v0 or v0 > v1
					d1 = v0 > v1 or v1 > v3 or v1 > v2
					d2 = v1 > v2 or v2 > x5 or v2 > x6
					d3 = v1 > v3 or v3 > x7 or v3 > x5
					if cur == 0:
						if d1:
							move(East)
							cur = 1
						elif d2:
							move(East)
							move(East)
							cur = 2
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d0:
							move(West)
							cur = 0
						elif d2:
							move(East)
							cur = 2
						elif d3:
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(West)
							cur = 1
						elif d0:
							move(West)
							move(West)
							cur = 0
						elif d3:
							move(West)
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d1:
							move(South)
							cur = 1
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d2:
							move(East)
							move(South)
							cur = 2
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
						if v1 < v0:
							swap(East)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(West)
							if x4 > v0:
								swap(West)
								v0 = measure()
								x4 = measure(West)
					elif cur == 1:
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
						while v0 > v1:
							swap(West)
							q = v0
							v0 = v1
							v1 = q
							if not v3 >= v1 <= v2:
								if v2 < v3:
									swap(East)
									q = v2
									v2 = v1
									v1 = q
								else:
									swap(North)
									q = v3
									v3 = v1
									v1 = q
					elif cur == 2:
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
						while v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
							x6 = measure(East)
							if not x5 >= v2 <= x6:
								if x6 < x5:
									swap(East)
									v2 = measure()
									x6 = measure(East)
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
					elif cur == 3:
						x7 = measure(North)
						x5 = measure(East)
						if not x7 >= v3 <= x5:
							if x5 < x7:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x7 = measure(North)
						while v1 > v3:
							swap(South)
							q = v1
							v1 = v3
							v3 = q
							x7 = measure(North)
							x5 = measure(East)
							if not x7 >= v3 <= x5:
								if x5 < x7:
									swap(East)
									v3 = measure()
									x5 = measure(East)
								else:
									swap(North)
									v3 = measure()
									x7 = measure(North)
				if cur == 0:
					move(East)
					move(North)
				elif cur == 1:
					move(North)
				elif cur == 2:
					move(West)
					move(North)
				move(North)
				xcas_d(West)
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(West)
							if get_time() < e:
								move(West)
								if get_time() < e:
									move(West)
									if get_time() < e:
										move(West)
										if get_time() < e:
											move(West)
											if get_time() < e:
												move(West)
												if get_time() < e:
													move(South)
												else:
													P.append((South,))
											else:
												P.append((West, South,))
										else:
											P.append((West, West, South,))
									else:
										P.append((West, West, West, South,))
								else:
									P.append((West, West, West, West, South,))
							else:
								P.append((West, West, West, West, West, South,))
						else:
							P.append((West, West, West, West, West, West, South,))
					else:
						P.append((West, West, West, West, West, West, West, South,))
				else:
					P.append((West, West, West, West, West, West, West, West, South,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				swap(East)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				if measure() > measure(East):
					swap(East)
				move(North)
				plant(Entities.Cactus)
				swap(North)
				plant(Entities.Cactus)
				move(North)
				move(North)
				plant(Entities.Cactus)
				swap(North)
				plant(Entities.Cactus)
				move(East)
				plant(Entities.Cactus)
				move(South)
				plant(Entities.Cactus)
				move(East)
				tw = 0
				if hb == 0:
					if use_item(Items.Water, 4):
						tw = 1
				plant(Entities.Cactus)
				tl = get_time()
				if tw:
					tl = tl - 0.0988
				xcas(South, 0)
				move(West)
				v3 = measure()
				v1 = measure(West)
				while v1 == None:
					v1 = measure(West)
				x6 = measure(North)
				while x6 == None:
					x6 = measure(North)
				x7 = measure(East)
				while x7 == None:
					x7 = measure(East)
				if not x6 >= v3 <= x7:
					if x7 < x6:
						swap(East)
						v3 = measure()
						x7 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x6 = measure(North)
				while v1 > v3:
					swap(West)
					q = v1
					v1 = v3
					v3 = q
					x6 = measure(North)
					x7 = measure(East)
					if not x6 >= v3 <= x7:
						if x7 < x6:
							swap(East)
							v3 = measure()
							x7 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x6 = measure(North)
				move(West)
				v0 = measure(South)
				while v0 == None:
					v0 = measure(South)
				v2 = measure(North)
				while v2 == None:
					v2 = measure(North)
				while True:
					if v2 < v1:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
					elif v3 < v1 and not (x6 < v1 or x7 < v1):
						swap(East)
						q = v3
						v3 = v1
						v1 = q
					elif v0 > v1:
						swap(South)
						q = v0
						v0 = v1
						v1 = q
					else:
						break
				move(North)
				x5 = measure(North)
				while x5 == None:
					x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
				while v1 > v2:
					swap(South)
					q = v1
					v1 = v2
					v2 = q
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
				move(South)
				if not v2 >= v1 <= v3:
					if v3 < v2:
						swap(East)
						q = v3
						v3 = v1
						v1 = q
					else:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
				while v0 > v1:
					swap(South)
					q = v0
					v0 = v1
					v1 = q
					if not v2 >= v1 <= v3:
						if v3 < v2:
							swap(East)
							q = v3
							v3 = v1
							v1 = q
						else:
							swap(North)
							q = v2
							v2 = v1
							v1 = q
				move(South)
				x4 = measure(South)
				while x4 == None:
					x4 = measure(South)
				if x4 > v0:
					swap(South)
					v0 = measure()
					x4 = measure(South)
				if v1 < v0:
					swap(North)
					q = v1
					v1 = v0
					v0 = q
					x4 = measure(South)
					if x4 > v0:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				cur = 0
				while True:
					d0 = x4 > v0 or v0 > v1
					d1 = v0 > v1 or v1 > v2 or v1 > v3
					d2 = v1 > v2 or v2 > x5 or v2 > x6
					d3 = v1 > v3 or v3 > x6 or v3 > x7
					if cur == 0:
						if d1:
							move(North)
							cur = 1
						elif d2:
							move(North)
							move(North)
							cur = 2
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d2:
							move(North)
							cur = 2
						elif d0:
							move(South)
							cur = 0
						elif d3:
							move(East)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(South)
							cur = 1
						elif d0:
							move(South)
							move(South)
							cur = 0
						elif d3:
							move(East)
							move(South)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d1:
							move(West)
							cur = 1
						elif d2:
							move(West)
							move(North)
							cur = 2
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(South)
						if x4 > v0:
							swap(South)
							v0 = measure()
							x4 = measure(South)
						if v1 < v0:
							swap(North)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(South)
							if x4 > v0:
								swap(South)
								v0 = measure()
								x4 = measure(South)
					elif cur == 1:
						if not v2 >= v1 <= v3:
							if v3 < v2:
								swap(East)
								q = v3
								v3 = v1
								v1 = q
							else:
								swap(North)
								q = v2
								v2 = v1
								v1 = q
						while v0 > v1:
							swap(South)
							q = v0
							v0 = v1
							v1 = q
							if not v2 >= v1 <= v3:
								if v3 < v2:
									swap(East)
									q = v3
									v3 = v1
									v1 = q
								else:
									swap(North)
									q = v2
									v2 = v1
									v1 = q
					elif cur == 2:
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
						while v1 > v2:
							swap(South)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
							x6 = measure(East)
							if not x5 >= v2 <= x6:
								if x6 < x5:
									swap(East)
									v2 = measure()
									x6 = measure(East)
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
					elif cur == 3:
						x6 = measure(North)
						x7 = measure(East)
						if not x6 >= v3 <= x7:
							if x7 < x6:
								swap(East)
								v3 = measure()
								x7 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x6 = measure(North)
						while v1 > v3:
							swap(West)
							q = v1
							v1 = v3
							v3 = q
							x6 = measure(North)
							x7 = measure(East)
							if not x6 >= v3 <= x7:
								if x7 < x6:
									swap(East)
									v3 = measure()
									x7 = measure(East)
								else:
									swap(North)
									v3 = measure()
									x6 = measure(North)
				if cur == 0:
					move(East)
					move(East)
					move(South)
					move(South)
					move(South)
				elif cur == 1:
					move(East)
					move(East)
					move(South)
					move(South)
					move(South)
					move(South)
				elif cur == 2:
					move(East)
					move(East)
					move(South)
					move(South)
					move(South)
					move(South)
					move(South)
				else:
					move(East)
					move(South)
					move(South)
					move(South)
					move(South)
				v3 = measure()
				v1 = measure(South)
				while v1 == None:
					v1 = measure(South)
				x7 = measure(North)
				while x7 == None:
					x7 = measure(North)
				x5 = measure(East)
				while x5 == None:
					x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
				while v1 > v3:
					swap(South)
					q = v1
					v1 = v3
					v3 = q
					x7 = measure(North)
					x5 = measure(East)
					if not x7 >= v3 <= x5:
						if x5 < x7:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x7 = measure(North)
				move(South)
				v0 = measure(West)
				while v0 == None:
					v0 = measure(West)
				v2 = measure(East)
				while v2 == None:
					v2 = measure(East)
				while True:
					if v2 < v1:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					elif v3 < v1 and not (x7 < v1 or x5 < v1):
						swap(North)
						q = v3
						v3 = v1
						v1 = q
					elif v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
					else:
						break
				move(East)
				x5 = measure(North)
				x6 = measure(East)
				while x6 == None:
					x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
				while v1 > v2:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
				move(West)
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
				while v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
				move(West)
				x4 = measure(West)
				while x4 == None:
					x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
				if v1 < v0:
					swap(East)
					q = v1
					v1 = v0
					v0 = q
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
				cur = 0
				while True:
					d0 = x4 > v0 or v0 > v1
					d1 = v0 > v1 or v1 > v3 or v1 > v2
					d2 = v1 > v2 or v2 > x5 or v2 > x6
					d3 = v1 > v3 or v3 > x7 or v3 > x5
					if cur == 0:
						if d1:
							move(East)
							cur = 1
						elif d2:
							move(East)
							move(East)
							cur = 2
						elif d3:
							move(East)
							move(North)
							cur = 3
						elif d0:
							q = 0
						else:
							break
					elif cur == 1:
						if d0:
							move(West)
							cur = 0
						elif d2:
							move(East)
							cur = 2
						elif d3:
							move(North)
							cur = 3
						elif d1:
							q = 0
						else:
							break
					elif cur == 2:
						if d1:
							move(West)
							cur = 1
						elif d0:
							move(West)
							move(West)
							cur = 0
						elif d3:
							move(West)
							move(North)
							cur = 3
						elif d2:
							q = 0
						else:
							break
					elif cur == 3:
						if d1:
							move(South)
							cur = 1
						elif d0:
							move(West)
							move(South)
							cur = 0
						elif d2:
							move(East)
							move(South)
							cur = 2
						elif d3:
							q = 0
						else:
							break
					if cur == 0:
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
						if v1 < v0:
							swap(East)
							q = v1
							v1 = v0
							v0 = q
							x4 = measure(West)
							if x4 > v0:
								swap(West)
								v0 = measure()
								x4 = measure(West)
					elif cur == 1:
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
						while v0 > v1:
							swap(West)
							q = v0
							v0 = v1
							v1 = q
							if not v3 >= v1 <= v2:
								if v2 < v3:
									swap(East)
									q = v2
									v2 = v1
									v1 = q
								else:
									swap(North)
									q = v3
									v3 = v1
									v1 = q
					elif cur == 2:
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
						while v1 > v2:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
							x5 = measure(North)
							x6 = measure(East)
							if not x5 >= v2 <= x6:
								if x6 < x5:
									swap(East)
									v2 = measure()
									x6 = measure(East)
								else:
									swap(North)
									v2 = measure()
									x5 = measure(North)
					elif cur == 3:
						x7 = measure(North)
						x5 = measure(East)
						if not x7 >= v3 <= x5:
							if x5 < x7:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x7 = measure(North)
						while v1 > v3:
							swap(South)
							q = v1
							v1 = v3
							v3 = q
							x7 = measure(North)
							x5 = measure(East)
							if not x7 >= v3 <= x5:
								if x5 < x7:
									swap(East)
									v3 = measure()
									x5 = measure(East)
								else:
									swap(North)
									v3 = measure()
									x7 = measure(North)
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w1)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			till()
			plant(Entities.Cactus)
			move(East)
			move(East)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(East)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(East)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(North)
			move(North)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(South)
			move(South)
			till()
			plant(Entities.Cactus)
			move(West)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(West)
			move(South)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			till()
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			till()
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			tl = get_time()
			xcas_u(North)
			move(East)
			move(East)
			move(East)
			move(East)
			move(South)
			v3 = measure()
			while v3 == None:
				v3 = measure()
			v1 = measure(South)
			while v1 == None:
				v1 = measure(South)
			x7 = measure(North)
			while x7 == None:
				x7 = measure(North)
			x5 = measure(East)
			while x5 == None:
				x5 = measure(East)
			if not x7 >= v3 <= x5:
				if x5 < x7:
					swap(East)
					v3 = measure()
					x5 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x7 = measure(North)
			while v1 > v3:
				swap(South)
				q = v1
				v1 = v3
				v3 = q
				x7 = measure(North)
				x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
			move(South)
			v0 = measure(West)
			while v0 == None:
				v0 = measure(West)
			v2 = measure(East)
			while v2 == None:
				v2 = measure(East)
			while True:
				if v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				elif v3 < v1 and not (x7 < v1 or x5 < v1):
					swap(North)
					q = v3
					v3 = v1
					v1 = q
				elif v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
				else:
					break
			move(East)
			x5 = measure(North)
			while x5 == None:
				x5 = measure(North)
			x6 = measure(East)
			while x6 == None:
				x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
			move(West)
			if not v3 >= v1 <= v2:
				if v2 < v3:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				else:
					swap(North)
					q = v3
					v3 = v1
					v1 = q
			while v0 > v1:
				swap(West)
				q = v0
				v0 = v1
				v1 = q
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
			move(West)
			x4 = measure(West)
			while x4 == None:
				x4 = measure(West)
			if x4 > v0:
				swap(West)
				v0 = measure()
				x4 = measure(West)
			if v1 < v0:
				swap(East)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
			cur = 0
			while True:
				d0 = x4 > v0 or v0 > v1
				d1 = v0 > v1 or v1 > v3 or v1 > v2
				d2 = v1 > v2 or v2 > x5 or v2 > x6
				d3 = v1 > v3 or v3 > x7 or v3 > x5
				if cur == 0:
					if d1:
						move(East)
						cur = 1
					elif d2:
						move(East)
						move(East)
						cur = 2
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d2:
						move(East)
						cur = 2
					elif d0:
						move(West)
						cur = 0
					elif d3:
						move(North)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d1:
						move(West)
						cur = 1
					elif d0:
						move(West)
						move(West)
						cur = 0
					elif d3:
						move(West)
						move(North)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d1:
						move(South)
						cur = 1
					elif d2:
						move(East)
						move(South)
						cur = 2
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
					if v1 < v0:
						swap(East)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
				elif cur == 1:
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
					while v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
				elif cur == 2:
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
				elif cur == 3:
					x7 = measure(North)
					x5 = measure(East)
					if not x7 >= v3 <= x5:
						if x5 < x7:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x7 = measure(North)
					while v1 > v3:
						swap(South)
						q = v1
						v1 = v3
						v3 = q
						x7 = measure(North)
						x5 = measure(East)
						if not x7 >= v3 <= x5:
							if x5 < x7:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x7 = measure(North)
			if cur == 0:
				move(North)
				move(North)
				move(North)
			elif cur == 1:
				move(West)
				move(North)
				move(North)
				move(North)
			elif cur == 2:
				move(West)
				move(West)
				move(North)
				move(North)
				move(North)
			else:
				move(West)
				move(North)
				move(North)
			fsaSW_N()
			move(West)
			move(North)
			fSW_NE()
			move(West)
			move(North)
			fsSW_NE()
			e = tl + 0.9345
			P = []
			if get_time() < e:
				move(East)
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(South)
						if get_time() < e:
							move(South)
							if get_time() < e:
								move(South)
							else:
								P.append((South,))
						else:
							P.append((South, South,))
					else:
						P.append((South, South, South,))
				else:
					P.append((East, South, South, South,))
			else:
				P.append((East, East, South, South, South,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG + 1:
					harvest()
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			if measure() < measure(West):
				swap(West)
			move(South)
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			move(South)
			plant(Entities.Cactus)
			swap(East)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(West)
			plant(Entities.Cactus)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			plant(Entities.Cactus)
			if measure() > measure(East):
				swap(East)
			move(North)
			plant(Entities.Cactus)
			if measure() < measure(South):
				swap(South)
			move(West)
			tw = 0
			if hb == 0:
				if use_item(Items.Water, 4):
					tw = 1
			plant(Entities.Cactus)
			tl = get_time()
			if tw:
				tl = tl - 0.0988
			if measure() > measure(East):
				swap(East)
				if tw:
					tl = tl - 0.0320
			xcas(North, 1)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(East)
			move(South)
			move(South)
			move(South)
			move(South)
			move(South)
			v3 = measure()
			v1 = measure(South)
			while v1 == None:
				v1 = measure(South)
			x7 = measure(North)
			while x7 == None:
				x7 = measure(North)
			x5 = measure(East)
			while x5 == None:
				x5 = measure(East)
			if not x7 >= v3 <= x5:
				if x5 < x7:
					swap(East)
					v3 = measure()
					x5 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x7 = measure(North)
			while v1 > v3:
				swap(South)
				q = v1
				v1 = v3
				v3 = q
				x7 = measure(North)
				x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
			move(South)
			v0 = measure(West)
			while v0 == None:
				v0 = measure(West)
			v2 = measure(East)
			while v2 == None:
				v2 = measure(East)
			while True:
				if v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				elif v3 < v1 and not (x7 < v1 or x5 < v1):
					swap(North)
					q = v3
					v3 = v1
					v1 = q
				elif v0 > v1:
					swap(West)
					q = v0
					v0 = v1
					v1 = q
				else:
					break
			move(East)
			x5 = measure(North)
			x6 = measure(East)
			while x6 == None:
				x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
			move(West)
			if not v3 >= v1 <= v2:
				if v2 < v3:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				else:
					swap(North)
					q = v3
					v3 = v1
					v1 = q
			while v0 > v1:
				swap(West)
				q = v0
				v0 = v1
				v1 = q
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
			move(West)
			x4 = measure(West)
			while x4 == None:
				x4 = measure(West)
			if x4 > v0:
				swap(West)
				v0 = measure()
				x4 = measure(West)
			if v1 < v0:
				swap(East)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
			cur = 0
			while True:
				d0 = x4 > v0 or v0 > v1
				d1 = v0 > v1 or v1 > v3 or v1 > v2
				d2 = v1 > v2 or v2 > x5 or v2 > x6
				d3 = v1 > v3 or v3 > x7 or v3 > x5
				if cur == 0:
					if d1:
						move(East)
						cur = 1
					elif d2:
						move(East)
						move(East)
						cur = 2
					elif d3:
						move(East)
						move(North)
						cur = 3
					elif d0:
						q = 0
					else:
						break
				elif cur == 1:
					if d0:
						move(West)
						cur = 0
					elif d2:
						move(East)
						cur = 2
					elif d3:
						move(North)
						cur = 3
					elif d1:
						q = 0
					else:
						break
				elif cur == 2:
					if d1:
						move(West)
						cur = 1
					elif d0:
						move(West)
						move(West)
						cur = 0
					elif d3:
						move(West)
						move(North)
						cur = 3
					elif d2:
						q = 0
					else:
						break
				elif cur == 3:
					if d1:
						move(South)
						cur = 1
					elif d0:
						move(West)
						move(South)
						cur = 0
					elif d2:
						move(East)
						move(South)
						cur = 2
					elif d3:
						q = 0
					else:
						break
				if cur == 0:
					x4 = measure(West)
					if x4 > v0:
						swap(West)
						v0 = measure()
						x4 = measure(West)
					if v1 < v0:
						swap(East)
						q = v1
						v1 = v0
						v0 = q
						x4 = measure(West)
						if x4 > v0:
							swap(West)
							v0 = measure()
							x4 = measure(West)
				elif cur == 1:
					if not v3 >= v1 <= v2:
						if v2 < v3:
							swap(East)
							q = v2
							v2 = v1
							v1 = q
						else:
							swap(North)
							q = v3
							v3 = v1
							v1 = q
					while v0 > v1:
						swap(West)
						q = v0
						v0 = v1
						v1 = q
						if not v3 >= v1 <= v2:
							if v2 < v3:
								swap(East)
								q = v2
								v2 = v1
								v1 = q
							else:
								swap(North)
								q = v3
								v3 = v1
								v1 = q
				elif cur == 2:
					x5 = measure(North)
					x6 = measure(East)
					if not x5 >= v2 <= x6:
						if x6 < x5:
							swap(East)
							v2 = measure()
							x6 = measure(East)
						else:
							swap(North)
							v2 = measure()
							x5 = measure(North)
					while v1 > v2:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
						x5 = measure(North)
						x6 = measure(East)
						if not x5 >= v2 <= x6:
							if x6 < x5:
								swap(East)
								v2 = measure()
								x6 = measure(East)
							else:
								swap(North)
								v2 = measure()
								x5 = measure(North)
				elif cur == 3:
					x7 = measure(North)
					x5 = measure(East)
					if not x7 >= v3 <= x5:
						if x5 < x7:
							swap(East)
							v3 = measure()
							x5 = measure(East)
						else:
							swap(North)
							v3 = measure()
							x7 = measure(North)
					while v1 > v3:
						swap(South)
						q = v1
						v1 = v3
						v3 = q
						x7 = measure(North)
						x5 = measure(East)
						if not x7 >= v3 <= x5:
							if x5 < x7:
								swap(East)
								v3 = measure()
								x5 = measure(East)
							else:
								swap(North)
								v3 = measure()
								x7 = measure(North)
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w3)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		if measure() < measure(South):
			swap(South)
		move(West)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		if measure() > measure(East):
			swap(East)
		move(North)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		move(West)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(West)
		move(South)
		till()
		plant(Entities.Cactus)
		move(North)
		move(North)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		use_item(Items.Water, 4)
		plant(Entities.Cactus)
		tl = get_time() - 0.0940
		move(East)
		fsSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fsSW_NE()
		e = tl + 0.9345
		P = []
		if get_time() < e:
			move(East)
			if get_time() < e:
				move(East)
				if get_time() < e:
					move(East)
					if get_time() < e:
						move(South)
						if get_time() < e:
							move(South)
						else:
							P.append((South,))
					else:
						P.append((South, South,))
				else:
					P.append((East, South, South,))
			else:
				P.append((East, East, South, South,))
		else:
			P.append((East, East, East, South, South,))
		wuT = tl + 0.9676
		while get_time() < wuT:
			q = 0
		if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
			if get_entity_type() == Entities.Cactus:
				harvest()
			else:
				use_item(Items.Water)
		else:
			use_item(Items.Water)
		for q in P:
			for d in q:
				move(d)
		hb = 0
		while num_items(Items.Cactus) <= 0:
			hb = get_time()
		plant(Entities.Cactus)
		move(South)
		pkC(None)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkA(West, South)
		tl = get_time()
		if hb == 0:
			if use_item(Items.Water, 4):
				tl = get_time() - 0.0988
		move(South)
		xcas(East, 1)
		move(North)
		fsSW_N()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fsSW_NE()
		if tl + 0.9676 > hb + 2.50:
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
	spawn_drone(w16)
	move(East)
	def w21():
		def w12():
			def w26():
				move(East)
				move(East)
				move(East)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				move(East)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				if measure() < measure(West):
					swap(West)
				move(South)
				till()
				plant(Entities.Cactus)
				if measure() > measure(North):
					swap(North)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(North)
				move(North)
				till()
				plant(Entities.Cactus)
				xcas_u(East)
				move(North)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(West)
				move(West)
				till()
				plant(Entities.Cactus)
				move(North)
				till()
				plant(Entities.Cactus)
				move(East)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				move(South)
				till()
				plant(Entities.Cactus)
				tl = get_time()
				move(South)
				move(South)
				xcas_d(South)
				xcas_d(West)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				move(South)
				xcas_u(East)
				move(East)
				xcas_d(South)
				e = tl + 0.9345
				P = []
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(West)
						if get_time() < e:
							move(North)
						else:
							P.append((North,))
					else:
						P.append((West, North,))
				else:
					P.append((West, West, North,))
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
				if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
					if get_entity_type() == Entities.Cactus:
						harvest()
					else:
						use_item(Items.Water)
				else:
					use_item(Items.Water)
				for q in P:
					for d in q:
						move(d)
				hb = 0
				while num_items(Items.Cactus) <= 0:
					hb = get_time()
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				if measure() < measure(South):
					swap(South)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				plant(Entities.Cactus)
				move(West)
				plant(Entities.Cactus)
				move(North)
				tw = 0
				if hb == 0:
					if use_item(Items.Water, 4):
						tw = 1
				plant(Entities.Cactus)
				tl = get_time()
				if tw:
					tl = tl - 0.0988
				if measure() < measure(South):
					swap(South)
				xcas(West, 0)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				move(East)
				if measure() < measure(South):
					swap(South)
				move(South)
				if measure() > measure(East):
					swap(East)
				if tl + 0.9676 > hb + 2.50:
					wuT = tl + 0.9676
					while get_time() < wuT:
						q = 0
			spawn_drone(w26)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(South)
			till()
			plant(Entities.Cactus)
			move(East)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			move(North)
			till()
			plant(Entities.Cactus)
			move(West)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			plant(Entities.Cactus)
			move(West)
			till()
			use_item(Items.Water, 4)
			plant(Entities.Cactus)
			tl = get_time() - 0.0940
			move(North)
			fsSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fSW_NE()
			move(East)
			move(South)
			fsaSW_NE()
			e = tl + 0.9345
			P = []
			if get_time() < e:
				move(West)
				if get_time() < e:
					move(West)
					if get_time() < e:
						move(South)
						if get_time() < e:
							move(South)
							if get_time() < e:
								move(South)
							else:
								P.append((South,))
						else:
							P.append((South, South,))
					else:
						P.append((South, South, South,))
				else:
					P.append((West, South, South, South,))
			else:
				P.append((West, West, South, South, South,))
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
			if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
				if get_entity_type() == Entities.Cactus:
					harvest()
				else:
					use_item(Items.Water)
			else:
				use_item(Items.Water)
			for q in P:
				for d in q:
					move(d)
			hb = 0
			while num_items(Items.Cactus) <= 0:
				hb = get_time()
			plant(Entities.Cactus)
			move(East)
			plant(Entities.Cactus)
			swap(North)
			pkC(None)
			pkC(West)
			pkC(West)
			pkC(West)
			pkC(West)
			pkC(West)
			pkC(West)
			pkA(West, South)
			tl = get_time()
			tw = 0
			if use_item(Items.Water, 4):
				tl = get_time() - 0.0988
				tw = 1
			DL = tl + 0.9676
			if DL < hb + 2.58:
				DL = hb + 2.58
			TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
			if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, West, North, 0, 6, 7):
				if fsSW_NE_t(South) and tw:
					tl = tl - 0.0320
				move(West)
				move(North)
				own(TFS, West, North, 1, 5, DL)
			else:
				if fsSW_NE_t(South) and tw:
					tl = tl - 0.0320
				move(West)
				move(North)
				if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, West, North, 1, 6, 7):
					own(TFS, West, North, 1, 5, DL)
				else:
					fSW_NE()
					move(West)
					move(North)
					if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, West, North, 2, 6, 7):
						own(TFS, West, North, 2, 5, DL)
					else:
						fSW_NE()
						move(West)
						move(North)
						if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, West, North, 3, 7, 7):
							own(TFS, West, North, 3, 6, DL)
						else:
							fSW_NE()
							move(West)
							move(North)
							if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, West, North, 4, 7, 7):
								own(TFS, West, North, 4, 6, DL)
							else:
								fSW_NE()
								move(West)
								move(North)
								if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, West, North, 5, 7, 7):
									own(TFS, West, North, 5, 6, DL)
								else:
									fSW_NE()
									move(West)
									move(North)
									fSW_NE()
									move(West)
									move(North)
									fsSW_NE()
			if tl + 0.9676 > hb + 2.50:
				wuT = tl + 0.9676
				while get_time() < wuT:
					q = 0
		spawn_drone(w12)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		if measure() < measure(West):
			swap(West)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		tl = get_time()
		fsSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fsSW_NE()
		e = tl + 0.9345
		P = []
		if get_time() < e:
			move(South)
		else:
			P.append((South,))
		wuT = tl + 0.9676
		while get_time() < wuT:
			q = 0
		if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
			if get_entity_type() == Entities.Cactus:
				harvest()
			else:
				use_item(Items.Water)
		else:
			use_item(Items.Water)
		for q in P:
			for d in q:
				move(d)
		hb = 0
		while num_items(Items.Cactus) <= 0:
			hb = get_time()
		plant(Entities.Cactus)
		move(North)
		pkB(None)
		pkB(East)
		pkB(East)
		pkB(East)
		pkB(East)
		pkB(East)
		pkB(East)
		pkA(East, North)
		move(West)
		tw = 0
		if hb == 0:
			if use_item(Items.Water, 4):
				tw = 1
		plant(Entities.Cactus)
		tl = get_time()
		if tw:
			tl = tl - 0.0988
		move(East)
		DL = tl + 0.9676
		if DL < hb + 2.58:
			DL = hb + 2.58
		TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
		if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, East, South, 0, 6, 7):
			if fsSW_NE_t(West) and tw:
				tl = tl - 0.0320
			move(East)
			move(South)
			own(TFS, East, South, 1, 5, DL)
		else:
			if fsSW_NE_t(West) and tw:
				tl = tl - 0.0320
			move(East)
			move(South)
			if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, East, South, 1, 6, 7):
				own(TFS, East, South, 1, 5, DL)
			else:
				fSW_NE()
				move(East)
				move(South)
				if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, East, South, 2, 6, 7):
					own(TFS, East, South, 2, 5, DL)
				else:
					fSW_NE()
					move(East)
					move(South)
					if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, East, South, 3, 7, 7):
						own(TFS, East, South, 3, 6, DL)
					else:
						fSW_NE()
						move(East)
						move(South)
						if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, East, South, 4, 7, 7):
							own(TFS, East, South, 4, 6, DL)
						else:
							fSW_NE()
							move(East)
							move(South)
							if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, East, South, 5, 7, 7):
								own(TFS, East, South, 5, 6, DL)
							else:
								fSW_NE()
								move(East)
								move(South)
								fSW_NE()
								move(East)
								move(South)
								fsSW_NE()
		if tl + 0.9676 > hb + 2.50:
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
	spawn_drone(w21)
	def w19():
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(South)
		move(South)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		move(South)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(West)
		till()
		plant(Entities.Cactus)
		move(North)
		move(North)
		till()
		plant(Entities.Cactus)
		tl = get_time()
		move(West)
		move(West)
		move(West)
		move(West)
		move(West)
		xcas_u(East)
		move(North)
		v0 = measure()
		while v0 == None:
			v0 = measure()
		x4 = measure(South)
		while x4 == None:
			x4 = measure(South)
		x5 = measure(West)
		while x5 == None:
			x5 = measure(West)
		v2 = measure(North)
		while v2 == None:
			v2 = measure(North)
		if not x4 <= v0 >= x5:
			if x5 > x4:
				swap(West)
				v0 = measure()
				x5 = measure(West)
			else:
				swap(South)
				v0 = measure()
				x4 = measure(South)
		while v2 < v0:
			swap(North)
			q = v2
			v2 = v0
			v0 = q
			x4 = measure(South)
			x5 = measure(West)
			if not x4 <= v0 >= x5:
				if x5 > x4:
					swap(West)
					v0 = measure()
					x5 = measure(West)
				else:
					swap(South)
					v0 = measure()
					x4 = measure(South)
		move(North)
		v1 = measure(West)
		while v1 == None:
			v1 = measure(West)
		v3 = measure(East)
		while v3 == None:
			v3 = measure(East)
		while True:
			if v1 > v2:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
			elif v0 > v2 and not (x4 > v2 or x5 > v2):
				swap(South)
				q = v0
				v0 = v2
				v2 = q
			elif v3 < v2:
				swap(East)
				q = v3
				v3 = v2
				v2 = q
			else:
				break
		move(West)
		x5 = measure(South)
		while x5 == None:
			x5 = measure(South)
		x6 = measure(West)
		while x6 == None:
			x6 = measure(West)
		if not x5 <= v1 >= x6:
			if x6 > x5:
				swap(West)
				v1 = measure()
				x6 = measure(West)
			else:
				swap(South)
				v1 = measure()
				x5 = measure(South)
		while v2 < v1:
			swap(East)
			q = v2
			v2 = v1
			v1 = q
			x5 = measure(South)
			x6 = measure(West)
			if not x5 <= v1 >= x6:
				if x6 > x5:
					swap(West)
					v1 = measure()
					x6 = measure(West)
				else:
					swap(South)
					v1 = measure()
					x5 = measure(South)
		move(East)
		if not v0 <= v2 >= v1:
			if v1 > v0:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
			else:
				swap(South)
				q = v0
				v0 = v2
				v2 = q
		while v3 < v2:
			swap(East)
			q = v3
			v3 = v2
			v2 = q
			if not v0 <= v2 >= v1:
				if v1 > v0:
					swap(West)
					q = v1
					v1 = v2
					v2 = q
				else:
					swap(South)
					q = v0
					v0 = v2
					v2 = q
		move(East)
		x7 = measure(East)
		while x7 == None:
			x7 = measure(East)
		if v2 > v3:
			swap(West)
			q = v2
			v2 = v3
			v3 = q
			x7 = measure(East)
		if x7 < v3:
			swap(East)
			v3 = measure()
			x7 = measure(East)
			if v2 > v3:
				swap(West)
				q = v2
				v2 = v3
				v3 = q
		cur = 3
		while True:
			d0 = x4 > v0 or x5 > v0 or v0 > v2
			d1 = x5 > v1 or x6 > v1 or v1 > v2
			d2 = v0 > v2 or v1 > v2 or v2 > v3
			d3 = v2 > v3 or v3 > x7
			if cur == 0:
				if d2:
					move(North)
					cur = 2
				elif d1:
					move(West)
					move(North)
					cur = 1
				elif d3:
					move(East)
					move(North)
					cur = 3
				elif d0:
					q = 0
				else:
					break
			elif cur == 1:
				if d2:
					move(East)
					cur = 2
				elif d0:
					move(East)
					move(South)
					cur = 0
				elif d3:
					move(East)
					move(East)
					cur = 3
				elif d1:
					q = 0
				else:
					break
			elif cur == 2:
				if d1:
					move(West)
					cur = 1
				elif d0:
					move(South)
					cur = 0
				elif d3:
					move(East)
					cur = 3
				elif d2:
					q = 0
				else:
					break
			elif cur == 3:
				if d2:
					move(West)
					cur = 2
				elif d1:
					move(West)
					move(West)
					cur = 1
				elif d0:
					move(West)
					move(South)
					cur = 0
				elif d3:
					q = 0
				else:
					break
			if cur == 0:
				x4 = measure(South)
				x5 = measure(West)
				if not x4 <= v0 >= x5:
					if x5 > x4:
						swap(West)
						v0 = measure()
						x5 = measure(West)
					else:
						swap(South)
						v0 = measure()
						x4 = measure(South)
				while v2 < v0:
					swap(North)
					q = v2
					v2 = v0
					v0 = q
					x4 = measure(South)
					x5 = measure(West)
					if not x4 <= v0 >= x5:
						if x5 > x4:
							swap(West)
							v0 = measure()
							x5 = measure(West)
						else:
							swap(South)
							v0 = measure()
							x4 = measure(South)
			elif cur == 1:
				x5 = measure(South)
				x6 = measure(West)
				if not x5 <= v1 >= x6:
					if x6 > x5:
						swap(West)
						v1 = measure()
						x6 = measure(West)
					else:
						swap(South)
						v1 = measure()
						x5 = measure(South)
				while v2 < v1:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
					x5 = measure(South)
					x6 = measure(West)
					if not x5 <= v1 >= x6:
						if x6 > x5:
							swap(West)
							v1 = measure()
							x6 = measure(West)
						else:
							swap(South)
							v1 = measure()
							x5 = measure(South)
			elif cur == 2:
				if not v0 <= v2 >= v1:
					if v1 > v0:
						swap(West)
						q = v1
						v1 = v2
						v2 = q
					else:
						swap(South)
						q = v0
						v0 = v2
						v2 = q
				while v3 < v2:
					swap(East)
					q = v3
					v3 = v2
					v2 = q
					if not v0 <= v2 >= v1:
						if v1 > v0:
							swap(West)
							q = v1
							v1 = v2
							v2 = q
						else:
							swap(South)
							q = v0
							v0 = v2
							v2 = q
			elif cur == 3:
				x7 = measure(East)
				if v2 > v3:
					swap(West)
					q = v2
					v2 = v3
					v3 = q
					x7 = measure(East)
				if x7 < v3:
					swap(East)
					v3 = measure()
					x7 = measure(East)
					if v2 > v3:
						swap(West)
						q = v2
						v2 = v3
						v3 = q
		if cur == 1:
			move(East)
			move(East)
			move(East)
			move(East)
			move(South)
		elif cur == 2:
			move(East)
			move(East)
			move(East)
			move(South)
		elif cur == 3:
			move(East)
			move(East)
			move(South)
		else:
			move(East)
			move(East)
			move(East)
		fsaSW_E()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fSW_NE()
		move(East)
		move(South)
		fsSW_NE()
		e = tl + 0.9345
		P = []
		if get_time() < e:
			move(West)
			if get_time() < e:
				move(West)
				if get_time() < e:
					move(West)
				else:
					P.append((West,))
			else:
				P.append((West, West,))
		else:
			P.append((West, West, West,))
		wuT = tl + 0.9676
		while get_time() < wuT:
			q = 0
		if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
			if get_entity_type() == Entities.Cactus:
				harvest()
			else:
				use_item(Items.Water)
		else:
			use_item(Items.Water)
		for q in P:
			for d in q:
				move(d)
		hb = 0
		while num_items(Items.Cactus) <= 0:
			hb = get_time()
		plant(Entities.Cactus)
		move(South)
		pkC(None)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkA(West, South)
		tl = get_time()
		if hb == 0:
			if use_item(Items.Water, 4):
				tl = get_time() - 0.0988
		DL = tl + 0.9676
		if DL < hb + 2.58:
			DL = hb + 2.58
		TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
		if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, West, North, 0, 6, 7):
			own(TFS, West, North, 0, 5, DL)
		else:
			fsSW_NE()
			move(West)
			move(North)
			if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, West, North, 1, 6, 7):
				own(TFS, West, North, 1, 5, DL)
			else:
				fSW_NE()
				move(West)
				move(North)
				if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, West, North, 2, 6, 7):
					own(TFS, West, North, 2, 5, DL)
				else:
					fSW_NE()
					move(West)
					move(North)
					if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, West, North, 3, 7, 7):
						own(TFS, West, North, 3, 6, DL)
					else:
						fSW_NE()
						move(West)
						move(North)
						if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, West, North, 4, 7, 7):
							own(TFS, West, North, 4, 6, DL)
						else:
							fSW_NE()
							move(West)
							move(North)
							if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, West, North, 5, 7, 7):
								own(TFS, West, North, 5, 6, DL)
							else:
								fSW_NE()
								move(West)
								move(North)
								fSW_NE()
								move(West)
								move(North)
								fsSW_NE()
		if tl + 0.9676 > hb + 2.50:
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
	spawn_drone(w19)
	def w24():
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(East)
		move(South)
		move(South)
		move(South)
		move(South)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(East)
		till()
		plant(Entities.Cactus)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(East)
		move(East)
		till()
		plant(Entities.Cactus)
		move(North)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		move(North)
		till()
		plant(Entities.Cactus)
		move(East)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		move(East)
		move(East)
		till()
		plant(Entities.Cactus)
		move(South)
		till()
		plant(Entities.Cactus)
		tl = get_time()
		fsSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fSW_NE()
		move(West)
		move(North)
		fsSW_NE()
		wuT = tl + 0.9676
		while get_time() < wuT:
			q = 0
		if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
			if get_entity_type() == Entities.Cactus:
				harvest()
			else:
				use_item(Items.Water)
		else:
			use_item(Items.Water)
		hb = 0
		while num_items(Items.Cactus) <= 0:
			hb = get_time()
		plant(Entities.Cactus)
		move(South)
		plant(Entities.Cactus)
		move(East)
		plant(Entities.Cactus)
		swap(North)
		pkC(None)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkC(West)
		pkA(West, South)
		tl = get_time()
		if hb == 0:
			if use_item(Items.Water, 4):
				tl = get_time() - 0.0988
		DL = tl + 0.9676
		if DL < hb + 2.58:
			DL = hb + 2.58
		TFS = (fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE, fsSW_NE)
		if get_time() + 0.7200 > DL and spawn_drone(hlp, TFS, West, North, 0, 6, 7):
			own(TFS, West, North, 0, 5, DL)
		else:
			fsSW_NE()
			move(West)
			move(North)
			if get_time() + 0.6300 > DL and spawn_drone(hlp, TFS, West, North, 1, 6, 7):
				own(TFS, West, North, 1, 5, DL)
			else:
				fSW_NE()
				move(West)
				move(North)
				if get_time() + 0.5400 > DL and spawn_drone(hlp, TFS, West, North, 2, 6, 7):
					own(TFS, West, North, 2, 5, DL)
				else:
					fSW_NE()
					move(West)
					move(North)
					if get_time() + 0.4500 > DL and spawn_drone(hlp, TFS, West, North, 3, 7, 7):
						own(TFS, West, North, 3, 6, DL)
					else:
						fSW_NE()
						move(West)
						move(North)
						if get_time() + 0.3600 > DL and spawn_drone(hlp, TFS, West, North, 4, 7, 7):
							own(TFS, West, North, 4, 6, DL)
						else:
							fSW_NE()
							move(West)
							move(North)
							if get_time() + 0.2700 > DL and spawn_drone(hlp, TFS, West, North, 5, 7, 7):
								own(TFS, West, North, 5, 6, DL)
							else:
								fSW_NE()
								move(West)
								move(North)
								fSW_NE()
								move(West)
								move(North)
								fsSW_NE()
		if tl + 0.9676 > hb + 2.50:
			wuT = tl + 0.9676
			while get_time() < wuT:
				q = 0
	spawn_drone(w24)
	move(South)
	till()
	plant(Entities.Cactus)
	move(East)
	till()
	plant(Entities.Cactus)
	move(East)
	till()
	plant(Entities.Cactus)
	move(North)
	till()
	plant(Entities.Cactus)
	move(North)
	till()
	plant(Entities.Cactus)
	move(East)
	move(East)
	move(East)
	till()
	plant(Entities.Cactus)
	move(West)
	till()
	plant(Entities.Cactus)
	move(North)
	till()
	plant(Entities.Cactus)
	move(West)
	till()
	plant(Entities.Cactus)
	move(North)
	till()
	plant(Entities.Cactus)
	move(West)
	till()
	plant(Entities.Cactus)
	move(North)
	till()
	plant(Entities.Cactus)
	if measure() < measure(South):
		swap(South)
	move(West)
	till()
	plant(Entities.Cactus)
	if measure() > measure(East):
		swap(East)
	move(North)
	till()
	plant(Entities.Cactus)
	if measure() < measure(South):
		swap(South)
	move(West)
	till()
	plant(Entities.Cactus)
	move(West)
	till()
	plant(Entities.Cactus)
	move(North)
	till()
	plant(Entities.Cactus)
	move(West)
	till()
	plant(Entities.Cactus)
	move(South)
	till()
	plant(Entities.Cactus)
	move(East)
	move(South)
	till()
	plant(Entities.Cactus)
	move(South)
	till()
	plant(Entities.Cactus)
	move(East)
	till()
	plant(Entities.Cactus)
	if measure() < measure(West):
		swap(West)
	move(South)
	till()
	plant(Entities.Cactus)
	if measure() > measure(North):
		swap(North)
	move(East)
	till()
	plant(Entities.Cactus)
	if measure() < measure(West):
		swap(West)
	move(South)
	till()
	plant(Entities.Cactus)
	tl = get_time()
	v3 = measure()
	while v3 == None:
		v3 = measure()
	v1 = measure(South)
	while v1 == None:
		v1 = measure(South)
	x7 = measure(North)
	while x7 == None:
		x7 = measure(North)
	x5 = measure(East)
	while x5 == None:
		x5 = measure(East)
	if not x7 >= v3 <= x5:
		if x5 < x7:
			swap(East)
			v3 = measure()
			x5 = measure(East)
		else:
			swap(North)
			v3 = measure()
			x7 = measure(North)
	while v1 > v3:
		swap(South)
		q = v1
		v1 = v3
		v3 = q
		x7 = measure(North)
		x5 = measure(East)
		if not x7 >= v3 <= x5:
			if x5 < x7:
				swap(East)
				v3 = measure()
				x5 = measure(East)
			else:
				swap(North)
				v3 = measure()
				x7 = measure(North)
	move(South)
	v0 = measure(West)
	while v0 == None:
		v0 = measure(West)
	v2 = measure(East)
	while v2 == None:
		v2 = measure(East)
	while True:
		if v2 < v1:
			swap(East)
			q = v2
			v2 = v1
			v1 = q
		elif v3 < v1 and not (x7 < v1 or x5 < v1):
			swap(North)
			q = v3
			v3 = v1
			v1 = q
		elif v0 > v1:
			swap(West)
			q = v0
			v0 = v1
			v1 = q
		else:
			break
	move(East)
	x5 = measure(North)
	while x5 == None:
		x5 = measure(North)
	x6 = measure(East)
	while x6 == None:
		x6 = measure(East)
	if not x5 >= v2 <= x6:
		if x6 < x5:
			swap(East)
			v2 = measure()
			x6 = measure(East)
		else:
			swap(North)
			v2 = measure()
			x5 = measure(North)
	while v1 > v2:
		swap(West)
		q = v1
		v1 = v2
		v2 = q
		x5 = measure(North)
		x6 = measure(East)
		if not x5 >= v2 <= x6:
			if x6 < x5:
				swap(East)
				v2 = measure()
				x6 = measure(East)
			else:
				swap(North)
				v2 = measure()
				x5 = measure(North)
	move(West)
	if not v3 >= v1 <= v2:
		if v2 < v3:
			swap(East)
			q = v2
			v2 = v1
			v1 = q
		else:
			swap(North)
			q = v3
			v3 = v1
			v1 = q
	while v0 > v1:
		swap(West)
		q = v0
		v0 = v1
		v1 = q
		if not v3 >= v1 <= v2:
			if v2 < v3:
				swap(East)
				q = v2
				v2 = v1
				v1 = q
			else:
				swap(North)
				q = v3
				v3 = v1
				v1 = q
	move(West)
	x4 = measure(West)
	while x4 == None:
		x4 = measure(West)
	if x4 > v0:
		swap(West)
		v0 = measure()
		x4 = measure(West)
	if v1 < v0:
		swap(East)
		q = v1
		v1 = v0
		v0 = q
		x4 = measure(West)
		if x4 > v0:
			swap(West)
			v0 = measure()
			x4 = measure(West)
	cur = 0
	while True:
		d0 = x4 > v0 or v0 > v1
		d1 = v0 > v1 or v1 > v3 or v1 > v2
		d2 = v1 > v2 or v2 > x5 or v2 > x6
		d3 = v1 > v3 or v3 > x7 or v3 > x5
		if cur == 0:
			if d1:
				move(East)
				cur = 1
			elif d2:
				move(East)
				move(East)
				cur = 2
			elif d3:
				move(East)
				move(North)
				cur = 3
			elif d0:
				q = 0
			else:
				break
		elif cur == 1:
			if d2:
				move(East)
				cur = 2
			elif d0:
				move(West)
				cur = 0
			elif d3:
				move(North)
				cur = 3
			elif d1:
				q = 0
			else:
				break
		elif cur == 2:
			if d1:
				move(West)
				cur = 1
			elif d0:
				move(West)
				move(West)
				cur = 0
			elif d3:
				move(West)
				move(North)
				cur = 3
			elif d2:
				q = 0
			else:
				break
		elif cur == 3:
			if d1:
				move(South)
				cur = 1
			elif d2:
				move(East)
				move(South)
				cur = 2
			elif d0:
				move(West)
				move(South)
				cur = 0
			elif d3:
				q = 0
			else:
				break
		if cur == 0:
			x4 = measure(West)
			if x4 > v0:
				swap(West)
				v0 = measure()
				x4 = measure(West)
			if v1 < v0:
				swap(East)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
		elif cur == 1:
			if not v3 >= v1 <= v2:
				if v2 < v3:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				else:
					swap(North)
					q = v3
					v3 = v1
					v1 = q
			while v0 > v1:
				swap(West)
				q = v0
				v0 = v1
				v1 = q
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
		elif cur == 2:
			x5 = measure(North)
			x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
		elif cur == 3:
			x7 = measure(North)
			x5 = measure(East)
			if not x7 >= v3 <= x5:
				if x5 < x7:
					swap(East)
					v3 = measure()
					x5 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x7 = measure(North)
			while v1 > v3:
				swap(South)
				q = v1
				v1 = v3
				v3 = q
				x7 = measure(North)
				x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
	if cur == 0:
		move(North)
		move(North)
		move(North)
		move(North)
		move(North)
	elif cur == 1:
		move(West)
		move(North)
		move(North)
		move(North)
		move(North)
		move(North)
	elif cur == 2:
		move(West)
		move(West)
		move(North)
		move(North)
		move(North)
		move(North)
		move(North)
	else:
		move(West)
		move(North)
		move(North)
		move(North)
		move(North)
	v3 = measure()
	while v3 == None:
		v3 = measure()
	v1 = measure(West)
	while v1 == None:
		v1 = measure(West)
	x6 = measure(North)
	while x6 == None:
		x6 = measure(North)
	x7 = measure(East)
	while x7 == None:
		x7 = measure(East)
	if not x6 >= v3 <= x7:
		if x7 < x6:
			swap(East)
			v3 = measure()
			x7 = measure(East)
		else:
			swap(North)
			v3 = measure()
			x6 = measure(North)
	while v1 > v3:
		swap(West)
		q = v1
		v1 = v3
		v3 = q
		x6 = measure(North)
		x7 = measure(East)
		if not x6 >= v3 <= x7:
			if x7 < x6:
				swap(East)
				v3 = measure()
				x7 = measure(East)
			else:
				swap(North)
				v3 = measure()
				x6 = measure(North)
	move(West)
	v0 = measure(South)
	while v0 == None:
		v0 = measure(South)
	v2 = measure(North)
	while v2 == None:
		v2 = measure(North)
	while True:
		if v2 < v1:
			swap(North)
			q = v2
			v2 = v1
			v1 = q
		elif v3 < v1 and not (x6 < v1 or x7 < v1):
			swap(East)
			q = v3
			v3 = v1
			v1 = q
		elif v0 > v1:
			swap(South)
			q = v0
			v0 = v1
			v1 = q
		else:
			break
	move(North)
	x5 = measure(North)
	while x5 == None:
		x5 = measure(North)
	x6 = measure(East)
	while x6 == None:
		x6 = measure(East)
	if not x5 >= v2 <= x6:
		if x6 < x5:
			swap(East)
			v2 = measure()
			x6 = measure(East)
		else:
			swap(North)
			v2 = measure()
			x5 = measure(North)
	while v1 > v2:
		swap(South)
		q = v1
		v1 = v2
		v2 = q
		x5 = measure(North)
		x6 = measure(East)
		if not x5 >= v2 <= x6:
			if x6 < x5:
				swap(East)
				v2 = measure()
				x6 = measure(East)
			else:
				swap(North)
				v2 = measure()
				x5 = measure(North)
	move(South)
	if not v2 >= v1 <= v3:
		if v3 < v2:
			swap(East)
			q = v3
			v3 = v1
			v1 = q
		else:
			swap(North)
			q = v2
			v2 = v1
			v1 = q
	while v0 > v1:
		swap(South)
		q = v0
		v0 = v1
		v1 = q
		if not v2 >= v1 <= v3:
			if v3 < v2:
				swap(East)
				q = v3
				v3 = v1
				v1 = q
			else:
				swap(North)
				q = v2
				v2 = v1
				v1 = q
	move(South)
	x4 = measure(South)
	while x4 == None:
		x4 = measure(South)
	if x4 > v0:
		swap(South)
		v0 = measure()
		x4 = measure(South)
	if v1 < v0:
		swap(North)
		q = v1
		v1 = v0
		v0 = q
		x4 = measure(South)
		if x4 > v0:
			swap(South)
			v0 = measure()
			x4 = measure(South)
	cur = 0
	while True:
		d0 = x4 > v0 or v0 > v1
		d1 = v0 > v1 or v1 > v2 or v1 > v3
		d2 = v1 > v2 or v2 > x5 or v2 > x6
		d3 = v1 > v3 or v3 > x6 or v3 > x7
		if cur == 0:
			if d1:
				move(North)
				cur = 1
			elif d2:
				move(North)
				move(North)
				cur = 2
			elif d3:
				move(East)
				move(North)
				cur = 3
			elif d0:
				q = 0
			else:
				break
		elif cur == 1:
			if d0:
				move(South)
				cur = 0
			elif d2:
				move(North)
				cur = 2
			elif d3:
				move(East)
				cur = 3
			elif d1:
				q = 0
			else:
				break
		elif cur == 2:
			if d1:
				move(South)
				cur = 1
			elif d0:
				move(South)
				move(South)
				cur = 0
			elif d3:
				move(East)
				move(South)
				cur = 3
			elif d2:
				q = 0
			else:
				break
		elif cur == 3:
			if d1:
				move(West)
				cur = 1
			elif d0:
				move(West)
				move(South)
				cur = 0
			elif d2:
				move(West)
				move(North)
				cur = 2
			elif d3:
				q = 0
			else:
				break
		if cur == 0:
			x4 = measure(South)
			if x4 > v0:
				swap(South)
				v0 = measure()
				x4 = measure(South)
			if v1 < v0:
				swap(North)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(South)
				if x4 > v0:
					swap(South)
					v0 = measure()
					x4 = measure(South)
		elif cur == 1:
			if not v2 >= v1 <= v3:
				if v3 < v2:
					swap(East)
					q = v3
					v3 = v1
					v1 = q
				else:
					swap(North)
					q = v2
					v2 = v1
					v1 = q
			while v0 > v1:
				swap(South)
				q = v0
				v0 = v1
				v1 = q
				if not v2 >= v1 <= v3:
					if v3 < v2:
						swap(East)
						q = v3
						v3 = v1
						v1 = q
					else:
						swap(North)
						q = v2
						v2 = v1
						v1 = q
		elif cur == 2:
			x5 = measure(North)
			x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(South)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
		elif cur == 3:
			x6 = measure(North)
			x7 = measure(East)
			if not x6 >= v3 <= x7:
				if x7 < x6:
					swap(East)
					v3 = measure()
					x7 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x6 = measure(North)
			while v1 > v3:
				swap(West)
				q = v1
				v1 = v3
				v3 = q
				x6 = measure(North)
				x7 = measure(East)
				if not x6 >= v3 <= x7:
					if x7 < x6:
						swap(East)
						v3 = measure()
						x7 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x6 = measure(North)
	c = cur
	e = tl + 0.9345
	P = []
	if c == 0:
		if get_time() < e:
			move(East)
			if get_time() < e:
				move(East)
			else:
				P.append((East,))
		else:
			P.append((East, East,))
	elif c == 1:
		if get_time() < e:
			move(East)
			if get_time() < e:
				move(East)
				if get_time() < e:
					move(South)
				else:
					P.append((South,))
			else:
				P.append((East, South,))
		else:
			P.append((East, East, South,))
	elif c == 2:
		if get_time() < e:
			move(East)
			if get_time() < e:
				move(East)
				if get_time() < e:
					move(South)
					if get_time() < e:
						move(South)
					else:
						P.append((South,))
				else:
					P.append((South, South,))
			else:
				P.append((East, South, South,))
		else:
			P.append((East, East, South, South,))
	elif c == 3:
		if get_time() < e:
			move(East)
			if get_time() < e:
				move(South)
			else:
				P.append((South,))
		else:
			P.append((East, South,))
	wuT = tl + 0.9676
	while get_time() < wuT:
		q = 0
	if (get_time() // WDT) - num_items(Items.Water) >= NSIG:
		if get_entity_type() == Entities.Cactus:
			harvest()
		else:
			use_item(Items.Water)
	else:
		use_item(Items.Water)
	for q in P:
		for d in q:
			move(d)
	while num_items(Items.Cactus) <= 0:
		q = 0
	hm = get_time()
	plant(Entities.Cactus)
	move(East)
	plant(Entities.Cactus)
	if measure() < measure(West):
		swap(West)
	move(South)
	plant(Entities.Cactus)
	if measure() > measure(North):
		swap(North)
	move(East)
	plant(Entities.Cactus)
	if measure() < measure(West):
		swap(West)
	move(South)
	plant(Entities.Cactus)
	if measure() > measure(North):
		swap(North)
	move(East)
	plant(Entities.Cactus)
	if measure() < measure(West):
		swap(West)
	move(South)
	plant(Entities.Cactus)
	if measure() > measure(North):
		swap(North)
	move(East)
	plant(Entities.Cactus)
	if measure() < measure(West):
		swap(West)
	move(South)
	plant(Entities.Cactus)
	if measure() > measure(North):
		swap(North)
	move(East)
	plant(Entities.Cactus)
	move(East)
	plant(Entities.Cactus)
	move(East)
	plant(Entities.Cactus)
	swap(East)
	plant(Entities.Cactus)
	move(North)
	plant(Entities.Cactus)
	move(West)
	plant(Entities.Cactus)
	move(North)
	plant(Entities.Cactus)
	move(West)
	plant(Entities.Cactus)
	move(North)
	plant(Entities.Cactus)
	move(West)
	plant(Entities.Cactus)
	move(North)
	plant(Entities.Cactus)
	move(West)
	plant(Entities.Cactus)
	move(North)
	plant(Entities.Cactus)
	move(West)
	tw = 0
	if get_time() > hm + 1.48:
		tw = use_item(Items.Water, 4)
	plant(Entities.Cactus)
	tl = get_time()
	if tw:
		tl = tl - 0.0988
	if measure() > measure(East):
		swap(East)
		if tw:
			tl = tl - 0.0320
	xcasq(North, 1)
	move(East)
	if measure() < measure(South):
		swap(South)
	move(South)
	if measure() > measure(East):
		swap(East)
	move(East)
	if measure() < measure(South):
		swap(South)
	move(South)
	if measure() > measure(East):
		swap(East)
	move(East)
	if measure() < measure(South):
		swap(South)
	move(South)
	if measure() > measure(East):
		swap(East)
	move(East)
	move(South)
	v3 = measure()
	v1 = measure(South)
	while v1 == None:
		v1 = measure(South)
	x7 = measure(North)
	while x7 == None:
		x7 = measure(North)
	x5 = measure(East)
	while x5 == None:
		x5 = measure(East)
	if not x7 >= v3 <= x5:
		if x5 < x7:
			swap(East)
			v3 = measure()
			x5 = measure(East)
		else:
			swap(North)
			v3 = measure()
			x7 = measure(North)
	while v1 > v3:
		swap(South)
		q = v1
		v1 = v3
		v3 = q
		x7 = measure(North)
		x5 = measure(East)
		if not x7 >= v3 <= x5:
			if x5 < x7:
				swap(East)
				v3 = measure()
				x5 = measure(East)
			else:
				swap(North)
				v3 = measure()
				x7 = measure(North)
	move(South)
	v0 = measure(West)
	while v0 == None:
		v0 = measure(West)
	v2 = measure(East)
	while v2 == None:
		v2 = measure(East)
	while True:
		if v2 < v1:
			swap(East)
			q = v2
			v2 = v1
			v1 = q
		elif v3 < v1 and not (x7 < v1 or x5 < v1):
			swap(North)
			q = v3
			v3 = v1
			v1 = q
		elif v0 > v1:
			swap(West)
			q = v0
			v0 = v1
			v1 = q
		else:
			break
	move(East)
	x5 = measure(North)
	x6 = measure(East)
	while x6 == None:
		x6 = measure(East)
	if not x5 >= v2 <= x6:
		if x6 < x5:
			swap(East)
			v2 = measure()
			x6 = measure(East)
		else:
			swap(North)
			v2 = measure()
			x5 = measure(North)
	while v1 > v2:
		swap(West)
		q = v1
		v1 = v2
		v2 = q
		x5 = measure(North)
		x6 = measure(East)
		if not x5 >= v2 <= x6:
			if x6 < x5:
				swap(East)
				v2 = measure()
				x6 = measure(East)
			else:
				swap(North)
				v2 = measure()
				x5 = measure(North)
	move(West)
	if not v3 >= v1 <= v2:
		if v2 < v3:
			swap(East)
			q = v2
			v2 = v1
			v1 = q
		else:
			swap(North)
			q = v3
			v3 = v1
			v1 = q
	while v0 > v1:
		swap(West)
		q = v0
		v0 = v1
		v1 = q
		if not v3 >= v1 <= v2:
			if v2 < v3:
				swap(East)
				q = v2
				v2 = v1
				v1 = q
			else:
				swap(North)
				q = v3
				v3 = v1
				v1 = q
	move(West)
	x4 = measure(West)
	while x4 == None:
		x4 = measure(West)
	if x4 > v0:
		swap(West)
		v0 = measure()
		x4 = measure(West)
	if v1 < v0:
		swap(East)
		q = v1
		v1 = v0
		v0 = q
		x4 = measure(West)
		if x4 > v0:
			swap(West)
			v0 = measure()
			x4 = measure(West)
	cur = 0
	while True:
		d0 = x4 > v0 or v0 > v1
		d1 = v0 > v1 or v1 > v3 or v1 > v2
		d2 = v1 > v2 or v2 > x5 or v2 > x6
		d3 = v1 > v3 or v3 > x7 or v3 > x5
		if cur == 0:
			if d1:
				move(East)
				cur = 1
			elif d2:
				move(East)
				move(East)
				cur = 2
			elif d3:
				move(East)
				move(North)
				cur = 3
			elif d0:
				q = 0
			else:
				break
		elif cur == 1:
			if d0:
				move(West)
				cur = 0
			elif d2:
				move(East)
				cur = 2
			elif d3:
				move(North)
				cur = 3
			elif d1:
				q = 0
			else:
				break
		elif cur == 2:
			if d1:
				move(West)
				cur = 1
			elif d0:
				move(West)
				move(West)
				cur = 0
			elif d3:
				move(West)
				move(North)
				cur = 3
			elif d2:
				q = 0
			else:
				break
		elif cur == 3:
			if d1:
				move(South)
				cur = 1
			elif d0:
				move(West)
				move(South)
				cur = 0
			elif d2:
				move(East)
				move(South)
				cur = 2
			elif d3:
				q = 0
			else:
				break
		if cur == 0:
			x4 = measure(West)
			if x4 > v0:
				swap(West)
				v0 = measure()
				x4 = measure(West)
			if v1 < v0:
				swap(East)
				q = v1
				v1 = v0
				v0 = q
				x4 = measure(West)
				if x4 > v0:
					swap(West)
					v0 = measure()
					x4 = measure(West)
		elif cur == 1:
			if not v3 >= v1 <= v2:
				if v2 < v3:
					swap(East)
					q = v2
					v2 = v1
					v1 = q
				else:
					swap(North)
					q = v3
					v3 = v1
					v1 = q
			while v0 > v1:
				swap(West)
				q = v0
				v0 = v1
				v1 = q
				if not v3 >= v1 <= v2:
					if v2 < v3:
						swap(East)
						q = v2
						v2 = v1
						v1 = q
					else:
						swap(North)
						q = v3
						v3 = v1
						v1 = q
		elif cur == 2:
			x5 = measure(North)
			x6 = measure(East)
			if not x5 >= v2 <= x6:
				if x6 < x5:
					swap(East)
					v2 = measure()
					x6 = measure(East)
				else:
					swap(North)
					v2 = measure()
					x5 = measure(North)
			while v1 > v2:
				swap(West)
				q = v1
				v1 = v2
				v2 = q
				x5 = measure(North)
				x6 = measure(East)
				if not x5 >= v2 <= x6:
					if x6 < x5:
						swap(East)
						v2 = measure()
						x6 = measure(East)
					else:
						swap(North)
						v2 = measure()
						x5 = measure(North)
		elif cur == 3:
			x7 = measure(North)
			x5 = measure(East)
			if not x7 >= v3 <= x5:
				if x5 < x7:
					swap(East)
					v3 = measure()
					x5 = measure(East)
				else:
					swap(North)
					v3 = measure()
					x7 = measure(North)
			while v1 > v3:
				swap(South)
				q = v1
				v1 = v3
				v3 = q
				x7 = measure(North)
				x5 = measure(East)
				if not x7 >= v3 <= x5:
					if x5 < x7:
						swap(East)
						v3 = measure()
						x5 = measure(East)
					else:
						swap(North)
						v3 = measure()
						x7 = measure(North)
	wuT = tl + 0.9676
	while get_time() < wuT:
		q = 0
	wuT = hm + 2.50
	while get_time() < wuT:
		q = 0
	while num_drones() > 1:
		q = 0
	harvest()

w0()
