"""Seated court, viewed from the entrance along the red carpet."""

from dataclasses import replace

from game.entities.character.clothing import DRAGON, boots, royal_gown, sleeve
from game.entities.character.face import draw_face
from game.entities.character.hair import draw_hair
from game.entities.character.style import HERO, Appearance
from game.entities.royalty import KING, QUEEN, crown, elder

GOLD = "edba57"
WOOD = "382332"
BLACK = "100f18"
SILVER = "e6ddec"

# Front-facing pixel embroidery, shared by the robes and chair crests.
SIGILS = {
    "wolf": (
        "#.......#",
        "##.....##",
        "#########",
        "###...###",
        ".#.###.#.",
        ".#######.",
        "..#####..",
        "...#.#...",
        "....#....",
    ),
    "lion": (
        "..#####..",
        ".#######.",
        "##.###.##",
        "#########",
        "###.#.###",
        "##.....##",
        ".#######.",
        "..#####..",
        "....#....",
    ),
    "falcon": (
        "#.......#",
        "##.....##",
        "###.##.##",
        "####.####",
        ".#######.",
        "..#####..",
        "....#....",
        "...###...",
        "..#.#.#..",
    ),
    "seahorse": (
        "...##....",
        "..####...",
        "..#.####.",
        ".####..#.",
        ".###.....",
        "..###....",
        "...####..",
        "..#...#..",
        "...###...",
    ),
    "stag": (
        "#...#...#",
        "#.#...#.#",
        "###...###",
        "..#...#..",
        "#.#####.#",
        ".#######.",
        "...###...",
        "...###...",
        "....#....",
    ),
    "dragon": DRAGON,
}


def lord(skin, hair, eyes, cut):
    return Appearance(skin, hair, eyes, cut, "linen")


LORDS = (
    (
        "Lord Frost",
        lord("ecc19c", BLACK, "000000", "swept"),
        "ecf4ff",
        "214d91",
        "wolf",
        True,
    ),
    (
        "Lord Gilt",
        lord("f1ba87", "f5bf44", "442612", "fringe"),
        "bd102a",
        GOLD,
        "lion",
        False,
    ),
    (
        "Lord Vale",
        lord("eeb98c", BLACK, "338aff", "knot"),
        "132d62",
        "d5f5ff",
        "falcon",
        False,
    ),
    (
        "Leinor Bellyanor",
        lord("633827", "fffafa", BLACK, "swept"),
        "ffcb29",
        "11495c",
        "seahorse",
        True,
    ),
    (
        "Lord Hart",
        lord("cc885e", "783720", "321c20", "fringe"),
        "155543",
        GOLD,
        "stag",
        False,
    ),
)
ROYALS = (
    ("Daemon", replace(HERO, hair_color="ffffff")),
    (
        "Rhaella",
        Appearance("edb488", SILVER, "443879", "knot", "dragon_dress", "a9afff"),
    ),
    (
        "Aegon II",
        Appearance("edb488", SILVER, "443879", "swept", "army_uniform", "a9afff"),
    ),
    ("Aeron", None),
)


def emblem(box, symbol, y, z, width, tint):
    rows = SIGILS[symbol]
    pixel = width / len(rows[0])
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                box(
                    ((len(row) - 1) / 2 - i) * pixel,
                    y + ((len(rows) - 1) / 2 - j) * pixel,
                    z,
                    pixel,
                    pixel,
                    0.016,
                    tint,
                )


def chair(box, cloth, trim, symbol):
    box(0, 0.09, 0, 1.36, 0.18, 1.26, WOOD)
    box(0, 0.31, -0.04, 1.18, 0.32, 1.02, WOOD)
    box(0, 0.49, 0, 1.26, 0.07, 1.14, GOLD)
    box(0, 0.585, 0, 1.18, 0.12, 1.06, cloth)
    box(0, 1.36, -0.48, 1.22, 1.82, 0.2, WOOD)
    box(0, 1.4, -0.365, 1.02, 1.67, 0.05, cloth)
    for side in (-1, 1):
        x = side * 0.59
        box(x, 1.42, -0.47, 0.135, 1.94, 0.23, WOOD)
        box(x, 2.41, -0.47, 0.17, 0.14, 0.25, GOLD)
        box(x, 0.72, 0.42, 0.14, 0.54, 0.16, WOOD)
        box(x, 0.98, 0.03, 0.17, 0.1, 1.02, GOLD)
    box(0, 2.29, -0.48, 1.16, 0.07, 0.24, GOLD)
    emblem(box, symbol, 2.04, -0.325, 0.34, trim)


# Local shoulder width, height and depth. The court faces across the aisle.
LORD_BUILDS = {
    "wolf": (1.14, 1.42, 1.12),
    "lion": (1.02, 0.94, 1.02),
    "falcon": (0.94, 1.17, 0.99),
    "seahorse": (1.49, 1.33, 1.32),
    "stag": (1.30, 1.09, 1.13),
}


def portrait_head(box, style, beard):
    draw_face(box, style)
    draw_hair(box, style)
    if beard:
        for i in range(-3, 4):
            h = 0.19 - 0.032 * abs(i)
            box(i * 0.077, 1.165 - h / 2, 0.285, 0.079, h, 0.09, style.hair_color)
        for side in (-1, 1):
            box(side * 0.25, 1.2, 0.26, 0.09, 0.16, 0.08, style.hair_color)
            box(side * 0.09, 1.205, 0.3, 0.15, 0.045, 0.05, style.hair_color)


