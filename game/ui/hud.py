import json
from math import ceil
from pathlib import Path

from ursina import Entity, Text, camera, color

from game.core.settings import GAME_TITLE, MAX_ARROWS, MAX_HEALTH, MAX_STAMINA

DIALOGUE = json.loads(
    (Path(__file__).resolve().parents[2] / "data/dialogue/training.json").read_text(
        encoding="utf8"
    )
)


class Meter:
    def __init__(self, name: str, y: float, tint: str, maximum: int):
        self.maximum = maximum
        self.value = None
        Text(
            text=name,
            position=(-0.835, y, -0.02),
            origin=(-0.5, 0),
            scale=0.83,
            color=color.hex("#fff2d6"),
        )
        self.number = Text(position=(-0.452, y, -0.02), origin=(0.5, 0), scale=0.83)
        Entity(
            parent=camera.ui,
            model="quad",
            position=(-0.699, y, -0.01),
            origin=(-0.5, 0),
            scale=(0.184, 0.017),
            color=color.hex("#494050"),
        )
        self.fill = Entity(
            parent=camera.ui,
            model="quad",
            position=(-0.699, y, -0.02),
            origin=(-0.5, 0),
            scale=(0.184, 0.017),
            color=color.hex(tint),
        )

    def set(self, amount: float) -> None:
        value = ceil(amount)
        if value != self.value:
            self.value = value
            self.fill.enabled = value > 0
            self.fill.scale_x = 0.184 * value / self.maximum
            self.number.text = str(value)


class Hud:
    def __init__(self):
        Entity(
            parent=camera.ui,
            model="quad",
            position=(-0.644, 0.367, 0),
            scale=(0.425, 0.09),
            color=color.hex("#231e30"),
        )
        self.health = Meter("HEALTH", 0.385, "#ff5265", MAX_HEALTH)
        self.stamina = Meter("STAMINA", 0.349, "#5ddca3", MAX_STAMINA)
        self.defeat = Text(
            text="You fell. Press R to restart",
            origin=(0, 0),
            y=0.27,
            background=True,
            enabled=False,
        )
        self.label = Text(
            position=(-0.84, 0.46), scale=1.15, color=color.hex("#28283d")
        )
        self.loadout = Text(
            position=(0.84, 0.46),
            origin=(0.5, 0),
            scale=0.93,
            color=color.hex("#28283d"),
        )
        self.reticle = Text(text="+", origin=(0, 0), scale=1.5, color=color.white)
        self.last_weapon = None
        self.wave = Text(origin=(0, 0), y=0.46, scale=0.98, color=color.hex("#28283d"))
        self.subtitle = Entity(parent=camera.ui, y=-0.347, enabled=False)
        self.caption_bg = Entity(
            parent=self.subtitle,
            model="quad",
            scale=(0.64, 0.099),
            color=color.hex("#fff8e6"),
        )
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
            text="TRAINING GROUND     E  Refill arrows     F  Guard drill",
            origin=(0, 0),
            y=0.405,
            scale=0.82,
            background=True,
            enabled=False,
        )
        self.help = Text(
            text="WASD  Move    Shift  Run    Space  Jump    1  Sword    2  Bow    X  Attack    Z  Block    O  Lock    R  Reset",
            origin=(0, 0),
            y=-0.45,
            scale=0.92,
            background=True,
        )

    def reset_dialogue(self):
        self.subtitle.enabled = False
        self.scene_key = None
        self.lines = []
        self.line_time = 0

    def update_dialogue(self, combat, dt):
        if not combat.player.health:
            self.reset_dialogue()
            return
        scene = combat.encounter.lesson or (
            "opening" if not combat.encounter.trainer.waiting else None
        )
        if scene != self.scene_key:
            self.scene_key = scene
            self.line_time = 0
            self.lines = list(DIALOGUE[scene]) if scene else []
        self.line_time -= dt
        if self.line_time > 0:
            return
        self.subtitle.enabled = bool(self.lines)
        if self.lines:
            self.speaker.text, self.dialogue.text = self.lines.pop(0)
            self.caption_bg.scale_x = (
                max(self.speaker.width, self.dialogue.width) + 0.09
            )
            self.line_time = 2.7

    def weapon(self, bow: bool, hits: int, ammo: int) -> None:
        if self.last_weapon != (bow, hits, ammo):
            self.last_weapon = (bow, hits, ammo)
            self.reticle.enabled = bow
            self.loadout.text = f"{'BOW' if bow else 'SWORD'}     ARROWS  {ammo}/{MAX_ARROWS}     HITS  {hits}"

    def vitals(self, health: int, stamina: float) -> None:
        self.health.set(health)
        self.stamina.set(stamina)

    def score(self, count: int, total: int) -> None:
        self.label.text = (
            f"{GAME_TITLE.upper()}    {count} / {total}"
            if count < total
            else "ALL EMBERS FOUND!    R to replay"
        )
