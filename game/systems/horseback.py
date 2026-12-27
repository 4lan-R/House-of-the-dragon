"""Horses follow the hero through transitions and stay where dismounted."""

from math import hypot

from game.entities.horse import COATS, SADDLE, Horse
from game.world.stables import stalls


def stock(level):
    for coat, (x, z, yaw) in zip(COATS, stalls(level.district), strict=True):
        horse = Horse(level.scenery, coat)
        horse.home = (level, x, z, yaw)
        park(horse, level, x, z, yaw)
        yield horse


def park(horse, level, x, z, yaw, floor=0):
    horse.enabled = True
    horse.parent = level.scenery
    horse.position = (x, floor + SADDLE, z)
    horse.rotation_y = yaw
    horse.stride(0)
    level.collisions.horses.append(horse)


def reset_horses(game):
    game.player.body.mount = None
    for level in game.regions.values():
        level.collisions.horses.clear()
    for level in game.regions.values():
        for horse in level.horses:
            horse.hp = horse.max_hp
            park(horse, *horse.home)


def nearest(game):
    body = game.player.body
    if game.player.speed_y or game.player.evade:
        return None

    def distance(h):
        return hypot(body.x - h.x, body.z - h.z)

    horse = min(game.level.collisions.horses, key=distance, default=None)
    if horse is None or distance(horse) > 2.45 or abs(horse.y - SADDLE - body.y) > 0.1:
        return None
    for i in range(1, 6):
        x = body.x + (horse.x - body.x) * i / 6
        z = body.z + (horse.z - body.z) * i / 6
        if game.level.collisions.projectile_blocked(x, body.y + 0.95, z):
            return None
    return horse


def toggle(game, horse=None):
    body = game.player.body
    world = game.level.collisions
    if body.mount:
        if game.player.speed_y:
            return
        for direction in (body.right, -body.right, -body.forward, body.forward):
            target = body.position + direction * 1.65
            if all(
                world.walkable(
                    body.x + direction.x * d, body.z + direction.z * d, body.y
                )
                for d in (0.45, 0.9, 1.3, 1.65)
            ):
                park(body.mount, game.level, body.x, body.z, body.rotation_y, body.y)
                body.mount = None
                body.position = target
                return
        return
    if horse is None or not world.walkable(horse.x, horse.z, body.y, ignore=horse):
        return
    world.horses.remove(horse)
    body.position = (horse.x, horse.y - SADDLE, horse.z)
    body.rotation_y = horse.rotation_y
    game.view.yaw = horse.rotation_y
    body.mount = horse
    horse.prompt = 3
    horse.parent = body
    horse.position = (0, SADDLE, 0)
    horse.rotation_y = 0
    game.player.evade_pending = False
