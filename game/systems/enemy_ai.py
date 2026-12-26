"""Castle opponents choose movement and attacks for the active squad."""

from math import atan2, ceil, degrees, hypot

from ursina import Vec3

from game.core import settings as cfg
from game.core.audio import play
from game.entities.character.animations import SWING, archer_pose, sword_pose
from game.systems.collision import update_hitbox
from game.systems.projectiles import launch_arrow
from game.systems.pursuit import Pursuit


class EnemyAI:
    def __init__(self, player, damage, arrows):
        self.player = player
        self.damage = damage
        self.arrows = arrows
        self.paths = Pursuit(player.collisions)

    def clear_line(self, start, end):
        delta = end - start
        steps = max(1, ceil(delta.length() / 0.14))
        return not any(
            self.player.collisions.projectile_blocked(*(start + delta * (i / steps)))
            for i in range(1, steps)
        )

    def tick(self, squad, dt):
        hero = self.player.body
        self.paths.track(hero)
        for npc in squad:
            if not npc.enabled or not npc.hp or not self.player.health:
                continue
            if npc in self.damage.recoil:
                continue
            delta = hero.position - npc.position
            distance = hypot(delta.x, delta.z)
            if not npc.attack_time:
                npc.rotation_y = degrees(atan2(delta.x, delta.z))
            npc.delay = max(0, npc.delay - dt)
            sparring = npc is self.damage.encounter.trainer
            if sparring:
                npc.prepare(dt, distance)
            aim = hero.position + Vec3(0, 1, 0)
            if npc.bow:
                self.archer(npc, hero, aim, distance, dt)
            elif npc.attack_time:
                before = npc.attack_time
                speed = cfg.NPC_SWING_SPEED
                if sparring and before < SWING[2][0]:
                    speed = (
                        0.69
                        if npc.counter
                        else (0.45 if npc.exchange % 2 == 0 else 0.56)
                    )
                    if distance > 1.28 and before >= SWING[1][0]:
                        self.step(npc, hero, npc.forward, dt * 2.5)
                        delta = hero.position - npc.position
                        distance = hypot(delta.x, delta.z)
                npc.attack_time += dt * speed
                if before < SWING[1][0] <= npc.attack_time:
                    play("swing", npc.position, rate=0.92)
                sword_pose(npc, npc.sword, min(npc.attack_time, SWING[-1][0]))
                if (
                    before < SWING[2][0] <= npc.attack_time
                    and distance <= cfg.NPC_REACH
                    and abs(delta.y) < 1.4
                    and delta.dot(npc.forward) > 0.45 * distance
                    and self.clear_line(npc.position + Vec3(0, 1, 0), aim)
                ):
                    self.damage.hit_hero(
                        -delta,
                        cfg.TRAINER_DAMAGE if sparring else cfg.SOLDIER_DAMAGE,
                        sparring=sparring,
                    )
                if npc.attack_time >= SWING[-1][0]:
                    npc.attack_time = 0
                    npc.delay = cfg.NPC_ATTACK_DELAY
                    if sparring:
                        npc.exchange += 1
                        npc.counter = False
                        npc.delay = 0.86 if npc.exposed else 0.64
            elif sparring and npc.delay and distance < 2.3 and abs(delta.y) < 1:
                if not npc.exposed and not npc.counter:
                    side = 1 if npc.exchange % 2 else -1
                    self.step(npc, hero, npc.right * side, dt * 1.55)
            elif (
                distance > (1.78 if sparring else cfg.NPC_APPROACH)
                or abs(delta.y) > 1.1
            ):
                self.paths.advance(npc, hero, dt)
                update_hitbox(npc)
            elif not npc.delay:
                npc.attack_time = 0.001

    def step(self, npc, hero, direction, step):
        point = npc.position + direction * step
        world = self.player.collisions
        if (point - hero.position).length() < 1.12:
            return
        if world.ground(point.x, point.z) == npc.y and world.walkable(
            point.x, point.z, npc.y, ignore=npc
        ):
            npc.position = point
            update_hitbox(npc)

    def archer(self, npc, hero, aim, distance, dt):
        moving = False
        if not npc.delay:
            origin = npc.bow.world_position + Vec3(0, 0.25, 0)
            if distance <= cfg.ARCHER_RANGE and self.clear_line(origin, aim):
                self.arrows.append(launch_arrow(origin, aim))
                npc.delay = cfg.ARCHER_DELAY
                npc.seek_shot = False
            else:
                npc.delay = cfg.ARCHER_RETRY
                npc.seek_shot = True
        # Separate thresholds prevent rapid changes of direction.
        npc.retreating = distance < (
            cfg.ARCHER_RETREAT_STOP if npc.retreating else cfg.ARCHER_RETREAT_START
        )
        if npc.retreating:
            moving = self.paths.retreat(npc, hero, dt)
        elif distance > cfg.ARCHER_APPROACH or (
            npc.seek_shot and distance > cfg.ARCHER_RETREAT_STOP
        ):
            moving = self.paths.advance(npc, hero, dt)
        if moving:
            update_hitbox(npc)
        archer_pose(npc, cfg.ARCHER_DELAY)
