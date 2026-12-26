"""Load packaged game data without depending on the launch directory."""

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"


def load_data(relative_path):
    return json.loads((DATA / relative_path).read_text(encoding="utf-8-sig"))
