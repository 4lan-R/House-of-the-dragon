from math import cos, sin, tau
from random import Random

from game.world.layout import TOWERS, WALLS


def build_structures(block, finish, rng: Random) -> None:
    for x in (-1.43, 1.43):
        for z in (-2, 0, 2):
            block(x, -1, z, 0.17, 1.86, 0.17, "72442f")
        block(x, 0.62, 0, 0.14, 0.14, 4.6, "ae713d")
        finish("rail")
    for x, z, w, d in WALLS:
        h = 6 if d == 3 else 3
        block(x, 4, z, w, h, d, "9593a0")
        for i in range(0, int(max(w, d)), 2):
            block(
                x + (i - w / 2 + 0.5 if w > d else 0),
                4 + h,
                z + (i - d / 2 + 0.5 if d > w else 0),
                1,
                0.7,
                1,
                "c6bdad",
            )
        finish("wall")
    block(0, 6.6, 13, 3, 0.4, 1, "b6adac")
    finish("arch")
    for x, z in TOWERS:
        block(x, 3, z, 3, 6, 3, "b6afad")
        block(x, 8.5, z, 3.4, 0.55, 3.4, "ddd2bd")
        block(x, 6.8, z - 1.51, 0.42, 0.98, 0.04, "35364c")
        for i in range(5):
            block(x, 9 + i * 0.55, z, 3.6 - i * 0.68, 0.55, 3.6 - i * 0.68, "34476d")
        block(x, 11.7, z, 0.07, 1.5, 0.07, "654134")
        block(x + 0.68, 12.36, z, 1.36, 0.75, 0.08, "d34043")
        finish("tower")
    for i in range(20):
        a = i * tau / 20
        block(
            16 + 1.35 * cos(a),
            2,
            12 + 1.35 * sin(a),
            0.65,
            rng.uniform(0.32, 0.68),
            0.65,
            "88552f",
        )
    for x, z in ((16, 12), (15.4, 11.6), (16.6, 11.7)):
        for i, w in enumerate((0.43, 0.58, 0.48, 0.27)):
            block(x, 2 + i * 0.26, z, w, 0.26, w, "496278" if i != 2 else "e9aa50")
    finish("nest")
