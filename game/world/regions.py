"""Destinations built lazily on travel or atlas selection."""

from game.world import casterly, eyrie, high_tide, storms_end, winterfell
from game.world.realms import CENTER, HANDOFF, ROAD_HALF, Realm

ROUTES = (
    Realm(
        "Casterly Rock",
        (119, 753),
        (306, 873),
        "ffbf86",
        (27, 86),
        (-1, 0),
        0,
        (
            (-22, -18, 22, 20),
            (-14, -22, 14, -18),
            (-31, -12, -22, 14),
            (-28, -27, -24, -12),
            (-16, 20, 16, 26),
        ),
        ("e8bd78", "a26041", "d39558", "d99c60", "e3a865"),
        "447183",
        12,
        "army_uniform",
        casterly,
    ),
    Realm(
        "The Eyrie",
        (1180, 401),
        (945, 419),
        "b3dffa",
        (24, 90),
        (1, 0),
        78,
        ((-15, -13, 15, 18), (-9, -17, 9, -13), (-4, -22, 4, -17), (-9, 18, 9, 24)),
        ("bad6e7", "8196ae", "e1edf5", "d2e2f1", "c6d8e9"),
        "daeaff",
        29,
        "northern_guard",
        eyrie,
    ),
    Realm(
        "High Tide",
        (1215, 992),
        (977, 994),
        "9ae4f1",
        (30, 96),
        (1, 0),
        -78,
        (
            (-18, -18, 18, 20),
            (-12, -22, 12, -18),
            (-16, -34, -12, -18),
            (12, -34, 16, -18),
            (-26, -12, -18, 12),
            (18, -12, 26, 12),
            (-12, 20, 12, 24),
        ),
        ("f6da91", "b69562", "f3ce86", "ebc582", "f5d895"),
        "14658b",
        2,
        "tide_guard",
        high_tide,
    ),
    Realm(
        "Storm's End",
        (650, 1019),
        (416, 1018),
        "738694",
        (20, 69),
        (0, -1),
        0,
        ((-19, -20, 19, 20), (-25, -11, -19, 12), (19, -12, 24, 10), (-12, 20, 11, 25)),
        ("82917b", "313d49", "537e58", "487252", "648854"),
        "253e51",
        10,
        "storm_guard",
        storms_end,
    ),
)
REGIONS = (winterfell, *ROUTES)


def crossing(region, x, z):
    if region in ROUTES:
        _, v = region.local(x, z)
        if v + CENTER < HANDOFF - 3:
            dx, dz = region.origin
            return None, dx, dz
    elif region is None:
        for route in ROUTES:
            u, d = route.local(x, z - route.shift)
            if abs(u) <= ROAD_HALF and HANDOFF < d <= 139:
                dx, dz = route.origin
                return route, -dx, -dz
    return None
