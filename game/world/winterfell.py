"""Northern stronghold with an ice moat and a walkable great hall."""

from random import Random

from game.core.data import load_data
from game.world import (
    far_north,
    north_road,
    northern_court,
    northlands,
    weather,
    winter_village,
)

precipitation = weather.SNOW
CONFIG = load_data("worlds/winterfell.json")
NAME = CONFIG["NAME"]
UNIFORM = CONFIG["UNIFORM"]
LIMIT = CONFIG["LIMIT"]
SPAWN = tuple(CONFIG["SPAWN"])
ATLAS = tuple(CONFIG["ATLAS"])
CAPTION = tuple(CONFIG["CAPTION"])
SKY = CONFIG["SKY"]
FOG = tuple(CONFIG["FOG"])
GUARD_POSTS = tuple(map(tuple, CONFIG["GUARD_POSTS"]))
SNOW = "edf7ff"
SLATE = "35455b"
STONE = "777f8d"
WOOD = "54382c"
DARK = "495568"
FIRE = "ff992d"


def ground(x, z):
    return (
        0
        if max(abs(x), abs(z)) <= LIMIT
        or (x // 12, z // 12) in far_north.LAND
        or northlands.contains(x, z)
        or north_road.contains(x, z, True)
        else None
    )


def paving(b):
    northlands.terrain(b)
    far_north.terrain(b)
    # Carry the snowfield down to the water with broken courses of slate.
    banks = Random(218)
    b(0, -9, 0, 123.9, 8.65, 123.9, "5b6572")
    for side in (-1, 1):
        for along in range(-60, 61, 4):
            for axis in (0, 1):
                if axis == 0 and side < 0 and abs(along) < 12:
                    continue
                for row in range(3):
                    width = banks.uniform(2, 4) + row * 1.7
                    y = -0.36 - row * 2.85 - banks.random() * 0.65
                    radius = side * (61 + width / 2)
                    x, z = (radius, along) if axis else (along, radius)
                    w, d = (width, 4) if axis else (4, width)
                    b(
                        x,
                        y - 3.6,
                        z,
                        w,
                        3.6,
                        d,
                        banks.choice(("526073", "6a7787", "738092")),
                    )
                    if row == 0:
                        b(x, y, z, w, 0.18, d, SNOW)
    rng = Random(835)
    for x in range(-61, 62, 2):
        for z in range(-61, 62, 2):
            r = max(abs(x), abs(z))
            if 26 < r < 34:
                tint = rng.choice(("91c3dc", "a3d4e6", "99cce4"))
            elif r < 22:
                tint = rng.choice(("aab5c3", "b7c2cf", "c7d0da"))
            else:
                tint = rng.choice((SNOW, "e4effb", "dceaf6", "e6f2ff"))
            if winter_village.on_road(x, z):
                tint = ("958880", "a79786", "90847b")[(x // 2 + z * z // 4) % 3]
            b(x, -0.35, z, 2, 0.35, 2, tint)
            if 26 < r < 34 and rng.random() < 0.28:
                b(x, 0, z, 1.3, 0.012, 0.075, SNOW)
                b(x + 0.52, 0, z + 0.25, 0.08, 0.012, 0.5, SNOW)
    for z in range(-61, 21):
        bridge = -34 <= z < -26
        for x in range(-2, 3):
            b(
                x,
                0,
                -61.25 if z == -61 else z,
                1,
                0.025,
                1.5 if z == -61 else 0.96 if bridge else 1,
                rng.choice(("765347", "936c53"))
                if bridge
                else rng.choice(("8894a1", "929eae", "a5afba")),
            )
    # The central runner leads from the doors to the hearth.
    for i in range(16):
        b(
            -5.625 + i * 0.75,
            0,
            14,
            0.746,
            0.045,
            11.6,
            ("634538", "74513f", "825c49")[i % 3],
        )
    b(0, 0.045, 13.1, 3.85, 0.02, 10, "1e3f63")
    for s in (-1, 1):
        for x in (1.52, 1.78):
            b(x * s, 0.065, 13.1, 0.068, 0.012, 10, "ebc476")
        for i in range(19):
            b(
                s * (1.63 + 0.05 * (-1) ** i),
                0.065,
                8.5 + 0.51 * i,
                0.1,
                0.012,
                0.18,
                "f4e2bd",
            )
    for s in (-1, 1):
        for i in range(15):
            h = rng.randrange(6, 22)
            for j in range(6):
                b(
                    s * (68 + j),
                    j * h / 6,
                    i * 10 - 70,
                    14 - 2 * j,
                    h / 6,
                    14 - 2 * j,
                    SNOW if j > 3 else "8c9db4",
                )


def torch(b, finish, x, z):
    b(x, 0, z, 0.45, 1.6, 0.45, DARK)
    b(x, 1.55, z, 0.73, 0.23, 0.73, "382c32")
    b(x, 1.78, z, 0.56, 0.4, 0.56, FIRE)
    b(x, 2.18, z, 0.32, 0.39, 0.32, "ffe08a")
    b(x - 0.09, 2.57, z, 0.15, 0.21, 0.15, FIRE)
    finish("brazier")


def tower(b, finish, x, z, h):
    for y, w, height, tint in (
        (0, 5.7, 1, DARK),
        (1, 5, h - 1, STONE),
        (h - 1, 5.45, 0.36, DARK),
        (h, 5.65, 0.38, SLATE),
    ):
        b(x, y, z, w, height, w, tint)
    for s in (-1, 1):
        for y in (3, h - 2.8):
            for offset in (-0.95, 0.95):
                tint = FIRE if y == 3 else "ffc568"
                b(x + offset, y, z + s * 2.51, 0.35, 1.22, 0.08, tint)
                b(x + s * 2.51, y, z + offset, 0.08, 1.22, 0.35, tint)
    for i in range(8):
        w = 6 - i * 0.73
        b(x, h + 0.38 + 0.57 * i, z, w, 0.57, w, SLATE if i % 2 else "405674")
        b(x, h + 0.84 + 0.57 * i, z, w + 0.04, 0.12, w + 0.04, SNOW)
    b(x, h + 4.95, z, 0.16, 2.3, 0.16, DARK)
    b(x + 1, h + 6, z, 2, 1, 0.13, "284978")
    b(x + 1, h + 6.8, z, 2, 0.22, 0.15, SNOW)
    finish("tower")


def banner(b, x, z, y):
    b(x, y, z, 2.2, 3.6, 0.13, "254671")
    b(x, y + 3.6, z, 2.6, 0.15, 0.19, "c7d2dd")
    for j, row in enumerate(
        ("#.....#", "##...##", "#######", "#.###.#", ".#####.", "..###..", "...#...")
    ):
        for i, c in enumerate(row):
            if c == "#":
                b(
                    x + (i - 3) * 0.26,
                    y + 2.6 - j * 0.28,
                    z - 0.1,
                    0.26,
                    0.28,
                    0.08,
                    SNOW,
                )


def longhouse(b, finish, x, z, w, d, h):
    for side in (-1, 1):
        b(x + side * (w / 2 - 0.3), 0, z, 0.6, h, d, STONE)
        b(x + side * (w / 4 + 1), 0, z - d / 2, w / 2 - 2, h, 0.65, STONE)
        banner(b, x + side * (w / 4 + 1), z - d / 2 - 0.37, h - 4)
        for offset in range(-3, 4, 3):
            b(x + side * (w / 2 + 0.02), 2, z + offset, 0.1, 1.6, 0.75, FIRE)
    b(x, 0, z + d / 2, w, h, 0.6, DARK)
    b(x, 4, z - d / 2, 4, h - 4, 0.65, DARK)
    for i in range(8):
        width = (w + 1) * (1 - i / 8)
        b(x, h + i * 0.49, z, width, 0.49, d + 1, SLATE)
        b(x, h + 0.37 + i * 0.49, z, width + 0.02, 0.13, d + 1.04, SNOW)
    b(x + w * 0.3, h, z + 2, 1, 4, 1, DARK)
    b(x + w * 0.3, h + 4, z + 2, 1.3, 0.2, 1.3, SNOW)
    finish("northern_hall")
    if x == 0:
        return
    for s in (-1, 1):
        b(x + s * w * 0.28, 0, z, 0.76, 0.54, d * 0.55, "664435")
        finish("bench")


def hall_details(b, finish):
    northern_court.seats(b, finish)
    for s in (-1, 1):
        for z in (9, 14, 18):
            b(s * 5.8, 0, z, 0.55, 9, 0.58, "503225")
            for y in (0.35, 3.6, 6.4):
                b(s * 5.8, y, z, 0.63, 0.18, 0.65, "bf904f")
            for i in range(5):
                b(s * (5.55 - i * 0.52), 5.25 + i * 0.49, z, 0.72, 0.65, 0.47, "614330")
        for z in (11.5, 16.4):
            b(s * 6.35, 2.5, z, 0.18, 3.8, 2.1, "3c2d2b")
            for j in (-1, 0, 1):
                b(s * 6.22, 2.66, z + j * 0.6, 0.12, 3.28, 0.48, "ffc06a")
            b(s * 6.12, 4.15, z, 0.12, 0.14, 2.05, WOOD)
        b(s * 2.78, 0, 7.44, 0.55, 7.3, 0.68, SLATE)
        b(s * 2.78, 7.3, 7.44, 0.84, 0.38, 0.87, SNOW)
        finish("timber")
        torch(b, finish, s * 2.75, 6.64)
    for z in (9, 14, 18):
        b(0, 7.44, z, 12, 0.56, 0.6, WOOD)
    finish("rafters")
    for z in (11, 16):
        b(0, 5.08, z, 0.12, 3.95, 0.12, DARK)
        for s in (-1, 1):
            b(0, 4.96, z + s * 0.85, 2.5, 0.19, 0.15, "b48b51")
            b(s * 1.2, 4.96, z, 0.15, 0.19, 1.7, "b48b51")
            b(s * 0.6, 5.05, z, 1.3, 0.12, 0.14, DARK)
            for t in (-1, 1):
                b(s * 1.2, 5.14, z + t * 0.85, 0.16, 0.32, 0.16, "fff0c2")
                b(s * 1.2, 5.46, z + t * 0.85, 0.12, 0.19, 0.12, FIRE)
        finish("chandelier")


def fortifications(b, finish):
    for s in (-1, 1):
        for x in (10, 15, 19):
            b(s * x, 0, -23.22, 1.06, 6.35, 1.12, SLATE)
            b(s * x, 0, -23.32, 1.6, 1.2, 1.5, DARK)
            b(s * x, 6.35, -23.22, 1.24, 0.18, 1.3, SNOW)
        for z in range(-16, 17, 8):
            b(s * 23.2, 0, z, 1.24, 6.48, 1.35, SLATE)
            b(s * 23.2, 6.48, z, 1.39, 0.22, 1.5, SNOW)
        for x in (12.5, 17):
            banner(b, s * x, -23.14, 1.84)
        for i in range(4):
            b(s * (2.9 - i * 0.32), 4.02 + i * 0.44, -23.23, 0.72, 0.48, 0.62, SLATE)
        banner(b, s * 6, -24.63, 6.8)
        finish("buttress")
    b(0, 7.9, -22, 7.6, 3.25, 4.7, STONE)
    for x in (-2, 0, 2):
        b(x, 8.45, -24.4, 0.63, 1.65, 0.18, DARK)
        b(x, 8.55, -24.51, 0.38, 1.42, 0.08, "ffbf68")
    for i in range(5):
        b(0, 11.15 + i * 0.48, -22, 8.1, 0.48, 5.8 - i, SLATE)
        b(0, 11.63 + i * 0.48, -22, 8.16, 0.1, 5.86 - i, SNOW)
    finish("gatehouse")


def buildings(b, finish):
    northlands.buildings(b, finish)
    far_north.buildings(b, finish)
    fortifications(b, finish)
    for s in (-1, 1):
        for z in (-22, 22):
            tower(b, finish, 22 * s, z, 13)
        tower(b, finish, 6 * s, -22, 16)
        tower(b, finish, 9 * s, 16, 19)
        b(22 * s, 0, 0, 2, 6, 44, STONE)
        b(22 * s, 6, 0, 2.08, 0.18, 44, SNOW)
        for z in range(-18, 19, 3):
            b(22 * s, 6, z, 2, 0.95, 1.6, DARK)
            b(22 * s, 6.95, z, 2, 0.18, 1.6, SNOW)
        finish("wall")
        for z in (-22, 22):
            b(12.5 * s, 0, z, 19, 6, 2, STONE)
            b(12.5 * s, 6, z, 19, 0.18, 2.08, SNOW)
            for x in range(10, 20, 3):
                b(x * s, 6, z, 1.6, 0.94, 2, DARK)
                b(x * s, 6.94, z, 1.6, 0.19, 2, SNOW)
            finish("wall")
        for z in (-34, -26, -18, -4):
            torch(b, finish, s * 2.94, z)
        b(s * 2.94, 0, -30, 0.32, 0.67, 7.8, "624438")
        b(s * 2.94, 0.67, -30, 0.36, 0.12, 7.8, SNOW)
        finish("fence")
        longhouse(b, finish, 15 * s, -7, 9, 12, 5)
    for z in (-22, 22):
        b(0, 4.7, z, 6, 3, 2, DARK)
        b(0, 7.7, z, 6.3, 0.24, 2.23, SNOW)
        for side in (-1, 1):
            b(side * 2.64, 4, z, 0.72, 0.7, 2, DARK)
        banner(b, 0, z - 1.08, 5)
        finish("arch")
    longhouse(b, finish, 0, 14, 14, 12, 9)
    hall_details(b, finish)
    # Slate hearth, stacked logs and a pair of woven standards.
    b(0, 0, 19, 5, 0.27, 1.4, STONE)
    b(0, 0.27, 19.47, 4, 2.2, 0.25, "201f2b")
    for side in (-1, 1):
        b(side * 2, 0.27, 19, 0.6, 2.28, 1.18, STONE)
        banner(b, side * 4, 19.55, 2.1)

    b(0, 2.38, 19, 5, 0.38, 1.55, "815036")
    b(0, 2.76, 19.2, 3.3, 6.24, 0.87, STONE)
    banner(b, 0, 18.61, 3.35)
    for i, h in enumerate((0.55, 0.9, 0.67, 1.36, 1.12, 0.75, 1.44, 0.85, 0.56)):
        x = (i - 4) * 0.355
        b(x, 0.28, 19, 0.36, h, 0.4, "ef6028")
        b(x, 0.28, 18.78, 0.26, h * 0.67, 0.12, "ffcb53")
    b(0, 0.28, 18.57, 3, 0.21, 0.25, "59372b")
    finish("hearth")
    winter_village.buildings(b, finish, torch)
    rng = Random(228)
    for x in range(-56, 57, 5):
        for z in range(-56, 57, 5):
            if max(abs(x), abs(z)) < 37 or abs(x) < 6 or rng.random() < 0.46:
                continue
            px, pz = x + rng.uniform(-1, 1), z + rng.uniform(-1, 1)
            size = rng.uniform(0.72, 1.42)
            if winter_village.reserved(px, pz):
                continue
            b(px, 0, pz, 0.54, 3 * size, 0.54, "513f3c")
            for i in range(5):
                w = (4.3 - 0.77 * i) * size
                y = (1.6 + i * 1.04) * size
                b(px, y, pz, w, 0.83 * size, w, "153d42" if i % 2 else "214c50")
                b(px, y + 0.83 * size, pz, w * 0.91, 0.25 * size, w * 0.91, SNOW)
            finish("tree")


def chart(square, rect):
    for i, j in far_north.LAND:
        rect(i * 12, j * 12, i * 12 + 12, j * 12 + 12, "#b9d5e4")
    rect(-120, 160, 120, 176, "#5296c4")
    for l, s, r, n in far_north.SPANS:
        rect(l - 2, s - 2, r + 2, n + 2, "#927b61")
    for x, z in (far_north.CASTLE, *far_north.RUINS, *far_north.CAMPS.values()):
        rect(x - 6, z - 6, x + 6, z + 6, "#394359")
    for i, j in northlands.LAND:
        size = northlands.CELL
        rect(
            i * size,
            j * size,
            (i + 1) * size,
            (j + 1) * size,
            "#71917b" if j < -15 else "#b7cfdb",
        )
    for x, z in northlands.ICE:
        rect(x - 4, z - 1, x + 4, z + 1, "#578eaa")
    for l, s, r, n in northlands.SEGMENTS:
        rect(l - 2, s - 2, r + 2, n + 2, "#a68a61")
    square(LIMIT, "#e4effb")
    square(34, "#91c3dc")
    square(26, "#e4effb")
    square(22, "#aab5c3")
    for l, s, r, n in winter_village.SEGMENTS:
        rect(l - 2, s - 2, r + 2, n + 2, "#a79786")
    rect(-2.5, -60, 2.5, 21, "#8894a1")
    rect(-2.5, -34, 2.5, -26, "#765347")


def sheltered(x, z):
    return (
        (24 < x < 36 and -53 < z < -47)
        or (abs(x) < 7 and 8 < z < 20)
        or (abs(abs(x) - 15) < 4.5 and -13 < z < -1)
    )
