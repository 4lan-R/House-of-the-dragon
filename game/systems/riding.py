"""The mounted dragon owns movement while the hero is in the saddle."""

from math import cos, floor, radians, sin

from ursina import Vec3

from game.entities.character.defeat import ease
from game.systems.dragon_combat import DragonCombat
from game.systems.dragon_reactions import turn, update_bounds
from game.systems.projectiles import clear_arrows
from game.ui.location import update_location
from game.world import dragon_pit, dragonstone, kings_landing, lower_ward
from game.world.frontier import BOUNDS, ROCKS, absolute


def approach(value, target, step):
    return value + max(-step, min(step, target - value))


def airspace(level, x, z):
    x, z = absolute(level.district, x, z)
    l, s, r, n = BOUNDS
    return l <= x <= r and s <= z <= n


def flight_floor(level, x, z):
    a, c = absolute(level.district, x, z)
    top = obstacle_top(level.collisions, x, z)
    for u, y, v, w, h, d, _ in ROCKS:
        if abs(a - u) < w / 2 + 1 and abs(c - v) < d / 2 + 1:
            top = max(top, y + h)
    return top


def obstacle_top(world, x, z):
    top = world.ground(x, z) or 0
    for i in range(floor(x - 1), floor(x + 1) + 1):
        for j in range(floor(z - 1), floor(z + 1) + 1):
            for left, right, back, front, _, height in world.cells.get((i, j), ()):
                if left - 1 < x < right + 1 and back - 1 < z < front + 1:
                    top = max(top, height)
    if world.gate:
        (a, b), (_, h), (c, d) = world.gate.hitbox
        if a - 1 < x < b + 1 and c - 1 < z < d + 1:
            top = max(top, h)
    for item in world.moving:
        if item.enabled and abs(item.x - x) < 10:
            for (a, b), (_, h), (c, d) in item.boxes:
                if a - 1 < x < b + 1 and c - 1 < z < d + 1:
                    top = max(top, h)
    return top


