"""Offscreen integration checks, invoked by main.py --smoke."""

from ursina import Vec3, camera, held_keys, mouse, time

from game.camera.occlusion import camera_limit
from game.core.game import Game
from game.systems.collision import walkable


def run(app, game: Game) -> None:
    player = game.player.body
    obstacles = game.view.obstacles
    update = game.update
    reset = game.reset
    for _ in range(4):
        app.step()
    app.win.save_screenshot("preview.png")
    for kind in ("rail", "wall", "arch", "tower", "nest", "tree"):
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
        camera_limit(sample, front - direction * 0.3, -direction, 8, 0.3)
        assert item.enabled and item.alpha == 1, kind
    # Facing a wall at contact leaves it solid. Turning around puts it behind us.
    player.position = (3, 4, 12.2)
    assert not walkable(3, 12.3, 4)
    wall = next(o for o, b in obstacles if o.name == "wall" and b[0][0] == 1.5)
    game.view.follow(player.position, 0.3)
    assert wall.enabled and wall.opacity == 1
    game.view.yaw = 180
    game.view.follow(player.position, 0.3)
    assert wall.enabled and 0 < wall.opacity < 1
    game.view.yaw = 0
    game.view.follow(player.position, 0.3)
    assert wall.opacity == 1
    reset()
    time.dt = 0.025
    player.position = (0, 0, 5.4)
    held_keys["w"] = held_keys["shift"] = 1
    for _ in range(10):
        update()
    assert player.z < 5.5 and player.y == 0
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
    assert player.z < 5.5 and player.y == 0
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
        ("w", 30),
        ("s", 10),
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
