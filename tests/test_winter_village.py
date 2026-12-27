from types import SimpleNamespace
from unittest import TestCase

from game.systems.collision import CollisionWorld
from game.ui.atlas import directions
from game.world import winter_village, winterfell
from game.world.frontier import absolute


class VillageTest(TestCase):
    @classmethod
    def setUpClass(cls):
        boxes = []

        def collect(x, y, z, w, h, d, tint):
            if y < 2:
                boxes.append(
                    ((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2))
                )

        winterfell.buildings(collect, lambda kind: None)
        cls.world = CollisionWorld(
            [(SimpleNamespace(boxes=boxes), None)],
            surface=winterfell.ground,
            limit=winterfell.LIMIT,
        )

    def test_streets_are_clear(self):
        for l, s, r, n in winter_village.SEGMENTS:
            for x in range(l, r + 1):
                for z in range(s, n + 1):
                    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        self.assertTrue(
                            self.world.walkable(x + dx, z + dz, 0), (x + dx, z + dz)
                        )

    def test_villager_paces_are_clear(self):
        for x, z in winter_village.RESIDENTS:
            for step in range(-18, 19):
                self.assertTrue(self.world.walkable(x, z + step / 10, 0), (x, z, step))

    def test_street_junctions_have_waypoint_routes(self):
        for road in winter_village.ROADS:
            for x, z in road:
                point = absolute(winterfell, x, z)
                path = directions(absolute(winterfell, 0, -44), point)
                self.assertEqual(path[-2], point)
