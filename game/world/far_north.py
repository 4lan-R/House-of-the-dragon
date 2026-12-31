"""The northern pass, watch garrison and frozen wilderness, local to Winterfell."""

from itertools import pairwise
from random import Random

WALL = 168
END = 300
CASTLE = (0, 140)
RUINS = ((-60, 216), (48, 252))
CAMPS = {"Frostpine": (48, 216), "Stone Hollow": (-48, 252)}
ROADS = (
    ((0, 42), CASTLE, (0, 252)),
    (RUINS[0], CAMPS["Frostpine"]),
    (CAMPS["Stone Hollow"], RUINS[1]),
)
SPANS = tuple(
    (min(x, u), min(z, v), max(x, u), max(z, v))
    for path in ROADS
    for (x, z), (u, v) in pairwise(path)
)
LAND = frozenset(
    (i, j)
    for j in range(6, END // 12)
    for i in range(-10, 10)
    if abs(i + 0.5) < (8 if j < 9 else 10) and (j < 23 or abs(i + 0.5) < 9)
)
PEAKS = tuple(
    (x, 280 + 5 * (i % 2), 26 + (i * 11) % 23) for i, x in enumerate(range(-90, 91, 20))
) + tuple((s * 96, z, 23 + z % 19) for s in (-1, 1) for z in (199, 217, 235, 253))


def location(x, z):
    if z < 64:
        return None
    if abs(z - WALL) < 10:
        return "THE WALL"
    if abs(x) < 40 and 112 < z < WALL:
        return "CASTLE BLACK"
    for name, (u, v) in CAMPS.items():
        if abs(x - u) < 20 and abs(z - v) < 15:
            return "BEYOND THE WALL   /   " + name.upper()
    if any(abs(x - u) < 16 and abs(z - v) < 15 for u, v in RUINS):
        return "BEYOND THE WALL   /   ABANDONED VILLAGE"
    return "BEYOND THE WALL" if z > WALL else "THE KINGSROAD   /   CASTLE BLACK NORTH"


def grove():
    rng = Random(719)
    for i, j in sorted(LAND):
        for k in range(3 if j >= 15 else 2):
            x, z = 12 * i + 2 + 4 * k + rng.uniform(-1, 1), 12 * j + rng.uniform(1, 11)
            if abs(z - WALL) < 13 or (abs(x) < 42 and 106 < z < WALL):
                continue
            if any(l - 5 < x < r + 5 and s - 5 < z < n + 5 for l, s, r, n in SPANS):
                continue
            if any(abs(x - u) < 16 and abs(z - v) < 15 for u, v in RUINS):
                continue
            if any(abs(x - u) < 24 and abs(z - v) < 16 for u, v in CAMPS.values()):
                continue
            if z > 266 or (z > 182 and abs(x) > 81):
                continue
            yield x, z, rng.uniform(6, 14)


PINES = tuple(grove())


def terrain(b):
    rng = Random(432)
    for i, j in sorted(LAND):
        b(
            i * 12 + 6,
            -9,
            j * 12 + 6,
            12,
            8.97,
            12,
            rng.choice(("c1d8e5", "e2f0ff", "d1e4ee")),
        )
    for l, s, r, n in SPANS:
        for k in range(0, r - l + n - s, 2):
            x, z = (l, s + k + 1) if l == r else (l + k + 1, s)
            w = 5 if z < WALL else 3
            b(
                x,
                0,
                z,
                w if l == r else 2,
                0.04 if l == r else 0.05,
                2 if l == r else w,
                rng.choice(("877775", "a79589")) if z < WALL else "a5bdcc",
            )


def ice(b, finish):
    rng = Random(812)
    for x in range(-116, 120, 8):
        bottom = 9 if abs(x) == 4 else 0
        for y in range(bottom, 42, 3):
            depth = 16 - y * 0.15 + rng.random()
            b(
                x,
                y,
                WALL,
                8,
                3,
                depth,
                rng.choice(("80bad5", "8ac9e1", "a1d7eb", "9bd0e8")),
            )
        b(x, 42, WALL, 8, 1, 12, "edfaff")
        for side in (-1, 1):
            b(x, 43, WALL + side * 5, 8, 1.6, 1, "c2e5fa")
            for k in (-3, -1, 1, 3):
                h = rng.uniform(3, 11)
                b(x + k, 42 - h, WALL + side * 5.8, 1.6, h, 1.5, "d4f4ff")
        finish("ice_wall")


def buildings(b, finish):
    from game.world.winterfell import longhouse, torch, tower

    ice(b, finish)
    # Reinforce the tunnel mouths, leaving the central road open.
    for z in (WALL - 8, WALL + 8):
        for side in (-1, 1):
            b(side * 7, 0, z, 2, 9, 2.5, "303948")
            for y in (1, 5, 8):
                b(side * 7, y, z, 2.4, 0.45, 2.9, "65778b")
            for k in range(3):
                b(side * (5.5 - k), 6 + k, z, 1.2, 3 - k, 2, "454e5c")
        b(0, 9, z, 17, 1.4, 3, "303948")
        b(0, 10.4, z, 18, 0.55, 3.5, "edfaff")
        for x in range(-5, 6):
            b(x, 8, z, 0.28, 1, 0.4, "1d2632")
        finish("arch")
    for side in (-1, 1):
        for z in (121, 151):
            tower(b, finish, side * 32, z, 21)
        for z in (125, 146):
            longhouse(b, finish, side * 17, z, 14, 12, 6)
        for z in (115, 136, 157, 166, 176):
            torch(b, finish, side * 4, z)
        for x in range(6, 32, 2):
            b(side * x, 0, 116, 1.85, 4, 1, "493d39")
            b(side * x, 4, 116, 1.85, 0.28, 1, "e7f5ff")
        finish("palisade")
        for z in (135, 139):
            b(side * 28, 0, z, 6, 1.2, 1, "5a3d30")
            for k in range(-2, 3):
                b(side * 28 + k, 1, z, 0.14, 2, 0.14, "362d28")
                b(side * 28 + k, 3, z, 0.35, 0.6, 0.35, "8b9ca9")
            finish("rack")
    for x, z, h in PEAKS:
        for k in range(10):
            w = 24 - 2.3 * k
            b(
                x + k * 0.35,
                k * h / 10,
                z,
                w,
                h / 10,
                w,
                "effaff" if k > 5 else ("62778e" if k % 2 else "71869b"),
            )
        finish("mountain")
    for u, v in CAMPS.values():
        for dx in (-13, 0, 13):
            for dz in (-10, 10):
                x, z = u + dx, v + dz
                b(x, 0, z, 7, 2.5, 6, "72513b")
                for k in range(5):
                    w = 9 - k * 1.65
                    b(x, 2.5 + k * 0.7, z, w, 0.7, w, "d0e3ef" if k > 2 else "956f4b")
                b(x, 0, z - (3.1 if dz > 0 else -3.1), 2, 2.3, 0.3, "291e1c")
                b(x, 6, z, 0.4, 1, 0.4, "513927")
                finish("hut")
        for dx in (-9, 9):
            x, z = u + dx, v + 4
            b(x, 0, z, 2.6, 0.4, 2.6, "524942")
            for k, tint in enumerate(("c74917", "ff891f", "ffcf4b")):
                b(x, 0.4 + k * 0.5, z, 1.8 - 0.55 * k, 0.55, 1.8 - 0.55 * k, tint)
            finish("fire")
    for u, v in RUINS:
        for dx, dz in ((-8, -7), (-8, 7), (8, -7), (8, 7)):
            x, z = u + dx, v + dz
            b(x, 0, z, 8, 0.4, 7, "657583")
            b(x, 0, z + 3, 8, 3, 1, "574a47")
            b(x, 3, z + 3, 8, 0.45, 1.3, "eefaff")
            b(x - 3, 0, z, 1, 2, 6, "4a4040")
            b(x + 2, 0, z + 2, 1.7, 6, 1.7, "475363")
            for k in range(3 if dx > 0 else 1):
                b(x - 2 + k, 2 + k * 0.65, z, 1.1, 0.55, 6 - k, "b9cedb")
            finish("ruin")
    for x, z, h in PINES:
        b(x, 0, z, 0.65, h * 0.55, 0.65, "42393a")
        for k in range(3):
            w = h * (0.57 - 0.19 * k)
            b(x, h * (0.3 + 0.22 * k), z, w, h * 0.2, w, "264853")
            b(x, h * (0.5 + 0.22 * k), z, w * 0.92, 0.35, w * 0.92, "e0f5ff")
        finish("tree")
