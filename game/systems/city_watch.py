"""Street patrols stay neutral until a soldier is struck."""

from math import hypot

from game.entities.guards import Guard
from game.systems.collision import PatrolGrid, update_hitbox
from game.world.factions import COMBAT_RADIUS, PATROL_RADIUS, STRENGTH
from game.world.frontier import HIDEOUTS
from game.world.kings_landing import WALL_HEIGHT, WALL_PATH, ground


def city_guards(world):
    posts = []
    for side in (-1, 1):
        for z in (-49, -34, -22, -17, 22, 39):
            posts.append((side * 3.6, -46 if side == 1 and z == -49 else z))
        for z in (-12, 0, 12):
            posts.append((side * 22, z))
        for x in (31, 44, 54):
            posts.append((side * x, 3))
    strength = STRENGTH["Targaryen"]
    # The six main avenue posts have space for a steed.
    riders = [
        i for i, (x, z) in enumerate(posts) if abs(x) == 3.6 and abs(z) in (22, 34, 39)
    ]
    riders += [i for i in range(len(posts)) if i not in riders]
    foot = strength.infantry + strength.mounted
    guards = []
    for i, (x, z) in enumerate(posts[:foot]):
        guards.append(
            Guard(
                world,
                i,
                x,
                z,
                ground,
                knight=i in riders[: strength.mounted],
                archer=False,
            )
        )
    wall_roles = ["archer"] * strength.archers + ["infantry"] * (foot - len(guards))
    if len(wall_roles) > 12 or strength.mounted > len(posts):
        raise ValueError("Capital roster exceeds available guard posts")
    for side in (-1, 1):
        for along in (-42, -12, 12, 42):
            for axis in ("x", "z"):
                if axis == "z" and along in (-12, 12):
                    continue
                x, z = (
                    (along, side * WALL_PATH)
                    if axis == "x"
                    else (side * WALL_PATH, along)
                )
                if not wall_roles:
                    continue
                guard = Guard(
                    world,
                    len(guards),
                    x,
                    z,
                    lambda x, z: WALL_HEIGHT,
                    archer=wall_roles.pop(0) == "archer",
                )
                guard.wall_axis = axis
                guard.patrol_span = 3 if side > 0 and abs(along) == 12 else 5
                guards.append(guard)
    for guard in guards:
        guard.faction = "Targaryen"
    for x, z in HIDEOUTS:
        for dx in (-2, 2):
            outlaw = Guard(
                world,
                len(guards),
                x + dx,
                z - 2 if z > 0 else z + 3,
                ground,
                archer=False,
                outfit="ochre",
            )
            outlaw.bandit = True
            guards.append(outlaw)
    return guards


class CityWatch:
    trainer = None
    lesson = None

    def __init__(self, actors, stop_attacks):
        self.actors = actors
        self.stop_attacks = stop_attacks

    def reset(self):
        self.squad = []
        for i, npc in enumerate(self.actors):
            npc.waiting = True
            npc.dormant = False
            npc.patrol_dir = 1 if i % 2 else -1

    @property
    def active(self):
        return bool(self.squad)

    @property
    def wave_label(self):
        if any(getattr(g, "bandit", False) and g.hp for g in self.squad):
            return "BANDITS"
        return getattr(self.squad[0], "house", "CITY WATCH") if self.active else ""

    def engage(self, npc):
        if not npc.hp or not npc.enabled:
            return False
        for guard in self.actors:
            if (
                guard.hp
                and guard.waiting
                and getattr(guard, "faction", None) == getattr(npc, "faction", None)
                and getattr(guard, "bandit", False) == getattr(npc, "bandit", False)
                and hypot(guard.x - npc.x, guard.z - npc.z) < 9
            ):
                guard.waiting = False
                guard.dormant = False
                self.squad.append(guard)
        return True

    def advance_wave(self, dt):
        if self.active and not any(g.hp for g in self.squad):
            self.stop_attacks()
            self.squad.clear()
        return self.active

    def patrol(self, player, dt):
        px, pz = player.body.x, player.body.z
        grid = None
        for g in self.actors:
            if g.hp:
                pos = g.home if g.waiting else g.position
                radius = PATROL_RADIUS if g.waiting else COMBAT_RADIUS
                g.dormant = (pos.x - px) ** 2 + (pos.z - pz) ** 2 > radius**2
                if g.dormant:
                    continue
            if not g.waiting or not g.hp or abs(g.home.z) == 17:
                continue
            if (
                getattr(g, "bandit", False)
                and player.body.y < 2
                and hypot(g.x - player.body.x, g.z - player.body.z) < 6
            ):
                self.engage(g)
                continue
            if grid is None:
                grid = PatrolGrid(player.collisions, dt * 1.1)
            if hasattr(g, "wall_axis"):
                if not wall_step(
                    g, player, g.patrol_dir * dt * 1.1, g.patrol_span, grid
                ):
                    g.patrol_dir *= -1
                g.rotation_y = (90 if g.wall_axis == "x" else 0) + (
                    180 if g.patrol_dir < 0 else 0
                )
                continue
            z = g.z + g.patrol_dir * dt * 1.1
            if (
                abs(z - g.home.z) > getattr(g, "patrol_span", 2)
                or hypot(g.x - px, z - pz) < 1.05
                or not player.collisions.walkable(g.x, z, 0, ignore=g, patrol=grid)
            ):
                g.patrol_dir *= -1
                continue
            g.rotation_y = 0 if g.patrol_dir > 0 else 180
            g.z = z
            update_hitbox(g)


def wall_step(guard, player, step, radius, grid=None):
    """Combat archers move outside the patrol pass and use live collisions."""
    axis = guard.wall_axis
    point = guard.position
    setattr(point, axis, getattr(point, axis) + step)
    if abs(getattr(point, axis) - getattr(guard.home, axis)) > radius:
        return False
    world = player.collisions
    if (player.body.position - point).length() < 1.05 or not world.walkable(
        point.x, point.z, point.y, ignore=guard, patrol=grid
    ):
        return False
    if abs(world.clearance(point.x, point.z, point.y)[0] - point.y) > 0.01:
        return False
    guard.position = point
    update_hitbox(guard)
    return True
