"""Winter town outside the frozen moat. Coordinates are local to Winterfell."""

from itertools import pairwise

SNOW = "f1f8ff"
WOOD = "593d35"
SLATE = "414c61"
GLOW = "ffb353"
RESIDENTS = (
    (-35, -52.5),
    (-29, -52.5),
    (-24, -52.5),
    (30, -50),
    (-18, -50),
    (18, -50),
    (-44, -17),
    (44, 12),
    (-44, 20),
    (44, -26),
)
ROADS = (
    ((-46, -44), (46, -44)),
    ((-40, -44), (-40, -56), (40, -56), (40, -44)),
    ((-46, -44), (-46, 42), (46, 42), (46, -44)),
    ((-20, -56), (-20, -44)),
    ((20, -56), (20, -44)),
)
SEGMENTS = tuple(
    (min(x, a), min(z, b), max(x, a), max(z, b))
    for path in ROADS
    for (x, z), (a, b) in pairwise(path)
)
# Front direction points from the cottage towards the street.
HOMES = tuple(
    lot
    for s in (-1, 1)
    for lot in (
        (s * 10, -38, 0, -1),
        (s * 11, -50, 0, 1),
        (s * 54, -36, -s, 0),
        (s * 54, -17, -s, 0),
        (s * 54, 4, -s, 0),
        (s * 54, 21, -s, 0),
        (s * 38, -18, s, 0),
        (s * 38, 12, s, 0),
    )
)


def on_road(x, z, half=2):
    return any(
        l - half <= x <= r + half and s - half <= z <= n + half
        for l, s, r, n in SEGMENTS
    )


def reserved(x, z):
    return (
        on_road(x, z, 4.3)
        or (z < -34 and abs(x) < 43)
        or any(abs(x - a) < 6 and abs(z - c) < 6 for a, c, _, _ in HOMES)
    )


def cottage(b, finish, lot, index):
    x, z, dx, dz = lot

    def put(u, y, v, w, h, d, color):
        if dx:
            w, d = d, w
        b(x + u * dz + v * dx, y, z - u * dx + v * dz, w, h, d, color)

    wall = ("a47e60", "8b6552", "bf9a74", "926d57")[index % 4]
    roof = ("4c586b", "764d43", "3c5861")[index % 3]
    height = 3.2 + 0.3 * (index % 3)
    put(0, 0, 0, 7.2, 0.55, 5.3, SLATE)
    put(0, 0.55, 0, 7, height - 0.55, 5, wall)
    for s in (-1, 1):
        for t in (-1, 1):
            put(s * 3.43, 0.5, t * 2.44, 0.23, height - 0.5, 0.24, WOOD)
        put(s * 1.8, 1.1, -2.56, 1.35, 1.45, 0.16, WOOD)
        put(s * 1.8, 1.23, -2.66, 1.08, 1.16, 0.09, GLOW)
        put(s * 1.8, 1.22, -2.72, 0.1, 1.2, 0.06, WOOD)
        put(s * 1.8, 1.74, -2.72, 1.12, 0.1, 0.06, WOOD)
        put(s * 1.8, 1.04, -2.69, 1.55, 0.14, 0.42, SNOW)
        put(s * 3.54, 1.13, 0, 0.12, 1.4, 1.4, WOOD)
        put(s * 3.62, 1.26, 0, 0.08, 1.15, 1.13, GLOW)
        put(s * 3.68, 1.26, 0, 0.07, 1.16, 0.09, WOOD)
        put(s * 2, 1.1, 2.54, 1.24, 1.38, 0.12, WOOD)
        put(s * 2, 1.22, 2.62, 1, 1.14, 0.08, GLOW)
        put(s * 2, 1.2, 2.68, 0.09, 1.2, 0.06, WOOD)
        put(s * 2, 1.75, 2.68, 1, 0.1, 0.06, WOOD)
        put(s * 2, 1.04, 2.67, 1.5, 0.12, 0.36, SNOW)
        put(0, height - 0.24, s * 2.54, 7.35, 0.25, 0.2, WOOD)
    put(0, 0, 2.61, 1.62, 2.55, 0.25, WOOD)
    put(0, 0.1, 2.75, 1.29, 2.23, 0.1, "875639")
    put(0.4, 1.15, 2.85, 0.12, 0.17, 0.1, GLOW)
    for i in range(7):
        w = 8.2 - i * 1.1
        y = height + i * 0.44
        put(0, y, 0, w, 0.44, 6.25, roof)
        put(0, y + 0.44, 0, w + 0.04, 0.12, 6.28, SNOW)
    put(2.2, height, -1.4, 0.86, 3.35, 0.85, SLATE)
    put(2.2, height + 3.35, -1.4, 1.12, 0.22, 1.12, SNOW)
    finish("winter_cottage")


