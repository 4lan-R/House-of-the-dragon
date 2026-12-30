"""Mounted attacks use the same flame stream and claw rig as pit dragons."""

from dataclasses import dataclass
from math import ceil, cos, pi, radians, sin

from ursina import Vec3

from game.core.audio import play
from game.entities.wyvern_style import VEGAAR_SCALE
from game.systems.dragon_reactions import Threat, claw_offset, claw_trail
from game.world.frontier import ROCKS, absolute


@dataclass(frozen=True)
class DragonStats:
    health: int
    stamina: int
    fire_dps: int
    burst: float
    claw: int


STATS = {
    "Valerion": DragonStats(125, 100, 25, 2, 30),
    "Solflare": DragonStats(150, 120, 30, 3, 35),
    "Zyrax": DragonStats(225, 150, 40, 4, 45),
    "Karaxes": DragonStats(300, 180, 50, 5, 60),
    "Melys": DragonStats(400, 220, 65, 6, 80),
}

STATS["Sheepsteeler"] = STATS["Zyrax"]
STATS["Vegaar"] = DragonStats(
    health=STATS["Melys"].health * VEGAAR_SCALE,
    stamina=240,
    fire_dps=STATS["Melys"].fire_dps * VEGAAR_SCALE,
    burst=6,
    claw=STATS["Melys"].claw * VEGAAR_SCALE,
)

FIRE_COST = 20
FIRE_REACH = 15
CLAW_REACH = 3
CLAW_TIME = 0.62


def clip(level, start, line):
    """Stop at terrain, streamed mountains, gates and solid props."""
    x, z = absolute(level.district, start.x, start.z)
    radius = line.length()
    rocks = [
        (u - x, v - z, w / 2, d / 2, y, y + h)
        for u, y, v, w, h, d, _ in ROCKS
        if abs(x - u) <= radius + w / 2 and abs(z - v) <= radius + d / 2
    ]
    steps = max(1, ceil(radius / 0.1))
    for i in range(1, steps + 1):
        step = line * (i / steps)
        p = start + step
        if level.collisions.projectile_blocked(*p) or any(
            low <= p.y <= high and abs(step.x - a) <= w and abs(step.z - c) <= d
            for a, c, w, d, low, high in rocks
        ):
            return line * ((i - 1) / steps)
    return line


