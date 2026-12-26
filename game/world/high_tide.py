"""A teal-roofed island port with two moored warships."""

from game.world.strongholds import disk, gate, pier, stepped_roof, tower

TEAL = "107b82"
GOLD = "ffcb50"
STONE = "d6bb8d"


def landscape(b, rng):
    for i in range(5):
        b(
            0,
            -2,
            0,
            80 - 6 * i,
            0.3 + i * 0.27,
            74 - 6 * i,
            ("187f9f", "188eae", "16abc0", "22bcc5", "58d7ca")[i],
        )
    for _ in range(125):
        x, z = rng.randint(-36, 36), rng.randint(-33, 33)
        if abs(x) > 26 or abs(z) > 22:
            b(x, -1.3, z, rng.randint(1, 4), 0.35, 0.25, "bff8ed")
    for s in (-1, 1):
        pier(b, s * 14, -34, 16)
        for z in (-32, -21):
            b(s * 14, -0.24, z, 4, 0.24, 2, "ba8051")
    # The lighthouse stands on a separate spur of black rock.
    for i in range(5):
        disk(b, 32, -2 + i * 0.65, 17, 8 - i, 0.65, "566470")


def ship(b, finish, x, z):
    for i in range(-9, 10):
        w = 6 - max(0, abs(i) - 4)
        b(x, -1.8, z + i, w, 1.94 + 0.12 * abs(i), 1, "663724")
        b(x, 0.14 + 0.12 * abs(i), z + i, w + 0.12, 0.18, 1, GOLD)
        b(x, 0.32 + 0.12 * abs(i), z + i, w, 0.14, 1, "956344")
    for offset, h in ((-3, 9), (3, 12)):
        b(x, 0.45, z + offset, 0.27, h, 0.27, "754333")
        b(x, h - 0.5, z + offset, 8, 0.24, 0.2, "683e30")
        for i in range(7):
            width = 7 - i * 0.22
            depth = z + offset - 0.18 - min(i, 6 - i) * 0.25
            b(
                x,
                h - 1.3 - i * 0.84,
                depth,
                width,
                0.85,
                0.35,
                TEAL if i not in (0, 6) else GOLD,
            )
            b(
                x,
                h - 1.3 - i * 0.84,
                depth - 0.2,
                0.5 + 0.5 * min(i, 6 - i),
                0.85,
                0.1,
                GOLD,
            )
        b(x + 1, h, z + offset, 2, 1, 0.12, GOLD)
    finish("ship")


def build(b, finish):
    for s in (-1, 1):
        ship(b, finish, 21 * s, -25)
        for x, z in ((13, -7), (14, 12)):
            tower(b, finish, s * x, z, 3, 10, STONE, GOLD, TEAL)
        for i in range(4):
            b(s * 9, 0, -13 + i * 6, 1, 5, 1, "875038")
            b(s * 9, 4.2, -13 + i * 6, 1.25, 0.42, 1.25, GOLD)
        b(s * 9, 5, -4, 4, 0.46, 22, TEAL)
        b(s * 9, 5.46, -4, 2.5, 0.42, 22, "1f9698")
        finish("arcade")
        for z in (-15, -11):
            for i in range(3):
                b(s * (5 + i), 0, z, 0.94, 1, 0.97, "a56839")
                b(s * (5 + i), 0.69, z, 0.98, 0.11, 1, GOLD)
            finish("crate")
    for i in range(4):
        disk(b, 32, 1.25 + i * 3, 17, 4 - i // 2, 3, STONE if i % 2 else TEAL)
    disk(b, 32, 13.25, 17, 4, 0.45, "66413d")
    disk(b, 32, 13.7, 17, 2, 2.8, "ffe593")
    for i in range(4):
        disk(b, 32, 16.5 + i * 0.64, 17, 4 - i, 0.65, TEAL)
    finish("tower")
    gate(b, finish, 5, 10, 7, STONE, GOLD, TEAL)
    for s in (-1, 1):
        b(s * 9, 0, 11, 1, 8, 13, STONE)
        finish("wall")
    b(0, 0, 17, 18, 8, 1, STONE)
    stepped_roof(
        b,
        0,
        8,
        11,
        22,
        16,
        courses=7,
        rise=0.66,
        thickness=0.67,
        taper=(1.6, 2),
        colors=(GOLD, TEAL, TEAL),
    )
    finish("roof")
