"""World coordinates use Y for elevation. The bridge runs north along +Z."""

from math import floor, hypot, sin


def river(x: int) -> int:
    return round(2 * sin(x / 5)) if abs(x) > 3 else 0


def height(x: int, z: int) -> int | None:
    if abs(z - river(x)) <= 2:
        return 0 if abs(x) <= 1 else None
    if abs(x) <= 11 and z >= 12:
        return 4
    hill = min(4, (z - 4) // 2, (15 - abs(x)) // 2)
    nest = min(2, int((9 - hypot(x - 16, z - 12)) / 2))
    return max(0, hill, nest)


def ground(x: float, z: float) -> int | None:
    return height(floor(x + 0.5), floor(z + 0.5))
