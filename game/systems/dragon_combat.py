"""Mounted attacks use the same flame stream and claw rig as pit dragons."""

from dataclasses import dataclass
from functools import partial
from itertools import chain
from math import ceil, cos, pi, radians, sin

from ursina import Vec3

from game.core.audio import play
from game.entities.wyvern import Wyvern
from game.entities.wyvern_style import VEGAAR_SCALE
from game.systems.dragon_reactions import (
    Threat,
    claw_offset,
    claw_trail,
    talon_offset,
    talon_trail,
    update_bounds,
)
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
RETALIATION_RANGE = 24
CLAW_REACH = 3
CLAW_TIME = 0.62


def clip(level, start, line, on_hit=None, *, ignore=None):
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
        if level.collisions.projectile_blocked(*p, ignore=ignore) or any(
            low <= p.y <= high and abs(step.x - a) <= w and abs(step.z - c) <= d
            for a, c, w, d, low, high in rocks
        ):
            if on_hit:
                for item in level.collisions.moving:
                    if item.enabled and level.collisions.contains(item, p):
                        on_hit(item)
                        break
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
        self.counters = {}

    def disengage(self, dragon):
        del self.counters[dragon]
        dragon.chest.z = 0
        for bit in (*dragon.fire, *dragon.embers):
            bit.enabled = False

    def counterattack(self, g, dt):
        body = g.player.body
        for dragon, threat in list(self.counters.items()):
            if (
                dragon not in g.level.collisions.moving
                or not dragon.enabled
                or not dragon.hp
                or (body.position - dragon.position).length_squared()
                > RETALIATION_RANGE**2
            ):
                self.disengage(dragon)
                continue

            trace = partial(clip, g.level, ignore=dragon)

            if threat.tick(body, dt, counterfire=trace):
                g.combat.damage.hurt_rider(threat.fire_damage(dt))
            update_bounds(dragon)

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
            for foot in self.dragon.feet:
                foot.retract()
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
        burning = g.combat.damage.burning

        def react(item):
            if item is d:
                return
            if isinstance(item, Wyvern):
                if item.hp and item not in self.counters:
                    play("roar", item.position, rate=0.92)
                    item.fire_recoil = 1.2
                    self.counters[item] = Threat(item)
            else:
                burning.frighten(item)

        # A perched dragon can put its snout beyond a thin wall.
        origin = d.position + Vec3(0, 1, 0)
        if not g.combat.ai.clear_line(origin, mouth):
            g.combat.damage.burning.ignite(
                origin + clip(g.level, origin, mouth - origin, react)
            )
            return
        heading = radians(d.rotation_y + yaw)
        slope = radians(pitch)
        ray = Vec3(sin(heading) * cos(slope), -sin(slope), cos(heading) * cos(slope))
        line = clip(g.level, mouth, ray * FIRE_REACH, react)
        if line.length_squared() < (FIRE_REACH - 0.001) ** 2:
            g.combat.damage.burning.ignite(mouth + line)
        self.jet.elapsed = ride.time
        self.jet.flame(mouth + line, 1, extend=False)
        if (
            g.quest.event == "dragon:fire"
            and g.level is g.city
            and self.jet.touches(g.tutorial.dummy, mouth, line)
            and g.combat.ai.clear_line(mouth, g.tutorial.dummy.position + Vec3(0, 1, 0))
        ):
            g.quest.emit("dragon:fire")
        world = g.level.collisions
        for actor in chain(g.combat.actors, world.residents, world.courtiers):
            if not actor.enabled or not getattr(actor, "hp", 1):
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
            if actor is g.combat.encounter.trainer or actor not in g.combat.actors:
                burning.frighten(actor)
                continue
            if actor not in self.burn:
                g.combat.damage.push(actor, ray, 0.7)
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
        if flying:
            for foot in d.feet:
                if self.swipe:
                    foot.strike(talon_offset(phase, foot.side))
                else:
                    foot.retract()
            talon_trail(d, phase)
        else:
            wing = d.wings[int(self.side > 0)]
            extent = CLAW_REACH / d.scale_x
            wing.rake(claw_offset(phase, self.side, extent))
            claw_trail(d, phase, self.side, extent)
        sweep = sin(pi * phase)
        d.neck.rotation_x += 16 * sweep
        d.jaw.rotation_x += 20 * sweep
        if self.swipe <= CLAW_TIME * 0.46 < before:
            reach = max(CLAW_REACH, 4.5 * d.scale_x)
            origin = d.position + Vec3(0, 0.65, 0)
            event = "talons" if flying else "dragon:claw"
            dummy = g.tutorial.dummy
            targets = g.combat.actors
            if g.quest.event == event and g.level is g.city:
                targets = chain((dummy,), targets)
            for actor in targets:
                if actor is not dummy and (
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
                    if actor is dummy:
                        g.quest.emit(event)
                    else:
                        g.combat.damage.damage_enemy(actor, d.stats.claw)
