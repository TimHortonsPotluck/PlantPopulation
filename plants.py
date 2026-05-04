

import matplotlib.pyplot as plt
import random
import math


# random.seed(0)

width = 500
height = 500


num_steps = 1000

seeds_per_step = 1
plant_lifetime = 10 # -1 for infinite
min_life_for_seed = 1


min_seed_kill_dist = 5
max_seed_kill_dist = 20

min_plant_dist = 20
max_seed_dist = 40

max_mutation_amount = .1

def distsq(pos1, pos2):
    return (pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2

def clamp(x, low, high):
    return min(high, max(low, x))

class Plant:
    def __init__(self, x, y):
        self.pos = (x, y)
        self.life = 0
        self.seed_kill_dist = 10
    
    def make_seed(self, seed_x, seed_y):
        offspring = Plant(seed_x, seed_y)
        offspring.seed_kill_dist = self.seed_kill_dist + random.triangular(-max_mutation_amount, max_mutation_amount)
        offspring.seed_kill_dist = clamp(offspring.seed_kill_dist, min_seed_kill_dist, max_seed_kill_dist)
        return offspring

class SquareGrid:
    def __init__(self, spacing):
        self.spacing = spacing
        self.rows = height // spacing + 1
        self.cols = width // spacing + 1
        self.grid = [[[] for i in range(self.cols)] for j in range(self.rows)] # 2d grid of lists of plants
        self.count = 0
    
    def insert(self, plant):
        col = math.floor(plant.pos[0] / self.spacing)
        row = math.floor(plant.pos[1] / self.spacing)
        self.grid[row][col].append(plant)
        self.count += 1
    
    def remove(self, plant):
        col = math.floor(plant.pos[0] / self.spacing)
        row = math.floor(plant.pos[1] / self.spacing)
        for i in reversed(range(len(self.grid[row][col]))):
            if self.grid[row][col][i] is plant:
                self.grid[row][col].pop(i)
        self.count -= 1
    
    def query(self, row, col):
        return self.grid[row][col]


def check_adjacent(sg, seed_pos):
    seed_col = math.floor(seed_pos[0] / sg.spacing)
    seed_row = math.floor(seed_pos[1] / sg.spacing)
    for k in [-1, 0, 1]:
        if (k + seed_col < 0 or k + seed_col >= sg.cols):
            continue
        for l in [-1, 0, 1]:
            if (l + seed_row < 0 or l + seed_row >= sg.rows):
                continue
            plants_in_checked_cell = sg.query(seed_row + l, k + seed_col)
            for checked_plant in plants_in_checked_cell:
                if distsq(checked_plant.pos, seed_pos) < min_plant_dist ** 2:
                    return False
    return True

sg = SquareGrid(min_plant_dist)
sg.insert(Plant(width / 2, height / 2))


pops = [1]
for i in range(num_steps):
    new_plant_seeds = []
    for j in range(sg.rows):
        for i in range(sg.cols):
            current_cell = sg.grid[j][i]
            for plant in current_cell:
                plant.life += 1
                if plant.life < min_life_for_seed:
                    continue
                for seed in range(seeds_per_step):
                    
                    angle = random.uniform(0, 2 * math.pi)
                    distance = random.uniform(0, max_seed_dist)
                    seed_pos = (plant.pos[0] + distance * math.cos(angle), plant.pos[1] + distance * math.sin(angle))
                    if (seed_pos[0] < 0 or seed_pos[1] < 0 or seed_pos[0] >= width or seed_pos[1] >= height):
                        continue # reject this seed
                    else:
                        valid_seed = check_adjacent(sg, seed_pos)
                        if not valid_seed:
                            continue
                        for new_seed in new_plant_seeds:
                            if distsq(new_seed.pos, seed_pos) < min_plant_dist ** 2:
                                valid_seed = False # reject this seed
                                break
                        if valid_seed:
                            new_plant_seeds.append(plant.make_seed(seed_pos[0], seed_pos[1]))
    if plant_lifetime > 0:
        for j in range(sg.rows):
            for i in range(sg.cols):
                current_cell = sg.grid[j][i]
                for plant in current_cell:
                    if plant.life >= plant_lifetime:
                        sg.remove(plant)
    
    for seed in new_plant_seeds:
        sg.insert(seed)
    pops.append(sg.count)

# print(pops)

if sg.count != 0:
    xs = []
    ys = []
    all_kill_dists = []
    for j in range(sg.rows):
        for i in range(sg.cols):
            for plant in sg.grid[j][i]:
                xs.append(plant.pos[0])
                ys.append(plant.pos[1])
                all_kill_dists.append(plant.seed_kill_dist)
    plt.scatter(xs, ys)
    plt.show()
#     plt.hist(all_kill_dists, bins=[i/10 for i in range(50, 211)])
#     plt.show()
# print(all_kill_dists)
plt.plot(pops)
plt.show()

