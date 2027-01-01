"""Player bounds include the diagonal reach of hair, cuffs and boots."""

from math import floor, inf

from game.world.layout import LIMIT
from game.world.terrain import ground

RADIUS = 0.48
HEIGHT = 1.78


def update_hitbox(npc):
    x, y, z = npc.position
    r = 0.59 if getattr(npc, "shield", None) else 0.5
    size = getattr(npc, "body_size", 1)
    r *= size
    npc.hitbox = (
        (x - r, x + r),
        (y, y + size * (2.15 if getattr(npc, "shield", None) else 1.89)),
        (z - r, z + r),
    )
    npc.boxes = [npc.hitbox]


class PatrolGrid:
    """One patrol pass. Guards can move at most one step before the next rebuild."""

    def __init__(self, world, step):
        self.actors = {}
        self.residents = {}
        self.margin = 0.94 + abs(step)
        for actor in world.actors:
            x, _, z = actor.position
            self.actors.setdefault((floor(x / 8), floor(z / 8)), []).append(actor)
        for resident in world.residents:
            x, _, z = resident.position
            self.margin = max(self.margin, getattr(resident, "personal_space", 0.9))
            self.residents.setdefault((floor(x / 8), floor(z / 8)), []).append(resident)

    def nearby(self, cells, x, z):
        r = self.margin
        for i in range(floor((x - r) / 8), floor((x + r) / 8) + 1):
            for j in range(floor((z - r) / 8), floor((z + r) / 8) + 1):
                yield from cells.get((i, j), ())


class CollisionWorld:
    def __init__(self, obstacles=(), *, surface=ground, limit=LIMIT):
        self.ground = surface
        self.limit = limit
        self.actors = []
        self.residents = []
        self.horses = []
        self.courtiers = []
        self.gate = None
        # Index the same voxel boxes used by the renderer, including overhangs.
        self.cells = {}
        self.moving = []
        self.school = None
        self.wild = None
        for item, _ in obstacles:
            if getattr(item, "mobile_obstacle", False):
                self.moving.append(item)
                continue
            if getattr(item, "name", None) == "portcullis":
                self.gate = item
                continue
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

    @staticmethod
    def contains(item, point):
        return any(
            all(lo <= v <= hi for v, (lo, hi) in zip(point, box)) for box in item.boxes
        )

    def projectile_blocked(self, x: float, y: float, z: float, *, ignore=None) -> bool:
        if self.gate and all(
            lo <= v <= hi for v, (lo, hi) in zip((x, y, z), self.gate.hitbox)
        ):
            return True
        if any(
            item is not ignore and item.enabled and self.contains(item, (x, y, z))
            for item in self.moving
        ):
            return True
        terrain = self.ground(x, z)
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
                if (h := self.ground(x + dx, z + dz)) is not None
            ),
            default=-inf,
        )
        ceiling = inf
        if self.gate:
            (left, right), _, (back, front) = self.gate.hitbox
            if (
                left - RADIUS < x < right + RADIUS
                and back - RADIUS < z < front + RADIUS
            ):
                ceiling = self.gate.y - HEIGHT
        for left, right, back, front, bottom, top in self.cells.get(
            (floor(x), floor(z)), ()
        ):
            if left < x < right and back < z < front:
                if bottom >= y + HEIGHT - 0.00001:
                    ceiling = min(ceiling, bottom - HEIGHT)
                else:
                    support = max(support, top)
        return support, ceiling

    def walkable(
        self, x: float, z: float, y: float, *, ignore=None, patrol=None
    ) -> bool:
        if max(abs(x), abs(z)) > self.limit or self.ground(x, z) is None:
            return False
        support, ceiling = self.clearance(x, z, y)
        if y > ceiling + 0.00001 or support > y + 0.00001:
            return False
        for item in self.moving:
            if not item.enabled or item is ignore or abs(x - item.x) > 10:
                continue
            for (left, right), (bottom, top), (back, front) in getattr(
                item, "walk_boxes", item.boxes
            ):
                if (
                    left - RADIUS < x < right + RADIUS
                    and back - RADIUS < z < front + RADIUS
                    and y < top
                    and y + HEIGHT > bottom
                ):
                    return False
        if any(
            n is not ignore
            and (n.x - x) ** 2 + (n.z - z) ** 2 < getattr(n, "personal_space", 0.9) ** 2
            for n in (
                patrol.nearby(patrol.residents, x, z) if patrol else self.residents
            )
        ):
            return False
        if any(
            abs(h.y - y) < 1.8
            and h is not ignore
            and (h.x - x) ** 2 + (h.z - z) ** 2 < 1.05**2
            for h in self.horses
        ):
            return False
        if y < 2 and any(
            (n.standing_x - x) ** 2 + (n.standing_z - z) ** 2 < n.clearance_radius**2
            for n in self.courtiers
        ):
            return False
        return not any(
            actor is not ignore
            and (
                not getattr(actor, "dormant", False)
                or not actor.waiting
                or (abs(actor.home.x - x) < 8 and abs(actor.home.z - z) < 8)
            )
            and actor.enabled
            and actor.hp
            and abs(actor.y - y) < HEIGHT
            and (actor.x - x) ** 2 + (actor.z - z) ** 2 < 0.94**2
            for actor in (patrol.nearby(patrol.actors, x, z) if patrol else self.actors)
        )
