"""Aerial formation and the rider's encounter before the royal portraits."""

from math import pi, sin

from ursina import Entity, Vec3, color

from game.entities.character import Character
from game.entities.character.clothing import DRAGON
from game.entities.wyvern import Wyvern, part
from game.entities.wyvern_style import BLACK, GOLD, SCARLET
from game.world import kings_landing


def skyline(b):
    b(0, -0.55, 0, 220, 1, 220, "99866e")
    b(0, -0.02, 0, 10, 0.03, 125, "d3b891")

    def block(x, y, z, w, h, d, tint):
        b(x, y + h / 2, z, w, h, d, tint)

    kings_landing.buildings(block, lambda kind: None)
    for side in (-1, 1):
        b(side * 8, 15, -16.5, 0.15, 10, 0.15, "d79f54")


def standard(parent, x):
    strips = []
    for j in range(len(DRAGON[0])):

        def draw(b, j=j):
            b(0, -1.5, 0, 0.32, 3, 0.08, "251724")
            for i, row in enumerate(DRAGON):
                if row[j] == "r":
                    b(0, -0.36 - i * 0.163, -0.055, 0.32, 0.17, 0.045, "f33736")
            for y in (-0.06, -2.94):
                b(0, y, 0, 0.32, 0.105, 0.1, "da9956")

        strips.append(part(parent, draw, (x + 0.3 * j, 20, -16.5)))
    return strips


class Origins:
    def __init__(self, sky, bond, style, crown, elder):
        part(sky, skyline)
        self.flags = [standard(sky, x) for x in (-8, 8)]
        self.flock = []
        for skin, size in ((BLACK, 0.69), (SCARLET, 0.54), (GOLD, 0.49)):
            d = Wyvern(sky, (0, 0, 0), size, 1, skin)
            d.reset_idle()
            self.flock.append(d)
        self.king = Character(style, parent=sky, scale=1.18)
        part(self.king, crown)
        part(self.king.head, elder)
        self.rider = Character(style, parent=bond, x=-0.71, rotation_y=70)
        self.dragon = Wyvern(bond, (2.45, 0, 0), 0.39, -1, BLACK)
        self.dragon.reset_idle()
        self.sparks = [
            Entity(
                parent=bond,
                model="cube",
                color=color.hex("#ffcb67" if i % 2 else "#ff722f"),
            )
            for i in range(24)
        ]

    def founding(self, t, u, dt):
        for flag in self.flags:
            for i, strip in enumerate(flag):
                strip.z = -16.5 + 0.025 * i * sin(4 * t - 0.59 * i)
                strip.y = 20 + 0.009 * i * sin(4 * t - 0.59 * i + 0.5)
        z = -36 + 52 * u
        for i, d in enumerate(self.flock):
            side = (0, -1, 1)[i]
            phase = 0.68 * t + i * 1.9
            d.position = (
                side * 8 + 2 * sin(u * pi),
                31.5 - i * 0.68 + 0.27 * sin(phase * 7),
                z - (5 if i else 0),
            )
            d.rotation_y = 6 - 12 * u
            d.pose(phase, -1, 0, dt, flight=1)
            d.flying_pose(phase, 1, 0.58, 5 * sin(t + i))
        lead = self.flock[0]
        self.king.position = lead.chest.world_position + Vec3(0, 0.66, 0)
        self.king.rotation = lead.rotation
        self.king.left_arm.rotation_x = self.king.right_arm.rotation_x = -55
        return (20 - 39 * u, 54 - 4 * u, z - 29), (0, 31, z - 1)

    def touch(self, t, u, dt):
        d = self.dragon
        reach = min(1, u * 2.45)
        reach = reach * reach * (3 - 2 * reach)
        self.rider.right_arm.rotation_x = -85 * reach
        self.rider.head.rotation_y = 6 * reach
        d.pose(t, -1, 0, dt)
        d.neck.rotation = (38 * reach, 0, 0)
        d.head.rotation_x = -27 * reach
        d.jaw.rotation_x = 1
        # Match the moving muzzle to the palm as the dragon leans in.
        hand = (
            self.rider.right_arm.world_position
            - self.rider.right_arm.up.normalized() * 0.4
        )
        d.position = (2.72, 0, 0)
        nose = d.head.world_position + d.head.forward.normalized() * 0.78
        d.position += (hand - nose + Vec3(0.05, 0, 0)) * reach
        d.eyes.model.setColorScale(1 + reach, 1 + reach, 1, 1)
        for i, spark in enumerate(self.sparks):
            f = (t * 0.48 + i * 0.618) % 1
            spark.position = hand + Vec3(
                0.34 * sin(31 * i + f * 2), f * 0.96, 0.31 * sin(13 * i + f)
            )
            spark.scale = 0.026 * reach * sin(pi * f)
            spark.rotation_z = i * 13 + t * 70
        return (-0.45 + 0.38 * u, 1.62, 3.6 - 0.53 * u), (0.13, 1.26, 0)
