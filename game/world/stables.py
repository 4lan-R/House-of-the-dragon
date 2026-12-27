"""Open-front stables. All stall offsets are measured from the middle horse."""

from math import atan2, degrees

from game.world import kings_landing, winterfell

STALLS = (-2.7, 0, 2.7)
SPUR = -44


def layout(district):
    if district is kings_landing:
        return -25, -6, 1, 0
    if district is winterfell:
        return -21, -37, 0, -1
    return *district.xy(-10, SPUR), *district.xy(1, 0)


def stalls(district):
    x, z, dx, dz = layout(district)
    for offset in STALLS:
        yield x + offset * dz, z - offset * dx, degrees(atan2(dx, dz))


def platform(district, b):
    place = district.block(b)
    place(-10, -6, SPUR, 10, 6, 12, "685144")
    place(-4.25, -3, SPUR, 1.5, 3, 5, "926f4d")
    for i in range(12):
        place(-10, 0, SPUR - 5.5 + i, 10, 0.025, 0.97, "b28b61" if i % 2 else "a37c54")


def shed(district, b, finish):
    x, z, dx, dz = layout(district)

    def put(u, y, v, w, h, d, tint):
        if dx:
            w, d = d, w
        b(x + u * dz + v * dx, y, z + v * dz - u * dx, w, h, d, tint)

    oak = "583829"
    put(0, 0, -2, 8.5, 3.6, 0.25, "896044")
    for u in (-4.05, -1.35, 1.35, 4.05):
        for v in (-1.85, 1.9):
            put(u, 0, v, 0.27, 3.65, 0.27, oak)
        for y in (0.42, 1.04):
            put(u, y, 0, 0.18, 0.2, 3.8, "b88754")
    put(0, 3.35, 1.9, 8.6, 0.38, 0.38, oak)
    for i in range(5):
        put(
            0,
            3.72 + i * 0.29,
            0,
            9.2,
            0.3,
            5.35 - i,
            "e3eff7" if district is winterfell else ("533f42", "754338")[i % 2],
        )
    for side in (-1, 1):
        put(side * 4.05, 2.48, 2.12, 0.38, 0.57, 0.32, "ffc15d")
        put(side * 4.05, 3.05, 2.12, 0.48, 0.12, 0.41, oak)
        put(side * 0.42, 3.18, 2.19, 0.18, 0.7, 0.12, "ffca63")
    put(0, 3.04, 2.19, 0.83, 0.18, 0.12, "ffca63")
    finish("stable")
