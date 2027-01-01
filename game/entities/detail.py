"""Distance-based rendering for voxel meshes, independent of collision boxes."""

from panda3d.core import LODNode, NodePath
from ursina import Mesh


def with_detail(mesh, distance, minimum, center=(0, 0, 0)):
    """Keep boxes with at least two substantial dimensions in the far mesh."""
    points, colors, faces = [], [], []
    # Both voxel builders emit six independent quads per box.
    for start in range(0, len(mesh.vertices), 24):
        vertices = mesh.vertices[start : start + 24]
        sizes = [max(axis) - min(axis) for axis in zip(*vertices)]
        if sorted(sizes)[1] < minimum:
            continue
        offset = len(points)
        points.extend(vertices)
        colors.extend(mesh.colors[start : start + 24])
        for i in range(offset, offset + 24, 4):
            faces.extend(((i, i + 1, i + 2), (i, i + 2, i + 3)))
    if not points or len(points) == len(mesh.vertices):
        return mesh
    lod = LODNode("voxel-detail")
    lod.setCenter(center)
    root = NodePath(lod)
    mesh.reparentTo(root)
    Mesh(vertices=points, triangles=faces, colors=colors).reparentTo(root)
    lod.addSwitch(distance, 0)
    lod.addSwitch(10000, distance)
    return root
