"""Gilded terraces cut into an amber sea cliff."""

from dataclasses import replace
from random import Random

from game.entities.character.roster import LORDS
from game.entities.character.style import PEOPLE
from game.world.court import emblem
from game.world.northern_court import Seat, seats
from game.world.strongholds import fire, gate, staircase, stepped_roof, tower

BRIDGE = ("d5a069", "ce925b")
STONE = "dfae70"
GOLD = "ffd36b"
RED = "af2134"
SYMBOL = "lion"


POSTS = ((5, -10), (5, -1), (3, 3))
JUNCTION = range(-25, -20)
ROADS = tuple(
    ((0, -22), (side * 28, -22), (side * 28, -31), (side * 7, -31), (side * 7, -22))
    for side in (-1, 1)
)
RESIDENTS = (
    (-12, -23.1),
    (-21, -23.1),
    (13, -23.1),
    (23, -23.1),
    (-15, -32),
    (19, -32),
)
FAMILY = (
    Seat(
        -1,
        15.2,
        "Queen Maris",
        replace(PEOPLE["Queen"], hair_color="d89437", hairstyle="knot"),
        "8e162d",
        GOLD,
        1.2,
        "Lord Gilt sits in the capital today. Here, even the smallest coin bears the mark of our mountain.",
        True,
    ),
    Seat(1, 15.2, "Lord Gilt", None, RED, GOLD, 1.1, ""),
    Seat(
        -1,
        10.4,
        "Prince Edric",
        replace(LORDS[1][1], hairstyle="swept", hair_color="bc7732"),
        "a62032",
        GOLD,
        (1.19, 1.32, 1.1),
        "Take the left fork below the gate. The miners bring their richest ore down that lane at dawn.",
        beard=True,
    ),
    Seat(
        1,
        10.4,
        "Prince Alden",
        replace(LORDS[1][1], hair_color="d8a14d"),
        "5e2330",
        "ffe59c",
        (1.15, 1.27, 1.08),
        "From the high gallery you can see the whole road east. I watch it for my father's return.",
        beard=True,
    ),
)


def location(u, v):
    if 7 < v < 18 and abs(u) < 6:
        return "THE LION HALL   /   HOUSE GILT"
    if -34 < v < -18:
        if abs(u) < 4:
            return "MINERS' ROW LEFT   /   GOLD MARKET RIGHT"
        return "MINERS' ROW" if u < 0 else "GOLD MARKET"
    if -14 < v < -4:
        return "THE MOUNTAIN GATE"
    if -4 <= v <= 7:
        return "THE INNER GALLERY"


def landscape(b, rng):
    # Buttresses and broken ledges descend from the settlement to the sea.
    for side in (-1, 1):
        for v in range(-32, 27, 4):
            for j in range(4):
                width = 6 - j
                b(
                    side * (31 - j * 0.7),
                    -12 + j * 2.7,
                    v,
                    width,
                    2.7,
                    4,
                    rng.choice(("85402d", "a85736", "bd754d")),
                )
        for i in range(4, 32, 3):
            b(side * i, -10, -34, 3, rng.uniform(7.7, 9.6), rng.uniform(2, 5), "91412e")
        b(side * 15.75, 0.012, -22, 24.5, 0.035, 3, "f4c382")
        b(side * 17.5, 0.012, -31, 24, 0.035, 3, "f4c382")
        for u in (7, 28):
            b(side * u, 0.012, -26.5, 3, 0.035, 6, "eeb777")
    b(0, 0.045, 12, 4.2, 0.021, 10, RED)
    for side in (-1, 1):
        b(1.86 * side, 0.066, 12, 0.12, 0.012, 10, GOLD)


