from math import hypot

from ursina import Entity, Vec3, color

from game.core.settings import PICKUP_RADIUS
from game.world.layout import EMBERS
from game.world.terrain import ground


class Embers:
    def __init__(self):
        self.items = [
            Entity(
                model="cube",
                position=(x, ground(x, z) + 1.2, z),
                scale=0.45,
                rotation_z=45,
                color=color.hex("#ff7624"),
            )
            for x, z in EMBERS
        ]
        for gem in self.items:
            Entity(
                parent=gem,
                model="cube",
                scale=(0.6, 0.6, 1.04),
                color=color.hex("#ffea70"),
            )

        self.count = 0

    def reset(self) -> None:
        for gem in self.items:
            gem.enabled = True
        self.count = 0

    def tick(self, position: Vec3, dt: float) -> bool:
        previous = self.count
        for gem in self.items:
            if gem.enabled:
                gem.rotation_y += 90 * dt
                if hypot(gem.x - position.x, gem.z - position.z) < PICKUP_RADIUS:
                    gem.enabled = False
                    self.count += 1
        return self.count != previous
