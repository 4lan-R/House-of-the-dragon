"""Pose only the visible meshes. Gameplay uses the unmodified rig and grips."""

from math import cos, exp, hypot, pi, radians, sin

from ursina import Vec3

from game.core import settings as cfg

from .animations import SWING
from .defeat import ease


class Motion:
    def __init__(self, body, gear):
        self.body = body
        self.gear = gear
        self.nodes = [part.model for part in body.fade_parts]
        self.nodes.extend(
            item.visual
            for item in (gear.sword, gear.shield, gear.bow)
            if item is not None
        )

    def reset(self):
        for node in self.nodes:
            node.clearTransform()
        self.transition = None
        self.previous = self.body.position
        self.phase = self.forward = self.side = self.air = self.land = 0
        self.clock = self.body.x * 0.67
        self.draw = 0
        if self.gear.bow is not None:
            self.bowstring(0)
        self.live = True
        self.needs_pose = True
        self.pose_elapsed = 0.0

    def change_seat(self, origin, mounting, width=0.31, dragon=False):
        body = self.body
        self.previous = body.position
        side = 1 if (origin - body.position).dot(body.right) >= 0 else -1
        if not mounting:
            side = -side
        # Keep the rider alongside a horse that starts moving during the climb.
        start = origin - body.position if mounting else origin
        self.transition = (start, mounting, side, width, dragon)
        self.seat_time = 0

    def seat_pose(self, dt, lift):
        origin, mounting, side, width, dragon = self.transition
        self.seat_time += dt
        t = min(1, self.seat_time / (0.65 if dragon else 0.55))
        if t >= 1:
            self.transition = None
            return
        body = self.body
        progress = t if mounting else 1 - t
        seated = ease(progress)
        arc = sin(pi * progress)
        # Rise on the near foot, cross the saddle, then settle into the seat.
        delta = origin - Vec3(0, lift, 0) if mounting else origin - body.position
        offset = delta * (1 - ease(t))
        offset.y = delta.y * (1 - ease(t * 1.4) if mounting else ease((1 - t) * 1.4))
        offset.y += (0.46 if dragon else 0.32) * arc
        local = body.getRelativeVector(body.parent, offset)
        for part in body.fade_parts:
            part.model.setPos(body, part.model.getPos(body) + local)
        for item in (self.gear.sword, self.gear.shield, self.gear.bow):
            if item is not None and item.enabled:
                item.visual.setPos(body, item.visual.getPos(body) + local)
        self.swing_leg(progress, side, width, seated, arc, mounting)

    def swing_leg(self, progress, side, width, seated, arc, mounting):
        body = self.body
        body.model.setP(body.model.getP() - 22 * arc)
        body.model.setR(body.model.getR() + side * 14 * arc)
        for sign, arm, leg in (
            (-1, body.left_arm, body.left_leg),
            (1, body.right_arm, body.right_leg),
        ):
            swing = sin(pi * ease((progress - 0.22) / 0.7)) if sign != side else 0
            arm.model.setP(arm.model.getP() + 48 * arc)
            leg.model.setX(
                leg.model.getX()
                + sign * width * (seated - int(mounting))
                + side * 0.34 * swing
            )
            leg.model.setY(leg.model.getY() + 0.36 * swing + 0.1 * arc)
            leg.model.setZ(leg.model.getZ() - 0.38 * swing)
            leg.model.setP(28 * seated + 35 * arc - 62 * swing)
            leg.model.setR(leg.model.getR() + sign * 54 * swing)

    def bowstring(self, draw):
        bow = self.gear.bow
        center = Vec3(0, 0, -0.24)
        if draw:
            hand = self.body.left_hand
            pull = bow.visual.getRelativePoint(self.body.left_arm.model, hand.getPos())
            center += (pull - center) * draw
        for side, string in zip((-1, 1), bow.strings):
            tip = Vec3(0, side * 0.60, -0.24)
            string.position = (tip + center) * 0.5
            string.scale_z = (tip - center).length()
            string.lookAt(tip, Vec3(1, 0, 0))

    def update(self, combat, dt):
        body, gear = self.body, self.gear
        mounted = body.mount is not None
        if getattr(body, "dormant", False) and not self.needs_pose:
            self.pose_elapsed = 0.0
            return
        hero = body is combat.player.body
        if body in combat.damage.falls or not (
            combat.player.health if hero else body.hp
        ):
            if getattr(body, "knight", False):
                body.mount.enabled = body.spear.enabled = False
            if self.live:
                self.reset()
                self.live = False
            return
        if not body.enabled or dt <= 0:
            return

        # Accumulate visual time only. Patrol movement and attacks still tick
        # at full rate, and combat immediately restores full pose updates.
        self.pose_elapsed += dt
        if (
            not hero
            and body.waiting
            and not self.needs_pose
            and hasattr(body, "patrol_dir")
        ):
            hero_pos = combat.player.body.position
            if (
                body.position - hero_pos
            ).lengthSquared() > 16**2 and self.pose_elapsed < 1 / 15:
                return
        dt = self.pose_elapsed
        self.pose_elapsed = 0.0
        self.needs_pose = False
        delta = body.position - self.previous
        self.previous = body.position
        self.clock += dt
        distance = hypot(delta.x, delta.z)
        speed = distance / dt
        if speed > (15 if body.mount else 9) or body in combat.damage.recoil:
            speed = 0
        yaw = radians(body.rotation_y)
        blend = 1 - exp(-19 * dt)
        # Slow patrols still take full steps. Let speed control cadence instead
        # of shrinking every limb movement to a fraction of a running stride.
        patrol = not hero and body.waiting and hasattr(body, "patrol_dir")
        stride_speed = 1.1 if patrol else 3.6
        strength = min(1, speed / stride_speed) / max(distance, 0.0001)
        self.forward += (
            (delta.z * cos(yaw) + delta.x * sin(yaw)) * strength - self.forward
        ) * blend
        self.side += (
            (delta.x * cos(yaw) - delta.z * sin(yaw)) * strength - self.side
        ) * blend
        airborne = hero and combat.player.speed_y != 0
        if not airborne and self.air > 0.6:
            self.land = 1
        self.air += (float(airborne) - self.air) * blend
        self.land *= exp(-12 * dt)
        self.phase += min(21, speed * (5.8 if patrol else 4.1)) * dt * (1 - self.air)
        walk = 0 if mounted else hypot(self.forward, self.side) * (1 - self.air)
        step = 0 if mounted else sin(self.phase) * (1 - self.air)
        run = ease((speed - 4) / 3)
        breath = sin(self.clock * 2.6)
        hit = sin(combat.damage.recoil.get(body, (None, 0))[1] * (pi / cfg.RECOIL_TIME))
        attack = (
            SWING[-1][0] - gear.swing
            if hero and gear.swing
            else (0 if hero else body.attack_time)
        )
        wind = ease(attack / 0.105) - ease((attack - 0.105) / 0.085)
        cut = ease((attack - 0.105) / 0.11) - ease((attack - 0.25) / 0.19)
        brace = gear.motion.raise_amount if hero else getattr(body, "guard", 0)
        bow = gear.bow is not None and gear.bow.enabled
        draw = 0
        if bow:
            delay = gear.cooldown if hero else body.delay
            draw = (
                ease(1 - delay / cfg.BOW_DELAY)
                if hero or (combat.encounter.active and not body.waiting)
                else 0
            )

        self.draw += (draw - self.draw) * (
            1 - exp(-dt * (16 if draw > self.draw else 28))
        )
        draw = self.draw if bow else 0
        # Transfer weight from the rear foot into the cut, then recover.
        style = gear.combo if hero else body.cut
        twist = (
            (24 * wind - 29 * cut) * (1, -1, 0.28)[style]
            + 6 * step * self.forward
            - 12 * draw
        )
        evade = sin(pi * combat.player.evade / cfg.QUICKSTEP_DURATION) if hero else 0
        lean = (
            (5 + 4 * run) * self.forward
            + (19 if style == 2 else 9) * cut
            + 17 * evade
            + 6 * brace
            - 14 * hit
            + 9 * self.land
        )
        bob = 0.012 * breath
        if not mounted:
            bob += (0.032 + 0.021 * run) * walk * cos(2 * self.phase)
        bob -= 0.19 * evade + 0.09 * self.land + 0.045 * hit + 0.035 * (brace + wind)
        shift = 0.026 * step * walk + 0.08 * cut * (-1 if style == 1 else 1)
        chest = Vec3(shift, bob, 0.009 * lean)
        body.model.setHpr(-twist, -lean, 3 * step * walk + 7 * hit)
        body.model.setPos(shift, bob, 0.009 * lean - 0.55 * sin(radians(lean)))
        body.head.model.setPos(shift, bob + 0.004 * breath, 0.014 * lean)
        body.head.model.setHpr(-twist * 0.22, 4 * hit, 0)

        for sign, leg in ((1, body.left_leg), (-1, body.right_leg)):
            lift = max(0, sign * cos(self.phase)) * walk
            reach = sign * step * (0.15 + 0.045 * run)
            leg.model.setPos(
                reach * self.side * 0.62,
                (0.105 + 0.045 * run) * lift + self.air * (0.10 + 0.05 * sign),
                reach * self.forward
                + sign * (0.14 * self.air + 0.085 * cut + 0.045 * brace),
            )
            leg.model.setR(0)
            leg.model.setP(-sign * (step * self.forward * 14 + 17 * self.air))

        swing = 21 * step * self.forward
        left = -swing * (1 - brace) - 14 * self.air - 18 * cut
        right = swing - 18 * self.air - 10 * brace
        if mounted:
            left = -24
            right = -24
        if bow:
            right = -15 - 60 * draw - body.right_arm.rotation_x
            left = -75 * draw
            if patrol:
                left -= swing
                right += swing * 0.55
        for arm, hand, item, pitch, sign in (
            (body.left_arm, body.left_hand, gear.shield, left, -1),
            (
                body.right_arm,
                body.right_hand,
                gear.bow if bow else gear.sword,
                right,
                1,
            ),
        ):
            # Keep the live sword exactly on its sampled damage arc.
            if sign == 1 and (attack or (not hero and body.blade_guard)):
                arm.model.clearTransform()
                item.visual.clearTransform()
                continue
            offset = chest + Vec3(0, 0, -sign * 0.29 * sin(radians(twist)))
            arm.model.setPos(body, arm.getPos() + offset)
            arm.model.setHpr((-78 if sign < 0 else 48) * draw, -pitch, 0)
            if item is None or not item.enabled:
                continue
            grip = body.getRelativePoint(arm.model, hand.getPos())
            if item is gear.shield:
                grip += item.getPos() - hand.getPos(body)
            item.visual.setPos(body, grip)
            item.visual.setHpr(
                body,
                -item.rotation_y * (1 - draw),
                -item.rotation_x - pitch * (0 if bow else 0.55),
                item.rotation_z,
            )
        if bow:
            self.bowstring(draw)
        lift = 0
        if body.mount:
            horse = body.mount
            run = ease(
                (speed - cfg.HORSE_WALK_SPEED)
                / (cfg.HORSE_RUN_SPEED - cfg.HORSE_WALK_SPEED)
            )
            rise = horse.stride(speed * dt, run)
            lift = (
                horse.breed.saddle + rise + 0.035 * sin(2 * horse.phase) * min(1, speed)
            )
            body.model.setP(body.model.getP() - 13 * run)
            body.head.model.setZ(body.head.model.getZ() + 0.15 * run)
            if getattr(body, "knight", False):
                body.lance_pose()
            for part in body.fade_parts:
                part.model.setY(body, part.model.getY(body) + lift)
            for item in (gear.sword, gear.shield, gear.bow):
                if item is not None and item.enabled:
                    item.visual.setY(body, item.visual.getY(body) + lift)
            for sign, leg in ((-1, body.left_leg), (1, body.right_leg)):
                leg.model.setPos(
                    sign * (body.mount.breed.width / 2 - 0.075), lift - 0.12, 0.12
                )
                leg.model.setP(28)
        if self.transition:
            self.seat_pose(dt, lift)
