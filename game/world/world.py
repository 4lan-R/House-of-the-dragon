"""Batch terrain and give each camera obstacle its own mesh."""

from random import Random

from ursina import Entity, Mesh, destroy

from game.entities.detail import with_detail
from game.world import kings_landing, ocean
from game.world.catalog import WORLDS
from game.world.frontier import ORIGIN, ROCKS, absolute
from game.world.layout import TERRAIN_SEED


def voxel(vertices, triangles, colors, x, y, z, w, h, d, tint):
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (3, 2, 6, 7),
        (0, 3, 7, 4),
        (1, 5, 6, 2),
    ]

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


class RidgeStream:
    """Stream shared mountain meshes around the current camera district."""

    def __init__(self):
        self.tiles = {}
        self.visible = {}
        self.last = None
        for block in ROCKS:
            x, y, z, w, _h, d, tint = block
            blocks = self.tiles.setdefault((round(x / 48), round(z / 48)), [])
            blocks.append(block)
            if not y:
                blocks.append((x, -9, z, w, 9, d, tint))

    def follow(self, level, body):
        gx, gz = absolute(level.district, body.x, body.z)
        key = level, round(gx / 12), round(gz / 12)
        if self.last == key:
            return
        self.last = key
        ox, oz = ORIGIN[level.district]
        for tile, blocks in self.tiles.items():
            x, z = tile
            if max(abs(x * 48 - gx), abs(z * 48 - gz)) > 225:
                if tile in self.visible:
                    destroy(self.visible.pop(tile))
                continue
            if tile not in self.visible:
                vertices, triangles, colors = [], [], []
                for block in blocks:
                    voxel(vertices, triangles, colors, *block)
                mesh = Mesh(vertices=vertices, triangles=triangles, colors=colors)
                self.visible[tile] = Entity(
                    add_to_scene_entities=False,
                    parent=level.world,
                    model=mesh,
                    double_sided=True,
                )
            item = self.visible[tile]
            item.parent = level.world
            item.position = (-ox, 0, -oz)


def build(city=None) -> tuple[Entity, list]:
    rng = Random(TERRAIN_SEED)
    # Keep ground in separate meshes so the renderer can discard whole
    # tiles outside the view, even when a road crosses a district boundary.
    tiles = {}

    def terrain(x, y, z, w, h, d, tint):
        key = round(x / 48), round(z / 48)
        if key not in tiles:
            tiles[key] = ([], [], [])
        voxel(*tiles[key], x, y, z, w, h, d, tint)

    spec = WORLDS[city]
    if city is kings_landing:
        ocean.coast(terrain)
    spec.floor(terrain, rng)
    world = Entity(add_to_scene_entities=False)
    for points, faces, tints in tiles.values():
        Entity(
            parent=world,
            add_to_scene_entities=False,
            model=Mesh(vertices=points, triangles=faces, colors=tints),
            double_sided=True,
        )
    tiles.clear()
    if city is kings_landing:
        ocean.Ocean(world)
    obstacles = []
    boxes = []
    vertices, triangles, colors = [], [], []

    def block(x, y, z, w, h, d, tint):
        boxes.append(((x - w / 2, x + w / 2), (y, y + h), (z - d / 2, z + d / 2)))
        voxel(vertices, triangles, colors, x, y, z, w, h, d, tint)

    def finish(kind):
        nonlocal vertices, triangles, colors, boxes
        bounds = tuple((min(axis), max(axis)) for axis in zip(*vertices))
        mesh = Mesh(vertices=vertices, triangles=triangles, colors=colors)
        if kind in ("house", "cottage"):
            center = tuple((low + high) / 2 for low, high in bounds)
            mesh = with_detail(mesh, 52, 0.45, center)
        item = Entity(
            add_to_scene_entities=False,
            parent=world,
            model=mesh,
            name=kind,
            double_sided=True,
        )
        item.boxes = boxes
        boxes = []
        item.opacity = 1.0
        obstacles.append((item, bounds))
        vertices, triangles, colors = [], [], []

    spec.structures(block, finish, rng)
    return world, obstacles
