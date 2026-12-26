"""Shared arrow travel and hostile projectile collisions."""

from math import hypot

from ursina import Entity, destroy

from game.core import settings as cfg
from game.core.audio import play
from game.entities.character.equipment import block


def launch_arrow(origin, aim):
    play("bow", origin)
    arrow = Entity(position=origin)
    block(arrow, (0, 0, -0.26), (0.038, 0.038, 0.52), "#8d502b")
    block(arrow, (0, 0, 0), (0.085, 0.085, 0.15), "#e8faff")
    block(arrow, (0, 0, -0.47), (0.05, 0.16, 0.14), "#eb3944")
    arrow.look_at(aim)
    arrow.direction = (aim - origin).normalized()
    arrow.remaining = cfg.ARROW_RANGE
    return arrow


def samples(arrow, travel, max_step):
    while travel > 0:
        step = min(max_step, travel)
        travel -= step
        arrow.position += arrow.direction * step
        arrow.remaining -= step
        yield arrow.position


def clear_arrows(arrows):
    for arrow in arrows:
        destroy(arrow)
    arrows.clear()


def advance_hostile(arrows, player, damage, dt):
    for arrow in arrows.copy():
        for point in samples(arrow, dt * cfg.ENEMY_ARROW_SPEED, 0.09):
            if arrow.remaining <= 0:
                break
            if player.collisions.projectile_blocked(*point):
                play("impact", point)
                break
            delta = point - player.body.position
            if 0 <= delta.y <= 1.78 and hypot(delta.x, delta.z) <= 0.46:
                damage.hit_hero(-arrow.direction, cfg.ARROW_DAMAGE, ranged=True)
                break
        else:
            continue
        arrows.remove(arrow)
        destroy(arrow)


def advance_friendly(arrows, world, target_at, strike, dt):
    for arrow in arrows.copy():
        for point in samples(arrow, dt * cfg.HERO_ARROW_SPEED, 0.08):
            target = target_at(point)
            if target:
                strike(target)
                break
            if arrow.remaining <= 0:
                break
            if world.projectile_blocked(*point):
                play("impact", point)
                break
        else:
            continue
        arrows.remove(arrow)
        destroy(arrow)
