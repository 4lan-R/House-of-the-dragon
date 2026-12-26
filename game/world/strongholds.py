"""Voxel masonry, harbor and mountain shapes in local road coordinates."""

from math import sqrt


def horizon(b, rng, depth):
    for _ in range(330):
        u, v = rng.randint(-70, 70), rng.randint(-76, 70)
        b(
            u,
            -depth,
            v,
            rng.randint(1, 6),
            rng.uniform(0.05, 0.23),
            rng.choice((0.25, 0.5, 1)),
            "e3f3ff" if depth > 20 else "9dcbd7",
        )


def disk(b, x, y, z, r, h, c):
    # Horizontal strips keep round towers faceted at the same voxel scale.
    for j in range(-r, r):
        half = max(1, round(sqrt(r * r - (j + 0.5) ** 2)))
        b(x, y, z + j + 0.5, half * 2, h, 1, c)


def tower(b, finish, x, z, r, h, wall, trim, roof, dome=False):
    disk(b, x, 0, z, r, h, wall)
    for y in (0, h * 0.55, h - 0.8):
        disk(b, x, y, z, r + 1, 0.64, trim)
    for s in (-1, 1):
        for y in range(2, int(h) - 2, 4):
            for off in (-0.85, 0.85):
                b(x + off, y, z + s * r, 0.48, 1.55, 0.14, "354967")
                b(x + s * r, y, z + off, 0.14, 1.55, 0.48, "354967")
                b(x + off, y, z + s * r, 0.23, 1.23, 0.17, "ffd384")
    for i in range(r + 1):
        disk(
            b,
            x,
            h + i * (0.82 if dome else 1.6),
            z,
            r + 1 - i,
            0.85 if dome else 1.61,
            roof,
        )
    peak = h + (r + 1) * (0.82 if dome else 1.6)
    b(x, peak, z, 0.17, 2.8, 0.17, trim)
    for i in range(4):
        b(
            x + 0.29 + 0.55 * i,
            peak + 1.4 + 0.1 * (i % 2),
            z,
            0.56,
            1.14 - 0.14 * i,
            0.14,
            "a72136" if dome else "3770ae",
        )
    finish("tower")


def gate(b, finish, z, w, h, stone, trim, banner):
    for s in (-1, 1):
        x = s * (w + 3) / 2
        b(x, 0, z, w - 3, h, 1.55, stone)
        b(x, h, z, w - 3, 0.38, 1.85, trim)
        for i in range(4, int(w), 2):
            b(s * i, h + 0.38, z, 1, 0.95, 1.5, stone)
        for i in range(3):
            b(s * (2.8 - 0.5 * i), 4 + i * 0.5, z, 0.55, 1.65, 1.62, stone)
        b(s * 4.6, 2.35, z - 0.84, 2, 3.65, 0.16, banner)
        for j in range(5):
            b(s * 4.6, 2.08 - j * 0.24, z - 0.84, 2 - j * 0.4, 0.25, 0.16, banner)
            b(
                s * 4.6,
                3.1 + j * 0.39,
                z - 0.94,
                0.39 * min(j + 1, 5 - j),
                0.38,
                0.06,
                trim,
            )
    b(0, 5.5, z, 6, h - 5.5, 1.55, stone)
    b(0, h, z, 6, 0.38, 1.85, trim)
    finish("arch")


def fire(b, x, y, z):
    b(x, y, z, 0.72, 1.12, 0.72, "353342")
    b(x, y + 1.1, z, 1.14, 0.3, 1.14, "b58047")
    for i in (-1, 0, 1):
        b(x + i * 0.28, y + 1.4, z, 0.32, 1.13 - 0.48 * abs(i), 0.64, "ff7b27")
    b(x, y + 1.4, z - 0.34, 0.45, 0.62, 0.16, "ffdb63")


def pier(b, x, z, length):
    for i in range(length):
        b(x, -0.25, z + i, 4, 0.27, 0.96, "95623f" if i % 2 else "ad774a")
        if not i % 3:
            for s in (-1, 1):
                b(x + s * 1.92, -2, z + i, 0.32, 2.64, 0.32, "624435")


def stepped_roof(b, x, y, z, width, depth, *, courses, rise, thickness, taper, colors):
    """Stack pitched or hipped courses. One color per course, repeating."""
    for i in range(courses):
        b(
            x,
            y + i * rise,
            z,
            width - i * taper[0],
            thickness,
            depth - i * taper[1],
            colors[i % len(colors)],
        )


def staircase(b, x, z, width, count, stone, trim, *, cap, direction=1, rails=None):
    """Two-block treads and one-block rises for jump climbing."""
    for i in range(count):
        center = z + direction * 2 * i
        step = i + 1
        b(x, 0, center, width, step - cap, 2, stone)
        b(x, step - cap, center, width, cap, 2, trim)
        if rails:
            for side in (-1, 1):
                post = x + side * round(width / 2 - 0.15, 6)
                b(post, step, center, 0.3, 0.42, 2, rails[0])
                b(post, step + 0.42, center, 0.32, 0.10, 2, rails[1])
