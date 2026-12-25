import unittest

from game.camera.occlusion import entry
from game.systems.collision import CollisionWorld
from game.world.layout import EMBERS, LIMIT, SPAWN
from game.world.terrain import ground

walkable = CollisionWorld().walkable


class WorldTests(unittest.TestCase):
    def test_spawn_and_collectibles(self):
        x, y, z = SPAWN
        self.assertEqual(ground(x, z), y)
        self.assertTrue(walkable(x, z, y))
        for x, z in EMBERS:
            self.assertIsNotNone(ground(x, z))

    def test_river_and_boundary(self):
        self.assertTrue(walkable(0, 0, 0))
        self.assertFalse(walkable(4, 2, 0))
        self.assertFalse(walkable(LIMIT + 1, 0, 10))

    def test_climb_requires_height(self):
        self.assertFalse(walkable(0, 6, 0))
        self.assertTrue(walkable(0, 6, 1))
        self.assertTrue(walkable(0, 5, 1))

    def test_camera_probe(self):
        box = ((-1, 1), (-1, 1), (3, 4))
        self.assertAlmostEqual(entry(box, (0, 0, 0), (0, 0, 1), 8), 2.84)
        self.assertIsNone(entry(box, (0, 0, 0), (0, 0, -1), 8))
        self.assertIsNone(entry(box, (2, 0, 0), (0, 0, 1), 8))
