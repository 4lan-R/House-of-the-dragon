"""North-up navigation chart in shared world coordinates."""

from functools import lru_cache
from heapq import heappop, heappush
from itertools import pairwise
from math import cos, dist, sin, tau
from random import Random

from PIL import Image, ImageDraw, ImageFont

from game.world import (
    dragon_pit,
    dragonstone,
    forest_trail,
    kings_landing,
    lower_ward,
    winter_village,
    winterfell,
)
from game.world.frontier import BYPASSES, CAMPS, ORIGIN, RANGES, TRAILS, absolute, yard
from game.world.layout import ARENA_CENTER, MAP_NAME
from game.world.regions import REGIONS, ROUTES
from game.world.wilderness import RIVERS, WOODS

WIDTH, HEIGHT = 1440, 1080
SCALE = 1.96
SITES = {r.NAME: ORIGIN[r] for r in REGIONS}
SITES.update(
    {
        kings_landing.NAME: (0, 0),
        MAP_NAME: absolute(None, *ARENA_CENTER),
        dragon_pit.NAME: (dragon_pit.CENTER, 0),
    }
)
YARDS = {r.NAME: absolute(r, *yard(r)) for r in REGIONS}


def project(x, z, city=True):
    if city is not True:
        x, z = absolute(city or None, x, z)
    return round(696 + x * SCALE), round(600 - z * SCALE)


def unproject(u, v):
    return (u - 696) / SCALE, (600 - v) / SCALE


def roads():
    for street in winter_village.ROADS:
        yield tuple(absolute(winterfell, *p) for p in street)
    yield from BYPASSES
    yield from TRAILS
    yield ((-78, -78), (78, -78), (78, 78), (-78, 78), (-78, -78))
    yield ((-58, 0), (58, 0))
    yield ((0, -58), (0, 110), (ORIGIN[winterfell][0], 110), ORIGIN[winterfell])
    yield ((0, 110), (0, forest_trail.OFFSET), SITES[MAP_NAME])
    yield ((78, 0), (dragon_pit.CENTERS[-1], 0))
    for r in ROUTES:
        x, z = r.xy(0, 78)
        yield (
            ((x, z + r.shift), r.origin, absolute(r, *r.xy(0, 15)))
            if hasattr(r.castle, "ROADS")
            else ((x, z + r.shift), r.origin)
        )
        for path in getattr(r.castle, "ROADS", ()):
            yield tuple(absolute(r, *r.xy(*p)) for p in path)
        yield (absolute(r, *r.xy(0, -44)), YARDS[r.NAME])
    yield ((ORIGIN[winterfell][0], 138), YARDS[winterfell.NAME])


ROADS = tuple(roads())


def network():
    # Split every span at junctions and at short intervals for waypoint snapping.
    edges = {}
    for path in ROADS:
        for a, b in pairwise(path):
            n = max(1, round(dist(a, b)))
            prev = a
            for i in range(1, n + 1):
                point = tuple(x + (y - x) * i / n for x, y in zip(a, b))
                edges.setdefault(prev, set()).add(point)
                edges.setdefault(point, set()).add(prev)
                prev = point
    return edges


GRAPH = network()


@lru_cache(maxsize=32)
def directions(start, end, alternate=False):
    a, b = (min(GRAPH, key=lambda p: dist(p, pt)) for pt in (start, end))
    avoid = set(directions(start, end)) if alternate else set()
    queue = [(0, a)]
    cost = {a: 0}
    prev = {a: None}
    while queue:
        length, u = heappop(queue)
        if length > cost[u]:
            continue
        if u == b:
            result = [end]
            while u is not None:
                result.append(u)
                u = prev[u]
            return [start, *reversed(result)]
        for v in GRAPH[u]:
            d = length + dist(u, v) * (5 if v in avoid else 1)
            if d < cost.get(v, float("inf")):
                cost[v] = d
                prev[v] = u
                heappush(queue, (d, v))
    return []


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


def font(size):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


