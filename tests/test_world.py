import unittest
from types import SimpleNamespace

from game.camera.occlusion import CameraObstacles, camera_limit, entry
from game.systems.collision import CollisionWorld, PatrolGrid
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

    def test_camera_uses_live_bounds_and_restores_distant_fades(self):
        near = ((-1, 1), (-1, 1), (1, 2))
        far = ((-1, 1), (-1, 1), (100, 101))
        item = SimpleNamespace(enabled=True, opacity=1.0, hitbox=near, boxes=[near])
        obstacles = [(item, far)]
        camera_limit(obstacles, (0, 0, 0), (0, 0, 1), 8, 0.3)
        self.assertEqual(item.alpha, 0.23)
        item.hitbox = far
        item.boxes = [far]
        camera_limit(obstacles, (0, 0, 0), (0, 0, 1), 8, 0.3)
        self.assertEqual(item.alpha, 1.0)

    def test_camera_grid_tracks_fading_objects_and_actor_transfers(self):
        box = ((-1, 1), (-1, 1), (1, 2))
        wall = SimpleNamespace(enabled=True, opacity=1.0, boxes=[box])
        obstacles = [(wall, box)]
        grid = CameraObstacles(obstacles)
        origin = (0, 0, 0)
        away = (90, 0, 0)
        camera_limit(grid.nearby(origin, 8), origin, (0, 0, 1), 8, 0.3)
        self.assertEqual(wall.alpha, 0.23)
        camera_limit(grid.nearby(away, 8), away, (0, 0, 1), 8, 0.3)
        self.assertEqual(wall.alpha, 1)
        self.assertFalse(list(grid.nearby(away, 8)))
        actor = SimpleNamespace(hitbox=box)
        obstacles.append((actor, box))
        self.assertEqual(list(grid.nearby(away, 8)), [(actor, box)])
        obstacles.pop()
        self.assertFalse(list(grid.nearby(away, 8)))

    def test_patrol_grid_matches_live_collisions_across_cell_edges(self):
        world = CollisionWorld(surface=lambda x, z: 0, limit=100)
        guard = SimpleNamespace(
            position=(-0.01, 0, 0), x=-0.01, y=0, z=0, hp=10, enabled=True
        )
        resident = SimpleNamespace(
            position=(-8.1, 0, 0), x=-8.1, z=0, personal_space=1.4
        )
        world.actors = [guard]
        world.residents = [resident]
        grid = PatrolGrid(world, 0.04)
        guard.x += 0.04
        for x in (-10, -8, -7, -6, -0.5, 0.96, 1.0, 3):
            for height in (0, 3):
                for ignore in (None, guard, resident):
                    self.assertEqual(
                        world.walkable(x, 0, height, ignore=ignore),
                        world.walkable(x, 0, height, ignore=ignore, patrol=grid),
                    )

    def test_camera_probe(self):
        box = ((-1, 1), (-1, 1), (3, 4))
        self.assertAlmostEqual(entry(box, (0, 0, 0), (0, 0, 1), 8), 2.84)
        self.assertIsNone(entry(box, (0, 0, 0), (0, 0, -1), 8))
        self.assertIsNone(entry(box, (2, 0, 0), (0, 0, 1), 8))
