from dataclasses import dataclass

from ursina import held_keys, mouse


@dataclass(frozen=True)
class Controls:
    right: float = 0
    forward: float = 0
    running: bool = False
    look_x: float = 0
    look_y: float = 0
    ascend: bool = False
    descend: bool = False


def read_controls() -> Controls:
    return Controls(
        held_keys["d"] - held_keys["a"],
        held_keys["w"] - held_keys["s"],
        bool(held_keys["shift"]),
        mouse.velocity.x,
        mouse.velocity.y,
        bool(held_keys["space"]),
        bool(held_keys["control"]),
    )
