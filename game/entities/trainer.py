from game.entities.character import Character
from game.entities.character.animations import shield_pose
from game.entities.character.equipment import arm_sentry
from game.entities.character.roster import ROYAL_SCALE
from game.entities.character.style import PEOPLE
from game.world.layout import ARENA_CENTER
from game.world.terrain import ground


class MainTrainer(Character):
    def __init__(self, parent, center=ARENA_CENTER, style=None, title="Daemon"):
        x, z = center
        y = ground(x, z) if style is None else 0
        super().__init__(
            style or PEOPLE["Daemon"],
            name="main_trainer",
            parent=parent,
            position=(x, y, z),
            rotation_y=180,
            scale=ROYAL_SCALE["Daemon"],
        )
        self.title = title
        arm_sentry(self, shield=True)

    def reset_duel(self):
        self.guard = 0
        self.exposed = 0
        self.counter = False
        self.exchange = 0
        shield_pose(self, self.shield, 0)

    def defend(self, source):
        if (
            self.guard < 0.65
            or (source - self.position).normalized().dot(self.forward) < 0.45
        ):
            return False
        # A shield catch shortens the wait before the next attack.
        self.counter = True
        self.delay = min(self.delay, 0.16)
        return True

    def prepare(self, dt, distance):
        self.exposed = max(0, self.exposed - dt)
        raised = (
            not self.exposed
            and not self.attack_time
            and not self.counter
            and (self.delay > 0.16 or distance > 2.6)
        )
        self.guard = max(0, min(1, self.guard + dt * (6 if raised else -8)))
        shield_pose(self, self.shield, self.guard)
