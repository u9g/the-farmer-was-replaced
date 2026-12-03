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
	for harvest_step in range(50):
		harvest()
	unlock(Unlocks.Plant)
	for harvest_step in range(30):
		harvest()
	expand_unlock = Unlocks.Expand
	speed_unlock = Unlocks.Speed
	bush_entity = Entities.Bush
	hay_item = Items.Hay
	wood_item = Items.Wood
	unlock(expand_unlock)
	plant(bush_entity)
	move(North)
	plant(bush_entity)
	move(North)
	harvest()
	harvest()
	harvest()
	harvest()
	while num_items(hay_item) < 20:
		harvest()
	unlock(speed_unlock)
	# 1x3 strip (bush A, bush B, grass G): first 2 bushes give <= 10 wood < 20
	move(North)
	while not can_harvest():
		continue
	harvest()
	move(North)
	while not can_harvest():
		continue
	harvest()
	plant(bush_entity)
	bush_ready_time = get_time() + 3.0
	move(South)
	plant(bush_entity)
	move(South)
	while True:
		harvest()
		while get_time() < bush_ready_time:
			while not can_harvest():
				continue
			harvest()
		move(South)
		while not can_harvest():
			continue
		harvest()
		if unlock(expand_unlock):
			break
		move(South)
		while not can_harvest():
			continue
		harvest()
		if unlock(expand_unlock):
			break
		plant(bush_entity)
		bush_ready_time = get_time() + 3.0
		move(North)
		plant(bush_entity)
		move(North)
		harvest()
		while get_time() < bush_ready_time:
			while not can_harvest():
				continue
			harvest()
		move(North)
		while not can_harvest():
			continue
		harvest()
		if unlock(expand_unlock):
			break
		move(North)
		while not can_harvest():
			continue
		harvest()
		if unlock(expand_unlock):
			break
		plant(bush_entity)
		bush_ready_time = get_time() + 3.0
		move(South)
		plant(bush_entity)
		move(South)
	if num_unlocked(Unlocks.Carrots) < 1:
		watering_unlock = Unlocks.Watering
		carrots_unlock = Unlocks.Carrots
		start_y = get_pos_y()
		if not start_y:
			bush_loop_dirs = (North, East, North, West, North)
			bush_reharvest_dirs = (North, East, North, West)
		elif start_y == 1:
			bush_loop_dirs = (East, North, West, North, North)
			bush_reharvest_dirs = (East, North, West)
		else:
			bush_loop_dirs = (North, North, East, North, West)
			bush_reharvest_dirs = None
		for move_dir in bush_loop_dirs:
			plant(bush_entity)
			move(move_dir)
		if bush_reharvest_dirs:
			for move_dir in bush_reharvest_dirs:
				while not can_harvest():
					continue
				harvest()
				plant(bush_entity)
				move(move_dir)
		while True:
			while not can_harvest():
				continue
			harvest()
			if unlock(speed_unlock):
				first_post_speed_dir = North
				remaining_five_loop_dirs = (North, East, North, West)
				break
			plant(bush_entity)
			move(North)
			while not can_harvest():
				continue
			harvest()
			if unlock(speed_unlock):
				first_post_speed_dir = North
				remaining_five_loop_dirs = (East, North, West)
				break
			plant(bush_entity)
			move(North)
			while not can_harvest():
				continue
			harvest()
			if unlock(speed_unlock):
				first_post_speed_dir = East
				remaining_five_loop_dirs = (North, West)
				break
			plant(bush_entity)
			move(East)
			while not can_harvest():
				continue
			harvest()
			if unlock(speed_unlock):
				first_post_speed_dir = North
				remaining_five_loop_dirs = (West,)
				break
			plant(bush_entity)
			move(North)
			while not can_harvest():
				continue
			harvest()
			if unlock(speed_unlock):
				first_post_speed_dir = West
				remaining_five_loop_dirs = ()
				break
			plant(bush_entity)
			move(West)
		plant(bush_entity)
		move(first_post_speed_dir)
		for remaining_move_dir in remaining_five_loop_dirs:
			while not can_harvest():
				continue
			harvest()
			plant(bush_entity)
			move(remaining_move_dir)
		six_tile_loop_dirs = (North, North, East, South, South)
		watering_pending = True
		target_unlock = watering_unlock
		while True:
			if num_items(wood_item) < 20:
				for loop_move_dir in six_tile_loop_dirs:
					while not can_harvest():
						continue
					harvest()
					plant(bush_entity)
					move(loop_move_dir)
				while not can_harvest():
					continue
				harvest()
				plant(bush_entity)
				move(East)
				harvest()
				move(East)
			else:
				while not can_harvest():
					continue
				harvest()
				if unlock(target_unlock):
					remaining_six_loop_dirs = six_tile_loop_dirs
				else:
					plant(bush_entity)
					move(North)
					while not can_harvest():
						continue
					harvest()
					if unlock(target_unlock):
						remaining_six_loop_dirs = (North, East, South, South)
					else:
						plant(bush_entity)
						move(North)
						while not can_harvest():
							continue
						harvest()
						if unlock(target_unlock):
							remaining_six_loop_dirs = (East, South, South)
						else:
							plant(bush_entity)
							move(East)
							while not can_harvest():
								continue
							harvest()
							if unlock(target_unlock):
								remaining_six_loop_dirs = (South, South)
							else:
								plant(bush_entity)
								move(South)
								while not can_harvest():
									continue
								harvest()
								if unlock(target_unlock):
									remaining_six_loop_dirs = (South,)
								else:
									plant(bush_entity)
									move(South)
									while not can_harvest():
										continue
									harvest()
									if unlock(target_unlock):
										remaining_six_loop_dirs = ()
									else:
										plant(bush_entity)
										move(East)
										harvest()
										move(East)
										continue
				plant(bush_entity)
				for remaining_move_dir in remaining_six_loop_dirs:
					move(remaining_move_dir)
					while not can_harvest():
						continue
					harvest()
					plant(bush_entity)
				if watering_pending:
					watering_pending = False
					target_unlock = carrots_unlock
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

# 3x3 hay bursts (column 2 grass, after each carrot/bush pass until Grass 2 and 320 hay): stand on
# one grass cell watered to HB_W (up to HB_WQ tanks, idle before Grass 2) and harvest it as it
# regrows (0.5 s / (1 + 4 * water)) instead of walking between two dry cells (-9 s whole run).
# The burst cell is (2, 2), a 5-Tree cycle tree (and 4x4 D0 tree) later, so the burst water feeds
# those trees too; column 2 is walked bush (2, 0) -> South -> burst cell without backtracking.
HAY_BURST_MIN_WATER = 0.5
HAY_BURST_FIRST_HARVESTS = 20
HAY_BURST_SECOND_HARVESTS = 8


EARLY_3X3_COL0_CARROT_COUNT = 0

EARLY_3X3_COL0_ALL_CARROTS = False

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

def e_3_c1_s3(col_move_dirs):
	has_speed_3 = False
	for move_dir in col_move_dirs:
		if can_harvest():
			harvest()
			if not has_speed_3:
				if unlock(Unlocks.Speed):
					has_speed_3 = True
			plant(ENTITY_BUSH)
		else:
			tile_crop = get_entity_type()
			if tile_crop == ENTITY_BUSH:
				while not can_harvest():
					continue
				harvest()
				if not has_speed_3:
					if unlock(Unlocks.Speed):
						has_speed_3 = True
				plant(ENTITY_BUSH)
			elif tile_crop == ENTITY_GRASS:
				harvest()
				plant(ENTITY_BUSH)
			elif not tile_crop:
				plant(ENTITY_BUSH)
		move(move_dir)
	return has_speed_3

def e_3_c1_g2(col_move_dirs):
	for move_dir in col_move_dirs:
		if can_harvest():
			harvest()
			plant(ENTITY_BUSH)
		else:
			tile_crop = get_entity_type()
			if tile_crop == ENTITY_GRASS:
				harvest()
				plant(ENTITY_BUSH)
			elif not tile_crop:
				plant(ENTITY_BUSH)
		move(move_dir)

def e_3_pc0(carrot_water_min):
	global EARLY_3X3_COL0_CARROT_COUNT
	global EARLY_3X3_COL0_ALL_CARROTS
	if not EARLY_3X3_COL0_ALL_CARROTS:
		if get_ground_type() != GROUND_SOIL:
			till()
		EARLY_3X3_COL0_CARROT_COUNT += 1
		if EARLY_3X3_COL0_CARROT_COUNT >= 3:
			EARLY_3X3_COL0_ALL_CARROTS = True
	plant(ENTITY_CARROT)
	if get_water() < carrot_water_min:
		use_item(ITEM_WATER)

def e_3_c0_unr(carrot_water_min):
	tile_crop = get_entity_type()
	if tile_crop == ENTITY_BUSH:
		while not can_harvest():
			continue
		harvest()
		plant(ENTITY_CARROT)
		if get_water() < carrot_water_min:
			use_item(ITEM_WATER)
	elif tile_crop == ENTITY_CARROT:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			harvest()
			plant(ENTITY_CARROT)
		if get_water() < carrot_water_min:
			use_item(ITEM_WATER)
	elif not tile_crop or tile_crop == ENTITY_GRASS:
		if tile_crop:
			harvest()
		plant(ENTITY_CARROT)
		if get_water() < carrot_water_min:
			use_item(ITEM_WATER)

def e_3_c0_lo_unr(carrot_water_min, carrot_stock_limit):
	global EARLY_3X3_COL0_CARROT_COUNT
	global EARLY_3X3_COL0_ALL_CARROTS
	tile_crop = get_entity_type()
	ready_to_replant = False
	if tile_crop == ENTITY_BUSH:
		while not can_harvest():
			continue
		harvest()
		ready_to_replant = True
	elif tile_crop == ENTITY_CARROT:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			harvest()
			ready_to_replant = True
		else:
			if get_water() < carrot_water_min:
				use_item(ITEM_WATER)
			if not EARLY_3X3_COL0_ALL_CARROTS:
				EARLY_3X3_COL0_CARROT_COUNT += 1
				if EARLY_3X3_COL0_CARROT_COUNT >= 3:
					EARLY_3X3_COL0_ALL_CARROTS = True
			return
	elif not tile_crop or tile_crop == ENTITY_GRASS:
		if tile_crop:
			harvest()
		ready_to_replant = True
	elif not EARLY_3X3_COL0_ALL_CARROTS:
		EARLY_3X3_COL0_CARROT_COUNT = 0
	if ready_to_replant:
		if num_items(ITEM_CARROT) >= carrot_stock_limit:
			plant(ENTITY_BUSH)
			if not EARLY_3X3_COL0_ALL_CARROTS:
				EARLY_3X3_COL0_CARROT_COUNT = 0
		else:
			e_3_pc0(carrot_water_min)

def e_3_c0_hi_unr(carrot_water_min, carrot_stock_limit):
	tile_crop = get_entity_type()
	if tile_crop == ENTITY_BUSH:
		while not can_harvest():
			continue
		return True
	if tile_crop == ENTITY_CARROT:
		if get_water() > 0.1:
			while not can_harvest():
				continue
			return True
		if get_water() < carrot_water_min:
			use_item(ITEM_WATER)
	elif not tile_crop or tile_crop == ENTITY_GRASS:
		if tile_crop:
			harvest()
		if num_items(ITEM_CARROT) >= carrot_stock_limit and num_items(ITEM_WOOD) < 50:
			plant(ENTITY_BUSH)
		else:
			plant(ENTITY_CARROT)
			if get_water() < carrot_water_min:
				use_item(ITEM_WATER)
	return False

def e_3_c0_g2_unr(carrot_water_min, check_wood_stock):
	tile_crop = get_entity_type()
	if tile_crop == ENTITY_CARROT:
		if get_water() < carrot_water_min:
			use_item(ITEM_WATER)
	elif not tile_crop or tile_crop == ENTITY_GRASS:
		if tile_crop:
			harvest()
		plant_bush_instead = False
		if num_items(ITEM_CARROT) >= 64:
			if not check_wood_stock:
				plant_bush_instead = True
			elif num_items(ITEM_WOOD) < 50:
				plant_bush_instead = True
		if plant_bush_instead:
			plant(ENTITY_BUSH)
		else:
			if not EARLY_3X3_COL0_ALL_CARROTS:
				if get_ground_type() != GROUND_SOIL:
					till()
			plant(ENTITY_CARROT)
			if get_water() < carrot_water_min:
				use_item(ITEM_WATER)

def e_3_b20(has_70_carrots, bush_at_2_0_ready):
	if can_harvest():
		harvest()
		if has_70_carrots:
			if unlock(UNLOCK_TREES):
				return True
		plant(ENTITY_BUSH)
		return False
	if not bush_at_2_0_ready:
		tile_crop = get_entity_type()
		if tile_crop != ENTITY_BUSH:
			if tile_crop:
				harvest()
			plant(ENTITY_BUSH)
	return False

def e_3_pl_c(should_water):
	if not EARLY_3X3_COL0_ALL_CARROTS:
		if get_ground_type() != GROUND_SOIL:
			till()
	plant(ENTITY_CARROT)
	if should_water:
		if num_items(ITEM_WATER):
			if get_water() < 0.25:
				use_item(ITEM_WATER)

def e_3_c2_car(try_expand_unlock):
	if can_harvest():
		harvest()
		if try_expand_unlock:
			if unlock(UNLOCK_EXPAND):
				return True
		if num_items(ITEM_CARROT) < 20:
			if num_items(ITEM_HAY) >= 4:
				if num_items(ITEM_WOOD) >= 4:
					e_3_pl_c(True)
	else:
		if num_items(ITEM_CARROT) < 20:
			tile_crop = get_entity_type()
			if tile_crop != ENTITY_CARROT:
				if num_items(ITEM_HAY) >= 4:
					if num_items(ITEM_WOOD) >= 4:
						if tile_crop:
							harvest()
						e_3_pl_c(False)
	return False

def e_3_e3_u():
	tile_crop = get_entity_type()
	if tile_crop != ENTITY_TREE:
		if tile_crop:
			harvest()
		plant(ENTITY_TREE)
	if num_items(ITEM_WATER):
		if get_water() < 0.7:
			use_item(ITEM_WATER)

def e_3_e3_01(should_water_tree):
	want_carrot = False
	if num_items(ITEM_CARROT) < 20:
		if num_items(ITEM_HAY) >= 4:
			if num_items(ITEM_WOOD) >= 4:
				want_carrot = True
	if can_harvest():
		harvest()
		if unlock(UNLOCK_EXPAND):
			return True
		if want_carrot:
			e_3_pl_c(True)
		else:
			plant(ENTITY_TREE)
			if should_water_tree:
				if num_items(ITEM_WATER):
					if get_water() < 0.7:
						use_item(ITEM_WATER)
	else:
		tile_crop = get_entity_type()
		if want_carrot:
			if tile_crop != ENTITY_CARROT:
				if tile_crop != ENTITY_TREE:
					if tile_crop:
						harvest()
					e_3_pl_c(True)
		elif tile_crop != ENTITY_TREE:
			if tile_crop:
				harvest()
			plant(ENTITY_TREE)
			if should_water_tree:
				if num_items(ITEM_WATER):
					if get_water() < 0.7:
						use_item(ITEM_WATER)
		elif should_water_tree:
			if num_items(ITEM_WATER):
				if get_water() < 0.7:
					use_item(ITEM_WATER)
	return False

def _run_3x3():
	global EARLY_3X3_COL0_CARROT_COUNT
	global EARLY_3X3_COL0_ALL_CARROTS
	col_x = get_pos_x()
	move(East)
	col_x = (col_x + 1) % 3
	has_speed_3 = num_unlocked(Unlocks.Speed) >= 3
	has_grass_2 = num_unlocked(UNLOCK_GRASS) >= 2
	carrot_stock_limit = 44
	carrot_water_min = 0.01
	if has_speed_3:
		carrot_stock_limit = 64
		if has_grass_2:
			carrot_water_min = 0.2
	EARLY_3X3_COL0_CARROT_COUNT = 0
	EARLY_3X3_COL0_ALL_CARROTS = False
	north_col_dirs = (North, North, East)
	south_col_dirs = (South, South, East)
	if not has_speed_3:
		if col_x == 1:
			has_speed_3 = e_3_c1_s3(south_col_dirs)
			if has_speed_3:
				carrot_stock_limit = 64
				carrot_water_min = 0.01
			col_x = 2
		if not has_speed_3:
			if col_x == 2:
				col2_pos_y = get_pos_y()
				if col2_pos_y == 1:
					if can_harvest():
						harvest()
					move(North)
				elif col2_pos_y == 0:
					if can_harvest():
						harvest()
					move(South)
				if can_harvest():
					harvest()
				move(East)
				col_x = 0
	while not has_speed_3:
		if EARLY_3X3_COL0_ALL_CARROTS:
			carrot_count = num_items(ITEM_CARROT)
			if carrot_count < 29:
				for route_move_dir in north_col_dirs:
					if can_harvest():
						harvest()
						plant(ENTITY_CARROT)
						if get_water() < carrot_water_min:
							use_item(ITEM_WATER)
					else:
						e_3_c0_unr(carrot_water_min)
					move(route_move_dir)
			else:
				if num_items(ITEM_WOOD) < 35:
					for route_move_dir in north_col_dirs:
						if can_harvest():
							harvest()
							if num_items(ITEM_CARROT) >= carrot_stock_limit:
								plant(ENTITY_BUSH)
							else:
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
						else:
							e_3_c0_lo_unr(carrot_water_min, carrot_stock_limit)
						move(route_move_dir)
				else:
					for route_move_dir in north_col_dirs:
						if can_harvest() or e_3_c0_hi_unr(carrot_water_min, carrot_stock_limit):
							harvest()
							if num_items(ITEM_WOOD) >= 50:
								if not has_speed_3:
									if unlock(Unlocks.Speed):
										has_speed_3 = True
										carrot_stock_limit = 64
										carrot_water_min = 0.01
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
							elif num_items(ITEM_CARROT) >= carrot_stock_limit:
								plant(ENTITY_BUSH)
							else:
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
						move(route_move_dir)
					if has_speed_3:
						col_x = 1
						break
				if carrot_count >= 35:
					if num_items(ITEM_CARROT) >= 50:
						if num_items(ITEM_WOOD) >= 35:
							has_speed_3 = e_3_c1_s3(south_col_dirs)
							if has_speed_3:
								carrot_stock_limit = 64
								carrot_water_min = 0.01
								col_x = 2
								break
							harvest()
							move(East)
							continue
		else:
			for route_move_dir in north_col_dirs:
				if can_harvest():
					harvest()
					if num_items(ITEM_CARROT) >= carrot_stock_limit:
						plant(ENTITY_BUSH)
						EARLY_3X3_COL0_CARROT_COUNT = 0
					else:
						e_3_pc0(carrot_water_min)
				else:
					e_3_c0_lo_unr(carrot_water_min, carrot_stock_limit)
				move(route_move_dir)
		for route_move_dir in south_col_dirs:
			if can_harvest():
				harvest()
				plant(ENTITY_BUSH)
			else:
				tile_crop = get_entity_type()
				if tile_crop == ENTITY_BUSH:
					while not can_harvest():
						continue
					harvest()
					plant(ENTITY_BUSH)
				elif tile_crop == ENTITY_GRASS:
					harvest()
					plant(ENTITY_BUSH)
				elif not tile_crop:
					plant(ENTITY_BUSH)
			move(route_move_dir)
		harvest()
		move(East)
	row_plus_two = (2, 0, 1)
	row_y = get_pos_y()
	tree_1_ready = num_unlocked(UNLOCK_TREES) >= 1
	col1_bushes_ready = False
	bush_at_2_0_ready = False
	skip_first_two_cols = False
	if not tree_1_ready:
		if col_x == 1:
			check_trees_unlock = False
			if num_items(ITEM_CARROT) >= 70:
				if num_items(ITEM_WOOD) >= 35:
					check_trees_unlock = True
			for route_move_dir in north_col_dirs:
				if can_harvest():
					harvest()
					if check_trees_unlock:
						if unlock(UNLOCK_TREES):
							tree_1_ready = True
							break
					plant(ENTITY_BUSH)
				else:
					current_crop = get_entity_type()
					if current_crop == ENTITY_GRASS:
						harvest()
						plant(ENTITY_BUSH)
					elif not current_crop:
						plant(ENTITY_BUSH)
				move(route_move_dir)
			col1_bushes_ready = True
			row_y = row_plus_two[row_y]
			skip_first_two_cols = True
		elif col_x == 2:
			skip_first_two_cols = True
	next_row_map = (1, 2, 0)
	hay_burst_double_water = HAY_BURST_MIN_WATER - 0.25
	first_burst_extra_harvests = HAY_BURST_FIRST_HARVESTS - 1
	second_burst_extra_harvests = HAY_BURST_SECOND_HARVESTS - 1
	while not tree_1_ready:
		if skip_first_two_cols:
			skip_first_two_cols = False
			has_70_carrots = num_items(ITEM_CARROT) >= 70
		else:
			has_70_carrots = False
			carrot_count = num_items(ITEM_CARROT)
			low_carrots_fast_pass = False
			if EARLY_3X3_COL0_ALL_CARROTS:
				if carrot_count < 49:
					low_carrots_fast_pass = True
					for route_move_dir in north_col_dirs:
						if can_harvest():
							harvest()
							plant(ENTITY_CARROT)
							if get_water() < carrot_water_min:
								use_item(ITEM_WATER)
						else:
							current_crop = get_entity_type()
							if current_crop == ENTITY_CARROT:
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
							elif not current_crop or current_crop == ENTITY_GRASS:
								if current_crop:
									harvest()
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
						move(route_move_dir)
			if not low_carrots_fast_pass:
				unlocked_trees = False
				if num_items(ITEM_WOOD) < 35:
					for route_move_dir in north_col_dirs:
						if can_harvest():
							harvest()
							if num_items(ITEM_CARROT) >= 64:
								plant(ENTITY_BUSH)
							elif EARLY_3X3_COL0_ALL_CARROTS:
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
							else:
								e_3_pc0(carrot_water_min)
						else:
							e_3_c0_g2_unr(carrot_water_min, False)
						move(route_move_dir)
				else:
					for route_move_dir in north_col_dirs:
						if can_harvest():
							harvest()
							if num_items(ITEM_WOOD) >= 50:
								if unlock(UNLOCK_TREES):
									unlocked_trees = True
									break
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
							elif num_items(ITEM_CARROT) >= 64:
								plant(ENTITY_BUSH)
							else:
								plant(ENTITY_CARROT)
								if get_water() < carrot_water_min:
									use_item(ITEM_WATER)
						else:
							e_3_c0_g2_unr(carrot_water_min, True)
						move(route_move_dir)
					if unlocked_trees:
						break
				if carrot_count >= 55:
					has_70_carrots = num_items(ITEM_CARROT) >= 70
			if has_70_carrots:
				if num_items(ITEM_WOOD) >= 35:
					unlocked_trees = False
					for route_move_dir in north_col_dirs:
						if can_harvest():
							harvest()
							if unlock(UNLOCK_TREES):
								unlocked_trees = True
								break
							plant(ENTITY_BUSH)
						elif not col1_bushes_ready:
							current_crop = get_entity_type()
							if current_crop == ENTITY_GRASS:
								harvest()
								plant(ENTITY_BUSH)
							elif not current_crop:
								plant(ENTITY_BUSH)
						move(route_move_dir)
					if unlocked_trees:
						break
				else:
					for route_move_dir in north_col_dirs:
						if can_harvest():
							harvest()
							plant(ENTITY_BUSH)
						move(route_move_dir)
			elif col1_bushes_ready:
				for route_move_dir in north_col_dirs:
					if can_harvest():
						harvest()
						plant(ENTITY_BUSH)
					move(route_move_dir)
			else:
				e_3_c1_g2(north_col_dirs)
			col1_bushes_ready = True
			row_y = next_row_map[row_y]
		if not row_y:
			if not has_70_carrots:
				if bush_at_2_0_ready:
					if can_harvest():
						harvest()
						plant(ENTITY_BUSH)
				else:
					e_3_b20(False, False)
					bush_at_2_0_ready = True
			elif e_3_b20(True, bush_at_2_0_ready):
				break
			else:
				bush_at_2_0_ready = True
			move(South)
		elif row_y == 1:
			harvest()
			move(South)
			if e_3_b20(has_70_carrots, bush_at_2_0_ready):
				break
			bush_at_2_0_ready = True
			move(South)
			row_y = 0
		if not has_grass_2:
			tile_water = get_water()
			if tile_water < HAY_BURST_MIN_WATER:
				use_item(ITEM_WATER)
				if tile_water < hay_burst_double_water:
					use_item(ITEM_WATER)
			hay_count = num_items(ITEM_HAY)
			safe_burst_harvests = (299 - hay_count) // 5
			if safe_burst_harvests >= HAY_BURST_FIRST_HARVESTS:
				harvest()
				for burst_harvest_step in range(first_burst_extra_harvests):
					while not can_harvest():
						continue
					harvest()
			else:
				if safe_burst_harvests > 0:
					for burst_harvest_step in range(safe_burst_harvests):
						while not can_harvest():
							continue
						harvest()
					remaining_burst_harvests = HAY_BURST_FIRST_HARVESTS - safe_burst_harvests
				else:
					remaining_burst_harvests = HAY_BURST_FIRST_HARVESTS
				for burst_harvest_step in range(remaining_burst_harvests):
					while not can_harvest():
						continue
					harvest()
					if unlock(UNLOCK_GRASS):
						has_grass_2 = True
						carrot_water_min = 0.2
						while num_items(ITEM_HAY) < 4:
							while not can_harvest():
								continue
							harvest()
						break
		else:
			hay_count = num_items(ITEM_HAY)
			if hay_count < 320:
				tile_water = get_water()
				if tile_water < HAY_BURST_MIN_WATER:
					use_item(ITEM_WATER)
					if tile_water < hay_burst_double_water:
						use_item(ITEM_WATER)
				safe_burst_harvests = (319 - hay_count) // 10
				if safe_burst_harvests >= HAY_BURST_SECOND_HARVESTS:
					harvest()
					for burst_harvest_step in range(second_burst_extra_harvests):
						while not can_harvest():
							continue
						harvest()
				else:
					if safe_burst_harvests > 0:
						for burst_harvest_step in range(safe_burst_harvests):
							while not can_harvest():
								continue
							harvest()
						remaining_burst_harvests = HAY_BURST_SECOND_HARVESTS - safe_burst_harvests
					else:
						remaining_burst_harvests = HAY_BURST_SECOND_HARVESTS
					for burst_harvest_step in range(remaining_burst_harvests):
						while not can_harvest():
							continue
						harvest()
						if num_items(ITEM_HAY) >= 320:
							break
			elif can_harvest():
				harvest()
		if row_y:
			move(North)
			if e_3_b20(has_70_carrots, bush_at_2_0_ready):
				break
			bush_at_2_0_ready = True
			row_y = 0
		else:
			row_y = 2
		move(East)
	if not has_grass_2:
		if unlock(UNLOCK_GRASS):
			has_grass_2 = True
	if has_grass_2:
		unlock(UNLOCK_TREES)
	if num_unlocked(UNLOCK_TREES) < 2:
		e_3_go(2, 2)
		if get_ground_type() == GROUND_SOIL:
			till()
		while True:
			hay_needed = 300 - num_items(ITEM_HAY)
			if hay_needed <= 0:
				if not has_grass_2:
					unlock(UNLOCK_GRASS)
					has_grass_2 = True
				else:
					unlock(UNLOCK_TREES)
					break
			elif not has_grass_2:
				for burst_harvest_step in range((hay_needed + 4) // 5):
					while not can_harvest():
						continue
					harvest()
			else:
				for burst_harvest_step in range((hay_needed + 9) // 10):
					while not can_harvest():
						continue
					harvest()
	e_3_go(0, 0)
	has_watering_2 = num_unlocked(Unlocks.Watering) >= 2
	has_carrots_2 = num_unlocked(UNLOCK_CARROTS) >= 2
	cycle_step = 0
	if not has_carrots_2:
		for route_move_dir, should_water_tile in ((South, True), (West, False), (South, True)):
			tile_crop = get_entity_type()
			if tile_crop != ENTITY_TREE:
				if tile_crop:
					harvest()
				plant(ENTITY_TREE)
			if should_water_tile:
				if num_items(ITEM_WATER):
					if get_water() < 0.7:
						use_item(ITEM_WATER)
			move(route_move_dir)
		if can_harvest():
			harvest()
		move(West)
		tile_crop = get_entity_type()
		if tile_crop != ENTITY_TREE:
			if tile_crop:
				harvest()
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(West)
		e_3_c2_car(False)
		move(South)
	while not has_watering_2:
		if can_harvest():
			harvest()
			if unlock(Unlocks.Watering):
				has_watering_2 = True
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(South)
		if can_harvest():
			harvest()
			if not has_watering_2:
				if unlock(Unlocks.Watering):
					has_watering_2 = True
			elif unlock(UNLOCK_CARROTS):
				has_carrots_2 = True
				cycle_step = 2
				break
			plant(ENTITY_TREE)
		move(West)
		if can_harvest():
			harvest()
			if not has_watering_2:
				if unlock(Unlocks.Watering):
					has_watering_2 = True
			elif unlock(UNLOCK_CARROTS):
				has_carrots_2 = True
				cycle_step = 3
				break
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(South)
		if can_harvest():
			harvest()
		move(West)
		if can_harvest():
			harvest()
			if not has_watering_2:
				if unlock(Unlocks.Watering):
					has_watering_2 = True
			elif unlock(UNLOCK_CARROTS):
				has_carrots_2 = True
				cycle_step = 5
				break
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(West)
		e_3_c2_car(False)
		move(South)
	while not has_carrots_2:
		if can_harvest():
			harvest()
			if unlock(UNLOCK_CARROTS):
				cycle_step = 1
				break
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(South)
		if can_harvest():
			harvest()
			if unlock(UNLOCK_CARROTS):
				cycle_step = 2
				break
			plant(ENTITY_TREE)
		move(West)
		if can_harvest():
			harvest()
			if unlock(UNLOCK_CARROTS):
				cycle_step = 3
				break
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(South)
		if can_harvest():
			harvest()
		move(West)
		if can_harvest():
			harvest()
			if unlock(UNLOCK_CARROTS):
				cycle_step = 5
				break
			plant(ENTITY_TREE)
		if num_items(ITEM_WATER):
			if get_water() < 0.7:
				use_item(ITEM_WATER)
		move(West)
		e_3_c2_car(False)
		move(South)
	if cycle_step:
		plant(ENTITY_TREE)
		if cycle_step != 2:
			if num_items(ITEM_WATER):
				if get_water() < 0.7:
					use_item(ITEM_WATER)
		if cycle_step == 1 or cycle_step == 3:
			move(South)
		else:
			move(West)
	while True:
		if cycle_step <= 0:
			if e_3_e3_01(True):
				return
			move(South)
		if cycle_step <= 1:
			if e_3_e3_01(False):
				return
			move(West)
		if cycle_step <= 2:
			if can_harvest():
				harvest()
				if unlock(UNLOCK_EXPAND):
					return
				plant(ENTITY_TREE)
				if num_items(ITEM_WATER):
					if get_water() < 0.7:
						use_item(ITEM_WATER)
			else:
				e_3_e3_u()
			move(South)
		if cycle_step <= 3:
			if can_harvest():
				harvest()
			move(West)
		if cycle_step <= 4:
			if can_harvest():
				harvest()
				if unlock(UNLOCK_EXPAND):
					return
				plant(ENTITY_TREE)
				if num_items(ITEM_WATER):
					if get_water() < 0.7:
						use_item(ITEM_WATER)
			else:
				e_3_e3_u()
			move(West)
		if e_3_c2_car(True):
			return
		move(South)
		cycle_step = 0

if num_unlocked(Unlocks.Expand) < 3:
	_run_3x3()

def log(message):
	return


def width():
	return get_world_size()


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


def go_n(target_x, target_y, farm_size):
	delta_x = target_x - get_pos_x()
	if delta_x:
		for move_dir in FAST_MOVE_X_STEPS[farm_size][delta_x]:
			move(move_dir)
	delta_y = target_y - get_pos_y()
	if delta_y:
		for move_dir in FAST_MOVE_Y_STEPS[farm_size][delta_y]:
			move(move_dir)


# ---- running a job on every drone ------------------------------------------------------------

MINI_POWER_4X4_DIST_TABLE = (0, 1, 2, 1, 2, 3, 2, 1, 2, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 3, 2, 1, 2, 3, 2, 2, 3, 2, 1, 2, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 3, 2, 1, 2, 3, 2, 1, 2, 1)

MINI_POWER_DRONE_X = 0

MINI_POWER_DRONE_Y = 0

MINI_POWER_CURRENT_FLOWERS = 0

def e_pm_step(petal_bucket, dist_table, move_x_table, move_y_table, all_flowers_ready):
	global MINI_POWER_DRONE_X
	global MINI_POWER_DRONE_Y
	global MINI_POWER_CURRENT_FLOWERS
	current_tile_key = MINI_POWER_CURRENT_FLOWERS
	if len(petal_bucket) == 1:
		for best_tile_key in petal_bucket:
			break
	elif all_flowers_ready:
		best_distance = 999
		for tile_key in petal_bucket:
			tile_distance = dist_table[tile_key - current_tile_key]
			if tile_distance < best_distance:
				best_distance = tile_distance
				best_tile_key = tile_key
	else:
		current_time = get_time()
		best_distance = 999
		earliest_ready_time = 999999999
		no_ready_flower = True
		all_flowers_ready = True
		for tile_key in petal_bucket:
			flower_x, flower_y, ready_time = petal_bucket[tile_key]
			if ready_time <= current_time:
				tile_distance = dist_table[tile_key - current_tile_key]
				if tile_distance < best_distance:
					best_distance = tile_distance
					best_tile_key = tile_key
					no_ready_flower = False
			else:
				all_flowers_ready = False
				if no_ready_flower:
					if ready_time < earliest_ready_time:
						earliest_ready_time = ready_time
						best_tile_key = tile_key
	target_x, target_y, target_ready_time = petal_bucket.pop(best_tile_key)
	for move_dir in move_x_table[target_x - MINI_POWER_DRONE_X]:
		move(move_dir)
	for move_dir in move_y_table[target_y - MINI_POWER_DRONE_Y]:
		move(move_dir)
	MINI_POWER_DRONE_X = target_x
	MINI_POWER_DRONE_Y = target_y
	MINI_POWER_CURRENT_FLOWERS = best_tile_key
	if not can_harvest():
		use_item(ITEM_WATER)
		while not can_harvest():
			continue
	harvest()
	return all_flowers_ready

def power_mini():
	global MINI_POWER_DRONE_X
	global MINI_POWER_DRONE_Y
	global MINI_POWER_CURRENT_FLOWERS
	farm_size = get_world_size()
	petal_buckets = (None, None, None, None, None, None, None, {}, {}, {}, {}, {}, {}, {}, {}, {})
	sunflower_count = 0
	unplanted_tiles = []
	total_tiles = farm_size * farm_size
	MINI_POWER_DRONE_X = get_pos_x()
	MINI_POWER_DRONE_Y = get_pos_y()
	if farm_size == 4 and num_items(ITEM_POWER) < 1:
		next_coord_4 = (1, 2, 3, 0)
		prev_coord_4 = (3, 0, 1, 2)
		start_diagonal = (MINI_POWER_DRONE_Y - MINI_POWER_DRONE_X) % 4
		boost_flower_planted = False
		if not start_diagonal:
			first_half_dirs = (North, East, North, East, North, East, North)
			return_to_boost_dir = East
			second_half_dirs = (East, South, West, South, West, South, West, South)
		else:
			first_half_dirs = (East, North, East, North, East, North, East)
			return_to_boost_dir = North
			second_half_dirs = (North, West, South, West, South, West, South, West)
		if get_entity_type():
			harvest()
		if get_ground_type() != GROUND_SOIL:
			till()
		if num_items(ITEM_CARROT):
			if plant(ENTITY_SUNFLOWER):
				sunflower_count += 1
				boost_flower_planted = True
				if get_water() < 0.28:
					use_item(ITEM_WATER)
		moving_on_y = not start_diagonal
		col_key_offset = MINI_POWER_DRONE_X * 7
		for move_dir in first_half_dirs:
			move(move_dir)
			if moving_on_y:
				MINI_POWER_DRONE_Y = next_coord_4[MINI_POWER_DRONE_Y]
			else:
				MINI_POWER_DRONE_X = next_coord_4[MINI_POWER_DRONE_X]
				col_key_offset = MINI_POWER_DRONE_X * 7
			moving_on_y = not moving_on_y
			if get_entity_type():
				harvest()
			if num_items(ITEM_CARROT):
				if get_ground_type() != GROUND_SOIL:
					till()
				if plant(ENTITY_SUNFLOWER):
					sunflower_count += 1
					petal_buckets[measure()][col_key_offset + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, get_time() + 1.75 / (0.25 + get_water()))
			else:
				unplanted_tiles.append((MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y))
		move(return_to_boost_dir)
		if not start_diagonal:
			MINI_POWER_DRONE_X = next_coord_4[MINI_POWER_DRONE_X]
			col_key_offset = MINI_POWER_DRONE_X * 7
		else:
			MINI_POWER_DRONE_Y = next_coord_4[MINI_POWER_DRONE_Y]
		if boost_flower_planted:
			while not can_harvest():
				continue
			harvest()
			sunflower_count -= 1
			if num_items(ITEM_CARROT):
				if plant(ENTITY_SUNFLOWER):
					sunflower_count += 1
					petal_buckets[measure()][col_key_offset + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, get_time() + 1.75 / (0.25 + get_water()))
		for move_dir in second_half_dirs:
			move(move_dir)
			if move_dir == South:
				MINI_POWER_DRONE_Y = prev_coord_4[MINI_POWER_DRONE_Y]
			elif move_dir == West:
				MINI_POWER_DRONE_X = prev_coord_4[MINI_POWER_DRONE_X]
				col_key_offset = MINI_POWER_DRONE_X * 7
			elif move_dir == East:
				MINI_POWER_DRONE_X = next_coord_4[MINI_POWER_DRONE_X]
				col_key_offset = MINI_POWER_DRONE_X * 7
			else:
				MINI_POWER_DRONE_Y = next_coord_4[MINI_POWER_DRONE_Y]
			tile_crop = get_entity_type()
			if num_items(ITEM_CARROT):
				if get_ground_type() != GROUND_SOIL:
					till()
				elif tile_crop:
					harvest()
				if plant(ENTITY_SUNFLOWER):
					petal_count = measure()
					sunflower_count += 1
					water_level = get_water()
					if petal_count >= 12:
						if water_level < 0.01:
							if use_item(ITEM_WATER):
								water_level += 0.25
					petal_buckets[petal_count][col_key_offset + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, get_time() + 1.75 / (0.25 + water_level))
			else:
				unplanted_tiles.append((MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y))
	elif farm_size == 6 and num_items(ITEM_CARROT) >= 36:
		next_y_table = (1, 2, 3, 4, 5, 0)
		five_step_range = (0, 1, 2, 3, 4)
		for loop_step in (0, 1, 2):
			col_key_base = MINI_POWER_DRONE_X * 11
			for loop_step in five_step_range:
				e_pm6_p0(petal_buckets, col_key_base)
				move(North)
				MINI_POWER_DRONE_Y = next_y_table[MINI_POWER_DRONE_Y]
			e_pm6_p0(petal_buckets, col_key_base)
			move(East)
			MINI_POWER_DRONE_X = next_y_table[MINI_POWER_DRONE_X]
		col_key_base = MINI_POWER_DRONE_X * 11
		for loop_step in (0, 1, 2):
			e_pm6_p0(petal_buckets, col_key_base)
			move(North)
			MINI_POWER_DRONE_Y = next_y_table[MINI_POWER_DRONE_Y]
		for loop_step in (0, 1):
			e_pm6_p1(petal_buckets, col_key_base)
			move(North)
			MINI_POWER_DRONE_Y = next_y_table[MINI_POWER_DRONE_Y]
		e_pm6_p1(petal_buckets, col_key_base)
		move(East)
		MINI_POWER_DRONE_X = next_y_table[MINI_POWER_DRONE_X]
		for should_move_east in (1, 0):
			col_key_base = MINI_POWER_DRONE_X * 11
			for loop_step in five_step_range:
				e_pm6_p1(petal_buckets, col_key_base)
				move(North)
				MINI_POWER_DRONE_Y = next_y_table[MINI_POWER_DRONE_Y]
			e_pm6_p1(petal_buckets, col_key_base)
			if should_move_east:
				move(East)
				MINI_POWER_DRONE_X = next_y_table[MINI_POWER_DRONE_X]
		sunflower_count = 36
	else:
		late_plant_cutoff = total_tiles - 14
		next_y_table = (1, 2, 3, 4, 5, 0)
		six_tile_step_flags = (1, 1, 1, 1, 1, 0)
		for should_move_east in six_tile_step_flags:
			col_key_base = MINI_POWER_DRONE_X * 11
			for should_move_north in six_tile_step_flags:
				if num_items(ITEM_CARROT) or get_entity_type() == ENTITY_SUNFLOWER:
					if sunflower_count >= late_plant_cutoff:
						e_pm6_p1(petal_buckets, col_key_base)
					else:
						e_pm6_p0(petal_buckets, col_key_base)
					sunflower_count += 1
				else:
					if get_entity_type():
						harvest()
					unplanted_tiles.append((MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y))
				if should_move_north:
					move(North)
					MINI_POWER_DRONE_Y = next_y_table[MINI_POWER_DRONE_Y]
			if should_move_east:
				move(East)
				MINI_POWER_DRONE_X = next_y_table[MINI_POWER_DRONE_X]
	if farm_size == 4:
		dist_table = MINI_POWER_4X4_DIST_TABLE
		tile_key_stride = 7
		replants_left = 1
		move_x_table = ((), (East,), (East, East), (West,))
		move_y_table = ((), (North,), (North, North), (South,))
	else:
		dist_table = MINI_POWER_6X6_DIST_TABLE
		tile_key_stride = 11
		replants_left = 3
		move_x_table = FAST_MOVE_X_STEPS[6]
		move_y_table = FAST_MOVE_Y_STEPS[6]
	if unplanted_tiles:
		if sunflower_count < total_tiles:
			for target_x, target_y in unplanted_tiles:
				if sunflower_count >= total_tiles or not num_items(ITEM_CARROT):
					break
				for move_dir in move_x_table[target_x - MINI_POWER_DRONE_X]:
					move(move_dir)
				for move_dir in move_y_table[target_y - MINI_POWER_DRONE_Y]:
					move(move_dir)
				MINI_POWER_DRONE_X = target_x
				MINI_POWER_DRONE_Y = target_y
				if get_ground_type() != GROUND_SOIL:
					till()
				if plant(ENTITY_SUNFLOWER):
					sunflower_count += 1
					petal_buckets[measure()][target_x * tile_key_stride + target_y] = (target_x, target_y, get_time() + 1.75 / (0.25 + get_water()))
	MINI_POWER_CURRENT_FLOWERS = MINI_POWER_DRONE_X * tile_key_stride + MINI_POWER_DRONE_Y
	petal_count = 15
	while replants_left:
		if sunflower_count < MINI_POWER_MIN_FLOWERS:
			return
		top_petal_list = petal_buckets[petal_count]
		while not top_petal_list:
			petal_count -= 1
			top_petal_list = petal_buckets[petal_count]
		e_pm_step(top_petal_list, dist_table, move_x_table, move_y_table, False)
		sunflower_count -= 1
		if num_items(ITEM_CARROT):
			if plant(ENTITY_SUNFLOWER):
				replants_left -= 1
				replant_petals = measure()
				sunflower_count += 1
				if replant_petals > petal_count:
					petal_count = replant_petals
				replant_water = get_water()
				if replant_petals >= 12:
					if replant_water < 0.45:
						if use_item(ITEM_WATER):
							replant_water += 0.25
				petal_buckets[replant_petals][MINI_POWER_CURRENT_FLOWERS] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, get_time() + 1.75 / (0.25 + replant_water))
			else:
				break
		else:
			break
	if sunflower_count >= MINI_POWER_MIN_FLOWERS:
		all_flowers_ready = False
		top_petal_list = petal_buckets[petal_count]
		for loop_step in range(sunflower_count - MINI_POWER_MIN_FLOWERS + 1):
			while not top_petal_list:
				petal_count -= 1
				top_petal_list = petal_buckets[petal_count]
				all_flowers_ready = False
			all_flowers_ready = e_pm_step(top_petal_list, dist_table, move_x_table, move_y_table, all_flowers_ready)

MINI_POWER_LOW_THRESHOLD = 10
MINI_POWER_MIN_FLOWERS = 10



EARLY_4X4_HAS_SUNFLOWERS = False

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
	if num_items(ITEM_CARROT) >= 500:
		unlock(UNLOCK_SUNFLOWERS)
		EARLY_4X4_HAS_SUNFLOWERS = True
		return True
	return num_items(ITEM_WOOD) * 10 + num_items(ITEM_CARROT) * 6 >= 4351

def e_4_m_hay(has_grass_3, hay_diag_cleared):
	mixed_phase_done = False
	for diag_step in (0, 1, 2, 3):
		if can_harvest():
			harvest()
			if not has_grass_3:
				if unlock(UNLOCK_GRASS):
					has_grass_3 = True
			if has_grass_3:
				if e_4_post_g3():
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
	return (has_grass_3, mixed_phase_done, hay_diag_cleared)

def e_4_m_fb(has_grass_3, carrot_diag_all_soil, carrot_diag_all_planted):
	global EARLY_4X4_HAS_SUNFLOWERS
	mixed_phase_done = False
	all_carrots_planted = True
	for diag_step in (0, 1, 2, 3):
		if can_harvest():
			harvest()
			if not has_grass_3:
				if unlock(UNLOCK_GRASS):
					has_grass_3 = True
			if has_grass_3:
				if e_4_post_g3():
					mixed_phase_done = True
					break
			plant(ENTITY_TREE)
		move(North)
		if num_items(ITEM_HAY) >= 4 and num_items(ITEM_WOOD) >= 4:
			if can_harvest():
				harvest()
				if has_grass_3:
					if num_items(ITEM_CARROT) >= 540:
						unlock(UNLOCK_SUNFLOWERS)
						EARLY_4X4_HAS_SUNFLOWERS = True
						mixed_phase_done = True
						break
				if not carrot_diag_all_soil:
					if get_ground_type() != GROUND_SOIL:
						till()
				plant(ENTITY_CARROT)
			elif not carrot_diag_all_planted:
				tile_crop = get_entity_type()
				if tile_crop != ENTITY_CARROT:
					if tile_crop:
						harvest()
					if not carrot_diag_all_soil:
						if get_ground_type() != GROUND_SOIL:
							till()
					plant(ENTITY_CARROT)
			if get_water() < 0.3:
				use_item(ITEM_WATER)
		else:
			all_carrots_planted = False
		move(East)
	if not mixed_phase_done and all_carrots_planted:
		carrot_diag_all_soil = True
		carrot_diag_all_planted = True
	return (has_grass_3, mixed_phase_done, carrot_diag_all_soil, carrot_diag_all_planted)

def e_4_sun_unr():
	tile_crop = get_entity_type()
	if tile_crop != ENTITY_CARROT:
		if tile_crop:
			harvest()
		plant(ENTITY_CARROT)

def e_4_sun_d0_u(tree_diag_all_soil, check_hay_stock):
	tile_crop = get_entity_type()
	if tile_crop != ENTITY_CARROT:
		wood_count = num_items(ITEM_WOOD)
		if tile_crop != ENTITY_TREE or wood_count >= 4:
			if tile_crop:
				harvest()
			if wood_count < 4:
				plant(ENTITY_TREE)
				return False
			elif not check_hay_stock or num_items(ITEM_HAY) >= 4:
				if not tree_diag_all_soil:
					if get_ground_type() != GROUND_SOIL:
						till()
				plant(ENTITY_CARROT)
				return True
		return False
	return True

def _run_4x4():
	global EARLY_4X4_HAS_SUNFLOWERS
	if num_unlocked(UNLOCK_SUNFLOWERS) == 0:
		move_y_table = ((), (North,), (North, North), (South,))
		for move_dir in move_y_table[(get_pos_x() + 2 - get_pos_y()) % 4]:
			move(move_dir)
		for bush_step in (0, 1, 2, 3):
			tile_crop = get_entity_type()
			if tile_crop != ENTITY_BUSH:
				if tile_crop:
					harvest()
				plant(ENTITY_BUSH)
			if bush_step < 3:
				move(North)
				move(East)
		for move_dir in move_y_table[(get_pos_x() - get_pos_y()) % 4]:
			move(move_dir)
		has_carrots_3 = num_unlocked(UNLOCK_CARROTS) >= 3
		has_grass_3 = num_unlocked(UNLOCK_GRASS) >= 3
		tree_diag_all_ready = False
		carrot_diag_all_soil = False
		carrot_diag_all_planted = False
		hay_diag_cleared = False
		prev_lap_was_hay = True
		hay_switch_limit = 10
		four_tile_steps = (0, 1, 2, 3)
		while not has_carrots_3:
			if tree_diag_all_ready:
				if hay_diag_cleared:
					if carrot_diag_all_planted:
						break
			if num_items(ITEM_HAY) < hay_switch_limit:
				hay_switch_limit = 220
				prev_lap_was_hay = True
				for diag_step in four_tile_steps:
					if can_harvest():
						harvest()
						if not has_carrots_3:
							if unlock(UNLOCK_CARROTS):
								has_carrots_3 = True
						plant(ENTITY_TREE)
					elif not tree_diag_all_ready:
						tile_crop = get_entity_type()
						if tile_crop != ENTITY_TREE:
							if tile_crop:
								harvest()
							plant(ENTITY_TREE)
					if not has_carrots_3:
						if get_water() < 0.55:
							use_item(ITEM_WATER)
					move(East)
					if hay_diag_cleared:
						harvest()
					else:
						e_4_d3_set()
					move(North)
				tree_diag_all_ready = True
				hay_diag_cleared = True
			else:
				hay_switch_limit = 220
				prev_lap_was_hay = False
				all_carrot_diag_planted = True
				for diag_step in four_tile_steps:
					if can_harvest():
						harvest()
						if not has_carrots_3:
							if unlock(UNLOCK_CARROTS):
								has_carrots_3 = True
						plant(ENTITY_TREE)
					elif not tree_diag_all_ready:
						tile_crop = get_entity_type()
						if tile_crop != ENTITY_TREE:
							if tile_crop:
								harvest()
							plant(ENTITY_TREE)
					if not has_carrots_3:
						if get_water() < 0.55:
							use_item(ITEM_WATER)
					move(North)
					carrot_seed_cost = 2
					if has_carrots_3:
						carrot_seed_cost = 4
					if num_items(ITEM_HAY) >= carrot_seed_cost:
						if num_items(ITEM_WOOD) >= carrot_seed_cost:
							if can_harvest():
								harvest()
								if not carrot_diag_all_soil:
									if get_ground_type() != GROUND_SOIL:
										till()
								plant(ENTITY_CARROT)
							elif not carrot_diag_all_planted:
								tile_crop = get_entity_type()
								if tile_crop != ENTITY_CARROT:
									if tile_crop:
										harvest()
									if not carrot_diag_all_soil:
										if get_ground_type() != GROUND_SOIL:
											till()
									plant(ENTITY_CARROT)
							if has_carrots_3:
								if get_water() < 0.3:
									use_item(ITEM_WATER)
						else:
							all_carrot_diag_planted = False
					else:
						all_carrot_diag_planted = False
					move(East)
				tree_diag_all_ready = True
				if all_carrot_diag_planted:
					carrot_diag_all_soil = True
					carrot_diag_all_planted = True
		while not has_carrots_3:
			if num_items(ITEM_HAY) < 220:
				prev_lap_was_hay = True
				if num_items(ITEM_WOOD) < 1040:
					for diag_step in four_tile_steps:
						if can_harvest():
							harvest()
							plant(ENTITY_TREE)
						if get_water() < 0.55:
							use_item(ITEM_WATER)
						move(East)
						harvest()
						move(North)
				else:
					for diag_step in four_tile_steps:
						if can_harvest():
							harvest()
							if not has_carrots_3:
								if unlock(UNLOCK_CARROTS):
									has_carrots_3 = True
							plant(ENTITY_TREE)
						if not has_carrots_3:
							if get_water() < 0.55:
								use_item(ITEM_WATER)
						move(East)
						harvest()
						move(North)
			else:
				prev_lap_was_hay = False
				wood_count = num_items(ITEM_WOOD)
				if wood_count < 1040:
					if wood_count >= 10:
						for diag_step in four_tile_steps:
							if can_harvest():
								harvest()
								plant(ENTITY_TREE)
							if get_water() < 0.55:
								use_item(ITEM_WATER)
							move(North)
							if can_harvest():
								harvest()
								plant(ENTITY_CARROT)
							move(East)
					else:
						for diag_step in four_tile_steps:
							if can_harvest():
								harvest()
								plant(ENTITY_TREE)
							if get_water() < 0.55:
								use_item(ITEM_WATER)
							move(North)
							if num_items(ITEM_WOOD) >= 2:
								if can_harvest():
									harvest()
									plant(ENTITY_CARROT)
							move(East)
				else:
					for diag_step in four_tile_steps:
						if can_harvest():
							harvest()
							if not has_carrots_3:
								if unlock(UNLOCK_CARROTS):
									has_carrots_3 = True
							plant(ENTITY_TREE)
						if not has_carrots_3:
							if get_water() < 0.55:
								use_item(ITEM_WATER)
						move(North)
						if not has_carrots_3:
							if can_harvest():
								harvest()
								plant(ENTITY_CARROT)
						elif num_items(ITEM_WOOD) >= 4:
							if can_harvest():
								harvest()
								plant(ENTITY_CARROT)
							if get_water() < 0.3:
								use_item(ITEM_WATER)
						move(East)
		mixed_phase_done = False
		EARLY_4X4_HAS_SUNFLOWERS = False
		while not has_grass_3:
			hay_count = num_items(ITEM_HAY)
			if hay_count < 12:
				prev_lap_was_hay = True
				has_grass_3, mixed_phase_done, hay_diag_cleared = e_4_m_hay(False, hay_diag_cleared)
			else:
				prev_lap_was_hay = False
				if carrot_diag_all_planted:
					if hay_count >= 20:
						wood_count = num_items(ITEM_WOOD)
						if wood_count >= 20:
							if wood_count < 290:
								for diag_step in four_tile_steps:
									if can_harvest():
										harvest()
										plant(ENTITY_TREE)
									move(North)
									if can_harvest():
										harvest()
										plant(ENTITY_CARROT)
									if get_water() < 0.3:
										use_item(ITEM_WATER)
									move(East)
							else:
								for diag_step in four_tile_steps:
									if can_harvest():
										harvest()
										if has_grass_3:
											if e_4_post_g3():
												mixed_phase_done = True
												break
										elif unlock(UNLOCK_GRASS):
											has_grass_3 = True
											if e_4_post_g3():
												mixed_phase_done = True
												break
										plant(ENTITY_TREE)
									move(North)
									if has_grass_3:
										if num_items(ITEM_WOOD) >= 4:
											if can_harvest():
												harvest()
												if num_items(ITEM_CARROT) >= 540:
													unlock(UNLOCK_SUNFLOWERS)
													EARLY_4X4_HAS_SUNFLOWERS = True
													mixed_phase_done = True
													break
												plant(ENTITY_CARROT)
											if get_water() < 0.3:
												use_item(ITEM_WATER)
									else:
										if can_harvest():
											harvest()
											plant(ENTITY_CARROT)
										if get_water() < 0.3:
											use_item(ITEM_WATER)
									move(East)
							continue
				has_grass_3, mixed_phase_done, carrot_diag_all_soil, carrot_diag_all_planted = e_4_m_fb(False, carrot_diag_all_soil, carrot_diag_all_planted)
		while not mixed_phase_done:
			if prev_lap_was_hay:
				post_grass_hay_limit = 12
			else:
				post_grass_hay_limit = 80
			hay_count = num_items(ITEM_HAY)
			if hay_count < post_grass_hay_limit:
				prev_lap_was_hay = True
				has_grass_3, mixed_phase_done, hay_diag_cleared = e_4_m_hay(True, hay_diag_cleared)
			else:
				prev_lap_was_hay = False
				wood_count = num_items(ITEM_WOOD)
				if carrot_diag_all_planted:
					if hay_count >= 20:
						if wood_count >= 20:
							carrot_count = num_items(ITEM_CARROT)
							wood_needed_for_sunflowers = 435.2 - carrot_count * 0.6
							if carrot_count < 415:
								if wood_count < wood_needed_for_sunflowers - 250.2:
									for diag_step in four_tile_steps:
										if can_harvest():
											harvest()
											plant(ENTITY_TREE)
										move(North)
										if can_harvest():
											harvest()
											plant(ENTITY_CARROT)
										if get_water() < 0.3:
											use_item(ITEM_WATER)
										move(East)
									continue
							if carrot_count < 440:
								for diag_step in four_tile_steps:
									if can_harvest():
										harvest()
										if num_items(ITEM_WOOD) >= wood_needed_for_sunflowers:
											mixed_phase_done = True
											break
										plant(ENTITY_TREE)
									move(North)
									if can_harvest():
										harvest()
										wood_needed_for_sunflowers = 435.2 - num_items(ITEM_CARROT) * 0.6
										plant(ENTITY_CARROT)
									if get_water() < 0.3:
										use_item(ITEM_WATER)
									move(East)
								continue
				has_grass_3, mixed_phase_done, carrot_diag_all_soil, carrot_diag_all_planted = e_4_m_fb(True, carrot_diag_all_soil, carrot_diag_all_planted)
		if not EARLY_4X4_HAS_SUNFLOWERS:
			tree_diag_all_ready = False
			while not EARLY_4X4_HAS_SUNFLOWERS:
				if num_items(ITEM_HAY) < 32:
					all_tree_diag_carrots = True
					for diag_step in four_tile_steps:
						if can_harvest():
							harvest()
							carrot_count = num_items(ITEM_CARROT)
							wood_count = num_items(ITEM_WOOD)
							if carrot_count >= 500:
								if carrot_count >= 540 or wood_count < 4:
									unlock(UNLOCK_SUNFLOWERS)
									EARLY_4X4_HAS_SUNFLOWERS = True
									break
							if wood_count < 4:
								plant(ENTITY_TREE)
								all_tree_diag_carrots = False
							elif num_items(ITEM_HAY) >= 4:
								if not tree_diag_all_ready:
									if get_ground_type() != GROUND_SOIL:
										till()
								plant(ENTITY_CARROT)
							else:
								all_tree_diag_carrots = False
						else:
							if not e_4_sun_d0_u(tree_diag_all_ready, True):
								all_tree_diag_carrots = False
						move(East)
						if hay_diag_cleared:
							harvest()
						else:
							tile_crop = get_entity_type()
							if tile_crop == ENTITY_GRASS:
								if can_harvest():
									harvest()
							elif tile_crop:
								if can_harvest():
									harvest()
									if get_ground_type() == GROUND_SOIL:
										till()
							elif get_ground_type() == GROUND_SOIL:
								till()
						move(North)
					hay_diag_cleared = True
					if not EARLY_4X4_HAS_SUNFLOWERS and all_tree_diag_carrots:
						tree_diag_all_ready = True
				else:
					if tree_diag_all_ready:
						if carrot_diag_all_soil:
							if num_items(ITEM_WOOD) >= 36:
								for half_lap_index in (0, 1):
									if num_items(ITEM_CARROT) < 460:
										for diag_step in (0, 1):
											if can_harvest():
												harvest()
												plant(ENTITY_CARROT)
											else:
												e_4_sun_unr()
											move(North)
											if can_harvest():
												harvest()
												plant(ENTITY_CARROT)
											else:
												e_4_sun_unr()
											move(East)
									else:
										for diag_step in (0, 1):
											if can_harvest():
												harvest()
												if num_items(ITEM_CARROT) >= 540:
													unlock(UNLOCK_SUNFLOWERS)
													EARLY_4X4_HAS_SUNFLOWERS = True
													break
												plant(ENTITY_CARROT)
											else:
												e_4_sun_unr()
											move(North)
											if can_harvest():
												harvest()
												if num_items(ITEM_CARROT) >= 540:
													unlock(UNLOCK_SUNFLOWERS)
													EARLY_4X4_HAS_SUNFLOWERS = True
													break
												plant(ENTITY_CARROT)
											else:
												e_4_sun_unr()
											move(East)
										if EARLY_4X4_HAS_SUNFLOWERS:
											break
								continue
					all_tree_diag_carrots = True
					all_carrot_diag_planted = True
					for diag_step in four_tile_steps:
						if can_harvest():
							harvest()
							carrot_count = num_items(ITEM_CARROT)
							wood_count = num_items(ITEM_WOOD)
							if carrot_count >= 500:
								if carrot_count >= 540 or wood_count < 4:
									unlock(UNLOCK_SUNFLOWERS)
									EARLY_4X4_HAS_SUNFLOWERS = True
									break
							if wood_count < 4:
								plant(ENTITY_TREE)
								all_tree_diag_carrots = False
							else:
								if not tree_diag_all_ready:
									if get_ground_type() != GROUND_SOIL:
										till()
								plant(ENTITY_CARROT)
						else:
							if not e_4_sun_d0_u(tree_diag_all_ready, False):
								all_tree_diag_carrots = False
						move(North)
						if can_harvest():
							harvest()
							carrot_count = num_items(ITEM_CARROT)
							wood_count = num_items(ITEM_WOOD)
							if carrot_count >= 500:
								if carrot_count >= 540 or wood_count < 4:
									unlock(UNLOCK_SUNFLOWERS)
									EARLY_4X4_HAS_SUNFLOWERS = True
									break
							if wood_count >= 4:
								if not carrot_diag_all_soil:
									if get_ground_type() != GROUND_SOIL:
										till()
								plant(ENTITY_CARROT)
							else:
								all_carrot_diag_planted = False
						else:
							tile_crop = get_entity_type()
							if tile_crop != ENTITY_CARROT:
								if num_items(ITEM_WOOD) >= 4:
									if tile_crop:
										harvest()
									if not carrot_diag_all_soil:
										if get_ground_type() != GROUND_SOIL:
											till()
									plant(ENTITY_CARROT)
								else:
									all_carrot_diag_planted = False
						move(East)
					if not EARLY_4X4_HAS_SUNFLOWERS:
						if all_tree_diag_carrots:
							tree_diag_all_ready = True
						if all_carrot_diag_planted:
							carrot_diag_all_soil = True
	if num_unlocked(UNLOCK_SUNFLOWERS) > 0:
		if num_unlocked(UNLOCK_EXPAND) < 4:
			if num_items(ITEM_POWER) < MINI_POWER_LOW_THRESHOLD:
				power_mini()
if num_unlocked(UNLOCK_EXPAND) == 3:
	if not num_unlocked(UNLOCK_SUNFLOWERS) or num_items(ITEM_POWER) < MINI_POWER_LOW_THRESHOLD:
		_run_4x4()
UNLOCK_LEVEL_MULTIPLIERS = (1, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024)
STEPS_EAST_1 = (East,)
STEPS_EAST_2 = (East, East)
STEPS_EAST_3 = (East, East, East)
STEPS_EAST_4 = (East, East, East, East)
STEPS_EAST_5 = (East, East, East, East, East)
STEPS_EAST_6 = (East, East, East, East, East, East)
STEPS_EAST_7 = (East, East, East, East, East, East, East)
STEPS_EAST_8 = (East, East, East, East, East, East, East, East)
STEPS_WEST_1 = (West,)
STEPS_WEST_2 = (West, West)
STEPS_WEST_3 = (West, West, West)
STEPS_WEST_4 = (West, West, West, West)
STEPS_WEST_5 = (West, West, West, West, West)
STEPS_WEST_6 = (West, West, West, West, West, West)
STEPS_WEST_7 = (West, West, West, West, West, West, West)
STEPS_NORTH_1 = (North,)
STEPS_NORTH_2 = (North, North)
STEPS_NORTH_3 = (North, North, North)
STEPS_NORTH_4 = (North, North, North, North)
STEPS_NORTH_5 = (North, North, North, North, North)
STEPS_NORTH_6 = (North, North, North, North, North, North)
STEPS_NORTH_7 = (North, North, North, North, North, North, North)
STEPS_NORTH_8 = (North, North, North, North, North, North, North, North)
STEPS_SOUTH_1 = (South,)
STEPS_SOUTH_2 = (South, South)
STEPS_SOUTH_3 = (South, South, South)
STEPS_SOUTH_4 = (South, South, South, South)
STEPS_SOUTH_5 = (South, South, South, South, South)
STEPS_SOUTH_6 = (South, South, South, South, South, South)
STEPS_SOUTH_7 = (South, South, South, South, South, South, South)
FAST_MOVE_X_STEPS = {1: ((),), 3: ((), STEPS_EAST_1, STEPS_WEST_1), 4: ((), STEPS_EAST_1, STEPS_EAST_2, STEPS_WEST_1), 6: ((), STEPS_EAST_1, STEPS_EAST_2, STEPS_EAST_3, STEPS_WEST_2, STEPS_WEST_1), 8: ((), STEPS_EAST_1, STEPS_EAST_2, STEPS_EAST_3, STEPS_EAST_4, STEPS_WEST_3, STEPS_WEST_2, STEPS_WEST_1), 12: ((), STEPS_EAST_1, STEPS_EAST_2, STEPS_EAST_3, STEPS_EAST_4, STEPS_EAST_5, STEPS_EAST_6, STEPS_WEST_5, STEPS_WEST_4, STEPS_WEST_3, STEPS_WEST_2, STEPS_WEST_1), 16: ((), STEPS_EAST_1, STEPS_EAST_2, STEPS_EAST_3, STEPS_EAST_4, STEPS_EAST_5, STEPS_EAST_6, STEPS_EAST_7, STEPS_EAST_8, STEPS_WEST_7, STEPS_WEST_6, STEPS_WEST_5, STEPS_WEST_4, STEPS_WEST_3, STEPS_WEST_2, STEPS_WEST_1)}
FAST_MOVE_Y_STEPS = {1: ((),), 3: ((), STEPS_NORTH_1, STEPS_SOUTH_1), 4: ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_SOUTH_1), 6: ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1), 8: ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_NORTH_4, STEPS_SOUTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1), 12: ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_NORTH_4, STEPS_NORTH_5, STEPS_NORTH_6, STEPS_SOUTH_5, STEPS_SOUTH_4, STEPS_SOUTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1), 16: ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_NORTH_4, STEPS_NORTH_5, STEPS_NORTH_6, STEPS_NORTH_7, STEPS_NORTH_8, STEPS_SOUTH_7, STEPS_SOUTH_6, STEPS_SOUTH_5, STEPS_SOUTH_4, STEPS_SOUTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1)}

def e_pm6_p0(petal_buckets, col_key_base):
	tile_crop = get_entity_type()
	if tile_crop == ENTITY_SUNFLOWER:
		petal_buckets[measure()][col_key_base + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, 0)
		return
	if tile_crop:
		harvest()
	if get_ground_type() != GROUND_SOIL:
		till()
	plant(ENTITY_SUNFLOWER)
	petal_buckets[measure()][col_key_base + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, get_time() + 1.75 / (0.25 + get_water()))

def e_pm6_p1(petal_buckets, col_key_base):
	tile_crop = get_entity_type()
	if tile_crop == ENTITY_SUNFLOWER:
		petal_buckets[measure()][col_key_base + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, 0)
		return
	if tile_crop:
		harvest()
	if get_ground_type() != GROUND_SOIL:
		till()
	plant(ENTITY_SUNFLOWER)
	petal_count = measure()
	water_level = get_water()
	if petal_count >= 12:
		if water_level < 0.01:
			if use_item(ITEM_WATER):
				water_level += 0.25
	petal_buckets[petal_count][col_key_base + MINI_POWER_DRONE_Y] = (MINI_POWER_DRONE_X, MINI_POWER_DRONE_Y, get_time() + 1.75 / (0.25 + water_level))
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


# ---- mixed farm (hay, wood, carrots) -----------------------------------------------------------

CURRENT_ITEM_GOALS = ({}, {})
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
# polyculture farm: a crop (not a companion cell) planted on soil below WM_LO gets one water
MIXED_CROP_MIN_WATER = 0.25
# companion checks per planting (a failed check rerolls the plant), fewer while drones own few columns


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

def mixed_blk(drone_index, total_drones, farm_size, farm_width, loop_until_done, target_items):
	block_index, start_x, end_x, start_y, end_y = _blk_box(drone_index, total_drones, farm_size, farm_width)
	assigned_tiles = []
	if (end_y - start_y) % 2 == 0 and end_x - start_x >= 2:
		for tile_y in range(start_y, end_y):
			if (start_x + tile_y) % 2 == 0:
				assigned_tiles.append((start_x, tile_y))
		for row_y in range(end_y - 1, start_y - 1, -1):
			if (end_y - 1 - row_y) % 2 == 0:
				row_x_order = range(start_x + 1, end_x)
			else:
				row_x_order = range(end_x - 1, start_x, -1)
			for tile_x in row_x_order:
				if (tile_x + row_y) % 2 == 0:
					assigned_tiles.append((tile_x, row_y))
	else:
		for tile_x in range(start_x, end_x):
			if (tile_x - start_x) % 2 == 0:
				col_y_order = range(start_y, end_y)
			else:
				col_y_order = range(end_y - 1, start_y - 1, -1)
			for tile_y in col_y_order:
				if (tile_x + tile_y) % 2 == 0:
					assigned_tiles.append((tile_x, tile_y))
	if total_drones == 4 and farm_size == 8 and len(assigned_tiles) > 3:
		assigned_tiles = assigned_tiles[:3]
	carrot_goal = target_items[ITEM_CARROT]
	carrot_drop_floor = -1
	while num_items(ITEM_CARROT) < carrot_goal and num_items(ITEM_POWER) >= MIN_POWER_BEFORE_REFILL:
		if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST * 20 or num_items(ITEM_HAY) < CARROT_SEED_HAY_COST * 20:
			if num_items(ITEM_CARROT) < carrot_drop_floor:
				return (0, True)
			needs_hay = num_items(ITEM_HAY) < CARROT_SEED_HAY_COST * 20
			crop_x, crop_y = assigned_tiles[0]
			go_n(crop_x, crop_y, farm_size)
			current_entity = get_entity_type()
			if current_entity:
				harvest()
			if needs_hay:
				if get_ground_type() == GROUND_SOIL:
					plant(ENTITY_GRASS)
				refill_companion = None
				for can_reroll in (1, 1, 1, 1, 0):
					refill_companion = get_companion()
					if not refill_companion or ((refill_companion[1][0] + refill_companion[1][1]) % 2 == 1 and refill_companion[0] != ENTITY_TREE):
						break
					if can_reroll:
						plant(ENTITY_GRASS)
			else:
				plant(ENTITY_TREE)
				if num_items(ITEM_WATER) and get_water() < 0.25:
					use_item(ITEM_WATER)
				refill_companion = None
				for can_reroll in (1, 1, 1, 1, 0):
					refill_companion = get_companion()
					if not refill_companion or (refill_companion[1][0] + refill_companion[1][1]) % 2 == 1:
						break
					if can_reroll:
						harvest()
						plant(ENTITY_TREE)
			if refill_companion:
				pk_mb_comp(refill_companion, farm_size)
				go_n(crop_x, crop_y, farm_size)
			while not can_harvest():
				if not get_entity_type() or num_items(ITEM_CARROT) >= carrot_goal or num_items(ITEM_CARROT) < carrot_drop_floor:
					break
			if can_harvest():
				harvest()
			continue
		harvest_queue = []
		for crop_x, crop_y in assigned_tiles:
			current_carrots = num_items(ITEM_CARROT)
			if current_carrots >= carrot_goal or current_carrots < carrot_drop_floor:
				return (0, True)
			if STOP_MIXED_ON_CARROT_GOAL and current_carrots - 48 > carrot_drop_floor:
				carrot_drop_floor = current_carrots - 48
			go_n(crop_x, crop_y, farm_size)
			current_entity = get_entity_type()
			if current_entity == ENTITY_CARROT:
				harvest_queue.append((0.0, crop_x, crop_y, get_companion()))
				continue
			elif current_entity and current_entity != ENTITY_GRASS:
				harvest()
			if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST or num_items(ITEM_HAY) < CARROT_SEED_HAY_COST:
				break
			if get_ground_type() != GROUND_SOIL:
				till()
			if plant(ENTITY_CARROT):
				tile_water = get_water()
				if (tile_water < 0.25 and num_items(ITEM_WATER) >= 1) or (tile_water < 0.65 and num_items(ITEM_WATER) >= 45):
					use_item(ITEM_WATER)
					tile_water += 0.25
					if tile_water > 1.0:
						tile_water = 1.0
				companion_info = None
				for can_reroll in (1, 1, 1, 1, 0):
					companion_info = get_companion()
					if not companion_info or (companion_info[1][0] + companion_info[1][1]) % 2 == 1:
						break
					if can_reroll:
						if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST or num_items(ITEM_HAY) < CARROT_SEED_HAY_COST:
							break
						harvest()
						if not plant(ENTITY_CARROT):
							companion_info = False
							break
				if companion_info != False:
					harvest_queue.append((get_time() + 6.0 / (1.0 + 4.0 * tile_water), crop_x, crop_y, companion_info))
			else:
				break
		for sort_index in range(1, len(harvest_queue)):
			sort_entry = harvest_queue[sort_index]
			compare_index = sort_index - 1
			while compare_index >= 0 and harvest_queue[compare_index][0] > sort_entry[0]:
				harvest_queue[compare_index + 1] = harvest_queue[compare_index]
				compare_index -= 1
			harvest_queue[compare_index + 1] = sort_entry
		for ready_time, crop_x, crop_y, companion_info in harvest_queue:
			current_carrots = num_items(ITEM_CARROT)
			if current_carrots >= carrot_goal or current_carrots < carrot_drop_floor:
				return (0, True)
			if STOP_MIXED_ON_CARROT_GOAL and current_carrots - 48 > carrot_drop_floor:
				carrot_drop_floor = current_carrots - 48
			if companion_info:
				pk_mb_comp(companion_info, farm_size)
			go_n(crop_x, crop_y, farm_size)
			if get_entity_type() == ENTITY_CARROT:
				while not can_harvest():
					if num_items(ITEM_CARROT) >= carrot_goal or num_items(ITEM_CARROT) < carrot_drop_floor:
						return (0, True)
				harvest()
				if STOP_MIXED_ON_CARROT_GOAL and farm_size == 12 and num_items(ITEM_CARROT) >= 16:
					plant(ENTITY_PUMPKIN)
				if num_items(ITEM_CARROT) >= carrot_goal:
					return (0, True)
	return (0, True)

CROP_HARVEST_YIELDS = {}

ACTIVE_UNLOCK_PLAN = None



MIXED_ALL_CARROT_TILES_TILLED = False

MIXED_TILLED_CARROT_COUNT = 0

MIXED_CARROT_TILE_TILLED_FLAGS = None

def e_mj_c(move_dir):
	if can_harvest():
		harvest()
		plant(ENTITY_CARROT)
	else:
		tile_crop = get_entity_type()
		if tile_crop != ENTITY_CARROT:
			if not tile_crop or tile_crop == ENTITY_GRASS:
				if tile_crop:
					harvest()
				plant(ENTITY_CARROT)
	move(move_dir)

def e_mj_till(carrot_slot_index):
	global MIXED_ALL_CARROT_TILES_TILLED
	global MIXED_TILLED_CARROT_COUNT
	if not MIXED_CARROT_TILE_TILLED_FLAGS[carrot_slot_index]:
		if get_ground_type() != GROUND_SOIL:
			till()
		MIXED_CARROT_TILE_TILLED_FLAGS[carrot_slot_index] = True
		MIXED_TILLED_CARROT_COUNT += 1
		if MIXED_TILLED_CARROT_COUNT >= 12:
			MIXED_ALL_CARROT_TILES_TILLED = True

def e_mj_c_pl(carrot_slot_index, has_carrot_seeds):
	if MIXED_ALL_CARROT_TILES_TILLED:
		if has_carrot_seeds:
			plant(ENTITY_CARROT)
		elif num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
			if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
				plant(ENTITY_CARROT)
	elif has_carrot_seeds:
		e_mj_till(carrot_slot_index)
		plant(ENTITY_CARROT)
	elif num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
		if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
			e_mj_till(carrot_slot_index)
			plant(ENTITY_CARROT)

def e_mj_c_unr(carrot_slot_index, has_carrot_seeds):
	tile_crop = get_entity_type()
	if tile_crop != ENTITY_CARROT:
		if not tile_crop or tile_crop == ENTITY_GRASS:
			can_plant_carrot = has_carrot_seeds
			if not can_plant_carrot:
				if num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
					if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
						can_plant_carrot = True
			if can_plant_carrot:
				if tile_crop:
					harvest()
				if not MIXED_ALL_CARROT_TILES_TILLED:
					e_mj_till(carrot_slot_index)
				plant(ENTITY_CARROT)

def e_mj_t(move_dir):
	if can_harvest():
		harvest()
		plant(ENTITY_TREE)
		if get_water() < TREE_MIN_WATER_LEVEL:
			use_item(ITEM_WATER)
	else:
		tile_crop = get_entity_type()
		if tile_crop != ENTITY_TREE:
			if not tile_crop or tile_crop == ENTITY_GRASS:
				if tile_crop:
					harvest()
				if plant(ENTITY_TREE):
					if get_water() < TREE_MIN_WATER_LEVEL:
						use_item(ITEM_WATER)
	move(move_dir)

def e_mj_t_f1():
	if can_harvest():
		harvest()
		if unlock(Unlocks.Fertilizer):
			return True
		plant(ENTITY_TREE)
		if get_water() < TREE_MIN_WATER_LEVEL:
			use_item(ITEM_WATER)
	else:
		tile_crop = get_entity_type()
		if tile_crop != ENTITY_TREE:
			if not tile_crop or tile_crop == ENTITY_GRASS:
				if tile_crop:
					harvest()
				if plant(ENTITY_TREE):
					if get_water() < TREE_MIN_WATER_LEVEL:
						use_item(ITEM_WATER)
	return False

def e_mj_g(move_dir):
	if can_harvest():
		harvest()
	move(move_dir)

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

def mixed_job(drone_index, total_drones, item_needs, run_flags):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	global CURRENT_ITEM_GOALS
	global COMPANION_REQUESTS
	CURRENT_ITEM_GOALS = item_needs
	COMPANION_REQUESTS = num_unlocked(UNLOCK_POLYCULTURE) > 0
	farm_size = get_world_size()
	farm_width = farm_size
	PENDING_WOOD_RESERVE = 0
	PENDING_CARROT_RESERVE = 0
	loop_until_done = len(CURRENT_ITEM_GOALS) > 2
	target_items = CURRENT_ITEM_GOALS[0]
	if loop_until_done:
		target_items = CURRENT_ITEM_GOALS[2]
	need_vars()
	if COMPANION_REQUESTS:
		if total_drones >= 16:
			return mixed_blk(drone_index, total_drones, farm_size, farm_width, loop_until_done, target_items)
		if total_drones == 4:
			if farm_size == 8:
				if loop_until_done:
					if len(target_items) == 1:
						if ITEM_CARROT in target_items:
							return mixed_blk(drone_index, total_drones, farm_size, farm_width, loop_until_done, target_items)
	if COMPANION_REQUESTS or total_drones > 1:
		assigned_cols = my_cols(drone_index, total_drones)
		col_count = len(assigned_cols)
		if total_drones < 2:
			loop_until_done = False
		set_yld()
		start_segment = 0
		if loop_until_done:
			if len(run_flags) > 2:
				saved_segments = run_flags[2]
				if saved_segments:
					if len(saved_segments) == total_drones:
						if saved_segments[drone_index][1] == COMPANION_REQUESTS:
							start_segment = saved_segments[drone_index][0]
		plan_index = -1
		if loop_until_done:
			if len(run_flags) > 3:
				plan_index = run_flags[3]
		return mixed_ham(assigned_cols, col_count, farm_size, start_segment, loop_until_done, target_items, COMPANION_REQUESTS, plan_index, drone_index, total_drones)
	if farm_size == 6:
		if farm_width == 6:
			if GOAL_CARROT_NOW == 500:
				global MIXED_ALL_CARROT_TILES_TILLED
				global MIXED_TILLED_CARROT_COUNT
				global MIXED_CARROT_TILE_TILLED_FLAGS
				move(East)
				go_n(0, 0, 6)
				speed_route = ((0, 1, North, ENTITY_TREE, 0, 1), (1, 0, North, ENTITY_BUSH, 0, 2), (0, 1, North, ENTITY_TREE, 0, 3), (1, 0, East, ENTITY_BUSH, 1, 4), (0, 1, South, ENTITY_TREE, 0, 5), (1, 0, South, ENTITY_BUSH, 2, 6), (1, 0, South, ENTITY_TREE, 3, 7), (1, 0, East, ENTITY_BUSH, 4, 8), (1, 0, North, ENTITY_TREE, 5, 9), (1, 0, North, ENTITY_BUSH, 6, 10), (0, 1, North, ENTITY_TREE, 0, 11), (1, 0, East, ENTITY_BUSH, 7, 12), (1, 0, South, ENTITY_TREE, 8, 13), (1, 0, South, ENTITY_BUSH, 9, 14), (0, 1, South, ENTITY_TREE, 0, 15), (1, 0, East, ENTITY_BUSH, 10, 16), (0, 0, North, ENTITY_TREE, 0, 17), (0, 0, North, ENTITY_BUSH, 0, 18), (0, 0, North, ENTITY_TREE, 0, 19), (1, 0, East, ENTITY_BUSH, 11, 20), (0, 1, South, ENTITY_TREE, 0, 21), (0, 0, South, ENTITY_BUSH, 0, 22), (0, 0, South, ENTITY_TREE, 0, 23), (0, 0, East, ENTITY_BUSH, 0, 24))
				MIXED_CARROT_TILE_TILLED_FLAGS = [False, False, False, False, False, False, False, False, False, False, False, False]
				MIXED_TILLED_CARROT_COUNT = 0
				MIXED_ALL_CARROT_TILES_TILLED = False
				speed_upgrade_bought = False
				fertilizer_bought = False
				remaining_route = speed_route
				hay_for_12_carrots = CARROT_SEED_HAY_COST * 12
				wood_for_12_carrots = CARROT_SEED_WOOD_COST * 12
				second_half_route = speed_route[12:]
				while not speed_upgrade_bought:
					can_afford_12_carrots = False
					if num_items(ITEM_HAY) >= hay_for_12_carrots:
						if num_items(ITEM_WOOD) >= wood_for_12_carrots:
							can_afford_12_carrots = True
					carrot_count = num_items(ITEM_CARROT)
					active_route = speed_route
					if MIXED_ALL_CARROT_TILES_TILLED:
						if can_afford_12_carrots:
							if carrot_count < 340:
								e_mj_f0()
								if num_items(ITEM_CARROT) < 420:
									e_mj_f1()
									continue
								active_route = second_half_route
								carrot_count = 420
					if carrot_count < 260:
						for is_carrot_tile, is_tree_tile, step_direction, post_speed_crop, carrot_slot_index, next_route_index in active_route:
							if is_carrot_tile:
								if can_harvest():
									harvest()
									e_mj_c_pl(carrot_slot_index, can_afford_12_carrots)
								else:
									e_mj_c_unr(carrot_slot_index, can_afford_12_carrots)
								move(step_direction)
							elif is_tree_tile:
								e_mj_t(step_direction)
							else:
								e_mj_g(step_direction)
					else:
						fast_carrot_plant = MIXED_ALL_CARROT_TILES_TILLED and can_afford_12_carrots
						for is_carrot_tile, is_tree_tile, step_direction, post_speed_crop, carrot_slot_index, next_route_index in active_route:
							if is_carrot_tile:
								if can_harvest():
									harvest()
									if unlock(Unlocks.Speed):
										speed_upgrade_bought = True
										if unlock(Unlocks.Fertilizer):
											fertilizer_bought = True
											break
										move(step_direction)
										remaining_route = speed_route[next_route_index:]
										break
									if fast_carrot_plant:
										plant(ENTITY_CARROT)
									else:
										e_mj_c_pl(carrot_slot_index, can_afford_12_carrots)
								else:
									e_mj_c_unr(carrot_slot_index, can_afford_12_carrots)
								move(step_direction)
							elif is_tree_tile:
								e_mj_t(step_direction)
							else:
								e_mj_g(step_direction)
				while not fertilizer_bought:
					for is_carrot_tile, is_tree_tile, step_direction, post_speed_crop, carrot_slot_index, next_route_index in remaining_route:
						if is_carrot_tile:
							if can_harvest():
								harvest()
								plant(post_speed_crop)
						elif is_tree_tile:
							if e_mj_t_f1():
								fertilizer_bought = True
								break
						else:
							if can_harvest():
								harvest()
						move(step_direction)
					remaining_route = speed_route
				go_n(1, 1, 6)
				for setup_crop, setup_moves in ((ENTITY_TREE, (East, South)), (ENTITY_TREE, STEPS_EAST_2), (ENTITY_TREE, (East, North)), (ENTITY_TREE, STEPS_NORTH_1), (ENTITY_BUSH, STEPS_WEST_1), (ENTITY_TREE, STEPS_NORTH_2), (ENTITY_TREE, (East, North)), (ENTITY_TREE, STEPS_WEST_2), (ENTITY_TREE, STEPS_WEST_1), (ENTITY_BUSH, STEPS_WEST_1), (ENTITY_TREE, (West, South)), (ENTITY_TREE, STEPS_EAST_1), (ENTITY_BUSH, STEPS_EAST_1), (ENTITY_TREE, STEPS_EAST_1), (ENTITY_BUSH, STEPS_SOUTH_1), (ENTITY_TREE, STEPS_WEST_1)):
					current_entity = get_entity_type()
					if current_entity != setup_crop:
						if current_entity:
							harvest()
						plant(setup_crop)
					for setup_move_dir in setup_moves:
						move(setup_move_dir)
				hay_loop_dirs = (West, South, East, North)
				for hay_loop_dir in hay_loop_dirs:
					current_entity = get_entity_type()
					if current_entity:
						if current_entity != ENTITY_GRASS:
							harvest()
					if get_ground_type() == GROUND_SOIL:
						till()
					move(hay_loop_dir)
				while True:
					hay_needed = 1200 - num_items(ITEM_HAY)
					if hay_needed <= 0:
						break
					full_hay_laps = (hay_needed - 1) // 80
					if full_hay_laps:
						for hay_lap_index in range(full_hay_laps):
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
						for hay_loop_dir in hay_loop_dirs:
							if can_harvest():
								harvest()
								if num_items(ITEM_HAY) >= 1200:
									break
							move(hay_loop_dir)
				buy(UNLOCK_TREES)
				if (get_pos_x() + get_pos_y()) % 2 == 0:
					if get_entity_type() != ENTITY_TREE:
						move(North)
				return 0
	is_tiny_farm = farm_width * farm_size <= 3
	tree_level_mult = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Trees)]
	carrot_level_mult = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(Unlocks.Carrots)]
	global TREE_COMPANION_YIELD
	global BUSH_COMPANION_YIELD
	global CARROT_COMPANION_YIELD
	TREE_COMPANION_YIELD = 10 * tree_level_mult
	BUSH_COMPANION_YIELD = 2 * tree_level_mult
	CARROT_COMPANION_YIELD = 2 * carrot_level_mult
	can_plant = num_unlocked(Unlocks.Plant) > 0
	goal_items = []
	goal_amounts = []
	for item_type in target_items:
		goal_items.append(item_type)
		goal_amounts.append(target_items[item_type])
	goal_count = len(goal_items)
	first_goal_item = goal_items[0]
	first_goal_amount = goal_amounts[0]
	second_goal_item = None
	second_goal_amount = 0
	if goal_count == 2:
		second_goal_item = goal_items[1]
		second_goal_amount = goal_amounts[1]
	pos_x = get_pos_x()
	pos_y = get_pos_y()
	if not is_tiny_farm:
		move(East)
		pos_x = (pos_x + 1) % farm_width
	if (farm_size == 4 or farm_size == 6):
		if farm_width == farm_size:
			starts_on_even_tile = (pos_x + pos_y) % 2 == 0
			single_drone_plan_index = -1
			if len(run_flags) > 3:
				single_drone_plan_index = run_flags[3]
			is_4x4_farm = farm_size == 4
			col_schedule = COL_PATTERN_6X6
			if is_4x4_farm:
				col_schedule = COL_PATTERN_4X4
			is_first_col = True
			while True:
				for drone_index, rechoose_crops in col_schedule:
					if is_first_col:
						is_first_col = False
					else:
						if num_items(first_goal_item) >= first_goal_amount:
							goal_reached = True
							if goal_count == 2:
								goal_reached = num_items(second_goal_item) >= second_goal_amount
							elif goal_count > 2:
								for goal_index in range(1, goal_count):
									if num_items(goal_items[goal_index]) < goal_amounts[goal_index]:
										goal_reached = False
							if goal_reached:
								if single_drone_plan_index < 0:
									return 0
								while single_drone_plan_index < len(ACTIVE_UNLOCK_PLAN):
									next_unlock = ACTIVE_UNLOCK_PLAN[single_drone_plan_index][0]
									if num_unlocked(next_unlock) >= ACTIVE_UNLOCK_PLAN[single_drone_plan_index][1]:
										single_drone_plan_index += 1
										continue
									if unlock(next_unlock):
										single_drone_plan_index += 1
										continue
									break
								if single_drone_plan_index >= len(ACTIVE_UNLOCK_PLAN) or get_world_size() != farm_size:
									return 0
								if num_unlocked(UNLOCK_SUNFLOWERS) > 0:
									if num_items(ITEM_POWER) < MINI_POWER_LOW_THRESHOLD:
										return 0
								missing_item = lacking(ACTIVE_UNLOCK_PLAN[single_drone_plan_index][0])
								if missing_item != ITEM_HAY:
									if missing_item != ITEM_WOOD:
										if missing_item != ITEM_CARROT:
											return 0
								CURRENT_ITEM_GOALS = set_need(ACTIVE_UNLOCK_PLAN, single_drone_plan_index)
								target_items = CURRENT_ITEM_GOALS[2]
								need_vars()
								tree_level_mult = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_TREES)]
								carrot_level_mult = UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_CARROTS)]
								TREE_COMPANION_YIELD = 10 * tree_level_mult
								BUSH_COMPANION_YIELD = 2 * tree_level_mult
								CARROT_COMPANION_YIELD = 2 * carrot_level_mult
								goal_items = []
								goal_amounts = []
								for item_type in target_items:
									goal_items.append(item_type)
									goal_amounts.append(target_items[item_type])
								goal_count = len(goal_items)
								first_goal_item = goal_items[0]
								first_goal_amount = goal_amounts[0]
								if goal_count == 2:
									second_goal_item = goal_items[1]
									second_goal_amount = goal_amounts[1]
								PENDING_WOOD_RESERVE = 0
								PENDING_CARROT_RESERVE = 0
								rechoose_crops = True
						move(East)
						if drone_index == 0:
							PENDING_WOOD_RESERVE = 0
							PENDING_CARROT_RESERVE = 0
					if rechoose_crops:
						even_crop, odd_crop = choose3()
						if even_crop == odd_crop:
							if can_plant:
								if even_crop == ENTITY_GRASS:
									if HAS_TREES_UNLOCK:
										even_crop = ENTITY_TREE
									else:
										odd_crop = ENTITY_BUSH
								else:
									odd_crop = ENTITY_GRASS
						if starts_on_even_tile:
							col_handlers = (CROP_TILE_HANDLER[even_crop], CROP_TILE_HANDLER[odd_crop])
						else:
							col_handlers = (CROP_TILE_HANDLER[odd_crop], CROP_TILE_HANDLER[even_crop])
					col_ab(col_handlers[0], col_handlers[1], farm_size)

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

def mh_init_8(drone_index):
	global NONE_17_TILE_TEMPLATE
	global ZERO_17_TILE_TEMPLATE
	global FALSE_17_TILE_TEMPLATE
	global ROW_PARITY_8X8_EVEN
	global ROW_PARITY_8X8_ODD
	if not ROW_PARITY_8X8_EVEN:
		even_pair_template = ((0, 0), (0, 1))
		odd_pair_template = ((0, 1), (0, 0))
		ROW_PARITY_8X8_EVEN = even_pair_template + even_pair_template + even_pair_template + even_pair_template
		ROW_PARITY_8X8_ODD = odd_pair_template + odd_pair_template + odd_pair_template + odd_pair_template
		four_nones = (None, None, None, None)
		NONE_17_TILE_TEMPLATE = (True,) + four_nones + four_nones + four_nones + four_nones
		four_zeros = (0, 0, 0, 0)
		ZERO_17_TILE_TEMPLATE = (0,) + four_zeros + four_zeros + four_zeros + four_zeros
		four_falses = (False, False, False, False)
		FALSE_17_TILE_TEMPLATE = (False,) + four_falses + four_falses + four_falses + four_falses
	block_start_x = (drone_index % 2) * 4
	block_start_y = (drone_index // 2) * 4
	tile_to_local_index = [ROW_PARITY_8X8_EVEN, ROW_PARITY_8X8_ODD, ROW_PARITY_8X8_EVEN, ROW_PARITY_8X8_ODD, ROW_PARITY_8X8_EVEN, ROW_PARITY_8X8_ODD, ROW_PARITY_8X8_EVEN, ROW_PARITY_8X8_ODD]
	odd_tile_to_local_index = list(tile_to_local_index)
	for row_pair_offset in (0, 2):
		tile_to_local_index[block_start_y + row_pair_offset] = list(ROW_PARITY_8X8_EVEN)
		tile_to_local_index[block_start_y + row_pair_offset + 1] = list(ROW_PARITY_8X8_ODD)
		odd_tile_to_local_index[block_start_y + row_pair_offset] = list(ROW_PARITY_8X8_EVEN)
		odd_tile_to_local_index[block_start_y + row_pair_offset + 1] = list(ROW_PARITY_8X8_ODD)
	first_half_steps = []
	second_half_steps = []
	local_index = 1
	for target_segment, segment_points in (
		(first_half_steps, ((0, 0, North, 0), (0, 1, North, 1), (0, 2, North, 0), (0, 3, East, 1), (1, 3, East, 0), (2, 3, East, 1), (3, 3, South, 0), (3, 2, West, 1))),
		(second_half_steps, ((2, 2, West, 0), (1, 2, South, 1), (1, 1, East, 0), (2, 1, East, 1), (3, 1, South, 0), (3, 0, West, 1), (2, 0, West, 0), (1, 0, West, 1))),
	):
		for offset_x, offset_y, move_direction, tile_parity in segment_points:
			tile_x = block_start_x + offset_x
			tile_y = block_start_y + offset_y
			tile_entry = (local_index, tile_parity)
			tile_to_local_index[tile_y][tile_x] = tile_entry
			if tile_parity:
				odd_tile_to_local_index[tile_y][tile_x] = tile_entry
			target_segment.append((local_index, tile_x, tile_y, move_direction, tile_parity))
			local_index += 1
	MIXED_8X8_BLOCK_CACHE[drone_index] = ((first_half_steps, second_half_steps), ((block_start_x, block_start_y), (block_start_x + 2, block_start_y + 2)), tile_to_local_index, odd_tile_to_local_index, block_start_x, block_start_y)

def mh_init_12(first_col):
	global NONE_37_TILE_TEMPLATE
	global ZERO_37_TILE_TEMPLATE
	global ROW_PARITY_12X12_EVEN
	global ROW_PARITY_12X12_ODD
	if not ROW_PARITY_12X12_EVEN:
		even_pair_template = ((0, 0), (0, 1))
		odd_pair_template = ((0, 1), (0, 0))
		even_quad_template = even_pair_template + even_pair_template
		odd_quad_template = odd_pair_template + odd_pair_template
		ROW_PARITY_12X12_EVEN = even_quad_template + even_quad_template + even_quad_template
		ROW_PARITY_12X12_ODD = odd_quad_template + odd_quad_template + odd_quad_template
		four_nones = (None, None, None, None)
		sixteen_nones = four_nones + four_nones + four_nones + four_nones
		NONE_37_TILE_TEMPLATE = (True,) + sixteen_nones + sixteen_nones + four_nones
		four_zeros = (0, 0, 0, 0)
		sixteen_zeros = four_zeros + four_zeros + four_zeros + four_zeros
		ZERO_37_TILE_TEMPLATE = (0,) + sixteen_zeros + sixteen_zeros + four_zeros
	second_col = first_col + 1
	third_col = first_col + 2
	first_col_parity = first_col % 2
	other_col_parity = 1 - first_col_parity
	tile_to_local_index = [ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD, ROW_PARITY_12X12_EVEN, ROW_PARITY_12X12_ODD]
	first_col_map = list(tile_to_local_index[first_col])
	second_col_map = list(tile_to_local_index[second_col])
	third_col_map = list(tile_to_local_index[third_col])
	tile_to_local_index[first_col] = first_col_map
	tile_to_local_index[second_col] = second_col_map
	tile_to_local_index[third_col] = third_col_map
	local_index = 1
	segment_one_steps = []
	for row_y in range(11):
		tile_parity = (row_y + first_col_parity) % 2
		first_col_map[row_y] = (local_index, tile_parity)
		segment_one_steps.append((local_index, North, tile_parity))
		local_index += 1
	first_col_map[11] = (local_index, other_col_parity)
	segment_one_steps.append((local_index, East, other_col_parity))
	local_index += 1
	return_segments = ([], [])
	for return_segment_index, segment_rows in ((0, (11, 9, 7)), (1, (5, 3, 1))):
		active_return_segment = return_segments[return_segment_index]
		for top_row_y in segment_rows:
			second_col_map[top_row_y] = (local_index, first_col_parity)
			active_return_segment.append((local_index, East, first_col_parity))
			local_index += 1
			third_col_map[top_row_y] = (local_index, other_col_parity)
			active_return_segment.append((local_index, South, other_col_parity))
			local_index += 1
			lower_row_y = top_row_y - 1
			third_col_map[lower_row_y] = (local_index, first_col_parity)
			active_return_segment.append((local_index, West, first_col_parity))
			local_index += 1
			second_col_map[lower_row_y] = (local_index, other_col_parity)
			active_return_segment.append((local_index, South, other_col_parity))
			local_index += 1
	return_segments[1][11] = (36, West, other_col_parity)
	MIXED_12X12_STRIP_CACHE[first_col] = ((segment_one_steps, return_segments[0], return_segments[1]), ((first_col, 0), (second_col, 11), (second_col, 5)), tile_to_local_index)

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

def mh_pt(tree_yield):
	global PENDING_WOOD_RESERVE
	if plant(ENTITY_TREE):
		PENDING_WOOD_RESERVE += tree_yield
		mh_wat(0.3)
		return True
	return False

def mh_pc(carrot_yield, carrot_water_target):
	global PENDING_CARROT_RESERVE
	if get_ground_type() != GROUND_SOIL:
		till()
	if plant(ENTITY_CARROT):
		PENDING_CARROT_RESERVE += carrot_yield
		mh_wat(carrot_water_target)
		return True
	return False

def mh_s2_tc(segment_pairs, ready_segment_count, segment_count, check_single_goal, first_goal_item, first_goal_amount, tree_yield, carrot_yield, carrot_water_target):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	if ready_segment_count > segment_count:
		if check_single_goal:
			for tree_to_carrot_dir, carrot_to_tree_dir in segment_pairs:
				if can_harvest():
					harvest()
					plant(ENTITY_TREE)
					PENDING_WOOD_RESERVE += tree_yield
					mh_wat(0.3)
				move(tree_to_carrot_dir)
				if can_harvest():
					harvest()
					if num_items(first_goal_item) >= first_goal_amount:
						return 0
					if plant(ENTITY_CARROT):
						PENDING_CARROT_RESERVE += carrot_yield
						mh_wat(carrot_water_target)
					else:
						ready_segment_count = 1
				move(carrot_to_tree_dir)
		else:
			for tree_to_carrot_dir, carrot_to_tree_dir in segment_pairs:
				if can_harvest():
					harvest()
					plant(ENTITY_TREE)
					PENDING_WOOD_RESERVE += tree_yield
					tile_water = get_water()
					if tile_water < 0.3:
						water_stock = num_items(ITEM_WATER)
						if water_stock:
							if water_stock >= 4:
								use_item(ITEM_WATER)
							elif tile_water < TREE_MIN_WATER_LEVEL:
								use_item(ITEM_WATER)
				move(tree_to_carrot_dir)
				if can_harvest():
					harvest()
					if plant(ENTITY_CARROT):
						PENDING_CARROT_RESERVE += carrot_yield
						tile_water = get_water()
						if tile_water < carrot_water_target:
							water_stock = num_items(ITEM_WATER)
							if water_stock:
								if water_stock >= 4:
									use_item(ITEM_WATER)
								elif tile_water < TREE_MIN_WATER_LEVEL:
									use_item(ITEM_WATER)
					else:
						ready_segment_count = 1
				move(carrot_to_tree_dir)
		return ready_segment_count
	segment_all_ready = True
	for tree_to_carrot_dir, carrot_to_tree_dir in segment_pairs:
		if can_harvest():
			harvest()
			if not mh_pt(tree_yield):
				segment_all_ready = False
		else:
			tile_crop = get_entity_type()
			if tile_crop != ENTITY_TREE:
				if not tile_crop or tile_crop == ENTITY_GRASS:
					if not mh_pt(tree_yield):
						segment_all_ready = False
				else:
					segment_all_ready = False
		move(tree_to_carrot_dir)
		if can_harvest():
			harvest()
			if check_single_goal:
				if num_items(first_goal_item) >= first_goal_amount:
					return 0
			if not mh_pc(carrot_yield, carrot_water_target):
				segment_all_ready = False
		else:
			tile_crop = get_entity_type()
			if tile_crop != ENTITY_CARROT:
				if not tile_crop or tile_crop == ENTITY_GRASS:
					if not mh_pc(carrot_yield, carrot_water_target):
						segment_all_ready = False
				else:
					segment_all_ready = False
		move(carrot_to_tree_dir)
	if segment_all_ready:
		return ready_segment_count + 1
	return 1

def mh_upd(loop_until_done, goal_count, has_plan_index, first_goal_item, prefarm_carrot_goal, farm_size, polyculture_mode, wood_cutoff_offset, is_12x12_four_drones, current_unlock, current_unlock_level, has_paired_segments):
	protect_hay_stock = COMPANION_REQUESTS and GOAL_WOOD_NOW >= 100000 and GOAL_CARROT_NOW == 0
	stop_on_single_goal = loop_until_done and goal_count == 1 and not has_plan_index
	single_goal_is_carrots = stop_on_single_goal and first_goal_item == ITEM_CARROT
	carrot_water_threshold = 0.25
	if first_goal_item == ITEM_WOOD:
		carrot_water_threshold = 0.15
	allow_8x8_pumpkin_preplant = prefarm_carrot_goal > 100 and farm_size == 8 and num_unlocked(UNLOCK_PUMPKINS) == 2
	pumpkin_preplant_carrot_min = prefarm_carrot_goal - 100
	should_read_hay = NEEDS_ANY_HAY or NEEDS_ANY_CARROTS or protect_hay_stock
	tree_water_min_stock = 10
	if num_unlocked(Unlocks.Watering) < 6:
		tree_water_min_stock = 2
	hay_lookahead_reciprocal = 0.0
	if GOAL_HAY_LOOKAHEAD:
		hay_lookahead_reciprocal = 1.0 / GOAL_HAY_LOOKAHEAD
	hay_combined_reciprocal = 0.0
	if GOAL_HAY_NOW:
		hay_combined_reciprocal = 1.0 / GOAL_HAY_NOW + hay_lookahead_reciprocal
	wood_lookahead_reciprocal = 0.0
	if GOAL_WOOD_LOOKAHEAD:
		wood_lookahead_reciprocal = 1.0 / GOAL_WOOD_LOOKAHEAD
	wood_combined_reciprocal = 0.0
	if GOAL_WOOD_NOW:
		wood_combined_reciprocal = 1.0 / GOAL_WOOD_NOW + wood_lookahead_reciprocal
	carrot_lookahead_reciprocal = 0.0
	if GOAL_CARROT_LOOKAHEAD:
		carrot_lookahead_reciprocal = 1.0 / GOAL_CARROT_LOOKAHEAD
	carrot_combined_reciprocal = 0.0
	if GOAL_CARROT_NOW:
		carrot_combined_reciprocal = 1.0 / GOAL_CARROT_NOW + carrot_lookahead_reciprocal
	hay_target_limit = GOAL_HAY_NOW
	if HAY_EARLY_STOP_LIMIT and HAY_EARLY_STOP_LIMIT < hay_target_limit:
		hay_target_limit = HAY_EARLY_STOP_LIMIT
	wood_cutoff_limit = 999999999
	if polyculture_mode and WOOD_EARLY_STOP_LIMIT:
		wood_cutoff_limit = WOOD_EARLY_STOP_LIMIT + wood_cutoff_offset
	preplant_12x12_prefarm = is_12x12_four_drones and prefarm_carrot_goal >= 1000
	preplant_12x12_pumpkin_5 = is_12x12_four_drones and current_unlock == UNLOCK_PUMPKINS and current_unlock_level == 5
	allow_12x12_pumpkin_preplant = preplant_12x12_prefarm or preplant_12x12_pumpkin_5
	companion_skip_carrot_min = prefarm_carrot_goal - 1500
	needs_carrots_now = GOAL_CARROT_NOW > 0
	fast_tree_carrot_mode = has_paired_segments and (not single_goal_is_carrots) and (not GOAL_HAY_NOW) and (not GOAL_CARROT_NOW) and GOAL_WOOD_NOW > 0 and GOAL_CARROT_LOOKAHEAD > 0 and (GOAL_WOOD_LOOKAHEAD == 0 or GOAL_WOOD_LOOKAHEAD >= GOAL_WOOD_NOW)
	min_hay_for_tree_carrot = CARROT_SEED_HAY_COST
	if GOAL_HAY_LOOKAHEAD > min_hay_for_tree_carrot:
		min_hay_for_tree_carrot = GOAL_HAY_LOOKAHEAD
	return (protect_hay_stock, stop_on_single_goal, single_goal_is_carrots, carrot_water_threshold, allow_8x8_pumpkin_preplant, pumpkin_preplant_carrot_min, should_read_hay, tree_water_min_stock, hay_lookahead_reciprocal, hay_combined_reciprocal, wood_lookahead_reciprocal, wood_combined_reciprocal, carrot_lookahead_reciprocal, carrot_combined_reciprocal, hay_target_limit, wood_cutoff_limit, preplant_12x12_prefarm, allow_12x12_pumpkin_preplant, companion_skip_carrot_min, needs_carrots_now, fast_tree_carrot_mode, min_hay_for_tree_carrot)

def mixed_ham(assigned_cols, segment_count, farm_size, segment_index, loop_until_done, target_items, polyculture_mode, plan_index, drone_index=0, total_drones=1):
	global PENDING_WOOD_RESERVE
	global PENDING_CARROT_RESERVE
	use_4x4_block = polyculture_mode and total_drones == 4 and farm_size == 8
	paired_route_segments = None
	flat_paired_segments = None
	if use_4x4_block:
		if drone_index not in MIXED_8X8_BLOCK_CACHE:
			mh_init_8(drone_index)
		route_segments, segment_starts, tile_to_local_index, odd_tile_to_local_index, block_start_x, block_start_y = MIXED_8X8_BLOCK_CACHE[drone_index]
		segment_count = 2
		if segment_index >= 2:
			segment_index = 0
	elif not polyculture_mode and segment_count == 3 and farm_size == 6:
		start_col_or_need = assigned_cols[0]
		if not start_col_or_need % 2:
			paired_route_segments = (
				((North, North), (North, North), (North, East)),
				((East, South), (West, South), (East, South)),
				((West, South), (East, South), (West, West)),
			)
			segment_starts = ((start_col_or_need, 0), (start_col_or_need + 1, 5), (start_col_or_need + 2, 2))
		else:
			paired_route_segments = (
				((North, North), (North, North), (East, East)),
				((South, West), (South, East), (South, West)),
				((South, East), (South, West), (West, North)),
			)
			segment_starts = ((start_col_or_need, 1), (start_col_or_need + 2, 5), (start_col_or_need + 1, 2))
	elif not polyculture_mode and segment_count == 2 and farm_size == 8:
		start_col_or_need = assigned_cols[0]
		paired_route_segments = (
			((North, North), (North, North), (North, North), (North, East)),
			((South, South), (South, South), (South, South), (South, West)),
		)
		segment_starts = ((start_col_or_need, 0), (start_col_or_need + 1, 7))
	elif polyculture_mode and segment_count == 3 and farm_size == 12:
		start_col_or_need = assigned_cols[0]
		if start_col_or_need not in MIXED_12X12_STRIP_CACHE:
			mh_init_12(start_col_or_need)
		route_segments, segment_starts, tile_to_local_index = MIXED_12X12_STRIP_CACHE[start_col_or_need]
	else:
		start_col_or_need = assigned_cols[0]
		route_cache_key = (farm_size, start_col_or_need, segment_count, polyculture_mode)
		if route_cache_key in MIXED_GRID_ROUTE_CACHE:
			route_segments, segment_starts, tile_to_local_index = MIXED_GRID_ROUTE_CACHE[route_cache_key]
		else:
			loop_x_coords = []
			loop_y_coords = []
			for row_y in range(farm_size):
				loop_x_coords.append(start_col_or_need)
				loop_y_coords.append(row_y)
			for reverse_row_y in range(farm_size - 1, -1, -1):
				if (farm_size - 1 - reverse_row_y) % 2 == 0:
					for col_x in range(start_col_or_need + 1, start_col_or_need + segment_count):
						loop_x_coords.append(col_x)
						loop_y_coords.append(reverse_row_y)
				else:
					for col_x in range(start_col_or_need + segment_count - 1, start_col_or_need, -1):
						loop_x_coords.append(col_x)
						loop_y_coords.append(reverse_row_y)
			total_loop_tiles = segment_count * farm_size
			route_segments = []
			segment_starts = []
			for build_segment_index in range(segment_count):
				segment_steps = []
				segment_start_step = build_segment_index * farm_size
				segment_starts.append((loop_x_coords[segment_start_step], loop_y_coords[segment_start_step]))
				for step_index in range(segment_start_step, segment_start_step + farm_size):
					next_step_index = (step_index + 1) % total_loop_tiles
					step_x = loop_x_coords[step_index]
					step_y = loop_y_coords[step_index]
					if loop_x_coords[next_step_index] > step_x:
						move_dir = East
					elif loop_x_coords[next_step_index] < step_x:
						move_dir = West
					elif loop_y_coords[next_step_index] > step_y:
						move_dir = North
					else:
						move_dir = South
					segment_steps.append((step_x + step_y * farm_size + 1, move_dir, (step_x + step_y) % 2))
				route_segments.append(segment_steps)
			tile_to_local_index = None
			if polyculture_mode:
				tile_to_local_index = []
				for grid_x in range(farm_size):
					tile_col_map = []
					for grid_y in range(farm_size):
						if start_col_or_need <= grid_x < start_col_or_need + segment_count:
							tile_col_map.append((grid_x + grid_y * farm_size + 1, (grid_x + grid_y) % 2))
						else:
							tile_col_map.append((0, (grid_x + grid_y) % 2))
					tile_to_local_index.append(tile_col_map)
			MIXED_GRID_ROUTE_CACHE[route_cache_key] = (route_segments, segment_starts, tile_to_local_index)
	wood_cutoff_offset = 0
	if polyculture_mode:
		has_wide_zone = segment_count == 4 or use_4x4_block
		if use_4x4_block:
			wanted_crop_by_tile = list(NONE_17_TILE_TEMPLATE)
			companion_tile_by_tile = list(ZERO_17_TILE_TEMPLATE)
			companion_crop_by_tile = list(NONE_17_TILE_TEMPLATE)
			needs_companion_detour = list(FALSE_17_TILE_TEMPLATE)
		elif segment_count == 3 and farm_size == 12:
			wood_cutoff_offset = (1 - drone_index) * 6000
			wanted_crop_by_tile = list(NONE_37_TILE_TEMPLATE)
			companion_tile_by_tile = list(ZERO_37_TILE_TEMPLATE)
			companion_crop_by_tile = list(NONE_37_TILE_TEMPLATE)
		else:
			if farm_size == 12:
				wood_cutoff_offset = (1 - drone_index) * 6000
			total_farm_tiles = farm_size * farm_size + 1
			wanted_crop_by_tile = [None]
			companion_tile_by_tile = [0]
			while len(wanted_crop_by_tile) < total_farm_tiles:
				wanted_crop_by_tile += wanted_crop_by_tile
				companion_tile_by_tile += companion_tile_by_tile
			wanted_crop_by_tile[0] = True
			companion_crop_by_tile = list(wanted_crop_by_tile)
	carrot_yield = CROP_HARVEST_YIELDS[ENTITY_CARROT]
	tree_yield = CROP_HARVEST_YIELDS[ENTITY_TREE]
	bush_yield = CROP_HARVEST_YIELDS[ENTITY_BUSH]
	current_unlock = None
	current_unlock_level = 0
	goal_count = 0
	first_goal_item = None
	first_goal_amount = 0
	second_goal_item = None
	second_goal_amount = 0
	prefarm_carrot_goal = 0
	plan_length = len(ACTIVE_UNLOCK_PLAN)
	if plan_index >= 0:
		while plan_index < plan_length and num_unlocked(ACTIVE_UNLOCK_PLAN[plan_index][0]) >= ACTIVE_UNLOCK_PLAN[plan_index][1]:
			plan_index += 1
		if plan_index < plan_length:
			current_unlock, current_unlock_level = ACTIVE_UNLOCK_PLAN[plan_index]
			unlock_cost = get_cost(current_unlock)
			for item_type in unlock_cost:
				if not goal_count:
					first_goal_item = item_type
					first_goal_amount = unlock_cost[item_type]
				elif goal_count == 1:
					second_goal_item = item_type
					second_goal_amount = unlock_cost[item_type]
				goal_count += 1
	else:
		for item_type in target_items:
			if not goal_count:
				first_goal_item = item_type
				first_goal_amount = target_items[item_type]
			elif goal_count == 1:
				second_goal_item = item_type
				second_goal_amount = target_items[item_type]
			goal_count += 1
		if goal_count == 1 and first_goal_item == ITEM_CARROT and loop_until_done:
			prefarm_carrot_goal = first_goal_amount
	has_plan_index = loop_until_done and plan_index >= 0
	if farm_size == 8 and total_drones == 2 and not polyculture_mode and current_unlock == UNLOCK_TREES:
		start_col_or_need = assigned_cols[0]
		grid_x = get_pos_x()
		start_row_y = 3
		if not start_col_or_need:
			start_row_y = 7
		go_n(grid_x, start_row_y, farm_size)
		is_even_tile = (grid_x + start_row_y) % 2 == 0
		for row_pass in (0, 1, 2):
			for should_step_east in (1, 1, 1, 1, 1, 1, 1, 0):
				current_entity = get_entity_type()
				if current_entity:
					if can_harvest():
						harvest()
						if num_items(first_goal_item) >= first_goal_amount:
							return (0, COMPANION_REQUESTS)
					elif current_entity != ENTITY_GRASS:
						harvest()
				if is_even_tile:
					plant(ENTITY_TREE)
				else:
					plant(ENTITY_BUSH)
				if should_step_east:
					move(East)
					is_even_tile = not is_even_tile
			move(North)
			is_even_tile = not is_even_tile
		if not start_col_or_need:
			for should_step_east in (1, 1, 1, 1, 1, 1, 1, 1):
				current_entity = get_entity_type()
				if current_entity == ENTITY_GRASS:
					if can_harvest():
						harvest()
						if num_items(first_goal_item) >= first_goal_amount:
							return (0, COMPANION_REQUESTS)
				else:
					if current_entity:
						harvest()
						if num_items(first_goal_item) >= first_goal_amount:
							return (0, COMPANION_REQUESTS)
					if get_ground_type() == GROUND_SOIL:
						till()
				move(East)
		while num_items(first_goal_item) < first_goal_amount:
			harvest()
			move(East)
		return (0, COMPANION_REQUESTS)
	go_n(segment_starts[segment_index][0], segment_starts[segment_index][1], farm_size)
	x_move_table = FAST_MOVE_X_STEPS[farm_size]
	y_move_table = FAST_MOVE_Y_STEPS[farm_size]
	has_paired_segments = paired_route_segments != None
	tree_carrot_ready_segments = 1
	carrot_grass_ready_segments = 0
	allow_pumpkin_preplant = 1
	carrots_left_in_lap = 0
	pending_speed_5 = farm_size == 6 and num_unlocked(Unlocks.Speed) == 4
	is_12x12_four_drones = farm_size == 12 and total_drones == 4
	segment_source = paired_route_segments
	if not segment_source:
		segment_source = route_segments
	all_segment_entries = []
	for entry_index in range(segment_count):
		all_segment_entries.append((entry_index, (entry_index + 1) % segment_count, segment_source[entry_index]))
	remaining_segment_entries = all_segment_entries
	if segment_index:
		remaining_segment_entries = all_segment_entries[segment_index:]
	protect_hay_stock, stop_on_single_goal, single_goal_is_carrots, carrot_water_threshold, allow_8x8_pumpkin_preplant, pumpkin_preplant_carrot_min, should_read_hay, tree_water_min_stock, hay_lookahead_reciprocal, hay_combined_reciprocal, wood_lookahead_reciprocal, wood_combined_reciprocal, carrot_lookahead_reciprocal, carrot_combined_reciprocal, hay_target_limit, wood_cutoff_limit, preplant_12x12_prefarm, allow_12x12_pumpkin_preplant, companion_skip_carrot_min, needs_carrots_now, fast_tree_carrot_mode, min_hay_for_tree_carrot = mh_upd(loop_until_done, goal_count, has_plan_index, first_goal_item, prefarm_carrot_goal, farm_size, polyculture_mode, wood_cutoff_offset, is_12x12_four_drones, current_unlock, current_unlock_level, has_paired_segments)
	while True:
		ran_hay_burst = False
		for segment_index, next_segment_index, current_segment_steps in remaining_segment_entries:
			if polyculture_mode:
				even_crop = ENTITY_GRASS
				odd_crop = ENTITY_GRASS
				hay_stock = 0
				if should_read_hay:
					hay_stock = num_items(ITEM_HAY)
				wood_stock = num_items(ITEM_WOOD)
				carrot_seed_demand = 0
				if needs_carrots_now:
					effective_carrots = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
					if GOAL_CARROT_NOW > effective_carrots:
						carrot_seed_demand = (GOAL_CARROT_NOW - effective_carrots) // 16
				best_even_score = 0
				if carrot_seed_demand:
					start_col_or_need = GOAL_HAY_NOW
					lookahead_need = GOAL_HAY_LOOKAHEAD
					if HAY_EARLY_STOP_LIMIT:
						if hay_stock >= HAY_EARLY_STOP_LIMIT:
							start_col_or_need = 0
					if hay_stock < CARROT_SEED_HAY_COST_X15:
						if carrot_seed_demand < CARROT_SEED_HAY_COST_X25:
							start_col_or_need += carrot_seed_demand
						else:
							start_col_or_need += CARROT_SEED_HAY_COST_X25
					else:
						lookahead_need += carrot_seed_demand
					if start_col_or_need > hay_stock:
						best_even_score = 11 - hay_stock / start_col_or_need
					if lookahead_need > hay_stock:
						best_even_score += (lookahead_need - hay_stock) / lookahead_need
					best_odd_score = best_even_score
					effective_stock = wood_stock + PENDING_WOOD_RESERVE
					start_col_or_need = GOAL_WOOD_NOW
					lookahead_need = GOAL_WOOD_LOOKAHEAD
					if WOOD_EARLY_STOP_LIMIT:
						if wood_stock >= WOOD_EARLY_STOP_LIMIT:
							start_col_or_need = 0
					if wood_stock < CARROT_SEED_WOOD_COST_X15:
						if carrot_seed_demand < CARROT_SEED_WOOD_COST_X25:
							start_col_or_need += carrot_seed_demand
						else:
							start_col_or_need += CARROT_SEED_WOOD_COST_X25
					else:
						lookahead_need += carrot_seed_demand
					crop_score = 0
					if start_col_or_need > effective_stock:
						crop_score = 11 - effective_stock / start_col_or_need
					if lookahead_need > effective_stock:
						crop_score += (lookahead_need - effective_stock) / lookahead_need
					if crop_score > best_even_score:
						best_even_score = crop_score
						even_crop = ENTITY_TREE
				else:
					if hay_stock < hay_target_limit:
						best_even_score = 12 - hay_stock * hay_combined_reciprocal
					elif hay_stock < GOAL_HAY_LOOKAHEAD:
						best_even_score = 1 - hay_stock * hay_lookahead_reciprocal
					best_odd_score = best_even_score
					effective_stock = wood_stock + PENDING_WOOD_RESERVE
					if effective_stock < GOAL_WOOD_NOW:
						if wood_stock < wood_cutoff_limit:
							crop_score = 12 - effective_stock * wood_combined_reciprocal
						elif effective_stock < GOAL_WOOD_LOOKAHEAD:
							crop_score = 1 - effective_stock * wood_lookahead_reciprocal
						else:
							crop_score = 0
						if crop_score > best_even_score:
							best_even_score = crop_score
							even_crop = ENTITY_TREE
					elif effective_stock < GOAL_WOOD_LOOKAHEAD:
						crop_score = 1 - effective_stock * wood_lookahead_reciprocal
						if crop_score > best_even_score:
							best_even_score = crop_score
							even_crop = ENTITY_TREE
				if NEEDS_ANY_CARROTS:
					if wood_stock >= CARROT_SEED_WOOD_COST:
						if hay_stock >= CARROT_SEED_HAY_COST:
							if GOAL_CARROT_NOW:
								if GOAL_CARROT_NOW > effective_carrots:
									crop_score = 12 - effective_carrots * carrot_combined_reciprocal
								elif GOAL_CARROT_LOOKAHEAD > effective_carrots:
									crop_score = 1 - effective_carrots * carrot_lookahead_reciprocal
								else:
									crop_score = 0
							else:
								effective_carrots = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
								if GOAL_CARROT_LOOKAHEAD > effective_carrots:
									crop_score = 1 - effective_carrots * carrot_lookahead_reciprocal
								else:
									crop_score = 0
							if crop_score > best_even_score:
								even_crop = ENTITY_CARROT
							if crop_score > best_odd_score:
								odd_crop = ENTITY_CARROT
				if protect_hay_stock:
					if hay_stock < 3000:
						odd_crop = ENTITY_GRASS
				crop_by_parity = (even_crop, odd_crop)
				odd_tile_wants_grass = odd_crop == ENTITY_GRASS
				even_crop_is_tree = even_crop == ENTITY_TREE
				if needs_carrots_now:
					should_water_carrots = True
				else:
					should_water_carrots = not even_crop_is_tree
				if use_4x4_block:
					farming_grass_for_hay = False
					if NEEDS_ANY_HAY:
						farming_grass_for_hay = even_crop == ENTITY_GRASS
					if farming_grass_for_hay:
						if current_unlock == UNLOCK_TREES:
							hay_square_moves = ((East, East), (North, North), (West, West), (South, South))
							go_n(block_start_x + 1, block_start_y, 8)
							for first_step_dir, second_step_dir in hay_square_moves:
								current_entity = get_entity_type()
								if current_entity:
									if current_entity != ENTITY_GRASS:
										harvest()
								if get_ground_type() == GROUND_SOIL:
									till()
								for reroll_attempt in LOOP_RANGE_10:
									companion_info = get_companion()
									if not companion_info:
										break
									burst_companion_crop, (burst_companion_x, burst_companion_y) = companion_info
									if burst_companion_crop == ENTITY_TREE:
										if not (burst_companion_x + burst_companion_y) % 2:
											break
									plant(ENTITY_GRASS)
								move(first_step_dir)
								move(second_step_dir)
							hay_burst_cap = first_goal_amount + 2000
							while num_items(ITEM_HAY) < hay_burst_cap and num_unlocked(UNLOCK_TREES) < 5:
								for first_step_dir, second_step_dir in hay_square_moves:
									while not can_harvest():
										if num_items(ITEM_HAY) >= hay_burst_cap or num_unlocked(UNLOCK_TREES) >= 5:
											break
									if num_items(ITEM_HAY) >= hay_burst_cap or num_unlocked(UNLOCK_TREES) >= 5:
										break
									harvest()
									if num_items(ITEM_HAY) >= first_goal_amount:
										if buy(UNLOCK_TREES):
											break
									if num_items(ITEM_HAY) >= hay_burst_cap:
										break
									for reroll_attempt in LOOP_RANGE_10:
										companion_info = get_companion()
										if not companion_info:
											break
										burst_companion_crop, (burst_companion_x, burst_companion_y) = companion_info
										if burst_companion_crop == ENTITY_TREE:
											if not (burst_companion_x + burst_companion_y) % 2:
												break
										plant(ENTITY_GRASS)
									move(first_step_dir)
									move(second_step_dir)
							for reset_segment in route_segments:
								for reset_tile_index, reset_tile_x, reset_tile_y, reset_move_dir, reset_tile_parity in reset_segment:
									if not reset_tile_parity:
										reset_companion_tile = companion_tile_by_tile[reset_tile_index]
										if reset_companion_tile:
											if companion_crop_by_tile[reset_tile_index] != ENTITY_GRASS:
												if reset_companion_tile == 6 or reset_companion_tile == 8 or reset_companion_tile == 10 or reset_companion_tile == 14 or reset_companion_tile == 16:
													needs_companion_detour[reset_tile_index] = True
													companion_tile_by_tile[reset_tile_index] = 0
									else:
										wanted_crop_by_tile[reset_tile_index] = None
							go_n(segment_starts[segment_index][0], segment_starts[segment_index][1], 8)
							next_segment_index = segment_index
							ran_hay_burst = True
					if not ran_hay_burst:
						if even_crop == ENTITY_CARROT:
							planting_carrots = True
						else:
							planting_carrots = odd_crop == ENTITY_CARROT
						for local_tile_index, tile_x, tile_y, move_dir, tile_parity in current_segment_steps:
							wanted_crop = wanted_crop_by_tile[local_tile_index]
							if can_harvest():
								if needs_companion_detour[local_tile_index]:
									needs_companion_detour[local_tile_index] = False
									companion_info = get_companion()
									if companion_info:
										companion_crop, (companion_x, companion_y) = companion_info
										delta_x = companion_x - tile_x
										delta_y = companion_y - tile_y
										if delta_x:
											for detour_dir in x_move_table[delta_x]:
												move(detour_dir)
										if delta_y:
											for detour_dir in y_move_table[delta_y]:
												move(detour_dir)
										companion_tile_entity = get_entity_type()
										if companion_tile_entity != companion_crop:
											can_plant_detour_crop = True
											if companion_crop == ENTITY_TREE:
												if (companion_x + companion_y) % 2:
													can_plant_detour_crop = False
											if can_plant_detour_crop:
												if companion_tile_entity:
													if companion_tile_entity != ENTITY_GRASS:
														harvest()
												if companion_crop == ENTITY_GRASS:
													if get_ground_type() == GROUND_SOIL:
														plant(ENTITY_GRASS)
												elif companion_crop == ENTITY_CARROT:
													if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
														if num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
															if get_ground_type() != GROUND_SOIL:
																till()
															plant(ENTITY_CARROT)
												else:
													plant(companion_crop)
										if delta_x:
											for detour_dir in x_move_table[-delta_x]:
												move(detour_dir)
										if delta_y:
											for detour_dir in y_move_table[-delta_y]:
												move(detour_dir)
								harvest()
								if prefarm_carrot_goal:
									if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
										return (segment_index, COMPANION_REQUESTS)
							else:
								current_entity = get_entity_type()
								if current_entity:
									if current_entity != ENTITY_GRASS:
										keep_existing_crop = False
										if not wanted_crop:
											keep_existing_crop = True
										elif wanted_crop == current_entity:
											wanted_crop_by_tile[local_tile_index] = None
											keep_existing_crop = True
										elif current_entity == even_crop:
											keep_existing_crop = True
										if keep_existing_crop:
											companion_local_index = companion_tile_by_tile[local_tile_index]
											if not wanted_crop_by_tile[companion_local_index]:
												wanted_crop_by_tile[companion_local_index] = companion_crop_by_tile[local_tile_index]
											move(move_dir)
											continue
									harvest()
									if prefarm_carrot_goal:
										if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
											return (segment_index, COMPANION_REQUESTS)
								if needs_companion_detour[local_tile_index]:
									needs_companion_detour[local_tile_index] = False
							if wanted_crop:
								wanted_crop_by_tile[local_tile_index] = None
								crop_to_plant = wanted_crop
							else:
								crop_to_plant = crop_by_parity[tile_parity]
							if crop_to_plant == ENTITY_GRASS:
								if get_ground_type() == GROUND_SOIL:
									if odd_tile_wants_grass:
										till()
									else:
										plant(ENTITY_GRASS)
								if farming_grass_for_hay:
									for reroll_attempt in LOOP_RANGE_9:
										companion_info = get_companion()
										if not companion_info:
											companion_tile_by_tile[local_tile_index] = 0
											break
										companion_crop, (companion_x, companion_y) = companion_info
										companion_slot, companion_parity = tile_to_local_index[companion_y][companion_x]
										if companion_slot:
											existing_wanted_crop = wanted_crop_by_tile[companion_slot]
											if not existing_wanted_crop or existing_wanted_crop == companion_crop:
												if not companion_parity or companion_crop != ENTITY_TREE:
													wanted_crop_by_tile[companion_slot] = companion_crop
													companion_tile_by_tile[local_tile_index] = companion_slot
													companion_crop_by_tile[local_tile_index] = companion_crop
													break
										elif companion_crop == crop_by_parity[companion_parity]:
											companion_tile_by_tile[local_tile_index] = 0
											break
										if not reroll_attempt:
											companion_tile_by_tile[local_tile_index] = 0
											break
										plant(ENTITY_GRASS)
								else:
									companion_tile_by_tile[local_tile_index] = 0
							elif crop_to_plant == ENTITY_CARROT:
								if get_ground_type() != GROUND_SOIL:
									till()
								if plant(ENTITY_CARROT):
									PENDING_CARROT_RESERVE += carrot_yield
									carrot_companion_matched = False
									match_carrot_companion = planting_carrots
									if not match_carrot_companion:
										if not wanted_crop:
											match_carrot_companion = True
									if match_carrot_companion:
										for reroll_attempt in REROLL_TWO_TRIES_TUPLE:
											companion_info = get_companion()
											if not companion_info:
												companion_tile_by_tile[local_tile_index] = 0
												break
											companion_crop, (companion_x, companion_y) = companion_info
											companion_slot, companion_parity = tile_to_local_index[companion_y][companion_x]
											if companion_slot:
												if not (companion_parity and companion_crop == ENTITY_TREE):
													existing_wanted_crop = wanted_crop_by_tile[companion_slot]
													if not existing_wanted_crop or existing_wanted_crop == companion_crop:
														wanted_crop_by_tile[companion_slot] = companion_crop
														companion_tile_by_tile[local_tile_index] = companion_slot
														companion_crop_by_tile[local_tile_index] = companion_crop
														carrot_companion_matched = True
														break
											if companion_parity:
												if companion_crop != ENTITY_TREE:
													companion_tile_by_tile[local_tile_index] = 0
													needs_companion_detour[local_tile_index] = True
													carrot_companion_matched = True
													break
											elif not even_crop_is_tree:
												companion_tile_by_tile[local_tile_index] = 0
												needs_companion_detour[local_tile_index] = True
												carrot_companion_matched = True
												break
											if companion_crop == crop_by_parity[companion_parity]:
												companion_tile_by_tile[local_tile_index] = 0
												carrot_companion_matched = True
												break
											if not reroll_attempt:
												companion_tile_by_tile[local_tile_index] = 0
												break
											if num_items(ITEM_WOOD) < CARROT_SEED_WOOD_COST_X15:
												companion_tile_by_tile[local_tile_index] = 0
												break
											if num_items(ITEM_HAY) < CARROT_SEED_HAY_COST_X15:
												companion_tile_by_tile[local_tile_index] = 0
												break
											harvest()
											if not plant(ENTITY_CARROT):
												companion_tile_by_tile[local_tile_index] = 0
												break
									else:
										companion_tile_by_tile[local_tile_index] = 0
									if carrot_companion_matched:
										if should_water_carrots:
											if planting_carrots:
												tile_water = get_water()
												if tile_water < 0.5:
													water_stock = num_items(ITEM_WATER)
													if water_stock:
														if water_stock >= 10:
															use_item(ITEM_WATER)
														elif tile_water < MIXED_CROP_MIN_WATER:
															use_item(ITEM_WATER)
								else:
									companion_tile_by_tile[local_tile_index] = 0
							elif crop_to_plant == ENTITY_TREE:
								if plant(ENTITY_TREE):
									PENDING_WOOD_RESERVE += tree_yield
									if even_crop_is_tree:
										tile_water = get_water()
										if tile_water < 0.35:
											water_stock = num_items(ITEM_WATER)
											if water_stock:
												if water_stock >= tree_water_min_stock:
													use_item(ITEM_WATER)
												elif tile_water < MIXED_CROP_MIN_WATER:
													use_item(ITEM_WATER)
									for reroll_attempt in LOOP_RANGE_9:
										companion_info = get_companion()
										if not companion_info:
											companion_tile_by_tile[local_tile_index] = 0
											break
										companion_crop, (companion_x, companion_y) = companion_info
										companion_slot, companion_parity = odd_tile_to_local_index[companion_y][companion_x]
										if companion_slot:
											existing_wanted_crop = wanted_crop_by_tile[companion_slot]
											if not existing_wanted_crop:
												wanted_crop_by_tile[companion_slot] = companion_crop
												companion_tile_by_tile[local_tile_index] = companion_slot
												companion_crop_by_tile[local_tile_index] = companion_crop
												break
											if existing_wanted_crop == companion_crop:
												companion_tile_by_tile[local_tile_index] = companion_slot
												companion_crop_by_tile[local_tile_index] = companion_crop
												break
										elif companion_parity:
											if companion_crop == odd_crop:
												companion_tile_by_tile[local_tile_index] = 0
												if not NEEDS_ANY_HAY:
													needs_companion_detour[local_tile_index] = True
												break
										elif companion_crop == even_crop:
											companion_tile_by_tile[local_tile_index] = 0
											break
										if not reroll_attempt:
											companion_tile_by_tile[local_tile_index] = 0
											if not companion_slot and companion_parity:
												needs_companion_detour[local_tile_index] = True
											break
										harvest()
										plant(ENTITY_TREE)
								else:
									companion_tile_by_tile[local_tile_index] = 0
							else:
								companion_tile_by_tile[local_tile_index] = 0
								if plant(crop_to_plant):
									PENDING_WOOD_RESERVE += bush_yield
							move(move_dir)
				else:
					run_12x12_pumpkin_pass = False
					if allow_12x12_pumpkin_preplant:
						if allow_pumpkin_preplant:
							if preplant_12x12_prefarm:
								run_12x12_pumpkin_pass = True
							elif num_items(ITEM_CARROT) >= 59000:
								run_12x12_pumpkin_pass = True
					if run_12x12_pumpkin_pass:
						if not segment_index:
							carrots_left_in_lap = 0
						for local_tile_index, move_dir, tile_parity in current_segment_steps:
							wanted_crop = wanted_crop_by_tile[local_tile_index]
							current_entity = get_entity_type()
							if current_entity == ENTITY_PUMPKIN:
								move(move_dir)
								continue
							if current_entity == ENTITY_CARROT:
								carrots_left_in_lap += 1
								if not can_harvest():
									move(move_dir)
									continue
								harvest()
								if plant(ENTITY_PUMPKIN):
									if get_water() < PUMPKIN_MIN_WATER_LEVEL:
										if num_items(ITEM_WATER):
											use_item(ITEM_WATER)
								if prefarm_carrot_goal:
									if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
										return (segment_index, COMPANION_REQUESTS)
								move(move_dir)
								continue
							if current_entity != ENTITY_DEAD_PUMPKIN:
								if wanted_crop:
									if not prefarm_carrot_goal or num_items(ITEM_CARROT) < companion_skip_carrot_min:
										if current_entity != wanted_crop:
											if current_entity:
												if current_entity != ENTITY_GRASS:
													harvest()
											if wanted_crop == ENTITY_GRASS:
												if get_ground_type() == GROUND_SOIL:
													plant(ENTITY_GRASS)
											else:
												if wanted_crop == ENTITY_CARROT:
													if get_ground_type() != GROUND_SOIL:
														till()
												plant(wanted_crop)
										wanted_crop_by_tile[local_tile_index] = None
										move(move_dir)
										continue
								if current_entity:
									if current_entity != ENTITY_GRASS:
										harvest()
								if get_ground_type() != GROUND_SOIL:
									till()
							if plant(ENTITY_PUMPKIN):
								if get_water() < PUMPKIN_MIN_WATER_LEVEL:
									if num_items(ITEM_WATER):
										use_item(ITEM_WATER)
							move(move_dir)
						if not carrots_left_in_lap:
							if not next_segment_index:
								allow_pumpkin_preplant = 0
					else:
						if not next_segment_index:
							allow_pumpkin_preplant = 1
						all_carrots_fast_pass = False
						if not has_wide_zone:
							if even_crop == ENTITY_CARROT:
								if odd_crop == ENTITY_CARROT:
									all_carrots_fast_pass = True
						if all_carrots_fast_pass:
							for local_tile_index, move_dir, tile_parity in current_segment_steps:
								wanted_crop = wanted_crop_by_tile[local_tile_index]
								if can_harvest():
									harvest()
									if prefarm_carrot_goal:
										if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
											return (segment_index, COMPANION_REQUESTS)
								else:
									current_entity = get_entity_type()
									if current_entity:
										if current_entity != ENTITY_GRASS:
											if not wanted_crop:
												companion_local_index = companion_tile_by_tile[local_tile_index]
												if not wanted_crop_by_tile[companion_local_index]:
													wanted_crop_by_tile[companion_local_index] = companion_crop_by_tile[local_tile_index]
												move(move_dir)
												continue
											if wanted_crop == current_entity:
												wanted_crop_by_tile[local_tile_index] = None
												companion_local_index = companion_tile_by_tile[local_tile_index]
												if not wanted_crop_by_tile[companion_local_index]:
													wanted_crop_by_tile[companion_local_index] = companion_crop_by_tile[local_tile_index]
												move(move_dir)
												continue
										harvest()
										if prefarm_carrot_goal:
											if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
												return (segment_index, COMPANION_REQUESTS)
								if wanted_crop:
									wanted_crop_by_tile[local_tile_index] = None
									if wanted_crop == ENTITY_GRASS:
										if get_ground_type() == GROUND_SOIL:
											plant(ENTITY_GRASS)
										move(move_dir)
										continue
									if wanted_crop == ENTITY_TREE:
										companion_tile_by_tile[local_tile_index] = 0
										if plant(ENTITY_TREE):
											PENDING_WOOD_RESERVE += tree_yield
										move(move_dir)
										continue
									if wanted_crop != ENTITY_CARROT:
										companion_tile_by_tile[local_tile_index] = 0
										if plant(wanted_crop):
											PENDING_WOOD_RESERVE += bush_yield
										move(move_dir)
										continue
								if get_ground_type() != GROUND_SOIL:
									till()
								if plant(ENTITY_CARROT):
									PENDING_CARROT_RESERVE += carrot_yield
									companion_crop, (companion_x, companion_y) = get_companion()
									companion_slot, companion_parity = tile_to_local_index[companion_x][companion_y]
									if companion_slot:
										existing_wanted_crop = wanted_crop_by_tile[companion_slot]
										if existing_wanted_crop:
											if existing_wanted_crop != companion_crop:
												companion_tile_by_tile[local_tile_index] = 0
												move(move_dir)
												continue
										wanted_crop_by_tile[companion_slot] = companion_crop
										companion_tile_by_tile[local_tile_index] = companion_slot
										companion_crop_by_tile[local_tile_index] = companion_crop
										if get_water() < MIXED_CROP_MIN_WATER:
											if num_items(ITEM_WATER):
												use_item(ITEM_WATER)
									else:
										companion_tile_by_tile[local_tile_index] = 0
								else:
									companion_tile_by_tile[local_tile_index] = 0
								move(move_dir)
						else:
							reroll_tree_companions = even_crop_is_tree or has_wide_zone
							for local_tile_index, move_dir, tile_parity in current_segment_steps:
								wanted_crop = wanted_crop_by_tile[local_tile_index]
								if can_harvest():
									harvest()
									if prefarm_carrot_goal:
										if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
											return (segment_index, COMPANION_REQUESTS)
								else:
									current_entity = get_entity_type()
									if current_entity:
										if current_entity != ENTITY_GRASS:
											keep_existing_crop = False
											if not wanted_crop:
												keep_existing_crop = True
											elif wanted_crop == current_entity:
												wanted_crop_by_tile[local_tile_index] = None
												keep_existing_crop = True
											elif even_crop_is_tree:
												if current_entity == ENTITY_TREE:
													keep_existing_crop = True
											if keep_existing_crop:
												companion_local_index = companion_tile_by_tile[local_tile_index]
												if not wanted_crop_by_tile[companion_local_index]:
													wanted_crop_by_tile[companion_local_index] = companion_crop_by_tile[local_tile_index]
												move(move_dir)
												continue
										harvest()
										if prefarm_carrot_goal:
											if num_items(ITEM_CARROT) >= prefarm_carrot_goal:
												return (segment_index, COMPANION_REQUESTS)
								if wanted_crop:
									wanted_crop_by_tile[local_tile_index] = None
									crop_to_plant = wanted_crop
								else:
									crop_to_plant = crop_by_parity[tile_parity]
								if crop_to_plant == ENTITY_CARROT:
									if get_ground_type() != GROUND_SOIL:
										till()
									if plant(ENTITY_CARROT):
										PENDING_CARROT_RESERVE += carrot_yield
										companion_crop, (companion_x, companion_y) = get_companion()
										companion_slot, companion_parity = tile_to_local_index[companion_x][companion_y]
										if companion_slot:
											existing_wanted_crop = wanted_crop_by_tile[companion_slot]
											if existing_wanted_crop:
												if existing_wanted_crop != companion_crop:
													companion_tile_by_tile[local_tile_index] = 0
													move(move_dir)
													continue
											if companion_crop == ENTITY_TREE:
												if companion_parity:
													if reroll_tree_companions:
														companion_tile_by_tile[local_tile_index] = 0
														move(move_dir)
														continue
											wanted_crop_by_tile[companion_slot] = companion_crop
											companion_tile_by_tile[local_tile_index] = companion_slot
											companion_crop_by_tile[local_tile_index] = companion_crop
											if should_water_carrots:
												if get_water() < MIXED_CROP_MIN_WATER:
													if num_items(ITEM_WATER):
														use_item(ITEM_WATER)
										else:
											companion_tile_by_tile[local_tile_index] = 0
									else:
										companion_tile_by_tile[local_tile_index] = 0
								elif crop_to_plant == ENTITY_GRASS:
									if get_ground_type() == GROUND_SOIL:
										if odd_tile_wants_grass:
											till()
										else:
											plant(ENTITY_GRASS)
								elif crop_to_plant == ENTITY_TREE:
									companion_tile_by_tile[local_tile_index] = 0
									if plant(ENTITY_TREE):
										PENDING_WOOD_RESERVE += tree_yield
										if reroll_tree_companions:
											tree_companion_matched = False
											for reroll_attempt in LOOP_RANGE_9:
												companion_crop, (companion_x, companion_y) = get_companion()
												companion_slot, companion_parity = tile_to_local_index[companion_x][companion_y]
												if companion_slot:
													existing_wanted_crop = wanted_crop_by_tile[companion_slot]
													if not existing_wanted_crop:
														wanted_crop_by_tile[companion_slot] = companion_crop
														companion_tile_by_tile[local_tile_index] = companion_slot
														companion_crop_by_tile[local_tile_index] = companion_crop
														tree_companion_matched = True
														break
													if existing_wanted_crop == companion_crop:
														companion_tile_by_tile[local_tile_index] = companion_slot
														companion_crop_by_tile[local_tile_index] = companion_crop
														tree_companion_matched = True
														break
												elif companion_crop == crop_by_parity[companion_parity]:
													tree_companion_matched = True
													break
												if not reroll_attempt:
													break
												harvest()
												plant(ENTITY_TREE)
											if tree_companion_matched:
												if get_water() < MIXED_CROP_MIN_WATER:
													if num_items(ITEM_WATER):
														use_item(ITEM_WATER)
								else:
									companion_tile_by_tile[local_tile_index] = 0
									if plant(crop_to_plant):
										PENDING_WOOD_RESERVE += bush_yield
								move(move_dir)
			else:
				ran_fast_tree_carrot = False
				if fast_tree_carrot_mode:
					wood_stock = num_items(ITEM_WOOD)
					if wood_stock >= CARROT_SEED_WOOD_COST:
						if wood_stock + PENDING_WOOD_RESERVE < GOAL_WOOD_NOW:
							if num_items(ITEM_HAY) >= min_hay_for_tree_carrot:
								if num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE < GOAL_CARROT_LOOKAHEAD:
									carrot_grass_ready_segments = 0
									tree_carrot_ready_segments = mh_s2_tc(current_segment_steps, tree_carrot_ready_segments, segment_count, stop_on_single_goal, first_goal_item, first_goal_amount, tree_yield, carrot_yield, carrot_water_threshold)
									if not tree_carrot_ready_segments:
										return (segment_index, COMPANION_REQUESTS)
									ran_fast_tree_carrot = True
				if not ran_fast_tree_carrot:
					even_crop = None
					if single_goal_is_carrots:
						if num_items(ITEM_WOOD) >= CARROT_SEED_WOOD_COST:
							if num_items(ITEM_HAY) >= CARROT_SEED_HAY_COST:
								even_crop = ENTITY_CARROT
								odd_crop = ENTITY_GRASS
					if not even_crop:
						even_crop = ENTITY_TREE
						odd_crop = ENTITY_GRASS
						best_even_score = 0
						if NEEDS_ANY_HAY:
							hay_stock = num_items(ITEM_HAY)
							if GOAL_HAY_NOW > hay_stock:
								best_even_score = 12 - hay_stock * hay_combined_reciprocal
							elif GOAL_HAY_LOOKAHEAD > hay_stock:
								best_even_score = 1 - hay_stock * hay_lookahead_reciprocal
						elif NEEDS_ANY_CARROTS:
							hay_stock = num_items(ITEM_HAY)
						best_odd_score = best_even_score
						if NEEDS_ANY_WOOD:
							wood_stock = num_items(ITEM_WOOD)
							effective_stock = wood_stock + PENDING_WOOD_RESERVE
							if GOAL_WOOD_NOW > effective_stock:
								if needs_carrots_now:
									crop_score = 12 - effective_stock * wood_combined_reciprocal
									if crop_score > best_even_score:
										best_even_score = crop_score
								else:
									best_even_score = 12
							elif GOAL_WOOD_LOOKAHEAD > effective_stock:
								crop_score = 1 - effective_stock * wood_lookahead_reciprocal
								if crop_score > best_even_score:
									best_even_score = crop_score
						elif NEEDS_ANY_CARROTS:
							wood_stock = num_items(ITEM_WOOD)
						if NEEDS_ANY_CARROTS:
							if wood_stock >= CARROT_SEED_WOOD_COST:
								if hay_stock >= CARROT_SEED_HAY_COST:
									effective_carrots = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
									if GOAL_CARROT_NOW > effective_carrots:
										crop_score = 12 - effective_carrots * carrot_combined_reciprocal
										if crop_score > best_even_score:
											even_crop = ENTITY_CARROT
										elif crop_score > best_odd_score:
											odd_crop = ENTITY_CARROT
									elif GOAL_CARROT_LOOKAHEAD > effective_carrots:
										if best_even_score < 1:
											crop_score = 1 - effective_carrots * carrot_lookahead_reciprocal
											if crop_score > best_even_score:
												even_crop = ENTITY_CARROT
											elif crop_score > best_odd_score:
												odd_crop = ENTITY_CARROT
										elif not best_odd_score:
											odd_crop = ENTITY_CARROT
										elif best_odd_score < 1:
											if 1 - effective_carrots * carrot_lookahead_reciprocal > best_odd_score:
												odd_crop = ENTITY_CARROT
					ran_paired_segment = False
					if paired_route_segments:
						if even_crop == ENTITY_TREE:
							if odd_crop == ENTITY_CARROT:
								ran_paired_segment = True
								carrot_grass_ready_segments = 0
								tree_carrot_ready_segments = mh_s2_tc(current_segment_steps, tree_carrot_ready_segments, segment_count, stop_on_single_goal, first_goal_item, first_goal_amount, tree_yield, carrot_yield, carrot_water_threshold)
								if not tree_carrot_ready_segments:
									return (segment_index, COMPANION_REQUESTS)
						elif even_crop == ENTITY_CARROT:
							if odd_crop == ENTITY_GRASS:
								ran_paired_segment = True
								tree_carrot_ready_segments = 1
								run_8x8_pumpkin_pass = False
								if allow_8x8_pumpkin_preplant:
									if allow_pumpkin_preplant:
										if num_items(ITEM_POWER) >= 180:
											if num_items(ITEM_CARROT) >= pumpkin_preplant_carrot_min:
												run_8x8_pumpkin_pass = True
								if run_8x8_pumpkin_pass:
									carrot_grass_ready_segments = 0
									if not segment_index:
										carrots_left_in_lap = 0
									for even_step_dir, odd_step_dir in current_segment_steps:
										current_entity = get_entity_type()
										if current_entity == ENTITY_CARROT:
											carrots_left_in_lap += 1
											if can_harvest():
												harvest()
												plant(ENTITY_PUMPKIN)
												if num_items(first_goal_item) >= first_goal_amount:
													return (segment_index, COMPANION_REQUESTS)
										elif current_entity == ENTITY_DEAD_PUMPKIN:
											plant(ENTITY_PUMPKIN)
										elif current_entity != ENTITY_PUMPKIN:
											if current_entity:
												if can_harvest():
													harvest()
											if not current_entity or current_entity == ENTITY_GRASS or not get_entity_type():
												if get_ground_type() != GROUND_SOIL:
													till()
												plant(ENTITY_PUMPKIN)
										move(even_step_dir)
										current_entity = get_entity_type()
										if current_entity != ENTITY_PUMPKIN:
											if current_entity == ENTITY_DEAD_PUMPKIN:
												plant(ENTITY_PUMPKIN)
											elif current_entity == ENTITY_GRASS or not current_entity or can_harvest():
												if current_entity:
													if can_harvest():
														harvest()
												if get_ground_type() != GROUND_SOIL:
													till()
												plant(ENTITY_PUMPKIN)
										move(odd_step_dir)
									if not carrots_left_in_lap:
										if not next_segment_index:
											allow_pumpkin_preplant = 0
								elif carrot_grass_ready_segments >= segment_count:
									for even_step_dir, odd_step_dir in current_segment_steps:
										if can_harvest():
											harvest()
											if stop_on_single_goal:
												if num_items(first_goal_item) >= first_goal_amount:
													return (segment_index, COMPANION_REQUESTS)
											if plant(ENTITY_CARROT):
												PENDING_CARROT_RESERVE += carrot_yield
												soil_water = get_water()
												if soil_water < carrot_water_threshold:
													water_stock = num_items(ITEM_WATER)
													if water_stock:
														if water_stock >= 4:
															use_item(ITEM_WATER)
														elif soil_water < TREE_MIN_WATER_LEVEL:
															use_item(ITEM_WATER)
											else:
												carrot_grass_ready_segments = 0
										move(even_step_dir)
										if can_harvest():
											harvest()
										move(odd_step_dir)
								else:
									if not next_segment_index:
										allow_pumpkin_preplant = 1
									segment_all_ready = True
									for even_step_dir, odd_step_dir in current_segment_steps:
										if can_harvest():
											harvest()
											if stop_on_single_goal:
												if num_items(first_goal_item) >= first_goal_amount:
													return (segment_index, COMPANION_REQUESTS)
											if not mh_pc(carrot_yield, carrot_water_threshold):
												segment_all_ready = False
										else:
											current_entity = get_entity_type()
											if current_entity != ENTITY_CARROT:
												if not current_entity or current_entity == ENTITY_GRASS:
													if not mh_pc(carrot_yield, carrot_water_threshold):
														segment_all_ready = False
												else:
													segment_all_ready = False
										move(even_step_dir)
										current_entity = get_entity_type()
										if current_entity == ENTITY_GRASS:
											if can_harvest():
												harvest()
										elif current_entity:
											if not allow_pumpkin_preplant and current_entity == ENTITY_PUMPKIN:
												segment_all_ready = False
											elif can_harvest():
												harvest()
												if stop_on_single_goal:
													if num_items(first_goal_item) >= first_goal_amount:
														return (segment_index, COMPANION_REQUESTS)
												if get_ground_type() == GROUND_SOIL:
													till()
											else:
												segment_all_ready = False
										elif get_ground_type() == GROUND_SOIL:
											till()
										move(odd_step_dir)
									if segment_all_ready:
										carrot_grass_ready_segments += 1
									else:
										carrot_grass_ready_segments = 0
					if not ran_paired_segment:
						tree_carrot_ready_segments = 1
						carrot_grass_ready_segments = 0
						crop_by_parity = (even_crop, odd_crop)
						if paired_route_segments:
							if not flat_paired_segments:
								flat_paired_segments = []
								for paired_segment in paired_route_segments:
									flattened_segment = []
									for pair_first_dir, pair_second_dir in paired_segment:
										flattened_segment.append((0, pair_first_dir, 0))
										flattened_segment.append((0, pair_second_dir, 1))
									flat_paired_segments.append(flattened_segment)
							active_segment = flat_paired_segments[segment_index]
						else:
							active_segment = current_segment_steps
						for local_tile_index, move_dir, tile_parity in active_segment:
							crop_to_plant = crop_by_parity[tile_parity]
							current_entity = get_entity_type()
							if current_entity == ENTITY_GRASS:
								if crop_to_plant == ENTITY_GRASS:
									if can_harvest():
										harvest()
									move(move_dir)
									continue
								if can_harvest():
									harvest()
							elif current_entity:
								if not can_harvest():
									move(move_dir)
									continue
								harvest()
								if stop_on_single_goal:
									if num_items(first_goal_item) >= first_goal_amount:
										return (segment_index, COMPANION_REQUESTS)
							if crop_to_plant == ENTITY_GRASS:
								if get_ground_type() == GROUND_SOIL:
									till()
							else:
								if crop_to_plant == ENTITY_CARROT:
									if get_ground_type() != GROUND_SOIL:
										till()
								if plant(crop_to_plant):
									if crop_to_plant == ENTITY_CARROT:
										PENDING_CARROT_RESERVE += carrot_yield
										water_threshold = carrot_water_threshold
									elif crop_to_plant == ENTITY_TREE:
										PENDING_WOOD_RESERVE += tree_yield
										water_threshold = 0.3
									else:
										PENDING_WOOD_RESERVE += bush_yield
										water_threshold = carrot_water_threshold
									mh_wat(water_threshold)
							move(move_dir)
			if has_plan_index:
				if pending_speed_5:
					if num_items(ITEM_CARROT) >= 1000:
						unlock(Unlocks.Speed)
						pending_speed_5 = False
				if num_items(first_goal_item) < first_goal_amount:
					should_check_plan = num_unlocked(current_unlock) >= current_unlock_level
				elif goal_count == 1:
					should_check_plan = True
				elif goal_count == 2:
					should_check_plan = num_items(second_goal_item) >= second_goal_amount or num_unlocked(current_unlock) >= current_unlock_level
				else:
					should_check_plan = lacking(current_unlock) == None or num_unlocked(current_unlock) >= current_unlock_level
				if should_check_plan:
					plan_advanced = False
					while plan_index < plan_length:
						current_unlock, current_unlock_level = ACTIVE_UNLOCK_PLAN[plan_index]
						if num_unlocked(current_unlock) >= current_unlock_level:
							plan_index += 1
							plan_advanced = True
							continue
						if unlock(current_unlock):
							plan_index += 1
							plan_advanced = True
							continue
						break
					if plan_advanced:
						if plan_index >= plan_length or get_world_size() != farm_size:
							return (next_segment_index, COMPANION_REQUESTS)
						missing_item = lacking(ACTIVE_UNLOCK_PLAN[plan_index][0])
						if missing_item == ITEM_PUMPKIN and (num_unlocked(UNLOCK_PUMPKINS) == 1 or (num_unlocked(UNLOCK_PUMPKINS) == 4 or num_unlocked(UNLOCK_PUMPKINS) == 2) or (num_unlocked(UNLOCK_PUMPKINS) == 5 and segment_count == 3)):
							pumpkin_unlock = ACTIVE_UNLOCK_PLAN[plan_index][0]
							pumpkins_required = get_cost(pumpkin_unlock)[ITEM_PUMPKIN]
							if not num_unlocked(UNLOCK_CACTUS) and num_unlocked(UNLOCK_PUMPKINS) >= 5:
								pumpkins_required += 20000
							pumpkins_shortfall = pumpkins_required - num_items(ITEM_PUMPKIN)
							pumpkins_per_round = farm_size * farm_size * min(farm_size, 6) * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)]
							pumpkin_rounds_needed = (pumpkins_shortfall + pumpkins_per_round - 1) // pumpkins_per_round
							if pumpkin_rounds_needed >= 2:
								carrots_needed_for_pumpkins = (pumpkin_rounds_needed * farm_size * farm_size * get_cost(ENTITY_PUMPKIN)[ITEM_CARROT] * PUMPKIN_CARROT_MULTIPLIER) // 1 + 16
								if farm_size == 8 and num_unlocked(UNLOCK_PUMPKINS) == 2:
									carrots_needed_for_pumpkins -= 120
								elif farm_size == 12 and num_unlocked(UNLOCK_PUMPKINS) == 5:
									carrots_needed_for_pumpkins = 4400
							else:
								carrots_needed_for_pumpkins = farm_size * farm_size * 2 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_PUMPKINS)]
							if num_items(ITEM_CARROT) < carrots_needed_for_pumpkins:
								plan_index = -1
								has_plan_index = False
								target_items = {ITEM_CARROT: carrots_needed_for_pumpkins}
								goal_count = 1
								first_goal_item = ITEM_CARROT
								first_goal_amount = carrots_needed_for_pumpkins
								prefarm_carrot_goal = carrots_needed_for_pumpkins
								global CURRENT_ITEM_GOALS
								CURRENT_ITEM_GOALS = ({ITEM_CARROT: carrots_needed_for_pumpkins * 2}, {ITEM_CARROT: carrots_needed_for_pumpkins * 2}, target_items)
								need_vars()
								PENDING_WOOD_RESERVE = 0
								PENDING_CARROT_RESERVE = 0
								protect_hay_stock, stop_on_single_goal, single_goal_is_carrots, carrot_water_threshold, allow_8x8_pumpkin_preplant, pumpkin_preplant_carrot_min, should_read_hay, tree_water_min_stock, hay_lookahead_reciprocal, hay_combined_reciprocal, wood_lookahead_reciprocal, wood_combined_reciprocal, carrot_lookahead_reciprocal, carrot_combined_reciprocal, hay_target_limit, wood_cutoff_limit, preplant_12x12_prefarm, allow_12x12_pumpkin_preplant, companion_skip_carrot_min, needs_carrots_now, fast_tree_carrot_mode, min_hay_for_tree_carrot = mh_upd(loop_until_done, goal_count, has_plan_index, first_goal_item, prefarm_carrot_goal, farm_size, polyculture_mode, wood_cutoff_offset, is_12x12_four_drones, current_unlock, current_unlock_level, has_paired_segments)
							else:
								return (next_segment_index, COMPANION_REQUESTS)
						elif missing_item not in MIXED_FARM_ITEM_SET:
							return (next_segment_index, COMPANION_REQUESTS)
						if has_plan_index:
							global CURRENT_ITEM_GOALS
							CURRENT_ITEM_GOALS = set_need(ACTIVE_UNLOCK_PLAN, plan_index)
							target_items = CURRENT_ITEM_GOALS[2]
							need_vars()
							set_yld()
							carrot_yield = CROP_HARVEST_YIELDS[ENTITY_CARROT]
							tree_yield = CROP_HARVEST_YIELDS[ENTITY_TREE]
							bush_yield = CROP_HARVEST_YIELDS[ENTITY_BUSH]
							PENDING_WOOD_RESERVE = 0
							PENDING_CARROT_RESERVE = 0
							current_unlock, current_unlock_level = ACTIVE_UNLOCK_PLAN[plan_index]
							unlock_cost = get_cost(current_unlock)
							goal_count = 0
							for item_type in unlock_cost:
								if not goal_count:
									first_goal_item = item_type
									first_goal_amount = unlock_cost[item_type]
								elif goal_count == 1:
									second_goal_item = item_type
									second_goal_amount = unlock_cost[item_type]
								goal_count += 1
							protect_hay_stock, stop_on_single_goal, single_goal_is_carrots, carrot_water_threshold, allow_8x8_pumpkin_preplant, pumpkin_preplant_carrot_min, should_read_hay, tree_water_min_stock, hay_lookahead_reciprocal, hay_combined_reciprocal, wood_lookahead_reciprocal, wood_combined_reciprocal, carrot_lookahead_reciprocal, carrot_combined_reciprocal, hay_target_limit, wood_cutoff_limit, preplant_12x12_prefarm, allow_12x12_pumpkin_preplant, companion_skip_carrot_min, needs_carrots_now, fast_tree_carrot_mode, min_hay_for_tree_carrot = mh_upd(loop_until_done, goal_count, has_plan_index, first_goal_item, prefarm_carrot_goal, farm_size, polyculture_mode, wood_cutoff_offset, is_12x12_four_drones, current_unlock, current_unlock_level, has_paired_segments)
			elif loop_until_done:
				if goal_count == 1:
					goal_reached = num_items(first_goal_item) >= first_goal_amount
				elif goal_count == 2:
					goal_reached = num_items(first_goal_item) >= first_goal_amount and num_items(second_goal_item) >= second_goal_amount
				else:
					goal_reached = True
					for item_type in target_items:
						if num_items(item_type) < target_items[item_type]:
							goal_reached = False
				if goal_reached:
					return (next_segment_index, COMPANION_REQUESTS)
			if ran_hay_burst:
				break
		remaining_segment_entries = all_segment_entries
		if ran_hay_burst and next_segment_index:
			remaining_segment_entries = all_segment_entries[next_segment_index:]
		elif loop_until_done:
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



def choose3():
	best_even_crop = ENTITY_GRASS
	best_odd_crop = best_even_crop
	if COMPANION_REQUESTS:
		return (best_even_crop, best_odd_crop)
	best_even_score = 0
	if NEEDS_ANY_HAY:
		hay_stock = num_items(ITEM_HAY)
		if GOAL_HAY_NOW > hay_stock:
			best_even_score = 11 - hay_stock / GOAL_HAY_NOW
		if GOAL_HAY_LOOKAHEAD > hay_stock:
			best_even_score += (GOAL_HAY_LOOKAHEAD - hay_stock) / GOAL_HAY_LOOKAHEAD
	elif NEEDS_ANY_CARROTS:
		hay_stock = num_items(ITEM_HAY)
	best_odd_score = best_even_score
	crop_score = 0
	if NEEDS_ANY_WOOD:
		wood_stock = num_items(ITEM_WOOD)
		effective_stock = wood_stock + PENDING_WOOD_RESERVE
		if GOAL_WOOD_NOW > effective_stock:
			crop_score = 11 - effective_stock / GOAL_WOOD_NOW
		if GOAL_WOOD_LOOKAHEAD > effective_stock:
			crop_score += (GOAL_WOOD_LOOKAHEAD - effective_stock) / GOAL_WOOD_LOOKAHEAD
	elif NEEDS_ANY_CARROTS:
		wood_stock = num_items(ITEM_WOOD)
	if crop_score > best_even_score:
		best_even_score = crop_score
		if HAS_TREES_UNLOCK:
			best_even_crop = ENTITY_TREE
		else:
			best_odd_score = crop_score
			best_even_crop = ENTITY_BUSH
			best_odd_crop = best_even_crop
	if NEEDS_ANY_CARROTS:
		if wood_stock >= CARROT_SEED_WOOD_COST:
			if hay_stock >= CARROT_SEED_HAY_COST:
				effective_carrots = num_items(ITEM_CARROT) + PENDING_CARROT_RESERVE
				crop_score = 0
				if GOAL_CARROT_NOW > effective_carrots:
					crop_score = 11 - effective_carrots / GOAL_CARROT_NOW
				if GOAL_CARROT_LOOKAHEAD > effective_carrots:
					crop_score += (GOAL_CARROT_LOOKAHEAD - effective_carrots) / GOAL_CARROT_LOOKAHEAD
				if crop_score > best_even_score:
					best_even_crop = ENTITY_CARROT
				if crop_score > best_odd_score:
					best_odd_crop = ENTITY_CARROT
	return (best_even_crop, best_odd_crop)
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

def mz_w1d(start_tile, target_tile, start_depth, target_depth, has_shortcut_hubs, shortcut_hubs, base_start_node, base_target_node):
	walk_start_node = base_start_node
	walk_target_node = base_target_node
	base_depth_diff = start_depth - target_depth
	walk_depth_diff = base_depth_diff
	if has_shortcut_hubs:
		best_hub_steps = start_depth + target_depth
		found_shorter_hub = False
		if best_hub_steps > 1:
			for hub_tree in shortcut_hubs:
				hub_start_node = hub_tree[start_tile]
				hub_target_node = hub_tree[target_tile]
				unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, hub_start_depth, unused_passages = hub_start_node
				unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, hub_target_depth, unused_passages = hub_target_node
				hub_steps = hub_start_depth + hub_target_depth
				if hub_steps < best_hub_steps:
					best_hub_steps = hub_steps
					walk_depth_diff = hub_start_depth - hub_target_depth
					walk_start_node = hub_start_node
					walk_target_node = hub_target_node
					found_shorter_hub = True
		if found_shorter_hub:
			if base_depth_diff > 0:
				step_budget_left = best_hub_steps - base_depth_diff
			else:
				step_budget_left = best_hub_steps + base_depth_diff
			if step_budget_left >= 0:
				from_tile = start_tile
				to_tile = target_tile
				base_up_node = base_start_node
				base_down_node = base_target_node
				steps_up = []
				steps_down = None
				if base_depth_diff:
					if base_depth_diff > 0:
						for step_counter in range(base_depth_diff):
							base_up_node, step_to_parent, step_from_parent, from_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = base_up_node
							steps_up.append(step_to_parent)
					else:
						for step_counter in range(-base_depth_diff):
							base_down_node, step_to_parent, step_from_parent, to_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = base_down_node
							steps_down = (step_from_parent, steps_down)
				use_base_tree = from_tile == to_tile
				if not use_base_tree:
					if step_budget_left >= 2:
						for step_counter in range(step_budget_left // 2):
							base_up_node, step_to_parent, step_from_parent, from_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = base_up_node
							steps_up.append(step_to_parent)
							base_down_node, step_to_parent, step_from_parent, to_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = base_down_node
							steps_down = (step_from_parent, steps_down)
							if from_tile == to_tile:
								use_base_tree = True
								break
				if use_base_tree:
					for up_dir in steps_up:
						move(up_dir)
					while steps_down:
						down_dir, steps_down = steps_down
						move(down_dir)
					return
	steps_down = None
	from_tile = start_tile
	to_tile = target_tile
	if walk_depth_diff:
		if walk_depth_diff > 0:
			for step_counter in range(walk_depth_diff):
				walk_start_node, step_to_parent, step_from_parent, from_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = walk_start_node
				move(step_to_parent)
		else:
			for step_counter in range(-walk_depth_diff):
				walk_target_node, step_to_parent, step_from_parent, to_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = walk_target_node
				steps_down = (step_from_parent, steps_down)
	while from_tile != to_tile:
		walk_start_node, step_to_parent, step_from_parent, from_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = walk_start_node
		move(step_to_parent)
		walk_target_node, step_to_parent, step_from_parent, to_tile, unused_tile, unused_walls_a, unused_walls_b, unused_depth, unused_passages = walk_target_node
		steps_down = (step_from_parent, steps_down)
	while steps_down:
		down_dir, steps_down = steps_down
		move(down_dir)

def mz_serve_1d(gold_goal, gold_per_treasure, substance_cost, starting_gold):
	global MAZE_CURRENT_TILE
	maze_size = MAZE_SIZE
	base_parent_tree = MAZE_PARENT_DIR
	max_maze_gold = starting_gold + 300 * gold_per_treasure
	current_tile = MAZE_CURRENT_TILE
	treasures_remaining = (gold_goal - num_items(ITEM_GOLD) + gold_per_treasure - 1) // gold_per_treasure
	if treasures_remaining < 1:
		treasures_remaining = 1
	base_start_node = base_parent_tree[current_tile]
	unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, from_depth, unused_passages = base_start_node
	shortcut_hubs = []
	has_shortcut_hubs = False
	shortcut_hub_count = 0
	wall_dir_info = {North: (South, maze_size), East: (West, 1), South: (North, -maze_size), West: (East, -1)}
	wall_check_schedule = (0,0,0,0,0,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0)
	if treasures_remaining < 55:
		wall_check_schedule = wall_check_schedule[:treasures_remaining - 1]
	elif treasures_remaining > 55:
		wall_check_schedule = list(wall_check_schedule)
		for step_counter in range(treasures_remaining - 55):
			wall_check_schedule.append(0)
	for should_check_walls in wall_check_schedule:
		treasure_coords = measure()
		if not treasure_coords:
			MAZE_CURRENT_TILE = current_tile
			if num_items(ITEM_GOLD) >= gold_goal:
				return 0
			return 1
		treasure_x, treasure_y = treasure_coords
		treasure_tile = treasure_x + treasure_y * maze_size
		base_target_node = base_parent_tree[treasure_tile]
		unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, to_depth, unused_passages = base_target_node
		if should_check_walls:
			use_base_tree = False
			walk_start_node = base_start_node
			walk_target_node = base_target_node
			base_depth_diff = from_depth - to_depth
			walk_depth_diff = base_depth_diff
			if has_shortcut_hubs:
				best_hub_steps = from_depth + to_depth
				found_shorter_hub = False
				if best_hub_steps > 1:
					for hub_depths in shortcut_hubs:
						hub_start_node = hub_depths[current_tile]
						hub_target_node = hub_depths[treasure_tile]
						unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, hub_start_depth, unused_passages = hub_start_node
						unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, hub_target_depth, unused_passages = hub_target_node
						hub_steps = hub_start_depth + hub_target_depth
						if hub_steps < best_hub_steps:
							best_hub_steps = hub_steps
							walk_depth_diff = hub_start_depth - hub_target_depth
							walk_start_node = hub_start_node
							walk_target_node = hub_target_node
							found_shorter_hub = True
				if found_shorter_hub:
					if base_depth_diff > 0:
						step_budget_left = best_hub_steps - base_depth_diff
					else:
						step_budget_left = best_hub_steps + base_depth_diff
					if step_budget_left >= 0:
						from_tile = current_tile
						to_tile = treasure_tile
						base_up_node = base_start_node
						base_down_node = base_target_node
						steps_up = []
						steps_down = None
						if base_depth_diff:
							if base_depth_diff > 0:
								for step_counter in range(base_depth_diff):
									steps_up.append(base_up_node)
									base_up_node, step_to_parent, step_from_parent, from_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = base_up_node
							else:
								for step_counter in range(-base_depth_diff):
									steps_down = (base_down_node, steps_down)
									base_down_node, step_to_parent, step_from_parent, to_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = base_down_node
						if from_tile == to_tile:
							use_base_tree = True
						elif step_budget_left >= 2:
							for step_counter in range(step_budget_left // 2):
								steps_up.append(base_up_node)
								base_up_node, step_to_parent, step_from_parent, from_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = base_up_node
								steps_down = (base_down_node, steps_down)
								base_down_node, step_to_parent, step_from_parent, to_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = base_down_node
								if from_tile == to_tile:
									use_base_tree = True
									break
			opened_tiles = []
			reached_treasure_early = False
			if not use_base_tree:
				steps_down = None
				from_tile = current_tile
				to_tile = treasure_tile
				if walk_depth_diff:
					if walk_depth_diff > 0:
						for step_counter in range(walk_depth_diff):
							walk_start_node, step_to_parent, step_from_parent, from_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = walk_start_node
							move(step_to_parent)
							for wall_dir in parent_walls:
								if can_move(wall_dir):
									reached_treasure_early = mz_ph1d(from_tile, treasure_tile, parent_walls, base_parent_tree, opened_tiles, wall_dir_info)
									break
							if reached_treasure_early:
								break
					else:
						for step_counter in range(-walk_depth_diff):
							steps_down = (walk_target_node, steps_down)
							walk_target_node, step_to_parent, step_from_parent, to_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = walk_target_node
				if not reached_treasure_early:
					while from_tile != to_tile:
						walk_start_node, step_to_parent, step_from_parent, from_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages = walk_start_node
						move(step_to_parent)
						steps_down = (walk_target_node, steps_down)
						walk_target_node, target_up_dir, target_down_dir, to_tile, unused_target_tile, unused_target_parent_walls, unused_target_child_walls, unused_node_depth, unused_passages = walk_target_node
						for wall_dir in parent_walls:
							if can_move(wall_dir):
								if mz_ph1d(from_tile, treasure_tile, parent_walls, base_parent_tree, opened_tiles, wall_dir_info):
									reached_treasure_early = True
									from_tile = to_tile
								break
			else:
				for unpacked_parent_node, walk_dir, step_from_parent, current_tile, unused_tile, parent_walls, child_walls, unused_node_depth, unused_passages in steps_up:
					move(walk_dir)
					for wall_dir in parent_walls:
						if can_move(wall_dir):
							reached_treasure_early = mz_ph1d(current_tile, treasure_tile, parent_walls, base_parent_tree, opened_tiles, wall_dir_info)
							break
					if reached_treasure_early:
						break
			if not reached_treasure_early:
				while steps_down:
					down_node, steps_down = steps_down
					unpacked_parent_node, step_to_parent, walk_dir, down_parent_tile, current_tile, parent_walls, down_tile_walls, unused_node_depth, unused_passages = down_node
					move(walk_dir)
					for wall_dir in down_tile_walls:
						if can_move(wall_dir):
							if mz_ph1d(current_tile, treasure_tile, down_tile_walls, base_parent_tree, opened_tiles, wall_dir_info):
								steps_down = None
							break
			current_tile = treasure_tile
			if opened_tiles:
				for opened_tile in opened_tiles:
					if shortcut_hub_count < 10:
						shortcut_hub_count += 1
						unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, hub_root_walls, unused_root_depth, hub_root_passages = base_parent_tree[opened_tile]
						hub_root_node = (None, North, North, opened_tile, opened_tile, hub_root_walls, hub_root_walls, 0, hub_root_passages)
						new_hub_depths = {opened_tile: hub_root_node}
						search_queue = (hub_root_node, hub_root_passages, None)
						next_depth = 1
						while search_queue:
							next_search_queue = None
							while search_queue:
								queue_node, queue_passages, search_queue = search_queue
								unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, queue_tile, unused_parent_walls, unused_self_walls, unused_root_depth, unused_passages = queue_node
								for passage_back_dir, passage_forward_dir, neighbor_tile, source_walls, neighbor_walls, neighbor_passages in queue_passages:
									if neighbor_tile not in new_hub_depths:
										neighbor_node = (queue_node, passage_back_dir, passage_forward_dir, queue_tile, neighbor_tile, source_walls, neighbor_walls, next_depth, neighbor_passages)
										new_hub_depths[neighbor_tile] = neighbor_node
										next_search_queue = (neighbor_node, neighbor_passages, next_search_queue)
							search_queue = next_search_queue
							next_depth += 1
						shortcut_hubs.append(new_hub_depths)
						has_shortcut_hubs = True
		else:
			mz_w1d(current_tile, treasure_tile, from_depth, to_depth, has_shortcut_hubs, shortcut_hubs, base_start_node, base_target_node)
			current_tile = treasure_tile
		from_depth = to_depth
		base_start_node = base_target_node
		if not use_item(ITEM_WEIRD_SUBSTANCE, substance_cost):
			if mz_endh(max_maze_gold, substance_cost):
				MAZE_CURRENT_TILE = current_tile
				return 2
	treasure_coords = measure()
	if not treasure_coords:
		MAZE_CURRENT_TILE = current_tile
		if num_items(ITEM_GOLD) >= gold_goal:
			return 0
		return 1
	treasure_x, treasure_y = treasure_coords
	treasure_tile = treasure_x + treasure_y * maze_size
	base_target_node = base_parent_tree[treasure_tile]
	unused_parent_node, unused_up_dir, unused_down_dir, unused_parent_tile, unused_self_tile, unused_parent_walls, unused_self_walls, to_depth, unused_passages = base_target_node
	mz_w1d(current_tile, treasure_tile, from_depth, to_depth, has_shortcut_hubs, shortcut_hubs, base_start_node, base_target_node)
	if get_entity_type() == ENTITY_TREASURE:
		harvest()
	return 0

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

def mz_open_dirs(tile_index, candidate_dirs, walls_to_check, dir_info_map, open_neighbors, tile_neighbors):
	found_opening = False
	closed_walls = []
	for move_dir in candidate_dirs:
		if can_move(move_dir):
			found_opening = True
			dir_index, tile_offset, opposite_dir = dir_info_map[move_dir]
			neighbor_tile = tile_index + tile_offset
			tile_neighbors.append(neighbor_tile)
			if neighbor_tile in open_neighbors:
				open_neighbors[neighbor_tile].append(tile_index)
				if neighbor_tile in walls_to_check:
					neighbor_walls = walls_to_check[neighbor_tile]
					if neighbor_walls:
						if opposite_dir in neighbor_walls:
							neighbor_walls.remove(opposite_dir)
			else:
				open_neighbors[neighbor_tile] = [tile_index]
				if neighbor_tile not in MAZE_TILE_DEPTH:
					MAZE_TILE_DEPTH[neighbor_tile] = MAZE_TILE_DEPTH[tile_index] + 1
					MAZE_PARENT_DIR[neighbor_tile] = dir_index
				if tile_index in MAZE_SHORTEST_PATHS:
					path_forward, path_return, path_steps = MAZE_SHORTEST_PATHS[tile_index]
					if path_steps < MAZE_RACE_DISTANCE:
						MAZE_SHORTEST_PATHS[neighbor_tile] = (path_forward + [move_dir], (opposite_dir, tile_index, path_return), path_steps + 1)
		else:
			closed_walls.append(move_dir)
	walls_to_check[tile_index] = closed_walls
	return found_opening

def mz_try_cell(tile_index, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
	open_neighbors = MAZE_OPEN_NEIGHBORS
	tile_neighbors = open_neighbors[tile_index]
	tile_x = tile_index % maze_size
	closed_walls = []
	opened_dirs = None
	if tile_index < top_row_start:
		if (tile_index + maze_size) not in tile_neighbors:
			if can_move(North):
				opened_dirs = [North]
			else:
				closed_walls.append(North)
	if tile_x < max_tile_coord:
		if (tile_index + 1) not in tile_neighbors:
			if can_move(East):
				if opened_dirs:
					opened_dirs.append(East)
				else:
					opened_dirs = [East]
			else:
				closed_walls.append(East)
	if tile_index >= maze_size:
		if (tile_index - maze_size) not in tile_neighbors:
			if can_move(South):
				if opened_dirs:
					opened_dirs.append(South)
				else:
					opened_dirs = [South]
			else:
				closed_walls.append(South)
	if tile_x:
		if (tile_index - 1) not in tile_neighbors:
			if can_move(West):
				if opened_dirs:
					opened_dirs.append(West)
				else:
					opened_dirs = [West]
			else:
				closed_walls.append(West)
	if opened_dirs:
		mz_open_dirs(tile_index, opened_dirs + closed_walls, walls_to_check, dir_info_map, open_neighbors, tile_neighbors)
		return True
	walls_to_check[tile_index] = closed_walls
	return False


def mz_relax_bfs(changed_tiles, shortest_paths, max_race_steps, my_assigned_tiles, offset_to_dir_pair, my_fast_paths=None, nearby_race_paths=None):
	global MAZE_SHORTEST_PATHS
	global MAZE_HAS_SHORTCUT_WALL
	open_neighbors = MAZE_OPEN_NEIGHBORS
	my_tile_set = MAZE_TILE_OWNER
	maze_size = MAZE_SIZE
	allow_full_range = not MAZE_MAP_IS_COMPLETE and maze_size != 8
	race_step_limit = MAZE_RACE_DISTANCE
	has_fast_paths = my_fast_paths != None
	has_race_paths = nearby_race_paths != None
	search_queue = []
	for tile_index in changed_tiles:
		if tile_index in shortest_paths:
			tile_path, tile_return_path, tile_path_len = shortest_paths[tile_index]
			next_step_count = tile_path_len + 1
			prev_step_count = tile_path_len - 1
			for neighbor_tile in open_neighbors[tile_index]:
				should_update_neighbor = False
				if neighbor_tile not in shortest_paths:
					if allow_full_range or tile_path_len < max_race_steps:
						should_update_neighbor = True
				else:
					neighbor_forward_path, neighbor_return_path, neighbor_path_len = shortest_paths[neighbor_tile]
					if next_step_count < neighbor_path_len:
						should_update_neighbor = True
					elif neighbor_path_len < prev_step_count:
						forward_dir, reverse_dir = offset_to_dir_pair[tile_index - neighbor_tile]
						tile_path = neighbor_forward_path + [forward_dir]
						tile_return_path = (reverse_dir, neighbor_tile, neighbor_return_path)
						tile_path_len = neighbor_path_len + 1
						shortest_paths[tile_index] = (tile_path, tile_return_path, tile_path_len)
						next_step_count = tile_path_len + 1
						prev_step_count = neighbor_path_len
						if has_fast_paths:
							if tile_index in my_tile_set:
								if tile_path_len <= 11:
									my_fast_paths[(tile_index % maze_size, tile_index // maze_size)] = (tile_index, tile_path, tile_return_path)
							elif has_race_paths:
								if tile_path_len <= race_step_limit:
									nearby_race_paths[(tile_index % maze_size, tile_index // maze_size)] = tile_path
						search_queue.append(tile_index)
				if should_update_neighbor:
					forward_dir, reverse_dir = offset_to_dir_pair[neighbor_tile - tile_index]
					new_neighbor_path = tile_path + [forward_dir]
					new_neighbor_return = (reverse_dir, tile_index, tile_return_path)
					shortest_paths[neighbor_tile] = (new_neighbor_path, new_neighbor_return, next_step_count)
					if has_fast_paths:
						if neighbor_tile in my_tile_set:
							if tile_path_len < 11:
								my_fast_paths[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = (neighbor_tile, new_neighbor_path, new_neighbor_return)
						elif has_race_paths:
							if tile_path_len < race_step_limit:
								nearby_race_paths[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = new_neighbor_path
					search_queue.append(neighbor_tile)
	spotted_treasure = None
	check_treasure_now = True
	for tile_index in search_queue:
		if check_treasure_now:
			measured_treasure = measure()
			if measured_treasure in my_assigned_tiles:
				spotted_treasure = measured_treasure
				break
		check_treasure_now = not check_treasure_now
		current_path, current_return_path, current_path_len = shortest_paths[tile_index]
		next_path_len = current_path_len + 1
		for neighbor_tile in open_neighbors[tile_index]:
			if neighbor_tile not in shortest_paths:
				is_shorter_path = allow_full_range or next_path_len <= max_race_steps
			else:
				existing_forward_path, existing_return_path, existing_path_len = shortest_paths[neighbor_tile]
				is_shorter_path = next_path_len < existing_path_len
			if is_shorter_path:
				forward_dir, reverse_dir = offset_to_dir_pair[neighbor_tile - tile_index]
				new_neighbor_path = current_path + [forward_dir]
				new_neighbor_return = (reverse_dir, tile_index, current_return_path)
				shortest_paths[neighbor_tile] = (new_neighbor_path, new_neighbor_return, next_path_len)
				if has_fast_paths:
					if neighbor_tile in my_tile_set:
						if next_path_len <= 11:
							my_fast_paths[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = (neighbor_tile, new_neighbor_path, new_neighbor_return)
					elif has_race_paths:
						if next_path_len <= race_step_limit:
							nearby_race_paths[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = new_neighbor_path
				search_queue.append(neighbor_tile)
	MAZE_SHORTEST_PATHS = shortest_paths
	MAZE_HAS_SHORTCUT_WALL = True
	return spotted_treasure


def mz_walk_home(current_tile, waiting_tile, my_assigned_tiles, ignored_treasure):
	dir_offsets = DIR_TILE_INDEX_OFFSET
	all_dirs = ALL_DIRECTIONS
	opposite_dirs = OPPOSITE_DIRECTIONS
	parent_dirs = MAZE_PARENT_DIR
	tile_depths = MAZE_TILE_DEPTH
	from_tile = current_tile
	to_tile = waiting_tile
	depth_diff = tile_depths[from_tile] - tile_depths[to_tile]
	steps_down = None
	if depth_diff < 0:
		for step_idx in range(-depth_diff):
			dir_index = parent_dirs[to_tile]
			steps_down = (all_dirs[dir_index], to_tile, steps_down)
			to_tile -= dir_offsets[dir_index]
	if ignored_treasure == None:
		if depth_diff > 0:
			for step_idx in range(depth_diff):
				dir_index = parent_dirs[from_tile]
				move(opposite_dirs[dir_index])
				from_tile -= dir_offsets[dir_index]
				spotted_treasure = measure()
				if not spotted_treasure:
					return (from_tile, None)
				if spotted_treasure in my_assigned_tiles:
					return (from_tile, spotted_treasure)
		while from_tile != to_tile:
			dir_index = parent_dirs[from_tile]
			move(opposite_dirs[dir_index])
			from_tile -= dir_offsets[dir_index]
			spotted_treasure = measure()
			if not spotted_treasure:
				return (from_tile, None)
			if spotted_treasure in my_assigned_tiles:
				return (from_tile, spotted_treasure)
			dir_index = parent_dirs[to_tile]
			steps_down = (all_dirs[dir_index], to_tile, steps_down)
			to_tile -= dir_offsets[dir_index]
		while steps_down:
			step_dir, from_tile, steps_down = steps_down
			move(step_dir)
			spotted_treasure = measure()
			if not spotted_treasure:
				return (from_tile, None)
			if spotted_treasure in my_assigned_tiles:
				return (from_tile, spotted_treasure)
	else:
		ignored_treasure_set = {ignored_treasure: 1}
		if depth_diff > 0:
			for step_idx in range(depth_diff):
				dir_index = parent_dirs[from_tile]
				move(opposite_dirs[dir_index])
				from_tile -= dir_offsets[dir_index]
				spotted_treasure = measure()
				if spotted_treasure not in ignored_treasure_set:
					if not spotted_treasure:
						return (from_tile, None)
					if spotted_treasure in my_assigned_tiles:
						return (from_tile, spotted_treasure)
		while from_tile != to_tile:
			dir_index = parent_dirs[from_tile]
			move(opposite_dirs[dir_index])
			from_tile -= dir_offsets[dir_index]
			spotted_treasure = measure()
			if spotted_treasure not in ignored_treasure_set:
				if not spotted_treasure:
					return (from_tile, None)
				if spotted_treasure in my_assigned_tiles:
					return (from_tile, spotted_treasure)
			dir_index = parent_dirs[to_tile]
			steps_down = (all_dirs[dir_index], to_tile, steps_down)
			to_tile -= dir_offsets[dir_index]
		while steps_down:
			step_dir, from_tile, steps_down = steps_down
			move(step_dir)
			spotted_treasure = measure()
			if spotted_treasure not in ignored_treasure_set:
				if not spotted_treasure:
					return (from_tile, None)
				if spotted_treasure in my_assigned_tiles:
					return (from_tile, spotted_treasure)
	return (from_tile, None)


def mz_gprobe(current_tile, treasure_tile, treasure_coords, grid_steps, delta_x, delta_y, my_assigned_tiles, shortest_paths, dir_info_map, harvest_gold_threshold, gold_goal, max_maze_gold, substance_cost, pending_recalc_tiles):
	global MAZE_HAS_SHORTCUT_WALL
	maze_size = MAZE_SIZE
	dir_offsets = DIR_TILE_INDEX_OFFSET
	all_dirs = ALL_DIRECTIONS
	opposite_dirs = OPPOSITE_DIRECTIONS
	opposite_dir_index = OPPOSITE_DIR_INDEX
	open_neighbors = MAZE_OPEN_NEIGHBORS
	tile_depths = MAZE_TILE_DEPTH
	if delta_x >= 0:
		horizontal_dir = East
		reverse_horizontal_dir = West
		horizontal_tile_offset = 1
		horizontal_dir_index = 1
	else:
		delta_x = -delta_x
		horizontal_dir = West
		reverse_horizontal_dir = East
		horizontal_tile_offset = -1
		horizontal_dir_index = 3
	if delta_y >= 0:
		vertical_dir = North
		reverse_vertical_dir = South
		vertical_tile_offset = maze_size
		vertical_dir_index = 0
	else:
		delta_y = -delta_y
		vertical_dir = South
		reverse_vertical_dir = North
		vertical_tile_offset = -maze_size
		vertical_dir_index = 2
	probe_tile = current_tile
	taken_dir_indices = None
	was_aborted = False
	abort_treasure = None
	steps_remaining = grid_steps
	target_treasure_set = {treasure_coords: 1}
	while steps_remaining:
		if delta_x >= delta_y:
			if can_move(horizontal_dir):
				step_dir = horizontal_dir
				reverse_step_dir = reverse_horizontal_dir
				next_tile = probe_tile + horizontal_tile_offset
				step_dir_index = horizontal_dir_index
				delta_x -= 1
			elif delta_y:
				if can_move(vertical_dir):
					step_dir = vertical_dir
					reverse_step_dir = reverse_vertical_dir
					next_tile = probe_tile + vertical_tile_offset
					step_dir_index = vertical_dir_index
					delta_y -= 1
				else:
					break
			else:
				break
		else:
			if can_move(vertical_dir):
				step_dir = vertical_dir
				reverse_step_dir = reverse_vertical_dir
				next_tile = probe_tile + vertical_tile_offset
				step_dir_index = vertical_dir_index
				delta_y -= 1
			elif delta_x:
				if can_move(horizontal_dir):
					step_dir = horizontal_dir
					reverse_step_dir = reverse_horizontal_dir
					next_tile = probe_tile + horizontal_tile_offset
					step_dir_index = horizontal_dir_index
					delta_x -= 1
				else:
					break
			else:
				break
		if taken_dir_indices:
			measured_treasure = measure()
			if measured_treasure not in target_treasure_set:
				was_aborted = True
				abort_treasure = measured_treasure
				break
		move(step_dir)
		if probe_tile in open_neighbors:
			probe_tile_neighbors = open_neighbors[probe_tile]
			if next_tile not in probe_tile_neighbors:
				probe_tile_neighbors.append(next_tile)
				if probe_tile in shortest_paths:
					probe_path_or_prev, probe_return_path, probe_path_len = shortest_paths[probe_tile]
					next_probe_path_len = probe_path_len + 1
					if next_tile in shortest_paths:
						existing_forward_path, existing_return_path, existing_next_len = shortest_paths[next_tile]
						if next_probe_path_len < existing_next_len:
							shortest_paths[next_tile] = (probe_path_or_prev + [step_dir], (reverse_step_dir, probe_tile, probe_return_path), next_probe_path_len)
					else:
						shortest_paths[next_tile] = (probe_path_or_prev + [step_dir], (reverse_step_dir, probe_tile, probe_return_path), next_probe_path_len)
				if next_tile in open_neighbors:
					open_neighbors[next_tile].append(probe_tile)
				else:
					back_dir_index = opposite_dir_index[step_dir_index]
					next_tile_neighbors = [probe_tile]
					open_neighbors[next_tile] = next_tile_neighbors
					if next_tile not in tile_depths:
						tile_depths[next_tile] = tile_depths[probe_tile] + 1
						MAZE_PARENT_DIR[next_tile] = step_dir_index
					if next_tile in shortest_paths:
						next_tile_path, next_return_path, next_tile_path_len = shortest_paths[next_tile]
						branch_path_len = next_tile_path_len + 1
						if branch_path_len <= MAZE_RACE_DISTANCE:
							for branch_dir_index in (0, 1, 2, 3):
								if branch_dir_index != back_dir_index:
									branch_dir = all_dirs[branch_dir_index]
									if can_move(branch_dir):
										branch_tile = next_tile + dir_offsets[branch_dir_index]
										next_tile_neighbors.append(branch_tile)
										if branch_tile in open_neighbors:
											if next_tile not in open_neighbors[branch_tile]:
												open_neighbors[branch_tile].append(next_tile)
										else:
											open_neighbors[branch_tile] = [next_tile]
											if branch_tile not in tile_depths:
												tile_depths[branch_tile] = tile_depths[next_tile] + 1
												MAZE_PARENT_DIR[branch_tile] = branch_dir_index
										if branch_tile in shortest_paths:
											existing_forward_path, existing_return_path, existing_branch_len = shortest_paths[branch_tile]
											if branch_path_len < existing_branch_len:
												shortest_paths[branch_tile] = (next_tile_path + [branch_dir], (opposite_dirs[branch_dir_index], next_tile, next_return_path), branch_path_len)
										else:
											shortest_paths[branch_tile] = (next_tile_path + [branch_dir], (opposite_dirs[branch_dir_index], next_tile, next_return_path), branch_path_len)
							pending_recalc_tiles.append(next_tile)
				pending_recalc_tiles.append(probe_tile)
				MAZE_HAS_SHORTCUT_WALL = True
		taken_dir_indices = (reverse_step_dir, probe_tile, taken_dir_indices)
		probe_tile = next_tile
		steps_remaining -= 1
	if not steps_remaining:
		if num_items(ITEM_GOLD) >= harvest_gold_threshold:
			if can_harvest() and get_entity_type() == ENTITY_TREASURE:
				harvest()
			if num_items(ITEM_GOLD) >= gold_goal:
				return (treasure_tile, None, 0)
		if use_item(ITEM_WEIRD_SUBSTANCE, substance_cost):
			new_treasure = measure()
			if new_treasure in my_assigned_tiles:
				return (treasure_tile, new_treasure, 10)
		else:
			gold_before = num_items(ITEM_GOLD)
			if (gold_before >= max_maze_gold or num_items(ITEM_WEIRD_SUBSTANCE) < substance_cost) and can_harvest() and get_entity_type() == ENTITY_TREASURE:
				harvest()
				if num_items(ITEM_GOLD) > gold_before:
					return (treasure_tile, None, 2)
		return_status = 10
	elif taken_dir_indices:
		if was_aborted:
			if abort_treasure in my_assigned_tiles:
				return (probe_tile, abort_treasure, 11)
		return_status = 11
	else:
		return (probe_tile, None, -1)
	walls_to_check = MAZE_WALLS_TO_CHECK
	max_tile_coord = maze_size - 1
	top_row_start = maze_size * max_tile_coord
	while taken_dir_indices:
		reverse_step_dir, probe_path_or_prev, taken_dir_indices = taken_dir_indices
		measured_treasure = measure()
		if not measured_treasure:
			break
		if measured_treasure in my_assigned_tiles:
			return (probe_tile, measured_treasure, return_status)
		if probe_tile in open_neighbors:
			opened_wall_here = False
			if probe_tile in walls_to_check:
				tile_closed_walls = walls_to_check[probe_tile]
				for wall_dir in tile_closed_walls:
					if can_move(wall_dir):
						mz_open_dirs(probe_tile, tile_closed_walls, walls_to_check, dir_info_map, open_neighbors, open_neighbors[probe_tile])
						opened_wall_here = True
						break
			elif mz_try_cell(probe_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
				opened_wall_here = True
			if opened_wall_here:
				pending_recalc_tiles.append(probe_tile)
				MAZE_HAS_SHORTCUT_WALL = True
		move(reverse_step_dir)
		probe_tile = probe_path_or_prev
	if return_status == 10 or was_aborted:
		return (probe_tile, None, return_status)
	return (probe_tile, None, -1)


def mz_do_race(race_path_dirs, treasure_coords, substance_cost):
	race_aborted = False
	new_treasure_coords = None
	has_stepped = False
	target_treasure_set = {treasure_coords: 1}
	for step_dir in race_path_dirs:
		if has_stepped:
			measured_treasure = measure()
			if measured_treasure not in target_treasure_set:
				race_aborted = True
				new_treasure_coords = measured_treasure
				break
		move(step_dir)
		has_stepped = True
	if not race_aborted:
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

def mz_wh_prb(current_tile, return_path_steps, tracked_treasure, my_assigned_tiles, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
	open_neighbors = MAZE_OPEN_NEIGHBORS
	opened_wall_tiles = None
	if current_tile in walls_to_check:
		tile_closed_walls = walls_to_check[current_tile]
		for wall_dir in tile_closed_walls:
			if can_move(wall_dir):
				mz_open_dirs(current_tile, tile_closed_walls, walls_to_check, dir_info_map, open_neighbors, open_neighbors[current_tile])
				opened_wall_tiles = [current_tile]
				break
	elif mz_try_cell(current_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
		opened_wall_tiles = [current_tile]
	walk_interrupted = False
	spotted_own_treasure = None
	tracked_treasure_set = {tracked_treasure: 1}
	while return_path_steps:
		reverse_step_dir, current_tile, return_path_steps = return_path_steps
		move(reverse_step_dir)
		measured_treasure = measure()
		if measured_treasure not in tracked_treasure_set:
			if not measured_treasure:
				walk_interrupted = True
				break
			if measured_treasure in my_assigned_tiles:
				walk_interrupted = True
				spotted_own_treasure = measured_treasure
				break
			tracked_treasure = measured_treasure
			tracked_treasure_set = {tracked_treasure: 1}
		if current_tile in walls_to_check:
			tile_closed_walls = walls_to_check[current_tile]
			for wall_dir in tile_closed_walls:
				if can_move(wall_dir):
					mz_open_dirs(current_tile, tile_closed_walls, walls_to_check, dir_info_map, open_neighbors, open_neighbors[current_tile])
					if opened_wall_tiles == None:
						opened_wall_tiles = [current_tile]
					else:
						opened_wall_tiles.append(current_tile)
					break
		elif mz_try_cell(current_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
			if opened_wall_tiles == None:
				opened_wall_tiles = [current_tile]
			else:
				opened_wall_tiles.append(current_tile)
	return (current_tile, opened_wall_tiles, walk_interrupted, spotted_own_treasure)

def mz_wh_ab(current_tile, my_assigned_tiles, walls_to_check, dir_info_map, return_path_steps, maze_size, max_tile_coord, top_row_start):
	open_neighbors = MAZE_OPEN_NEIGHBORS
	opened_wall_tiles = None
	if current_tile in walls_to_check:
		tile_closed_walls = walls_to_check[current_tile]
		for wall_dir in tile_closed_walls:
			if can_move(wall_dir):
				mz_open_dirs(current_tile, tile_closed_walls, walls_to_check, dir_info_map, open_neighbors, open_neighbors[current_tile])
				opened_wall_tiles = [current_tile]
				break
	elif mz_try_cell(current_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
		opened_wall_tiles = [current_tile]
	spotted_own_treasure = None
	while return_path_steps:
		measured_treasure = measure()
		if not measured_treasure:
			break
		if measured_treasure in my_assigned_tiles:
			spotted_own_treasure = measured_treasure
			break
		reverse_step_dir, current_tile, return_path_steps = return_path_steps
		move(reverse_step_dir)
		if current_tile in walls_to_check:
			tile_closed_walls = walls_to_check[current_tile]
			for wall_dir in tile_closed_walls:
				if can_move(wall_dir):
					mz_open_dirs(current_tile, tile_closed_walls, walls_to_check, dir_info_map, open_neighbors, open_neighbors[current_tile])
					if opened_wall_tiles == None:
						opened_wall_tiles = [current_tile]
					else:
						opened_wall_tiles.append(current_tile)
					break
		elif mz_try_cell(current_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
			if opened_wall_tiles == None:
				opened_wall_tiles = [current_tile]
			else:
				opened_wall_tiles.append(current_tile)
	return (current_tile, opened_wall_tiles, spotted_own_treasure)

def mz_serve3(gold_goal, gold_per_treasure, substance_cost, starting_gold, use_waiting_tile):
	# 0: done, 1: the maze's uses are spent, 2: I harvested the spent maze, 3: megafarm split
	if not use_waiting_tile:
		return mz_serve_1d(gold_goal, gold_per_treasure, substance_cost, starting_gold)
	global MAZE_CURRENT_TILE
	global MAZE_PATHS_NEED_REBUILD
	global MAZE_SHORTEST_PATHS
	global MAZE_HAS_SHORTCUT_WALL
	global MAZE_WAITING_TILE
	maze_size = MAZE_SIZE
	max_tile_coord = maze_size - 1
	top_row_start = maze_size * max_tile_coord
	dir_offsets = DIR_TILE_INDEX_OFFSET
	all_dirs = ALL_DIRECTIONS
	opposite_dirs = OPPOSITE_DIRECTIONS
	opposite_dir_index = OPPOSITE_DIR_INDEX
	offset_to_dir = {maze_size: North, 1: East, -maze_size: South, -1: West}
	offset_to_dir_pair = {maze_size: (North, South), 1: (East, West), -maze_size: (South, North), -1: (West, East)}
	dir_info_map = {North: (0, maze_size, South), East: (1, 1, West), South: (2, -maze_size, North), West: (3, -1, East)}
	early_maze_cutoff = MAZE_START_TIME + MAZE_EARLY_WINDOW_SECS
	lost_fast_cutoff = MAZE_START_TIME + 3.5
	adopt_start_time = MAZE_START_TIME + 7.5
	my_tile_set = MAZE_TILE_OWNER
	tile_depths = MAZE_TILE_DEPTH
	shortest_paths = MAZE_SHORTEST_PATHS
	waiting_tile = MAZE_WAITING_TILE
	waiting_x = waiting_tile % maze_size
	waiting_y = waiting_tile // maze_size
	race_step_limit = MAZE_RACE_DISTANCE
	walls_to_check = MAZE_WALLS_TO_CHECK
	max_maze_gold = starting_gold + 300 * gold_per_treasure
	stop_gold_threshold = gold_goal
	if max_maze_gold + 1 < stop_gold_threshold:
		stop_gold_threshold = max_maze_gold + 1
	stay_gold_cutoff = stop_gold_threshold - 4 * gold_per_treasure
	current_tile = MAZE_CURRENT_TILE
	my_assigned_tiles = {}
	for owned_tile in my_tile_set:
		my_assigned_tiles[(owned_tile % maze_size, owned_tile // maze_size)] = owned_tile
	spotted_treasure = None
	treasure_coords = measure()
	if treasure_coords == None or not (treasure_coords in my_assigned_tiles):
		if current_tile != waiting_tile:
			current_tile, spotted_treasure = mz_walk_home(current_tile, waiting_tile, my_assigned_tiles, None)
	last_other_tile = -1
	treasure_seen_time = 0
	tile_to_adopt = -1
	probed_tile = -1
	pending_recalc_tiles = []
	rebuild_queue = None
	rebuild_queue_index = 0
	rebuild_paths = None
	rebuild_max_steps = race_step_limit
	is_8x8_maze = maze_size == 8
	is_16x16_maze = maze_size == 16
	harvest_gold_threshold = gold_goal - gold_per_treasure
	near_goal_gold = harvest_gold_threshold - 4 * gold_per_treasure
	harvest_check_gold = harvest_gold_threshold - 8 * gold_per_treasure
	current_gold = num_items(ITEM_GOLD)
	sector_min_x = 99
	sector_max_x = -1
	sector_min_y = 99
	sector_max_y = -1
	if MAZE_GRID_COLS > 0:
		my_sector_col = MAZE_MY_DRONE_ID % MAZE_GRID_COLS
		my_sector_row = MAZE_MY_DRONE_ID // MAZE_GRID_COLS
		sector_min_x = (my_sector_col * maze_size + MAZE_GRID_COLS - 1) // MAZE_GRID_COLS
		sector_max_x = ((my_sector_col + 1) * maze_size - 1) // MAZE_GRID_COLS
		sector_min_y = (my_sector_row * maze_size + MAZE_GRID_ROWS - 1) // MAZE_GRID_ROWS
		sector_max_y = ((my_sector_row + 1) * maze_size - 1) // MAZE_GRID_ROWS
	if is_8x8_maze:
		my_fast_paths = None
		nearby_race_paths = None
	else:
		my_fast_paths = {(waiting_x, waiting_y): (waiting_tile, [], None)}
		nearby_race_paths = {}
	race_stop_gold = near_goal_gold
	if max_maze_gold - 4 * gold_per_treasure < race_stop_gold:
		race_stop_gold = max_maze_gold - 4 * gold_per_treasure
	previous_other_treasure = None
	relax_max_steps = race_step_limit
	blind_walk_limit = 11
	if is_8x8_maze:
		relax_max_steps = 7
		blind_walk_limit = 9999
	can_recenter_home = len(my_tile_set) >= 4
	probe_at_waiting_tile = maze_size == 12 or is_16x16_maze
	recenter_gold_cutoff = gold_goal - 20 * gold_per_treasure
	watch_megafarm_upgrade = MAZE_KNOWN_MAX_DRONES > 0
	should_buy_megafarm = watch_megafarm_upgrade and MAZE_MIDRUN_BUY_GOLD > 0 and MAZE_MY_DRONE_ID == 0
	check_helper_spawn = False
	if is_8x8_maze:
		shortcut_hubs_8x8 = []
		pending_hub_tiles = []
		max_hub_count = 12
		next_hub_slot = 0
		hub_search_queue = None
		recenter_count = 0
		recenter_stage = 0
		recenter_search_queue = None
		best_waiting_tile = waiting_tile
		cached_parent_maps = {}
	else:
		if not watch_megafarm_upgrade and maze_size == 12 and max_drones() == 8 and len(my_tile_set) >= 24:
			check_helper_spawn = True
			spawn_check_deadline = get_time() + 0.5 + max(0, 60 - len(my_tile_set)) * 0.02
		recenter_count = 0
		recenter_stage = 0
		if MAZE_HAS_SHORTCUT_WALL and maze_size == 12 and len(my_tile_set) >= 6:
			recenter_stage = 1
		recenter_search_queue = None
		best_waiting_tile = waiting_tile
		cached_parent_maps = {}
	while True:
		if watch_megafarm_upgrade:
			if should_buy_megafarm:
				if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
					unlock(UNLOCK_MEGAFARM)
					log("MZ bought " + str(num_unlocked(UNLOCK_MEGAFARM)))
			if max_drones() > MAZE_KNOWN_MAX_DRONES:
				MAZE_CURRENT_TILE = current_tile
				return 3
		if spotted_treasure:
			treasure_coords = spotted_treasure
			spotted_treasure = None
		else:
			treasure_coords = measure()
			if not treasure_coords:
				MAZE_CURRENT_TILE = current_tile
				if num_items(ITEM_GOLD) >= gold_goal:
					return 0
				return 1
		# ULTRA-FAST PATH: t is in my own territory!
		treasure_x, treasure_y = treasure_coords
		treasure_tile = treasure_x + treasure_y * maze_size
		if treasure_tile in my_tile_set:
			while True:
				own_walk_aborted = False
				own_abort_treasure = None
				target_return_path = -1
				if current_tile == waiting_tile and treasure_tile in shortest_paths:
					path_steps_or_dir, target_return_path, direct_path_len = shortest_paths[treasure_tile]
					if direct_path_len <= blind_walk_limit:
						for move_dir in path_steps_or_dir:
							move(move_dir)
						current_tile = treasure_tile
					else:
						steps_until_recheck = 3
						target_treasure_set = {treasure_coords: 1}
						for move_dir in path_steps_or_dir:
							if not steps_until_recheck:
								steps_until_recheck = 3
								checked_treasure = measure()
								if checked_treasure not in target_treasure_set:
									own_walk_aborted = True
									own_abort_treasure = checked_treasure
									break
							move(move_dir)
							steps_until_recheck -= 1
						if own_walk_aborted:
							current_tile = get_pos_x() + get_pos_y() * maze_size
						else:
							current_tile = treasure_tile
				else:
					walked_via_cache = False
					if cached_parent_maps:
						if treasure_tile in cached_parent_maps:
							parent_map = cached_parent_maps[treasure_tile]
							if current_tile in parent_map:
								walked_via_cache = True
								trace_tile = current_tile
								while trace_tile != treasure_tile:
									parent_or_spotted = parent_map[trace_tile]
									move(offset_to_dir[parent_or_spotted - trace_tile])
									trace_tile = parent_or_spotted
								current_tile = treasure_tile
						if not walked_via_cache:
							if current_tile in cached_parent_maps:
								parent_map = cached_parent_maps[current_tile]
								if treasure_tile in parent_map:
									walked_via_cache = True
									reverse_steps = None
									trace_tile = treasure_tile
									while trace_tile != current_tile:
										parent_or_spotted = parent_map[trace_tile]
										reverse_steps = (offset_to_dir[trace_tile - parent_or_spotted], reverse_steps)
										trace_tile = parent_or_spotted
									while reverse_steps:
										popped_move_dir, reverse_steps = reverse_steps
										move(popped_move_dir)
									current_tile = treasure_tile
					if not walked_via_cache:
						if current_tile in shortest_paths and treasure_tile in shortest_paths:
							walk_path, current_return_path, walk_path_len = shortest_paths[current_tile]
							treasure_path, target_return_path, treasure_path_len = shortest_paths[treasure_tile]
							shared_prefix_len = 0
							if walk_path_len <= treasure_path_len:
								for move_dir in walk_path:
									if move_dir != treasure_path[shared_prefix_len]:
										break
									shared_prefix_len += 1
							else:
								for move_dir in treasure_path:
									if move_dir != walk_path[shared_prefix_len]:
										break
									shared_prefix_len += 1
							if shared_prefix_len:
								steps_via_waiting_tile = walk_path_len + treasure_path_len - shared_prefix_len - shared_prefix_len
							else:
								steps_via_waiting_tile = walk_path_len + treasure_path_len
							best_hub_depths = None
							if is_8x8_maze:
								if steps_via_waiting_tile > 3:
									if shortcut_hubs_8x8:
										best_hub_steps = steps_via_waiting_tile
										if current_tile in my_tile_set:
											for hub_depths, hub_parents in shortcut_hubs_8x8:
												hub_steps_from_cur = hub_depths[current_tile]
												hub_steps_to_target = hub_depths[treasure_tile]
												hub_steps = hub_steps_from_cur + hub_steps_to_target
												if hub_steps < best_hub_steps:
													best_hub_steps = hub_steps
													hub_depth_diff = hub_steps_from_cur - hub_steps_to_target
													best_hub_depths = hub_depths
													best_hub_parents = hub_parents
										else:
											for hub_depths, hub_parents in shortcut_hubs_8x8:
												if current_tile in hub_depths:
													hub_steps_from_cur = hub_depths[current_tile]
													hub_steps_to_target = hub_depths[treasure_tile]
													hub_steps = hub_steps_from_cur + hub_steps_to_target
													if hub_steps < best_hub_steps:
														best_hub_steps = hub_steps
														hub_depth_diff = hub_steps_from_cur - hub_steps_to_target
														best_hub_depths = hub_depths
														best_hub_parents = hub_parents
							if best_hub_depths:
								hub_from_tile = current_tile
								hub_to_tile = treasure_tile
								hub_steps_down = None
								if hub_depth_diff > 0:
									for step_idx in range(hub_depth_diff):
										parent_or_spotted = best_hub_parents[hub_from_tile]
										move(offset_to_dir[parent_or_spotted - hub_from_tile])
										hub_from_tile = parent_or_spotted
								elif hub_depth_diff < 0:
									for step_idx in range(-hub_depth_diff):
										parent_or_spotted = best_hub_parents[hub_to_tile]
										hub_steps_down = (offset_to_dir[hub_to_tile - parent_or_spotted], hub_steps_down)
										hub_to_tile = parent_or_spotted
								while hub_from_tile != hub_to_tile:
									parent_or_spotted = best_hub_parents[hub_from_tile]
									move(offset_to_dir[parent_or_spotted - hub_from_tile])
									hub_from_tile = parent_or_spotted
									parent_or_spotted = best_hub_parents[hub_to_tile]
									hub_steps_down = (offset_to_dir[hub_to_tile - parent_or_spotted], hub_steps_down)
									hub_to_tile = parent_or_spotted
								while hub_steps_down:
									popped_move_dir, hub_steps_down = hub_steps_down
									move(popped_move_dir)
								current_tile = treasure_tile
							else:
								if steps_via_waiting_tile <= blind_walk_limit:
									if shared_prefix_len < walk_path_len:
										return_path_cursor = current_return_path
										if shared_prefix_len:
											for step_idx in range(walk_path_len - shared_prefix_len):
												rescue_steps_capped, return_next_tile, return_path_cursor = return_path_cursor
												move(rescue_steps_capped)
										else:
											while return_path_cursor:
												rescue_steps_capped, return_next_tile, return_path_cursor = return_path_cursor
												move(rescue_steps_capped)
									if shared_prefix_len:
										for move_dir in treasure_path[shared_prefix_len:]:
											move(move_dir)
									else:
										for move_dir in treasure_path:
											move(move_dir)
									current_tile = treasure_tile
								else:
									steps_until_recheck = 3
									target_treasure_set = {treasure_coords: 1}
									return_path_cursor = current_return_path
									for step_idx in range(walk_path_len - shared_prefix_len):
										if not steps_until_recheck:
											steps_until_recheck = 3
											checked_treasure = measure()
											if checked_treasure not in target_treasure_set:
												own_walk_aborted = True
												own_abort_treasure = checked_treasure
												break
										rescue_steps_capped, return_next_tile, return_path_cursor = return_path_cursor
										move(rescue_steps_capped)
										steps_until_recheck -= 1
									if not own_walk_aborted:
										for move_dir in treasure_path[shared_prefix_len:]:
											if not steps_until_recheck:
												steps_until_recheck = 3
												checked_treasure = measure()
												if checked_treasure not in target_treasure_set:
													own_walk_aborted = True
													own_abort_treasure = checked_treasure
													break
											move(move_dir)
											steps_until_recheck -= 1
									if own_walk_aborted:
										current_tile = get_pos_x() + get_pos_y() * maze_size
									else:
										current_tile = treasure_tile
						else:
							mz_walk(current_tile, treasure_tile, 9999)
							current_tile = treasure_tile
				if own_walk_aborted:
					if own_abort_treasure in my_assigned_tiles:
						spotted_treasure = own_abort_treasure
					elif current_tile != waiting_tile and current_tile in shortest_paths:
						cursor_tile = current_tile
						unused_forward_path, return_path_cursor, unused_path_len = shortest_paths[current_tile]
						while return_path_cursor:
							checked_treasure = measure()
							if not checked_treasure:
								break
							if checked_treasure in my_assigned_tiles:
								spotted_treasure = checked_treasure
								break
							rescue_steps_capped, cursor_tile, return_path_cursor = return_path_cursor
							move(rescue_steps_capped)
						current_tile = cursor_tile
					break
				if current_gold >= harvest_check_gold:
					harvest_status = mz_try_harv(harvest_gold_threshold, gold_goal)
					if harvest_status < 2:
						if not harvest_status:
							return 0
						break
				if use_item(ITEM_WEIRD_SUBSTANCE, substance_cost):
					current_gold += gold_per_treasure
					previous_other_treasure = None
					last_other_tile = -1
					if watch_megafarm_upgrade:
						if should_buy_megafarm:
							if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
								unlock(UNLOCK_MEGAFARM)
								MAZE_CURRENT_TILE = current_tile
								return 3
						if max_drones() > MAZE_KNOWN_MAX_DRONES:
							MAZE_CURRENT_TILE = current_tile
							return 3
					next_treasure = measure()
					if next_treasure in my_assigned_tiles:
						opened_wall_here = False
						if treasure_tile in walls_to_check:
							target_closed_walls = walls_to_check[treasure_tile]
							for target_wall_dir in target_closed_walls:
								if can_move(target_wall_dir):
									mz_open_dirs(treasure_tile, target_closed_walls, walls_to_check, dir_info_map, MAZE_OPEN_NEIGHBORS, MAZE_OPEN_NEIGHBORS[treasure_tile])
									opened_wall_here = True
									break
						elif mz_try_cell(treasure_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
							opened_wall_here = True
						if opened_wall_here:
							pending_recalc_tiles.append(treasure_tile)
							if not recenter_stage and can_recenter_home:
								recenter_stage = 1
							if is_8x8_maze:
								pending_hub_tiles.append(treasure_tile)
							MAZE_HAS_SHORTCUT_WALL = True
						treasure_coords = next_treasure
						treasure_tile = my_assigned_tiles[next_treasure]
						continue
				else:
					next_treasure = -1
					if mz_endh(max_maze_gold, substance_cost):
						MAZE_CURRENT_TILE = current_tile
						return 2
				if target_return_path == -1 and treasure_tile in shortest_paths:
					unused_forward_path, target_return_path, unused_path_len = shortest_paths[treasure_tile]
				if target_return_path != -1:
					step_tile, opened_wall_tiles, walk_interrupted, walk_home_treasure = mz_wh_prb(treasure_tile, target_return_path, next_treasure, my_assigned_tiles, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start)
					if opened_wall_tiles:
						if not recenter_stage and can_recenter_home:
							recenter_stage = 1
						if is_8x8_maze:
							pending_hub_tiles.append(opened_wall_tiles[-1])
						if walk_interrupted or (measure() in my_assigned_tiles):
							pending_recalc_tiles += opened_wall_tiles
							MAZE_HAS_SHORTCUT_WALL = True
						else:
							walls_or_spotted = mz_relax_bfs(opened_wall_tiles, shortest_paths, relax_max_steps, my_assigned_tiles, offset_to_dir_pair, my_fast_paths, nearby_race_paths)
							if walls_or_spotted:
								pending_recalc_tiles += opened_wall_tiles
								spotted_treasure = walls_or_spotted
					current_tile = step_tile
					if walk_home_treasure:
						if not watch_megafarm_upgrade:
							treasure_coords = walk_home_treasure
							treasure_tile = my_assigned_tiles[walk_home_treasure]
							continue
						spotted_treasure = walk_home_treasure
				else:
					current_tile, parent_or_spotted = mz_walk_home(current_tile, waiting_tile, my_assigned_tiles, next_treasure)
					if parent_or_spotted != None:
						spotted_treasure = parent_or_spotted
				break
			continue
		# NON-OWN TREASURE PATH
		should_chase_treasure = False
		adjacent_dir_index = -1
		ran_fast_path = False
		ran_race_path = False
		check_fast_or_race = False
		if treasure_tile != last_other_tile:
			last_other_tile = treasure_tile
			probed_tile = -1
			last_other_coords = previous_other_treasure
			previous_other_treasure = treasure_coords
			current_gold = num_items(ITEM_GOLD)
			if current_gold >= stop_gold_threshold:
				if current_gold >= gold_goal:
					return 0
				if current_gold > max_maze_gold:
					MAZE_CURRENT_TILE = current_tile
					return 1
			treasure_seen_time = get_time()
			tile_offset = treasure_tile - current_tile
			if tile_offset in offset_to_dir:
				if tile_offset == maze_size:
					if can_move(North):
						adjacent_dir_index = 0
						should_chase_treasure = True
				elif tile_offset == -maze_size:
					if can_move(South):
						adjacent_dir_index = 2
						should_chase_treasure = True
				elif tile_offset == 1:
					if treasure_x > 0 and can_move(East):
						adjacent_dir_index = 1
						should_chase_treasure = True
				elif tile_offset == -1:
					if treasure_x < max_tile_coord and can_move(West):
						adjacent_dir_index = 3
						should_chase_treasure = True
			if not should_chase_treasure:
				if MAZE_PATHS_NEED_REBUILD:
					open_neighbors = MAZE_OPEN_NEIGHBORS
					if rebuild_queue == None:
						rebuild_max_steps = relax_max_steps
						if not MAZE_MAP_IS_COMPLETE and (not is_8x8_maze or len(my_tile_set) < MAZE_PRUNE_PATHS_MIN_TILES):
							rebuild_max_steps = 999
						rebuild_paths = {waiting_tile: ([], None, 0)}
						if not is_8x8_maze:
							rebuild_fast_paths = {(waiting_x, waiting_y): (waiting_tile, [], None)}
							rebuild_race_paths = {}
						rebuild_queue = [waiting_tile]
						rebuild_queue_index = 0
					rebuild_interrupted = False
					if rebuild_queue_index > 0:
						rebuild_queue = rebuild_queue[rebuild_queue_index:]
						rebuild_queue_index = 0
					poll_rebuild_now = True
					for step_tile in rebuild_queue:
						if poll_rebuild_now:
							rebuild_polled_treasure = measure()
							if rebuild_polled_treasure in my_assigned_tiles:
								spotted_treasure = rebuild_polled_treasure
								rebuild_interrupted = True
								break
						poll_rebuild_now = not poll_rebuild_now
						rebuild_queue_index += 1
						rebuild_tile_path, rebuild_return_path, rebuild_path_len = rebuild_paths[step_tile]
						rebuild_tile_neighbors = open_neighbors[step_tile]
						if step_tile in my_tile_set:
							if step_tile not in walls_to_check:
								if len(rebuild_tile_neighbors) == 4:
									walls_to_check[step_tile] = ()
								else:
									home_walls_to_check = []
									tile_x_or_path = step_tile % maze_size
									if step_tile < top_row_start:
										if (step_tile + maze_size) not in rebuild_tile_neighbors:
											home_walls_to_check.append(North)
									if tile_x_or_path < max_tile_coord:
										if (step_tile + 1) not in rebuild_tile_neighbors:
											home_walls_to_check.append(East)
									if step_tile >= maze_size:
										if (step_tile - maze_size) not in rebuild_tile_neighbors:
											home_walls_to_check.append(South)
									if tile_x_or_path:
										if (step_tile - 1) not in rebuild_tile_neighbors:
											home_walls_to_check.append(West)
									if home_walls_to_check:
										walls_to_check[step_tile] = home_walls_to_check
									else:
										walls_to_check[step_tile] = ()
								poll_rebuild_now = True
						elif rebuild_path_len >= rebuild_max_steps:
							continue
						next_search_path_len = rebuild_path_len + 1
						for neighbor_tile in rebuild_tile_neighbors:
							if neighbor_tile not in rebuild_paths:
								forward_step_dir, rescue_steps_capped = offset_to_dir_pair[neighbor_tile - step_tile]
								extended_path = rebuild_tile_path + [forward_step_dir]
								next_return_path = (rescue_steps_capped, step_tile, rebuild_return_path)
								rebuild_paths[neighbor_tile] = (extended_path, next_return_path, next_search_path_len)
								if not is_8x8_maze:
									if neighbor_tile in my_tile_set:
										if rebuild_path_len < 11:
											rebuild_fast_paths[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = (neighbor_tile, extended_path, next_return_path)
									elif rebuild_path_len < race_step_limit:
										rebuild_race_paths[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = extended_path
								rebuild_queue.append(neighbor_tile)
					if rebuild_interrupted:
						continue
					MAZE_PATHS_NEED_REBUILD = False
					MAZE_SHORTEST_PATHS = rebuild_paths
					shortest_paths = rebuild_paths
					if not is_8x8_maze:
						my_fast_paths = rebuild_fast_paths
						nearby_race_paths = rebuild_race_paths
					rebuild_queue = None
				if pending_recalc_tiles:
					walls_or_spotted = mz_relax_bfs(pending_recalc_tiles, shortest_paths, relax_max_steps, my_assigned_tiles, offset_to_dir_pair, my_fast_paths, nearby_race_paths)
					if walls_or_spotted != None:
						spotted_treasure = walls_or_spotted
						continue
					pending_recalc_tiles = []
				if current_tile == waiting_tile:
					if treasure_tile in shortest_paths:
						unused_forward_path, unused_return_path, path_len_to_treasure = shortest_paths[treasure_tile]
						if path_len_to_treasure <= race_step_limit:
							should_chase_treasure = True
						elif is_8x8_maze:
							if last_other_coords:
								if path_len_to_treasure <= 7:
									prev_treasure_x, prev_treasure_y = last_other_coords
									if path_len_to_treasure < abs(treasure_x - prev_treasure_x) + abs(treasure_y - prev_treasure_y):
										should_chase_treasure = True
					elif not MAZE_MAP_IS_COMPLETE:
						if not is_8x8_maze:
							probe_delta_x = treasure_x - waiting_x
							if probe_delta_x <= 4:
								if probe_delta_x >= -4:
									probe_delta_y = treasure_y - waiting_y
									if probe_delta_y <= 4:
										if probe_delta_y >= -4:
											probe_steps_x = probe_delta_x
											if probe_steps_x < 0:
												probe_steps_x = -probe_steps_x
											probe_steps_y = probe_delta_y
											if probe_steps_y < 0:
												probe_steps_y = -probe_steps_y
											probe_grid_steps = probe_steps_x + probe_steps_y
											if probe_grid_steps >= 2:
												if probe_grid_steps <= 4:
													probed_tile = treasure_tile
													current_tile, probe_spotted_treasure, probe_status = mz_gprobe(current_tile, treasure_tile, treasure_coords, probe_grid_steps, probe_delta_x, probe_delta_y, my_assigned_tiles, shortest_paths, dir_info_map, harvest_gold_threshold, gold_goal, max_maze_gold, substance_cost, pending_recalc_tiles)
													if probe_status == 0:
														return 0
													if probe_status == 2:
														MAZE_CURRENT_TILE = current_tile
														return 2
													if probe_status >= 10:
														if probe_status == 10:
															last_other_tile = -1
														spotted_treasure = probe_spotted_treasure
														continue
				if not should_chase_treasure:
					should_run_recenter = True
					if is_8x8_maze:
						if hub_search_queue or pending_hub_tiles:
							hub_open_neighbors = MAZE_OPEN_NEIGHBORS
							if not hub_search_queue:
								hub_seed_tile = pending_hub_tiles.pop()
								if hub_seed_tile in hub_open_neighbors:
									hub_root_tile = hub_seed_tile
									hub_search_depths = {hub_seed_tile: 0}
									hub_search_parents = {hub_seed_tile: -1}
									hub_search_queue = (hub_seed_tile, None)
									hub_search_index = 1
									hub_own_remaining = len(my_tile_set)
									if hub_seed_tile in my_tile_set:
										hub_own_remaining -= 1
							if hub_search_queue:
								hub_search_interrupted = False
								hub_watched_treasure = {treasure_coords: 1}
								while hub_search_queue:
									hub_polled_treasure = measure()
									if hub_polled_treasure not in hub_watched_treasure:
										spotted_treasure = hub_polled_treasure
										hub_search_interrupted = True
										break
									hub_next_frontier = None
									while hub_search_queue:
										hub_search_tile, hub_search_queue = hub_search_queue
										for hub_neighbor_tile in hub_open_neighbors[hub_search_tile]:
											if hub_neighbor_tile not in hub_search_depths:
												hub_search_depths[hub_neighbor_tile] = hub_search_index
												hub_search_parents[hub_neighbor_tile] = hub_search_tile
												hub_next_frontier = (hub_neighbor_tile, hub_next_frontier)
												if hub_neighbor_tile in my_tile_set:
													hub_own_remaining -= 1
									if not hub_own_remaining:
										break
									hub_search_queue = hub_next_frontier
									hub_search_index += 1
								if hub_search_interrupted:
									continue
								else:
									cached_parent_maps[hub_root_tile] = hub_search_parents
									if not hub_own_remaining:
										if len(shortcut_hubs_8x8) < max_hub_count:
											shortcut_hubs_8x8.append((hub_search_depths, hub_search_parents))
										else:
											shortcut_hubs_8x8[next_hub_slot] = (hub_search_depths, hub_search_parents)
											next_hub_slot = (next_hub_slot + 1) % max_hub_count
									hub_search_queue = None
						if hub_search_queue or pending_hub_tiles:
							should_run_recenter = False
					if should_run_recenter:
						if check_helper_spawn:
							if num_drones() >= 8:
								check_helper_spawn = False
							elif get_time() >= spawn_check_deadline:
								MAZE_CURRENT_TILE = current_tile
								return 4
						if recenter_stage:
							if current_tile == waiting_tile:
								if recenter_stage < 2:
									if current_gold >= recenter_gold_cutoff:
										recenter_stage = 0
								if recenter_stage == 1:
									recenter_neighbors = MAZE_OPEN_NEIGHBORS
									current_home_steps_sum = 0
									all_own_have_paths = True
									recenter_candidates = []
									two_way_candidates = []
									for candidate_tile in my_tile_set:
										if candidate_tile in shortest_paths:
											unused_forward_path, unused_return_path, owned_tile_steps = shortest_paths[candidate_tile]
											current_home_steps_sum += owned_tile_steps
											if candidate_tile != waiting_tile:
												neighbor_count = len(recenter_neighbors[candidate_tile])
												if neighbor_count >= 3:
													recenter_candidates.append(candidate_tile)
												elif neighbor_count == 2:
													two_way_candidates.append(candidate_tile)
										else:
											all_own_have_paths = False
											break
									if all_own_have_paths:
										if two_way_candidates:
											recenter_candidates += two_way_candidates
										candidate_index = 0
										recenter_search_queue = None
										best_waiting_tile = waiting_tile
										best_steps_sum = current_home_steps_sum
										recenter_stage = 2
									else:
										recenter_stage = 0
								if recenter_stage == 2:
									recenter_neighbors = MAZE_OPEN_NEIGHBORS
									recenter_interrupted = False
									recenter_treasure_moved = False
									other_owned_count = len(my_tile_set) - 1
									recenter_candidate_count = len(recenter_candidates)
									target_treasure_set = {treasure_coords: 1}
									can_continue_recenter = not is_8x8_maze and MAZE_MAP_IS_COMPLETE and not watch_megafarm_upgrade and not check_helper_spawn
									while candidate_index < recenter_candidate_count:
										candidate_pruned = False
										if not recenter_search_queue:
											eval_home_tile = recenter_candidates[candidate_index]
											eval_parents = {eval_home_tile: 0}
											eval_steps_lower_bound = other_owned_count
											eval_own_remaining = other_owned_count
											if eval_steps_lower_bound >= best_steps_sum:
												candidate_pruned = True
											elif is_8x8_maze:
												recenter_search_queue = None
												for recenter_neighbor in recenter_neighbors[eval_home_tile]:
													eval_parents[recenter_neighbor] = eval_home_tile
													recenter_search_queue = (recenter_neighbor, recenter_search_queue)
													if recenter_neighbor in my_tile_set:
														eval_own_remaining -= 1
												if eval_own_remaining:
													eval_steps_lower_bound += eval_own_remaining
													if eval_steps_lower_bound >= best_steps_sum:
														candidate_pruned = True
												else:
													recenter_search_queue = None
												eval_next_frontier = None
											else:
												recenter_search_queue = (eval_home_tile, None)
												eval_next_frontier = None
										if not candidate_pruned:
											if is_8x8_maze:
												while recenter_search_queue:
													recenter_polled_treasure = measure()
													if recenter_polled_treasure not in target_treasure_set:
														spotted_treasure = recenter_polled_treasure
														recenter_interrupted = True
														break
													while recenter_search_queue:
														cursor_tile, recenter_search_queue = recenter_search_queue
														for recenter_neighbor in recenter_neighbors[cursor_tile]:
															if recenter_neighbor not in eval_parents:
																eval_parents[recenter_neighbor] = cursor_tile
																eval_next_frontier = (recenter_neighbor, eval_next_frontier)
																if recenter_neighbor in my_tile_set:
																	eval_own_remaining -= 1
																	if not eval_own_remaining:
																		recenter_search_queue = None
																		break
													if not eval_own_remaining:
														break
													eval_steps_lower_bound += eval_own_remaining
													if eval_steps_lower_bound >= best_steps_sum:
														candidate_pruned = True
														break
													recenter_search_queue = eval_next_frontier
													eval_next_frontier = None
											else:
												while recenter_search_queue:
													while recenter_search_queue:
														recenter_polled_treasure = measure()
														if recenter_polled_treasure not in target_treasure_set:
															if can_continue_recenter and recenter_polled_treasure and recenter_polled_treasure not in my_assigned_tiles and recenter_polled_treasure not in nearby_race_paths:
																treasure_coords = recenter_polled_treasure
																target_treasure_set = {recenter_polled_treasure: 1}
																recenter_treasure_moved = True
															else:
																spotted_treasure = recenter_polled_treasure
																recenter_interrupted = True
																break
														cursor_tile, recenter_search_queue = recenter_search_queue
														for recenter_neighbor in recenter_neighbors[cursor_tile]:
															if recenter_neighbor not in eval_parents:
																eval_parents[recenter_neighbor] = cursor_tile
																eval_next_frontier = (recenter_neighbor, eval_next_frontier)
																if recenter_neighbor in my_tile_set:
																	eval_own_remaining -= 1
													if recenter_interrupted:
														break
													if not eval_own_remaining:
														break
													eval_steps_lower_bound += eval_own_remaining
													if eval_steps_lower_bound >= best_steps_sum:
														candidate_pruned = True
														break
													recenter_search_queue = eval_next_frontier
													eval_next_frontier = None
											if recenter_interrupted:
												break
										cached_parent_maps[eval_home_tile] = eval_parents
										if not candidate_pruned:
											if not eval_own_remaining:
												if eval_steps_lower_bound < best_steps_sum:
													best_steps_sum = eval_steps_lower_bound
													best_waiting_tile = eval_home_tile
										recenter_search_queue = None
										candidate_index += 1
									if recenter_interrupted:
										continue
									if recenter_treasure_moved:
										spotted_treasure = treasure_coords
										continue
									min_recenter_gain = len(my_tile_set) // 5
									if not is_8x8_maze:
										min_recenter_gain = len(my_tile_set) // 10
									if min_recenter_gain < 1:
										min_recenter_gain = 1
									if best_waiting_tile != waiting_tile and best_waiting_tile in shortest_paths and current_home_steps_sum - best_steps_sum >= min_recenter_gain:
										new_home_paths = {best_waiting_tile: ([], None, 0)}
										if not is_8x8_maze:
											new_home_fast_paths = {(best_waiting_tile % maze_size, best_waiting_tile // maze_size): (best_waiting_tile, [], None)}
											new_home_race_paths = {}
										new_home_search_queue = [best_waiting_tile]
										new_home_search_index = 0
										recenter_stage = 3
									else:
										recenter_stage = 0
								if recenter_stage == 3:
									recenter_neighbors = MAZE_OPEN_NEIGHBORS
									new_home_max_steps = relax_max_steps
									if not MAZE_MAP_IS_COMPLETE and (not is_8x8_maze or len(my_tile_set) < MAZE_PRUNE_PATHS_MIN_TILES):
										new_home_max_steps = 999
									recenter_interrupted = False
									recenter_treasure_moved = False
									if new_home_search_index:
										new_home_search_queue = new_home_search_queue[new_home_search_index:]
										new_home_search_index = 0
									poll_new_home_now = True
									target_treasure_set = {treasure_coords: 1}
									for cursor_tile in new_home_search_queue:
										if poll_new_home_now:
											recenter_polled_treasure = measure()
											if recenter_polled_treasure not in target_treasure_set:
												spotted_treasure = recenter_polled_treasure
												recenter_interrupted = True
												break
										poll_new_home_now = not poll_new_home_now
										new_home_search_index += 1
										new_home_tile_path, race_return_tile, rebuild_path_len = new_home_paths[cursor_tile]
										if rebuild_path_len >= new_home_max_steps:
											if cursor_tile not in my_tile_set:
												continue
										next_search_path_len = rebuild_path_len + 1
										for recenter_neighbor in recenter_neighbors[cursor_tile]:
											if recenter_neighbor not in new_home_paths:
												forward_step_dir, rescue_steps_capped = offset_to_dir_pair[recenter_neighbor - cursor_tile]
												extended_path = new_home_tile_path + [forward_step_dir]
												next_return_path = (rescue_steps_capped, cursor_tile, race_return_tile)
												new_home_paths[recenter_neighbor] = (extended_path, next_return_path, next_search_path_len)
												if not is_8x8_maze:
													if recenter_neighbor in my_tile_set:
														if rebuild_path_len < 11:
															new_home_fast_paths[(recenter_neighbor % maze_size, recenter_neighbor // maze_size)] = (recenter_neighbor, extended_path, next_return_path)
													elif rebuild_path_len < race_step_limit:
														new_home_race_paths[(recenter_neighbor % maze_size, recenter_neighbor // maze_size)] = extended_path
												new_home_search_queue.append(recenter_neighbor)
									if recenter_interrupted:
										continue
									if recenter_treasure_moved:
										spotted_treasure = treasure_coords
										continue
									recenter_stage = 4
								if recenter_stage == 4:
									if best_waiting_tile in shortest_paths and measure() == treasure_coords:
										walk_to_new_home, new_home_return_path, new_home_walk_len = shortest_paths[best_waiting_tile]
										move_home_aborted = False
										for move_dir in walk_to_new_home:
											move(move_dir)
											checked_treasure = measure()
											if checked_treasure == None or checked_treasure in my_assigned_tiles:
												if checked_treasure in my_assigned_tiles:
													spotted_treasure = checked_treasure
												move_home_aborted = True
												break
											if watch_megafarm_upgrade and max_drones() > MAZE_KNOWN_MAX_DRONES:
												move_home_aborted = True
												break
										if move_home_aborted:
											current_tile = get_pos_x() + get_pos_y() * maze_size
										else:
											current_tile = best_waiting_tile
										waiting_tile = best_waiting_tile
										waiting_x = waiting_tile % maze_size
										waiting_y = waiting_tile // maze_size
										MAZE_WAITING_TILE = waiting_tile
										shortest_paths = new_home_paths
										MAZE_SHORTEST_PATHS = shortest_paths
										if not is_8x8_maze:
											my_fast_paths = new_home_fast_paths
											nearby_race_paths = new_home_race_paths
										recenter_stage = 0
										recenter_count += 1
										if recenter_count >= 12:
											can_recenter_home = False
										continue
									elif not (best_waiting_tile in shortest_paths):
										recenter_stage = 0

					if probe_at_waiting_tile:
						if current_tile == waiting_tile:
							if not MAZE_PATHS_NEED_REBUILD:
								if not pending_recalc_tiles:
									home_wall_opened = False
									if waiting_tile in walls_to_check:
										home_closed_walls = walls_to_check[waiting_tile]
										for home_wall_dir in home_closed_walls:
											if can_move(home_wall_dir):
												mz_open_dirs(waiting_tile, home_closed_walls, walls_to_check, dir_info_map, MAZE_OPEN_NEIGHBORS, MAZE_OPEN_NEIGHBORS[waiting_tile])
												home_wall_opened = True
												break
									elif mz_try_cell(waiting_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
										home_wall_opened = True
									if home_wall_opened:
										if not recenter_stage and can_recenter_home:
											recenter_stage = 1
										walls_or_spotted = mz_relax_bfs([waiting_tile], shortest_paths, race_step_limit, my_assigned_tiles, offset_to_dir_pair, my_fast_paths, nearby_race_paths)
										if walls_or_spotted != None:
											pending_recalc_tiles.append(waiting_tile)
											spotted_treasure = walls_or_spotted
											continue
		if not should_chase_treasure:
			if MAZE_MAP_IS_COMPLETE:
				waited_treasure = treasure_coords
				watched_treasure_set = {waited_treasure: 1}
				if watch_megafarm_upgrade:
					treasure_coords = measure()
					if should_buy_megafarm:
						while num_items(ITEM_GOLD) < MAZE_MIDRUN_BUY_GOLD:
							if treasure_coords not in watched_treasure_set:
								break
							treasure_coords = measure()
							if treasure_coords not in watched_treasure_set:
								break
							treasure_coords = measure()
						if num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
							unlock(UNLOCK_MEGAFARM)
							MAZE_CURRENT_TILE = current_tile
							return 3
					else:
						while max_drones() <= MAZE_KNOWN_MAX_DRONES:
							if treasure_coords not in watched_treasure_set:
								break
							treasure_coords = measure()
							if treasure_coords not in watched_treasure_set:
								break
							treasure_coords = measure()
						if max_drones() > MAZE_KNOWN_MAX_DRONES:
							MAZE_CURRENT_TILE = current_tile
							return 3
					if current_tile == waiting_tile:
						check_fast_or_race = True
					else:
						spotted_treasure = treasure_coords
						continue
				elif current_tile == waiting_tile:
					if is_8x8_maze:
						treasure_coords = measure()
						while treasure_coords in watched_treasure_set:
							treasure_coords = measure()
						if treasure_coords in my_assigned_tiles:
							own_treasure_tile = my_assigned_tiles[treasure_coords]
							if own_treasure_tile in shortest_paths:
								treasure_tile = own_treasure_tile
								fast_path_dirs, fast_return_path, fast_path_len = shortest_paths[own_treasure_tile]
								for move_dir in fast_path_dirs:
									move(move_dir)
								if current_gold >= near_goal_gold:
									harvest_status = mz_try_harv(harvest_gold_threshold, gold_goal)
									if harvest_status < 2:
										current_tile = treasure_tile
										if not harvest_status:
											return 0
										continue
								fast_used_substance = use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
								ran_fast_path = True
							else:
								spotted_treasure = treasure_coords
								continue
						else:
							spotted_treasure = treasure_coords
							continue
					else:
						can_stay_polling = False
						if not check_helper_spawn:
							if not MAZE_PATHS_NEED_REBUILD:
								if not pending_recalc_tiles:
									if not recenter_stage:
										if waiting_tile in walls_to_check:
											home_watch_walls = walls_to_check[waiting_tile]
											can_stay_polling = True
						treasure_coords = measure()
						while True:
							while treasure_coords in watched_treasure_set:
								treasure_coords = measure()
							if treasure_coords in my_fast_paths:
								treasure_tile, fast_path_dirs, fast_return_path = my_fast_paths[treasure_coords]
								for move_dir in fast_path_dirs:
									move(move_dir)
								if current_gold >= near_goal_gold:
									harvest_status = mz_try_harv(harvest_gold_threshold, gold_goal)
									if harvest_status < 2:
										current_tile = treasure_tile
										if not harvest_status:
											return 0
										break
								fast_used_substance = use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
								ran_fast_path = True
								break
							if treasure_coords in nearby_race_paths:
								if current_gold < race_stop_gold:
									race_aborted, race_new_treasure, race_used_substance = mz_do_race(nearby_race_paths[treasure_coords], treasure_coords, substance_cost)
									ran_race_path = True
									break
							if can_stay_polling:
								if treasure_coords:
									if treasure_coords not in my_assigned_tiles:
										current_gold += gold_per_treasure
										if current_gold < stay_gold_cutoff:
											home_wall_broke = False
											for wall_dir in home_watch_walls:
												if can_move(wall_dir):
													home_wall_broke = True
													break
											if not home_wall_broke:
												watched_treasure_set = {treasure_coords: 1}
												treasure_coords = measure()
												continue
							spotted_treasure = treasure_coords
							break
						if not ran_fast_path:
							if not ran_race_path:
								continue
				else:
					treasure_coords = measure()
					while treasure_coords in watched_treasure_set:
						treasure_coords = measure()
					spotted_treasure = treasure_coords
					continue
			elif treasure_tile in tile_depths:
				wait_deadline = treasure_seen_time + MAZE_RESCUE_WAIT_SECS
				is_early_maze = treasure_seen_time < early_maze_cutoff
				is_quick_rescue = False
				if not is_8x8_maze and current_tile == waiting_tile and treasure_tile in shortest_paths and probed_tile != treasure_tile:
					unused_forward_path, unused_return_path, rescue_path_len = shortest_paths[treasure_tile]
					if rescue_path_len <= race_step_limit + 7:
						quick_rescue_base_secs = 0.18
						if is_16x16_maze:
							quick_rescue_base_secs = 0.16
						elif watch_megafarm_upgrade:
							quick_rescue_base_secs = 0.28
						quick_rescue_deadline = treasure_seen_time + quick_rescue_base_secs + 0.03 * (rescue_path_len - race_step_limit)
						if quick_rescue_deadline < wait_deadline:
							wait_deadline = quick_rescue_deadline
							is_quick_rescue = True
				if is_early_maze:
					wait_deadline = treasure_seen_time + MAZE_EARLY_RESCUE_SECS
				elif is_16x16_maze and not is_quick_rescue:
					if treasure_tile in shortest_paths:
						unused_forward_path, unused_return_path, rescue_steps_capped = shortest_paths[treasure_tile]
					else:
						rescue_steps_capped = abs(current_tile % maze_size - treasure_x) + abs(current_tile // maze_size - treasure_y)
					if rescue_steps_capped > 12:
						rescue_steps_capped = 12
					wait_deadline = treasure_seen_time + 0.55 + 0.04 * rescue_steps_capped
				waited_treasure = treasure_coords
				watched_treasure_set = {waited_treasure: 1}
				if watch_megafarm_upgrade:
					if mz_wait_md(watched_treasure_set, wait_deadline, should_buy_megafarm, current_tile):
						return 3
					should_chase_treasure = measure() in watched_treasure_set
					if should_chase_treasure and not is_quick_rescue and MAZE_ADOPT_NEIGHBOR_STEPS > 0 and not is_early_maze and (not is_16x16_maze or treasure_seen_time >= adopt_start_time) and treasure_tile in MAZE_OPEN_NEIGHBORS:
						tile_to_adopt = treasure_tile
				elif current_tile == waiting_tile:
					treasure_changed = False
					treasure_coords = measure()
					while True:
						if treasure_coords not in watched_treasure_set:
							treasure_changed = True
							break
						treasure_coords = measure()
						if treasure_coords not in watched_treasure_set:
							treasure_changed = True
							break
						treasure_coords = measure()
						if treasure_coords not in watched_treasure_set:
							treasure_changed = True
							break
						treasure_coords = measure()
						if treasure_coords not in watched_treasure_set:
							treasure_changed = True
							break
						if get_time() >= wait_deadline:
							break
						treasure_coords = measure()
					if treasure_changed:
						if not is_8x8_maze:
							check_fast_or_race = True
						else:
							spotted_treasure = treasure_coords
							continue
					else:
						should_chase_treasure = True
						if not is_quick_rescue and MAZE_ADOPT_NEIGHBOR_STEPS > 0 and not is_early_maze and (not is_16x16_maze or treasure_seen_time >= adopt_start_time) and treasure_tile in MAZE_OPEN_NEIGHBORS:
							tile_to_adopt = treasure_tile
				else:
					while measure() in watched_treasure_set and get_time() < wait_deadline:
						continue
					should_chase_treasure = measure() in watched_treasure_set
					if should_chase_treasure and not is_quick_rescue and MAZE_ADOPT_NEIGHBOR_STEPS > 0 and not is_early_maze and (not is_16x16_maze or treasure_seen_time >= adopt_start_time) and treasure_tile in MAZE_OPEN_NEIGHBORS:
						tile_to_adopt = treasure_tile
			else:
				should_seek_lost = False
				treasure_in_sector = False
				if MAZE_LOST_WAIT_SECS > 0:
					if sector_min_x <= treasure_x <= sector_max_x:
						if sector_min_y <= treasure_y <= sector_max_y:
							treasure_in_sector = True
							should_seek_lost = True
					if not should_seek_lost:
						if is_16x16_maze:
							if treasure_seen_time >= lost_fast_cutoff:
								if (treasure_tile + maze_size) in tile_depths:
									should_seek_lost = True
								elif (treasure_tile - maze_size) in tile_depths:
									should_seek_lost = True
								elif treasure_x < max_tile_coord:
									if (treasure_tile + 1) in tile_depths:
										should_seek_lost = True
								if not should_seek_lost:
									if treasure_x:
										if (treasure_tile - 1) in tile_depths:
											should_seek_lost = True
				if should_seek_lost:
					lost_wait_secs = MAZE_LOST_WAIT_SECS
					if is_16x16_maze and treasure_seen_time >= lost_fast_cutoff:
						if treasure_in_sector:
							lost_wait_secs = 0.65
						else:
							lost_wait_secs = 1.1
					wait_deadline = treasure_seen_time + lost_wait_secs
					waited_treasure = treasure_coords
					watched_treasure_set = {waited_treasure: 1}
					start_lost_seek = False
					if watch_megafarm_upgrade:
						if mz_wait_md(watched_treasure_set, wait_deadline, should_buy_megafarm, current_tile):
							return 3
						start_lost_seek = measure() in watched_treasure_set
					elif current_tile == waiting_tile:
						treasure_changed = False
						treasure_coords = measure()
						while True:
							if treasure_coords not in watched_treasure_set:
								treasure_changed = True
								break
							treasure_coords = measure()
							if treasure_coords not in watched_treasure_set:
								treasure_changed = True
								break
							treasure_coords = measure()
							if treasure_coords not in watched_treasure_set:
								treasure_changed = True
								break
							treasure_coords = measure()
							if treasure_coords not in watched_treasure_set:
								treasure_changed = True
								break
							if get_time() >= wait_deadline:
								break
							treasure_coords = measure()
						if treasure_changed:
							if not is_8x8_maze:
								check_fast_or_race = True
							else:
								spotted_treasure = treasure_coords
								continue
						else:
							start_lost_seek = True
					else:
						while measure() in watched_treasure_set and get_time() < wait_deadline:
							continue
						start_lost_seek = measure() in watched_treasure_set
					if start_lost_seek:
						approach_steps = None
						used_tree_walk = False
						nearest_known_tile = current_tile
						if is_16x16_maze:
							nearest_known_steps = abs(current_tile % maze_size - treasure_x) + abs(current_tile // maze_size - treasure_y)
							for known_tile in tile_depths:
								known_tile_steps = abs(known_tile % maze_size - treasure_x) + abs(known_tile // maze_size - treasure_y)
								if known_tile_steps < nearest_known_steps:
									nearest_known_steps = known_tile_steps
									nearest_known_tile = known_tile
									if nearest_known_steps == 1:
										break
							if nearest_known_tile != current_tile:
								if current_tile == waiting_tile and nearest_known_tile in shortest_paths:
									approach_steps = None
									reverse_dir_map = {North: South, East: West, South: North, West: East}
									nearest_forward_path, nearest_return_path, nearest_path_len = shortest_paths[nearest_known_tile]
									for path_steps_or_dir in nearest_forward_path:
										if measure() not in watched_treasure_set:
											break
										move(path_steps_or_dir)
										approach_steps = (reverse_dir_map[path_steps_or_dir], approach_steps)
								else:
									mz_walk(current_tile, nearest_known_tile, 9999)
									used_tree_walk = True
						step_tile = get_pos_x() + get_pos_y() * maze_size
						walk_path = mz_seek(treasure_tile, True)
						if get_pos_x() + get_pos_y() * maze_size == treasure_tile:
							use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
							if step_tile in tile_depths:
								parent_dirs = MAZE_PARENT_DIR
								open_neighbors = MAZE_OPEN_NEIGHBORS
								if not (step_tile in open_neighbors):
									open_neighbors[step_tile] = []
								for dir_index in walk_path:
									neighbor_tile = step_tile + dir_offsets[dir_index]
									if not (neighbor_tile in tile_depths):
										parent_dirs[neighbor_tile] = dir_index
										tile_depths[neighbor_tile] = tile_depths[step_tile] + 1
									if not (neighbor_tile in open_neighbors):
										open_neighbors[neighbor_tile] = []
									if neighbor_tile not in open_neighbors[step_tile]:
										open_neighbors[step_tile].append(neighbor_tile)
										open_neighbors[neighbor_tile].append(step_tile)
									my_tile_set[neighbor_tile] = True
									my_assigned_tiles[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = neighbor_tile
									if step_tile in shortest_paths:
										tile_x_or_path, heal_return_path, heal_path_len = shortest_paths[step_tile]
										heal_next_len = heal_path_len + 1
										should_update_path = neighbor_tile not in shortest_paths
										if not should_update_path:
											unused_forward_path, unused_return_path, existing_heal_len = shortest_paths[neighbor_tile]
											should_update_path = heal_next_len < existing_heal_len
										if should_update_path:
											shortest_paths[neighbor_tile] = (tile_x_or_path + [all_dirs[dir_index]], (opposite_dirs[dir_index], step_tile, heal_return_path), heal_next_len)
									step_tile = neighbor_tile
								heal_dir_stack = []
								heal_todo_stack = [[]]
								for dir_index in range(4):
									if can_move(all_dirs[dir_index]) and not ((step_tile + dir_offsets[dir_index]) in tile_depths):
										heal_todo_stack[0].append(dir_index)
								heal_steps_left = MAZE_MAX_REPAIR_STEPS
								while len(heal_todo_stack) > 0:
									if len(heal_todo_stack[-1]) > 0 and heal_steps_left > 0:
										dir_index = heal_todo_stack[-1].pop()
										neighbor_tile = step_tile + dir_offsets[dir_index]
										if neighbor_tile in tile_depths or not move(all_dirs[dir_index]):
											continue
										heal_steps_left -= 1
										parent_dirs[neighbor_tile] = dir_index
										tile_depths[neighbor_tile] = tile_depths[step_tile] + 1
										open_neighbors[step_tile].append(neighbor_tile)
										open_neighbors[neighbor_tile] = [step_tile]
										my_tile_set[neighbor_tile] = True
										my_assigned_tiles[(neighbor_tile % maze_size, neighbor_tile // maze_size)] = neighbor_tile
										if step_tile in shortest_paths:
											tile_x_or_path, heal_return_path, heal_path_len = shortest_paths[step_tile]
											shortest_paths[neighbor_tile] = (tile_x_or_path + [all_dirs[dir_index]], (opposite_dirs[dir_index], step_tile, heal_return_path), heal_path_len + 1)
										heal_dir_stack.append(dir_index)
										step_tile = neighbor_tile
										unmapped_dirs = []
										for scan_dir_index in range(4):
											if scan_dir_index != opposite_dir_index[dir_index] and can_move(all_dirs[scan_dir_index]) and not ((step_tile + dir_offsets[scan_dir_index]) in tile_depths):
												unmapped_dirs.append(scan_dir_index)
										heal_todo_stack.append(unmapped_dirs)
									else:
										heal_todo_stack.pop()
										if len(heal_dir_stack) > 0 and len(heal_todo_stack) > 0:
											dir_index = heal_dir_stack.pop()
											move(opposite_dirs[dir_index])
											step_tile -= dir_offsets[dir_index]
								MAZE_PATHS_NEED_REBUILD = True
								rebuild_queue = None
								if not is_8x8_maze:
									nearby_race_paths = {}
								if not recenter_stage and can_recenter_home:
									recenter_stage = 1
						for step_dir_or_index in walk_path[::-1]:
							move(opposite_dirs[step_dir_or_index])
						if is_16x16_maze:
							if approach_steps != None:
								while approach_steps:
									popped_move_dir, approach_steps = approach_steps
									move(popped_move_dir)
							elif used_tree_walk:
								mz_walk(nearest_known_tile, current_tile, 9999)
				else:
					waited_treasure = treasure_coords
					watched_treasure_set = {waited_treasure: 1}
					if watch_megafarm_upgrade:
						if should_buy_megafarm:
							while measure() in watched_treasure_set and num_items(ITEM_GOLD) < MAZE_MIDRUN_BUY_GOLD:
								continue
						else:
							while measure() in watched_treasure_set and max_drones() <= MAZE_KNOWN_MAX_DRONES:
								continue
						continue
					elif current_tile == waiting_tile:
						treasure_coords = measure()
						while treasure_coords in watched_treasure_set:
							treasure_coords = measure()
						if not is_8x8_maze:
							check_fast_or_race = True
						else:
							spotted_treasure = treasure_coords
							continue
					else:
						treasure_coords = measure()
						while treasure_coords in watched_treasure_set:
							treasure_coords = measure()
						spotted_treasure = treasure_coords
						continue
		if check_fast_or_race:
			if treasure_coords in my_fast_paths:
				treasure_tile, fast_path_dirs, fast_return_path = my_fast_paths[treasure_coords]
				for move_dir in fast_path_dirs:
					move(move_dir)
				if current_gold >= near_goal_gold:
					harvest_status = mz_try_harv(harvest_gold_threshold, gold_goal)
					if harvest_status < 2:
						current_tile = treasure_tile
						if not harvest_status:
							return 0
						continue
				fast_used_substance = use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
				ran_fast_path = True
			elif treasure_coords in nearby_race_paths:
				if current_gold < race_stop_gold:
					race_aborted, race_new_treasure, race_used_substance = mz_do_race(nearby_race_paths[treasure_coords], treasure_coords, substance_cost)
					ran_race_path = True
				else:
					spotted_treasure = treasure_coords
					continue
			else:
				spotted_treasure = treasure_coords
				continue
		if ran_race_path:
			current_tile = get_pos_x() + get_pos_y() * maze_size
			if not race_aborted:
				if race_used_substance:
					current_gold += gold_per_treasure
					previous_other_treasure = None
					last_other_tile = -1
					race_next_treasure = measure()
					if race_next_treasure in my_assigned_tiles:
						spotted_treasure = race_next_treasure
						continue
					race_new_treasure = race_next_treasure
			if race_new_treasure in my_assigned_tiles:
				spotted_treasure = race_new_treasure
			elif current_tile != waiting_tile and current_tile in shortest_paths:
				unused_forward_path, abort_return_path, unused_path_len = shortest_paths[current_tile]
				current_tile, race_visited_tiles, abort_walk_treasure = mz_wh_ab(current_tile, my_assigned_tiles, walls_to_check, dir_info_map, abort_return_path, maze_size, max_tile_coord, top_row_start)
				if abort_walk_treasure:
					spotted_treasure = abort_walk_treasure
				if race_visited_tiles:
					if not recenter_stage and can_recenter_home:
						recenter_stage = 1
					pending_recalc_tiles += race_visited_tiles
					MAZE_HAS_SHORTCUT_WALL = True
			continue
		if ran_fast_path or should_chase_treasure:
			walk_home_return = None
			has_walk_home_path = False
			if ran_fast_path:
				current_tile = treasure_tile
				if fast_used_substance:
					current_gold += gold_per_treasure
					previous_other_treasure = None
					last_other_tile = -1
					if watch_megafarm_upgrade:
						if should_buy_megafarm and num_items(ITEM_GOLD) >= MAZE_MIDRUN_BUY_GOLD:
							unlock(UNLOCK_MEGAFARM)
							MAZE_CURRENT_TILE = current_tile
							return 3
						if max_drones() > MAZE_KNOWN_MAX_DRONES:
							MAZE_CURRENT_TILE = current_tile
							return 3
					next_treasure = measure()
					if next_treasure in my_assigned_tiles:
						opened_wall_here = False
						if treasure_tile in walls_to_check:
							target_closed_walls = walls_to_check[treasure_tile]
							for target_wall_dir in target_closed_walls:
								if can_move(target_wall_dir):
									mz_open_dirs(treasure_tile, target_closed_walls, walls_to_check, dir_info_map, MAZE_OPEN_NEIGHBORS, MAZE_OPEN_NEIGHBORS[treasure_tile])
									opened_wall_here = True
									break
						elif mz_try_cell(treasure_tile, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start):
							opened_wall_here = True
						if opened_wall_here:
							pending_recalc_tiles.append(treasure_tile)
							if not recenter_stage and can_recenter_home:
								recenter_stage = 1
							MAZE_HAS_SHORTCUT_WALL = True
						spotted_treasure = next_treasure
						continue
				else:
					next_treasure = -1
					if mz_endh(max_maze_gold, substance_cost):
						MAZE_CURRENT_TILE = current_tile
						return 2
				walk_home_return = fast_return_path
				has_walk_home_path = True
			else:
				chase_aborted = False
				chase_abort_treasure = None
				if adjacent_dir_index >= 0:
					move(all_dirs[adjacent_dir_index])
					open_neighbors = MAZE_OPEN_NEIGHBORS
					if not (treasure_tile in tile_depths):
						tile_depths[treasure_tile] = tile_depths[current_tile] + 1
						MAZE_PARENT_DIR[treasure_tile] = adjacent_dir_index
					if current_tile in open_neighbors and treasure_tile not in open_neighbors[current_tile]:
						open_neighbors[current_tile].append(treasure_tile)
						if treasure_tile in open_neighbors:
							open_neighbors[treasure_tile].append(current_tile)
						else:
							open_neighbors[treasure_tile] = [current_tile]
						if current_tile in shortest_paths and not (treasure_tile in shortest_paths):
							adjacent_forward_path, adjacent_return_path, adjacent_path_len = shortest_paths[current_tile]
							if adjacent_path_len < race_step_limit:
								shortest_paths[treasure_tile] = (adjacent_forward_path + [all_dirs[adjacent_dir_index]], (opposite_dirs[adjacent_dir_index], current_tile, adjacent_return_path), adjacent_path_len + 1)
					previous_tile = current_tile
					current_tile = treasure_tile
				elif current_tile == waiting_tile and treasure_tile in shortest_paths:
					chase_has_stepped = False
					target_treasure_set = {treasure_coords: 1}
					chase_forward_path, chase_return_path, chase_path_len = shortest_paths[treasure_tile]
					for move_dir in chase_forward_path:
						if chase_has_stepped:
							polled_treasure = measure()
							if polled_treasure not in target_treasure_set:
								chase_aborted = True
								chase_abort_treasure = polled_treasure
								break
						move(move_dir)
						chase_has_stepped = True
					if chase_aborted:
						current_tile = get_pos_x() + get_pos_y() * maze_size
					else:
						current_tile = treasure_tile
				else:
					mz_walk(current_tile, treasure_tile, 9999)
					current_tile = treasure_tile
				if chase_aborted:
					if chase_abort_treasure in my_assigned_tiles:
						spotted_treasure = chase_abort_treasure
					elif current_tile != waiting_tile and current_tile in shortest_paths:
						unused_forward_path, abort_return_path, unused_path_len = shortest_paths[current_tile]
						current_tile, opened_wall_tiles, abort_walk_treasure = mz_wh_ab(current_tile, my_assigned_tiles, walls_to_check, dir_info_map, abort_return_path, maze_size, max_tile_coord, top_row_start)
						if abort_walk_treasure:
							spotted_treasure = abort_walk_treasure
						if opened_wall_tiles:
							if not recenter_stage and can_recenter_home:
								recenter_stage = 1
							pending_recalc_tiles += opened_wall_tiles
							MAZE_HAS_SHORTCUT_WALL = True
					continue
				if current_gold >= harvest_check_gold:
					harvest_status = mz_try_harv(harvest_gold_threshold, gold_goal)
					if harvest_status < 2:
						if not harvest_status:
							return 0
						continue
				used_substance = use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
				if used_substance:
					current_gold += gold_per_treasure
					previous_other_treasure = None
					last_other_tile = -1
				if used_substance and tile_to_adopt >= 0:
					mz_adopt(tile_to_adopt)
					can_recenter_home = len(my_tile_set) >= 4 and recenter_count < 12
					MAZE_PATHS_NEED_REBUILD = True
					rebuild_queue = None
					if not is_8x8_maze:
						nearby_race_paths = {}
					if not recenter_stage and can_recenter_home:
						recenter_stage = 1
					for owned_tile in my_tile_set:
						owned_coords = (owned_tile % maze_size, owned_tile // maze_size)
						if not (owned_coords in my_assigned_tiles):
							my_assigned_tiles[owned_coords] = owned_tile
					tile_to_adopt = -1
				if not used_substance:
					if mz_endh(max_maze_gold, substance_cost):
						MAZE_CURRENT_TILE = current_tile
						return 2
				next_treasure = -1
				if used_substance:
					next_treasure = measure()
					if next_treasure in my_assigned_tiles:
						spotted_treasure = next_treasure
						continue
				if adjacent_dir_index >= 0 and not (treasure_tile in shortest_paths):
					move(opposite_dirs[adjacent_dir_index])
					current_tile = previous_tile
				elif treasure_tile in shortest_paths:
					unused_forward_path, walk_home_return, unused_path_len = shortest_paths[treasure_tile]
					has_walk_home_path = True
				else:
					mz_walk(current_tile, waiting_tile, 9999)
					current_tile = waiting_tile
			if has_walk_home_path:
				step_tile, opened_wall_tiles, walk_interrupted, walk_home_treasure = mz_wh_prb(treasure_tile, walk_home_return, next_treasure, my_assigned_tiles, walls_to_check, dir_info_map, maze_size, max_tile_coord, top_row_start)
				if walk_home_treasure:
					spotted_treasure = walk_home_treasure
				if opened_wall_tiles:
					if not recenter_stage and can_recenter_home:
						recenter_stage = 1
					if is_8x8_maze:
						pending_hub_tiles.append(opened_wall_tiles[-1])
					if walk_interrupted or (measure() in my_assigned_tiles):
						pending_recalc_tiles += opened_wall_tiles
						MAZE_HAS_SHORTCUT_WALL = True
					else:
						walls_or_spotted = mz_relax_bfs(opened_wall_tiles, shortest_paths, relax_max_steps, my_assigned_tiles, offset_to_dir_pair, my_fast_paths, nearby_race_paths)
						if walls_or_spotted:
							pending_recalc_tiles += opened_wall_tiles
							spotted_treasure = walls_or_spotted
				current_tile = step_tile


def tg():
	current_entity = get_entity_type()
	if current_entity == ENTITY_GRASS:
		if can_harvest():
			harvest()
		return
	if current_entity:
		if can_harvest():
			harvest()
		else:
			return
	if get_ground_type() == GROUND_SOIL:
		till()


def tt():
	global PENDING_WOOD_RESERVE
	if can_harvest():
		harvest()
	else:
		current_entity = get_entity_type()
		if current_entity:
			if current_entity != ENTITY_GRASS:
				return
			harvest()
	if plant(ENTITY_TREE):
		PENDING_WOOD_RESERVE += TREE_COMPANION_YIELD
		if get_water() < TREE_MIN_WATER_LEVEL:
			if num_items(ITEM_WATER) >= 1:
				use_item(ITEM_WATER)


def tb():
	global PENDING_WOOD_RESERVE
	if can_harvest():
		harvest()
	else:
		current_entity = get_entity_type()
		if current_entity:
			if current_entity != ENTITY_GRASS:
				return
			harvest()
	if plant(ENTITY_BUSH):
		PENDING_WOOD_RESERVE += BUSH_COMPANION_YIELD


def tc():
	global PENDING_CARROT_RESERVE
	if can_harvest():
		harvest()
	else:
		current_entity = get_entity_type()
		if current_entity:
			if current_entity != ENTITY_GRASS:
				return
			harvest()
	if get_ground_type() != GROUND_SOIL:
		till()
	if plant(ENTITY_CARROT):
		PENDING_CARROT_RESERVE += CARROT_COMPANION_YIELD


def col_ab(even_tile_action, odd_tile_action, column_height):
	even_tile_action()
	move(North)
	odd_tile_action()
	move(North)
	even_tile_action()
	move(North)
	odd_tile_action()
	if column_height == 6:
		move(North)
		even_tile_action()
		move(North)
		odd_tile_action()

CROP_TILE_HANDLER = {ENTITY_GRASS: tg, ENTITY_TREE: tt, ENTITY_BUSH: tb, ENTITY_CARROT: tc}
COL_PATTERN_4X4 = ((0, True), (1, False), (2, False), (3, False))
COL_PATTERN_6X6 = ((0, True), (1, False), (2, True), (3, False), (4, True), (5, False))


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


# ---- polyculture farm ----------------------------------------------------------------------------
# Crops grow on the cells where (x + y) is even, servants on the odd cells. A crop's companion
# wish is claimed when it is planted: an odd cell in the drone's own columns that nobody else has
# claimed for another type. A wish that cannot be claimed is rerolled (cut and replant). Servant
# cells are made into the wished type when the drone passes them, which is always before the crop
# is cut again. Free servant cells stay grass and give hay.





def mz_park():
	global MAZE_WAITING_TILE
	global MAZE_SHORTEST_PATHS
	global MAZE_PATHS_NEED_REBUILD
	owned_cells = MAZE_TILE_OWNER
	root_cell = MAZE_ROOT_TILE
	subtree_counts = MAZE_BRANCH_SIZES
	best_park_cell = root_cell
	owned_cell_count = len(owned_cells)
	if subtree_counts:
		if root_cell in subtree_counts:
			if subtree_counts[root_cell] == owned_cell_count:
				half_owned_count = owned_cell_count // 2
				ordered_cells = MAZE_TILE_VISIT_ORDER
				if len(ordered_cells) == owned_cell_count:
					for cell_index in ordered_cells:
						if subtree_counts[cell_index] > half_owned_count:
							best_park_cell = cell_index
				else:
					cell_depths = MAZE_TILE_DEPTH
					best_park_depth = cell_depths[root_cell]
					for cell_index in owned_cells:
						if subtree_counts[cell_index] > half_owned_count:
							cell_depth = cell_depths[cell_index]
							if cell_depth > best_park_depth:
								best_park_depth = cell_depth
								best_park_cell = cell_index
	MAZE_WAITING_TILE = best_park_cell
	MAZE_PATHS_NEED_REBUILD = True
	MAZE_SHORTEST_PATHS = {}





# ---- weird substance before cactus ------------------------------------------------------------
# Trees on one checkerboard colour, grass on the other. Plus shapes centred where (x + 2y) % 5 == 0
# tile the field, so one weird substance per centre turns every plant weird once a pass; a weird
# plant gives half its yield as weird substance. Fertilizer starts it off (it only marks its own
# cell).

def e_ws_g0(is_tile_weird, plus_neighbors, has_four_neighbors):
	if has_four_neighbors:
		neighbor_tile_0, neighbor_tile_1, neighbor_tile_2, neighbor_tile_3 = plus_neighbors
		should_apply_weird = is_tile_weird[neighbor_tile_0] + is_tile_weird[neighbor_tile_1] + is_tile_weird[neighbor_tile_2] + is_tile_weird[neighbor_tile_3] <= 1
	else:
		neighbor_tile_0, neighbor_tile_1, neighbor_tile_2 = plus_neighbors
		should_apply_weird = not (is_tile_weird[neighbor_tile_0] + is_tile_weird[neighbor_tile_1] + is_tile_weird[neighbor_tile_2])
	if should_apply_weird:
		if not get_entity_type():
			if get_ground_type() == GROUND_SOIL:
				till()
		if get_entity_type():
			if use_item(ITEM_WEIRD_SUBSTANCE):
				for neighbor_tile in plus_neighbors:
					is_tile_weird[neighbor_tile] = not is_tile_weird[neighbor_tile]

def e_ws_gtog(is_tile_weird, plus_neighbors, has_four_neighbors):
	if has_four_neighbors:
		neighbor_tile_0, neighbor_tile_1, neighbor_tile_2, neighbor_tile_3 = plus_neighbors
		if is_tile_weird[neighbor_tile_0] + is_tile_weird[neighbor_tile_1] + is_tile_weird[neighbor_tile_2] + is_tile_weird[neighbor_tile_3] <= 1:
			if use_item(ITEM_WEIRD_SUBSTANCE):
				is_tile_weird[neighbor_tile_0] = not is_tile_weird[neighbor_tile_0]
				is_tile_weird[neighbor_tile_1] = not is_tile_weird[neighbor_tile_1]
				is_tile_weird[neighbor_tile_2] = not is_tile_weird[neighbor_tile_2]
				is_tile_weird[neighbor_tile_3] = not is_tile_weird[neighbor_tile_3]
	else:
		neighbor_tile_0, neighbor_tile_1, neighbor_tile_2 = plus_neighbors
		if not (is_tile_weird[neighbor_tile_0] + is_tile_weird[neighbor_tile_1] + is_tile_weird[neighbor_tile_2]):
			if use_item(ITEM_WEIRD_SUBSTANCE):
				is_tile_weird[neighbor_tile_0] = not is_tile_weird[neighbor_tile_0]
				is_tile_weird[neighbor_tile_1] = not is_tile_weird[neighbor_tile_1]
				is_tile_weird[neighbor_tile_2] = not is_tile_weird[neighbor_tile_2]

def wsub_job(drone_index, total_drones, weird_goal, unused_arg):
	farm_size = get_world_size()
	if total_drones == 1:
		if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
			return 0
		tile_x = get_pos_x()
		tile_y = get_pos_y()
		tree_parity = (tile_x + tile_y) % 2
		starts_on_tree = get_entity_type() == ENTITY_TREE
		if not starts_on_tree:
			tree_parity = 1 - tree_parity
		if not tree_parity:
			grass_plus_centers = {8: ((7, 9, 2, 14), 1), 17: ((16, 11, 23), 0), 25: ((24, 26, 19, 31), 1), 34: ((33, 35, 28), 0)}
		else:
			grass_plus_centers = {9: ((8, 10, 3, 15), 1), 12: ((13, 6, 18), 0), 28: ((27, 29, 22, 34), 1), 31: ((30, 32, 25), 0)}
		is_tile_weird = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
		next_coord_mod6 = (1, 2, 3, 4, 5, 0)
		row_offsets_6x6 = (0, 6, 12, 18, 24, 30)
		needs_watering_lvl3 = num_unlocked(Unlocks.Watering) < 3
		first_half_steps = []
		second_half_steps = []
		route_halves = (first_half_steps, second_half_steps)
		first_grass_info = None
		if not starts_on_tree:
			start_grass_tile = tile_x + row_offsets_6x6[tile_y]
			if start_grass_tile in grass_plus_centers:
				first_grass_info = grass_plus_centers[start_grass_tile]
			else:
				first_grass_info = (None, 0)
			tile_y = next_coord_mod6[tile_y]
		col_step_pattern = (1, 1, 0, 1, 1, 0, 1, 1, 0)
		for half_steps in route_halves:
			for step_north in col_step_pattern:
				tree_tile_index = tile_x + row_offsets_6x6[tile_y]
				if step_north:
					tree_step_dir = North
					tile_y = next_coord_mod6[tile_y]
					grass_tile_index = tile_x + row_offsets_6x6[tile_y]
					grass_step_dir = North
					tile_y = next_coord_mod6[tile_y]
				elif starts_on_tree:
					tree_step_dir = North
					tile_y = next_coord_mod6[tile_y]
					grass_tile_index = tile_x + row_offsets_6x6[tile_y]
					grass_step_dir = East
					tile_x = next_coord_mod6[tile_x]
				else:
					tree_step_dir = East
					tile_x = next_coord_mod6[tile_x]
					grass_tile_index = tile_x + row_offsets_6x6[tile_y]
					grass_step_dir = North
					tile_y = next_coord_mod6[tile_y]
				if grass_tile_index in grass_plus_centers:
					plus_neighbors, has_four_neighbors = grass_plus_centers[grass_tile_index]
				else:
					plus_neighbors = None
					has_four_neighbors = 0
				half_steps.append((tree_tile_index, tree_step_dir, grass_step_dir, plus_neighbors, has_four_neighbors))
		weird_per_grass = (5 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_GRASS)]) // 2
		weird_per_tree = (25 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_TREES)]) // 2
		near_goal_weird = weird_goal - weird_per_grass
		half_pass_goal_cutoff = weird_goal - 9 * (weird_per_tree + weird_per_grass)
		check_goal_lap1 = num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal - 18 * (weird_per_tree + weird_per_grass)
		if first_grass_info:
			grass_neighbors, grass_has_four = first_grass_info
			if grass_neighbors:
				e_ws_g0(is_tile_weird, grass_neighbors, grass_has_four)
			if can_harvest():
				harvest()
				if check_goal_lap1:
					if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
						return 0
			if get_ground_type() == GROUND_SOIL:
				till()
			move(North)
		for half_steps in route_halves:
			for tile_index, next_move, grass_next_move, grass_neighbors, grass_has_four in half_steps:
				if can_harvest():
					if get_entity_type() == ENTITY_TREE:
						if is_tile_weird[tile_index]:
							is_tile_weird[tile_index] = 0
						else:
							if not use_item(ITEM_WEIRD_SUBSTANCE):
								use_item(ITEM_FERTILIZER)
						harvest()
						if needs_watering_lvl3:
							if unlock(Unlocks.Watering):
								needs_watering_lvl3 = False
						if check_goal_lap1:
							if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
								return 0
					else:
						harvest()
						is_tile_weird[tile_index] = 0
					plant(ENTITY_TREE)
					if get_water() < 0.01:
						use_item(ITEM_WATER)
				else:
					current_crop = get_entity_type()
					if current_crop != ENTITY_TREE:
						if current_crop:
							harvest()
						plant(ENTITY_TREE)
						if get_water() < 0.01:
							use_item(ITEM_WATER)
						is_tile_weird[tile_index] = 0
				move(next_move)
				if grass_neighbors:
					e_ws_g0(is_tile_weird, grass_neighbors, grass_has_four)
				if can_harvest():
					harvest()
					if check_goal_lap1:
						if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
							return 0
				if get_ground_type() == GROUND_SOIL:
					till()
				move(grass_next_move)
		while True:
			for half_steps in route_halves:
				weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
				if weird_stock < half_pass_goal_cutoff:
					for tile_index, next_move, grass_next_move, grass_neighbors, grass_has_four in half_steps:
						if can_harvest():
							if is_tile_weird[tile_index]:
								is_tile_weird[tile_index] = 0
							else:
								if not use_item(ITEM_WEIRD_SUBSTANCE):
									use_item(ITEM_FERTILIZER)
							harvest()
							if needs_watering_lvl3:
								if unlock(Unlocks.Watering):
									needs_watering_lvl3 = False
							plant(ENTITY_TREE)
						move(next_move)
						if grass_neighbors:
							e_ws_gtog(is_tile_weird, grass_neighbors, grass_has_four)
						harvest()
						move(grass_next_move)
				else:
					check_after_grass = weird_stock >= near_goal_weird
					for tile_index, next_move, grass_next_move, grass_neighbors, grass_has_four in half_steps:
						if can_harvest():
							if is_tile_weird[tile_index]:
								is_tile_weird[tile_index] = 0
							else:
								if not use_item(ITEM_WEIRD_SUBSTANCE):
									use_item(ITEM_FERTILIZER)
							harvest()
							if needs_watering_lvl3:
								if unlock(Unlocks.Watering):
									needs_watering_lvl3 = False
							weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
							if weird_stock >= near_goal_weird:
								if weird_stock >= weird_goal:
									return 0
								check_after_grass = True
							plant(ENTITY_TREE)
						move(next_move)
						if grass_neighbors:
							e_ws_gtog(is_tile_weird, grass_neighbors, grass_has_four)
						harvest()
						if check_after_grass:
							if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
								return 0
						move(grass_next_move)
	assigned_cols = list(my_cols(drone_index, total_drones))
	start_x = get_pos_x()
	if total_drones == 2 and drone_index == 1:
		assigned_cols = [4, 5, 6, 7]
	elif start_x in assigned_cols:
		start_col_offset = start_x - assigned_cols[0]
		assigned_cols = assigned_cols[start_col_offset:] + assigned_cols[:start_col_offset]
	elif min((assigned_cols[-1] - start_x) % farm_size, (start_x - assigned_cols[-1]) % farm_size) < min((assigned_cols[0] - start_x) % farm_size, (start_x - assigned_cols[0]) % farm_size):
		assigned_cols = range(assigned_cols[-1], assigned_cols[0] - 1, -1)
	if farm_size == 8:
		col_north_steps = (1, 1, 1, 1, 1, 1, 1, 0)
	elif farm_size == 6:
		col_north_steps = (1, 1, 1, 1, 1, 0)
	else:
		col_north_steps = []
		for center_tile in range(farm_size - 1):
			col_north_steps.append(1)
		col_north_steps.append(0)
	lap_count = 0
	harvest_any_cutoff = weird_goal - 16
	while num_items(ITEM_WEIRD_SUBSTANCE) < weird_goal:
		if WEIRD_FARM_ONE_LAP_ONLY and lap_count:
			return 0
		for tile_x in assigned_cols:
			if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
				return 0
			if get_pos_x() != tile_x:
				go_n(tile_x, get_pos_y(), farm_size)
			is_tree_tile = (tile_x + get_pos_y()) % 2 == 0
			for next_move in col_north_steps:
				current_weird = num_items(ITEM_WEIRD_SUBSTANCE)
				if current_weird >= weird_goal:
					return 0
				current_crop = get_entity_type()
				if current_crop:
					if can_harvest():
						if current_crop == ENTITY_TREE or current_weird >= harvest_any_cutoff:
							if current_weird:
								use_item(ITEM_WEIRD_SUBSTANCE)
							elif num_items(ITEM_FERTILIZER):
								use_item(ITEM_FERTILIZER)
							harvest()
							if num_items(ITEM_WEIRD_SUBSTANCE) >= weird_goal:
								return 0
							if lap_count:
								if is_tree_tile:
									plant(ENTITY_TREE)
						elif current_crop == ENTITY_CARROT or current_crop == ENTITY_GRASS or current_crop == ENTITY_BUSH:
							harvest()
							if lap_count:
								if is_tree_tile:
									plant(ENTITY_TREE)
						elif lap_count:
							if is_tree_tile:
								harvest()
								plant(ENTITY_TREE)
					elif lap_count:
						if is_tree_tile:
							if current_crop != ENTITY_TREE:
								harvest()
								plant(ENTITY_TREE)
				elif lap_count:
					if is_tree_tile:
						plant(ENTITY_TREE)
				if next_move:
					move(North)
					is_tree_tile = not is_tree_tile
		lap_count += 1
	return 0


def weird_round(weird_goal):
	all_drones_v(wsub_job, weird_goal, 0)


# ---- power -------------------------------------------------------------------------------------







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


WEIRD_FARM_ONE_LAP_ONLY = False
SUNFLOWER_PREPLANT_TREES = None
# Megafarm 2's weird trees left short after one weird lap: fresh weird trees on these lattice tree
# cells (wet ones first), planted before the power round's sunflowers and cut in their growth wait
SUNFLOWER_PREPLANT_TREE_SPOTS = (((1, 1), (1, 3), (1, 5), (3, 1), (3, 3), (3, 5), (0, 0), (0, 4), (2, 0), (2, 4), (1, 7), (3, 7)), ((5, 1), (5, 3), (5, 5), (4, 0), (4, 4), (7, 1), (7, 3), (7, 5), (6, 0), (6, 4), (5, 7), (7, 7)))
# the last power round (nothing else needs water after it): water by petal count, see sun_water
# the snake's neighbour tables are built during a power round's wait for its flowers
# the cut drones' schedule counts actions at their exact length (-3.4 s ± 0.9 on 64 seeds against
# 1.04, faster on 44 of 64; 0.96 and 1.02 both slower)
# a sunflower's petals are drawn anew at every planting: in the last power round (carrots to
# spare) one planted with fewer than SUN_MINP is cut at once (not grown: nothing lost but its
# seed) and planted again, so the round has fewer petal levels and fewer passes of its drones.
# Earlier rounds do not: the extra plantings cost them what the passes save.
# carrots a round leaves alone when it plants again




WRAP_DISTANCE_BY_SIZE = {4: (0, 1, 2, 1), 6: (0, 1, 2, 3, 2, 1), 8: (0, 1, 2, 3, 4, 3, 2, 1), 12: (0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1), 16: (0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1)}
def sun_near(first_pos, second_pos, start_pos, farm_size):
	return min((first_pos - start_pos) % farm_size, (start_pos - first_pos) % farm_size) < min((second_pos - start_pos) % farm_size, (start_pos - second_pos) % farm_size)

def sun_plant2(drone_index, total_drones, water_config, flower_budget):
	farm_size = get_world_size()
	farm_width = farm_size
	flowers_by_petals = (None, None, None, None, None, None, None, [], [], [], [], [], [], [], [], [])
	max_ready_by_petals = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	latest_ready_time = 0
	needs_ready_time = SUNFLOWER_POWER_TARGET > 0
	base_growth_time = 8.1
	is_pre_carrot4_round = farm_size == 8 and total_drones == 4 and num_unlocked(Unlocks.Carrots) < 4
	is_pre_cactus3_round = farm_size == 16 and total_drones == 16 and num_unlocked(UNLOCK_CACTUS) < 3
	actions_per_cut = 1
	if is_pre_carrot4_round or is_pre_cactus3_round:
		actions_per_cut = 2
		base_growth_time = 8.4
	elif num_unlocked(Unlocks.Mazes) >= 4:
		base_growth_time = 8.4
	use_block_split = total_drones >= 16 or PUMPKIN_CHAIN_ROUNDS_LEFT > 0
	assigned_tiles = []
	if use_block_split:
		block_index, min_x, max_x, min_y, max_y = _blk_box(drone_index, total_drones, farm_size, farm_width)
		start_x = get_pos_x()
		start_y = get_pos_y()
		reverse_x = drone_index > 0 and sun_near(max_x - 1, min_x, start_x, farm_width)
		reverse_y = drone_index > 0 and sun_near(max_y - 1, min_y, start_y, farm_size)
		x_range = range(min_x, max_x)
		col_move_dir = East
		if reverse_x:
			x_range = range(max_x - 1, min_x - 1, -1)
			col_move_dir = West
		col_step = 0
		pending_move_dir = None
		for tile_x in x_range:
			if (col_step % 2 == 0) != reverse_y:
				for tile_y in range(min_y, max_y):
					assigned_tiles.append((tile_x, tile_y, pending_move_dir))
					pending_move_dir = North
			else:
				for tile_y in range(max_y - 1, min_y - 1, -1):
					assigned_tiles.append((tile_x, tile_y, pending_move_dir))
					pending_move_dir = South
			pending_move_dir = col_move_dir
			col_step += 1
		if flower_budget > 0 and len(assigned_tiles) > flower_budget:
			assigned_tiles = assigned_tiles[:flower_budget]
		if water_config[0] == 3 and water_config[4] and flower_budget <= 5:
			# fertilized flowers on a plus inside the block: one weird substance at its centre
			# turns them all back (a weird flower gives half its power)
			assigned_tiles = []
			plus_offsets = ((1, 0), (1, 1), (1, 2), (2, 1), (0, 1))[:flower_budget]
			if flower_budget == 1:
				plus_offsets = ((1, 1),)
			for flower_x, flower_y in plus_offsets:
				if reverse_x:
					flower_x = max_x - min_x - 1 - flower_x
				if reverse_y:
					flower_y = max_y - min_y - 1 - flower_y
				assigned_tiles.append((min_x + flower_x, min_y + flower_y, None))
			fertilized_center_entry = assigned_tiles[1 % len(assigned_tiles)]
			fert_center_tile = (fertilized_center_entry[0], fertilized_center_entry[1])
	elif total_drones <= farm_width:
		strip_cols = my_cols(drone_index, total_drones)
		min_x = strip_cols[0]
		max_x = strip_cols[-1]
		start_x = get_pos_x()
		start_y = get_pos_y()
		reverse_x = (total_drones == 2 and farm_size == 8 and drone_index == 1) or (drone_index > 0 and min((max_x - start_x) % farm_width, (start_x - max_x) % farm_width) < min((min_x - start_x) % farm_width, (start_x - min_x) % farm_width))
		x_range = range(min_x, max_x + 1)
		col_move_dir = East
		if reverse_x:
			x_range = range(max_x, min_x - 1, -1)
			col_move_dir = West
		col_step = 0
		pending_move_dir = None
		if drone_index > 0:
			for tile_x in x_range:
				if col_step % 2 == 0:
					for delta_y in range(farm_size):
						assigned_tiles.append((tile_x, (start_y + delta_y) % farm_size, pending_move_dir))
						pending_move_dir = North
				else:
					for delta_y in range(farm_size - 1, -1, -1):
						assigned_tiles.append((tile_x, (start_y + delta_y) % farm_size, pending_move_dir))
						pending_move_dir = South
				pending_move_dir = col_move_dir
				col_step += 1
		elif total_drones == 2 and farm_size == 8:
			for tile_y in range(7, -1, -1):
				if tile_y % 2 == 1:
					for tile_x in range(min_x, max_x + 1):
						assigned_tiles.append((tile_x, tile_y, pending_move_dir))
						pending_move_dir = East
				else:
					for tile_x in range(max_x, min_x - 1, -1):
						assigned_tiles.append((tile_x, tile_y, pending_move_dir))
						pending_move_dir = West
				pending_move_dir = South
		else:
			for tile_x in x_range:
				if (tile_x - min_x) % 2 == 0:
					for tile_y in range(farm_size):
						assigned_tiles.append((tile_x, tile_y, pending_move_dir))
						pending_move_dir = North
				else:
					for tile_y in range(farm_size - 1, -1, -1):
						assigned_tiles.append((tile_x, tile_y, pending_move_dir))
						pending_move_dir = South
				pending_move_dir = col_move_dir
		if flower_budget > 0 and len(assigned_tiles) > flower_budget:
			assigned_tiles = assigned_tiles[:flower_budget]
	action_time = 200 / (400 * 1.5 ** num_unlocked(Unlocks.Speed))
	cut_action_time = (action_time / 2) * 1.03
	if num_items(ITEM_POWER) > 0:
		action_time = action_time / 2
	safe_action_time = action_time * 1.03
	plant_cut_time = actions_per_cut * safe_action_time
	tiles_left = len(assigned_tiles)
	if total_drones >= 16:
		level_step_time = action_time * (tiles_left * 2 / 9 + 7)
		plant_step_time = action_time * 5.0
	else:
		level_step_time = action_time * (tiles_left * 2 / 9 + 3)
		plant_step_time = action_time * 2.6
	water_mode = water_config[0]
	fert_mode = False
	if water_mode == 3:
		base_growth_budget = water_config[1] + 15 * level_step_time
		min_water_level = water_config[3]
		remaining_growth_time = base_growth_budget + tiles_left * plant_step_time
		fert_mode = 0
		if use_block_split and flower_budget <= 5:
			fert_mode = water_config[4]
	seen_petals = []
	weird_tree_set = {}
	weird_tree_tiles = []
	if SUNFLOWER_PREPLANT_TREES != None and total_drones == 2:
		weird_tree_tiles = SUNFLOWER_PREPLANT_TREES[drone_index]
		for tree_x, tree_y in weird_tree_tiles:
			weird_tree_set[(tree_x, tree_y)] = True
			go_n(tree_x, tree_y, farm_size)
			current_crop = get_entity_type()
			if current_crop:
				if current_crop == ENTITY_TREE and can_harvest():
					use_item(ITEM_WEIRD_SUBSTANCE)
				harvest()
			plant(ENTITY_TREE)
			use_item(ITEM_WEIRD_SUBSTANCE)
			water_stock = num_items(ITEM_WATER)
			if water_stock and get_water() < 0.2:
				use_item(ITEM_WATER, min(water_stock, 2))
	is_petal_water_mode = water_mode == 3
	if is_petal_water_mode:
		min_water_target = min_water_level + 0.25
	quarter_growth_time = base_growth_time * 0.25
	if tiles_left > 0:
		go_n(assigned_tiles[0][0], assigned_tiles[0][1], farm_size)
	for tile_x, tile_y, step_dir in assigned_tiles:
		if step_dir:
			move(step_dir)
		elif fert_mode:
			go_n(tile_x, tile_y, farm_size)
		if weird_tree_set:
			if (tile_x, tile_y) in weird_tree_set:
				continue
		current_crop = get_entity_type()
		if current_crop != ENTITY_SUNFLOWER:
			if get_ground_type() != GROUND_SOIL:
				if current_crop:
					if is_pre_carrot4_round:
						if current_crop != ENTITY_GRASS or num_items(ITEM_HAY) < 350:
							harvest()
					else:
						harvest()
				till()
			elif current_crop:
				harvest()
			plant(ENTITY_SUNFLOWER)
		petal_count = measure()
		tile_water = get_water()
		if petal_count:
			if is_petal_water_mode:
				remaining_growth_time -= plant_step_time
				desired_water_level = 2.025 / (remaining_growth_time - petal_count * level_step_time)
				if min_water_level:
					if desired_water_level < min_water_target:
						desired_water_level = min_water_target
				if desired_water_level > tile_water + 0.27:
					if tile_water < 0.98:
						if desired_water_level > 1.25:
							desired_water_level = 1.25
						water_doses = (desired_water_level - tile_water - 0.01) // 0.25
						if num_items(ITEM_WATER) >= water_doses:
							use_item(ITEM_WATER, water_doses)
							tile_water = get_water()
			elif water_mode == 2:
				tiles_left -= 1
				if tiles_left < 17:
					if petal_count >= 11:
						if tile_water < 0.2:
							if num_items(ITEM_WATER):
								use_item(ITEM_WATER, 1)
								tile_water = get_water()
			if fert_mode:
				if fert_mode == 2:
					while petal_count != None and petal_count > 7 and petal_count in seen_petals:
						harvest()
						plant(ENTITY_SUNFLOWER)
						petal_count = measure()
					seen_petals.append(petal_count)
				if petal_count:
					use_item(ITEM_FERTILIZER)
					flowers_by_petals[petal_count].append((tile_x, tile_y, 0))
			else:
				ready_time = get_time() + quarter_growth_time / (0.25 + tile_water)
				if needs_ready_time:
					if ready_time > latest_ready_time:
						latest_ready_time = ready_time
				flowers_by_petals[petal_count].append((tile_x, tile_y, ready_time))
				if ready_time > max_ready_by_petals[petal_count]:
					max_ready_by_petals[petal_count] = ready_time
		else:
			if fert_mode == 2:
				seen_petals.append(petal_count)
			ready_time = get_time() + quarter_growth_time / (0.25 + tile_water)
			if ready_time > latest_ready_time:
				latest_ready_time = ready_time
	if fert_mode:
		go_n(fert_center_tile[0], fert_center_tile[1], farm_size)
		use_item(ITEM_WEIRD_SUBSTANCE)
		ready_time = get_time()
		latest_ready_time = ready_time
		for petal_level in range(7, 16):
			level_flowers = flowers_by_petals[petal_level]
			max_ready_by_petals[petal_level] = ready_time
			for flower_idx in range(len(level_flowers)):
				entry_x, entry_y, entry_ready = level_flowers[flower_idx]
				level_flowers[flower_idx] = (entry_x, entry_y, ready_time)
		assigned_tiles.append((fert_center_tile[0], fert_center_tile[1], None))
		if fert_mode == 2:
			# every drone cuts its own flowers, one petal level per slot after the last toggle
			# (no plan, no new drones), then goes straight on to its start of the maze
			cut_sequence = []
			for petal_level in range(15, 7, -1):
				for entry_x, entry_y, entry_ready in flowers_by_petals[petal_level]:
					cut_sequence.append((petal_level, entry_x, entry_y))
			if cut_sequence:
				go_n(cut_sequence[0][1], cut_sequence[0][2], farm_size)
			sync_deadline = get_time() + 1.5
			while num_items(ITEM_WEIRD_SUBSTANCE) > SUNFLOWER_WEIRD_START_STOCK - total_drones and get_time() < sync_deadline:
				continue
			cut_start_time = get_time() + action_time * 1.5
			slot_duration = action_time * 2.7
			for petal_level, entry_x, entry_y in cut_sequence:
				if petal_level < 9:
					break
				go_n(entry_x, entry_y, farm_size)
				slot_time = cut_start_time + (15 - petal_level) * slot_duration
				if get_time() > slot_time + slot_duration - action_time * 0.6:
					# too late for this level's slot: cutting it now could come after a lower level
					continue
				while get_time() < slot_time:
					continue
				harvest()
			mz_life(block_index, SUNFLOWER_CHAIN_MAZE_DATA[0], SUNFLOWER_CHAIN_MAZE_DATA[1], SUNFLOWER_CHAIN_MAZE_DATA[2], cut_start_time + 6 * slot_duration + action_time * 5, SUNFLOWER_CHAIN_MAZE_DATA[3])
			return None
	route_x, route_y, unused_last_dir = assigned_tiles[-1]
	for tree_x, tree_y in weird_tree_tiles:
		go_n(tree_x, tree_y, farm_size)
		while get_entity_type() == ENTITY_TREE and not can_harvest():
			continue
		harvest()
		route_x = tree_x
		route_y = tree_y
	x_dist_table = WRAP_DISTANCE_BY_SIZE[farm_width]
	y_dist_table = WRAP_DISTANCE_BY_SIZE[farm_size]
	cut_plan = []
	level_summaries = []
	total_flowers = 0
	last_flower_pos = (0, 0)
	est_time = get_time() + 0.1
	level_index = 0
	cut_actions_time = actions_per_cut * cut_action_time
	for petal_level in (15, 14, 13, 12, 11, 10, 9, 8, 7):
		unrouted_flowers = flowers_by_petals[petal_level]
		level_flower_count = len(unrouted_flowers)
		if not level_flower_count:
			cut_plan.append(None)
		elif level_flower_count == 1:
			flower_x, flower_y, flower_ready_time = unrouted_flowers[0]
			step_dist = x_dist_table[flower_x - route_x] + y_dist_table[flower_y - route_y]
			arrival_time = est_time + step_dist * safe_action_time
			if flower_ready_time > arrival_time:
				arrival_time = flower_ready_time
			est_time = arrival_time + plant_cut_time
			route_x = flower_x
			route_y = flower_y
			last_flower_pos = (flower_x, flower_y)
			cut_plan.append((last_flower_pos,))
			level_summaries.append((level_index, 1, (drone_index, step_dist * cut_action_time + cut_actions_time, cut_actions_time, flower_ready_time + plant_cut_time)))
			total_flowers += 1
		else:
			level_route = []
			entry_walk = 0
			level_work = level_flower_count * actions_per_cut
			growth_finish_time = 0
			total_flowers += level_flower_count
			level_max_ready = max_ready_by_petals[petal_level]
			remaining_in_level = level_flower_count - 1
			while remaining_in_level:
				if est_time >= level_max_ready:
					block_row_or_best_idx = 0
					best_dist = 999
					flower_idx = 0
					for flower_x, flower_y, cand_ready_time in unrouted_flowers:
						step_dist = x_dist_table[flower_x - route_x] + y_dist_table[flower_y - route_y]
						if step_dist < best_dist:
							best_dist = step_dist
							block_row_or_best_idx = flower_idx
							if step_dist == 1:
								if level_route:
									break
						flower_idx += 1
					flower_x, flower_y, flower_ready_time = unrouted_flowers.pop(block_row_or_best_idx)
					best_walk_time = best_dist * safe_action_time
					best_arrival = est_time + best_walk_time
				else:
					block_row_or_best_idx = 0
					best_dist = 999
					best_arrival = 999999999
					best_arrival_low = 999999998
					best_arrival_high = 999999999
					flower_idx = 0
					for flower_x, flower_y, cand_ready_time in unrouted_flowers:
						step_dist = x_dist_table[flower_x - route_x] + y_dist_table[flower_y - route_y]
						arrival_time = est_time + step_dist * safe_action_time
						if cand_ready_time > arrival_time:
							arrival_time = cand_ready_time
						if arrival_time < best_arrival_high:
							if arrival_time < best_arrival_low or step_dist < best_dist:
								best_arrival = arrival_time
								best_arrival_low = arrival_time - 0.001
								best_arrival_high = arrival_time + 0.001
								best_dist = step_dist
								block_row_or_best_idx = flower_idx
						flower_idx += 1
					flower_x, flower_y, flower_ready_time = unrouted_flowers.pop(block_row_or_best_idx)
					best_walk_time = best_dist * safe_action_time
				est_time = best_arrival + plant_cut_time
				flower_finish_time = flower_ready_time + plant_cut_time
				if level_route:
					level_work += best_dist
					growth_finish_time = growth_finish_time + best_walk_time + plant_cut_time
					if flower_finish_time > growth_finish_time:
						growth_finish_time = flower_finish_time
				else:
					entry_walk = best_dist
					growth_finish_time = flower_finish_time
				level_route.append((flower_x, flower_y))
				route_x = flower_x
				route_y = flower_y
				remaining_in_level -= 1
			flower_x, flower_y, flower_ready_time = unrouted_flowers[0]
			best_dist = x_dist_table[flower_x - route_x] + y_dist_table[flower_y - route_y]
			best_walk_time = best_dist * safe_action_time
			best_arrival = est_time + best_walk_time
			if flower_ready_time > best_arrival:
				best_arrival = flower_ready_time
			est_time = best_arrival + plant_cut_time
			level_work += best_dist
			growth_finish_time = growth_finish_time + best_walk_time + plant_cut_time
			flower_finish_time = flower_ready_time + plant_cut_time
			if flower_finish_time > growth_finish_time:
				growth_finish_time = flower_finish_time
			last_flower_pos = (flower_x, flower_y)
			level_route.append(last_flower_pos)
			route_x = flower_x
			route_y = flower_y
			cut_plan.append(level_route)
			level_work_time = level_work * cut_action_time
			level_summaries.append((level_index, level_flower_count, (drone_index, entry_walk * cut_action_time + level_work_time, level_work_time, growth_finish_time)))
		level_index += 1
	return (cut_plan, latest_ready_time, level_summaries, total_flowers, last_flower_pos)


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
	all_cut_plans, level_start_times, levels_to_cut, maze_handoff, level_power_targets, burn_ref_time, power_burn_rate = cut_args
	drone_cut_plan = all_cut_plans[drone_index]
	burn_ref_offset = burn_ref_time * power_burn_rate
	power_deficit_offset = 0.0
	chain_carrot_round = SUNFLOWER_NEXT_CARROT_GOAL != None and maze_handoff == None
	is_plain_cut_mode = maze_handoff == None and SUNFLOWER_NEXT_CARROT_GOAL == None
	is_pre_carrot4_mode = is_plain_cut_mode and farm_size == 8 and total_drones == 4 and num_unlocked(Unlocks.Carrots) < 4
	is_pre_pumpkin_mode = is_plain_cut_mode and farm_size == 8 and total_drones == 4 and num_unlocked(UNLOCK_PUMPKINS) == 4 and num_unlocked(UNLOCK_EXPAND) == 5
	if is_pre_carrot4_mode:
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
					if is_pre_carrot4_mode:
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
	if water_stock <= 32 and total_drones == 2:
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


def sun_spawn(start_drone_idx, end_drone_idx, total_drones, water_config, flower_budget):
	child_handles = []
	while end_drone_idx - start_drone_idx > 1:
		mid_drone_idx = (start_drone_idx + end_drone_idx + 1) // 2
		drone_handle = spawn_drone(sun_spawn, mid_drone_idx, end_drone_idx, total_drones, water_config, flower_budget)
		if not drone_handle:
			break
		child_handles.append(drone_handle)
		end_drone_idx = mid_drone_idx
	my_plant_result = sun_plant2(start_drone_idx, total_drones, water_config, flower_budget)
	if my_plant_result == None:
		for drone_handle in child_handles:
			wait_for(drone_handle)
		return None
	my_cut_plan, latest_ready_time, my_level_summaries, total_flowers, my_last_pos = my_plant_result
	all_cut_plans = [my_cut_plan]
	all_last_positions = [my_last_pos]
	flowers_per_level = [0, 0, 0, 0, 0, 0, 0, 0, 0]
	level_0_entries, level_1_entries, level_2_entries, level_3_entries, level_4_entries, level_5_entries, level_6_entries, level_7_entries, level_8_entries = [], [], [], [], [], [], [], [], []
	entries_by_level = (level_0_entries, level_1_entries, level_2_entries, level_3_entries, level_4_entries, level_5_entries, level_6_entries, level_7_entries, level_8_entries)
	for level_index, level_flower_count, level_entry in my_level_summaries:
		flowers_per_level[level_index] = level_flower_count
		entries_by_level[level_index].append(level_entry)
	level_0_count, level_1_count, level_2_count, level_3_count, level_4_count, level_5_count, level_6_count, level_7_count, level_8_count = flowers_per_level
	child_idx = len(child_handles) - 1
	while child_idx >= 0:
		child_cut_plans, child_ready_time, (child_count_0, child_count_1, child_count_2, child_count_3, child_count_4, child_count_5, child_count_6, child_count_7, child_count_8), (child_entries_0, child_entries_1, child_entries_2, child_entries_3, child_entries_4, child_entries_5, child_entries_6, child_entries_7, child_entries_8), child_flower_total, child_last_positions = wait_for(child_handles[child_idx])
		all_cut_plans += child_cut_plans
		all_last_positions += child_last_positions
		if child_ready_time > latest_ready_time:
			latest_ready_time = child_ready_time
		total_flowers += child_flower_total
		level_0_count += child_count_0
		level_1_count += child_count_1
		level_2_count += child_count_2
		level_3_count += child_count_3
		level_4_count += child_count_4
		level_5_count += child_count_5
		level_6_count += child_count_6
		level_7_count += child_count_7
		level_8_count += child_count_8
		level_0_entries += child_entries_0
		level_1_entries += child_entries_1
		level_2_entries += child_entries_2
		level_3_entries += child_entries_3
		level_4_entries += child_entries_4
		level_5_entries += child_entries_5
		level_6_entries += child_entries_6
		level_7_entries += child_entries_7
		level_8_entries += child_entries_8
		child_idx -= 1
	return (all_cut_plans, latest_ready_time, (level_0_count, level_1_count, level_2_count, level_3_count, level_4_count, level_5_count, level_6_count, level_7_count, level_8_count), entries_by_level, total_flowers, all_last_positions)

def power_round2(total_tiles):
	farm_size = get_world_size()
	farm_width = farm_size
	total_drones = min(max_drones(), farm_size * farm_size)
	power_per_flower = 8 * UNLOCK_LEVEL_MULTIPLIERS[num_unlocked(UNLOCK_SUNFLOWERS)]
	global SUNFLOWER_PREBUILT_ROUND
	if SUNFLOWER_PREBUILT_ROUND != None:
		plant_results = SUNFLOWER_PREBUILT_ROUND
		SUNFLOWER_PREBUILT_ROUND = None
		all_cut_plans = []
		all_last_positions = []
		latest_ready_time = 0
		flowers_per_level = [0, 0, 0, 0, 0, 0, 0, 0, 0]
		drones_per_level = ([], [], [], [], [], [], [], [], [])
		total_flowers = 0
		for drone_plan, drone_ready_time, drone_summaries, drone_flower_count, drone_last_pos in plant_results:
			all_cut_plans.append(drone_plan)
			all_last_positions.append(drone_last_pos)
			if drone_ready_time > latest_ready_time:
				latest_ready_time = drone_ready_time
			total_flowers += drone_flower_count
			for level_index, level_count, level_entry in drone_summaries:
				flowers_per_level[level_index] += level_count
				drones_per_level[level_index].append(level_entry)
	else:
		water_and_budget = sun_wet(total_tiles, total_drones, farm_size)
		spawn_result = sun_spawn(0, total_drones, total_drones, water_and_budget[0], water_and_budget[1])
		if water_and_budget[0][0] == 3 and water_and_budget[0][4] == 2:
			global SUNFLOWER_CHAIN_MAZE_DONE
			SUNFLOWER_CHAIN_MAZE_DONE = True
			return
		all_cut_plans, latest_ready_time, flowers_per_level, drones_per_level, total_flowers, all_last_positions = spawn_result
	if SUNFLOWER_POWER_TARGET == 0 and farm_size >= 16 and SNAKE_BOARD_SIZE != farm_size:
		dino_setup()
	total_drones = len(all_cut_plans)
	drone_speed = 400 * 1.5 ** num_unlocked(Unlocks.Speed)
	base_action_time = 200 / drone_speed
	starts_unpowered = num_items(ITEM_POWER) < 1.0
	safe_action_time = (base_action_time / 2) * 1.03
	levels_to_cut = 9
	if SUNFLOWER_POWER_TARGET > 0:
		projected_power = num_items(ITEM_POWER) - total_drones * 0.5 * (latest_ready_time - get_time() + 3)
		levels_to_cut = 0
		while levels_to_cut < 9 and projected_power < SUNFLOWER_POWER_TARGET:
			projected_power += power_per_flower * flowers_per_level[levels_to_cut]
			levels_to_cut += 1
	else:
		flowers_to_cut = total_flowers
		while levels_to_cut > 0 and total_flowers - flowers_to_cut < 9:
			levels_to_cut -= 1
			flowers_to_cut -= flowers_per_level[levels_to_cut]
	maze_assignments = None
	maze_end_positions = None
	if SUNFLOWER_CHAIN_MAZE_DATA != None and total_drones == len(SUNFLOWER_CHAIN_MAZE_DATA[2]) and (total_drones == MAZE_EXPECTED_GRID_SIDE * MAZE_EXPECTED_GRID_SIDE or total_drones == 4):
		global SUNFLOWER_CHAIN_MAZE_DONE
		SUNFLOWER_CHAIN_MAZE_DONE = True
		maze_start_cells = SUNFLOWER_CHAIN_MAZE_DATA[2]
		if levels_to_cut == 9:
			maze_end_positions = all_last_positions
		else:
			maze_end_positions = []
			for drone_index in range(total_drones):
				last_tile_pos = (0, 0)
				drone_plan = all_cut_plans[drone_index]
				level_index = levels_to_cut - 1
				while level_index >= 0:
					level_route = drone_plan[level_index]
					if level_route != None:
						last_tile_pos = level_route[-1]
						break
					level_index -= 1
				maze_end_positions.append(last_tile_pos)
		maze_grid_cols = MAZE_EXPECTED_GRID_SIDE
		if total_drones == 4:
			maze_grid_cols = 2
		maze_grid_rows = total_drones // maze_grid_cols
		maze_assignments = []
		used_maze_slots = {}
		for drone_index in range(total_drones):
			last_x, last_y = maze_end_positions[drone_index]
			maze_slot = (last_x * maze_grid_cols // farm_size) + (last_y * maze_grid_rows // farm_size) * maze_grid_cols
			if maze_slot < total_drones and maze_slot not in used_maze_slots:
				maze_assignments.append(maze_slot)
				used_maze_slots[maze_slot] = True
			else:
				maze_assignments.append(-1)
		maze_slot = 0
		for drone_index in range(total_drones):
			if maze_assignments[drone_index] < 0:
				while maze_slot in used_maze_slots:
					maze_slot += 1
				maze_assignments[drone_index] = maze_slot
				used_maze_slots[maze_slot] = True
		for drone_index in range(total_drones):
			if maze_assignments[drone_index] == 0:
				maze_assignments[drone_index] = maze_assignments[0]
				maze_assignments[0] = 0
				break
	setup_overhead = 0.015 + total_drones * 0.010
	if maze_assignments != None:
		setup_overhead += 0.03
	if total_drones >= 16 and SUNFLOWER_POWER_TARGET > 0:
		setup_overhead = 0.14
	if SNAKE_SETUP_WORKER_DRONES != None:
		dino_wait_setup()
	sched_ref_time = get_time()
	level_start_times = [0]
	spawn_pad_actions = 4
	if total_drones <= 4:
		spawn_pad_actions = 2
	cut_ready_time = sched_ref_time + setup_overhead + spawn_pad_actions * safe_action_time
	drone_finish_times = []
	for slot_idx in range(total_drones):
		drone_finish_times.append(cut_ready_time)
	level_barrier_time = 0
	if levels_to_cut > 0:
		top_level_entries = drones_per_level[0]
		if top_level_entries:
			for drone_index, level_walk_and_cut, level_work, growth_finish in top_level_entries:
				drone_finish_times[drone_index] = max(cut_ready_time + level_walk_and_cut, growth_finish)
			level_barrier_time = max(drone_finish_times)
		level_start_times.append(level_barrier_time)
		for level_index in range(1, levels_to_cut):
			level_entries = drones_per_level[level_index]
			if level_entries:
				for drone_index, level_walk_and_cut, level_work, growth_finish in level_entries:
					drone_finish_times[drone_index] = max(drone_finish_times[drone_index] + level_walk_and_cut, level_barrier_time + level_work, growth_finish)
				level_barrier_time = max(drone_finish_times)
			level_start_times.append(level_barrier_time)
	maze_handoff = None
	if maze_assignments != None:
		maze_start_time = 0
		powered_action_time = base_action_time / 2
		x_dist_table = WRAP_DISTANCE_BY_SIZE[farm_width]
		y_dist_table = WRAP_DISTANCE_BY_SIZE[farm_size]
		for drone_index in range(total_drones):
			maze_start_cell = maze_start_cells[maze_assignments[drone_index]]
			last_x, last_y = maze_end_positions[drone_index]
			maze_arrival_time = drone_finish_times[drone_index] + powered_action_time * (x_dist_table[maze_start_cell % farm_size - last_x] + y_dist_table[maze_start_cell // farm_size - last_y])
			if maze_arrival_time > maze_start_time:
				maze_start_time = maze_arrival_time
	schedule_overrun = get_time() - (sched_ref_time + setup_overhead)
	if schedule_overrun > 0:
		for level_index in range(1, len(level_start_times)):
			level_start_times[level_index] = level_start_times[level_index] + schedule_overrun
		if maze_assignments != None:
			maze_start_time = maze_start_time + schedule_overrun
	if maze_assignments != None:
		maze_handoff = (maze_assignments, SUNFLOWER_CHAIN_MAZE_DATA[0], SUNFLOWER_CHAIN_MAZE_DATA[1], maze_start_cells, maze_start_time, SUNFLOWER_CHAIN_MAZE_DATA[3])
	level_power_targets = [0]
	burn_ref_time = get_time()
	cumulative_power = num_items(ITEM_POWER) - 2.0
	if starts_unpowered and drones_per_level[0]:
		first_harvest_time = drones_per_level[0][0][3]
		for first_level_entry in drones_per_level[0]:
			if first_level_entry[3] < first_harvest_time:
				first_harvest_time = first_level_entry[3]
		if first_harvest_time > burn_ref_time:
			burn_ref_time = first_harvest_time
	power_burn_rate = total_drones * drone_speed / 3000.0
	for level_index in range(levels_to_cut):
		cumulative_power += flowers_per_level[level_index] * power_per_flower
		level_power_targets.append(cumulative_power)
	if maze_handoff != None and total_drones <= 4:
		cut_args = (all_cut_plans, level_start_times, levels_to_cut, maze_handoff, level_power_targets, burn_ref_time, power_burn_rate)
		cut_drone_handles = []
		for spawn_idx in range(1, total_drones):
			drone_handle = spawn_drone(sun_cut2, spawn_idx, total_drones, cut_args)
			if drone_handle != None:
				cut_drone_handles.append((drone_handle, False))
		main_cut_result = sun_cut2(0, total_drones, cut_args)
		mz_after_exp_live(main_cut_result, cut_drone_handles, maze_handoff[1], maze_handoff[2], total_drones, maze_handoff[5])
	else:
		fan(sun_cut2, 0, total_drones, total_drones, (all_cut_plans, level_start_times, levels_to_cut, maze_handoff, level_power_targets, burn_ref_time, power_burn_rate))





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


# ---- pumpkins ----------------------------------------------------------------------------------
# Entry points: pumpkin_round() (one whole-field pumpkin, harvested), pumpkin_until(goal).
# Helpers shared with the cactus section: fan, snake, step_dir.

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






# One pumpkin over the whole field. Every drone plants its columns, then walks over just the cells
# of its columns that have not grown yet, replanting the dead ones, and is done once all of them
# have grown (a grown pumpkin cannot die any more). Once column
# 0: measure() there equals measure(North), which wraps round to (0, 0), only once one pumpkin
# spans the whole height, so it harvests the moment the field has merged.
# Water: a cell below PK_WLO gets one water whenever there is any. Water stays in the soil (it
# loses about 1% a second), so it is spread thin over many cells rather than poured on a few.

PUMPKIN_MIN_WATER_LEVEL = 0.2
PUMPKIN_CARROT_MULTIPLIER = 1.4
PUMPKIN_EXTRA_CARROT_CREDIT = 0




PUMPKIN_SHORT_MOVE_TABLE = None
PUMPKIN_SLICE_CACHE = {}
def pk_tab(table_kind):
	global PUMPKIN_SHORT_MOVE_TABLE
	if PUMPKIN_SHORT_MOVE_TABLE == None:
		PUMPKIN_SHORT_MOVE_TABLE = [None, None, None, None, None]
	table_entry = PUMPKIN_SHORT_MOVE_TABLE[table_kind]
	if table_entry != None:
		return table_entry
	if table_kind == 2:
		loop_dirs = (North, North, North, North, North, East, East, East, East, East, South, West, West, West, West, South, East, East, East, East, South, West, West, West, West, South, East, East, East, East, South, West, West, West, West, West)
		loop_steps = ((0, 0, North), (1, 1, North), (2, 2, North), (3, 3, North), (4, 4, North), (5, 5, East), (6, 13, East), (7, 21, East), (8, 29, East), (9, 37, East), (10, 45, South), (11, 44, West), (12, 36, West), (13, 28, West), (14, 20, West), (15, 12, South), (16, 11, East), (17, 19, East), (18, 27, East), (19, 35, East), (20, 43, South), (21, 42, West), (22, 34, West), (23, 26, West), (24, 18, West), (25, 10, South), (26, 9, East), (27, 17, East), (28, 25, East), (29, 33, East), (30, 41, South), (31, 40, West), (32, 32, West), (33, 24, West), (34, 16, West), (35, 8, West))
		table_entry = (36, 8, ((0, 1, 2, 3, 4, 5), (35, 26, 25, 16, 15, 6), (34, 27, 24, 17, 14, 7), (33, 28, 23, 18, 13, 8), (32, 29, 22, 19, 12, 9), (31, 30, 21, 20, 11, 10)), loop_dirs + loop_dirs, loop_steps + loop_steps, None, False)
	else:
		goto_tables = PUMPKIN_SHORT_MOVE_TABLE[4]
		if goto_tables == None:
			move_east_south2 = (East, South, South)
			move_east_south = (East, South)
			move_east_north = (East, North)
			move_east_north2 = (East, North, North)
			move_east_north3 = (East, North, North, North)
			move_east2_south2 = (East, East, South, South)
			move_east2_south = (East, East, South)
			move_east2_north = (East, East, North)
			move_east2_north2 = (East, East, North, North)
			move_east2_north3 = (East, East, North, North, North)
			move_west2_south2 = (West, West, South, South)
			move_west2_south = (West, West, South)
			move_west2_north = (West, West, North)
			move_west2_north2 = (West, West, North, North)
			move_west2_north3 = (West, West, North, North, North)
			move_west_south2 = (West, South, South)
			move_west_south = (West, South)
			move_west_north = (West, North)
			move_west_north2 = (West, North, North)
			move_west_north3 = (West, North, North, North)
			goto_paths_49 = ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, (East, South, South, South), move_east_south2, move_east_south, STEPS_EAST_1, move_east_north, move_east_north2, move_east_north3, (East, East, South, South, South), move_east2_south2, move_east2_south, STEPS_EAST_2, move_east2_north, move_east2_north2, move_east2_north3, (East, East, East, South, South, South), (East, East, East, South, South), (East, East, East, South), STEPS_EAST_3, (East, East, East, North), (East, East, East, North, North), (East, East, East, North, North, North), (West, West, West, South, South, South), (West, West, West, South, South), (West, West, West, South), STEPS_WEST_3, (West, West, West, North), (West, West, West, North, North), (West, West, West, North, North, North), (West, West, South, South, South), move_west2_south2, move_west2_south, STEPS_WEST_2, move_west2_north, move_west2_north2, move_west2_north3, (West, South, South, South), move_west_south2, move_west_south, STEPS_WEST_1, move_west_north, move_west_north2, move_west_north3, STEPS_SOUTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1)
			goto_paths_55 = ((), STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1, move_east_north, move_east_north2, move_east_north3, move_east_south2, move_east_south, STEPS_EAST_1, move_east_north, move_east_north2, move_east_north3, move_east_south2, move_east_south, move_east2_north, move_east2_north2, move_east2_north3, move_east2_south2, move_east2_south, STEPS_EAST_2, move_east2_north, move_east2_north2, move_east2_north3, move_east2_south2, move_east2_south, move_west2_north, move_west2_north2, move_west2_north3, move_west2_south2, move_west2_south, STEPS_WEST_2, move_west2_north, move_west2_north2, move_west2_north3, move_west2_south2, move_west2_south, move_west_north, move_west_north2, move_west_north3, move_west_south2, move_west_south, STEPS_WEST_1, move_west_north, move_west_north2, move_west_north3, move_west_south2, move_west_south, STEPS_NORTH_1, STEPS_NORTH_2, STEPS_NORTH_3, STEPS_SOUTH_2, STEPS_SOUTH_1)
			goto_tables = (goto_paths_49, goto_paths_55)
			PUMPKIN_SHORT_MOVE_TABLE[4] = goto_tables
		goto_paths_49, goto_paths_55 = goto_tables
		if table_kind == 0:
			loop_dirs = (North, North, North, North, North, East, East, South, West, South, East, South, West, South, East, South, West, West)
			loop_steps = ((0, 0, North), (1, 1, North), (2, 2, North), (3, 3, North), (4, 4, North), (5, 5, East), (6, 16, East), (7, 27, South), (8, 26, West), (9, 15, South), (10, 14, East), (11, 25, South), (12, 24, West), (13, 13, South), (14, 12, East), (15, 23, South), (16, 22, West), (17, 11, West))
			table_entry = (18, 11, ((0, 1, 2, 3, 4, 5), (17, 14, 13, 10, 9, 6), (16, 15, 12, 11, 8, 7)), loop_dirs + loop_dirs, loop_steps + loop_steps, goto_paths_55, False)
		elif table_kind == 1:
			loop_dirs = (North, North, North, East, East, East, South, West, West, South, East, East, South, West, West, West)
			loop_steps = ((0, 0, North), (1, 1, North), (2, 2, North), (3, 3, East), (4, 10, East), (5, 17, East), (6, 24, South), (7, 23, West), (8, 16, West), (9, 9, South), (10, 8, East), (11, 15, East), (12, 22, South), (13, 21, West), (14, 14, West), (15, 7, West))
			table_entry = (16, 7, ((0, 1, 2, 3), (15, 10, 9, 4), (14, 11, 8, 5), (13, 12, 7, 6)), loop_dirs + loop_dirs, loop_steps + loop_steps, goto_paths_49, False)
		else:
			table_entry = (
				(9, 7, None, (North, North, East, East, South, South, West, North), ((0, 0, North), (1, 1, North), (2, 2, East), (3, 9, East), (4, 16, South), (5, 15, South), (6, 14, West), (7, 7, North), (8, 8, None)), goto_paths_49, True),
				(9, 7, None, (South, South, East, East, North, North, West, South), ((0, 2, South), (1, 1, South), (2, 0, East), (3, 7, East), (4, 14, North), (5, 15, North), (6, 16, West), (7, 9, South), (8, 8, None)), goto_paths_49, True),
				(9, 7, None, (North, North, West, West, South, South, East, North), ((0, 14, North), (1, 15, North), (2, 16, West), (3, 9, West), (4, 2, South), (5, 1, South), (6, 0, East), (7, 7, North), (8, 8, None)), goto_paths_49, True),
				(9, 7, None, (South, South, West, West, North, North, East, South), ((0, 16, South), (1, 15, South), (2, 14, West), (3, 7, West), (4, 0, North), (5, 1, North), (6, 2, East), (7, 9, South), (8, 8, None)), goto_paths_49, True),
			)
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


def pk_pass(patch_tile_count, last_step_count, min_water_stock, pumpkin_seed_cost, drone_index, farm_size, rounds_left, is_first_round, cycle_step_dirs, cycle_tile_entries, cycle_start_idx, local_move_table, skip_route_slice):
	initial_pumpkins = num_items(ITEM_PUMPKIN)
	if skip_route_slice:
		sliced_tile_entries = cycle_tile_entries
		sliced_step_dirs = cycle_step_dirs
	else:
		slice_cache_key = patch_tile_count * 64 + cycle_start_idx
		if slice_cache_key in PUMPKIN_SLICE_CACHE:
			sliced_tile_entries, sliced_step_dirs = PUMPKIN_SLICE_CACHE[slice_cache_key]
		else:
			sliced_tile_entries = cycle_tile_entries[cycle_start_idx:cycle_start_idx + patch_tile_count]
			sliced_step_dirs = cycle_step_dirs[cycle_start_idx:cycle_start_idx + last_step_count]
			PUMPKIN_SLICE_CACHE[slice_cache_key] = (sliced_tile_entries, sliced_step_dirs)
	if is_first_round:
		unripe_pumpkins = []
		moves_remaining = last_step_count
		for tile_entry in sliced_tile_entries:
			current_crop = get_entity_type()
			if current_crop != ENTITY_PUMPKIN:
				if current_crop == ENTITY_DEAD_PUMPKIN:
					if not plant(ENTITY_PUMPKIN):
						return -1
				else:
					if current_crop and (not COMPANION_REQUESTS or current_crop != ENTITY_GRASS):
						harvest()
					if num_items(ITEM_CARROT) < pumpkin_seed_cost:
						return -1
					if get_ground_type() != GROUND_SOIL:
						till()
					if not plant(ENTITY_PUMPKIN):
						harvest()
						plant(ENTITY_PUMPKIN)
				if get_water() < PUMPKIN_MIN_WATER_LEVEL:
					if num_items(ITEM_WATER) >= min_water_stock:
						use_item(ITEM_WATER)
				unripe_pumpkins.append(tile_entry)
			elif not can_harvest():
				unripe_pumpkins.append(tile_entry)
			if moves_remaining:
				unused_tile_idx, unused_tile_coord, first_pass_dir = tile_entry
				move(first_pass_dir)
				moves_remaining -= 1
	else:
		for step_move_dir in sliced_step_dirs:
			if not plant(ENTITY_PUMPKIN):
				return -1
			if get_water() < PUMPKIN_MIN_WATER_LEVEL:
				if num_items(ITEM_WATER) >= min_water_stock:
					use_item(ITEM_WATER)
			move(step_move_dir)
		if not plant(ENTITY_PUMPKIN):
			return -1
		if get_water() < PUMPKIN_MIN_WATER_LEVEL:
			if num_items(ITEM_WATER) >= min_water_stock:
				use_item(ITEM_WATER)
		unripe_pumpkins = sliced_tile_entries
	cur_cycle_idx, cur_local_x, next_step_dir = sliced_tile_entries[last_step_count]
	if local_move_table == None:
		cur_local_y = cur_local_x % 8
		cur_local_x = cur_local_x // 8
		x_step_table = FAST_MOVE_X_STEPS[farm_size]
		y_step_table = FAST_MOVE_Y_STEPS[farm_size]
	sweep_done_time = get_time()
	replant_water_limit = 0.42
	if farm_size >= 16:
		if rounds_left <= 1:
			fert_delay = 2.8
		else:
			fert_delay = 3.6 - min(1.0, num_items(ITEM_FERTILIZER) / (rounds_left * 5.0))
	elif farm_size == 12:
		if patch_tile_count > 16:
			fert_delay = 3.0
			replant_water_limit = 0.25
		else:
			effective_rounds = rounds_left
			if effective_rounds < 1:
				effective_rounds = 1
			fert_delay = 2.95 - min(1.1, max(0, num_items(ITEM_FERTILIZER) - 24) / (effective_rounds * 4.0))
	elif farm_size == 8:
		fert_delay = 1.8
		if patch_tile_count == 16:
			fert_delay = 2.2
	else:
		fert_delay = 2.0
	fert_start_time = sweep_done_time + fert_delay
	is_small_farm = farm_size < 16
	is_multi_round = rounds_left > 0
	max_expected_pumpkins = initial_pumpkins + farm_size * farm_size * pumpkin_seed_cost
	if not is_first_round:
		if next_step_dir:
			still_unripe = []
			for tile_entry in unripe_pumpkins:
				move(next_step_dir)
				unused_recheck_idx, unused_recheck_coord, next_step_dir = tile_entry
				if can_harvest():
					continue
				current_crop = get_entity_type()
				if current_crop == ENTITY_PUMPKIN:
					still_unripe.append(tile_entry)
				elif pk_replant(current_crop, still_unripe, tile_entry, is_multi_round, initial_pumpkins, max_expected_pumpkins, replant_water_limit, is_small_farm, min_water_stock, False) < 0:
					return -1
			unripe_pumpkins = still_unripe
	unripe_count = len(unripe_pumpkins)
	if local_move_table != None:
		while unripe_count > 1:
			if unripe_count <= 3:
				if get_time() >= fert_start_time:
					break
			still_unripe = []
			for tile_entry in unripe_pumpkins:
				cur_cycle_idx, target_tile_code, next_step_dir = tile_entry
				for move_dir in local_move_table[target_tile_code - cur_local_x]:
					move(move_dir)
				cur_local_x = target_tile_code
				if can_harvest():
					continue
				current_crop = get_entity_type()
				if current_crop == ENTITY_PUMPKIN:
					still_unripe.append(tile_entry)
				elif pk_replant(current_crop, still_unripe, tile_entry, is_multi_round, initial_pumpkins, max_expected_pumpkins, replant_water_limit, is_small_farm, min_water_stock, False) < 0:
					return -1
			unripe_pumpkins = still_unripe
			unripe_count = len(unripe_pumpkins)
	else:
		while unripe_count > 1:
			if unripe_count <= 3:
				if get_time() >= fert_start_time:
					break
			still_unripe = []
			for tile_entry in unripe_pumpkins:
				cur_cycle_idx, packed_target_coord, next_step_dir = tile_entry
				target_local_x = packed_target_coord // 8
				target_local_y = packed_target_coord % 8
				for move_dir in x_step_table[target_local_x - cur_local_x]:
					move(move_dir)
				for move_dir in y_step_table[target_local_y - cur_local_y]:
					move(move_dir)
				cur_local_x = target_local_x
				cur_local_y = target_local_y
				if can_harvest():
					continue
				current_crop = get_entity_type()
				if current_crop == ENTITY_PUMPKIN:
					still_unripe.append(tile_entry)
				elif pk_replant(current_crop, still_unripe, tile_entry, is_multi_round, initial_pumpkins, max_expected_pumpkins, replant_water_limit, is_small_farm, min_water_stock, False) < 0:
					return -1
			unripe_pumpkins = still_unripe
			unripe_count = len(unripe_pumpkins)
	while unripe_count > 1:
		still_unripe = []
		for tile_entry in unripe_pumpkins:
			if local_move_table != None:
				cur_cycle_idx, target_tile_code, next_step_dir = tile_entry
				for move_dir in local_move_table[target_tile_code - cur_local_x]:
					move(move_dir)
				cur_local_x = target_tile_code
			else:
				cur_cycle_idx, packed_target_coord, next_step_dir = tile_entry
				target_local_x = packed_target_coord // 8
				target_local_y = packed_target_coord % 8
				for move_dir in x_step_table[target_local_x - cur_local_x]:
					move(move_dir)
				for move_dir in y_step_table[target_local_y - cur_local_y]:
					move(move_dir)
				cur_local_x = target_local_x
				cur_local_y = target_local_y
			while True:
				if can_harvest():
					break
				current_crop = get_entity_type()
				if current_crop == ENTITY_PUMPKIN:
					if num_items(ITEM_FERTILIZER):
						if get_water() < 0.225:
							if num_items(ITEM_WATER) >= min_water_stock:
								use_item(ITEM_WATER)
						use_item(ITEM_FERTILIZER)
						continue
					still_unripe.append(tile_entry)
					break
				replant_status = pk_replant(current_crop, still_unripe, tile_entry, is_multi_round, initial_pumpkins, max_expected_pumpkins, replant_water_limit, is_small_farm, min_water_stock, True)
				if replant_status == 2:
					continue
				if replant_status < 0:
					return -1
				break
		unripe_pumpkins = still_unripe
		unripe_count = len(unripe_pumpkins)
	if unripe_count == 1:
		tile_entry = unripe_pumpkins[0]
		if local_move_table != None:
			cur_cycle_idx, target_tile_code, next_step_dir = tile_entry
			for move_dir in local_move_table[target_tile_code - cur_local_x]:
				move(move_dir)
		else:
			cur_cycle_idx, packed_target_coord, next_step_dir = tile_entry
			target_local_x = packed_target_coord // 8
			target_local_y = packed_target_coord % 8
			for move_dir in x_step_table[target_local_x - cur_local_x]:
				move(move_dir)
			for move_dir in y_step_table[target_local_y - cur_local_y]:
				move(move_dir)
		while True:
			if can_harvest():
				return cur_cycle_idx
			current_crop = get_entity_type()
			if current_crop == ENTITY_PUMPKIN:
				if get_time() >= fert_start_time:
					if num_items(ITEM_FERTILIZER):
						use_item(ITEM_FERTILIZER)
			else:
				replant_status = pk_replant(current_crop, None, None, is_multi_round, initial_pumpkins, max_expected_pumpkins, replant_water_limit, is_small_farm, min_water_stock, get_time() >= fert_start_time)
				if replant_status < 0:
					return -1
				if replant_status == 0:
					return cur_cycle_idx
	return cur_cycle_idx


def pumpkin_round(pumpkin_goal):
	global PUMPKIN_TO_CACTUS_ARGS
	global PUMPKIN_TO_CACTUS_12X12_ARGS
	global SUNFLOWER_PREBUILT_ROUND
	global LAST_CACTUS_12X12_TIME
	global LAST_CACTUS_16X16_TIME
	# every drone returns once its columns have grown, so the field is one pumpkin by then
	mz_hclr()
	farm_size = get_world_size()
	total_drones = min(max_drones(), farm_size * farm_size)
	if total_drones == 2:
		pk_tab(0)
	elif total_drones == 4:
		if farm_size == 8:
			pk_tab(1)
		else:
			pk_tab(2)
	elif farm_size == 16:
		pk_tab(1)
	else:
		pk_tab(3)
	chained_rounds = 0
	if total_drones >= 2 and farm_size >= 6:
		# several rounds with the same drones: drone 0 harvests once the field has merged and
		# the others replant as soon as their cells are cut
		yield_per_round = farm_size * farm_size * 6 * lvl_mult(UNLOCK_PUMPKINS)
		replant_factor = PUMPKIN_CARROT_MULTIPLIER
		if farm_size >= 16:
			replant_factor = 0.92
		elif farm_size == 8 and total_drones == 4:
			replant_factor = 1.26
		elif farm_size == 8 and total_drones == 2:
			replant_factor = 1.26
		elif farm_size == 6:
			replant_factor = 1.50
		chained_rounds = (pumpkin_goal - num_items(ITEM_PUMPKIN) + yield_per_round - 1) // yield_per_round
		affordable_rounds = (num_items(ITEM_CARROT) + PUMPKIN_EXTRA_CARROT_CREDIT) // (farm_size * farm_size * get_cost(ENTITY_PUMPKIN)[ITEM_CARROT] * replant_factor)
		if affordable_rounds < chained_rounds:
			chained_rounds = affordable_rounds
			PUMPKIN_TO_CACTUS_ARGS = None
			PUMPKIN_TO_CACTUS_12X12_ARGS = None
	if chained_rounds < 2:
		PUMPKIN_TO_CACTUS_ARGS = None
		PUMPKIN_TO_CACTUS_12X12_ARGS = None
	if chained_rounds >= 2:
		fan(pk_job, 0, total_drones, total_drones, chained_rounds)
	else:
		fan(pk_job, 0, total_drones, total_drones, 0)
	if PUMPKIN_TO_CACTUS_12X12_ARGS == 0:
		if get_entity_type() != ENTITY_CACTUS:
			go_n(0, 0, farm_size)
		harvest()
		LAST_CACTUS_12X12_TIME = get_time()
	elif PUMPKIN_TO_CACTUS_ARGS == 0:
		# the cactus rounds ran on in pk_job: their last harvest, once every drone is back
		if get_entity_type() != ENTITY_CACTUS:
			go_n(0, 0, farm_size)
		harvest()
		LAST_CACTUS_16X16_TIME = get_time()
	elif get_entity_type() == ENTITY_PUMPKIN:
		pumpkins_before_harvest = num_items(ITEM_PUMPKIN)
		harvest()
		if farm_size == 16 and num_items(ITEM_PUMPKIN) - pumpkins_before_harvest >= 10000:
			LAST_CACTUS_16X16_TIME = get_time()
		elif farm_size == 12 and num_items(ITEM_PUMPKIN) - pumpkins_before_harvest >= 5000:
			global LAST_CACTUS_12X12_TIME
			LAST_CACTUS_12X12_TIME = get_time()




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






# ---- m3 unified 3-wide cactus engine v22 (m3_v22_orig.py) ----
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
	for tile_idx in range(tile_count):
		smaller_neighbor_1.append(hex_to_int[encoded_layout[tile_idx]])
		smaller_neighbor_2.append(hex_to_int[encoded_layout[tile_count + tile_idx]])
		dir_to_smaller_1.append(char_to_dir[encoded_layout[offset_dir_smaller_1 + tile_idx]])
		dir_to_smaller_2.append(char_to_dir[encoded_layout[offset_dir_smaller_2 + tile_idx]])
		smaller_neighbor_count.append(hex_to_int[encoded_layout[offset_smaller_count + tile_idx]])
		larger_neighbor_1.append(hex_to_int[encoded_layout[offset_larger_1 + tile_idx]])
		larger_neighbor_2.append(hex_to_int[encoded_layout[offset_larger_2 + tile_idx]])
		dir_to_larger_1.append(char_to_dir[encoded_layout[offset_dir_larger_1 + tile_idx]])
		dir_to_larger_2.append(char_to_dir[encoded_layout[offset_dir_larger_2 + tile_idx]])
		larger_neighbor_count.append(hex_to_int[encoded_layout[offset_larger_count + tile_idx]])
		coord_char_idx = offset_coords + tile_idx + tile_idx
		tile_coords.append((hex_to_int[encoded_layout[coord_char_idx]] - 4, hex_to_int[encoded_layout[coord_char_idx + 1]] - 4))
	has_external_neighbor = None
	offset_external_flags = offset_coords + offset_dir_smaller_1
	if len(encoded_layout) > offset_external_flags:
		has_external_neighbor = []
		for tile_idx in range(tile_count):
			has_external_neighbor.append(encoded_layout[offset_external_flags + tile_idx] == '1')
	x_step_table = FAST_MOVE_X_STEPS[world_size]
	y_step_table = FAST_MOVE_Y_STEPS[world_size]
	step_distances = []
	step_paths = []
	for from_idx in range(tile_count):
		from_x, from_y = tile_coords[from_idx]
		dist_row = []
		path_row = []
		for to_idx in range(tile_count):
			to_x, to_y = tile_coords[to_idx]
			move_steps = x_step_table[to_x - from_x] + y_step_table[to_y - from_y]
			dist_row.append(len(move_steps))
			path_row.append(move_steps)
		step_distances.append(dist_row)
		step_paths.append(path_row)
	return (smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, step_distances, has_external_neighbor, step_paths)

def b3_d12(drone_index, field_already_tilled):
	steps_west_south = (West, South)
	steps_west_south_2 = (West, South, South)
	steps_west_south_3 = (West, South, South, South)
	steps_west_2_south = (West, West, South)
	steps_west_2_south_2 = (West, West, South, South)
	steps_west_3_south = (West, West, West, South)
	steps_west_north = (West, North)
	steps_west_north_2 = (West, North, North)
	steps_west_2_north = (West, West, North)
	steps_west_2_north_2 = (West, West, North, North)
	steps_east_north = (East, North)
	steps_east_north_2 = (East, North, North)
	steps_east_north_3 = (East, North, North, North)
	steps_east_2_north = (East, East, North)
	steps_east_2_north_2 = (East, East, North, North)
	steps_east_3_north = (East, East, East, North)
	steps_east_south = (East, South)
	steps_east_south_2 = (East, South, South)
	steps_east_2_south = (East, East, South)
	steps_east_2_south_2 = (East, East, South, South)
	zone6_dist_matrix = ((0, 1, 2, 3, 4, 4), (1, 0, 1, 2, 3, 3), (2, 1, 0, 1, 2, 2), (3, 2, 1, 0, 1, 1), (4, 3, 2, 1, 0, 2), (4, 3, 2, 1, 2, 0))
	zone6_boundary_flags = (True, False, False, False, True, True)
	eight_south_dirs = (South, South, South, South, South, South, South, South)
	eight_north_dirs = (North, North, North, North, North, North, North, North)
	if drone_index == 0:
		sort_zones = (((6, 2, 3, 4, 8), (1, 2, 3, 4, 8), (South, West, South, South, South), (West, West, South, South, South), (2, 1, 1, 1, 1), (5, 0, 1, 2, 3), (5, 0, 1, 2, 7), (East, East, East, North, North), (East, East, East, North, East), (1, 1, 1, 1, 2), ((0, 1, 2, 3, 4), (1, 0, 1, 2, 3), (2, 1, 0, 1, 2), (3, 2, 1, 0, 1), (4, 3, 2, 1, 0)), (True, False, False, False, True), (((), STEPS_WEST_1, STEPS_WEST_2, steps_west_2_south, steps_west_2_south_2), (STEPS_EAST_1, (), STEPS_WEST_1, steps_west_south, steps_west_south_2), (STEPS_EAST_2, STEPS_EAST_1, (), STEPS_SOUTH_1, STEPS_SOUTH_2), (steps_east_2_north, steps_east_north, STEPS_NORTH_1, (), STEPS_SOUTH_1), (steps_east_2_north_2, steps_east_north_2, STEPS_NORTH_2, STEPS_NORTH_1, ()))), ((7, 2, 3, 5, 8, 10), (1, 2, 3, 4, 9, 8), (South, West, West, South, South, South), (West, West, West, West, West, West), (2, 1, 1, 2, 2, 2), (6, 0, 1, 2, 3, 3), (6, 0, 1, 2, 3, 3), (East, East, East, East, East, North), (East, East, East, East, East, North), (1, 1, 1, 1, 1, 1), zone6_dist_matrix, zone6_boundary_flags, (((), STEPS_WEST_1, STEPS_WEST_2, STEPS_WEST_3, STEPS_WEST_4, steps_west_3_south), (STEPS_EAST_1, (), STEPS_WEST_1, STEPS_WEST_2, STEPS_WEST_3, steps_west_2_south), (STEPS_EAST_2, STEPS_EAST_1, (), STEPS_WEST_1, STEPS_WEST_2, steps_west_south), (STEPS_EAST_3, STEPS_EAST_2, STEPS_EAST_1, (), STEPS_WEST_1, STEPS_SOUTH_1), (STEPS_EAST_4, STEPS_EAST_3, STEPS_EAST_2, STEPS_EAST_1, (), steps_east_south), (steps_east_3_north, steps_east_2_north, steps_east_north, STEPS_NORTH_1, steps_west_north, ()))))
		full_weird_route = (1, 11, (STEPS_NORTH_1,))
		safe_cactus_x = 7
		safe_cactus_y = 10
	elif drone_index == 1:
		sort_zones = (((7, 0, 1, 2, 3, 3), (7, 0, 1, 2, 3, 3), (West, West, West, West, South, West), (West, West, West, West, South, West), (1, 1, 1, 1, 1, 1), (6, 2, 3, 4, 8, 9), (1, 2, 3, 5, 9, 10), (North, East, East, North, North, North), (East, East, East, East, East, East), (2, 1, 1, 2, 2, 2), zone6_dist_matrix, zone6_boundary_flags, (((), STEPS_EAST_1, STEPS_EAST_2, STEPS_EAST_3, steps_east_3_north, STEPS_EAST_4), (STEPS_WEST_1, (), STEPS_EAST_1, STEPS_EAST_2, steps_east_2_north, STEPS_EAST_3), (STEPS_WEST_2, STEPS_WEST_1, (), STEPS_EAST_1, steps_east_north, STEPS_EAST_2), (STEPS_WEST_3, STEPS_WEST_2, STEPS_WEST_1, (), STEPS_NORTH_1, STEPS_EAST_1), (steps_west_3_south, steps_west_2_south, steps_west_south, STEPS_SOUTH_1, (), steps_east_south), (STEPS_WEST_4, STEPS_WEST_3, STEPS_WEST_2, STEPS_WEST_1, steps_west_north, ()))),)
		full_weird_route = (3, 2, ())
		safe_cactus_x = 9
		safe_cactus_y = 0
	elif drone_index == 2:
		sort_zones = (((4, 12, 3, 5, 5, 6, 7, 14), (4, 3, 4, 5, 5, 6, 7, 14), (South, South, South, West, South, South, South, South), (South, West, West, West, South, South, South, South), (1, 2, 2, 1, 1, 1, 1, 1), (8, 10, 9, 2, 0, 4, 5, 6), (9, 11, 10, 1, 2, 3, 5, 13), eight_north_dirs, (East, East, East, East, East, East, North, East), (2, 2, 2, 2, 2, 2, 1, 2), ((0, 4, 2, 3, 1, 2, 3, 4), (4, 0, 2, 1, 3, 2, 3, 4), (2, 2, 0, 1, 1, 2, 3, 4), (3, 1, 1, 0, 2, 1, 2, 3), (1, 3, 1, 2, 0, 1, 2, 3), (2, 2, 2, 1, 1, 0, 1, 2), (3, 3, 3, 2, 2, 1, 0, 1), (4, 4, 4, 3, 3, 2, 1, 0)), (True, True, True, False, False, False, False, True), (((), steps_east_2_south_2, steps_east_south, steps_east_south_2, STEPS_SOUTH_1, STEPS_SOUTH_2, STEPS_SOUTH_3, STEPS_SOUTH_4), (steps_west_2_north_2, (), steps_west_north, STEPS_WEST_1, steps_west_2_north, STEPS_WEST_2, steps_west_2_south, steps_west_2_south_2), (steps_west_north, steps_east_south, (), STEPS_SOUTH_1, STEPS_WEST_1, steps_west_south, steps_west_south_2, steps_west_south_3), (steps_west_north_2, STEPS_EAST_1, STEPS_NORTH_1, (), steps_west_north, STEPS_WEST_1, steps_west_south, steps_west_south_2), (STEPS_NORTH_1, steps_east_2_south, STEPS_EAST_1, steps_east_south, (), STEPS_SOUTH_1, STEPS_SOUTH_2, STEPS_SOUTH_3), (STEPS_NORTH_2, STEPS_EAST_2, steps_east_north, STEPS_EAST_1, STEPS_NORTH_1, (), STEPS_SOUTH_1, STEPS_SOUTH_2), (STEPS_NORTH_3, steps_east_2_north, steps_east_north_2, steps_east_north, STEPS_NORTH_2, STEPS_NORTH_1, (), STEPS_SOUTH_1), (STEPS_NORTH_4, steps_east_2_north_2, steps_east_north_3, steps_east_north_2, STEPS_NORTH_3, STEPS_NORTH_2, STEPS_NORTH_1, ()))),)
		full_weird_route = (1, 4, (STEPS_NORTH_4, steps_east_2_north_2))
		safe_cactus_x = 0
		safe_cactus_y = 1
	else:
		sort_zones = (((1, 2, 5, 11, 7, 6, 13, 14), (9, 2, 4, 12, 3, 7, 14, 11), eight_south_dirs, (West, South, West, West, West, West, West, West), (2, 1, 2, 2, 2, 2, 2, 2), (8, 0, 1, 10, 2, 2, 5, 4), (8, 0, 1, 4, 2, 2, 5, 5), (North, North, North, North, East, North, North, North), (North, North, North, East, East, North, North, East), (1, 1, 1, 2, 1, 1, 1, 2), ((0, 1, 2, 4, 3, 3, 4, 4), (1, 0, 1, 3, 2, 2, 3, 3), (2, 1, 0, 2, 1, 1, 2, 2), (4, 3, 2, 0, 1, 3, 4, 2), (3, 2, 1, 1, 0, 2, 3, 1), (3, 2, 1, 3, 2, 0, 1, 1), (4, 3, 2, 4, 3, 1, 0, 2), (4, 3, 2, 2, 1, 1, 2, 0)), (True, False, False, True, False, False, True, True), (((), STEPS_SOUTH_1, STEPS_SOUTH_2, steps_west_2_south_2, steps_west_south_2, STEPS_SOUTH_3, STEPS_SOUTH_4, steps_west_south_3), (STEPS_NORTH_1, (), STEPS_SOUTH_1, steps_west_2_south, steps_west_south, STEPS_SOUTH_2, STEPS_SOUTH_3, steps_west_south_2), (STEPS_NORTH_2, STEPS_NORTH_1, (), STEPS_WEST_2, STEPS_WEST_1, STEPS_SOUTH_1, STEPS_SOUTH_2, steps_west_south), (steps_east_2_north_2, steps_east_2_north, STEPS_EAST_2, (), STEPS_EAST_1, steps_east_2_south, steps_east_2_south_2, steps_east_south), (steps_east_north_2, steps_east_north, STEPS_EAST_1, STEPS_WEST_1, (), steps_east_south, steps_east_south_2, STEPS_SOUTH_1), (STEPS_NORTH_3, STEPS_NORTH_2, STEPS_NORTH_1, steps_west_2_north, steps_west_north, (), STEPS_SOUTH_1, STEPS_WEST_1), (STEPS_NORTH_4, STEPS_NORTH_3, STEPS_NORTH_2, steps_west_2_north_2, steps_west_north_2, STEPS_NORTH_1, (), steps_west_north), (steps_east_north_3, steps_east_north_2, steps_east_north, steps_west_north, STEPS_NORTH_1, STEPS_EAST_1, steps_east_south, ()))),)
		full_weird_route = (8, 5, ())
		safe_cactus_x = 10
		safe_cactus_y = 3
	if field_already_tilled:
		return (None, None, None, sort_zones, safe_cactus_x, safe_cactus_y, full_weird_route, full_weird_route)
	plant_start_x, plant_start_y, encoded_plant_moves, encoded_mid_stops, zone_headers = ((1, 1, 'SS,E,N,W,W,S,W,S,E,S,W,WN,N,W,W,W,WW,E,S,E,S,E,E,WS', '891011;981111ES;ba0111EENN;101110EENN', ((2, 11, 9, 5), (10, 11, 11, 6))), (7, 3, 'W,S,E,E,S,E,S,E,WW,W,W,WW,E,N,W,W,N,E,NN,ES,N,E,WN,W,W,N,E,WW,EN', '451111;541111ES;631111ES;721110ES;321111WWWW;411111ES', ((5, 0, 11, 6),)), (0, 1, 'N,EE,EN,W,N,WW,S,E,N,N,W,N,EN,E,N,WW,E,N,EN,EN,S,E,SS,EN,W,W', '491111;3a1111WN;181111WWSS;271111ES;361111ES', ((0, 5, 15, 8),)), (11, 1, 'WN,E,N,W,W,N,N,W,N,W,N,W,W,N,E,SS,ES,ES,EE,E,N,N,W,N,W,N,E,ES', 'a71111;671111WWWW;581111WN;761111EESS;851111ES', ((11, 6, 15, 8),)))[drone_index]
	plant_move_groups, mid_sort_stops = b3_dec(encoded_plant_moves, encoded_mid_stops)
	return ((plant_start_x, plant_start_y, plant_move_groups), mid_sort_stops, zone_headers, sort_zones, safe_cactus_x, safe_cactus_y, full_weird_route, full_weird_route)
# a cactus pre-round route: moves between plant stops (',') and the mid stops (6 chars + moves, ';')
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
def b3_gtc(grow_seconds, latest_ready_time):
	ready_time = get_time() + grow_seconds
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time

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

def b3_pk(step_count, latest_ready_time, can_water, is_first_round, dir_toward_larger, dir_toward_smaller, step_back_dir):
	cactus_entity = ENTITY_CACTUS
	water_item = ITEM_WATER
	finish_step_mode = 0
	if step_count > 20:
		step_count -= 20
		finish_step_mode = 2
	elif step_count > 10:
		step_count -= 10
		finish_step_mode = 1
		if dir_toward_larger == East:
			reverse_larger_dir = West
		else:
			reverse_larger_dir = South
	has_pending_mid = False
	min_water_level = 0.0
	base_water_target = 0.0
	if is_first_round:
		if can_water:
			base_water_target = 0.14
	last_step_idx = step_count - 1
	second_last_idx = step_count - 2
	third_last_idx = step_count - 3
	for step_idx in range(step_count):
		is_last_step = step_idx == last_step_idx
		should_track_water = is_first_round or step_count > 5 or step_idx >= third_last_idx
		target_water = base_water_target
		if should_track_water:
			if can_water:
				if is_last_step or (step_count <= 5 and step_idx >= second_last_idx):
					water_stock = num_items(water_item)
					if is_last_step:
						if water_stock >= 15:
							target_water = 0.55
						elif step_count == 2 and water_stock >= 4:
							target_water = 0.55
						elif water_stock >= 3:
							target_water = 0.25
					elif step_count == 2:
						if water_stock >= 3:
							target_water = 0.35
					elif water_stock >= 20:
						target_water = 0.28
		plant(cactus_entity)
		if should_track_water:
			water_level = get_water()
			if target_water > 0.0:
				if water_level < target_water:
					if num_items(water_item) >= 1:
						use_item(water_item)
						water_level = get_water()
			min_water_level = water_level
		cactus_size = measure()
		if has_pending_mid:
			if cactus_size <= 3:
				swap(dir_toward_smaller)
				plant(cactus_entity)
				if should_track_water:
					water_level = get_water()
					if water_level < min_water_level:
						min_water_level = water_level
				swap(step_back_dir)
				plant(cactus_entity)
				if should_track_water:
					water_level = get_water()
					if water_level < min_water_level:
						min_water_level = water_level
				has_pending_mid = False
				move(dir_toward_larger)
				plant(cactus_entity)
				latest_ready_time = b3_pk_gt(should_track_water, target_water, min_water_level, latest_ready_time)
				if not is_last_step:
					move(dir_toward_smaller)
				elif finish_step_mode == 1:
					move(reverse_larger_dir)
				elif finish_step_mode == 2:
					move(dir_toward_smaller)
				continue
			else:
				swap(step_back_dir)
				plant(cactus_entity)
				if should_track_water:
					water_level = get_water()
					if water_level < min_water_level:
						min_water_level = water_level
				cactus_size = measure()
				has_pending_mid = False
		if is_last_step:
			large_threshold = 5
			small_threshold = 9
		else:
			large_threshold = 6
			small_threshold = 3
		if cactus_size >= large_threshold:
			swap(dir_toward_larger)
			plant(cactus_entity)
			if should_track_water:
				water_level = get_water()
				if water_level < min_water_level:
					min_water_level = water_level
			move(dir_toward_smaller)
			plant(cactus_entity)
			latest_ready_time = b3_pk_gt(should_track_water, target_water, min_water_level, latest_ready_time)
			if not is_last_step:
				move(dir_toward_larger)
			elif finish_step_mode == 1:
				move(step_back_dir)
			elif finish_step_mode == 2:
				move(dir_toward_larger)
		elif cactus_size <= small_threshold:
			swap(dir_toward_smaller)
			plant(cactus_entity)
			if should_track_water:
				water_level = get_water()
				if water_level < min_water_level:
					min_water_level = water_level
			move(dir_toward_larger)
			plant(cactus_entity)
			latest_ready_time = b3_pk_gt(should_track_water, target_water, min_water_level, latest_ready_time)
			if not is_last_step:
				move(dir_toward_smaller)
			elif finish_step_mode == 1:
				move(reverse_larger_dir)
			elif finish_step_mode == 2:
				move(dir_toward_smaller)
		else:
			move(dir_toward_smaller)
			plant(cactus_entity)
			latest_ready_time = b3_pk_gt(should_track_water, target_water, min_water_level, latest_ready_time)
			move(dir_toward_larger)
			has_pending_mid = True
	return latest_ready_time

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

def b3_f3_u2(signal_ready_time, move_home_after, home_x, home_y):
	while get_time() < signal_ready_time:
		pass
	cactus_before_harvest = num_items(ITEM_CACTUS)
	use_item(ITEM_WEIRD_SUBSTANCE, 2)
	if move_home_after:
		go_n(home_x, home_y, 16)
	return cactus_before_harvest

def b3_pk_f3(round_idx, last_round_idx, latest_ready_time, round_start_weird, has_weird_reserve, drone_role, should_return_home, home_x, home_y):
	if round_idx < last_round_idx:
		move_home_after = should_return_home
		if should_return_home:
			if latest_ready_time - get_time() >= 0.018:
				go_n(home_x, home_y, 16)
				move_home_after = False
		current_weird_count = num_items(ITEM_WEIRD_SUBSTANCE)
		first_signal_time = latest_ready_time + 0.015
		if current_weird_count < 102000:
			if get_time() > first_signal_time:
				weird_spent_so_far = round_start_weird - current_weird_count
				if weird_spent_so_far >= 28:
					return b3_f3_u2(latest_ready_time + 0.048, move_home_after, home_x, home_y)
				if current_weird_count < 95000:
					if weird_spent_so_far >= 27:
						return b3_f3_u2(latest_ready_time + 0.048, move_home_after, home_x, home_y)
					if weird_spent_so_far >= 25:
						if current_weird_count < 85000:
							if current_weird_count < 2500 * round_idx + 12000:
								return b3_f3_u2(latest_ready_time + 0.048, move_home_after, home_x, home_y)
			if current_weird_count < 95000:
				if drone_role < 2:
					if round_idx < 9:
						if not has_weird_reserve:
							return b3_f3_u2(latest_ready_time + 0.048, move_home_after, home_x, home_y)
					elif round_idx >= 34:
						if current_weird_count < 73000:
							return b3_f3_u2(latest_ready_time + 0.048, move_home_after, home_x, home_y)
				elif round_idx >= 37:
					if current_weird_count < 73000:
						return b3_f3_u2(latest_ready_time + 0.048, move_home_after, home_x, home_y)
		while get_time() < first_signal_time:
			pass
		use_item(ITEM_WEIRD_SUBSTANCE)
		second_signal_time = latest_ready_time + 0.048
		while get_time() < second_signal_time:
			pass
		cactus_before_harvest = num_items(ITEM_CACTUS)
		use_item(ITEM_WEIRD_SUBSTANCE)
		if move_home_after:
			go_n(home_x, home_y, 16)
		return cactus_before_harvest
	final_round_wait_time = latest_ready_time + 0.062
	while get_time() < final_round_wait_time:
		pass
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

def b3_cj_fix_r0(tile_idx, smaller_neighbor_1, smaller_neighbor_2, dir_to_smaller_1, dir_to_smaller_2, smaller_neighbor_count, larger_neighbor_1, larger_neighbor_2, dir_to_larger_1, dir_to_larger_2, larger_neighbor_count, sortable_count, cactus_sizes, needs_recheck):
	small_count = smaller_neighbor_count[tile_idx]
	small_idx_1 = smaller_neighbor_1[tile_idx]
	small_dir_1 = dir_to_smaller_1[tile_idx]
	if small_count > 1:
		small_idx_2 = smaller_neighbor_2[tile_idx]
		small_dir_2 = dir_to_smaller_2[tile_idx]
	large_count = larger_neighbor_count[tile_idx]
	large_idx_1 = larger_neighbor_1[tile_idx]
	large_dir_1 = dir_to_larger_1[tile_idx]
	if large_count > 1:
		large_idx_2 = larger_neighbor_2[tile_idx]
		large_dir_2 = dir_to_larger_2[tile_idx]
	center_size = measure()
	while True:
		if small_count == 1:
			small_size_1 = measure(small_dir_1)
			while small_size_1 == None or small_size_1 > 9:
				small_size_1 = measure(small_dir_1)
			cactus_sizes[small_idx_1] = small_size_1
			if small_size_1 > center_size:
				swap(small_dir_1)
				cactus_sizes[small_idx_1] = center_size
				center_size = small_size_1
				if small_idx_1 < sortable_count:
					needs_recheck[small_idx_1] = True
				continue
		else:
			small_size_1 = measure(small_dir_1)
			while small_size_1 == None or small_size_1 > 9:
				small_size_1 = measure(small_dir_1)
			small_size_2 = measure(small_dir_2)
			while small_size_2 == None or small_size_2 > 9:
				small_size_2 = measure(small_dir_2)
			cactus_sizes[small_idx_1] = small_size_1
			cactus_sizes[small_idx_2] = small_size_2
			if small_size_1 >= small_size_2:
				if small_size_1 > center_size:
					swap(small_dir_1)
					cactus_sizes[small_idx_1] = center_size
					center_size = small_size_1
					if small_idx_1 < sortable_count:
						needs_recheck[small_idx_1] = True
					continue
			elif small_size_2 > center_size:
				swap(small_dir_2)
				cactus_sizes[small_idx_2] = center_size
				center_size = small_size_2
				if small_idx_2 < sortable_count:
					needs_recheck[small_idx_2] = True
				continue
		if large_count == 1:
			large_size_1 = measure(large_dir_1)
			while large_size_1 == None or large_size_1 > 9:
				large_size_1 = measure(large_dir_1)
			cactus_sizes[large_idx_1] = large_size_1
			if large_size_1 < center_size:
				swap(large_dir_1)
				cactus_sizes[large_idx_1] = center_size
				center_size = large_size_1
				if large_idx_1 < sortable_count:
					needs_recheck[large_idx_1] = True
				continue
		else:
			large_size_1 = measure(large_dir_1)
			while large_size_1 == None or large_size_1 > 9:
				large_size_1 = measure(large_dir_1)
			large_size_2 = measure(large_dir_2)
			while large_size_2 == None or large_size_2 > 9:
				large_size_2 = measure(large_dir_2)
			cactus_sizes[large_idx_1] = large_size_1
			cactus_sizes[large_idx_2] = large_size_2
			if large_size_1 <= large_size_2:
				if large_size_1 < center_size:
					swap(large_dir_1)
					cactus_sizes[large_idx_1] = center_size
					center_size = large_size_1
					if large_idx_1 < sortable_count:
						needs_recheck[large_idx_1] = True
					continue
			elif large_size_2 < center_size:
				swap(large_dir_2)
				cactus_sizes[large_idx_2] = center_size
				center_size = large_size_2
				if large_idx_2 < sortable_count:
					needs_recheck[large_idx_2] = True
				continue
		break
	cactus_sizes[tile_idx] = center_size


def b3_1l2u_hi(dir_smaller, dir_larger_1, dir_larger_2, center_size, smaller_size, larger_size_1, larger_size_2):
	if smaller_size > center_size:
		swap(dir_smaller)
		swap_temp = center_size
		center_size = smaller_size
		smaller_size = swap_temp
	if larger_size_1 <= larger_size_2:
		if larger_size_1 < center_size:
			swap(dir_larger_1)
			swap_temp = center_size
			center_size = larger_size_1
			larger_size_1 = swap_temp
			if smaller_size > center_size:
				swap(dir_smaller)
				swap_temp = center_size
				center_size = smaller_size
				smaller_size = swap_temp
				if larger_size_2 < center_size:
					swap(dir_larger_2)
					swap_temp = center_size
					center_size = larger_size_2
					larger_size_2 = swap_temp
					if smaller_size > center_size:
						swap(dir_smaller)
						swap_temp = center_size
						center_size = smaller_size
						smaller_size = swap_temp
	elif larger_size_2 < center_size:
		swap(dir_larger_2)
		swap_temp = center_size
		center_size = larger_size_2
		larger_size_2 = swap_temp
		if smaller_size > center_size:
			swap(dir_smaller)
			swap_temp = center_size
			center_size = smaller_size
			smaller_size = swap_temp
			if larger_size_1 < center_size:
				swap(dir_larger_1)
				swap_temp = center_size
				center_size = larger_size_1
				larger_size_1 = swap_temp
				if smaller_size > center_size:
					swap(dir_smaller)
					swap_temp = center_size
					center_size = smaller_size
					smaller_size = swap_temp
	return (center_size, smaller_size, larger_size_1, larger_size_2)

def b3_1l2u_lo(dir_larger, dir_smaller_1, dir_smaller_2, center_size, larger_size, smaller_size_1, smaller_size_2):
	if larger_size < center_size:
		swap(dir_larger)
		swap_temp = center_size
		center_size = larger_size
		larger_size = swap_temp
	if smaller_size_1 >= smaller_size_2:
		if smaller_size_1 > center_size:
			swap(dir_smaller_1)
			swap_temp = center_size
			center_size = smaller_size_1
			smaller_size_1 = swap_temp
			if larger_size < center_size:
				swap(dir_larger)
				swap_temp = center_size
				center_size = larger_size
				larger_size = swap_temp
				if smaller_size_2 > center_size:
					swap(dir_smaller_2)
					swap_temp = center_size
					center_size = smaller_size_2
					smaller_size_2 = swap_temp
					if larger_size < center_size:
						swap(dir_larger)
						swap_temp = center_size
						center_size = larger_size
						larger_size = swap_temp
	elif smaller_size_2 > center_size:
		swap(dir_smaller_2)
		swap_temp = center_size
		center_size = smaller_size_2
		smaller_size_2 = swap_temp
		if larger_size < center_size:
			swap(dir_larger)
			swap_temp = center_size
			center_size = larger_size
			larger_size = swap_temp
			if smaller_size_1 > center_size:
				swap(dir_smaller_1)
				swap_temp = center_size
				center_size = smaller_size_1
				smaller_size_1 = swap_temp
				if larger_size < center_size:
					swap(dir_larger)
					swap_temp = center_size
					center_size = larger_size
					larger_size = swap_temp
	return (center_size, larger_size, smaller_size_1, smaller_size_2)

def b3_jc_rep(dir_toward_larger, dir_toward_smaller, dir_into_band, dir_out_of_band, must_recheck_end, size_slot_a, size_slot_b, size_slot_c, size_slot_d, size_slot_e, size_slot_f, size_slot_g, size_slot_h, size_inner_neighbor, size_end_in_neighbor, size_end_lo_neighbor, negate_sizes):
	if not (size_slot_h <= size_slot_g <= size_slot_f):
		move(dir_toward_larger)
		current_slot = 1
	elif size_slot_e < size_slot_f:
		move(dir_toward_larger)
		move(dir_toward_larger)
		current_slot = 2
	elif not (size_slot_b >= size_slot_e <= size_slot_d):
		move(dir_toward_larger)
		move(dir_toward_larger)
		move(dir_toward_larger)
		current_slot = 0
	elif not (size_slot_c >= size_slot_d <= size_inner_neighbor):
		move(dir_toward_larger)
		move(dir_toward_larger)
		move(dir_toward_larger)
		move(dir_into_band)
		current_slot = 3
	elif not (size_slot_a >= size_slot_b <= size_slot_c):
		move(dir_toward_larger)
		move(dir_toward_larger)
		move(dir_toward_larger)
		move(dir_toward_larger)
		current_slot = 4
	elif must_recheck_end:
		current_slot = 5
	else:
		return
	while True:
		if current_slot <= 1:
			if current_slot:
				if size_slot_h > size_slot_g:
					swap(dir_toward_smaller)
					swap_temp = size_slot_g
					size_slot_g = size_slot_h
					size_slot_h = swap_temp
				if size_slot_f < size_slot_g:
					swap(dir_toward_larger)
					swap_temp = size_slot_g
					size_slot_g = size_slot_f
					size_slot_f = swap_temp
					if size_slot_h > size_slot_g:
						swap(dir_toward_smaller)
						swap_temp = size_slot_g
						size_slot_g = size_slot_h
						size_slot_h = swap_temp
				if not (size_end_lo_neighbor <= size_slot_h <= size_end_in_neighbor):
					move(dir_toward_smaller)
					current_slot = 5
				elif size_slot_e < size_slot_f:
					move(dir_toward_larger)
					current_slot = 2
				elif not (size_slot_b >= size_slot_e <= size_slot_d):
					move(dir_toward_larger)
					move(dir_toward_larger)
					current_slot = 0
				elif not (size_slot_c >= size_slot_d <= size_inner_neighbor):
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_into_band)
					current_slot = 3
				elif not (size_slot_a >= size_slot_b <= size_slot_c):
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_toward_larger)
					current_slot = 4
				elif must_recheck_end:
					move(dir_toward_smaller)
					current_slot = 5
				else:
					return
			else:
				size_slot_e, size_slot_f, size_slot_b, size_slot_d = b3_1l2u_hi(dir_toward_smaller, dir_toward_larger, dir_into_band, size_slot_e, size_slot_f, size_slot_b, size_slot_d)
				if size_slot_g > size_slot_f:
					move(dir_toward_smaller)
					current_slot = 2
				elif not (size_slot_c >= size_slot_d <= size_inner_neighbor):
					move(dir_into_band)
					current_slot = 3
				elif not (size_slot_a >= size_slot_b <= size_slot_c):
					move(dir_toward_larger)
					current_slot = 4
				elif size_slot_h > size_slot_g:
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 1
				elif not (size_end_lo_neighbor <= size_slot_h <= size_end_in_neighbor):
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				elif must_recheck_end:
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				else:
					return
		elif current_slot <= 3:
			if current_slot == 2:
				if size_slot_g > size_slot_f:
					swap(dir_toward_smaller)
					swap_temp = size_slot_f
					size_slot_f = size_slot_g
					size_slot_g = swap_temp
				if size_slot_e < size_slot_f:
					swap(dir_toward_larger)
					swap_temp = size_slot_f
					size_slot_f = size_slot_e
					size_slot_e = swap_temp
					if size_slot_g > size_slot_f:
						swap(dir_toward_smaller)
						swap_temp = size_slot_f
						size_slot_f = size_slot_g
						size_slot_g = swap_temp
				if size_slot_h > size_slot_g:
					move(dir_toward_smaller)
					current_slot = 1
				elif not (size_slot_b >= size_slot_e <= size_slot_d):
					move(dir_toward_larger)
					current_slot = 0
				elif not (size_end_lo_neighbor <= size_slot_h <= size_end_in_neighbor):
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				elif not (size_slot_c >= size_slot_d <= size_inner_neighbor):
					move(dir_toward_larger)
					move(dir_into_band)
					current_slot = 3
				elif not (size_slot_a >= size_slot_b <= size_slot_c):
					move(dir_toward_larger)
					move(dir_toward_larger)
					current_slot = 4
				elif must_recheck_end:
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				else:
					return
			else:
				while True:
					if size_slot_e > size_slot_d:
						swap(dir_out_of_band)
						swap_temp = size_slot_d
						size_slot_d = size_slot_e
						size_slot_e = swap_temp
					size_slot_c = measure(dir_toward_larger)
					size_inner_neighbor = measure(dir_into_band)
					if negate_sizes:
						size_slot_c = -size_slot_c
						size_inner_neighbor = -size_inner_neighbor
					if size_slot_c <= size_inner_neighbor:
						if size_slot_c < size_slot_d:
							swap(dir_toward_larger)
							swap_temp = size_slot_d
							size_slot_d = size_slot_c
							size_slot_c = swap_temp
							continue
					elif size_inner_neighbor < size_slot_d:
						swap(dir_into_band)
						swap_temp = size_slot_d
						size_slot_d = size_inner_neighbor
						size_inner_neighbor = swap_temp
						continue
					break
				if not (size_slot_f <= size_slot_e <= size_slot_b):
					move(dir_out_of_band)
					current_slot = 0
				elif size_slot_g > size_slot_f:
					move(dir_out_of_band)
					move(dir_toward_smaller)
					current_slot = 2
				elif not (size_slot_a >= size_slot_b <= size_slot_c):
					move(dir_out_of_band)
					move(dir_toward_larger)
					current_slot = 4
				elif size_slot_h > size_slot_g:
					move(dir_out_of_band)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 1
				elif not (size_end_lo_neighbor <= size_slot_h <= size_end_in_neighbor):
					move(dir_out_of_band)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				elif must_recheck_end:
					move(dir_out_of_band)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				else:
					return
		else:
			if current_slot == 4:
				size_slot_b, size_slot_e, size_slot_a, size_slot_c = b3_1l2u_hi(dir_toward_smaller, dir_toward_larger, dir_into_band, size_slot_b, size_slot_e, size_slot_a, size_slot_c)
				if not (size_slot_f <= size_slot_e <= size_slot_d):
					move(dir_toward_smaller)
					current_slot = 0
				elif size_slot_g > size_slot_f:
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 2
				elif not (size_slot_c >= size_slot_d <= size_inner_neighbor):
					move(dir_toward_smaller)
					move(dir_into_band)
					current_slot = 3
				elif size_slot_h > size_slot_g:
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 1
				elif not (size_end_lo_neighbor <= size_slot_h <= size_end_in_neighbor):
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				elif must_recheck_end:
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					move(dir_toward_smaller)
					current_slot = 5
				else:
					return
			else:
				must_recheck_end = False
				size_end_lo_neighbor = measure(dir_toward_smaller)
				while size_end_lo_neighbor == None:
					size_end_lo_neighbor = measure(dir_toward_smaller)
				size_end_in_neighbor = measure(dir_into_band)
				while size_end_in_neighbor == None:
					size_end_in_neighbor = measure(dir_into_band)
				if negate_sizes:
					size_end_lo_neighbor = -size_end_lo_neighbor
					size_end_in_neighbor = -size_end_in_neighbor
				while True:
					if size_end_lo_neighbor > size_slot_h:
						swap(dir_toward_smaller)
						size_slot_h = size_end_lo_neighbor
						size_end_lo_neighbor = measure(dir_toward_smaller)
						size_end_in_neighbor = measure(dir_into_band)
						if negate_sizes:
							size_end_lo_neighbor = -size_end_lo_neighbor
							size_end_in_neighbor = -size_end_in_neighbor
						continue
					if size_slot_g <= size_end_in_neighbor:
						if size_slot_g < size_slot_h:
							swap(dir_toward_larger)
							swap_temp = size_slot_h
							size_slot_h = size_slot_g
							size_slot_g = swap_temp
							size_end_lo_neighbor = measure(dir_toward_smaller)
							size_end_in_neighbor = measure(dir_into_band)
							if negate_sizes:
								size_end_lo_neighbor = -size_end_lo_neighbor
								size_end_in_neighbor = -size_end_in_neighbor
							continue
					elif size_end_in_neighbor < size_slot_h:
						swap(dir_into_band)
						size_slot_h = size_end_in_neighbor
						size_end_lo_neighbor = measure(dir_toward_smaller)
						size_end_in_neighbor = measure(dir_into_band)
						if negate_sizes:
							size_end_lo_neighbor = -size_end_lo_neighbor
							size_end_in_neighbor = -size_end_in_neighbor
						continue
					break
				if size_slot_f < size_slot_g:
					move(dir_toward_larger)
					current_slot = 1
				elif size_slot_e < size_slot_f:
					move(dir_toward_larger)
					move(dir_toward_larger)
					current_slot = 2
				elif not (size_slot_b >= size_slot_e <= size_slot_d):
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_toward_larger)
					current_slot = 0
				elif not (size_slot_c >= size_slot_d <= size_inner_neighbor):
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_into_band)
					current_slot = 3
				elif not (size_slot_a >= size_slot_b <= size_slot_c):
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_toward_larger)
					move(dir_toward_larger)
					current_slot = 4
				else:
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
	if water_level < 0.20:
		if can_water:
			if num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				water_level = get_water()
	if water_level > 0.30:
		ready_time = get_time() + 0.4672897196261682
	else:
		ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time

def b3_jw3(can_water, latest_ready_time):
	water_level = get_water()
	if water_level < 0.28:
		if can_water:
			if num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				water_level = get_water()
			elif water_level < 0.22:
				if num_items(ITEM_WATER) >= 3:
					use_item(ITEM_WATER)
					water_level = get_water()
	if water_level > 0.22:
		ready_time = get_time() + 0.5446623093681917
	else:
		ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		return ready_time
	return latest_ready_time

def b3_jc_fast_hi(dir_toward_larger, dir_toward_smaller, dir_into_band, dir_out_of_band, latest_ready_time, can_water):
	slot_f_planted = False
	slot_g_planted = False
	plant(ENTITY_CACTUS)
	measured_size = measure()
	if measured_size <= 4:
		size_slot_e = measured_size
		swap(dir_out_of_band)
		plant(ENTITY_CACTUS)
		measured_size = measure()
		if measured_size >= 5:
			size_inner_neighbor = measured_size
			swap(dir_into_band)
			plant(ENTITY_CACTUS)
			size_slot_c = measure()
			swap(dir_toward_larger)
		else:
			size_slot_c = measured_size
			swap(dir_toward_larger)
			plant(ENTITY_CACTUS)
			size_inner_neighbor = measure()
			swap(dir_into_band)
	else:
		size_inner_neighbor = measured_size
		swap(dir_into_band)
		plant(ENTITY_CACTUS)
		measured_size = measure()
		if measured_size <= 4:
			size_slot_e = measured_size
			swap(dir_out_of_band)
			plant(ENTITY_CACTUS)
			size_slot_c = measure()
			swap(dir_toward_larger)
		else:
			size_slot_c = measured_size
			swap(dir_toward_larger)
			plant(ENTITY_CACTUS)
			size_slot_e = measure()
			swap(dir_out_of_band)
	ready_time = get_time() + 1.0
	if ready_time > latest_ready_time:
		latest_ready_time = ready_time
	plant(ENTITY_CACTUS)
	size_slot_d = measure()
	size_slot_d, size_slot_e, size_slot_c, size_inner_neighbor = b3_1l2u_hi(dir_out_of_band, dir_toward_larger, dir_into_band, size_slot_d, size_slot_e, size_slot_c, size_inner_neighbor)
	move(dir_out_of_band)
	if size_slot_e <= 3:
		size_slot_f = size_slot_e
		swap(dir_toward_smaller)
		slot_f_planted = True
		plant(ENTITY_CACTUS)
		size_slot_e = measure()
	move(dir_toward_larger)
	plant(ENTITY_CACTUS)
	size_slot_a = measure()
	swap(dir_toward_larger)
	plant(ENTITY_CACTUS)
	size_slot_b = measure()
	size_slot_b, size_slot_e, size_slot_a, size_slot_c = b3_1l2u_hi(dir_toward_smaller, dir_toward_larger, dir_into_band, size_slot_b, size_slot_e, size_slot_a, size_slot_c)
	move(dir_toward_smaller)
	if slot_f_planted:
		size_slot_e, size_slot_f, size_slot_b, size_slot_d = b3_1l2u_hi(dir_toward_smaller, dir_toward_larger, dir_into_band, size_slot_e, size_slot_f, size_slot_b, size_slot_d)
	elif size_slot_b <= size_slot_d:
		if size_slot_b < size_slot_e:
			swap(dir_toward_larger)
			swap_temp = size_slot_b
			size_slot_b = size_slot_e
			size_slot_e = swap_temp
	elif size_slot_d < size_slot_e:
		swap(dir_into_band)
		swap_temp = size_slot_d
		size_slot_d = size_slot_e
		size_slot_e = swap_temp
	move(dir_toward_smaller)
	if not slot_f_planted:
		plant(ENTITY_CACTUS)
		measured_size = measure()
		if measured_size <= 2:
			size_slot_g = measured_size
			swap(dir_toward_smaller)
			slot_g_planted = True
			plant(ENTITY_CACTUS)
			size_slot_f = measure()
		else:
			size_slot_f = measured_size
	elif size_slot_f <= 2:
		size_slot_g = size_slot_f
		swap(dir_toward_smaller)
		slot_g_planted = True
		plant(ENTITY_CACTUS)
		size_slot_f = measure()
	latest_ready_time = b3_jw1(can_water, latest_ready_time)
	if size_slot_f > size_slot_e:
		swap(dir_toward_larger)
		swap_temp = size_slot_e
		size_slot_e = size_slot_f
		size_slot_f = swap_temp
	move(dir_toward_smaller)
	if not slot_g_planted:
		plant(ENTITY_CACTUS)
		size_slot_g = measure()
	latest_ready_time = b3_jw2(can_water, latest_ready_time)
	if size_slot_g > size_slot_f:
		swap(dir_toward_larger)
		swap_temp = size_slot_f
		size_slot_f = size_slot_g
		size_slot_g = swap_temp
	move(dir_toward_smaller)
	plant(ENTITY_CACTUS)
	size_slot_h = measure()
	latest_ready_time = b3_jw3(can_water, latest_ready_time)
	size_end_lo_neighbor = measure(dir_toward_smaller)
	size_end_in_neighbor = measure(dir_into_band)
	must_recheck_end = True
	if size_end_lo_neighbor != None:
		if size_end_in_neighbor != None:
			must_recheck_end = False
			while True:
				if size_end_lo_neighbor > size_slot_h:
					swap(dir_toward_smaller)
					size_slot_h = size_end_lo_neighbor
					size_end_lo_neighbor = measure(dir_toward_smaller)
					size_end_in_neighbor = measure(dir_into_band)
					continue
				if size_slot_g <= size_end_in_neighbor:
					if size_slot_g < size_slot_h:
						swap(dir_toward_larger)
						swap_temp = size_slot_h
						size_slot_h = size_slot_g
						size_slot_g = swap_temp
						size_end_lo_neighbor = measure(dir_toward_smaller)
						size_end_in_neighbor = measure(dir_into_band)
						continue
				elif size_end_in_neighbor < size_slot_h:
					swap(dir_into_band)
					size_slot_h = size_end_in_neighbor
					size_end_lo_neighbor = measure(dir_toward_smaller)
					size_end_in_neighbor = measure(dir_into_band)
					continue
				break
	if must_recheck_end:
		size_end_lo_neighbor = -1
		size_end_in_neighbor = 10
	b3_jc_rep(dir_toward_larger, dir_toward_smaller, dir_into_band, dir_out_of_band, must_recheck_end, size_slot_a, size_slot_b, size_slot_c, size_slot_d, size_slot_e, size_slot_f, size_slot_g, size_slot_h, size_inner_neighbor, size_end_in_neighbor, size_end_lo_neighbor, False)
	return latest_ready_time

def b3_jc_fast_lo(dir_toward_larger, dir_toward_smaller, dir_into_band, dir_out_of_band, latest_ready_time, can_water):
	slot_f_planted = False
	slot_g_planted = False
	plant(ENTITY_CACTUS)
	measured_size = measure()
	if measured_size >= 5:
		size_slot_e = measured_size
		swap(dir_out_of_band)
		plant(ENTITY_CACTUS)
		measured_size = measure()
		if measured_size <= 4:
			size_inner_neighbor = measured_size
			swap(dir_into_band)
			plant(ENTITY_CACTUS)
			size_slot_c = measure()
			swap(dir_toward_smaller)
		else:
			size_slot_c = measured_size
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			size_inner_neighbor = measure()
			swap(dir_into_band)
	else:
		size_inner_neighbor = measured_size
		swap(dir_into_band)
		plant(ENTITY_CACTUS)
		measured_size = measure()
		if measured_size >= 5:
			size_slot_e = measured_size
			swap(dir_out_of_band)
			plant(ENTITY_CACTUS)
			size_slot_c = measure()
			swap(dir_toward_smaller)
		else:
			size_slot_c = measured_size
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			size_slot_e = measure()
			swap(dir_out_of_band)
	ready_time = get_time() + 1.0
	if ready_time > latest_ready_time:
		latest_ready_time = ready_time
	plant(ENTITY_CACTUS)
	size_slot_d = measure()
	size_slot_d, size_slot_e, size_slot_c, size_inner_neighbor = b3_1l2u_lo(dir_out_of_band, dir_toward_smaller, dir_into_band, size_slot_d, size_slot_e, size_slot_c, size_inner_neighbor)
	move(dir_out_of_band)
	if size_slot_e >= 6:
		size_slot_f = size_slot_e
		swap(dir_toward_larger)
		slot_f_planted = True
		plant(ENTITY_CACTUS)
		size_slot_e = measure()
	move(dir_toward_smaller)
	plant(ENTITY_CACTUS)
	size_slot_a = measure()
	swap(dir_toward_smaller)
	plant(ENTITY_CACTUS)
	size_slot_b = measure()
	size_slot_b, size_slot_e, size_slot_a, size_slot_c = b3_1l2u_lo(dir_toward_larger, dir_toward_smaller, dir_into_band, size_slot_b, size_slot_e, size_slot_a, size_slot_c)
	move(dir_toward_larger)
	if slot_f_planted:
		size_slot_e, size_slot_f, size_slot_b, size_slot_d = b3_1l2u_lo(dir_toward_larger, dir_toward_smaller, dir_into_band, size_slot_e, size_slot_f, size_slot_b, size_slot_d)
	elif size_slot_b >= size_slot_d:
		if size_slot_b > size_slot_e:
			swap(dir_toward_smaller)
			swap_temp = size_slot_b
			size_slot_b = size_slot_e
			size_slot_e = swap_temp
	elif size_slot_d > size_slot_e:
		swap(dir_into_band)
		swap_temp = size_slot_d
		size_slot_d = size_slot_e
		size_slot_e = swap_temp
	move(dir_toward_larger)
	if not slot_f_planted:
		plant(ENTITY_CACTUS)
		measured_size = measure()
		if measured_size >= 7:
			size_slot_g = measured_size
			swap(dir_toward_larger)
			slot_g_planted = True
			plant(ENTITY_CACTUS)
			size_slot_f = measure()
		else:
			size_slot_f = measured_size
	elif size_slot_f >= 7:
		size_slot_g = size_slot_f
		swap(dir_toward_larger)
		slot_g_planted = True
		plant(ENTITY_CACTUS)
		size_slot_f = measure()
	latest_ready_time = b3_jw1(can_water, latest_ready_time)
	if size_slot_f < size_slot_e:
		swap(dir_toward_smaller)
		swap_temp = size_slot_e
		size_slot_e = size_slot_f
		size_slot_f = swap_temp
	move(dir_toward_larger)
	if not slot_g_planted:
		plant(ENTITY_CACTUS)
		size_slot_g = measure()
	latest_ready_time = b3_jw2(can_water, latest_ready_time)
	if size_slot_g < size_slot_f:
		swap(dir_toward_smaller)
		swap_temp = size_slot_f
		size_slot_f = size_slot_g
		size_slot_g = swap_temp
	move(dir_toward_larger)
	plant(ENTITY_CACTUS)
	size_slot_h = measure()
	latest_ready_time = b3_jw3(can_water, latest_ready_time)
	size_end_in_neighbor = measure(dir_into_band)
	size_end_hi_neighbor = measure(dir_toward_larger)
	must_recheck_end = True
	if size_end_in_neighbor != None:
		if size_end_hi_neighbor != None:
			must_recheck_end = False
			while True:
				if size_end_in_neighbor >= size_slot_g:
					if size_end_in_neighbor > size_slot_h:
						swap(dir_into_band)
						size_slot_h = size_end_in_neighbor
						size_end_in_neighbor = measure(dir_into_band)
						size_end_hi_neighbor = measure(dir_toward_larger)
						continue
				elif size_slot_g > size_slot_h:
					swap(dir_toward_smaller)
					swap_temp = size_slot_h
					size_slot_h = size_slot_g
					size_slot_g = swap_temp
					size_end_in_neighbor = measure(dir_into_band)
					size_end_hi_neighbor = measure(dir_toward_larger)
					continue
				if size_end_hi_neighbor < size_slot_h:
					swap(dir_toward_larger)
					size_slot_h = size_end_hi_neighbor
					size_end_in_neighbor = measure(dir_into_band)
					size_end_hi_neighbor = measure(dir_toward_larger)
					continue
				break
	if must_recheck_end:
		size_end_in_neighbor = -1
		size_end_hi_neighbor = 10
	b3_jc_rep(dir_toward_smaller, dir_toward_larger, dir_into_band, dir_out_of_band, must_recheck_end, -size_slot_a, -size_slot_b, -size_slot_c, -size_slot_d, -size_slot_e, -size_slot_f, -size_slot_g, -size_slot_h, -size_inner_neighbor, -size_end_in_neighbor, -size_end_hi_neighbor, True)
	return latest_ready_time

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

def b3_wl12_fn(zone_tile_count, zone_layout, tile_neighbor_tuples, tile_sizes, needs_check_flags, current_slot, check_external_neighbors):
	lower_neighbor_0, lower_neighbor_1, lower_dir_0, lower_dir_1, lower_neighbor_count, upper_neighbor_0, upper_neighbor_1, upper_dir_0, upper_dir_1, upper_neighbor_count, slot_dist_table, is_boundary_slot, slot_move_table = zone_layout
	prefer_higher_slot = False
	while True:
		best_slot = -1
		best_dist = 999
		dists_from_current = slot_dist_table[current_slot]
		if prefer_higher_slot:
			for slot_idx, slot_lower_0, slot_lower_1, slot_upper_0, slot_upper_1 in tile_neighbor_tuples:
				if needs_check_flags[slot_idx]:
					candidate_dist = dists_from_current[slot_idx]
					if candidate_dist < best_dist:
						if slot_idx < current_slot:
							candidate_dist += 20
							if candidate_dist >= best_dist:
								continue
						cactus_size = tile_sizes[slot_idx]
						if tile_sizes[slot_lower_0] <= cactus_size <= tile_sizes[slot_upper_0]:
							if tile_sizes[slot_lower_1] <= cactus_size <= tile_sizes[slot_upper_1]:
								needs_check_flags[slot_idx] = False
								continue
						best_dist = candidate_dist
						best_slot = slot_idx
		else:
			for slot_idx, slot_lower_0, slot_lower_1, slot_upper_0, slot_upper_1 in tile_neighbor_tuples:
				if needs_check_flags[slot_idx]:
					candidate_dist = dists_from_current[slot_idx]
					if candidate_dist < best_dist:
						if slot_idx > current_slot:
							candidate_dist += 20
							if candidate_dist >= best_dist:
								continue
						cactus_size = tile_sizes[slot_idx]
						if tile_sizes[slot_lower_0] <= cactus_size <= tile_sizes[slot_upper_0]:
							if tile_sizes[slot_lower_1] <= cactus_size <= tile_sizes[slot_upper_1]:
								needs_check_flags[slot_idx] = False
								continue
						best_dist = candidate_dist
						best_slot = slot_idx
		if best_slot < 0:
			break
		if best_slot > current_slot:
			prefer_higher_slot = True
		elif best_slot < current_slot:
			prefer_higher_slot = False
		for step_dir in slot_move_table[current_slot][best_slot]:
			move(step_dir)
		current_slot = best_slot
		needs_check_flags[current_slot] = False
		should_check_external = False
		if check_external_neighbors:
			if is_boundary_slot[current_slot]:
				should_check_external = True
		if should_check_external:
			b3_cj_fix_r0(current_slot, lower_neighbor_0, lower_neighbor_1, lower_dir_0, lower_dir_1, lower_neighbor_count, upper_neighbor_0, upper_neighbor_1, upper_dir_0, upper_dir_1, upper_neighbor_count, zone_tile_count, tile_sizes, needs_check_flags)
		else:
			cactus_size = tile_sizes[current_slot]
			has_two_lower = lower_neighbor_count[current_slot] > 1
			lower_slot_0 = lower_neighbor_0[current_slot]
			lower_swap_dir_0 = lower_dir_0[current_slot]
			if has_two_lower:
				lower_slot_1 = lower_neighbor_1[current_slot]
				lower_swap_dir_1 = lower_dir_1[current_slot]
			has_two_upper = upper_neighbor_count[current_slot] > 1
			upper_slot_0 = upper_neighbor_0[current_slot]
			upper_swap_dir_0 = upper_dir_0[current_slot]
			if has_two_upper:
				upper_slot_1 = upper_neighbor_1[current_slot]
				upper_swap_dir_1 = upper_dir_1[current_slot]
			while True:
				if has_two_lower:
					lower_size_0 = tile_sizes[lower_slot_0]
					lower_size_1 = tile_sizes[lower_slot_1]
					if lower_size_0 >= lower_size_1:
						if lower_size_0 > cactus_size:
							swap(lower_swap_dir_0)
							tile_sizes[lower_slot_0] = cactus_size
							cactus_size = lower_size_0
							if lower_slot_0 < zone_tile_count:
								needs_check_flags[lower_slot_0] = True
					elif lower_size_1 > cactus_size:
						swap(lower_swap_dir_1)
						tile_sizes[lower_slot_1] = cactus_size
						cactus_size = lower_size_1
						if lower_slot_1 < zone_tile_count:
							needs_check_flags[lower_slot_1] = True
				else:
					lower_size_0 = tile_sizes[lower_slot_0]
					if lower_size_0 > cactus_size:
						swap(lower_swap_dir_0)
						tile_sizes[lower_slot_0] = cactus_size
						cactus_size = lower_size_0
						if lower_slot_0 < zone_tile_count:
							needs_check_flags[lower_slot_0] = True
				if has_two_upper:
					upper_size_0 = tile_sizes[upper_slot_0]
					upper_size_1 = tile_sizes[upper_slot_1]
					if upper_size_0 <= upper_size_1:
						if upper_size_0 < cactus_size:
							swap(upper_swap_dir_0)
							tile_sizes[upper_slot_0] = cactus_size
							cactus_size = upper_size_0
							if upper_slot_0 < zone_tile_count:
								needs_check_flags[upper_slot_0] = True
							continue
					elif upper_size_1 < cactus_size:
						swap(upper_swap_dir_1)
						tile_sizes[upper_slot_1] = cactus_size
						cactus_size = upper_size_1
						if upper_slot_1 < zone_tile_count:
							needs_check_flags[upper_slot_1] = True
						continue
				else:
					upper_size_0 = tile_sizes[upper_slot_0]
					if upper_size_0 < cactus_size:
						swap(upper_swap_dir_0)
						tile_sizes[upper_slot_0] = cactus_size
						cactus_size = upper_size_0
						if upper_slot_0 < zone_tile_count:
							needs_check_flags[upper_slot_0] = True
						continue
				break
			tile_sizes[current_slot] = cactus_size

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

def b3_job12(drone_index, total_drones, round_args):
	world_size = 12
	if len(round_args) == 4:
		weird_modes, field_already_tilled, should_unlock_mazes, precomputed_plan = round_args
		plant_route, mid_sort_stops, zone_headers, sort_zones, safe_cactus_x, safe_cactus_y, full_weird_route, partial_weird_route = precomputed_plan
	else:
		weird_modes, field_already_tilled, should_unlock_mazes = round_args
		plant_route, mid_sort_stops, zone_headers, sort_zones, safe_cactus_x, safe_cactus_y, full_weird_route, partial_weird_route = b3_d12(drone_index, field_already_tilled)
	zone_neighbor_tuples = None
	if sort_zones:
		primary_sort_zone = sort_zones[0]
		zone_lower_0, zone_lower_1, zone_lower_dir_0, zone_lower_dir_1, zone_lower_count, zone_upper_0, zone_upper_1, zone_upper_dir_0, zone_upper_dir_1, zone_upper_count = primary_sort_zone[0], primary_sort_zone[1], primary_sort_zone[2], primary_sort_zone[3], primary_sort_zone[4], primary_sort_zone[5], primary_sort_zone[6], primary_sort_zone[7], primary_sort_zone[8], primary_sort_zone[9]
		zone_neighbor_tuples = []
		for slot_idx in range(len(zone_lower_0)):
			zone_neighbor_tuples.append((slot_idx, zone_lower_0[slot_idx], zone_lower_1[slot_idx], zone_upper_0[slot_idx], zone_upper_1[slot_idx]))
	total_rounds = len(weird_modes)
	cactus_entity = ENTITY_CACTUS
	water_item = ITEM_WATER
	weird_substance_item = ITEM_WEIRD_SUBSTANCE
	cactus_item = ITEM_CACTUS
	round_start_weird = num_items(weird_substance_item)
	if drone_index == 0:
		home_x = 1
		home_y = 0
	elif drone_index == 1:
		home_x = 3
		home_y = 2
	elif drone_index == 2:
		home_x = 3
		home_y = 10
	else:
		home_x = 8
		home_y = 5
	cactus_before_harvest = 0
	last_round_idx = total_rounds - 1
	for round_idx in range(total_rounds):
		if round_idx > 0:
			if drone_index != 0:
				while num_items(cactus_item) == cactus_before_harvest:
					continue
		weird_mode = weird_modes[round_idx]
		latest_ready_time = 0.0
		if field_already_tilled or round_idx > 0:
			if drone_index == 0:
				if round_idx == 0:
					go_n(1, 0, world_size)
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
				plant(cactus_entity)
				move(West)
				move(North)
				latest_ready_time = b3_jc_fast_lo(East, West, South, North, latest_ready_time, False)
				go_n(8, 9, world_size)
				b3_fm_nn()
				move(East)
				move(East)
				move(East)
				move(East)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_4 = measure()
				move(North)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_3 = measure()
				tile_size_4, tile_size_3 = b3_12_sw(tile_size_4, tile_size_3, South)
				move(North)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_2 = measure()
				tile_size_3, tile_size_2 = b3_12_sw(tile_size_3, tile_size_2, South)
				move(East)
				plant(cactus_entity)
				latest_ready_time = b3_wgw(latest_ready_time, 0.15)
				tile_size_1 = measure()
				tile_size_2, tile_size_1 = b3_12_sw(tile_size_2, tile_size_1, West)
				move(East)
				plant(cactus_entity)
				latest_ready_time = b3_wgw(latest_ready_time, 0.22)
				tile_size_0 = measure()
				tile_size_1, tile_size_0 = b3_12_sw(tile_size_1, tile_size_0, West)
				cactus_sizes = [tile_size_0, tile_size_1, tile_size_2, tile_size_3, tile_size_4, -1, 10, -1, 10]
				needs_recheck = [False, True, True, True, True]
				b3_cj_fix_r0(0, zone_lower_0, zone_lower_1, zone_lower_dir_0, zone_lower_dir_1, zone_lower_count, zone_upper_0, zone_upper_1, zone_upper_dir_0, zone_upper_dir_1, zone_upper_count, 5, cactus_sizes, needs_recheck)
				b3_wl12_fn(5, primary_sort_zone, zone_neighbor_tuples, cactus_sizes, needs_recheck, 0, True)
			elif drone_index == 1:
				if round_idx == 0:
					go_n(3, 2, world_size)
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
				plant(cactus_entity)
				center_size = measure()
				west_or_water = measure(West)
				south_size = measure(South)
				east_or_entity = measure(East)
				north_size = measure(North)
				center_size, west_or_water, south_size, east_or_entity, north_size = b3_srt(center_size, west_or_water, south_size, east_or_entity, north_size)
				for repeat_idx in range(3):
					move(East)
					move(South)
					b3_p2_12(East, South)
					plant(cactus_entity)
					west_or_water = south_size
					north_size = east_or_entity
					center_size = measure()
					south_size = measure(South)
					east_or_entity = measure(East)
					center_size, west_or_water, south_size, east_or_entity, north_size = b3_srt(center_size, west_or_water, south_size, east_or_entity, north_size)
				move(East)
				move(South)
				plant(cactus_entity)
				latest_ready_time = get_time() + 1.0
				move(East)
				move(South)
				latest_ready_time = b3_jc_fast_hi(East, West, North, South, latest_ready_time, False)
				go_n(7, 2, world_size)
				b3_fm_ns()
				move(West)
				move(West)
				move(West)
				move(West)
				b3_fm3()
			elif drone_index == 2:
				if round_idx == 0:
					go_n(3, 10, world_size)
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
				plant(cactus_entity)
				tile_size_8 = measure()
				swap(North)
				plant(cactus_entity)
				tile_size_9 = measure()
				swap(East)
				plant(cactus_entity)
				tile_size_0 = measure()
				tile_size_0, tile_size_8, tile_size_9 = b3_12_mn(tile_size_0, tile_size_8, tile_size_9, North, East)
				move(South)
				plant(cactus_entity)
				tile_size_4 = measure()
				tile_size_4, tile_size_0 = b3_12_sw(tile_size_4, tile_size_0, North)
				move(East)
				plant(cactus_entity)
				tile_size_10 = measure()
				swap(East)
				plant(cactus_entity)
				tile_size_2 = measure()
				tile_size_4, tile_size_2 = b3_12_sw(tile_size_4, tile_size_2, West)
				tile_size_2, tile_size_9, tile_size_10 = b3_12_mn(tile_size_2, tile_size_9, tile_size_10, North, East)
				move(South)
				move(East)
				plant(cactus_entity)
				tile_size_1 = measure()
				if tile_size_1 >= 5:
					tile_size_11 = tile_size_1
					swap(East)
					plant(cactus_entity)
					tile_size_12 = measure()
					swap(South)
				else:
					tile_size_12 = tile_size_1
					swap(South)
					plant(cactus_entity)
					tile_size_11 = measure()
					swap(East)
				plant(cactus_entity)
				tile_size_1 = measure()
				latest_ready_time = get_time() + 1.0
				while True:
					if tile_size_12 > tile_size_1:
						swap(South)
						temp_value = tile_size_1
						tile_size_1 = tile_size_12
						tile_size_12 = temp_value
						continue
					if tile_size_10 < tile_size_11:
						if tile_size_10 < tile_size_1:
							swap(North)
							temp_value = tile_size_1
							tile_size_1 = tile_size_10
							tile_size_10 = temp_value
							continue
					elif tile_size_11 < tile_size_1:
						swap(East)
						temp_value = tile_size_1
						tile_size_1 = tile_size_11
						tile_size_11 = temp_value
						continue
					break
				move(West)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_3 = measure()
				tile_size_3, tile_size_2, tile_size_1 = b3_12_mn(tile_size_3, tile_size_2, tile_size_1, North, East)
				move(West)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_5 = measure()
				tile_size_5, tile_size_4, tile_size_3 = b3_12_mn(tile_size_5, tile_size_4, tile_size_3, North, East)
				move(South)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_6 = measure()
				tile_size_6, tile_size_5 = b3_12_sw(tile_size_6, tile_size_5, North)
				move(South)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_7 = measure()
				cactus_sizes = [tile_size_0, tile_size_1, tile_size_2, tile_size_3, tile_size_4, tile_size_5, tile_size_6, tile_size_7, tile_size_8, tile_size_9, tile_size_10, tile_size_11, tile_size_12, -1, -1]
				needs_recheck = [True, True, True, True, True, True, True, False]
				b3_cj_fix_r0(7, zone_lower_0, zone_lower_1, zone_lower_dir_0, zone_lower_dir_1, zone_lower_count, zone_upper_0, zone_upper_1, zone_upper_dir_0, zone_upper_dir_1, zone_upper_count, 8, cactus_sizes, needs_recheck)
				b3_wl12_fn(8, primary_sort_zone, zone_neighbor_tuples, cactus_sizes, needs_recheck, 7, True)
			else:
				if round_idx == 0:
					go_n(8, 5, world_size)
				b3_p2_12(East, South)
				b3_p2_12(North, West)
				plant(cactus_entity)
				b3_fm3()
				move(West)
				move(North)
				b3_p2_12(North, West)
				plant(cactus_entity)
				b3_fm2()
				move(West)
				move(North)
				b3_p2_12(North, West)
				plant(cactus_entity)
				b3_fm2()
				move(West)
				move(North)
				plant(cactus_entity)
				b3_fm3()
				move(East)
				move(East)
				move(East)
				move(East)
				b3_p2_12(East, South)
				plant(cactus_entity)
				b3_fm3()
				move(East)
				move(South)
				b3_p2_12(East, South)
				plant(cactus_entity)
				temp_value = get_time() + 0.99
				if temp_value > latest_ready_time:
					latest_ready_time = temp_value
				b3_fm2()
				move(West)
				move(South)
				move(South)
				move(South)
				tile_size_10 = measure(North)
				tile_size_12 = measure(West)
				plant(cactus_entity)
				tile_size_11 = measure()
				swap(South)
				plant(cactus_entity)
				tile_size_3 = measure()
				tile_size_3, tile_size_11, tile_size_12, tile_size_10 = b3_s3_12(tile_size_3, tile_size_11, tile_size_12, tile_size_10)
				move(East)
				plant(cactus_entity)
				tile_size_4 = measure()
				tile_size_3, tile_size_4 = b3_12_sw(tile_size_3, tile_size_4, West)
				move(South)
				plant(cactus_entity)
				tile_size_14 = measure()
				swap(South)
				plant(cactus_entity)
				tile_size_7 = measure()
				tile_size_7, tile_size_14, tile_size_11, tile_size_4 = b3_s3_12(tile_size_7, tile_size_14, tile_size_11, tile_size_4)
				move(East)
				plant(cactus_entity)
				tile_size_5 = measure()
				tile_size_7, tile_size_5 = b3_12_sw(tile_size_7, tile_size_5, West)
				latest_ready_time = get_time() + 1.0
				move(South)
				west_or_water = get_water()
				plant(cactus_entity)
				tile_size_13 = measure()
				swap(South)
				plant(cactus_entity)
				latest_ready_time = b3_gt1(west_or_water, latest_ready_time)
				tile_size_6 = measure()
				tile_size_6, tile_size_13, tile_size_14, tile_size_5 = b3_s3_12(tile_size_6, tile_size_13, tile_size_14, tile_size_5)
				move(North)
				move(North)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_2 = measure()
				if tile_size_5 > tile_size_4:
					if tile_size_5 > tile_size_2:
						swap(South)
						temp_value = tile_size_2
						tile_size_2 = tile_size_5
						tile_size_5 = temp_value
				elif tile_size_4 > tile_size_2:
					swap(West)
					temp_value = tile_size_2
					tile_size_2 = tile_size_4
					tile_size_4 = temp_value
				move(North)
				plant(cactus_entity)
				latest_ready_time = b3_wg0(latest_ready_time)
				tile_size_1 = measure()
				tile_size_2, tile_size_1 = b3_12_sw(tile_size_2, tile_size_1, South)
				move(North)
				tile_size_8 = measure(North)
				tile_size_9 = measure(West)
				plant(cactus_entity)
				latest_ready_time = b3_wgw(latest_ready_time, 0.15)
				tile_size_0 = measure()
				tile_size_0, tile_size_1, tile_size_9, tile_size_8 = b3_s3_12(tile_size_0, tile_size_1, tile_size_9, tile_size_8)
				cactus_sizes = [tile_size_0, tile_size_1, tile_size_2, tile_size_3, tile_size_4, tile_size_5, tile_size_6, tile_size_7, tile_size_8, tile_size_9, tile_size_10, tile_size_11, tile_size_12, tile_size_13, tile_size_14]
				needs_recheck = [False, True, True, True, True, True, True, True]
				b3_wl12_fn(8, sort_zones[0], zone_neighbor_tuples, cactus_sizes, needs_recheck, 0, False)
		else:
			go_n(plant_route[0], plant_route[1], world_size)
			b3_pl_cac()
			for move_group in plant_route[2]:
				for move_dir in move_group:
					move(move_dir)
				b3_pl_cac()
			latest_ready_time = get_time() + 1.0
			first_mid_stop = mid_sort_stops[0]
			go_n(first_mid_stop[0], first_mid_stop[1], world_size)
			b3_fix_mid(first_mid_stop[2], first_mid_stop[3], first_mid_stop[4], first_mid_stop[5])
			for mid_stop_idx in range(1, len(mid_sort_stops)):
				mid_stop = mid_sort_stops[mid_stop_idx]
				for move_dir in mid_stop[6]:
					move(move_dir)
				b3_fix_mid(mid_stop[2], mid_stop[3], mid_stop[4], mid_stop[5])
			for zone_idx in range(len(sort_zones)):
				b3_cj_sort_fj(zone_headers[zone_idx], sort_zones[zone_idx], world_size)
		latest_ready_time += 0.025
		weird_route = None
		if weird_mode == 2:
			weird_route = full_weird_route
		elif weird_mode == 1 and not (round_idx == last_round_idx and drone_index == 1):
			weird_route = partial_weird_route
		if weird_route != None:
			go_n(weird_route[0], weird_route[1], world_size)
			while get_entity_type() != cactus_entity:
				continue
			weird_move_groups = weird_route[2]
			weird_move_count = len(weird_move_groups)
			if weird_move_count == 0 and round_idx < last_round_idx and drone_index != 0:
				while get_time() < latest_ready_time:
					continue
				cactus_before_harvest = num_items(cactus_item)
			if num_items(weird_substance_item) >= 1:
				use_item(weird_substance_item)
			for weird_move_idx in range(weird_move_count):
				for move_dir in weird_move_groups[weird_move_idx]:
					move(move_dir)
				while get_entity_type() != cactus_entity:
					continue
				if weird_move_idx == weird_move_count - 1 and round_idx < last_round_idx and drone_index != 0:
					while get_time() < latest_ready_time:
						continue
					cactus_before_harvest = num_items(cactus_item)
				if num_items(weird_substance_item) >= 1:
					use_item(weird_substance_item)
		if round_idx < last_round_idx:
			if drone_index == 0:
				go_n(home_x, home_y, world_size)
				while get_time() < latest_ready_time:
					continue
				expected_weird_spent = 6
				if weird_mode:
					expected_weird_spent = 7
				weird_sync_target = round_start_weird - expected_weird_spent
				while num_items(weird_substance_item) > weird_sync_target:
					continue
				while not can_harvest():
					continue
				harvest()
				if should_unlock_mazes:
					if round_idx == 0:
						unlock(Unlocks.Mazes)
				round_start_weird = num_items(weird_substance_item)
			else:
				if weird_route != None:
					go_n(home_x, home_y, world_size)
				elif get_time() < latest_ready_time + 0.002:
					go_n(home_x, home_y, world_size)
					while get_time() < latest_ready_time:
						continue
					cactus_before_harvest = num_items(cactus_item)
					use_item(weird_substance_item)
					use_item(weird_substance_item)
				else:
					while get_time() < latest_ready_time:
						continue
					cactus_before_harvest = num_items(cactus_item)
					if get_entity_type() != cactus_entity:
						go_n(safe_cactus_x, safe_cactus_y, world_size)
					use_item(weird_substance_item)
					use_item(weird_substance_item)
					go_n(home_x, home_y, world_size)
		else:
			final_wait_deadline = latest_ready_time + 0.062
			while get_time() < final_wait_deadline:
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

def b3_d12_run2(can_water, is_first_round, is_fast_mode):
	b3_p2_12(East, South)
	plant(ENTITY_CACTUS)
	latest_ready_time = get_time() + 1.0
	b3_fm3()
	move(South)
	move(East)
	tile_8_size = measure(West)
	tile_7_size = measure(North)
	tile_3_preplanted = False
	tile_2_preplanted = False
	tile_1_preplanted = False
	plant(ENTITY_CACTUS)
	tile_4_size = measure()
	if tile_4_size >= 8:
		tile_3_size = tile_4_size
		swap(East)
		tile_3_preplanted = True
		plant(ENTITY_CACTUS)
		tile_4_size = measure()
	while True:
		if tile_8_size > tile_4_size:
			swap(West)
			swap_temp_size = tile_8_size
			tile_8_size = tile_4_size
			tile_4_size = swap_temp_size
			continue
		if tile_7_size < tile_4_size:
			swap(North)
			swap_temp_size = tile_7_size
			tile_7_size = tile_4_size
			tile_4_size = swap_temp_size
			continue
		break
	latest_ready_time = get_time() + 1.0
	move(East)
	if not tile_3_preplanted:
		plant(ENTITY_CACTUS)
		tile_3_size = measure()
	if tile_3_size >= 8:
		tile_2_size = tile_3_size
		swap(East)
		tile_2_preplanted = True
		plant(ENTITY_CACTUS)
		tile_3_size = measure()
	if tile_4_size > tile_3_size:
		swap(West)
		swap_temp_size = tile_4_size
		tile_4_size = tile_3_size
		tile_3_size = swap_temp_size
	move(East)
	if not tile_2_preplanted:
		plant(ENTITY_CACTUS)
		tile_2_size = measure()
	if tile_2_size >= 8:
		tile_1_size = tile_2_size
		swap(North)
		tile_1_preplanted = True
		plant(ENTITY_CACTUS)
		tile_2_size = measure()
	latest_ready_time = b3_gt1(get_water(), latest_ready_time)
	if tile_3_size > tile_2_size:
		swap(West)
		swap_temp_size = tile_3_size
		tile_3_size = tile_2_size
		tile_2_size = swap_temp_size
	move(North)
	if not tile_1_preplanted:
		plant(ENTITY_CACTUS)
		tile_1_size = measure()
	latest_ready_time = b3_gt1(get_water(), latest_ready_time)
	if tile_2_size > tile_1_size:
		swap(South)
		swap_temp_size = tile_2_size
		tile_2_size = tile_1_size
		tile_1_size = swap_temp_size
	move(North)
	plant(ENTITY_CACTUS)
	tile_0_size = measure()
	if is_fast_mode:
		water_level = get_water()
		if water_level < 0.30:
			if water_level < 0.25:
				if num_items(ITEM_WATER) >= 3:
					use_item(ITEM_WATER)
					water_level = get_water()
			elif num_items(ITEM_WATER) >= 14:
				use_item(ITEM_WATER, 2)
				water_level = get_water()
	else:
		water_level = b3_cw(can_water, 0.50, 15)
	latest_ready_time = b3_gt1(water_level, latest_ready_time)
	if tile_1_size > tile_0_size:
		swap(South)
		swap_temp_size = tile_1_size
		tile_1_size = tile_0_size
		tile_0_size = swap_temp_size
	move(West)
	plant(ENTITY_CACTUS)
	if is_fast_mode:
		tile_6_water = b3_w34()
	else:
		tile_6_water = b3_cw(can_water, 0.55, 15)
	latest_ready_time = b3_gt1(tile_6_water, latest_ready_time)
	move(North)
	plant(ENTITY_CACTUS)
	if is_fast_mode:
		water_level = b3_w34()
	else:
		water_level = b3_cw(can_water, 0.55, 15)
	swap(East)
	plant(ENTITY_CACTUS)
	plant_time = get_time()
	capped_water = water_level
	if tile_6_water < capped_water:
		capped_water = tile_6_water
	if is_fast_mode:
		if capped_water > 0.4:
			ready_time = plant_time + 0.3968253968253968
		else:
			ready_time = plant_time + 0.2631578947368421 / (0.2631578947368421 + capped_water)
	else:
		if is_first_round:
			if capped_water > 0.28:
				capped_water = 0.28
		elif capped_water > 0.4:
			capped_water = 0.4
		ready_time = plant_time + 0.2631578947368421 / (0.2631578947368421 + capped_water)
	if ready_time > latest_ready_time:
		latest_ready_time = ready_time
	b3_fm3()
	tile_6_size = measure(South)
	move(East)
	if is_fast_mode:
		water_level = b3_w34()
	else:
		water_level = b3_cw(can_water, 0.55, 15)
	ready_time = plant_time + 0.2631578947368421 / (0.2631578947368421 + water_level)
	if ready_time > latest_ready_time:
		latest_ready_time = ready_time
	tile_5_size = measure()
	move(South)
	current_tile = 0
	while True:
		if current_tile == 0:
			if tile_1_size >= tile_6_size:
				if tile_1_size > tile_0_size:
					swap(South)
					swap_temp_size = tile_0_size
					tile_0_size = tile_1_size
					tile_1_size = swap_temp_size
			elif tile_6_size > tile_0_size:
				swap(West)
				swap_temp_size = tile_0_size
				tile_0_size = tile_6_size
				tile_6_size = swap_temp_size
			if tile_5_size < tile_0_size:
				swap(North)
				swap_temp_size = tile_0_size
				tile_0_size = tile_5_size
				tile_5_size = swap_temp_size
				if tile_1_size >= tile_6_size:
					if tile_1_size > tile_0_size:
						swap(South)
						swap_temp_size = tile_0_size
						tile_0_size = tile_1_size
						tile_1_size = swap_temp_size
				elif tile_6_size > tile_0_size:
					swap(West)
					swap_temp_size = tile_0_size
					tile_0_size = tile_6_size
					tile_6_size = swap_temp_size
			if tile_2_size > tile_1_size:
				move(South)
				current_tile = 1
			elif tile_3_size > tile_2_size:
				move(South)
				move(South)
				current_tile = 2
			elif tile_4_size > tile_3_size:
				move(South)
				move(South)
				move(West)
				current_tile = 3
			elif not (tile_8_size <= tile_4_size <= tile_7_size):
				move(South)
				move(South)
				move(West)
				move(West)
				current_tile = 4
			else:
				return latest_ready_time
		elif current_tile == 1:
			if tile_2_size > tile_1_size:
				swap(South)
				swap_temp_size = tile_1_size
				tile_1_size = tile_2_size
				tile_2_size = swap_temp_size
			if tile_0_size < tile_1_size:
				swap(North)
				swap_temp_size = tile_1_size
				tile_1_size = tile_0_size
				tile_0_size = swap_temp_size
				if tile_2_size > tile_1_size:
					swap(South)
					swap_temp_size = tile_1_size
					tile_1_size = tile_2_size
					tile_2_size = swap_temp_size
			if not (tile_6_size <= tile_0_size <= tile_5_size):
				move(North)
				current_tile = 0
			elif tile_3_size > tile_2_size:
				move(South)
				current_tile = 2
			elif tile_4_size > tile_3_size:
				move(South)
				move(West)
				current_tile = 3
			elif not (tile_8_size <= tile_4_size <= tile_7_size):
				move(South)
				move(West)
				move(West)
				current_tile = 4
			else:
				return latest_ready_time
		elif current_tile == 2:
			if tile_3_size > tile_2_size:
				swap(West)
				swap_temp_size = tile_2_size
				tile_2_size = tile_3_size
				tile_3_size = swap_temp_size
			if tile_1_size < tile_2_size:
				swap(North)
				swap_temp_size = tile_2_size
				tile_2_size = tile_1_size
				tile_1_size = swap_temp_size
				if tile_3_size > tile_2_size:
					swap(West)
					swap_temp_size = tile_2_size
					tile_2_size = tile_3_size
					tile_3_size = swap_temp_size
			if tile_0_size < tile_1_size:
				move(North)
				current_tile = 1
			elif tile_4_size > tile_3_size:
				move(West)
				current_tile = 3
			elif not (tile_6_size <= tile_0_size <= tile_5_size):
				move(North)
				move(North)
				current_tile = 0
			elif not (tile_8_size <= tile_4_size <= tile_7_size):
				move(West)
				move(West)
				current_tile = 4
			else:
				return latest_ready_time
		elif current_tile == 3:
			if tile_4_size > tile_3_size:
				swap(West)
				swap_temp_size = tile_3_size
				tile_3_size = tile_4_size
				tile_4_size = swap_temp_size
			if tile_2_size < tile_3_size:
				swap(East)
				swap_temp_size = tile_3_size
				tile_3_size = tile_2_size
				tile_2_size = swap_temp_size
				if tile_4_size > tile_3_size:
					swap(West)
					swap_temp_size = tile_3_size
					tile_3_size = tile_4_size
					tile_4_size = swap_temp_size
			if tile_1_size < tile_2_size:
				move(East)
				current_tile = 2
			elif not (tile_8_size <= tile_4_size <= tile_7_size):
				move(West)
				current_tile = 4
			elif tile_0_size < tile_1_size:
				move(East)
				move(North)
				current_tile = 1
			elif not (tile_6_size <= tile_0_size <= tile_5_size):
				move(East)
				move(North)
				move(North)
				current_tile = 0
			else:
				return latest_ready_time
		elif current_tile == 4:
			tile_4_size, tile_8_size, tile_7_size, tile_3_size = b3_1l2u_hi(West, North, East, tile_4_size, tile_8_size, tile_7_size, tile_3_size)
			if tile_2_size < tile_3_size:
				move(East)
				current_tile = 3
			elif tile_1_size < tile_2_size:
				move(East)
				move(East)
				current_tile = 2
			elif tile_0_size < tile_1_size:
				move(East)
				move(East)
				move(North)
				current_tile = 1
			elif not (tile_6_size <= tile_0_size <= tile_5_size):
				move(East)
				move(East)
				move(North)
				move(North)
				current_tile = 0
			else:
				return latest_ready_time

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

def b3_s3(has_deferred_cactus, latest_ready_time, dir_toward_larger, dir_toward_smaller, step_back_dir, exit_dir_after_larger, exit_dir_after_smaller):
	plant(ENTITY_CACTUS)
	center_water_level = get_water()
	cactus_size = measure()
	exit_move_dir = None
	if has_deferred_cactus:
		has_deferred_cactus = False
		if cactus_size <= 3:
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			move(dir_toward_larger)
			plant(ENTITY_CACTUS)
			exit_move_dir = dir_toward_smaller
		else:
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			cactus_size = measure()
	if not exit_move_dir:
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
			has_deferred_cactus = True
	latest_ready_time = b3_gt(get_water(), center_water_level, latest_ready_time)
	move(exit_move_dir)
	plant(ENTITY_CACTUS)
	center_water_level = get_water()
	if center_water_level < 0.14:
		water_stock = num_items(ITEM_WATER)
		if water_stock >= 16:
			center_water_level = b3_wt2(center_water_level, water_stock)
	cactus_size = measure()
	exit_move_dir = None
	if has_deferred_cactus:
		has_deferred_cactus = False
		if cactus_size <= 3:
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			move(dir_toward_larger)
			plant(ENTITY_CACTUS)
			exit_move_dir = dir_toward_smaller
		else:
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			cactus_size = measure()
	if not exit_move_dir:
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
			has_deferred_cactus = True
	water_level = get_water()
	if water_level < 0.14:
		water_stock = num_items(ITEM_WATER)
		if water_stock >= 16:
			water_level = b3_wt2(water_level, water_stock)
	latest_ready_time = b3_gt(water_level, center_water_level, latest_ready_time)
	move(exit_move_dir)
	plant(ENTITY_CACTUS)
	center_water_level = get_water()
	if center_water_level < 0.34:
		water_stock = num_items(ITEM_WATER)
		if water_stock >= 12:
			center_water_level = b3_wt2(center_water_level, water_stock)
		elif center_water_level < 0.22:
			if water_stock >= 3:
				center_water_level = b3_wt2(center_water_level, water_stock)
	cactus_size = measure()
	exit_move_dir = None
	if has_deferred_cactus:
		if cactus_size <= 3:
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			move(dir_toward_larger)
			plant(ENTITY_CACTUS)
			exit_move_dir = exit_dir_after_larger
		else:
			swap(step_back_dir)
			plant(ENTITY_CACTUS)
			cactus_size = measure()
	if not exit_move_dir:
		if cactus_size >= 5:
			swap(dir_toward_larger)
			plant(ENTITY_CACTUS)
			move(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			exit_move_dir = exit_dir_after_smaller
		else:
			swap(dir_toward_smaller)
			plant(ENTITY_CACTUS)
			move(dir_toward_larger)
			plant(ENTITY_CACTUS)
			exit_move_dir = exit_dir_after_larger
	water_level = get_water()
	if water_level < 0.34:
		water_stock = num_items(ITEM_WATER)
		if water_stock >= 12:
			water_level = b3_wt2(water_level, water_stock)
		elif water_level < 0.22:
			if water_stock >= 3:
				water_level = b3_wt2(water_level, water_stock)
	latest_ready_time = b3_gt(water_level, center_water_level, latest_ready_time)
	move(exit_move_dir)
	return latest_ready_time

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

def b3_job16(drone_index, total_drones, round_args):
	farm_size = 16
	make_weird_harvest, total_rounds, can_water, was_recent_round, has_ample_weird_stock, unused_start_time = round_args
	weird_stock_before = num_items(ITEM_WEIRD_SUBSTANCE)
	use_fast_weird_sync = make_weird_harvest and total_rounds >= 7
	must_return_home = drone_index > 8
	sort_zone_data = None
	if drone_index == 3 or drone_index == 5:
		drone_role = 0
		if drone_index == 3:
			start_x, start_y = 2, 11
		else:
			start_x, start_y = 4, 13
		safe_cactus_x, safe_cactus_y = start_x, start_y
		dir_toward_larger, dir_toward_smaller, step_back_dir, step_back_from_larger_dir, diagonal_step_dir_1, diagonal_step_dir_2 = East, South, North, West, West, North
	elif drone_index == 7 or drone_index == 2 or drone_index == 4 or drone_index == 6:
		drone_role = 1
		if drone_index == 7 or drone_index == 2:
			if drone_index == 7:
				start_x, start_y = 9, 12
			else:
				start_x, start_y = 1, 8
			first_larger_dir, first_smaller_dir, second_larger_dir, second_smaller_dir = North, West, East, South
			dir_toward_larger, dir_toward_smaller, step_back_dir, diagonal_step_dir_1, diagonal_step_dir_2 = East, South, North, West, North
		else:
			if drone_index == 4:
				start_x, start_y = 11, 2
			else:
				start_x, start_y = 13, 4
			first_larger_dir, first_smaller_dir, second_larger_dir, second_smaller_dir = East, South, North, West
			dir_toward_larger, dir_toward_smaller, step_back_dir, diagonal_step_dir_1, diagonal_step_dir_2 = North, West, East, East, South
		safe_cactus_x, safe_cactus_y = start_x, start_y
	elif drone_index in CACTUS_JUNCTION_DRONE_CONFIG:
		drone_role = 2
		start_x, start_y, safe_cactus_x, safe_cactus_y, zone_table_index = {9: (1, 4, 0, 5, 0), 10: (8, 1, 9, 0, 1), 11: (1, 12, 0, 13, 0), 13: (3, 14, 3, 14, 3), 14: (14, 7, 14, 7, 4), 15: (11, 14, 11, 14, 3)}[drone_index]
		junction_config = CACTUS_JUNCTION_DRONE_CONFIG[drone_index]
		if not was_recent_round:
			sort_zone_data = b3_fj16(zone_table_index)
	elif drone_index == 12:
		drone_role = 3
		start_x, start_y, safe_cactus_x, safe_cactus_y = 12, 1, 13, 0
		if not was_recent_round:
			sort_zone_data = b3_fj16(2)
	elif drone_index == 0 or drone_index == 1:
		drone_role = 4
		if drone_index == 0:
			start_x, start_y, second_spot_x, second_spot_y, third_spot_dir = 14, 11, 15, 13, North
		else:
			start_x, start_y, second_spot_x, second_spot_y, third_spot_dir = 4, 1, 2, 0, West
		safe_cactus_x, safe_cactus_y = start_x, start_y
	else:
		drone_role = 5
		start_x, start_y, safe_cactus_x, safe_cactus_y = 8, 13, 8, 13
	cactus_stock_before_harvest = 0
	last_round_index = total_rounds - 1
	first_loop_round = 0
	if not was_recent_round:
		plant_route_info, midpoint_fixes, junction_metadata = b3_r0_16(drone_index)
		latest_ready_time = 0.0
		round_zero_start_time = get_time()
		go_n(plant_route_info[0], plant_route_info[1], farm_size)
		route_step_groups = plant_route_info[2]
		route_tile_count = len(route_step_groups) + 1
		for route_tile_index in range(route_tile_count):
			if route_tile_index > 0:
				for move_dir in route_step_groups[route_tile_index - 1]:
					move(move_dir)
			entity_or_east_size = get_entity_type()
			if entity_or_east_size != ENTITY_CACTUS:
				if get_ground_type() != GROUND_SOIL:
					till()
				elif entity_or_east_size != None:
					till()
					till()
				plant(ENTITY_CACTUS)
			water_or_west_size = get_water()
			if can_water:
				water_stock = num_items(ITEM_WATER)
				if drone_index == 4 and route_tile_index < 3 and water_or_west_size < 0.72 and water_stock >= 2:
					water_doses = (0.72 - water_or_west_size) // 0.25 + 1
					if water_doses > water_stock - 1:
						water_doses = water_stock - 1
					if water_doses >= 1:
						use_item(ITEM_WATER, water_doses)
						water_or_west_size = get_water()
				elif ((drone_index == 0 or drone_index == 1) and route_tile_index >= 7 and water_or_west_size < 0.50 and water_stock >= 2) or ((drone_index == 2 or drone_index == 4 or drone_index == 6 or drone_index == 7) and route_tile_index >= route_tile_count - 3 and water_or_west_size < 0.50 and water_stock >= 2) or ((drone_index == 3 or drone_index == 5 or drone_index == 8) and route_tile_index >= route_tile_count - 2 and water_or_west_size < 0.50 and water_stock >= 2):
					water_doses = (0.50 - water_or_west_size) // 0.25 + 1
					if water_doses > water_stock - 1:
						water_doses = water_stock - 1
					if water_doses >= 1:
						use_item(ITEM_WATER, water_doses)
						water_or_west_size = get_water()
				elif water_or_west_size < 0.12 and water_stock >= 1:
					use_item(ITEM_WATER)
					water_or_west_size = get_water()
				elif water_or_west_size < 0.25 and water_stock > 18:
					use_item(ITEM_WATER)
					water_or_west_size = get_water()
			latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
		if junction_metadata != None:
			if not make_weird_harvest:
				while get_time() < round_zero_start_time + 0.85:
					pass
		if len(midpoint_fixes) > 0:
			first_midpoint = midpoint_fixes[0]
			go_n(first_midpoint[0], first_midpoint[1], farm_size)
			b3_fix_mid(first_midpoint[2], first_midpoint[3], first_midpoint[4], first_midpoint[5])
			for midpoint_index in range(1, len(midpoint_fixes)):
				midpoint_fix = midpoint_fixes[midpoint_index]
				for move_dir in midpoint_fix[6]:
					move(move_dir)
				b3_fix_mid(midpoint_fix[2], midpoint_fix[3], midpoint_fix[4], midpoint_fix[5])
		if junction_metadata != None:
			if make_weird_harvest:
				while get_time() < round_zero_start_time + 0.85:
					pass
			b3_cj_sort_fj(junction_metadata, sort_zone_data, farm_size)
		latest_ready_time += 0.132
		if make_weird_harvest:
			if not use_fast_weird_sync:
				for weird_tile_x, weird_tile_y in b3_wc_16(drone_index):
					go_n(weird_tile_x, weird_tile_y, farm_size)
					if num_items(ITEM_WEIRD_SUBSTANCE) >= 1:
						if get_entity_type() == ENTITY_CACTUS:
							use_item(ITEM_WEIRD_SUBSTANCE)
		if last_round_index > 0:
			if drone_index == 0:
				go_n(start_x, start_y, farm_size)
				while get_time() < latest_ready_time:
					pass
				expected_weird_spent = 30
				if not use_fast_weird_sync and make_weird_harvest:
					expected_weird_spent = 77
				weird_sync_target = weird_stock_before - expected_weird_spent
				while num_items(ITEM_WEIRD_SUBSTANCE) > weird_sync_target:
					pass
				while not can_harvest():
					pass
				harvest()
				weird_stock_before = num_items(ITEM_WEIRD_SUBSTANCE)
			else:
				return_home_after_signal = True
				if get_time() < latest_ready_time + 0.002:
					go_n(start_x, start_y, farm_size)
					return_home_after_signal = False
				elif get_entity_type() != ENTITY_CACTUS:
					go_n(safe_cactus_x, safe_cactus_y, farm_size)
				while get_time() < latest_ready_time + 0.007:
					pass
				if use_fast_weird_sync and (not has_ample_weird_stock and drone_role <= 1 or num_items(ITEM_WEIRD_SUBSTANCE) <= weird_stock_before - 26):
					while get_time() < latest_ready_time:
						pass
					cactus_stock_before_harvest = num_items(ITEM_CACTUS)
					use_item(ITEM_WEIRD_SUBSTANCE, 2)
				else:
					use_item(ITEM_WEIRD_SUBSTANCE)
					while get_time() < latest_ready_time:
						pass
					cactus_stock_before_harvest = num_items(ITEM_CACTUS)
					use_item(ITEM_WEIRD_SUBSTANCE)
				if return_home_after_signal:
					go_n(start_x, start_y, farm_size)
		else:
			while get_time() < latest_ready_time:
				pass
		first_loop_round = 1
	main_loop_end_round = total_rounds
	if can_water and use_fast_weird_sync:
		main_loop_end_round = 1
	for round_index in range(first_loop_round, main_loop_end_round):
		if round_index > 0:
			if drone_index != 0:
				while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
					pass
				round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
		else:
			go_n(start_x, start_y, farm_size)
			if PUMPKIN_TO_CACTUS_ARGS != None:
				unlock_wait_deadline = get_time() + 30.0
				# (out of carrots: the harvester has given up on the last pumpkin)
				carrot_giveup_deadline = get_time() + 6.0
				pumpkin_carrot_cost = get_cost(ENTITY_PUMPKIN)[ITEM_CARROT]
				while num_unlocked(UNLOCK_CACTUS) < 3:
					current_time = get_time()
					if current_time > unlock_wait_deadline or (current_time > carrot_giveup_deadline and num_items(ITEM_CARROT) < pumpkin_carrot_cost):
						return -1
				weird_stock_before = num_items(ITEM_WEIRD_SUBSTANCE)
			round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
		if drone_role == 0:
			if round_index == 0:
				latest_ready_time = b3_pk(15, 0.0, can_water, True, dir_toward_larger, dir_toward_smaller, step_back_dir)
			else:
				latest_ready_time = b3_pk(15, 0.0, can_water, False, dir_toward_larger, dir_toward_smaller, step_back_dir)
			b3_fm3()
			for loop_step in range(3):
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				b3_fm2()
			move(diagonal_step_dir_1)
			move(diagonal_step_dir_2)
			if drone_index == 3:
				b3_fm_nw()
			else:
				b3_fm_nn()
		elif drone_role == 1:
			latest_ready_time = b3_rl1_cross(first_larger_dir, first_smaller_dir, second_larger_dir, second_smaller_dir)
			if round_index == 0:
				latest_ready_time = b3_pk(23, latest_ready_time, can_water, True, dir_toward_larger, dir_toward_smaller, step_back_dir)
			else:
				latest_ready_time = b3_pk(23, latest_ready_time, can_water, False, dir_toward_larger, dir_toward_smaller, step_back_dir)
			plant(ENTITY_CACTUS)
			water_or_west_size = b3_cw(can_water, 0.55, 12)
			capped_water = water_or_west_size
			if round_index >= 2:
				if num_items(ITEM_WATER) >= 8:
					if capped_water > 0.42:
						capped_water = 0.42
				elif capped_water > 0.36:
					capped_water = 0.36
			elif capped_water > 0.28:
				capped_water = 0.28
			ready_time = get_time() + 0.2631578947368421 / (0.2631578947368421 + capped_water)
			if ready_time > latest_ready_time:
				latest_ready_time = ready_time
			if drone_index == 7:
				b3_fm_ne()
			else:
				b3_fm3()
			for loop_step in range(3):
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				b3_fm2()
			move(diagonal_step_dir_1)
			move(diagonal_step_dir_2)
			b3_fm3()
			if can_water and drone_index == 6 and num_items(ITEM_WATER) >= 5:
				if round_index == 1 or round_index == 14 or round_index == 28:
					move(first_larger_dir)
					side_tile_water = get_water()
					if side_tile_water < 0.75:
						use_item(ITEM_WATER, (0.75 - side_tile_water) // 0.25 + 1)
					move(second_smaller_dir)
				elif round_index == 2 or round_index == 15 or round_index == 29:
					move(first_smaller_dir)
					side_tile_water = get_water()
					if side_tile_water < 0.75:
						use_item(ITEM_WATER, (0.75 - side_tile_water) // 0.25 + 1)
					move(second_larger_dir)
		elif drone_role == 2:
			latest_ready_time = b3_jc_plant_sort(junction_config, sort_zone_data, 0.0, can_water)
			if can_water and drone_index == 14 and round_index % 10 == 1:
				go_n(start_x, start_y, farm_size)
				move(West)
				drone_14_west_water = get_water()
				if drone_14_west_water < 0.85 and num_items(ITEM_WATER) >= 4:
					water_doses = (0.85 - drone_14_west_water) // 0.25 + 1
					if water_doses > 3:
						water_doses = 3
					use_item(ITEM_WATER, water_doses)
		elif drone_role == 3:
			latest_ready_time = b3_d12_run2(can_water, round_index == 0, False)
		elif drone_role == 4:
			if round_index == 0:
				latest_ready_time = b3_pk(1, 0.0, can_water, True, East, South, North)
			elif round_index % 12 == 0:
				latest_ready_time = b3_pk(1, 0.0, can_water, False, East, South, North)
			else:
				b3_p2_12(East, South)
				plant(ENTITY_CACTUS)
				latest_ready_time = get_time() + 1.0
			go_n(second_spot_x, second_spot_y, farm_size)
			plant(ENTITY_CACTUS)
			water_or_west_size = get_water()
			latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
			move(third_spot_dir)
			b3_p2_12(North, West)
			plant(ENTITY_CACTUS)
			water_or_west_size = get_water()
			if water_or_west_size > 0.18:
				water_or_west_size = 0.18
			latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
			if drone_index == 0:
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
			if round_index == 0:
				latest_ready_time = b3_pk(12, latest_ready_time, can_water, True, East, South, North)
			elif can_water:
				latest_ready_time = b3_pk_f2(latest_ready_time, East, South, North, West)
			else:
				latest_ready_time = b3_pk(12, latest_ready_time, False, False, East, South, North)
			b3_fm2()
			move(West)
			move(North)
			if drone_index == 0:
				b3_fm_nn()
			else:
				b3_fm_nw()
			move(East)
			move(East)
			move(South)
			move(South)
			b3_fm3()
		else:
			latest_ready_time = b3_pk(2, 0.0, False, round_index == 0, North, West, East)
			go_n(7, 2, farm_size)
			if round_index == 0:
				latest_ready_time = b3_pk(12, latest_ready_time, can_water, True, North, West, East)
			elif can_water:
				latest_ready_time = b3_pk_f2(latest_ready_time, North, West, East, South)
			else:
				latest_ready_time = b3_pk(12, latest_ready_time, False, False, North, West, East)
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
		if round_index == 0:
			if make_weird_harvest:
				if not use_fast_weird_sync:
					for weird_tile_x, weird_tile_y in b3_wc_16(drone_index):
						go_n(weird_tile_x, weird_tile_y, farm_size)
						if num_items(ITEM_WEIRD_SUBSTANCE) >= 1:
							if get_entity_type() == ENTITY_CACTUS:
								use_item(ITEM_WEIRD_SUBSTANCE)
		if round_index < last_round_index:
			if drone_index == 0:
				harvest_wait_deadline = latest_ready_time + 0.048
				while get_time() < harvest_wait_deadline:
					pass
				expected_weird_spent = 30
				if not use_fast_weird_sync and make_weird_harvest and round_index == 0:
					expected_weird_spent = 77
				weird_sync_target = weird_stock_before - expected_weird_spent
				while num_items(ITEM_WEIRD_SUBSTANCE) > weird_sync_target:
					pass
				while not can_harvest():
					pass
				if round_index == 0:
					total_rounds = min(total_rounds, 1 + num_items(ITEM_PUMPKIN) // 1544)
					last_round_index = total_rounds - 1
				harvest()
				weird_stock_before = num_items(ITEM_WEIRD_SUBSTANCE)
			else:
				return_home_after_signal = must_return_home
				if must_return_home and latest_ready_time - get_time() >= 0.05:
					go_n(start_x, start_y, farm_size)
					return_home_after_signal = False
				weird_stock_now = num_items(ITEM_WEIRD_SUBSTANCE)
				use_single_weird_burst = False
				if use_fast_weird_sync and weird_stock_now < 95000:
					if get_time() > latest_ready_time + 0.015:
						if weird_stock_now <= round_weird_stock - 28 or (weird_stock_now <= round_weird_stock - 26 and weird_stock_now < 2500 * round_index + 12000):
							use_single_weird_burst = True
					if (not has_ample_weird_stock and round_index < 9 and drone_role <= 1) or (round_index >= 34 and weird_stock_now < 73000 and drone_role <= 1) or (round_index >= 37 and weird_stock_now < 73000):
						use_single_weird_burst = True
				if use_single_weird_burst:
					harvest_wait_deadline = latest_ready_time + 0.048
					while get_time() < harvest_wait_deadline:
						pass
					if round_index == 0:
						total_rounds = min(total_rounds, 1 + num_items(ITEM_PUMPKIN) // 1544)
						last_round_index = total_rounds - 1
					cactus_stock_before_harvest = num_items(ITEM_CACTUS)
					use_item(ITEM_WEIRD_SUBSTANCE, 2)
				else:
					first_signal_deadline = latest_ready_time + 0.015
					while get_time() < first_signal_deadline:
						pass
					use_item(ITEM_WEIRD_SUBSTANCE)
					harvest_wait_deadline = latest_ready_time + 0.048
					while get_time() < harvest_wait_deadline:
						pass
					if round_index == 0:
						total_rounds = min(total_rounds, 1 + num_items(ITEM_PUMPKIN) // 1544)
						last_round_index = total_rounds - 1
					cactus_stock_before_harvest = num_items(ITEM_CACTUS)
					use_item(ITEM_WEIRD_SUBSTANCE)
				if return_home_after_signal:
					go_n(start_x, start_y, farm_size)
		else:
			final_round_deadline = latest_ready_time + 0.062
			while get_time() < final_round_deadline:
				pass
	if can_water and use_fast_weird_sync and total_rounds > 1:
		if drone_role == 0:
			is_drone_3 = drone_index == 3
			for round_index in range(1, total_rounds):
				while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
					pass
				round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
				has_deferred_cactus = False
				plant(ENTITY_CACTUS)
				cactus_size = measure()
				has_deferred_cactus = b3_rl0_step(cactus_size)
				plant(ENTITY_CACTUS)
				cactus_size = measure()
				if has_deferred_cactus:
					if cactus_size <= 3:
						swap(South)
						plant(ENTITY_CACTUS)
						swap(North)
						plant(ENTITY_CACTUS)
						has_deferred_cactus = False
						move(East)
						plant(ENTITY_CACTUS)
						move(South)
					else:
						swap(North)
						plant(ENTITY_CACTUS)
						cactus_size = measure()
						has_deferred_cactus = False
						has_deferred_cactus = b3_rl0_step(cactus_size)
				else:
					has_deferred_cactus = b3_rl0_step(cactus_size)
				latest_ready_time = get_time() + 0.99
				latest_ready_time = b3_s3(has_deferred_cactus, latest_ready_time, dir_toward_larger, dir_toward_smaller, step_back_dir, step_back_from_larger_dir, step_back_dir)
				b3_fm3()
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				center_cactus_size = measure()
				water_or_west_size = measure(West)
				south_cactus_size = measure(South)
				entity_or_east_size = measure(East)
				north_cactus_size = measure(North)
				center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size = b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				south_cactus_size = water_or_west_size
				entity_or_east_size = north_cactus_size
				center_cactus_size = measure()
				water_or_west_size = measure(West)
				north_cactus_size = measure(North)
				center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size = b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				south_cactus_size = water_or_west_size
				entity_or_east_size = north_cactus_size
				center_cactus_size = measure()
				water_or_west_size = measure(West)
				north_cactus_size = measure(North)
				b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				if is_drone_3:
					b3_fm_nw()
				else:
					b3_fm_nn()
				cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 0, False, start_x, start_y)
		elif drone_role == 1:
			is_drone_7 = drone_index == 7
			is_drone_6 = drone_index == 6
			moves_west_then_north = diagonal_step_dir_1 == West
			drone_6_water_schedule = (0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
			for round_index in range(1, total_rounds):
				while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
					pass
				round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
				latest_ready_time = b3_rl1_cross(first_larger_dir, first_smaller_dir, second_larger_dir, second_smaller_dir)
				latest_ready_time = b3_s3(False, latest_ready_time, dir_toward_larger, dir_toward_smaller, step_back_dir, dir_toward_smaller, dir_toward_larger)
				plant(ENTITY_CACTUS)
				water_or_west_size = get_water()
				if water_or_west_size < 0.36:
					water_stock_now = num_items(ITEM_WATER)
					if water_or_west_size < 0.24:
						if water_stock_now >= 18:
							use_item(ITEM_WATER, 3)
							water_or_west_size = get_water()
						elif water_stock_now >= 12:
							use_item(ITEM_WATER, 2)
							water_or_west_size = get_water()
						elif water_or_west_size < 0.22:
							if water_stock_now >= 3:
								use_item(ITEM_WATER)
								water_or_west_size = get_water()
					elif water_stock_now >= 12:
						use_item(ITEM_WATER, 2)
						water_or_west_size = get_water()
				if water_or_west_size <= 0.28:
					latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
				elif round_index >= 2:
					if water_or_west_size <= 0.36:
						latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
					elif num_items(ITEM_WATER) >= 8:
						if water_or_west_size > 0.42:
							latest_ready_time = b3_gtc(0.3852080123266564, latest_ready_time)
						else:
							latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
					else:
						latest_ready_time = b3_gtc(0.4222972972972973, latest_ready_time)
				else:
					latest_ready_time = b3_gtc(0.4844961240310078, latest_ready_time)
				if is_drone_7:
					b3_fm_ne()
				else:
					b3_fm3()
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				center_cactus_size = measure()
				water_or_west_size = measure(West)
				south_cactus_size = measure(South)
				entity_or_east_size = measure(East)
				north_cactus_size = measure(North)
				center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size = b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				center_cactus_size = measure()
				if moves_west_then_north:
					south_cactus_size = water_or_west_size
					entity_or_east_size = north_cactus_size
					water_or_west_size = measure(West)
					north_cactus_size = measure(North)
				else:
					water_or_west_size = south_cactus_size
					north_cactus_size = entity_or_east_size
					south_cactus_size = measure(South)
					entity_or_east_size = measure(East)
				center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size = b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				center_cactus_size = measure()
				if moves_west_then_north:
					south_cactus_size = water_or_west_size
					entity_or_east_size = north_cactus_size
					water_or_west_size = measure(West)
					north_cactus_size = measure(North)
				else:
					water_or_west_size = south_cactus_size
					north_cactus_size = entity_or_east_size
					south_cactus_size = measure(South)
					entity_or_east_size = measure(East)
				b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(diagonal_step_dir_1)
				move(diagonal_step_dir_2)
				b3_fm3()
				if is_drone_6:
					drone_6_water_mode = drone_6_water_schedule[round_index]
					if drone_6_water_mode:
						if num_items(ITEM_WATER) >= 5:
							if drone_6_water_mode == 1:
								move(first_larger_dir)
								side_tile_water = get_water()
								if side_tile_water < 0.75:
									use_item(ITEM_WATER, (0.75 - side_tile_water) // 0.25 + 1)
								move(second_smaller_dir)
							else:
								move(first_smaller_dir)
								side_tile_water = get_water()
								if side_tile_water < 0.75:
									use_item(ITEM_WATER, (0.75 - side_tile_water) // 0.25 + 1)
								move(second_larger_dir)
				cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 0, False, start_x, start_y)
		elif drone_role == 2:
			is_drone_14 = drone_index == 14
			is_high_side, dir_toward_larger, dir_toward_smaller, dir_inward, dir_outward, unused_cell_count, unused_node_count = junction_config
			if is_high_side:
				for round_index in range(1, total_rounds):
					while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
						pass
					round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
					latest_ready_time = b3_jc_fast_hi(dir_toward_larger, dir_toward_smaller, dir_inward, dir_outward, 0.0, True)
					cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 5, True, start_x, start_y)
			else:
				for round_index in range(1, total_rounds):
					while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
						pass
					round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
					latest_ready_time = b3_jc_fast_lo(dir_toward_larger, dir_toward_smaller, dir_inward, dir_outward, 0.0, True)
					if is_drone_14:
						if round_index == 1 or round_index == 21:
							go_n(start_x, start_y, farm_size)
							move(West)
							drone_14_west_water = get_water()
							if drone_14_west_water < 0.85:
								if num_items(ITEM_WATER) >= 4:
									water_doses = (0.85 - drone_14_west_water) // 0.25 + 1
									if water_doses > 3:
										water_doses = 3
									use_item(ITEM_WATER, water_doses)
					cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 5, True, start_x, start_y)
		elif drone_role == 3:
			for round_index in range(1, total_rounds):
				while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
					pass
				round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
				latest_ready_time = b3_d12_run2(True, False, True)
				cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 5, True, start_x, start_y)
		elif drone_role == 4:
			is_drone_0 = drone_index == 0
			midbatch_unlock_idx = 0
			midbatch_unlock_count = len(CACTUS_MIDBATCH_UNLOCKS)
			for round_index in range(1, total_rounds):
				if not is_drone_0:
					while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
						pass
					round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
					while midbatch_unlock_idx < midbatch_unlock_count:
						midbatch_unlock, midbatch_target_level = CACTUS_MIDBATCH_UNLOCKS[midbatch_unlock_idx]
						if num_unlocked(midbatch_unlock) < midbatch_target_level:
							if buy(midbatch_unlock):
								if num_unlocked(midbatch_unlock) >= midbatch_target_level:
									midbatch_unlock_idx += 1
							break
						midbatch_unlock_idx += 1
				if round_index % 12 == 0:
					latest_ready_time = b3_pk(1, 0.0, True, False, East, South, North)
					go_n(second_spot_x, second_spot_y, 16)
				else:
					b3_p2_12(East, South)
					plant(ENTITY_CACTUS)
					latest_ready_time = get_time() + 1.0
					if is_drone_0:
						move(East)
						move(North)
						move(North)
					else:
						move(West)
						move(West)
						move(South)
				plant(ENTITY_CACTUS)
				water_or_west_size = get_water()
				latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
				move(third_spot_dir)
				b3_p2_12(North, West)
				plant(ENTITY_CACTUS)
				water_or_west_size = get_water()
				if water_or_west_size > 0.18:
					latest_ready_time = b3_gtc(0.5938242280285036, latest_ready_time)
				else:
					latest_ready_time = b3_gt1(water_or_west_size, latest_ready_time)
				if is_drone_0:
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
				latest_ready_time = b3_pk_f2(latest_ready_time, East, South, North, West)
				center_cactus_size = measure()
				water_or_west_size = measure(West)
				south_cactus_size = measure(South)
				entity_or_east_size = measure(East)
				north_cactus_size = measure(North)
				b3_srt(center_cactus_size, water_or_west_size, south_cactus_size, entity_or_east_size, north_cactus_size)
				move(West)
				move(North)
				if is_drone_0:
					b3_fm_nn()
				else:
					b3_fm_nw()
				move(East)
				move(East)
				move(South)
				move(South)
				b3_fm3()
				if is_drone_0:
					if round_index < last_round_index:
						harvest_wait_deadline = latest_ready_time + 0.048
						while get_time() < harvest_wait_deadline:
							pass
						fast_weird_sync_target = weird_stock_before - 30
						while num_items(ITEM_WEIRD_SUBSTANCE) > fast_weird_sync_target:
							pass
						while not can_harvest():
							pass
						harvest()
						weird_stock_before = num_items(ITEM_WEIRD_SUBSTANCE)
					else:
						final_round_deadline = latest_ready_time + 0.062
						while get_time() < final_round_deadline:
							pass
				else:
					cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 5, False, start_x, start_y)
		else:
			for round_index in range(1, total_rounds):
				while num_items(ITEM_CACTUS) == cactus_stock_before_harvest:
					pass
				round_weird_stock = num_items(ITEM_WEIRD_SUBSTANCE)
				latest_ready_time = b3_pk(2, 0.0, False, False, North, West, East)
				go_n(7, 2, farm_size)
				latest_ready_time = b3_pk_f2(latest_ready_time, North, West, East, South)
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
				cactus_stock_before_harvest = b3_pk_f3(round_index, last_round_index, latest_ready_time, round_weird_stock, has_ample_weird_stock, 5, False, start_x, start_y)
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
			fan(b3_job12, 0, total_drones, total_drones, ((2, 1, 1, 1), was_recent_round, True))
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


# ---- mazes -------------------------------------------------------------------------------------

ALL_DIRECTIONS = [North, East, South, West]
DIR_STEP_X = [0, 1, 0, -1]
DIR_STEP_Y = [1, 0, -1, 0]
OPPOSITE_DIR_INDEX = [2, 3, 0, 1]
OPPOSITE_DIRECTIONS = [South, West, North, East]
# a step's change of cell index (set for the maze's size in mz_explore)
DIR_TILE_INDEX_OFFSET = [0, 1, 0, -1]
MAZE_MAX_SECONDS = 90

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
# a maze that pays for two Megafarm levels: the main drone buys the first one mid-maze (MZ_BUY gold),
# then every drone hands half of its cells to a new drone instead of a new maze being made
MAZE_MIDRUN_BUY_GOLD = 0
MAZE_MIDRUN_SPENT_GOLD = 0
MAZE_KNOWN_MAX_DRONES = 0
MAZE_SPAWNED_HELPER_DRONE = None
# a wall on my map has come down: its shortest ways may leave the tree
MAZE_HAS_SHORTCUT_WALL = False
MAZE_MAX_REPAIR_STEPS = 24
# with at least this many cells of my own, ways only to my cells and those a race takes me to
MAZE_PRUNE_PATHS_MIN_TILES = 24
# for these drone counts (bits: 2, 4, 8, 16) half the drones map the maze, then each hands half
# of its cells (cut at one tree edge, so the halves are even) to a new drone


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


def mz_walk(start_tile, target_tile, max_steps):
	dir_offsets = DIR_TILE_INDEX_OFFSET
	parent_dir = MAZE_PARENT_DIR
	tile_depth = MAZE_TILE_DEPTH
	directions = ALL_DIRECTIONS
	reverse_directions = OPPOSITE_DIRECTIONS
	steps_down = None
	depth_diff = tile_depth[start_tile] - tile_depth[target_tile]
	if depth_diff > 0:
		for step_idx in range(depth_diff):
			dir_index = parent_dir[start_tile]
			move(reverse_directions[dir_index])
			start_tile -= dir_offsets[dir_index]
	elif depth_diff < 0:
		for step_idx in range(-depth_diff):
			dir_index = parent_dir[target_tile]
			steps_down = (directions[dir_index], steps_down)
			target_tile -= dir_offsets[dir_index]
	while start_tile != target_tile:
		dir_index = parent_dir[start_tile]
		move(reverse_directions[dir_index])
		start_tile -= dir_offsets[dir_index]
		dir_index = parent_dir[target_tile]
		steps_down = (directions[dir_index], steps_down)
		target_tile -= dir_offsets[dir_index]
	while steps_down:
		step_direction, steps_down = steps_down
		move(step_direction)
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
				pass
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


MAZE_UNMAPPED_DOORS = []


def mz_explore_edges4(drone_id, start_tile_owners, maze_size, substance_cost, gold_goal, return_full_map):
	global DIR_TILE_INDEX_OFFSET
	dir_offsets = [maze_size, 1, -maze_size, -1]
	DIR_TILE_INDEX_OFFSET = dir_offsets
	current_x = get_pos_x()
	current_y = get_pos_y()
	current_tile = current_x + current_y * maze_size
	if get_entity_type() == ENTITY_TREASURE:
		if num_items(ITEM_GOLD) < gold_goal:
			use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
	explore_deadline = get_time() + 3.4
	half_size = maze_size // 2
	quadrant_min_x = (drone_id % 2) * half_size
	quadrant_min_y = (drone_id // 2) * half_size
	quadrant_max_y = quadrant_min_y + half_size
	in_my_quadrant = {}
	for row_start_tile in range(quadrant_min_y * maze_size + quadrant_min_x, quadrant_max_y * maze_size + quadrant_min_x, maze_size):
		for quadrant_tile in range(row_start_tile, row_start_tile + half_size):
			in_my_quadrant[quadrant_tile] = True
	tile_depth = {current_tile: 0}
	other_starts = []
	for start_tile in start_tile_owners:
		if start_tile_owners[start_tile] != drone_id:
			other_starts.append((start_tile % maze_size, start_tile // maze_size, start_tile))
			tile_depth[start_tile] = -1
	reached_starts = {}
	nearest_start_max_x = -1
	nearest_start_min_x = 99
	nearest_start_max_y = -1
	nearest_start_min_y = 99
	best_start_dist = 999
	for other_x, other_y, other_tile in other_starts:
		dist_to_start = abs(current_x - other_x) + abs(current_y - other_y)
		if dist_to_start < best_start_dist:
			best_start_dist = dist_to_start
			nearest_start_max_x = other_x
			nearest_start_min_x = other_x
			nearest_start_max_y = other_y
			nearest_start_min_y = other_y
	dir_info_north = (0, maze_size, North, South, 2)
	dir_info_east = (1, 1, East, West, 3)
	dir_info_south = (2, -maze_size, South, North, 0)
	dir_info_west = (3, -1, West, East, 1)
	other_dir_infos = ((dir_info_east, dir_info_south, dir_info_west), (dir_info_north, dir_info_south, dir_info_west), (dir_info_north, dir_info_east, dir_info_west), (dir_info_north, dir_info_east, dir_info_south))
	if return_full_map:
		parent_dir = {current_tile: -1}
		parent_tile = {current_tile: current_tile}
		visit_order = [current_tile]
		current_neighbors = []
		open_neighbors = {current_tile: current_neighbors}
	else:
		discovered_edges = []
	backtrack_stack = None
	walk_tile_stack = [current_tile]
	other_dirs = None
	toward_start_dirs = None
	in_quadrant_dirs = None
	pending_dir_count = 0
	for dir_info in (dir_info_north, dir_info_east, dir_info_south, dir_info_west):
		dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = dir_info
		if can_move(forward_dir):
			neighbor_tile = current_tile + tile_offset
			if neighbor_tile in start_tile_owners:
				tile_depth[neighbor_tile] = 1
				reached_starts[neighbor_tile] = True
				if return_full_map:
					parent_dir[neighbor_tile] = dir_index
					parent_tile[neighbor_tile] = current_tile
					visit_order.append(neighbor_tile)
					current_neighbors.append(neighbor_tile)
					open_neighbors[neighbor_tile] = [current_tile]
				else:
					discovered_edges.append((current_tile, dir_index, neighbor_tile, back_dir_index))
			else:
				pending_dir_count += 1
				if neighbor_tile in in_my_quadrant:
					in_quadrant_dirs = (dir_info, in_quadrant_dirs)
				elif (dir_index == 0 and current_y < nearest_start_max_y) or (dir_index == 1 and current_x < nearest_start_max_x) or (dir_index == 2 and current_y > nearest_start_min_y) or (dir_index == 3 and current_x > nearest_start_min_x):
					toward_start_dirs = (dir_info, toward_start_dirs)
				else:
					other_dirs = (dir_info, other_dirs)
	saved_branch_dirs = None
	current_depth = 0
	single_next_dir_info = None
	single_next_tile = 0
	unmapped_doors = []
	while True:
		if single_next_dir_info:
			if get_time() >= explore_deadline:
				door_dir, door_tile_offset, forward_dir, reverse_dir, door_back_dir = single_next_dir_info
				if single_next_tile not in tile_depth:
					unmapped_doors.append((current_tile, door_dir, single_next_tile, door_back_dir))
				break
			dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = single_next_dir_info
			neighbor_tile = single_next_tile
			single_next_dir_info = None
		else:
			if not pending_dir_count:
				break
			if get_time() >= explore_deadline:
				break
			if in_quadrant_dirs:
				popped_dir_info, in_quadrant_dirs = in_quadrant_dirs
			elif toward_start_dirs:
				popped_dir_info, toward_start_dirs = toward_start_dirs
			elif other_dirs:
				popped_dir_info, other_dirs = other_dirs
			else:
				in_quadrant_dirs, toward_start_dirs, other_dirs, saved_branch_dirs = saved_branch_dirs
				walk_tile_stack.pop()
				backtrack_target_tile = walk_tile_stack[-1]
				while current_tile != backtrack_target_tile:
					if get_time() >= explore_deadline:
						break
					reverse_dir, current_tile, backtrack_stack = backtrack_stack
					move(reverse_dir)
					if return_full_map:
						current_depth -= 1
				if return_full_map:
					current_neighbors = open_neighbors[current_tile]
				continue
			pending_dir_count -= 1
			dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = popped_dir_info
			neighbor_tile = current_tile + tile_offset
			if neighbor_tile in tile_depth:
				continue
		move(forward_dir)
		if get_entity_type() == ENTITY_TREASURE:
			if num_items(ITEM_GOLD) < gold_goal:
				use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
		if return_full_map:
			current_neighbors.append(neighbor_tile)
			current_neighbors = [current_tile]
			open_neighbors[neighbor_tile] = current_neighbors
			parent_dir[neighbor_tile] = dir_index
			parent_tile[neighbor_tile] = current_tile
			visit_order.append(neighbor_tile)
			current_depth += 1
			tile_depth[neighbor_tile] = current_depth
		else:
			discovered_edges.append((current_tile, dir_index, neighbor_tile, back_dir_index))
			tile_depth[neighbor_tile] = 1
		backtrack_stack = (reverse_dir, current_tile, backtrack_stack)
		current_tile = neighbor_tile
		open_dir_1 = None
		open_dir_2 = None
		open_dir_3 = None
		for dir_info in other_dir_infos[back_dir_index]:
			check_dir_idx, check_tile_offset, check_forward_dir, check_reverse_dir, check_back_dir = dir_info
			if can_move(check_forward_dir):
				check_neighbor_tile = current_tile + check_tile_offset
				if check_neighbor_tile not in tile_depth:
					if open_dir_1:
						if open_dir_2:
							open_dir_3 = dir_info
							open_neighbor_3 = check_neighbor_tile
						else:
							open_dir_2 = dir_info
							open_neighbor_2 = check_neighbor_tile
					else:
						open_dir_1 = dir_info
						open_neighbor_1 = check_neighbor_tile
				elif tile_depth[check_neighbor_tile] < 0:
					if return_full_map:
						tile_depth[check_neighbor_tile] = current_depth + 1
						parent_dir[check_neighbor_tile] = check_dir_idx
						parent_tile[check_neighbor_tile] = current_tile
						visit_order.append(check_neighbor_tile)
						current_neighbors.append(check_neighbor_tile)
						open_neighbors[check_neighbor_tile] = [current_tile]
					else:
						tile_depth[check_neighbor_tile] = 1
						discovered_edges.append((current_tile, check_dir_idx, check_neighbor_tile, check_back_dir))
					reached_starts[check_neighbor_tile] = True
					current_x = current_tile % maze_size
					current_y = current_tile // maze_size
					nearest_start_max_x = -1
					nearest_start_min_x = 99
					nearest_start_max_y = -1
					nearest_start_min_y = 99
					best_start_dist = 999
					for other_x, other_y, other_tile in other_starts:
						if other_tile not in reached_starts:
							dist_to_start = abs(current_x - other_x) + abs(current_y - other_y)
							if dist_to_start < best_start_dist:
								best_start_dist = dist_to_start
								nearest_start_max_x = other_x
								nearest_start_min_x = other_x
								nearest_start_max_y = other_y
								nearest_start_min_y = other_y
		if open_dir_1:
			if open_dir_2:
				current_x = current_tile % maze_size
				current_y = current_tile // maze_size
				next_other_dirs = None
				next_toward_start_dirs = None
				next_quadrant_dirs = None
				if open_dir_3:
					open_branches = ((open_dir_1, open_neighbor_1), (open_dir_2, open_neighbor_2), (open_dir_3, open_neighbor_3))
					pending_dir_count += 3
				else:
					open_branches = ((open_dir_1, open_neighbor_1), (open_dir_2, open_neighbor_2))
					pending_dir_count += 2
				for dir_info, branch_neighbor_tile in open_branches:
					check_dir_idx, check_tile_offset, check_forward_dir, check_reverse_dir, check_back_dir = dir_info
					if branch_neighbor_tile in in_my_quadrant:
						next_quadrant_dirs = (dir_info, next_quadrant_dirs)
					elif check_dir_idx < 2:
						if (check_dir_idx == 0 and current_y < nearest_start_max_y) or (check_dir_idx == 1 and current_x < nearest_start_max_x):
							next_toward_start_dirs = (dir_info, next_toward_start_dirs)
						else:
							next_other_dirs = (dir_info, next_other_dirs)
					elif (check_dir_idx == 2 and current_y > nearest_start_min_y) or (check_dir_idx == 3 and current_x > nearest_start_min_x):
						next_toward_start_dirs = (dir_info, next_toward_start_dirs)
					else:
						next_other_dirs = (dir_info, next_other_dirs)
				saved_branch_dirs = (in_quadrant_dirs, toward_start_dirs, other_dirs, saved_branch_dirs)
				walk_tile_stack.append(current_tile)
				in_quadrant_dirs = next_quadrant_dirs
				toward_start_dirs = next_toward_start_dirs
				other_dirs = next_other_dirs
			else:
				single_next_dir_info = open_dir_1
				single_next_tile = open_neighbor_1
		elif pending_dir_count:
			backtrack_target_tile = walk_tile_stack[-1]
			while current_tile != backtrack_target_tile:
				if get_time() >= explore_deadline:
					break
				reverse_dir, current_tile, backtrack_stack = backtrack_stack
				move(reverse_dir)
				if return_full_map:
					current_depth -= 1
			if return_full_map:
				current_neighbors = open_neighbors[current_tile]
	if return_full_map:
		for other_x, other_y, other_tile in other_starts:
			if other_tile not in reached_starts:
				tile_depth.pop(other_tile)
	if pending_dir_count:
		unexplored_branch_list = [(walk_tile_stack[-1], in_quadrant_dirs, toward_start_dirs, other_dirs)]
		while saved_branch_dirs:
			open_dir_3, open_dir_2, open_dir_1, saved_branch_dirs = saved_branch_dirs
			walk_tile_stack.pop()
			door_tile = walk_tile_stack[-1]
			if open_dir_3 or open_dir_2 or open_dir_1:
				unexplored_branch_list.append((door_tile, open_dir_3, open_dir_2, open_dir_1))
		for door_tile, open_dir_3, open_dir_2, open_dir_1 in unexplored_branch_list:
			for branch_dir_list in (open_dir_1, open_dir_2, open_dir_3):
				while branch_dir_list:
					popped_dir_info, branch_dir_list = branch_dir_list
					door_dir, door_tile_offset, forward_dir, reverse_dir, door_back_dir = popped_dir_info
					door_neighbor = door_tile + door_tile_offset
					if door_neighbor not in tile_depth or tile_depth[door_neighbor] < 0:
						unmapped_doors.append((door_tile, door_dir, door_neighbor, door_back_dir))
	if return_full_map:
		return (open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, current_tile, unmapped_doors)
	return (discovered_edges, unmapped_doors)


def mz_explore_edges(drone_id, start_tile_owners, maze_size, substance_cost, gold_goal, return_full_map):
	if len(start_tile_owners) == 4:
		return mz_explore_edges4(drone_id, start_tile_owners, maze_size, substance_cost, gold_goal, return_full_map)
	global DIR_TILE_INDEX_OFFSET
	dir_offsets = [maze_size, 1, -maze_size, -1]
	DIR_TILE_INDEX_OFFSET = dir_offsets
	current_tile = get_pos_x() + get_pos_y() * maze_size
	if get_entity_type() == ENTITY_TREASURE:
		if num_items(ITEM_GOLD) < gold_goal:
			use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
	tile_depth = {}
	for start_tile in start_tile_owners:
		tile_depth[start_tile] = -1
	tile_depth[current_tile] = 0
	if return_full_map:
		parent_dir = {current_tile: -1}
		parent_tile = {current_tile: current_tile}
		visit_order = [current_tile]
		current_neighbors = []
		open_neighbors = {current_tile: current_neighbors}
	else:
		discovered_edges = []
	backtrack_stack = None
	pending_dirs_stack = []
	dir_info_north = (0, maze_size, North, South, 2)
	dir_info_east = (1, 1, East, West, 3)
	dir_info_south = (2, -maze_size, South, North, 0)
	dir_info_west = (3, -1, West, East, 1)
	other_dir_infos = ((dir_info_east, dir_info_south, dir_info_west), (dir_info_north, dir_info_south, dir_info_west), (dir_info_north, dir_info_east, dir_info_west), (dir_info_north, dir_info_east, dir_info_south))
	open_dirs = None
	pending_dir_count = 0
	for dir_info in (dir_info_north, dir_info_east, dir_info_south, dir_info_west):
		dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = dir_info
		if can_move(forward_dir):
			neighbor_tile = current_tile + tile_offset
			if neighbor_tile in start_tile_owners:
				tile_depth[neighbor_tile] = 1
				if return_full_map:
					parent_dir[neighbor_tile] = dir_index
					parent_tile[neighbor_tile] = current_tile
					visit_order.append(neighbor_tile)
					current_neighbors.append(neighbor_tile)
					open_neighbors[neighbor_tile] = [current_tile]
				else:
					discovered_edges.append((current_tile, dir_index, neighbor_tile, back_dir_index))
			else:
				open_dirs = (dir_info, open_dirs)
				pending_dir_count += 1
	pending_dirs_stack.append(open_dirs)
	current_depth = 0
	single_next_dir_info = None
	single_next_tile = 0
	while True:
		if single_next_dir_info:
			dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = single_next_dir_info
			neighbor_tile = single_next_tile
			single_next_dir_info = None
		else:
			if not pending_dir_count:
				break
			if open_dirs:
				popped_dir_info, open_dirs = open_dirs
				pending_dir_count -= 1
				dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = popped_dir_info
				neighbor_tile = current_tile + tile_offset
				if neighbor_tile in tile_depth:
					continue
			else:
				pending_dirs_stack.pop()
				open_dirs = pending_dirs_stack[-1]
				reverse_dir, current_tile, backtrack_stack = backtrack_stack
				move(reverse_dir)
				current_depth -= 1
				if return_full_map:
					current_neighbors = open_neighbors[current_tile]
				continue
		move(forward_dir)
		if get_entity_type() == ENTITY_TREASURE:
			if num_items(ITEM_GOLD) < gold_goal:
				use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
		if return_full_map:
			current_neighbors.append(neighbor_tile)
			current_neighbors = [current_tile]
			open_neighbors[neighbor_tile] = current_neighbors
			parent_dir[neighbor_tile] = dir_index
			parent_tile[neighbor_tile] = current_tile
			visit_order.append(neighbor_tile)
		else:
			discovered_edges.append((current_tile, dir_index, neighbor_tile, back_dir_index))
		backtrack_stack = (reverse_dir, current_tile, backtrack_stack)
		prev_depth = current_depth
		current_depth += 1
		current_tile = neighbor_tile
		tile_depth[current_tile] = current_depth
		open_dir_1 = None
		open_dir_2 = None
		open_dir_3 = None
		for dir_info in other_dir_infos[back_dir_index]:
			check_dir_idx, check_tile_offset, check_forward_dir, check_reverse_dir, check_back_dir = dir_info
			if can_move(check_forward_dir):
				check_neighbor_tile = current_tile + check_tile_offset
				if check_neighbor_tile not in tile_depth:
					if open_dir_1:
						if open_dir_2:
							open_dir_3 = dir_info
						else:
							open_dir_2 = dir_info
					else:
						open_dir_1 = dir_info
						open_neighbor_1 = check_neighbor_tile
				elif tile_depth[check_neighbor_tile] < 0:
					tile_depth[check_neighbor_tile] = current_depth + 1
					if return_full_map:
						parent_dir[check_neighbor_tile] = check_dir_idx
						parent_tile[check_neighbor_tile] = current_tile
						visit_order.append(check_neighbor_tile)
						current_neighbors.append(check_neighbor_tile)
						open_neighbors[check_neighbor_tile] = [current_tile]
					else:
						discovered_edges.append((current_tile, check_dir_idx, check_neighbor_tile, check_back_dir))
					if start_tile_owners[check_neighbor_tile] < drone_id:
						halfway_depth = current_depth // 2
					else:
						halfway_depth = (current_depth + 1) // 2
					pending_dirs_stack[prev_depth] = open_dirs
					prune_depth = prev_depth
					while prune_depth > halfway_depth:
						pruned_dir_list = pending_dirs_stack[prune_depth]
						if pruned_dir_list:
							while pruned_dir_list:
								pruned_dir_info, pruned_dir_list = pruned_dir_list
								pending_dir_count -= 1
							pending_dirs_stack[prune_depth] = None
						prune_depth -= 1
					open_dirs = pending_dirs_stack[prev_depth]
					if current_depth > halfway_depth:
						open_dir_1 = None
						open_dir_2 = None
						break
		if open_dir_1:
			if open_dir_2:
				if open_dir_3:
					next_open_dirs = (open_dir_3, (open_dir_2, (open_dir_1, None)))
					pending_dir_count += 3
				else:
					next_open_dirs = (open_dir_2, (open_dir_1, None))
					pending_dir_count += 2
				pending_dirs_stack[prev_depth] = open_dirs
				pending_dirs_stack.append(next_open_dirs)
				open_dirs = next_open_dirs
			else:
				pending_dirs_stack[prev_depth] = open_dirs
				pending_dirs_stack.append(None)
				open_dirs = None
				single_next_dir_info = open_dir_1
				single_next_tile = open_neighbor_1
		elif pending_dir_count:
			reverse_dir, current_tile, backtrack_stack = backtrack_stack
			move(reverse_dir)
			current_depth -= 1
			if return_full_map:
				current_neighbors = open_neighbors[current_tile]
	if return_full_map:
		for start_tile in start_tile_owners:
			if tile_depth[start_tile] < 0:
				tile_depth.pop(start_tile)
		return (open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, current_tile, [])
	return (discovered_edges, [])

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
		if get_entity_type() != Entities.Grass:
			harvest()
		plant(Entities.Bush)
		while get_time() < maze_start_time:
			pass
		use_item(Items.Weird_Substance, substance_cost)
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


def mz_merge_ext(open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, worker_edges, dir_offsets):
	if not worker_edges:
		return False
	first_edge_tile = worker_edges[0][0]
	if first_edge_tile not in open_neighbors:
		open_neighbors[first_edge_tile] = []
	found_shortcut = False
	tile_queue = []
	for from_tile, dir_index, to_tile, back_dir_index in worker_edges:
		from_neighbors = open_neighbors[from_tile]
		if to_tile not in open_neighbors:
			open_neighbors[to_tile] = [from_tile]
			from_neighbors.append(to_tile)
			if from_tile in tile_depth:
				tile_depth[to_tile] = tile_depth[from_tile] + 1
				parent_dir[to_tile] = dir_index
				parent_tile[to_tile] = from_tile
				visit_order.append(to_tile)
		elif to_tile not in from_neighbors:
			from_neighbors.append(to_tile)
			open_neighbors[to_tile].append(from_tile)
			found_shortcut = True
			if from_tile in tile_depth:
				if to_tile not in tile_depth:
					tile_depth[to_tile] = tile_depth[from_tile] + 1
					parent_dir[to_tile] = dir_index
					parent_tile[to_tile] = from_tile
					visit_order.append(to_tile)
					tile_queue.append(to_tile)
			elif to_tile in tile_depth:
				tile_depth[from_tile] = tile_depth[to_tile] + 1
				parent_dir[from_tile] = back_dir_index
				parent_tile[from_tile] = to_tile
				visit_order.append(from_tile)
				if len(from_neighbors) > 1:
					tile_queue.append(from_tile)
	if tile_queue:
		north_offset = dir_offsets[0]
		offset_to_dir = {north_offset: 0, 1: 1, -north_offset: 2, -1: 3}
		for queue_tile in tile_queue:
			next_depth = tile_depth[queue_tile] + 1
			for neighbor_tile in open_neighbors[queue_tile]:
				if neighbor_tile not in tile_depth:
					tile_depth[neighbor_tile] = next_depth
					parent_dir[neighbor_tile] = offset_to_dir[neighbor_tile - queue_tile]
					parent_tile[neighbor_tile] = queue_tile
					visit_order.append(neighbor_tile)
					tile_queue.append(neighbor_tile)
	return found_shortcut


def mz_dfs_pocket(current_tile, entry_tile, entry_dir_index, open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, owned_tiles, subtree_sizes, substance_cost, gold_goal, flood_known_links):
	dir_offsets = DIR_TILE_INDEX_OFFSET
	directions = ALL_DIRECTIONS
	reverse_directions = OPPOSITE_DIRECTIONS
	opposite_dir_index = OPPOSITE_DIR_INDEX
	mz_walk(current_tile, entry_tile, 9999)
	walk_dir_stack = []
	if entry_dir_index >= 0:
		pending_dirs_stack = [[entry_dir_index]]
	else:
		initial_dirs = []
		for dir_index in (0, 1, 2, 3):
			if can_move(directions[dir_index]):
				if (entry_tile + dir_offsets[dir_index]) not in tile_depth:
					initial_dirs.append(dir_index)
		pending_dirs_stack = [initial_dirs]
	pending_dir_count = len(pending_dirs_stack[0])
	walk_tile = entry_tile
	added_tile_count = 0
	north_offset = dir_offsets[0]
	offset_to_dir = None
	while pending_dir_count:
		top_pending_dirs = pending_dirs_stack[-1]
		if top_pending_dirs:
			dir_index = top_pending_dirs.pop()
			pending_dir_count -= 1
			next_tile = walk_tile + dir_offsets[dir_index]
			if next_tile in tile_depth:
				continue
			if not move(directions[dir_index]):
				continue
			if get_entity_type() == ENTITY_TREASURE:
				if num_items(ITEM_GOLD) < gold_goal:
					use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
			if walk_tile in open_neighbors:
				walk_tile_neighbors = open_neighbors[walk_tile]
			else:
				walk_tile_neighbors = []
				open_neighbors[walk_tile] = walk_tile_neighbors
			if next_tile in open_neighbors:
				next_tile_neighbors = open_neighbors[next_tile]
				if next_tile not in walk_tile_neighbors:
					walk_tile_neighbors.append(next_tile)
					next_tile_neighbors.append(walk_tile)
			else:
				walk_tile_neighbors.append(next_tile)
				next_tile_neighbors = [walk_tile]
				open_neighbors[next_tile] = next_tile_neighbors
			tile_depth[next_tile] = tile_depth[walk_tile] + 1
			parent_dir[next_tile] = dir_index
			parent_tile[next_tile] = walk_tile
			visit_order.append(next_tile)
			if owned_tiles:
				owned_tiles[next_tile] = True
			if subtree_sizes:
				subtree_sizes[next_tile] = 1
			added_tile_count += 1
			if flood_known_links:
				if len(next_tile_neighbors) > 1:
					if not offset_to_dir:
						offset_to_dir = {north_offset: 0, 1: 1, -north_offset: 2, -1: 3}
					flood_queue = [next_tile]
					for flood_tile in flood_queue:
						flood_next_depth = tile_depth[flood_tile] + 1
						for flood_neighbor in open_neighbors[flood_tile]:
							if flood_neighbor not in tile_depth:
								tile_depth[flood_neighbor] = flood_next_depth
								parent_dir[flood_neighbor] = offset_to_dir[flood_neighbor - flood_tile]
								parent_tile[flood_neighbor] = flood_tile
								visit_order.append(flood_neighbor)
								flood_queue.append(flood_neighbor)
			walk_dir_stack.append(dir_index)
			walk_tile = next_tile
			came_from_dir = opposite_dir_index[dir_index]
			open_dirs = []
			for check_dir_index in (0, 1, 2, 3):
				if check_dir_index != came_from_dir:
					if can_move(directions[check_dir_index]):
						if (walk_tile + dir_offsets[check_dir_index]) not in tile_depth:
							open_dirs.append(check_dir_index)
			if open_dirs:
				pending_dirs_stack.append(open_dirs)
				pending_dir_count += len(open_dirs)
			elif pending_dir_count:
				dir_index = walk_dir_stack.pop()
				move(reverse_directions[dir_index])
				walk_tile -= dir_offsets[dir_index]
		else:
			pending_dirs_stack.pop()
			dir_index = walk_dir_stack.pop()
			move(reverse_directions[dir_index])
			walk_tile -= dir_offsets[dir_index]
	return (walk_tile, added_tile_count)


def mz_finish_my_doors(substance_cost, gold_goal):
	global MAZE_CURRENT_TILE
	global MAZE_UNMAPPED_DOORS
	if not MAZE_UNMAPPED_DOORS:
		return
	owned_tiles = MAZE_TILE_OWNER
	tile_depth = MAZE_TILE_DEPTH
	my_unmapped_doors = []
	for door_tile, dir_index, neighbor_tile, back_dir_index in MAZE_UNMAPPED_DOORS:
		if door_tile in owned_tiles:
			if neighbor_tile not in tile_depth:
				my_unmapped_doors.append((door_tile, dir_index, neighbor_tile))
	MAZE_UNMAPPED_DOORS = []
	if not my_unmapped_doors:
		return
	maze_size = MAZE_SIZE
	visit_order = MAZE_TILE_VISIT_ORDER
	subtree_sizes = MAZE_BRANCH_SIZES
	parent_tile = MAZE_PARENT_TILE
	current_tile = MAZE_CURRENT_TILE
	total_added_tiles = 0
	while my_unmapped_doors:
		best_door_index = -1
		best_door_dist = 999999
		current_x = current_tile % maze_size
		current_y = current_tile // maze_size
		for door_index in range(len(my_unmapped_doors)):
			door_tile, dir_index, neighbor_tile = my_unmapped_doors[door_index]
			if neighbor_tile not in tile_depth:
				door_dist = abs(door_tile % maze_size - current_x) + abs(door_tile // maze_size - current_y)
				if door_dist < best_door_dist:
					best_door_dist = door_dist
					best_door_index = door_index
		if best_door_index < 0:
			break
		door_tile, entry_dir_index, entry_neighbor = my_unmapped_doors.pop(best_door_index)
		if entry_neighbor in tile_depth:
			continue
		current_tile, pocket_added_count = mz_dfs_pocket(current_tile, door_tile, entry_dir_index, MAZE_OPEN_NEIGHBORS, tile_depth, MAZE_PARENT_DIR, parent_tile, visit_order, owned_tiles, subtree_sizes, substance_cost, gold_goal, False)
		total_added_tiles += pocket_added_count
	MAZE_CURRENT_TILE = current_tile
	if total_added_tiles:
		for order_tile in visit_order:
			subtree_sizes[order_tile] = 1
		for order_tile in visit_order[:0:-1]:
			parent_of_tile = parent_tile[order_tile]
			if parent_of_tile in subtree_sizes:
				subtree_sizes[parent_of_tile] += subtree_sizes[order_tile]
		mz_park()


def mz_wait_and_solve(main_explore_result, worker_handles, maze_size, substance_cost, gold_goal):
	open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, current_tile, main_doors = main_explore_result
	dir_offsets = DIR_TILE_INDEX_OFFSET
	directions = ALL_DIRECTIONS
	reverse_directions = OPPOSITE_DIRECTIONS
	found_shortcut = False
	all_doors = main_doors[:]
	pending_workers = []
	for worker_entry in worker_handles:
		pending_workers.append(worker_entry[0])
	last_treasure_seen = {}
	while pending_workers:
		any_worker_done = False
		for worker_handle in pending_workers:
			if has_finished(worker_handle):
				any_worker_done = True
				break
		if any_worker_done:
			still_running_workers = []
			for worker_handle in pending_workers:
				if has_finished(worker_handle):
					worker_result = wait_for(worker_handle)
					if worker_result:
						worker_edges, worker_doors = worker_result
						if mz_merge_ext(open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, worker_edges, dir_offsets):
							found_shortcut = True
						if worker_doors:
							all_doors += worker_doors
				else:
					still_running_workers.append(worker_handle)
			pending_workers = still_running_workers
			if not pending_workers:
				break
			last_treasure_seen = {}
		treasure_pos = measure()
		if not treasure_pos:
			for worker_handle in pending_workers:
				worker_result = wait_for(worker_handle)
				if worker_result:
					worker_edges, worker_doors = worker_result
					if mz_merge_ext(open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, worker_edges, dir_offsets):
							found_shortcut = True
					if worker_doors:
						all_doors += worker_doors
			break
		if treasure_pos in last_treasure_seen:
			continue
		last_treasure_seen = {treasure_pos: 1}
		treasure_x, treasure_y = treasure_pos
		treasure_tile = treasure_x + treasure_y * maze_size
		if treasure_tile in tile_depth:
			walk_from_tile = current_tile
			target_tile = treasure_tile
			depth_diff = tile_depth[walk_from_tile] - tile_depth[target_tile]
			steps_up = []
			steps_down = None
			down_step_count = 0
			if depth_diff > 0:
				for step_idx in range(depth_diff):
					dir_index = parent_dir[walk_from_tile]
					steps_up.append(dir_index)
					walk_from_tile -= dir_offsets[dir_index]
			elif depth_diff < 0:
				for step_idx in range(-depth_diff):
					dir_index = parent_dir[target_tile]
					step_tile_offset = dir_offsets[dir_index]
					steps_down = (directions[dir_index], step_tile_offset, steps_down)
					down_step_count += 1
					target_tile -= step_tile_offset
			while walk_from_tile != target_tile:
				dir_index = parent_dir[walk_from_tile]
				steps_up.append(dir_index)
				walk_from_tile -= dir_offsets[dir_index]
				dir_index = parent_dir[target_tile]
				step_tile_offset = dir_offsets[dir_index]
				steps_down = (directions[dir_index], step_tile_offset, steps_down)
				down_step_count += 1
				target_tile -= step_tile_offset
			aborted_walk = False
			remaining_steps = len(steps_up) + down_step_count
			for dir_index in steps_up:
				if measure() not in last_treasure_seen:
					aborted_walk = True
					break
				if remaining_steps > 3:
					aborted_walk = True
					for check_handle in pending_workers:
						if not has_finished(check_handle):
							aborted_walk = False
							break
					if aborted_walk:
						break
				remaining_steps -= 1
				move(reverse_directions[dir_index])
				current_tile -= dir_offsets[dir_index]
			if not aborted_walk:
				while steps_down:
					if measure() not in last_treasure_seen:
						aborted_walk = True
						break
					if remaining_steps > 3:
						aborted_walk = True
						for check_handle in pending_workers:
							if not has_finished(check_handle):
								aborted_walk = False
								break
						if aborted_walk:
							break
					remaining_steps -= 1
					step_dir, step_tile_offset, steps_down = steps_down
					move(step_dir)
					current_tile += step_tile_offset
			if current_tile == treasure_tile:
				if measure() in last_treasure_seen:
					if num_items(ITEM_GOLD) < gold_goal:
						use_item(ITEM_WEIRD_SUBSTANCE, substance_cost)
	bridge_edges = []
	open_doors = []
	for door_entry in all_doors:
		door_tile, dir_index, neighbor_tile, target_tile = door_entry
		if door_tile in open_neighbors:
			if neighbor_tile in open_neighbors:
				bridge_edges.append(door_entry)
			else:
				open_doors.append(door_entry)
		else:
			open_doors.append(door_entry)
	if bridge_edges:
		if mz_merge_ext(open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, bridge_edges, dir_offsets):
			found_shortcut = True
	return (open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, current_tile, found_shortcut, open_doors)


def mz_finalize_merged(merged_map_state, maze_size, substance_cost, gold_goal):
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
	global MAZE_UNMAPPED_DOORS
	open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, current_tile, found_shortcut, open_doors = merged_map_state
	MAZE_SIZE = maze_size
	DIR_TILE_INDEX_OFFSET = [maze_size, 1, -maze_size, -1]
	total_tiles = maze_size * maze_size
	root_tile = visit_order[0]
	target_mapped_tiles = len(open_neighbors)
	remaining_doors = None
	if maze_size == 8:
		target_mapped_tiles = total_tiles
	else:
		remaining_doors = []
		seen_door_targets = {}
		for door_entry in open_doors:
			check_door_tile, check_door_dir, check_door_target, check_back_dir = door_entry
			if check_door_target not in tile_depth:
				if check_door_tile in tile_depth:
					if check_door_target not in seen_door_targets:
						seen_door_targets[check_door_target] = True
						remaining_doors.append(door_entry)
		distinct_door_count = len(remaining_doors)
		if distinct_door_count < 1:
			distinct_door_count = 1
		min_mapped_tiles = total_tiles - 14 * distinct_door_count
		if min_mapped_tiles > 128:
			min_mapped_tiles = 128
		if target_mapped_tiles < min_mapped_tiles:
			target_mapped_tiles = min_mapped_tiles
	if len(visit_order) < target_mapped_tiles:
		remaining_doors = None
		MAZE_PARENT_DIR = parent_dir
		MAZE_TILE_DEPTH = tile_depth
		while len(visit_order) < target_mapped_tiles:
			best_door_tile = -1
			best_door_dir = -1
			best_door_dist = 999999
			current_x = current_tile % maze_size
			current_y = current_tile // maze_size
			for door_tile, dir_index, neighbor_tile, back_dir_index in open_doors:
				if neighbor_tile not in tile_depth:
					if door_tile in tile_depth:
						door_dist = abs(door_tile % maze_size - current_x) + abs(door_tile // maze_size - current_y)
						if door_dist < best_door_dist:
							best_door_dist = door_dist
							best_door_tile = door_tile
							best_door_dir = dir_index
			if best_door_tile < 0:
				break
			current_tile, pocket_added_count = mz_dfs_pocket(current_tile, best_door_tile, best_door_dir, open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, None, None, substance_cost, gold_goal, True)
		if len(visit_order) < target_mapped_tiles:
			checked_tiles = {}
			found_new_tiles = True
			while found_new_tiles:
				if len(visit_order) >= target_mapped_tiles:
					break
				found_new_tiles = False
				for door_tile in visit_order:
					if door_tile in checked_tiles:
						continue
					tile_x = door_tile % maze_size
					tile_y = door_tile // maze_size
					if (tile_y < maze_size - 1 and (door_tile + maze_size) not in tile_depth) or (tile_x < maze_size - 1 and (door_tile + 1) not in tile_depth) or (tile_y > 0 and (door_tile - maze_size) not in tile_depth) or (tile_x > 0 and (door_tile - 1) not in tile_depth):
						checked_tiles[door_tile] = True
						current_tile, pocket_added_count = mz_dfs_pocket(current_tile, door_tile, -1, open_neighbors, tile_depth, parent_dir, parent_tile, visit_order, None, None, substance_cost, gold_goal, True)
						if pocket_added_count > 0:
											found_new_tiles = True
						if len(visit_order) >= target_mapped_tiles:
							break
	if remaining_doors == None:
		remaining_doors = []
		seen_remaining_targets = {}
		for door_entry in open_doors:
			door_tile, dir_index, neighbor_tile, back_dir_index = door_entry
			if neighbor_tile not in tile_depth:
				if door_tile in tile_depth:
					if neighbor_tile not in seen_remaining_targets:
						seen_remaining_targets[neighbor_tile] = True
						remaining_doors.append(door_entry)
	subtree_sizes = {}
	for order_tile in visit_order:
		subtree_sizes[order_tile] = 1
	for order_tile in visit_order[:0:-1]:
		subtree_sizes[parent_tile[order_tile]] += subtree_sizes[order_tile]
	MAZE_UNMAPPED_DOORS = remaining_doors
	MAZE_OPEN_NEIGHBORS = open_neighbors
	MAZE_TILE_OWNER = tile_depth
	MAZE_HAS_SHORTCUT_WALL = found_shortcut
	MAZE_WALLS_TO_CHECK = {}
	MAZE_PATHS_NEED_REBUILD = True
	MAZE_SHORTEST_PATHS = {}
	MAZE_PARENT_DIR = parent_dir
	MAZE_TILE_DEPTH = tile_depth
	MAZE_ROOT_TILE = root_tile
	MAZE_WAITING_TILE = root_tile
	MAZE_CURRENT_TILE = current_tile
	MAZE_BRANCH_SIZES = subtree_sizes
	MAZE_PARENT_TILE = parent_tile
	MAZE_TILE_VISIT_ORDER = visit_order
	MAZE_LOST_WAIT_SECS = 0
	MAZE_MAP_IS_COMPLETE = True


def mz_splitq_m(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park, remaining_drones, keep_max_drones):
	global MAZE_TILE_OWNER
	global MAZE_SPAWNED_HELPER_DRONE
	global MAZE_MIDRUN_BUY_GOLD
	global MAZE_MY_DRONE_ID
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_LOST_WAIT_SECS
	global MAZE_ROOT_TILE
	global MAZE_BRANCH_SIZES
	global MAZE_TILE_VISIT_ORDER
	maze_size = MAZE_SIZE
	parent_tile = MAZE_PARENT_TILE
	root_tile = MAZE_ROOT_TILE
	visit_order = MAZE_TILE_VISIT_ORDER
	owned_map_is_current = True
	while remaining_drones > 1:
		available_drones = max_drones() - num_drones() + 1
		if remaining_drones > available_drones:
			remaining_drones = available_drones
			if remaining_drones <= 1:
				break
		subtree_sizes = MAZE_BRANCH_SIZES
		total_tiles = len(visit_order)
		if total_tiles < 2:
			break
		half_drones = remaining_drones // 2
		target_subtree_size = half_drones * total_tiles // remaining_drones
		best_cut_tile = visit_order[1]
		best_cut_index = 1
		best_cut_size = subtree_sizes[best_cut_tile]
		best_cut_error = abs(best_cut_size - target_subtree_size)
		if best_cut_error:
			min_better_size = target_subtree_size - best_cut_error
			max_better_size = target_subtree_size + best_cut_error
			for order_index in range(2, total_tiles):
				tile = visit_order[order_index]
				candidate_subtree_size = subtree_sizes[tile]
				if min_better_size < candidate_subtree_size < max_better_size:
					best_cut_tile = tile
					best_cut_index = order_index
					best_cut_size = candidate_subtree_size
					best_cut_error = abs(candidate_subtree_size - target_subtree_size)
					if not best_cut_error:
						break
					min_better_size = target_subtree_size - best_cut_error
					max_better_size = target_subtree_size + best_cut_error
		best_cut_drones = half_drones
		if remaining_drones > 2:
			if best_cut_error * 10 > total_tiles:
				double_drones = 2 * remaining_drones
				double_tiles = 2 * total_tiles
				max_cut_drones = remaining_drones - 1
				best_weighted_error = abs(remaining_drones * best_cut_size - half_drones * total_tiles) * 32 + abs(2 * half_drones - remaining_drones) + 1
				min_viable_size = (total_tiles - best_weighted_error // 32) // remaining_drones
				for order_index in range(1, total_tiles):
					tile = visit_order[order_index]
					subtree_size = subtree_sizes[tile]
					if subtree_size >= min_viable_size:
						candidate_drones = (double_drones * subtree_size + total_tiles) // double_tiles
						if candidate_drones < 1:
							candidate_drones = 1
						elif candidate_drones > max_cut_drones:
							candidate_drones = max_cut_drones
						size_error = abs(remaining_drones * subtree_size - candidate_drones * total_tiles) * 32 + abs(2 * candidate_drones - remaining_drones)
						if size_error < best_weighted_error:
							best_weighted_error = size_error
							best_cut_tile = tile
							best_cut_index = order_index
							best_cut_size = subtree_size
							best_cut_drones = candidate_drones
							min_viable_size = (total_tiles - best_weighted_error // 32) // remaining_drones
		child_tile_count = best_cut_size
		rest_order = visit_order[:best_cut_index]
		if child_tile_count == 1:
			child_tiles = {best_cut_tile: True}
			child_order = [best_cut_tile]
			rest_order += visit_order[best_cut_index + 1:]
		elif best_cut_index + child_tile_count == total_tiles:
			child_order = visit_order[best_cut_index:]
			child_tiles = {}
			for tile in child_order:
				child_tiles[tile] = True
		else:
			child_tiles = {best_cut_tile: True}
			child_order = [best_cut_tile]
			remaining_child_tiles = child_tile_count - 1
			for order_index in range(best_cut_index + 1, total_tiles):
				tile = visit_order[order_index]
				if parent_tile[tile] in child_tiles:
					child_tiles[tile] = True
					child_order.append(tile)
					remaining_child_tiles -= 1
					if not remaining_child_tiles:
						rest_order += visit_order[order_index + 1:]
						break
				else:
					rest_order.append(tile)
		ancestor_tile = parent_tile[best_cut_tile]
		while ancestor_tile != root_tile:
			subtree_sizes[ancestor_tile] -= child_tile_count
			ancestor_tile = parent_tile[ancestor_tile]
		subtree_sizes[root_tile] -= child_tile_count
		give_child_subtree = True
		if remaining_drones == 2:
			treasure_pos = measure()
			if treasure_pos:
				treasure_x, treasure_y = treasure_pos
				if (treasure_x + treasure_y * maze_size) in child_tiles:
					give_child_subtree = False
		elif MAZE_CURRENT_TILE in child_tiles:
			give_child_subtree = False
		if give_child_subtree:
			if best_cut_drones == 1:
				MAZE_TILE_OWNER = child_tiles
			else:
				MAZE_TILE_OWNER = None
			MAZE_TILE_VISIT_ORDER = child_order
			MAZE_ROOT_TILE = best_cut_tile
			helper_drone_share = best_cut_drones
		else:
			if remaining_drones - best_cut_drones == 1:
				rest_tiles = {}
				for rest_tile in rest_order:
					rest_tiles[rest_tile] = True
				MAZE_TILE_OWNER = rest_tiles
			else:
				MAZE_TILE_OWNER = None
			MAZE_TILE_VISIT_ORDER = rest_order
			helper_drone_share = remaining_drones - best_cut_drones
		saved_buy_gold = MAZE_MIDRUN_BUY_GOLD
		saved_drone_id = MAZE_MY_DRONE_ID
		saved_max_drones = MAZE_KNOWN_MAX_DRONES
		MAZE_MIDRUN_BUY_GOLD = 0
		MAZE_MY_DRONE_ID = 1
		MAZE_LOST_WAIT_SECS = 0
		if not keep_max_drones:
			MAZE_KNOWN_MAX_DRONES = 0
		prev_helper_handle = MAZE_SPAWNED_HELPER_DRONE
		MAZE_SPAWNED_HELPER_DRONE = None
		new_helper_handle = spawn_drone(mz_kidq_m, gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park, helper_drone_share, prev_helper_handle, keep_max_drones)
		MAZE_MIDRUN_BUY_GOLD = saved_buy_gold
		MAZE_MY_DRONE_ID = saved_drone_id
		MAZE_KNOWN_MAX_DRONES = saved_max_drones
		MAZE_ROOT_TILE = root_tile
		if not new_helper_handle:
			MAZE_SPAWNED_HELPER_DRONE = prev_helper_handle
			MAZE_TILE_VISIT_ORDER = visit_order
			owned_map_is_current = False
			break
		MAZE_SPAWNED_HELPER_DRONE = new_helper_handle
		if give_child_subtree:
			visit_order = rest_order
			MAZE_TILE_VISIT_ORDER = rest_order
			remaining_drones -= best_cut_drones
			owned_map_is_current = False
		else:
			MAZE_TILE_OWNER = child_tiles
			visit_order = child_order
			MAZE_TILE_VISIT_ORDER = child_order
			MAZE_ROOT_TILE = best_cut_tile
			root_tile = best_cut_tile
			remaining_drones = best_cut_drones
			owned_map_is_current = True
	if not owned_map_is_current:
		final_owned_tiles = {}
		for final_tile in visit_order:
			final_owned_tiles[final_tile] = True
		MAZE_TILE_OWNER = final_owned_tiles
	mz_park()


def mz_serve_r(gold_goal, gold_per_treasure, substance_cost, starting_gold, should_park):
	global MAZE_KNOWN_MAX_DRONES
	global MAZE_RACE_DISTANCE
	mz_finish_my_doors(substance_cost, gold_goal)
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
	else:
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
		pass
	use_item(Items.Weird_Substance, substance_cost)
	MAZE_STARTING_GOLD = num_items(Items.Gold)
	MAZE_START_TIME = get_time()
	main_explore_result = mz_explore_edges(0, start_tile_owners, maze_size, substance_cost, gold_goal, True)
	mz_after_exp_live(main_explore_result, worker_handles, gold_goal, stop_time, drone_count, should_park)

# ---- dinosaur snake (dinosaurs.py, whole field) ------------------------------------------------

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








def mz_explore3(start_tile_owners):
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
	maze_size = MAZE_SIZE
	global DIR_TILE_INDEX_OFFSET
	dir_offsets = [maze_size, 1, -maze_size, -1]
	DIR_TILE_INDEX_OFFSET = dir_offsets
	directions = ALL_DIRECTIONS
	reverse_directions = OPPOSITE_DIRECTIONS
	drone_id = MAZE_MY_DRONE_ID
	current_tile = get_pos_x() + get_pos_y() * maze_size
	root_tile = current_tile
	if len(start_tile_owners) == 1:
		if max_drones() == 1:
			total_tiles = maze_size * maze_size
			top_row_start = total_tiles - maze_size
			max_coord = maze_size - 1
			current_neighbors = []
			tile_walls = []
			current_node_record = (None, North, North, current_tile, current_tile, tile_walls, tile_walls, 0, current_neighbors)
			parent_dir = {current_tile: current_node_record}
			dir_info_north = (maze_size, North, South, (1, 1, 0, 1))
			dir_info_east = (1, East, West, (1, 1, 1, 0))
			dir_info_south = (-maze_size, South, North, (0, 1, 1, 1))
			dir_info_west = (-1, West, East, (1, 0, 1, 1))
			treasure_pos = measure()
			treasure_tile = -1
			treasure_x = -1
			treasure_y = -1
			used_substance = False
			if treasure_pos:
				treasure_x, treasure_y = treasure_pos
				treasure_tile = treasure_x + treasure_y * maze_size
				if current_tile == treasure_tile:
					use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
					used_substance = True
					treasure_pos = measure()
					if treasure_pos:
						treasure_x, treasure_y = treasure_pos
						treasure_tile = treasure_x + treasure_y * maze_size
					else:
						treasure_tile = -1
			other_dirs = None
			priority_dirs = None
			current_x = current_tile % maze_size
			current_y = current_tile // maze_size
			if current_tile < top_row_start:
				if can_move(North):
					if current_y < treasure_y:
						priority_dirs = (dir_info_north, priority_dirs)
					else:
						other_dirs = (dir_info_north, other_dirs)
				else:
					tile_walls.append(North)
			if current_x < max_coord:
				if can_move(East):
					if current_x < treasure_x:
						priority_dirs = (dir_info_east, priority_dirs)
					else:
						other_dirs = (dir_info_east, other_dirs)
				else:
					tile_walls.append(East)
			if current_y:
				if can_move(South):
					if current_y > treasure_y:
						priority_dirs = (dir_info_south, priority_dirs)
					else:
						other_dirs = (dir_info_south, other_dirs)
				else:
					tile_walls.append(South)
			if current_x:
				if can_move(West):
					if current_x > treasure_x:
						priority_dirs = (dir_info_west, priority_dirs)
					else:
						other_dirs = (dir_info_west, other_dirs)
				else:
					tile_walls.append(West)
			unvisited_tiles_left = total_tiles - 1
			current_depth = 0
			solo_backtrack_stack = None
			while True:
				if priority_dirs:
					popped_dir_info, priority_dirs = priority_dirs
				elif other_dirs:
					popped_dir_info, other_dirs = other_dirs
				else:
					priority_dirs, other_dirs, current_tile, reverse_dir, current_neighbors, tile_walls, current_node_record, solo_backtrack_stack = solo_backtrack_stack
					move(reverse_dir)
					current_depth -= 1
					continue
				tile_offset, forward_dir, reverse_dir, allowed_dir_mask = popped_dir_info
				neighbor_tile = current_tile + tile_offset
				if used_substance:
					if neighbor_tile in parent_dir:
						continue
				move(forward_dir)
				if neighbor_tile == treasure_tile:
					use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
					used_substance = True
					treasure_pos = measure()
					if treasure_pos:
						treasure_x, treasure_y = treasure_pos
						treasure_tile = treasure_x + treasure_y * maze_size
					else:
						treasure_tile = -1
						treasure_x = -1
				current_depth += 1
				next_tile_walls = []
				prev_neighbors = current_neighbors
				prev_tile = current_tile
				prev_tile_walls = tile_walls
				prev_node_record = current_node_record
				current_neighbors = [(forward_dir, reverse_dir, current_tile, next_tile_walls, tile_walls, prev_neighbors)]
				prev_neighbors.append((reverse_dir, forward_dir, neighbor_tile, tile_walls, next_tile_walls, current_neighbors))
				current_node_record = (prev_node_record, reverse_dir, forward_dir, current_tile, neighbor_tile, tile_walls, next_tile_walls, current_depth, current_neighbors)
				parent_dir[neighbor_tile] = current_node_record
				current_tile = neighbor_tile
				tile_walls = next_tile_walls
				unvisited_tiles_left -= 1
				if not unvisited_tiles_left:
					break
				next_other_dirs = None
				next_priority_dirs = None
				current_x = current_tile % maze_size
				current_y = current_tile // maze_size
				check_north, check_east, check_south, check_west = allowed_dir_mask
				if check_north:
					if current_tile < top_row_start:
						if can_move(North):
							if used_substance and current_tile + maze_size in parent_dir:
								tile_walls.append(North)
							elif current_y < treasure_y:
								next_priority_dirs = (dir_info_north, next_priority_dirs)
							else:
								next_other_dirs = (dir_info_north, next_other_dirs)
						else:
							tile_walls.append(North)
				if check_east:
					if current_x < max_coord:
						if can_move(East):
							if used_substance and current_tile + 1 in parent_dir:
								tile_walls.append(East)
							elif current_x < treasure_x:
								next_priority_dirs = (dir_info_east, next_priority_dirs)
							else:
								next_other_dirs = (dir_info_east, next_other_dirs)
						else:
							tile_walls.append(East)
				if check_south:
					if current_y:
						if can_move(South):
							if used_substance and current_tile - maze_size in parent_dir:
								tile_walls.append(South)
							elif current_y > treasure_y:
								next_priority_dirs = (dir_info_south, next_priority_dirs)
							else:
								next_other_dirs = (dir_info_south, next_other_dirs)
						else:
							tile_walls.append(South)
				if check_west:
					if current_x:
						if can_move(West):
							if used_substance and current_tile - 1 in parent_dir:
								tile_walls.append(West)
							elif current_x > treasure_x:
								next_priority_dirs = (dir_info_west, next_priority_dirs)
							else:
								next_other_dirs = (dir_info_west, next_other_dirs)
						else:
							tile_walls.append(West)
				if next_priority_dirs:
					solo_backtrack_stack = (priority_dirs, other_dirs, prev_tile, reverse_dir, prev_neighbors, prev_tile_walls, prev_node_record, solo_backtrack_stack)
					priority_dirs = next_priority_dirs
					other_dirs = next_other_dirs
				elif next_other_dirs:
					solo_backtrack_stack = (priority_dirs, other_dirs, prev_tile, reverse_dir, prev_neighbors, prev_tile_walls, prev_node_record, solo_backtrack_stack)
					priority_dirs = None
					other_dirs = next_other_dirs
				else:
					move(reverse_dir)
					current_tile = prev_tile
					current_neighbors = prev_neighbors
					tile_walls = prev_tile_walls
					current_node_record = prev_node_record
					current_depth -= 1
			MAZE_PARENT_DIR = parent_dir
			MAZE_CURRENT_TILE = current_tile
			MAZE_ROOT_TILE = root_tile
			MAZE_WAITING_TILE = root_tile
			return
	root_x = current_tile % maze_size
	root_row_start = current_tile - root_x
	root_row_end = root_row_start + maze_size
	parent_dir = {current_tile: -1}
	tile_depth = {}
	for start_tile in start_tile_owners:
		tile_depth[start_tile] = -1
	tile_depth[current_tile] = 0
	parent_tile = {current_tile: current_tile}
	current_neighbors = []
	open_neighbors = {current_tile: current_neighbors}
	visit_order = [current_tile]
	reached_starts = []
	multi_backtrack_stack = None
	pending_dirs_stack = []
	dir_info_north = (0, maze_size, North, South, 2)
	dir_info_east = (1, 1, East, West, 3)
	dir_info_south = (2, -maze_size, South, North, 0)
	dir_info_west = (3, -1, West, East, 1)
	other_dir_infos = ((dir_info_east, dir_info_south, dir_info_west), (dir_info_north, dir_info_south, dir_info_west), (dir_info_north, dir_info_east, dir_info_west), (dir_info_north, dir_info_east, dir_info_south))
	other_dirs = None
	pending_dir_count = 0
	for dir_info in (dir_info_north, dir_info_east, dir_info_south, dir_info_west):
		dir_index, tile_offset, forward_dir, reverse_dir, initial_back_dir = dir_info
		if can_move(forward_dir):
			neighbor_tile = current_tile + tile_offset
			if neighbor_tile in start_tile_owners:
				parent_dir[neighbor_tile] = dir_index
				tile_depth[neighbor_tile] = 1
				parent_tile[neighbor_tile] = current_tile
				current_neighbors.append(neighbor_tile)
				open_neighbors[neighbor_tile] = [current_tile]
				reached_starts.append(neighbor_tile)
			else:
				other_dirs = (dir_info, other_dirs)
				pending_dir_count += 1
	pending_dirs_stack.append(other_dirs)
	current_depth = 0
	fetch_distance_limit = 0
	if len(start_tile_owners) == 16:
		fetch_distance_limit = MAZE_FETCH_WHILE_MAPPING_DIST
	last_treasure_seen = {}
	cached_treasure_tile = -1
	single_next_dir_info = None
	single_next_tile = 0
	while True:
		if single_next_dir_info:
			dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = single_next_dir_info
			neighbor_tile = single_next_tile
			single_next_dir_info = None
		else:
			if not pending_dir_count:
				break
			if other_dirs:
				popped_dir_info, other_dirs = other_dirs
				pending_dir_count -= 1
				dir_index, tile_offset, forward_dir, reverse_dir, back_dir_index = popped_dir_info
				neighbor_tile = current_tile + tile_offset
				if neighbor_tile in tile_depth:
					continue
			else:
				pending_dirs_stack.pop()
				other_dirs = pending_dirs_stack[-1]
				reverse_dir, current_tile, current_neighbors, multi_backtrack_stack = multi_backtrack_stack
				move(reverse_dir)
				current_depth -= 1
				continue
		if fetch_distance_limit:
			measured_treasure = measure()
			if measured_treasure not in last_treasure_seen:
				last_treasure_seen = {measured_treasure: 1}
				if measured_treasure:
					measured_treasure_x, measured_treasure_y = measured_treasure
					measured_tile = measured_treasure_x + measured_treasure_y * maze_size
					cached_treasure_tile = measured_tile
					if measured_tile in parent_tile:
						walk_tile = current_tile
						target_walk_tile = measured_tile
						walk_depth = tile_depth[walk_tile]
						target_walk_depth = tile_depth[target_walk_tile]
						steps_up = []
						steps_down = []
						depth_diff = walk_depth - target_walk_depth
						if depth_diff > 0:
							for step_idx in range(depth_diff):
								steps_up.append(parent_dir[walk_tile])
								walk_tile = parent_tile[walk_tile]
						elif depth_diff < 0:
							for step_idx in range(-depth_diff):
								steps_down.append(parent_dir[target_walk_tile])
								target_walk_tile = parent_tile[target_walk_tile]
						remaining_fetch_budget = fetch_distance_limit - len(steps_up) - len(steps_down)
						if walk_tile != target_walk_tile and remaining_fetch_budget >= 2:
							for step_idx in range(remaining_fetch_budget // 2):
								steps_up.append(parent_dir[walk_tile])
								walk_tile = parent_tile[walk_tile]
								steps_down.append(parent_dir[target_walk_tile])
								target_walk_tile = parent_tile[target_walk_tile]
								if walk_tile == target_walk_tile:
									break
						if walk_tile == target_walk_tile and len(steps_up) + len(steps_down) <= fetch_distance_limit:
							for fetch_dir_index in steps_up:
								move(reverse_directions[fetch_dir_index])
							for fetch_dir_index in steps_down[::-1]:
								move(directions[fetch_dir_index])
							if get_entity_type() == ENTITY_TREASURE:
								if num_items(ITEM_GOLD) < MAZE_GOLD_GOAL:
									use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
							for fetch_dir_index in steps_down:
								move(reverse_directions[fetch_dir_index])
							for fetch_dir_index in steps_up[::-1]:
								move(directions[fetch_dir_index])
				else:
					cached_treasure_tile = -1
		move(forward_dir)
		if neighbor_tile == cached_treasure_tile:
			if get_entity_type() == ENTITY_TREASURE:
				if num_items(ITEM_GOLD) < MAZE_GOLD_GOAL:
					use_item(ITEM_WEIRD_SUBSTANCE, MAZE_SUBSTANCE_COST)
		multi_backtrack_stack = (reverse_dir, current_tile, current_neighbors, multi_backtrack_stack)
		prev_depth = current_depth
		current_depth += 1
		current_neighbors.append(neighbor_tile)
		current_neighbors = [current_tile]
		open_neighbors[neighbor_tile] = current_neighbors
		parent_tile[neighbor_tile] = current_tile
		current_tile = neighbor_tile
		parent_dir[current_tile] = dir_index
		tile_depth[current_tile] = current_depth
		visit_order.append(current_tile)
		open_dir_1 = None
		open_dir_2 = None
		open_dir_3 = None
		for dir_info in other_dir_infos[back_dir_index]:
			check_dir_idx, check_tile_offset, check_forward_dir, check_reverse_dir, check_back_dir = dir_info
			if can_move(check_forward_dir):
				check_neighbor_tile = current_tile + check_tile_offset
				if check_neighbor_tile not in tile_depth:
					if open_dir_1:
						if open_dir_2:
							open_dir_3 = dir_info
						else:
							open_dir_2 = dir_info
					else:
						open_dir_1 = dir_info
						open_neighbor_1 = check_neighbor_tile
				elif tile_depth[check_neighbor_tile] < 0:
					parent_dir[check_neighbor_tile] = check_dir_idx
					tile_depth[check_neighbor_tile] = current_depth + 1
					parent_tile[check_neighbor_tile] = current_tile
					current_neighbors.append(check_neighbor_tile)
					open_neighbors[check_neighbor_tile] = [current_tile]
					reached_starts.append(check_neighbor_tile)
					if start_tile_owners[check_neighbor_tile] < drone_id:
						halfway_depth = current_depth // 2
					else:
						halfway_depth = (current_depth + 1) // 2
					pending_dirs_stack[prev_depth] = other_dirs
					prune_depth = prev_depth
					while prune_depth > halfway_depth:
						pruned_dir_list = pending_dirs_stack[prune_depth]
						if pruned_dir_list:
							while pruned_dir_list:
								popped_branch_item, pruned_dir_list = pruned_dir_list
								pending_dir_count -= 1
							pending_dirs_stack[prune_depth] = None
						prune_depth -= 1
					other_dirs = pending_dirs_stack[prev_depth]
					if current_depth > halfway_depth:
						open_dir_1 = None
						open_dir_2 = None
						break
		if open_dir_1:
			if open_dir_2:
				current_x = current_tile % maze_size
				next_other_dirs = None
				next_priority_dirs = None
				if open_dir_3:
					open_branches = (open_dir_1, open_dir_2, open_dir_3)
					pending_dir_count += 3
				else:
					open_branches = (open_dir_1, open_dir_2)
					pending_dir_count += 2
				for dir_info in open_branches:
					check_dir_idx, check_tile_offset, check_forward_dir, check_reverse_dir, check_back_dir = dir_info
					if check_dir_idx < 2:
						if (check_dir_idx == 0 and current_tile < root_row_start) or (check_dir_idx == 1 and current_x < root_x):
							next_priority_dirs = (dir_info, next_priority_dirs)
						else:
							next_other_dirs = (dir_info, next_other_dirs)
					elif (check_dir_idx == 2 and current_tile >= root_row_end) or (check_dir_idx == 3 and current_x > root_x):
						next_priority_dirs = (dir_info, next_priority_dirs)
					else:
						next_other_dirs = (dir_info, next_other_dirs)
				if next_priority_dirs:
					if not next_other_dirs:
						next_other_dirs = next_priority_dirs
					else:
						popped_branch_item, priority_tail_1 = next_priority_dirs
						if priority_tail_1:
							second_priority_dir, priority_tail_2 = priority_tail_1
							next_other_dirs = (popped_branch_item, (second_priority_dir, next_other_dirs))
						else:
							next_other_dirs = (popped_branch_item, next_other_dirs)
				pending_dirs_stack[prev_depth] = other_dirs
				pending_dirs_stack.append(next_other_dirs)
				other_dirs = next_other_dirs
			else:
				pending_dirs_stack[prev_depth] = other_dirs
				pending_dirs_stack.append(None)
				other_dirs = None
				single_next_dir_info = open_dir_1
				single_next_tile = open_neighbor_1
		elif pending_dir_count:
			reverse_dir, current_tile, current_neighbors, multi_backtrack_stack = multi_backtrack_stack
			move(reverse_dir)
			current_depth -= 1
	for start_tile in start_tile_owners:
		if tile_depth[start_tile] < 0:
			tile_depth.pop(start_tile)
	trimmed_tiles = {}
	for other_start_tile in reached_starts:
		trimmed_tiles[other_start_tile] = True
		other_drone_id = start_tile_owners[other_start_tile]
		start_distance = tile_depth[other_start_tile]
		if other_drone_id < drone_id:
			owned_half_depth = (start_distance - 1) // 2
		else:
			owned_half_depth = start_distance // 2
		walk_tile = parent_tile[other_start_tile]
		trimmed_step_count = start_distance - 1 - owned_half_depth
		if trimmed_step_count > 0:
			for step_idx in range(trimmed_step_count):
				trimmed_tiles[walk_tile] = True
				walk_tile = parent_tile[walk_tile]
	trimmed_tiles[root_tile] = True
	owned_tiles = {root_tile: True}
	subtree_sizes = {root_tile: 1}
	reverse_owned_stack = None
	for walk_tile in visit_order:
		parent_of_tile = parent_tile[walk_tile]
		if parent_of_tile in owned_tiles:
			if walk_tile not in trimmed_tiles:
				owned_tiles[walk_tile] = True
				subtree_sizes[walk_tile] = 1
				reverse_owned_stack = (walk_tile, parent_of_tile, reverse_owned_stack)
	half_owned_count = len(owned_tiles) // 2
	waiting_tile = root_tile
	while reverse_owned_stack:
		walk_tile, parent_of_tile, reverse_owned_stack = reverse_owned_stack
		current_x = subtree_sizes[walk_tile]
		if current_x > half_owned_count:
			waiting_tile = walk_tile
			break
		subtree_sizes[parent_of_tile] += current_x
	MAZE_OPEN_NEIGHBORS = open_neighbors
	MAZE_TILE_OWNER = owned_tiles
	MAZE_HAS_SHORTCUT_WALL = False
	MAZE_WALLS_TO_CHECK = {}
	MAZE_PATHS_NEED_REBUILD = True
	MAZE_SHORTEST_PATHS = {}
	MAZE_PARENT_DIR = parent_dir
	MAZE_TILE_DEPTH = tile_depth
	MAZE_ROOT_TILE = root_tile
	MAZE_WAITING_TILE = waiting_tile
	MAZE_CURRENT_TILE = current_tile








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


def cyc_tables(build_mode, unused_param):
	if build_mode >= 5:
		dino_table_variant = build_mode - 5
		table_half_drone = spawn_drone(dino_mk_tbl, 1, dino_table_variant)
		coord_table_drone = None
		if not dino_table_variant:
			coord_table_drone = spawn_drone(dino_mk_pxy)
		dino_table = dino_mk_tbl(0, dino_table_variant)
		if table_half_drone != None:
			dino_table += wait_for(table_half_drone)
		else:
			dino_table += dino_mk_tbl(1, dino_table_variant)
		if not dino_table_variant:
			if coord_table_drone != None:
				return (dino_table, wait_for(coord_table_drone))
			return (dino_table, dino_mk_pxy())
		return dino_table
	if build_mode >= 3:
		start_lap, lap_count, base_tile_rows = unused_param
		end_lap = start_lap + lap_count
		base_step_offset = start_lap * 256
		blank_256_block = [None]
		for repeat_idx in range(8):
			blank_256_block += blank_256_block
		unrolled_entries = blank_256_block + blank_256_block
		for repeat_idx in range(lap_count):
			unrolled_entries += blank_256_block
		unrolled_entries.append(None)
		empty_dir_list = SNAKE_EMPTY_DIR_LIST
		delay_offset = 2 * (build_mode - 3)
		next_tile_entry = None
		for lap_idx in range(end_lap, start_lap - 1, -1):
			range_end = lap_idx * 256
			delayed_lap_base = range_end + delay_offset
			lap_table_offset = range_end - base_step_offset
			for tile_in_lap, next_cycle_dir, next_tile_pos, long_jump_prev_pos, switch_jumps, long_jump_dir, long_jump_target, short_jump_prev_pos, short_jump_dir, short_jump_target, min_jump_target, switch_jump_target, long_jump_lookup_idx, short_jump_lookup_idx in base_tile_rows:
				next_tile_entry = (empty_dir_list, next_cycle_dir, next_tile_pos + range_end, long_jump_prev_pos + delayed_lap_base, switch_jumps + delayed_lap_base, long_jump_dir, long_jump_target + range_end, short_jump_prev_pos + delayed_lap_base, short_jump_dir, short_jump_target + range_end, min_jump_target + range_end, switch_jump_target + range_end, next_tile_entry, unrolled_entries[lap_table_offset + long_jump_lookup_idx], unrolled_entries[lap_table_offset + short_jump_lookup_idx])
				unrolled_entries[lap_table_offset + tile_in_lap] = next_tile_entry
		return unrolled_entries[:lap_count * 256]
	if build_mode == 2:
		neighbors_by_dir = ([], [], [], [])
		valid_neighbors = []
		append_valid = valid_neighbors.append
		north_or_start, append_east, append_south, append_west = neighbors_by_dir[0].append, neighbors_by_dir[1].append, neighbors_by_dir[2].append, neighbors_by_dir[3].append
		for north_tile, east_tile, south_tile, west_tile in SNAKE_NEIGHBORS_PADDED:
			north_or_start(north_tile)
			append_east(east_tile)
			append_south(south_tile)
			append_west(west_tile)
			onboard_neighbors = []
			if north_tile < 256:
				onboard_neighbors.append(north_tile)
			if east_tile < 256:
				onboard_neighbors.append(east_tile)
			if south_tile < 256:
				onboard_neighbors.append(south_tile)
			if west_tile < 256:
				onboard_neighbors.append(west_tile)
			append_valid(onboard_neighbors)
		tile_coords = []
		append_coord = tile_coords.append
		tile_x_table = SNAKE_TILE_X_LIST
		tile_y_table = SNAKE_TILE_Y_LIST
		for coord_index in range(256):
			append_coord((tile_x_table[coord_index], tile_y_table[coord_index]))
		return (valid_neighbors, neighbors_by_dir, tile_coords)
	total_tiles = SNAKE_TOTAL_TILES
	chunk_step = total_tiles // 8
	chunk_handles = []
	for north_or_start, range_end in ((chunk_step, 2 * chunk_step), (2 * chunk_step, 3 * chunk_step), (3 * chunk_step, 4 * chunk_step), (4 * chunk_step, 5 * chunk_step), (5 * chunk_step, 6 * chunk_step), (6 * chunk_step, 7 * chunk_step), (7 * chunk_step, total_tiles)):
		chunk_handles.append((spawn_drone(cyc_chunk, north_or_start, range_end), north_or_start, range_end))
	chunk_results = [cyc_chunk(0, chunk_step)]
	for chunk_handle, north_or_start, range_end in chunk_handles:
		if chunk_handle != None:
			chunk_results.append(wait_for(chunk_handle))
		else:
			chunk_results.append(cyc_chunk(north_or_start, range_end))
	next_loop_dirs, longest_jump_dists, longest_jump_dirs, shortest_jump_dists, shortest_jump_dirs, edges_per_tile = [], [], [], [], [], []
	for chunk_data in chunk_results:
		next_loop_dirs += chunk_data[0]
		longest_jump_dists += chunk_data[1]
		longest_jump_dirs += chunk_data[2]
		shortest_jump_dists += chunk_data[3]
		shortest_jump_dirs += chunk_data[4]
		edges_per_tile += chunk_data[5]
	min_ahead_jump = [0]
	for repeat_idx in range(8):
		min_ahead_jump += min_ahead_jump
	best_ahead_dist = 1000000
	for chunk_step in range(2 * total_tiles - 1, -1, -1):
		tile_index = chunk_step % total_tiles
		best_ahead_dist += 1
		if shortest_jump_dists[tile_index] < best_ahead_dist:
			best_ahead_dist = shortest_jump_dists[tile_index]
		min_ahead_jump[tile_index] = best_ahead_dist
	no_switch_row = [256]
	for repeat_idx in range(3):
		no_switch_row += no_switch_row
	half_switch_jumps = no_switch_row + []
	for band_index in range(7):
		range_end = 231 - 32 * band_index
		half_switch_jumps += (range_end, range_end - 1, range_end - 2, range_end - 3, range_end - 4, range_end - 5, range_end - 6, 241, range_end - 8, 247, 246, 245, 244, 243, 242, 256)
	half_switch_jumps += no_switch_row
	switch_jumps = half_switch_jumps + half_switch_jumps
	base_tile_rows = []
	append_base_row = base_tile_rows.append
	for coord_index in range(255, -1, -1):
		long_jump_target = coord_index + shortest_jump_dists[coord_index]
		long_jump_lookup_idx = long_jump_target
		if long_jump_lookup_idx >= 512:
			long_jump_lookup_idx = 512
		short_jump_target = coord_index + longest_jump_dists[coord_index]
		short_jump_lookup_idx = short_jump_target
		if short_jump_lookup_idx >= 512:
			short_jump_lookup_idx = 512
		switch_target_pos = coord_index + switch_jumps[coord_index]
		append_base_row((coord_index, next_loop_dirs[coord_index], coord_index + 1, long_jump_target - 256, switch_target_pos - 256, shortest_jump_dirs[coord_index], long_jump_target, short_jump_target - 256, longest_jump_dirs[coord_index], short_jump_target, coord_index + min_ahead_jump[coord_index], switch_target_pos, long_jump_lookup_idx, short_jump_lookup_idx))
	first_lap_padding = [None]
	for repeat_idx in range(8):
		first_lap_padding += first_lap_padding
	unrolled_tables_pair = [first_lap_padding, first_lap_padding + []]
	unroll_worker_jobs = []
	for unroll_mode in (3, 4):
		for north_or_start, job_lap_count in ((1, 4), (5, 4), (9, 3)):
			if unroll_mode == 3 and north_or_start == 1:
				continue
			unroll_worker_jobs.append((unroll_mode, north_or_start, job_lap_count, spawn_drone(cyc_tables, unroll_mode, (north_or_start, job_lap_count, base_tile_rows))))
	unrolled_tables_pair[0] += cyc_tables(3, (1, 4, base_tile_rows))
	shifted_next_dirs = cyc_rep([next_loop_dirs[255]] + next_loop_dirs[:255])
	shifted_next_dirs.append(next_loop_dirs[255])
	for unroll_mode, north_or_start, job_lap_count, unroll_handle in unroll_worker_jobs:
		if unroll_handle:
			unrolled_tables_pair[unroll_mode - 3] += wait_for(unroll_handle)
		else:
			unrolled_tables_pair[unroll_mode - 3] += cyc_tables(unroll_mode, (north_or_start, job_lap_count, base_tile_rows))
	unrolled_table, unrolled_delay_table = unrolled_tables_pair
	empty_seen_template = [-1]
	empty_body_template = [-258]
	empty_bad_template = [-5]
	for repeat_idx in range(8):
		empty_seen_template += empty_seen_template
		empty_body_template += empty_body_template
		empty_bad_template += empty_bad_template
	empty_body_template_2 = empty_seen_template + [1000000000]
	empty_seen_template.append(1000000000)
	empty_body_template.append(1000000000)
	empty_bad_template.append(-5)
	return [unrolled_table, shifted_next_dirs, None, None, edges_per_tile, unrolled_delay_table, [[empty_seen_template, empty_body_template_2], [empty_body_template, empty_bad_template]]]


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
	return [primary_dirs, mirror_dirs, tile_step_map]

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
	worker_tasks = [
		[2, [(0, 0, 32, 'öË#$)-159>Ò(Ê*.26:?BCÕ,à0Ì4Ð8â=;ĢÝ#$()-å159>;ģÕ#$()á-;Ĥà#$(),;ĢÌ#$(),-0Ï159Ð>;ĦÑ#$(),-01Ð459;öÊ*.26:?BCÖ-Ø1Í5Û9Ô>;÷Ô#$(,048=>Ö-Ø1Í5Û9;ĩÛ#$(,048=>;ĩÍ#$(,0489=>;ĩØ#$(,04589=>;ĩÖ#$(,014589=>;øÒ&(*+.0Î,×/37<@Aæ26:?BCÓ4Ù8;ĮÚ&(+/37<@AË*.Ü0ã26:?BC;øÎ&(+,/37<@AÜ0Ó4Ù8;İÜ&(+,/37<@A;İÓ&(+,/037<@A;İÙ&(+,/0347<@A;üÌ!#$%&()+,-/034;ħÐ!%&+/37â*.26:<?@ABC;ýÑ#$(),-01;ĮÒ!#$%),48>×-1=Þ59;ÿÞ579<=@A;āß.12569:;đÕ!#$%&()+,-1;Ąæ26:?BC;ćã269:>?BC;Ēà!#$%&()+,/0á-347<@A;Ďà!#$%&()+,/0'), (0, 1, 64, 'ĂÉ!#$%&*,-./Ï()1ã08Ê4567Ð9Ë=>?@æAÑBÚEFÌGHåIÒJàMUVYâNÍOP×QÓRÎWXÔZ;ĢÉ+3<DLT]^Ú2:èCKSê[_`abcd;ģæ()0189BÚCKS[cdåJRZëNÉ_`ab;ĤÊ!#$%&*+,-./3<DLT]^_`ab;ĤË!#$%&*+,-./34567<DLT]^_`ab;ùì()0189ABÚ2:=CEFKS[cdåIJRZàMUVYóNÍOP×QÎWX;ú×()0189ABIJQRZÚ2:=CEFKS[cdàMUVYóNÎWX;ûÚ+,234:<=>CDEFKLST[]^cd;üã028:Ð49è5>CEKSí6=ê7[_`abcdÑ?Bé@òAIâFGHNÒJÞMUVÙOPWXÓQRÔYZ;ĪÏ02:Ð68é7ð=ÑAÒIß[_`abcd;īè4=FMNUVé6?GHIJOPQRWXYZß89AB;Ĭé89ABè[abcdÏ_`;ĭÏ6789?@AGHIOPQWXYèBJRZ;ýð=>Ñ?ABÝ@KS[abcdÙEOPWXâFGHNÒIJÞMUVÓQRÔYZ;ýÝ=>?@EFGHJKRSZ[abcd;þä+,3ð4=>ÙEOPSWX[cdâFGHNÒIJÞMUVÓQRÔYZ;þÙEFGHIMNOPQSUVWXZ[cd;ÿä+,-.3ð45<=>?@DâFGHNOPÞMUVWXÓQRÔYZ;ÿâFGHMNOPQRUVWXYZ;Āä+,-.3ð456<=>?@DÞEFMNOUVWXÔYZ;Āð+,3456<=>?@D;āä+,-.3456<DLT]^Þ=>EFGMNOPUVWX;ķä=Ô>EFGMNOPUVWX;Ăç#$%&(),4=EMUVWXYÜ-./0Ø5678>?ABñ@áFGHINOPQÖJRïZ;Ĺï#$%&(),4=EMUVWXY;ĹÖ#$%&(),4=EMUVWXYZ;Ĺî#$%&(),4=EJMRUVWXYZñFØGHNOPÕIQ;ĂÛ#$%&,4=EMUVWXÜ-./05678ñ>?@AFGHN;ĽÛ-.5Õ/0678;ľÛ>FNÕ?@AGH;ăá6789:>?@ABCFGHINOPQ;č×!#$%&()*/01789@ABHIJPQRZó+,-.3456<?DGLNO;ąî#$%&(),-./014=EJMRUVWXYZ;čó()+,-.034568<?ADGIJLNO;Đê+,-./37<CDKLT[]^_`abcdí456=EMSUòAGIJORVWXYZ;Ēì()+,01389<ABDLT]^;Ęæ!#$%&()*/01789@ABJPQRXYZ;ėí456=>?@AEFGHIMSU'), (0, 2, 96, 'ĂÉ!#$%&()*+.01234567IUÏ,-89Ê=?@ABCDô>JéEQ^ÐFËKLMNOPÑRáVWXÙYZÌ[]Ò_æbnvÜcopqrsídefgÍhi×jÓkÎtuÔw;ĢÉ/<HTamyzì:GSë`lx{|}~¡¢£¤¥¦;ģ×,-89Ê>îFRËJíVWXÌYZé_kw;öëPQ]^_`ijklstuvwx{|}~¡¢£¤¥¦;ĤÊ!#$%&()*+.1234567ì/0<HT`almxyz{|}~¡¢£¤¥¦ËIÜU;÷ß9:FGRS[]^_`hijkltuvwx{|}~¡¢£¤¥¦;ĦË!#$%&()*+.567=>?@ABCDì1234×EFQR^_kwÜVdeÌWXÍfïg;ĨÌ!#$%&()*+.567=>?@ABCDJKLMNOPÜI;ĩÌ,-8EIQUV^bcdefghijnopqì9FR_krstuvw;ú×,-89EFQR^_jkwï/0<HTagmyzÜ:GIJSUVWX`cdelopqrsx¥¦æbnvÎtu;ûÜ/0:<=GHIJKSTUVWX`acdefklopqrswx¥¦;üÐ=?@ABCEFô>JKåDâLÑMQRÙNOPYZfqrÛS`lx{|}~¡¢£¤¥¦áVWX[]cÒ^_èbnoÞdipstuãeghÓjkÔvw;ĭÏ=bnpô?@ABCLMVWXcdåEFNOPQRYZ[]^_fghijkrstuvwÛeoq;ĮôDEFNOPQRYZ[]^_jkÛfghirstuvw;įÏ>?@ABCDEFJKLMNOWXYZ[dÛPQRV]^_cjk;ýÙIJNOPUYZfqrÑKMQRâLáVWX[]cÒ^_èbnoÞdipstuãeghlÓjkÔvwäx}~¡¢£¤¥¦;ýâLMNOPQRXYZ[]^_efghijkqrstuvw;ıÑ!#$%&()*+,-.56789:>?@ABCDEFGLS`ä/01234<HTamyz{|Ý=;þÙIJNOPUVWYZcdfopqrvwx¡¢£¤¥¦ãX[]^eghijl;ĳÒ!#$%&()*+,-.789:@BDEFGLMNOQRS`lä56CPÝ>Að?IJKUáYZÞefgqrÓh;ĵä=IUbnÒ>?AJKádefghijkopqrstuvw;ĀÝ/0123456<=>ABCHTamyz{|}~¡¢ð?@IJKLUVWXèbcnoÞdefgipqrstuÔvw;ķÞ/01234<=>Ó56ABCHTamvwyz{|}~¡¢ðbcno;āÝ/0123456<=>?@ABCHIJKLTamyz{|}~¡¢èUVWXYbcdefgnopqrstu;ĹÝUVWbcdnoÔXYefgpqrstu;ąÕ!./9:<EGHST`ajlmxyz{|}~¡¢£¤¥¦ê123>?@Ú45678ABCDçFR_kàJKLMNOPQòY^fñZ[]ghi;Ļç#$%&()*+,-0=IUbnopqrstuvwàVWòXZ[]egÖcdhi;ļÖ#$%&()*+0=IUbefgnopqrstuÕ,-FR]^_kvwàXYZ[;ĽÖ12>?Õ345678@ABCD;ľÖJKVWÕLMNOPQXYZ[;Ĝ×!#$%&()*+,-.789DEFPQR]^_ijkwæ>IJUVWX`bcdeflnopqrstuvx~¡¢£¤¥¦;ąñ9:ABCDEFGMNOPQRSYZ[]^_`fghijkl;ćê123>?@JV^_jkvw;ċð?@ABIJKLMNOUVWXYZbcno;Ķá!#$%&()*+,-.9:?@ABFGJKLMNORS^_`lä78>DEQ;ŀæ!#$%&()*+,-.78DEPQR]^_ijkwï9F;ĔòXYZ[]^efghij;Ėî/0123456<=CFHIORTUabmnoxyz{|}~¡¢£¤¥¦ó>?@ABíJKLMNPVWXYZ]cdefghi;Ňí/0<=HITUabmyz{|}~¡¢£¤ó123456COnoéFRx¥¦;ňó/0<=HIJLMPTUV]abcmyz{|}~¡¢éKNWXYZdefghi£¤'), (2, 0, 32, 'õÉ!Ê#Ë$Ì%Í&Î(Ï)*+;ĢÐ,-.Ñ/Ò0Ó1Ô2;õÉ!Õ#Ö$%×&Ø(Ù)Ú*;ĢÛ()È*+;ģÈ12;ĤÈ()*;ĥ;ĢÜ)Ý*È+;ĩ;ĤÞ$%&ß()*+;ĤÈ*;Ħà/01;õÉ!Ê#Ë$á%;ģ;īâ()*+,-;ģÈ2;Ĥ;Ĥã&()*+,-./;ĦÈ0;ħØ(;õÉ!Ê#;ī;ĭ;ĥä&å(È);Ĺ;ĩÈ*;ĳ;Į;ĹÈ(;İ'), (2, 1, 64, 'õÉ!Ê#$%&Ë(;ĢÌ);ģÍ*;ĤÎ+;ĥÏ,;ĦÐ-./0;ĢÑ(Ò)*Ó+Ô,Õ-.;ĨÖ+×,-./;ĨÖ+Ø,Ù-È.;ĪÚ-Û.;īÜ.Ý/01;ĬÞ/0ß123456;Ģà#$%&()*+,-./á012â34ã5ä678å9:æ<=>?;Įç5È6789:<=>?;Ħè-;įã5é6;Ī;ħ;Į;ıä678;ĩ;īÜ.Þ/0;ĨÈ,-.;İê./01;į;ī;ĢÑ(ë)*;ĭ;ĥì,;Ĥí+;įÈ012345;Ĩ;ĸÔ,;ļî+,-;Ŀ;ľ;Ń;ı;įÈ345;Ĭ;ĵå9:;ļ;Ĺ'), (2, 2, 96, 'õÉ!Ê#$%&()*+Ë,Ì-./0123456789:<;ĢÍ-Î./0123456789:<=>?@ABCD;õÉ!Ê#$%&()*+Ë,Í-Ï.;ĤÐ/Ñ01234;ĤÐ/Ò0;ĦÓ12;ĢÔ,-.Õ/0Ö123456×789:<=>?@ABC;ĢÔ,-.Ø/Ù0123456789:<;ĤÔ,-.Ø/Ú0Û1;ĪÜ1Ý2;īÞ2ß3;Ĭà34á56789:<;Ģâ#$%&()*+,-./0123456ã789:ä<=å>?æ@ABCD;Į;Ħç1;Įè789È:<=>?@ABCD;Ī;Įé>?@ABÈCD;Ĩ;ħ;ĭ;Ĭê456789:<;ģ;ĮÈ@ABCD;īë3;ĩ;Ī;ĺ;ĪÕ/0È1;İì2345;Ĺí<=>È?;Ĭà34;Ĥî.ï/ð0123456;ĳ;Ģ;ĥ;Ĥî.ï/;Ĥî.;Ŀ;ķ;ı;ŀ;ł;ľÖ123456')]],
		[2, [(1, 0, 64, 'öÊIJËMNÌQRÍUVÎYZÏ^_;÷Ð!#$%&*+./2367<=ËMNÌQRÍUVÎYZÏ^_;øÐ!#$%&*+./2367<=ÌQRÍUVÎYZÏ^_;ùÐ!#$%&*+./2367<=ÍUVÎYZÏ^_;úÐ!#$%&*+./2367<=ÎYZÏ^_;ûÐ!#$%&*+./2367<=Ï^_;ħÎ^_'), (1, 1, 128, 'öÔ!#$%&()*+23<£«´¼ÄÅÓ,4=>DEFLMNTUVWXYÕ-5Ñ:CKÊrsËz{Ì¤¥Í¬®Îµ¶Ï½¾;÷Ô!#$%&()*+23<£«´¼ÄÅÓ,4=>DEFLMNTUVWXYÕ-5Ñ:CKËz{Ì¤¥Í¬®Îµ¶Ï½¾;ģÓ-5:Cz{¤¥¬®µÊK¶½¾;øÑ!#$%&()*+23:<CDKLTUVWXYÕ,-45=>FNÒEMÌ¤¥Í¬®Îµ¶Ï½¾;ùÑ!#$%&()*+23:<CDKLTUVWXYÕ,-45=>FNÒEMÍ¬®Îµ¶Ï½¾;ĦÌ,-45=>EFMN¬®µ¶½¾;úÐ!#$%&()*+23<DLTUVWXYÕ,-45=>FNÒ:CEKMÎµ¶Ï½¾;ûÐ!#$%&()*+23<DLTUVWXYÕ,-45=>FNÒ:CEKMÏ½¾;ĩÐ,-4=EMÎ5:>CFKN½¾;üÒ!#$%&()*+23:<CDEKLMTUVWXYÕ,-45=>FN;ÿÕ,-./4567=>?@FGHNOPQR;ĀÔ!#$%&()*+./0123<IJQR£¦«¯´·¼¿ÄÅÆÇ'), (1, 2, 128, 'öÏ&()*/2:@hipx¢ª³´»¼Ö7CHIKPQSXY[muy£«Þo¥×vw~¨±¹ÐzÊ{Ó}§°¸ÀÁÂÃÄÅÛ¡Õ¤¬®µ¶½¾Ô©²Üº;öÊvwxy{ÐzÓ}§°¸ÀÁÂÃÄÅË~¡£¤¥Ñ¢»Ì¨©ª«¬Ù®³´µ¶¼½¾Í±²Î¹º;ģÐvwxy{~¡¢£¤¥¨©ª«¬®±²³´µ¶¹º»¼½¾;öÓ}~¡§¨©°±²¸¹ºÀÁÂÃÄÅ;÷Ò&()*/27:@CHKPXYË~¡£¤¥Ñ¢§°¸»ÀÁÌ¨©ª«¬Ù®³´µ¶¼½¾Í±²Î¹º;÷Ñ¡¢£¤§©ª«¬°²³´µ¸º»¼½ÀÁ;øÒ&()*/27:@CHKPXYØ0189ABIJQRSZ[cdklst|¦¯·¿ÆÇÌ¨©ª«¬Ù®³´µ¶»¼½¾Í±²Î¹º;øÙ¨©ª«¬®±²³´µ¶¹º»¼½¾;ùÒ&()*/27:@CHKPXYØ0189ABIJQRSZ[cdklqrst|¦¯·¿ÆÇÍ±²³´µ¶Î¹º»¼½¾;úÒ&()*/27:@CHKPXYØ0189ABIJQRSZ[cdklqrst|¦¯·¿ÆÇÎ¹º»¼½¾;īØ&()*/27:@CHKPXY»¼¾Í¹º½;ûÒ&()*/012789:@ABCHIJKPQSXYZ[cdklqrst|¦¯·¿ÆÇ;üÖ0179ABCHIJKPQRSXY[bdjlmqrtuy|}£¦§«¯°·¸¿ÀÁÂÃÄÅÆÇÜZcksºÞfgno{¥×vw~¨±¹Õz¤¬®µ¶½¾Û¡Ô©²;ĮÔfgnovw~¡¨±¹Õ{¥;üÜ9BJRZcksºÔfgnovw~¡¨©±²¹Õmuz{}¤¥§¬®°µ¶¸½¾ÀÁ;İÏ9Bfgnovw~¡¨©±²¹ºÕJRZcks;āÜ&(/01789@ABHIJPQRSXYZ[bcdjklmqrstuy|}£¦§«¯°´·¸º»¼¿ÀÁÂÃÄÅÆÇß)*2:CK;āß&()*/012789:@ABCHJKPSXY[bdjlt|¦¯·¿ÆÇ;ăÝfgnovwz{~¡¤¥¨©¬®±²³´µ¶¹º»¼½¾;ĄÛ&()*/012789:@ABCHIJKPQRSXY[bdjlqrty|¡¢£¦¯°·¸¿ÀÁÂÃÄÅÆÇÞZcfgknosz{¤¥;ĵ×Zcfgknosz{¤¥;ĄÚ&()*/012789:@ABCHIJKPQRSXY[bdjlqrty|£¦¯·¿ÄÅÆÇ'), (3, 0, 64, 'õÉ!#$;ĢÊ%;ģË&;ĤÌ(;ĥÍ);ĦÎ*Ï+,-./012;ĦÎ*;ħ'), (3, 1, 96, 'õÉ!#$%&();ĢÊ*Ë+,-.;ĢÊ*Ì+;ĤÍ,Î-./012;ĤÍ,Ï-;ĦÐ.Ñ/0123456;ħÒ/012345678;ħ;ĥ;ĨÓ9:<=;ģÔ/0123456;Ĭ;ī'), (3, 2, 96, 'õÉ!Ê#$%&()*Ë+,-.Ì/0123456789:<=>?@ABCDEFGHIJKLMNOPQRSTUVWX;õÉ!Ê#$%&()*Í+Î,-./;ģÏ,Ð-È./;ĤÑ-;ĥÒ.Ó/01234;ĦÔ/0123456;ģÕ#$%&Ö()×*Ø+,-./012;ĤË+,-.;ģ;ħ;Ģ;ĨÙ+Ú,-./0123456789:<=>?@A;Ĩ;ĨÛ*+,-./0123456789:<=>?@ABCDEFGHIJKLMNOPQRST;ĨÜ(Ý)*Þ+,-./012;Ħ;Ĥ;İ;õÉ!Õ#$%&Ü(Ý)*;ĴÖ()×*Ù+;į;ĴÈ)*;ĭ'), (4, 0, 32, 'öË#$)-159>Ò(Ê*.26:?BCÕ,à0Ì4Ð8â='), (4, 1, 64, 'ĂÉ!#$%&*,-./Ï()1ã08Ê4567Ð9Ë=>?@æAÑBÚEFÌGHåIÒJàMUVYâNÍOP×QÓRÎWXÔZ'), (4, 2, 96, 'ĂÉ!#$%&()*+.01234567IUÏ,-89Ê=?@ABCDô>JéEQ^ÐFËKLMNOPÑRáVWXÙYZÌ[]Ò_æbnvÜcopqrsídefgÍhi×jÓkÎtuÔw'), (5, 0, 64, 'õÉEFÊIJËMNÌQRÍUVÎYZÏ^_'), (5, 1, 128, 'õÉjkÊrsËz{Ì¤¥Í¬®Îµ¶Ï½¾'), (5, 2, 128, 'õÉfgnÏhpx¢ª³»Þo×vw~¨±¹Û¡Ô©²Üº')]],
	]
	row_mode_strings = (('EEEEEEENWWWWWWWNEEEEEEENWWWWWWW', 'EEEEEEENNNWWWWWWSEEEEESWWWWWWNN', 'NNEEEEEESWWWWWSEEEEEENNNWWWWWWW', 'EEEENWWWWNEEEEESSEENWNENWWWWWWW', 'EEEEEEENNNWWWSEESWWWWWWNEEENWWW', 'NNEESWSEEEEEENWWWWNEEEENWWWWWWW', 'EEEENWNEESSEENWNENWWWWWWSESWWNN', 'EEEEENWNEESSENNNWWWWWWSEESWWWNN', 'EEEEENWWWWWNEEEEEESSENNNWWWWWWW', 'NESENESENESEENWNENWWSWNWSWNWSWN', 'NNEEEESWWWSEEEEEENWWNEENWWWWWWW', 'EEEEEEENNNWSSWWWWWWNEEEEENWWWWW', 'EENWWNEEESSEEEENWWWNEEENWWWWWWW', 'EEEEEEENNNWWWWWSEEEESWWWWWWNENW', 'NESEEEEEENWWWWWNEEEEENWWWWWWSWN', 'EEEEEEENNNWWWWSEEESWWWWWWNEENWW', 'NNEEEEESWWWWSEEEEEENWNENWWWWWWW', 'NNESSEEEEEENWWWWWNEEEEENWWWWWWW', 'EEEEEEENNNWWSESWWWWWWNEEEENWWWW', 'NNEEESWWSEEEEEENWWWNEEENWWWWWWW', 'ENWNEESSEEEEENWWWWNEEEENWWWWWWW', 'NESENESEEEENWWWNEEENWWWWSWNWSWN', 'EEEEEEENNNWSSWNNWSSWNNWSSWWNENW', 'EEENWWWNEEEESSEEENWWNEENWWWWWWW', 'EEENWNEESSEEENWWNEENWWWWWWSSWNN', 'EEEEENESENNNWSWNWWWWSEEESWWWWNN', 'NNESSEEEEEENNNWSSWNNWWSESWWNNWW', 'EENESEEEENNNWSSWWNENWWSWNWSSWNN', 'EEENNEEESWWSEEENNNWWWWWWSESWWNN', 'NESEEEEEENNNWWWWSEEESWWWWNNWSWN'), ('NNNNESSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNESSSSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWW', 'NNNNNNEESWSESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWWWW', 'NNNNNNEEESWWSEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWNEEENWWWWWWW', 'NNNNNNEEEESWWWSEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWNEENWWWWWWW', 'NNNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWNENWWWWWWW', 'NNNNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWWWW', 'EEEEEEENNNNNNNWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNN', 'EEEEEEENNNNNNNWWWSEESSSSSWWWWWWNNNNNESSSSEEEENNNWSSWWNENWNENWWW', 'NNNNEEEEENWWWWWNEEEEEESSSWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWWWW', 'EEEEEEENNNNNNNWWWWSSWSSSENNESSENNNWNEESSSSSWWWWWWNENWNENWNEENWW', 'NNNNNNEEESEESESWSESWWNNNWSSSWNNNNWSSSSSEEEEEENNNNNWNENWWSWNWWWW', 'NNNNEEEEEESWWSSWNNWWSESWSEEEEEENWWNEENNNNNWWWWWWSEEEEESWWWWWWNN', 'EEEEEEENNNNNNNWWWWWWSEEEEESSSSSWWWWWWNNNESSEEEENNNWWSESWWNNWWNN', 'EEEEEEENNNNNNNWWWWWWSSSSSENNNNESSSSENNNNEESWSESWSESWWWWWWNNNNNN', 'NNNNNNEESWSEEESWWWSEEESWWWSEEEEEENWWNEENNNNNWWWSEESSSWNNWWNNWWW', 'NNNNNNEEEEEESSSSSWNNNNWSSSSWNNNNWWSESWSESWSEEEEEENNNNNNNWWWWWWW', 'NNNNNNESENESSWWSSSSEEEEEENNNNNNNWSSSSSSWWWWNNESEENWNENWNENWWWWW', 'NNNNEEEEENESSSSWNNWSSWNNWWSESWSEEEEEENNNNNNNWSWNWWWWSEEESWWWWNN', 'EEEEEEENNNNNNNWWWSSSSSENNNNESSSSSWWWNNNNNNWSSSSSSWWNENWNENWNENW', 'NNNNNNEEEESSSSENNNNESSSSSWWWNNNNWWSESWSESWSEEEEEENNNNNNNWWWWWWW', 'NNNNNEENESENESSWWWWSEEEESWWWWSSENESENESEENWNENWNENWNENWWWWWWSWN', 'NNNNNNEEEEEESWWWWWSSSSSENNNNEEEESWWWSSSEEEENWWWNEEENNNNNWWWWWWW', 'NNNNEEEENNEESWSESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWSSWNNWSSWNN', 'NNNNEEENWWWNEEEESSENNESSSWWWWWSSSENNESSENNESSEENWNENNNNNWWWWWWW', 'EEEEEEENNNNNWSSSSWWWWWWNNNNNESSSSENNNNESSSSEENWNENWNEEENWWWWWWW', 'NNNNNNESSSSEEEEESWWWWWSEEEEEENNNNNNNWWWWSEEESSSWNNWWSESWWNNNNWW', 'NNNNNNESSEEEENWWWNEEEESSSWWWWWSEEEEESWWWWWSEEEEEENNNNNNNWWWWWWW', 'NNNNNEESWSSSSEEEEEENNNNNNNWSSWSESWSESWWNWSWNNEENWNENENWWSWNWSWN', 'NNNNEEENESSEESWWWNWWSESWSEENESENESENNNNWWNEENNWSWNWSWNWWSESWWNN', 'NNNNEEEENWWWWNEEEEESSSWWWWSSSEEEEEENWWWWWNEEEEENWNENWNENWWWWWWW', 'NNNNNEESWSESWSSENESEEEENWWWNWNNNEESWSESEENWNENWNENWWSWNWSWNWSWN', 'EEEEEEENNNNNNNWWWWSEEESSSSSWWWWWWNNNNNESSSSENNESSEENWNENWWWNNWW', 'EEEEEEENNNNNNNWSSSSSSWWWWWWNNNNNESSSSENNNNESSSSEENWNENWNENWWWWW', 'NNNNNNEEEEESWWSSSSWNNNNWSSSSSEEENNNNESSSSEENWNENWNENWNENWWWWWWW', 'EEEEEEENNNNNNNWWWWWWSEESSSSENNNNEESWSESWSESWWWWWWNEENWWNEENWWNN', 'NNNNNEEEENEESWSESWWNWWWSEESEEESWWWWNWSSEEEEEENNNNNNNWWWWSWNWSWN', 'NNNNEEEEENESSSWNWWWWSEEESWWWSEEEENESENNNNNNNWSWNWSSWWWWNEEENWWW'), ('NNNNNNNNESSSSSSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEESWSESWSESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEESWWSEESWWSEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWNEEENWWWNEEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEEESWWWSEEESWWWSEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWNEENWWNEENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWNENWNENWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNWWWWWWWNEEEEEEENWWWWWWW', 'NNNNNNNNNNESSSSSSSSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWW', 'NNNNNNNNNNEESWSESWSESWSESWSESWSEEEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWNEEEENWWWWWWW', 'NNNNNNNNNNEEESWWSEESWWSEESWWSEESWWSEESWWSEEEEEENWWWNEEENWWWNEEENWWWNEEENWWWNEEENWWWNEEENWWWWWWW', 'NNNNNNNNNNEEEESWWWSEEESWWWSEEESWWWSEEESWWWSEEESWWWSEEEEEENWWNEENWWNEENWWNEENWWNEENWWNEENWWWWWWW', 'NNNNNNNNNNEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEEEENWNENWNENWNENWNENWNENWWWWWWW', 'NNNNNNNNNNEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWWWW', 'EEEEEEENNNNNNNNNNNWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNNNN', 'EEEEEEENNNNNNNNNNNWWWWWWSEEEEESWSESWSESWSESSSWNNWSSWNNWSSWWNENWNEEEENWWWWNNNESSEEENWWNEENWWWWNN', 'NNNNNNNNEEEEENWWWWWNEEEEEESSSWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWWWW', 'EEEEEEENNNNNNNNNNNWSSSSSSSWWSEESSWNWSWWWWNNNNNNNNNESSSSSSSSEENWNENWNNNNNESSSSESENNWNENWNENWWWWW', 'NNNNNNNNNNEEESSSSESEESWWSEESWWSWNNNNWNNNNWSSSSSESWSESWSEEEENESENNNNNNNNNNNWSSSSSWNWNENWNENWWWWW', 'EEEEEEENNNNNNNNNNNWWWWWWSSSSSSENNNNNESSSSSSWWSEEENNNNNNNEESWSESWSESWSESWSESWWNWSWNWSWNNNNNNNNNN', 'NNNNNNNNNNESSSSSSSSSSEEEEEENWWWNEEENNNNNWSSSSWNNNNNEENNNWWWWSEEESWWWSESSSSSWSSWNNNENWNENWNNNNWW', 'NNNNNNNNEEEEEESSSSSSWNNNNNWSSSSSSWNNNNNNWWSESWSESWSESWSEEEENESENNNNNNNNNNNWSSWNNWWWWSEEESWWWWNN', 'NNNNNNNNNNEEEEEESWWWWWSESWSESWSSSSSENNNNESSSSENNNNESSSSEENWNENWNENWWWWNEEEENWWWWNEEEENNNWWWWWWW', 'NNNNNNNNNNEEEEESSESSSSSWNNNNWNNWWWSSSSSSSSSENNNNNNNNESSESWSESWSSSEEEENWWWNEEENNNNNNNWNENWWWWWWW', 'NNNNNNNNEESWSESWSESWSESWSEEEEEENNNNNNNNNNNWWWWWWSEEEEESWWSEESWWSEESWWSEESWWSEESWWWNNNNNNNNWWWNN', 'EEEEEEENNNNNNNNNNNWWWWWWSEESSSSSSSSENNNNNNNNEESWSESWSESWSESWSESWWWWWWNNNNNNNESSSSSSENNNNNNNWWNN', 'NNNNNNNNNNEEEESSSSSSSSENNNNNNNNESSSSSSSSSWWWNNNNNNNNWWSESWSESWSESWSESWSEEEEEENNNNNNNNNNNWWWWWWW', 'NNNNNNNNNNEESWSESWSESWSEENNNNNNESSSSSSENNNNNNESSSSSSSWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWWWW', 'NNNNNNNNNNEEESEESSSSSWNNNNWSSSSWNNNNNWSSSSSSEEEESWWWWSSENESENESEENWNENWNENWNENWNENWNENWWSWNWWWW', 'NNNNNNNNNNEEEESSWNWWSESWSSSSSSSEEEEEENWWWWWNEEEEENNNNNNNNNWSSSSSSSSWWWWNEEENWWWNENESENNNNNWWWWW', 'NNNNNNNNNNESSEENWNEESSENNESSSWWWWWSEEEEESWWWWWSSSSSEEEEEENWWWWWNNNESSEEEENWWWNEEENNNNNNNWWWWWWW', 'NNNNNNNNEEEEENESSSSSSSSWNNNNNNWSSSSSSWNNNNNNWWSESWSESWSESWSEEEEEENNNNNNNNNNNWSWNWSSWNNWSSWWNENW', 'EEEEEEENNNNNNNNNNNWWWWWSEEEESSSSSSSSSWWWWWWNEEEEENWWWWWNNNNNESSSSENNNNESSSSEENWNENWNENWWWWWNENW', 'NNNNNNNNNNEEEEEESSSSSSSSSWNNNNNNNNWSSSSSSSSWNNNNNNNNWWSESWSESWSESWSESWSEEEEEENNNNNNNNNNNWWWWWWW', 'NNNNNNNNEENEENEESWSESWWNWSWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEEENNNNNNNNNNNWWWWSWNWSSWNN', 'EEEEEEENNNNNNNNNNNWWWWWWSSSSSSSSSENNNNNNNNEEEESWWWSSSSSSSENNNNNNEESWSESWSESWSESWWWWWWNNNNNNNNNN', 'NNNNNNNNESSSSSSSSEEEEEENNNNNNNNNWWNEENWWWSSWSEEESSSSSSSWWWWNEEENWWWNEEENNNWSSWWNENWNNWWNEEENWWW', 'NNNNNNNNEEEESWWWSSSSSSSEEEEEENNNNNNNNNNNWWWWWWSEEEEESSSSSSSSSWNNNNWSSSSWWNENWNENWNEEENNNWWWWWNN', 'NNNNNNNNEENESEESSSSSSWNNNNNWSSSSSWNNNNNWSSSSSSSENESENESEENWNENWNENWNENWNENWWWNEEENWWWWSWNWSSWNN', 'NNNNNNNNEENNESSSWWSSSSSSSEEEEEENWWWWWNEEEEENNNNNNNNNWSSSSSSSSWNNWSSWWNENWNEEENWNENWNENWWWWSSWNN', 'NNNNNNNNEEEEENESSSWNWWWWSEEESWWWSEEESWWWSSSEEEEEENWWWWWNEEEEENNWSWNNEENNNNNNWSWNWWWWSEEESWWWWNN', 'NNNNNNNNNNEEEEESSESSSSSWWSEESWWWNNWNEEENWWWNEEENWWWNEENWWWSSSSSSSESWSEEEEEENNNNNNNNNWNENWWWWWWW', 'EEEEEEENNNNNNNNNNNWSSSWWSEESWWWNNNEENNWSWNWWSESSSSSEEEESSSSWNNNWWWSEESSWNWSWWNENWNENWNENWNENWNN', 'EEEEEEENNNNNNNNNNNWWWWWSEESSSSSSENNNNNNESSSSSSSSSWWWWWWNEEEEENWWWWWNNNNNESSSSEENWNENWNENWWWNENW', 'NNNNNNNNEENEENEESWSWWSWWSESWSSSENNENNENESESWWSEESWWWSEEESWWWWWSEEEEEENNNNNNNWNENNNWWWWSWNWSSWNN', 'NNNNNNNNNNESSSSSSSSEEEENWWWNNNNNNNESSSSSSENNNNNNESSSSSSESSSWWWWWSEEEEEENNNNNWNENWNENWNENWWWWWWW'))
	corner_mode_strings = (('NENWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWWSEEEEEESWWWWWWW', 'NEENWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWSEEEEESWWWWWWW', 'NEEENWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWSEEEESWWWWWWW', 'NEEEENWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWSEEESWWWWWWW', 'NEEEEENWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWSEESWWWWWWW', 'NEEEEEENWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWSESWWWWWWW', 'NEEEEEEENWWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESSSWWWWWWW', 'NEEEEEENWWWWWWWSSWWWWWWNNNEEEESWWWSEEEENNEEEEEEEEEESWSESWWWWWWW'), ('NNNNNENWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWWWWSEEEEEESWWWWWWW', 'NNNNNEENWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWWWSEEEEESWWWWWWW', 'NNNNNEEENWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWWSEEEESWWWWWWW', 'NNNNNEEEENWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWWSEEESWWWWWWW', 'NNNNNEEEEENWWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWWSEESWWWWWWW', 'NNNNNEEEEEENWWWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESWSESWWWWWWW', 'NNNNNEEEEEEENWWWWWWWWWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWNNNNNNNEEEEEEEEEEEEEEESSSWWWWWWW', 'NNNNNEEEEEENWWWWWWWSSSSSSWWWWWWNNNNNNNESSSSSSEEEENNNNNWSSSSWWNENWNENWNEEEEEEEEEEEEESWSESWWWWWWW', 'NNNNNEEEENWWWWWSSSSSSWWWWWWNNNNNNNEEEESWWWSEEESWWWSSSENNESSEENWNENNNNEEEEEEEEEESWWWSEEESWWWWWWW', 'NNNNNEEEEEEENWWWWWWWWSSSSSSWNWSWWWWNNNNNNNEEEESWWWSEEESWWWSESWSEENNESENNNNNEEEEEEEEEESSSWWWWWWW', 'NNNNNEENWWWSSSSSSWWNENWWSSWWWNEENWWNEEEEENWWWWWNNNESSENNESSEENWNEEEEEESSENNESSENNEESWSESWWWWWWW', 'NNNNNEENWWWSSSSSSWWWWWWNNNNNNNESSSSSSEEEENNNNNWSSSSWWNENWNENWNEEEEEEEEEEEEESSSWWWWNEEENWWWWSSWW', 'NNNNNEEEEEEENWWWWWWWWSSSSWWWWWSEEEEESWWWWWWNNNEEEEENWWWWWNNNESSENNESSEENWNEEEEEEEEEEESSSWWWWWWW'), ('NESSSSENNNNNWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWSEEEEESWWWWWWW', 'NESSSSEENWNENWNENWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWSEEEESWWWWSEEEESWWWWSEEEESWWWWWWW', 'NESSSSEEENWWNEENWWNEENWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWSEEESWWWSEEESWWWSEEESWWWWWWW', 'NESSSSEEEENWWWNEEENWWWNEEENWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWSEESWWSEESWWSEESWWWWWWW', 'NESSSSEEEEENWWWWNEEEENWWWWNEEEENWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWSESWSESWSESWWWWWWW', 'NESSSSEEEEEENWWWWWNEEEEENWWWWWNEEEEENWWWWWWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'ESEEEEEENWWWWWNWWWSWNWSWNWSWWNENWNEESENESENESENESENEEEEEESWWWWWSEEEEESSSWWWWWWWSEEEEEEESWWWWWWW', 'NESSSSENNNNESSSSEEEENWWWNEEENWWWNEEENWWWWWWWWSSWWWWWWNEEEEENWWWWWNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'NESSSSEENWNEESEEENWWNEENWWWSWWNENWWWWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEEESENESENESSSSSSSWNWSWNWSWWW', 'NESSSSEEEEEENWWWWWNNNNWWWSSWWWWWWNNNEEEESWWWSEEEENNEEEEESSSSEEEENWWWNNNEEEESWWWSEEESSSSSWWWWWWW', 'NESSSSENNNNNWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESSSSSSSWWWWNEEENWWWNEEENNNWWWWSEEESWWWSSSSWW', 'ESEEEEESWWWWWSEEEEEENNNWWWWWNEEEEENWWWWWWSWNWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'ESEEEEEENWWWWWNEEEEENWWWWWWSWNWSSWNNWSSWWWWNEEENWWWNEEEEEEEEEEEEEEESSSSSSSWWWWWWNEEEEENWWWWWWSS', 'ESEEEENWWWNWWWSWWNENWWSSWNNWSSWNNNEEEEEESENESENEEEEEESSSSSSSWWWWWWNEEEEENNNNNWWWWSEEESSSWWWWWSS', 'ESEESSEEEENWWWNEEENWWWWWNEEEEENWWWWWWSWNWSSWWWWWWNNNESSENNESSEENWNEEEEEEEEEEESSSSSSSWWWWWWNNWSS', 'NESSSSEEEEENWWWWNNNNWWWWWWWWSEEEEESWWWWWWNNNEEEEEEEEEEEEEEESWWWWWSSSEEEENWWWNEEEESSSWSESWWWWWWW', 'NESSSSEEENESEENWNENWNENWWSSSWNNNWSSSSWNNNNWWWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEEEEEEESSSSSSSWWWWWWW', 'ESEESSEEEENWWWNNWWNWWWSWNWSWNWSWWNENWNEESENESENESENESENEEEEEESWWWWWSEEEEESWWWSEEESSSWWWWWWNNWSS', 'ESEESSENNNWWNWWWSWNNWSSWNNWSSWWNENWNEEEEEESENESENEEEEEESSSSSSSWWNENWNENNNWWWWSEEESWSSSSWWWNNWSS', 'ESEEEEESENNWWWWWNNWSWNWSSWNNWSSWNNWSSWWNENWNEEEEEEEEEESSEEEENWWWNEEEESSSSSSSWNWSWNNWSSWWNENWWSS', 'ESEEEENWWWNWWWSWWNENWWSSWNNWSSWNNNEEEEEESENESENESSEEESSSWWWWWSEEEEEENNNNNWWWNEEEESSSSSSSWWWWWWW', 'ESEESWWSEEENNNWWNEENWWWSWNWSSWWWWWWNEEEEENWWWWWNEEEEEEEEEEEESSSSSSENNNNNNEESWSESWSESWSESWWWWWWW', 'ESEEEEESWWWWWSEEEEEENNNWWWWWNWWWSWWWWWWNNNEEEESWWWSEEEENNESENESENESSENNESSENNEESWSESSSSSWWWWWWW'))
	for span_tier in range(3):
		tier_row_strings = row_mode_strings[span_tier]
		for mode_index in range(len(tier_row_strings)):
			worker_tasks.append([0, span_tier, mode_index, tier_row_strings[mode_index]])
	for corner_tier in range(3):
		tier_corner_strings = corner_mode_strings[corner_tier]
		for mode_index in range(len(tier_corner_strings)):
			worker_tasks.append([1, corner_tier, mode_index, tier_corner_strings[mode_index]])
	worker_count = 14
	worker_queues = []
	for queue_init_index in range(worker_count):
		worker_queues.append([])
	for task_index in range(len(worker_tasks)):
		worker_queues[task_index % worker_count].append(worker_tasks[task_index])
	worker_handles = []
	overflow_queues = []
	for worker_index in range(1, worker_count):
		worker_handle = spawn_drone(m6_blk_worker, worker_queues[worker_index])
		if worker_handle != None:
			worker_handles.append(worker_handle)
		else:
			overflow_queues.append(worker_queues[worker_index])
	worker_outputs = [m6_blk_worker(worker_queues[0])]
	for overflow_queue in overflow_queues:
		worker_handle = spawn_drone(m6_blk_worker, overflow_queue)
		if worker_handle != None:
			worker_handles.append(worker_handle)
		else:
			worker_outputs.append(m6_blk_worker(overflow_queue))
	for pending_handle in worker_handles:
		worker_outputs.append(wait_for(pending_handle))
	zero_slots_64 = [0]
	for double_step in range(6):
		zero_slots_64 += zero_slots_64
	left_north_modes, left_east_modes, right_south_modes, right_west_modes, row_step_maps = [], [], [], [], []
	for span_tier in range(3):
		row_mode_count = len(row_mode_strings[span_tier])
		for target_list in (left_north_modes, left_east_modes, right_south_modes, right_west_modes, row_step_maps):
			target_list.append(zero_slots_64[:row_mode_count])
	corner_modes = []
	corner_step_maps = []
	for corner_tier in range(3):
		corner_mode_count = len(corner_mode_strings[corner_tier])
		corner_modes.append(zero_slots_64[:corner_mode_count])
		corner_modes.append(zero_slots_64[:corner_mode_count])
		corner_step_maps.append(zero_slots_64[:corner_mode_count])
	SNAKE_BLOCK_SINGLE_DIRS = [0, 0, 0]
	SNAKE_BLOCK_COMBO_DIRS = [0, 0, 0]
	SNAKE_BLOCK_SINGLE_POS = [0, 0, 0]
	SNAKE_BLOCK_COMBO_POS = [0, 0, 0]
	SNAKE_BEST_BLOCK_MODES = [0, 0, 0]
	SNAKE_BEST_COMBO_MODES = [0, 0, 0]
	for worker_batch in worker_outputs:
		for result_entry in worker_batch:
			if result_entry[0] == 0:
				entry_span_tier = result_entry[1]
				entry_mode_index = result_entry[2]
				left_north_modes[entry_span_tier][entry_mode_index] = result_entry[3]
				left_east_modes[entry_span_tier][entry_mode_index] = result_entry[4]
				right_south_modes[entry_span_tier][entry_mode_index] = result_entry[5]
				right_west_modes[entry_span_tier][entry_mode_index] = result_entry[6]
				row_step_maps[entry_span_tier][entry_mode_index] = result_entry[7]
			elif result_entry[0] == 1:
				corner_tier = result_entry[1]
				entry_mode_index = result_entry[2]
				corner_modes[2 * corner_tier][entry_mode_index] = result_entry[3]
				corner_modes[2 * corner_tier + 1][entry_mode_index] = result_entry[4]
				corner_step_maps[corner_tier][entry_mode_index] = result_entry[5]
			else:
				decoded_table_slots = (SNAKE_BLOCK_SINGLE_POS, SNAKE_BLOCK_COMBO_POS, SNAKE_BLOCK_SINGLE_DIRS, SNAKE_BLOCK_COMBO_DIRS)
				for table_kind, table_tier, decoded_table in result_entry[1]:
					if table_kind < 4:
						decoded_table_slots[table_kind][table_tier] = decoded_table
					elif table_kind == 4:
						SNAKE_BEST_BLOCK_MODES[table_tier] = decoded_table[0]
					else:
						SNAKE_BEST_COMBO_MODES[table_tier] = decoded_table[0]
	segment_row_modes = []
	for segment_index in range(8):
		segment_tiers = []
		for tier_index in range(3):
			if segment_index < 4:
				if segment_index + tier_index == 3:
					segment_tiers.append(left_east_modes[tier_index])
				else:
					segment_tiers.append(left_north_modes[tier_index])
			else:
				if segment_index + tier_index == 7:
					segment_tiers.append(right_west_modes[tier_index])
				else:
					segment_tiers.append(right_south_modes[tier_index])
		segment_row_modes.append(segment_tiers)
	tile_to_segment = []
	for loop_tile in range(256):
		if SNAKE_TILE_X_LIST[loop_tile] < 8:
			tile_to_segment.append(SNAKE_TILE_Y_LIST[loop_tile] // 4)
		else:
			tile_to_segment.append(7 - SNAKE_TILE_Y_LIST[loop_tile] // 4)
	single_block_steps = row_step_maps[0]
	diversion_mode_pairs = []
	for diversion_mode_row in SNAKE_BLOCK_SINGLE_POS[0]:
		paired_row = []
		for local_tile_index in range(len(diversion_mode_row)):
			diversion_mode = diversion_mode_row[local_tile_index]
			paired_row.append((diversion_mode, single_block_steps[diversion_mode][local_tile_index]))
		diversion_mode_pairs.append(paired_row)
	diversion_lookup = []
	for diversion_id_row in SNAKE_BLOCK_SINGLE_DIRS[0]:
		resolved_row = []
		for diversion_table_id in diversion_id_row:
			if diversion_table_id >= 0:
				resolved_row.append(diversion_mode_pairs[diversion_table_id])
			else:
				resolved_row.append(None)
		diversion_lookup.append(resolved_row)
	SNAKE_BLOCK_SINGLE_DIRS[0] = diversion_lookup
	tail_segment_lists = []
	span_segment_lists = []
	reset_segment_table = []
	for start_segment in range(8):
		full_span_rows = []
		tail_span_rows = []
		for span_length in range(8):
			covered_segments = []
			for segment_offset in range(span_length):
				covered_segments.append((start_segment + segment_offset) % 8)
			full_span_rows.append(covered_segments)
			tail_span_rows.append(covered_segments[1:])
		tail_span_rows += (None, None, None)
		start_reset_lists = [None]
		for block_span_size in (1, 2, 3):
			span_reset_lists = []
			for span_length in range(8):
				span_reset_lists.append(full_span_rows[span_length][block_span_size:])
			start_reset_lists.append(span_reset_lists)
		span_segment_lists.append(full_span_rows)
		tail_segment_lists.append(tail_span_rows)
		reset_segment_table.append(start_reset_lists)
	next_block_transitions = [None]
	for block_span_size in (1, 2, 3):
		span_transitions = []
		for start_segment in range(8):
			span_transitions.append(((start_segment + block_span_size) % 8, span_segment_lists[start_segment][block_span_size]))
		next_block_transitions.append(span_transitions)
	for row_span_tier in (0, 1, 2):
		row_diversion_table = SNAKE_BLOCK_SINGLE_DIRS[row_span_tier]
		row_next_blocks = next_block_transitions[row_span_tier + 1]
		for mode_route_list in (left_north_modes[row_span_tier], left_east_modes[row_span_tier], right_south_modes[row_span_tier], right_west_modes[row_span_tier]):
			for route_mode_index in range(len(mode_route_list)):
				mode_route_list[route_mode_index] = mode_route_list[route_mode_index] + (row_diversion_table[route_mode_index], row_next_blocks)
	for corner_type in (0, 1, 2):
		corner_diversion_table = SNAKE_BLOCK_COMBO_DIRS[corner_type]
		corner_next_blocks = next_block_transitions[2]
		if corner_type > 0:
			corner_next_blocks = next_block_transitions[3]
		for mode_route_list in (corner_modes[2 * corner_type], corner_modes[2 * corner_type + 1]):
			for route_mode_index in range(len(mode_route_list)):
				mode_route_list[route_mode_index] = mode_route_list[route_mode_index] + (corner_diversion_table[route_mode_index], corner_next_blocks)
	single_block_modes = []
	span2_block_modes = []
	span3_block_modes = []
	default_block_modes = []
	for segment_entry in segment_row_modes:
		single_block_modes.append(segment_entry[0])
		span2_block_modes.append(segment_entry[1])
		span3_block_modes.append(segment_entry[2])
		default_block_modes.append(segment_entry[0][0])
	best_span1_modes = SNAKE_BEST_BLOCK_MODES[0]
	best_span2_modes = SNAKE_BEST_BLOCK_MODES[1]
	best_span3_modes = SNAKE_BEST_BLOCK_MODES[2]
	single_block_steps = row_step_maps[0]
	span2_step_maps = row_step_maps[1]
	span3_step_maps = row_step_maps[2]
	cell_mode_table = []
	for tile_x in range(16):
		col_entries = []
		append_col_entry = col_entries.append
		is_left_half = tile_x < 8
		if is_left_half:
			local_x = 7 - tile_x
		else:
			local_x = tile_x - 8
		local_x_span1 = local_x * 4
		span2_x_base = local_x * 8
		local_x_span2 = span2_x_base + 4
		span3_x_base = local_x * 12
		local_x_span3 = span3_x_base + 8
		corner_x_span2 = tile_x * 4
		corner_x_span3 = tile_x * 8
		mirror_x_span2 = (15 - tile_x) * 4 + 3
		mirror_x_span3 = (15 - tile_x) * 8 + 7
		for tile_y in range(16):
			y_band = tile_y // 4
			if is_left_half:
				apple_segment = y_band
				local_y = tile_y - 4 * y_band
			else:
				apple_segment = 7 - y_band
				local_y = 4 * y_band + 3 - tile_y
			span1_local_tile = local_x_span1 + local_y
			best_span1_mode = best_span1_modes[span1_local_tile]
			if tile_y >= 8:
				corner_tile_span2 = corner_x_span2 + tile_y - 12
				corner_tile_span3 = corner_x_span3 + tile_y - 8
			else:
				corner_tile_span2 = mirror_x_span2 - tile_y
				corner_tile_span3 = mirror_x_span3 - tile_y
			span2_local_tile = local_x_span2 + local_y
			span3_local_tile = local_x_span3 + local_y
			pair_code_row = SNAKE_BLOCK_PAIR_LOOKUP[apple_segment]
			per_start_segment = []
			append_segment_plan = per_start_segment.append
			for start_segment in range(8):
				pair_code = pair_code_row[start_segment]
				if pair_code < 0:
					append_segment_plan(None)
				elif pair_code == 0:
					selected_route = single_block_modes[start_segment][best_span1_mode]
					apple_step_index = single_block_steps[best_span1_mode][span1_local_tile]
					append_segment_plan((0, selected_route, apple_step_index, selected_route[2][apple_step_index], SNAKE_EMPTY_DIR_LIST))
				elif pair_code == 1:
					best_span2_mode = best_span2_modes[span2_local_tile]
					selected_route = segment_row_modes[start_segment][1][best_span2_mode]
					apple_step_index = span2_step_maps[best_span2_mode][span2_local_tile]
					append_segment_plan((1, selected_route, apple_step_index, selected_route[0][:apple_step_index], tail_segment_lists[start_segment][2]))
				elif pair_code == 2:
					best_span3_mode = best_span3_modes[span3_local_tile]
					selected_route = segment_row_modes[start_segment][2][best_span3_mode]
					apple_step_index = span3_step_maps[best_span3_mode][span3_local_tile]
					append_segment_plan((2, selected_route, apple_step_index, selected_route[0][:apple_step_index], tail_segment_lists[start_segment][3]))
				else:
					corner_slot = pair_code - 9
					corner_type = (corner_slot - 1) // 2
					corner_local_tile = corner_tile_span2
					if corner_slot > 2:
						corner_local_tile = corner_tile_span3
					best_corner_mode = SNAKE_BEST_COMBO_MODES[corner_type][corner_local_tile]
					if best_corner_mode >= 0:
						corner_block_span = 2
						if corner_slot > 2:
							corner_block_span = 3
						selected_route = corner_modes[corner_slot - 1][best_corner_mode]
						apple_step_index = corner_step_maps[corner_type][best_corner_mode][corner_local_tile]
						append_segment_plan((pair_code, selected_route, apple_step_index, selected_route[0][:apple_step_index], tail_segment_lists[start_segment][corner_block_span]))
					else:
						append_segment_plan((-1, None, 0, SNAKE_EMPTY_DIR_LIST, SNAKE_EMPTY_DIR_LIST))
			apple_band_offset = 4 * apple_segment + local_y
			append_col_entry((apple_segment, span1_local_tile, corner_tile_span2, corner_tile_span3, span2_x_base + apple_band_offset, span3_x_base + apple_band_offset, per_start_segment))
		cell_mode_table.append(col_entries)
	tail_chunk_table = [(0, 0, 0)]
	chunk_ceil_table = [(0, 0)]
	chunk_floor_table = [(0, 0)]
	for step_number in range(1, 96):
		chunk_group = (step_number - 1) // 16
		chunk16_end = (chunk_group + 1) * 16
		chunk16_mid = chunk16_end - 8
		if step_number <= chunk16_mid:
			tail_chunk_table.append((chunk16_mid, 2 * chunk_group + 1, chunk_group))
		else:
			tail_chunk_table.append((chunk16_end, 0, chunk_group))
		ceil_chunk_index = (step_number + 7) // 8
		chunk_ceil_table.append((ceil_chunk_index * 8, ceil_chunk_index))
		floor_chunk_index = step_number // 8
		chunk_floor_table.append((floor_chunk_index * 8, floor_chunk_index))
	return [[span2_block_modes, span3_block_modes], row_step_maps, [None] + corner_modes, corner_step_maps, tile_to_segment, single_block_modes, default_block_modes, (tail_chunk_table, chunk_ceil_table, chunk_floor_table), tail_segment_lists, reset_segment_table, cell_mode_table, SNAKE_BEST_BLOCK_MODES, SNAKE_BLOCK_SINGLE_DIRS, SNAKE_BLOCK_SINGLE_POS, SNAKE_BLOCK_COMBO_DIRS, SNAKE_BLOCK_COMBO_POS, SNAKE_BEST_COMBO_MODES, SNAKE_BLOCK_WRAP_8_TABLE, SNAKE_BLOCK_PAIR_LOOKUP]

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

def dino_mk_tbl(is_right_half, is_diagonal):
	padded_index_grid = [None, None, None, None]
	padded_index_grid += padded_index_grid
	padded_index_grid += padded_index_grid
	padded_index_grid.append((256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256, 256))
	start_col = 0
	end_col = 9
	if is_right_half:
		start_col = 7
		end_col = 16
	for col_x in range(start_col, end_col):
		padded_index_grid[col_x] = SNAKE_LOOP_INDEX_GRID[col_x] + (256,)
	neighbor_table = []
	append_neighbors = neighbor_table.append
	even_row_xs = (7, 6, 5, 4, 3, 2, 1, 0)
	odd_row_xs = (0, 1, 2, 3, 4, 5, 6, 7)
	row_order = range(16)
	if is_right_half:
		even_row_xs = (15, 14, 13, 12, 11, 10, 9, 8)
		odd_row_xs = (8, 9, 10, 11, 12, 13, 14, 15)
		row_order = range(15, -1, -1)
	for row_y in row_order:
		row_xs = even_row_xs
		if row_y % 2:
			row_xs = odd_row_xs
		if is_diagonal:
			for tile_x in row_xs:
				append_neighbors((padded_index_grid[tile_x + 1][row_y + 1], padded_index_grid[tile_x + 1][row_y - 1], padded_index_grid[tile_x - 1][row_y - 1], padded_index_grid[tile_x - 1][row_y + 1]))
		else:
			for tile_x in row_xs:
				append_neighbors((padded_index_grid[tile_x][row_y + 1], padded_index_grid[tile_x + 1][row_y], padded_index_grid[tile_x][row_y - 1], padded_index_grid[tile_x - 1][row_y]))
	return neighbor_table

def dino_mk_pxy():
	left_half_xs = [7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7]
	right_half_xs = [8, 9, 10, 11, 12, 13, 14, 15, 15, 14, 13, 12, 11, 10, 9, 8]
	for double_step in range(3):
		left_half_xs += left_half_xs
		right_half_xs += right_half_xs
	left_half_xs += right_half_xs
	tile_y_list = []
	for row_y in range(16):
		tile_y_list += (row_y, row_y, row_y, row_y, row_y, row_y, row_y, row_y)
	for row_y in range(15, -1, -1):
		tile_y_list += (row_y, row_y, row_y, row_y, row_y, row_y, row_y, row_y)
	zero_tiles = [0, 0, 0, 0, 0, 0, 0, 0]
	init_body_steps = [-258, -258, -258, -258, -258, -258, -258, -258]
	init_bad_tiles = [-5, -5, -5, -5, -5, -5, -5, -5]
	for double_step in range(5):
		zero_tiles += zero_tiles
		init_body_steps += init_body_steps
		init_bad_tiles += init_bad_tiles
	init_body_steps.append(1000000000)
	zero_tiles.append(0)
	init_bad_tiles.append(-5)
	return (left_half_xs, tile_y_list, init_body_steps, SNAKE_EMPTY_DIR_LIST, zero_tiles, init_bad_tiles)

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
	SNAKE_LOOP_INDEX_GRID = ((7,8,23,24,39,40,55,56,71,72,87,88,103,104,119,120),(6,9,22,25,38,41,54,57,70,73,86,89,102,105,118,121),(5,10,21,26,37,42,53,58,69,74,85,90,101,106,117,122),(4,11,20,27,36,43,52,59,68,75,84,91,100,107,116,123),(3,12,19,28,35,44,51,60,67,76,83,92,99,108,115,124),(2,13,18,29,34,45,50,61,66,77,82,93,98,109,114,125),(1,14,17,30,33,46,49,62,65,78,81,94,97,110,113,126),(0,15,16,31,32,47,48,63,64,79,80,95,96,111,112,127),(255,240,239,224,223,208,207,192,191,176,175,160,159,144,143,128),(254,241,238,225,222,209,206,193,190,177,174,161,158,145,142,129),(253,242,237,226,221,210,205,194,189,178,173,162,157,146,141,130),(252,243,236,227,220,211,204,195,188,179,172,163,156,147,140,131),(251,244,235,228,219,212,203,196,187,180,171,164,155,148,139,132),(250,245,234,229,218,213,202,197,186,181,170,165,154,149,138,133),(249,246,233,230,217,214,201,198,185,182,169,166,153,150,137,134),(248,247,232,231,216,215,200,199,184,183,168,167,152,151,136,135))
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

def alive(head_tile, tail_free_step, needed_free_tiles):
	neighbor_lists = SNAKE_TILE_NEIGHBORS
	body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
	visited_tiles = {head_tile}
	mark_visited = visited_tiles.add
	search_frontier = []
	append_frontier = search_frontier.append
	for neighbor_tile in neighbor_lists[head_tile]:
		if body_step_table[neighbor_tile] < tail_free_step:
			mark_visited(neighbor_tile)
			append_frontier(neighbor_tile)
	return alive_f(visited_tiles, search_frontier, tail_free_step, needed_free_tiles, len(search_frontier))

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


def leg(head_tile, apple_tile, step_count, snake_length):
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


def fly(target_x, target_y):
	board_size = SNAKE_BOARD_SIZE
	fast_x_moves = FAST_MOVE_X_STEPS[board_size]
	fast_y_moves = FAST_MOVE_Y_STEPS[board_size]
	delta_x = target_x - get_pos_x()
	path_clear = True
	if delta_x:
		for fly_dir in fast_x_moves[delta_x]:
			if not move(fly_dir):
				path_clear = False
				break
	if path_clear:
		delta_y = target_y - get_pos_y()
		if delta_y:
			for fly_dir in fast_y_moves[delta_y]:
				if not move(fly_dir):
					path_clear = False
					break
		if path_clear:
			return True
	else:
		path_clear = True
		delta_y = target_y - get_pos_y()
		if delta_y:
			for fly_dir in fast_y_moves[delta_y]:
				if not move(fly_dir):
					path_clear = False
					break
		if path_clear:
			delta_x = target_x - get_pos_x()
			if delta_x:
				for fly_dir in fast_x_moves[delta_x]:
					if not move(fly_dir):
						path_clear = False
						break
				if path_clear:
					return True
	half_board = SNAKE_BOARD_SIZE // 2
	drone_x = get_pos_x()
	drone_y = get_pos_y()
	opposite_last_dir = None
	was_detour_step = False
	for attempt_index in range(20):
		if drone_x == target_x:
			if drone_y == target_y:
				return True
		delta_x = (target_x - drone_x) % SNAKE_BOARD_SIZE
		delta_y = (target_y - drone_y) % SNAKE_BOARD_SIZE
		if delta_x > half_board:
			delta_x -= SNAKE_BOARD_SIZE
			abs_delta_x = -delta_x
		else:
			abs_delta_x = delta_x
		if delta_y > half_board:
			delta_y -= SNAKE_BOARD_SIZE
			abs_delta_y = -delta_y
		else:
			abs_delta_y = delta_y
		horiz_step_choice = None
		if delta_x > 0:
			horiz_step_choice = (East, 1, 0, West)
		elif delta_x < 0:
			horiz_step_choice = (West, -1, 0, East)
		vert_step_choice = None
		if delta_y > 0:
			vert_step_choice = (North, 0, 1, South)
		elif delta_y < 0:
			vert_step_choice = (South, 0, -1, North)
		if abs_delta_x >= abs_delta_y:
			step_choices = (horiz_step_choice, vert_step_choice)
		else:
			step_choices = (vert_step_choice, horiz_step_choice)
		did_detour = False
		for step_choice in step_choices:
			if step_choice:
				step_dir, step_dx, step_dy, step_opposite_dir = step_choice
				if not was_detour_step or opposite_last_dir != step_dir:
					if move(step_dir):
						drone_x = (drone_x + step_dx) % SNAKE_BOARD_SIZE
						drone_y = (drone_y + step_dy) % SNAKE_BOARD_SIZE
						opposite_last_dir = step_opposite_dir
						was_detour_step = False
						did_detour = True
						break
		if did_detour:
			continue
		for detour_dir in ALL_DIRECTIONS:
			if detour_dir != opposite_last_dir:
				if move(detour_dir):
					if detour_dir == North:
						drone_y = (drone_y + 1) % SNAKE_BOARD_SIZE
						opposite_last_dir = South
					elif detour_dir == South:
						drone_y = (drone_y - 1) % SNAKE_BOARD_SIZE
						opposite_last_dir = North
					elif detour_dir == East:
						drone_x = (drone_x + 1) % SNAKE_BOARD_SIZE
						opposite_last_dir = West
					else:
						drone_x = (drone_x - 1) % SNAKE_BOARD_SIZE
						opposite_last_dir = East
					did_detour = True
					was_detour_step = True
					break
		if not did_detour:
			if opposite_last_dir:
				if move(opposite_last_dir):
					drone_x = get_pos_x()
					drone_y = get_pos_y()
					opposite_last_dir = None
					was_detour_step = False
				else:
					return False
			else:
				return False
	return drone_x == target_x and drone_y == target_y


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
	if incoming_path == 0:
		next_leg_tiles, next_leg_dirs, next_leg_result = leg(start_tile, apple_tile, step_count, snake_length)
		return (next_leg_tiles, next_leg_dirs, next_leg_result, None, None, SNAKE_BLOCKED_TILE_STAMP)
	plan_drone = None
	if incoming_path:
		initial_bones = num_items(ITEM_BONE)
		while get_entity_type() != ENTITY_APPLE:
			if num_items(ITEM_BONE) != initial_bones:
				return (None, None, None, None, None, None)
		measured_x, measured_y = measure()
		apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
		if apple_tile in incoming_path:
			first_apple_tile = apple_tile
			retry_deadline = get_time() + len(incoming_path) * 0.038
			while apple_tile == first_apple_tile and get_time() < retry_deadline:
				if num_items(ITEM_BONE) != initial_bones or get_entity_type() != ENTITY_APPLE:
					return (None, None, None, None, None, None)
				measured_x, measured_y = measure()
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
		arrival_leg_tiles, arrival_leg_dirs, arrival_leg_ok, unused_next_drone, unused_next_apple, SNAKE_BLOCKED_TILE_STAMP = wait_for(plan_drone)
		body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
		for path_tile in arrival_leg_tiles:
			step_count += 1
			body_step_table[path_tile] = step_count
	else:
		arrival_leg_tiles, arrival_leg_dirs, arrival_leg_ok = leg(start_tile, apple_tile, step_count, snake_length)
		step_count += len(arrival_leg_tiles)
	next_helper_drone = None
	if snake_length + 2 <= SNAKE_HELPER_MAX_LEN:
		next_helper_drone = spawn_drone(helper, apple_tile, -1, step_count, snake_length + 1, arrival_leg_tiles)
	initial_bones = num_items(ITEM_BONE)
	tile_entity = get_entity_type()
	while tile_entity != ENTITY_APPLE:
		if tile_entity == ENTITY_DINOSAUR:
			return (None, None, None, None, None, None)
		if num_items(ITEM_BONE) != initial_bones:
			return (None, None, None, None, None, None)
		tile_entity = get_entity_type()
	measured_x, measured_y = measure()
	next_apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
	if next_apple_tile in arrival_leg_tiles:
		first_next_tile = next_apple_tile
		retry_deadline = get_time() + len(arrival_leg_tiles) * 0.038
		while next_apple_tile == first_next_tile and get_time() < retry_deadline:
			if num_items(ITEM_BONE) != initial_bones or get_entity_type() != ENTITY_APPLE:
				return (None, None, None, None, None, SNAKE_BLOCKED_TILE_STAMP)
			measured_x, measured_y = measure()
			next_apple_tile = SNAKE_LOOP_INDEX_GRID[measured_x][measured_y]
		if next_apple_tile in arrival_leg_tiles:
			return (None, None, None, None, None, SNAKE_BLOCKED_TILE_STAMP)
	next_leg_tiles, next_leg_dirs, next_leg_result = leg(apple_tile, next_apple_tile, step_count, snake_length + 1)
	return (next_leg_tiles, next_leg_dirs, next_leg_result, next_helper_drone, next_apple_tile, SNAKE_BLOCKED_TILE_STAMP)




SNAKE_DETOUR_MAX_LEN = 85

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

def dino_dip_t(head_tile, apple_prev_lap_pos, min_safe_tail_pos, tail_history_index, history_len, loop_history, snake_length, lap_base_pos, min_detour_loop_pos, rejoin_row, leg1_dir, leg1_steps, leg2_dir, leg2_steps, turn_dir, turn_steps, return_dir, return_steps, rejoin_col_x, apple_y, alt_leg1_dir, alt_leg2_dir, alt_turn_dir, alt_return_dir, is_left_half):
	total_detour_steps = leg1_steps + leg2_steps + turn_steps + return_steps
	apple_clear_index = tail_history_index + total_detour_steps + 1
	if apple_clear_index >= history_len:
		return None
	if loop_history[apple_clear_index] > apple_prev_lap_pos:
		return None
	rejoin_col_tiles = SNAKE_LOOP_INDEX_GRID[rejoin_col_x]
	rejoin_loop_pos = lap_base_pos + rejoin_col_tiles[rejoin_row]
	if rejoin_loop_pos > min_detour_loop_pos - snake_length + 253:
		return None
	arrival_tail_index = apple_clear_index - 2
	if rejoin_loop_pos - 252 > loop_history[arrival_tail_index]:
		return None
	head_neighbors = SNAKE_NEIGHBORS_PADDED[head_tile]
	body_steps_need_sync = SNAKE_OCCUPIED_SYNC_INDEX < history_len
	if body_steps_need_sync:
		neck_tile = loop_history[history_len - 2] % 256
	else:
		neck_tile = -1
	if head_neighbors[leg1_dir] != neck_tile:
		if body_steps_need_sync:
			dino_sync_occ(tail_history_index, history_len, loop_history)
			body_steps_need_sync = False
		if dino_geo_chk4(head_tile, leg1_dir, leg1_steps, leg2_dir, leg2_steps, 0, 0, turn_dir, turn_steps, return_dir, return_steps, tail_history_index):
			return (((leg1_dir, leg1_steps), (leg2_dir, leg2_steps), (turn_dir, turn_steps), (return_dir, return_steps)), rejoin_loop_pos, min_detour_loop_pos)
	if turn_steps:
		return None
	if is_left_half:
		can_try_extra_row = apple_y <= 14
		extra_rejoin_row = apple_y + 1
	else:
		can_try_extra_row = apple_y >= 1
		extra_rejoin_row = apple_y - 1
	if can_try_extra_row:
		extra_apple_clear_index = apple_clear_index + 1
		if extra_apple_clear_index < history_len:
			if loop_history[extra_apple_clear_index] <= apple_prev_lap_pos:
				extra_min_loop_pos = min_detour_loop_pos - 8
				if extra_min_loop_pos > min_safe_tail_pos:
					extra_rejoin_loop_pos = lap_base_pos + rejoin_col_tiles[extra_rejoin_row]
					if extra_rejoin_loop_pos <= extra_min_loop_pos - snake_length + 253:
						if extra_rejoin_loop_pos - 252 <= loop_history[arrival_tail_index + 1]:
							alt_first_dir = alt_leg1_dir
							if not leg2_steps:
								alt_first_dir = alt_leg2_dir
							if head_neighbors[alt_first_dir] != neck_tile:
								if body_steps_need_sync:
									dino_sync_occ(tail_history_index, history_len, loop_history)
								if dino_geo_l(head_tile, alt_leg1_dir, leg2_steps, alt_leg2_dir, leg1_steps, alt_turn_dir, alt_return_dir, return_steps, tail_history_index):
									return (((alt_leg1_dir, leg2_steps), (alt_leg2_dir, leg1_steps), (alt_turn_dir, 1), (alt_return_dir, return_steps)), extra_rejoin_loop_pos, extra_min_loop_pos)
	return None

def dino_find_dip(head_tile, apple_tile, apple_x, apple_y, apple_prev_lap_pos, lap_base_pos, tail_loop_pos, tail_history_index, history_len, loop_history, snake_length):
	if head_tile < 128:
		if apple_tile >= 128:
			if head_tile >= 72:
				return None
			if apple_tile < 184:
				return None
			head_x, head_y = SNAKE_TILE_COORDS_PAIR[head_tile]
			leg1_steps = apple_x - head_x
			leg1_dir = 1
			leg2_dir = 0
			turn_dir = 0
			if apple_y > head_y:
				rejoin_row = apple_y
				leg2_steps = apple_y - head_y
				turn_steps = 0
			elif apple_y == head_y:
				rejoin_row = apple_y + 1
				leg2_steps = 0
				turn_steps = 1
			else:
				rejoin_row = head_y + 1
				leg2_steps = leg1_steps
				leg1_steps = head_y - apple_y
				turn_steps = rejoin_row - apple_y
				leg1_dir = 2
				leg2_dir = 1
			min_detour_loop_pos = lap_base_pos - 8 - 8 * rejoin_row
			min_safe_tail_pos = tail_loop_pos + 1
			if min_detour_loop_pos <= min_safe_tail_pos:
				return None
			return dino_dip_t(head_tile, apple_prev_lap_pos, min_safe_tail_pos, tail_history_index, history_len, loop_history, snake_length, lap_base_pos, min_detour_loop_pos, rejoin_row, leg1_dir, leg1_steps, leg2_dir, leg2_steps, turn_dir, turn_steps, 3, apple_x - 7, 7, apple_y, 0, 1, 0, 3, True)
		if apple_tile >= head_tile + 8:
			return None
		head_x, head_y = SNAKE_TILE_COORDS_PAIR[head_tile]
		if apple_y > head_y:
			return None
		apple_row_loop_offset = 8 * apple_y
		min_detour_loop_pos = lap_base_pos + apple_row_loop_offset
		min_safe_tail_pos = tail_loop_pos + 1
		if min_detour_loop_pos <= min_safe_tail_pos:
			return None
		dip_dir = 2
		climb_dir = 0
		row_dist = head_y - apple_y
		rejoin_row = head_y + 1
		rejoin_row_in_bounds = rejoin_row <= 15
		half_min_x = 0
		half_max_x = 7
	else:
		if apple_tile < 128:
			if head_tile >= 200:
				return None
			if apple_tile < 56:
				return None
			head_x, head_y = SNAKE_TILE_COORDS_PAIR[head_tile]
			leg1_steps = head_x - apple_x
			leg1_dir = 3
			leg2_dir = 2
			turn_dir = 2
			if apple_y < head_y:
				rejoin_row = apple_y
				leg2_steps = head_y - apple_y
				turn_steps = 0
			elif apple_y == head_y:
				rejoin_row = apple_y - 1
				leg2_steps = 0
				turn_steps = 1
			else:
				rejoin_row = head_y - 1
				leg2_steps = leg1_steps
				leg1_steps = apple_y - head_y
				turn_steps = apple_y - rejoin_row
				leg1_dir = 0
				leg2_dir = 3
			min_detour_loop_pos = lap_base_pos + 8 * rejoin_row
			min_safe_tail_pos = tail_loop_pos + 1
			if min_detour_loop_pos <= min_safe_tail_pos:
				return None
			return dino_dip_t(head_tile, apple_prev_lap_pos, min_safe_tail_pos, tail_history_index, history_len, loop_history, snake_length, lap_base_pos, min_detour_loop_pos, rejoin_row, leg1_dir, leg1_steps, leg2_dir, leg2_steps, turn_dir, turn_steps, 1, 8 - apple_x, 8, apple_y, 2, 3, 2, 1, False)
		if apple_tile >= head_tile + 8:
			return None
		head_x, head_y = SNAKE_TILE_COORDS_PAIR[head_tile]
		if apple_y < head_y:
			return None
		apple_row_loop_offset = 248 - 8 * apple_y
		min_detour_loop_pos = lap_base_pos + apple_row_loop_offset
		min_safe_tail_pos = tail_loop_pos + 1
		if min_detour_loop_pos <= min_safe_tail_pos:
			return None
		dip_dir = 0
		climb_dir = 2
		row_dist = apple_y - head_y
		rejoin_row = head_y - 1
		rejoin_row_in_bounds = rejoin_row >= 0
		half_min_x = 8
		half_max_x = 15
	delta_x = apple_x - head_x
	if delta_x < 0:
		horiz_dir = 3
		col_dist = -delta_x
	else:
		horiz_dir = 1
		col_dist = delta_x
	base_detour_steps = 2 * row_dist + col_dist
	base_clear_index = tail_history_index + base_detour_steps + 1
	if base_clear_index >= history_len:
		return None
	base_clear_loop_pos = loop_history[base_clear_index]
	if base_clear_loop_pos > apple_prev_lap_pos:
		return None
	loop_index_grid = SNAKE_LOOP_INDEX_GRID
	head_neighbors = SNAKE_NEIGHBORS_PADDED[head_tile]
	body_steps_need_sync = SNAKE_OCCUPIED_SYNC_INDEX < history_len
	if body_steps_need_sync:
		neck_tile = loop_history[history_len - 2] % 256
		dip_dir_clear = head_neighbors[dip_dir] != neck_tile
	else:
		neck_tile = -1
		body_step_table = SNAKE_TILE_OCCUPIED_UNTIL
		dip_dir_clear = body_step_table[head_neighbors[dip_dir]] < tail_history_index
	max_rejoin_tile = apple_row_loop_offset - snake_length + 253
	prev_lap_margin = lap_base_pos - 252
	if col_dist:
		if body_steps_need_sync:
			horiz_dir_clear = head_neighbors[horiz_dir] != neck_tile
		else:
			horiz_dir_clear = body_step_table[head_neighbors[horiz_dir]] < tail_history_index
		apple_col_tiles = loop_index_grid[apple_x]
		direct_dip_blocked = False
		col_dist_minus_one = col_dist - 1
		z_start_clear = horiz_dir_clear
		if col_dist == 1:
			if row_dist:
				z_start_clear = dip_dir_clear
		if row_dist:
			if z_start_clear:
				rejoin_tile_head_row = apple_col_tiles[head_y]
				if head_tile < rejoin_tile_head_row <= max_rejoin_tile:
					if prev_lap_margin + rejoin_tile_head_row <= loop_history[base_clear_index - 2]:
						if body_steps_need_sync:
							dino_sync_occ(tail_history_index, history_len, loop_history)
							body_steps_need_sync = False
						if dino_geo_z(head_tile, horiz_dir, col_dist_minus_one, dip_dir, row_dist, climb_dir, row_dist, tail_history_index):
							return (((horiz_dir, col_dist_minus_one), (dip_dir, row_dist), (horiz_dir, 1), (climb_dir, row_dist)), lap_base_pos + rejoin_tile_head_row, min_detour_loop_pos)
						direct_dip_blocked = True
		if rejoin_row_in_bounds:
			one_extra_clear_index = base_clear_index + 1
			if one_extra_clear_index >= history_len:
				return None
			one_extra_clear_loop_pos = loop_history[one_extra_clear_index]
			if one_extra_clear_loop_pos > apple_prev_lap_pos:
				return None
			if z_start_clear:
				if not direct_dip_blocked:
					rejoin_tile_next_row = apple_col_tiles[rejoin_row]
					if rejoin_tile_next_row <= max_rejoin_tile:
						if prev_lap_margin + rejoin_tile_next_row <= loop_history[base_clear_index - 1]:
							if body_steps_need_sync:
								dino_sync_occ(tail_history_index, history_len, loop_history)
								body_steps_need_sync = False
							if dino_geo_z(head_tile, horiz_dir, col_dist_minus_one, dip_dir, row_dist, climb_dir, row_dist + 1, tail_history_index):
								return (((horiz_dir, col_dist_minus_one), (dip_dir, row_dist), (horiz_dir, 1), (climb_dir, row_dist + 1)), lap_base_pos + rejoin_tile_next_row, min_detour_loop_pos)
	if not rejoin_row_in_bounds:
		return None
	two_extra_clear_index = base_clear_index + 2
	if two_extra_clear_index < history_len:
		two_extra_clear_loop_pos = loop_history[two_extra_clear_index]
		if two_extra_clear_loop_pos <= apple_prev_lap_pos:
			rejoin_loop_limit = base_clear_loop_pos - prev_lap_margin
			if max_rejoin_tile < rejoin_loop_limit:
				rejoin_loop_limit = max_rejoin_tile
			if col_dist:
				if delta_x > 0:
					side_col_x = apple_x + 1
					side_step_dir = 1
					side_col_in_bounds = side_col_x <= half_max_x
				else:
					side_col_x = apple_x - 1
					side_step_dir = 3
					side_col_in_bounds = side_col_x >= half_min_x
				if horiz_dir_clear:
					if side_col_in_bounds:
						side_rejoin_tile = loop_index_grid[side_col_x][rejoin_row]
						if side_rejoin_tile <= rejoin_loop_limit:
							if body_steps_need_sync:
								dino_sync_occ(tail_history_index, history_len, loop_history)
								body_steps_need_sync = False
							if dino_geo_l(head_tile, horiz_dir, col_dist, dip_dir, row_dist, side_step_dir, climb_dir, row_dist + 1, tail_history_index):
								return (((horiz_dir, col_dist), (dip_dir, row_dist), (side_step_dir, 1), (climb_dir, row_dist + 1)), lap_base_pos + side_rejoin_tile, min_detour_loop_pos)
				first_step_tile = head_neighbors[climb_dir]
				if body_steps_need_sync:
					climb_dir_clear = first_step_tile != neck_tile
				else:
					climb_dir_clear = SNAKE_TILE_OCCUPIED_UNTIL[first_step_tile] < tail_history_index
				if climb_dir_clear:
					three_extra_clear_index = base_clear_index + 3
					if three_extra_clear_index < history_len:
						if loop_history[three_extra_clear_index] <= apple_prev_lap_pos:
							rejoin_col_or_tile = apple_col_tiles[rejoin_row]
							if rejoin_col_or_tile > loop_index_grid[head_x][rejoin_row]:
								if col_dist >= 2:
									if rejoin_col_or_tile <= max_rejoin_tile:
										if prev_lap_margin + rejoin_col_or_tile <= one_extra_clear_loop_pos:
											if body_steps_need_sync:
												dino_sync_occ(tail_history_index, history_len, loop_history)
												body_steps_need_sync = False
											if SNAKE_TILE_OCCUPIED_UNTIL[first_step_tile] < tail_history_index:
												if dino_geo_z(first_step_tile, horiz_dir, col_dist_minus_one, dip_dir, row_dist + 1, climb_dir, row_dist + 1, tail_history_index + 1):
													return (((climb_dir, 1), (horiz_dir, col_dist_minus_one), (dip_dir, row_dist + 1), (horiz_dir, 1), (climb_dir, row_dist + 1)), lap_base_pos + rejoin_col_or_tile, min_detour_loop_pos)
								if side_col_in_bounds:
									four_extra_clear_index = base_clear_index + 4
									if four_extra_clear_index < history_len:
										if loop_history[four_extra_clear_index] <= apple_prev_lap_pos:
											climb_side_rejoin_tile = loop_index_grid[side_col_x][rejoin_row]
											if climb_side_rejoin_tile <= max_rejoin_tile:
												if prev_lap_margin + climb_side_rejoin_tile <= two_extra_clear_loop_pos:
													if body_steps_need_sync:
														dino_sync_occ(tail_history_index, history_len, loop_history)
														body_steps_need_sync = False
													if SNAKE_TILE_OCCUPIED_UNTIL[first_step_tile] < tail_history_index:
														if dino_geo_l(first_step_tile, horiz_dir, col_dist, dip_dir, row_dist + 1, side_step_dir, climb_dir, row_dist + 1, tail_history_index + 1):
															return (((climb_dir, 1), (horiz_dir, col_dist), (dip_dir, row_dist + 1), (side_step_dir, 1), (climb_dir, row_dist + 1)), lap_base_pos + climb_side_rejoin_tile, min_detour_loop_pos)
			else:
				if dip_dir_clear or not row_dist:
					if apple_x < half_max_x:
						side_rejoin_tile = loop_index_grid[apple_x + 1][rejoin_row]
						if side_rejoin_tile <= rejoin_loop_limit:
							if body_steps_need_sync:
								dino_sync_occ(tail_history_index, history_len, loop_history)
								body_steps_need_sync = False
							if dino_geo_l(head_tile, dip_dir, row_dist, 0, 0, 1, climb_dir, row_dist + 1, tail_history_index):
								return (((dip_dir, row_dist), (1, 1), (climb_dir, row_dist + 1)), lap_base_pos + side_rejoin_tile, min_detour_loop_pos)
					if apple_x > half_min_x:
						side_rejoin_tile = loop_index_grid[apple_x - 1][rejoin_row]
						if side_rejoin_tile <= rejoin_loop_limit:
							if body_steps_need_sync:
								dino_sync_occ(tail_history_index, history_len, loop_history)
								body_steps_need_sync = False
							if dino_geo_l(head_tile, dip_dir, row_dist, 0, 0, 3, climb_dir, row_dist + 1, tail_history_index):
								return (((dip_dir, row_dist), (3, 1), (climb_dir, row_dist + 1)), lap_base_pos + side_rejoin_tile, min_detour_loop_pos)
	if row_dist:
		if (half_min_x and apple_y < 15) or (not half_min_x and apple_y > 0):
			deeper_min_loop_pos = min_detour_loop_pos - 8
			if deeper_min_loop_pos > min_safe_tail_pos:
				deeper_max_rejoin_tile = max_rejoin_tile - 8
				if col_dist:
					if dip_dir_clear:
						if delta_x > 0:
							back_col_x = head_x - 1
							back_horiz_dir = 3
							back_col_in_bounds = back_col_x >= half_min_x
						else:
							back_col_x = head_x + 1
							back_horiz_dir = 1
							back_col_in_bounds = back_col_x <= half_max_x
						if back_col_in_bounds:
							loop_around_clear_index = base_clear_index + col_dist + 3
							if loop_around_clear_index < history_len:
								if loop_history[loop_around_clear_index] <= apple_prev_lap_pos:
									back_rejoin_tile = loop_index_grid[back_col_x][head_y]
									if head_tile < back_rejoin_tile <= deeper_max_rejoin_tile:
										if prev_lap_margin + back_rejoin_tile <= loop_history[loop_around_clear_index - 2]:
											if body_steps_need_sync:
												dino_sync_occ(tail_history_index, history_len, loop_history)
												body_steps_need_sync = False
											if SNAKE_TILE_OCCUPIED_UNTIL[SNAKE_NEIGHBOR_DIRS[dip_dir][apple_tile]] < tail_history_index + row_dist + col_dist - 2:
												if dino_geo_chk4(head_tile, dip_dir, row_dist, horiz_dir, col_dist, dip_dir, 1, back_horiz_dir, col_dist + 1, climb_dir, row_dist + 1, tail_history_index):
													return (((dip_dir, row_dist), (horiz_dir, col_dist), (dip_dir, 1), (back_horiz_dir, col_dist + 1), (climb_dir, row_dist + 1)), lap_base_pos + back_rejoin_tile, deeper_min_loop_pos)
				wall_detour_min_clear_index = base_clear_index + 11
				if wall_detour_min_clear_index < history_len:
					if loop_history[wall_detour_min_clear_index] <= apple_prev_lap_pos:
						wall_vertical_steps = 2 * row_dist + 2
						if half_min_x:
							wall_col_pairs = ((14, 15, 1, 3, 1), (9, 8, 3, 1, 3))
						else:
							wall_col_pairs = ((1, 0, 3, 1, 3), (6, 7, 1, 3, 1))
						for out_col_x, return_col_x, to_out_col_dir, to_apple_col_dir, to_return_col_dir in wall_col_pairs:
							if return_col_x < out_col_x:
								if head_x < out_col_x:
									continue
								if apple_x < out_col_x:
									continue
								to_out_col_steps = head_x - out_col_x
								to_apple_col_steps = apple_x - out_col_x
								to_return_col_steps = apple_x - return_col_x
							else:
								if head_x > out_col_x:
									continue
								if apple_x > out_col_x:
									continue
								to_out_col_steps = out_col_x - head_x
								to_apple_col_steps = out_col_x - apple_x
								to_return_col_steps = return_col_x - apple_x
							if to_out_col_steps:
								if head_neighbors[to_out_col_dir] == neck_tile:
									continue
							elif not dip_dir_clear:
								continue
							wall_detour_steps = to_out_col_steps + to_apple_col_steps + to_return_col_steps + wall_vertical_steps
							wall_clear_index = tail_history_index + wall_detour_steps + 9
							if wall_clear_index >= history_len:
								continue
							if loop_history[wall_clear_index] > apple_prev_lap_pos:
								continue
							wall_same_row_blocked = False
							rejoin_col_or_tile = loop_index_grid[return_col_x]
							return_tile_same_row = rejoin_col_or_tile[head_y]
							if head_tile < return_tile_same_row <= deeper_max_rejoin_tile:
								if prev_lap_margin + return_tile_same_row <= loop_history[wall_clear_index - 10]:
									if body_steps_need_sync:
										dino_sync_occ(tail_history_index, history_len, loop_history)
										body_steps_need_sync = False
									if dino_geo_chk4(head_tile, to_out_col_dir, to_out_col_steps, dip_dir, row_dist, to_apple_col_dir, to_apple_col_steps, dip_dir, 1, to_return_col_dir, to_return_col_steps, tail_history_index, climb_dir, row_dist + 1):
										return (((to_out_col_dir, to_out_col_steps), (dip_dir, row_dist), (to_apple_col_dir, to_apple_col_steps), (dip_dir, 1), (to_return_col_dir, to_return_col_steps), (climb_dir, row_dist + 1)), lap_base_pos + return_tile_same_row, deeper_min_loop_pos)
									wall_same_row_blocked = True
							if not wall_same_row_blocked:
								wall_clear_index += 1
								if wall_clear_index < history_len:
									if loop_history[wall_clear_index] <= apple_prev_lap_pos:
										return_tile_next_row = rejoin_col_or_tile[rejoin_row]
										if return_tile_next_row <= deeper_max_rejoin_tile:
											if prev_lap_margin + return_tile_next_row <= loop_history[wall_clear_index - 10]:
												if body_steps_need_sync:
													dino_sync_occ(tail_history_index, history_len, loop_history)
													body_steps_need_sync = False
												if dino_geo_chk4(head_tile, to_out_col_dir, to_out_col_steps, dip_dir, row_dist, to_apple_col_dir, to_apple_col_steps, dip_dir, 1, to_return_col_dir, to_return_col_steps, tail_history_index, climb_dir, row_dist + 2):
													return (((to_out_col_dir, to_out_col_steps), (dip_dir, row_dist), (to_apple_col_dir, to_apple_col_steps), (dip_dir, 1), (to_return_col_dir, to_return_col_steps), (climb_dir, row_dist + 2)), lap_base_pos + return_tile_next_row, deeper_min_loop_pos)
	return None



def play():
	total_tiles = SNAKE_TOTAL_TILES
	apple_entity = ENTITY_APPLE
	change_hat(HAT_DINOSAUR)
	start_x = get_pos_x()
	start_y = get_pos_y()
	head_tile = SNAKE_LOOP_INDEX_GRID[start_x][start_y]
	if get_entity_type() != apple_entity:
		change_hat(HAT_STRAW)
		return 0
	next_apple_pos = measure()
	max_jump_dist = 6 + (abs(2 * start_x + 1 - SNAKE_BOARD_SIZE) // 2 + abs(2 * start_y + 1 - SNAKE_BOARD_SIZE) // 2) // 3
	move_step = 0
	while next_apple_pos != None and abs(next_apple_pos[0] - start_x) + abs(next_apple_pos[1] - start_y) > max_jump_dist and move_step < 40:
		change_hat(HAT_STRAW)
		change_hat(HAT_DINOSAUR)
		next_apple_pos = measure()
		move_step += 1
	global SNAKE_BLOCKED_TILE_STAMP
	opening_walk_tiles = None
	if SNAKE_SETUP_WORKER_DRONES != None:
		# a 1-cell snake cannot block itself: walk the first leg while the setup drones finish
		opening_walk_tiles = []
		append_opening_tile = opening_walk_tiles.append
		opening_apple_x, opening_apple_y = next_apple_pos
		opening_index_grid = SNAKE_LOOP_INDEX_GRID
		walk_x = start_x
		walk_y = start_y
		while walk_x != opening_apple_x:
			if walk_x < opening_apple_x:
				move(East)
				walk_x += 1
			else:
				move(West)
				walk_x -= 1
			append_opening_tile(opening_index_grid[walk_x][walk_y])
		opening_col_tiles = opening_index_grid[walk_x]
		while walk_y != opening_apple_y:
			if walk_y < opening_apple_y:
				move(North)
				walk_y += 1
			else:
				move(South)
				walk_y -= 1
			append_opening_tile(opening_col_tiles[walk_y])
		next_apple_pos = measure()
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
			clear_stamp = -total_tiles - 2
			for current_block_step in range(total_tiles):
				SNAKE_TILE_OCCUPIED_UNTIL[current_block_step] = clear_stamp
				SNAKE_BLOCKED_TILE_STAMP[current_block_step] = -5
	step_count = 0
	SNAKE_TILE_OCCUPIED_UNTIL[head_tile] = 0
	global SNAKE_VISITED_HISTORY
	history_segments = [[head_tile]]
	append_history_segment = history_segments.append
	snake_length = 0
	if opening_walk_tiles:
		for candidate_tile in opening_walk_tiles:
			step_count += 1
			SNAKE_TILE_OCCUPIED_UNTIL[candidate_tile] = step_count
		append_history_segment(opening_walk_tiles)
		head_tile = opening_walk_tiles[-1]
		snake_length = 1
	apple_tile = head_tile
	apple_x = 0
	apple_y = 0
	is_final_apple = False
	game_over = False
	global LAST_SNAKE_CACTUS_STOCK
	global LAST_SNAKE_POWER_STOCK
	LAST_SNAKE_CACTUS_STOCK = 0
	LAST_SNAKE_POWER_STOCK = 0
	global SNAKE_BLOCKED_TILE_STAMP
	if SNAKE_HELPER_MAX_LEN >= 2:
		snake_length += 1
		next_apple_x, next_apple_y = next_apple_pos
		apple_tile = SNAKE_LOOP_INDEX_GRID[next_apple_x][next_apple_y]
		helper_drone = spawn_drone(helper, head_tile, apple_tile, step_count, snake_length, None)
		path_tiles, path_dirs, leg_succeeded = leg(head_tile, apple_tile, step_count, snake_length)
		global SNAKE_NEIGHBOR_BUILD_DRONE
		global SNAKE_NEIGHBOR_DIRS
		global SNAKE_TILE_NEIGHBORS
		global SNAKE_TILE_COORDS_PAIR
		phase1_index_grid = SNAKE_LOOP_INDEX_GRID
		phase1_occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
		while True:
			if SNAKE_NEIGHBOR_BUILD_DRONE:
				if has_finished(SNAKE_NEIGHBOR_BUILD_DRONE):
					SNAKE_TILE_NEIGHBORS, SNAKE_NEIGHBOR_DIRS, SNAKE_TILE_COORDS_PAIR = wait_for(SNAKE_NEIGHBOR_BUILD_DRONE)
					SNAKE_NEIGHBOR_BUILD_DRONE = None
			if leg_succeeded:
				for walk_dir in path_dirs:
					move(walk_dir)
				step_count += len(path_dirs)
				append_history_segment(path_tiles)
			else:
				for walk_dir in path_dirs:
					if not move(walk_dir):
						break
					step_count += 1
				game_over = True
				break
			head_tile = apple_tile
			if get_entity_type() != apple_entity:
				game_over = True
				break
			if helper_drone:
				path_tiles, path_dirs, leg_succeeded, helper_drone, apple_tile, helper_blocked_stamps = wait_for(helper_drone)
				if helper_blocked_stamps:
					SNAKE_BLOCKED_TILE_STAMP = helper_blocked_stamps
				if path_tiles:
					snake_length += 1
					continue
			next_apple_pos = measure()
			if snake_length >= SNAKE_HELPER_MAX_LEN:
				break
			tail_start_step = max(0, step_count - snake_length)
			segment_end_step = step_count + 1
			segment_cursor = len(history_segments) - 1
			while segment_end_step > tail_start_step:
				tile_block_index = history_segments[segment_cursor]
				segment_cursor -= 1
				body_block_step = segment_end_step - len(tile_block_index)
				if body_block_step < tail_start_step:
					tile_block_index = tile_block_index[tail_start_step - body_block_step:]
					body_block_step = tail_start_step
				write_index = body_block_step
				for check_tile in tile_block_index:
					phase1_occupied_steps[check_tile] = write_index
					write_index += 1
				segment_end_step = body_block_step
			snake_length += 1
			next_apple_x, next_apple_y = next_apple_pos
			apple_tile = phase1_index_grid[next_apple_x][next_apple_y]
			helper_drone = spawn_drone(helper, head_tile, apple_tile, step_count, snake_length, None)
			path_tiles, path_dirs, leg_succeeded = leg(head_tile, apple_tile, step_count, snake_length)
	if game_over:
		get_tables()
		change_hat(HAT_STRAW)
		LAST_SNAKE_POWER_STOCK = num_items(ITEM_POWER)
		LAST_SNAKE_CACTUS_STOCK = num_items(ITEM_CACTUS)
		return snake_length
	SNAKE_VISITED_HISTORY = []
	history_base_step = 0
	if step_count > 0:
		tail_start_step = max(0, step_count - snake_length)
		segment_end_step = step_count + 1
		segment_cursor = len(history_segments) - 1
		recent_segments = []
		while segment_end_step > tail_start_step:
			tile_block_index = history_segments[segment_cursor]
			segment_cursor -= 1
			recent_segments.append(tile_block_index)
			segment_end_step -= len(tile_block_index)
		history_base_step = segment_end_step
		for segment_cursor in range(len(recent_segments) - 1, -1, -1):
			SNAKE_VISITED_HISTORY += recent_segments[segment_cursor]
		write_index = tail_start_step
		for check_tile in SNAKE_VISITED_HISTORY[tail_start_step - history_base_step:]:
			SNAKE_TILE_OCCUPIED_UNTIL[check_tile] = write_index
			write_index += 1
	else:
		SNAKE_VISITED_HISTORY = [head_tile]
	tile_index_grid = SNAKE_LOOP_INDEX_GRID
	if not game_over:
		while snake_length < SNAKE_FREE_PATH_MAX_LEN:
			snake_length += 1
			apple_x, apple_y = next_apple_pos
			apple_tile = tile_index_grid[apple_x][apple_y]
			tail_clear_step = step_count + 1 - snake_length
			min_open_tiles = snake_length + SNAKE_EXTRA_SAFE_TILES
			planned_path = plan(head_tile, apple_x, apple_y, step_count, tail_clear_step, min_open_tiles, True)
			if planned_path:
				path_tiles, plan_dir1, plan_steps1, plan_dir2, plan_steps2, plan_dir3, plan_steps3 = planned_path
				for step_repeat in range(plan_steps1):
					move(plan_dir1)
				if plan_steps2:
					for step_repeat in range(plan_steps2):
						move(plan_dir2)
				if plan_steps3:
					for step_repeat in range(plan_steps3):
						move(plan_dir3)
				step_count += len(path_tiles)
				SNAKE_VISITED_HISTORY += path_tiles
				head_tile = apple_tile
				next_apple_pos = measure()
				if next_apple_pos:
					continue
				game_over = True
			break
	get_tables()
	# from here on the move history is kept by move count: the last k moves copied over

	aligned_body_count = 0
	aligned_loop_span = 0
	prev_body_tile = head_tile
	history_head_index = step_count - history_base_step
	scan_step = history_head_index - 1
	tail_step = history_head_index - snake_length
	max_body_span = total_tiles - 2
	max_aligned_span = max_body_span - snake_length + 1
	while scan_step >= tail_step:
		body_tile = SNAKE_VISITED_HISTORY[scan_step]
		loop_gap = prev_body_tile - body_tile
		if loop_gap < 0:
			loop_gap += total_tiles
		if loop_gap:
			if aligned_loop_span + loop_gap - aligned_body_count <= max_aligned_span:
				aligned_body_count += 1
				aligned_loop_span += loop_gap
				prev_body_tile = body_tile
				scan_step -= 1
				continue
		break
	loop_index_grid = SNAKE_LOOP_INDEX_GRID
	shortcut_edges = SNAKE_LOOP_NEXT_DIRS
	occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
	blocked_stamps = SNAKE_BLOCKED_TILE_STAMP
	four_dir_neighbors = SNAKE_NEIGHBORS_PADDED
	tile_neighbors = SNAKE_TILE_NEIGHBORS
	all_dirs = ALL_DIRECTIONS
	max_shortcut_step = SNAKE_LINEAR_CHECK_STEP
	free_loop_span = max_body_span - snake_length
	remaining_loop_room = free_loop_span - aligned_loop_span + aligned_body_count
	tail_clear_step = step_count + 1 - snake_length
	history_tail_index = history_head_index + 1 - snake_length
	visit_history = SNAKE_VISITED_HISTORY
	append_history = visit_history.append
	can_enter_loop_early = False
	blocker_next_index = -1
	if not game_over and aligned_body_count < snake_length:
		can_enter_loop_early = True
		for history_step in range(history_head_index - 1, history_head_index - snake_length - 1, -1):
			blocker_body_tile = visit_history[history_step]
			if (blocker_body_tile - head_tile) % 256 < history_step - history_tail_index + 12:
				can_enter_loop_early = False
				blocker_next_index = history_step + 1
				blocker_margin_index = history_step + 12
				break
	if not game_over:
		if not can_enter_loop_early:
			while True:
				if head_tile == apple_tile:
					snake_length += 1
					free_loop_span -= 1
					remaining_loop_room -= 1
					tail_clear_step -= 1
					history_tail_index -= 1
					apple_x, apple_y = next_apple_pos
					apple_tile = loop_index_grid[apple_x][apple_y]
				chosen_jump_dist = 0
				blocked_tiles = None
				max_jump_dist = apple_tile - head_tile
				if max_jump_dist < 0:
					max_jump_dist += total_tiles
				if remaining_loop_room < max_jump_dist:
					max_jump_dist = remaining_loop_room
				if max_jump_dist > max_shortcut_step:
					max_jump_dist = max_shortcut_step
				for edge_jump_dist, candidate_tile, edge_dir, check_tile_1, check_tile_2, check_tile_3, side_tile_1, side_tile_2 in shortcut_edges[head_tile]:
					if edge_jump_dist <= max_jump_dist:
						if occupied_steps[candidate_tile] < tail_clear_step:
							if blocked_stamps[candidate_tile] != step_count:
								if occupied_steps[check_tile_2] < tail_clear_step:
									if occupied_steps[check_tile_1] < tail_clear_step:
										if occupied_steps[check_tile_3] < tail_clear_step:
											if occupied_steps[side_tile_1] < tail_clear_step:
												if occupied_steps[side_tile_2] < tail_clear_step:
													chosen_jump_dist = edge_jump_dist
													chosen_dir = edge_dir
													head_tile = candidate_tile
													break
										else:
											if occupied_steps[side_tile_1] < tail_clear_step:
												chosen_jump_dist = edge_jump_dist
												chosen_dir = edge_dir
												head_tile = candidate_tile
												break
									elif occupied_steps[check_tile_3] < tail_clear_step:
										if occupied_steps[side_tile_2] < tail_clear_step:
											chosen_jump_dist = edge_jump_dist
											chosen_dir = edge_dir
											head_tile = candidate_tile
											break
									else:
										leg_result = a1(candidate_tile, check_tile_2, tail_clear_step, -12)
										if leg_result != None:
											chosen_jump_dist = edge_jump_dist
											chosen_dir = edge_dir
											head_tile = candidate_tile
											blocked_tiles = leg_result
											break
										continue
									leg_result = sides(candidate_tile, tile_neighbors[candidate_tile], tail_clear_step, -12)
									if leg_result != None:
										chosen_jump_dist = edge_jump_dist
										chosen_dir = edge_dir
										head_tile = candidate_tile
										blocked_tiles = leg_result
										break
								else:
									if occupied_steps[check_tile_1] < tail_clear_step:
										if occupied_steps[check_tile_3] < tail_clear_step:
											leg_result = sides2(candidate_tile, check_tile_1, check_tile_3, tail_clear_step, -12)
										else:
											leg_result = a1(candidate_tile, check_tile_1, tail_clear_step, -12)
									elif occupied_steps[check_tile_3] < tail_clear_step:
										leg_result = a1(candidate_tile, check_tile_3, tail_clear_step, -12)
									else:
										leg_result = sides(candidate_tile, tile_neighbors[candidate_tile], tail_clear_step, -12)
									if leg_result != None:
										chosen_jump_dist = edge_jump_dist
										chosen_dir = edge_dir
										head_tile = candidate_tile
										blocked_tiles = leg_result
										break
				if chosen_jump_dist:
					aligned_body_count += 1
					remaining_loop_room += 1 - chosen_jump_dist
				else:
					aligned_body_count = 0
					remaining_loop_room = free_loop_span
					free_dir_index, blocked_tiles = free_step(head_tile, apple_x, apple_y, tail_clear_step, -14, step_count)
					if free_dir_index < 0:
						game_over = True
						break
					chosen_dir = all_dirs[free_dir_index]
					head_tile = four_dir_neighbors[head_tile][free_dir_index]
				if not move(chosen_dir):
					game_over = True
					break
				step_count += 1
				history_head_index += 1
				tail_clear_step += 1
				history_tail_index += 1
				append_history(head_tile)
				occupied_steps[head_tile] = step_count
				if blocked_tiles:
					for blocked_tile in blocked_tiles:
						blocked_stamps[blocked_tile] = step_count
				if head_tile == apple_tile:
					next_apple_pos = measure()
					if not next_apple_pos:
						game_over = True
						break
				if aligned_body_count >= snake_length:
					break
				if blocker_next_index >= history_tail_index:
					if (blocker_body_tile - head_tile) % 256 < blocker_margin_index - history_tail_index:
						continue
				early_window_end = head_tile + 11
				check_tile = visit_history[history_tail_index - 1]
				if not (head_tile <= check_tile < early_window_end):
					check_window_end = early_window_end + snake_length
					can_enter_loop_early = True
					if check_window_end <= 256:
						for history_step in range(history_head_index - 1, history_tail_index - 1, -1):
							check_window_end -= 1
							check_tile = visit_history[history_step]
							if head_tile <= check_tile < check_window_end:
								can_enter_loop_early = False
								body_block_step = history_step
								break
					else:
						wrapped_window_end = check_window_end - 256
						wrap_split_index = history_head_index - wrapped_window_end
						if wrap_split_index < history_tail_index - 2:
							wrap_split_index = history_tail_index - 2
						for history_step in range(history_head_index - 1, wrap_split_index, -1):
							wrapped_window_end -= 1
							check_tile = visit_history[history_step]
							if not (wrapped_window_end <= check_tile < head_tile):
								can_enter_loop_early = False
								body_block_step = history_step
								break
						if can_enter_loop_early:
							if wrap_split_index >= history_tail_index - 1:
								check_window_end = 256
								for history_step in range(wrap_split_index, history_tail_index - 2, -1):
									check_window_end -= 1
									check_tile = visit_history[history_step]
									if head_tile <= check_tile < check_window_end:
										can_enter_loop_early = False
										body_block_step = history_step
										break
					if can_enter_loop_early:
						break
				else:
					body_block_step = history_tail_index - 1
				blocker_next_index = body_block_step + 1
				blocker_margin_index = body_block_step + 12
				blocker_body_tile = check_tile
	shortcut_table = SNAKE_SHORTCUT_JUMP_TABLE
	safe_shortcut_table = SNAKE_SHORTCUT_DIR_TABLE
	loop_occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
	neighbor_by_dir = SNAKE_NEIGHBOR_DIRS
	loop_next_dirs = SNAKE_NEXT_LOOP_DIR
	coord_to_tile = SNAKE_LOOP_INDEX_GRID
	head_loop_pos = head_tile + 512
	trace_loop_pos = head_loop_pos
	loop_history_zeros = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	loop_history_zeros += loop_history_zeros
	while len(loop_history_zeros) <= snake_length:
		loop_history_zeros += loop_history_zeros
	loop_history = loop_history_zeros[:snake_length + 1]
	loop_history[snake_length] = trace_loop_pos
	global SNAKE_TILE_OCCUPIED_UNTIL
	if SNAKE_WRAP_256_TABLE[0]:
		SNAKE_TILE_OCCUPIED_UNTIL = SNAKE_WRAP_256_TABLE[0].pop()
		loop_occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
	else:
		for history_step in range(256):
			loop_occupied_steps[history_step] = -1
	loop_occupied_steps[head_tile] = snake_length
	history_step_offset = step_count - snake_length
	history_tail_start = history_head_index - snake_length
	if can_enter_loop_early:
		write_index = snake_length - 1
		for history_step in range(history_head_index - 1, history_tail_start - 1, -1):
			check_tile = visit_history[history_step]
			loop_occupied_steps[check_tile] = write_index
			if check_tile < head_tile:
				wrapped_loop_pos = 512 + check_tile
			else:
				wrapped_loop_pos = 256 + check_tile
			if wrapped_loop_pos < trace_loop_pos:
				trace_loop_pos = wrapped_loop_pos
			else:
				trace_loop_pos -= 1
			loop_history[write_index] = trace_loop_pos
			write_index -= 1
		dip_cooldown_step = snake_length + snake_length + 6
	else:
		write_index = snake_length - 1
		for history_step in range(history_head_index - 1, history_tail_start - 1, -1):
			history_tile = visit_history[history_step]
			loop_occupied_steps[history_tile] = write_index
			loop_delta = (trace_loop_pos - history_tile) % 256
			if loop_delta == 0:
				loop_delta = 256
			trace_loop_pos -= loop_delta
			loop_history[write_index] = trace_loop_pos
			write_index -= 1
		dip_cooldown_step = 0
	append_loop_pos = loop_history.append
	global SNAKE_OCCUPIED_SYNC_INDEX
	SNAKE_OCCUPIED_SYNC_INDEX = len(loop_history)
	dip_dir_tables = ((ALL_DIRECTIONS[0], neighbor_by_dir[0], SNAKE_TILE_X_LIST), (ALL_DIRECTIONS[1], neighbor_by_dir[1], SNAKE_TILE_Y_LIST), (ALL_DIRECTIONS[2], neighbor_by_dir[2], SNAKE_TILE_X_LIST), (ALL_DIRECTIONS[3], neighbor_by_dir[3], SNAKE_TILE_Y_LIST))
	if not game_over and snake_length < SNAKE_BLOCK_MODE_MIN_LEN:
		if head_tile == apple_tile:
			snake_length += 1
			loop_apple_x, loop_apple_y = next_apple_pos
			apple_tile = coord_to_tile[loop_apple_x][loop_apple_y]
		else:
			loop_apple_x, loop_apple_y = SNAKE_TILE_COORDS_PAIR[apple_tile]
		while True:
			history_len = len(loop_history)
			if head_loop_pos >= 2816:
				head_loop_pos -= 2560
				for history_step in range(history_len - snake_length - 1, history_len):
					loop_history[history_step] -= 2560
			lap_base_pos = head_loop_pos - head_tile
			if apple_tile < head_tile:
				apple_prev_lap_pos = lap_base_pos + apple_tile
				apple_loop_pos = apple_prev_lap_pos + 256
			else:
				apple_loop_pos = lap_base_pos + apple_tile
				apple_prev_lap_pos = apple_loop_pos - 256
			tail_history_index = history_len - snake_length
			tail_loop_pos = loop_history[tail_history_index]
			if apple_prev_lap_pos >= tail_loop_pos:
				if head_loop_pos - tail_loop_pos >= 255:
					break
				if apple_prev_lap_pos >= loop_history[tail_history_index + 3]:
					if snake_length <= SNAKE_DETOUR_MAX_LEN:
						dip_result = dino_find_dip(head_tile, apple_tile, loop_apple_x, loop_apple_y, apple_prev_lap_pos, lap_base_pos, tail_loop_pos, tail_history_index, history_len, loop_history, snake_length)
						if dip_result:
							dip_legs, rejoin_loop_pos, min_detour_loop_pos = dip_result
							dip_step = history_len
							for leg_dir_index, leg_steps in dip_legs:
								if leg_steps:
									leg_move_dir, leg_neighbors, leg_axis_coords = dip_dir_tables[leg_dir_index]
									leg_end_step = dip_step + leg_steps
									if leg_axis_coords[head_tile] != leg_axis_coords[apple_tile]:
										for leg_step_index in range(dip_step, leg_end_step):
											move(leg_move_dir)
											head_tile = leg_neighbors[head_tile]
											loop_occupied_steps[head_tile] = leg_step_index
									else:
										for leg_step_index in range(dip_step, leg_end_step):
											move(leg_move_dir)
											head_tile = leg_neighbors[head_tile]
											loop_occupied_steps[head_tile] = leg_step_index
											if head_tile == apple_tile:
												next_apple_pos = measure()
												if next_apple_pos:
													loop_apple_x, loop_apple_y = next_apple_pos
													apple_tile = coord_to_tile[loop_apple_x][loop_apple_y]
													snake_length += 1
												else:
													is_final_apple = True
													game_over = True
													break
										if game_over:
											break
									dip_step = leg_end_step
							if game_over:
								break
							total_dip_steps = dip_step - history_len
							dip_history_start = min_detour_loop_pos - total_dip_steps + 2
							clamp_pos_offset = dip_history_start - history_len
							if head_loop_pos >= dip_history_start:
								clamp_low_index = dip_step - snake_length - 2
								if clamp_low_index < 0:
									clamp_low_index = 0
								if loop_history[clamp_low_index] <= clamp_low_index + clamp_pos_offset:
									clamp_high_index = history_len - 1
									while clamp_low_index < clamp_high_index:
										clamp_mid_index = (clamp_low_index + clamp_high_index) // 2
										if loop_history[clamp_mid_index] <= clamp_mid_index + clamp_pos_offset:
											clamp_low_index = clamp_mid_index + 1
										else:
											clamp_high_index = clamp_mid_index
								for clamp_index in range(clamp_low_index, history_len):
									loop_history[clamp_index] = clamp_index + clamp_pos_offset
							loop_history += range(dip_history_start, min_detour_loop_pos + 1)
							append_loop_pos(rejoin_loop_pos)
							SNAKE_OCCUPIED_SYNC_INDEX = dip_step
							head_loop_pos = rejoin_loop_pos
							dip_cooldown_step = dip_step + snake_length + 5
							if snake_length >= SNAKE_BLOCK_MODE_MIN_LEN:
								break
							continue
					in_dip_cooldown = history_len < dip_cooldown_step
					if in_dip_cooldown:
						free_dir_index = safe_shortcut_table[head_loop_pos]
					else:
						free_dir_index = shortcut_table[head_loop_pos]
					did_batch_steps = False
					batch16_end = tail_history_index + 16
					while apple_prev_lap_pos >= loop_history[batch16_end]:
						did_batch_steps = True
						for tail_loop_pos in loop_history[tail_history_index:batch16_end]:
							shortcut_node_id, next_loop_dir, next_loop_pos, big_jump_min_tail, big_jump_max_tail, big_jump_dir, big_jump_loop_pos, small_jump_min_tail, small_jump_dir, small_jump_loop_pos, next_big_jump_pos, big_jump_max_apple, next_entry_normal, next_entry_big_jump, next_entry_small_jump = free_dir_index
							if big_jump_min_tail >= tail_loop_pos:
								move(next_loop_dir)
								head_loop_pos = next_loop_pos
								free_dir_index = next_entry_normal
							elif tail_loop_pos <= big_jump_max_tail:
								move(big_jump_dir)
								head_loop_pos = big_jump_loop_pos
								free_dir_index = next_entry_big_jump
							elif small_jump_min_tail < tail_loop_pos:
								move(small_jump_dir)
								head_loop_pos = small_jump_loop_pos
								free_dir_index = next_entry_small_jump
							else:
								move(next_loop_dir)
								head_loop_pos = next_loop_pos
								free_dir_index = next_entry_normal
							append_loop_pos(head_loop_pos)
						tail_history_index = batch16_end
						batch16_end += 16
					if apple_prev_lap_pos >= loop_history[tail_history_index + 7]:
						did_batch_steps = True
						batch8_end = tail_history_index + 8
						for tail_loop_pos in loop_history[tail_history_index:batch8_end]:
							shortcut_node_id, next_loop_dir, next_loop_pos, big_jump_min_tail, big_jump_max_tail, big_jump_dir, big_jump_loop_pos, small_jump_min_tail, small_jump_dir, small_jump_loop_pos, next_big_jump_pos, big_jump_max_apple, next_entry_normal, next_entry_big_jump, next_entry_small_jump = free_dir_index
							if big_jump_min_tail >= tail_loop_pos:
								move(next_loop_dir)
								head_loop_pos = next_loop_pos
								free_dir_index = next_entry_normal
							elif tail_loop_pos <= big_jump_max_tail:
								move(big_jump_dir)
								head_loop_pos = big_jump_loop_pos
								free_dir_index = next_entry_big_jump
							elif small_jump_min_tail < tail_loop_pos:
								move(small_jump_dir)
								head_loop_pos = small_jump_loop_pos
								free_dir_index = next_entry_small_jump
							else:
								move(next_loop_dir)
								head_loop_pos = next_loop_pos
								free_dir_index = next_entry_normal
							append_loop_pos(head_loop_pos)
						tail_history_index = batch8_end
					if not did_batch_steps or apple_prev_lap_pos >= loop_history[tail_history_index + 3]:
						batch4_end = tail_history_index + 4
						for tail_loop_pos in loop_history[tail_history_index:batch4_end]:
							shortcut_node_id, next_loop_dir, next_loop_pos, big_jump_min_tail, big_jump_max_tail, big_jump_dir, big_jump_loop_pos, small_jump_min_tail, small_jump_dir, small_jump_loop_pos, next_big_jump_pos, big_jump_max_apple, next_entry_normal, next_entry_big_jump, next_entry_small_jump = free_dir_index
							if big_jump_min_tail >= tail_loop_pos:
								move(next_loop_dir)
								head_loop_pos = next_loop_pos
								free_dir_index = next_entry_normal
							elif tail_loop_pos <= big_jump_max_tail:
								move(big_jump_dir)
								head_loop_pos = big_jump_loop_pos
								free_dir_index = next_entry_big_jump
							elif small_jump_min_tail < tail_loop_pos:
								move(small_jump_dir)
								head_loop_pos = small_jump_loop_pos
								free_dir_index = next_entry_small_jump
							else:
								move(next_loop_dir)
								head_loop_pos = next_loop_pos
								free_dir_index = next_entry_normal
							append_loop_pos(head_loop_pos)
						tail_history_index = batch4_end
					tail_loop_pos = loop_history[tail_history_index]
				else:
					in_dip_cooldown = history_len < dip_cooldown_step
					if in_dip_cooldown:
						free_dir_index = safe_shortcut_table[head_loop_pos]
					else:
						free_dir_index = shortcut_table[head_loop_pos]
				while apple_prev_lap_pos >= tail_loop_pos:
					shortcut_node_id, next_loop_dir, next_loop_pos, big_jump_min_tail, big_jump_max_tail, big_jump_dir, big_jump_loop_pos, small_jump_min_tail, small_jump_dir, small_jump_loop_pos, next_big_jump_pos, big_jump_max_apple, next_entry_normal, next_entry_big_jump, next_entry_small_jump = free_dir_index
					if big_jump_min_tail >= tail_loop_pos:
						move(next_loop_dir)
						head_loop_pos = next_loop_pos
						free_dir_index = next_entry_normal
					elif tail_loop_pos <= big_jump_max_tail:
						move(big_jump_dir)
						head_loop_pos = big_jump_loop_pos
						free_dir_index = next_entry_big_jump
					elif small_jump_min_tail < tail_loop_pos:
						move(small_jump_dir)
						head_loop_pos = small_jump_loop_pos
						free_dir_index = next_entry_small_jump
					else:
						move(next_loop_dir)
						head_loop_pos = next_loop_pos
						free_dir_index = next_entry_normal
					append_loop_pos(head_loop_pos)
					tail_history_index += 1
					tail_loop_pos = loop_history[tail_history_index]
			else:
				in_dip_cooldown = history_len < dip_cooldown_step
				if not in_dip_cooldown:
					free_dir_index = shortcut_table[head_loop_pos]
			if in_dip_cooldown:
				cooldown_tail_limit = apple_loop_pos - 250
				if tail_loop_pos <= cooldown_tail_limit:
					pre_apple_loop_pos = apple_loop_pos - 1
					while head_loop_pos < pre_apple_loop_pos:
						head_loop_pos += 1
						move(loop_next_dirs[head_loop_pos])
						append_loop_pos(head_loop_pos)
						tail_history_index += 1
						tail_loop_pos = loop_history[tail_history_index]
						if tail_loop_pos > cooldown_tail_limit:
							break
				free_dir_index = shortcut_table[head_loop_pos]
			shortcut_node_id, next_loop_dir, next_loop_pos, big_jump_min_tail, big_jump_max_tail, big_jump_dir, big_jump_loop_pos, small_jump_min_tail, small_jump_dir, small_jump_loop_pos, next_big_jump_pos, big_jump_max_apple, next_entry_normal, next_entry_big_jump, next_entry_small_jump = free_dir_index
			if big_jump_loop_pos > apple_loop_pos:
				if apple_loop_pos < next_big_jump_pos:
					for move_step in range(next_loop_pos, apple_loop_pos + 1):
						move(loop_next_dirs[move_step])
						append_loop_pos(move_step)
					head_loop_pos = apple_loop_pos
					head_tile = apple_tile
					next_apple_pos = measure()
					if not next_apple_pos:
						game_over = True
						break
					if snake_length >= SNAKE_BLOCK_MODE_MIN_LEN:
						break
					snake_length += 1
					loop_apple_x, loop_apple_y = next_apple_pos
					apple_tile = coord_to_tile[loop_apple_x][loop_apple_y]
					continue
				move(next_loop_dir)
				head_loop_pos = next_loop_pos
				free_dir_index = next_entry_normal
			elif apple_loop_pos < big_jump_max_apple:
				move(big_jump_dir)
				head_loop_pos = big_jump_loop_pos
				free_dir_index = next_entry_big_jump
			elif small_jump_loop_pos <= apple_loop_pos:
				move(small_jump_dir)
				head_loop_pos = small_jump_loop_pos
				free_dir_index = next_entry_small_jump
			else:
				move(next_loop_dir)
				head_loop_pos = next_loop_pos
				free_dir_index = next_entry_normal
			append_loop_pos(head_loop_pos)
			while head_loop_pos < apple_loop_pos:
				shortcut_node_id, next_loop_dir, next_loop_pos, big_jump_min_tail, big_jump_max_tail, big_jump_dir, big_jump_loop_pos, small_jump_min_tail, small_jump_dir, small_jump_loop_pos, next_big_jump_pos, big_jump_max_apple, next_entry_normal, next_entry_big_jump, next_entry_small_jump = free_dir_index
				if big_jump_loop_pos > apple_loop_pos:
					if apple_loop_pos < next_big_jump_pos:
						for move_step in range(next_loop_pos, apple_loop_pos + 1):
							move(loop_next_dirs[move_step])
							append_loop_pos(move_step)
						head_loop_pos = apple_loop_pos
						break
					move(next_loop_dir)
					head_loop_pos = next_loop_pos
					free_dir_index = next_entry_normal
				elif apple_loop_pos < big_jump_max_apple:
					move(big_jump_dir)
					head_loop_pos = big_jump_loop_pos
					free_dir_index = next_entry_big_jump
				elif small_jump_loop_pos <= apple_loop_pos:
					move(small_jump_dir)
					head_loop_pos = small_jump_loop_pos
					free_dir_index = next_entry_small_jump
				else:
					move(next_loop_dir)
					head_loop_pos = next_loop_pos
					free_dir_index = next_entry_normal
				append_loop_pos(head_loop_pos)
			head_tile = apple_tile
			next_apple_pos = measure()
			if not next_apple_pos:
				game_over = True
				break
			if snake_length >= SNAKE_BLOCK_MODE_MIN_LEN:
				break
			snake_length += 1
			loop_apple_x, loop_apple_y = next_apple_pos
			apple_tile = coord_to_tile[loop_apple_x][loop_apple_y]
	step_count = history_step_offset + len(loop_history) - 1
	if not game_over:
		m6_get_4x8()
		single_block_routes = SNAKE_BLOCK_ROW_ENTRY_DIRS
		two_block_routes, three_block_routes = SNAKE_BLOCK_ROW_MODES
		combo_block_routes = SNAKE_BLOCK_COL_MODES
		default_block_data = SNAKE_BLOCK_BASE_TYPES
		block_suffix_jump, chunk_ceil_table, chunk_floor_table = SNAKE_BLOCK_EXIT_INDEX
		span_other_blocks = SNAKE_BLOCK_GROUP_TABLE
		block_reset_lists = SNAKE_BLOCK_MASK_TABLE
		two_block_switch_targets = SNAKE_BLOCK_SINGLE_POS[1]
		three_block_switch_targets = SNAKE_BLOCK_SINGLE_POS[2]
		two_block_positions = SNAKE_BLOCK_ROW_POSITIONS[1]
		three_block_positions = SNAKE_BLOCK_ROW_POSITIONS[2]
		default_block_positions = SNAKE_BLOCK_ROW_POSITIONS[0][0]
		combo_switch_targets = SNAKE_BLOCK_COMBO_POS
		combo_mode_positions = SNAKE_BLOCK_COL_POSITIONS
		mod_eight_table = SNAKE_BLOCK_WRAP_8_TABLE
		tile_block_info = SNAKE_TILE_TO_BLOCK_INFO
		next_block_1 = (1, 2, 3, 4, 5, 6, 7, 0)
		next_block_2 = (2, 3, 4, 5, 6, 7, 0, 1)
		block_tile_offsets = (0, 4, 8, 12, 16, 20, 24, 28)
		block_last_occupied = [-257, -257, -257, -257, -257, -257, -257, -257]
		block_group_start = [0, 1, 2, 3, 4, 5, 6, 7]
		block_span_lengths = [1, 1, 1, 1, 1, 1, 1, 1]
		block_route_data = default_block_data + []
		history_len = len(loop_history)
		if history_len < dip_cooldown_step:
			body_min_step = history_len - 1 - snake_length
			dino_sync_occ(body_min_step, history_len, loop_history)
			sync_occupied_steps = SNAKE_TILE_OCCUPIED_UNTIL
			sync_occupied_steps[head_tile] = -1
			global_step_offset = history_step_offset + 1
			scan_low_index = 0
			for tile_block_index in range(8):
				scan_high_index = scan_low_index + 32
				tile_occupied_step = max(sync_occupied_steps[scan_low_index:scan_high_index])
				if tile_occupied_step >= body_min_step:
					block_last_occupied[tile_block_index] = tile_occupied_step + global_step_offset
				scan_low_index = scan_high_index
		else:
			clamp_min_index = history_len - 1 - snake_length
			history_scan_pos = history_len - 2
			global_step_offset = history_step_offset + 1
			while history_scan_pos >= clamp_min_index:
				scan_loop_pos = loop_history[history_scan_pos]
				tile_block_index = (scan_loop_pos // 32) % 8
				if block_last_occupied[tile_block_index] < 0:
					block_last_occupied[tile_block_index] = global_step_offset + history_scan_pos
				block_start_loop_pos = scan_loop_pos - (scan_loop_pos % 32)
				if loop_history[clamp_min_index] >= block_start_loop_pos:
					break
				scan_low_index = history_scan_pos - 32
				if scan_low_index < clamp_min_index:
					scan_low_index = clamp_min_index
				scan_high_index = history_scan_pos
				while scan_low_index < scan_high_index:
					scan_mid_index = (scan_low_index + scan_high_index) // 2
					if loop_history[scan_mid_index] < block_start_loop_pos:
						scan_low_index = scan_mid_index + 1
					else:
						scan_high_index = scan_mid_index
				history_scan_pos = scan_low_index - 1
		head_x, head_y = SNAKE_TILE_COORDS_PAIR[head_tile]
		if head_x < 8:
			block_index = head_y // 4
			current_block_step = default_block_positions[(7 - head_x) * 4 + (head_y - 4 * block_index)]
		else:
			row_band = head_y // 4
			block_index = 7 - row_band
			current_block_step = default_block_positions[(head_x - 8) * 4 + (4 * row_band + 3 - head_y)]
		step_count -= current_block_step
		block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = block_route_data[block_index]
		block_row_offset = block_tile_offsets[block_index]
		can_switch_route = False
		stop_length_limit = SNAKE_TARGET_LENGTH - 2
		snake_length -= 1
		if head_tile != apple_tile:
			next_apple_pos = SNAKE_TILE_COORDS_PAIR[apple_tile]
			snake_length -= 1
		if not is_final_apple:
			for snake_length in range(snake_length + 1, stop_length_limit + 1):
				apple_x, apple_y = next_apple_pos
				apple_base_block, apple_single_tile_index, apple_combo2_index, apple_combo3_index, apple_two_block_index, apple_three_block_index, apple_entry_plans = tile_block_info[apple_x][apple_y]
				apple_group_start = block_group_start[apple_base_block]
				if apple_group_start == block_index:
					if not block_route_kind:
						apple_pos_in_block = block_tile_positions[apple_single_tile_index]
						if apple_pos_in_block > current_block_step:
							if can_switch_route:
								switch_lookup = block_diversion_table[current_block_step]
								if switch_lookup:
									alt_route_mode, alt_apple_pos = switch_lookup[apple_single_tile_index]
									if alt_apple_pos < apple_pos_in_block:
										new_route_data = single_block_routes[block_index][alt_route_mode]
										block_route_data[block_index] = new_route_data
										block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = new_route_data
										apple_pos_in_block = alt_apple_pos
							for move_step in block_dirs[current_block_step:apple_pos_in_block]:
								move(move_step)
							current_block_step = apple_pos_in_block
							next_apple_pos = measure()
							if not next_apple_pos:
								is_final_apple = True
								break
							continue
					else:
						if block_route_kind == -1:
							apple_local_index = apple_two_block_index - block_row_offset
							apple_pos_in_block = block_tile_positions[apple_local_index]
							if apple_pos_in_block > current_block_step:
								if can_switch_route:
									switch_group_id = block_diversion_table[current_block_step]
									if switch_group_id >= 0:
										alt_route_mode = two_block_switch_targets[switch_group_id][apple_local_index]
										if alt_route_mode != block_route_mode:
											alt_apple_pos = two_block_positions[alt_route_mode][apple_local_index]
											if alt_apple_pos < apple_pos_in_block:
												new_route_data = two_block_routes[block_index][alt_route_mode]
												block_route_data[block_index] = new_route_data
												block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = new_route_data
												apple_pos_in_block = alt_apple_pos
								if apple_pos_in_block - current_block_step > 14:
									chunk_end_step, suffix_chunk_index = chunk_ceil_table[current_block_step]
									apple_chunk_start, apple_chunk_index = chunk_floor_table[apple_pos_in_block]
									for move_step in block_dirs[current_block_step:chunk_end_step]:
										move(move_step)
									for dir_chunk in block_prefix_dirs[suffix_chunk_index:apple_chunk_index]:
										for move_step in dir_chunk:
											move(move_step)
									for move_step in block_dirs[apple_chunk_start:apple_pos_in_block]:
										move(move_step)
								else:
									for move_step in block_dirs[current_block_step:apple_pos_in_block]:
										move(move_step)
								current_block_step = apple_pos_in_block
								next_apple_pos = measure()
								if not next_apple_pos:
									is_final_apple = True
									break
								continue
							apple_pos_in_block = 0
						elif block_route_kind == -2:
							apple_local_index = apple_three_block_index - block_row_offset
							apple_pos_in_block = block_tile_positions[apple_local_index]
							if apple_pos_in_block <= current_block_step:
								apple_pos_in_block = 0
							elif can_switch_route:
								switch_group_id = block_diversion_table[current_block_step]
								if switch_group_id >= 0:
									alt_route_mode = three_block_switch_targets[switch_group_id][apple_local_index]
									if alt_route_mode != block_route_mode:
										alt_apple_pos = three_block_positions[alt_route_mode][apple_local_index]
										if alt_apple_pos < apple_pos_in_block:
											new_route_data = three_block_routes[block_index][alt_route_mode]
											block_route_data[block_index] = new_route_data
											block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = new_route_data
											apple_pos_in_block = alt_apple_pos
						else:
							if block_route_kind <= 2:
								apple_combo_index = apple_combo2_index
							else:
								apple_combo_index = apple_combo3_index
							apple_pos_in_block = block_tile_positions[apple_combo_index]
							if apple_pos_in_block <= current_block_step:
								apple_pos_in_block = 0
							elif can_switch_route:
								switch_group_id = block_diversion_table[current_block_step]
								if switch_group_id >= 0:
									combo_type_index = (block_route_kind - 1) // 2
									alt_route_mode = combo_switch_targets[combo_type_index][switch_group_id][apple_combo_index]
									if alt_route_mode != block_route_mode:
										alt_apple_pos = combo_mode_positions[combo_type_index][alt_route_mode][apple_combo_index]
										if alt_apple_pos < apple_pos_in_block:
											new_route_data = combo_block_routes[block_route_kind][alt_route_mode]
											block_route_data[block_index] = new_route_data
											block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = new_route_data
											apple_pos_in_block = alt_apple_pos
						if apple_pos_in_block:
							if apple_pos_in_block - current_block_step > 14:
								chunk_end_step, suffix_chunk_index = chunk_ceil_table[current_block_step]
								apple_chunk_start, apple_chunk_index = chunk_floor_table[apple_pos_in_block]
								for move_step in block_dirs[current_block_step:chunk_end_step]:
									move(move_step)
								for dir_chunk in block_prefix_dirs[suffix_chunk_index:apple_chunk_index]:
									for move_step in dir_chunk:
										move(move_step)
								for move_step in block_dirs[apple_chunk_start:apple_pos_in_block]:
									move(move_step)
							else:
								for move_step in block_dirs[current_block_step:apple_pos_in_block]:
									move(move_step)
							current_block_step = apple_pos_in_block
							next_apple_pos = measure()
							if not next_apple_pos:
								is_final_apple = True
								break
							continue
				while True:
					if not block_route_kind:
						for move_step in block_suffix_dirs[current_block_step]:
							move(move_step)
						move(block_exit_dir)
						step_count += 32
						block_last_occupied[block_index] = step_count
						block_index = next_block_1[block_index]
					else:
						if current_block_step:
							chunk_end_step, mid_chunk_index, suffix_chunk_index = block_suffix_jump[current_block_step]
							for move_step in block_dirs[current_block_step:chunk_end_step]:
								move(move_step)
							if mid_chunk_index:
								for move_step in block_prefix_dirs[mid_chunk_index]:
									move(move_step)
							for move_step in block_suffix_dirs[suffix_chunk_index]:
								move(move_step)
						else:
							for move_step in block_dirs:
								move(move_step)
						move(block_exit_dir)
						step_count += block_total_steps
						next_block_index, exited_block_indices = block_next_transitions[block_index]
						for check_block_index in exited_block_indices:
							block_last_occupied[check_block_index] = step_count
						block_index = next_block_index
					current_block_step = 0
					can_switch_route = False
					entry_plan = apple_entry_plans[block_index]
					if not entry_plan:
						block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = block_route_data[block_index]
						while not block_route_kind:
							for move_step in block_dirs:
								move(move_step)
							move(block_exit_dir)
							step_count += 32
							block_last_occupied[block_index] = step_count
							block_index = next_block_1[block_index]
							entry_plan = apple_entry_plans[block_index]
							if entry_plan:
								break
							block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = block_route_data[block_index]
						if not entry_plan:
							tail_clear_step = step_count - snake_length
							if block_last_occupied[block_index] <= tail_clear_step:
								second_block_index = next_block_1[block_index]
								if block_last_occupied[second_block_index] <= tail_clear_step:
									third_block_index = -1
									if block_span_count != 2:
										third_block_index = next_block_2[block_index]
									if third_block_index < 0 or block_last_occupied[third_block_index] <= tail_clear_step:
										default_segment_route = default_block_data[block_index]
										block_group_start[block_index] = block_index
										block_span_lengths[block_index] = 1
										block_route_data[block_index] = default_segment_route
										block_group_start[second_block_index] = second_block_index
										block_span_lengths[second_block_index] = 1
										block_route_data[second_block_index] = default_block_data[second_block_index]
										if third_block_index >= 0:
											block_group_start[third_block_index] = third_block_index
											block_span_lengths[third_block_index] = 1
											block_route_data[third_block_index] = default_block_data[third_block_index]
										block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = default_segment_route
							continue
					entry_plan_type, entry_route_data, entry_apple_pos, entry_prefix_dirs, entry_owned_blocks = entry_plan
					if not entry_plan_type:
						tail_clear_step = step_count - snake_length
						block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = block_route_data[block_index]
						if not block_route_kind:
							if block_last_occupied[block_index] <= tail_clear_step:
								block_route_data[block_index] = entry_route_data
								block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = entry_route_data
								for move_step in entry_prefix_dirs:
									move(move_step)
								current_block_step = entry_apple_pos
								can_switch_route = True
							else:
								apple_pos_in_block = block_tile_positions[apple_single_tile_index]
								for move_step in block_prefix_dirs[apple_pos_in_block]:
									move(move_step)
								current_block_step = apple_pos_in_block
							break
						if block_last_occupied[block_index] <= tail_clear_step:
							next_span_block1 = next_block_1[block_index]
							if block_last_occupied[next_span_block1] <= tail_clear_step:
								next_span_block2 = -1
								if block_span_count != 2:
									next_span_block2 = next_block_2[block_index]
								if next_span_block2 < 0 or block_last_occupied[next_span_block2] <= tail_clear_step:
									block_route_data[block_index] = entry_route_data
									block_span_lengths[block_index] = 1
									block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = entry_route_data
									block_group_start[next_span_block1] = next_span_block1
									block_span_lengths[next_span_block1] = 1
									block_route_data[next_span_block1] = default_block_data[next_span_block1]
									if next_span_block2 >= 0:
										block_group_start[next_span_block2] = next_span_block2
										block_span_lengths[next_span_block2] = 1
										block_route_data[next_span_block2] = default_block_data[next_span_block2]
									can_switch_route = True
									for move_step in entry_prefix_dirs:
										move(move_step)
									current_block_step = entry_apple_pos
									break
					else:
						if entry_route_data:
							tail_clear_step = step_count - snake_length
							if block_last_occupied[block_index] <= tail_clear_step:
								blocks_to_clear = mod_eight_table[apple_group_start - block_index] + block_span_lengths[apple_group_start]
								if blocks_to_clear == 2:
									next_span_block1 = next_block_1[block_index]
									if block_last_occupied[next_span_block1] <= tail_clear_step:
										block_route_data[block_index] = entry_route_data
										block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = entry_route_data
										block_span_lengths[block_index] = 2
										block_group_start[next_span_block1] = block_index
										can_switch_route = True
										for move_step in entry_prefix_dirs:
											move(move_step)
										current_block_step = entry_apple_pos
										block_row_offset = block_tile_offsets[block_index]
										break
								elif blocks_to_clear == 3:
									next_span_block1 = next_block_1[block_index]
									if block_last_occupied[next_span_block1] <= tail_clear_step:
										next_span_block2 = next_block_2[block_index]
										if block_last_occupied[next_span_block2] <= tail_clear_step:
											block_route_data[block_index] = entry_route_data
											block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = entry_route_data
											block_span_lengths[block_index] = block_span_count
											block_group_start[next_span_block1] = block_index
											if block_span_count == 3:
												block_group_start[next_span_block2] = block_index
											else:
												block_group_start[next_span_block2] = next_span_block2
												block_span_lengths[next_span_block2] = 1
												block_route_data[next_span_block2] = default_block_data[next_span_block2]
											can_switch_route = True
											for move_step in entry_prefix_dirs:
												move(move_step)
											current_block_step = entry_apple_pos
											block_row_offset = block_tile_offsets[block_index]
											break
								else:
									blocks_to_check = span_other_blocks[block_index][blocks_to_clear]
									if blocks_to_check:
										blocks_are_free = True
										for check_block_index in blocks_to_check:
											if block_last_occupied[check_block_index] > tail_clear_step:
												blocks_are_free = False
												break
										if blocks_are_free:
											block_route_data[block_index] = entry_route_data
											block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = entry_route_data
											block_span_lengths[block_index] = block_span_count
											if blocks_to_clear > block_span_count:
												for check_block_index in block_reset_lists[block_index][block_span_count][blocks_to_clear]:
													block_group_start[check_block_index] = check_block_index
													block_span_lengths[check_block_index] = 1
													block_route_data[check_block_index] = default_block_data[check_block_index]
											can_switch_route = True
											for check_block_index in entry_owned_blocks:
												block_group_start[check_block_index] = block_index
											for move_step in entry_prefix_dirs:
												move(move_step)
											current_block_step = entry_apple_pos
											block_row_offset = block_tile_offsets[block_index]
											break
						block_dirs, block_suffix_dirs, block_prefix_dirs, block_tile_positions, block_exit_dir, block_total_steps, block_span_count, block_route_kind, block_route_mode, block_diversion_table, block_next_transitions = block_route_data[block_index]
					if block_index == apple_group_start:
						if block_route_kind < 0:
							block_row_offset = block_tile_offsets[block_index]
							if block_route_kind == -1:
								apple_local_index = apple_two_block_index - block_row_offset
							else:
								apple_local_index = apple_three_block_index - block_row_offset
							apple_pos_in_block = block_tile_positions[apple_local_index]
						else:
							if block_route_kind <= 2:
								apple_combo_index = apple_combo2_index
							else:
								apple_combo_index = apple_combo3_index
							apple_pos_in_block = block_tile_positions[apple_combo_index]
						if apple_pos_in_block:
							apple_chunk_start, apple_chunk_index = chunk_floor_table[apple_pos_in_block]
							for dir_chunk in block_prefix_dirs[:apple_chunk_index]:
								for move_step in dir_chunk:
									move(move_step)
							for move_step in block_dirs[apple_chunk_start:apple_pos_in_block]:
								move(move_step)
							current_block_step = apple_pos_in_block
						break
				next_apple_pos = measure()
				if not next_apple_pos:
					is_final_apple = True
					break
			if not next_apple_pos:
				is_final_apple = True
		snake_length += 1
		if is_final_apple or snake_length >= stop_length_limit + 1:
			if current_block_step < len(block_dirs):
				move(block_dirs[current_block_step])
			else:
				move(block_exit_dir)
	change_hat(HAT_STRAW)
	LAST_SNAKE_POWER_STOCK = num_items(ITEM_POWER)
	LAST_SNAKE_CACTUS_STOCK = num_items(ITEM_CACTUS)
	return snake_length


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
	snake_length = play()


# ---- what to do for a missing item -------------------------------------------------------------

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


def pk_chain12(carrot_goal, pumpkin_rounds):
	# Expand 7's 12x12 batch: the carrot drones go straight on to their pumpkin blocks (the
	# same 3x3 blocks, in PK_T16's order like everything up to the cactus rounds), and after
	# the last round the drone on block 0 cuts the field and buys Expand 7, and every drone
	# plants its block of the power round's flowers (power_round2 takes their plans,
	# SUN_RES). A carrot drone stops once the stock falls (CAR_STOP: the others have started
	# planting pumpkins). 2: Expand 7 bought, 1: batch done, False: not chained
	global PUMPKIN_TO_CACTUS_ARGS
	global LAST_CACTUS_12X12_TIME
	world_size = get_world_size()
	if pumpkin_rounds < 2 or world_size != 12 or max_drones() < 16:
		return False
	PUMPKIN_TO_CACTUS_ARGS = None
	global SUNFLOWER_DRONE_ORDER
	global SUNFLOWER_PREBUILT_ROUND
	global STOP_MIXED_ON_CARROT_GOAL
	SUNFLOWER_DRONE_ORDER = PUMPKIN_16_DRONE_TILE_ORDER
	STOP_MIXED_ON_CARROT_GOAL = True
	total_drones = min(max_drones(), world_size * world_size)
	carrot_goal = carrot_goal * 1.15
	pk_tab(3)
	drone_results = spawn_node(0, total_drones, total_drones, (mixed_pk, ({ITEM_CARROT: carrot_goal * 1.4}, {ITEM_CARROT: carrot_goal * 1.4}, {ITEM_CARROT: carrot_goal}), pumpkin_rounds))
	if num_unlocked(UNLOCK_EXPAND) >= 7:
		all_drones_ok = len(drone_results) == total_drones
		for drone_plan in drone_results:
			if drone_plan == None:
				all_drones_ok = False
		if all_drones_ok:
			SUNFLOWER_PREBUILT_ROUND = drone_results
		return 2
	if get_entity_type() == ENTITY_PUMPKIN:
		pumpkins_before = num_items(ITEM_PUMPKIN)
		harvest()
		if num_items(ITEM_PUMPKIN) - pumpkins_before >= 5000:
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
			carrots_for(4400)
			PUMPKIN_EXTRA_CARROT_CREDIT = 5000
			if num_unlocked(UNLOCK_CACTUS) == 0 and num_items(ITEM_WEIRD_SUBSTANCE) >= 60:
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
		if max_drones() == 1 and num_unlocked(UNLOCK_SUNFLOWERS) > 0 and num_items(ITEM_POWER) < 60:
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
			else:
				farm(ITEM_WEIRD_SUBSTANCE, weird_needed)
		else:
			# the maze drones spend about one power a second each: make sure it lasts the round
			power_needed = min(max_drones(), goal_or_size * goal_or_size) * (min(treasures_needed, 600) * 0.22 + 12)
			if MAZE_MIDRUN_BUY_GOLD > 0:
				pre_buy_treasures = (MAZE_MIDRUN_BUY_GOLD - num_items(ITEM_GOLD)) // (goal_or_size * goal_or_size * unlock_multiplier) + 1
				power_needed = min(max_drones(), goal_or_size * goal_or_size) * (pre_buy_treasures * 0.22 + 12) + 2 * min(max_drones(), goal_or_size * goal_or_size) * ((treasures_needed - pre_buy_treasures) * 0.22 + 12)
			if max_drones() == 1:
				power_needed = max(power_needed, 60)
			min_power_threshold = power_needed
			if num_unlocked(Unlocks.Mazes) >= 4:
				global MAZE_RACE_DISTANCE
				MAZE_RACE_DISTANCE = 9
				min_power_threshold = power_needed * 0.7
			if goal_or_size == 8 and max_drones() == 2:
				min_power_threshold = 25
			if num_unlocked(UNLOCK_SUNFLOWERS) and num_items(ITEM_POWER) < min_power_threshold:
				global SUNFLOWER_POWER_TARGET
				global SUNFLOWER_CHAIN_MAZE_DATA
				if num_unlocked(Unlocks.Mazes) >= 4:
					SUNFLOWER_POWER_TARGET = power_needed * 0.7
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
									weird_goal += ((get_cost(UNLOCK_MEGAFARM)[ITEM_GOLD] - num_items(ITEM_GOLD) + world_size * world_size - 1) // (world_size * world_size)) * world_size - 58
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