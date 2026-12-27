"""A hollow granite drum on a rain-lashed headland."""

from dataclasses import replace
from math import cos, sin, sqrt, tau

from game.entities.character.roster import LORD_BUILDS, LORDS
from game.world import weather
from game.world.court import emblem
from game.world.northern_court import Seat, seats
from game.world.strongholds import fire, stepped_roof

precipitation = weather.RAIN
BRIDGE = ("545e6a", "656f7c")
DARK = "343d49"
STONE = "55606a"
GREEN = "166349"


SYMBOL = "stag"
LORD, STYLE, _, GOLD, _, BEARD = next(row for row in LORDS if row[4] == SYMBOL)
POSTS = ((6, -16), (6, -2), (7, 5))
JUNCTION = range(-31, -26)
ROADS = tuple(((0, -29), (s * 13, -29), (s * 13, -13), (0, -13)) for s in (-1, 1))
RESIDENTS = tuple(
    (s * x, z) for s in (-1, 1) for x, z in ((21, -5), (16, -17.6), (9, -16))
)
HALL_RANGE = (3, 14)
FAMILY = (
    Seat(
        -1,
        11,
        "Queen Rowan",
        replace(STYLE, hairstyle="knot", hair_color="412524"),
        GREEN,
        GOLD,
        1.18,
        "Lord Hart is in King's Landing. Until his return, our watch keeps the beacon burning through every storm.",
        True,
    ),
    Seat(1, 11, LORD, None, GREEN, GOLD, LORD_BUILDS[SYMBOL], ""),
    Seat(
        -1,
        6,
        "Prince Bram",
        STYLE,
        "234435",
        GOLD,
        LORD_BUILDS[SYMBOL],
        "On a clear night you can see the eastern beacon from the capital road.",
        beard=BEARD,
    ),
    Seat(
        1,
        6,
        "Prince Torren",
        STYLE,
        "774026",
        GOLD,
        LORD_BUILDS[SYMBOL],
        "Our smiths forge the iron bands that hold the gates against the wind.",
        beard=BEARD,
    ),
)


def sheltered(u, v):
    return abs(u) < 7 and HALL_RANGE[0] < v < HALL_RANGE[1]


def location(u, v):
    if sheltered(u, v):
        return "STAG HALL   /   HOUSE HART"
    if -33 < v < -12 and abs(u) > 5:
        return "BEACON WATCH" if u < 0 else "IRON ROW"
    if -31 < v < -27:
        return "BEACON LEFT   /   SMITHY RIGHT"


def landscape(b, rng):
    for row in range(6):
        for col in range(-4, 4):
            if row == 5 and abs(col + 0.5) > 2.5:
                continue
            b(
                2 * col + 1,
                0.03,
                3 + row * 2,
                1.98,
                0.015,
                1.98,
                ("555864", "646875", "616575")[(row + col * 2) % 3],
            )
    b(0, 0.05, 8, 4, 0.03, 10, GREEN)
    for s in (-1, 1):
        b(s * 1.85, 0.08, 8, 0.1, 0.02, 10, GOLD)
        for x, z, w, d in ((9, -29, 11, 3), (13, -21, 3, 13), (7.25, -13, 14.5, 3)):
            b(s * x, 0.04, z, w, 0.023, d, "948875")
        for i in range(8):
            b(s * (6 + i * 2), -10, -33.6, 2, 7 + i % 3, 1.7, DARK)

    for s in (-1, 1):
        for z in range(-20, 23, 3):
            x = s * (26 if abs(z) < 12 else 20)
            b(x, -10, z, 4, rng.uniform(6, 9.5), 3, "222c39")
            for j in range(4):
                b(
                    x + s * (2 + j),
                    -10,
                    z + 1,
                    1.4,
                    1 + rng.random() * 2,
                    2.2,
                    "dbeaf4" if j < 2 else "7792ad",
                )
        for i in range(12):
            b(s * (12 + i), -10, -21, 1, 8 - i * 0.4, 3, "212936")
            b(s * (12 + i), -10, -23, 1, rng.uniform(1, 3), 1, "e6f5ff")
    for _ in range(32):
        x, z = rng.randint(-58, 58), rng.randint(-44, 56)
        y = rng.randint(37, 47)
        b(x, y, z, 18, 3, 9, "495b70")
        b(x + 4, y - 2, z + 1, 10, 2, 6, "566476")
    for _ in range(72):
        x, z = rng.uniform(-17, 17), rng.uniform(-18, 18)
        if abs(x) > 15 and z < -15:
            b(x, 0, z, 0.14, 0.34, 0.13, "265742")
            b(x + 0.11, 0.34, z, 0.26, 0.15, 0.12, "7ca055")


