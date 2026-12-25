from math import atan2, degrees

from ursina import Entity, application, time

from game.camera.third_person import ThirdPersonCamera
from game.core.input import Controls, read_controls
from game.core.settings import MAX_DT
from game.entities.character.defeat import Defeat
from game.entities.character.motion import Motion
from game.entities.embers import Embers
from game.entities.guards import castle_guard
from game.entities.player import Player
from game.entities.trainer import MainTrainer
from game.entities.weapons import Arsenal
from game.systems.collision import CollisionWorld
from game.systems.combat import Combat
from game.ui.enemy_health import EnemyHealth, update_bars
from game.ui.hud import Hud
from game.world.world import build


class Game(Entity):
    """Ursina dispatches input and update to this scene entity."""

    def __init__(self):
        super().__init__()
        self.world, obstacles = build()
        self.guards = castle_guard(self.world)
        self.trainer = MainTrainer(self.world)
        self.player = Player(CollisionWorld(obstacles))
        self.embers = Embers()
        self.weapons = Arsenal(
            self.player, [item for item, _ in obstacles if item.name == "dummy"]
        )
        actors = [*self.guards, self.trainer]
        self.player.collisions.actors = actors
        self.combat = Combat(self.player, self.weapons, actors)
        self.motions = [Motion(self.player.body, self.weapons)] + [
            Motion(n, n) for n in actors
        ]
        self.health_bars = [EnemyHealth(actor) for actor in actors]
        self.weapons.damage = self.combat.damage
        obstacles.extend((npc, npc.hitbox) for npc in actors)
        self.hud = Hud()
        self.view = ThirdPersonCamera(obstacles)
        self.reset()

    def reset(self) -> None:
        self.combat.reset()
        self.hud.wave.text = ""
        self.hud.reset_dialogue()
        self.player.reset()
        self.hud.training.enabled = False
        self.hud.defeat.enabled = False
        self.hud.help.enabled = True
        self.embers.reset()
        self.weapons.reset()
        for motion in self.motions:
            motion.reset()
        self.hud.weapon(False, 0, self.weapons.ammo)
        self.view.reset()
        self.set_target(None)
        self.hud.score(0, len(self.embers.items))
        self.hud.vitals(self.player.health, self.player.stamina)
        self.view.follow(self.player.body.position, 0)
        for bar in self.health_bars:
            bar.reset()

    def input(self, key: str) -> None:
        if key == "escape":
            application.quit()
        elif key == "r":
            self.reset()
        elif key == "space":
            self.player.jump()
        elif key in ("1", "2") and self.player.health:
            self.weapons.equip(key)
            self.view.aiming = self.weapons.bow.enabled
            self.view.follow(self.player.body.position, 0)
            self.hud.weapon(
                self.weapons.bow.enabled, self.weapons.hits, self.weapons.ammo
            )
        elif key == "x" and self.player.health:
            self.weapons.attack(self.heading(), self.target)
        elif key in ("z", "z up"):
            self.weapons.guard_held = key == "z" and self.weapons.sword.enabled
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
        return abs(self.player.body.x) < 9.5 and 13.5 < self.player.body.z < 27.5

    def update(self) -> None:
        self.tick(read_controls(), time.dt)

    def tick(self, controls: Controls, dt: float) -> None:
        dt = min(dt, MAX_DT)
        self.combat.damage.effects(dt)
        if not self.player.health:
            fall = self.combat.damage.falls[self.player.body]
            self.view.frame_defeat(self.player.body, dt)
            self.hud.defeat.enabled = fall.settled
            return
        if self.target is None:
            self.view.look(controls.look_x, controls.look_y)
        self.player.move(controls, self.heading(), dt)
        if self.target is not None:
            self.player.body.rotation_y = self.heading()
        self.weapons.tick(dt, self.heading())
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
        self.hud.update_dialogue(self.combat, dt)
        label = self.combat.encounter.wave_label
        if self.hud.wave.text != label:
            self.hud.wave.text = label
        self.hud.weapon(self.weapons.bow.enabled, self.weapons.hits, self.weapons.ammo)
        self.hud.vitals(self.player.health, self.player.stamina)
        if not self.player.health:
            body = self.player.body
            self.combat.damage.falls[body] = Defeat(
                body, self.weapons, self.player.collisions
            )
            self.hud.reticle.enabled = False
            self.hud.help.enabled = False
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
        self.hud.training.enabled = self.in_training_ground()
        if self.embers.tick(position, dt):
            self.hud.score(self.embers.count, len(self.embers.items))
        self.view.follow(position, dt)
        update_bars(self.health_bars, dt)
