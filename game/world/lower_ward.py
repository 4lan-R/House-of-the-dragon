"""The Lower Ward wraps around the city wall, with a continuous ring road."""

from random import Random

NAME = "Lower Ward"
LIMIT = 90
WALL = 61
ROAD = 78
WOOD = "674437"
ROPE = "ae8e65"


def paving(b):
    rng = Random(211)
    b(0, -1.3, 0, 184, 0.98, 184, "795e46")
    for x in range(-90, 91, 4):
        for z in range(-90, 91, 4):
            radius = max(abs(x), abs(z))
            if radius < 62:
                continue
            road = radius == ROAD or min(abs(x), abs(z)) < 4
            soil = (
                ("b58c62", "c79c6e", "bc9267")
                if road
                else ("998059", "908153", "a78a60")
            )
            b(x, -0.35, z, 4, 0.35, 4, rng.choice(soil))
            if rng.random() < 0.65:
                b(x + rng.uniform(-1, 1), 0, z, 0.5, 0.01, 0.18, "826346")
    from game.world.frontier import bypass

    for side in (-1, 1):
        for i in range(-95, 96, 10):
            for x, z in ((side * 102, i), (i, side * 102)):
                if (
                    bypass(x, z, 12)
                    or (z == 102 and x < -55)
                    or abs(i) < 21
                    or (x == 102 and abs(abs(z) - 78) < 14)
                ):
                    continue
                for j in range(rng.randint(3, 9)):
                    b(
                        x,
                        j * 1.8,
                        z,
                        17 - j * 1.7,
                        1.8,
                        17 - j * 1.7,
                        "77825a" if j < 3 else "878574",
                    )


def cottage(b, finish, rng, x, z):
    side = 1 if x > 0 else -1
    w, d = rng.randint(4, 6), rng.randint(5, 7)
    h = rng.choice((2.6, 3, 3.5))
    wall = rng.choice(("c4a47a", "a98260", "dab78b", "b39272"))
    b(x, 0, z, w, h, d, wall)
    for s in (-1, 1):
        for t in (-1, 1):
            b(x + s * w / 2, 0, z + t * d / 2, 0.22, h, 0.22, WOOD)
        b(x, 0.8, z + s * d / 2, 1.2, 1.1, 0.18, "433339")
        for i in (-1, 0, 1):
            b(x + i * 0.4, 0.8, z + s * (d / 2 + 0.12), 0.12, 1.1, 0.1, WOOD)
    for y in (0, h - 0.2):
        b(x, y, z, w + 0.22, 0.26, d + 0.22, WOOD)
    front = x - side * w / 2
    for i in range(5):
        b(
            front,
            0,
            z - 0.64 + i * 0.32,
            0.21,
            2.1,
            0.31,
            rng.choice(("80513d", "714835")),
        )
    for y in (0.36, 1.69):
        b(front - side * 0.12, y, z, 0.08, 0.15, 1.65, "50382e")
    for i in range(5):
        b(
            x,
            h + i * 0.32,
            z,
            w + 0.85,
            0.34,
            d + 1 - i * (d - 2.2) / 4,
            "927044" if i % 2 else "b08b50",
        )
    for i in range(4):
        b(
            x + side * 0.5,
            h + 0.34 * i + 0.33,
            z + d * (0.46 - i * 0.1),
            1.1,
            0.09,
            0.63,
            "68473c",
        )
    b(x + side * (w / 2 - 0.1), h, z - 1, 0.74, 2.2, 0.74, "85675c")
    finish("cottage")


def buildings(b, finish):
    rng = Random(172)

    # Draw the east and west streets again across the north and south walls.
    def swap(x, y, z, w, h, d, tint):
        b(z, y, x, d, h, w, tint)

    for place in (b, swap):
        for side in (-1, 1):
            for depth in (69, 85):
                for along in range(-60, 61, 15):
                    if along:
                        cottage(
                            place, finish, rng, side * depth, along + rng.randint(-2, 2)
                        )
            for along in (-38, 38):
                x = side * 73
                for t in (-1, 1):
                    place(x, 0, along + t * 2, 0.14, 2.7, 0.14, WOOD)
                place(x, 2.43, along, 0.06, 0.06, 4, ROPE)
                for i, tint in enumerate(("e2ccac", "935649", "687a7f", "dfbd90")):
                    place(
                        x,
                        1.38 + i % 2 * 0.26,
                        along - 1.5 + i,
                        0.08,
                        1.05 - i % 2 * 0.26,
                        0.8,
                        tint,
                    )
                finish("laundry")
            well(place, finish, side * 70)
            for i in range(-90, 91, 3):
                if abs(i) <= 3 or abs(abs(i) - 78) <= 3:
                    continue
                place(side * 90, 0, i, 0.6, 1.8, 3.1, WOOD)
            finish("fence")
    for x in (-69, 69, -85, 85):
        for z in (-69, 69, -85, 85):
            cottage(b, finish, rng, x, z)


def well(b, finish, x):
    for s in (-1, 1):
        b(x + s, 0, 5, 0.36, 0.94, 2.35, "88807c")
        b(x, 0, 5 + s, 2, 0.94, 0.36, "a79b8c")
        b(x + s, 0.94, 5, 0.22, 2, 0.22, WOOD)
    b(x, 0.55, 5, 1.74, 0.04, 1.74, "587e89")
    b(x, 2.7, 5, 2.7, 0.25, 0.32, WOOD)
    b(x, 0.7, 5, 0.07, 2.05, 0.07, ROPE)
    finish("well")
