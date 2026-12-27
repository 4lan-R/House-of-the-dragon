"""The Frost family and their seats in Winterfell's Great Hall."""

from dataclasses import dataclass, replace

from game.entities.character.roster import LORD_BUILDS, LORDS
from game.entities.character.style import PEOPLE, Appearance
from game.world.court import chair


@dataclass(frozen=True)
class Seat:
    side: int
    z: float
    name: str
    style: Appearance | None
    cloth: str
    trim: str
    scale: float | tuple[float, float, float]
    line: str
    crowned: bool = False
    beard: bool = False


DISTANCE = 3.7
FAMILY = (
    Seat(
        -1,
        16.4,
        "Queen Elara",
        replace(PEOPLE["Queen"], hairstyle="knot", hair_color="67372e"),
        "173458",
        "f5ca68",
        1.19,
        "Lord Frost is in King's Landing. Until he returns, my sons and I will keep the northern gates open.",
        True,
    ),
    Seat(1, 16.4, "Lord Frost", None, "244778", "c1dcf4", 1.2, ""),
    Seat(
        -1,
        11.9,
        "Prince Rowan",
        replace(LORDS[0][1], hair_color="422c25"),
        "254965",
        "e5efff",
        LORD_BUILDS["wolf"],
        "Father left me the watch. From the south tower I can see every torch on the road to the capital.",
        beard=True,
    ),
    Seat(
        1,
        11.9,
        "Prince Torren",
        replace(
            LORDS[0][1], hairstyle="fringe", hair_color="82402c", eye_color="385976"
        ),
        "205359",
        "bcdfde",
        LORD_BUILDS["wolf"],
        "Rowan says I rush my guard. Harl Snow can show you why at the training ring south of town.",
        beard=True,
    ),
)


def seats(b, finish, family=FAMILY, symbol="wolf"):
    for seat in family:
        width = max(1, seat.scale[0] / 1.06) if isinstance(seat.scale, tuple) else 1

        def local(x, y, z, w, h, d, tint, seat=seat, width=width):
            b(
                seat.side * (DISTANCE - z),
                y - h / 2,
                seat.z + seat.side * x * width,
                d,
                h,
                w * width,
                tint,
            )

        chair(local, seat.cloth, seat.trim, symbol)
        finish("court_seat")
