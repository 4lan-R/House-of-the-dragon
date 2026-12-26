import json
import re
import textwrap
from math import ceil
from pathlib import Path

from ursina import Entity, Text, camera, color

from game.core.settings import GAME_TITLE, MAX_ARROWS, MAX_HEALTH, MAX_STAMINA

DIALOGUE = json.loads(
    (Path(__file__).resolve().parents[2] / "data/dialogue/training.json").read_text(
        encoding="utf8"
    )
)


HEART = ("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")
BOLT = ("00111", "01110", "11100", "11111", "00110", "01100", "01000")


def tile(parent, x, y, z, width, height, tint, *, left=False):
    return Entity(
        parent=parent,
        model="quad",
        position=(x, y, z),
        origin=(-0.5, 0) if left else (0, 0),
        scale=(width, height),
        color=color.hex(tint),
    )


class Meter:
    width = 0.278

    def __init__(self, parent, y, icon, tint, shine, maximum):
        self.maximum = maximum
        self.value = None
        row = Entity(parent=parent, y=y)
        # Build each pixel icon from horizontal runs.
        for i, line in enumerate(icon):
            for run in re.finditer("1+", line):
                x = (run.start() + run.end() - len(line)) * 0.0025
                tile(
                    row,
                    0.033 + x,
                    ((len(icon) - 1) / 2 - i) * 0.005,
                    -0.012,
                    len(run.group()) * 0.005,
                    0.0051,
                    shine if i < 2 else tint,
                )
        track = Entity(parent=row, x=0.065)
        tile(track, -0.004, 0, -0.003, self.width + 0.008, 0.029, "#99774f", left=True)
        tile(track, -0.002, 0, -0.005, self.width + 0.004, 0.025, "#100f19", left=True)
        tile(track, 0, 0, -0.007, self.width, 0.019, "#423645", left=True)
        self.fill = tile(track, 0, 0, -0.009, self.width, 0.019, tint, left=True)
        tile(self.fill, 0.5, 0.39, -0.002, 1, 0.22, shine)
        for n in range(1, 4):
            tile(track, self.width * n / 4, 0, -0.014, 0.0025, 0.019, "#251c29")
        self.number = Text(
            parent=row,
            position=(0.397, 0, -0.012),
            origin=(0.5, 0),
            scale=0.91,
            color=color.hex("#fff2d7"),
        )

    def set(self, amount):
        value = max(0, min(self.maximum, ceil(amount)))
        if value == self.value:
            return
        self.value = value
        self.fill.enabled = value > 0
        self.fill.scale_x = self.width * value / self.maximum
        self.number.text = str(value)


