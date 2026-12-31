from random import Random
from types import SimpleNamespace
from unittest import TestCase

from game.systems.collision import CollisionWorld
from game.ui.atlas import directions
from game.world import far_north, kings_landing, northlands, winterfell
from game.world.catalog import WORLDS
from game.world.frontier import absolute, sector
from game.world.travel import crossing


class NorthlandsTests(TestCase):
    @classmethod
    def setUpClass(cls):
        spec = WORLDS[winterfell]
        boxes = []

        def collect(x, y, z, w, h, d, tint):
            if y < 2 and y + h > 0:
                boxes.append(
                    ((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2))
                )

        spec.structures(collect, lambda kind: None, Random(20))
        cls.world = CollisionWorld(
            [(SimpleNamespace(boxes=boxes), None)],
            surface=spec.surface,
            limit=spec.limit,
        )

    def test_watch_uniform_is_black(self):
        from game.entities.character.clothing import OUTFITS, boots, sleeve
        from game.entities.northern_people import cloak, helmet

        def check(*box):
            self.assertLessEqual(max(bytes.fromhex(box[-1])), 52)

        OUTFITS["wall_watch"](check)
        boots(check, "wall_watch")
        sleeve(check, "wall_watch", "ffaacc")
        for commander in (True, False):
            helmet(check, commander)
            cloak(check, commander)

    def test_giant_bounds(self):
        from game.systems.collision import update_hitbox

        person = SimpleNamespace(position=(0, 0, 0))
        update_hitbox(person)
        giant = SimpleNamespace(position=(0, 0, 0), body_size=4)
        update_hitbox(giant)
        for axis, normal in zip(giant.hitbox, person.hitbox):
            self.assertEqual(axis, tuple(4 * v for v in normal))

    def test_roads_and_villager_walks(self):
        for l, s, r, n in (*northlands.SEGMENTS, *far_north.SPANS):
            for x in range(l, r + 1):
                for z in range(s, n + 1):
                    for a, b in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
                        self.assertTrue(
                            self.world.walkable(x + a, z + b, 0), (x + a, z + b)
                        )
        for x, z in northlands.RESIDENTS:
            for i in range(-18, 19):
                self.assertTrue(self.world.walkable(x, z + i / 10, 0), (x, z, i))

    def test_wall_pass_and_wilderness(self):
        from game.ui.atlas import project, unproject
        from game.world.frontier import BOUNDS

        for x in (-111, -10, 10, 111):
            self.assertFalse(self.world.walkable(x, far_north.WALL, 0))
        for local in (far_north.CASTLE, *far_north.RUINS, *far_north.CAMPS.values()):
            point = absolute(winterfell, *local)
            self.assertIs(sector(*point), winterfell)
            self.assertLess(point[1], BOUNDS[3])
            self.assertIn(absolute(winterfell, 0, 42), directions((0, 0), point))
            for a, b in zip(unproject(*project(*point)), point):
                self.assertAlmostEqual(a, b, delta=0.5)

    def test_paths_and_map(self):
        for name, (x, z) in northlands.VILLAGES.items():
            point = absolute(winterfell, x, z)
            self.assertIs(sector(*point), winterfell)
            self.assertEqual(northlands.location(x, z), name.upper())
            self.assertEqual(directions((0, 0), point)[-2], point)
            for a in range(-12, 13):
                for b in range(-12, 13):
                    self.assertTrue(northlands.contains(x + a, z + b), (name, a, b))

    def test_foothills_cross_both_ways(self):
        for x in (-225, -158, -78):
            link = crossing(kings_landing, x, 105)
            self.assertIs(link.destination, winterfell)
            self.assertIsNone(crossing(winterfell, x + link.dx, 105 + link.dz))
            self.assertIs(
                crossing(winterfell, x + link.dx, 101 + link.dz).destination,
                kings_landing,
            )
            for z in range(90, 121):
                region = sector(x, z)
                local = (
                    (x, z) if region is kings_landing else (x + link.dx, z + link.dz)
                )
                self.assertEqual(WORLDS[region].surface(*local), 0, (x, z))
