"""Forest, ice and inhabited roads in Winterfell's local coordinates."""

from itertools import pairwise
from math import floor, sin
from random import Random

from game.world import winter_village

CELL = 12
VILLAGES = {
    "Fir Hollow": (-96, -248),
    "Greyford": (96, -248),
    "Pinewatch": (-96, -208),
    "Elk Run": (96, -208),
    "Frostmill": (-96, -108),
    "Emberfield": (96, -108),
    "Westmere": (-96, -24),
    "Snowrest": (96, -24),
}
ROADS = (
    *(((-96, z), (0, z), (96, z)) for z in (-248, -208, -108)),
    *(((x, -248), (x, -208)) for x in (-96, 96)),
    *(((x, -108), (x, -24)) for x in (-96, 96)),
)
SEGMENTS = tuple(
    (min(x, a), min(z, b), max(x, a), max(z, b))
    for road in ROADS
    for (x, z), (a, b) in pairwise(road)
)
RESIDENTS = tuple((x + side * 3.5, z) for x, z in VILLAGES.values() for side in (-1, 1))


def tiles():
    rng = Random(724)
    for i in range(-13, 13):
        for j in range(-24, 6):
            x, z = (i + 0.5) * CELL, (j + 0.5) * CELL
            edge = 138 + 9 * sin(z / 33) + rng.uniform(-9, 9)
            if (abs(x) > edge and not (z < -240 and 100 < x < 144)) or (
                z > 48 and abs(x) > 95 + rng.uniform(-18, 28)
            ):
                continue
            if z < -264 and x < -92 + rng.uniform(-12, 16):
                continue
            yield i, j


LAND = frozenset(tiles())


def contains(x, z):
    return (floor(x / CELL), floor(z / CELL)) in LAND


def junction(z, margin=6):
    return any(abs(z - s) < margin for l, s, r, n in SEGMENTS if s == n)


def river(z):
    return round(-31 + 5 * sin(z / 16) + 2 * sin(z / 7))


ICE = tuple((river(z), z) for z in range(-287, -77, 2))


def location(x, z):
    for name, (u, v) in VILLAGES.items():
        if abs(x - u) < 18 and abs(z - v) < 16:
            return name.upper()
    if -288 < z < -77 and abs(x - river(z)) < 6:
        return "THE FROZEN FORK"
    for l, s, r, n in SEGMENTS:
        if s == n and abs(z - s) < 3 and abs(x) < 6:
            return (
                next(name.upper() for name, p in VILLAGES.items() if p == (-96, s))
                + " WEST   /   "
                + next(name.upper() for name, p in VILLAGES.items() if p == (96, s))
                + " EAST"
            )
    if contains(x, z) and max(abs(x), abs(z)) > 63 and abs(x) > 15 and z > -268:
        return "THE WOLFSWOOD"


def ground_tint(z):
    if z < -230:
        return ("667c58", "72855e", "607b57")
    if z < -168:
        return ("84988b", "9aaf9e", "8b9f95")
    return ("cedee6", "dce8ee", "d1e1ea")


def terrain(b):
    rng = Random(309)
    for i, j in sorted(LAND):
        x, z = (i + 0.5) * CELL, (j + 0.5) * CELL
        b(x, -8, z, CELL, 7.96, CELL, rng.choice(ground_tint(z)))
    for x, z in ICE:
        b(x, -0.05, z, 9, 0.04, 2, rng.choice(("79aac2", "8bb6cc", "93c0d1")))
        b(x + rng.uniform(-3, 3), -0.01, z, 1.7, 0.008, 0.12, "d6f3fc")
        for side in (-1, 1):
            b(x + side * 4.5, -0.04, z, 1, 0.036, 2, "e9f5fa")
    for l, s, r, n in SEGMENTS:
        vertical = l == r
        for t in range(0, r - l + n - s, 2):
            x, z = (l, s + t + 1) if vertical else (l + t + 1, s)
            bridge = not vertical and abs(x - river(z)) < 6
            tint = "795338" if bridge else rng.choice(("96775a", "a78b6b", "ad9276"))
            b(
                x,
                -0.05,
                z,
                4 if vertical else 2,
                0.082 if vertical else 0.07,
                2 if vertical else 4,
                tint,
            )
            if bridge:
                for offset in (-0.75, -0.25, 0.25, 0.75):
                    b(x + offset, 0.02, z, 0.46, 0.024, 4.4, "bc956a")
    for x, z in VILLAGES.values():
        b(x, -0.045, z, 24, 0.05, 11, "9f927f")
    for x, z, h in PINES:
        b(x, -0.042, z, 0.45 * h, 0.01, 0.39 * h, "526954" if z < -200 else "a5bbc5")


