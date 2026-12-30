"""Staff signals and repeatable, noncombat wyvern drills."""

from dataclasses import replace
from math import atan2, degrees, hypot, pi, sin

from ursina import Entity, Vec3

from game.core.audio import play
from game.entities.character import Character
from game.entities.character.equipment import block
from game.entities.guards import guard_style
from game.entities.wyvern import Wyvern
from game.entities.wyvern_style import (
    BLACK,
    SCARLET,
    STYLES,
    VEGAAR,
    VEGAAR_SCALE,
    Handling,
)
from game.systems.collision import update_hitbox
from game.systems.dragon_combat import STATS
from game.systems.dragon_rage import Rampage
from game.systems.dragon_reactions import (
    FIRE_RANGE,
    Greeting,
    Threat,
    turn,
    update_bounds,
)
from game.world.dragon_pit import CENTERS, CUES, ROOSTS, SIZES, STATIONS, STEPS, tier
from game.world.dragonstone import ELDER_ROOST

DURATION = 3.4


class Keeper(Character):
    def __init__(self, world, i, x, y, z, dragon):
        style = replace(
            guard_style(i),
            skin=("583122", "6a3926", "40251d")[i],
            hair_color=("18121a", "3a241d", "bcb5a7")[i],
            outfit=("ochre", "linen", "sage")[i],
            eye_highlight="fff7da",
        )
        super().__init__(style, parent=world, position=(x, y + 0.11, z))
        self.target = dragon
        self.sword = self.shield = self.bow = None
        self.mobile_obstacle = True
        self.facing = degrees(atan2(dragon.x - x, dragon.z - z))
        self.rotation_y = self.facing
        self.opacity = 1
        update_hitbox(self)
        grip = Entity(parent=self.right_hand, rotation_x=26)
        self.grip = grip
        self.staff = block(grip, (0, 0.36, 0), (0.09, 1.99, 0.09), "#6e381e")
        self.gear_parts = (
            self.staff,
            block(grip, (0, 1.23, 0), (0.13, 0.14, 0.13), "#f4bc56"),
            block(grip, (0, 0.98, 0), (0.115, 0.29, 0.115), "#b72f37"),
        )
        self.right_arm.rotation_x = -26

    def signal(self, amount):
        self.right_arm.rotation_x = -26 - 86 * amount
        self.left_arm.rotation_x = -24 * amount


def register_dragon(dragon, obstacles):
    dragon.handling = Handling.for_size(dragon.scale_x, SIZES[0][0])
    dragon.stats = STATS[dragon.style.label]
    dragon.max_hp = dragon.stats.health
    dragon.fire_dps = dragon.stats.fire_dps
    dragon.opacity = 1
    dragon.fade_parts = (
        *dragon.feet,
        dragon.chest,
        dragon.neck,
        dragon.head,
        dragon.eyes,
        dragon.jaw,
        *dragon.wings,
        *dragon.tail,
    )
    dragon.mobile_obstacle = True
    update_bounds(dragon)
    obstacles.append((dragon, dragon.hitbox))


