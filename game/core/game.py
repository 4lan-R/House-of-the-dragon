from math import atan2, cos, degrees, radians

from ursina import Entity, color, scene, time, window

from game.core.audio import WorldAudio
from game.core.input import Controls, read_controls
from game.core.level import Level
from game.core.settings import MAX_DT, PARRY_WINDOW
from game.entities.character.defeat import Defeat
from game.entities.character.dragon_defeat import DragonDefeat
from game.entities.embers import Embers
from game.entities.player import Player
from game.entities.weapons import Arsenal
from game.systems.projectiles import clear_arrows
from game.systems.riding import Riding
from game.ui.enemy_health import update_bars
from game.ui.hud import Hud
from game.ui.menu import PauseMenu
from game.ui.minimap import Minimap
from game.world import (
    dragon_pit,
    forest_trail,
    kings_landing,
    lower_ward,
    north_road,
    winterfell,
)
from game.world.layout import ARENA_CENTER
from game.world.regions import ROUTES, crossing
from game.world.terrain import ground


class Game(Entity):
    """Ursina dispatches input and update to this scene entity."""

    def __init__(self):
        super().__init__()
        self.prologue = None
        self.pit = Level()
        self.city = None
        self.regions = {}
        self.ride = None
        self.player = Player(self.pit.collisions)
        self.audio_mix = WorldAudio(self.player.body)
        self.embers = Embers()
        self.weapons = Arsenal(self.player, self.pit.dummies)
        self.practice_targets = self.weapons.targets
        for item in [*self.practice_targets, *self.embers.items]:
            item.parent = self.pit.world
        self.hud = Hud(self.audio_mix)
        self.minimap = Minimap()
        self.menu = PauseMenu(
            self.start_pit,
            self.start_city,
            self.map_position,
            self.start_dragon_pit,
            self.start_region,
        )
        self.activate(self.pit)

    def begin_prologue(self):
        from game.core.prologue import Prologue

        self.start_pit()
        self.prologue = Prologue(self)

    def map_position(self):
        return (
            self.player.body.x,
            self.player.body.z,
            self.level.region or bool(self.level.district),
        )

    def activate(self, level, *, walking=False):
        if hasattr(self, "level") and self.level is not level:
            if walking:
                clear_arrows(self.combat.arrows)
                clear_arrows(self.weapons.arrows)
                self.combat.damage.clear_pixels()
                self.weapons.bolt.enabled = False
            else:
                self.combat.reset()
            self.level.world.enabled = False
        self.level = level
        self.weapons.targets = [] if level.district else self.practice_targets
        level.activate(self.player, self.weapons)
        if level.school and self.ride is None:
            self.ride = Riding(level)
        self.world = level.world
        self.guards = level.guards
        self.trainer = level.trainer
        self.combat = level.combat
        self.health_bars = level.bars
        self.motions = level.motions
        self.view = level.view
        window.color = color.hex("#" + (level.region.SKY if level.region else "ffdfbc"))
        scene.fog_color = window.color
        scene.fog_density = (
            level.region.FOG
            if level.region
            else ((39, 85) if level.district else (23, 62))
        )
        if not walking:
            self.reset()

    def cross_trail(self, traveler):
        district = self.level.district
        north = district is winterfell
        road = crossing(self.level.region, traveler.x, traveler.z) if district else None
        if road:
            region, dx, dz = road
            destination = region or kings_landing
        elif district in (kings_landing, winterfell) and north_road.crossing(
            traveler.x, traveler.z, north
        ):
            destination = kings_landing if north else winterfell
            sign = -1 if north else 1
            dx, dz = sign * north_road.WEST, -sign * north_road.OFFSET
        elif not self.level.region and forest_trail.change_map(district, traveler.z):
            destination = None if district else kings_landing
            dx, dz = 0, -forest_trail.OFFSET if district else forest_trail.OFFSET
        else:
            return False
        # Both landscapes render the overlap. Keep resources and camera heading.
        previous = self.view
        self.activate(self.get_level(destination), walking=True)
        body = self.player.body
        body.position = (traveler.x + dx, traveler.y, traveler.z + dz)
        self.motions[0].previous = body.position
        self.view.yaw, self.view.pitch = previous.yaw, previous.pitch
        self.view.zoom, self.view.distance = previous.zoom, previous.distance
        self.view.aiming = self.weapons.bow.enabled
        self.set_target(None)
        self.hud.reset_dialogue()
        self.hud.training.enabled = False
        if destination:
            self.hud.label.text = destination.NAME.upper()
        else:
            self.hud.score(self.embers.count, len(self.embers.items))
        self.minimap.refresh(self.level, body)
        return True

    def get_level(self, region):
        if region is None:
            return self.pit
        if region is kings_landing:
            if self.city is None:
                self.city = Level(region)
            return self.city
        if region not in self.regions:
            self.regions[region] = Level(region)
        return self.regions[region]

    def start_region(self, region):
        self.activate(self.get_level(region))

    def start_city(self):
        self.start_region(kings_landing)

    def reset(self) -> None:
        if self.ride:
            self.ride.reset()
            self.player.body.rotation = (0, 0, 0)
        if self.level.court:
            self.level.court.reset()
        self.combat.reset()
        self.hud.wave.text = ""
        self.hud.reset_dialogue()
        self.player.reset()
        if self.level.school:
            self.level.school.reset()
            self.level.gate.set_height(0)
        if self.level.district:
            self.player.body.position = self.level.district.SPAWN
        self.hud.training.enabled = False
        self.hud.defeat.enabled = False
        self.embers.reset()
        self.weapons.reset()
        for motion in self.motions:
            motion.reset()
        self.hud.weapon(self.weapons.equipped, self.weapons.hits, self.weapons.ammo)
        self.view.reset()
        self.set_target(None)
        if self.level.district:
            self.hud.label.text = self.level.district.NAME.upper()
            self.view.pitch = 2
            if self.level.region in ROUTES:
                self.player.body.rotation_y = self.view.yaw = self.level.region.yaw
        else:
            self.hud.score(0, len(self.embers.items))
        self.hud.vitals(self.player.health, self.player.stamina)
        self.view.follow(self.player.body.position, 0)
        self.minimap.refresh(self.level, self.player.body)
        for bar in self.health_bars:
            bar.reset()

    def start_dragon_pit(self):
        self.start_city()
        self.player.body.position = dragon_pit.SPAWN
        self.player.body.rotation_y = self.view.yaw = 90
        self.view.pitch = 6
        self.motions[0].reset()
        self.update_location(self.player.body.position)
        self.minimap.refresh(self.level, self.player.body)
        self.view.follow(self.player.body.position, 0)

    def start_pit(self):
        self.activate(self.pit)
        x, z = ARENA_CENTER
        x -= 3
        z -= 3
        self.player.body.rotation_y = self.view.yaw = 45
        self.view.pitch = 25
        self.view.zoom = 5
        self.player.body.position = (x, ground(x, z), z)
        self.motions[0].reset()
        self.minimap.refresh(self.level, self.player.body)
        self.view.follow(self.player.body.position, 0)

    def input(self, key: str) -> None:
        if self.prologue:
            if key in ("escape", "space", "enter"):
                self.prologue.finish()
            return
        if key in ("escape", "m"):
            if self.menu.page and (key == "escape" or self.menu.page == "maps"):
                self.menu.close()
            else:
                self.menu.show("maps" if key == "m" else "settings")
            self.audio_mix.pause_line(bool(self.menu.page))
            return
        if self.menu.page:
            if key == "z up":
                self.weapons.guard_held = False
            return
        if key == "r":
            self.reset()
        elif self.ride and self.ride.active:
            self.ride.input(self, key)
        elif key == "e" and self.player.health and self.ride and self.ride.mount(self):
            return
        elif key == "c" and self.player.health and not self.weapons.swing:
            self.player.evade_pending = True
        elif (self.player.evade or self.player.evade_pending) and key in (
            "space",
            "x",
            "z",
        ):
            return
        elif key == "space":
            self.player.jump()
        elif key in ("1", "2", "h") and self.player.health:
            if key == "h":
                self.weapons.toggle_holster()
            else:
                self.weapons.equip(key)
            self.view.aiming = self.weapons.bow.enabled
            self.view.follow(self.player.body.position, 0)
            self.hud.weapon(self.weapons.equipped, self.weapons.hits, self.weapons.ammo)
        elif key == "x" and self.player.health:
            self.weapons.attack(self.heading(), self.target)
        elif key in ("z", "z up"):
            if (
                key == "z"
                and self.weapons.sword.enabled
                and not self.weapons.guard_held
                and not self.weapons.swing
            ):
                self.weapons.parry_time = PARRY_WINDOW
            self.weapons.guard_held = key == "z" and self.weapons.sword.enabled
            if self.weapons.guard_held:
                self.weapons.queued = False
        elif key == "o" and self.player.health:
            if self.target is not None:
                self.set_target(None)
            elif self.combat.encounter.active:
                candidates = (
                    n
                    for n in self.combat.actors
                    if n.enabled and n.hp and not n.waiting
                )
                self.set_target(
                    min(
                        candidates,
                        key=lambda n: (n.position - self.player.body.position).length(),
                        default=None,
                    )
                )
        elif key == "f" and self.player.health:
            self.weapons.practice(self.view.yaw)
        elif key == "e" and self.player.health and self.level.school:
            self.level.school.command(self.player.body)
        elif key == "e" and self.player.health and self.in_training_ground():
            self.weapons.refill()
        elif key in ("scroll up", "scroll down"):
            self.view.scroll(1 if key == "scroll down" else -1)

    def set_target(self, target):
        self.target = target
        for bar in self.health_bars:
            bar.marker.enabled = bar.npc is target
        self.hud.reticle.enabled = self.weapons.bow.enabled and target is None

    def heading(self):
        if self.target is None:
            return self.view.yaw
        delta = self.target.position - self.player.body.position
        return degrees(atan2(delta.x, delta.z))

    def in_training_ground(self):
        return (
            not self.level.district
            and abs(self.player.body.x) < 9.5
            and 13.5 < self.player.body.z < 27.5
        )

    def update(self) -> None:
        self.audio_mix.update(self, time.dt)
        if not self.menu.page and self.audio_mix.paused_at is not None:
            self.audio_mix.pause_line(False)
        if self.prologue:
            self.prologue.advance(min(time.dt, 0.1))
            return
        self.tick(read_controls(), time.dt)

    def tick(self, controls: Controls, dt: float) -> None:
        if self.menu.page:
            return
        dt = min(dt, MAX_DT)
        if self.combat.damage.hit_stop:
            self.combat.damage.hit_stop = max(0, self.combat.damage.hit_stop - dt)
            return
        if self.ride and self.ride.active:
            if self.level.district and self.ride.phase != "landing":
                self.combat.encounter.patrol(self.player, dt)
                # The rider has a saddle pose, but city patrols still need their gait.
                for motion in self.motions[1:]:
                    motion.update(self.combat, dt)
                for resident in self.player.collisions.residents:
                    resident.walk(self.player.body, dt)
                for i, dragon in enumerate(
                    self.level.school.dragons if self.level.school else ()
                ):
                    if dragon is not self.ride.dragon and dragon.hp:
                        dragon.pose(self.ride.time + i * 1.7, None, 0, dt)
            self.ride.tick(self, controls, dt)
            update_bars(self.health_bars, dt)
            return
        if self.ride and self.ride.dragon.away and self.ride.level is self.level:
            self.ride.idle(dt)
        self.combat.damage.effects(dt)
        if not self.player.health:
            fall = self.combat.damage.falls[self.player.body]
            if isinstance(fall, DragonDefeat):
                self.view.frame_lift(fall)
            else:
                if self.level.school:
                    self.level.school.finish_attack(dt)
                self.view.frame_defeat(self.player.body, dt)
            self.hud.defeat.enabled = fall.settled
            return
        if self.target is None:
            self.view.look(controls.look_x, controls.look_y)
        self.player.move(controls, self.heading(), dt)
        if self.level.weather:
            self.level.weather.tick(self.player.body, dt)
        if self.player.health:
            self.cross_trail(self.player.body)
        if self.target is not None:
            self.player.body.rotation_y = self.heading()
        if self.level.gate and self.player.health:
            self.level.gate.tick(self.player.body, dt)
            if (
                self.player.body.x > 78
                or self.level.school.cue is not None
                or self.level.school.rages
            ):
                self.level.school.tick(dt, self.player, self.combat.damage)
            for resident in self.player.collisions.residents:
                resident.walk(self.player.body, dt)
        self.weapons.tick(dt, self.heading())
        if self.level.district:
            self.combat.encounter.patrol(self.player, dt)
        self.combat.tick(dt)
        for motion in self.motions:
            motion.update(self.combat, dt)
        if self.target is not None and (
            self.target.waiting
            or not self.target.hp
            or not self.target.enabled
            or not self.player.health
        ):
            self.set_target(None)
        if self.level.court and self.player.health:
            speaker = self.level.court.tick(self.player.body, dt)
            self.hud.court_dialogue(speaker, dt)
        else:
            self.hud.update_dialogue(self.combat, dt)
        label = self.combat.encounter.wave_label
        if self.hud.wave.text != label:
            self.hud.wave.text = label
        self.hud.weapon(self.weapons.equipped, self.weapons.hits, self.weapons.ammo)
        self.hud.vitals(self.player.health, self.player.stamina)
        if not self.player.health:
            body = self.player.body
            threat = self.level.school.threat if self.level.school else None
            if threat and threat.hit and threat.kind == "bite":
                fall = DragonDefeat(
                    body, self.weapons, self.player.collisions, threat.dragon
                )
            else:
                fall = Defeat(body, self.weapons, self.player.collisions)
            self.combat.damage.falls[body] = fall
            self.hud.reticle.enabled = False
            self.hud.training.enabled = False
            for effect in (
                *self.weapons.motion.trail,
                *self.weapons.arrows,
                *self.combat.arrows,
                self.weapons.bolt,
            ):
                effect.enabled = False
            self.view.aiming = False
            self.view.follow(body.position, dt)
            for bar in self.health_bars:
                bar.anchor.enabled = False
            return
        position = self.player.body.position
        if self.target is not None:
            self.view.track(self.heading(), self.target.position - position, dt)
            self.hud.reticle.enabled = False
        self.update_location(position)
        if not self.level.district and self.embers.tick(position, dt):
            self.hud.score(self.embers.count, len(self.embers.items))
        school = self.level.school
        if (
            school
            and school.cue is not None
            and school.nearby(self.player.body) is not None
            and not self.combat.encounter.active
        ):
            self.view.frame_drill(school)
        else:
            reaction = school and (school.greeting.elapsed or school.threat)
            proximity = 0
            if self.combat.encounter.active and self.weapons.sword.enabled:
                opponent = self.weapons.opponent(self.view.yaw, self.target)
                if opponent:
                    limit = 4.6 if self.target else 2.85
                    proximity = max(
                        0,
                        min(
                            1, (limit - (opponent.position - position).length()) / 1.05
                        ),
                    )
            self.view.follow(
                position,
                dt,
                encounter=bool(reaction),
                proximity=proximity,
                locked=self.target is not None,
            )
        self.minimap.refresh(self.level, self.player.body, dt)
        update_bars(self.health_bars, dt)

    def update_location(self, position):
        if self.level.region:
            label = None
            if self.level.region in ROUTES:
                u, v = self.level.region.local(position.x, position.z)
                if v < -25:
                    label = (
                        self.level.region.NAME.upper()
                        + "   /   RETURN ROAD TO KING'S LANDING"
                    )
            if self.level.region is winterfell and position.z < -49:
                if position.z > north_road.BEND + 6:
                    label = "WINTERFELL NORTH   /   KING'S LANDING SOUTH"
                elif position.x > 7:
                    label = "WINTERFELL WEST   /   KING'S LANDING EAST"
                else:
                    label = "WINTERFELL NORTH   /   KING'S LANDING EAST"
            self.hud.location(label)
            return
        city = self.level.district
        facing = cos(radians(self.view.yaw))
        if city and dragon_pit.contains(position.x, position.z):
            if self.hud.label.text != dragon_pit.NAME.upper():
                self.hud.label.text = dragon_pit.NAME.upper()
            self.hud.location(self.level.school.status(self.player.body))
            return
        if city:
            outside = max(
                abs(position.x), abs(position.z)
            ) > lower_ward.WALL and not kings_landing.on_ramparts(position)
            name = lower_ward.NAME if outside else kings_landing.NAME
            if self.hud.label.text != name.upper():
                self.hud.label.text = name.upper()

        if city:
            for route in ROUTES:
                u, d = route.local(position.x, position.z - route.shift)
                if abs(u) < 7 and d > 70:
                    direction = {90: "EAST", -90: "WEST", 180: "SOUTH"}[route.yaw]
                    self.hud.location(
                        route.NAME.upper() + "   /   " + direction + " ROAD"
                    )
                    return
        distance = position.z - forest_trail.start(city)
        if city and abs(position.z - north_road.FORK) < 6 and position.x < 8:
            self.hud.location(
                "WINTERFELL WEST   /   TRAINING PIT NORTH"
                if position.x > -9
                else "WINTERFELL WEST   /   KING'S LANDING EAST"
            )
        elif -11 < distance < forest_trail.LENGTH + 9 and abs(position.x) < 13:
            target = "TRAINING PIT" if facing >= 0 else "LOWER WARD"
            self.hud.location("FOREST TRAIL   /   " + target)
        elif city and position.x > 76 and abs(position.z) < 6:
            self.hud.location("DRAGON PIT")
        elif city:
            dz = self.level.gate.z - position.z
            target = lower_ward.NAME if dz > 0 else kings_landing.NAME
            nearby = abs(position.x) < 6 and abs(dz) < 12 and dz * facing > 0
            self.hud.location(target.upper() if nearby else None)
        else:
            self.hud.location("TRAINING PIT" if self.in_training_ground() else None)
