"""King's Landing. Coordinates are in blocks, with the processional road facing north."""

from random import Random

from game.world.court import court, monarchs
from game.world.gate import gatehouse

GATE_SIGN = 1
WALL_HEIGHT = 6
WALL_PATH = 61.6
STAIR_X = 3.1

NAME = "King's Landing"
LIMIT = 60
SPAWN = (0, 0, -48)
STONE = "bc9280"
TRIM = "e2c19a"
DARK = "604959"
GOLD = "efb74d"
RED = "a4263c"


def on_ramparts(position):
    return (
        position.y >= WALL_HEIGHT
        and 60.5 <= max(abs(position.x), abs(position.z)) <= 64.5
    )


def ground(x, z):
    return 0


def paving(b):
    rng = Random(412)
    b(0, -1, 0, 124, 0.94, 124, "987966")
    for x in range(-59, 61, 2):
        for z in range(-59, 61, 2):
            palette = ("cbb08f", "d6b99a", "ceb293")
            if abs(x) < 16 and abs(z) < 16:
                palette = ("666173", "777083") if (x + z) % 4 else ("827888",)
            elif min(abs(x), abs(z)) < 6:
                palette = ("e1c7a6", "d9bf9e", "e4ccac")
            b(x, -0.08, z, 1.984, 0.08, 1.984, rng.choice(palette))
    for sign in (-1, 1):
        b(sign * 4.9, 0, 0, 0.23, 0.009, 120, "a78367")
        b(sign * 2.4, 0, -4, 0.16, 0.025, 23, GOLD)
    b(0, 0, -4, 4.66, 0.02, 23, RED)
    for z in range(-14, 8, 3):
        for s in (-1, 1):
            b(s * 2.05, 0.02, z, 0.22, 0.01, 0.22, GOLD)


def tower(b, finish, x, z, h):
    for y, w, height, tint in (
        (0, 6, 1.4, DARK),
        (1.4, 5.5, h - 1.4, STONE),
        (h - 2, 5.85, 0.42, TRIM),
        (h, 6.2, 0.9, DARK),
        (h + 0.9, 6.4, 0.42, TRIM),
    ):
        b(x, y, z, w, height, w, tint)
    for s in (-1, 1):
        for y in (4, 9, h - 4):
            b(x + s * 1.12, y, z - 2.78, 0.42, 2.2, 0.1, "392f43")
            b(x + s * 2.78, y, z, 0.1, 2.2, 0.52, "392f43")
        for j in range(-2, 3):
            b(x + j * 1.27, h + 1.32, z + s * 2.8, 0.72, 0.91, 0.65, STONE)
            b(x + s * 2.8, h + 1.32, z + j * 1.27, 0.65, 0.91, 0.72, STONE)
    for i in range(8):
        w = 5.1 - i * 0.63
        b(x, h + 1.32 + i * 0.86, z, w, 0.86, w, "44364e" if i % 2 else "544562")
    b(x, h + 8, z, 0.15, 3, 0.15, GOLD)
    for i in range(7):
        b(x + 0.22 + i * 0.41, h + 9.5 + i * 0.08, z, 0.42, 1.44 - i * 0.16, 0.12, RED)
    finish("tower")


def banner(b, x, y, z):
    b(x, y, z, 2.35, 5, 0.17, RED)
    b(x, y + 5, z, 2.85, 0.17, 0.23, GOLD)
    for i in range(-4, 5):
        b(x + i * 0.24, y + 1.1 + abs(i) * 0.32, z - 0.1, 0.24, 0.43, 0.08, GOLD)
        b(x + i * 0.24, y + 3.66 - abs(i) * 0.32, z - 0.1, 0.24, 0.43, 0.08, GOLD)


def throne(b, finish):
    # A broad obsidian seat with a stepped fan back and heavy armrests.
    for i in range(3):
        b(
            0,
            i * 0.22,
            9,
            8 - i * 0.76,
            0.22,
            5 - i * 0.55,
            "383343" if i != 1 else "1c1926",
        )
    b(0, 0.66, 9, 4.7, 1, 2.8, "11111b")
    b(0, 1.66, 8.83, 4.8, 0.23, 2.65, "242331")
    b(0, 1.5, 10.12, 4.6, 4.55, 0.54, "0c0c14")
    for i in range(-6, 7):
        h = 6.35 - abs(i) * 0.48
        b(i * 0.4, 1.87, 9.81, 0.36, h, 0.56, "191925" if i % 2 else "101019")
        b(i * 0.4, 1.87 + h, 9.81, 0.23, 0.41, 0.35, "292837")
    for s in (-1, 1):
        b(s * 2.17, 1.77, 8.85, 0.64, 1.05, 3, "0e0e17")
        b(s * 2.17, 2.82, 8.85, 0.78, 0.22, 3.24, "292837")
        b(s * 2.17, 0.64, 7.48, 0.76, 2.23, 0.62, "171520")
    finish("throne")