def build(b, finish):
    # Each course is cut into strips, leaving a courtyard and a south arch.
    for j in range(-14, 14):
        outer = round(sqrt(14**2 - (j + 0.5) ** 2))
        inner = round(sqrt(max(0, 11**2 - (j + 0.5) ** 2)))
        for s in (-1, 1):
            edge = max(inner, 3) if j < -9 else inner
            w = outer - edge
            if w > 0:
                x = s * (edge + w / 2)
                b(x, 0, j + 4.5, w, 15, 1, STONE if j % 3 else "4a545f")
                for y in (0, 5, 11, 14.6):
                    b(x, y, j + 4.5, w + 0.56, 0.55, 1.02, DARK)
                if j % 3 == 0:
                    b(x, 15, j + 4.5, w, 1.44, 1, "273444")
        if j < -9:
            b(0, 5, j + 4.5, 6, 10, 1, DARK)
        finish("wall")
    for i in range(18):
        angle = i * tau / 18
        fire(b, 12.55 * cos(angle), 15.1, 4 + 12.55 * sin(angle))
        finish("brazier")
    for s in (-1, 1):
        for z in (-16, -11, -3, 2):
            fire(b, s * 3.6, 0, z)
            finish("brazier")
        b(s * 4.8, 4, -9.6, 2.1, 7, 0.25, GREEN)
        b(s * 4.8, 6, -9.78, 0.52, 3, 0.15, "f8c44c")
        for i in (-1, 1):
            b(s * 4.8 + i * 0.5, 8, -9.78, 0.49, 1.5, 0.15, "f8c44c")
        finish("banner")
    village(b, finish)
    stag_hall(b, finish)


def village(b, finish):
    for s in (-1, 1):
        for x, z in ((8, -24), (18, -23), (17, -8)):
            x *= s
            b(x, 0, z, 5, 3.6, 5, "ae9170")
            b(x, 0, z, 5.2, 0.62, 5.2, STONE)
            for sign in (-1, 1):
                b(x + sign * 2.35, 0, z, 0.32, 3.7, 5.15, "533727")
                b(x + sign * 1.54, 1.3, z - 2.55, 0.89, 1.25, 0.14, DARK)
                b(x + sign * 1.54, 1.41, z - 2.64, 0.65, 1, 0.08, "ffc261")
            b(x, 0, z - 2.65, 1.34, 2.48, 0.19, "5c3927")
            b(x + 0.37, 1, z - 2.79, 0.18, 0.18, 0.12, GOLD)
            b(x + 1.6, 3, z + 1, 0.81, 3.54, 0.9, STONE)
            stepped_roof(
                b,
                x,
                3.6,
                z,
                6,
                6,
                courses=6,
                rise=0.46,
                thickness=0.46,
                taper=(0.1, 1),
                colors=(DARK, "475466"),
            )
            finish("cottage")
        for v in (-31, -16):
            fire(b, s * 11, 0, v)
            finish("brazier")
    for i in range(4):
        b(-18, i * 2.4, -29, 5 - i * 0.48, 2.4, 5 - i * 0.48, STONE if i % 2 else DARK)
        b(-18, i * 2.4 + 1, -31.53 + i * 0.24, 0.38, 1, 0.12, "ffb344")
    b(-18, 9.6, -29, 5, 0.64, 5, DARK)
    for i in range(3):
        fire(b, -19 + i, 10.24, -29)
    finish("beacon")
    for x in (16, 20):
        for z in (-31, -27):
            b(x, 0, z, 0.33, 4.2, 0.33, "543823")
    b(18, 4.2, -29, 5.4, 0.48, 5.4, DARK)
    b(19, 0, -29, 1.8, 6, 2.6, STONE)
    b(17.8, 0, -29, 1.5, 0.96, 2.6, DARK)
    b(17.8, 0.96, -29, 1.52, 0.15, 2.63, "ff531a")
    for i in range(5):
        b(17.64, 1.11, -30 + i * 0.5, 0.59, 0.36 + i % 2 * 0.4, 0.36, "ffbd32")
    b(15.9, 0, -29, 0.8, 0.81, 0.8, "784b32")
    b(15.9, 0.81, -29, 0.6, 0.33, 1.5, DARK)
    finish("forge")


def stag_hall(b, finish):
    seats(b, finish, FAMILY, SYMBOL)
    b(0, 8, 8.5, 15, 0.6, 12, DARK)
    for s in (-1, 1):
        for v in (3.4, 8.2, 12):
            b(s * 6.6, 0, v, 0.72, 8, 0.72, "5e402c")
            for y in (0.4, 6.8):
                b(s * 6.6, y, v, 0.93, 0.34, 0.93, GOLD)
        b(s * 2.55, 0.6, 13.58, 0.17, 7.3, 0.2, GOLD)
    b(0, 0.6, 13.6, 5, 7.3, 0.21, GREEN)

    def crest(x, y, z, w, h, d, tint):
        b(-x, y - h / 2, 13.39 - z, w, h, d, tint)

    emblem(crest, SYMBOL, 4.3, 0, 4, GOLD)
    finish("stag_hall")
