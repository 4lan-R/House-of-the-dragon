"""Offscreen integration checks, invoked by main.py --smoke."""

from itertools import pairwise
from math import atan2, degrees, dist
from pathlib import Path
from tempfile import TemporaryDirectory

from ursina import Vec3, camera, held_keys, mouse, time

from game.camera.occlusion import camera_limit
from game.core.game import Game
from game.core.input import Controls
from game.core.settings import MOUSE_SENSITIVITY, WALK_SPEED
from game.entities.character import Character
from game.systems.projectiles import launch_arrow
from game.world import dragon_pit, forest_trail, north_road
from game.world.regions import ROUTES
from tests.combat import encounter


def check_arena(game):
    level = game.level
    encounter = game.combat.encounter
    assert len(level.trainees) == 10
    assert level.trainer is encounter.trainer
    assert level.trainer.title != "Daemon"
    for npc in [*level.trainees, level.trainer]:
        assert level.collisions.walkable(npc.x, npc.z, 0, ignore=npc)
    assert encounter.engage(level.trainees[0])
    assert all(n.waiting for n in game.guards)
    assert encounter.engage(level.trainer)
    assert encounter.squad == (level.trainer,)
    encounter.finish_lesson("four_hits")
    encounter.reset()


def check_patrol(game):
    foot = [
        g
        for g in game.guards
        if getattr(g, "faction", None) == "Targaryen"
        and not g.knight
        and g.home.z < -40
        and g.home.y == 0
    ]
    sentry = next(g for g in game.guards if abs(g.home.z) == 17)
    for _ in range(6):
        game.tick(Controls(), 0.04)
    assert len(foot) == 2
    for guard in foot:
        assert guard.position != guard.home
        assert guard.left_leg.model.getZ() > 0.12
        assert guard.right_leg.model.getZ() < -0.12
        assert abs(guard.left_arm.model.getP()) > 16
    assert sentry.position == sentry.home and sentry.left_leg.model.getZ() == 0


def check_quests(game):
    game.start_pit()
    game.input("j")
    assert game.quest_ui.book.enabled
    assert game.quest_ui.rows[0][1].text == "ACTIVE"
    game.input("down arrow")
    assert game.quest_ui.heading.text == "Road to the Pit"
    assert game.quest_ui.rows[1][1].text == "LOCKED"
    assert game.quest.index == 0
    game.input("up arrow")
    assert game.quest_ui.heading.text == "Battle Lesson"
    game.input("2")
    assert game.weapons.equipped != "2"
    game.input("escape")
    assert not game.quest_ui.book.enabled
    game.input("1")
    game.input("z")
    for _ in range(12):
        game.tick(Controls(), 0.04)
    game.input("z up")
    assert game.quest.stage == 1
    game.quest_ui.guide(game)
    assert game.quest_ui.marker.enabled and game.quest_ui.distance.text
    game.combat.encounter.finish_lesson("four_hits")
    game.tick(Controls(), 0.04)
    assert game.quest.stage == 2
    game.weapons.strike(game.practice_targets[0])
    assert game.quest.completed == {"battle_lesson"}
    assert game.quest_ui.banner.enabled
    assert "+5 gold coins" in game.quest_ui.prize.text
    assert game.weapons.ammo == game.weapons.capacity == 12
    game.quest_ui.advance(4.1)
    assert not game.quest_ui.banner.enabled

    game.activate(game.city, walking=True)
    body = game.player.body
    body.position = (0, 0, -78)
    game.tick(Controls(), 0.04)
    assert game.quest.stage == 0
    horse = game.level.horses[0]
    body.position = (horse.x + 1.7, 0, horse.z)
    game.tick(Controls(), 0.04)
    assert game.quest.stage == 1
    game.input("e")
    game.tick(Controls(), 0.04)
    assert body.mount is horse and game.quest.stage == 2
    body.position = (120, 0, 0)
    game.tick(Controls(), 0.04)
    assert game.quest.stage == 2
    body.position = dragon_pit.SPAWN
    game.tick(Controls(), 0.04)
    assert game.quest.current["id"] == "blood_and_fire"
    game.input("e")
    assert not body.mount
    dragon = game.ride.dragon
    game.player.body.position = dragon.position + Vec3(0, 0, 2.5)
    game.tick(Controls(), 0.04)
    assert game.quest.stage == 1
    game.input("e")
    game.tick(Controls(), 0.04)
    assert game.ride.active and game.quest.stage == 2
    dragon.position = (0, 0, -45)
    game.input("space")
    for _ in range(100):
        game.tick(Controls(), 0.04)
        if game.quest.finished:
            break
    assert game.weapons.capacity == game.weapons.ammo == 20
    assert game.quest.finished and game.ride.phase == "air"
    assert game.hud.quest_detail.text == game.quest.detail
    game.quest_ui.guide(game)
    assert not game.quest_ui.marker.enabled
    with TemporaryDirectory() as folder:
        path = Path(folder) / "quests.json"
        game.quest.path = path
        game.quest.save()
        game.quest.path = None
        game.start_pit()
        game.start_campaign(path)
        assert game.level is game.city and game.quest.finished
        assert game.weapons.capacity == game.weapons.ammo == 20
        game.input("r")
        assert game.quest.finished and game.weapons.capacity == 20
        game.input("j")
        assert "15 gold coins" in game.quest_ui.footer.text
        game.input("n")
        game.input("escape")
        assert game.quest.finished
        game.input("j")
        game.input("n")
        game.input("enter")
        assert game.prologue and not game.quest.completed
        assert game.weapons.capacity == 10
        game.prologue.finish()
        game.quest.path = None


