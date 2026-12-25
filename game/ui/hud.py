from math import ceil

from ursina import Entity, Text, camera, color

from game.core.settings import GAME_TITLE, MAX_ARROWS, MAX_HEALTH, MAX_STAMINA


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
