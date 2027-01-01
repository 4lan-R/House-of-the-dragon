"""Short-lived fire at the point of impact and on struck combatants."""

from math import cos, sin

from ursina import Entity, Vec3, color


class Blaze:
    def __init__(self):
        self.root = Entity()
        self.bits = [
            Entity(parent=self.root, model="cube", color=color.hex("#" + tint))
            for tint in (
                "ff4815",
                "ff7520",
                "ff4815",
                "ff9720",
                "ff6315",
                "ffbf26",
                "fff087",
                "ffda40",
                "ffb429",
                "594547",
                "846862",
            )
        ]
        self.actor = None
        self.life = 0

    def release(self):
        if self.actor is not None:
            if self.actor.hp:
                self.actor.rotation_x = self.actor.rotation_z = 0
            self.actor = None
        self.life = 0
        self.root.enabled = False

    def animate(self, t, dt):
        self.life -= dt
        actor = self.actor
        if self.life <= 0 or (actor is not None and not actor.enabled):
            self.release()
            return
        strength = min(1, self.life * 2)
        if actor is not None:
            if actor.hp:
                # Rock back and twist away, leaving the defeat pose in control on death.
                actor.rotation_x = -(11 + 8 * sin(t * 19)) * strength
                actor.rotation_z = 12 * sin(t * 14) * strength
                actor.delay = max(actor.delay, 0.25)
            self.root.position = actor.position + Vec3(0, 0.42 if actor.hp else 0.04, 0)
        for i, bit in enumerate(self.bits):
            smoke = i >= 9
            spark = i == 8
            phase = (t * (0.86 if smoke else 2.5) + i * 0.381) % 1
            angle = i * 2.4 + phase * 0.6
            radius = (0.38 if i < 5 else 0.18) + 0.09 * sin(t * 9 + i)
            height = 0.85 + phase if smoke else phase * (1.6 if spark else 0.75)
            width = (0.06 if spark else 0.38 * (1 - phase * 0.82)) * strength
            bit.setPos(
                cos(angle) * radius,
                height * strength + width * 0.6,
                sin(angle) * radius,
            )
            bit.setScale(width, width * (1 if smoke else 1.85), width)
            bit.setHpr(i * 45, 18 * sin(angle), 17 * cos(angle))


class Burning:
    def __init__(self):
        self.pool = []
        self.frightened = {}
        self.time = 0

    def frighten(self, actor):
        self.frightened[actor] = 1.2

    def ignite(self, point, actor=None):
        for fire in self.pool:
            if (
                fire.life
                and fire.actor is actor
                and (
                    actor is not None
                    or (fire.root.position - point).length_squared() < 0.5
                )
            ):
                fire.life = 1.25
                return
        fire = next((f for f in self.pool if not f.life), None)
        if fire is None:
            if len(self.pool) >= 16:
                fire = min(self.pool, key=lambda f: (f.actor is not None, f.life))
                fire.release()
            else:
                fire = Blaze()
                self.pool.append(fire)
        fire.actor = actor
        fire.root.position = point
        fire.root.enabled = True
        fire.life = 1.25

    def tick(self, dt):
        self.time += dt
        for actor, remaining in list(self.frightened.items()):
            remaining -= dt
            if remaining <= 0 or not actor.enabled:
                actor.rotation_x = actor.rotation_z = 0
                del self.frightened[actor]
                continue
            self.frightened[actor] = remaining
            strength = min(1, remaining * 3)
            actor.rotation_x = (24 + 5 * sin(self.time * 17)) * strength
            actor.rotation_z = 9 * sin(self.time * 12) * strength
        for fire in self.pool:
            if fire.life:
                fire.animate(self.time, dt)

    def clear(self):
        for actor in self.frightened:
            actor.rotation_x = actor.rotation_z = 0
        self.frightened.clear()
        for fire in self.pool:
            fire.release()
