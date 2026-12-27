"""Layered precipitation, with deterministic particle placement."""

from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Precipitation:
    seed: int
    count: int
    radius: int
    height: int
    speeds: tuple
    spacing: int
    lift: int
    drift: float
    tint: str
    size: tuple | None = None

    def position(self, elapsed, index):
        fall = (elapsed * self.speeds[index] + index * self.spacing) % self.height
        return fall * self.drift, self.lift - fall


SNOW = Precipitation(52, 165, 16, 14, (1.2, 1.55, 1.9), 4, 3, 0.24, "ffffff")
RAIN = Precipitation(
    401, 460, 14, 20, (16, 16), 10, 0, 0.18, "a5bed1", (0.021, 0.4, 0.021)
)


class Weather:
    def __init__(self, parent, spec, shelter=None):
        from ursina import Entity

        from game.entities.character.mesh import voxel_mesh

        self.spec = spec
        self.shelter = shelter
        rng = Random(spec.seed)

        def particles(box):
            for _ in range(spec.count):
                size = spec.size or (rng.uniform(0.025, 0.075),) * 3
                box(
                    rng.uniform(-spec.radius, spec.radius),
                    rng.uniform(0, spec.height),
                    rng.uniform(-spec.radius, spec.radius),
                    *size,
                    spec.tint,
                )

        self.layers = [
            Entity(parent=parent, model=voxel_mesh(particles), double_sided=True)
            for _ in spec.speeds
        ]
        self.elapsed = 0
        self.intensity = 0.0
        for layer in self.layers:
            layer.enabled = False

    def tick(self, body, dt, *, leaving=False):
        self.elapsed += dt
        self.intensity = max(
            0.0, min(1.0, self.intensity + dt * (-0.65 if leaving else 0.65))
        )
        visible = not (self.shelter and self.shelter(body.x, body.z))
        for i, layer in enumerate(self.layers):
            layer.enabled = visible and self.intensity > 0
            layer.alpha = self.intensity
            dx, dy = self.spec.position(self.elapsed, i)
            layer.position = (body.x + dx, body.y + dy, body.z)
