"""Riverlands in the western hinterland, in capital coordinates."""

import itertools
from math import floor, sin
from random import Random

SITES = {"Riverrun": (-268, 56), "Harrenhal": (-156, 76)}
VILLAGES = {
    "Willowbank": (-292, 16),
    "Reedford": (-216, 78),
    "Ash Hollow": (-190, 78),
    "Cinder Row": (-130, 76),
}
ROADS = (
    ((-268, 0), (-268, 56), (-110, 56)),
    ((-156, 56), (-156, 76)),
    ((-292, 16), (-268, 16)),
    ((-216, 56), (-216, 78), (-190, 78)),
    ((-130, 56), (-130, 76)),
)
SPANS = tuple(
    (x, z, a, c) for road in ROADS for (x, z), (a, c) in itertools.pairwise(road)
)
BRIDGES = ((-268, 30, False), (-242, 56, True))
LAND = frozenset((i, j) for i in range(-31, -11) for j in range(1, 9))


def wet(x, z):
    lake = ((x + 150) / 25) ** 2 + ((z - 31) / 17) ** 2 < 1 + 0.09 * sin(x * 0.5)
    fork = abs(x + 242 - 2 * sin((z - 56) / 8)) < 4 and -246 <= x <= -236
    stream = x < -232 and abs(z - 30 - 3 * sin((x + 268) / 10)) < 4
    return lake or fork or stream


# Render and sample the same two-unit shoreline cells.
WATER = frozenset(
    (x, z) for x in range(-309, -110, 2) for z in range(11, 90, 2) if wet(x, z)
)


def water(x, z):
    return (2 * floor(x / 2) + 1, 2 * floor(z / 2) + 1) in WATER


def blocked(x, z):
    if not (-310 <= x < -110 and 10 <= z < 90 and water(x, z)):
        return False
    return not any(
        abs(x - u) <= (8 if horizontal else 2.5)
        and abs(z - v) <= (2.5 if horizontal else 8)
        for u, v, horizontal in BRIDGES
    )


def clearing(x, z):
    return (
        water(x, z)
        or any(l - 5 < x < r + 5 and s - 5 < z < n + 5 for l, s, r, n in SPANS)
        or any(abs(x - u) < 23 and abs(z - v) < 20 for u, v in SITES.values())
        or any(abs(x - u) < 12 and abs(z - v) < 11 for u, v in VILLAGES.values())
    )


def location(x, z):
    for name, (u, v) in SITES.items():
        if abs(x - u) < 20 and abs(z - v) < 18:
            return name.upper()
    for name, (u, v) in VILLAGES.items():
        if abs(x - u) < 11 and abs(z - v) < 10:
            return name.upper()
    if ((x + 150) / 29) ** 2 + ((z - 31) / 21) ** 2 < 1:
        return "GODS EYE"
    if -310 < x < -110 and 10 < z < 90:
        return "THE RIVERLANDS"


def terrain(b):
    rng = Random(531)
    for x, z in sorted(WATER):
        b(x, -0.02, z, 2, 0.016, 2, rng.choice(("347b90", "33788b", "397f92")))
        if rng.random() < 0.13:
            b(x, -0.004, z, 1.4, 0.005, 0.12, "86c5c8")
    for i, (l, s, r, n) in enumerate(SPANS):
        b(
            (l + r) / 2,
            0,
            (s + n) / 2,
            r - l + 4,
            0.005 + i * 0.001,
            n - s + 4,
            "b19966",
        )
    for x, z, horizontal in BRIDGES:
        for k in range(-7, 8, 2):
            b(
                x + k * horizontal,
                0.02,
                z + k * (not horizontal),
                2 if horizontal else 6,
                0.12,
                6 if horizontal else 2,
                "9b9a8d" if k % 4 == 1 else "868981",
            )


def banner(b, x, y, z, strong):
    if strong:
        b(x, y, z, 3, 2, 0.12, "f4f0df")
        for dx, color in zip((-0.6, 0, 0.6), ("315aa4", "b52a36", "29844c")):
            b(x + dx, y, z, 0.45, 2, 0.16, color)
    else:
        b(x, y, z, 3, 1, 0.12, "255799")
        b(x, y + 1, z, 3, 1, 0.12, "ae273b")
        for row, pixels in enumerate(
            (
                "....##.....#",
                "..#######.##",
                ".#o########.",
                "###########.",
                "..######..##",
                ".....##....#",
            )
        ):
            for col, pixel in enumerate(pixels):
                if pixel != ".":
                    b(
                        x + (col - 5.5) * 0.185,
                        y + 0.93 + (2.5 - row) * 0.185,
                        z,
                        0.186,
                        0.186,
                        0.18,
                        "193452" if pixel == "o" else "e0ebf4",
                    )


