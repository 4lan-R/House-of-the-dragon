"""Offscreen tests for the two mounted attacks and their shared stamina."""

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls
from game.systems.dragon_combat import clip


def run():
    Ursina(
        window_type="offscreen",
        size=(960, 540),
        development_mode=False,
        editor_ui_enabled=False,
    )
    g = Game()
    g.start_dragon_pit()
    ride = g.ride
    d = ride.dragon

    def advance(frames, c=None):
        c = c or Controls()
        for _ in range(frames):
            g.tick(c, 0.04)

    def mount():
        g.start_dragon_pit()
        g.player.body.position = d.position + Vec3(0, 0, 2.5)
        g.input("e")
        assert ride.active
        d.position = (0, 0, -45)
        g.view.yaw = d.rotation_y = 0
        advance(12)
        actor = g.guards[0]
        actor.position = (0, 0, -37)
        return actor

    n = mount()
    assert clip(g.level, Vec3(0, 2, -45), Vec3(0, 0, -24)).length() < 17
    g.input("x")
    advance(25)
    print(n.hp, ride.energy, ride.attacks.jet.mouth())
    burning = g.combat.damage.burning
    assert any(f.actor is n for f in burning.pool)
    assert n.rotation_x < 0 and not g.combat.damage.pixels
    assert n.hp == 75 and abs(ride.energy - 80) < 0.01
    assert all(p.enabled for p in d.fire)
    assert g.hud.dragon_stamina.value == 80
    g.view.yaw = 140
    advance(1)
    assert abs(d.fire[8].world_rotation_y - 140) < 0.1
    advance(9, Controls(look_x=0.02))
    hp = n.hp
    advance(5)
    assert n.hp == hp and d.rotation_y != 0
    g.input("x up")
    assert not any(p.enabled for p in d.fire)
    g.input("x")
    assert not ride.attacks.firing
    advance(70)
    assert not any(f.life for f in burning.pool)
    assert n.rotation_x == n.rotation_z == 0
    assert abs(ride.energy - 68) < 0.01
    advance(20)
    assert 68 < ride.energy < 76
    advance(40)
    g.input("x")
    energy = ride.energy
    # At 10 FPS the movement step is capped, but breath still ends at two seconds.
    for _ in range(19):
        g.tick(Controls(), 0.1)
    assert ride.attacks.firing
    g.tick(Controls(), 0.1)
    assert abs(energy - ride.energy - 40) < 0.01
    assert not ride.attacks.firing and ride.attacks.fire_delay > 4.9
    n = mount()
    n.position = (0, 0, -43)
    g.input("z")
    advance(9)
    assert n.hp == 70 and ride.energy == 90 and d.slash.enabled
    g.input("z")
    advance(10)
    assert n.hp == 70 and ride.energy == 90
    g.input("space")
    advance(70)
    assert ride.phase == "air"
    g.input("z")
    advance(28)
    assert n.hp == 70
    d.y = 2.3
    n.position = (0, 0, -44)
    g.input("z")
    advance(10)
    print("air claw", n.hp, d.position, n.position)
    assert n.hp == 40
    advance(20)
    d.y = 6
    n.position = (0, 0, -37)
    g.view.pitch = 40
    g.input("x")
    advance(10)
    assert any(f.life and f.actor is None for f in g.combat.damage.burning.pool)
    print("air fire", n.hp, ride.attacks.jet.mouth())
    assert n.hp < 40
    ride.energy = 1
    advance(2)
    assert not ride.attacks.firing and ride.energy < 0.001
    print("Dragon combat passed")


if __name__ == "__main__":
    run()
