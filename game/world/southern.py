"""Southern desert roads and the Iron Islands, in mainland coordinates."""

from itertools import pairwise
from math import hypot, pi, sin
from random import Random

SITES = {"Sunspear": (-124, -386), "Pyke": (-350, -158)}
VILLAGES = {"Amber Wells": (-178, -280), "Saltwind Oasis": (-124, -326)}
ISLES = ((-302, 12), (-350, 16), (-390, 11))
BRIDGES = ((-290, -270), (-334, -314), (-379, -366))
ROADS = (
    (
        (-210, -228),
        (-210, -280),
        (-178, -280),
        (-178, -350),
        (-124, -350),
        SITES["Sunspear"],
    ),
    ((-178, -326), VILLAGES["Saltwind Oasis"]),
    ((-210, -158), (-390, -158)),
)
SPANS = tuple(
    (min(x, u), min(z, v), max(x, u), max(z, v))
    for path in ROADS
    for (x, z), (u, v) in pairwise(path)
)
LAND = frozenset(
    (i, j)
    for i in range(-24, -5)
    for j in range(-42, -24)
    if hypot((i + 15) / 9, (j + 34) / 8.6) < 1 + 0.06 * sin(i * 3 + j)
    or (-23 <= i <= -17 and j >= -31)
    or (-16 <= i <= -10 and -41 <= j <= -32)
)


def island(x, z):
    if abs(z + 158) > 16 or not -401 <= x <= -270:
        return False
    return abs(z + 158) <= 2 or any(
        max(abs(x - u), abs(z + 158)) <= r for u, r in ISLES
    )


