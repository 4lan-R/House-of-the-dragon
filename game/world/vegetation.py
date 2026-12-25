from math import hypot
from random import Random

from game.world.layout import FOREST_SEED
from game.world.terrain import height, river


def trees():
    rng = Random(FOREST_SEED)
    for x in range(-28, 29, 2):
        for z in range(-28, 29, 2):
            if abs(x) < 5 or abs(z - river(x)) < 5:
                continue
            if (abs(x) <= 12 and z > 7) or hypot(x - 16, z - 12) < 7:
                continue
            if abs(z + 13) < 3 or abs(z - 7) < 2 or abs(x - 16) < 2:
                continue
            if rng.random() < 0.43:
                yield x, z, rng.uniform(0.75, 1.45)


TREES = tuple(trees())


def plant_trees(block, finish) -> None:
    for x, z, s in TREES:
        y = height(x, z)
        block(x, y, z, 0.46, 2 * s, 0.46, "724430")
        for i, tint in enumerate(("225951", "27755b", "41945c", "66ac62")):
            w = (2.2 - 0.47 * i) * s
            block(x, y + (0.95 + i * 0.63) * s, z, w, 0.85 * s, w, tint)
        finish("tree")
