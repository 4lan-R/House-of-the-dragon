"""Proximity greetings in the throne hall."""

from math import hypot, pi, sin

from ursina import Entity

from game.core.data import load_data
from game.entities.character.mesh import voxel_mesh
from game.entities.character.roster import LORD_BUILDS, ROYAL_SCALE
from game.entities.royalty import crown
from game.systems.dialogue import Proximity
from game.world.court import BLACK, seats, upper_body
from game.world.northern_court import DISTANCE, FAMILY

LINES = load_data("dialogue/court.json")


class Courtier(Entity):
    def __init__(self, parent, side, z, member, seat=None):
        name, style, cloth, trim, symbol, beard = member
        radius = DISTANCE if seat else 4.85
        super().__init__(
            parent=parent,
            name=name,
            x=side * radius,
            z=z,
            rotation_y=-90 * side,
            scale=seat.scale
            if seat
            else LORD_BUILDS.get(symbol, ROYAL_SCALE.get(name)),
        )
        self.standing_x = side * (radius - 0.94 * self.scale_z)
        self.standing_z = z
        self.clearance_radius = 0.85
        self.rise = 0.15
        self.seated_boot_scale = 1
        if seat:
            self.rise = 0.84 - 0.745 / self.scale_y
            self.seated_boot_scale = 1.08 / self.scale_y
        elif symbol in LORD_BUILDS:
            self.clearance_radius = max(0.85, 0.4 + 0.39 * self.scale_x)
            self.rise = 0.84 - 0.745 / self.scale_y
            self.seated_boot_scale = 1.08 / self.scale_y
        self.line = seat.line if seat else LINES[name]
        self.hip = Entity(parent=self)
        self.torso = Entity(parent=self.hip)
        Entity(
            parent=self.torso,
            y=-0.55,
            double_sided=True,
            model=voxel_mesh(
                lambda box: upper_body(box, style, cloth, trim, symbol, beard)
            ),
        )

        if seat and seat.crowned:
            Entity(
                parent=self.torso, y=-0.55, double_sided=True, model=voxel_mesh(crown)
            )

        def skirt(box):
            box(0, 0, 0.18, 0.65, 0.21, 0.68, cloth)
            box(0, 0, 0.48, 0.66, 0.22, 0.06, trim)

        self.skirt = Entity(parent=self.hip, double_sided=True, model=voxel_mesh(skirt))

        def boots(box):
            for s in (-1, 1):
                box(s * 0.16, 0.255, 0, 0.24, 0.51, 0.24, BLACK)
                box(s * 0.16, 0.09, 0.08, 0.26, 0.18, 0.43, BLACK)

        self.boots = Entity(parent=self, double_sided=True, model=voxel_mesh(boots))
        self.pose(0)

    def pose(self, t):
        self.progress = t
        u = t * t * (3 - 2 * t)
        # Lean over the feet first, then straighten the robe and take a step.
        self.hip.z = 0.94 * u
        self.hip.y = 0.745 / self.scale_y + self.rise * u
        self.torso.rotation_x = 18 * sin(pi * t)
        self.skirt.rotation_x = 12 + 78 * u
        self.boots.scale_y = (1 - u) * self.seated_boot_scale + u
        self.boots.z = 0.43 + 0.51 * u

    def distance(self, hero):
        return hypot(hero.x - self.standing_x, hero.z - self.standing_z)


class Court:
    def __init__(self, parent):
        self.people = [Courtier(parent, side, z, m) for side, z, m in seats() if m[1]]
        self.greeting = Proximity(self.people)

    @property
    def active(self):
        return self.greeting.active

    def reset(self):
        self.greeting.reset()
        for person in self.people:
            person.pose(0)

    def inside(self, hero):
        return hero.y < 1.9 and abs(hero.x) < 5.4 and -5 < hero.z < 10

    def tick(self, hero, dt):
        in_hall = self.inside(hero)
        speaker = self.greeting.tick(hero, dt, enabled=in_hall)
        for person in self.people:
            t = (
                min(1, person.progress + dt / 0.72)
                if person is self.active
                else max(0, person.progress - dt / 0.65)
            )
            if t != person.progress:
                person.pose(t)
        return speaker


class RegionalCourt(Court):
    def __init__(self, parent, region=None):
        self.region = region
        family = region.castle.FAMILY if region else FAMILY
        self.people = [
            Courtier(
                parent,
                s.side,
                s.z,
                (
                    s.name,
                    s.style,
                    s.cloth,
                    s.trim,
                    region.castle.SYMBOL if region else "wolf",
                    s.beard,
                ),
                seat=s,
            )
            for s in family
            if s.style
        ]
        if region:
            for p in self.people:
                p.x, p.z = region.xy(p.x, p.z)
                p.standing_x, p.standing_z = region.xy(p.standing_x, p.standing_z)
                p.rotation_y += region.yaw
        self.greeting = Proximity(self.people)

    def inside(self, hero):
        if self.region:
            x, z = self.region.local(hero.x, hero.z)
            low, high = getattr(self.region.castle, "HALL_RANGE", (7, 17.5))
            return hero.y < 2 and abs(x) < 5.9 and low < z < high
        return hero.y < 2 and abs(hero.x) < 6.3 and 8 < hero.z < 19.7