class Hud:
    def __init__(self, audio_mix):
        self.audio_mix = audio_mix
        plate = Entity(parent=camera.ui, position=(-0.847, 0.385, 0))
        tile(plate, 0.207, 0, 0, 0.414, 0.104, "#181422")
        tile(plate, 0.207, 0.051, -0.002, 0.414, 0.003, "#e1b66f")
        tile(plate, 0.207, -0.051, -0.002, 0.414, 0.003, "#99774f")
        self.health = Meter(plate, 0.022, HEART, "#e53c50", "#ff9290", MAX_HEALTH)
        self.stamina = Meter(plate, -0.022, BOLT, "#32bb94", "#91f3bf", MAX_STAMINA)
        self.defeat = Text(
            text="You fell. Press R to restart",
            origin=(0, 0),
            y=0.27,
            background=True,
            enabled=False,
        )
        tile(plate, 0.207, 0.073, 0, 0.414, 0.042, "#181422")
        self.label = Text(
            parent=plate,
            position=(0.016, 0.073, -0.012),
            origin=(-0.5, 0),
            scale=0.93,
            color=color.hex("#f5d49d"),
        )
        tile(camera.ui, 0.645, 0.46, 0, 0.408, 0.046, "#181422")
        self.loadout = Text(
            position=(0.645, 0.46, -0.012),
            origin=(0, 0),
            scale=0.89,
            color=color.hex("#f5d49d"),
        )
        self.reticle = Text(text="+", origin=(0, 0), scale=1.5, color=color.white)
        self.last_weapon = None
        self.wave = Text(origin=(0, 0), y=0.46, scale=0.98, color=color.hex("#28283d"))
        self.subtitle = Entity(parent=camera.ui, y=-0.347, enabled=False)
        self.speaker = Text(
            parent=self.subtitle,
            origin=(0, 0),
            position=(0, 0.021, -0.01),
            scale=0.84,
            color=color.black,
        )
        self.dialogue = Text(
            parent=self.subtitle,
            origin=(0, 0),
            position=(0, -0.015, -0.01),
            scale=1.25,
            color=color.black,
        )
        self.training = Text(
            text="TRAINING PIT",
            origin=(0, 0),
            y=0.405,
            scale=0.82,
            background=True,
            enabled=False,
        )

    def location(self, label):
        self.training.enabled = bool(label)
        if label and label != self.training.text:
            self.training.text = label
            self.training.create_background(padding=(0.115, 0.032))

    def reset_dialogue(self):
        self.audio_mix.stop_line()
        self.subtitle.enabled = False
        self.dialogue.y = -0.015
        self.scene_key = None
        self.lines = []
        self.line_time = 0

    def court_dialogue(self, person, dt):
        if person is not self.scene_key:
            self.reset_dialogue()
            if person:
                self.scene_key = person
                self.speaker.text = person.name
                rows = textwrap.wrap(person.line, 58)
                self.lines = [
                    "\n".join(rows[i : i + 2]) for i in range(0, len(rows), 2)
                ]
        if not person:
            return
        self.line_time -= dt
        if self.line_time <= 0:
            self.subtitle.enabled = bool(self.lines)
            if self.lines:
                self.dialogue.text = self.lines.pop(0)
                self.dialogue.y = -0.033
                for text in (self.speaker, self.dialogue):
                    for path in text.text_nodes:
                        node = path.node()
                        node.setShadow(0.045, 0.045)
                        node.setShadowColor(1, 0.97, 0.85, 1)
                self.line_time = max(2.4, len(self.dialogue.text) / 16)

    def update_dialogue(self, combat, dt):
        if not combat.player.health:
            self.reset_dialogue()
            return
        scene = combat.encounter.lesson or (
            "opening"
            if combat.encounter.trainer and not combat.encounter.trainer.waiting
            else None
        )
        if scene == "opening" and (
            self.scene_key == "guard"
            or (
                self.scene_key == "opening"
                and not self.lines
                and self.line_time <= 0
                and combat.encounter.trainer.guard > 0.65
            )
        ):
            scene = "guard"
        if scene != self.scene_key:
            self.audio_mix.stop_line()
            self.scene_key = scene
            self.line_time = 0
            self.lines = list(DIALOGUE[scene]) if scene else []
        self.line_time -= dt
        if self.line_time > 0:
            return
        self.subtitle.enabled = bool(self.lines)
        if self.lines:
            index = len(DIALOGUE[scene]) - len(self.lines)
            self.speaker.text, self.dialogue.text = self.lines.pop(0)
            duration = self.audio_mix.speak(f"{scene}-{index}")
            self.line_time = max(2.7, duration + 0.05)
        elif self.audio_mix.voice:
            self.audio_mix.stop_line()

    def weapon(self, equipped: str, hits: int, ammo: int) -> None:
        if self.last_weapon != (equipped, hits, ammo):
            self.last_weapon = (equipped, hits, ammo)
            self.reticle.enabled = equipped == "2"
            label = {"1": "SWORD", "2": "BOW", "": "UNARMED"}[equipped]
            self.loadout.text = (
                f"{label}     ARROWS  {ammo}/{MAX_ARROWS}     HITS  {hits}"
            )

    def vitals(self, health: int, stamina: float) -> None:
        self.health.set(health)
        self.stamina.set(stamina)

    def score(self, count: int, total: int) -> None:
        self.label.text = (
            f"{GAME_TITLE.upper()}    {count} / {total}"
            if count < total
            else "ALL EMBERS FOUND!"
        )
