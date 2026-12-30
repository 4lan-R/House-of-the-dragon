"""A marble citadel high above a cloud bank."""

from dataclasses import replace
from random import Random

from game.entities.character.roster import LORD_BUILDS, LORDS
from game.entities.character.style import PEOPLE
from game.world.court import emblem
from game.world.northern_court import Seat, seats
from game.world.strongholds import gate, stepped_roof, tower

POSTS = ((4, -6), (5, 2), (3, 5))
BRIDGE = ("ccd9ed", "dfeefa")
WHITE = "edf4ff"
ICE = "9dcae5"
BLUE = "5588c7"


SYMBOL = "falcon"
NAVY = "17396b"
GOLD = "efbe64"
JUNCTION = range(-30, -26)
ROADS = tuple(((0, -28), (s * 22, -28), (s * 22, -15), (0, -15)) for s in (-1, 1))
RESIDENTS = tuple(
    (s * u, v) for s in (-1, 1) for u, v in ((23.9, -24.3), (24.9, -15.65), (29, -14.5))
)
_, VALE_STYLE, _, _, _, VALE_BEARD = next(lord for lord in LORDS if lord[4] == SYMBOL)
FAMILY = (
    Seat(
        -1,
        15.35,
        "Queen Lyra",
        replace(PEOPLE["Queen"], hair_color="352736", hairstyle="knot"),
        NAVY,
        "d5f5ff",
        1.2,
        "Lord Vale is at court in King's Landing. Until his return, the falcon flies over these peaks under my watch.",
        True,
    ),
    Seat(1, 15.35, "Lord Vale", None, NAVY, WHITE, 1.17, ""),
    Seat(
        -1,
        11,
        "Prince Orin",
        VALE_STYLE,
        "224678",
        "d5f5ff",
        LORD_BUILDS[SYMBOL],
        "When the clouds hide the road, the bell on the northern crag guides travelers home.",
        beard=VALE_BEARD,
    ),
    Seat(
        1,
        11,
        "Prince Cael",
        VALE_STYLE,
        "307590",
        WHITE,
        LORD_BUILDS[SYMBOL],
        "Take the southern bridge to the silk stalls. From there you can watch the waterfall disappear into cloud.",
        beard=VALE_BEARD,
    ),
)


CAVE_ROOST = (0, 67)


def location(u, v):
    if 52 <= v <= 82 and abs(u) <= 16:
        return "SHEEPSTEELER'S DEN" if v >= 61 else "EAST CRAG   /   CAVE AHEAD"
    if 8 < v < 17.5 and abs(u) < 6:
        return "FALCON HALL   /   HOUSE VALE"
    if -33 < v < -13 and abs(u) > 6:
        return "BELL CRAG" if u < 0 else "SILK MARKET"
    if -31 < v < -25:
        return "BELL CRAG LEFT   /   SILK MARKET RIGHT"
    if -8 < v < 7:
        return "THE WHITE GALLERY"


def landscape(b, rng):
    stone = Random(711)
    for u in range(-15, 16, 2):
        for v in range(53, 82, 2):
            palette = (
                ("5c5050", "534948", "675954")
                if v >= 61
                else ("92919b", "878795", "a8a7ad")
            )
            b(u, 0.012, v, 2, 0.013, 2, stone.choice(palette))
    for side in (-1, 1):
        for i in range(6):
            b(side * (16 + i * 0.72), -9, 68, 1.5, 8 - i * 1.2, 29 - i * 3, "676576")
    for i in range(6):
        b(0, -9, 52 - i * 0.82, 31 - 3 * i, 8.95 - i * 1.44, 1.7, "757587")
    # Cloud banks sit above the shared ocean and below the walkable spans.
    for _ in range(95):
        u, v = rng.uniform(-44, 44), rng.uniform(-44, 36)
        if abs(u) < 14 and v > -12:
            continue
        for i in range(3):
            b(
                u + i * 1.6,
                -7.8 + i * 0.85,
                v,
                11 - i * 2,
                1.15,
                7 - i * 1.4,
                ("a1bed6", "c4dced", "e2f1fb")[i],
            )
    for s in (-1, 1):
        for x, z, w, d in (
            (12.75, -28, 18.5, 3),
            (22, -21.5, 3, 10),
            (11.75, -15, 23.5, 3),
        ):
            b(s * x, 0.013, z, w, 0.04, d, "91b6d3")
        for i in range(8):
            b(
                s * (33 + i * 0.51),
                -8,
                -19,
                3,
                8 - i * 0.88,
                23 - i * 1.9,
                "778ca4" if i % 2 else "91abc1",
            )
        for i in range(7):
            b(
                s * 27,
                -8,
                -33 - i * 0.55,
                16 - i * 1.6,
                7.85 - i * 1.02,
                2,
                "7992af" if i % 2 else "94afbf",
            )
    b(0, 0.04, 12.8, 3.8, 0.025, 9.2, NAVY)
    for s in (-1, 1):
        b(1.72 * s, 0.065, 12.8, 0.1, 0.015, 9.2, ICE)
    for i in range(7):
        b(0, 0.07, 9 + i * 1.24, 0.24, 0.015, 0.24, WHITE)

    for _ in range(58):
        x, z = rng.randint(-65, 65), rng.randint(-53, 56)
        for j in range(3):
            b(
                x + j * 2,
                -26 + j * 1.65,
                z,
                rng.randint(7, 18),
                2.1,
                rng.randint(5, 11),
                "e9f5ff" if j < 2 else "ffffff",
            )
    for x, z, h in (
        (-34, 16, 41),
        (36, -5, 32),
        (-23, -26, 25),
        (31, 32, 47),
        (7, 44, 38),
        (-21, 40, 45),
    ):
        for i in range(12):
            b(
                x + i * 0.26,
                -29 + i * h / 12,
                z,
                19 - 1.4 * i,
                h / 12,
                18 - 1.3 * i,
                WHITE if i >= 9 else "8098b7" if i % 2 else "7189a9",
            )
    for s in (-1, 1):
        for i in range(7):
            b(
                s * (15 + i * 0.7),
                -29,
                2,
                3,
                27 - i * 3,
                25 - i * 2,
                "96aac1" if i % 2 else "687d98",
            )
    for i in range(9):
        b(16 + i * 0.65, -29, 4, 1, 29 - i * 3, 5, "a4e7ff" if i % 2 else "6fc4e9")
        b(16 + i * 0.65, -1 - i * 3, 4, 1, 1, 5.1, "e3faff")
    for i in range(-4, 5):
        b(i * 1.5, -29, -18, 1.5, 26 - abs(i), 5, "b9eafa")