def location(x, z):
    if -401 <= x <= -270 and island(x, z):
        return "IRON ISLANDS   /   PYKE"
    if (x // 10, z // 10) in LAND:
        for name, (a, c) in (SITES | VILLAGES).items():
            if max(abs(x - a), abs(z - c)) < 22:
                return name.upper()
        return "DORNE"


def terrain(b):
    rng = Random(931)
    for i, j in sorted(LAND):
        x, z = i * 10 + 5, j * 10 + 5
        b(x, -8, z, 10, 7.98, 10, rng.choice(("d5a360", "e0b16c", "e5b775")))
        if rng.random() < 0.48:
            b(x, -0.02, z, 7, 0.045, 0.45, "f6ce86")
    for l, s, r, n in SPANS:
        l = max(l, -270)
        b(
            (l + r) / 2,
            0.03,
            (s + n) / 2,
            r - l + 4,
            0.015,
            n - s + 4,
            "bf884b" if s < -200 else "ae956b",
        )
    for x, r in ISLES:
        b(x, -9, -158, 2 * r, 9, 2 * r, "545765")
        for side in (-1, 1):
            for axis in (0, 1):
                for k in range(-r + 1, r, 2):
                    dx, dz = (side * r, k) if axis else (k, side * r)
                    b(x + dx, -8, -158 + dz, 2, rng.uniform(4, 7.8), 2, "393c48")
                    for j in range(2):
                        f = 1 + rng.uniform(2, 7) / r
                        b(
                            x + dx * f,
                            -7.97,
                            -158 + dz * f,
                            1 if axis else 3,
                            0.16,
                            3 if axis else 1,
                            rng.choice(("82b7bc", "d6edf0", "467c94")),
                        )
    for l, r in BRIDGES:
        for k in range(l, r):
            b(k + 0.5, -0.23, -158, 0.92, 0.26, 4.4, "986542" if k % 2 else "745038")


def bridges(b, finish):
    for l, r in BRIDGES:
        for z in (-160, -156):
            for x in (l, r):
                b(x, 0, z, 0.6, 3, 0.6, "4a3329")
            for k in range(l, r):
                h = 2.7 - 1.5 * sin((k + 0.5 - l) * pi / (r - l))
                b(k + 0.5, h, z, 1.1, 0.24, 0.2, "c39b63")
                if (k - l) % 2 == 0:
                    b(k + 0.5, 0, z, 0.14, h, 0.14, "b88a50")
            finish("fence")
    for x, r in ISLES:
        for side in (-1, 1):
            a, c = x + side * (r - 5), -158 + side * (r - 5)
            h = 28 if r == 16 else r + 3
            b(a, 0, c, 8, h, 8, "414453")
            for y in range(3, h, 5):
                b(a, y, c, 8.4, 0.6, 8.4, "272d39")
                for dx in (-2, 0, 2):
                    b(a + dx, y - 2, c - 4, 0.65, 1.5, 0.2, "f0a64b")
            b(a, h, c, 9, 1, 9, "686c74")
            for d in (-4, 4):
                for offset in range(-4, 5, 2):
                    b(a + offset, h + 1, c + d, 1.2, 1.6, 1, "474955")
                    b(a + d, h + 1, c + offset, 1, 1.6, 1.2, "474955")
            finish("tower")
            b(x, 0, c, 2 * r - 3, 5, 2, "545762")
            for offset in range(3 - r, r - 2, 3):
                if abs(x + offset - a) > 4:
                    b(x + offset, 5, c, 1.6, 1.3, 2, "646778")
            finish("wall")
        if r == 16:
            b(x, 0, -151, 12, 12, 7, "505261")
            for k in range(4):
                b(x, 12 + k, -151, 14, 1, 8 - 2 * k, "292d39")
            for dx in range(-4, 5, 2):
                b(x + dx, 6, -154.5, 0.8, 3, 0.2, "ffbb62")
            finish("keep")


def palm(b, finish, x, z):
    b(x, 0, z, 0.75, 7, 0.75, "855133")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(3):
            b(
                x + dx * (k + 1),
                7.5 - 0.32 * k * k,
                z + dz * (k + 1),
                1.6,
                0.5,
                1.6,
                "438144" if k else "76a447",
            )
    finish("tree")


def buildings(b, finish):
    bridges(b, finish)
    rng = Random(111)
    # The caravan road runs between layered sandstone cliffs.
    for side in (-1, 1):
        for z in range(-342, -291, 7):
            if side == 1 and abs(z + 326) < 9:
                continue
            x = -178 + side * rng.randint(15, 20)
            for k in range(rng.randint(4, 8)):
                b(
                    x + side * k * 0.5,
                    k * 3,
                    z,
                    13 - k,
                    3,
                    9 - k * 0.45,
                    ("a34f33", "cd7540", "e09758")[k % 3],
                )
            finish("rock")
    for x, z in VILLAGES.values():
        for side in (-1, 1):
            for row in (-1, 1):
                a, c = x + side * 9, z + row * 9
                b(a, 0, c, 8, 5, 7, "e0ad71")
                b(a, 5, c, 8.5, 0.7, 7.5, "b55c36")
                b(a, 0, c - 3.6, 2, 3, 0.2, "644032")
                b(a, 3, c - 4, 5, 0.25, 2, "af3831")
                finish("house")
                palm(b, finish, x + side * 15, z + row * 5)
        b(x + 6, 0, z, 3, 0.8, 3, "a06b44")
        b(x + 6, 0.8, z, 2.6, 0.05, 2.6, "399fbb")
        finish("well")
    x, z = SITES["Sunspear"]
    for side in (-1, 1):
        for row in (-1, 1):
            a, c = x + side * 18, z + row * 16
            b(a, 0, c, 7, 14, 7, "ce7445")
            for k in range(6):
                b(a, 14 + k, c, 8 - k, 1, 8 - k, "25908a")
            b(a, 20, c, 0.45, 3, 0.45, "ffb736")
            finish("tower")
            b(a, 0, z + row * 9, 2, 7, 14, "d89151")
            finish("wall")
            b(x + side * 11, 0, c, 14, 7, 2, "e4a463")
            finish("wall")
            palm(b, finish, x + side * 10, z + row * 8)
    b(x, 0, z - 8, 12, 19, 10, "e1a567")
    for y in (5, 10, 15):
        b(x, y, z - 8, 13, 0.7, 11, "a74d33")
        for dx in range(-4, 5, 2):
            b(x + dx, y - 3, z - 3, 0.9, 2.5, 0.25, "683e39")
    for k in range(8):
        b(
            x,
            19 + k,
            z - 8,
            14 - k * 1.5,
            1,
            14 - k * 1.5,
            "e5a327" if k % 2 else "ffcc53",
        )
    b(x, 27, z - 8, 0.6, 6, 0.6, "903729")
    finish("tower")
