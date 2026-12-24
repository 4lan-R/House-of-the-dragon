from ursina import Text, color

from game.core.settings import GAME_TITLE


class Hud:
    def __init__(self):
        self.label = Text(
            position=(-0.84, 0.46), scale=1.15, color=color.hex("#28283d")
        )
        self.help = Text(
            text="WASD  Move     Shift  Run     Space  Jump     Mouse  Look     R  Reset",
            origin=(0, 0),
            y=-0.45,
            scale=0.92,
            background=True,
        )

    def score(self, count: int, total: int) -> None:
        self.label.text = (
            f"{GAME_TITLE.upper()}    {count} / {total}"
            if count < total
            else "ALL EMBERS FOUND!    R to replay"
        )
