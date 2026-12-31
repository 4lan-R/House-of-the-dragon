"""Run with python -m tests.transitions to compare matching views at borders."""

from math import cos, dist, radians, sin

from ursina import Ursina, camera, scene

from game.core.game import Game
from game.core.input import Controls
from game.world import forest_trail, north_road, winterfell
from game.world.frontier import ORIGIN
from game.world.realms import HANDOFF
from game.world.regions import ROUTES


def run():
    app = Ursina(
        window_type="offscreen",
        size=(640, 360),
        development_mode=False,
        editor_ui_enabled=False,
    )
    game = Game()
    camera.ui.enabled = False
    body = game.player.body

    def frame(x, z, yaw):
        ox, oz = ORIGIN[game.level.district]
        angle = radians(yaw)
        camera.position = (x - ox - 14 * sin(angle), 12, z - oz - 14 * cos(angle))
        camera.rotation = (8, yaw, 0)
        scene.fog_density = (68, 172)
        app.graphicsEngine.renderFrame()
        app.graphicsEngine.renderFrame()
        return bytes(app.win.getScreenshot().getRamImageAs("RGB"))

    def compare(x, z, yaw, destination):
        ox, oz = ORIGIN[game.level.district]
        body.position = (x - ox, 0, z - oz)
        game.ridges.follow(game.level, body)
        before = frame(x, z, yaw)
        assert game.cross_trail(body)
        assert game.level.district is destination
        after = frame(x, z, yaw)
        assert len(before) == len(after) > 0 and max(before) - min(before) > 40
        changed = sum(abs(a - b) > 24 for a, b in zip(before, after)) / len(before)
        print(
            game.level.district.NAME if game.level.district else "Pit",
            f"{changed:.2%} changed",
            flush=True,
        )
        assert changed < 0.02
        game.atmosphere(0.04)

    for r in ROUTES:
        game.start_city()
        for distance, heading, target in [
            (HANDOFF + 1, r.yaw, r),
            (HANDOFF - 4, r.yaw + 180, game.city.district),
        ]:
            x, z = r.xy(0, distance)
            compare(x, z + r.shift, heading, target)
    game.start_city()
    compare(-78, 105, 0, winterfell)
    compare(-78, 101, 180, game.city.district)
    compare(-41, north_road.FORK, -90, winterfell)
    snow = game.level.weather
    for _ in range(10):
        snow.tick(body, 0.04)
        game.atmosphere(0.04)
    intensity = snow.intensity
    compare(-35, north_road.FORK, 90, game.city.district)
    assert 0 < snow.intensity < intensity
    for _ in range(40):
        game.atmosphere(0.04)
    assert not any(layer.enabled for layer in snow.layers)
    mid = forest_trail.SOUTH + forest_trail.LENGTH / 2
    compare(0, mid + 4, 0, None)
    compare(0, mid - 4, 180, game.city.district)

    # Fly across the Eyrie border well away from its bridge. Use the real
    # chase camera here, without repositioning it between frames.
    game.start_dragon_pit()
    dragon = game.ride.dragon
    body.position = dragon.position
    assert game.ride.mount(game)
    game.ride.phase = "air"
    game.ride.time = 1
    dragon.position = (HANDOFF - 13, 30, ROUTES[1].shift + 18)
    game.view.yaw = dragon.rotation_y = 90
    previous = None
    for _ in range(45):
        old = game.level
        game.tick(Controls(forward=1), 0.04)
        ox, oz = ORIGIN[game.level.district]
        point = (camera.x + ox, camera.y, camera.z + oz)
        if old is not game.level:
            assert previous and dist(previous, point) < 1.5, (previous, point)
        previous = point
    assert game.level.region is ROUTES[1] and game.ride.level is game.level
    print("Off-road chase camera passed")


if __name__ == "__main__":
    run()
