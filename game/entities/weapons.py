"""Handheld voxel weapons and reusable training targets."""

from math import ceil, cos, radians, sin

from ursina import Entity, Vec3, camera, color

from game.core import settings as cfg
from game.core.audio import play
from game.core.settings import BLOCK_COST, BOW_COST, MAX_ARROWS, SWORD_COST
from game.entities.character.animations import SWING
from game.entities.character.equipment import block, make_bow, make_shield, make_sword
from game.entities.character.weapon_motion import WeaponMotion
from game.entities.player import Player
from game.systems.projectiles import advance_friendly, clear_arrows, launch_arrow


class Arsenal:
    def __init__(self, player: Player, dummies):
        self.player = player
        self.dummies = dummies
        self.sword = make_sword(player.body)
        self.shield = make_shield(player.body)
        self.bolt = Entity(
            model="cube",
            scale=(0.14, 0.14, 0.38),
            color=color.hex("#ff6929"),
            enabled=False,
        )
        self.bow = make_bow(player.body)
        self.motion = WeaponMotion(player.body, self.sword, self.shield, self.bow)
        self.targets = []
        for x, z in [(-3, -10), (3, -10), (4, -5), (6.6, 25.6), (8.25, 25.6)]:
            target = Entity(position=(x, 5.25 if z > 13 else 1.25, z), rotation_z=45)
            for size, depth, tint in [
                (1, 0.13, "#603441"),
                (0.87, 0.15, "#f8c66a"),
                (0.68, 0.17, "#bb2634"),
                (0.46, 0.19, "#fff0cc"),
                (0.25, 0.21, "#e53638"),
            ]:
                block(target, (0, 0, 0), (size, size, depth), tint)
            self.targets.append(target)
        self.arrows = []
        self.cut_targets = set()
        self.reset()

    def refill(self):
        self.ammo = MAX_ARROWS

    def reset(self):
        clear_arrows(self.arrows)
        self.hits = 0
        self.bolt.enabled = False
        self.ammo = MAX_ARROWS
        self.cooldown = 0
        self.swing = 0
        for dummy in self.dummies:
            dummy.flash = 0
            dummy.color = color.white
        for target in self.targets:
            target.enabled = True
            target.respawn = 0
        self.equip("1")

    def equip(self, key: str):
        self.sword.enabled = key == "1"
        self.bow.enabled = key == "2"
        self.shield.enabled = self.sword.enabled
        self.guard_held = False
        self.swing = 0
        self.motion.reset()

    @property
    def guarding(self):
        return (
            self.guard_held
            and self.shield.enabled
            and not self.swing
            and self.player.stamina >= BLOCK_COST
        )

    def try_block(self, incoming):
        if not self.guarding or incoming.dot(self.player.body.forward) < cfg.GUARD_DOT:
            return False
        return self.player.spend_stamina(BLOCK_COST)

    def practice(self, yaw: float):
        if self.bolt.enabled:
            return
        self.bolt.enabled = True
        self.bolt.rotation_y = yaw
        self.source = Vec3(sin(radians(yaw)), 0, cos(radians(yaw)))
        self.bolt.position = self.player.body.position + Vec3(0, 1, 0) + self.source * 6
        play("bow", self.bolt.position)
        self.travel = 8

    def advance_bolt(self, dt):
        step = dt * 6
        self.travel -= step
        self.bolt.position -= self.source * step
        if self.travel <= 0 or self.player.collisions.projectile_blocked(
            *self.bolt.position
        ):
            self.bolt.enabled = False
            return
        delta = self.bolt.position - self.player.body.position
        if 0 <= delta.y <= 1.78 and delta.x**2 + delta.z**2 <= 0.55**2:
            self.damage.hit_hero(self.source, cfg.DRILL_DAMAGE)
            self.bolt.enabled = False

    def strike(self, target, *, melee=False):
        school = self.player.collisions.school
        if melee:
            if target in self.cut_targets:
                return
            self.cut_targets.add(target)
        if school and target in school.dragons:
            if not school.strike(target, cfg.HERO_DAMAGE):
                return
        elif target in self.player.collisions.actors:
            if not self.damage.damage_enemy(target, cfg.HERO_DAMAGE, melee):
                return
        elif target.name == "dummy":
            target.flash = 0.32
            target.color = color.hex("#ff5f50")
            target.alpha = target.opacity
        else:
            target.enabled = False
            target.respawn = 2
        play("impact", target.position, rate=0.83 if melee else 1)
        self.hits += 1

    def attack(self, yaw: float, target=None):
        if self.guarding or self.cooldown > 0 or (self.bow.enabled and self.ammo == 0):
            return
        cost = SWORD_COST if self.sword.enabled else BOW_COST
        if not self.player.spend_stamina(cost):
            return
        self.player.body.rotation_y = yaw
        self.cooldown = SWING[-1][0] if self.sword.enabled else cfg.BOW_DELAY
        if self.sword.enabled:
            self.cut_targets.clear()
            self.swing = self.cooldown
            self.swing_yaw = yaw
            return
        # Converge the hand-launched arrow on the point under the reticle.
        origin = self.bow.world_position
        if target is not None:
            aim = target.position + Vec3(0, target.scale_y, 0)
        else:
            aim = camera.position + camera.forward * 48
            for i in range(1, 481):
                point = camera.position + camera.forward * (i * 0.1)
                if self.player.collisions.projectile_blocked(*point) or self.target_at(
                    point
                ):
                    aim = point
                    break
        arrow = launch_arrow(origin, aim)
        self.arrows.append(arrow)
        self.ammo -= 1

    def target_at(self, point):
        world = self.player.collisions
        if world.school and point.x > 110:
            for dragon in world.school.dragons:
                if world.contains(dragon, point):
                    return dragon
        for npc in self.player.collisions.actors:
            if (
                npc.enabled
                and npc.hp
                and all(lo <= v <= hi for v, (lo, hi) in zip(point, npc.hitbox))
            ):
                return npc
        for dummy in self.dummies:
            if dummy.flash <= 0 and any(
                all(
                    lo - 0.04 <= coord <= hi + 0.04
                    for coord, (lo, hi) in zip(point, box)
                )
                for box in dummy.boxes
            ):
                return dummy
        for target in self.targets:
            if target.enabled:
                d = point - target.position
                if abs(d.z) <= 0.11 and abs(d.x) + abs(d.y) <= 0.71:
                    return target
        return None

    def slash(self, dt: float):
        self.player.body.rotation_y = self.swing_yaw
        start = SWING[-1][0] - self.swing
        duration = min(dt, self.swing)
        self.swing -= duration
        if start < SWING[1][0] <= start + duration:
            play("swing")
        # Sample the blade between frames to catch thin targets during fast cuts.
        steps = max(1, ceil(duration * 120))
        for i in range(1, steps + 1):
            t = start + duration * i / steps
            grip, axis = self.motion.blade(t)
            if SWING[1][0] <= t <= SWING[3][0]:
                for j in range(3, 21):
                    point = grip + axis * (j * 0.06)
                    target = self.target_at(point)
                    if target:
                        self.strike(target, melee=True)
                        break
                    if self.player.collisions.projectile_blocked(*point):
                        break
                self.motion.trace(grip, axis)

    def tick(self, dt: float, yaw: float):
        for dummy in self.dummies:
            if dummy.flash > 0:
                dummy.flash -= dt
                if dummy.flash <= 0:
                    dummy.color = color.white
                    dummy.alpha = dummy.opacity
        self.cooldown = max(0, self.cooldown - dt)
        self.motion.tick(self.guarding, self.cooldown, dt)
        if self.bow.enabled or self.guarding:
            self.player.body.rotation_y = yaw
        if self.bolt.enabled:
            self.advance_bolt(dt)
        if self.swing > 0:
            self.slash(dt)
        for target in self.targets:
            if not target.enabled:
                target.respawn -= dt
                if target.respawn <= 0:
                    target.enabled = True
        advance_friendly(
            self.arrows, self.player.collisions, self.target_at, self.strike, dt
        )
