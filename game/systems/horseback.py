"""Horses follow the hero through transitions and stay where dismounted."""

from math import hypot

from ursina import Vec3

from game.entities.horse import BREEDS, Horse
from game.systems.collision import update_hitbox
from game.world.stables import stalls


def stock(level):
    breed = BREEDS[level.district.NAME]
    for index, (x, z, yaw) in enumerate(stalls(level.district)):
        horse = Horse(level.scenery, breed, index)
        horse.home = (level, x, z, yaw)
        park(horse, level, x, z, yaw)
        yield horse


def park(horse, level, x, z, yaw, floor=0):
    horse.enabled = True
    horse.speed = 0
    horse.parent = level.scenery
    horse.position = (x, floor + horse.breed.saddle, z)
    horse.rotation = (0, yaw, 0)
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
    if (
        horse is None
        or distance(horse) > 2.45
        or abs(horse.y - horse.breed.saddle - body.y) > 0.1
    ):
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
                horse = body.mount
                origin = body.position + Vec3(0, horse.breed.saddle, 0)
                park(horse, game.level, body.x, body.z, body.rotation_y, body.y)
                body.mount = None
                body.position = target
                game.motions[0].change_seat(
                    origin, False, horse.breed.width / 2 - 0.075
                )
                return
        return
    if horse is None or not world.walkable(horse.x, horse.z, body.y, ignore=horse):
        return
    origin = body.position
    world.horses.remove(horse)
    horse.speed = 0
    body.position = (horse.x, horse.y - horse.breed.saddle, horse.z)
    body.rotation_y = horse.rotation_y
    game.view.yaw = horse.rotation_y
    body.mount = horse
    horse.prompt = 3
    horse.parent = body
    horse.position = (0, horse.breed.saddle, 0)
    horse.rotation_y = 0
    game.player.evade_pending = False
    game.motions[0].change_seat(origin, True, horse.breed.width / 2 - 0.075)


class Unseat:
    """Let the horse fall in place while the rider jumps onto clear ground."""

    duration = 0.5

    def __init__(self, rider, player):
        self.rider = rider
        self.horse = horse = rider.mount
        self.world = world = player.collisions
        self.player_body = player.body
        self.hero = rider is player.body
        self.elapsed = 0
        self.origin = Vec3(rider.position)
        self.height = horse.breed.saddle
        self.offset = Vec3(0, 0, 0)
        self.roll = 1
        for side in (1, -1):
            step = rider.right * side
            if all(self.clear(self.origin + step * d) for d in (0.4, 0.8, 1.2, 1.6)):
                self.offset = step * 1.6
                self.roll = side
                break
        horse.parent = world.scenery
        horse.position = self.origin + Vec3(0, self.height, 0)
        horse.rotation_y = rider.rotation_y
        horse.stride(0)
        rider.mount = None
        rider.y += self.height
        if self.hero:
            player.speed_y = 0
            player.evade_pending = False
        else:
            rider.knight = False
            rider.spear.enabled = rider.helm.enabled = False
            rider.sword.enabled = True
            rider.attack_time = 0
            rider.delay = 0.85
            update_hitbox(rider)

    def clear(self, point):
        if not self.hero and (self.player_body.position - point).length() < 1:
            return False
        if not self.world.walkable(point.x, point.z, point.y, ignore=self.rider):
            return False
        floor, ceiling = self.world.clearance(point.x, point.z, point.y)
        return abs(floor - point.y) < 0.05 and ceiling >= point.y + self.height

    def advance(self, dt):
        self.elapsed += dt
        t = min(1, self.elapsed / self.duration)
        point = self.origin + self.offset * t
        _, ceiling = self.world.clearance(point.x, point.z, self.origin.y)
        point.y = min(
            ceiling, self.origin.y + self.height * (1 - t) + 2.5 * t * (1 - t)
        )
        self.rider.position = point
        if not self.hero:
            update_hitbox(self.rider)
        fall = min(1, t * 1.35)
        self.horse.rotation_z = self.roll * 85 * fall
        self.horse.y = (
            self.origin.y
            + self.height * (1 - fall)
            + self.horse.breed.width * 0.48 * fall
        )
        if t >= 1:
            self.horse.enabled = False
            return True
        return False
