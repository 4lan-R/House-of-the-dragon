"""Street patrols stay neutral until a soldier is struck."""

from math import hypot

from game.entities.guards import Guard
from game.systems.collision import update_hitbox
from game.world.kings_landing import ground


def city_guards(world):
    posts = []
    for side in (-1, 1):
        for z in (-49, -34, -22, -17, 22, 39):
            posts.append((side * 3.6, z))
        for z in (-12, 0, 12):
            posts.append((side * 22, z))
        for x in (31, 44, 54):
            posts.append((side * x, 3))
    return [Guard(world, i, x, z, ground) for i, (x, z) in enumerate(posts)]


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
            npc.patrol_dir = 1 if i % 2 else -1

    @property
    def active(self):
        return bool(self.squad)

    @property
    def wave_label(self):
        return "CITY WATCH" if self.active else ""

    def engage(self, npc):
        if not npc.hp or not npc.enabled:
            return False
        for guard in self.actors:
            if (
                guard.hp
                and guard.waiting
                and hypot(guard.x - npc.x, guard.z - npc.z) < 9
            ):
                guard.waiting = False
                self.squad.append(guard)
        return True

    def advance_wave(self, dt):
        if self.active and not any(g.hp for g in self.squad):
            self.stop_attacks()
            self.squad.clear()
        return self.active

    def patrol(self, player, dt):
        for g in self.actors:
            if not g.waiting or not g.hp or abs(g.home.z) == 17:
                continue
            z = g.z + g.patrol_dir * dt * 1.1
            if (
                abs(z - g.home.z) > 2
                or hypot(g.x - player.body.x, z - player.body.z) < 1.05
                or not player.collisions.walkable(g.x, z, 0, ignore=g)
            ):
                g.patrol_dir *= -1
                continue
            g.rotation_y = 0 if g.patrol_dir > 0 else 180
            g.z = z
            update_hitbox(g)
