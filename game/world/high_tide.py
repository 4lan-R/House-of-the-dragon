"""A teal-roofed island port with two moored warships."""

from dataclasses import replace

from game.entities.character.roster import LORD_BUILDS, LORDS
from game.world.court import emblem
from game.world.northern_court import Seat, seats
from game.world.strongholds import disk, gate, pier, stepped_roof, tower

TEAL = "107b82"
GOLD = "ffcb50"
STONE = "d6bb8d"


SYMBOL = "seahorse"
LORD, STYLE, CLOTH, NAVY, _, BEARD = next(row for row in LORDS if row[4] == SYMBOL)
POSTS = ((5, -9), (5, 3), (7, 12))
JUNCTION = range(-31, -26)
ROADS = tuple(
    ((0, -29), (14 * s, -29), (14 * s, -17), (17 * s, -17), (17 * s, 1), (0, 1))
    for s in (-1, 1)
)
RESIDENTS = tuple(
    (s * u, v) for s in (-1, 1) for u, v in ((8, -19), (21, -2), (22, 10))
)
FAMILY = (
    Seat(
        -1,
        14.4,
        "Queen Nerida",
        replace(STYLE, hairstyle="knot"),
        NAVY,
        GOLD,
        1.2,
        "Leinor is at court in King's Landing. I keep the harbour open until the last fishing boat returns.",
        True,
    ),
    Seat(1, 14.4, LORD, None, CLOTH, NAVY, 1.2, ""),
    Seat(
        -1,
        9.6,
        "Prince Corin",
        STYLE,
        TEAL,
        GOLD,
        LORD_BUILDS[SYMBOL],
        "Follow the north pier past the net makers. Our sailors mend their sails there.",
        beard=BEARD,
    ),
    Seat(
        1,
        9.6,
        "Prince Maren",
        STYLE,
        CLOTH,
        NAVY,
        LORD_BUILDS[SYMBOL],
        "Look beyond the southern roofs. The striped lighthouse guides our fleet through the shallows.",
        beard=BEARD,
    ),
)


def location(u, v):
    if 6 < v < 16.5 and abs(u) < 8.5:
        return "SEAHORSE HALL   /   HIGH TIDE"
    if abs(u) > 15 and -13 < v < 12:
        return "NET MAKERS' ROW" if u < 0 else "FISHERS' QUARTER"
    if -34 < v < -18 and abs(u) > 3:
        return "NORTH PIER" if u < 0 else "SOUTH PIER"
    if -31 <= v < -27:
        return "NORTH PIER LEFT   /   SOUTH PIER RIGHT"


def harbour(b, finish):
    for side in (-1, 1):
        for x, z, w in ((8, -24.5, 4.6), (22, -8, 6), (22, 6, 5)):
            x *= side
            roof = TEAL if z != 6 else "bc553b"
            b(x, 0, z, w, 3.7, 4.4, "ffe1ad")
            for sign in (-1, 1):
                b(x + sign * (w / 2 - 0.15), 0, z, 0.32, 3.8, 4.55, "723d29")
                b(x + sign * w * 0.29, 1.38, z - 2.23, 0.86, 1.21, 0.12, NAVY)
                b(x + sign * w * 0.29, 1.5, z - 2.31, 0.63, 0.96, 0.09, "ffc565")
            b(x, 0, z - 2.25, 1.28, 2.53, 0.16, "77422c")
            b(x + 0.38, 1.12, z - 2.36, 0.16, 0.16, 0.1, GOLD)
            b(x, 2.6, z - 2.38, 1.85, 0.2, 0.59, roof)
            stepped_roof(
                b,
                x,
                3.7,
                z,
                w + 0.88,
                5.2,
                courses=5,
                rise=0.43,
                thickness=0.43,
                taper=(0.14, 1),
                colors=(roof, "134455", roof, roof, roof),
            )
            finish("cottage")
        # A wooden drying frame with a knotted net and silver catch.
        x = side * 23
        for dx in (-2, 2):
            b(x + dx, 0, -3.9, 0.21, 2.85, 0.21, "804934")
        for i in range(11):
            b(x - 2 + 0.4 * i, 0.75, -3.9, 0.04, 1.87, 0.05, NAVY)
        for i in range(6):
            b(x, 0.75 + i * 0.37, -3.9, 4, 0.05, 0.05, "b68b57")
        for dx in (-1.2, 0, 1.2):
            b(x + dx, 1.15, -4, 0.31, 0.82, 0.19, "c5edf5")
            b(x + dx, 1.96, -4, 0.51, 0.21, 0.18, "609db5")
        finish("net")
    seats(b, finish, FAMILY, SYMBOL)
    b(0, 0.6, 17.35, 5, 7.3, 0.21, NAVY)

    def crest(x, y, z, w, h, d, tint):
        b(-x, y - h / 2, 17.15 - z, w, h, d, tint)

    emblem(crest, SYMBOL, 4.2, 0, 4, GOLD)
    for side in (-1, 1):
        b(side * 2.55, 0.6, 17.35, 0.14, 7.3, 0.24, GOLD)
        for z in (7, 12, 15.6):
            b(side * 8, 1.7, z, 0.18, 4.9, 2, TEAL)
            b(side * 7.88, 1.7, z, 0.13, 4.9, 0.19, GOLD)
    finish("seahorse_hall")


