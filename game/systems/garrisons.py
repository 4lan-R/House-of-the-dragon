"""Choose clear patrol lanes near the configured garrison posts."""

from game.entities.guards import Guard
from game.world import kings_landing, riverlands, standards, winterfell
from game.world.factions import MAINLAND, REGIONAL, STRENGTH, ZONES
from game.world.frontier import ROCKS, absolute, arena_ground


def open_lane(world, x, z, covered):
    if world.ground(x, z) != 0:
        return False
    floor, headroom = world.clearance(x, z, 0)
    return floor == 0 and (headroom > 1.5 if covered else headroom == float("inf"))


OFFSETS = sorted(
    ((x, z) for x in range(-19, 20) for z in range(-19, 20)),
    key=lambda p: p[0] ** 2 + p[1] ** 2,
)


def posts(level):
    district = level.district
    city = district is kings_landing
    world = level.collisions
    fixed = [(n.x, n.z, 2.5) for n in (*world.residents, *world.horses)]
    fixed.extend((n.standing_x, n.standing_z, 2.5) for n in world.courtiers)
    fixed.extend((n.x, n.z, 3) for n in level.guards)
    fixed.extend((n.x, n.z, 3) for n in level.trainees)
    if not city:
        fixed.append((district.SPAWN[0], district.SPAWN[2], 4))
    sites = riverlands.SITES | standards.SITES
    for site, house in (
        MAINLAND if city else {district.NAME: REGIONAL[district.NAME]}
    ).items():
        cx, cz = sites[site] if city else (0, 0)
        counts = STRENGTH[house]
        for role, count, anchors in zip(
            ("mounted", "archer", "infantry"), reversed(counts), ZONES[house]
        ):
            mounted = role == "mounted"
            gap = 4.5 if mounted else 3.0 if house == "Gilt" else 3.4
            for i in range(count):
                a, c = (anchors or ZONES[house][-1])[
                    (i // 2) % len(anchors or ZONES[house][-1])
                ]
                side = 1 if i % 2 else -1
                for dx, dz in OFFSETS:
                    u, v = side * a + dx, c + dz
                    if abs(u) < 2.6 or (city and abs(v) < 2.5):
                        continue
                    if (
                        house == "Greyjoy"
                        and abs(u) > 16
                        and abs(u - 48) > 11
                        and abs(u + 40) > 10
                    ):
                        continue
                    if house == "Greyjoy" and abs(u) > 16 and abs(v) < 2.7:
                        continue
                    if city or district is winterfell:
                        x, z = cx + u, cz + v
                    else:
                        x, z = district.xy(u, v)
                    if not city and arena_ground(district, x, z):
                        continue
                    if any(
                        (x - p) ** 2 + (z - q) ** 2 < max(gap, r) ** 2
                        for p, q, r in fixed
                    ):
                        continue
                    if world.ground(x, z) != 0:
                        continue
                    gx, gz = absolute(district, x, z)
                    if any(
                        abs(gx - p) < w / 2 + 1 and abs(gz - q) < d / 2 + 2
                        for p, y, q, w, h, d, t in ROCKS
                        if not y
                    ):
                        continue
                    span = 0.55 if house == "Greyjoy" else 1 if mounted else 1.25
                    reach = span + (1.25 if mounted else 0.55)
                    if not all(
                        open_lane(
                            world,
                            x + sx,
                            z + sz,
                            house == "Gilt"
                            and v >= -13
                            and abs(u) <= 6
                            and not mounted,
                        )
                        for sz in (0, -reach, reach, -span, span)
                        for sx in (0, -0.38, 0.38)
                    ):
                        continue
                    if not world.walkable(x, z, 0):
                        continue
                    fixed.append((x, z, gap))
                    yield house, role, i, x, z, span
                    break
                else:
                    raise ValueError(
                        f"No clear post for {house} {role} {i} near {a * side, c}"
                    )


def muster(level):
    city = level.district is kings_landing
    for house, role, i, x, z, span in posts(level):
        weapon = "sword"
        if role == "infantry" and i % 3 != 2:
            weapon = {"Martell": "spear", "Greyjoy": "axe"}.get(house, "sword")
        guard = Guard(
            level.world if city else level.scenery,
            i,
            x,
            z,
            level.spec.surface,
            outfit=house.lower() if city else level.district.UNIFORM,
            city=level.district.NAME,
            archer=role == "archer",
            knight=role == "mounted",
            shield=house == "Strong" and role == "infantry" and i % 2 == 0,
            weapon=weapon,
        )
        guard.faction = house
        guard.house = "HOUSE " + house.upper()
        guard.patrol_span = span
        if house == "Martell" and role == "infantry" and weapon == "sword":
            guard.agility = 1.2
        yield guard