def mountain(b, finish):
    rng = Random(519)
    strata = ("8a432e", "a65033", "b9623a", "9e4d32", "bd7147", "ab5534")
    # Recess the gate, gallery and hall into one solid massif. Keep the
    # openings below the stone lintels free for the camera and player.
    for side in (-1, 1):
        for i in range(6):
            u = side * (14.5 + i * 3.9)
            front = rng.randint(-13, -7)
            height = rng.randint(15, 23) - abs(i - 2)
            for j in range(8):
                v = front + j * 0.85 + rng.uniform(-1, 1)
                b(
                    u,
                    -10 + j * (height + 10) / 8,
                    (v + 28) / 2,
                    4,
                    (height + 10) / 8,
                    28 - v,
                    strata[(i + j) % 6],
                )
            finish("cliff")
        for i in range(5):
            b(side * 9.6, i * 3.1, 18, 7.2, 3.1, 12, strata[i])
        finish("cliff")
        for i in range(5):
            b(side * 9.5, i * 2, -9, 6.5, 2, 8, strata[i])
        finish("cliff")
    b(0, 0, 23, 14, 12, 10, "87402f")
    b(0, 7.9, -9.2, 24, 3.6, 9.5, "99452a")
    b(0, 10.5, 6, 27, 3.8, 23, "ae5c39")
    finish("cliff")
    for j in range(10):
        front = -12 + 1.65 * j
        back = 30 - j * 0.8
        for i in range(-4, 5):
            v = front + rng.uniform(-1.4, 1.4)
            h = 11.5 + j * 1.95
            if j > (5, 7, 6, 8, 9, 7, 6, 7, 5)[i + 4]:
                continue
            v += abs(i) * 0.7
            back_edge = back - rng.uniform(0, 3)
            b(
                i * 5.4,
                h,
                (v + back_edge) / 2,
                5.4,
                1.95,
                back_edge - v,
                rng.choice(strata),
            )
        finish("cliff")
    # Split the skyline into weathered sandstone pinnacles.
    for x, v, r, top in (
        (-33, 1, 7, 16),
        (-26, -6, 6, 24),
        (-19, 2, 6, 27),
        (-9, 1, 4, 30),
        (3, -3, 4, 25),
        (20, -3, 6, 28),
        (27, 1, 8, 21),
        (35, 2, 6, 14),
    ):
        bottom = 14 if abs(x) < 23 else -8
        for i in range(10):
            radius = r * (1.13 - i * 0.084)
            b(
                x + rng.uniform(-0.55, 0.55),
                bottom + i * (top - bottom) / 10,
                v + i * 0.4,
                radius * 2,
                (top - bottom) / 10,
                radius * 1.8,
                rng.choice(strata),
            )
        finish("cliff")
    for side in (-1, 1):
        for j in range(3):
            x = side * (6.6 + j * 0.63)
            b(x, 11.5, -10.8, 0.55, 4.4 - j * 0.72, 0.65, GOLD)
        b(side * 7.2, 11.35, -10.68, 3.2, 0.3, 2.4, STONE)
        finish("gallery")
    # A lantern gallery and gold balconies across the cliff face.
    for i in range(-4, 5):
        u = i * 2.4
        b(u, 8.1, -14.08, 1.42, 2.38, 0.55, "47282b")
        b(u, 8.33, -14.4, 0.74, 1.92, 0.17, "ffba4a")
        b(u, 8.15, -14.52, 0.12, 2.16, 0.1, RED)
    for y in (7.85, 10.55):
        b(0, y, -14.15, 22.6, 0.29, 1.3, GOLD)
    finish("gallery")


