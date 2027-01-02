"""Offscreen riding and knight combat checks. Run with python -m tests.horseback."""

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls
from game.systems.horseback import nearest
from game.world import kings_landing
from game.world.factions import REGIONAL, STRENGTH
from game.world.realms import HANDOFF
from game.world.regions import REGIONS, ROUTES
from game.world.stables import layout


def run():
    Ursina(
        window_type="offscreen",
        size=(960, 540),
        development_mode=False,
        editor_ui_enabled=False,
    )
    g = Game()
    p = g.player.body
    for key in ("1", "2"):
        assert not g.weapons.equipped and "UNARMED" in g.hud.loadout.text
        for action in ("h", "x", "z", "z up"):
            g.input(action)
        assert not (
            g.weapons.sword.enabled or g.weapons.shield.enabled or g.weapons.bow.enabled
        )
        assert not g.weapons.swing and not g.weapons.arrows
        g.input(key)
        assert g.weapons.equipped == key
        g.input("h")
        assert not g.weapons.equipped
        g.input("h")
        assert g.weapons.equipped == key
        g.reset()
    assert not g.weapons.equipped
    health = set()
    builds = set()
    coats = set()
    for r in (kings_landing, *REGIONS):
        g.start_region(r)
        w = g.level.collisions
        assert len(w.horses) == 3
        if r in REGIONS:
            assert sum(n.knight for n in g.guards) == STRENGTH[REGIONAL[r.NAME]].mounted
        breed = w.horses[0].breed
        health.add(breed.health)
        assert 0 < breed.health < g.player.health
        builds.add((breed.width, breed.length, breed.saddle, breed.chest))
        assert all(n.mount.breed == breed for n in g.guards if n.knight)
        _, _, dx, dz = layout(r)
        for h in g.level.horses:
            assert h.breed == breed and abs(h.y - breed.saddle) < 0.001
            coats.add(h.coat.hair)
            p.position = (h.x + dx * 1.7, 0, h.z + dz * 1.7)
            assert w.walkable(p.x, p.z, 0), p.position
            assert nearest(g) is h
            g.tick(Controls(), 0.04)
            assert h.coat.name.upper() in g.hud.training.text
            assert breed.name.upper() in g.hud.training.text
            g.input("e")
            assert (
                g.hud.mount_panel.enabled and g.hud.mount_meters[0][1].value == h.max_hp
            )
            assert p.mount is h, (h.position, w.clearance(h.x, h.z, 0))
            g.tick(Controls(), 0.04)
            assert g.motions[0].transition
            for _ in range(14):
                g.tick(Controls(), 0.04)
            assert not g.motions[0].transition
            assert p.left_leg.model.getP() == 28
            assert p.right_leg.model.getP() == 28
            g.input("e")
            assert not g.hud.mount_panel.enabled
            assert not p.mount, p.position
            assert g.motions[0].transition
            for _ in range(14):
                g.tick(Controls(), 0.04)
            assert not g.motions[0].transition
    assert len(health) == 6
    assert len(builds) == 6 and len(coats) == 18
    g.start_city()
    p.position = (-23.3, 0, -6)
    g.input("e")
    h = p.mount
    assert h
    p.position = (-HANDOFF + 10, 0, 0)
    g.view.yaw = -90
    g.player.stamina = 0
    g.player.exhausted = True
    g.tick(Controls(forward=1, running=True), 0.04)
    assert p.x < -HANDOFF + 9.9 and g.player.stamina > 0
    g.tick(Controls(forward=1, running=True), 0.04)
    assert h.gallop > 0.9 and h.model.getY() != 0
    for _ in range(34):
        g.tick(Controls(forward=1, running=True), 0.04)
    assert g.level.district is ROUTES[0] and p.mount is h
    assert g.player.stamina > 10
    g.combat.damage.hit_hero(Vec3(0, 0, 1), 25)
    g.tick(Controls(), 0.04)
    assert g.player.health == 100
    assert h.hp == h.max_hp - 25 == g.hud.mount_meters[0][1].value
    g.input("e")
    assert p.mount is None and h in g.level.collisions.horses
    g.input("e")
    assert p.mount is h and h.hp == h.max_hp - 25
    for _ in range(10):
        g.tick(Controls(), 0.04)
    g.player.health = 5
    g.combat.damage.hit_hero(Vec3(0, 0, 1), 100)
    assert h.hp == 0 and p.mount is None and p.y > 0.5
    for _ in range(16):
        g.tick(Controls(), 0.04)
    assert not h.enabled and g.player.health == 5 and abs(p.y) < 0.01
    assert g.level.collisions.walkable(p.x, p.z, 0)
    assert not g.hud.mount_panel.enabled
    g.start_dragon_pit()
    assert h.hp == h.max_hp
    d = g.ride.dragon
    p.position = d.position + Vec3(0, 0, 2.5)
    g.input("e")
    row, meter = g.hud.mount_meters[1]
    assert g.ride.active and row.enabled and g.hud.mount_panel.enabled
    assert meter.maximum == d.max_hp and meter.value == d.hp
    for _ in range(8):
        g.tick(Controls(), 0.04)
    assert abs(p.model.getR()) > 10
    for _ in range(10):
        g.tick(Controls(), 0.04)
    assert abs(p.model.getR()) < 0.01
    g.input("e")
    assert not g.hud.mount_panel.enabled
    for _ in range(8):
        g.tick(Controls(), 0.04)
    assert g.motions[0].transition and abs(p.model.getR()) > 10
    for _ in range(10):
        g.tick(Controls(), 0.04)
    assert not g.motions[0].transition and abs(p.model.getR()) < 0.01
    g.input("e")
    g.input("space")
    for _ in range(75):
        g.tick(Controls(), 0.04)
    assert g.ride.phase == "air" and g.hud.mount_panel.enabled
    g.start_city()
    assert not g.hud.mount_panel.enabled
    assert not p.mount and h in g.level.collisions.horses
    n = next(n for n in g.guards if n.knight)
    horse = n.mount
    g.combat.damage.damage_enemy(n, 200)
    assert horse.hp == 0 and not n.mount and n.hp == n.max_hp and n.y > 0.5
    for _ in range(16):
        g.tick(Controls(), 0.04)
    assert not horse.enabled and not n.knight and n.sword.enabled and abs(n.y) < 0.01
    g.combat.damage.damage_enemy(n, 10)
    assert n.hp == n.max_hp - 10
    g.start_city()
    assert n.mount is horse and n.knight and horse.enabled and horse.hp == horse.max_hp
    p.position = (n.x, 0, n.z - 2.9)
    g.combat.encounter.engage(n)
    for m in g.combat.encounter.squad[:]:
        if m != n:
            m.waiting = True
            g.combat.encounter.squad.remove(m)
    p.rotation_y = 0
    g.input("1")
    g.input("z")
    for _ in range(16):
        g.tick(Controls(), 0.04)
    assert n.connected and g.player.health == 100
    g.input("z up")
    hp = [g.player.health]
    for _ in range(140):
        g.tick(Controls(), 0.04)
        if g.player.health != hp[-1]:
            hp.append(g.player.health)
        if not g.player.health:
            break
    print(hp)
    assert hp == [100, 50, 0]
    print("All stable, mounted travel, shield and spear checks passed")


if __name__ == "__main__":
    run()