class DragonCombat:
    def __init__(self, dragon):
        self.dragon = dragon
        self.jet = Threat(dragon)
        self.fire_time = 0
        self.firing = False
        self.fire_delay = self.claw_delay = self.rest = 0
        self.swipe = 0
        self.side = 1
        self.burn = {}

    def stop(self):
        if self.firing:
            self.fire_delay = 5
        self.firing = False
        self.fire_time = 0
        self.burn.clear()
        for bit in (*self.dragon.fire, *self.dragon.embers):
            bit.enabled = False

    def input(self, ride, key):
        if key == "x up":
            self.stop()
        elif ride.phase in ("perched", "air"):
            if (
                key == "x"
                and not self.fire_delay
                and not self.swipe
                and ride.energy > 0
            ):
                self.firing = True
            elif (
                key == "z"
                and not self.claw_delay
                and not self.firing
                and ride.energy >= 10
            ):
                ride.energy -= 10
                self.side *= -1
                self.swipe = CLAW_TIME
                self.claw_delay = 1
                self.rest = 3
                play("swing", self.dragon.position, rate=0.75)

    def recover(self, ride, dt, boost=False):
        self.fire_delay = max(0, self.fire_delay - dt)
        self.claw_delay = max(0, self.claw_delay - dt)
        recovery_time = max(0, dt - self.rest)
        self.rest = max(0, self.rest - dt)
        if boost:
            ride.energy = max(0, ride.energy - 20 * dt)
        elif not self.rest and not self.firing:
            ride.energy = min(
                self.dragon.stats.stamina, ride.energy + 10 * recovery_time
            )
        if ride.energy <= 0 or ride.energy >= 30:
            ride.tired = ride.energy <= 0

    def tick(self, g, ride, dt):
        if ride.phase not in ("perched", "air"):
            self.stop()
            self.swipe = 0
            self.dragon.slash.y = 0
            return
        if self.firing:
            duration = min(
                dt, ride.energy / FIRE_COST, self.dragon.stats.burst - self.fire_time
            )
            if duration > 0:
                self.rest = 3
                self.fire_time += duration
                ride.energy = max(0, ride.energy - FIRE_COST * duration)
                self.breathe(g, ride, duration)
            if self.fire_time >= self.dragon.stats.burst - 1e-7 or ride.energy < 1e-7:
                self.stop()
        elif self.swipe:
            self.rake(g, ride, dt)

    def breathe(self, g, ride, dt):
        d = self.dragon
        # Ground camera looks down over the rider even when aiming straight ahead.
        pitch = g.view.pitch if ride.phase == "air" else g.view.pitch - 18
        yaw = max(-65, min(65, (g.view.yaw - d.rotation_y + 180) % 360 - 180))
        d.neck.rotation = (pitch * 0.42, yaw * 0.45, 0)
        d.head.rotation = (pitch * 0.58, yaw * 0.55, 0)
        d.jaw.rotation_x = 34
        mouth = self.jet.mouth()
        # A perched dragon can put its snout beyond a thin wall.
        origin = d.position + Vec3(0, 1, 0)
        if not g.combat.ai.clear_line(origin, mouth):
            g.combat.damage.burning.ignite(
                origin + clip(g.level, origin, mouth - origin)
            )
            return
        heading = radians(d.rotation_y + yaw)
        slope = radians(pitch)
        ray = Vec3(sin(heading) * cos(slope), -sin(slope), cos(heading) * cos(slope))
        line = clip(g.level, mouth, ray * FIRE_REACH)
        if line.length_squared() < (FIRE_REACH - 0.001) ** 2:
            g.combat.damage.burning.ignite(mouth + line)
        self.jet.elapsed = ride.time
        self.jet.flame(mouth + line, 1, extend=False)
        for actor in g.combat.actors:
            if not actor.enabled or not actor.hp or actor is g.combat.encounter.trainer:
                continue
            if (
                abs(actor.x - mouth.x) > FIRE_REACH + 2
                or abs(actor.z - mouth.z) > FIRE_REACH + 2
            ):
                continue
            if not self.jet.touches(actor, mouth, line):
                continue
            target = actor.position + Vec3(0, 1, 0)
            if not g.combat.ai.clear_line(mouth, target):
                continue
            exposure = self.burn.get(actor, 0) + dt * d.fire_dps
            points = int(exposure + 1e-7)
            self.burn[actor] = exposure - points
            if points:
                g.combat.damage.damage_enemy(actor, points, fire=True)

    def rake(self, g, ride, dt):
        before = self.swipe
        self.swipe = max(0, before - dt)
        phase = 1 - self.swipe / CLAW_TIME
        d = self.dragon
        flying = ride.phase == "air"
        wing = d.wings[int(self.side > 0)]
        extent = CLAW_REACH / d.scale_x
        wing.rake(claw_offset(phase, self.side, extent))
        claw_trail(d, phase, self.side, extent)
        sweep = sin(pi * phase)
        d.neck.rotation_x += 16 * sweep
        d.jaw.rotation_x += 20 * sweep
        if flying:
            for foot in d.feet:
                foot.y -= 3.4 * sweep
                foot.z += 2.8 * sweep
            d.slash.y = -3.5 * sweep
        else:
            d.slash.y = 0
        if self.swipe <= CLAW_TIME * 0.46 < before:
            reach = max(CLAW_REACH, 4.5 * d.scale_x)
            origin = d.position + Vec3(0, 0.65, 0)
            for actor in g.combat.actors:
                if (
                    not actor.enabled
                    or not actor.hp
                    or actor is g.combat.encounter.trainer
                ):
                    continue
                delta = actor.position - d.position
                distance = (delta.x**2 + delta.z**2) ** 0.5
                ahead = delta.dot(d.forward.normalized())
                if flying:
                    close = 0 <= -delta.y <= reach and distance <= max(
                        2.3, 3 * d.scale_x
                    )
                else:
                    close = (
                        abs(delta.y) <= 1.5
                        and distance <= reach
                        and ahead >= 0.35 * distance
                    )
                if close and g.combat.ai.clear_line(
                    origin, actor.position + Vec3(0, 1, 0)
                ):
                    g.combat.damage.damage_enemy(actor, d.stats.claw)
        if not self.swipe:
            d.slash.y = 0
