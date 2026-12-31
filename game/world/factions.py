"""Military strength and local mustering areas. Counts exclude training and outlaws."""

from typing import NamedTuple


class Strength(NamedTuple):
    infantry: int
    archers: int
    mounted: int

    def roles(self):
        return (
            ["mounted"] * self.mounted
            + ["archer"] * self.archers
            + ["infantry"] * self.infantry
        )


STRENGTH = {
    "Targaryen": Strength(20, 10, 6),
    "Frost": Strength(18, 6, 2),
    "Gilt": Strength(18, 6, 8),
    "Vale": Strength(10, 4, 10),
    "Bellyanor": Strength(6, 4, 0),
    "Hart": Strength(10, 4, 6),
    "Tully": Strength(12, 6, 4),
    "Strong": Strength(4, 2, 0),
    "Tyrell": Strength(24, 10, 14),
    "Hightower": Strength(10, 4, 4),
    "Martell": Strength(12, 8, 2),
    "Greyjoy": Strength(10, 2, 0),
    "Night's Watch": Strength(5, 3, 0),
}
REGIONAL = {
    "Winterfell": "Frost",
    "Casterly Rock": "Gilt",
    "The Eyrie": "Vale",
    "High Tide": "Bellyanor",
    "Storm's End": "Hart",
}
MAINLAND = {
    "Riverrun": "Tully",
    "Harrenhal": "Strong",
    "Highgarden": "Tyrell",
    "Oldtown": "Hightower",
    "Sunspear": "Martell",
    "Pyke": "Greyjoy",
}

# First choices for cavalry, flanking archers and infantry, relative to each seat.
# Open spaces beyond the gates carry most of the mounted patrols.
ZONES = {
    "Frost": (
        [(4, -17)],
        [(16, 16), (18, -13), (39, 42)],
        [
            (8, -7),
            (4, 4),
            (14, 10),
            (39, -44),
            (46, 24),
            (30, -56),
            (54, 40),
            (8, -37),
            (8, -53),
        ],
    ),
    "Gilt": (
        [(8, -22), (26, -31), (18, -31), (6, -30)],
        [(7, -17), (25, -19), (28, -22)],
        [
            (5, -10),
            (4, 2),
            (5, -2),
            (17, -22),
            (27, -16),
            (13, -21),
            (10, -30),
            (22, -22),
            (29, -27),
        ],
    ),
    "Vale": (
        [(7, -15), (13, -28), (22, -25), (22, -17), (6, -6)],
        [(10, 8), (6, 15)],
        [(5, 2), (5, 8), (17, -15), (28, -27), (29, -19)],
    ),
    "Bellyanor": ([], [(13, 5), (8, -12)], [(5, -9), (5, 3), (7, 12)]),
    "Hart": (
        [(10, -29), (13, -16), (6, -7)],
        [(15, -6), (10, 12)],
        [(6, 16), (6, 2), (10, -11), (16, 6), (14, -24)],
    ),
    "Tully": (
        [(6, -7), (5, -35)],
        [(9, 4), (5, 16), (18, -7)],
        [(4, -15), (10, -4), (17, 5), (22, 14), (4, 22), (14, -22)],
    ),
    "Strong": ([], [(12, 4)], [(5, -7), (4, -15)]),
    "Tyrell": (
        [(4, -24), (9, -9), (5, 24), (24, 4), (26, -16), (6, -44), (5, 44)],
        [(14, 9), (9, 14), (21, 13), (20, -11), (14, -6)],
        [
            (3, -7),
            (9, 4),
            (10, -24),
            (10, 27),
            (17, 24),
            (17, -26),
            (32, 3),
            (14, 40),
            (13, -42),
            (5, -58),
            (6, 57),
            (25, 27),
        ],
    ),
    "Hightower": (
        [(4, -8), (5, 24)],
        [(16, 4), (17, -9)],
        [(4, 11), (16, 14), (24, 4), (15, -14), (23, -6)],
    ),
    "Martell": (
        [(5, 23)],
        [(13, 4), (13, -6), (8, 12), (15, 21)],
        [(4, 12), (9, -4), (4, 29), (21, 6), (24, -6), (9, 21)],
    ),
    "Greyjoy": ([], [(5, -5)], [(9, -4), (3, 5), (39, -3), (42, 3), (48, -3)]),
}