def upper_body(box, style, cloth, trim, symbol, beard):
    if symbol in LORD_BUILDS:
        width, height, depth = LORD_BUILDS[symbol]
        # Keep eyes and hair proportional, with the neck anchored to the collar.
        size = (height + 1.08) / 2

        def head(x, y, z, w, h, d, tint):
            box(
                x * size / width,
                1.09 + (y - 1.09) * size / height,
                z * size / depth,
                w * size / width,
                h * size / height,
                d * size / depth,
                tint,
            )

        portrait_head(head, style, beard)
    else:
        portrait_head(box, style, beard)
    box(0, 0.81, 0, 0.58, 0.56, 0.4, cloth)
    box(0, 0.63, 0, 0.61, 0.064, 0.43, trim)
    if symbol == "seahorse":
        box(0, 0.8, 0.05, 0.63, 0.39, 0.47, cloth)
        box(0, 0.72, 0.07, 0.68, 0.23, 0.53, cloth)
        box(0, 0.63, 0.065, 0.69, 0.065, 0.55, trim)
        emblem(box, symbol, 0.852, 0.347, 0.34, trim)
    else:
        emblem(box, symbol, 0.862, 0.211, 0.34, trim)
    for side in (-1, 1):
        x = side * 0.395
        box(x, 0.87, 0, 0.19, 0.36, 0.33, cloth)
        box(x, 1, 0, 0.22, 0.055, 0.36, trim)
        box(x, 0.746, 0.17, 0.19, 0.17, 0.38, cloth)
        box(x, 0.746, 0.36, 0.195, 0.18, 0.045, trim)
        box(x, 0.746, 0.445, 0.135, 0.13, 0.13, style.skin)


def seats():
    for side, row in (
        (-1, LORDS),
        (
            1,
            [
                (name, style, "211c2c", "f22e42", "dragon", False)
                for name, style in ROYALS
            ],
        ),
    ):
        for index, member in enumerate(row):
            # Keep the first greeting on level ground before the dais at z=6.5.
            yield side, 5.35 - index * 2.4, member


def court(b, finish):
    for side, z, (_, style, cloth, trim, symbol, _) in seats():
        width = max(1, LORD_BUILDS[symbol][0] / 1.06) if symbol in LORD_BUILDS else 1

        def local(x, y, front, w, h, d, tint, z=z, side=side, width=width):
            b(
                side * (4.85 - front),
                y - h / 2,
                z + side * x * width,
                d,
                h,
                w * width,
                tint,
            )

        chair(local, cloth, trim, symbol)
        finish("court_seat" if style else "aeron_seat")


def monarchs(b, finish):
    # Local character meshes face +Z and use centered boxes. The dais faces -Z.
    def portrait(x, y, z, scale):
        def box(dx, dy, dz, w, h, d, tint):
            b(
                x - dx * scale,
                y + (dy - h / 2) * scale,
                z - dz * scale,
                w * scale,
                h * scale,
                d * scale,
                tint,
            )

        return box

    # A high-backed cushion bridges the oversized throne and the king's shoulders.
    b(0, 1.89, 8.48, 1.78, 1.46, 0.36, "591728")
    b(0, 1.89, 7.98, 1.78, 0.10, 1.02, "8e2037")
    for side in (-1, 1):
        b(side * 0.87, 1.89, 8.48, 0.055, 1.49, 0.39, GOLD)
    b(0, 3.35, 8.48, 1.79, 0.05, 0.39, GOLD)
    scale = 1.22
    king = portrait(0, 1.99 - 0.5 * scale, 7.89, scale)
    upper_body(king, KING, "211c2c", "dd2635", "dragon", False)
    elder(king)
    crown(king)
    king(0, 0.59, 0.18, 0.68, 0.2, 0.69, "34192b")
    king(0, 0.39, 0.49, 0.68, 0.38, 0.15, "34192b")
    king(0, 0.20, 0.49, 0.69, 0.045, 0.16, GOLD)
    for side in (-1, 1):
        king(side * 0.17, 0.12, 0.43, 0.27, 0.57, 0.34, BLACK)
        king(side * 0.17, -0.125, 0.52, 0.29, 0.16, 0.48, BLACK)
    b(0, 0.66, 7.28, 1.32, 0.47, 0.65, "292837")
    b(0, 1.13, 7.28, 1.35, 0.035, 0.67, GOLD)
    finish("king")

    b(2.75, 0.22, 6.575, 1.24, 0.22, 0.4, "1c1926")
    queen = portrait(2.75, 0.44, 6.75, 1.06)
    royal_gown(queen)
    draw_face(queen, QUEEN)
    draw_hair(queen, QUEEN)
    crown(queen)
    for side in (-1, 1):

        def arm(x, y, z, w, h, d, tint, side=side):
            queen(x + side * 0.36, y + 1, z, w, h, d, tint)

        def leg(x, y, z, w, h, d, tint, side=side):
            queen(x + side * 0.15, y, z, w, h, d, tint)

        sleeve(arm, QUEEN.outfit, QUEEN.skin)
        boots(leg, QUEEN.outfit)
    finish("queen")
