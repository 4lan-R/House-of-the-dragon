import re
from math import ceil

from ursina import Entity, Text, camera, color, window

from game.core.settings import GAME_TITLE, MAX_ARROWS, MAX_HEALTH, MAX_STAMINA
from game.systems.dialogue import Dialogue
from game.ui.heraldry import GOLD, lettering, pennant, tracker_art
from game.ui.heraldry import plate as art_panel

HEART = ("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")
BOLT = ("00111", "01110", "11100", "11111", "00110", "01100", "01000")


HORSE = ("0101000", "0111100", "1110110", "1111111", "1110011", "1111000", "1111100")
DRAGON = (
    "100000001",
    "110101011",
    "111111111",
    "101111101",
    "001010100",
    "000111000",
    "000010000",
)


def tile(parent, x, y, z, width, height, tint, *, left=False):
    return Entity(
        add_to_scene_entities=False,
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
        self.playback = Dialogue(audio_mix)
        self.shown = None
        plate = Entity(parent=camera.ui, position=(-0.847, 0.385, 0))
        tile(plate, 0.207, 0, 0, 0.414, 0.104, "#181422")
        tile(plate, 0.207, 0.051, -0.002, 0.414, 0.003, "#e1b66f")
        tile(plate, 0.207, -0.051, -0.002, 0.414, 0.003, "#99774f")
        self.health = Meter(plate, 0.022, HEART, "#e53c50", "#ff9290", MAX_HEALTH)
        self.stamina = Meter(plate, -0.022, BOLT, "#32bb94", "#91f3bf", MAX_STAMINA)
        self.mount_panel = Entity(parent=plate, y=-0.076, enabled=False)
        tile(self.mount_panel, 0.207, 0, 0, 0.414, 0.048, "#181422")
        tile(self.mount_panel, 0.207, -0.024, -0.002, 0.414, 0.003, "#99774f")
        self.mount_meters = []
        for icon, tint, shine in (
            (HORSE, "#e9a444", "#ffe99c"),
            (DRAGON, "#8f75ea", "#d5c2ff"),
        ):
            row = Entity(parent=self.mount_panel, enabled=False)
            self.mount_meters.append((row, Meter(row, 0, icon, tint, shine, 100)))
        self.flight_panel = Entity(parent=self.mount_panel, y=-0.048, enabled=False)
        tile(self.flight_panel, 0.207, 0, 0, 0.414, 0.048, "#181422")
        tile(self.flight_panel, 0.207, -0.024, -0.002, 0.414, 0.003, "#99774f")
        self.dragon_stamina = Meter(
            self.flight_panel, 0, BOLT, "#3aa4db", "#a5eeff", 100
        )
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
        self.capacity = MAX_ARROWS
        self.quest_panel = Entity(
            parent=camera.ui, position=(window.aspect_ratio / 2 - 0.314, 0.319, 0)
        )
        art_panel(self.quest_panel, tracker_art())
        self.crests = [
            art_panel(self.quest_panel, pennant(i), -0.211, 0.026, -0.02, 0.0008)
            for i in range(3)
        ]
        self.quest = lettering(
            self.quest_panel, -0.163, 0.05, tint=GOLD, size=0.88, bold=True
        )
        self.quest_detail = lettering(self.quest_panel, -0.163, -0.006, size=0.79)
        self.hint_time = 0
        self.quest_hint = lettering(
            self.quest_panel, -0.163, -0.058, tint=GOLD, size=0.68
        )

    def quest_objective(self, quest):
        if self.quest.text != quest.title:
            self.quest.text = quest.title
            self.quest_hint.text = f"[J]  Journal      /      {quest.gold} gold coins"
            for i, crest in enumerate(self.crests):
                crest.enabled = i == min(2, quest.chapter // 3)
        if self.quest_detail.text != quest.detail:
            self.hint_time = 0.6
            self.quest_detail.text = quest.detail
            self.quest_detail.scale = min(0.86, 0.395 / self.quest_detail.width)

    def tutorial_hint(self, game, dt):
        q = game.quest
        if self.hint_time:
            self.hint_time = max(0, self.hint_time - dt)
            self.quest_detail.x = -0.163 + 0.02 * (self.hint_time / 0.6) ** 2
        if q.finished:
            return
        message = game.tutorial.hint(game)
        text = f"[J]  Journal    /    {message}"
        if self.quest_hint.text != text:
            self.quest_hint.text = text
            self.quest_hint.scale = min(0.68, 0.395 / self.quest_hint.width)

    def location(self, label):
        self.training.enabled = bool(label)
        if label and label != self.training.text:
            self.training.text = label
            self.training.create_background(padding=(0.115, 0.032))

    def reset_dialogue(self):
        self.playback.reset()
        self.show_line(None)

    def show_line(self, line):
        if line is self.shown:
            return
        self.shown = line
        self.subtitle.enabled = line is not None
        if line is None:
            return
        self.speaker.text = line.speaker
        self.dialogue.text = line.text
        self.dialogue.y = -0.015 if line.audio else -0.033
        if not line.audio:
            for text in (self.speaker, self.dialogue):
                for path in text.text_nodes:
                    node = path.node()
                    node.setShadow(0.045, 0.045)
                    node.setShadowColor(1, 0.97, 0.85, 1)

    def greeting(self, person, dt):
        self.show_line(self.playback.greet(person, dt))

    def update_dialogue(self, combat, dt):
        self.show_line(self.playback.training(combat, dt))

    def weapon(self, equipped: str, hits: int, ammo: int) -> None:
        if self.last_weapon != (equipped, hits, ammo, self.capacity):
            self.last_weapon = (equipped, hits, ammo, self.capacity)
            self.reticle.enabled = equipped == "2"
            label = {"1": "SWORD", "2": "BOW", "": "UNARMED"}[equipped]
            self.loadout.text = (
                f"{label}     ARROWS  {ammo}/{self.capacity}     HITS  {hits}"
            )

    def mount_health(self, mount, *, dragon=False, energy=0):
        self.flight_panel.enabled = dragon
        if dragon:
            self.dragon_stamina.maximum = mount.stats.stamina
            self.dragon_stamina.set(round(energy, 6))
        self.mount_panel.enabled = mount is not None
        if mount is None:
            return
        for i, (row, meter) in enumerate(self.mount_meters):
            row.enabled = i == int(dragon)
            if row.enabled:
                if meter.maximum != mount.max_hp:
                    meter.maximum = mount.max_hp
                    meter.value = None
                meter.set(mount.hp)

    def vitals(self, health: int, stamina: float) -> None:
        self.health.set(health)
        self.stamina.set(stamina)

    def score(self, count: int, total: int) -> None:
        self.label.text = (
            f"{GAME_TITLE.upper()}    {count} / {total}"
            if count < total
            else "ALL EMBERS FOUND!"
        )
