"""Castle Black sentries and the families living north of the Wall."""

from dataclasses import replace
from math import sin

from ursina import Entity

from game.entities.character.equipment import make_bow
from game.entities.character.mesh import voxel_mesh
from game.entities.guards import guard_style
from game.entities.resident import Resident
from game.systems.collision import update_hitbox
from game.world.factions import PATROL_RADIUS, STRENGTH
from game.world.far_north import CAMPS


def helmet(b, commander):
    b(0, 1.74, 0, 0.78, 0.24, 0.76, "17181d")
    b(0, 1.61, 0, 0.84, 0.07, 0.82, "292a30")
    b(0, 1.48, 0.35, 0.065, 0.24, 0.08, "101116")
    for side in (-1, 1):
        b(side * 0.335, 1.4, 0, 0.1, 0.42, 0.68, "111218")
    if commander:
        b(0, 1.96, 0, 0.13, 0.24, 0.68, "090a0d")
        b(0, 2.09, -0.15, 0.16, 0.09, 0.76, "212127")


def cloak(b, commander):
    b(0, 0.68, -0.32, 0.83, 1, 0.12, "090a0e")
    if commander:
        for i in range(-4, 5):
            b(
                i * 0.13,
                1.13 - abs(i) * 0.026,
                0,
                0.15,
                0.22,
                0.64,
                "222329" if i % 2 else "111216",
            )
        b(0, 0.6, -0.4, 1.03, 1.08, 0.1, "141519")


def spear(b):
    b(0, 0.55, 0, 0.065, 2.25, 0.065, "15161b")
    b(0, 1.77, 0, 0.15, 0.28, 0.09, "36373d")
    b(0, 1.95, 0, 0.06, 0.12, 0.06, "24252b")


class Watch(Resident):
    def __init__(self, parent, i, x, z, patrol=False):
        self.faction = "Night's Watch"
        self.commander = i == 0
        self.archer = i >= STRENGTH[self.faction].infantry
        self.patrol = patrol
        style = replace(
            guard_style(i, "wall_watch"), hairstyle="fringe", hair_color="111115"
        )
        super().__init__(parent, i, x, z, style=style)
        self.rotation_y = 180 if z < 150 else 0
        if self.archer:
            weapon = make_bow(self)
            weapon.position = (0.44, 0.84, 0.22)
            weapon.rotation_y = 67
        else:
            weapon = Entity(
                parent=self.right_hand, model=voxel_mesh(spear), double_sided=True
            )
        self.uniform_parts = (
            Entity(
                parent=self.head,
                model=voxel_mesh(lambda b: helmet(b, self.commander)),
                double_sided=True,
            ),
            Entity(
                parent=self,
                model=voxel_mesh(lambda b: cloak(b, self.commander)),
                double_sided=True,
            ),
            weapon,
        )
        self.fade_parts += self.uniform_parts

    def walk(self, hero, dt):
        if (self.x - hero.x) ** 2 + (self.z - hero.z) ** 2 > PATROL_RADIUS**2:
            return
        if self.patrol:
            super().walk(hero, dt)
        else:
            self.phase += dt
            self.head.rotation_y = sin(self.phase * 0.8) * 24


def furs(b, giant):
    for i in range(-3, 4):
        b(
            i * 0.13,
            1.05 - abs(i) * 0.03,
            0,
            0.15,
            0.24,
            0.57,
            "675044" if i % 2 else "89735b",
        )
    b(0, 0.79, -0.28, 0.76, 0.81, 0.13, "523d33")
    if giant:
        for i in range(-2, 3):
            b(i * 0.105, 1.035 + abs(i) * 0.025, 0.31, 0.12, 0.36, 0.16, "463629")


class Villager(Resident):
    def __init__(self, parent, i, x, z, giant=False):
        super().__init__(parent, i, x, z)
        self.body_size = 4 if giant else 1
        self.scale = self.body_size
        self.personal_space = 0.48 + self.body_size * 0.5
        self.rotation_y = 180
        self.fur = Entity(
            parent=self, model=voxel_mesh(lambda b: furs(b, giant)), double_sided=True
        )
        self.fade_parts += (self.fur,)
        update_hitbox(self)


def northern_people(parent):
    strength = STRENGTH["Night's Watch"]
    posts = [
        (-3, 131),
        (-3, 112),
        (3, 112),
        (-6, 139),
        (6, 139),
        (-3, 171),
        (3, 171),
        (3, 182),
        (-3, 182),
        (-6, 123),
        (6, 123),
        (-3, 154),
        (3, 154),
    ]
    if not strength.infantry or strength.mounted or sum(strength) > len(posts):
        raise ValueError("The Watch requires a commander and available foot posts")
    for i, (x, z) in enumerate(posts[: sum(strength)]):
        yield Watch(parent, i, x, z, abs(x) == 6)
    for x, z in CAMPS.values():
        for side in (-1, 1):
            yield Villager(parent, 1 if side < 0 else 2, x + side * 19, z + 5, True)
            for i, dx in enumerate((3, 6, 11)):
                yield Villager(parent, i, x + side * dx, z - 4)
            yield Villager(parent, 4, x + side * 4, z + 4)
