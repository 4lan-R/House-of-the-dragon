"""North-up parchment map. Both halves of the trail use city coordinates."""

from itertools import pairwise
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw

from game.world import (
    dragon_pit,
    forest_trail,
    kings_landing,
    lower_ward,
    north_road,
    winterfell,
)
from game.world.layout import ARENA_CENTER
from game.world.regions import REGIONS, ROUTES
from game.world.terrain import river
from game.world.vegetation import TREES

WIDTH, HEIGHT = 1440, 1080
SCALE = 3.08
INK = "#452e26"
PAPER = "#edd49b"
GOLD = "#f5c75f"
RED = "#912f30"


def project(x, z, city=True):
    if city is winterfell and z < -60:
        if z <= north_road.BEND or x > north_road.HALF:
            return project(x - north_road.WEST, z + north_road.OFFSET)
        u, v = project(-north_road.WEST, north_road.FORK)
        return u + round(x * SCALE), round(
            v
            + (winterfell.ATLAS[1] - v)
            * (z - north_road.BEND)
            / (-winterfell.LIMIT - north_road.BEND)
        )
    if city in ROUTES:
        _, v = city.local(x, z)
        if v < -30:
            ox, oz = city.origin
            return project(ox + x, oz + z)
    if city in REGIONS:
        return city.ATLAS
    if not city:
        z += forest_trail.OFFSET
    return round(650 + x * SCALE), round(753 - z * SCALE)


def footprints():
    """Use the same generated lots as the world without loading a second scene."""
    lots = []
    parts = []

    def block(x, y, z, w, h, d, tint):
        if y == 0:
            parts.append((x, z, w, d))

    def finish(kind):
        if kind in ("house", "cottage"):
            lots.append((kind, *parts[0]))
        parts.clear()

    kings_landing.buildings(block, finish)
    lower_ward.buildings(block, finish)
    return lots


