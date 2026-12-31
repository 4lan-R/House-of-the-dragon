"""Bidirectional world links. All offsets translate the same traveler and camera."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from game.world import forest_trail, kings_landing, north_road, winterfell
from game.world.realms import BRIDGE_START, CENTER, HANDOFF, ROAD_HALF
from game.world.regions import ROUTES


@dataclass(frozen=True)
class Exit:
    destination: object
    dx: float
    dz: float
    reached: Callable[[float, float], bool]


def outbound(route, x, z):
    u, d = route.local(x, z - route.shift)
    return abs(u) <= ROAD_HALF and HANDOFF < d <= CENTER - 35


def inbound(route, x, z):
    u, v = route.local(x, z)
    return abs(u) <= ROAD_HALF and BRIDGE_START <= v + CENTER < HANDOFF - 3


def connections():
    # The return threshold lies inside the overlap so a crossing never bounces.
    links = {}

    def connect(a, b, dx, dz, forward, back):
        links.setdefault(a, []).append(Exit(b, dx, dz, forward))
        links.setdefault(b, []).append(Exit(a, -dx, -dz, back))

    for route in ROUTES:
        x, z = route.origin
        connect(
            kings_landing,
            route,
            -x,
            -z,
            partial(outbound, route),
            partial(inbound, route),
        )
    connect(
        kings_landing,
        winterfell,
        north_road.WEST,
        -north_road.OFFSET,
        partial(north_road.crossing, north=False),
        partial(north_road.crossing, north=True),
    )
    connect(
        kings_landing,
        None,
        0,
        -forest_trail.OFFSET,
        lambda x, z: forest_trail.change_map(kings_landing, x, z),
        lambda x, z: forest_trail.change_map(None, x, z),
    )
    return links


EXITS = connections()


def crossing(district, x, z):
    for link in EXITS[district]:
        if link.reached(x, z):
            return link
    return None


def flight_crossing(district, x, z):
    from game.world.frontier import ORIGIN, absolute, sector

    destination = sector(*absolute(district, x, z))
    if destination is district:
        return None
    ox, oz = ORIGIN[district]
    dx, dz = ORIGIN[destination]
    return Exit(destination, ox - dx, oz - dz, lambda x, z: True)
