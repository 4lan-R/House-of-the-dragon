"""Build local meshes once for matching costume pieces."""

from functools import lru_cache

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

    return voxel_mesh(draw)


@lru_cache(maxsize=16)
def torso(outfit: str):
    return voxel_mesh(OUTFITS[outfit])


@lru_cache(maxsize=32)
def arm(outfit: str, skin: str):
    return voxel_mesh(lambda box: sleeve(box, outfit, skin))


@lru_cache(maxsize=16)
def leg(outfit: str):
    return voxel_mesh(lambda box: boots(box, outfit))