def run(app, game: Game) -> None:
    player = game.player.body
    obstacles = game.view.obstacles
    update = game.update

    def reset():
        # Isolate practice and traversal checks from the live encounter.
        game.reset()
        for npc in game.combat.actors:
            npc.enabled = False

    for _ in range(4):
        app.step()
    start = Vec3(player.position)
    game.input("escape")
    assert game.menu.settings.enabled and game.menu.root.enabled
    game.input("x")
    game.tick(Controls(forward=1, look_x=1), 0.04)
    assert player.position == start and not game.weapons.swing
    game.menu.maps_tab.on_click()
    assert game.menu.maps.enabled and not game.menu.settings.enabled
    game.input("escape")
    assert not game.menu.root.enabled and player.position == start
    game.input("m")
    assert game.menu.selected is None and not game.menu.confirm.enabled
    game.menu.sites["Training Pit"].on_click()
    game.input("scroll up")
    assert game.menu.zoom == 2
    game.input("right arrow")
    game.input("t")
    assert game.menu.alternate
    game.input("scroll down")
    assert game.menu.confirm.enabled and player.position == start
    game.menu.restart_selected()
    assert game.in_training_ground() and not game.combat.encounter.active
    assert game.player.collisions.walkable(player.x, player.z, player.y)
    assert (
        player.forward.dot((game.trainer.position - player.position).normalized())
        > 0.99
    )
    game.weapons.strike(game.trainer)
    game.input("escape")
    before = Vec3(game.trainer.position)
    game.tick(Controls(), 0.04)
    assert game.trainer.position == before
    game.input("escape")
    game.reset()
    assert len(game.guards) == len({g.style.hair_color for g in game.guards}) == 10
    assert game.trainer.style.eye_color == player.style.eye_color
    assert game.trainer.style.outfit == player.style.outfit
    assert (
        game.trainer.style.hair_color == "ffffff"
        and game.trainer.scale_y > player.scale_y
    )
    assert not game.player.collisions.walkable(game.trainer.x, game.trainer.z, 4)
    assert any(item.name == "flag" for item, _ in obstacles)
    for actor in (player, game.trainer, *game.guards):
        assert isinstance(actor, Character)
        for part in actor.fade_parts:
            assert part.model.getParent() == part
            assert part.model.getNumChildren() == 1
    guard = game.guards[0]
    motion = game.motions[1]
    motion.previous = guard.position - guard.forward * 0.12
    motion.update(game.combat, 1 / 30)
    assert guard.left_leg.model.getZ() > 0 > guard.right_leg.model.getZ()
    assert guard.left_leg.model.getY() > 0 == guard.right_leg.model.getY()
    assert player.left_leg.model.getZ() == game.guards[1].left_leg.model.getZ() == 0
    motion.reset()
    assert guard.left_leg.model.getZ() == 0
    for guard in game.guards:
        assert not game.player.collisions.walkable(guard.x, guard.z, guard.y)
    assert game.player.collisions.walkable(0, 9, 2)
    for kind in ("rail", "wall", "arch", "tower", "nest", "tree", "guard"):
        item, bounds = next(pair for pair in obstacles if pair[0].name == kind)
        # Trace through an actual block, avoiding gaps in rails and foliage.
        first = min(item.boxes, key=lambda box: box[2][0])
        center = Vec3(*[(lo + hi) / 2 for lo, hi in first])
        direction = Vec3(0, 0, 1)
        front = Vec3(center.x, center.y, bounds[2][0])
        sample = [(item, bounds)]
        assert camera_limit(sample, front - direction * 5, direction, 8, 0.3) < 5
        assert item.enabled and item.opacity == 1, kind
        camera_limit(sample, center, direction, 8, 0.3)
        assert item.enabled and 0 < item.alpha < 1, kind
        if kind == "guard":
            assert all(part.alpha == item.alpha for part in item.fade_parts)
            assert game.guards[1].alpha == 1
        camera_limit(sample, front - direction * 0.3, -direction, 8, 0.3)
        assert item.enabled and item.alpha == 1, kind
    # Facing a wall at contact leaves it solid. Turning around puts it behind us.
    player.position = (3, 4, 12.01)
    assert not game.player.collisions.walkable(3, 12.1, 4)
    wall = next(o for o, b in obstacles if o.name == "wall" and b[0][0] == 1.5)
    game.view.follow(player.position, 0.3)
    assert wall.enabled and wall.opacity == 1
    game.view.yaw = 180
    game.view.follow(player.position, 0.3)
    assert wall.enabled and 0 < wall.opacity < 1
    game.view.yaw = 0
    game.view.follow(player.position, 0.3)
    assert wall.opacity == 1
    time.dt = 0.025
    encounter(game)
    reset()
    assert sum(g.bow is not None for g in game.guards) == 5
    assert sum(g.sword is not None for g in game.guards) == 5
    assert game.trainer.shield is not None and game.trainer.sword is not None
    player.position = (-7.5, 4, 14.6)
    game.input("x")
    for _ in range(20):
        update()
    assert game.weapons.hits == 1
    player.position = (6.6, 4, 18.6)
    game.view.pitch = 14
    game.input("2")
    game.input("x")
    for _ in range(28):
        update()
    assert game.weapons.hits == 2 and game.weapons.ammo == 9
    game.input("e")
    assert game.weapons.ammo == 10
    reset()
    assert game.weapons.shield.enabled
    game.input("z")
    game.input("x")
    assert game.weapons.guarding and not game.weapons.swing
    game.input("f")
    for _ in range(42):
        update()
    assert game.player.health == 100 and not game.weapons.bolt.enabled
    game.input("f")
    game.view.yaw = 180
    for _ in range(42):
        update()
    assert game.player.health == 90
    game.input("z up")
    game.input("2")
    assert not game.weapons.shield.enabled and not game.weapons.guarding
    reset()
    player.position = (-3, 0, -11.5)
    game.input("x")
    for _ in range(4):
        update()
    assert game.weapons.hits == 0
    for _ in range(5):
        update()
    assert any(e.enabled for e in game.weapons.motion.trail)
    assert game.weapons.hits == 1
    game.input("2")
    assert not any(e.enabled for e in game.weapons.motion.trail)
    reset()
    player.position = (-3, 0, -11.5)
    game.input("x")
    for _ in range(20):
        update()
    assert game.weapons.hits == 1 and game.weapons.swing == 0
    assert not any(e.enabled for e in game.weapons.motion.trail)
    reset()
    gear = game.weapons
    for key in ("1", "2"):
        game.input(key)
        game.input("z")
        game.input("h")
        assert not (gear.sword.enabled or gear.shield.enabled or gear.bow.enabled)
        assert not game.hud.reticle.enabled and not game.view.aiming
        assert "UNARMED" in game.hud.loadout.text
        stamina, ammo = game.player.stamina, gear.ammo
        game.input("x")
        game.input("z")
        assert not (gear.guarding or gear.parry_time or gear.arrows or gear.swing)
        assert (game.player.stamina, gear.ammo) == (stamina, ammo)
        game.input("z up")
        game.input("h")
        assert gear.equipped == key and game.view.aiming == (key == "2")
    player.position = (-3, 0, -17)
    game.view.pitch = 14
    game.view.follow(player.position, 0.1)
    game.input("2")
    game.input("x")
    assert game.weapons.arrows and game.weapons.ammo == 9
    game.input("x")
    assert game.weapons.ammo == 9
    for _ in range(28):
        update()
    assert game.weapons.hits == 1 and not game.weapons.arrows
    player.position = (3, 4, 10)
    game.view.follow(player.position, 0.1)
    game.input("x")
    assert game.weapons.arrows
    for _ in range(10):
        update()
    assert not game.weapons.arrows
    game.input("1")
    game.input("2")
    assert game.weapons.ammo == 8
    for _ in range(8):
        for _ in range(28):
            update()
        game.input("x")
    for _ in range(28):
        update()
    game.input("x")
    assert not game.weapons.arrows and game.weapons.ammo == 0
    assert "0/10" in game.hud.loadout.text
    reset()
    assert game.weapons.ammo == 10
    assert game.weapons.sword.enabled and game.weapons.hits == 0
    game.player.stamina = 1
    for _ in range(2):
        game.tick(Controls(forward=1, running=True), time.dt)
    assert game.player.exhausted and game.hud.stamina.value == 0
    for _ in range(80):
        game.tick(Controls(), time.dt)
    assert not game.player.exhausted and game.hud.stamina.value == 30
    game.input("space")
    for _ in range(40):
        game.tick(Controls(), time.dt)
    assert game.hud.health.value == 100
    player.y = 5
    for _ in range(40):
        game.tick(Controls(), time.dt)
    assert 0 < game.hud.health.value < 100
    player.y = 16
    for _ in range(60):
        game.tick(Controls(), time.dt)
    assert not game.hud.defeat.enabled and game.hud.health.value == 0
    for _ in range(40):
        game.tick(Controls(), time.dt)
    assert game.hud.defeat.enabled and abs(player.rotation_x + 90) < 0.1
    reset()
    assert game.hud.health.value == game.hud.stamina.value == 100
    assert not game.hud.defeat.enabled
    assert player.rotation_x == 0 and player.z == -17
    collisions = game.player.collisions
    assert collisions.walkable(0.8, 0, 0)
    assert not collisions.walkable(0.95, 0, 0)
    tree = next(obj for obj, _ in obstacles if obj.name == "tree")
    (left, _), (bottom, _), (back, front) = tree.boxes[1]
    assert not collisions.walkable(left - 0.2, (back + front) / 2, bottom)
    player.position = (0, 4, 13)
    game.input("space")
    for _ in range(32):
        update()
        assert player.y + 1.76 < 6.6
    assert player.y == 4
    player.position = (0, 0, 5.0)
    held_keys["w"] = held_keys["shift"] = 1
    for _ in range(10):
        update()
    assert player.z <= 5.02 and player.y == 0
    held_keys["shift"] = 0
    game.input("space")
    for _ in range(24):
        update()
    held_keys["w"] = 0
    assert player.z > 5.5 and player.y == 1
    held_keys["s"] = 1
    for _ in range(34):
        update()
    held_keys["s"] = 0
    assert player.z <= 5.02 and player.y == 0
    reset()
    time.dt = 0.1 / WALK_SPEED
    held_keys["d"] = 1
    for _ in range(48):
        update()
    held_keys["d"] = 0
    assert game.view.yaw == 0 and abs(camera.x - player.x) < 0.001 and player.x > 4
    mouse.velocity = Vec3(0.1, -0.05, 0)
    update()
    mouse.velocity = Vec3(0, 0, 0)
    assert (
        abs(camera.rotation_x - (10 + 0.05 * MOUSE_SENSITIVITY)) < 0.001
        and abs(game.view.yaw - 14) < 0.001
    )
    angle = camera.rotation_y
    held_keys["a"] = 1
    for _ in range(48):
        update()
    held_keys["a"] = 0
    assert angle > 0 and abs(camera.rotation_y - angle) < 0.001
    reset()
    for key, units in [
        ("w", 4),
        ("a", 13),
        ("d", 13),
        ("w", 28),
        ("s", 8),
        ("d", 16),
        ("w", 3.6),
    ]:
        held_keys[key] = 1
        steps = round(units * 10)
        for _ in range(steps + 200):
            before = player.x, player.z
            update()
            if before == (player.x, player.z):
                if game.player.speed_y == 0:
                    game.input("space")
            else:
                steps -= 1
                if steps == 0:
                    break
        held_keys[key] = 0
        assert steps == 0, player.position
    assert not any(g.enabled for g in game.embers.items), player.position
    print("Route complete:", game.hud.label.text)
    game.input("r")
    assert game.embers.count == 0 and all(g.enabled for g in game.embers.items)

    # Follow the northern road from the snowfield over the moat to the hearth.
    game.input("m")
    game.menu.sites["Winterfell"].on_click()
    game.menu.restart_selected()
    north = game.level
    check_arena(game)
    assert len(game.guards) == 26 and not north.school and not north.gate
    assert game.hud.label.text == "WINTERFELL"
    assert not north.collisions.walkable(12, -22, 0)
    assert [p.name for p in north.court.people] == [
        "Queen Elara",
        "Prince Rowan",
        "Prince Torren",
    ]
    for person in north.court.people:
        x = person.standing_x * 0.55
        assert north.collisions.walkable(x, person.z, 0)
        player.position = (x, 0, person.z)
        for _ in range(26):
            game.tick(Controls(), 0.04)
        assert north.court.active is person and person.progress == 1
        assert game.hud.subtitle.enabled
    game.reset()
    for _ in range(round(60.8 / (0.04 * WALK_SPEED))):
        game.tick(Controls(forward=1), 0.04)
    assert 16 < player.z < 18 and player.y == 0
    assert not any(layer.enabled for layer in north.weather.layers)
    game.weapons.strike(game.guards[0])
    assert game.combat.encounter.active
    game.input("r")
    game.tick(Controls(), 0.04)
    assert not game.combat.encounter.active and all(
        layer.enabled for layer in north.weather.layers
    )

    # All maps share one hero, but have independent navigation and combat.
    game.input("m")
    game.menu.sites["King's Landing"].on_click()
    assert game.menu.selected == "King's Landing" and game.menu.page == "maps"
    game.menu.restart_selected()
    city = game.world
    assert not north.world.enabled
    assert not game.pit.world.enabled
    assert sum(getattr(g, "faction", None) == "Targaryen" for g in game.guards) == 36
    assert sum(getattr(g, "bandit", False) for g in game.guards) == 4
    assert not game.weapons.targets and not game.trainer
    assert sum(obj.name == "house" for obj, _ in game.view.obstacles) == 119
    for name in ("throne", "king", "queen"):
        assert sum(obj.name == name for obj, _ in game.view.obstacles) == 1
    seats = [bounds for obj, bounds in game.view.obstacles if obj.name == "court_seat"]
    assert len(seats) == 8 and sum(bounds[0][1] < 0 for bounds in seats) == 5
    assert (
        sum(
            obj.name == "aeron_seat" and bounds[0][0] > 0
            for obj, bounds in game.view.obstacles
        )
        == 1
    )
    world = game.player.collisions
    assert world.walkable(0, 49, 0) and not world.walkable(12, 61, 0)
    assert not world.walkable(11, 33, 0) and not world.walkable(0, 9, 0)
    for guard in game.guards:
        assert world.walkable(guard.x, guard.z, guard.y, ignore=guard)
    court = game.level.court
    assert len(court.people) == 8
    assert [n.name for n in court.people].count("Lord Frost") == 1
    lords = court.people[:5]
    assert len({tuple(lord.scale) for lord in lords}) == 5
    assert lords[0].scale_y > lords[3].scale_y > lords[2].scale_y
    assert max(lords, key=lambda lord: lord.scale_x) is lords[3]
    for person in court.people:
        player.position = (2.4 if person.x > 0 else -2.4, 0, person.z)
        assert world.walkable(player.x, player.z, player.y)
        for _ in range(20):
            speaker = court.tick(player, 0.04)
            game.hud.greeting(speaker, 0.04)
        assert speaker is person and person.progress == 1
        assert game.hud.subtitle.enabled and game.hud.speaker.text == person.name
        assert (
            " ".join(
                [
                    *game.hud.dialogue.text.split(),
                    *" ".join(line.text for line in game.hud.playback.pending).split(),
                ]
            )
            == person.line
        )
        assert not world.walkable(person.standing_x, person.z, 0)
    # Walk past the other lords without jumping onto the throne steps.
    player.position = (-2.4, 0, -6)
    game.view.yaw = 0
    for _ in range(round(11.84 / (0.04 * WALK_SPEED))):
        game.tick(Controls(forward=1), 0.04)
    wolf = court.people[0]
    assert player.z >= wolf.z and player.y == 0
    assert (
        court.active is wolf
        and game.hud.speaker.text == wolf.name
        and game.hud.subtitle.enabled
    )
    player.position = (2.4, 0, court.people[-1].z - 2.4)
    for _ in range(20):
        game.hud.greeting(court.tick(player, 0.04), 0.04)
    assert not game.hud.subtitle.enabled and all(p.progress == 0 for p in court.people)
    game.input("r")
    check_patrol(game)
    archers = [g for g in game.guards if g.home.y == 6]
    assert len(archers) == 12 and sum(bool(g.bow) for g in archers) == 10
    assert all(g.dormant or g.position != g.home for g in archers)
    game.view.yaw = 180
    player.x = 3.1
    for _ in range(140):
        if (
            not game.player.speed_y
            and player.y < 6
            and not world.walkable(player.x, player.z - 0.16, player.y)
        ):
            game.input("space")
        game.tick(Controls(forward=1), 0.04)
        if player.z < -61.6 and not game.player.speed_y:
            break
    assert player.y == 6 and player.z < -61.6
    game.input("r")
    game.view.yaw = 0
    for _ in range(round(52 / (0.04 * WALK_SPEED))):
        game.tick(Controls(forward=1), 0.04)
    assert 3.9 < player.z < 4.1 and not game.combat.encounter.active
    assert any(n.position != n.home for n in game.guards)
    game.input("r")
    game.weapons.strike(game.guards[0])
    game.tick(Controls(), 0.025)
    assert 1 < len(game.combat.encounter.squad) < len(game.guards)
    game.input("o")
    assert game.target in game.guards
    game.input("2")
    game.input("x")
    assert game.weapons.arrows
    game.input("m")
    game.menu.enter()
    assert not city.enabled and game.pit.world.enabled
    assert game.trainer and game.in_training_ground() and game.weapons.targets
    assert not game.weapons.arrows and game.target is None
    game.start_city()
    assert game.world is city and city.enabled and not game.combat.encounter.active
    assert all(n.hp == n.max_hp for n in game.guards)

    # The north portcullis blocks passage until raised. Cross both ways.
    gate = game.level.gate
    assert not player.y and not game.player.collisions.walkable(0, gate.z, 0)
    assert game.player.collisions.projectile_blocked(0, 1, gate.z)
    player.position = (0, 0, 50)
    game.input("2")
    game.weapons.ammo = 6
    game.player.health = 67
    for _ in range(41):
        game.tick(Controls(forward=1), 0.125 / WALK_SPEED)
    assert 0 < gate.progress < 1
    for _ in range(54):
        game.tick(Controls(forward=1), 0.125 / WALK_SPEED)
    assert game.level is game.city and city.enabled
    assert game.hud.label.text == "LOWER WARD"
    from game.entities.river_houses import Noble

    assert (
        sum(
            not hasattr(n, "mounted") and not isinstance(n, Noble)
            for n in world.residents
        )
        == 20
    )
    assert sum(getattr(n, "mounted", False) for n in world.residents) == 4
    assert sum(getattr(n, "merchant", False) for n in world.residents) == 4
    assert (
        game.player.health == 67 and game.weapons.ammo == 6 and game.weapons.bow.enabled
    )
    for _ in range(129):
        game.tick(Controls(forward=1), 0.125 / WALK_SPEED)
    assert abs(player.z - 78) < 0.01 and gate.progress == 0
    assert game.minimap.frame.getpixel((0, 0))[3] == 0
    assert game.minimap.frame.getpixel((144, 144))[3] == 255

    # Walk the entire ring road using the normal player collision checks.
    for yaw, x, z, steps in (
        (90, 78, 78, 780),
        (180, 78, -78, 1560),
        (-90, -78, -78, 1560),
        (0, -78, 78, 1560),
        (90, 0, 78, 780),
    ):
        for _ in range(steps):
            game.player.move(Controls(forward=1), yaw, 0.1 / WALK_SPEED)
        assert abs(player.x - x) < 0.02 and abs(player.z - z) < 0.02, player.position
    # Walk the fork in both directions without using the map or resetting gear.
    for yaw, steps, level, x, z in (
        (0, 256, game.city, 0, 110),
        (-90, round(north_road.WEST / 0.125), north, 0, north_road.BEND),
        (0, round((-6 - north_road.BEND) / 0.125), north, 0, -6),
        (180, round((-6 - north_road.BEND) / 0.125), north, 0, north_road.BEND),
        (90, round(north_road.WEST / 0.125), game.city, 0, 110),
        (180, 256, game.city, 0, 78),
    ):
        game.view.yaw = yaw
        for _ in range(steps):
            game.player.move(Controls(forward=1), yaw, 0.125 / WALK_SPEED)
            game.cross_trail(player)
        assert (
            game.level is level
            and abs(player.x - x) < 0.02
            and abs(player.z - z) < 0.02
        ), player.position
        assert (
            game.weapons.bow.enabled
            and game.weapons.ammo == 6
            and game.player.health == 67
        )

    # Take each new road from the ring to the stronghold, then return.
    for route in ROUTES:
        path = (*route.approach_path, route.origin)
        x, z = path[0]
        player.position = (x, 0, z)
        for outbound in (True, False):
            for a, b in pairwise(path if outbound else path[::-1]):
                yaw = degrees(atan2(b[0] - a[0], b[1] - a[1]))
                game.view.yaw = yaw
                frames = round(dist(a, b) / 0.08)
                for _ in range(frames):
                    game.player.move(Controls(forward=1), yaw, 0.08 / WALK_SPEED)
                    game.cross_trail(player)
            if outbound:
                assert (
                    game.level.region is route and abs(player.x) + abs(player.z) < 0.04
                )
                check_arena(game)
                assert all(
                    game.level.collisions.walkable(n.x, n.z, n.y, ignore=n)
                    for n in game.guards
                )
                game.tick(Controls(), 0.04)
            else:
                assert (
                    game.level is game.city
                    and abs(player.x - x) + abs(player.z - z) < 0.04
                )
            assert (
                game.weapons.ammo == 6
                and game.weapons.bow.enabled
                and game.player.health == 67
            )
    player.position = (0, 0, 78)
    game.guards[0].hp = 25
    game.view.yaw = 180
    for _ in range(round(22.56 / (0.04 * WALK_SPEED))):
        game.tick(Controls(forward=1), 0.04)
    assert game.hud.label.text == "KING'S LANDING" and player.z < 59
    assert game.guards[0].hp == 25
    assert game.player.health == 67 and game.weapons.ammo == 6

    # Travel on foot, including the existing terrace jumps. Keep both encounters.
    game.view.yaw = 0
    for _ in range(2350):
        before = player.z
        game.tick(Controls(forward=1), 0.04)
        if game.in_training_ground():
            break
        if before == player.z and not game.player.speed_y:
            game.input("space")
    assert game.level is game.pit and game.in_training_ground(), player.position
    assert game.weapons.bow.enabled and game.weapons.ammo == 6
    assert game.player.health == 67 and game.hud.training.text == "TRAINING PIT"
    game.view.yaw = 180
    for _ in range(2220):
        game.tick(Controls(forward=1), 0.04)
        if game.level is game.city and player.z < 80:
            break
    assert game.level is game.city and 78 < player.z < 80, player.position
    assert game.guards[0].hp == 25 and game.player.health == 67
    assert game.weapons.ammo == 6 and game.weapons.bow.enabled

    player.position = (78, 0, 0)
    game.view.yaw = 90
    for _ in range(round(140.8 / (0.04 * WALK_SPEED))):
        game.tick(Controls(forward=1), 0.04)
        if player.x >= dragon_pit.SPAWN[0]:
            break
    assert player.x >= dragon_pit.SPAWN[0] and game.player.health == 67, player.position

    game.input("m")
    game.menu.sites["Dragon Pit"].on_click()
    game.menu.restart_selected()
    school = game.level.school
    assert player.x == dragon_pit.SPAWN[0] and len(school.keepers) == 9
    assert [d.style.label for d in school.dragons] == [
        "Valerion",
        "Solflare",
        "Zyrax",
        "Karaxes",
        "Melys",
        "Vegaar",
    ]
    assert all(d.style.label in school.status(d) for d in school.dragons)
    black, gold = school.dragons[:2]
    assert school.player_dragon is black and "YOUR DRAGON" in school.status(black)
    assert len({d.style.hide for d in school.dragons}) == 6
    assert len({d.style.horns for d in school.dragons}) == 6
    assert gold.style.horns == "crown" and gold.style.wingspan > black.style.wingspan
    amber, garnet, scarlet, elder = school.dragons[2:]
    assert elder.scale_x == 2 * scarlet.scale_x and elder.sleep == 1
    assert amber.scale_x < garnet.scale_x < scarlet.scale_x
    assert len(garnet.tail) > len(amber.tail) and garnet.head.z > amber.head.z
    assert all(k.target is scarlet for k in school.keepers[-3:])
    for left, right in zip(school.dragons[:4:2], school.dragons[1::2]):
        assert right.z - left.z >= 20 and left.rotation_y == -right.rotation_y
    observed = set()
    game.input("e")
    assert school.cue is None
    # Walk down the central aisle and jump each riser.
    jumps = 0
    for _ in range(round(136 / (0.04 * WALK_SPEED))):
        before = player.x
        game.tick(Controls(forward=1), 0.04)
        for dragon in school.dragons:
            if dragon.sleep == 1 or dragon.preen == 1:
                observed.add(dragon.idle)
        if player.x >= dragon_pit.CENTERS[-1] - 9:
            break
        if before == player.x and not game.player.speed_y:
            game.input("space")
            jumps += 1
    assert player.x >= dragon_pit.CENTERS[-1] - 9 and player.y == 12 and jumps == 12, (
        player.position,
        jumps,
    )
    assert observed == {"preen", "sleep"}
    for i in (*range(9), 8):
        keeper = school.keepers[i]
        keeper.target.idle = "sleep"
        keeper.target.remaining = 10
        keeper.target.pose(0, None, 0, 2)
        assert keeper.target.eyes.scale_y < 0.05
        player.position = (keeper.x - 2, keeper.y, keeper.z + 1)
        assert game.level.collisions.walkable(
            player.x, player.z, keeper.y - 0.11 + 1e-6
        )
        game.input("e")
        assert school.cue == i
        for _ in range(40):
            game.tick(Controls(), 0.04)
        assert keeper.target.eyes.scale_y == 1
        for dragon in school.dragons:
            active = dragon is keeper.target
            assert any(s.enabled for s in dragon.fire) == (active and i % 3 == 2)
            assert (dragon.wings[0].last > 0) == (
                active and (i % 3 == 1 or dragon is gold)
            )
        for _ in range(48):
            game.tick(Controls(), 0.04)
        assert school.cue is None and len(school.completed) == i + 1
        assert game.player.health == 100

    # An approaching companion is intercepted, never hostile.
    game.start_dragon_pit()
    player.position = (dragon_pit.CENTER - 10, 0, -10)
    for _ in range(55):
        game.tick(Controls(), 0.04)
    handler = school.keepers[0]
    assert school.greeting.blocking and handler.grip.rotation_z < -80
    staff_axis = handler.staff.up.normalized()
    for hand in (handler.left_hand, handler.right_hand):
        offset = hand.world_position - handler.staff.world_position
        assert (offset - staff_axis * offset.dot(staff_axis)).length() < 0.06
    assert player.x < handler.x < black.x < school.greeting.origin.x
    assert game.player.health == 100 and school.threat is None
    for _ in range(105):
        game.tick(Controls(), 0.04)
    assert (black.position - school.greeting.origin).length() < 0.01

    # Retreat clears a proximity warning. Hits from farther out provoke a response.
    player.position = (dragon_pit.CENTER, 0, 6)
    game.tick(Controls(), 0.04)
    assert school.threat.dragon is gold
    player.position = (dragon_pit.CENTER, 0, 0)
    game.tick(Controls(), 0.04)
    assert school.threat is None
    target = game.weapons.target_at(gold.position + Vec3(0, 1, 0))
    assert target is gold
    # A real projectile can trigger a rampage from outside breath range.
    game.weapons.arrows.append(
        launch_arrow(player.position + Vec3(0, 1, 0), gold.position + Vec3(0, 1, 0))
    )
    for _ in range(32):
        game.tick(Controls(), 0.04)
    assert school.threat is None and gold in school.rages
    event = school.rages[gold]
    original = event.keeper
    assert max(bit.world_y for bit in gold.fire if bit.enabled) > gold.head.world_y + 2
    bars = {bar.npc: bar for bar in game.health_bars if bar.dragon}
    assert set(bars) == set(school.dragons)
    assert gold.hp == gold.max_hp - 25 and bars[gold].fill.scale_x < bars[gold].width
    game.weapons.strike(black)
    assert black.hp == black.max_hp and black not in school.rages
    for _ in range(170):
        game.tick(Controls(), 0.04)
    assert len(event.falls) == 2 and sum(k.enabled for k in event.reserves) >= 3
    for _ in range(240):
        game.tick(Controls(), 0.04)
    assert not school.rages and not original.enabled
    assert school.keepers[2].enabled and school.keepers[2].target is gold
    player.position = (school.keepers[2].x - 1.5, 0, school.keepers[2].z)
    game.input("e")
    assert school.cue == 2

    game.start_dragon_pit()
    player.position = (dragon_pit.CENTER, 0, 4)
    game.view.yaw = 0
    game.weapons.strike(gold)
    for _ in range(56):
        game.tick(Controls(), 0.04)
    assert school.threat.dragon is gold
    for _ in range(55):
        game.tick(Controls(), 0.04)
    assert game.player.health == 70 and school.threat.kind == "fire"
    aim = Vec3(school.threat.aim)
    for _ in range(10):
        game.tick(Controls(right=1), 0.04)
    assert school.threat.aim == aim and not school.threat.burning
    safe_hp = game.player.health
    # Wait through the rest of Solflare's three-second burst.
    for _ in range(40):
        game.tick(Controls(), 0.04)
        if gold in school.rages:
            break
    assert game.player.health == safe_hp and school.rages[gold].escaped
    assert school.threat is None
    for _ in range(6):
        game.weapons.strike(gold)
    game.tick(Controls(), 0.04)
    assert gold.hp == 0 and not bars[gold].anchor.enabled
    for dragon, dps in ((amber, 40), (garnet, 50), (scarlet, 65)):
        game.start_dragon_pit()
        assert gold.hp == gold.max_hp
        player.position = (
            dragon.x,
            dragon.y,
            dragon.z + (4 + 3.6 * dragon.scale_x - 0.4),
        )
        for _ in range(56):
            game.tick(Controls(), 0.04)
        assert school.threat.kind == "fire" and game.player.health == 100 - dps, (
            game.player.health
        )
    for _ in range(70):
        game.tick(Controls(), 0.04)
        if not game.player.health:
            break
    assert not game.player.health
    for _ in range(30):
        game.tick(Controls(), 0.04)
    assert game.hud.defeat.enabled and not any(s.enabled for s in scarlet.fire)
    assert not any(s.enabled for s in scarlet.embers)
    for dragon, distance, cost in ((gold, 2.65, 35), (amber, 4, 45)):
        game.start_dragon_pit()
        player.position = (dragon.x, dragon.y, dragon.z + distance)
        hits = []
        for _ in range(73):
            hp = game.player.health
            game.tick(Controls(), 0.04)
            if game.player.health < hp:
                hits.append(hp - game.player.health)
                assert dragon.slash.enabled
        assert hits == [cost, cost, 100 - 2 * cost] and game.player.health == 0
        for _ in range(12):
            game.tick(Controls(), 0.04)
        assert not dragon.slash.enabled

    for dragon in (garnet, scarlet):
        game.start_dragon_pit()
        player.position = (dragon.x, dragon.y, dragon.z + 4)
        for _ in range(32):
            game.tick(Controls(), 0.04)
        assert school.threat.dragon is dragon and school.threat.kind == "bite"
        assert game.player.health == 0
        for _ in range(25):
            game.tick(Controls(), 0.04)
        assert player.y > dragon.y + 1.5 and not game.hud.defeat.enabled
        for _ in range(60):
            game.tick(Controls(), 0.04)
        assert abs(player.y - dragon.y - 0.36) < 0.01 and game.hud.defeat.enabled
    game.start_dragon_pit()
    assert player.y == 0 and game.player.health == 100

    dragon = school.player_dragon
    player.position = dragon.position + Vec3(0, 0, 2.5)
    game.input("2")
    game.input("e")
    assert game.ride.active and not game.weapons.bow.enabled
    game.tick(Controls(), 0.04)
    assert all(
        g.dormant for g in game.guards if getattr(g, "faction", None) == "Targaryen"
    )
    start = Vec3(dragon.position)
    for _ in range(16):
        game.tick(Controls(forward=1), 0.04)
    assert dragon.x < start.x - 1 and dragon.y == start.y and dragon.weight > 0
    keeper = school.keepers[0]
    assert not game.ride.can_walk(keeper.x, keeper.z)
    assert not game.ride.can_walk(0, 15)  # Castle wall
    forward_x = dragon.x
    for _ in range(25):
        game.tick(Controls(forward=-1), 0.04)
    assert dragon.x > forward_x and not game.ride.spread
    for _ in range(8):
        game.tick(Controls(right=1), 0.04)
    assert dragon.rotation_y != -90
    dragon.position = start
    game.input("space")
    for _ in range(60):
        game.tick(Controls(), 0.04)
    assert dragon.y >= 12 and game.ride.spread == 1
    game.input("e")
    assert game.ride.active
    game.input("f")
    for _ in range(60):
        game.tick(Controls(), 0.04)
    game.input("e")
    assert dragon.y == 0 and not game.ride.active and game.weapons.bow.enabled
    assert game.level.collisions.walkable(player.x, player.z, player.y)
    game.input("e")
    for _ in range(60):
        game.tick(Controls(ascend=True), 0.04)
    for _ in range(200):
        game.tick(Controls(ascend=True), 0.04)
        if dragon.y == game.ride.ceiling:
            break
    assert dragon.y == game.ride.ceiling >= 34
    for item, bounds in game.level.obstacles:
        if item.name in ("house", "cottage", "roof"):
            dragon.position = (sum(bounds[0]) / 2, 34, sum(bounds[2]) / 2)
            assert game.ride.rooftop() is not None
    dragon.position = (0, 34, 0)
    game.input("f")
    for _ in range(75):
        game.tick(Controls(), 0.04)
    assert game.ride.phase == "perched" and dragon.y > 18 and not game.ride.spread
    assert game.ride.can_walk(1, 0)
    assert not game.ride.can_walk(5, 0)  # Edge of the highest roof tier
    game.input("e")
    assert not game.ride.active and player.y == dragon.y
    game.input("e")
    for _ in range(75):
        game.tick(Controls(ascend=True), 0.04)
    assert game.ride.phase == "air" and dragon.y <= game.ride.ceiling
    dragon.position = (-39, 18, 110)
    game.view.yaw = dragon.rotation_y = -90
    for _ in range(20):
        game.tick(Controls(forward=1), 0.04)
    assert game.level is north and dragon.parent == north.world
    game.view.yaw = dragon.rotation_y = 90
    for _ in range(40):
        game.tick(Controls(forward=1), 0.04)
    assert game.level is game.city and dragon.parent == city
    dragon.position = (18, 32, forest_trail.SOUTH + forest_trail.LENGTH / 2 - 3)
    game.view.yaw = dragon.rotation_y = 0
    for _ in range(20):
        game.tick(Controls(forward=1, running=True), 0.04)
    assert game.level is game.pit and game.ride.energy < 100
    assert dragon.parent == game.pit.world and dragon in game.pit.collisions.moving
    game.input("r")
    assert not game.ride.active and dragon.parent == game.city.world
    assert dragon.position == school.greeting.origin

    game.begin_prologue()
    game.input("x")
    assert not game.weapons.swing
    for i in range(7):
        intro = game.prologue
        assert intro.index == i and not game.minimap.display.enabled
        intro.advance(0.5)
        for start, line in intro.captions:
            intro.advance(start + 0.51 - intro.elapsed)
            assert intro.caption.text == line
            if i == 6:
                assert game.world.enabled == (start >= intro.captions[2][0])
        intro.advance(intro.duration)
    assert game.prologue is None and game.world.enabled and player.enabled
    game.begin_prologue()
    game.input("escape")
    assert game.prologue is None and game.minimap.display.enabled and not game.menu.page

    # Sound cues follow action events and active flames, even across pauses.
    mix = game.audio_mix
    mix.last.clear()
    game.input("z")
    game.combat.damage.hit_hero(player.forward, 10, ranged=True)
    game.input("z up")
    game.input("x")
    for _ in range(15):
        game.tick(Controls(), 0.04)
    game.input("2")
    game.input("x")
    assert {"block", "bow", "swing"} <= mix.last.keys()
    game.start_dragon_pit()
    player.position = (gold.x - 5, 0, gold.z)
    for _ in range(90):
        game.tick(Controls(), 0.04)
        mix.update(game, 0.04)
        if mix.burning:
            break
    assert mix.burning and "roar" in mix.last
    game.input("escape")
    mix.update(game, 0.4)
    assert not mix.burning and mix.volume < 0.1
    game.input("escape")
    check_quests(game)
