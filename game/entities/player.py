from math import atan2, cos, degrees, hypot, radians, sin

from ursina import Entity, color

from game.core.input import Controls
from game.core.settings import GRAVITY, JUMP_SPEED, RUN_SPEED, WALK_SPEED
from game.systems.collision import walkable
from game.world.layout import SPAWN
from game.world.terrain import ground


def create_knight(player: Entity) -> list[Entity]:
    def part(position, scale, tint):
        return Entity(
            parent=player,
            model="cube",
            position=position,
            scale=scale,
            color=color.hex(tint),
        )

    feet = [part((x, 0.2, 0), (0.23, 0.4, 0.33), "#30283a") for x in (-0.15, 0.15)]
    part((0, 0.68, 0), (0.62, 0.62, 0.43), "#385374")
    part((0, 0.64, -0.27), (0.66, 0.76, 0.13), "#b33732")
    part((0, 0.98, 0), (0.72, 0.16, 0.57), "#ed5632")
    part((0, 1.32, 0), (0.7, 0.59, 0.64), "#e6d6af")
    part((0, 1.34, 0.32), (0.59, 0.22, 0.04), "#262839")
    part((0, 1.7, 0), (0.14, 0.24, 0.56), "#dc4534")
    for side in (-1, 1):
        part((side * 0.4, 0.77, 0), (0.19, 0.4, 0.41), "#cfaa65")
        part((side * 0.15, 1.35, 0.35), (0.07, 0.09, 0.04), "#ffcc52")

    return feet


class Player:
    def __init__(self):
        self.body = Entity()
        self.feet = create_knight(self.body)
        self.reset()

    def reset(self) -> None:
        self.body.position = SPAWN
        self.body.rotation_y = 0
        self.speed_y = 0
        self.elapsed = 0
        for foot in self.feet:
            foot.z = 0

    def jump(self) -> None:
        floor = ground(self.body.x, self.body.z)
        if floor is not None and self.body.y <= floor + 0.01:
            self.speed_y = JUMP_SPEED

    def move(self, controls: Controls, yaw: float, dt: float) -> None:
        self.elapsed += dt
        player = self.body
        a, b = controls.right, controls.forward
        s, c = sin(radians(yaw)), cos(radians(yaw))
        dx, dz = a * c + b * s, b * c - a * s
        stride = 0
        if a or b:
            step = dt * (RUN_SPEED if controls.running else WALK_SPEED) / hypot(dx, dz)
            start_x, start_z = player.x, player.z
            heading = degrees(atan2(dx, dz))
            player.rotation_y = heading
            if walkable(player.x + dx * step, player.z, player.y):
                player.x += dx * step
            if walkable(player.x, player.z + dz * step, player.y):
                player.z += dz * step
            if (player.x, player.z) != (start_x, start_z):
                stride = 0.16 * sin(self.elapsed * 15)
        self.feet[0].z, self.feet[1].z = stride, -stride
        self.speed_y -= GRAVITY * dt
        player.y += self.speed_y * dt
        floor = ground(player.x, player.z)
        if floor is not None and player.y <= floor:
            player.y, self.speed_y = floor, 0
