"""Hero gear poses and sword trail. Mechanics sample the posed blade."""

from ursina import Entity, color

from game.core import settings as cfg

from .animations import shield_pose, sword_pose


class WeaponMotion:
    def __init__(self, body, sword, shield, bow):
        self.body = body
        self.sword = sword
        self.shield = shield
        self.bow = bow
        self.trail = [
            Entity(
                model="cube",
                scale=(0.052, 0.65, 0.035),
                color=color.hex("#9eeaff"),
                enabled=False,
            )
            for _ in range(9)
        ]

    def reset(self):
        self.raise_amount = 0
        shield_pose(self.body, self.shield, self.raise_amount)
        sword_pose(self.body, self.sword, 0)
        for echo in self.trail:
            echo.enabled = False
        self.bow.rotation = (0, 25, 18)

    def tick(self, guarding, cooldown, dt):
        self.raise_amount = max(
            0, min(1, self.raise_amount + (1 if guarding else -1) * dt * 8)
        )
        shield_pose(self.body, self.shield, self.raise_amount)
        for echo in self.trail:
            if echo.enabled:
                echo.alpha = max(0, echo.alpha - dt * 5)
                echo.enabled = echo.alpha > 0.01
        self.bow.rotation_x = 18 * max(0, cooldown - (cfg.BOW_DELAY - 0.25)) / 0.25

    def blade(self, t, cut):
        sword_pose(self.body, self.sword, t, cut)
        return self.sword.world_position, self.sword.up

    def trace(self, grip, axis):
        echo = self.trail.pop(0)
        self.trail.append(echo)
        echo.position = grip + axis * 0.86
        echo.rotation = self.sword.world_rotation
        echo.enabled = True
        echo.alpha = 0.38
