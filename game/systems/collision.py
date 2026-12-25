"""Player bounds include the diagonal reach of hair, cuffs and boots."""

from math import floor, inf

from game.world.layout import LIMIT
from game.world.terrain import ground

RADIUS = 0.48
HEIGHT = 1.78


def update_hitbox(npc):
    x, y, z = npc.position
    r = 0.59 if npc.shield else 0.5
    npc.hitbox = (
        (x - r, x + r),
        (y, y + (2.15 if npc.shield else 1.89)),
        (z - r, z + r),
    )
    npc.boxes = [npc.hitbox]


class CollisionWorld:
    def __init__(self, obstacles=()):
        self.actors = []
        # Index the same voxel boxes used by the renderer, including overhangs.
        self.cells = {}
        for item, _ in obstacles:
            for (left, right), (bottom, top), (back, front) in item.boxes:
                bounds = (
                    left - RADIUS,
                    right + RADIUS,
                    back - RADIUS,
                    front + RADIUS,
                    bottom,
                    top,
                )
                for i in range(floor(bounds[0]), floor(bounds[1]) + 1):
                    for j in range(floor(bounds[2]), floor(bounds[3]) + 1):
                        self.cells.setdefault((i, j), []).append(bounds)

    def projectile_blocked(self, x: float, y: float, z: float) -> bool:
        terrain = ground(x, z)
        if y <= (-0.45 if terrain is None else terrain):
            return True
        return any(
            left + RADIUS <= x <= right - RADIUS
            and back + RADIUS <= z <= front - RADIUS
            and bottom <= y <= top
            for left, right, back, front, bottom, top in self.cells.get(
                (floor(x), floor(z)), ()
            )
        )

    def clearance(self, x: float, z: float, y: float) -> tuple[float, float]:
        # A footprint narrower than one tile can touch at most four tiles.
        support = max(
            (
                h
                for dx in (-RADIUS, RADIUS)
                for dz in (-RADIUS, RADIUS)
                if (h := ground(x + dx, z + dz)) is not None
            ),
            default=-inf,
        )
        ceiling = inf
        for left, right, back, front, bottom, top in self.cells.get(
            (floor(x), floor(z)), ()
        ):
            if left < x < right and back < z < front:
                if bottom >= y + HEIGHT - 0.00001:
                    ceiling = min(ceiling, bottom - HEIGHT)
                else:
                    support = max(support, top)
        return support, ceiling

    def walkable(self, x: float, z: float, y: float, *, ignore=None) -> bool:
        if max(abs(x), abs(z)) > LIMIT or ground(x, z) is None:
            return False
        support, _ = self.clearance(x, z, y)
        if support > y + 0.00001:
            return False
        return not any(
            actor is not ignore
            and actor.enabled
            and actor.hp
            and abs(actor.y - y) < HEIGHT
            and (actor.x - x) ** 2 + (actor.z - z) ** 2 < 0.94**2
            for actor in self.actors
        )
