from itertools import pairwise
from types import SimpleNamespace
from unittest import TestCase

from game.systems.collision import CollisionWorld
from game.world import kings_landing
from game.world.catalog import WORLDS
from game.world.frontier import CAMPS, HIDDEN, HIDEOUTS, ROCKS, TRAILS, at_camp, sector
from game.world.wilderness import channel, landmarks


class WildernessTests(TestCase):
    @classmethod
    def setUpClass(cls):
        boxes = []

        def block(x, y, z, w, h, d, tint):
            boxes.append(((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2)))

        landmarks(block, lambda kind: None)
        for rock in ROCKS:
            block(*rock)
        spec = WORLDS[kings_landing]
        cls.world = CollisionWorld(
            [(SimpleNamespace(boxes=boxes), None)],
            surface=spec.surface,
            limit=spec.limit,
        )

    def test_trails_are_clear_even_between_tiles(self):
        for path in TRAILS + HIDDEN:
            for (x, z), (a, b) in pairwise(path):
                steps = max(abs(a - x), abs(b - z)) * 4
                for i in range(steps + 1):
                    u = x + (a - x) * i / steps
                    v = z + (b - z) * i / steps
                    self.assertIs(sector(u, v), kings_landing)
                    self.assertTrue(self.world.walkable(u, v, 0), (u, v))

    def test_crossings_and_water(self):
        for x, z in ((60, 136), (73, 136), (81, -136)):
            self.assertTrue(channel(x, z))
            self.assertTrue(self.world.walkable(x, z, 0))
        for x, z in ((66, 136), (81, -146)):
            self.assertTrue(channel(x, z))
            self.assertFalse(self.world.walkable(x, z, 0))

    def test_camps_are_separate(self):
        for name, p in CAMPS.items():
            self.assertEqual(at_camp(*p), name)
        for x, z in HIDEOUTS:
            self.assertIsNone(at_camp(x, z))
            for dx in (-2, 2):
                self.assertTrue(
                    self.world.walkable(x + dx, z - 2 if z > 0 else z + 3, 0)
                )
