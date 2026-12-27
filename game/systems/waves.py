"""Training progression. The host clears live attacks when combat pauses."""

from math import ceil

from game.core import settings as cfg


class Encounter:
    def __init__(self, actors, stop_attacks):
        self.actors = actors
        self.stop_attacks = stop_attacks
        swords = [n for n in actors if n.sword and not n.shield]
        bows = [n for n in actors if n.bow]
        self.roster = [
            swords[:1],
            swords[1:2] + bows[:1],
            swords[2:3] + bows[1:3],
            swords[3:] + bows[3:],
            [n for n in actors if n.shield],
        ]
        self.trainer = self.roster[-1][0]
        self.reset()

    def reset(self):
        for npc in self.actors:
            npc.waiting = True
        self.active = False
        self.waves = [list(group) for group in self.roster]
        self.wave = 0
        self.tags = 0
        self.lesson = ""
        self.break_time = 0

    @property
    def squad(self):
        if not self.trainer.waiting:
            return (self.trainer,)
        return self.waves[self.wave] if self.wave < len(self.waves) else ()

    @property
    def wave_label(self):
        if self.wave == len(self.waves):
            return "TRAINING COMPLETE"
        if not self.trainer.waiting:
            return f"SPARRING    {self.tags}/{cfg.SPARRING_HITS}"
        if self.break_time:
            return f"NEXT WAVE IN {ceil(self.break_time)}"
        if self.wave == len(self.waves) - 1:
            return "TRAINER READY"
        if not self.active:
            return f"WAVE {self.wave + 1} READY" if self.wave else ""
        remaining = sum(n.hp > 0 for n in self.waves[self.wave])
        return f"WAVE {self.wave + 1}/{len(self.waves)}    {remaining} LEFT"

    def stand_down(self):
        self.active = False
        self.stop_attacks()
        for npc in self.actors:
            if npc.hp:
                npc.waiting = True

    def engage(self, npc):
        if not npc.hp or not npc.enabled:
            return False
        if npc is self.trainer:
            if self.lesson:
                return False
            if npc.waiting:
                self.advance_wave(0)
                self.stand_down()
                npc.waiting = False
                self.active = True
            return True
        if self.active:
            return not npc.waiting
        if self.break_time or self.wave >= len(self.waves) - 1:
            return False
        # Keep wave sizes fixed while letting the hero choose the first opponent.
        squad = self.waves[self.wave]
        if npc not in squad:
            later = next(group for group in self.waves if npc in group)
            slot = next(
                (
                    i
                    for i, n in enumerate(squad)
                    if n.hp and bool(n.bow) == bool(npc.bow)
                ),
                None,
            )
            if slot is None:
                slot = next(i for i, n in enumerate(squad) if n.hp)
            later[later.index(npc)], squad[slot] = squad[slot], npc
        for member in squad:
            member.waiting = False
        self.active = True
        return True

    def advance_wave(self, dt):
        if not self.trainer.waiting:
            return True
        if self.wave >= len(self.waves) - 1:
            return False
        if self.active:
            if any(n.hp for n in self.waves[self.wave]):
                return True
            self.stand_down()
            self.break_time = cfg.WAVE_PAUSE
        if self.break_time:
            self.break_time = max(0, self.break_time - dt)
            if not self.break_time:
                self.wave += 1
                if self.wave == len(self.waves) - 1 and self.lesson:
                    self.wave += 1
        return False

    def finish_lesson(self, outcome):
        self.lesson = outcome
        self.stand_down()
        if self.wave == len(self.waves) - 1:
            self.wave += 1


class RegionalEncounter(Encounter):
    """Castle patrols and the training squad share combat but keep separate rosters."""

    def __init__(self, actors, stop_attacks):
        from game.systems.city_watch import CityWatch

        self.watch = CityWatch(
            [n for n in actors if not getattr(n, "trainee", False)], stop_attacks
        )
        super().__init__(
            [n for n in actors if getattr(n, "trainee", False)], stop_attacks
        )

    def reset(self):
        self.watch.reset()
        super().reset()

    def patrol(self, player, dt):
        self.watch.patrol(player, dt)

    def engage(self, npc):
        if npc in self.watch.actors:
            if self.active and not self.watch.active:
                return False
            self.active = self.watch.engage(npc) or self.watch.active
            return self.active
        return not self.watch.active and super().engage(npc)

    @property
    def squad(self):
        return self.watch.squad if self.watch.active else super().squad

    @property
    def wave_label(self):
        return self.watch.wave_label if self.watch.active else super().wave_label

    def advance_wave(self, dt):
        if self.watch.active:
            self.active = self.watch.advance_wave(dt)
            return self.active
        return super().advance_wave(dt)
