"""Northern stronghold with an ice moat and a walkable great hall."""

from random import Random

from game.world import north_road

NAME = "Winterfell"
UNIFORM = "northern_guard"
LIMIT = 60
SPAWN = (0, 0, -44)
ATLAS = (416, 215)
CAPTION = (202, 215)
SKY = "d8e8f4"
FOG = (20, 68)
GUARD_POSTS = [
    (s * x, z) for s in (-1, 1) for x, z in ((3.8, -17), (8, -7), (4, 4), (14, 14))
]
SNOW = "edf7ff"
SLATE = "35455b"
STONE = "777f8d"
DARK = "495568"
FIRE = "ff992d"


def ground(x, z):
    return (
        0 if max(abs(x), abs(z)) <= LIMIT or north_road.contains(x, z, True) else None
    )


def paving(b):
    rng = Random(835)
    for x in range(-61, 62, 2):
        for z in range(-61, 62, 2):
            r = max(abs(x), abs(z))
            if 26 < r < 34:
                tint = rng.choice(("91c3dc", "a3d4e6", "99cce4"))
            elif r < 22:
                tint = rng.choice(("aab5c3", "b7c2cf", "c7d0da"))
            else:
                tint = rng.choice((SNOW, "e4effb", "dceaf6", "e6f2ff"))
            b(x, -0.35, z, 2, 0.35, 2, tint)
            if 26 < r < 34 and rng.random() < 0.28:
                b(x, 0, z, 1.3, 0.012, 0.075, SNOW)
                b(x + 0.52, 0, z + 0.25, 0.08, 0.012, 0.5, SNOW)
    for z in range(-60, 21):
        bridge = -34 <= z < -26
        for x in range(-2, 3):
            b(
                x,
                0,
                z,
                0.99,
                0.025,
                0.96,
                rng.choice(("765347", "936c53"))
                if bridge
                else rng.choice(("8894a1", "929eae", "a5afba")),
            )
    for s in (-1, 1):
        for i in range(15):
            h = rng.randrange(6, 22)
            for j in range(6):
                b(
                    s * (68 + j),
                    j * h / 6,
                    i * 10 - 70,
                    14 - 2 * j,
                    h / 6,
                    14 - 2 * j,
                    SNOW if j > 3 else "8c9db4",
                )


def torch(b, finish, x, z):
    b(x, 0, z, 0.45, 1.6, 0.45, DARK)
    b(x, 1.55, z, 0.73, 0.23, 0.73, "382c32")
    b(x, 1.78, z, 0.56, 0.4, 0.56, FIRE)
    b(x, 2.18, z, 0.32, 0.39, 0.32, "ffe08a")
    b(x - 0.09, 2.57, z, 0.15, 0.21, 0.15, FIRE)
    finish("brazier")


def tower(b, finish, x, z, h):
    for y, w, height, tint in (
        (0, 5.7, 1, DARK),
        (1, 5, h - 1, STONE),
        (h - 1, 5.45, 0.36, DARK),
        (h, 5.65, 0.38, SLATE),
    ):
        b(x, y, z, w, height, w, tint)
    for s in (-1, 1):
        for y in (3, h - 2.8):
            for offset in (-0.95, 0.95):
                tint = FIRE if y == 3 else "ffc568"
                b(x + offset, y, z + s * 2.51, 0.35, 1.22, 0.08, tint)
                b(x + s * 2.51, y, z + offset, 0.08, 1.22, 0.35, tint)
    for i in range(8):
        w = 6 - i * 0.73
        b(x, h + 0.38 + 0.57 * i, z, w, 0.57, w, SLATE if i % 2 else "405674")
        b(x, h + 0.84 + 0.57 * i, z, w + 0.04, 0.12, w + 0.04, SNOW)
    b(x, h + 4.95, z, 0.16, 2.3, 0.16, DARK)
    b(x + 1, h + 6, z, 2, 1, 0.13, "284978")
    b(x + 1, h + 6.8, z, 2, 0.22, 0.15, SNOW)
    finish("tower")


def banner(b, x, z, y):
    b(x, y, z, 2.2, 3.6, 0.13, "254671")
    b(x, y + 3.6, z, 2.6, 0.15, 0.19, "c7d2dd")
    for j, row in enumerate(
        ("#.....#", "##...##", "#######", "#.###.#", ".#####.", "..###..", "...#...")
    ):
        for i, c in enumerate(row):
            if c == "#":
                b(
                    x + (i - 3) * 0.26,
                    y + 2.6 - j * 0.28,
                    z - 0.1,
                    0.26,
                    0.28,
                    0.08,
                    SNOW,
                )


def longhouse(b, finish, x, z, w, d, h):
    for side in (-1, 1):
        b(x + side * (w / 2 - 0.3), 0, z, 0.6, h, d, STONE)
        b(x + side * (w / 4 + 1), 0, z - d / 2, w / 2 - 2, h, 0.65, STONE)
        banner(b, x + side * (w / 4 + 1), z - d / 2 - 0.37, h - 4)
        for offset in range(-3, 4, 3):
            b(x + side * (w / 2 + 0.02), 2, z + offset, 0.1, 1.6, 0.75, FIRE)
    b(x, 0, z + d / 2, w, h, 0.6, DARK)
    b(x, 4, z - d / 2, 4, h - 4, 0.65, DARK)
    for i in range(8):
        width = (w + 1) * (1 - i / 8)
        b(x, h + i * 0.49, z, width, 0.49, d + 1, SLATE)
        b(x, h + 0.37 + i * 0.49, z, width + 0.02, 0.13, d + 1.04, SNOW)
    b(x + w * 0.3, h, z + 2, 1, 4, 1, DARK)
    b(x + w * 0.3, h + 4, z + 2, 1.3, 0.2, 1.3, SNOW)
    finish("northern_hall")
    for s in (-1, 1):
        b(x + s * w * 0.28, 0, z, 0.76, 0.54, d * 0.55, "664435")
        finish("bench")


