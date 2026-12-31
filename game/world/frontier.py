"""Shared world coordinates for flight, causeways and training yards."""

from itertools import pairwise
from math import hypot
from random import Random

from game.world import far_north, forest_trail, kings_landing, north_road, winterfell
from game.world.realms import HANDOFF
from game.world.regions import REGIONS, ROUTES

ORIGIN = {
    kings_landing: (0, 0),
    None: (0, forest_trail.OFFSET),
    winterfell: (-north_road.WEST, north_road.OFFSET),
    **{r: r.origin for r in ROUTES},
}
BOUNDS = (-480, -480, 490, north_road.OFFSET + far_north.END + 10)
# The outer causeways meet the castle bridges before their level boundaries.
BYPASSES = (
    (
        (-78, 78),
        (-110, 78),
        (-110, 0),
        (-110, -78),
        (-110, -110),
        (0, -110),
        (110, -110),
        (110, -78),
        (110, 0),
        (110, 78),
        (110, 110),
        (0, 110),
    ),
    ((-110, -78), (-78, -78), (-78, -110)),
    ((78, -78), (78, -110)),
    ((78, 78), (78, 110)),
)
SPANS = [
    (min(x, a), min(z, b), max(x, a), max(z, b))
    for path in BYPASSES
    for (x, z), (a, b) in pairwise(path)
]


# A winding coast road and a pass through the green foothills.
TRAILS = (
    (
        (-110, -55),
        (-126, -60),
        (-120, -86),
        (-146, -101),
        (-149, -118),
        (-127, -135),
        (-91, -135),
        (-73, -124),
        (-57, -110),
    ),
    (
        (35, 110),
        (49, 121),
        (68, 123),
        (77, 147),
        (94, 156),
        (109, 143),
        (104, 123),
        (110, 110),
    ),
    ((53, -110), (55, -129), (60, -137), (91, -136), (112, -115), (110, -78)),
)
CAMPS = {"Westwatch": (-149, -118), "Pine Pass": (94, 156), "Saltwind": (60, -137)}


# Unmarked paths branch away from the signed roads and supply camps.
HIDDEN = (
    ((68, 123), (60, 128), (60, 147), (77, 147)),
    ((60, 147), (61, 158)),
    ((77, 147), (88, 141), (88, 126)),
    ((-149, -118), (-142, -112), (-136, -112), (-136, -118)),
    ((-127, -135), (-119, -140), (-119, -148)),
)
HIDEOUTS = ((61, 158), (-119, -148))


def trail_tiles(paths=TRAILS):
    tiles = set()
    for path in paths:
        for (a, b), (c, d) in pairwise(path):
            steps = max(abs(c - a), abs(d - b))
            for i in range(steps + 1):
                tiles.add(
                    (round(a + (c - a) * i / steps), round(b + (d - b) * i / steps))
                )
    return tiles


def widen(tiles, radius):
    offsets = range(-radius, radius + 1)
    return {(x + i, z + j) for x, z in tiles for i in offsets for j in offsets}


TILES = trail_tiles()
TRACK = widen(TILES, 2)
SECRET = widen(trail_tiles(HIDDEN), 1)
CLEARINGS = {
    (x + i, z + j)
    for x, z in HIDEOUTS
    for i in range(-7, 8)
    for j in range(-7, 8)
    if i * i + j * j <= 49
}
PATHS = TRACK | SECRET | CLEARINGS


def at_camp(x, z):
    return next(
        (name for name, (a, b) in CAMPS.items() if hypot(a - x, b - z) < 8), None
    )


def bypass(x, z, margin=2.5):
    if (round(x), round(z)) in PATHS or at_camp(x, z):
        return True
    return any(
        l - margin <= x <= r + margin and s - margin <= z <= n + margin
        for l, s, r, n in SPANS
    )


def causeways(b):
    for x, z in CAMPS.values():
        for i in range(-8, 9):
            b(x + i, -8, z, 1, 8, 2 * (68 - i * i) ** 0.5, "9a835f")
        for dx in (-5, 5):
            b(x + dx, 0, z, 0.4, 3.5, 0.4, "583c32")
            b(x + dx, 3.5, z, 0.9, 0.8, 0.9, "ffb643")
        b(x, 0, z + 3, 2, 0.9, 1, "683b29")
        b(x, 0.9, z + 3, 2.1, 0.2, 1.1, "ffca61")

    # Keep the exposed border above the ward tiles (0) and bridge planks (0.04).
    rim = 0.055
    for l, s, r, n in SPANS:
        x, z = (l + r) / 2, (s + n) / 2
        b(x, -3, z, r - l + 6, 3 + rim, n - s + 6, "66554b")
        b(x, rim, z, r - l + 5, 0.035, n - s + 5, "d7b77f")
        for i in range(5, r - l + n - s, 9):
            for side in (-3, 3):
                a, c = (l + i, s + side) if r > l else (l + side, s + i)
                b(a, -5, c, 0.55, 6, 0.55, "473b38")
                b(a, 1, c, 0.55, 0.42, 0.55, "ffbf55")


