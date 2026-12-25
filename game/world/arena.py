"""Training castle courtyard and dragon standard."""

from math import hypot

from game.entities.character.clothing import DRAGON
from game.world.layout import ARENA_CENTER


def court(block):
    cx, cz = ARENA_CENTER
    # Decorative tiles share the existing walkable terrace.
    for i in range(-38, 38):
        for j in range(-28, 28):
            dx, dz = (i + 0.5) / 4, (j + 0.5) / 4
            r = hypot(dx, dz) / 1.55
            tint = ("727483", "858594")[(i // 2 + j // 2) % 2]
            if r < 3.85:
                tint = "312738"
            if r < 3.62:
                tint = "e9b464"
            if r < 3.43:
                tint = "9b2837"
            if r < 3.13:
                tint = ("d3a270", "d8aa78", "dfb47e")[(i * 17 + j * j) % 3]
            if 1.3 < r < 1.55 or (2.37 < r < 3.2 and min(abs(dx), abs(dz)) < 0.2):
                tint = "fff1b3"
            if r < 1.3:
                tint = "8b2532" if r > 1.02 else "322939"
            if 6.25 < dx < 8.5 and abs(dz) < 5.25:
                tint = "b68355" if i % 2 else "bd915f"
                if i in (25, 29, 33) or j in (-18, -10, -2):
                    tint = "ffe3a1"
            block(cx + dx, 3.98, cz + dz, 0.25, 0.032, 0.25, tint)


def standard(block, finish):
    # Gold-tipped gate mast and a notched crimson flag.
    block(0, 7, 13, 0.13, 5.65, 0.13, "553740")
    block(0, 12.61, 13, 0.26, 0.29, 0.26, "ffd277")
    for i in range(30):
        inset = max(0, i - 23) * 0.055
        block(
            0.12 + i * 0.11,
            10.1 + inset,
            13,
            0.11,
            2.24 - 2 * inset,
            0.085,
            "ba2036" if i < 23 else "97172d",
        )
    for row, line in enumerate(DRAGON):
        for col, pixel in enumerate(line):
            if pixel == "r":
                block(
                    0.48 + col * 0.127,
                    12.01 - row * 0.13,
                    13,
                    0.127,
                    0.13,
                    0.105,
                    "ffe398",
                )
    finish("flag")

    for side in (-1, 1):
        x = side * 1.6
        block(x, 4.95, 26.91, 1.16, 3.6, 0.1, "97172d")
        block(x, 8.48, 26.86, 1.42, 0.11, 0.14, "ffca6a")
        for i in range(8):
            for sign in (-1, 1):
                block(
                    x + sign * (i - 3.5) * 0.107,
                    6.2 + i * 0.15,
                    26.84,
                    0.126,
                    0.17,
                    0.085,
                    "ffe398",
                )
        finish("banner")
    for z in (16, 19, 22, 25):
        x = -7.5
        block(x, 4, z, 0.85, 0.14, 0.65, "513630")
        block(x, 4.12, z, 0.18, 1.68, 0.18, "80452c")
        block(x, 5.02, z, 0.19, 0.14, 1.5, "995530")
        block(x, 4.62, z, 0.5, 0.72, 0.59, "d59249")
        block(x, 4.92, z, 0.52, 0.14, 0.61, "952639")
        block(x, 5.42, z, 0.43, 0.45, 0.45, "f0b86c")
        block(x, 5.68, z, 0.45, 0.105, 0.47, "932633")
        finish("dummy")
