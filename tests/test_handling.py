import itertools
from types import SimpleNamespace
from unittest import TestCase

from game.entities.wyvern_style import VEGAAR_SCALE, Handling
from game.systems.collision import CollisionWorld
from game.systems.riding import Riding
from game.world import kings_landing
from game.world.dragon_pit import SIZES


def flight(size, boost):
    dragon = SimpleNamespace(
        x=0, y=40, z=0, rotation_y=0, handling=Handling.for_size(size, SIZES[0][0])
    )
    level = SimpleNamespace(district=kings_landing, collisions=CollisionWorld())
    ride = SimpleNamespace(
        dragon=dragon, level=level, ceiling=60, bank=0, speed=0, boosting=boost
    )
    game = SimpleNamespace(view=SimpleNamespace(yaw=0))
    controls = SimpleNamespace(forward=1, right=1, ascend=True, descend=False)
    for _ in range(120):
        Riding.fly(ride, game, controls, 1 / 60)
    return ride.speed, dragon.rotation_y / 2, (dragon.y - 40) / 2, dragon.handling.lift


class HandlingTests(TestCase):
    def test_size_slows_movement(self):
        sizes = sorted({s for group in SIZES for s in group})
        sizes.append(sizes[-1] * VEGAAR_SCALE)
        for boost in (False, True):
            values = [flight(s, boost) for s in sizes]
            for actual, expected in zip(values[0], (27 if boost else 15, 92, 9, 1)):
                self.assertAlmostEqual(actual, expected)
            for light, heavy in itertools.pairwise(values):
                for a, b in zip(light, heavy):
                    self.assertGreater(a, b)
