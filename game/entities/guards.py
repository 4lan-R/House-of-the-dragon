"""The two ranks flanking the castle approach."""

from game.core.data import load_data
from game.entities.character import Appearance, Character
from game.entities.character.equipment import arm_sentry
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
