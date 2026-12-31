"""The Reach and Oldtown in shared mainland coordinates."""

from itertools import pairwise
from random import Random

SITES = {"Highgarden": (-210, -158), "Oldtown": (-290, -264)}
BEACON = (-325, -282)
PIERS = (-310, -290, -270)
ROADS = (
    ((-210, 0), (-210, -228), (-290, -228), (-290, -264)),
    ((-320, -264), (-260, -264)),
    *(((x, -264), (x, -308)) for x in PIERS),
    ((-310, -282), (-318, -282)),
)
SPANS = tuple(
    (min(x, a), min(z, c), max(x, a), max(z, c))
    for path in ROADS
    for (x, z), (a, c) in pairwise(path)
)
FIELDS = tuple((x, z) for x in (-252, -168) for z in (-122, -145, -174, -200))
MILLS = ((-238, -128), (-181, -188))
LAND = frozenset(
    (i, j)
    for i in range(-34, -14)
    for j in range(-29, 0)
    if (-27 <= i and -22 <= j <= -11)
    or (-23 <= i <= -20 and j >= -11)
    or (-26 <= j <= -21 and -31 <= i <= -19)
    or (-29 <= j <= -24 and -33 <= i <= -26)
    or (i == -34 and -28 <= j <= -26)
    or (i == -25 and -27 <= j <= -25)
)


def dock(x, z):
    return -310 <= z < -290 and any(abs(x - u) <= 2.5 for u in PIERS)


def clearing(x, z):
    return (
        any(l - 5 < x < r + 5 and s - 5 < z < n + 5 for l, s, r, n in SPANS)
        or (-265 < x < -154 and -214 < z < -109)
        or (-334 < x < -248 and -292 < z < -235)
    )


