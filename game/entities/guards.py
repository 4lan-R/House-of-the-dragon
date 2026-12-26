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


def guard_style(index: int, outfit="army_uniform") -> Appearance:
    return Appearance(
        skin=SKIN[index % len(SKIN)],
        hair_color=HAIR[index % len(HAIR)],
        eye_color="000000",
        hairstyle=("fringe", "knot", "swept")[index % 3],
        outfit=outfit,
    )


class Guard(Character):
    def __init__(
        self, parent, index, x, z, surface=ground, *, archer=None, outfit="army_uniform"
    ):
        y = surface(x, z)
        super().__init__(
            guard_style(index, outfit),
            parent=parent,
            name="guard",
            position=(x, y, z),
            rotation_y=180,
        )
        arm_sentry(self, archer=index % 2 == 1 if archer is None else archer)


def castle_guard(world):
    return [
        Guard(world, i, side * (2 + 1.3 * rank), 9)
        for i, (side, rank) in enumerate((s, r) for s in (-1, 1) for r in range(5))
    ]
