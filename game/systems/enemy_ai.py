"""Castle opponents choose movement and attacks for the active squad."""

from math import atan2, ceil, degrees, hypot

from ursina import Vec3

from game.core import settings as cfg
from game.core.audio import play
from game.entities.character.animations import SWING, archer_pose, sword_pose
from game.systems.city_watch import wall_step
from game.systems.collision import update_hitbox
from game.systems.projectiles import launch_arrow
from game.systems.pursuit import Pursuit


class EnemyAI:
    def __init__(self, player, damage, arrows):
        self.player = player
        self.damage = damage
        self.arrows = arrows
        self.paths = None

    def clear_line(self, start, end):
        delta = end - start
        steps = max(1, ceil(delta.length() / 0.14))
        return not any(
            self.player.collisions.projectile_blocked(*(start + delta * (i / steps)))
            for i in range(1, steps)
        )

    def tick(self, squad, dt):
        hero = self.player.body
        if self.paths is None or self.paths.world is not self.player.collisions:
            self.paths = Pursuit(self.player.collisions)
        # Stagger nearby windups so a group leaves room to read each cut.
        winding = any(n.attack_time and n.attack_time < 0.28 for n in squad if n.hp)

        for npc in squad:
            if (
                getattr(npc, "dormant", False)
                or not npc.enabled
                or not npc.hp
                or not self.player.health
            ):
                continue
            if npc in self.damage.recoil or npc in self.damage.jumps:
                continue
            delta = hero.position - npc.position
            distance = hypot(delta.x, delta.z)
            if not npc.attack_time and not npc.blade_guard:
                npc.rotation_y = degrees(atan2(delta.x, delta.z))
            npc.delay = max(0, npc.delay - dt)
            sparring = npc is self.damage.encounter.trainer
            if npc.blade_guard and not npc.delay:
                npc.blade_guard = False
                sword_pose(npc, npc.sword, 0)
            if sparring:
                npc.prepare(dt, distance)
            aim = hero.position + Vec3(0, 1, 0)
            if getattr(npc, "knight", False):
                if (
                    not npc.attack_time
                    and not npc.delay
                    and not winding
                    and distance <= 3.25
                    and abs(delta.y) < 1.2
                ):
                    npc.attack_time = 0.001
                    npc.connected = False
                    winding = True
                self.knight(npc, hero, delta, distance, dt)
            elif npc.bow:
                self.archer(npc, hero, aim, distance, dt)
            elif npc.blade_guard and npc.delay:
                sword_pose(npc, npc.sword, SWING[1][0], 1)
                npc.sword.rotation = (39, -65, -14)
                if distance > 1.45:
                    self.step(npc, hero, npc.forward, dt * 2.1)
            elif npc.attack_time:
                before = npc.attack_time
                speed = 0.5 if before < SWING[1][0] else cfg.NPC_SWING_SPEED
                if sparring and before < SWING[2][0]:
                    speed = (
                        0.69
                        if npc.counter
                        else (0.45 if npc.exchange % 2 == 0 else 0.56)
                    )
                    if distance > 1.28 and before >= SWING[1][0]:
                        self.step(npc, hero, npc.forward, dt * 2.5)
                        delta = hero.position - npc.position
                npc.attack_time += dt * speed
                if before < SWING[1][0] <= npc.attack_time:
                    play("swing", npc.position, rate=0.92)
                contact = False
                if before < 0.255 and npc.attack_time >= 0.135 and not npc.connected:
                    # Sweep the actual blade through the hero's vertical capsule.
                    samples = max(1, ceil((npc.attack_time - before) * 120))
                    for i in range(1, samples + 1):
                        t = before + (npc.attack_time - before) * i / samples
                        if 0.135 <= t <= 0.255:
                            sword_pose(npc, npc.sword, t, npc.cut)
                            if self.touches(npc, hero):
                                contact = True
                                break
                sword_pose(npc, npc.sword, min(npc.attack_time, SWING[-1][0]), npc.cut)
                if contact and self.clear_line(npc.position + Vec3(0, 1, 0), aim):
                    npc.connected = True
                    self.damage.hit_hero(
                        -delta,
                        cfg.TRAINER_DAMAGE if sparring else cfg.SOLDIER_DAMAGE,
                        sparring=sparring,
                        attacker=npc,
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
            elif not npc.delay and not winding:
                npc.attack_time = 0.001
                npc.connected = False
                npc.cut = npc.next_cut
                npc.next_cut = (npc.cut + 1) % 3
                winding = True
            elif not sparring and len(squad) > 1:
                self.step(
                    npc, hero, npc.right * (1 if npc.home.x >= 0 else -1), dt * 1.25
                )

    def knight(self, npc, hero, delta, distance, dt):
        if not npc.attack_time:
            if distance > 3.25 or abs(delta.y) >= 1.2:
                self.paths.advance(npc, hero, dt * 1.55)
                update_hitbox(npc)
            return
        npc.attack_time += dt
        if 0.3 <= npc.attack_time < 0.3 + dt:
            play("swing", npc.position, rate=0.8)
        if 0.4 <= npc.attack_time <= 0.52 and not npc.connected:
            forward = delta.dot(npc.forward)
            lateral = delta.dot(npc.right)
            if (
                0 < forward <= 3.65
                and abs(lateral - 0.17) < 0.78
                and abs(delta.y) < 1.2
                and self.clear_line(
                    npc.position + Vec3(0, 1.7, 0), hero.position + Vec3(0, 1, 0)
                )
            ):
                npc.connected = True
                self.damage.hit_hero(-delta, cfg.MAX_HEALTH // 2, attacker=npc)
        if npc.attack_time >= 0.86:
            npc.attack_time = 0
            npc.delay = 1.05

    @staticmethod
    def touches(npc, hero):
        grip = npc.sword.world_position - hero.position
        blade = npc.sword.up.normalized() * npc.scale_y
        for i in range(1, 15 if getattr(npc, "weapon_kind", None) == "spear" else 13):
            p = grip + blade * (i * 0.1)
            if 0.03 < p.y < 1.78 and p.x * p.x + p.z * p.z <= 0.49**2:
                return True
        return False

    def step(self, npc, hero, direction, step):
        point = npc.position + direction * step * getattr(npc, "agility", 1)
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
        if hasattr(npc, "wall_axis"):
            # Shift along the parapet for a clear shot without chasing into town.
            if npc.retreating or npc.seek_shot or distance > cfg.ARCHER_APPROACH:
                delta = getattr(hero, npc.wall_axis) - getattr(npc, npc.wall_axis)
                direction = 1 if delta > 0 else -1
                if npc.retreating:
                    direction *= -1
                if abs(delta) < 0.2 and npc.seek_shot:
                    direction = npc.patrol_dir
                if abs(delta) > 0.2 or npc.retreating or npc.seek_shot:
                    wall_step(
                        npc, self.player, direction * dt * cfg.ARCHER_RETREAT_SPEED, 8
                    )
        elif npc.retreating:
            moving = self.paths.retreat(npc, hero, dt)
        elif distance > cfg.ARCHER_APPROACH or (
            npc.seek_shot and distance > cfg.ARCHER_RETREAT_STOP
        ):
            moving = self.paths.advance(npc, hero, dt)
        if moving:
            update_hitbox(npc)
        archer_pose(npc, cfg.ARCHER_DELAY)
