"""Offscreen tutorial progression and checks for the physical course."""

from ursina import Ursina, Vec3

from game.core.game import Game
from game.core.input import Controls
from game.systems.tutorial import HORSE, RINGS, YARD


def check(game):
    q = game.quest
    body = game.player.body

    def step(event, frames=1, **kwargs):
        for _ in range(frames):
            game.tick(Controls(**kwargs), 0.04)
        assert q.event == event, (event, q.event, q.progress, body.position)

    assert not game.weapons.equipped
    game.input("j")
    for i in range(7):
        assert game.quest_ui.heading.text == q.chapters[i]["title"]
        game.input("down arrow")
    game.input("j")
    step("walk", look_x=0.1)
    for event, following in (("walk", "sprint"), ("sprint", "jump")):
        body.position = YARD[event]
        step(following, forward=1, running=event == "sprint")
    body.position = YARD["jump"]
    game.input("space")
    step("dodge", 8)
    step("dodge", 22)
    game.input("c")
    step("journal", right=1)
    game.input("j")
    assert q.event == "sword"
    game.input("j")
    step("sword", 18)
    game.input("1")
    game.input("z")
    step("slash", 9)
    game.input("z up")
    for _ in range(3):
        game.input("x")
        for _ in range(22):
            game.tick(Controls(), 0.04)
    assert q.event == "lock", q.detail
    game.combat.encounter.engage(game.trainer)
    game.input("o")
    assert q.event == "parry"
    game.input("z")
    game.combat.damage.hit_hero(body.forward, 5, attacker=game.trainer, sparring=True)
    game.input("z up")
    assert q.event == "dialogue:four_hits"
    game.combat.encounter.finish_lesson("four_hits")
    step("bow", 5)
    game.input("2")
    for target in game.practice_targets[:4]:
        game.weapons.strike(target)
    assert q.event == "refill"
    body.position = YARD["refill"]
    game.input("e")
    game.input("h")
    assert q.event == "map"
    game.input("m")
    game.input("m")
    assert q.event == "road"
    game.activate(game.city, walking=True)
    body.position = (0, 0, 78)
    step("walk:kings_landing")
    body.position = (0, 0, 55)
    step("stable")
    horse = game.level.horses[0]
    body.position = (horse.x + 1.7, 0, horse.z)
    step("mount:horse")
    game.input("e")
    step("horse:walk")
    for i, point in enumerate(HORSE):
        body.position = point
        step("horse:walk" if i == 0 else "horse:run", forward=1)
    body.position = (110, 0, 0)
    game.view.yaw = 90
    step("ride:dragon_pit", 62, forward=1, running=True)
    body.position = (197, 0, 0)
    step("horse:off")
    game.input("e")
    step("near:valerion")
    ride = game.ride
    d = ride.dragon
    body.position = d.position + Vec3(0, 0, 2.5)
    step("mount:valerion")
    game.input("e")
    step("dragon:walk", 18)
    d.position = (198, 0, 0)
    d.rotation_y = game.view.yaw = 270
    step("dragon:claw", forward=1)
    d.position = (194, 0, 0)
    game.input("z")
    step("dragon:fire", 20)
    game.view.pitch = 18
    game.input("x")
    step("flight:valerion", 3)
    game.input("x up")
    game.input("space")
    step("rings", 85)
    for point in RINGS:
        d.position = point
        step("rings")
    assert len(q.progress) == 3
    step("rings", 26, forward=1, running=True)
    step("talons", 2, forward=1)
    d.position = (102, 2.3, 0)
    ride.speed = 0
    game.input("z")
    step("land", 20)
    game.input("f")
    step("land", 50)
    game.input("e")
    assert q.finished and q.gold == 5 and q.bonus == 10
    assert game.weapons.capacity == game.weapons.ammo == 20
    assert game.quest_ui.banner.enabled
    game.quest_ui.guide(game)
    assert not game.quest_ui.marker.enabled


if __name__ == "__main__":
    app = Ursina(
        window_type="offscreen",
        size=(960, 540),
        development_mode=False,
        editor_ui_enabled=False,
    )
    game = Game()
    game.start_pit()
    check(game)
    print("Tutorial passed")
