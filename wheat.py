TARGET = 100000000  # stop once you have this much hay


def tend():
	if get_ground_type() == Grounds.Soil:
		harvest()
		till()  # back to grassland so grass regrows by itself
	if can_harvest():
		harvest()


def farm():
	# Move to the next assigned column by the shorter route around the field.
	n = get_world_size()
	stride = max_drones() % n
	sideways = East
	if stride > n // 2:
		stride = n - stride
		sideways = West
	while num_items(Items.Hay) < TARGET:
		for i in range(n):
			tend()
			move(North)
		for i in range(stride):
			move(sideways)


clear()
while get_pos_x() > 0:
	move(West)
while get_pos_y() > 0:
	move(South)

crew = []
for i in range(max_drones() - 1):
	crew.append(spawn_drone(farm))
	move(East)
farm()
for drone in crew:
	if drone != None:
		wait_for(drone)
