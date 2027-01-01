"""Noncombatant residents use the shared character rig."""

from dataclasses import replace
from math import cos, hypot, sin

from ursina import Entity

from game.entities.character import Character
from game.entities.character.mesh import voxel_mesh
from game.entities.guards import guard_style
from game.entities.horse import Horse
from game.systems.collision import update_hitbox


class Resident(Character):
    def __init__(self, parent, i, x, z, *, style=None):
        style = style or replace(
            guard_style(i), outfit=("sage", "linen", "ochre")[i % 3]
        )
        super().__init__(style, parent=parent, position=(x, 0, z))
        self.set_opaque(True)
        self.opacity = 1
        self.home_z = z
        self.direction = 1 if i % 2 else -1
        self.pose_elapsed = 0.0
        self.phase = i
        update_hitbox(self)

    def walk(self, hero, dt):
        z = self.z + self.direction * dt * 0.83
        distance = hypot(self.x - hero.x, z - hero.z)
        if abs(z - self.home_z) > 1.8 or distance < getattr(
            self, "personal_space", 1.05
        ):
            self.direction *= -1
            return
        self.z = z
        update_hitbox(self)
        self.phase += dt * 6
        self.pose_elapsed += dt
        if distance > 20 and self.pose_elapsed < 1 / 15:
            return
        self.pose_elapsed = 0.0
        self.rotation_y = 0 if self.direction > 0 else 180
        stride = sin(self.phase)
        lift = cos(self.phase)
        for sign, leg, arm in (
            (1, self.left_leg, self.left_arm),
            (-1, self.right_leg, self.right_arm),
        ):
            leg.z = sign * 0.13 * stride
            leg.y = max(0, sign * 0.07 * lift)
            arm.rotation_x = -sign * 13 * stride


def residents(world):
    posts = []
    for side in (-1, 1):
        for along in (-53, -23, -3, 24, 53):
            posts.extend(((along, side * 74), (side * 74, along)))
    townspeople = [Resident(world, i, x, z) for i, (x, z) in enumerate(posts)]
    return townspeople + [
        Traveler(world, side * 110 + lane, sign * 40, mounted)
        for side in (-1, 1)
        for sign in (-1, 1)
        for lane, mounted in ((-1.45, True), (1.45, False))
    ]


def pack(b):
    b(0, 1, -0.41, 0.73, 0.83, 0.47, "81452e")
    b(0, 1.5, -0.41, 0.95, 0.28, 0.34, "518575")
    for s in (-1, 1):
        b(s * 0.24, 1.15, -0.42, 0.08, 1.03, 0.5, "e7b557")


class Traveler(Resident):
    """Two dedicated lanes on each causeway leave the road center free."""

    def __init__(self, parent, x, z, mounted):
        super().__init__(parent, 1 if mounted else 2, x, z)
        self.mounted = mounted
        self.merchant = not mounted
        self.direction = 1 if mounted else -1
        self.rotation_y = 0 if mounted else 180
        if mounted:
            self.mount = Horse(self)
            self.y = self.mount.breed.saddle
            for side, leg in zip((-1, 1), (self.left_leg, self.right_leg)):
                leg.x = side * 0.44
                leg.y = 0.24
                leg.rotation_x = 26
            for arm in (self.left_arm, self.right_arm):
                arm.rotation_x = -48
            self.mount.y = 0
            Entity(
                parent=self.head,
                model=voxel_mesh(lambda b: b(0, 1.74, 0, 0.72, 0.26, 0.72, "475569")),
                double_sided=True,
            )
        else:
            Entity(parent=self, model=voxel_mesh(pack), double_sided=True)
        update_hitbox(self)

    def walk(self, hero, dt):
        step = dt * (2.6 if self.mounted else 1.22)
        z = self.z + step * self.direction
        if abs(z - self.home_z) > 29:
            self.direction *= -1
        elif hypot(self.x - hero.x, z - hero.z) < (2 if self.mounted else 1.25):
            return
        else:
            self.z = z
        self.rotation_y = 0 if self.direction > 0 else 180
        self.phase += step * 3.6
        if self.mounted:
            self.mount.stride(step)
            self.y = self.mount.breed.saddle + 0.035 * sin(2 * self.phase)
        else:
            self.left_leg.z = 0.15 * sin(self.phase)
            self.right_leg.z = -self.left_leg.z
        update_hitbox(self)


def nearby_merchant(body, people):
    return body.y < 2 and any(
        getattr(n, "merchant", False) and hypot(n.x - body.x, n.z - body.z) < 3.5
        for n in people
    )
