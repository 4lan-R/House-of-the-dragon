from game.core.input import Controls


def encounter(game):
    hero = game.player.body
    combat = game.combat

    def frames(n):
        for _ in range(n):
            game.tick(Controls(), 0.025)

    game.reset()
    game.input("o")
    assert game.target is None
    game.input("left mouse down")
    game.input("right mouse down")
    assert not game.weapons.swing and not game.weapons.guarding
    hero.position = (0, 0, 0)
    frames(1)
    game.input("o")
    first = combat.waves[0][0]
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
    hero.position = (0, 0, 0)
    game.input("z")
    frames(76)
    first = combat.waves[0][0]
    assert first.z < first.home.z
    assert all(n.position == n.home for n in combat.actors if n != first)
    assert not combat.arrows and game.player.health == 100
    game.weapons.strike(game.trainer)
    assert game.trainer.hp == 100 and not game.weapons.hits
    game.input("z up")
    frames(60)
    assert game.player.health < 100
    assert len({n for wave in combat.waves for n in wave}) == 11
    for i, (swords, bows) in enumerate(((1, 0), (1, 1), (1, 2), (2, 2), (1, 0))):
        squad = combat.waves[i]
        assert combat.wave == i and sum(bool(n.sword) for n in squad) == swords
        assert sum(bool(n.bow) for n in squad) == bows
        assert all(n.waiting for n in combat.actors if n.hp and n not in squad)
        if i == 1:
            frames(40)
            assert combat.arrows and squad[0].position != squad[0].home
        for n in squad:
            combat.damage_enemy(n, 100)
            frames(1)
            assert bool(combat.break_time) == (n == squad[-1] and i < 4)
        assert not combat.arrows
        frames(82)
    assert game.hud.wave.text == "TRAINING COMPLETE"
    game.reset()
    assert not combat.arrows and not combat.pixels
    assert all(n.enabled and n.position == n.home for n in combat.actors)
    archer = next(n for n in combat.actors if n.bow)

    def unlock_archer():
        combat.damage_enemy(first, 100)
        frames(81)
        assert not archer.waiting

    unlock_archer()
    hero.position = (0, 0, -17)
    archer.position = (0, 0, -13)
    archer.delay = 0
    frames(20)
    assert abs(archer.z + 12.25) < 0.01 and archer.forward.z < -0.99
    assert archer.retreating and game.player.health == 92
    frames(75)
    assert not archer.retreating and 7 <= archer.z - hero.z < 7.05
    hero.position = (3, 4, 10)
    archer.position = (3, 4, 12.01)
    frames(10)
    assert archer.z <= 12.021

    for guard, yaw, health in ((True, 0, 100), (False, 0, 92), (True, 180, 92)):
        game.reset()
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
        assert combat.pixels
    game.reset()
    unlock_archer()
    archer.position = (0, 0, -12)
    combat.bounds(archer)
    game.view.yaw = 90
    game.input("o")
    assert game.target is archer
    game.input("2")
    game.input("x")
    frames(12)
    assert archer.hp == 25 and combat.active and game.weapons.ammo == 9
    assert combat.pixels
    game.reset()
    enemy = game.guards[0]
    for n in combat.actors:
        n.enabled = n == enemy
    enemy.position = (0, 0, -15.6)
    combat.bounds(enemy)
    combat.active = True
    game.input("o")
    assert game.target is enemy
    game.input("x")
    frames(10)
    assert enemy.hp == 25 and combat.pixels
    bar = game.health_bars[0]
    assert abs(bar.fill.scale_x - 0.5) < 0.001 and bar.anchor.y > enemy.y + 1.9
    assert enemy.z > -15.6 and game.player.health == 100
    frames(10)
    assert game.player.health == 100
    for _ in range(40):
        frames(1)
        if game.player.health < 100:
            break
    assert game.player.health == 90
    frames(18)
    game.input("x")
    frames(12)
    assert enemy.enabled and not enemy.hp and game.weapons.hits == 2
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
    combat.push(hero, hero.forward, 1)
    frames(10)
    assert hero.z <= 12.021
    game.reset()
    # Restart while the bow user and trainer are still falling.
    game.input("2")
    for squad in combat.waves[:-1]:
        for npc in squad:
            combat.damage_enemy(npc, 100)
        frames(81)
    combat.damage_enemy(game.trainer, 100)
    game.player.health = 1
    game.input("f")
    frames(52)
    assert hero in combat.falls and game.trainer in combat.falls
    assert hero.rotation_x < 0 and game.trainer.rotation_x < -85
    game.input("r")
    assert not combat.falls and hero.rotation_x == game.trainer.rotation_x == 0
    assert game.weapons.sword.enabled and game.hud.help.enabled