def draw_map():
    rng = Random(75)
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    pen = ImageDraw.Draw(image)
    # Speckled vellum with a darker double rule at the edges.
    for i in range(42):
        pen.rectangle(
            (i, i, WIDTH - i - 1, HEIGHT - i - 1), outline=(181 + i, 137 + i, 86 + i)
        )
    for _ in range(24000):
        x, y = rng.randrange(WIDTH), rng.randrange(HEIGHT)
        pen.line((x, y, x + rng.randint(1, 4), y), rng.choice(("#dfbe86", "#f6dfa9")))
    for inset in (15, 23):
        pen.rectangle(
            (inset, inset, WIDTH - inset, HEIGHT - inset), outline="#815735", width=3
        )
    for x in (24, WIDTH - 24):
        for y in (24, HEIGHT - 24):
            pen.regular_polygon((x, y, 13), 4, fill=RED, outline=INK)

    def tree(x, y, size):
        pen.line((x, y, x, y - size), INK, 3)
        for n in (0, 1):
            top = y - size * (0.78 + 0.32 * n)
            w = size * (0.38 - 0.08 * n)
            pen.polygon(
                [(x - w, top + size * 0.59), (x, top), (x + w, top + size * 0.59)],
                ("#52603b", "#788248")[n],
                INK,
                2,
            )

    def peak(x, y, h):
        pen.polygon([(x - h, y), (x, y - h), (x + h, y)], "#ba9060", INK, 3)
        pen.polygon([(x, y - h), (x + h, y), (x + h * 0.15, y - h * 0.18)], "#89684c")
        pen.polygon(
            [
                (x - h * 0.43, y - h * 0.58),
                (x, y - h),
                (x + h * 0.37, y - h * 0.63),
                (x + h * 0.09, y - h * 0.72),
                (x - h * 0.12, y - h * 0.57),
                (x - h * 0.19, y - h * 0.69),
            ],
            "#fff0c4",
        )
        for i in range(1, 6):
            pen.line(
                (x - h * i / 7, y - 4, x - h * i / 14, y - h * (1 - i / 7) * 0.6),
                "#856340",
                2,
            )

    for x, y in (
        (290, 245),
        (440, 175),
        (926, 271),
        (1110, 365),
        (200, 684),
        (1160, 944),
        (219, 945),
    ):
        for j in range(4):
            peak(x + j * 41 - 64, y + rng.randint(-25, 25), rng.randint(48, 93))
    for x, y in (
        (235, 327),
        (378, 364),
        (862, 423),
        (1301, 441),
        (240, 806),
        (1090, 623),
        (1265, 933),
    ):
        for j in range(27):
            tree(x + rng.randint(-86, 86), y + j * 3, rng.randint(21, 40))

    def road(points, width):
        pen.line(points, "#906a46", width + 5, joint="curve")
        pen.line(points, "#ffedbe", width, joint="curve")

    def ring(radius):
        return [
            project(x * radius, z * radius)
            for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))
        ]

    road(ring(lower_ward.ROAD), 11)
    road([project(0, -60), project(0, 91)], 19)
    road([project(-60, 0), project(60, 0)], 19)
    for kind, x, z, w, d in footprints():
        u, v = project(x, z)
        a, b = round(w * 1.4), round(d * 1.4)
        roof = (
            rng.choice(("#a64b37", "#c56943", "#954036"))
            if kind == "house"
            else "#996d45"
        )
        pen.rectangle((u - a + 3, v - b + 4, u + a + 3, v + b + 4), "#b18c59")
        pen.rectangle((u - a, v - b, u + a, v + b), roof, INK, 2)
        pen.line((u - a + 2, v, u + a - 2, v), "#f5b06d", 2)
        pen.line((u - a + 1, v + b - 2, u + a - 1, v + b - 2), "#663b2d", 2)

    wall = ring(lower_ward.WALL)
    pen.line(wall, INK, 15, joint="curve")
    pen.line(wall, "#9b8267", 9, joint="curve")
    for a, b in pairwise(wall):
        for i in range(12):
            x = a[0] + (b[0] - a[0]) * i / 12
            y = a[1] + (b[1] - a[1]) * i / 12
            pen.rectangle((x - 7, y - 7, x + 7, y + 7), "#c9ac7c", INK, 2)
    x, y = project(0, lower_ward.WALL)
    pen.rectangle((x - 13, y - 10, x + 13, y + 10), GOLD, INK, 3)
    pen.line((x - 8, y, x + 8, y), INK, 4)

    pen.line((947, 553, 1026, 553), INK, 3)
    pen.line((707, 346, 742, 346), INK, 3)
    for x, z, s in sorted(TREES, key=lambda p: -p[1]):
        tree(*project(x, z, False), round(12 * s))
    water = [project(x, river(x), False) for x in range(-33, 34)]
    pen.line(water, "#436565", 21)
    pen.line(water, "#6c9fa0", 15)
    pen.line(water, "#aed1bd", 3)
    for i in range(0, forest_trail.LENGTH, 3):
        for side in (-1, 1):
            for j in range(3):
                tree(
                    *project(side * (6 + 5 * j), forest_trail.SOUTH + i),
                    rng.randint(18, 29),
                )
    trail = [
        project(forest_trail.path_center(i), forest_trail.SOUTH + i)
        for i in range(forest_trail.LENGTH)
    ]
    road([project(0, 90), *trail, project(0, 16, False)], 10)
    road(
        [
            project(0, north_road.FORK),
            project(-north_road.WEST, north_road.FORK),
            winterfell.ATLAS,
        ],
        11,
    )
    for i in range(0, len(trail), 5):
        x, y = trail[i]
        pen.ellipse((x - 3, y - 3, x + 3, y + 3), RED)
    x, y = project(0, 0, False)
    for j in range(-2, 3):
        pen.rectangle((x - 11, y + j * 5 - 2, x + 11, y + j * 5 + 2), "#aa7246", INK)

    def fort(x, y, r):
        pen.ellipse((x - r, y - r, x + r, y + r), INK, GOLD, 4)
        pen.ellipse((x - r + 7, y - r + 7, x + r - 7, y + r - 7), RED, GOLD, 2)
        for side in (-1, 0, 1):
            u = x + side * r * 0.43
            v = y - r * (0.48 if not side else 0.23)
            pen.rectangle((u - r * 0.17, v, u + r * 0.17, y + r * 0.4), PAPER, INK, 2)
            pen.polygon(
                [(u - r * 0.23, v), (u, v - r * 0.25), (u + r * 0.23, v)], GOLD, INK, 2
            )
            pen.rectangle((u - 2, v + 5, u + 2, v + 12), INK)
        pen.rectangle((x - r * 0.54, y + 2, x + r * 0.54, y + r * 0.46), PAPER, INK, 2)
        pen.ellipse((x - 7, y + 7, x + 7, y + 21), INK)
        pen.rectangle((x - 7, y + 14, x + 7, y + r * 0.46), INK)

    x, y = project(dragon_pit.CENTER, 0)
    road([project(78, 0), project(dragon_pit.CENTERS[-1], 0)], 12)
    for i, c in enumerate(dragon_pit.CENTERS[1:], 2):
        u, v = project(c, 0)
        pen.ellipse((u - 42, v - 42, u + 42, v + 42), INK, GOLD, 4)
        pen.ellipse((u - 34, v - 34, u + 34, v + 34), RED, GOLD, 2)
        for j in range(i):
            a = u + (j - (i - 1) / 2) * 13
            pen.rectangle((a - 3, v - 15, a + 3, v + 15), GOLD)
    pen.ellipse((x - 56, y - 56, x + 56, y + 56), INK, GOLD, 4)
    pen.ellipse((x - 49, y - 49, x + 49, y + 49), RED, GOLD, 2)
    for side in (-1, 1):
        pen.polygon(
            [
                (x + side * i, y + j)
                for i, j in [
                    (0, 3),
                    (19, -29),
                    (43, -14),
                    (28, -11),
                    (25, 2),
                    (13, -2),
                    (9, 16),
                ]
            ],
            GOLD,
            INK,
            2,
        )
    pen.polygon(
        [
            (x + i, y + j)
            for i, j in [
                (-9, -27),
                (0, -16),
                (9, -27),
                (6, -5),
                (10, 9),
                (0, 34),
                (-10, 9),
                (-6, -5),
            ]
        ],
        GOLD,
        INK,
        2,
    )
    for route in ROUTES:
        a, b = route.xy(0, lower_ward.ROAD)
        road([project(a, b + route.shift), route.ATLAS], 10)
    for region in REGIONS:
        fort(*region.ATLAS, 45)
    fort(*project(0, 0), 58)
    fort(*project(*ARENA_CENTER, False), 44)

    x, y = 1220, 178
    for r in (68, 73):
        pen.ellipse((x - r, y - r, x + r, y + r), outline=INK, width=2)
    for i in range(8):
        a = i * pi / 4
        length = 92 if i % 2 == 0 else 55
        tip = (x + sin(a) * length, y - cos(a) * length)
        for sign in (-1, 1):
            pen.polygon(
                [(x, y), tip, (x + cos(a) * sign * 14, y + sin(a) * sign * 14)],
                INK if sign < 0 else PAPER,
                INK,
                2,
            )
    pen.ellipse((x - 9, y - 9, x + 9, y + 9), GOLD, INK, 2)
    return image.convert("RGBA")
