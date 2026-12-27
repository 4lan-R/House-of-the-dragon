"""Shared horse rig for stables, road patrols and mounted guards."""

from math import sin

from ursina import Entity

from game.entities.character.mesh import voxel_mesh

COATS = ("844630", "dccfb6", "362c32")
SADDLE = 0.95


def horse(b, coat):
    b(0, -0.06, 0, 0.75, 0.73, 1.74, coat)
    b(0, 0.38, 0.71, 0.48, 0.82, 0.52, coat)
    b(0, 0.72, 0.99, 0.49, 0.53, 0.81, coat)
    b(0, 0.58, 1.39, 0.46, 0.31, 0.24, "372629")
    b(0, 0.46, 0.47, 0.25, 0.97, 0.14, "352229")
    b(0, -0.32, -0.94, 0.23, 0.98, 0.21, "352229")
    b(0, 0.3, 0, 0.92, 0.16, 0.94, "283d64")
    for side in (-1, 1):
        b(side * 0.49, 0.06, 0, 0.04, 0.52, 0.105, "503522")
        b(side * 0.49, -0.19, 0, 0.14, 0.07, 0.32, "d3b56a")
        b(side * 0.25, 0.68, 1.21, 0.038, 0.38, 0.063, "593424")
        b(side * 0.25, 0.65, 1.21, 0.049, 0.09, 0.12, "edb748")
        b(side * 0.17, 1.03, 0.79, 0.13, 0.24, 0.16, "623428")
        b(side * 0.25, 0.8, 1.1, 0.06, 0.1, 0.08, "151622")
        b(side * 0.43, 0.01, 0, 0.11, 0.52, 0.78, "c89a43")


def limb(b, coat):
    b(0, -0.45, 0, 0.19, 0.89, 0.22, coat)
    b(0, -0.87, 0, 0.22, 0.15, 0.26, "2f2525")


class Horse(Entity):
    def __init__(self, parent, coat=COATS[0]):
        super().__init__(
            parent=parent,
            y=SADDLE,
            model=voxel_mesh(lambda b: horse(b, coat)),
            double_sided=True,
        )
        self.hp = self.max_hp = 100
        self.phase = 0
        self.hooves = []
        for side in (-1, 1):
            for end in (-1, 1):
                leg = Entity(
                    parent=self,
                    x=side * 0.25,
                    z=end * 0.62,
                    model=voxel_mesh(lambda b: limb(b, coat)),
                    double_sided=True,
                )
                self.hooves.append((leg, side * end))

    def stride(self, distance):
        self.phase += distance * 3.6
        for leg, sign in self.hooves:
            leg.rotation_x = sign * 23 * sin(self.phase) if distance else 0
