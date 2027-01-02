from math import atan2, degrees, exp

from ursina import Entity, Vec3, camera, color, scene, time, window

from game.core.audio import WorldAudio
from game.core.input import Controls, handle_input, read_controls
from game.core.level import Level
from game.core.settings import MAX_ARROWS, MAX_DT, MAX_FRAME_TIME
from game.entities.character.defeat import Defeat
from game.entities.character.dragon_defeat import DragonDefeat
from game.entities.embers import Embers
from game.entities.player import Player
from game.entities.weapons import Arsenal
from game.systems.horseback import reset_horses
from game.systems.projectiles import clear_arrows
from game.systems.quest import QuestManager
from game.systems.riding import Riding
from game.systems.tutorial import Tutorial
from game.ui.enemy_health import update_bars
from game.ui.hud import Hud
from game.ui.location import update_location
from game.ui.menu import PauseMenu
from game.ui.minimap import Minimap, chart
from game.ui.quests import QuestUI
from game.world import (
    dragon_pit,
    kings_landing,
    lower_ward,
)
from game.world.frontier import ORIGIN, yard
from game.world.layout import ARENA_CENTER
from game.world.terrain import ground
from game.world.travel import crossing, flight_crossing
from game.world.world import RidgeStream


def simulation_steps(dt: float):
    remaining = min(max(0, dt), MAX_FRAME_TIME)
    while remaining > 1e-9:
        step = min(MAX_DT, remaining)
        yield step
        remaining -= step


