"""A startled wyvern vents skyward, then its keepers try to regain control."""

from math import atan2, cos, degrees, hypot, radians, sin

from ursina import Vec3

from game.entities.character.defeat import Defeat, ease
from game.systems.collision import update_hitbox
from game.systems.dragon_reactions import FIRE_RANGE, Threat, turn


class Rampage:
    def __init__(self, dragon, keeper, reserves, *, escaped):
        self.dragon = dragon
        self.keeper = keeper
        self.reserves = reserves
        self.escaped = escaped
        self.time = 0
        self.falls = {}
        self.jet = Threat(dragon)
        self.base = Vec3(keeper.position)
        self.home_yaw = keeper.facing
        self.label = "ENRAGED"
        self.heading = degrees(atan2(keeper.x - dragon.x, keeper.z - dragon.z))
        # Fan out towards the open center of each terrace.
        self.inward = -1 if dragon.z > 0 else 1

    def point(self, yaw, r):
        a = radians(yaw)
        return self.dragon.position + Vec3(sin(a) * r, 0, cos(a) * r)

    def run(self, k, goal, dt, player):
        delta = goal - k.position
        delta.y = 0
        moving = delta.length() > 0.12
        if moving:
            direction = delta.normalized()
            # Route around the planted wings when crossing back to a post.
            radial = k.position - self.dragon.position
            radial.y = 0
            if radial.length() < 4.7 and radial.dot(direction) < -0.25:
                tangent = Vec3(radial.z, 0, -radial.x).normalized()
                direction = tangent if tangent.dot(direction) > 0 else -tangent
            step = direction * min(4.6 * dt, delta.length())
            offset = k.position - player.body.position
            offset.y = 0
            if offset.length() < 1.22 and offset.dot(step) < 0:
                step = Vec3(-direction.z, 0, direction.x) * step.length()
            k.position += step
            turn(k, degrees(atan2(direction.x, direction.z)), dt)
        else:
            turn(k, degrees(atan2(self.dragon.x - k.x, self.dragon.z - k.z)), dt)
        k.y = self.dragon.y
        k.left_leg.rotation_x = 32 * sin(self.time * 16 + k.x * 0.2) if moving else 0
        k.right_leg.rotation_x = -k.left_leg.rotation_x
        k.signal(0.12 if moving else 0.65 + 0.32 * sin(self.time * 6))
        update_hitbox(k)

    def down(self, k, player, damage):
        if k in self.falls:
            return
        damage.splash(k.position + Vec3(0, 1, 0))
        self.falls[k] = Defeat(k, k, player.collisions)
        k.boxes = []

    def restore(self):
        for fall in self.falls.values():
            fall.restore()
        for k in [self.keeper, *self.reserves]:
            k.enabled = k is self.keeper
            k.signal(0)
            k.left_leg.rotation_x = k.right_leg.rotation_x = 0
            k.position = self.base
            k.rotation_y = k.facing = self.home_yaw
            update_hitbox(k)

    def blast(self, goal, phase, player, dt, damage, victim=None):
        d = self.dragon
        delta = goal - d.position
        turn(d, degrees(atan2(delta.x, delta.z)), dt)
        amount = ease(phase / 0.42) * (1 - ease((phase - 1.33) / 0.32))
        d.neck.rotation_x += 12 * amount
        d.jaw.rotation_x = 5 + 32 * amount
        aim = goal - d.head.world_position
        pitch = degrees(atan2(-aim.y, max(0.5, hypot(aim.x, aim.z))))
        d.head.rotation_x = (pitch - d.neck.rotation_x) * amount
        if 0.42 <= phase < 1.59:
            progress = ease((phase - 0.42) / 0.28) * (1 - ease((phase - 1.32) / 0.27))
            mouth, line = self.jet.flame(goal, progress, extend=False)
            if progress >= 0.97:
                if victim and self.jet.touches(victim, mouth, line):
                    self.down(victim, player, damage)
                if self.jet.touches(player.body, mouth, line):
                    player.health = max(0, player.health - self.jet.fire_damage(dt))

    def tick(self, dt, player, damage):
        d = self.dragon
        self.time += dt
        self.jet.elapsed = self.time
        t = self.time
        if not d.hp:
            return "stop"
        for k, fall in self.falls.items():
            fall.advance(dt)
            if fall.elapsed > 2.5:
                k.enabled = False
        if t < 2.2:
            lift = ease(t / 0.55) * (1 - ease((t - 1.64) / 0.56))
            d.neck.rotation_x -= 39 * lift
            d.head.rotation_x -= 24 * lift
            d.jaw.rotation_x += 34 * lift
            d.chest.y += 0.42 * lift
            for wing in d.wings:
                wing.pose(0.53 * lift)
            if t > 0.48:
                tip = d.head.world_position + d.head.forward.normalized() * (
                    4 + 6 * d.scale_x
                )
                self.jet.flame(tip, lift, extend=False)
            return
        if not self.escaped:
            if (player.body.position - d.position).length() < FIRE_RANGE:
                return "pursue"
            self.escaped = True
        t -= 2.2
        self.label = "KEEPERS RESPONDING"
        # Two keepers try to hold the line. The remaining three close in together.
        first = self.reserves[0]
        flank = 110 if d.facing < 0 else -110
        if self.keeper not in self.falls:
            self.run(self.keeper, self.point(self.heading, 6.9), dt, player)
        for i, k in enumerate(self.reserves):
            if k in self.falls or t < 0.65 + i * 0.42:
                continue
            if not k.enabled:
                k.position = d.position + Vec3(
                    (i - 1.5) * 2.4, 0, self.inward * (12 if d.z else 14)
                )
                if i == 0:
                    k.position = d.position + Vec3(-d.facing * 11, 0, self.inward * 7)
                k.enabled = True
            heading = flank if not i else (i - 2) * 48 + (180 if d.z > 0 else 0)
            goal = self.point(heading, 6.9 if not i else 8.8 - 2.2 * ease((t - 7) / 2))
            if t > 10.8:
                goal = (
                    self.base
                    if i == 1
                    else d.position + Vec3((i - 1.5) * 2.4, 0, self.inward * 14)
                )
            self.run(k, goal, dt, player)
        if t < 1:
            turn(d, self.heading, dt)
        elif t < 2.65:
            self.blast(
                self.point(self.heading, 6.9) + Vec3(0, 1, 0),
                t - 1,
                player,
                dt,
                damage,
                self.keeper,
            )
        elif t < 4:
            turn(d, flank, dt)
        elif t < 5.65:
            self.blast(
                self.point(flank, 6.9) + Vec3(0, 1, 0), t - 4, player, dt, damage, first
            )
        elif t < 7.7:
            yaw = flank + 135 * ease((t - 5.65) / 2)
            self.blast(
                self.point(yaw, 7.8) + Vec3(0, 1.4, 0), t - 5.9, player, dt, damage
            )
        else:
            self.label = "CALMING DOWN"
            turn(d, d.facing * 90, dt)
            d.neck.rotation_x += (
                30 * ease((t - 7.7) / 1.6) * (1 - ease((t - 10.6) / 1.3))
            )
            if t > 14.9:
                return "calm"