def market(b, finish):
    for x, color in ((-35, "2a6675"), (-29, "9d4538"), (-23.8, "41658b")):
        for s in (-1, 1):
            b(x + s * 1.92, 0, -50, 0.18, 3.1, 0.18, WOOD)
        b(x, 0, -49, 4, 1.1, 1.25, WOOD)
        for i in range(9):
            u = x + (i - 4) * 0.5
            b(u, 2.94, -50, 0.5, 0.19, 3.5, color if i % 2 else "eed5a4")
            b(u, 2.55, -48.3, 0.5, 0.39, 0.14, color if i % 2 else "eed5a4")
            if 0 < i < 8:
                b(
                    u,
                    1.1,
                    -49,
                    0.44,
                    0.22 + i % 3 * 0.09,
                    0.77,
                    ("ce6839", "99ab57", "e1aa59")[i % 3],
                )
        finish("stall")
    # Covered stone well beside the west road.
    for s in (-1, 1):
        b(-30 + s * 1.3, 0, -38, 0.38, 0.96, 3, SLATE)
        b(-30, 0, -38 + s * 1.3, 2.22, 0.96, 0.38, SLATE)
        b(-30 + s * 1.3, 0.96, -38, 0.23, 2.2, 0.23, WOOD)
    b(-30, 0.64, -38, 2.22, 0.1, 2.22, "4c8791")
    b(-30, 3.16, -38, 3.6, 0.3, 3.5, WOOD)
    b(-30, 3.46, -38, 3.7, 0.18, 3.6, SNOW)
    finish("well")


def forge(b, finish):
    for x in (24, 36):
        for z in (-52, -48):
            b(x, 0, z, 0.35, 4, 0.35, WOOD)
    for i in range(5):
        b(30, 4 + i * 0.42, -50, 13, 0.42, 6 - i, SLATE)
        b(30, 4.42 + i * 0.42, -50, 13.05, 0.12, 6.03 - i, SNOW)
    b(33, 0, -51, 3.5, 1, 2.6, SLATE)
    b(33, 1, -52, 3.5, 3, 0.6, SLATE)
    b(33, 4, -52, 1.5, 3.6, 1.4, SLATE)
    b(33, 7.6, -52, 1.8, 0.22, 1.7, SNOW)
    for i in range(7):
        b(
            31.8 + i * 0.4,
            1,
            -50.4,
            0.39,
            0.5 + i % 3 * 0.24,
            0.85,
            "ff7426" if i % 2 else GLOW,
        )
    b(27, 0, -49, 1.2, 0.85, 1.2, WOOD)
    b(27, 0.85, -49, 0.95, 0.5, 0.85, "252c38")
    b(27, 1.35, -49, 2, 0.34, 0.9, "393d4d")
    finish("forge")


def buildings(b, finish, torch):
    for i, lot in enumerate(HOMES):
        cottage(b, finish, lot, i)
    market(b, finish)
    forge(b, finish)
    # Split logs stacked by the smithy, with cut ends facing the lane.
    for row in range(3):
        for i in range(6 - row):
            x = 28 + i * 0.57 + row * 0.28
            b(x, row * 0.52, -38, 0.55, 0.52, 3.1, WOOD)
            b(x, row * 0.52 + 0.05, -39.58, 0.45, 0.42, 0.09, "bc8a59")
    b(29.42, 1.56, -38, 2.32, 0.15, 3.18, SNOW)
    finish("logs")
    for side in (-1, 1):
        for x, z in (
            (4, -47),
            (16, -41),
            (36, -41),
            (43, -39),
            (43, -1),
            (43, 33),
            (23, 45),
            (36, -59),
        ):
            torch(b, finish, x * side, z)


def location(x, z):
    if -56 < z < -44 and 20 < abs(x) < 40:
        return "WINTER MARKET" if x < 0 else "VILLAGE FORGE"
    if -60 <= z <= -34 and abs(x) < 49:
        return "WINTER TOWN   /   MARKET WEST   /   FORGE EAST"
    if on_road(x, z, 3):
        return "WINTERFELL   /   MOAT ROAD"
    return None
