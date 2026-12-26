"""Map-specific geometry, navigation, enemies and camera."""

from game.camera.third_person import ThirdPersonCamera
from game.entities.character.motion import Motion
from game.entities.guards import Guard, castle_guard
from game.entities.resident import residents
from game.entities.trainer import MainTrainer
from game.systems.city_watch import CityWatch, city_guards
from game.systems.collision import CollisionWorld
from game.systems.combat import Combat
from game.systems.court import Court
from game.systems.dragon_school import DragonSchool
from game.systems.waves import Encounter
from game.ui.enemy_health import EnemyHealth
from game.world import kings_landing
from game.world.catalog import WORLDS
from game.world.gate import Gate
from game.world.regions import REGIONS
from game.world.weather import Weather
from game.world.world import build


class Level:
    def __init__(self, district=None):
        self.spec = spec = WORLDS[district]
        self.district = district
        self.region = district if district in REGIONS else None
        self.world, obstacles = build(district)
        self.obstacles = obstacles
        self.court = Court(self.world) if district is kings_landing else None
        self.guards = []
        self.gate = None
        if district is kings_landing:
            self.guards = city_guards(self.world)
        elif self.region:
            self.guards = [
                Guard(self.world, i, x, z, district.ground, outfit=district.UNIFORM)
                for i, (x, z) in enumerate(district.GUARD_POSTS)
            ]
        elif district is None:
            self.guards = castle_guard(self.world)
        self.trainer = None if district else MainTrainer(self.world)
        self.dummies = [item for item, _ in obstacles if item.name == "dummy"]
        surface, limit = spec.surface, spec.limit
        self.weather = (
            Weather(self.world, spec.precipitation, spec.shelter)
            if spec.precipitation
            else None
        )
        self.school = (
            DragonSchool(self.world, obstacles) if district is kings_landing else None
        )
        self.collisions = CollisionWorld(obstacles, surface=surface, limit=limit)
        if self.court:
            self.collisions.courtiers = self.court.people
        if self.school:
            self.collisions.school = self.school
            self.gate = Gate(self.collisions.gate, district.GATE_SIGN, district.LIMIT)
            self.collisions.residents = residents(self.world)
            obstacles.extend((n, n.hitbox) for n in self.collisions.residents)
        self.collisions.actors = (
            self.guards if district else [*self.guards, self.trainer]
        )
        self.view = ThirdPersonCamera(obstacles, surface=surface, limit=limit)
        self.combat = None

    def activate(self, player, weapons):
        self.world.enabled = True
        player.collisions = self.collisions
        weapons.dummies = self.dummies
        if self.combat is None:
            actors = self.collisions.actors
            self.combat = Combat(
                player, weapons, actors, CityWatch if self.district else Encounter
            )
            self.motions = [Motion(player.body, weapons)] + [
                Motion(n, n) for n in actors
            ]
            for motion in self.motions:
                motion.reset()
            self.bars = [EnemyHealth(n) for n in actors]
            if self.school:
                self.bars.extend(
                    EnemyHealth(d, dragon=True) for d in self.school.dragons
                )
            for bar in self.bars:
                bar.anchor.parent = self.world
            self.obstacles.extend((n, n.hitbox) for n in actors)
        weapons.damage = self.combat.damage
