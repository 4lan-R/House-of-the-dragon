"""Gilded terraces cut into an amber sea cliff."""

from game.world.strongholds import fire, gate, staircase, stepped_roof, tower

BRIDGE = ("d5a069", "ce925b")
STONE = "dfae70"
GOLD = "ffd36b"
RED = "af2134"


def landscape(b, rng):
    for x in range(-30, 25, 3):
        for z in range(-20, 26, 3):
            if (abs(x) > 19 or z > 17 or z < -15) and abs(x) > 5:
                h = rng.randint(6, 11)
                for j in range(3):
                    b(
                        x,
                        -12 + j * h / 3,
                        z,
                        5 - j,
                        h / 3,
                        5 - j,
                        ("8e4934", "a95a37", "c78249")[j],
                    )
    for i in range(13):
        b(
            28 + i * 0.32,
            -12,
            12 + i * 0.33,
            20 - i,
            2 + i * 2,
            28 - i,
            "b06a42" if i % 2 else "bf754a",
        )
    # Mooring platforms on the western face.
    for j in range(15):
        b(-26, -0.3, -12.5 - j, 5, 0.32, 0.94, "91543b" if j % 2 else "b57744")
        if j % 3 == 0:
            for side in (-1, 1):
                b(-26 + side * 2.3, -12, -12.5 - j, 0.46, 12.63, 0.46, "71412e")


def build(b, finish):
    gate(b, finish, -14, 14, 7.4, STONE, GOLD, RED)
    for s in (-1, 1):
        tower(b, finish, s * 13, -14, 3, 10, STONE, "ac5d3e", GOLD, True)
        tower(b, finish, s * 16, 4, 4, 15, STONE, "ae5e43", GOLD, True)
        for i in range(5):
            b(s * 20, 0, -10 + 4 * i, 2.8, 6 + i, 4, "bf7446")
            b(s * 20, 6 + i, -10 + 4 * i, 3, 0.25, 4, GOLD)
        finish("wall")
        for z in (-17, -6, 6):
            fire(b, s * 3.5, 0, z)
            finish("brazier")
        # Jump up the paired staircases to the lookout terraces.
        staircase(b, s * 9, -5, 4, 5, "ac6548", GOLD, cap=0.12)
        b(s * 9, 0, 8, 6, 5, 8, STONE)
        b(s * 9, 5, 8, 6, 0.04, 8, GOLD)
        finish("wall_stairs")
        tower(b, finish, s * 9, 16, 4, 19, STONE, "b86a40", GOLD, True)
    gate(b, finish, 7, 6, 10, STONE, GOLD, RED)
    b(0, 10.4, 12, 12, 1, 12, "bc7546")
    b(0, 0, 18, 12, 11, 1, STONE)
    stepped_roof(
        b,
        0,
        11.4,
        12,
        13,
        13,
        courses=5,
        rise=0.9,
        thickness=0.91,
        taper=(2, 2),
        colors=(RED,),
    )
    finish("roof")
    for s in (-1, 1):
        b(s * 4, 0, 12, 1, 10.4, 1, GOLD)
        finish("wall")
