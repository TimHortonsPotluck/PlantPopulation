

import matplotlib.pyplot as plt
import random
import math
import matplotlib.animation as animation
import numpy as np
import functools
import opensimplex

# random.seed(0)
opensimplex.random_seed()



width = 500
height = 500

ix = np.linspace(0, 1, num=width, endpoint=False)
iy = np.linspace(0, 1, num=height, endpoint=False)

# print(ix)
# print(iy)
simplex_grid = opensimplex.noise2array(ix, iy)
# print(simplex_grid)
# print(simplex_grid[1][2])

num_steps = 10000
print_every = 1000
record_data_every = 50

seeds_per_step = 3
base_plant_lifetime = 10 # -1 for infinite
min_life_for_seed = 3

initial_seed_kill_dist = 15

min_seed_kill_dist = 5
max_seed_kill_dist = 30

min_plant_dist = 20
max_seed_dist = 30
seed_dist_period = 10
seed_dist_change_mag = 0
simplex_max_seed_mag = 20

max_mutation_amount = .1

def distsq(pos1, pos2):
    return (pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2

def clamp(x, low, high):
    return min(high, max(low, x))

class Plant:
    def __init__(self, x, y):
        self.pos = (x, y)
        self.life = 0
        self.seed_kill_dist = initial_seed_kill_dist
    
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
    
    def return_all(self):
        all_plants = []
        for i in range(self.cols):
            for j in range(self.rows):
                all_plants.extend(self.query(j, i))
        return all_plants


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
                if distsq(checked_plant.pos, seed_pos) < checked_plant.seed_kill_dist ** 2:
                    return False
    return True

sg = SquareGrid(max_seed_kill_dist)
sg.insert(Plant(width / 2, height / 2))


pops = [1]
all_kill_dists = []
for step in range(num_steps):
    if step % print_every == 0:
        print("step:", step)
    max_seed_dist += math.sin(math.pi * step / seed_dist_period) * (math.pi / seed_dist_period) * seed_dist_change_mag
    if base_plant_lifetime > 0:
        for j in range(sg.rows):
            for i in range(sg.cols):
                current_cell = sg.grid[j][i]
                for plant in current_cell:
                    if plant.life >= base_plant_lifetime *20*20/plant.seed_kill_dist**2:
                        sg.remove(plant)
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
                    distance = random.triangular(0, max_seed_dist + simplex_grid[int(plant.pos[1])][int(plant.pos[0])] * simplex_max_seed_mag)
                    seed_pos = (plant.pos[0] + distance * math.cos(angle), plant.pos[1] + distance * math.sin(angle))
                    if (seed_pos[0] < 0 or seed_pos[1] < 0 or seed_pos[0] >= width or seed_pos[1] >= height):
                        continue # reject this seed
                    else:
                        valid_seed = check_adjacent(sg, seed_pos)
                        if not valid_seed:
                            continue
                        else:
                            new_plant_seeds.append(plant.make_seed(seed_pos[0], seed_pos[1]))
            
    
    new_plant_seeds.sort(key=lambda x: x.seed_kill_dist, reverse=True) # sort seed list by seed_kill_dist
    surviving_seed_list = [True for i in range(len(new_plant_seeds))]
    for i in range(len(new_plant_seeds)):
        if not surviving_seed_list[i]:
            continue
        for j in range(i + 1, len(new_plant_seeds)): # j is the "weaker" seed
            # print(i, j)
            if distsq(new_plant_seeds[i].pos, new_plant_seeds[j].pos) < new_plant_seeds[i].seed_kill_dist ** 2:
                surviving_seed_list[j] = False
    
    for i in range(len(new_plant_seeds)):
        if surviving_seed_list[i]: 
            sg.insert(new_plant_seeds[i])
    
    if step % record_data_every == 0 or step == num_steps - 1:
        # print(step)
        curr_kill_dists = [0 for i in range(sg.count)]
        curr_plants = sg.return_all()
        for j in range(sg.count):
            curr_kill_dists[j] = curr_plants[j].seed_kill_dist
        all_kill_dists.append(curr_kill_dists)
    
    pops.append(sg.count)

# print(pops)

if sg.count != 0:
    xs = []
    ys = []
    
    for j in range(sg.rows):
        for i in range(sg.cols):
            for plant in sg.grid[j][i]:
                xs.append(plant.pos[0])
                ys.append(plant.pos[1])
    plt.scatter(xs, ys)
    plt.show()
    # plt.hist(all_kill_dists[-1], bins=[i/10 for i in range(10 * min_seed_kill_dist, 10 * (max_seed_kill_dist + 1))])
    # plt.show()
    # print(all_kill_dists[-1])
print(len(all_kill_dists))
plt.plot(pops)
plt.show()

hist_bins = np.arange(min_seed_kill_dist, max_seed_kill_dist + .1, .1)
histogram, _ = np.histogram(all_kill_dists[0], bins=hist_bins, density=True)
# print(histogram)
fig, ax = plt.subplots()
_, _, bar_container = ax.hist(all_kill_dists[0], hist_bins)
# ax.set_ylim(top=10)
ax.set_ylim(top=max(histogram)*1.1)

def animate(frame, bar_container):
    histogram, _ = np.histogram(all_kill_dists[frame], hist_bins, density=True)
    ax.set_ylim(top=max(histogram)*1.1)
    for count, rect in zip(histogram, bar_container.patches):
        rect.set_height(count)
    return bar_container.patches

anim = functools.partial(animate, bar_container=bar_container)
ani = animation.FuncAnimation(fig, anim, frames=len(all_kill_dists), repeat=False, blit=True)
plt.show()
ani.save(filename="html_example.html", writer="html")
# ani.save('A.gif',fps=10)

