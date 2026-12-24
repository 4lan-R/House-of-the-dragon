"""Read the selected world's layout once, independent of the working directory."""

import json

from game.core.settings import WORLD_FILE

_layout = json.loads(WORLD_FILE.read_text(encoding="utf-8-sig"))
LIMIT: int = _layout["limit"]
SPAWN = tuple(_layout["spawn"])
EMBERS = tuple(map(tuple, _layout["embers"]))
WALLS = tuple(map(tuple, _layout["walls"]))
TOWERS = tuple(map(tuple, _layout["towers"]))
FOREST_SEED: int = _layout["forest_seed"]
TERRAIN_SEED: int = _layout["terrain_seed"]
