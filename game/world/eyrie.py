"""A marble citadel high above a cloud bank."""

from game.world.strongholds import gate, stepped_roof, tower

POSTS = ((4, -6), (5, 2), (4, 10))
BRIDGE = ("ccd9ed", "dfeefa")
WHITE = "edf4ff"
ICE = "9dcae5"
BLUE = "5588c7"


def landscape(b, rng):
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


def build(b, finish):
    for s in (-1, 1):
        for z in range(-46, -17, 6):
            if s == 1 and z in (-46, -40):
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
    for i in range(-2, 3):
        b(i * 1.85, 1, 17.4, 0.92, 5 - abs(i), 0.16, ICE)
    finish("wall")