def landscape(b, rng):
    b(0, 0.05, 11, 4, 0.025, 10, TEAL)
    for side in (-1, 1):
        b(side * 1.86, 0.075, 11, 0.12, 0.02, 10, GOLD)
        for i in range(12):
            b(
                side * (3.95 + 0.9 * i),
                0.03,
                -29,
                0.88,
                0.026,
                3.9,
                "975432" if i % 2 else "af7140",
            )
        b(side * 15.5, 0.03, -17, 5, 0.026, 2.6, "cc9558")
        b(side * 17, 0.03, -8, 2, 0.026, 15.4, "cc9558")
        b(side * 8.75, 0.03, 1, 17.5, 0.026, 2.6, "cc9558")
    for i in range(5):
        b(
            0,
            -2,
            0,
            80 - 6 * i,
            0.3 + i * 0.27,
            74 - 6 * i,
            ("187f9f", "188eae", "16abc0", "22bcc5", "58d7ca")[i],
        )
    for _ in range(125):
        x, z = rng.randint(-36, 36), rng.randint(-33, 33)
        if abs(x) > 26 or abs(z) > 22:
            b(x, -1.3, z, rng.randint(1, 4), 0.35, 0.25, "bff8ed")
    for s in (-1, 1):
        pier(b, s * 14, -34, 16)
        for z in (-32, -21):
            b(s * 14, -0.24, z, 4, 0.24, 2, "ba8051")
    # The lighthouse stands on a separate spur of black rock.
    for i in range(5):
        disk(b, 32, -2 + i * 0.65, 17, 8 - i, 0.65, "566470")


def ship(b, finish, x, z):
    for i in range(-9, 10):
        w = 6 - max(0, abs(i) - 4)
        b(x, -1.8, z + i, w, 1.94 + 0.12 * abs(i), 1, "663724")
        b(x, 0.14 + 0.12 * abs(i), z + i, w + 0.12, 0.18, 1, GOLD)
        b(x, 0.32 + 0.12 * abs(i), z + i, w, 0.14, 1, "956344")
    for offset, h in ((-3, 9), (3, 12)):
        b(x, 0.45, z + offset, 0.27, h, 0.27, "754333")
        b(x, h - 0.5, z + offset, 8, 0.24, 0.2, "683e30")
        for i in range(7):
            width = 7 - i * 0.22
            depth = z + offset - 0.18 - min(i, 6 - i) * 0.25
            b(
                x,
                h - 1.3 - i * 0.84,
                depth,
                width,
                0.85,
                0.35,
                TEAL if i not in (0, 6) else GOLD,
            )
            b(
                x,
                h - 1.3 - i * 0.84,
                depth - 0.2,
                0.5 + 0.5 * min(i, 6 - i),
                0.85,
                0.1,
                GOLD,
            )
        b(x + 1, h, z + offset, 2, 1, 0.12, GOLD)
    finish("ship")


def build(b, finish):
    harbour(b, finish)
    for s in (-1, 1):
        ship(b, finish, 21 * s, -25)
        for x, z in ((12, -7), (14, 12)):
            tower(b, finish, s * x, z, 3, 10, STONE, GOLD, TEAL)
        for i in range(4):
            b(s * 9, 0, -13 + i * 6, 1, 5, 1, "875038")
            b(s * 9, 4.2, -13 + i * 6, 1.25, 0.42, 1.25, GOLD)
        b(s * 9, 5, -4, 4, 0.46, 22, TEAL)
        b(s * 9, 5.46, -4, 2.5, 0.42, 22, "1f9698")
        finish("arcade")
        for z in (-15, -11):
            for i in range(3):
                b(s * (5 + i), 0, z, 0.94, 1, 0.97, "a56839")
                b(s * (5 + i), 0.69, z, 0.98, 0.11, 1, GOLD)
            finish("crate")
    for i in range(4):
        disk(b, 32, 1.25 + i * 3, 17, 4 - i // 2, 3, STONE if i % 2 else TEAL)
    disk(b, 32, 13.25, 17, 4, 0.45, "66413d")
    disk(b, 32, 13.7, 17, 2, 2.8, "ffe593")
    for i in range(4):
        disk(b, 32, 16.5 + i * 0.64, 17, 4 - i, 0.65, TEAL)
    finish("tower")
    gate(b, finish, 5, 10, 7, STONE, GOLD, TEAL)
    for s in (-1, 1):
        b(s * 9, 0, 11.5, 1, 8, 14, STONE)
        finish("wall")
    b(0, 0, 18, 18, 8, 1, STONE)
    stepped_roof(
        b,
        0,
        8,
        11,
        22,
        16,
        courses=7,
        rise=0.66,
        thickness=0.67,
        taper=(1.6, 2),
        colors=(GOLD, TEAL, TEAL),
    )
    finish("roof")
