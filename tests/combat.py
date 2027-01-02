from game.core.input import Controls
from game.core.settings import BLOCK_COST, BOW_COST, SWORD_COST
from game.systems.collision import update_hitbox


def melee(game):
    def advance(n, controls=None):
        controls = controls or Controls()
        for _ in range(n):
            game.tick(controls, 0.025)

    for action in ("parry", "step", "hold", "miss"):
        game.reset()
        game.input("1")
        npc = game.guards[0]
        hero = game.player.body
        npc.position = (0, 0, -15.6)
        update_hitbox(npc)
        game.combat.encounter.engage(npc)
        if action == "hold":
            game.input("z")
        advance(10)
        assert npc.attack_time and game.player.health == 100
        if action == "parry":
            game.input("z")
        if action == "step":
            game.input("c")
        advance(10, Controls(right=1) if action == "step" else Controls())
        if action == "miss":
            assert game.player.health == 86
        else:
            assert game.player.health == 100
        if action == "parry":
            assert npc.delay > 0.8 and not npc.attack_time
        if action == "step":
            assert hero.x > 2 and game.player.stamina == 82
        if action == "hold":
            assert npc.attack_time and game.player.stamina == 85

    game.reset()
    game.input("1")
    game.input("x")
    for expected in (1, 2):
        advance(10)
        game.input("x")
        assert game.weapons.queued
        advance(6)
        assert game.weapons.combo == expected and game.weapons.swing
    assert 64 <= game.player.stamina < 70

    # Mashing attack into a raised blade must give the soldier a turn.
    for flank in (False, True):
        game.reset()
        game.input("1")
        npc = game.guards[0]
        npc.position = (0, 0, -15.6)
        update_hitbox(npc)
        game.combat.encounter.engage(npc)
        game.input("o")
        for frame in range(41):
            if frame % 5 == 0:
                game.input("x")
            advance(1)
            if frame == 19:
                assert npc.hp == 75 and npc.blade_guard
                if flank:
                    hero.position = npc.position - npc.forward * 1.36
                    game.weapons.strike(npc, melee=True)
                    assert npc.hp == 50
                    break
        if not flank:
            assert npc.hp == 75 and game.weapons.hits == 1
            assert game.player.health == 86
    game.reset()