def cliff_village(b, finish):
    for side in (-1, 1):
        for v in (-30, -26):
            for u in range(5, 20, 3):
                b(side * u, 0, v, 0.32, 1.35, 0.32, WHITE)
                b(side * u, 1.35, v, 0.44, 0.3, 0.44, GOLD)
            b(side * 11.25, 0.85, v, 15.5, 0.2, 0.2, BLUE)
            finish("fence")
        for v in (-31.6, -17.6):
            for u in (20, 25):
                b(side * u, 0, v, 0.4, 2.5, 0.4, NAVY)
                b(side * u, 2.5, v, 0.68, 0.83, 0.68, "ffcf74")
                b(side * u, 3.33, v, 0.9, 0.2, 0.9, BLUE)
                finish("brazier")
        for u, v in ((29, -20), (29, -29)):
            if side < 0 and v == -29:
                continue
            if side > 0 and v == -20:
                continue
            b(side * u, 0, v, 6.3, 4.2, 6.5, WHITE)
            b(side * u, 0, v, 6.5, 0.5, 6.7, "698bae")
            for sign in (-1, 1):
                b(side * (u + sign * 1.72), 1.45, v - 3.31, 1.15, 1.63, 0.15, NAVY)
                b(side * (u + sign * 1.72), 1.59, v - 3.42, 0.86, 1.34, 0.1, "ffcb7c")
                b(side * (u - 3.19), 1.6, v + sign * 1.99, 0.16, 1.34, 0.88, "ffb75e")
            b(side * (u - 3.19), 0, v, 0.18, 2.72, 1.62, NAVY)
            b(side * (u - 3.52), 2.72, v, 1.11, 0.2, 2.12, BLUE)
            stepped_roof(
                b,
                side * u,
                4.2,
                v,
                7.4,
                7.6,
                courses=6,
                rise=0.53,
                thickness=0.53,
                taper=(1.15, 1.15),
                colors=(BLUE, "385991"),
            )
            b(side * u, 7.38, v, 0.53, 0.82, 0.53, GOLD)
            finish("cottage")
    # Open belfry, with a flared brass bell visible from the crossing.
    for u in (-31, -27):
        for v in (-31, -27):
            b(u, 0, v, 0.7, 10, 0.7, WHITE)
            for h in (0.1, 5, 9):
                b(u, h, v, 0.96, 0.45, 0.96, BLUE)
    b(-29, 4.45, -29, 5.2, 0.45, 5.2, ICE)
    b(-29, 8.45, -29, 0.37, 1.6, 0.37, NAVY)
    for i in range(5):
        b(-29, 8.1 - i * 0.44, -29, 1.5 + i * 0.4, 0.45, 1.5 + i * 0.4, GOLD)
    b(-29, 5.72, -29, 0.58, 0.66, 0.58, "b77437")
    stepped_roof(
        b,
        -29,
        10,
        -29,
        6,
        6,
        courses=8,
        rise=0.63,
        thickness=0.63,
        taper=(0.72, 0.72),
        colors=(BLUE, NAVY),
    )
    finish("bell_tower")
    for v, tint in ((-23, "236a95"), (-19, "783d81")):
        for s in (-1, 1):
            b(28, 0, v + s * 1.65, 0.19, 3, 0.19, NAVY)
        b(27, 0, v, 1.4, 0.96, 3.5, "6b4a41")
        for i in range(8):
            z = v + (i - 3.5) * 0.49
            b(27.7, 3, z, 4, 0.22, 0.49, tint if i % 2 else WHITE)
            b(25.8, 2.55, z, 0.21, 0.45, 0.49, tint)
            b(
                27,
                0.96,
                z,
                1.25,
                0.19 + (i % 3) * 0.15,
                0.43,
                (GOLD, BLUE, "a84761", ICE)[i % 4],
            )
        finish("stall")


