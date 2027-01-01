"""Small pools of overlapping world sounds, mixed relative to the hero."""

from math import tau
from pathlib import Path
from time import monotonic

from panda3d.core import Filename
from ursina import application

ROOT = Path(__file__).resolve().parents[2] / "data" / "audio"
GAIN = {
    "swing": 0.48,
    "bow": 0.54,
    "impact": 0.45,
    "block": 0.48,
    "roar": 0.6,
    "wing": 0.26,
}


def load(name):
    return application.base.loader.loadSfx(
        Filename.fromOsSpecific(str(ROOT / f"{name}.wav"))
    )


def play(name, source=None, *, rate=1, gain=1):
    mixer = getattr(application.base, "world_audio", None)
    if mixer:
        mixer.effect(name, source, rate, gain)


class WorldAudio:
    def __init__(self, body):
        self.body = body
        self.pools = {name: [load(name) for _ in range(3)] for name in GAIN}
        self.last = {}
        self.score = load("score")
        self.score.setLoop(True)
        self.volume = 0.09
        self.score.setVolume(self.volume)
        self.score.play()
        self.fire = load("fire")
        self.fire.setLoop(True)
        self.burning = False
        self.wing = None
        self.lines = {path.stem: load(path.stem) for path in ROOT.glob("*-[0-9].wav")}
        self.voice = None
        self.paused_at = None
        application.base.world_audio = self

    def stop_line(self):
        if self.voice:
            self.voice.stop()
        self.voice = None
        self.paused_at = None

    def speak(self, key):
        self.stop_line()
        self.voice = self.lines.get(key)
        if self.voice:
            self.voice.setVolume(0.83)
            self.voice.play()
            return self.voice.length()
        return 0

    def pause_line(self, paused):
        if not self.voice:
            return
        if paused and self.voice.status() == self.voice.PLAYING:
            self.paused_at = self.voice.getTime()
            self.voice.stop()
        elif not paused and self.paused_at is not None:
            self.voice.setTime(self.paused_at)
            self.voice.play()
            self.paused_at = None

    def attenuation(self, source):
        return (
            1
            if source is None
            else 1 / (1 + ((source - self.body.position).length() / 14) ** 2)
        )

    def effect(self, name, source, rate, gain):
        now = monotonic()
        if now - self.last.get(name, -1) < (0.7 if name == "roar" else 0.045):
            return
        volume = GAIN[name] * gain * self.attenuation(source)
        if volume < 0.015:
            return
        self.last[name] = now
        sounds = self.pools[name]
        sound = sounds.pop(0)
        sounds.append(sound)
        sound.setVolume(volume)
        sound.setPlayRate(rate)
        sound.play()

    def update(self, g, dt):
        target = 0.065 if g.menu.page else 0.10 if g.prologue or self.voice else 0.23
        self.volume += (target - self.volume) * min(1, dt * 3)
        self.score.setVolume(self.volume)
        fire = 0
        phase = None
        if g.prologue:
            if g.prologue.index == 0:
                phase = g.prologue.elapsed * 0.68
        elif not g.menu.page and g.player.health:
            if g.ride and g.ride.active:
                fire = float(g.ride.attacks.firing)
                if g.ride.gliding:
                    if self.wing is not None:
                        for sound in self.pools["wing"]:
                            sound.stop()
                elif g.ride.spread > 0.6:
                    phase = g.ride.time
            elif g.level.school:
                for dragon in g.level.school.dragons:
                    if dragon.fire[0].enabled:
                        fire = max(fire, self.attenuation(dragon.position))
        if fire:
            self.fire.setVolume(0.32 * fire)
            if not self.burning:
                self.fire.play()
        elif self.burning:
            self.fire.stop()
        self.burning = bool(fire)
        beat = int(phase * 7 / tau) if phase is not None else None
        if beat is not None and beat != self.wing:
            play("wing", gain=0.35 if g.prologue else 1)
        self.wing = beat
