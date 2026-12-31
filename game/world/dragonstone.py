"""Dragonstone's basalt coast and caldera share one grid with movement and flight."""

from math import floor, hypot, sin
from random import Random

NAME = "Dragonstone"
CENTER = (208, 368)
BEACH = (CENTER[0], CENTER[1] - 30)
ELDER_ROOST = (CENTER[0], 3, CENTER[1] + 30)
RADII = (62, 48)


def terraces():
    rng = Random(592)
    for i in range(-23, 24):
        for j in range(-27, 28):
            x, z = 3 * i, 2 * j
            radius = hypot(x, z)
            coast = hypot(x / RADII[0], z / RADII[1])
            if coast > 1 + 0.06 * sin(i + j) + rng.uniform(-0.05, 0.05):
                continue

            # The south approach rises one step per tread to the crater lip.
            trail = -24 <= z <= -8 and abs(x - 3 * sin(j / 2)) <= 4.6
            if z <= -26 and abs(x) <= 9:
                height = 0
            elif trail:
                height = (z + 26) // 2
            elif radius < 6:
                height = 7
            else:
                # Broad weathered shelves around the steep volcanic core.
                shelf = hypot(x * 0.82, z) + 1.6 * sin(x / 8 + z / 6)
                height = (
                    0 if shelf >= 38 else 3 if shelf >= 25 else 6 if shelf >= 15 else 9
                )
                # Split summit and eroded sea stacks on the flanks.
                for a, b, peak, slope in (
                    (-9, 6, 28, 1.65),
                    (6, 10, 24, 1.45),
                    (18, -6, 16, 1.55),
                    (-24, -10, 13, 1.9),
                    (27, 10, 12, 2.3),
                    (-15, 24, 14, 2),
                ):
                    height = max(height, int(peak - slope * hypot(x - a, z - b)))
            if abs(x) <= 12 and 18 <= z <= 42:
                height = ELDER_ROOST[1]
            yield (i, j), (height, trail)


CELLS = dict(terraces())


def elevation(x, z):
    a, b = CENTER
    cell = CELLS.get((floor((x - a + 1.5) / 3), floor((z - b + 1) / 2)))
    return cell[0] if cell else None


def terrain(block):
    rng = Random(841)
    for (i, j), (h, trail) in CELLS.items():
        x, z = CENTER[0] + 3 * i, CENTER[1] + 2 * j
        if hypot(3 * i, 2 * j) < 6:
            palette = ("c43d18", "f46720", "952914")
        elif trail:
            palette = ("615550", "71635b", "685c56")
        elif h >= 12:
            palette = ("201f26", "302e36", "39353b")
        elif h:
            palette = ("343037", "413b40", "4b4446", "312d33")
        else:
            palette = ("23242b", "292931", "323036")
        block(x, -8, z, 3, h + 8, 2, rng.choice(palette))
        # Broken incandescent seams in the eastern lava field.
        if i in (4, 5, 6) and -12 <= j <= -5 and rng.random() < 0.55:
            block(x, h, z, 3, 0.008, 0.32, "ad3518")
            block(x + 0.6, h, z + 0.5, 0.18, 0.009, 1, "fa8829")
        elif h == 7 and abs(i) <= 1 and abs(j) <= 2:
            block(x, h, z, 2.6, 0.008, 0.35, "ffb13e")
