"""Noncombatant residents use the shared character rig."""

from dataclasses import replace
from math import cos, hypot, sin

from game.entities.character import Character
from game.entities.guards import guard_style
from game.systems.collision import update_hitbox


class Resident(Character):
    def __init__(self, parent, i, x, z):
        style = replace(guard_style(i), outfit=("sage", "linen", "ochre")[i % 3])
        super().__init__(style, parent=parent, position=(x, 0, z))
        self.opacity = 1
        self.home_z = z
        self.direction = 1 if i % 2 else -1
        self.phase = i
        update_hitbox(self)

    def walk(self, hero, dt):
        z = self.z + self.direction * dt * 0.83
        if abs(z - self.home_z) > 1.8 or hypot(self.x - hero.x, z - hero.z) < 1.05:
            self.direction *= -1
            return
        self.z = z
        self.rotation_y = 0 if self.direction > 0 else 180
        self.phase += dt * 6
        for sign, leg, arm in (
            (1, self.left_leg, self.left_arm),
            (-1, self.right_leg, self.right_arm),
        ):
            leg.z = sign * 0.13 * sin(self.phase)
            leg.y = max(0, sign * 0.07 * cos(self.phase))
            arm.rotation_x = -sign * 13 * sin(self.phase)
        update_hitbox(self)


def residents(world):
    posts = []
    for side in (-1, 1):
        for along in (-53, -23, -3, 24, 53):
            posts.extend(((along, side * 74), (side * 74, along)))
    return [Resident(world, i, x, z) for i, (x, z) in enumerate(posts)]
