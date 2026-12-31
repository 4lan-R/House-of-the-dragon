"""King's Landing coordinates for the shared road to Winterfell."""

from random import Random

from game.world import northlands

FORK = 110
WEST = 208
OFFSET = 392
BEND = FORK - OFFSET
HALF = 2.5
ARENA_Z = -78
LIMIT = OFFSET - 88


def foothills(x, z):
    return -240 <= x <= -64 and 90 <= z <= 110


def contains(x, z, north):
    if foothills(x - WEST if north else x, z + OFFSET if north else z):
        return True
    if north:
        return (abs(x) <= HALF and BEND - HALF <= z <= -60) or (
            0 <= x <= WEST - 22 and abs(z - BEND) <= HALF
        )
    return -58 <= x <= 0 and abs(z - FORK) <= HALF


def crossing(x, z, north):
    if not contains(x, z, north):
        return False
    if north and foothills(x - WEST, z + OFFSET):
        return z + OFFSET < 102
    if not north and foothills(x, z):
        return z >= 104
    if north:
        return x > WEST - 36 and abs(z - BEND) <= HALF
    return x < -40 and abs(z - FORK) <= HALF


def floor(b, north):
    if not north:
        b(-152, -8, 102, 176, 7.95, 4, "6d8055")
        b(-77, -8, 95, 26, 7.96, 10, "6d8055")
        b(-78, -0.04, 100, 5, 0.07, 20, "ae895e")
    dx, dz = (WEST, -OFFSET) if north else (0, 0)
    # Both worlds use the same seeded terrain across the handoff.
    rng = Random(583)
    for step in range(2, WEST + 11):
        for offset in range(-10, 11):
            path = (
                abs(offset) <= 2
                and step <= WEST + 2
                or abs(step - WEST) <= 2
                and offset > 0
            )
            snow = rng.random() < (step - 28) / 48
            tint = rng.choice(
                ("b7956c", "cda979", "aa916e")
                if path
                else (("e2effa", "d5e5ed") if snow else ("647955", "627450"))
            )
            if north:
                continue
            # Overlay the first tiles on the existing forest floor.
            if step <= 15 and not path:
                continue
            b(dx - step, -1, FORK + dz + offset, 1, 1.018 if step <= 15 else 1, 1, tint)

    # Bank the sides with stepped rock, keeping the inside of the bend open.
    def bank(x, z, h):
        for j in range(h):
            w = 6 - j * 0.55
            b(x, j * 1.15, z, w, 1.15, w, "62717a" if j % 2 else "53616c")
        b(x, h * 1.15, z, w, 0.27, w, "dceaf6" if x - dx < -34 else "71834d")

    for side in (-1, 1):
        for step in range(18, WEST + 12, 5):
            if step >= 60:
                continue
            if not north and (side < 0 or step < WEST - 10):
                bank(dx - step, FORK + dz + side * 11, 3 + step % 4)
    if north:
        for z in range(BEND - 9, BEND + 11, 5):
            bank(-11, z, 5)
        for side in (-1, 1):
            for z in range(BEND + 11, -62, 5):
                if (
                    z % 4 == 0
                    and not northlands.junction(z)
                    and (side < 0 or abs(z - ARENA_Z) > 12)
                ):
                    bank(side * 11, z, 4 + z % 3)
        for z in range(BEND + 11, -61):
            for x in range(-10, 11):
                tint = rng.choice(
                    ("8894a1", "929eae", "a5afba")
                    if abs(x) <= 2
                    else ("dceaf6", "e4effb")
                )
                # The arena spur owns these tiles. Leave the main road intact.
                if x > HALF and abs(z - ARENA_Z) < HALF:
                    continue
                # Clip the last half tiles at the arena and town foundations.
                width = 0.5 if x == 10 and abs(z - ARENA_Z) < 9 else 1
                depth = 0.5 if z == -62 else 1
                b(x - (1 - width) / 2, -1, z - (1 - depth) / 2, width, 1, depth, tint)


def scenery(b, finish, north):
    from game.world.winterfell import torch

    def pine(x, z, h):
        b(x, 0, z, 0.65, h * 0.6, 0.65, "49392e")
        for i in range(4):
            size = h * (0.63 - 0.14 * i)
            b(x, h * (0.32 + 0.17 * i), z, size, h * 0.17, size, "214744")
            b(x, h * (0.47 + 0.17 * i), z, size * 0.91, 0.17, size * 0.91, "d8e6ee")
        finish("tree")

    for s in (-1, 1):
        for step in range(19, WEST + 10, 4):
            if north != (step >= 40) or (s == 1 and abs(step - WEST) < 5):
                continue
            if s < 0 and 60 <= step <= 92:
                continue
            pine(
                (WEST if north else 0) - step,
                (BEND if north else FORK) + s * 6.4,
                5 + step % 5,
            )
        for step in (*range(10, WEST - 5, 14), WEST):
            if north != (step >= 40) or (step == WEST and s == 1):
                continue
            torch(
                b,
                finish,
                (WEST if north else 0) - step,
                (BEND if north else FORK) + s * 3.2,
            )
        if north:
            for z in range(BEND + 10, -62, 4):
                if not northlands.junction(z) and (s < 0 or abs(z - ARENA_Z) > 4):
                    pine(s * 6.5, z, 6 + z % 4)
            for z in range(BEND + 10, -61, 12):
                if not northlands.junction(z, 3):
                    torch(b, finish, s * 3.2, z)


def chart(rect, north):
    x = WEST if north else 0
    z = BEND if north else FORK
    if not north:
        rect(-240, 100, -64, 104, "#537350")
        rect(-90, 90, -64, 100, "#537350")
        rect(-80, 90, -76, 110, "#cda979")
    else:
        rect(-32, BEND - 8, 144, BEND, "#537350")
    rect(x - WEST - HALF, z - HALF, x - 12, z + HALF, "#a1b9af")
    rect(x - WEST - 2.5, z - 2.5, x - 1, z + 2.5, "#cda979")
    if north:
        rect(-HALF, z + 2.5, HALF, -60, "#dceaf6")
        rect(-2.5, z, 2.5, -60, "#8894a1")
