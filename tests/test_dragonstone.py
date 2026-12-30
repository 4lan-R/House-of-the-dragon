from types import SimpleNamespace
from unittest import TestCase

from game.systems.collision import CollisionWorld
from game.systems.riding import Riding
from game.world import dragonstone, kings_landing
from game.world.catalog import WORLDS
from game.world.frontier import sector


class DragonstoneTests(TestCase):
    def test_beach_landing_and_climb(self):
        spec = WORLDS[kings_landing]
        world = CollisionWorld(surface=spec.surface, limit=spec.limit)
        x, z = dragonstone.BEACH
        rider = SimpleNamespace(
            level=SimpleNamespace(collisions=world), dragon=SimpleNamespace(x=x, z=z)
        )
        self.assertEqual(Riding.landing_height(rider), 0)
        self.assertIsNone(world.ground(x, z - 26))
        for step in range(10):
            tread = z + 4 + 2 * step
            self.assertEqual(world.ground(x, tread), step)
            self.assertTrue(world.walkable(x, tread, step))

    def test_landing_across_island(self):
        spec = WORLDS[kings_landing]
        world = CollisionWorld(surface=spec.surface, limit=spec.limit)
        rider = Riding.__new__(Riding)
        rider.level = SimpleNamespace(
            district=kings_landing, collisions=world, obstacles=[]
        )
        rider.dragon = SimpleNamespace(y=40)
        cx, cz = dragonstone.CENTER
        landed = 0
        for i, j in dragonstone.CELLS:
            rider.dragon.x, rider.dragon.z = cx + 3 * i, cz + 2 * j
            rider.phase = "air"
            rider.input(None, "f")
            if rider.phase == "landing":
                landed += 1
                x, y, z = rider.destination
                self.assertTrue(world.walkable(x, z, y))
                self.assertEqual(y, world.ground(x, z))
        self.assertGreater(landed / len(dragonstone.CELLS), 0.8)

    def test_grid_matches_rendered_terrain(self):
        ground = WORLDS[kings_landing].surface

        def check(x, y, z, w, h, d, tint):
            if y == -8:
                self.assertIs(sector(x, z), kings_landing)
                self.assertEqual(ground(x, z), y + h)

        dragonstone.terrain(check)
