"""Wooded approaches between the capital, the dragon terraces and outer bridges."""

from itertools import pairwise
from math import floor, hypot, sin
from random import Random

from game.world import dragon_pit, reach, riverlands, southern
from game.world.realms import CENTER
from game.world.regions import ROUTES

LIMIT = CENTER
CELL = 10
PATHS = tuple(r.approach_path for r in ROUTES)
# Rectangles are used for both drawing and limiting tree placement.
ROADS = tuple(
    (min(x, a), min(z, b), max(x, a), max(z, b))
    for path in PATHS
    for (x, z), (a, b) in pairwise(path)
)
CLEARINGS = (
    (-212, 0),
    (0, -224),
    (184, 152),
    (184, -160),
    (264, 206),
    (264, -206),
    (155, 0),
)


def distance(x, z, road):
    l, s, r, n = road
    return hypot(max(l - x, 0, x - r), max(s - z, 0, z - n))


def patches():
    rng = Random(473)
    for i in range(-32, 32):
        for j in range(-32, 32):
            x, z = CELL * (i + 0.5), CELL * (j + 0.5)
            if max(abs(x), abs(z)) < 90:
                continue
            if abs(x) < 42 and z > 0 or x < 0 and z >= 95:
                continue
            # Leave the northern pass, existing camps and outer bridges intact.
            if max(abs(x), abs(z)) >= 310 or (
                abs(x) < 110 and abs(z) < 160 and abs(x) > 35
            ):
                continue
            if x > dragon_pit.CENTER - 25 and abs(z) < 30:
                continue
            gap = min(distance(x, z, road) for road in ROADS)
            if x > 110 and x < dragon_pit.CENTER - 20:
                gap = min(gap, abs(z))
            basin = hypot((x - 215) / 92, (abs(z) - 123) / 83)
            coast = 33 + 8 * sin((x + z) / 24) + rng.uniform(-7, 8)
            if gap < coast or basin < rng.uniform(0.89, 1.09):
                yield i, j


# The western forests reach the north road across the whole valley.
BASE = frozenset(patches()) | {(i, j) for i in range(-24, -9) for j in range(10)}


TILES = BASE | riverlands.LAND | reach.LAND


def woodland_ground(x, z):
    if (x // 10, z // 10) in southern.LAND or southern.island(x, z):
        return True
    if reach.dock(x, z):
        return True
    if riverlands.blocked(x, z):
        return False
    if (floor(x / CELL), floor(z / CELL)) in TILES:
        return True
    # The last few paces on each coast meet the first plank of its bridge.
    return any(l - 3 <= x <= r + 3 and s - 3 <= z <= n + 3 for l, s, r, n in ROADS)


def terrain(b):
    rng = Random(783)
    for i, j in sorted(BASE) + sorted(TILES - BASE):
        x, z = CELL * (i + 0.5), CELL * (j + 0.5)
        colors = (
            ("567446", "617e50", "507047") if z > 0 else ("69683e", "7a764d", "62683e")
        )
        if x < 0:
            colors = ("69704a", "7e784e", "8b804e")
        if (i, j) in riverlands.LAND:
            colors = (
                ("577b46", "69904f", "638349")
                if x < -180
                else ("686946", "777449", "716b47")
            )
        if (i, j) in reach.LAND:
            colors = (
                ("799b49", "8eae57", "76994c")
                if z > -235
                else ("90896b", "827d60", "94896d")
            )
        b(x, -8, z, CELL, 7.98, CELL, rng.choice(colors))
    # Broken shadows and grass tufts beneath the canopies.
    for x, z, h in TREES:
        shade = "3b593a" if z > 0 else "555336"
        b(x, -0.021, z, h * 0.46, 0.008, h * 0.42, shade)
        b(x + 0.4, -0.021, z + 0.2, h * 0.59, 0.009, h * 0.24, shade)
        for _ in range(3):
            b(
                x + rng.uniform(-2, 2),
                -0.02,
                z + rng.uniform(-2, 2),
                0.36,
                rng.uniform(0.2, 0.55),
                0.36,
                "809751" if z > 0 else "b59a51",
            )
    for index, (l, s, r, n) in enumerate(ROADS):
        horizontal = l != r
        for step in range(0, r - l + n - s, 2):
            x, z = (l + step + 1, s) if horizontal else (l, s + step + 1)
            if max(abs(x), abs(z)) < 90:
                continue
            top = 0.025 + index * 0.002
            b(
                x,
                -8,
                z,
                2 if horizontal else 6,
                8 + top,
                6 if horizontal else 2,
                rng.choice(("aa8254", "b79360", "ac8b56")),
            )
            for side in (-1, 1):
                b(
                    x if horizontal else x + side * 1.35,
                    top,
                    z + side * 1.35 if horizontal else z,
                    2 if horizontal else 0.38,
                    0.006,
                    0.38 if horizontal else 2,
                    "937249",
                )


def trees():
    rng = Random(614)
    for i, j in sorted(BASE) + sorted(TILES - BASE):
        x, z = (
            CELL * (i + 0.5) + rng.uniform(-3, 3),
            CELL * (j + 0.5) + rng.uniform(-3, 3),
        )
        if min(distance(x, z, path) for path in ROADS) < 6 or min(abs(x), abs(z)) < 9:
            continue
        if min(abs(abs(x) - 110), abs(abs(z) - 110)) < 5 or any(
            hypot(x - a, z - c) < 14 for a, c in CLEARINGS
        ):
            continue
        if x > dragon_pit.CENTER - 26 and abs(z) < 28 or rng.random() < 0.13:
            continue
        yield x, z, rng.uniform(7, 14)


TREES = tuple(
    (x, z, h)
    for x, z, h in trees()
    if not riverlands.clearing(x, z) and not reach.clearing(x, z)
)


def groves(b, finish):
    for x, z, h in TREES:
        b(x, -0.02, z, 0.76, h * 0.68, 0.76, "543c2d")
        pine = z > 0 or (x // 10, z // 10) in reach.LAND
        shades = (
            ("214438", "2e5945", "3d7351", "60835a")
            if pine
            else ("504a2e", "73612d", "946733", "be8b42")
        )
        for k, tint in enumerate(shades):
            width = h * ((0.68 - 0.145 * k) if pine else (0.62, 0.81, 0.68, 0.44)[k])
            b(x, h * (0.31 + 0.17 * k), z, width, h * 0.18, width, tint)
        finish("tree")
