"""Named court members, seating order and proportions."""

from game.core.data import load_data

from .style import PEOPLE, appearance

COURT = load_data("characters/court.json")
LORDS = tuple(
    (
        row["name"],
        appearance(row["appearance"]),
        row["cloth"],
        row["trim"],
        row["symbol"],
        row["beard"],
    )
    for row in COURT["lords"]
)
LORD_BUILDS = {row["symbol"]: tuple(row["build"]) for row in COURT["lords"]}
ROYALS = tuple(
    (row["name"], PEOPLE[row["name"]] if row["seated"] else None)
    for row in COURT["royals"]
)
ROYAL_SCALE = {row["name"]: row["scale"] for row in COURT["royals"]}
