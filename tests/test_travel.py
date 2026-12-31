from unittest import TestCase

from game.ui.atlas import HEIGHT, WIDTH, project
from game.world import dragon_pit, forest_trail, hinterland, kings_landing, north_road
from game.world.realms import HANDOFF
from game.world.regions import ROUTES
from game.world.travel import crossing


class TravelTests(TestCase):
    def test_forest_crossing_requires_the_trail_in_both_directions(self):
        for district, delta in ((kings_landing, 4), (None, -4)):
            step = forest_trail.LENGTH // 2 + delta
            z = forest_trail.start(district) + step
            x = forest_trail.path_center(step)
            self.assertIsNotNone(crossing(district, x, z))
            self.assertIsNone(crossing(district, x + 5, z))
            self.assertIsNone(forest_trail.surface(district)(x + 5, z))

    def test_north_fork_requires_road(self):
        self.assertIsNone(crossing(kings_landing, -42, north_road.FORK + 5))
        self.assertIsNotNone(crossing(kings_landing, -42, north_road.FORK))

    def test_atlas_marker_stays_on_bridge_across_handoff(self):
        for route in ROUTES:
            x, z = route.xy(0, HANDOFF + 1)
            z += route.shift
            link = crossing(kings_landing, x, z)
            self.assertEqual(project(x, z), project(x + link.dx, z + link.dz, route))
            u, v = project(x, z)
            self.assertTrue(0 < u < WIDTH and 0 < v < HEIGHT)

    def test_flight_off_road_keeps_global_coordinates(self):
        from game.world import winterfell
        from game.world.frontier import absolute, sector
        from game.world.travel import flight_crossing

        for x, z, destination in [
            (19, forest_trail.SOUTH + forest_trail.LENGTH / 2 + 14, None),
            (-110, 166, winterfell),
            *((r.origin[0] + 12, r.origin[1] + 12, r) for r in ROUTES),
        ]:
            self.assertIsNone(crossing(kings_landing, x, z))
            link = flight_crossing(kings_landing, x, z)
            self.assertIs(link.destination, destination)
            self.assertEqual(absolute(destination, x + link.dx, z + link.dz), (x, z))
            self.assertIs(sector(x, z), destination)
            self.assertIsNone(flight_crossing(destination, x + link.dx, z + link.dz))

    def test_every_arena_and_site_has_a_route(self):
        from game.ui.atlas import SITES, YARDS, directions

        for point in [*SITES.values(), *YARDS.values()]:
            path = directions((0, 0), point)
            self.assertEqual(path[-1], point)
            self.assertEqual(path[-2], point)

    def test_outer_roads_and_training_branches_are_open(self):
        from random import Random
        from types import SimpleNamespace

        from game.systems.collision import CollisionWorld
        from game.world import reach, riverlands, southern
        from game.world.catalog import WORLDS
        from game.world.frontier import SPANS, TILES, yard
        from game.world.regions import REGIONS

        for r in [kings_landing, *REGIONS]:
            spec = WORLDS[r]
            boxes = []

            def block(x, y, z, w, h, d, tint, boxes=boxes):
                if y < 1.8 and y + h > 0.1:
                    boxes.append(
                        ((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2))
                    )

            spec.structures(block, lambda kind: None, Random(10))
            world = CollisionWorld(
                [(SimpleNamespace(boxes=boxes), None)],
                surface=spec.surface,
                limit=spec.limit,
            )
            if r is kings_landing:
                points = (
                    list(TILES)
                    + [
                        (x, z)
                        for l, s, h, n in (
                            *hinterland.ROADS,
                            *riverlands.SPANS,
                            *reach.SPANS,
                            *southern.SPANS,
                        )
                        for x in range(l, h + 1)
                        for z in range(s, n + 1)
                    ]
                    + [(x, 0) for x in range(78, dragon_pit.SPAWN[0] + 1)]
                    + [
                        (x, z)
                        for l, s, h, n in SPANS
                        for x in range(l, h + 1)
                        for z in range(s, n + 1)
                    ]
                )
            else:
                points = (
                    [r.xy(i, -44) for i in range(18)]
                    if r in ROUTES
                    else [(i, -78) for i in range(21)]
                )
                self.assertEqual(points[-1], yard(r))
            for x, z in points:
                self.assertTrue(world.walkable(x, z, 0), (r.NAME, x, z))

    def test_southern_routes(self):
        from game.ui.atlas import directions
        from game.world import southern
        from game.world.catalog import WORLDS

        ground = WORLDS[kings_landing].surface
        for point in (*southern.SITES.values(), *southern.VILLAGES.values()):
            route = directions((-210, -158), point)
            self.assertGreater(len(route), 3)
            self.assertTrue(all(ground(x, z) == 0 for x, z in route))
        for left, right in southern.BRIDGES:
            self.assertIsNone(ground((left + right) / 2, -164))
        self.assertIsNone(ground(-410, -158))

    def test_reach_routes_and_harbour(self):
        from game.ui.atlas import directions
        from game.world import reach
        from game.world.catalog import WORLDS

        ground = WORLDS[kings_landing].surface
        for dest in (*reach.SITES.values(), *((x, -308) for x in reach.PIERS)):
            route = directions((-210, 0), dest)
            self.assertIn(reach.SITES["Highgarden"], route)
            self.assertTrue(all(ground(x, z) == 0 for x, z in route))
        for x in (-300, -280):
            self.assertIsNone(ground(x, -302))

    def test_house_banners_and_patrol_grounds(self):
        from game.world import standards
        from game.world.catalog import WORLDS
        from game.world.factions import ZONES

        self.assertTrue(
            all(name.title() in ZONES for name in standards.HOUSES.values())
        )
        for site, house in standards.HOUSES.items():
            field, threads, rows = standards.FLAGS[house]
            self.assertTrue(all(len(row) == 9 for row in rows))
            self.assertNotIn(field, threads)
            x, z = standards.SITES[site]
            self.assertEqual(WORLDS[kings_landing].surface(x, z), 0)

    def test_river_courts_and_garrisons(self):
        from game.entities.river_houses import nearby_title, posts
        from game.world.catalog import WORLDS
        from game.world.riverlands import SITES

        surface = WORLDS[kings_landing].surface
        for title, x, z, _, _ in posts():
            self.assertEqual(nearby_title(x, z), title.upper())
            self.assertEqual(surface(x, z), 0)
        for x, z in SITES.values():
            for side in (-4, 4):
                for dz in range(-17, -12):
                    self.assertEqual(surface(x + side, z + dz), 0)

    def test_riverlands_water_and_bridges(self):
        from game.ui.atlas import directions
        from game.world import riverlands
        from game.world.catalog import WORLDS

        ground = WORLDS[kings_landing].surface
        for point in [(-150, 31), (-280, 28), (-242, 32)]:
            self.assertIsNone(ground(*point))
        for x, z, horizontal in riverlands.BRIDGES:
            for k in range(-8, 9):
                self.assertEqual(
                    ground(x + k * horizontal, z + k * (not horizontal)), 0
                )
        for site in (*riverlands.SITES.values(), *riverlands.VILLAGES.values()):
            path = directions((-110, 56), site)
            self.assertGreater(len(path), 2)
            self.assertTrue(all(ground(x, z) == 0 for x, z in path))

    def test_extended_roads_and_clearings(self):
        from math import dist

        from game.ui.atlas import directions
        from game.world.catalog import WORLDS
        from game.world.frontier import sector

        ground = WORLDS[kings_landing].surface
        for route in ROUTES:
            self.assertGreater(dist(route.origin, (0, 0)), 350)
            path = directions((0, 78), route.origin)
            for x, z in route.approach_path[1:]:
                self.assertIn((x, z), path)
            self.assertGreater(dist(route.origin, (dragon_pit.CENTERS[-1], 0)), 200)
        for x, z in hinterland.CLEARINGS:
            self.assertIs(sector(x, z), kings_landing)
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    self.assertEqual(ground(x + dx, z + dz), 0)

    def test_alternate_route_uses_outer_roads(self):
        from game.ui.atlas import directions

        start = (0, 78)
        goal = ROUTES[1].origin
        direct = directions(start, goal)
        other = directions(start, goal, True)
        self.assertNotEqual(direct, other)
        self.assertTrue(any(z == 110 for x, z in other))

    def test_flying_over_a_camp_or_road_keeps_its_ground_loaded(self):
        from game.world.frontier import TILES, sector

        for x, z in TILES:
            self.assertIs(sector(x, z), kings_landing, (x, z))

    def test_arena_spurs_do_not_share_a_surface_with_the_road(self):
        from random import Random

        from game.world.catalog import WORLDS
        from game.world.regions import REGIONS

        for region in REGIONS:
            surfaces = []

            def collect(x, y, z, w, h, d, tint, surfaces=surfaces):
                if abs(y + h) < 1e-6:
                    surfaces.append((x, z, w, d, tint))

            WORLDS[region].floor(collect, Random(10))
            (spur,) = [box for box in surfaces if box[-1] == "b8a68c"]
            x, z, w, d, _ = spur
            for box in surfaces:
                if box is spur:
                    continue
                a, b, width, depth, _ = box
                self.assertFalse(
                    2 * abs(x - a) < w + width - 1e-6
                    and 2 * abs(z - b) < d + depth - 1e-6,
                    (region.NAME, box),
                )