def castle(b, finish):
    for s in (-1, 1):
        for z in (-15, 15):
            tower(b, finish, 15 * s, z, 16 if z < 0 else 21)
        b(15 * s, 0, 0, 1.4, 12, 30, STONE)
        b(15 * s, 11.5, 0, 1.9, 0.6, 30, TRIM)
        for z in range(-12, 13, 2):
            b(15 * s, 12, z, 1.5, 1.1, 1.1, STONE)
        finish("wall")
        b(s * 9.5, 0, -15, 11, 12, 1.5, STONE)
        for y in (0, 9.7, 11.6):
            b(s * 9.5, y, -15, 11, 0.47, 1.95, TRIM)
        for j in range(4):
            b(s * (5 + j * 2), 12, -15, 1.1, 1.1, 1.5, STONE)
        banner(b, s * 8, 3.4, -15.9)
        b(s * 4.05, 0, -15, 0.65, 7.7, 2.25, TRIM)
        for j in range(4):
            b(s * (3.6 - j * 0.42), 6.6 + j * 0.62, -15, 0.85, 3.6, 1.8, TRIM)
        finish("gate")
        for z in (-10, -3, 4, 11):
            x = s * 8.6
            b(x, 0, z, 2, 0.65, 2, DARK)
            b(x, 0.65, z, 1.33, 10.6, 1.33, TRIM)
            b(x, 10.7, z, 2.2, 1.3, 2.2, DARK)
            b(x, 3, z, 1.58, 0.28, 1.58, GOLD)
            finish("column")
        for z in (-10, 0, 10):
            x = s * (6.6 if z == 0 else 5.8)
            b(x, 0, z, 0.68, 1.7, 0.68, DARK)
            b(x, 1.7, z, 1.22, 0.35, 1.22, GOLD)
            b(x, 2.05, z, 0.88, 0.6, 0.88, "ff7929")
            b(x, 2.65, z, 0.44, 0.53, 0.44, "ffe880")
            finish("brazier")
    b(0, 9, -15, 8, 4.6, 1.5, STONE)
    b(0, 13.6, -15, 9, 0.5, 2, TRIM)
    banner(b, 0, 9.1, -15.94)
    finish("arch")
    b(0, 0, 15, 30, 12, 1.5, STONE)
    for x in (-10, -5, 0, 5, 10):
        b(x, 2, 14.2, 3, 8, 0.2, DARK)
        b(x, 2.4, 14, 2.5, 7.25, 0.24, "f7c48a")
        b(x, 2.4, 13.81, 0.21, 7.25, 0.18, DARK)
        b(x, 7, 13.81, 2.55, 0.19, 0.18, DARK)
    finish("wall")
    b(0, 12, 0, 29, 0.7, 29, DARK)
    for i in range(7):
        b(0, 12.7 + i * 0.83, 1, 28 - i * 3, 0.84, 26 - i * 2, "694256")
    finish("roof")
    throne(b, finish)
    monarchs(b, finish)
    court(b, finish)


def house(b, finish, rng, x, z):
    # Rotate the street facade toward the nearer main avenue.
    def part(u, y, v, w, h, d, tint):
        if abs(x) < abs(z):
            b(x + u * (1 if x > 0 else -1), y, z + v, w, h, d, tint)
        else:
            b(x + v, y, z + u * (1 if z > 0 else -1), d, h, w, tint)

    w = rng.randint(5, 8)
    d = rng.randint(5, 8)
    floors = rng.choice((1, 2, 2, 3))
    h = floors * 3
    wall = rng.choice(("e6b88f", "f4d6a7", "c98a72", "ddac83", "b3b3a0"))
    roof = rng.choice(("b24e36", "803847", "655069", "af6041", "74414a"))
    wood = "624044"
    part(0, 0, 0, w, h, d, wall)
    for i in range(floors + 1):
        part(0, i * 3, 0, w + 0.2, 0.23, d + 0.2, wood)
    for s in (-1, 1):
        for t in (-1, 1):
            part(s * w / 2, 0, t * d / 2, 0.26, h, 0.26, wood)
        for i in range(floors):
            for side in (-1, 1):
                u = s * (w / 2 + 0.08)
                v = side * d * 0.29
                part(u, i * 3 + 1, v, 0.15, 1.4, 1.07, wood)
                part(u + s * 0.09, i * 3 + 1.13, v, 0.09, 1.1, 0.77, "ffd78c")
                part(u + s * 0.15, i * 3 + 1.13, v, 0.05, 1.1, 0.09, wood)
            part(0, i * 3 + 1, s * d / 2, 1.2, 1.22, 0.19, wood)
            part(0, i * 3 + 1.1, s * (d / 2 + 0.1), 0.92, 1, 0.09, "ffcb83")
    part(-w / 2, 0, 0, 0.28, 2.3, 1.32, wood)
    for i in range(5):
        part(
            -w / 2 - 0.51,
            2.3 + i * 0.02,
            (i - 2) * 0.49,
            1.25,
            0.19,
            0.49,
            roof if i % 2 else "ffe1a5",
        )
    for i in range(6):
        part(0, h + i * 0.44, 0, w + 0.85, 0.45, d + 1 - i * (d - 2.2) / 5, roof)
    part(w * 0.42, h, d * 0.15, 0.78, 3.4, 0.78, DARK)
    finish("house")


