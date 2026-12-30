"""Offscreen checks for the unmountable elder and Valerion."""

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls


def check_elder(game):
    game.start_dragon_pit()
    school = game.level.school
    elder = school.elder
    melys = next(d for d in school.dragons if d.style.label == "Melys")
    assert elder.max_hp == 2 * melys.max_hp
    assert elder.fire_dps == 2 * melys.fire_dps
    assert elder.stats.claw == 2 * melys.stats.claw
    body = game.player.body
    body.position = elder.position + Vec3(0, 0, 7.2)
    for _ in range(10):
        game.tick(Controls(), 0.04)
    assert elder.sleep == 1 and not school.threat
    game.input("e")
    assert not game.ride.active
    assert school.strike(elder, 1)
    game.tick(Controls(), 0.04)
    assert school.threat.dragon is elder
    game.input("e")
    assert not game.ride.active
    body.position = elder.position + Vec3(21, 0, 0)
    game.tick(Controls(), 0.04)
    assert not school.threat
    for _ in range(55):
        game.tick(Controls(), 0.04)
    body.position = elder.position + Vec3(0, 0, 7.2)
    game.input("e")
    assert not game.ride.active and elder.sleep == 1
    body.position = school.player_dragon.position + Vec3(0, 0, 2.6)
    game.input("e")
    assert game.ride.active and game.ride.dragon is school.player_dragon


if __name__ == "__main__":
    app = Ursina(
        window_type="offscreen", development_mode=False, editor_ui_enabled=False
    )
    check_elder(Game())
    print("Vegaar checks passed")