def pines():
    rng = Random(823)
    for i, j in sorted(LAND):
        for dx, dz in ((3, 3), (9, 9)):
            x = i * CELL + dx + rng.uniform(-2, 2)
            z = j * CELL + dz + rng.uniform(-2, 2)
            if (
                max(abs(x), abs(z)) < 66
                or abs(x) < 14
                or z < -269
                or rng.random() < 0.14
            ):
                continue
            if -288 < z < -74 and abs(x - river(z)) < 7:
                continue
            if any(l - 5 < x < r + 5 and s - 5 < z < n + 5 for l, s, r, n in SEGMENTS):
                continue
            if any(abs(x - u) < 21 and abs(z - v) < 18 for u, v in VILLAGES.values()):
                continue
            if 7 < x < 34 and abs(z + 78) < 13:
                continue
            yield x, z, rng.uniform(5.5, 12)


PINES = tuple(pines())


def buildings(b, finish):
    for z in (-248, -208, -108):
        x = river(z)
        for edge in (z - 2.2, z + 2.2):
            b(x, 0.94, edge, 12, 0.22, 0.27, "70462d")
            for dx in range(-6, 7, 3):
                b(x + dx, 0, edge, 0.4, 1.3, 0.4, "50372c")
                if abs(dx) == 6:
                    b(x + dx, 1.3, edge, 0.46, 0.56, 0.46, "ffba51")
                    b(x + dx, 1.86, edge, 0.64, 0.14, 0.64, "35363a")
            finish("fence")
    for name in ("Pinewatch", "Frostmill"):
        u, v = VILLAGES[name]
        x, z = u - 15, v + 10
        b(x, 0, z, 5, 10, 5, "76695c")
        b(x, 10, z, 6, 2, 6, "53382c")
        for side in (-1, 1):
            b(x + side * 3, 10.4, z, 0.1, 1, 4, "ffc56e")
            b(x, 10.4, z + side * 3, 4, 1, 0.1, "ffc56e")
        for k in range(4):
            b(x, 12 + k, z, 7 - 2 * k, 1, 7 - 2 * k, "d9e7ed")
        if name == "Frostmill":
            for dy in (-1, 1):
                for dz in (-1, 1):
                    for k in range(1, 10):
                        b(
                            x + 3.4,
                            8 + dy * k * 0.5,
                            z + dz * k * 0.5,
                            0.35,
                            0.62,
                            1.6 if k > 3 else 0.62,
                            "efd599" if k > 3 else "543423",
                        )
            b(x + 3.5, 7.7, z, 1, 1.3, 1.3, "452e23")
        finish("tower")
    for x, z, h in PINES:
        b(x, -0.04, z, 0.64, h * 0.6, 0.64, "493828")
        for k in range(4):
            w = h * (0.63 - 0.138 * k)
            b(
                x,
                h * (0.28 + 0.17 * k),
                z,
                w,
                h * 0.18,
                w,
                "21483d" if k % 2 else "2d594b",
            )
            if z > -206:
                b(x, h * (0.46 + 0.17 * k), z, w * 0.9, 0.14, w * 0.9, "edf7ff")
        finish("tree")
    for i, (x, z) in enumerate(VILLAGES.values()):
        for side in (-1, 1):
            for row in (-1, 1):
                lot = (x + 7 * side, z + 8 * row, 0, -row)
                winter_village.cottage(b, finish, lot, i + side + row)
        # Each hamlet has a clear cross street, a lamp and a trade or water source.
        a = x + 13 * (1 if x > 0 else -1)
        b(a, 0, z + 3, 0.3, 3, 0.3, "54372f")
        b(a, 3, z + 3, 0.69, 0.85, 0.69, "ffb03e")
        b(a, 3.85, z + 3, 0.87, 0.18, 0.87, "434455")
        finish("trail_lamp")
        if i % 3 == 0:
            for j in range(3):
                for k in range(5 - j):
                    b(a, j * 0.56, z - 5 + k * 0.58 + j * 0.28, 3, 0.54, 0.55, "815338")
            finish("logs")
        elif i % 3 == 1:
            for side in (-1, 1):
                b(a + side * 1.7, 0, z - 4, 0.23, 3, 0.23, "4e362a")
            b(a, 0, z - 4, 4, 1, 1.6, "845439")
            for j in range(9):
                b(
                    a - 2 + j * 0.5,
                    3,
                    z - 4,
                    0.5,
                    0.26,
                    3,
                    "a34932" if j % 2 else "f2ddb0",
                )
            finish("stall")
        else:
            b(a, 0, z - 4, 2.7, 0.9, 2.7, "505862")
            b(a, 0.9, z - 4, 2, 0.08, 2, "65a1b7")
            for side in (-1, 1):
                b(a + side * 1.2, 0.9, z - 4, 0.22, 2, 0.22, "554235")
            b(a, 2.9, z - 4, 3.3, 0.35, 3.3, "e0e9f1")
            finish("well")
