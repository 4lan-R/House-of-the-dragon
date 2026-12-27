from itertools import pairwise
from types import SimpleNamespace
from unittest import TestCase

from game.systems.collision import CollisionWorld
from game.world import casterly
from game.world.catalog import WORLDS
from game.world.regions import ROUTES


class RockTests(TestCase):
    @classmethod
    def setUpClass(cls):
        r = next(r for r in ROUTES if r.castle is casterly)
        cls.realm = r
        boxes = []

        def block(x, y, z, w, h, d, tint):
            boxes.append(((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2)))

        r.buildings(block, lambda name: None)
        cls.world = CollisionWorld(
            [(SimpleNamespace(boxes=boxes), None)],
            surface=WORLDS[r].surface,
            limit=r.LIMIT,
        )

    def check_point(self, u, v):
        x, z = self.realm.xy(u, v)
        self.assertTrue(self.world.walkable(x, z, 0), (u, v))

    def test_town_and_hall_routes(self):
        for path in casterly.ROADS:
            for (u, v), (a, b) in pairwise(path):
                steps = max(abs(u - a), abs(v - b)) * 4
                for i in range(steps + 1):
                    self.check_point(u + (a - u) * i / steps, v + (b - v) * i / steps)
        for v in range(-37, 17):
            self.check_point(0, v)
        for v in (-10, 0, 12):
            floor, ceiling = self.world.clearance(*self.realm.xy(0, v), 0)
            self.assertEqual(floor, 0)
            self.assertTrue(3 < ceiling < 12)

    def test_patrol_space(self):
        for u, v in casterly.RESIDENTS:
            for i in range(-18, 19):
                self.check_point(u + i / 10, v)
        for x, z in self.realm.GUARD_POSTS:
            self.assertTrue(self.world.walkable(x, z, 0))
