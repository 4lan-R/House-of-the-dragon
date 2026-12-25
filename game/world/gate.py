"""Two-sided stone gatehouse with a counterweighted timber portcullis."""

from math import hypot

STONE = "ad8b78"
CAP = "d8bc97"
IRON = "302937"


def gatehouse(b, finish, sign, limit):
    z = sign * (limit - 0.8)
    for s in (-1, 1):
        x = 5 * s
        b(x, 0, z, 3.6, 10, 3.9, STONE)
        for y in (0, 4.8, 9.6):
            b(x, y, z, 3.95, 0.45, 4.25, CAP)
        for i in range(-1, 2):
            b(x + i * 1.35, 10, z - sign * 1.64, 0.85, 1.02, 0.84, STONE)
        for y in (2, 6.5):
            b(x, y, z - sign * 1.96, 0.42, 1.62, 0.13, IRON)
        for i in range(5):
            b(s * (3.15 - i * 0.44), 4.8 + i * 0.44, z, 0.66, 2.9, 2.9, CAP)
        b(s * 3.24, 0, z, 0.42, 5, 3.1, CAP)
        for y in (1.5, 3.7):
            b(s * 3.24, y, z, 0.52, 0.28, 3.24, IRON)
        b(s * 3.75, 2.6, z - sign * 2.1, 0.52, 0.46, 0.64, IRON)
        b(s * 3.75, 3.06, z - sign * 2.1, 0.38, 0.58, 0.42, "ffac3f")
        b(s * 3.75, 3.64, z - sign * 2.1, 0.24, 0.28, 0.26, "ffeb92")
        finish("gate_tower")
    b(0, 6.8, z, 6.6, 2.9, 2.8, STONE)
    b(0, 9.55, z, 6.7, 0.48, 3.24, CAP)
    for i in range(-2, 3):
        b(i * 1.32, 10, z, 0.84, 0.91, 2.8, STONE)
    b(0, 6.72, z, 1.08, 1.25, 3.14, CAP)
    finish("gate_arch")
    for i in range(-5, 6):
        x = i * 0.55
        b(x, 0.36, z, 0.29, 6.55, 0.28, "654030")
        b(x, 0.14, z, 0.3, 0.46, 0.32, IRON)
        b(x, 0, z, 0.15, 0.16, 0.18, IRON)
        for y in (1, 3.1, 5.2):
            b(x, y, z - sign * 0.245, 0.11, 0.11, 0.08, "e2a74e")
    for y in (1, 3.1, 5.2, 6.68):
        b(0, y - 0.08, z, 6.2, 0.28, 0.42, IRON)
    finish("portcullis")


class Gate:
    def __init__(self, item, sign, limit):
        self.item = item
        self.sign = sign
        self.z = sign * (limit - 0.8)
        self.progress = 0
        self.set_height(0)

    def set_height(self, progress):
        self.progress = progress
        y = 4.75 * progress**2 * (3 - 2 * progress)
        self.item.y = y
        self.item.hitbox = ((-3.1, 3.1), (y, y + 6.95), (self.z - 0.25, self.z + 0.25))
        self.item.boxes = [self.item.hitbox]

    def tick(self, hero, dt):
        nearby = hypot(hero.x, hero.z - self.z) < 7
        progress = max(0, min(1, self.progress + dt * (0.85 if nearby else -0.6)))
        if progress != self.progress:
            self.set_height(progress)
