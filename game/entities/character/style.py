from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Appearance:
    """RGB values are six-digit hexadecimal strings."""

    skin: str
    hair_color: str
    eye_color: str
    hairstyle: Literal["ribbon", "fringe", "knot", "swept"]
    outfit: Literal[
        "dragon_dress",
        "army_uniform",
        "northern_guard",
        "storm_guard",
        "tide_guard",
        "royal_gown",
        "linen",
        "ochre",
        "sage",
    ]
    eye_highlight: str | None = None


HERO = Appearance("f2b78d", "0c0b13", "1752bd", "ribbon", "dragon_dress", "49cfff")
