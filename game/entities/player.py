from math import atan2, cos, degrees, hypot, radians, sin

from game.core import settings
from game.core.input import Controls
from game.core.settings import GRAVITY, JUMP_SPEED, RUN_SPEED, WALK_SPEED
from game.entities.character import HERO, Character
from game.systems.collision import CollisionWorld
from game.world.layout import SPAWN


class Player:
    def __init__(self, collisions: CollisionWorld):
        self.collisions = collisions
        self.body = Character(HERO)
        self.reset()

    def reset(self) -> None:
        self.body.position = SPAWN
        self.body.rotation_y = 0
        self.speed_y = 0
        self.health = settings.MAX_HEALTH
        self.stamina = float(settings.MAX_STAMINA)
        self.exhausted = False
        self.recovery_delay = 0.0

    def spend_stamina(self, cost: float) -> bool:
        if self.stamina < cost:
            return False
        self.stamina -= cost
        self.recovery_delay = settings.COMBAT_RECOVERY_DELAY
        if self.stamina == 0:
            self.exhausted = True
        return True

    def jump(self) -> None:
        floor, _ = self.collisions.clearance(self.body.x, self.body.z, self.body.y)
        if self.health and abs(self.body.y - floor) < 0.00001:
            self.speed_y = JUMP_SPEED

    def move(self, controls: Controls, yaw: float, dt: float) -> None:
        player = self.body
        a, b = controls.right, controls.forward
        s, c = sin(radians(yaw)), cos(radians(yaw))
        dx, dz = a * c + b * s, b * c - a * s
        sprint = controls.running and not self.exhausted
        moved = False
        if a or b:
            step = dt * (RUN_SPEED if sprint else WALK_SPEED) / hypot(dx, dz)
            start_x, start_z = player.x, player.z
            heading = degrees(atan2(dx, dz))
            player.rotation_y = heading
            if self.collisions.walkable(player.x + dx * step, player.z, player.y):
                player.x += dx * step
            if self.collisions.walkable(player.x, player.z + dz * step, player.y):
                player.z += dz * step
            if (player.x, player.z) != (start_x, start_z):
                moved = True
        self.recovery_delay = max(0, self.recovery_delay - dt)
        if sprint and moved:
            self.stamina = max(0, self.stamina - settings.SPRINT_COST * dt)
            self.exhausted = self.stamina == 0
        elif not self.recovery_delay:
            self.stamina = min(
                settings.MAX_STAMINA, self.stamina + settings.STAMINA_RECOVERY * dt
            )
            if self.stamina >= settings.MAX_STAMINA * 0.25:
                self.exhausted = False
        self.speed_y -= GRAVITY * dt
        floor, ceiling = self.collisions.clearance(player.x, player.z, player.y)
        next_y = player.y + self.speed_y * dt
        player.y = max(floor, min(next_y, ceiling))
        if next_y <= floor and -self.speed_y > settings.SAFE_LANDING_SPEED:
            damage = round((-self.speed_y - settings.SAFE_LANDING_SPEED) * 10)
            self.health = max(0, self.health - damage)
        if next_y <= floor or next_y >= ceiling:
            self.speed_y = 0
