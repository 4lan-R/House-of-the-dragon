"""Map-specific geometry, navigation, enemies and camera."""

from ursina import Entity

from game.camera.third_person import ThirdPersonCamera
from game.entities.character.motion import Motion
from game.entities.guards import Guard, castle_guard, guard_style
from game.entities.resident import Resident, residents
from game.entities.trainer import MainTrainer
from game.systems.city_watch import CityWatch, city_guards
from game.systems.collision import CollisionWorld
from game.systems.combat import Combat
from game.systems.court import Court, RegionalCourt
from game.systems.dragon_school import DragonSchool
from game.systems.horseback import stock
from game.systems.waves import Encounter, RegionalEncounter
from game.systems.wild_dragon import DenDragon
from game.ui.enemy_health import EnemyHealth
from game.world import eyrie, kings_landing, winter_village, winterfell
from game.world.catalog import WORLDS
from game.world.frontier import MASTERS, yard
from game.world.gate import Gate
from game.world.regions import REGIONS
from game.world.weather import Weather
from game.world.world import build


class Level:
    def __init__(self, district=None):
        self.spec = spec = WORLDS[district]
        self.district = district
        self.region = district if district in REGIONS else None
        self.world = Entity(enabled=False)
        self.scenery, obstacles = build(district)
        self.scenery.parent = self.world
        self.obstacles = obstacles
        self.court = (
            Court(self.world)
            if district is kings_landing
            else RegionalCourt(self.scenery)
            if district is winterfell
            else None
        )
        if self.region and hasattr(getattr(district, "castle", None), "FAMILY"):
            self.court = RegionalCourt(self.scenery, district)
        self.guards = []
        self.gate = None
        if district is kings_landing:
            self.guards = city_guards(self.world)
        elif self.region:
            self.guards = [
                Guard(
                    self.scenery,
                    i,
                    x,
                    z,
                    district.ground,
                    outfit=district.UNIFORM,
                    city=district.NAME,
                    knight=i in (0, len(district.GUARD_POSTS) // 2),
                )
                for i, (x, z) in enumerate(district.GUARD_POSTS)
            ]
        elif district is None:
            self.guards = castle_guard(self.world)
        self.trainer = None if district else MainTrainer(self.world)
        self.trainees = []
        if self.region:
            index = REGIONS.index(district)
            cx, cz = yard(district)
            self.trainer = MainTrainer(
                self.scenery,
                (cx, cz),
                guard_style(index + 3, district.UNIFORM),
                MASTERS[index],
            )
            for i in range(10):
                x = cx + (-6 if i < 5 else 6)
                z = cz + (i % 5 - 2) * 2.6
                self.trainees.append(
                    Guard(
                        self.scenery,
                        i + index,
                        x,
                        z,
                        spec.surface,
                        archer=(i + index) % 10 < 3 + index,
                        outfit=district.UNIFORM,
                    )
                )
            for n in [*self.trainees, self.trainer]:
                n.trainee = True
        self.dummies = [item for item, _ in obstacles if item.name == "dummy"]
        surface, limit = spec.surface, spec.limit
        self.weather = (
            Weather(self.scenery, spec.precipitation, spec.shelter)
            if spec.precipitation
            else None
        )
        self.school = (
            DragonSchool(self.world, obstacles) if district is kings_landing else None
        )
        self.wild = None
        if getattr(district, "castle", None) is eyrie:
            x, z = district.xy(*eyrie.CAVE_ROOST)
            self.wild = DenDragon(self.world, (x, 0, z), obstacles)
        self.collisions = CollisionWorld(obstacles, surface=surface, limit=limit)
        self.collisions.wild = self.wild
        self.collisions.scenery = self.scenery
        self.horses = list(stock(self)) if district else []
        if self.court:
            self.collisions.courtiers = self.court.people
        if self.school:
            self.collisions.school = self.school
            self.gate = Gate(self.collisions.gate, district.GATE_SIGN, district.LIMIT)
            self.collisions.residents = residents(self.world)
        elif district is winterfell:
            self.collisions.residents = [
                Resident(self.scenery, i, x, z)
                for i, (x, z) in enumerate(winter_village.RESIDENTS)
            ]
        elif self.region and hasattr(district.castle, "RESIDENTS"):
            self.collisions.residents = [
                Resident(self.scenery, i, *district.xy(u, v))
                for i, (u, v) in enumerate(district.castle.RESIDENTS)
            ]
        obstacles.extend((n, n.hitbox) for n in self.collisions.residents)
        self.collisions.actors = (
            self.guards
            if not self.trainer
            else [*self.guards, *self.trainees, self.trainer]
        )
        self.view = ThirdPersonCamera(obstacles, surface=surface, limit=limit)
        self.combat = None

    def activate(self, player, weapons):
        self.world.enabled = True
        player.collisions = self.collisions
        weapons.dummies = self.dummies
        weapons.damage = self.combat.damage

    def prepare(self, player, weapons):
        actors = self.collisions.actors
        self.combat = Combat(
            player,
            weapons,
            actors,
            RegionalEncounter
            if self.region
            else CityWatch
            if self.district
            else Encounter,
        )
        self.motions = [Motion(player.body, weapons)] + [Motion(n, n) for n in actors]
        for motion in self.motions:
            motion.reset()
        self.bars = [EnemyHealth(n) for n in actors]
        if self.school:
            self.bars.extend(EnemyHealth(d, dragon=True) for d in self.school.dragons)
        if self.wild:
            self.bars.append(EnemyHealth(self.wild.dragon, dragon=True))
        for bar in self.bars:
            bar.anchor.parent = self.world
        self.obstacles.extend((n, n.hitbox) for n in actors)
