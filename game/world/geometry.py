from random import Random

from game.world.terrain import height, river


def build_landscape(block, rng: Random) -> None:
    for x in range(-30, 31):
        for z in range(-30, 31):
            y = height(x, z)
            if abs(z - river(x)) <= 2:
                block(x, -3, z, 1, 2.55, 1, rng.choice(["3198ad", "389fb3", "44a9ba"]))
                if rng.random() < 0.24:
                    block(x, -0.45, z, 0.63, 0.015, 0.07, "a6e7df")
                if y is not None:
                    block(x, -0.22, z, 1, 0.22, 1, "75432c")
                    for dz in (-0.25, 0.25):
                        block(
                            x,
                            -0.15,
                            z,
                            0.99,
                            0.16,
                            0.46,
                            rng.choice(["c18a50", "b57945"]),
                        )
                continue
            path = (
                abs(x) <= 1
                or (abs(z + 13) <= 1 and -13 <= x <= 0)
                or (abs(z - 7) <= 1 and 0 <= x <= 16)
                or (abs(x - 16) <= 1 and 7 <= z <= 12)
            )
            palette = (
                ["dbb574", "d0a569", "e2bf83"]
                if path
                else ["87b657", "80ac51", "91bc60"]
            )
            if abs(z - river(x)) == 3 and not path:
                palette = ["e8cf96"]
            block(x, -3, z, 1, y + 3, 1, rng.choice(palette))
            if not path and rng.random() < 0.11:
                flower = rng.choice(["ffe595", "f68465", "fff1ce"])
                if abs(x) <= 10 and 13 <= z <= 28:
                    continue
                block(x, y, z, 0.09, 0.23, 0.09, "48844c")
                block(
                    x,
                    y + 0.21,
                    z,
                    0.18,
                    0.12,
                    0.18,
                    flower,
                )
    for i in range(-34, 35, 4):
        for x, z in ((i, 35), (i, -35), (35, i), (-35, i)):
            size = rng.randint(4, 10)
            if z == -35 and abs(x) < 18:
                continue
            for j in range(size):
                w = 1.45 * (size - j)
                block(
                    x, -4 + j * 2, z, w, 2, w, "e4e8df" if j >= size - 2 else "67718a"
                )
