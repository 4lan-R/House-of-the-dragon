from math import atan2, cos, degrees, exp, hypot, radians, sin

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
        self.evade = self.evade_delay = 0
        self.evade_pending = False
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
        if not self.body.mount and self.health and abs(self.body.y - floor) < 0.00001:
            self.speed_y = JUMP_SPEED

    def quickstep(self, controls, yaw, dt):
        self.evade_delay = max(0, self.evade_delay - dt)
        if self.evade_pending:
            self.evade_pending = False
            if (
                not self.evade_delay
                and not self.speed_y
                and self.spend_stamina(settings.QUICKSTEP_COST)
            ):
                self.evade = settings.QUICKSTEP_DURATION
                self.evade_delay = 0.65
                x, z = controls.right, controls.forward
                if not (x or z):
                    z = -1
                c, s = cos(radians(yaw)), sin(radians(yaw))
                self.direction = (
                    (x * c + z * s) / hypot(x, z),
                    (z * c - x * s) / hypot(x, z),
                )
        if not self.evade:
            return False
        # Ease out. Each substep must remain on solid ground.
        after = max(0, self.evade - dt)
        travel = 2.25 * (self.evade**2 - after**2) / settings.QUICKSTEP_DURATION**2
        self.evade = after
        self.body.rotation_y = yaw
        while travel > 0:
            step = min(0.1, travel)
            travel -= step
            x = self.body.x + self.direction[0] * step
            z = self.body.z + self.direction[1] * step
            y = self.body.y
            if (
                not self.collisions.walkable(x, z, y)
                or abs(self.collisions.clearance(x, z, y)[0] - y) > 0.1
            ):
                break
            self.body.position = (x, y, z)
        return True

    def can_move(self, x, z):
        y = self.body.y
        if not self.collisions.walkable(x, z, y):
            return False
        return (
            not self.body.mount
            or self.collisions.clearance(x, z, y)[1] >= y + self.body.mount.breed.saddle
        )

    def move(self, controls: Controls, yaw: float, dt: float) -> None:
        if self.quickstep(controls, yaw, dt):
            return
        player = self.body
        if player.mount:
            player.mount.prompt = max(0, player.mount.prompt - dt)
            horse = player.mount
            forward = controls.forward
            if forward:
                target = (
                    (
                        settings.HORSE_RUN_SPEED
                        if controls.running
                        else settings.HORSE_WALK_SPEED
                    )
                    if forward > 0
                    else (
                        -settings.HORSE_REVERSE_RUN_SPEED
                        if controls.running
                        else -settings.HORSE_REVERSE_WALK_SPEED
                    )
                )
            else:
                target = 0
            if target and not horse.speed:
                horse.speed = target
            else:
                acceleration = 60 if target else 10
                blend = 1 - exp(-acceleration * dt)
                horse.speed += (target - horse.speed) * blend
            player.rotation_y = yaw % 360
            distance = horse.speed * dt
            if distance:
                angle = radians(player.rotation_y)
                dx, dz = distance * sin(angle), distance * cos(angle)
                if self.can_move(player.x + dx, player.z):
                    player.x += dx
                if self.can_move(player.x, player.z + dz):
                    player.z += dz
            self.recovery_delay = max(0, self.recovery_delay - dt)
            if not self.recovery_delay:
                self.stamina = min(
                    settings.MAX_STAMINA,
                    self.stamina + settings.STAMINA_RECOVERY * dt,
                )
                if self.stamina >= settings.MAX_STAMINA * 0.25:
                    self.exhausted = False
            self.speed_y -= GRAVITY * dt
            floor, ceiling = self.collisions.clearance(player.x, player.z, player.y)
            next_y = player.y + self.speed_y * dt
            player.y = max(floor, min(next_y, ceiling))
            if next_y <= floor or next_y >= ceiling:
                self.speed_y = 0
            return
        a, b = controls.right, controls.forward
        s, c = sin(radians(yaw)), cos(radians(yaw))
        dx, dz = a * c + b * s, b * c - a * s
        sprint = controls.running and not self.exhausted
        moved = False
        if a or b:
            speed = RUN_SPEED if sprint else WALK_SPEED
            if player.mount:
                speed = 13 if controls.running else 8
            step = dt * speed / hypot(dx, dz)
            start_x, start_z = player.x, player.z
            heading = degrees(atan2(dx, dz))
            error = (heading - player.rotation_y + 180) % 360 - 180
            # Character turns smoothly, but camera/mouse input stays direct.
            blend = 1 - exp(-14 * dt)
            player.rotation_y = (player.rotation_y + error * blend) % 360
            if self.can_move(player.x + dx * step, player.z):
                player.x += dx * step
            if self.can_move(player.x, player.z + dz * step):
                player.z += dz * step
            if (player.x, player.z) != (start_x, start_z):
                moved = True
        self.recovery_delay = max(0, self.recovery_delay - dt)
        if sprint and moved and not player.mount:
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
