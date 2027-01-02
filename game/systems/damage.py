"""Combat damage, recoil, defeat and impact effects."""

from math import ceil, cos, hypot, sin, tau

from ursina import Entity, Vec3, color, destroy

from game.core import settings as cfg
from game.core.audio import play
from game.entities.character.animations import sword_pose
from game.entities.character.defeat import Defeat
from game.systems.burning import Burning
from game.systems.collision import update_hitbox
from game.systems.horseback import Unseat


class Damage:
    def __init__(self, player, weapons, encounter):
        self.player = player
        self.ride = None
        self.weapons = weapons
        self.encounter = encounter
        self.pixels = []
        self.burning = Burning()
        self.falls = {}
        self.recoil = {}
        self.jumps = {}
        self.grace = 0
        self.hit_stop = 0

    def reset(self):
        for fall in self.falls.values():
            fall.restore()
        self.falls.clear()
        self.clear_pixels()
        self.recoil.clear()
        self.jumps.clear()
        self.grace = 0
        self.hit_stop = 0

    def clear_pixels(self):
        self.burning.clear()
        for bit in self.pixels:
            destroy(bit)
        self.pixels.clear()

    def tick(self, dt):
        self.grace = max(0, self.grace - dt)
        self.move_recoil(dt)
        for rider, jump in list(self.jumps.items()):
            if jump.advance(dt):
                del self.jumps[rider]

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
        self.burning.tick(dt)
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
            self.recoil[body] = (horizontal.normalized() * distance, cfg.RECOIL_TIME)

    def move_recoil(self, dt):
        # Integrate a decelerating shove, sliding along obstructed axes.
        world = self.player.collisions
        hero = self.player.body
        for body, (offset, remaining) in list(self.recoil.items()):
            after = max(0, remaining - dt)
            delta = offset * ((remaining**2 - after**2) / cfg.RECOIL_TIME**2)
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
                update_hitbox(body)
            if after:
                self.recoil[body] = (offset, after)
            else:
                del self.recoil[body]

    def hit_mount(self, rider, amount):
        if rider in self.jumps:
            return True
        horse = getattr(rider, "mount", None)
        if not horse:
            return False
        horse.hp = max(0, horse.hp - amount)
        if not horse.hp:
            self.recoil.pop(rider, None)
            self.jumps[rider] = Unseat(rider, self.player)
        return True

    def hurt_rider(self, amount):
        if self.ride and self.ride.active:
            dragon = self.ride.dragon
            absorbed = min(dragon.hp, amount)
            dragon.hp -= absorbed
            amount -= absorbed
        elif self.hit_mount(self.player.body, amount):
            return
        if amount:
            self.player.health = max(0, self.player.health - amount)

    def damage_enemy(self, npc, amount, melee=False, *, fire=False):
        if not self.encounter.engage(npc):
            return False
        sparring = npc is self.encounter.trainer
        if sparring and npc.defend(self.player.body.position):
            play("block", npc.position, rate=0.9)
            self.splash(npc.shield.world_position, blocked=True)
            return False
        if melee and not sparring and npc.blade_guard and npc not in self.recoil:
            incoming = (self.player.body.position - npc.position).normalized()
            if incoming.dot(npc.forward) >= cfg.GUARD_DOT:
                npc.blade_guard = False
                npc.delay = 0
                self.weapons.deflected()
                self.hit_stop = 0.055
                self.splash(npc.sword.world_position, blocked=True)
                play("block", npc.position, rate=1.08)
                sword_pose(npc, npc.sword, 0)
                return False
        if melee:
            self.hit_stop = 0.045
        if fire:
            self.burning.ignite(npc.position, npc)
        if self.hit_mount(npc, amount):
            if not fire:
                self.splash(npc.position + Vec3(0, 0.55, 0))
            if not npc.mount:
                sword_pose(npc, npc.sword, 0)
            return True
        npc.hp = max(1 if sparring else 0, npc.hp - amount)
        if not fire:
            self.splash(npc.position + Vec3(0, 1.1, 0), blocked=sparring)
        if sparring:
            if melee and not npc.attack_time:
                self.push(npc, npc.position - self.player.body.position, 0.27)
                npc.exposed = 0
                npc.delay = 0.48
            self.encounter.tags += 1
            if self.encounter.tags >= cfg.SPARRING_HITS:
                self.encounter.finish_lesson("four_hits")
            return True
        if not npc.hp:
            self.falls[npc] = Defeat(npc, npc, self.player.collisions)
            self.recoil.pop(npc, None)
            return True
        if fire:
            return True
        self.push(
            npc,
            npc.position - self.player.body.position,
            cfg.MELEE_PUSH if melee else cfg.RANGED_PUSH,
        )
        npc.attack_time = 0
        # A swordsman recovers into a short guard after a close hit.
        # A well-timed player parry still earns a full opening.
        npc.blade_guard = bool(
            melee and npc.sword and not getattr(npc, "knight", False)
        )
        npc.delay = (
            cfg.STAGGER_TIME if npc.blade_guard else max(npc.delay, cfg.STAGGER_TIME)
        )
        if npc.sword:
            sword_pose(npc, npc.sword, 0)
        return True

    def hit_hero(
        self,
        source,
        damage,
        *,
        sparring=False,
        ranged=False,
        push_scale=1,
        attacker=None,
    ):
        if attacker is not None and self.player.evade > 0.055:
            return
        hero = self.player.body
        incoming = Vec3(source.x, 0, source.z).normalized()
        blocked = self.weapons.try_block(incoming)
        if blocked:
            parry = attacker is not None and self.weapons.parry_time > 0
            if parry:
                self.weapons.parry_time = 0
                self.weapons.emit("parry")
                self.hit_stop = 0.075
                attacker.attack_time = 0
                attacker.delay = 1.05
                sword_pose(attacker, attacker.sword, 0)
                self.push(attacker, incoming, 0.46)
                if sparring:
                    attacker.counter = False
                    attacker.exposed = 1.36
                self.splash(attacker.sword.world_position, blocked=True)
            elif sparring:
                trainer = self.encounter.trainer
                trainer.exposed = 1.12
                self.push(trainer, incoming, 0.22)
            play(
                "block",
                rate=1.38 if parry else 1.18 if ranged else 1,
                gain=1.4 if parry else 1,
            )
        else:
            if self.grace > 0:
                return
            play("impact", rate=1.1 if ranged else 0.8)
            if self.ride and self.ride.active:
                self.hurt_rider(damage)
                self.grace = cfg.HIT_GRACE
                return
            if sparring and damage >= self.player.health:
                self.encounter.finish_lesson("pulled_blow")
            else:
                if sparring:
                    self.player.health -= damage
                else:
                    self.hurt_rider(damage)
                self.grace = cfg.HIT_GRACE
                if hero in self.jumps:
                    return
                if sparring:
                    self.push(hero, -incoming, 0.34)
                else:
                    self.push(
                        hero,
                        -incoming,
                        (cfg.HERO_ARROW_PUSH if ranged else cfg.HERO_MELEE_PUSH)
                        * push_scale,
                    )
        self.splash(
            hero.position + Vec3(0, 1, 0) + incoming * 0.44, blocked or sparring
        )
