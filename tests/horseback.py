"""Offscreen riding and knight combat checks. Run with python -m tests.horseback."""

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls
from game.systems.horseback import nearest
from game.world import kings_landing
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
    for r in (kings_landing, *REGIONS):
        g.start_region(r)
        w = g.level.collisions
        assert len(w.horses) == 3 and sum(n.knight for n in g.guards) >= 2
        _, _, dx, dz = layout(r)
        for h in g.level.horses:
            p.position = (h.x + dx * 1.7, 0, h.z + dz * 1.7)
            assert w.walkable(p.x, p.z, 0), p.position
            assert nearest(g) is h
            g.input("e")
            assert g.hud.mount_panel.enabled and g.hud.mount_meters[0][1].value == 100
            assert p.mount is h, (h.position, w.clearance(h.x, h.z, 0))
            g.tick(Controls(), 0.04)
            g.input("e")
            assert not g.hud.mount_panel.enabled
            assert not p.mount, p.position
    g.start_city()
    p.position = (-23.3, 0, -6)
    g.input("e")
    h = p.mount
    assert h
    p.position = (-114, 0, 0)
    g.view.yaw = -90
    g.player.stamina = 0
    g.player.exhausted = True
    g.tick(Controls(forward=1, running=True), 0.04)
    assert p.x < -114.49 and g.player.stamina > 0
    for _ in range(35):
        g.tick(Controls(forward=1, running=True), 0.04)
    assert g.level.district is ROUTES[0] and p.mount is h
    assert g.player.stamina > 10
    g.combat.damage.hit_hero(Vec3(0, 0, 1), 25)
    g.tick(Controls(), 0.04)
    assert h.hp == 75 and g.hud.mount_meters[0][1].value == 75
    g.input("e")
    assert p.mount is None and h in g.level.collisions.horses
    g.input("e")
    assert p.mount is h and h.hp == 75
    g.start_dragon_pit()
    assert h.hp == 100
    d = g.ride.dragon
    p.position = d.position + Vec3(0, 0, 2.5)
    g.input("e")
    row, meter = g.hud.mount_meters[1]
    assert g.ride.active and row.enabled and g.hud.mount_panel.enabled
    assert meter.maximum == d.max_hp and meter.value == d.hp
    g.input("e")
    assert not g.hud.mount_panel.enabled
    g.input("e")
    g.input("space")
    for _ in range(75):
        g.tick(Controls(), 0.04)
    assert g.ride.phase == "air" and g.hud.mount_panel.enabled
    g.start_city()
    assert not g.hud.mount_panel.enabled
    assert not p.mount and h in g.level.collisions.horses
    n = next(n for n in g.guards if n.knight)
    print("knight", n.position)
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