def market(b, finish, x, z, tint):
    for side in (-1, 1):
        for end in (-1, 1):
            b(x + side * 1.85, 0, z + end * 0.85, 0.15, 2.65, 0.15, "543637")
    b(x, 0, z, 3.9, 0.94, 1.8, "865036")
    b(x, 0.94, z, 4.12, 0.14, 2.02, "b37c49")
    for i in range(9):
        cloth = tint if i % 2 == 0 else "ffe6b6"
        for j in range(-2, 3):
            b(
                x + (i - 4) * 0.5,
                2.95 - abs(j) * 0.19,
                z + j * 0.53,
                0.5,
                0.22,
                0.54,
                cloth,
            )
        for side in (-1, 1):
            b(x + (i - 4) * 0.5, 2.28, z + side * 1.30, 0.5, 0.4, 0.12, cloth)
        for j in range(3):
            b(
                x + (i - 4) * 0.38,
                1.08,
                z + (j - 1) * 0.39,
                0.34,
                0.31,
                0.33,
                ("df4542", "7eae52", "ffb134")[i // 3],
            )
    finish("stall")


def lantern(b, finish, x, z):
    b(x, 0, z, 0.52, 0.55, 0.52, DARK)
    b(x, 0.55, z, 0.19, 2.7, 0.19, "4c3842")
    b(x, 3.25, z, 0.65, 0.15, 0.65, GOLD)
    b(x, 3.4, z, 0.49, 0.74, 0.49, "ffde84")
    b(x, 4.14, z, 0.72, 0.2, 0.72, DARK)
    b(x, 4.34, z, 0.41, 0.23, 0.41, DARK)
    finish("lantern")


def buildings(b, finish):
    castle(b, finish)
    gatehouse(b, finish, GATE_SIGN, LIMIT)
    rng = Random(37)
    lots = [s * i for s in (-1, 1) for i in (11, 22, 33, 44, 55)]
    for x in lots:
        for z in lots:
            if max(abs(x), abs(z)) >= 33:
                house(b, finish, rng, x, z)
    for s in (-1, 1):
        for z in (-49, -38, -27, -19, 20, 31, 42, 53):
            lantern(b, finish, s * 5.3, z)
        for i, tint in enumerate(("a53342", "36757a", "b4682c")):
            market(b, finish, s * (8.7 + i * 6.7), -23, tint)
            market(b, finish, s * (8.7 + i * 6.7), 23, tint)

    ramparts(b, finish)


def ramparts(b, finish):
    # Keep the old inner face at 60.5 and expand towards the Lower Ward.
    for side in (-1, 1):

        def course(x, y, z, width, height, depth, tint, side=side):
            b(x * side, y, z, width, height, depth, tint)

        course(62.5, 0, 0, 4, 5.7, 129, STONE)
        course(62.5, 5.7, 0, 4, 0.3, 129, TRIM)
        course(32, 0, -62.5, 57, 5.7, 4, STONE)
        course(32, 5.7, -62.5, 57, 0.3, 4, TRIM)
        course(32, 0, 62.5, 57, 5.7, 4, STONE)
        course(32, 5.7, 62.5, 57, 0.3, 4, TRIM)
        for i in range(-63, 64, 3):
            course(64, 6, i, 1, 1, 1.6, TRIM)
        for i in range(6, 61, 3):
            for end in (-1, 1):
                course(i, 6, end * 64, 1.6, 1, 1, TRIM)
        finish("city_wall")
    b(0, 0, -62.5, 7, 5.7, 4, STONE)
    b(0, 5.7, -62.5, 7, 0.3, 4, TRIM)
    for x in (-3, 0, 3):
        b(x, 6, -64, 1.6, 1, 1, TRIM)
    finish("city_wall")

    # Five broad treads, then the sixth rise onto the wall itself.
    for step in range(1, WALL_HEIGHT):
        z = -49.5 - 2 * step
        b(STAIR_X, 0, z, 3.6, step - 0.18, 2, STONE)
        b(STAIR_X, step - 0.18, z, 3.6, 0.18, 2, TRIM)
        for side in (-1, 1):
            x = STAIR_X + side * 1.65
            b(x, step, z, 0.3, 0.42, 2, DARK)
            b(x, step + 0.42, z, 0.32, 0.10, 2, GOLD)
    finish("wall_stairs")