@lru_cache(maxsize=1)
def draw_map():
    image = Image.new("RGB", (WIDTH, HEIGHT), "#10202b")
    pen = ImageDraw.Draw(image)
    rng = Random(831)

    def area(x, z, w, d, color):
        pen.rectangle(
            (*project(x - w / 2, z + d / 2), *project(x + w / 2, z - d / 2)), color
        )

    def line(path, color, w):
        pen.line([project(*p) for p in path], color, w, joint="curve")

    for i in range(6000):
        x, y = rng.randrange(WIDTH), rng.randrange(HEIGHT)
        pen.line((x, y, x + rng.randrange(2, 15), y), "#182e3a")
    for x in range(-300, 350, 50):
        line(((x, -260), (x, 320)), "#213642", 1)
    for z in range(-250, 330, 50):
        line(((-400, z), (400, z)), "#213642", 1)
    for path in TRAILS:
        line(path, "#32474b", 34)
        line(path, "#536251", 22)

    for x, z, rx, rz, tint in [
        (*ORIGIN[winterfell], 86, 70, "#526979"),
        (0, 175, 40, 39, "#354c46"),
        (0, 0, 116, 117, "#374b48"),
        (176, 0, 88, 27, "#423a41"),
        *[(x, z, 35, 32, "#344749") for x, z in (r.origin for r in ROUTES)],
        *[(x, z, w * 2.8, w * 1.3, "#34434a") for x, z, h, w, *_ in RANGES],
    ]:
        phase = rng.random() * tau
        for j in range(3):
            points = []
            for i in range(90):
                a = tau * i / 90
                radius = (
                    1.12
                    - j * 0.08
                    + 0.06 * sin(a * 7 + phase)
                    + 0.035 * sin(a * 15)
                    + rng.random() * 0.024
                )
                points.append(
                    project(x + rx * radius * cos(a), z + rz * radius * sin(a))
                )
            pen.polygon(points, ("#182f39", "#264047", tint)[j], outline="#47616a")
    for r, (x, z) in ORIGIN.items():
        if r in ROUTES:
            for l, s, h, n in r.land:
                a, b = r.xy((l + h) / 2, (s + n) / 2)
                w, d = r.xy(h - l, n - s)
                area(x + a, z + b, abs(w), abs(d), "#485655")
        else:
            size = 182 if r is kings_landing else 120 if r else 60
            area(x, z, size, size, "#435354" if r is not winterfell else "#6e8290")
    for l, s, r, n in WOODS:
        area((l + r) / 2, (s + n) / 2, r - l, n - s, "#315947" if s > 0 else "#78604b")
    for x, z, length, vertical in RIVERS:
        line(
            ((x, z), (x if vertical else x + length, z + length if vertical else z)),
            "#448aa3",
            12,
        )
    for span in (48, 39, 30, 18):
        area(
            *ORIGIN[winterfell],
            span * 2,
            span * 2,
            "#516473" if span in (48, 30) else "#8295a4",
        )
    for x, z, _, _ in winter_village.HOMES:
        area(*absolute(winterfell, x, z), 7, 6, "#b6c5c9")
    for x in (-30, 30):
        area(*absolute(winterfell, x, -50), 13, 5, "#de9e5b")
    area(0, 0, 122, 122, "#303b43")
    area(0, 118, 27, 54, "#334d43")
    for _, x, z, w, d in footprints():
        area(x, z, w, d, "#697477")
    for x, z, h, w, t, base, rock, cap in RANGES:
        for i in range(-2, 3):
            u, v = project(x + i * w * 0.77, z)
            radius = w * 1.4
            for j, tint in enumerate((base, rock, cap)):
                r = radius * (1 - 0.29 * j)
                pen.polygon(
                    [(u - r, v + r / 2), (u, v - r), (u + r, v + r / 2)], "#" + tint
                )
    # A flight destination with no road connection.
    a, b = dragonstone.CENTER
    for (i, j), (height, _) in dragonstone.CELLS.items():
        tint = "#4e4548" if height < 8 else "#8a7470"
        area(a + 3 * i, b + 2 * j, 3, 2, tint)
    u, v = project(a, b)
    pen.ellipse((u - 10, v - 10, u + 10, v + 10), "#ff762f", "#ffcd81", 2)
    pen.text(
        (u, v - 122),
        dragonstone.NAME.upper(),
        font=font(27),
        anchor="mm",
        fill="#fff7df",
        stroke_width=5,
        stroke_fill="#10202b",
    )
    for x in dragon_pit.CENTERS:
        u, v = project(x, 0)
        pen.ellipse((u - 39, v - 39, u + 39, v + 39), "#584743", "#8b746b", 3)
    for tint, width in (("#162026", 15), ("#c0c7bf", 8), ("#818e90", 4)):
        for path in ROADS:
            line(path, tint, width)
    for name, (x, z) in CAMPS.items():
        u, v = project(x, z)
        pen.polygon(
            [(u, v - 13), (u + 13, v + 10), (u - 13, v + 10)], "#78d4ab", "#132635", 3
        )
        pen.text(
            (u, v - 18),
            name.upper(),
            anchor="mb",
            font=font(18),
            fill="#b9f1cd",
            stroke_width=3,
            stroke_fill="#10202b",
        )
    for x, z in YARDS.values():
        u, v = project(x, z)
        pen.ellipse((u - 15, v - 15, u + 15, v + 15), "#152432", "#ffc96a", 4)
        for s in (-1, 1):
            pen.line((u - 7, v + s * 7, u + 7, v - s * 7), "#ffc96a", 3)
    for name, (x, z) in SITES.items():
        u, v = project(x, z)
        pen.ellipse((u - 17, v - 17, u + 17, v + 17), "#162834", "#f2edde", 4)
        pen.rectangle((u - 6, v - 6, u + 6, v + 6), "#f2edde")
        # Keep the eastern labels clear of the nearby training rings.
        dx = -36 if x < 0 else 36
        dy = -27 if name == dragon_pit.NAME else 0
        if x == 0:
            dx = 30
        if name == kings_landing.NAME:
            dy = -35
            dx = 0
        pen.text(
            (u + dx, v + dy),
            name.upper(),
            font=font(27),
            anchor="mm" if name == kings_landing.NAME else "rm" if dx < 0 else "lm",
            fill="#fff7df",
            stroke_width=5,
            stroke_fill="#10202b",
        )
    pen.text((45, 36), "THE REALMS", font=font(37), fill="#f6cd7b")
    pen.text((45, 88), "NORTH  ^", font=font(21), fill="#99b0bc")
    pen.text((45, 1024), "X   TRAINING ARENA", font=font(23), fill="#ffc96a")
    return image.convert("RGBA")
