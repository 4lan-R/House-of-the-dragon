"""Regional court and garrison posts, relative to the courtyard centres."""

from math import hypot, sin

from ursina import Entity

from game.entities.character.clothing import HOUSE_COLORS
from game.entities.character.mesh import voxel_mesh
from game.entities.guards import guard_style
from game.entities.resident import Resident
from game.world import standards
from game.world.riverlands import SITES

COURTS = {
    "Highgarden": (("Lady Senna Tyrell, Regent / Infant Lord Corin Tyrell", 3, 7),),
    "Oldtown": (
        ("Lord Aldren Hightower", 4, 4),
        ("Ser Torren Hightower", -4, 4),
        ("Willem Hightower", -4, 8),
    ),
    "Sunspear": (("Prince Tavren Martell", -4, 4), ("Princess Nerina Martell", 4, 4)),
    "Pyke": (("Lord Rurik Greyjoy, the Storm Kraken", 0, -5),),
    "Riverrun": (
        ("Lord Edric Tully", 4, 5),
        ("Mara Tully", 8, 5),
        ("Daven Tully", 4, 8),
        ("Oren Tully", 8, 8),
    ),
    "Harrenhal": (("Lord Hadren Strong", 4, 5), ("Castellan Perrin Strong", 8, 5)),
}


def posts():
    for site, members in COURTS.items():
        x, z = (SITES | standards.SITES)[site]
        for i, (title, dx, dz) in enumerate(members):
            yield (
                title,
                x + dx,
                z + dz,
                i,
                standards.HOUSES.get(site, "tully" if site == "Riverrun" else "strong"),
            )


def nearby_title(x, z):
    if x < -100:
        distance, title = min(
            (hypot(x - a, z - c), title) for title, a, c, _, _ in posts()
        )
        if distance < 2.8:
            return title.upper()


def mantle(b, outfit, lord):
    strong = outfit == "strong"
    cloth = "292730" if strong else "b0223a"
    trim = "85828a" if strong else "d9eaff"
    if outfit in HOUSE_COLORS:
        robe, _, trim, cloth = HOUSE_COLORS[outfit]
        if outfit in ("tyrell", "martell"):
            b(0, 0.4, 0, 0.71, 0.62, 0.48, robe)
            b(0, 0.13, 0, 0.74, 0.055, 0.5, trim)
    if outfit == "tyrell":
        # Infant lord wrapped in a gold-edged green blanket.
        b(0, 0.88, 0.43, 0.78, 0.32, 0.32, "24653a")
        b(0.07, 0.88, 0.44, 0.06, 0.35, 0.34, "ffd75d")
        b(-0.26, 1.03, 0.48, 0.3, 0.3, 0.28, "fff3cf")
        b(-0.26, 1.03, 0.58, 0.22, 0.21, 0.12, "e8ad84")
        for dx in (-0.05, 0.05):
            b(-0.26 + dx, 1.05, 0.65, 0.04, 0.02, 0.02, "382527")
    b(0, 0.65, -0.32, 0.79, 1.02, 0.12, cloth)
    if strong:
        b(0, 0.43, 0, 0.68, 0.59, 0.45, "34303b")
    if lord:
        for s in (-1, 1):
            b(0.37 * s, 1.1, 0, 0.31, 0.17, 0.53, trim)
            b(0.23 * s, 1, 0.27, 0.09, 0.09, 0.06, trim)


class Noble(Resident):
    def __init__(self, parent, title, x, z, i, outfit):
        super().__init__(parent, i, x, z, style=guard_style(i + 2, outfit))
        self.name = title
        self.rotation_y = 180
        cape = Entity(
            parent=self,
            model=voxel_mesh(lambda b: mantle(b, outfit, i == 0)),
            double_sided=True,
        )
        self.fade_parts += (cape,)

    def walk(self, hero, dt):
        self.phase += dt
        self.head.rotation_y = 12 * sin(self.phase)


def household(parent):
    for post in posts():
        yield Noble(parent, *post)
