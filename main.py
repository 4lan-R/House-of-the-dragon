"""Launch House of Dragons."""

import argparse
from pathlib import Path

from game.core.settings import GAME_TITLE, WINDOW_SIZE


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke", action="store_true", help="Run the offscreen gameplay checks"
    )
    parser.add_argument("--check-launch", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--stats", action="store_true", help="Show frame rate")
    args = parser.parse_args()
    from ursina import Ursina, color, scene, window

    from game.core.game import Game
    from game.ui.menu import set_cursor_lock

    offscreen = args.smoke or args.check_launch
    app = Ursina(
        title=GAME_TITLE,
        fullscreen=not offscreen,
        borderless=not offscreen,
        size=WINDOW_SIZE if offscreen else None,
        window_type="offscreen" if offscreen else "onscreen",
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
        if args.check_launch:
            game.begin_prologue()
            game.prologue.advance(0.1)
            app.graphicsEngine.renderFrame()
            return
        game.start_campaign(Path.home() / ".house-of-dragons" / "quests.json")
        set_cursor_lock(True)
        app.run()


if __name__ == "__main__":
    import sys

    if "--check-launch" in sys.argv:
        import traceback

        try:
            main()
        except Exception as exc:
            with open("launch-error.txt", "w", encoding="utf-8") as log:
                traceback.print_exc(file=log)
            raise SystemExit(1) from exc
    else:
        main()
