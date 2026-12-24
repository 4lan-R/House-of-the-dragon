from ursina import Entity, application, time

from game.camera.third_person import ThirdPersonCamera
from game.core.input import Controls, read_controls
from game.core.settings import MAX_DT
from game.entities.embers import Embers
from game.entities.player import Player
from game.ui.hud import Hud
from game.world.world import build


class Game(Entity):
    """Ursina dispatches input and update to this scene entity."""

    def __init__(self):
        super().__init__()
        self.world, obstacles = build()
        self.player = Player()
        self.embers = Embers()
        self.hud = Hud()
        self.view = ThirdPersonCamera(obstacles)
        self.reset()

    def reset(self) -> None:
        self.player.reset()
        self.embers.reset()
        self.view.reset()
        self.hud.score(0, len(self.embers.items))
        self.view.follow(self.player.body.position, 0)

    def input(self, key: str) -> None:
        if key == "escape":
            application.quit()
        elif key == "r":
            self.reset()
        elif key == "space":
            self.player.jump()
        elif key in ("scroll up", "scroll down"):
            self.view.scroll(1 if key == "scroll down" else -1)

    def update(self) -> None:
        self.tick(read_controls(), time.dt)

    def tick(self, controls: Controls, dt: float) -> None:
        dt = min(dt, MAX_DT)
        self.view.look(controls.look_x, controls.look_y)
        self.player.move(controls, self.view.yaw, dt)
        position = self.player.body.position
        if self.embers.tick(position, dt):
            self.hud.score(self.embers.count, len(self.embers.items))
        self.view.follow(position, dt)
