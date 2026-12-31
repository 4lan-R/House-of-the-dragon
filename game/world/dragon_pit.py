"""Three basalt terraces east of the Lower Ward."""

from math import cos, hypot, sin, tau
from random import Random

NAME = "Dragon Pit"
CENTER = 214
RADIUS = 20
SPAWN = (CENTER - 17, 0, 0)
CUES = ("Bow", "Spread wings", "Breathe fire")
CENTERS = (CENTER, CENTER + 48, CENTER + 96)
SIZES = ((0.34, 0.34), (0.54, 0.72), (0.95,))
STEPS = 6
RUN = 2
LANDING = (CENTERS[1] - CENTER - STEPS * RUN) // 2
ROOSTS = ((-10, 10), (-10, 10), (0,))
RINGS = (6, 6, 10)
PAIR_STATIONS = ((-8, -10), (-9, -5), (8, 10))
STATIONS = (
    PAIR_STATIONS,
    (*PAIR_STATIONS[:2], (10, 9)),
    ((-8, -8), (-11, -3), (-8, 8)),
)


def tier(x):
    return sum(x >= c + LANDING + STEPS * RUN for c in CENTERS[:-1])


def height(x, z):
    if 90 < x < CENTER - LANDING and abs(z) <= 6:
        return 0
    for i, c in enumerate(CENTERS):
        dx = x - c
        if i < len(CENTERS) - 1 and LANDING <= dx < LANDING + STEPS * RUN:
            return i * STEPS + 1 + int((dx - LANDING) // RUN) if abs(z) <= 4 else None
        if hypot(dx, z) <= RADIUS and (not i or dx >= -LANDING):
            return i * STEPS
    return None


def contains(x, z):
    return height(x, z) is not None


def floor(b):
    rng = Random(219)
    for x in range(93, CENTER - LANDING, 2):
        b(x, -1, 0, 2, 1, 16, "857782")
        b(x, -0.99, 0, 2, 1, 6, "aa8975")
    for i, c in enumerate(CENTERS):
        y = i * STEPS
        for dx in range(-19, 21, 2):
            for z in range(-20, 21, 2):
                r = hypot(dx, z)
                if r > RADIUS + 1 or (
                    abs(z) <= 4
                    and (dx < -LANDING or (dx > LANDING and i < len(CENTERS) - 1))
                ):
                    continue
                tint = rng.choice(("776976", "857782", "81737a"))
                if r < 14 or any(hypot(dx, z - rz) < 6 for rz in ROOSTS[i]):
                    tint = rng.choice(("b68f77", "bf997c", "c59e81"))
                elif abs(z) <= 2:
                    tint = "aa8975"
                b(c + dx, -1, z, 2, y + 1, 2, tint)
        for z in ROOSTS[i]:
            radius = RINGS[i]
            for j in range(radius * 10):
                a = j * tau / (radius * 10)
                for r, w, tint in (
                    (radius, 0.74, "423447"),
                    (radius - 0.2, 0.36, "eda04d"),
                ):
                    b(
                        c + r * cos(a),
                        y + (0 if r == 6 else 0.012),
                        z + r * sin(a),
                        w,
                        0.025,
                        w,
                        tint,
                    )
        for dx, z in STATIONS[i]:
            b(c + dx, y + 0.04, z, 2.25, 0.04, 2.25, "393042")
            b(c + dx, y + 0.08, z, 2.04, 0.02, 2.04, "f4bd59")
            b(c + dx, y + 0.10, z, 1.78, 0.01, 1.78, "6a3839")
        if i == len(CENTERS) - 1:
            continue
        for j in range(STEPS):
            x = c + LANDING + (j + 0.5) * RUN
            top = y + j + 1
            b(x, -1, 0, RUN, top + 1, 8, "675666")
            b(x, top - 0.19, 0, RUN, 0.19, 8, "ac9791")
            for side in (-1, 1):
                b(x, top - 0.22, side * 3.6, RUN, 0.24, 0.32, "efb052")


def buildings(b, finish):
    rng = Random(423)

    def basalt(x, z, w, layers, base=0):
        for j in range(layers):
            width = w * (1 - j * 0.09)
            b(
                x + j * 0.14,
                base + 1.52 * j,
                z,
                width,
                1.55,
                width * 0.91,
                rng.choice(("514654", "635763", "756473", "574e5d", "463e51")),
            )
        finish("basalt")

    def beacon(x, y, z):
        b(x, y, z, 0.74, 1.9, 0.74, "463945")
        b(x, y + 1.9, z, 1.15, 0.34, 1.15, "cc8441")
        for j, tint in enumerate(("f95123", "ff9526", "ffdd74")):
            b(x, y + 2.24 + j * 0.35, z, 0.87 - j * 0.25, 0.36, 0.87 - j * 0.25, tint)
        finish("beacon")

    for side in (-1, 1):
        for x in range(94, 106, 4):
            basalt(x, side * 7.4, 4.8, rng.randint(2, 5))
        for x in (95, 105):
            beacon(x, 0, side * 4.4)
    for i, c in enumerate(CENTERS):
        y = i * STEPS
        for j in range(40):
            a = tau * j / 40
            if abs(sin(a)) < 0.34 and (cos(a) < 0 or i < len(CENTERS) - 1):
                continue
            basalt(
                c + RADIUS * cos(a),
                RADIUS * sin(a),
                rng.uniform(4.6, 6),
                rng.randint(4, 8),
                y,
            )
        for side in (-1, 1):
            beacon(c - 14, y, side * 4.5)
            beacon(c + 14, y, side * 4.5)
            if i < len(CENTERS) - 1:
                for j in range(STEPS):
                    basalt(c + LANDING + (j + 0.5) * RUN, side * 5.5, 3.3, 3, y + j)
