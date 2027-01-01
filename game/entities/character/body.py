"""Build local meshes once for matching costume pieces."""

from functools import lru_cache

from game.entities.detail import with_detail

from .clothing import OUTFITS, boots, sleeve
from .face import draw_face
from .hair import draw_hair
from .mesh import voxel_mesh
from .style import Appearance


@lru_cache(maxsize=64)
def head(style: Appearance):
    def draw(box):
        draw_face(box, style)
        draw_hair(box, style)

    return with_detail(voxel_mesh(draw), 29, 0.16)


@lru_cache(maxsize=16)
def torso(outfit: str):
    return with_detail(voxel_mesh(OUTFITS[outfit]), 32, 0.14)


@lru_cache(maxsize=32)
def arm(outfit: str, skin: str):
    return voxel_mesh(lambda box: sleeve(box, outfit, skin))


@lru_cache(maxsize=16)
def leg(outfit: str):
    return voxel_mesh(lambda box: boots(box, outfit))
