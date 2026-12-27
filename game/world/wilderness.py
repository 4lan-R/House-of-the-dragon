"""Forested passes, dry coastal trails and unmarked clearings in world coordinates."""

from math import hypot
from random import Random

from game.world.frontier import CAMPS, CLEARINGS, HIDEOUTS, PATHS, TRACK
from game.world.strongholds import fire

# Across the pine valley and down the southern salt flats.
RIVERS = ((48, 136, 44, False), (81, -154, 34, True))
RUINS = ((88, 126), (-136, -118))
WOODS = ((49, 116, 108, 166), (-154, -156, -85, -115), (46, -151, 105, -117))


def channel(x, z):
    for a, c, length, vertical in RIVERS:
        along, across = (z - c, x - a) if vertical else (x - a, z - c)
        if 0 <= along < length and abs(across) <= 3:
            return True
    return False


def terrain(b):
    rng = Random(813)
    for l, s, r, n in WOODS:
        for x in range(l, r, 4):
            for z in range(s, n, 4):
                if any(channel(x + i, z + j) for i in range(4) for j in range(4)):
                    continue
                palette = (
                    ("315942", "43684b", "507150")
                    if z > 0
                    else ("816246", "90694c", "967753")
                )
                b(x + 1.5, -8, z + 1.5, 4, 7.82, 4, rng.choice(palette))
    # One surface per path cell keeps road edges stable at grazing angles.
    for x, z in sorted(PATHS):
        if channel(x, z):
            b(x, -0.75, z, 1, 0.78, 1, rng.choice(("859092", "969994", "717f83")))
        else:
            tint = (
                "986d47"
                if (x, z) in CLEARINGS
                else ("bc996c" if (x, z) in TRACK else "90784e")
            )
            b(x, -8, z, 1, 8.025, 1, tint)
    for river in RIVERS:
        draw_river(b, rng, *river)
    for x, z in RUINS:
        b(x, -8, z, 9, 7.95, 9, "696752")


def draw_river(b, rng, x, z, length, vertical):
    """Use distance downstream and across the channel for either orientation."""

    def point(along, across):
        if vertical:
            return x + across, z + along
        return x + along, z + across

    def place(u, y, v, w, h, d, tint):
        a, c = point(u, v)
        if vertical:
            w, d = d, w
        b(a, y, c, w, h, d, tint)

    place((length - 1) / 2, -7.99, 0, length, 6.68, 7, "258399")
    for u in range(length):
        place(u, -1.31, rng.randint(-3, 3), 0.86, 0.03, 0.23, "a1dfe0")
        for side in (-1, 1):
            place(u, -8, side * 4.45, 1, 7.73, 1.9, "43555a")
    for i in range(6):
        place(
            -2 - i * 0.5,
            -8,
            0,
            4,
            10 + i * 1.55,
            13 - i,
            "53616a" if i % 2 else "404a53",
        )
    for i in range(-2, 3):
        place(
            0.38,
            -1.3,
            i,
            1,
            10.9 - abs(i) * 0.46,
            1,
            "70cde3" if i % 2 else "c6eff2",
        )
        place(1.1, -1.31, i, 2.3, 0.4, 1, "edfcff")
        place(-1.2, 9.48 - abs(i) * 0.46, i, 3.9, 0.16, 1, "77c6dc")
    # Set parapets at the boundary of the actual diagonal or straight deck.
    for u in range(1, length - 1):
        for v in range(-3, 4):
            if point(u, v) not in PATHS:
                continue
            for side in (-1, 1):
                if point(u + side, v) not in PATHS:
                    place(u + side * 0.39, 0.03, v, 0.22, 0.62, 1, "4b5664")
                    place(u + side * 0.39, 0.65, v, 0.27, 0.12, 1, "a6afb5")
                    if v % 3 == 0:
                        place(u + side * 0.39, -1.4, v, 0.44, 2.44, 0.53, "65717e")
    for i in range(5):
        place(length - 0.4 + i * 0.64, -8, 0, 1, 6.7 - i * 1.31, 7, "7bcbd5")


def woodland(b, finish, rng):
    for l, s, r, n in WOODS:
        for x in range(l + 2, r - 1, 4):
            for z in range(s + 2, n - 1, 4):
                a, c = x + rng.uniform(-1, 1), z + rng.uniform(-1, 1)
                if (
                    rng.random() < 0.25
                    or channel(a, c)
                    or any(hypot(a - u, c - v) < 10 for u, v in CAMPS.values())
                    or any(hypot(a - u, c - v) < 6 for u, v in RUINS)
                    or any(
                        (round(a) + i, round(c) + j) in PATHS
                        for i in range(-2, 3)
                        for j in range(-2, 3)
                    )
                ):
                    continue
                h = rng.uniform(4, 11) if z > 0 else rng.uniform(3, 7)
                b(a, -2, c, 0.72, h * 0.8 + 2, 0.72, "513a33")
                for i in range(3):
                    w = (4.2 - i * 1.05) * min(1, h / 6)
                    b(
                        a,
                        h * (0.28 + i * 0.22),
                        c,
                        w,
                        h * 0.29,
                        w,
                        ("173b38", "215244", "3a6951")[i]
                        if z > 0
                        else ("4e5135", "666736", "908042")[i],
                    )
                finish("pine")


def landmarks(b, finish):
    rng = Random(973)
    woodland(b, finish, rng)
    for x, z in RUINS:
        for i in range(7):
            for side in (-1, 1):
                b(
                    x + side * 3,
                    -0.1,
                    z + i - 3,
                    1,
                    6 + rng.randrange(6),
                    1,
                    "535361" if i % 2 else "64626b",
                )
        b(x, -0.1, z - 3, 5, 1.45, 1, "575763")
        for i in range(4):
            b(x, 6 + i * 0.48, z + 3, 6 - i, 0.49, 1, "696670")
        finish("ruin")
    for x, z in HIDEOUTS:
        for side in (-1, 1):
            for i in range(5):
                b(
                    x + side * 4,
                    i * 0.54,
                    z + (2 if z > 0 else -2),
                    3.8 - i * 0.7,
                    0.55,
                    4,
                    "813735" if i % 2 else "a84c39",
                )
            b(
                x + side * 4,
                0,
                z + (-0.05 if z > 0 else 0.05),
                1.23,
                1.41,
                0.12,
                "342732",
            )
        fire(b, x, 0, z + (2 if z > 0 else -3))
        finish("hideout")


def landmark_name(x, z):
    if any(hypot(x - u, z - v) < 8 for u, v in HIDEOUTS):
        return "BANDIT CAMP"
    if any(hypot(x - u, z - v) < 6 for u, v in RUINS):
        return "ABANDONED WATCHTOWER"
    if channel(x, z):
        return "PINE FALLS" if z > 0 else "SALTWIND RIVER"
