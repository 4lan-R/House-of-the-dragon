"""Regional HUD labels and nearby road directions."""

from itertools import pairwise
from math import cos, radians

from game.entities.resident import nearby_merchant
from game.entities.river_houses import nearby_title
from game.systems.horseback import nearest
from game.world import (
    dragon_pit,
    dragonstone,
    far_north,
    forest_trail,
    kings_landing,
    lower_ward,
    north_road,
    northlands,
    reach,
    riverlands,
    southern,
    winter_village,
    winterfell,
)
from game.world.frontier import at_camp
from game.world.regions import ROUTES
from game.world.wilderness import landmark_name


def update_location(game, position):
    if (
        game.player.body.mount
        and game.player.body.mount.prompt > 0
        and not game.combat.encounter.active
    ):
        game.hud.location("E   /   DISMOUNT")
        return
    if not game.player.body.mount and (horse := nearest(game)):
        game.hud.location(f"E   /   MOUNT {horse.coat.name} {horse.breed.name}".upper())
        return
    if game.level.region:
        if game.in_training_ground():
            game.hud.location("TRAINING ARENA   /   " + game.trainer.title.upper())
            return
        label = None
        if game.level.region in ROUTES:
            u, v = game.level.region.local(position.x, position.z)
            if hasattr(game.level.region.castle, "location"):
                label = game.level.region.castle.location(u, v)
            if not label and v < -25:
                label = (
                    game.level.region.NAME.upper()
                    + "   /   RETURN ROAD TO KING'S LANDING"
                )
        if game.level.region is winterfell:
            label = (
                "GREAT HALL   /   HOUSE FROST"
                if game.level.court.inside(position)
                else winter_village.location(position.x, position.z)
            )
        if game.level.region is winterfell and position.z < -60:
            if position.z > north_road.BEND + 6:
                label = "WINTERFELL NORTH   /   KING'S LANDING SOUTH"
            elif position.x > 7:
                label = "WINTERFELL WEST   /   KING'S LANDING EAST"
            else:
                label = "WINTERFELL NORTH   /   KING'S LANDING EAST"
        if game.level.region is winterfell:
            label = (
                far_north.location(position.x, position.z)
                or northlands.location(position.x, position.z)
                or label
            )
        game.hud.location(label)
        return
    city = game.level.district
    facing = cos(radians(game.view.yaw))
    if city and dragonstone.elevation(position.x, position.z) is not None:
        game.hud.label.text = dragonstone.NAME.upper()
        school = game.level.school
        elder = school.elder
        if school.threat and school.threat.dragon is elder:
            game.hud.location("VEGAAR   /   HOSTILE")
        elif elder.hp and not elder.away and (position - elder.position).length() <= 8:
            game.hud.location("VEGAAR   /   SLEEPING")
        else:
            game.hud.location(None)
        return
    if city and nearby_merchant(position, game.level.collisions.residents):
        game.hud.location("TRAVELLING MERCHANT   /   E   REFILL ARROWS")
        return
    if city and (
        label := nearby_title(position.x, position.z)
        or riverlands.location(position.x, position.z)
        or reach.location(position.x, position.z)
        or southern.location(position.x, position.z)
    ):
        game.hud.location(label)
        return
    if city and (label := landmark_name(position.x, position.z)):
        game.hud.location(label)
        return
    if city and (camp := at_camp(position.x, position.z)):
        game.hud.location(camp.upper() + "   /   E   REFILL ARROWS")
        return
    if city and dragon_pit.contains(position.x, position.z):
        if game.hud.label.text != dragon_pit.NAME.upper():
            game.hud.label.text = dragon_pit.NAME.upper()
        game.hud.location(game.level.school.status(game.player.body))
        return
    if city:
        outside = max(
            abs(position.x), abs(position.z)
        ) > lower_ward.WALL and not kings_landing.on_ramparts(position)
        name = lower_ward.NAME if outside else kings_landing.NAME
        if game.hud.label.text != name.upper():
            game.hud.label.text = name.upper()

    if city:
        for route in ROUTES:
            path = (*route.approach_path, route.origin)
            for (x, z), (a, c) in reversed(list(pairwise(path))):
                if (
                    min(x, a) - 5 <= position.x <= max(x, a) + 5
                    and min(z, c) - 5 <= position.z <= max(z, c) + 5
                ):
                    direction = (
                        ("EAST" if a > x else "WEST")
                        if a != x
                        else ("NORTH" if c > z else "SOUTH")
                    )
                    game.hud.location(
                        route.NAME.upper() + "   /   " + direction + " ROAD"
                    )
                    return
    distance = position.z - forest_trail.start(city)
    if city and abs(position.z - north_road.FORK) < 6 and position.x < 8:
        game.hud.location(
            "WINTERFELL WEST   /   TRAINING PIT NORTH"
            if position.x > -9
            else "WINTERFELL WEST   /   KING'S LANDING EAST"
        )
    elif -11 < distance < forest_trail.LENGTH + 9 and abs(position.x) < 13:
        target = "TRAINING PIT" if facing >= 0 else "LOWER WARD"
        game.hud.location("FOREST TRAIL   /   " + target)
    elif city and position.x > 76 and abs(position.z) < 6:
        game.hud.location("DRAGON PIT")
    elif city:
        dz = game.level.gate.z - position.z
        target = lower_ward.NAME if dz > 0 else kings_landing.NAME
        nearby = abs(position.x) < 6 and abs(dz) < 12 and dz * facing > 0
        game.hud.location(target.upper() if nearby else None)
    else:
        game.hud.location("TRAINING PIT" if game.in_training_ground() else None)