class Game(Entity):
    """Ursina dispatches input and update to this scene entity."""

    def __init__(self):
        super().__init__()
        self.prologue = None
        self.ridges = RidgeStream()
        self.regions = {}
        self.pit = self.get_level(None)
        self.ride = None
        self.player = Player(self.pit.collisions)
        self.audio_mix = WorldAudio(self.player.body)
        self.embers = Embers()
        self.quest = QuestManager(self.reward)
        self.weapons = Arsenal(self.player, self.pit.dummies, self.quest.emit)
        self.practice_targets = self.weapons.targets
        for item in [*self.practice_targets, *self.embers.items]:
            item.parent = self.pit.world
        self.hud = Hud(self.audio_mix)
        self.quest_ui = QuestUI()
        self.tutorial = Tutorial()
        self.minimap = Minimap()
        self.menu = PauseMenu(
            self.start_pit,
            self.start_city,
            self.map_position,
            self.start_dragon_pit,
            self.start_region,
            self.new_campaign,
        )
        self.menu.airborne = lambda: bool(
            self.ride and self.ride.active and self.ride.phase == "air"
        )
        self.minimap.navigation = self.menu
        # Prepare the actual scenery once. A crossing only changes the simulation
        # origin, so the same meshes stay on both sides of the boundary.
        for district in ORIGIN:
            region = self.get_level(district)
            region.prepare(self.player, self.weapons)
            region.chart = chart(region, 4)
        self.activate(self.pit)

    def reward(self, entry):
        self.hud.capacity = self.weapons.capacity = MAX_ARROWS + self.quest.bonus
        self.weapons.refill()
        self.quest_ui.announce(entry)

    def start_campaign(self, path):
        if not self.quest.connect(path):
            self.begin_prologue()
        else:
            self.resume_tutorial()

    def resume_tutorial(self):
        if self.quest.chapter >= 5 or self.quest.event == "horse:off":
            self.start_dragon_pit()
        elif self.quest.chapter == 4 or self.quest.event in (
            "walk:kings_landing",
            "stable",
        ):
            self.start_city()
        else:
            self.start_pit()

    def new_campaign(self):
        self.menu.waypoint = None
        self.quest.reset()
        self.begin_prologue()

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
        ox, oz = ORIGIN[level.district]
        for district, other in self.regions.items():
            x, z = ORIGIN[district]
            other.scenery.parent = level.world
            other.scenery.position = (x - ox, 0, z - oz)
        level.activate(self.player, self.weapons)
        if level.school and self.ride is None:
            self.ride = Riding(level)
        self.world = level.world
        self.guards = level.guards
        self.trainer = level.trainer
        self.combat = level.combat
        self.combat.damage.ride = self.ride
        self.health_bars = level.bars
        self.motions = level.motions
        self.view = level.view
        self.sky_target = color.hex("#" + level.spec.sky)
        if not walking:
            self.reset()

    def apply_fog(self):
        scene.fog_density = self.fog
        # Cull distant regions beyond the opaque fog, retaining room for flight.
        far = max(100, round(self.fog[1]) + 12)
        if camera.clip_plane_far != far:
            camera.clip_plane_far = far

    def atmosphere(self, dt):
        # Exponential easing also handles a U-turn during a transition.
        weight = 1 - exp(-dt * 1.45)
        target_sky = self.sky_target
        mist = 0
        if self.level.district is kings_landing:
            x, z = self.player.body.x, self.player.body.z
            # Cool mist builds near the northern falls and the storm coast.
            mist = max(
                0,
                1 - ((x - 65) ** 2 + (z - 136) ** 2) ** 0.5 / 42,
                min(1, (-z - 84) / 32) * max(0, 1 - abs(x) / 60),
            )
            target_sky = target_sky + (color.hex("#859eac") - target_sky) * mist
        self.sky = self.sky + (target_sky - self.sky) * weight
        window.color = self.sky
        scene.fog_color = self.sky
        airborne = self.ride and self.ride.active and self.ride.phase == "air"
        target = (68, 172) if airborne else self.level.spec.fog
        if mist and not airborne:
            target = (target[0] - 16 * mist, target[1] - 19 * mist)
        self.fog = tuple(a + (b - a) * weight for a, b in zip(self.fog, target))
        self.apply_fog()
        # Old precipitation stays centered on the traveler as it fades.
        for other in self.regions.values():
            weather = other.weather
            if other is not self.level and weather and weather.intensity:
                weather.tick(
                    self.player.body.position - other.scenery.position, dt, leaving=True
                )

    def cross_trail(self, traveler):
        check = (
            flight_crossing
            if self.ride and traveler is self.ride.dragon and self.ride.phase == "air"
            else crossing
        )
        link = check(self.level.district, traveler.x, traveler.z)
        if link is None:
            return False
        destination = link.destination
        # Both landscapes render the overlap. Keep resources and camera heading.
        previous = self.view
        self.activate(self.get_level(destination), walking=True)
        body = self.player.body
        body.position = (traveler.x + link.dx, traveler.y, traveler.z + link.dz)
        self.motions[0].previous = body.position
        self.view.yaw, self.view.pitch = previous.yaw, previous.pitch
        self.view.zoom, self.view.distance = previous.zoom, previous.distance
        self.view.shoulder, self.view.duel, self.view.orbit = (
            previous.shoulder,
            previous.duel,
            previous.orbit,
        )
        self.view.aiming = self.weapons.bow.enabled
        self.set_target(None)
        self.hud.reset_dialogue()
        self.hud.training.enabled = False
        if destination:
            self.hud.label.text = destination.NAME.upper()
        else:
            self.hud.score(self.embers.count, len(self.embers.items))
        self.ridges.follow(self.level, body)
        self.minimap.refresh(self.level, body, flying=check is flight_crossing)
        return True

    @property
    def city(self):
        return self.regions.get(kings_landing)

    def get_level(self, region):
        if region not in self.regions:
            self.regions[region] = Level(region)
        return self.regions[region]

    def start_region(self, region):
        self.activate(self.get_level(region))

    def start_city(self):
        self.start_region(kings_landing)

    def reset(self) -> None:
        if self.quest.path is None:
            self.quest.reset()
        self.quest.elapsed = 0.0
        self.tutorial.landed = False
        self.tutorial.show(self)
        self.quest_ui.marker.enabled = False
        self.quest_ui.banner.enabled = False
        self.hud.capacity = self.weapons.capacity = MAX_ARROWS + self.quest.bonus
        reset_horses(self)
        for other in self.regions.values():
            if other.weather:
                other.weather.intensity = 1.0 if other is self.level else 0.0
                for layer in other.weather.layers:
                    layer.enabled = False
        self.sky = self.sky_target
        self.fog = self.level.spec.fog
        window.color = scene.fog_color = self.sky
        self.apply_fog()
        if self.ride:
            self.ride.reset()
            self.player.body.rotation = (0, 0, 0)
        if self.level.court:
            self.level.court.reset()
        self.combat.reset()
        self.hud.wave.text = ""
        self.hud.reset_dialogue()
        self.player.reset()
        if self.level.wild:
            self.level.wild.reset()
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
        self.hud.quest_objective(self.quest)
        self.view.reset()
        self.set_target(None)
        if self.level.district:
            self.hud.label.text = self.level.district.NAME.upper()
            self.view.pitch = 2
            self.player.body.rotation_y = self.view.yaw = self.level.spec.yaw
        else:
            self.hud.score(0, len(self.embers.items))
        self.hud.vitals(self.player.health, self.player.stamina)
        self.update_mount_health()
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
        update_location(self, self.player.body.position)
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
        if self.quest_ui.book.enabled:
            if key in ("up arrow", "down arrow", "left arrow", "right arrow"):
                self.quest_ui.browse(
                    self.quest, -1 if key in ("up arrow", "left arrow") else 1
                )
            elif key == "n":
                self.quest_ui.confirm_reset()
            elif key == "enter" and self.quest_ui.confirming:
                self.quest_ui.book.enabled = False
                self.audio_mix.pause_line(False)
                self.new_campaign()
            elif key in ("j", "escape"):
                self.quest_ui.book.enabled = False
                self.audio_mix.pause_line(False)
            return
        if key == "j" and not self.prologue and not self.menu.page:
            self.weapons.guard_held = False
            if self.ride and self.ride.active:
                self.ride.attacks.stop()
            self.quest.emit("journal")
            self.quest_ui.open(self.quest)
            self.audio_mix.pause_line(True)
            return
        if (
            key == "r"
            and self.quest.path
            and not self.quest.finished
            and not self.menu.page
            and not self.prologue
        ):
            self.resume_tutorial()
            return
        if self.menu.page or self.prologue or not self.player.health:
            handle_input(self, key)
            return
        mounted = self.ride and self.ride.active
        armed = self.weapons.equipped
        handle_input(self, key)
        if key == "m" and self.menu.page == "maps":
            self.quest.emit("map")
        elif mounted:
            if (
                key == "e"
                and not self.ride.active
                and self.quest.event == "land"
                and self.tutorial.landed
            ):
                self.quest.emit("land")
        elif key == "o" and self.target is not None:
            self.quest.emit("lock")
        elif key == "1" and self.weapons.sword.enabled:
            self.quest.emit("sword")
        elif key == "2" and self.weapons.bow.enabled:
            self.quest.emit("bow")
        elif key == "h" and armed and not self.weapons.equipped:
            self.quest.emit("holster")
        if key == "e":
            self.update_mount_health()

    def update_mount_health(self):
        if self.ride and self.ride.active:
            self.hud.mount_health(
                self.ride.dragon, dragon=True, energy=self.ride.energy
            )
        else:
            self.hud.mount_health(
                self.player.body.mount if self.player.health else None
            )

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
        if self.level.region:
            x, z = yard(self.level.region)
            return abs(self.player.body.x - x) < 10 and abs(self.player.body.z - z) < 9
        return (
            not self.level.district
            and abs(self.player.body.x) < 9.5
            and 13.5 < self.player.body.z < 27.5
        )

    def update(self) -> None:
        if self.quest_ui.book.enabled:
            return
        self.audio_mix.update(self, time.dt)
        if not self.menu.page and self.audio_mix.paused_at is not None:
            self.audio_mix.pause_line(False)
        if self.prologue:
            self.prologue.advance(min(time.dt, 0.1))
            return
        controls = read_controls()
        look_controls = controls
        for index, dt in enumerate(simulation_steps(time.dt)):
            if index:
                look_controls = Controls(
                    right=controls.right,
                    forward=controls.forward,
                    running=controls.running,
                    look_x=0,
                    look_y=0,
                    ascend=controls.ascend,
                    descend=controls.descend,
                )
            self.tick(look_controls, dt)
        if not self.menu.page:
            self.quest_ui.guide(self)
            self.quest_ui.advance(time.dt)
            self.hud.tutorial_hint(self, time.dt)

    def defeat_player(self, dt):
        body = self.player.body
        if body.mount:
            body.mount.enabled = False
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

    def tick(self, controls: Controls, dt: float) -> None:
        if self.menu.page or self.quest_ui.book.enabled:
            return
        self.tutorial.show(self)
        self.ridges.follow(self.level, self.player.body)
        elapsed = dt
        dt = min(dt, MAX_DT)
        self.atmosphere(dt)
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
            attacks = self.ride.attacks
            if self.level.school:
                for i, dragon in enumerate(self.level.school.dragons):
                    if dragon is not self.ride.dragon and dragon.hp:
                        cue = -1 if dragon in attacks.counters else None
                        dragon.pose(self.ride.time + i * 1.7, cue, 0, dt)
            if self.level.wild:
                wild = self.level.wild
                wild.tick(
                    dt,
                    self.player,
                    self.combat.damage,
                    countering=wild.dragon in attacks.counters,
                )
            if self.level.wild or attacks.counters:
                attacks.counterattack(self, dt)
                self.hud.vitals(self.player.health, self.player.stamina)
                if not self.player.health:
                    self.ride.attacks.stop()
                    self.ride.active = False
                    self.defeat_player(dt)
                    return
            landing = self.ride.phase == "landing"
            self.ride.tick(self, controls, dt, elapsed)
            if landing and self.ride.phase == "perched":
                self.tutorial.landed = True
            elif self.ride.phase != "perched":
                self.tutorial.landed = False
            self.tutorial.mounted(self, controls)
            if self.ride.active:
                self.quest.guard(False, dt)
                self.quest.emit("near:valerion")
                self.quest.emit("mount:valerion")
                if self.ride.phase == "air":
                    self.quest.emit("flight:valerion")
                self.hud.quest_objective(self.quest)
            self.combat.damage.tick(dt)
            self.combat.damage.effects(dt)
            if self.combat.encounter.active:
                self.combat.encounter.advance_wave(dt)
            self.update_mount_health()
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
            self.view.look(controls.look_x, controls.look_y, dt)
        jumping = self.player.body in self.combat.damage.jumps
        if not jumping:
            self.player.move(controls, self.heading(), dt)
        if self.level.weather:
            self.level.weather.tick(self.player.body, dt)
        if self.player.health and not jumping:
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
        if self.level.wild:
            self.level.wild.tick(dt, self.player, self.combat.damage)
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
            if self.level.region and not self.level.court.inside(self.player.body):
                self.hud.update_dialogue(self.combat, dt)
            else:
                self.hud.greeting(speaker, dt)
        else:
            self.hud.update_dialogue(self.combat, dt)
        label = self.combat.encounter.wave_label
        if self.hud.wave.text != label:
            self.hud.wave.text = label
        self.hud.weapon(self.weapons.equipped, self.weapons.hits, self.weapons.ammo)
        self.tutorial.on_foot(self, controls, dt)
        self.quest.guard(self.weapons.sword.enabled and self.weapons.guard_held, dt)
        if self.level is self.pit and self.combat.encounter.lesson:
            scene = self.combat.encounter.lesson
            if (
                self.hud.playback.key == scene
                or self.quest.event == "dialogue:four_hits"
            ):
                self.quest.emit(f"dialogue:{scene}")
        body = self.player.body
        if self.level is self.city:
            if max(abs(body.x), abs(body.z)) <= lower_ward.WALL:
                self.quest.emit("mount:horse" if body.mount else "walk:kings_landing")
            elif (
                body.mount
                and body.x >= dragon_pit.CENTER - dragon_pit.RADIUS
                and dragon_pit.contains(body.x, body.z)
            ):
                self.quest.emit("ride:dragon_pit")
        if not body.mount and self.ride and self.ride.in_reach(self):
            self.quest.emit("near:valerion")
        self.hud.quest_objective(self.quest)
        self.hud.vitals(self.player.health, self.player.stamina)
        self.update_mount_health()
        if not self.player.health:
            self.defeat_player(dt)
            return
        position = self.player.body.position
        if self.target is not None:
            self.view.track(self.heading(), self.target.position - position, dt)
            self.hud.reticle.enabled = False
        update_location(self, position)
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
                position + Vec3(0, 0.85, 0) if self.player.body.mount else position,
                dt,
                encounter=bool(reaction),
                proximity=proximity,
                locked=self.target is not None,
            )
        self.minimap.refresh(self.level, self.player.body, dt)
        update_bars(self.health_bars, dt)
