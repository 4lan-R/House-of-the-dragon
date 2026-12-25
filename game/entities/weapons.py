"""Handheld voxel weapons and reusable training targets."""

from math import ceil, cos, radians, sin

from ursina import Entity, Vec3, camera, color, destroy

from game.core.settings import MAX_ARROWS
from game.entities.character.animations import SWING, shield_pose, sword_pose
from game.entities.character.equipment import block, make_bow, make_shield, make_sword
from game.entities.player import Player


def launch_arrow(origin, aim):
    arrow = Entity(position=origin)
    block(arrow, (0, 0, -0.26), (0.038, 0.038, 0.52), "#8d502b")
    block(arrow, (0, 0, 0), (0.085, 0.085, 0.15), "#e8faff")
    block(arrow, (0, 0, -0.47), (0.05, 0.16, 0.14), "#eb3944")
    arrow.look_at(aim)
    arrow.direction = (aim - origin).normalized()
    arrow.remaining = 42
    return arrow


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
        self.trail = [
            Entity(
                model="cube",
                scale=(0.052, 0.65, 0.035),
                color=color.hex("#9eeaff"),
                enabled=False,
            )
            for _ in range(9)
        ]
        self.bow = make_bow(player.body)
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
        for arrow in self.arrows:
            destroy(arrow)
        self.arrows.clear()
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
        self.raise_amount = 0
        shield_pose(self.player.body, self.shield, self.raise_amount)
        self.swing = 0
        sword_pose(self.player.body, self.sword, 0)
        for echo in self.trail:
            echo.enabled = False
        self.bow.rotation = (0, 25, 18)

    @property
    def guarding(self):
        return self.guard_held and self.shield.enabled and not self.swing

    def practice(self, yaw: float):
        if self.bolt.enabled:
            return
        self.bolt.enabled = True
        self.bolt.rotation_y = yaw
        self.source = Vec3(sin(radians(yaw)), 0, cos(radians(yaw)))
        self.bolt.position = self.player.body.position + Vec3(0, 1, 0) + self.source * 6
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
            self.combat.hit_hero(self.source, 10)
            self.bolt.enabled = False

    def strike(self, target, *, melee=False):
        if target in self.player.collisions.actors:
            if target.waiting:
                self.combat.active = True
                return
            if melee and target in self.cut_targets:
                return
            if melee:
                self.cut_targets.add(target)
            self.combat.damage_enemy(target, 25, melee)
        elif target.name == "dummy":
            target.flash = 0.32
            target.color = color.hex("#ff5f50")
            target.alpha = target.opacity
        else:
            target.enabled = False
            target.respawn = 2
        self.hits += 1

    def attack(self, yaw: float, target=None):
        if self.guarding or self.cooldown > 0 or (self.bow.enabled and self.ammo == 0):
            return
        self.player.body.rotation_y = yaw
        self.cooldown = SWING[-1][0] if self.sword.enabled else 0.65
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
        # Sample the blade between frames to catch thin targets during fast cuts.
        steps = max(1, ceil(duration * 120))
        for i in range(1, steps + 1):
            t = start + duration * i / steps
            sword_pose(self.player.body, self.sword, t)
            if 0.105 <= t <= 0.285:
                grip = self.sword.world_position
                axis = self.sword.up
                for j in range(3, 21):
                    point = grip + axis * (j * 0.06)
                    target = self.target_at(point)
                    if target:
                        self.strike(target, melee=True)
                        break
                    if self.player.collisions.projectile_blocked(*point):
                        break
                echo = self.trail.pop(0)
                self.trail.append(echo)
                echo.position = grip + axis * 0.86
                echo.rotation = self.sword.world_rotation
                echo.enabled = True
                echo.alpha = 0.38

    def tick(self, dt: float, yaw: float):
        for dummy in self.dummies:
            if dummy.flash > 0:
                dummy.flash -= dt
                if dummy.flash <= 0:
                    dummy.color = color.white
                    dummy.alpha = dummy.opacity
        self.cooldown = max(0, self.cooldown - dt)
        self.raise_amount = max(
            0, min(1, self.raise_amount + (1 if self.guarding else -1) * dt * 8)
        )
        shield_pose(self.player.body, self.shield, self.raise_amount)
        if self.bow.enabled or self.guarding:
            self.player.body.rotation_y = yaw
        if self.bolt.enabled:
            self.advance_bolt(dt)
        for echo in self.trail:
            if echo.enabled:
                echo.alpha = max(0, echo.alpha - dt * 5)
                echo.enabled = echo.alpha > 0.01
        if self.swing > 0:
            self.slash(dt)
        self.bow.rotation_x = 18 * max(0, self.cooldown - 0.4) / 0.25
        for target in self.targets:
            if not target.enabled:
                target.respawn -= dt
                if target.respawn <= 0:
                    target.enabled = True
        for arrow in self.arrows.copy():
            travel = dt * 26
            while travel > 0:
                step = min(0.08, travel)
                arrow.position += arrow.direction * step
                arrow.remaining -= step
                travel -= step
                target = self.target_at(arrow.position)
                if (
                    target
                    or arrow.remaining <= 0
                    or self.player.collisions.projectile_blocked(*arrow.position)
                ):
                    if target:
                        self.strike(target)
                    self.arrows.remove(arrow)
                    destroy(arrow)
                    break
