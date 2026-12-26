"""Proximity greetings in the throne hall."""

import json
from math import hypot, pi, sin
from pathlib import Path

from ursina import Entity

from game.entities.character.mesh import voxel_mesh
from game.world.court import BLACK, LORD_BUILDS, seats, upper_body

LINES = json.loads(
    (Path(__file__).resolve().parents[2] / "data/dialogue/court.json").read_text(
        encoding="utf8"
    )
)


class Courtier(Entity):
    def __init__(self, parent, side, z, member):
        name, style, cloth, trim, symbol, beard = member
        super().__init__(
            parent=parent,
            name=name,
            x=side * 4.85,
            z=z,
            rotation_y=-90 * side,
            scale=LORD_BUILDS.get(symbol, 1.22 if name == "Daemon" else 1.08),
        )
        self.standing_x = side * (4.85 - 0.94 * self.scale_z)
        self.clearance_radius = 0.85
        self.rise = 0.15
        self.seated_boot_scale = 1
        if symbol in LORD_BUILDS:
            self.clearance_radius = max(0.85, 0.4 + 0.39 * self.scale_x)
            self.rise = 0.84 - 0.745 / self.scale_y
            self.seated_boot_scale = 1.08 / self.scale_y
        self.line = LINES[name]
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
        return hypot(hero.x - self.standing_x, hero.z - self.z)


class Court:
    def __init__(self, parent):
        self.people = [Courtier(parent, side, z, m) for side, z, m in seats() if m[1]]
        self.reset()

    def reset(self):
        self.active = None
        self.elapsed = 0
        for person in self.people:
            person.pose(0)

    def tick(self, hero, dt):
        nearest = (
            min(self.people, key=lambda p: p.distance(hero))
            if hero.y < 1.9 and abs(hero.x) < 5.4 and -5 < hero.z < 10
            else None
        )
        if nearest and nearest.distance(hero) > 2.05:
            nearest = None
        if (
            self.active
            and self.active.distance(hero) < 2.55
            and hero.y < 1.9
            and (
                not nearest or self.active.distance(hero) < nearest.distance(hero) + 0.3
            )
        ):
            nearest = self.active
        if nearest != self.active:
            self.active = nearest
            self.elapsed = 0
        self.elapsed += dt
        for person in self.people:
            t = (
                min(1, person.progress + dt / 0.72)
                if person is nearest
                else max(0, person.progress - dt / 0.65)
            )
            if t != person.progress:
                person.pose(t)
        if nearest and self.elapsed > 0.38:
            return nearest