def absolute(region, x, z):
    ox, oz = ORIGIN[region]
    return x + ox, z + oz


def sector(x, z):
    # The road to Winterfell turns north well south of the castle.
    if -north_road.WEST - 156 <= x < -40 and 104 <= z <= BOUNDS[3]:
        return winterfell
    if abs(x) <= 36 and z > forest_trail.SOUTH + forest_trail.LENGTH / 2:
        return None
    for r in ROUTES:
        u, v = r.local(x, z - r.shift)
        if abs(u) <= 48 and v > HANDOFF:
            return r
    return kings_landing


def yard(region):
    return (20, north_road.ARENA_Z) if region is winterfell else region.xy(17, -44)


MASTERS = ("Harl Snow", "Roland Hill", "Alar Stone", "Corlys Waters", "Bryce Storm")
COLORS = ("96ccec", "db7441", "93b4ef", "51cfbc", "e7b449")


def arena_ground(region, x, z):
    cx, cz = yard(region)
    if abs(x - cx) <= 10 and abs(z - cz) <= 9:
        return True
    u, v = (x, z - north_road.ARENA_Z) if region is winterfell else region.local(x, z)
    return 0 <= u <= 20 and abs(v if region is winterfell else v + 44) <= 2.5


def arena_floor(region, b):
    cx, cz = yard(region)
    tint = COLORS[REGIONS.index(region)]
    # Only fill the gap between the main road and the edge of the arena.
    if region is winterfell:
        start, end = north_road.HALF, cx - 10
        b((start + end) / 2, -3, cz, end - start, 3, 5, "b8a68c")
    else:
        start = 3.5  # Half the width of the plank bridge.
        end = 17 - (9 if region.direction[0] else 10)
        region.block(b)((start + end) / 2, -4, -44, end - start, 4, 5, "b8a68c")
    b(cx, -6, cz, 20, 6, 18, "67534b")
    for i in range(-10, 10):
        for j in range(-9, 9):
            r = hypot(i + 0.5, j + 0.5)
            color = (
                tint
                if 5.5 < r < 6.5 or r < 1
                else ("bb9166" if r < 6 else ("76655b", "857366")[(i + j) % 2])
            )
            b(cx + i + 0.5, 0, cz + j + 0.5, 1, 0.025, 1, color)
    for dx in (-9, 9):
        for dz in (-8, 8):
            b(cx + dx, 0, cz + dz, 0.26, 5, 0.26, "453334")
            b(cx + dx, 3, cz + dz, 1.65, 2, 0.15, tint)
            b(cx + dx, 3.8, cz + dz, 1.7, 0.34, 0.18, "ffdf93")


# center, relief, width, taper, rock, upper stone, summit
RANGES = (
    (-265, 210, 30, 16, 0.9, "455569", "8699ac", "effaff"),
    (-204, 34, 24, 13, 0.38, "873e2c", "bb6239", "e8aa60"),
    (144, 125, 30, 10, 0.96, "4c556c", "8590ac", "d7e7ff"),
    (249, -126, 16, 17, 0.25, "627d80", "aec4bd", "f3ebce"),
    (-50, -165, 27, 14, 0.7, "34313e", "545266", "91869a"),
    (145, -33, 22, 12, 0.85, "302634", "523542", "e46432"),
    (39, 145, 15, 7, 0.88, "555540", "777759", "929c55"),
    (83, 181, 23, 12, 0.94, "354844", "527364", "d2e3dc"),
    (-117, -174, 19, 13, 0.54, "483d3d", "8c5542", "db9460"),
    (88, -168, 14, 12, 0.35, "515b66", "81918c", "dfd9ba"),
    (-158, 251, 27, 23, 0.85, "435565", "8492a4", "eaf4f9"),
    (54, 255, 19, 14, 0.72, "354844", "527364", "acb8a9"),
    (287, 127, 28, 20, 0.93, "364c52", "637783", "dae5ee"),
    (-285, -74, 26, 22, 0.74, "60403a", "9a6756", "d5aa72"),
    (58, -258, 24, 17, 0.76, "393839", "5d5656", "977566"),
    (-161, -75, 20, 15, 0.65, "804636", "af6c49", "cc975f"),
)


def ridges():
    rng = Random(807)
    for x, z, h, w, taper, base, rock, cap in RANGES:
        for i in range(-2, 3):
            height = h if i == 0 else rng.uniform(0.45, 0.85) * h
            a, c = x + i * w * 0.77, z + rng.uniform(-5, 5)
            for j in range(10):
                width = w * (1 - j * taper / 10)
                yield (
                    a,
                    j * height / 10,
                    c,
                    width,
                    height / 10,
                    width * 0.9,
                    cap if j >= 8 else rock if j >= 4 else base,
                )
                a += rng.uniform(-0.55, 0.55)
                c += rng.uniform(-0.45, 0.45)


ROCKS = tuple(ridges())
