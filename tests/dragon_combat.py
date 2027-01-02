"""Offscreen tests for the two mounted attacks and their shared stamina."""

from array import array

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls
from game.systems.collision import update_hitbox
from game.systems.dragon_combat import clip
from game.systems.dragon_reactions import update_bounds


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
    assert len(d.slash.model.vertices) == 54 and not any(f.extended for f in d.feet)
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
    advance(9)
    assert all(wing.last is not None for wing in d.wings)
    assert all(f.extended and f.y < -2 for f in d.feet)
    assert d.slash.enabled and len(d.slash.model.vertices) == 108
    assert all(v.y < 0 for v in d.slash.model.vertices)
    advance(1)
    print("air claw", n.hp, d.position, n.position)
    assert n.hp == 40
    advance(20)
    assert not d.slash.enabled and not any(f.extended for f in d.feet)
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
    n = mount()
    school = g.level.school
    other = next(a for a in school.dragons if a is not d and a.enabled)
    other.position = (0, 0.8, -39)
    update_bounds(other)
    g.input("x")
    advance(6)
    assert other.fire_recoil and other.jaw.rotation_x > 20
    assert not d.fire_recoil and n.hp == 100
    other.x = 10
    update_bounds(other)
    keeper = school.keepers[0]
    keeper.position = (0, 0, -39)
    update_hitbox(keeper)
    advance(5)
    assert keeper.rotation_x > 15 and n.hp == 100
    g.input("x up")
    advance(35)
    assert not other.fire_recoil and keeper.rotation_x == keeper.rotation_z == 0
    assert other in ride.attacks.counters
    health = g.player.health
    mount_hp = d.hp
    advance(12)
    assert any(bit.enabled for bit in other.fire)
    assert d.hp < mount_hp and g.player.health == health
    assert g.hud.mount_meters[1][1].value == d.hp
    threat = ride.attacks.counters[other]
    # A solid obstacle between the attacker and rider cuts off an active burst.
    keeper.boxes = [((3, 4), (-1, 8), (-50, -35))]
    mount_hp = d.hp
    advance(5)
    assert d.hp == mount_hp and g.player.health == health
    update_hitbox(keeper)
    threat.elapsed = threat.burst + 1
    advance(1)
    assert not any(bit.enabled for bit in other.fire)
    advance(int(threat.pause / 0.04) + 4)
    assert any(bit.enabled for bit in other.fire)
    d.y = 32
    ride.phase = "air"
    advance(3)
    assert not ride.attacks.counters and not any(bit.enabled for bit in other.fire)

    def has_holes(wing):
        data = wing.model.geomNode.get_geom(0).get_vertex_data().get_array(0)
        coords = array("f", data.get_handle().get_data())
        return all(
            coords[i : i + 3] != coords[i + 6 : i + 9]
            for i in range(wing.membrane_start * 3 + 3, len(coords), 36)
        )

    for hp, torn in ((32, False), (31, True), (0, True), (125, False)):
        d.hp = hp
        for spread in (1, 0.5, 0):
            d.pose(0, None, 0, 0, flight=spread)
            assert all(has_holes(wing) == torn for wing in d.wings)
    print("Dragon combat passed")


if __name__ == "__main__":
    run()
