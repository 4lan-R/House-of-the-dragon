"""Regional horses. Dimensions are in blocks relative to the saddle joint."""

from dataclasses import dataclass
from math import cos, sin

from ursina import Entity

from game.entities.character.mesh import voxel_mesh


@dataclass(frozen=True)
class Coat:
    name: str
    hair: str
    mane: str
    marking: str = ""


@dataclass(frozen=True)
class Breed:
    name: str
    health: int
    saddle: float
    width: float
    length: float
    chest: float
    neck: float
    bone: float
    blanket: str
    coats: tuple[Coat, Coat, Coat]


BREEDS = {
    "King's Landing": Breed(
        "Crown Courser",
        45,
        1.06,
        0.74,
        1.78,
        0.75,
        0.90,
        0.19,
        "a4263c",
        (
            Coat("Bay", "90452c", "241b21", "ffefcc"),
            Coat("Black", "292630", "11101b"),
            Coat("Chestnut", "b85b34", "71311f", "fff1d9"),
        ),
    ),
    "Winterfell": Breed(
        "Northern Draft",
        55,
        0.97,
        0.96,
        1.91,
        0.91,
        0.78,
        0.27,
        "284669",
        (
            Coat("Snow White", "edf3f5", "a8bed4"),
            Coat("Iron Grey", "747f91", "323747", "eaf5ff"),
            Coat("Dark Bay", "58362e", "221b26", "ede8dd"),
        ),
    ),
    "Casterly Rock": Breed(
        "Lion Warhorse",
        50,
        1.03,
        0.9,
        1.78,
        0.86,
        0.85,
        0.23,
        "a02e29",
        (
            Coat("Gold", "e4ae50", "ffebaf", "fff5d7"),
            Coat("Copper", "c46a32", "7f371f"),
            Coat("Liver Chestnut", "703026", "401e1d", "f5d9a3"),
        ),
    ),
    "The Eyrie": Breed(
        "Vale Pony",
        35,
        0.77,
        0.78,
        1.43,
        0.68,
        0.61,
        0.2,
        "457cb9",
        (
            Coat("Silver", "b5bfcc", "e6eff9"),
            Coat("Slate", "505c74", "263045", "d8e8ff"),
            Coat("Cream", "f1d9ac", "b78b55", "fff6e9"),
        ),
    ),
    "High Tide": Breed(
        "Coastal Runner",
        40,
        1.12,
        0.63,
        1.85,
        0.64,
        0.77,
        0.16,
        "107b82",
        (
            Coat("Sand", "cf9e70", "533931", "fbeac9"),
            Coat("Pearl", "fff0dc", "dec49e"),
            Coat("Blue Roan", "71869c", "282d40", "dceeff"),
        ),
    ),
    "Storm's End": Breed(
        "Storm Charger",
        60,
        1.1,
        1.0,
        1.98,
        1.01,
        0.88,
        0.28,
        "166349",
        (
            Coat("Coal", "201e29", "10101a", "dfdce1"),
            Coat("Storm Grey", "52515e", "242633"),
            Coat("Seal Brown", "41282a", "19161d", "e3c6a8"),
        ),
    ),
}


