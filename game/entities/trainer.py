from dataclasses import replace

from game.entities.character import HERO, Character
from game.entities.character.equipment import arm_sentry
from game.world.layout import ARENA_CENTER
from game.world.terrain import ground


class MainTrainer(Character):
    def __init__(self, parent):
        x, z = ARENA_CENTER
        y = ground(x, z)
        super().__init__(
            replace(HERO, hair_color="ffffff"),
            name="main_trainer",
            parent=parent,
            position=(x, y, z),
            rotation_y=180,
            scale=1.22,
        )
        arm_sentry(self, shield=True)
