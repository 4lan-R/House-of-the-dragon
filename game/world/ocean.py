"""Shared sea with a moving ripple texture and fixed coastal shallows."""

from math import hypot
from random import Random

from PIL import Image, ImageDraw
from ursina import Entity, Mesh, Texture, time

from game.world import dragonstone

SEA = -8


def ripples():
    rng = Random(413)
    image = Image.new("RGBA", (512, 512), "#b0bacc")
    draw = ImageDraw.Draw(image)
    # Wrap strokes across both seams, from broad swells down to scattered glints.
    for count, length, depth, tones in (
        (680, 64, 13, ("#9ba9bb", "#afbdcc", "#bbc9d9")),
        (1900, 25, 4, ("#96a7b9", "#c6d4df", "#b4c3d2")),
        (720, 14, 2, ("#d1e3eb", "#f4ffff")),
    ):
        for _ in range(count):
            x, z = rng.randrange(512), rng.randrange(512)
            w = rng.randint(4, length)
            tint = rng.choice(tones)
            for a in (x, x - 512) if x + w >= 512 else (x,):
                for b in (z, z - 512) if z + depth >= 512 else (z,):
                    draw.rectangle((a, b, a + w, b + depth - 1), tint)
    return Texture(image, filtering="mipmap")


def surface():
    # Subdivide only near the island. Vertex tint stays anchored as the waves move.
    cx, cz = dragonstone.CENTER
    xs = [-630 - cx, *range(-80, 81, 2), 630 - cx]
    zs = [-630 - cz, *range(-64, 65, 2), 920 - cz]
    rx, rz = dragonstone.RADII
    vertices, triangles, colors, uvs = [], [], [], []
    for j, z in enumerate(zs):
        for i, x in enumerate(xs):
            n = len(vertices)
            vertices.append((cx + x, SEA, cz + z))
            uvs.append((x / 64, z / 48))
            shoal = max(0, min(1, (1.25 - hypot(x / rx, z / rz)) / 0.3))
            colors.append(
                (0.12 + 0.16 * shoal, 0.32 + 0.4 * shoal, 0.46 + 0.26 * shoal, 1)
            )
            if i and j:
                k = n - len(xs)
                triangles.extend(((k - 1, n - 1, n), (k - 1, n, k)))
    return Mesh(vertices=vertices, triangles=triangles, colors=colors, uvs=uvs)


class Ocean(Entity):
    def __init__(self, parent):
        super().__init__(
            parent=parent, model=surface(), texture=ripples(), double_sided=True
        )
        self.phase = 0

    def update(self):
        self.phase = (self.phase + time.dt / 160) % 1
        self.texture_offset = (self.phase, 2 * self.phase)


def coast(block):
    rng = Random(191)
    cx, cz = dragonstone.CENTER
    for i, j in dragonstone.CELLS:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + a, j + b) in dragonstone.CELLS:
                continue
            x, z = cx + i * 3 + a * 1.5, cz + j * 2 + b
            # Wet basalt shelves and a broken surf line along exposed faces.
            reach = rng.uniform(1.3, 2.8)
            for scale, height, tint in ((1, 1.3, "202832"), (0.52, 3.6, "30323a")):
                w = reach * scale
                block(
                    x + a * w / 2,
                    SEA,
                    z + b * w / 2,
                    w if a else 3,
                    height,
                    2 if a else w,
                    tint,
                )
            for offset, tint in ((0.4, "83c5c6"), (0.85, "d3eddf"), (1.8, "80bfc5")):
                r = reach + offset + rng.uniform(-0.25, 0.25)
                length = rng.uniform(0.65, 2 if a else 3)
                block(
                    x + a * r,
                    SEA,
                    z + b * r,
                    0.35 if a else length,
                    rng.uniform(0.08, 0.2),
                    length if a else 0.35,
                    tint,
                )
