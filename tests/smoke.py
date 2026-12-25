"""Offscreen integration checks, invoked by main.py --smoke."""

from ursina import Vec3, camera, held_keys, mouse, time

from game.camera.occlusion import camera_limit
from game.core.game import Game
from game.core.input import Controls
from game.entities.character import Character
from tests.combat import encounter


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
    held_keys["d"] = 1
    for _ in range(48):
        update()
    held_keys["d"] = 0
    assert game.view.yaw == 0 and abs(camera.x - player.x) < 0.001 and player.x > 4
    mouse.velocity = Vec3(0.1, -0.05, 0)
    update()
    mouse.velocity = Vec3(0, 0, 0)
    assert abs(camera.rotation_x - 17) < 0.001 and abs(game.view.yaw - 14) < 0.001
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