def horse(b, breed, coat):
    w, length = breed.width, breed.length
    fur, mane = coat.hair, coat.mane
    # The back stays level under the saddle as chest depth and leg length vary.
    b(0, 0.3 - breed.chest / 2, 0, w, breed.chest, length, fur)
    b(
        0,
        0.26 - breed.chest / 2,
        length * 0.31,
        w + 0.06,
        breed.chest + 0.09,
        length * 0.31,
        fur,
    )
    b(0, 0.02, -length * 0.35, w + 0.04, 0.63, length * 0.32, fur)
    b(0, -0.26, -length * 0.55, 0.25, breed.saddle * 0.87, 0.21, mane)
    b(0, 0.31, 0, w + 0.16, 0.16, 0.94, breed.blanket)
    b(0, 0.4, 0, 0.62, 0.12, 0.65, "4c2b29")
    # Neck and head move together to keep the bridle and ears attached.
    neck_z = length * 0.4
    head_y = 0.19 + breed.neck * 0.72
    head_z = neck_z + 0.29
    neck_w = w * 0.64
    b(0, 0.04 + breed.neck / 2, neck_z, neck_w, breed.neck, 0.52, fur)
    b(0, 0.11 + breed.neck / 2, neck_z - 0.25, neck_w * 0.65, breed.neck, 0.15, mane)
    b(0, head_y, head_z, 0.49, 0.53, 0.81, fur)
    b(0, head_y - 0.14, head_z + 0.4, 0.46, 0.31, 0.24, "372629")
    b(0, head_y + 0.23, head_z - 0.14, 0.47, 0.13, 0.48, mane)
    if coat.marking:
        b(0, head_y + 0.11, head_z + 0.41, 0.12, 0.3, 0.035, coat.marking)
    for side in (-1, 1):
        b(side * (w / 2 + 0.1), 0.06, 0, 0.04, 0.52, 0.105, "503522")
        b(side * (w / 2 + 0.1), -0.19, 0, 0.14, 0.07, 0.32, "d3b56a")
        b(side * 0.25, head_y - 0.04, head_z + 0.22, 0.038, 0.38, 0.063, "593424")
        b(side * 0.25, head_y - 0.07, head_z + 0.22, 0.049, 0.09, 0.12, "edb748")
        b(side * 0.17, head_y + 0.31, head_z - 0.2, 0.13, 0.24, 0.16, fur)
        b(side * 0.25, head_y + 0.08, head_z + 0.11, 0.06, 0.1, 0.08, "151622")
        b(side * (w / 2 + 0.05), 0.01, 0, 0.11, 0.52, 0.78, breed.blanket)
        b(side * (w / 2 + 0.05), -0.22, 0, 0.12, 0.06, 0.78, "e3b960")


def limb(b, breed, coat, front):
    height, width = breed.saddle, breed.bone
    b(0, -height / 2, 0, width, height - 0.07, width + 0.03, coat.hair)
    if coat.marking and front or breed.bone >= 0.27:
        b(
            0,
            0.2 - height,
            0,
            width + 0.035,
            0.18,
            width + 0.055,
            coat.marking or coat.hair,
        )
    b(0, 0.075 - height, 0, width + 0.03, 0.15, width + 0.07, "2f2525")


class Horse(Entity):
    def __init__(self, parent, breed=BREEDS["King's Landing"], coat_index=0):
        coat = breed.coats[coat_index]
        super().__init__(
            add_to_scene_entities=False,
            parent=parent,
            y=breed.saddle,
            model=voxel_mesh(lambda b: horse(b, breed, coat)),
            double_sided=True,
        )
        self.breed = breed
        self.coat = coat
        self.hp = self.max_hp = breed.health
        self.phase = 0
        self.speed = 0
        self.gallop = 0
        self.hooves = []
        for side in (-1, 1):
            for end in (-1, 1):
                leg = Entity(
                    add_to_scene_entities=False,
                    parent=self,
                    x=side * breed.width * 0.33,
                    z=end * breed.length * 0.35,
                    model=voxel_mesh(
                        lambda b, front=end > 0: limb(b, breed, coat, front)
                    ),
                    double_sided=True,
                )
                self.hooves.append((leg, side, end))

    def stride(self, distance, gallop=0):
        self.gallop = gallop if distance else 0
        run = self.gallop
        self.phase += distance * (3.6 - 1.65 * run) / self.breed.saddle
        phase = self.phase
        # Fore and hind pairs gather, then extend with a leading hoof on each side.
        lift = run * (0.055 + 0.075 * cos(2 * phase))
        self.model.setY(lift)
        self.model.setP(4 * run * sin(phase))
        for leg, side, end in self.hooves:
            beat = phase + side * 0.29 + end * 0.18
            walk = side * end * 23 * sin(phase) if distance else 0
            reach = end * 39 * sin(beat) + 9 * cos(beat)
            leg.rotation_x = walk + (reach - walk) * run
            leg.y = lift + run * (
                0.12 * max(0, end * cos(beat)) - 0.08 * end * sin(phase)
            )
        return lift