def town(b, finish):
    for i, u in enumerate((-23, -16.5, -10.8)):
        b(u, 0, -26.6, 5, 3.65, 4.5, ("ce814c", "a9583c", "dc9654")[i])
        for a in (-2.35, 2.35):
            b(u + a, 0, -24.3, 0.26, 3.7, 0.24, "542d25")
        for a in (-1.45, 1.45):
            b(u + a, 1.18, -28.9, 1.22, 1.4, 0.21, "642d26")
            b(u + a, 1.28, -29.04, 1, 1.2, 0.12, GOLD)
            b(u + a, 1.27, -29.14, 0.1, 1.22, 0.09, "663123")
        b(u, 0, -24.29, 1.35, 2.45, 0.19, "56312d")
        for a in (-1.52, 1.52):
            b(u + a, 1.15, -24.26, 0.88, 1.24, 0.22, "ffcf73")
            b(u + a, 1.64, -24.12, 1, 0.1, 0.08, "703127")
        stepped_roof(
            b,
            u,
            3.65,
            -26.6,
            5.52,
            5,
            courses=5,
            rise=0.39,
            thickness=0.39,
            taper=(0.9, 0.7),
            colors=("842136", "ae3433"),
        )
        b(u - 1.44, 3.7, -27.3, 0.66, 2.75, 0.65, "704032")
        finish("cottage")
    for i, u in enumerate((12, 18, 24)):
        for side in (-1, 1):
            b(u + side * 2, 0, -26.5, 0.24, 3.3, 0.24, "603629")
        b(u, 0, -25.5, 4.6, 1.02, 1.16, "63322c")
        for j in range(9):
            x = u + (j - 4) * 0.56
            b(x, 3.18, -26.5, 0.56, 0.2, 4, RED if (i + j) % 2 else GOLD)
            b(x, 2.85, -24.56, 0.56, 0.33, 0.12, RED if (i + j) % 2 else GOLD)
            if 0 < j < 8:
                b(
                    x,
                    1.02,
                    -25.5,
                    0.48,
                    0.18 + (j % 3) * 0.13,
                    0.64,
                    ("ffcf54", "e29a3d", "ffd675")[j % 3],
                )
        finish("stall")
    for u in (-16, -8, 8, 16, 26, -26):
        fire(b, u, 0, -33.3)
        finish("brazier")


def lion_hall(b, finish):
    seats(b, finish, FAMILY, "lion")
    for side in (-1, 1):
        b(side * 6, 0, 12.5, 0.55, 10.4, 11, "94452e")
        for v in (8.4, 12.8, 17):
            b(side * 5.55, 0, v, 0.64, 10, 0.69, "572633")
            for y in (0.3, 3.2, 8.3):
                b(side * 5.55, y, v, 0.8, 0.25, 0.84, GOLD)
        for v in (10.5, 15):
            b(side * 5.66, 2.6, v, 0.24, 4.7, 2.3, RED)
            b(side * 5.44, 5.1, v, 0.25, 0.21, 2.48, GOLD)
        fire(b, side * 2.55, 0, 16.6)
    b(0, 0, 17.8, 12, 10.5, 0.6, "612730")
    b(0, 1.35, 17.42, 4.65, 7.3, 0.15, RED)
    for side in (-1, 1):
        b(side * 2.36, 1.28, 17.34, 0.14, 7.46, 0.16, GOLD)

    def crest(x, y, z, w, h, d, tint):
        b(-x, y - h / 2, 17.29 - z, w, h, d, tint)

    emblem(crest, "lion", 4.55, 0, 3.65, GOLD)
    for y in (1.2, 8.7):
        b(0, y, 17.33, 5, 0.2, 0.26, GOLD)
    finish("lion_hall")


def build(b, finish):
    gate(b, finish, -14, 14, 7.4, STONE, GOLD, RED)
    for s in (-1, 1):
        tower(b, finish, s * 13, -14.15, 3, 10, STONE, "ac5d3e", GOLD, True)
        tower(b, finish, s * 17.25, -10.25, 3, 17, STONE, "ae5e43", GOLD, True)
        for z in (-17, -6, 5.8):
            fire(b, s * 3.5, 0, z)
            finish("brazier")
        # Jump up the paired staircases to the lookout terraces.
        staircase(b, s * 9, -5, 4, 5, "ac6548", GOLD, cap=0.12)
        b(s * 9, 0, 8, 6, 5, 8, STONE)
        b(s * 9, 5, 8, 6, 0.04, 8, GOLD)
        finish("wall_stairs")
    gate(b, finish, 7, 6, 10, STONE, GOLD, RED)
    mountain(b, finish)
    town(b, finish)
    lion_hall(b, finish)
