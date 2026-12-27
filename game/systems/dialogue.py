"""Speaker selection, reading time and voice playback independent of the HUD."""

from dataclasses import dataclass
from textwrap import wrap

from game.core.data import load_data

TRAINING = load_data("dialogue/training.json")


class Proximity:
    """Keep one speaker until the player leaves or another is clearly closer."""

    def __init__(self, people, *, radius=2.05, release=2.55, margin=0.3, delay=0.38):
        self.people = people
        self.radius = radius
        self.release = release
        self.margin = margin
        self.delay = delay
        self.reset()

    def reset(self):
        self.active = None
        self.elapsed = 0

    def tick(self, hero, dt, *, enabled=True):
        nearest = (
            min(self.people, key=lambda p: p.distance(hero), default=None)
            if enabled
            else None
        )
        if nearest and nearest.distance(hero) > self.radius:
            nearest = None
        if (
            enabled
            and self.active
            and self.active.distance(hero) < self.release
            and (
                not nearest
                or self.active.distance(hero) < nearest.distance(hero) + self.margin
            )
        ):
            nearest = self.active
        if nearest is not self.active:
            self.active = nearest
            self.elapsed = 0
        self.elapsed += dt
        return nearest if self.elapsed > self.delay else None


@dataclass(frozen=True)
class Line:
    speaker: str
    text: str
    audio: str | None = None


def pages(speaker, text, width=58):
    rows = wrap(text, width)
    return [Line(speaker, "\n".join(rows[i : i + 2])) for i in range(0, len(rows), 2)]


class Dialogue:
    def __init__(self, audio):
        self.audio = audio
        self.key = None
        self.pending = []
        self.current = None
        self.remaining = 0

    def reset(self):
        self.audio.stop_line()
        self.key = None
        self.current = None
        self.pending = []
        self.remaining = 0

    def advance(self, dt):
        self.remaining -= dt
        if self.remaining <= 0:
            self.current = self.pending.pop(0) if self.pending else None
            if self.current:
                if self.current.audio:
                    self.remaining = max(
                        2.7, self.audio.speak(self.current.audio) + 0.05
                    )
                else:
                    self.remaining = max(2.4, len(self.current.text) / 16)
            elif self.audio.voice:
                self.audio.stop_line()
        return self.current

    def greet(self, person, dt):
        if person is not self.key:
            self.reset()
            self.key = person
            if person:
                self.pending = pages(person.name, person.line)
        return self.advance(dt)

    def training(self, combat, dt):
        if not combat.player.health:
            self.reset()
            return None
        encounter = combat.encounter
        trainer = encounter.trainer
        scene = encounter.lesson or (
            "opening" if trainer and not trainer.waiting else None
        )
        if scene == "opening" and (
            self.key == "guard"
            or (
                self.key == "opening"
                and not self.pending
                and self.remaining <= 0
                and trainer.guard > 0.65
            )
        ):
            scene = "guard"
        if scene != self.key:
            self.reset()
            self.key = scene
            if scene:
                title = getattr(trainer, "title", "Daemon")
                self.pending = [
                    Line(
                        title if name == "Daemon" else name,
                        text,
                        f"{scene}-{i}" if title == "Daemon" else None,
                    )
                    for i, (name, text) in enumerate(TRAINING[scene])
                ]
        return self.advance(dt)
