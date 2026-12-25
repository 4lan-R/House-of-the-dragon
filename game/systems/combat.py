"""Castle encounter, hostile projectiles and pixel hit effects."""

from math import atan2, ceil, cos, degrees, hypot, sin, tau

from ursina import Entity, Vec3, color, destroy

from game.core.settings import ARCHER_RETREAT_START, ARCHER_RETREAT_STOP
from game.entities.character.animations import SWING, stride, sword_pose
from game.entities.character.defeat import Defeat
from game.entities.weapons import launch_arrow
from game.systems.pursuit import Pursuit


class Combat:
    def __init__(self, player, weapons, actors):
        self.player = player
        self.weapons = weapons
        self.actors = actors
        swords = [n for n in actors if n.sword and not n.shield]
        bows = [n for n in actors if n.bow]
        self.waves = [
            swords[:1],
            swords[1:2] + bows[:1],
            swords[2:3] + bows[1:3],
            swords[3:] + bows[3:],
            [n for n in actors if n.shield],
        ]
        self.paths = Pursuit(player.collisions)
        self.arrows = []
        self.pixels = []
        self.falls = {}
        for npc in actors:
            npc.home = Vec3(npc.position)
        self.reset()

    def reset(self):
        for fall in self.falls.values():
            fall.restore()
        self.falls.clear()
        for item in self.arrows + self.pixels:
            destroy(item)
        self.arrows.clear()
        self.pixels.clear()
        self.active = False
        self.wave = 0
        self.break_time = 0
        self.clock = 0
        self.recoil = {}
        self.grace = 0
        for i, npc in enumerate(self.actors):
            npc.waiting = npc not in self.waves[0]
            npc.enabled = True
            npc.opacity = 1
            for part in (*npc.fade_parts, *npc.gear_parts):
                part.alpha = 1
            npc.position = npc.home
            npc.rotation_y = 180
            npc.max_hp = 100 if npc.shield else 50
            npc.hp = npc.max_hp
            npc.delay = 0.5 + i * 0.23 if npc.bow else 0
            npc.attack_time = 0
            npc.seek_shot = False
            npc.retreating = False
            stride(npc, False, 0)
            if npc.sword:
                sword_pose(npc, npc.sword, 0)
                npc.sword.rotation_z = 12
            else:
                npc.bow.rotation_x = 0
            self.bounds(npc)

    @property
    def wave_label(self):
        if self.wave == len(self.waves):
            return "TRAINING COMPLETE"
        if self.break_time:
            return f"NEXT WAVE IN {ceil(self.break_time)}"
        squad = self.waves[self.wave]
        status = (
            "MAIN TRAINER"
            if self.wave == len(self.waves) - 1
            else f"{sum(n.hp > 0 for n in squad)} LEFT"
        )
        return (
            f"WAVE {self.wave + 1}/{len(self.waves)}    {status}" if self.active else ""
        )

    def advance_wave(self, dt):
        if self.wave == len(self.waves):
            return False
        if any(n.hp for n in self.waves[self.wave]):
            return True
        if not self.break_time:
            for arrow in self.arrows:
                destroy(arrow)
            self.arrows.clear()
            if self.wave == len(self.waves) - 1:
                self.wave += 1
                return False
            self.break_time = 2
        self.break_time = max(0, self.break_time - dt)
        if self.break_time:
            return False
        self.wave += 1
        for npc in self.waves[self.wave]:
            npc.waiting = False
        return True

    def bounds(self, npc):
        x, y, z = npc.position
        r = 0.59 if npc.shield else 0.5
        npc.hitbox = (
            (x - r, x + r),
            (y, y + (2.15 if npc.shield else 1.89)),
            (z - r, z + r),
        )
        npc.boxes = [npc.hitbox]

    def splash(self, point, blocked=False):
        for i in range(10):
            angle = i * tau / 10
            tint = "#ffda6e" if blocked else ("#b41131", "#ff3040", "#810d25")[i % 3]
            bit = Entity(
                model="cube", position=point, color=color.hex(tint), scale=0.095
            )
            bit.velocity = Vec3(cos(angle) * 2.6, 1.6 + i % 4, sin(angle) * 2.6)
            bit.life = 0.34 + i % 3 * 0.055
            self.pixels.append(bit)

    def effects(self, dt):
        for body, fall in list(self.falls.items()):
            fall.advance(dt)
            if body is self.player.body:
                continue
            if fall.elapsed > 1.65:
                alpha = max(0, 1 - (fall.elapsed - 1.65) / 0.45)
                for part in fall.parts:
                    part.alpha = alpha
                if not alpha:
                    body.enabled = False
                    fall.restore()
                    del self.falls[body]
        for bit in self.pixels.copy():
            bit.life -= dt
            if bit.life <= 0:
                self.pixels.remove(bit)
                destroy(bit)
                continue
            bit.velocity.y -= 19 * dt
            bit.position += bit.velocity * dt
            bit.scale = min(0.095, bit.life * 0.45)

    def push(self, body, direction, distance):
        horizontal = Vec3(direction.x, 0, direction.z)
        if horizontal.length() > 0:
            self.recoil[body] = (horizontal.normalized() * distance, 0.2)

    def move_recoil(self, dt):
        # Integrate a decelerating shove, sliding along obstructed axes.
        world = self.player.collisions
        hero = self.player.body
        for body, (offset, remaining) in list(self.recoil.items()):
            after = max(0, remaining - dt)
            delta = offset * ((remaining**2 - after**2) / 0.04)
            steps = max(1, ceil(delta.length() / 0.08))
            for _ in range(steps):
                for axis in ("x", "z"):
                    point = Vec3(body.position)
                    setattr(
                        point, axis, getattr(point, axis) + getattr(delta, axis) / steps
                    )
                    if not world.walkable(point.x, point.z, point.y, ignore=body):
                        continue
                    if body is not hero:
                        if hypot(point.x - hero.x, point.z - hero.z) < 0.98:
                            continue
                        floor, _ = world.clearance(point.x, point.z, point.y)
                        if body.y - floor > 1:
                            continue
                        point.y = floor
                    body.position = point
            if body is not hero:
                self.bounds(body)
            if after:
                self.recoil[body] = (offset, after)
            else:
                del self.recoil[body]

    def damage_enemy(self, npc, amount, melee=False):
        self.active = True
        if npc.waiting or not npc.hp:
            return
        npc.hp = max(0, npc.hp - amount)
        self.splash(npc.position + Vec3(0, 1.1, 0))
        if not npc.hp:
            self.falls[npc] = Defeat(npc, npc, self.player.collisions)
            self.recoil.pop(npc, None)
            return
        self.push(
            npc, npc.position - self.player.body.position, 0.78 if melee else 0.44
        )
        npc.attack_time = 0
        npc.delay = max(npc.delay, 0.36)
        stride(npc, False, 0)
        if npc.sword:
            sword_pose(npc, npc.sword, 0)

    def hit_hero(self, source, damage):
        hero = self.player.body
        incoming = Vec3(source.x, 0, source.z).normalized()
        blocked = self.weapons.guarding and incoming.dot(hero.forward) >= 0.5
        if not blocked:
            if self.grace > 0:
                return
            self.player.health = max(0, self.player.health - damage)
            self.grace = 0.23
            self.push(hero, -incoming, 0.42 if damage == 8 else 0.72)
        self.splash(hero.position + Vec3(0, 1, 0) + incoming * 0.44, blocked)

    def clear_line(self, start, end):
        delta = end - start
        steps = max(1, ceil(delta.length() / 0.14))
        return not any(
            self.player.collisions.projectile_blocked(*(start + delta * (i / steps)))
            for i in range(1, steps)
        )

    def projectiles(self, dt):
        for arrow in self.arrows.copy():
            travel = dt * 12
            while travel > 0:
                step = min(0.09, travel)
                travel -= step
                arrow.position += arrow.direction * step
                arrow.remaining -= step
                if arrow.remaining <= 0 or self.player.collisions.projectile_blocked(
                    *arrow.position
                ):
                    break
                delta = arrow.position - self.player.body.position
                if 0 <= delta.y <= 1.78 and hypot(delta.x, delta.z) <= 0.46:
                    self.hit_hero(-arrow.direction, 8)
                    break
            else:
                continue
            self.arrows.remove(arrow)
            destroy(arrow)

    def tick(self, dt):
        hero = self.player.body
        self.grace = max(0, self.grace - dt)
        self.move_recoil(dt)
        self.active = self.active or hero.z >= -2.5
        if not self.active or not self.advance_wave(dt):
            return
        self.clock += dt
        self.paths.track(hero)
        for npc in self.waves[self.wave]:
            if not npc.enabled or not npc.hp or not self.player.health:
                continue
            if npc in self.recoil:
                continue
            delta = hero.position - npc.position
            distance = hypot(delta.x, delta.z)
            if not npc.attack_time:
                npc.rotation_y = degrees(atan2(delta.x, delta.z))
            npc.delay = max(0, npc.delay - dt)
            aim = hero.position + Vec3(0, 1, 0)
            moving = False
            if npc.bow:
                if not npc.delay:
                    origin = npc.bow.world_position + Vec3(0, 0.25, 0)
                    if distance <= 36 and self.clear_line(origin, aim):
                        self.arrows.append(launch_arrow(origin, aim))
                        npc.delay = 3.4
                        npc.seek_shot = False
                    else:
                        npc.delay = 0.25
                        npc.seek_shot = True
                # Separate thresholds prevent rapid changes of direction.
                npc.retreating = distance < (
                    ARCHER_RETREAT_STOP if npc.retreating else ARCHER_RETREAT_START
                )
                if npc.retreating:
                    moving = self.paths.retreat(npc, hero, dt)
                elif distance > 10 or (
                    npc.seek_shot and distance > ARCHER_RETREAT_STOP
                ):
                    moving = self.paths.advance(npc, hero, dt)
                if moving:
                    self.bounds(npc)
                npc.bow.rotation_x = max(0, npc.delay - 3.1) * 65
            elif npc.attack_time:
                before = npc.attack_time
                npc.attack_time += dt * 0.78
                sword_pose(npc, npc.sword, min(npc.attack_time, SWING[-1][0]))
                if (
                    before < 0.19 <= npc.attack_time
                    and distance <= 1.88
                    and abs(delta.y) < 1.4
                    and delta.dot(npc.forward) > 0.45 * distance
                    and self.clear_line(npc.position + Vec3(0, 1, 0), aim)
                ):
                    self.hit_hero(-delta, 15 if npc.shield else 10)
                if npc.attack_time >= SWING[-1][0]:
                    npc.attack_time = 0
                    npc.delay = 1.25
            elif distance > 1.52 or abs(delta.y) > 1.1:
                moving = self.paths.advance(npc, hero, dt)
                self.bounds(npc)
            elif not npc.delay:
                npc.attack_time = 0.001
            stride(npc, moving, -self.clock * 0.55 if npc.retreating else self.clock)
        self.projectiles(dt)
