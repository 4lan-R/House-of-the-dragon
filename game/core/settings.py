"""Gameplay and rendering defaults."""

from pathlib import Path

WORLD_FILE = Path(__file__).resolve().parents[2] / "data/worlds/ember_isle.json"
GAME_TITLE = "House of Dragons"
WINDOW_SIZE = (1152, 648)
MAX_DT = 0.04
WALK_SPEED = 4
RUN_SPEED = 7
JUMP_SPEED = 7.6
GRAVITY = 20
PICKUP_RADIUS = 1.65
MOUSE_SENSITIVITY = 140
DEFAULT_ZOOM = 8
MIN_ZOOM, MAX_ZOOM = 3, 13
FOV = 76