def buildings(b, finish):
    for s in (-1, 1):
        for z in (-22, 22):
            tower(b, finish, 22 * s, z, 10)
        tower(b, finish, 6 * s, -22, 12)
        tower(b, finish, 9 * s, 16, 15)
        b(22 * s, 0, 0, 2, 6, 44, STONE)
        b(22 * s, 6, 0, 2.08, 0.18, 44, SNOW)
        for z in range(-18, 19, 3):
            b(22 * s, 6, z, 2, 0.95, 1.6, DARK)
            b(22 * s, 6.95, z, 2, 0.18, 1.6, SNOW)
        finish("wall")
        for z in (-22, 22):
            b(12.5 * s, 0, z, 19, 6, 2, STONE)
            b(12.5 * s, 6, z, 19, 0.18, 2.08, SNOW)
            for x in range(10, 20, 3):
                b(x * s, 6, z, 1.6, 0.94, 2, DARK)
                b(x * s, 6.94, z, 1.6, 0.19, 2, SNOW)
            finish("wall")
        for z in (-34, -26, -18, -4, 7, 17):
            torch(b, finish, s * 2.94, z)
        b(s * 2.94, 0, -30, 0.32, 0.67, 7.8, "624438")
        b(s * 2.94, 0.67, -30, 0.36, 0.12, 7.8, SNOW)
        finish("fence")
        longhouse(b, finish, 15 * s, -7, 9, 12, 5)
    for z in (-22, 22):
        b(0, 4.7, z, 6, 3, 2, DARK)
        b(0, 7.7, z, 6.3, 0.24, 2.23, SNOW)
        for side in (-1, 1):
            b(side * 2.64, 4, z, 0.72, 0.7, 2, DARK)
        banner(b, 0, z - 1.08, 5)
        finish("arch")
    longhouse(b, finish, 0, 14, 14, 12, 9)
    # Slate hearth, stacked logs and a pair of woven standards.
    b(0, 0, 19, 5, 0.27, 1.4, STONE)
    b(0, 0.27, 19.47, 4, 2.2, 0.25, "201f2b")
    for side in (-1, 1):
        b(side * 2, 0.27, 19, 0.6, 2.28, 1.18, STONE)
        banner(b, side * 4, 19.55, 2.1)
        for z in (10, 15, 19):
            b(side * 5.9, 0, z, 0.5, 9, 0.5, "583f37")
    b(0, 2.38, 19, 5, 0.38, 1.55, "815036")
    b(0, 2.76, 19.2, 3.3, 6.24, 0.87, STONE)
    banner(b, 0, 18.61, 3.35)
    for i, h in enumerate((0.55, 0.9, 0.67, 1.36, 1.12, 0.75, 1.44, 0.85, 0.56)):
        x = (i - 4) * 0.355
        b(x, 0.28, 19, 0.36, h, 0.4, "ef6028")
        b(x, 0.28, 18.78, 0.26, h * 0.67, 0.12, "ffcb53")
    b(0, 0.28, 18.57, 3, 0.21, 0.25, "59372b")
    finish("hearth")
    rng = Random(228)
    for x in range(-56, 57, 5):
        for z in range(-56, 57, 5):
            if max(abs(x), abs(z)) < 37 or abs(x) < 6 or rng.random() < 0.46:
                continue
            px, pz = x + rng.uniform(-1, 1), z + rng.uniform(-1, 1)
            size = rng.uniform(0.72, 1.42)
            b(px, 0, pz, 0.54, 3 * size, 0.54, "513f3c")
            for i in range(5):
                w = (4.3 - 0.77 * i) * size
                y = (1.6 + i * 1.04) * size
                b(px, y, pz, w, 0.83 * size, w, "153d42" if i % 2 else "214c50")
                b(px, y + 0.83 * size, pz, w * 0.91, 0.25 * size, w * 0.91, SNOW)
            finish("tree")


def chart(square, rect):
    square(LIMIT, "#e4effb")
    square(34, "#91c3dc")
    square(26, "#e4effb")
    square(22, "#aab5c3")
    rect(-2.5, -60, 2.5, 21, "#8894a1")
    rect(-2.5, -34, 2.5, -26, "#765347")


class Weather:
    """Loop small batches at different speeds, leaving covered interiors clear."""

    def __init__(self, parent):
        from ursina import Entity

        from game.entities.character.mesh import voxel_mesh

        rng = Random(52)
        self.layers = []

        def flakes(box):
            for _ in range(165):
                size = rng.uniform(0.025, 0.075)
                box(
                    rng.uniform(-16, 16),
                    rng.uniform(0, 14),
                    rng.uniform(-16, 16),
                    size,
                    size,
                    size,
                    "ffffff",
                )

        for i in range(3):
            mesh = voxel_mesh(flakes)
            self.layers.append(Entity(parent=parent, model=mesh, double_sided=True))
        self.elapsed = 0

    def tick(self, body, dt):
        self.elapsed += dt
        indoors = (abs(body.x) < 7 and 8 < body.z < 20) or (
            abs(abs(body.x) - 15) < 4.5 and -13 < body.z < -1
        )
        for i, layer in enumerate(self.layers):
            layer.enabled = not indoors
            t = (self.elapsed * (1.2 + i * 0.35) + i * 4) % 14
            layer.position = (body.x + t * 0.24, body.y + 3 - t, body.z)
