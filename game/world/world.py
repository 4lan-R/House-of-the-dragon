"""Batch terrain and give each camera obstacle its own mesh."""

from random import Random

from ursina import Entity, Mesh

from game.world import (
    dragon_pit,
    forest_trail,
    kings_landing,
    lower_ward,
    north_road,
    winterfell,
)
from game.world.arena import court, standard
from game.world.geometry import build_landscape
from game.world.layout import TERRAIN_SEED
from game.world.regions import REGIONS, ROUTES
from game.world.structures import build_structures
from game.world.vegetation import plant_trees


def build(city=None) -> tuple[Entity, list]:
    rng = Random(TERRAIN_SEED)
    vertices, triangles, colors = [], [], []
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (3, 2, 6, 7),
        (0, 3, 7, 4),
        (1, 5, 6, 2),
    ]

    boxes = None

    def block(x, y, z, w, h, d, tint):
        if boxes is not None:
            boxes.append(((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2)))
        rgb = tuple(v / 255 for v in bytes.fromhex(tint))
        corners = [
            (x + i * w / 2, y + j * h, z + k * d / 2)
            for j in (0, 1)
            for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        for face, light in zip(faces, (0.53, 1, 0.83, 0.71, 0.64, 0.91)):
            n = len(vertices)
            vertices.extend(corners[i] for i in face)
            colors.extend([tuple(c * light for c in rgb) + (1,)] * 4)
            triangles.extend([(n, n + 1, n + 2), (n, n + 2, n + 3)])

    if city in REGIONS:
        city.paving(block)
    elif city:
        city.paving(block)
        lower_ward.paving(block)
        dragon_pit.floor(block)
        for route in ROUTES:
            route.road(block, city=True)
    else:
        build_landscape(block, rng)
        court(block)
    if city not in REGIONS:
        forest_trail.floor(block, city)
    if city in (kings_landing, winterfell):
        north_road.floor(block, city is winterfell)
    world = Entity(
        model=Mesh(vertices=vertices, triangles=triangles, colors=colors),
        double_sided=True,
    )
    obstacles = []
    boxes = []
    vertices, triangles, colors = [], [], []

    def finish(kind):
        nonlocal vertices, triangles, colors, boxes
        bounds = tuple((min(axis), max(axis)) for axis in zip(*vertices))
        mesh = Mesh(vertices=vertices, triangles=triangles, colors=colors)
        item = Entity(parent=world, model=mesh, name=kind, double_sided=True)
        item.boxes = boxes
        boxes = []
        item.opacity = 1.0
        obstacles.append((item, bounds))
        vertices, triangles, colors = [], [], []

    if city in REGIONS:
        city.buildings(block, finish)
    elif city:
        city.buildings(block, finish)
        lower_ward.buildings(block, finish)
        dragon_pit.buildings(block, finish)
        for route in ROUTES:
            route.road(block, finish, city=True)
    else:
        build_structures(block, finish, rng)
        standard(block, finish)
        plant_trees(block, finish)
    if city not in REGIONS:
        forest_trail.woodland(block, finish, city)
    if city in (kings_landing, winterfell):
        north_road.scenery(block, finish, city is winterfell)
    return world, obstacles
