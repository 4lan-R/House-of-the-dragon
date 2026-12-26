"""Royal portraits shared by the prologue and throne hall."""

from game.entities.character import Appearance

BRASS = "d6a356"
KING = Appearance("edb488", "e6ddec", "443879", "swept", "dragon_dress", "a9afff")
QUEEN = Appearance("edb488", "08080e", "050507", "ribbon", "royal_gown", "14141a")


def elder(b):
    for side in (-1, 1):
        b(side * 0.147, 1.416, 0.307, 0.163, 0.046, 0.026, "d5d2ce")
        b(side * 0.162, 1.26, 0.279, 0.125, 0.014, 0.018, "b17d69")
        b(side * 0.25, 1.26, 0.22, 0.092, 0.235, 0.15, "c7c6c9")
        b(side * 0.179, 1.162, 0.273, 0.134, 0.17, 0.084, "e5e1dc")
        b(side * 0.074, 1.219, 0.322, 0.136, 0.045, 0.05, "f4f1e9")
    for y in (1.48, 1.526):
        b(0, y, 0.274, 0.307, 0.012, 0.013, "bc8770")
    for i in range(4):
        b(
            0,
            1.119 - 0.056 * i,
            0.307,
            0.412 - 0.075 * i,
            0.061,
            0.083,
            "dedde2" if i % 2 else "f5f1ec",
        )


def crown(b):
    b(0, 1.65, 0, 0.72, 0.09, 0.72, BRASS)
    for i in range(-2, 3):
        b(i * 0.15, 1.74, 0.33, 0.08, 0.24 if i % 2 == 0 else 0.13, 0.08, "f8cb6c")
    b(0, 1.68, 0.39, 0.09, 0.09, 0.05, "bc1836")
