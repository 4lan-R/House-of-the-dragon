"""Automatic tutorial quests and objective tracking."""


class TrainingQuest:
    steps = (
        "Daemon awaits — hold Z with sword, then strike once with X",
        "Beyond the ring — equip bow 2 and hit one outside warrior with X",
    )

    def __init__(self):
        self.reset()

    def reset(self):
        self.stage = 0
        self.shield_time = 0.0
        self.trainer_hits_seen = 0
        self.completed = False

    @property
    def objective(self):
        if self.completed:
            return "BATTLE LESSON COMPLETE — Daemon and the outside ranks know your name"
        return f"BATTLE LESSON  {self.stage + 1}/2   /   {self.steps[self.stage]}"

    @property
    def title(self):
        if self.completed:
            return "BATTLE LESSON"
        return f"BATTLE LESSON  {self.stage + 1}/2"

    @property
    def detail(self):
        if self.completed:
            return "Complete\nDaemon and the outside ranks know your name"
        if self.stage == 0:
            return "Test Daemon\nHold Z, then strike once with X"
        return "Clear the outside ranks\nEquip bow 2 and hit one warrior with X"

    def update(self, weapons, dt):
        if self.completed:
            return
        if self.stage == 0:
            if weapons.sword.enabled and weapons.guard_held:
                self.shield_time += dt
            trainer_hits = getattr(weapons, "trainer_sword_hits", 0)
            if trainer_hits != self.trainer_hits_seen:
                self.trainer_hits_seen = trainer_hits
                if self.shield_time >= 0.25:
                    self.stage = 1
        elif self.stage == 1 and weapons.outside_warrior_arrow_hits:
            self.completed = True
