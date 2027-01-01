"""A shared, time-based collapse for the humanoid rig."""

from math import cos, pi, radians, sin, sqrt

from ursina import Vec3

from game.core.settings import GRAVITY

IMPACT = 0.62
SETTLED = 0.88


def ease(value):
    t = max(0, min(1, value))
    return t * t * (3 - 2 * t)


class Defeat:
    def __init__(self, body, gear, world):
        self.body = body
        body.clearTransparency()
        self.elapsed = 0
        self.start = Vec3(body.position)
        self.floor = max(-8, world.clearance(body.x, body.z, body.y)[0])
        self.drop = sqrt(2 * max(0, body.y - self.floor) / GRAVITY)
        self.yaw = body.rotation_y
        self.turn = self.clear_side(world)
        self.parts = (*body.fade_parts, *getattr(body, "gear_parts", ()))
        self.poses = []
        # Keep the weapons in the hands as the shoulders drop and open.
        for side, arm, leg in (
            (-1, body.left_arm, body.left_leg),
            (1, body.right_arm, body.right_leg),
        ):
            self.pose(arm, arm.position, (-12, 0, -side * 32))
            self.pose(leg, (leg.x + side * 0.045, 0, side * 0.045), (0, 0, side * 9))
        self.pose(gear.sword, (0.61, 0.66, 0.12), (0, 0, 62))
        self.pose(gear.shield, (-0.66, 0.72, 0.14), (0, -12, 0))
        self.pose(gear.bow, (0.65, 0.66, 0.15), (0, 0, 62))
        for part in self.parts:
            part.alpha = 1

    def clear_side(self, world):
        # Favor falling straight back, turning away from nearby walls and drops.
        for turn in (0, 45, -45, 90, -90, 135, -135, 180):
            angle = radians(self.yaw + turn)
            for step in range(1, 6):
                distance = step * 0.35 * self.body.scale_y
                x = self.start.x - sin(angle) * distance
                z = self.start.z - cos(angle) * distance
                if (
                    world.ground(x, z) is None
                    or world.clearance(x, z, self.floor)[0] != self.floor
                ):
                    break
            else:
                return turn
        return 0

    def pose(self, part, position, rotation):
        if part is not None and part.enabled:
            self.poses.append(
                (
                    part,
                    Vec3(part.position),
                    Vec3(part.rotation),
                    Vec3(*position),
                    Vec3(*rotation),
                )
            )

    def restore(self):
        self.body.rotation = (0, self.yaw, 0)
        self.body.position = self.start
        for part, pos, rot, _, _ in self.poses:
            part.position = pos
            part.rotation = rot
        for part in self.parts:
            part.alpha = 1

    def advance(self, dt):
        self.elapsed += dt
        t = self.elapsed - self.drop
        if t < 0:
            self.body.y = self.start.y - 0.5 * GRAVITY * self.elapsed**2
            return
        # Stagger, accelerate into the ground, then rebound and settle.
        stagger = ease(t / 0.16)
        fall = min(1, max(0, (t - 0.16) / (IMPACT - 0.16))) ** 1.65
        rebound = sin(ease((t - IMPACT) / (SETTLED - IMPACT)) * pi)
        pitch = 10 * stagger - 100 * fall + 5 * rebound
        self.body.rotation = (pitch, self.yaw + self.turn * ease(t / 0.52), 0)
        self.body.y = self.floor + self.body.scale_y * (
            0.36 * abs(sin(radians(pitch))) + 0.035 * rebound
        )
        blend = ease(t / IMPACT)
        for part, pos, rot, end_pos, end_rot in self.poses:
            part.position = pos + (end_pos - pos) * blend
            part.rotation = rot + (end_rot - rot) * blend

    @property
    def settled(self):
        return self.elapsed >= self.drop + SETTLED
