"""Small woven standards for mainland courts and Pyke."""

from game.world import reach, southern

SITES = reach.SITES | southern.SITES
HOUSES = {
    "Highgarden": "tyrell",
    "Oldtown": "hightower",
    "Sunspear": "martell",
    "Pyke": "greyjoy",
}
# Field, thread palette and stitch rows. Both faces use the same relief.
FLAGS = {
    "tyrell": (
        "17613a",
        ("ffd64c", "be7918"),
        (
            "...###...",
            "..#####..",
            "###+++###",
            "##+###+##",
            ".#+#+#+#.",
            "..#+#++..",
            ".###.###.",
            ".##...##.",
        ),
    ),
    "hightower": (
        "626873",
        ("f7f5e7", "f57028"),
        (
            "....+....",
            "...+++...",
            "..+++++..",
            "..#.#.#..",
            "..#####..",
            "...#.#...",
            "..##.##..",
            "..#####..",
            ".#######.",
        ),
    ),
    "martell": (
        "e67b22",
        ("b92328", "ffdf52"),
        (
            "....#..++",
            "..####.++",
            "..####+..",
            ".####+##.",
            "####+####",
            ".##+####.",
            "..+####..",
            ".+..#....",
            "+........",
        ),
    ),
    "greyjoy": (
        "101116",
        ("f6bf3b",),
        (
            "...###...",
            "..#####..",
            "..#####..",
            "...#.#...",
            "##.###.##",
            ".#######.",
            "#.#.#.#.#",
            "#.#.#.#.#",
            ".#..#..#.",
        ),
    ),
}


def standard(b, house, x, z):
    field, threads, rows = FLAGS[house]
    b(x, 0, z, 0.15, 6, 0.15, "48342c")
    b(x, 5.7, z, 3.6, 0.16, 0.17, "956940")
    b(x, 2.45, z, 3.2, 3.25, 0.12, field)
    for j, row in enumerate(rows):
        for i, pixel in enumerate(row):
            if pixel != ".":
                b(
                    x + (i - 4) * 0.29,
                    5.1 - j * 0.29,
                    z,
                    0.295,
                    0.295,
                    0.16,
                    threads["#+".index(pixel)],
                )


def buildings(b, finish):
    for site, (x, z) in SITES.items():
        for side in (-1, 1):
            dx, dz = {
                "Highgarden": (6, -20),
                "Oldtown": (5, 15),
                "Sunspear": (6, 18),
                "Pyke": (4, -8),
            }[site]
            standard(b, HOUSES[site], x + side * dx, z + dz)
            finish("banner")
