from dataclasses import dataclass
from typing import Literal, get_args, get_type_hints

from game.core.data import load_data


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
        "wall_watch",
        "tully",
        "strong",
        "tyrell",
        "hightower",
        "martell",
        "greyjoy",
        "northern_guard",
        "storm_guard",
        "tide_guard",
        "royal_gown",
        "linen",
        "ochre",
        "sage",
    ]
    eye_highlight: str | None = None


def appearance(attributes):
    style = Appearance(**attributes)
    for key, allowed in OPTIONS.items():
        if getattr(style, key) not in allowed:
            raise ValueError(f"Unknown {key} {getattr(style, key)!r}")
    for tint in (style.skin, style.hair_color, style.eye_color, style.eye_highlight):
        if tint is not None and (len(tint) != 6 or len(bytes.fromhex(tint)) != 3):
            raise ValueError(f"Invalid RGB color {tint!r}")
    return style


OPTIONS = {
    key: get_args(get_type_hints(Appearance)[key]) for key in ("hairstyle", "outfit")
}
PEOPLE = {
    name: appearance(fields)
    for name, fields in load_data("characters/people.json").items()
}
HERO = PEOPLE["Aeron"]
