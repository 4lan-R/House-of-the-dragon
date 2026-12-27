"""Noncombatant residents use the shared character rig."""

from dataclasses import replace
from math import cos, hypot, sin

from ursina import Entity

from game.entities.character import Character
from game.entities.character.mesh import voxel_mesh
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
    townspeople = [Resident(world, i, x, z) for i, (x, z) in enumerate(posts)]
    return townspeople + [
        Traveler(world, side * 110 + lane, sign * 40, mounted)
        for side in (-1, 1)
        for sign in (-1, 1)
        for lane, mounted in ((-1.45, True), (1.45, False))
    ]


def horse(b):
    b(0, -0.06, 0, 0.75, 0.73, 1.74, "844630")
    b(0, 0.38, 0.71, 0.48, 0.82, 0.52, "85452f")
    b(0, 0.72, 0.99, 0.49, 0.53, 0.81, "984f31")
    b(0, 0.58, 1.39, 0.46, 0.31, 0.24, "372629")
    b(0, 0.46, 0.47, 0.25, 0.97, 0.14, "352229")
    b(0, -0.32, -0.94, 0.23, 0.98, 0.21, "352229")
    b(0, 0.3, 0, 0.92, 0.16, 0.94, "283d64")
    for side in (-1, 1):
        b(side * 0.17, 1.03, 0.79, 0.13, 0.24, 0.16, "623428")
        b(side * 0.25, 0.8, 1.1, 0.06, 0.1, 0.08, "151622")
        b(side * 0.43, 0.01, 0, 0.11, 0.52, 0.78, "c89a43")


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
            self.y = 0.95
            for side, leg in zip((-1, 1), (self.left_leg, self.right_leg)):
                leg.x = side * 0.44
                leg.y = 0.24
                leg.rotation_x = 26
            for arm in (self.left_arm, self.right_arm):
                arm.rotation_x = -48
            Entity(parent=self, model=voxel_mesh(horse), double_sided=True)
            Entity(
                parent=self.head,
                model=voxel_mesh(lambda b: b(0, 1.74, 0, 0.72, 0.26, 0.72, "475569")),
                double_sided=True,
            )
            self.hooves = []

            def limb(b):
                b(0, -0.45, 0, 0.19, 0.89, 0.22, "6b3827")
                b(0, -0.87, 0, 0.22, 0.15, 0.26, "2f2525")

            for side in (-1, 1):
                for end in (-1, 1):
                    leg = Entity(
                        parent=self,
                        x=side * 0.25,
                        z=end * 0.62,
                        model=voxel_mesh(limb),
                        double_sided=True,
                    )
                    self.hooves.append((leg, side * end))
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
            for leg, sign in self.hooves:
                leg.rotation_x = sign * 22 * sin(self.phase)
            self.y = 0.95 + 0.035 * sin(2 * self.phase)
        else:
            self.left_leg.z = 0.15 * sin(self.phase)
            self.right_leg.z = -self.left_leg.z
        update_hitbox(self)


def nearby_merchant(body, people):
    return body.y < 2 and any(
        getattr(n, "merchant", False) and hypot(n.x - body.x, n.z - body.z) < 3.5
        for n in people
    )