def location(x, z):
    if dock(x, z):
        return "OLDTOWN   /   THE DOCKS"
    if abs(x - BEACON[0]) < 10 and abs(z - BEACON[1]) < 10:
        return "OLDTOWN   /   THE HIGHTOWER"
    if (x // 10, z // 10) in LAND:
        if x < -246 and z < -235:
            return "OLDTOWN"
        if abs(x + 210) < 28 and abs(z + 158) < 28:
            return "HIGHGARDEN"
        return "THE REACH"


def terrain(b):
    for i, (l, s, r, n) in enumerate(SPANS):
        s = max(s, -288)
        b(
            (l + r) / 2,
            0,
            (s + n) / 2,
            r - l + 4,
            0.012 + i * 0.002,
            n - s + 4,
            "b99e73" if s > -240 else "9e9480",
        )
    for x, z in FIELDS:
        b(x, -0.02, z, 20, 0.04, 21, "815631")
        for k in range(9):
            b(
                x - 8 + k * 2,
                0.02,
                z,
                1.55,
                0.38,
                20,
                "e2b943" if (z // 26) % 2 else "92af47",
            )
    for x in PIERS:
        for k in range(20):
            b(x, -0.55, -290.5 - k, 5, 0.56, 0.98, "99653e" if k % 2 else "855333")
        for k in range(5):
            for side in (-2.3, 2.3):
                b(x + side, -8, -291 - k * 4, 0.44, 8.6, 0.44, "583b2b")


def garden(b, finish):
    x, z = SITES["Highgarden"]
    for side in (-1, 1):
        for sign in (-1, 1):
            a, c = x + side * 18, z + sign * 18
            for u, v, w, d in (
                (a, z + sign * 10.5, 2, 15),
                (x + side * 10.5, c, 15, 2),
            ):
                b(u, 0, v, w, 6, d, "e4d4ac")
                b(u, 6, v, w + 0.5, 0.7, d + 0.5, "fff1c9")
                finish("wall")
            # Rose beds flank the two avenues.
            for row in () if side == -1 and sign == 1 else (6, 12):
                u, v = x + side * row, z + sign * 10
                b(u, 0, v, 2, 1, 11, "34723d")
                for k in range(-4, 5, 2):
                    b(u, 1, v + k, 1.35, 0.55, 1.3, "ec5572" if row == 6 else "ffcb40")
                finish("hedge")
            tower(b, finish, a, c, 13, 6)
    tower(b, finish, x - 9, z + 9, 26, 8)
    for dx, dz in ((0, 18), (0, -18), (18, 0), (-18, 0)):
        b(x + dx, 5, z + dz, 8 if not dx else 3, 4, 3 if not dx else 8, "f1dfb0")
        b(x + dx, 9, z + dz, 9 if not dx else 4, 1, 4 if not dx else 9, "3c8058")
        finish("wall")


def tower(b, finish, x, z, h, w):
    b(x, 0, z, w, h, w, "efdfba")
    for y in range(4, h, 5):
        b(x, y, z, w + 0.6, 0.5, w + 0.6, "cba564")
        for side in (-1, 1):
            for shift in (-1.5, 1.5):
                b(x + shift, y - 2, z + side * w / 2, 0.85, 1.8, 0.2, "557788")
                b(x + side * w / 2, y - 2, z + shift, 0.2, 1.8, 0.85, "557788")
    for k in range(6):
        width = (w + 2) * (6 - k) / 6
        b(x, h + k, z, width, 1, width, "28664f" if k % 2 else "38815b")
    b(x, h + 6, z, 0.5, 2, 0.5, "ffbd45")
    finish("tower")


def windmill(b, finish, x, z):
    b(x, 0, z, 5, 10, 5, "f1dbb7")
    for k in range(4):
        b(x, 10 + k, z, 7 - 2 * k, 1, 7 - 2 * k, "914730")
    for dy in (-1, 1):
        for dx in (-1, 1):
            for k in range(1, 10):
                b(
                    x + dx * k * 0.55,
                    7 + dy * k * 0.55,
                    z - 3,
                    1.6 if k > 3 else 0.65,
                    0.66,
                    0.4,
                    "eed394" if k > 3 else "5a3924",
                )
    b(x, 6.5, z - 3, 1.5, 1.5, 1, "754630")
    finish("mill")


def port(b, finish):
    rng = Random(208)
    for x in range(-320, -259, 20):
        for z in (-278, -254, -244):
            if x == -320 and z == -278:
                continue
            h = rng.randint(5, 10)
            b(x, 0, z, 9, h, 7, rng.choice(("c79861", "e6c799", "be977c")))
            for y in range(3, h, 3):
                b(x, y, z, 9.4, 0.4, 7.4, "54382c")
                for dx in (-3, 0, 3):
                    b(x + dx, y - 2, z - 3.5, 1.1, 1.55, 0.22, "ffcd68")
            b(x, 0, z - 3.6, 1.7, 2.6, 0.3, "553629")
            for k in range(4):
                b(x, h + k, z, 10, 1, 8 - k * 2, "a34e35" if x % 40 else "475972")
            b(x + 3, h, z, 1, 5, 1, "72524a")
            finish("house")
    for x in (-300, -280, -260):
        for side in (-1, 1):
            a = x + side * 4
            b(a, 0, -286, 0.35, 4, 0.35, "4e392c")
            b(a, 4, -286, 0.85, 1, 0.85, "ffb94a")
            b(a, 5, -286, 1, 0.25, 1, "413635")
            finish("lamp")
        for k in range(7):
            b(x - 3 + k, 3, -269, 1, 0.32, 4, "e4d6ab" if k % 2 else "ab3f30")
        for side in (-1, 1):
            b(x + side * 3, 0, -269, 0.25, 3, 0.25, "54352b")
        b(x, 0, -269, 6, 1.1, 2, "996439")
        finish("stall")
        for k in range(3):
            b(x + k * 1.6, 0, -287, 1.5, 1.5, 1.5, "91613e")
            b(x + k * 1.6, 0.75, -287, 1.6, 0.2, 1.6, "482f22")
        finish("cargo")
    x, z = BEACON
    for k in range(5):
        w = 10 - 1.45 * k
        y = k * 10
        b(x, y, z, w, 10, w, "e4dbbe")
        b(x, y + 9, z, w + 1, 0.9, w + 1, "85786b")
        for side in (-1, 1):
            b(x + side * w / 2, y + 4, z, 0.2, 3, 1, "383e4a")
            b(x, y + 4, z + side * w / 2, 1, 3, 0.2, "383e4a")
    b(x, 50, z, 6, 1, 6, "4e4640")
    for k in range(5):
        b(x, 51 + k, z, 4 - k * 0.8, 1, 4 - k * 0.8, "ffdf62" if k < 3 else "ff832a")
    finish("tower")
    for x in (-300, -280):
        z = -301
        for k in range(4):
            b(x, -8 + k, z, 4 + k, 1, 12 + k * 2, "693e2b" if k < 3 else "bd8550")
        for side in (-1, 1):
            b(x + side * 3.3, -4, z, 0.4, 0.85, 18, "4c3025")
        for k in range(3):
            b(x, -6 + k * 0.5, z - 10 - k, 5 - 1.4 * k, 2.4, 2, "71462e")
        b(x, -4, z + 6, 6, 2.2, 5, "67432a")
        b(x, -1.8, z + 6, 6.5, 0.4, 5.5, "a7794c")
        b(x, -4, z, 0.45, 15, 0.45, "553622")
        for k in range(5):
            b(x, -2 + k * 2, z, 0.45, 2, 11 - k * 1.5, "eee2bb" if k != 2 else "ad5235")
        b(x, 10, z, 0.3, 1.5, 4, "a4382e")
        finish("ship")


def buildings(b, finish):
    garden(b, finish)
    for x, z in MILLS:
        windmill(b, finish, x, z)
    port(b, finish)
