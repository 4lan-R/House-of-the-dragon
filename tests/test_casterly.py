from itertools import pairwise
from types import SimpleNamespace
from unittest import TestCase

from game.systems.collision import CollisionWorld
from game.world import casterly, eyrie, high_tide, storms_end
from game.world.catalog import WORLDS
from game.world.regions import ROUTES


class RegionalRoutes:
    hall_end = 16

    @classmethod
    def setUpClass(cls):
        r = next(r for r in ROUTES if r.castle is cls.castle)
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
        for path in self.castle.ROADS:
            for (u, v), (a, b) in pairwise(path):
                steps = max(abs(u - a), abs(v - b)) * 4
                for i in range(steps + 1):
                    self.check_point(u + (a - u) * i / steps, v + (b - v) * i / steps)
        for v in range(-37, self.hall_end + 1):
            self.check_point(0, v)

    def test_patrol_space(self):
        a, b = self.realm.direction
        for u, v in self.castle.RESIDENTS:
            for i in range(-18, 19):
                self.check_point(u + a * i / 10, v + b * i / 10)
        for x, z in self.realm.GUARD_POSTS:
            self.assertTrue(self.world.walkable(x, z, 0))


class RockTests(RegionalRoutes, TestCase):
    castle = casterly

    def test_cliff_clearance(self):
        for v in (-10, 0, 12):
            floor, ceiling = self.world.clearance(*self.realm.xy(0, v), 0)
            self.assertEqual(floor, 0)
            self.assertTrue(3 < ceiling < 12)


class EyrieTests(RegionalRoutes, TestCase):
    castle = eyrie

    def test_gap_between_bridges(self):
        for u in (-12, 12):
            self.assertFalse(self.world.walkable(*self.realm.xy(u, -21), 0))


class HarbourTests(RegionalRoutes, TestCase):
    castle = high_tide

    def test_pier_and_open_water(self):
        for side in (-1, 1):
            self.check_point(14 * side, -33)
            self.assertFalse(self.world.walkable(*self.realm.xy(17 * side, -24), 0))


class StormTests(RegionalRoutes, TestCase):
    castle = storms_end
    hall_end = 12

    def test_hall_shelter_and_back_wall(self):
        shelter = WORLDS[self.realm].shelter
        self.assertTrue(shelter(*self.realm.xy(0, 8)))
        self.assertFalse(shelter(*self.realm.xy(0, -8)))
        self.assertFalse(self.world.walkable(*self.realm.xy(0, 14), 0))