class Riding:
    def __init__(self, city):
        self.home = self.level = city
        self.dragon = city.school.player_dragon
        self.bar = next(b for b in city.bars if b.npc is self.dragon)
        self.ceiling = self.flight_ceiling(city)
        self.active = False
        self.attacks = DragonCombat(self.dragon)
        self.energy = self.dragon.stats.stamina
        self.tired = False

    @staticmethod
    def flight_ceiling(level):
        buildings = [
            bounds[1][1]
            for item, bounds in level.obstacles
            if item.name in ("tower", "roof", "house", "cottage")
        ]
        # Leave enough space to clear the tallest tower and its flag.
        return 2 + max(buildings, default=30)

    def transfer(self, level):
        if level is self.level:
            return
        d = self.dragon
        self.level.collisions.moving.remove(d)
        self.level.obstacles[:] = [
            (item, box) for item, box in self.level.obstacles if item is not d
        ]
        self.level.bars.remove(self.bar)
        d.parent = self.bar.anchor.parent = level.world
        level.collisions.moving.append(d)
        level.obstacles.append((d, d.hitbox))
        level.bars.append(self.bar)
        self.level = level
        self.ceiling = self.flight_ceiling(level)

    def reset(self):
        d = self.dragon
        if not d.away:
            return
        self.transfer(self.home)
        self.active = d.away = d.saddle.enabled = False
        self.attacks = DragonCombat(self.dragon)
        self.energy = self.dragon.stats.stamina
        self.tired = False
        self.home.school.greeting.reset()
        d.rotation = (0, d.facing * 90, 0)
        d.reset_idle()
        d.flying_pose(0, 0, 0, 0)
        update_bounds(d)

    def in_reach(self, g):
        return (
            self.level is g.level
            and (g.player.body.position - self.dragon.position).length() <= 3.65
        )

    def mount(self, g):
        d = self.dragon
        body = g.player.body
        school = g.level.school
        if (
            not self.in_reach(g)
            or (school and school.provoked is d)
            or not d.hp
            or g.combat.encounter.active
            or (school and (school.cue is not None or school.threat or school.rages))
        ):
            return False
        if not d.away:
            position = d.position
            school.greeting.reset()
            d.position = position
        self.fire_view = 0
        self.active = d.away = d.saddle.enabled = True
        self.bar.anchor.enabled = False
        d.reset_idle()
        d.boxes = d.walk_boxes = []
        self.phase = "perched"
        self.gliding = False
        self.time = self.speed = self.bank = self.spread = self.warning = 0
        self.start = body.position
        self.mount_side = 1 if (self.start - d.position).dot(d.right) >= 0 else -1
        self.weapon = g.weapons.equipped
        self.zoom = g.view.zoom
        g.view.aiming = False
        g.view.pitch = 21
        g.view.yaw = d.rotation_y
        g.player.speed_y = 0
        g.weapons.equip("")
        g.weapons.bolt.enabled = False
        clear_arrows(g.weapons.arrows)
        g.set_target(None)
        g.motions[0].reset()
        g.hud.reset_dialogue()
        g.hud.last_weapon = None
        return True

    def exit_point(self):
        d = self.dragon
        world = self.level.collisions
        radius = 2.55
        for offset in (
            90,
            -90,
            135,
            -135,
            45,
            -45,
            180,
            0,
            *(axis - d.rotation_y for axis in (0, 90, 180, 270)),
        ):
            angle = radians(d.rotation_y + offset)
            x, z = d.x + radius * sin(angle), d.z + radius * cos(angle)
            support, _ = world.clearance(x, z, d.y)
            if abs(support - d.y) < 0.95 and world.walkable(x, z, support, ignore=d):
                return Vec3(x, support, z)

    def rooftop(self):
        """Guide a landing over a pitched roof to its broad, level ridge."""
        d = self.dragon
        world = self.level.collisions
        for item, ((west, east), _, (south, north)) in self.level.obstacles:
            if item.name not in ("roof", "house", "cottage") or not (
                west <= d.x <= east and south <= d.z <= north
            ):
                continue
            # Exclude chimneys, trim and flagpoles from potential supports.
            (left, right), (_, y), (back, front) = max(
                (
                    box
                    for box in item.boxes
                    if box[0][1] - box[0][0] >= 3 and box[2][1] - box[2][0] >= 3
                ),
                key=lambda box: box[1][1],
            )
            x = max(left + 1.4, min(right - 1.4, d.x))
            z = max(back + 1.4, min(front - 1.4, d.z))
            cx, cz = (left + right) / 2, (back + front) / 2
            # Try the closest perch, then offset along the ridge to avoid the chimney.
            dx, dz = (0.55, 0) if right - left > front - back else (0, 0.55)
            for u, v in ((x, z), (cx, cz), (cx - dx, cz - dz), (cx + dx, cz + dz)):
                if (
                    y < d.y
                    and obstacle_top(world, u, v) <= y + 0.001
                    and all(
                        world.walkable(u + i, v + j, y, ignore=d)
                        for i in (-1, 0, 1)
                        for j in (-1, 0, 1)
                    )
                ):
                    return Vec3(u, y, v)

    def landing_height(self, offset_x=0, offset_z=0):
        d = self.dragon
        world = self.level.collisions
        a, b = d.x + offset_x, d.z + offset_z
        y = world.ground(a, b)
        if y is None or obstacle_top(world, a, b) > y + 0.01:
            return None
        for dx in (-1.3, 0, 1.3):
            for dz in (-1.3, 0, 1.3):
                x, z = a + dx, b + dz
                if world.ground(x, z) != y or not world.walkable(x, z, y, ignore=d):
                    return None
        return y

    def ground_landing(self):
        d = self.dragon
        y = self.landing_height()
        if y is not None:
            return Vec3(d.x, y, d.z)
        # Ease away from a lip without pulling the rider onto a different tier.
        height = (
            dragonstone.elevation(d.x, d.z)
            if self.level.district is kings_landing
            else None
        )
        if height is None:
            return None
        for radius in (1, 2):
            for i, j in (
                (1, 0),
                (-1, 0),
                (0, 1),
                (0, -1),
                (1, 1),
                (-1, 1),
                (1, -1),
                (-1, -1),
            ):
                dx, dz = radius * i, radius * j
                if self.landing_height(dx, dz) == height:
                    return Vec3(d.x + dx, height, d.z + dz)
        return None

    def input(self, g, key):
        d = self.dragon
        if key in ("x", "x up", "z"):
            self.attacks.input(self, key)
        elif key == "space" and self.phase == "perched":
            if obstacle_top(self.level.collisions, d.x, d.z) > d.y + 0.01:
                self.warning = 1.5
                return
            self.speed = 0
            d.reset_idle()
            self.phase = "launch"
            self.target = min(self.ceiling, d.y + 12)
            self.launch_floor = d.y
        elif key == "f" and self.phase == "air":
            self.destination = self.rooftop()
            if self.destination is None:
                self.destination = self.ground_landing()
            if self.destination is None:
                self.warning = 1.5
                return
            self.phase = "landing"
            self.target = self.destination.y
            self.speed = self.warning = 0
        elif key == "e" and self.phase == "perched":
            point = self.exit_point()
            if point is None:
                self.warning = 1.5
                return
            self.active = False
            self.attacks.stop()
            for attacker in list(self.attacks.counters):
                self.attacks.disengage(attacker)
            self.attacks.swipe = 0
            d.slash.enabled = False
            d.reset_idle()
            d.flying_pose(0, 0, 0, 0)
            update_bounds(d)
            origin = g.player.body.position
            g.player.body.position = point
            g.player.body.rotation = (0, d.rotation_y, 0)
            g.weapons.equip(self.weapon)
            g.view.aiming = g.weapons.bow.enabled
            g.view.zoom = self.zoom
            g.motions[0].reset()
            g.motions[0].change_seat(origin, False, dragon=True)
            g.set_target(None)
            update_location(g, point)
            g.view.follow(point, 0)

    def can_walk(self, x, z):
        d = self.dragon
        world = self.level.collisions
        # Keep the planted wings and hind feet on the same surface.
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                u, v = x + dx, z + dz
                support, ceiling = world.clearance(u, v, d.y)
                if abs(support - d.y) > 0.01 or ceiling < d.y + 1.25:
                    return False
                if not world.walkable(u, v, d.y, ignore=d):
                    return False
        return True

    def walk(self, g, c, dt):
        d = self.dragon
        if self.level.gate:
            self.level.gate.tick(d, dt)
        g.view.yaw = (g.view.yaw + c.right * 100 * d.handling.turn * dt) % 360
        if c.forward or c.right or self.attacks.firing:
            turn(d, g.view.yaw, dt * 0.65)
        target = c.forward * d.handling.speed * (2.2 if c.forward < 0 else 4)
        self.speed = approach(self.speed, target, dt * 14 * d.handling.speed)
        distance = self.speed * dt
        if not distance:
            return
        angle = radians(d.rotation_y)
        x, z = d.x + distance * sin(angle), d.z + distance * cos(angle)
        if self.can_walk(x, z):
            d.x, d.z = x, z
        else:
            self.speed = 0

    def fly(self, g, c, dt):
        d = self.dragon
        g.view.yaw += c.right * 92 * d.handling.turn * dt
        error = (g.view.yaw - d.rotation_y + 180) % 360 - 180
        turn(d, g.view.yaw, dt * 0.55)
        self.bank = approach(
            self.bank,
            max(-24, min(24, error * 1.6 + c.right * 17)),
            95 * dt * d.handling.turn,
        )
        boost = self.boosting
        target = d.handling.speed * (27 if boost else 15) if c.forward > 0 else 0
        self.speed = approach(
            self.speed, target, dt * d.handling.speed * (42 if c.forward < 0 else 18)
        )
        low = flight_floor(self.level, d.x, d.z) + 2
        d.y = max(
            low,
            min(
                self.ceiling,
                d.y + dt * 9 * d.handling.speed * (int(c.ascend) - int(c.descend)),
            ),
        )
        angle = radians(d.rotation_y)
        x, z = d.x + self.speed * dt * sin(angle), d.z + self.speed * dt * cos(angle)
        if (
            airspace(self.level, x, z)
            and flight_floor(self.level, x, z) + 2 <= d.y + 0.001
        ):
            d.x, d.z = x, z
        else:
            self.speed = 0

    def idle(self, dt):
        self.time += dt
        self.attacks.recover(self, dt)
        self.dragon.pose(self.time, None, 0, dt)
        update_bounds(self.dragon)

    def tick(self, g, c, dt, elapsed):
        d = self.dragon
        self.time += dt
        self.warning = max(0, self.warning - dt)
        g.view.look(c.look_x, c.look_y, dt)
        if self.phase == "perched" and c.ascend:
            self.input(g, "space")
        self.boosting = (
            self.phase == "air"
            and c.running
            and c.forward > 0
            and self.energy > 0
            and not self.tired
        )
        self.attacks.recover(self, dt, self.boosting)
        if self.attacks.firing and d.handling.turn >= 1:
            # Only light dragons can immediately follow a wide change in aim.
            delta = (g.view.yaw - d.rotation_y + 180) % 360 - 180
            d.rotation_y += delta - max(-55, min(55, delta))
        if self.phase == "air":
            self.fly(g, c, dt)
        else:
            self.bank = approach(self.bank, 0, 90 * dt)
            if self.phase == "perched":
                self.walk(g, c, dt)
            elif self.phase == "landing" and (
                d.x != self.destination.x or d.z != self.destination.z
            ):
                d.x = approach(d.x, self.destination.x, 6 * dt)
                d.z = approach(d.z, self.destination.z, 6 * dt)
            elif self.phase in ("launch", "landing"):
                lift = d.handling.lift if self.phase == "launch" else 1
                d.y = approach(
                    d.y, self.target, dt * lift * min(10, 3 + abs(d.y - self.target))
                )
                if abs(d.y - self.target) < 0.001:
                    self.phase = "air" if self.phase == "launch" else "perched"
        if g.cross_trail(d):
            self.transfer(g.level)
            d.position = g.player.body.position
        if self.level.weather:
            self.level.weather.tick(d, dt)

        height = d.y - (self.level.collisions.ground(d.x, d.z) or 0)
        if self.phase == "perched":
            height = 0
        elif self.phase == "landing":
            height = d.y - self.target
        elif self.phase == "launch":
            height = d.y - self.launch_floor
        self.spread = approach(self.spread, min(1, max(0, height * 0.6)), dt * 3)
        self.gliding = (
            self.phase == "air"
            and self.speed > 12 * d.handling.speed
            and not c.ascend
            and not c.running
        )
        beat = 0.14 if self.gliding else 1
        d.pose(self.time, -1, 0, dt, flight=self.spread)
        d.flying_pose(self.time, self.spread, beat, self.bank)
        if self.phase == "perched":
            d.step(self.speed * dt, dt)
        # Movement uses capped steps, but a slow frame must not extend a burst.
        self.attacks.tick(g, self, elapsed if self.attacks.firing else dt)
        body = g.player.body
        seat = d.chest.world_position + d.up.normalized() * 0.16
        progress = min(1, self.time / 0.65)
        t = ease(progress)
        body.position = (
            self.start * (1 - t) + seat * t + Vec3(0, 0.45 * sin(t * 3.14159), 0)
        )
        body.rotation = (0, d.rotation_y, self.bank)
        body.model.setHpr(0, 0, 0)
        for side, arm, leg in (
            (-1, body.left_arm, body.left_leg),
            (1, body.right_arm, body.right_leg),
        ):
            arm.model.setP(48 * t)
            leg.model.setPos(side * 0.31 * t, 0.12 * t, 0.08 * t)
            leg.model.setHpr(0, 30 * t, side * 18 * t)
        if progress < 1:
            g.motions[0].swing_leg(
                progress, self.mount_side, 0, t, sin(progress * 3.14159), True
            )
        g.view.zoom = 8 + self.spread * 3 + self.speed * 0.095
        flying = self.phase == "air"
        # Show the muzzle beside the rider and linger briefly on the impact.
        opening = self.attacks.firing or self.attacks.fire_delay > 4.55
        self.fire_view = approach(
            self.fire_view, float(opening), dt * (5 if opening else 2)
        )
        yaw = radians(g.view.yaw)
        focus = (
            body.position + Vec3(2.3 * cos(yaw), 0.85, -2.3 * sin(yaw)) * self.fire_view
        )
        g.view.follow(focus, dt, flying=flying)
        g.minimap.refresh(g.level, body, dt, flying=self.phase == "air")
        label = "NO CLEAR LANDING" if self.warning else self.phase.upper()
        if self.phase == "perched":
            if self.warning:
                label = "NEED MORE SPACE"
            elif self.speed:
                label = "WALKING"
        if self.level.district and not self.level.region:
            region = (
                dragon_pit
                if dragon_pit.contains(d.x, d.z)
                else (
                    lower_ward
                    if max(abs(d.x), abs(d.z)) > lower_ward.WALL
                    and not kings_landing.on_ramparts(d)
                    else kings_landing
                )
            )
            if dragonstone.elevation(d.x, d.z) is not None:
                region = dragonstone
            if g.hud.label.text != region.NAME.upper():
                g.hud.label.text = region.NAME.upper()
        if self.phase == "air" and not self.warning:
            label = f"ALT {round(height)}    SPEED {round(self.speed)}"
        g.hud.location(label)
        fire = (
            "FIRE" if not self.attacks.fire_delay else f"{self.attacks.fire_delay:.1f}s"
        )
        claw = (
            "CLAW" if not self.attacks.claw_delay else f"{self.attacks.claw_delay:.1f}s"
        )
        stats = f"X  {fire}     Z  {claw}"
        if g.hud.loadout.text != stats:
            g.hud.loadout.text = stats
