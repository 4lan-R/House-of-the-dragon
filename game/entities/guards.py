"""The two ranks flanking the castle approach."""

from ursina import Entity

from game.core.data import load_data
from game.entities.character import Appearance, Character
from game.entities.character.equipment import arm_sentry
from game.entities.character.mesh import voxel_mesh
from game.entities.horse import BREEDS, Horse
from game.world.terrain import ground

GUARDS = load_data("characters/guards.json")


def guard_style(index: int, outfit="army_uniform") -> Appearance:
    def pick(field):
        values = GUARDS[field]
        return values[index % len(values)]

    return Appearance(
        skin=pick("skin"),
        hair_color=pick("hair_color"),
        eye_color=GUARDS["eye_color"],
        hairstyle=pick("hairstyle"),
        outfit=outfit,
    )


class Guard(Character):
    def __init__(
        self,
        parent,
        index,
        x,
        z,
        surface=ground,
        *,
        archer=None,
        shield=False,
        weapon="sword",
        outfit="army_uniform",
        knight=False,
        city="King's Landing",
    ):
        y = surface(x, z)
        super().__init__(
            guard_style(index, outfit),
            parent=parent,
            name="guard",
            position=(x, y, z),
            rotation_y=180,
        )
        self.weapon_kind = weapon
        arm_sentry(
            self,
            shield=shield,
            archer=False if knight else (index % 2 == 1 if archer is None else archer),
        )
        self.knight = knight
        if knight:
            self.steed = self.mount = Horse(self, BREEDS[city], index % 3)
            self.sword.enabled = False
            self.spear = Entity(
                add_to_scene_entities=False,
                parent=self,
                model=voxel_mesh(lance),
                double_sided=True,
            )
            self.helm = Entity(
                add_to_scene_entities=False,
                parent=self.mount,
                model=voxel_mesh(lambda b: helm(b, outfit)),
                double_sided=True,
            )
            self.attack_time = 0
            self.lance_pose()

    def reset_steed(self):
        self.mount = self.steed
        self.mount.parent = self
        self.mount.position = (0, self.mount.breed.saddle, 0)
        self.mount.rotation = (0, 0, 0)
        self.mount.hp = self.mount.max_hp
        self.knight = self.mount.enabled = self.helm.enabled = self.spear.enabled = True
        self.sword.enabled = False
        self.lance_pose()

    def lance_pose(self):
        # Draw back, thrust at chest height, then return to a raised carry.
        t = self.attack_time
        lower = min(1, t / 0.28, max(0, (0.86 - t) / 0.26))
        thrust = max(0, 1 - abs(t - 0.46) / 0.16)
        self.spear.position = (
            0.39,
            self.mount.breed.saddle + 0.68 + 0.24 * lower,
            0.16 - 0.38 * lower + 0.98 * thrust,
        )
        self.spear.rotation_x = -53 + lower * 68
        self.right_arm.rotation_x = -22 - 53 * lower


def helm(b, outfit=None):
    plume = "176342" if outfit in ("tyrell", "hightower") else "922943"
    b(0, 1.76, 0, 0.73, 0.23, 0.78, "556579")
    b(0, 1.9, 0, 0.58, 0.1, 0.58, "8997a3")
    b(0, 1.64, 0, 0.77, 0.068, 0.81, "efb741")
    b(0, 1.54, 0.41, 0.072, 0.25, 0.06, "62768a")
    for s in (-1, 1):
        b(s * 0.34, 1.45, 0, 0.09, 0.36, 0.61, "414e63")
    b(0, 2.03, -0.08, 0.11, 0.18, 0.68, plume)
    b(0, 1.93, -0.49, 0.11, 0.2, 0.25, "10442d" if plume == "176342" else "6b1835")


def lance(b):
    b(0, 0, 0.77, 0.082, 0.082, 3.64, "844624")
    for z in (-1, 0.06, 2.35):
        b(0, 0, z, 0.12, 0.12, 0.16, "e2ae48")
    for i in range(5):
        width = 0.24 - i * 0.042
        b(
            0,
            0,
            2.55 + i * 0.115,
            width,
            width * 0.62,
            0.12,
            "def0fa" if i % 2 else "a8becd",
        )


def castle_guard(world):
    return [
        Guard(world, i, side * (2 + 1.3 * rank), 9)
        for i, (side, rank) in enumerate((s, r) for s in (-1, 1) for r in range(5))
    ]