def fort(b, finish, x, z, ruin):
    stone = "433e43" if ruin else "96897c"
    trim = "27262c" if ruin else "c7bb9f"
    w, d = (17, 12) if ruin else (14, 12)
    rng = Random(629)
    for side in (-1, 1):
        for axis in (0, 1):
            if not ruin:
                gx, gz = (x + side * w, z) if axis else (x, z + side * d)
                b(gx, 5, gz, 3 if axis else 7, 3, 7 if axis else 3, stone)
                b(gx, 8, gz, 3.4 if axis else 8, 0.5, 8 if axis else 3.4, trim)
                for offset in (-3.5, 3.5):
                    a, c = (gx, gz + offset) if axis else (gx + offset, gz)
                    b(a, 0, c, 3 if axis else 1, 8, 1 if axis else 3, trim)
                finish("wall")
            # Leave gates aligned with both roads.
            for sign in (-1, 1):
                span = (d if axis else w) - 3
                offset = sign * (3 + span / 2)
                a, c = (
                    (x + side * w, z + offset) if axis else (x + offset, z + side * d)
                )
                h = rng.randint(2, 10) if ruin else 7
                b(a, 0, c, 2 if axis else span, h, span if axis else 2, stone)
                for k in range(1, span, 2):
                    delta = k - span / 2
                    b(
                        a if axis else a + delta,
                        h,
                        c + delta if axis else c,
                        1.2,
                        1.2,
                        1.2,
                        trim,
                    )
                finish("wall")
    towers = [(-w, -d, 27), (w, -d, 19), (-w, d, 36), (w, d, 31), (-6, 5, 43)]
    for i, (dx, dz, height) in enumerate(towers):
        a, c = x + dx, z + dz
        h = height if ruin else (20 if i == 4 else 12)
        size = 7 if ruin else 5
        b(a, 0, c, size, h, size, stone)
        for y in range(4, h - 1, 5):
            b(a, y, c, size + 0.3, 0.45, size + 0.3, trim)
            for side in (-1, 1):
                for shift in (-1.4, 1.4):
                    b(
                        a + shift,
                        y + 1,
                        c + side * size / 2,
                        0.65,
                        1.7,
                        0.2,
                        "17141a" if ruin else "ffcb70",
                    )
        if ruin:
            for j in range(7):
                b(
                    a + j - 3,
                    h,
                    c,
                    1,
                    rng.randint(1, 8),
                    size,
                    "242329" if j % 2 else "302d31",
                )
                b(a + j - 3, h - 5, c - size / 2, 1, rng.randint(2, 6), 0.12, "292529")
        else:
            for j in range(5):
                b(
                    a,
                    h + j,
                    c,
                    7 - j * 1.4,
                    1,
                    7 - j * 1.4,
                    "304968" if j % 2 else "3d6080",
                )
            b(a, h + 5, c, 0.18, 3, 0.18, "57372b")
            banner(b, a + 1.5, h + 6, c, False)
        finish("tower")


def buildings(b, finish):
    for x, z, horizontal in BRIDGES:
        for side in (-2.8, 2.8):
            for k in range(-7, 8, 2):
                a, c = (x + k, z + side) if horizontal else (x + side, z + k)
                b(
                    a,
                    0,
                    c,
                    2 if horizontal else 0.5,
                    1.55 if abs(k) == 7 else 0.92,
                    0.5 if horizontal else 2,
                    "777672",
                )
            finish("wall")
    for name, (x, z) in SITES.items():
        strong = name == "Harrenhal"
        fort(b, finish, x, z, strong)
        for side in (-1, 1):
            a = x + side * 6
            b(a, 0, z - 14, 0.18, 6, 0.18, "514038")
            banner(b, a + side * 1.5, 3.6, z - 14, strong)
            finish("banner")
    for name, (x, z) in VILLAGES.items():
        ruin = name in ("Ash Hollow", "Cinder Row")
        for dx, dz in ((-6, -5), (6, 5), (-6, 5), (6, -5)):
            a, c = x + dx, z + dz
            if ruin:
                b(a, 0, c, 5, 0.5, 5, "555052")
                b(a - 2, 0, c, 0.6, 2.5, 5, "423937")
                b(a, 0, c + 2, 5, 1.4, 0.6, "554947")
                b(a - 2, 0, c + 2, 1, 5, 1, "312a28")
            else:
                b(a, 0, c, 5, 3, 5, "dabc89")
                b(a, 0, c - 2.52, 1.3, 2.3, 0.12, "63402b")
                for k in range(3):
                    b(
                        a,
                        3 + k * 0.75,
                        c,
                        6 - 2 * k,
                        0.75,
                        6,
                        "934935" if dx > 0 else "735536",
                    )
                b(a + 1.8, 3, c + 1, 1, 2.6, 1, "675a50")
            finish("house")
