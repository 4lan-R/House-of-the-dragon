from game.world.layout import LIMIT, TOWERS, WALLS
from game.world.terrain import ground, height
from game.world.vegetation import TREES

# Solid rectangles for movement.
TRUNKS = [(x, z, 0.33, 0.33, height(x, z) + 3 * s) for x, z, s in TREES]
SOLIDS = []
SOLIDS.extend((x, z, w / 2, d / 2, 10) for x, z, w, d in WALLS)
SOLIDS.extend((x, z, 1.5, 1.5, 14) for x, z in TOWERS)
SOLIDS.append((16, 12, 1, 1, 4))


def blocked(x, z, y, radius=0.28):
    if max(abs(x), abs(z)) > LIMIT:
        return True
    return any(
        abs(x - a) < w + radius and abs(z - b) < d + radius and y < h
        for a, b, w, d, h in PLAYER_SOLIDS
    )


PLAYER_SOLIDS = SOLIDS + TRUNKS


def walkable(x: float, z: float, y: float) -> bool:
    h = ground(x, z)
    return h is not None and h <= y and not blocked(x, z, y)
