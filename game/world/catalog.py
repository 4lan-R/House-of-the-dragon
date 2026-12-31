"""World recipes. Geometry and navigation use the same destination key."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from game.world import (
    dragon_pit,
    dragonstone,
    forest_trail,
    hinterland,
    kings_landing,
    lower_ward,
    north_road,
    reach,
    riverlands,
    southern,
    stables,
    standards,
    wilderness,
    winterfell,
)
from game.world.arena import court, standard
from game.world.frontier import arena_floor, arena_ground, causeways
from game.world.geometry import build_landscape
from game.world.regions import REGIONS, ROUTES
from game.world.structures import build_structures
from game.world.vegetation import plant_trees
from game.world.weather import Precipitation


@dataclass(frozen=True)
class WorldSpec:
    floor: Callable
    structures: Callable
    surface: Callable
    limit: int
    sky: str
    fog: tuple
    precipitation: Precipitation | None = None
    shelter: Callable | None = None
    yaw: float = 0


def pit_floor(b, rng):
    build_landscape(b, rng)
    court(b)


def pit_structures(b, finish, rng):
    build_structures(b, finish, rng)
    standard(b, finish)
    plant_trees(b, finish)
    forest_trail.woodland(b, finish, None)


def city_floor(b, rng):
    kings_landing.paving(b)
    lower_ward.paving(b)
    dragon_pit.floor(b)
    forest_trail.floor(b, kings_landing)
    north_road.floor(b, False)
    wilderness.terrain(b)
    hinterland.terrain(b)
    riverlands.terrain(b)
    reach.terrain(b)
    southern.terrain(b)
    dragonstone.terrain(b)
    causeways(b)


def city_structures(b, finish, rng):
    for area in (kings_landing, lower_ward, dragon_pit):
        area.buildings(b, finish)
    stables.shed(kings_landing, b, finish)
    wilderness.landmarks(b, finish)
    hinterland.groves(b, finish)
    riverlands.buildings(b, finish)
    reach.buildings(b, finish)
    southern.buildings(b, finish)
    standards.buildings(b, finish)
    for route in ROUTES:
        route.road(b, finish, city=True)
    forest_trail.woodland(b, finish, kings_landing)
    north_road.scenery(b, finish, False)


def region_floor(region, b, rng):
    region.paving(b)
    if region is winterfell:
        north_road.floor(b, True)
    else:
        stables.platform(region, b)
    arena_floor(region, b)


def region_structures(region, b, finish, rng):
    region.buildings(b, finish)
    stables.shed(region, b, finish)
    if region is winterfell:
        north_road.scenery(b, finish, True)


def region_spec(region):
    return WorldSpec(
        partial(region_floor, region),
        partial(region_structures, region),
        lambda x, z: 0 if arena_ground(region, x, z) else region.ground(x, z),
        north_road.LIMIT if region is winterfell else region.LIMIT,
        region.SKY,
        region.FOG,
        precipitation=region.precipitation,
        shelter=getattr(region, "sheltered", None),
        yaw=getattr(region, "yaw", 0),
    )


WORLDS = {
    None: WorldSpec(
        pit_floor,
        pit_structures,
        forest_trail.surface(None),
        int(abs(forest_trail.start(None))) + 1,
        "ffdfbc",
        (23, 62),
    ),
    kings_landing: WorldSpec(
        city_floor,
        city_structures,
        forest_trail.surface(kings_landing),
        max(hinterland.LIMIT, dragonstone.CENTER[1] + dragonstone.RADII[1] + 10),
        "ffdfbc",
        (39, 85),
    ),
    **{region: region_spec(region) for region in REGIONS},
}