def falcon_hall(b, finish):
    seats(b, finish, FAMILY, SYMBOL)
    for side in (-1, 1):
        for v in (9.35, 13.1, 16.8):
            b(side * 5.38, 0, v, 0.65, 9.97, 0.62, WHITE)
            for y in (0.23, 3, 7):
                b(side * 5.38, y, v, 0.82, 0.27, 0.82, GOLD)
        for v in (11.2, 15):
            b(side * 5.79, 2.5, v, 0.16, 5, 2.35, BLUE)
            b(side * 5.68, 2.5, v, 0.12, 5, 0.33, WHITE)
        b(side * 2.48, 1, 17.24, 0.15, 7.6, 0.18, GOLD)
    b(0, 1.1, 17.3, 4.85, 7.4, 0.23, NAVY)

    def crest(x, y, z, w, h, d, tint):
        b(-x, y - h / 2, 17.11 - z, w, h, d, tint)

    emblem(crest, SYMBOL, 4.5, 0, 4, WHITE)
    for i in range(6):
        for s in (-1, 1):
            b(s * (5.6 - i * 0.9), 6.6 + i * 0.49, 13, 1.05, 0.67, 0.6, ICE)
    finish("falcon_hall")


def den(b, finish):
    """A sheltered chamber cut into the western face of the eastern crag."""
    rng = Random(613)
    rock = ("494752", "57515a", "665f62", "43414c")
    for side in (-1, 1):
        for j in range(10):
            v = 63 + 2 * j
            inside = rng.uniform(5, 7)
            outer = rng.uniform(13, 16)
            height = rng.uniform(8, 13)
            b(
                side * (inside + outer) / 2,
                0,
                v,
                outer - inside,
                height,
                2,
                rng.choice(rock),
            )
            b(
                side * (inside + 1),
                0,
                v - 0.35,
                3,
                rng.uniform(1, 4),
                2,
                rng.choice(rock),
            )
            b(side * (outer - 0.9), height, v, 2, 0.28, 2, ICE)
        for j in range(5):
            b(
                side * (12 + j * 0.65),
                0,
                61 - j * 1.8,
                3,
                7 - j * 1.4,
                2,
                rng.choice(rock),
            )
        finish("cliff")
    b(0, 0, 78, 16, 11, 7.8, "34323c")
    finish("cliff")
    for i in range(7):
        b(
            0,
            7 + i * 2,
            71 + i * 0.45,
            26 - i * 3,
            2,
            20 - i * 2,
            WHITE if i >= 5 else rng.choice(rock),
        )
    for i in range(-6, 7):
        h = 0.45 + abs(i) * 0.36 + rng.uniform(0, 0.7)
        b(i, 7 - h, 61.4, 1, h, 2.2, rng.choice(rock))
    finish("overhang")
    for side in (-1, 1):
        for j in range(3):
            for i in range(4):
                b(
                    side * (4 + j * 0.34),
                    i * 0.44,
                    62 + j * 0.4,
                    0.72 - 0.14 * i,
                    0.44,
                    0.72 - 0.14 * i,
                    rock[j],
                )
        finish("stone")


def build(b, finish):
    den(b, finish)
    cliff_village(b, finish)
    falcon_hall(b, finish)
    for s in (-1, 1):
        for z in range(-46, -17, 6):
            if z == -28 or (s == 1 and z in (-46, -40)):
                continue
            b(s * 3.18, 0, z, 0.58, 1.2, 6, WHITE)
            b(s * 3.18, 1.2, z, 0.64, 0.18, 6, ICE)
            finish("fence")
        for x, z, h, r in ((10, -10, 14, 3), (12, 4, 20, 3), (8, 15, 23, 3)):
            tower(b, finish, s * x, z, r, h, WHITE, ICE, BLUE)
        for z in (-5, 0, 5):
            b(s * 7, 0, z, 0.84, 8, 0.84, WHITE)
            b(s * 7, 7.5, z, 1.4, 0.52, 1.4, ICE)
            finish("wall")
        b(s * 7, 8, 0, 1.5, 1, 15, WHITE)
        finish("roof")
    gate(b, finish, -10, 10, 7, WHITE, ICE, "285898")
    gate(b, finish, 8, 7, 10, WHITE, ICE, "285898")
    b(0, 10, 13, 13, 1, 12, WHITE)
    b(0, 0, 18, 12, 11, 1, WHITE)
    stepped_roof(
        b,
        0,
        11,
        13,
        13,
        12,
        courses=6,
        rise=1,
        thickness=1,
        taper=(2, 0),
        colors=(BLUE,),
    )
    finish("roof")
