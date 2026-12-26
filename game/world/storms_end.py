"""A hollow granite drum on a rain-lashed headland."""

from math import cos, sin, sqrt, tau
from random import Random

from game.world.strongholds import fire

BRIDGE = ("545e6a", "656f7c")
DARK = "343d49"
STONE = "55606a"
GREEN = "166349"


def landscape(b, rng):
    for s in (-1, 1):
        for z in range(-20, 23, 3):
            x = s * (26 if abs(z) < 12 else 20)
            b(x, -10, z, 4, rng.uniform(6, 9.5), 3, "222c39")
            for j in range(4):
                b(
                    x + s * (2 + j),
                    -10,
                    z + 1,
                    1.4,
                    1 + rng.random() * 2,
                    2.2,
                    "dbeaf4" if j < 2 else "7792ad",
                )
        for i in range(12):
            b(s * (12 + i), -10, -21, 1, 8 - i * 0.4, 3, "212936")
            b(s * (12 + i), -10, -23, 1, rng.uniform(1, 3), 1, "e6f5ff")
    for _ in range(32):
        x, z = rng.randint(-58, 58), rng.randint(-44, 56)
        y = rng.randint(37, 47)
        b(x, y, z, 18, 3, 9, "495b70")
        b(x + 4, y - 2, z + 1, 10, 2, 6, "566476")
    for _ in range(72):
        x, z = rng.uniform(-17, 17), rng.uniform(-18, 18)
        if abs(x) > 9 and z < -9:
            b(x, 0, z, 0.14, 0.34, 0.13, "265742")
            b(x + 0.11, 0.34, z, 0.26, 0.15, 0.12, "7ca055")


def build(b, finish):
    # Each course is cut into strips, leaving a courtyard and a south arch.
    for j in range(-14, 14):
        outer = round(sqrt(14**2 - (j + 0.5) ** 2))
        inner = round(sqrt(max(0, 11**2 - (j + 0.5) ** 2)))
        for s in (-1, 1):
            edge = max(inner, 3) if j < -9 else inner
            w = outer - edge
            if w > 0:
                x = s * (edge + w / 2)
                b(x, 0, j + 4.5, w, 15, 1, STONE if j % 3 else "4a545f")
                for y in (0, 5, 11, 14.6):
                    b(x, y, j + 4.5, w + 0.56, 0.55, 1.02, DARK)
                if j % 3 == 0:
                    b(x, 15, j + 4.5, w, 1.44, 1, "273444")
        if j < -9:
            b(0, 5, j + 4.5, 6, 10, 1, DARK)
        finish("wall")
    for i in range(18):
        angle = i * tau / 18
        fire(b, 12.55 * cos(angle), 15.1, 4 + 12.55 * sin(angle))
        finish("brazier")
    for s in (-1, 1):
        for z in (-16, -11, -3, 8):
            fire(b, s * 3.6, 0, z)
            finish("brazier")
        b(s * 4.8, 4, -9.6, 2.1, 7, 0.25, GREEN)
        b(s * 4.8, 6, -9.78, 0.52, 3, 0.15, "f8c44c")
        for i in (-1, 1):
            b(s * 4.8 + i * 0.5, 8, -9.78, 0.49, 1.5, 0.15, "f8c44c")
        finish("banner")
    b(0, 0, 13, 12, 1.1, 2, DARK)
    b(0, 1.1, 13, 5, 3, 0.62, STONE)
    finish("dais")


class Weather:
    def __init__(self, world):
        from ursina import Entity

        from game.entities.character.mesh import voxel_mesh

        rng = Random(401)

        def rain(box):
            for _ in range(460):
                box(
                    rng.uniform(-14, 14),
                    rng.uniform(0, 20),
                    rng.uniform(-14, 14),
                    0.021,
                    0.4,
                    0.021,
                    "a5bed1",
                )

        self.layers = [
            Entity(parent=world, model=voxel_mesh(rain), double_sided=True)
            for _ in range(2)
        ]
        self.elapsed = 0

    def tick(self, body, dt):
        self.elapsed += dt
        for i, layer in enumerate(self.layers):
            t = (self.elapsed * 16 + 10 * i) % 20
            layer.position = (body.x + 0.18 * t, body.y - t, body.z)
