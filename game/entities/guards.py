"""The two ranks flanking the castle approach."""

from game.entities.character import Appearance, Character
from game.entities.character.equipment import arm_sentry
from game.world.terrain import ground

HAIR = (
    "18131f",
    "d87432",
    "663621",
    "efc158",
    "89344a",
    "bc9363",
    "464568",
    "c04420",
    "647787",
    "eee6d5",
)
SKIN = ("edaf80", "ae6645", "f5c49c", "bc7954", "885034")


def guard_style(index: int) -> Appearance:
    return Appearance(
        skin=SKIN[index % len(SKIN)],
        hair_color=HAIR[index],
        eye_color="000000",
        hairstyle=("fringe", "knot", "swept")[index % 3],
        outfit="army_uniform",
    )


class Guard(Character):
    def __init__(self, parent, index, x, z):
        y = ground(x, z)
        super().__init__(
            guard_style(index),
            parent=parent,
            name="guard",
            position=(x, y, z),
            rotation_y=180,
        )
        self.opacity = 1.0
        arm_sentry(self, archer=index % 2 == 1)
        self.hitbox = ((x - 0.55, x + 0.55), (y, y + 1.89), (z - 0.55, z + 0.55))
        self.boxes = [self.hitbox]


def castle_guard(world):
    return [
        Guard(world, i, side * (2 + 1.3 * rank), 9)
        for i, (side, rank) in enumerate((s, r) for s in (-1, 1) for r in range(5))
    ]