def encounter(game):
    melee(game)
    hero = game.player.body
    combat = game.combat

    def frames(n):
        for _ in range(n):
            game.tick(Controls(), 0.025)

    game.reset()
    game.input("1")
    player = game.player
    player.stamina = SWORD_COST
    game.input("x")
    assert game.weapons.swing and player.stamina == 0
    game.reset()
    game.input("2")
    player.stamina = BOW_COST - 1
    game.input("x")
    assert game.weapons.ammo == 10 and not game.weapons.cooldown
    player.stamina = BOW_COST
    game.input("x")
    assert game.weapons.ammo == 9 and player.stamina == 0
    game.reset()
    game.input("1")
    player.stamina = BLOCK_COST * 2
    game.input("z")
    game.input("x")
    assert player.stamina == BLOCK_COST * 2
    combat.damage.hit_hero(hero.forward, 8)
    assert player.stamina == BLOCK_COST and player.health == 100
    combat.damage.hit_hero(hero.forward, 10)
    assert player.stamina == 0 and not game.weapons.guarding
    combat.damage.hit_hero(hero.forward, 10)
    assert player.health == 90
    frames(60)
    assert game.weapons.guarding
    game.reset()
    game.input("1")
    game.input("o")
    assert game.target is None
    game.input("left mouse down")
    game.input("right mouse down")
    assert not game.weapons.swing and not game.weapons.guarding
    hero.position = (0, 0, 0)
    frames(80)
    assert not combat.encounter.active and all(
        n.position == n.home for n in combat.actors
    )
    first = combat.encounter.waves[0][0]
    game.weapons.strike(first)
    game.input("o")
    assert game.target is first and game.health_bars[0].marker.enabled
    game.input("z")
    game.tick(Controls(right=1, look_x=0.5), 0.025)
    assert hero.x > 0 and game.weapons.guarding
    assert hero.forward.dot((first.position - hero.position).normalized()) > 0.9
    game.input("z up")
    game.input("o")
    assert game.target is None and not game.health_bars[0].marker.enabled
    yaw = game.view.yaw
    game.tick(Controls(look_x=0.1), 0.025)
    assert game.view.yaw != yaw
    game.reset()
    game.input("1")
    hero.position = (0, 0, 0)
    game.weapons.strike(first)
    game.input("z")
    frames(90)
    first = combat.encounter.waves[0][0]
    assert first.z < first.home.z
    assert all(n.position == n.home for n in combat.actors if n != first)
    assert not combat.arrows and game.player.health == 100
    assert game.trainer.hp == 300 and game.weapons.hits == 1
    game.input("z up")
    frames(60)
    assert game.player.health < 100
    assert len({n for wave in combat.encounter.waves for n in wave}) == 11
    for i, (swords, bows) in enumerate(((1, 0), (1, 1), (1, 2), (2, 2), (1, 0))):
        squad = combat.encounter.waves[i]
        assert (
            combat.encounter.wave == i and sum(bool(n.sword) for n in squad) == swords
        )
        assert sum(bool(n.bow) for n in squad) == bows
        assert all(n.waiting for n in combat.actors if n.hp and n not in squad)
        if i:
            assert not combat.encounter.active and all(n.waiting for n in squad)
            game.weapons.strike(squad[0])
        if i == 1:
            frames(40)
            assert combat.arrows and squad[0].position != squad[0].home
        if i == 4:
            game.input("o")
            assert game.target is game.trainer
            for _ in range(3):
                combat.damage.damage_enemy(game.trainer, 999)
            frames(1)
            assert game.target is None and game.trainer.hp == 1
            assert game.trainer not in combat.damage.falls and game.trainer.waiting
            break
        for n in squad:
            combat.damage.damage_enemy(n, 100)
            frames(1)
            assert bool(combat.encounter.break_time) == (n == squad[-1] and i < 4)
        assert not combat.arrows
        frames(82)
    assert game.hud.wave.text == "TRAINING COMPLETE"
    assert (
        game.hud.subtitle.enabled
        and game.hud.dialogue.text == "Four hits! I let you have three."
    )
    frames(110)
    assert game.hud.speaker.text == "Aeron Targaryen"
    frames(110)
    assert not game.hud.subtitle.enabled
    game.reset()
    assert not combat.arrows and not combat.damage.pixels
    assert all(n.enabled and n.position == n.home for n in combat.actors)
    archer = next(n for n in combat.actors if n.bow)

    game.weapons.strike(archer)
    assert combat.encounter.waves[0] == [archer] and archer.hp == 50
    hero.position = game.trainer.position + game.trainer.forward * 1.4
    game.weapons.strike(game.trainer)
    assert archer.waiting and not game.trainer.waiting and combat.encounter.tags == 1
    frames(24)
    assert player.health == 75 and not combat.arrows
    for _ in range(3):
        game.weapons.strike(game.trainer)
    assert (
        combat.encounter.lesson
        and not combat.encounter.active
        and combat.encounter.wave == 0
    )
    game.weapons.strike(first)
    assert combat.encounter.active and not first.waiting and game.trainer.waiting
    game.reset()
    assert combat.encounter.waves[0] == [first]

    def unlock_archer():
        combat.damage.damage_enemy(first, 100)
        frames(81)
        assert archer.waiting and not combat.encounter.active
        game.weapons.strike(combat.encounter.waves[1][0])
        assert not archer.waiting

    unlock_archer()
    hero.position = (0, 0, -17)
    archer.position = (0, 0, -13)
    archer.delay = 0
    frames(20)
    assert abs(archer.z + 12.25) < 0.01 and archer.forward.z < -0.99
    assert archer.retreating and game.player.health == 90
    frames(75)
    assert not archer.retreating and 7 <= archer.z - hero.z < 7.05
    hero.position = (3, 4, 10)
    archer.position = (3, 4, 12.01)
    frames(10)
    assert archer.z <= 12.021

    for guard, yaw, health in ((True, 0, 100), (False, 0, 90), (True, 180, 90)):
        game.reset()
        game.input("1")
        unlock_archer()
        for n in combat.actors:
            n.enabled = n == archer
        hero.position = (archer.x, 0, 5)
        archer.delay = 0
        game.view.yaw = yaw
        if guard:
            game.input("z")
        frames(18)
        assert game.player.health == health
        assert (hero.z == 5) == (health == 100)
        assert combat.damage.pixels
    game.reset()
    unlock_archer()
    archer.position = (0, 0, -12)
    update_hitbox(archer)
    game.view.yaw = 90
    game.input("o")
    assert game.target is archer
    game.input("2")
    game.input("x")
    frames(12)
    assert archer.hp == 50 and combat.encounter.active and game.weapons.ammo == 9
    assert combat.damage.pixels
    game.reset()
    game.input("1")
    enemy = game.guards[0]
    for n in combat.actors:
        n.enabled = n == enemy
    enemy.position = (0, 0, -15.6)
    update_hitbox(enemy)
    assert combat.encounter.engage(enemy)
    game.input("o")
    assert game.target is enemy
    game.input("x")
    frames(10)
    assert enemy.hp == 75 and combat.damage.pixels
    bar = game.health_bars[0]
    assert abs(bar.fill.scale_x - 0.75) < 0.001 and bar.anchor.y > enemy.y + 1.9
    assert enemy.z > -15.6 and game.player.health == 100
    frames(10)
    assert game.player.health == 100
    for _ in range(40):
        frames(1)
        if game.player.health < 100:
            break
    assert game.player.health == 86
    frames(18)
    game.input("x")
    frames(12)
    assert enemy.hp == 50 and game.weapons.hits == 2
    # Allow the recovery guard to drop before each clean follow-up.
    for expected in (25, 0):
        frames(22)
        game.input("x")
        frames(12)
        assert enemy.hp == expected
    assert enemy.enabled and game.weapons.hits == 4
    assert game.target is None
    assert not bar.anchor.enabled
    assert game.player.collisions.walkable(0, -15.6, 0)
    frames(36)
    assert abs(enemy.rotation_x + 90) < 0.1
    frames(52)
    assert not enemy.enabled
    game.reset()
    assert bar.anchor.enabled and bar.fill.scale_x == 1
    hero.position = (3, 4, 11.9)
    combat.damage.push(hero, hero.forward, 1)
    frames(10)
    assert hero.z <= 12.021
    game.reset()
    # A frontal hit on the raised shield invites a counter. Catching the
    # counter gives the player an opening without costing health.
    game.start_pit()
    game.input("1")
    trainer = game.trainer
    hero.position = trainer.position + trainer.forward * 1.5
    game.view.yaw = hero.rotation_y = 0
    game.weapons.strike(trainer, melee=True)
    frames(15)
    assert trainer.guard > 0.65 and game.audio_mix.voice
    game.input("escape")
    game.input("escape")
    game.weapons.strike(trainer)
    assert trainer.counter and combat.encounter.tags == 1
    game.input("z")
    frames(23)
    assert trainer.exposed and player.health == 100
    game.weapons.strike(trainer)
    assert combat.encounter.tags == 2
    game.reset()
    assert not game.audio_mix.voice
    # Exercise real trainer swings, including a pulled finishing blow.
    game.input("2")
    for squad in combat.encounter.waves[:-1]:
        for npc in squad:
            combat.damage.damage_enemy(npc, 100)
        frames(81)
    trainer = game.trainer
    hero.position = trainer.position + trainer.forward * 1.4
    frames(30)
    assert trainer.waiting and player.health == 100
    game.weapons.strike(trainer)
    player.health = 40
    frames(24)
    assert player.health == 15
    frames(80)
    assert player.health == 15 and trainer.waiting and combat.encounter.lesson
    assert not combat.damage.falls and not trainer.attack_time
    game.reset()
    assert (
        trainer.hp == 300 and not combat.encounter.lesson and not combat.encounter.tags
    )
    game.input("2")
    game.player.health = 1
    game.input("f")
    frames(52)
    assert hero in combat.damage.falls and game.trainer not in combat.damage.falls
    assert hero.rotation_x < 0 and game.trainer.rotation_x == 0
    game.input("r")
    assert not combat.damage.falls and hero.rotation_x == game.trainer.rotation_x == 0
    assert not game.weapons.equipped and not game.menu.root.enabled
