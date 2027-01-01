"""Headless military roster, placement and simulation benchmark."""

from collections import Counter
from statistics import median
from time import perf_counter

from ursina import Ursina

from game.core.game import Game
from game.core.input import Controls
from game.entities.northern_people import Villager, Watch
from game.world import kings_landing, winterfell
from game.world.factions import STRENGTH
from game.world.regions import REGIONS


def run():
    Ursina(
        window_type="offscreen",
        size=(640, 360),
        development_mode=False,
        editor_ui_enabled=False,
    )
    game = Game()
    counts = Counter()
    bad = []
    for district in (kings_landing, *REGIONS):
        game.start_region(district)
        world = game.level.collisions
        if district is kings_landing:
            assert sum(getattr(g, "bandit", False) for g in game.guards) == 4
        else:
            assert len(game.level.trainees) == 10 and game.trainer
        for g in [*game.guards, *world.residents]:
            if not hasattr(g, "faction"):
                continue
            if isinstance(g, Watch):
                role = "archer" if g.archer else "infantry"
                span = 1.8 if g.patrol else 0
            else:
                role = "mounted" if g.knight else "archer" if g.bow else "infantry"
                span = 0 if abs(g.z) == 17 else getattr(g, "patrol_span", 2)
            counts[g.faction, role] += 1
            for i in range(-4, 5):
                d = span * i / 4
                xaxis = getattr(g, "wall_axis", "z") == "x"
                x, z = g.x + d * xaxis, g.z + d * (not xaxis)
                if (
                    not world.walkable(x, z, g.y, ignore=g)
                    or abs(world.clearance(x, z, g.y)[0] - g.y) > 0.01
                ):
                    bad.append((g.faction, role, tuple(g.position), d))
                    break
        if district is winterfell:
            assert (
                sum(isinstance(n, Watch) and n.commander for n in world.residents) == 1
            )
            assert Counter(
                n.body_size for n in world.residents if isinstance(n, Villager)
            ) == {1: 16, 4: 4}
    for faction, target in STRENGTH.items():
        actual = tuple(counts[faction, r] for r in ("infantry", "archer", "mounted"))
        print(faction, actual)
        assert actual == target
    print("Military", sum(counts.values()), "blocked", bad, flush=True)
    assert sum(counts.values()) == 284
    game.start_city()
    for loc in [(0, -36), (-210, -158)]:
        game.player.body.position = (loc[0], 0, loc[1])
        times = []
        for i in range(35):
            t = perf_counter()
            game.tick(Controls(), 0.03)
            times.append(1000 * (perf_counter() - t))
        print(
            loc,
            "active",
            sum(not g.dormant for g in game.guards),
            "median tick ms",
            median(times[5:]),
            flush=True,
        )
    assert not bad
    assert game.combat.ai.paths is None
    # Highgarden wakes nearby patrols while the capital sleeps.
    city_guard = game.guards[0]
    assert city_guard.dormant
    knight = next(
        n
        for n in game.guards
        if getattr(n, "faction", None) == "Tyrell" and n.knight and not n.dormant
    )
    assert game.combat.encounter.engage(knight)
    assert all(g.faction == "Tyrell" for g in game.combat.encounter.squad)
    game.tick(Controls(), 0.03)
    paths = game.combat.ai.paths
    assert paths and paths.world is game.level.collisions and paths.distance
    game.player.body.position = (0, 0, -36)
    last = knight.position
    before = len(paths.tiles)
    for _ in range(5):
        game.tick(Controls(), 0.03)
    assert not city_guard.dormant and knight.dormant
    assert knight.position == last and len(paths.tiles) == before
    print("Proximity, combat activation and pathfinding checks passed")


if __name__ == "__main__":
    run()