class DragonSchool:
    def __init__(self, world, obstacles):
        self.keepers = []
        self.dragons = []
        for level, center in enumerate(CENTERS):
            y = STEPS * level
            residents = [
                Wyvern(world, (center, y, z), size, 1 if z > 0 else -1, style)
                for z, size, style in zip(
                    ROOSTS[level], SIZES[level], STYLES[level], strict=True
                )
            ]
            for dragon in residents:
                self.register(dragon, obstacles)
            for i, (dx, z) in enumerate(STATIONS[level]):
                keeper = Keeper(
                    world,
                    i,
                    center + dx,
                    y,
                    z,
                    min(residents, key=lambda d: abs(d.z - z)),
                )
                self.keepers.append(keeper)
                obstacles.append((keeper, keeper.hitbox))
        self.player_dragon = next(d for d in self.dragons if d.style is BLACK)
        self.player_dragon.away = False
        self.greeting = Greeting(self.player_dragon, self.keepers[0])
        self.rages = {}
        self.reserves = {}
        for d in self.dragons:
            if d is self.player_dragon:
                continue
            team = [Keeper(world, i % 3, d.x, d.y, d.z, d) for i in range(4)]
            for k in team:
                k.enabled = False
                obstacles.append((k, k.hitbox))
            self.reserves[d] = team
        melys = next(d for d in self.dragons if d.style is SCARLET)
        self.elder = Wyvern(world, ELDER_ROOST, VEGAAR_SCALE * melys.scale_x, 1, VEGAAR)
        self.elder.away = False
        self.register(self.elder, obstacles)
        self.reset()

    def register(self, dragon, obstacles):
        self.dragons.append(dragon)
        register_dragon(dragon, obstacles)

    def reset(self):
        for rage in self.rages.values():
            rage.restore()
        self.rages.clear()
        self.calmed = set()
        self.greeting.reset()
        self.threat = None
        self.provoked = None
        self.time = 0
        self.cue = None
        self.elapsed = 0
        self.completed = set()
        for keeper in self.keepers:
            keeper.signal(0)
        self.elder.position = ELDER_ROOST
        for dragon in self.dragons:
            dragon.hp = dragon.max_hp
            dragon.rotation_y = dragon.facing * 90
            dragon.chest.z = 0
            dragon.reset_idle()
            update_bounds(dragon)

    def nearby(self, body):
        distances = [
            hypot(body.x - k.x, body.z - k.z)
            if k.enabled
            and k.target not in self.rages
            and not getattr(k.target, "away", False)
            else float("inf")
            for k in self.keepers
        ]
        return distances.index(min(distances)) if min(distances) < 3.8 else None

    def command(self, body):
        if self.cue is None and not self.threat and not self.provoked:
            self.cue = self.nearby(body)
            if self.cue is not None and not self.keepers[self.cue].target.hp:
                self.cue = None
            self.elapsed = 0

    def enrage(self, dragon, escaped=False):
        if dragon in self.rages or not dragon.hp or dragon is self.player_dragon:
            return
        if dragon is self.elder:
            if not escaped:
                self.provoked = dragon
            return
        keeper = next(k for k in self.keepers if k.target is dragon)
        self.calmed.discard(dragon)
        play("roar", dragon.position, rate=0.88)
        self.rages[dragon] = Rampage(
            dragon, keeper, self.reserves[dragon], escaped=escaped
        )
        if self.threat and self.threat.dragon is dragon:
            self.threat = None
        if self.provoked is dragon:
            self.provoked = None

    def strike(self, dragon, amount):
        if dragon is self.player_dragon or not dragon.hp:
            return False
        dragon.hp = max(0, dragon.hp - amount)
        if self.cue is not None and self.keepers[self.cue].target is dragon:
            self.keepers[self.cue].signal(0)
            self.cue = None
        if dragon.hp:
            self.enrage(dragon)
        else:
            if self.threat and self.threat.dragon is dragon:
                self.threat = None
            if self.provoked is dragon:
                self.provoked = None
        return True

    def check_danger(self, body):
        previous = self.threat
        attacker = None
        for d in self.dragons:
            if (
                d in self.rages
                or not d.hp
                or d is self.player_dragon
                or abs(d.y - body.y) > 4
            ):
                continue
            distance = hypot(body.x - d.x, body.z - d.z)
            if d is self.elder:
                if d is self.provoked and not d.away and distance < 18:
                    attacker = d
                    break
                continue
            if d in self.calmed:
                if distance < FIRE_RANGE:
                    continue
                self.calmed.discard(d)
            if d is self.provoked and distance < FIRE_RANGE:
                attacker = d
                break
            if (
                self.threat
                and self.threat.dragon is d
                and self.threat.kind == "fire"
                and distance < FIRE_RANGE
            ):
                attacker = d
                break
            if distance < 4 + 3.6 * d.scale_x:
                attacker = d
        if previous and previous.dragon is not attacker and previous.kind:
            self.enrage(previous.dragon, escaped=True)
        if attacker is not self.provoked:
            self.provoked = None
        if attacker is None:
            self.threat = None
        elif not self.threat or self.threat.dragon is not attacker:
            play("roar", attacker.position, rate=1.33 - 0.45 * attacker.scale_x)
            self.threat = Threat(attacker)
            if self.cue is not None:
                self.keepers[self.cue].signal(0)
                self.cue = None

    def finish_attack(self, dt):
        if self.threat and self.threat.hit and self.threat.recover(dt):
            self.threat = None

    def tick(self, dt, player, damage):
        body = player.body
        self.check_danger(body)
        self.time += dt
        if self.cue is not None:
            self.elapsed += dt
            self.keepers[self.cue].signal(sin(pi * min(1, self.elapsed / 1.15)))
            if self.elapsed >= DURATION:
                self.completed.add(self.cue)
                self.cue = None
                self.elapsed = 0
        target = self.keepers[self.cue].target if self.cue is not None else None
        progress = max(0, (self.elapsed - 0.65) / (DURATION - 0.65))
        for i, dragon in enumerate(self.dragons):
            if getattr(dragon, "away", False):
                continue
            drill = self.cue % len(CUES) if dragon is target else None
            hostile = self.threat and self.threat.dragon is dragon
            if (
                hostile
                or dragon in self.rages
                or (dragon is self.player_dragon and self.greeting.elapsed)
            ):
                drill = -1
            dragon.chest.z = 0
            if not dragon.hp:
                dragon.idle = "sleep"
                dragon.remaining = 10
            dragon.pose(self.time + i * 1.7, drill, progress, dt)
            if dragon is self.player_dragon:
                self.greeting.tick(body, dt, target is dragon)
            elif dragon in self.rages:
                rage = self.rages[dragon]
                outcome = rage.tick(dt, player, damage)
                if outcome:
                    if outcome == "calm":
                        self.calmed.add(dragon)
                    if outcome == "calm" and rage.keeper in rage.falls:
                        index = self.keepers.index(rage.keeper)
                        rage.keeper, rage.reserves[1] = rage.reserves[1], rage.keeper
                        self.keepers[index] = rage.keeper
                    rage.restore()
                    del self.rages[dragon]
                    if outcome == "pursue":
                        self.provoked = dragon
            elif hostile:
                old_kind = self.threat.kind
                if self.threat.tick(body, dt):
                    if self.threat.kind == "claw":
                        damage.hit_hero(
                            dragon.position - body.position,
                            dragon.stats.claw,
                            push_scale=0.22,
                        )
                    elif self.threat.kind == "bite":
                        damage.splash(body.position + Vec3(0, 1, 0))
                        damage.hurt_rider(
                            max(player.health, body.mount.hp if body.mount else 0)
                        )
                    else:
                        damage.hurt_rider(self.threat.fire_damage(dt))
                    self.threat.hit = not player.health
                elif old_kind and not self.threat.kind and self.threat.evaded:
                    self.enrage(dragon, escaped=True)
            else:
                turn(dragon, dragon.facing * 90, dt)
            update_bounds(dragon)

    def status(self, body):
        if self.threat:
            name = self.threat.dragon.style.label
            if self.threat.kind == "claw":
                return f"{name}   CLAWS"
            if self.threat.burning:
                return f"{name}   BURNING   {self.threat.dragon.fire_dps} HP/s"
            if self.threat.kind == "fire":
                return f"{name}   FIRE   SIDESTEP"
            if self.threat.elapsed < 0:
                return f"{name}   RECOVERING"
            return f"{name}   DANGER   BACK AWAY"
        for dragon, rage in self.rages.items():
            if (body.position - dragon.position).length() < 25:
                return f"{dragon.style.label}   {rage.label}"
        if self.greeting.blocking and self.cue is None:
            return f"{self.player_dragon.style.label}   STAY BACK"
        cue = self.cue if self.cue is not None else self.nearby(body)
        if cue is not None and not self.keepers[cue].target.hp:
            return f"{self.keepers[cue].target.style.label}   RESTING"
        level = tier(body.x)
        count = sum(i // len(CUES) == level for i in self.completed)
        title = (
            f"{self.keepers[cue].target.style.label}   {CUES[cue % len(CUES)].upper()}"
            if cue is not None
            else ("COMPLETE" if count == len(CUES) else "TRAINING")
        )
        if (
            cue is None
            and hypot(body.x - self.player_dragon.x, body.z - self.player_dragon.z) < 4
        ):
            title = f"{self.player_dragon.style.label}   YOUR DRAGON"
        elif cue is None:
            nearby = next(
                (
                    d
                    for d in self.dragons
                    if hypot(body.x - d.x, body.z - d.z) < max(4, d.scale_x * 7)
                ),
                None,
            )
            if nearby:
                title = nearby.style.label
        return f"PIT {level + 1}   {title}   {count}/{len(CUES)}"
