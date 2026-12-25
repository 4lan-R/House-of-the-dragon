"""A lethal bite carries the hero by the torso before the normal grounded fall."""

from math import sin

from ursina import Vec3

from game.entities.character.defeat import Defeat, ease


class DragonDefeat(Defeat):
    RELEASE = 2.2

    def __init__(self, body, gear, world, dragon):
        super().__init__(body, gear, world)
        self.dragon = dragon
        self.clock = 0
        self.neck = Vec3(dragon.neck.rotation)
        self.head = Vec3(dragon.head.rotation)
        self.lunge = dragon.chest.z
        self.side = -1 if dragon.right.z * dragon.z > 0 else 1
        self.facing = dragon.rotation_y + 90 * self.side
        self.sway = (self.facing - self.yaw + 180) % 360 - 180

    def advance(self, dt):
        self.clock += dt
        t = self.clock
        d = self.dragon
        lift = ease((t - 0.12) / 0.82) * (1 - ease((t - 1.28) / 0.8))
        release = ease((t - 1.98) / 0.32)
        recover = ease((t - 2.22) / 0.65)
        d.chest.z = self.lunge * (1 - lift) * (1 - recover)
        d.neck.rotation = (
            self.neck * (1 - lift) * (1 - recover) + Vec3(-15, 4 * sin(t * 5), 0) * lift
        )
        d.head.rotation = (
            self.head * (1 - lift) * (1 - recover) + Vec3(23, 0, 4 * sin(t * 6)) * lift
        )
        d.jaw.rotation_x = (12 + release * 22) * (1 - recover) + recover * 3
        if t >= self.RELEASE:
            super().advance(min(dt, t - self.RELEASE))
            return
        grip = ease(t / 0.18) * (1 - ease((t - 1.84) / 0.36))
        body = self.body
        body.rotation = (
            12 * lift,
            self.yaw + self.sway * grip,
            (-48 + 6 * sin(6 * t)) * lift * self.side,
        )
        mouth = (
            d.head.world_position
            + (d.head.forward.normalized() * 2.04 - d.head.up.normalized() * 1.08)
            * d.scale_x
        )
        carried = mouth - body.up.normalized() * 0.97
        carried.y = max(self.floor, carried.y)
        body.position = self.start + (carried - self.start) * grip
        for sign, arm, leg in (
            (-1, body.left_arm, body.left_leg),
            (1, body.right_arm, body.right_leg),
        ):
            arm.rotation = (-12 * lift, 0, sign * lift * (28 + 9 * sin(7 * t)))
            leg.rotation_x = sign * lift * (14 + 10 * sin(7 * t))
