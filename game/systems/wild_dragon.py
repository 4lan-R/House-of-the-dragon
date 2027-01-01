"""Sheepsteeler defends the den and occasionally circles the peaks behind the Eyrie."""

from math import atan2, cos, degrees, hypot, sin, tau
from random import uniform

from ursina import Vec3

from game.core.audio import play
from game.entities.wyvern import Wyvern
from game.entities.wyvern_style import SHEEPSTEELER
from game.systems.dragon_reactions import FIRE_RANGE, Threat, turn, update_bounds
from game.systems.dragon_school import register_dragon
from game.world.dragon_pit import SIZES

ALTITUDE_CAP = 26
FIRE_STANDOFF = 6.5
FIRE_MIN_STANDOFF = 5.5
FIRE_MAX_STANDOFF = 7.5


class DenDragon:
    def __init__(self, world, position, obstacles):
        self.roost = Vec3(*position)
        self.dragon = Wyvern(world, position, SIZES[1][0], -1, SHEEPSTEELER)
        register_dragon(self.dragon, obstacles)
        self.reset()

    def reset(self):
        self.time = 0
        self.threat = None
        d = self.dragon
        self.patrol = None
        self.returning = False
        self.chasing = False
        self.rest = uniform(30, 60)
        d.position = self.roost
        d.hp = d.max_hp
        d.rotation_y = -90
        d.chest.z = 0
        d.reset_idle()
        d.flying_pose(0, 0, 0, 0)
        update_bounds(d)

    def fly_patrol(self, dt):
        d = self.dragon
        self.patrol += dt
        t = self.patrol
        # Walk through the arch with folded wings. Lift off on the open shelf.
        walk = 12 / (4 * d.handling.speed)
        lift = 26 / (9 * d.handling.lift)
        circuit = 270 / (15 * d.handling.speed)
        flight_time = t - walk
        remaining = 2 * lift + circuit - flight_time
        height = min(26, max(0, min(flight_time, remaining)) * 26 / lift)
        spread = min(1, height / 2)
        bank = 0
        old = d.position
        heading = -90
        if flight_time < 0:
            d.x = self.roost.x - 12 * t / walk
        elif remaining <= 0:
            heading = 90
            d.x = self.roost.x - 12 * max(0, 1 + remaining / walk)
            d.y, d.z = self.roost.y, self.roost.z
        else:
            # Figure eight above both flanks. Even the low pass clears the den roof.
            phase = max(0, min(1, (flight_time - lift) / circuit))
            a = phase * tau
            d.position = self.roost + Vec3(
                -12 - 22 * sin(2 * a), height + 3 * sin(a) ** 2, 32 * sin(a)
            )
            if flight_time >= lift and remaining > lift:
                heading = degrees(atan2(-44 * cos(2 * a), 32 * cos(a)))
                bank = 23 * sin(a)
            elif remaining <= lift:
                heading = 90
        turn(d, heading, dt)
        d.pose(self.time, -1, 0, dt, flight=spread)
        d.step((d.position - old).length() if not spread else 0, dt)
        d.flying_pose(self.time, spread, 1 if height < 26 else 0.45, bank)
        if remaining <= -walk:
            d.position = self.roost
            self.patrol = None
            self.rest = uniform(45, 90)
        update_bounds(d)

    def move_to(self, goal, dt, airborne):
        d = self.dragon
        if airborne:
            goal = Vec3(goal.x, min(goal.y, ALTITUDE_CAP), goal.z)
        delta = goal - d.position
        distance = delta.length()
        if distance < 0.001:
            return
        if hypot(delta.x, delta.z) > 0.1:
            turn(d, degrees(atan2(delta.x, delta.z)), dt)
        step = min(distance, dt * d.handling.speed * (15 if airborne else 6))
        d.position += delta.normalized() * step

    def chase(self, body, damage, dt, *, countering=False):
        d = self.dragon
        target = body.position
        old = d.position
        delta = target - old
        distance = delta.length()
        horizontal = hypot(delta.x, delta.z)
        # Leave the low arch via the open shelf before unfolding the wings.
        if (
            d.y == 0
            and d.x > 58
            and target.y < 9
            and (target.x < 52 or abs(target.z) > 5)
        ):
            self.move_to(Vec3(56, 0, 0), dt, False)
        elif d.y > 0 or target.y > 4 or target.x < 52:
            if horizontal > FIRE_MAX_STANDOFF:
                direction = delta.normalized()
                goal = target - direction * FIRE_STANDOFF
            elif horizontal < FIRE_MIN_STANDOFF and horizontal > 0.001:
                direction = delta.normalized()
                goal = d.position - direction * FIRE_STANDOFF
            elif horizontal <= 0.001:
                goal = d.position
            else:
                goal = d.position
            # Match the target altitude while staying below the den ceiling.
            goal.y = min(ALTITUDE_CAP, max(2, target.y))
            # Stay above the roof and the surrounding pinnacles.
            if goal.x > 59 or goal.x < 51 or abs(goal.z) > 14:
                goal.y = max(24, goal.y)
            if goal != d.position:
                self.move_to(goal, dt, True)
        elif distance > 3.4:
            goal = target - delta.normalized() * 3.2
            goal.y = 0
            goal.x = max(54, min(72, goal.x))
            width = 3 if max(goal.x, d.x) > 59 else 9
            goal.z = max(-width, min(width, goal.z))
            self.move_to(goal, dt, False)
        spread = min(1, d.y / 2)
        d.chest.z = 0
        d.pose(self.time, -1, 0, dt, flight=spread)
        d.step(0 if spread else (d.position - old).length(), dt)
        d.flying_pose(self.time, spread, 1, 0)
        if countering or horizontal > FIRE_RANGE:
            self.threat = None
            return
        if not self.threat:
            self.threat = Threat(d)
        if self.threat.tick(body, dt):
            if self.threat.kind == "claw":
                if d.y > 0:
                    damage.hurt_rider(d.stats.claw)
                else:
                    damage.hit_hero(
                        d.position - body.position, d.stats.claw, push_scale=0.22
                    )
            else:
                damage.hurt_rider(self.threat.fire_damage(dt))

    def return_home(self, dt):
        d = self.dragon
        old = d.position
        if d.y > 0:
            goal = Vec3(55, 26, 0) if hypot(d.x - 55, d.z) > 0.1 else Vec3(55, 0, 0)
        elif abs(d.z) > 1 and d.x < 60:
            goal = Vec3(57, 0, 0)
        else:
            goal = self.roost
        self.move_to(goal, dt, d.y > 0)
        spread = min(1, d.y / 2)
        d.pose(self.time, -1, 0, dt, flight=spread)
        d.step(0 if spread else (d.position - old).length(), dt)
        d.flying_pose(self.time, spread, 1, 0)
        if (d.position - self.roost).length() < 0.01:
            self.returning = False
            self.rest = uniform(45, 90)

    def tick(self, dt, player, damage, *, countering=False):
        d = self.dragon
        self.time += dt
        body = player.body if player and player.health else None
        distance = (body.position - d.position).length() if body else float("inf")
        horizontal = hypot(body.x - d.x, body.z - d.z) if body else float("inf")
        # Give chase on sight, then allow the player to outrun the dragon.
        near = horizontal < (38 if self.chasing else 14)
        if body and d.y < 5 and d.x > 60 and not self.chasing:
            near = (
                near
                and (abs(body.z) < 5 or body.x < 60)
                and body.x < 74
                and (body.y < 9 or body.y > 24)
            )
        if not d.hp:
            self.chasing = self.returning = False
            self.patrol = self.threat = None
            d.idle = "sleep"
            d.remaining = 10
            d.pose(self.time, None, 0, dt)
        elif near or countering:
            if not self.chasing and not countering:
                play("roar", d.position, rate=0.97)
            self.patrol = None
            self.chasing = True
            self.returning = False
            self.chase(body, damage, dt, countering=countering)
        elif self.chasing or self.returning:
            self.chasing = False
            self.threat = None
            self.returning = True
            self.return_home(dt)
        elif self.patrol is not None:
            self.fly_patrol(dt)
            return
        else:
            self.rest -= dt
            if self.rest <= 0 and distance > 15:
                self.patrol = 0
            d.chest.z = 0
            d.pose(self.time, None, 0, dt)
            turn(d, -90, dt)
        update_bounds(d)
