"""Both maps render the same stretch of forest in their own coordinates."""

from math import pi, sin
from random import Random

from game.world import dragon_pit, dragonstone, lower_ward, north_road
from game.world.layout import LIMIT
from game.world.regions import ROUTES
from game.world.terrain import ground

LENGTH = 96
SOUTH = lower_ward.LIMIT + 2
NORTH = -LIMIT - 1.5
OFFSET = SOUTH + LENGTH - NORTH
HALF_WIDTH = 2.5


def start(city):
    return SOUTH if city else NORTH - LENGTH


def on_path(city, x, z):
    distance = z - start(city)
    return (
        -2 <= distance <= LENGTH + 1.5
        and abs(x - path_center(int(distance))) <= HALF_WIDTH
    )


def change_map(city, x, z):
    if not on_path(city, x, z):
        return False
    # Overlap at the midpoint so reversing direction never toggles every frame.
    distance = z - start(city)
    return distance > LENGTH / 2 + 3 if city else distance < LENGTH / 2 - 3


def surface(city):
    from game.world.frontier import bypass
    from game.world.hinterland import woodland_ground

    def sample(x, z):
        if city and (height := dragonstone.elevation(x, z)) is not None:
            return height
        if city and (bypass(x, z) or woodland_ground(x, z)):
            return 0
        if city and north_road.contains(x, z, False):
            return 0
        if city and max(abs(x), abs(z)) > 90 and any(r.approach(x, z) for r in ROUTES):
            return 0
        if city and x > 90:
            return dragon_pit.height(x, z)
        if city and max(abs(x), abs(z)) <= lower_ward.LIMIT:
            return 0
        if not city and max(abs(x), abs(z)) <= LIMIT:
            return ground(x, z)
        if on_path(city, x, z):
            return 0
        return None

    return sample


def path_center(step):
    return round(1.45 * sin(4 * pi * step / LENGTH))


def floor(block, city):
    rng = Random(881)
    for i in range(LENGTH):
        z = start(city) + i + 0.5
        for x in range(-15, 16):
            path = abs(x - path_center(i)) <= 2
            tint = rng.choice(
                ("deb476", "d8ab70", "e5c184")
                if path
                else ("658846", "76964c", "619054")
            )
            block(x, -1, z, 1, 1, 1, tint)
            if (
                not path
                and rng.random() < 0.09
                and not (city and abs(z - north_road.FORK) < 3)
            ):
                block(x, 0, z, 0.13, 0.24, 0.13, "47713e")
                block(
                    x,
                    0.24,
                    z,
                    0.21,
                    0.1,
                    0.21,
                    rng.choice(("ffe28d", "fff6d7", "ce7176")),
                )
    for side in (-1, 1):
        for i in range(2, LENGTH, 5):
            for j in range(rng.randint(4, 8)):
                if city and abs(start(city) + i - north_road.FORK) < 11:
                    continue
                block(
                    side * (16 + j * 0.5),
                    j * 1.25,
                    start(city) + i,
                    6,
                    1.25,
                    5.1,
                    "526846" if j < 3 else "647069",
                )


def woodland(block, finish, city):
    rng = Random(118)
    for side in (-1, 1):
        for i in range(2, LENGTH - 1, 3):
            for row in range(3):
                x = side * (4.9 + 3.45 * row + rng.uniform(-0.55, 0.55))
                z = start(city) + i + rng.uniform(-0.9, 0.9)
                h = rng.uniform(4.4, 8.2)
                if (
                    bool(city) != (i < LENGTH // 2)
                    or abs(SOUTH + z - start(city) - north_road.FORK) < 5
                ):
                    continue
                block(x, 0, z, 0.68, h * 0.72, 0.68, "68422c")
                for j, tint in enumerate(("214938", "256044", "397c4b", "5c9855")):
                    w = (0.73 - j * 0.15) * h
                    block(x, h * (0.39 + j * 0.16), z, w, h * 0.19, w, tint)
                finish("tree")
    # Paired lanterns guide travelers toward each end of the trail.
    for i in (*range(0, LENGTH - 6, 14), LENGTH - 1):
        if bool(city) != (i < LENGTH // 2):
            continue
        for side in (-1, 1):
            x = path_center(i) + side * 2.7
            z = start(city) + i + 0.5
            block(x, 0, z, 0.19, 1.9, 0.19, "533a34")
            block(x, 1.9, z, 0.48, 0.16, 0.48, "332b36")
            block(x, 2.06, z, 0.34, 0.52, 0.34, "ffdb78")
            block(x, 2.58, z, 0.54, 0.16, 0.54, "332b36")
            finish("trail_lamp")
