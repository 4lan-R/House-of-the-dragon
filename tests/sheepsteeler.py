"""Offscreen checks for Sheepsteeler's den, landing and combat."""

from math import hypot
from types import SimpleNamespace

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls
from game.systems.riding import Riding
from game.world import eyrie
from game.world.dragon_pit import SIZES
from game.world.regions import ROUTES


def check_den(game):
    region = next(r for r in ROUTES if r.castle is eyrie)
    game.start_region(region)
    level = game.level
    wild = level.wild
    d = wild.dragon
    assert abs(d.scale_x - SIZES[1][0]) < 1e-5
    assert d.style.label == "Sheepsteeler"
    rider = SimpleNamespace(level=level, dragon=SimpleNamespace(x=56, z=0))
    assert Riding.landing_height(rider) == 0
    assert all(level.collisions.walkable(x, 0, 0) for x in range(55, 65))
    game.player.body.position = Vec3(56, 0, 0)
    game.tick(Controls(), 0.04)
    assert wild.chasing and d.x < wild.roost.x
    game.player.body.position = Vec3(61, 0, 0)
    hp = game.player.health
    for _ in range(45):
        game.tick(Controls(), 0.04)
    assert wild.threat and game.player.health < hp
    target = game.weapons.target_at(d.position + Vec3(0, 1, 0))
    assert target is d
    game.weapons.strike(target)
    assert d.hp < d.max_hp
    game.player.body.position = Vec3(56, 0, 0)
    game.tick(Controls(), 0.04)
    assert wild.chasing
    previous = d.x
    for _ in range(10):
        game.tick(Controls(), 0.04)
    assert d.x < previous
    game.player.body.position = region.SPAWN
    for _ in range(70):
        wild.tick(0.04, game.player, game.combat.damage)
    assert not wild.chasing and d.position == wild.roost
    wild.rest = 0
    wild.tick(0.04, game.player, game.combat.damage)
    assert wild.patrol == 0
    north = south = False
    for _ in range(500):
        wild.tick(0.1, None, None)
        if wild.patrol is None:
            break
        north |= d.z > 28 and d.y > 24
        south |= d.z < -28 and d.y > 24
        if d.x >= 61 and d.y < 7:
            assert d.wings[0].last == 0
    assert north and south and wild.patrol is None
    assert d.position == wild.roost and d.shadow.enabled
    assert wild.rest >= 45
    game.player.body.position = Vec3(61, 0, 0)
    game.tick(Controls(), 0.04)
    assert wild.threat

    wild.reset()
    game.player.body.position = Vec3(56, 60, 0)
    for _ in range(50):
        wild.tick(0.05, game.player, game.combat.damage)
    assert d.y <= 26
    standoff = hypot(d.x - game.player.body.x, d.z - game.player.body.z)
    assert 5.5 <= standoff <= 7.5, (
        standoff,
        d.position,
        game.player.body.position,
    )
    wild.reset()
    wild.patrol = 10
    wild.tick(0.04, None, None)
    game.player.body.position = d.position + Vec3(10, 0, 0)
    before = d.x
    wild.tick(0.04, game.player, game.combat.damage)
    assert wild.chasing and wild.patrol is None and d.x > before
    for _ in range(200):
        wild.tick(0.05, None, None)
    assert not wild.returning and d.position == wild.roost


if __name__ == "__main__":
    app = Ursina(
        window_type="offscreen",
        size=(768, 432),
        development_mode=False,
        editor_ui_enabled=False,
    )
    check_den(Game())
    print("Sheepsteeler checks passed")
