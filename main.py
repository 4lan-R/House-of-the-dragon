"""Launch House of Dragons."""

import argparse

from game.core.settings import GAME_TITLE, WINDOW_SIZE


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke", action="store_true", help="Run the offscreen gameplay checks"
    )
    parser.add_argument("--stats", action="store_true", help="Show frame rate")
    args = parser.parse_args()
    from ursina import Ursina, color, mouse, scene, window

    from game.core.game import Game

    app = Ursina(
        title=GAME_TITLE,
        borderless=False,
        size=WINDOW_SIZE,
        window_type="offscreen" if args.smoke else "onscreen",
        development_mode=False,
        editor_ui_enabled=False,
    )
    window.color = color.hex("#ffdfbc")
    scene.fog_color = window.color
    scene.fog_density = (23, 62)
    app.setFrameRateMeter(args.stats)
    game = Game()
    if args.smoke:
        from tests.smoke import run

        run(app, game)
    else:
        game.begin_prologue()
        mouse.locked = True
        app.run()


if __name__ == "__main__":
    main()
