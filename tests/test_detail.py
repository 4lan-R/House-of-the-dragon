"""Inspect both mesh levels without opening a graphics window."""

import unittest

from game.entities.character.body import torso
from game.entities.character.mesh import voxel_mesh
from game.entities.detail import with_detail


def vertex_count(node):
    geom = node.find("**/+GeomNode").node().getGeom(0)
    return geom.getVertexData().getNumRows()


class DetailTests(unittest.TestCase):
    def test_distant_uniform_has_less_geometry(self):
        model = torso("army_uniform")
        near, far = model.getChildren()
        self.assertGreater(vertex_count(far), 0)
        self.assertLess(vertex_count(far), vertex_count(near))
        self.assertEqual(model.node().getIn(0), model.node().getOut(1))

    def test_wall_survives_but_narrow_trim_is_removed(self):
        def draw(box):
            box(52, 3, 18, 5, 6, 0.1, "876756")
            box(52, 3, 18, 0.1, 6, 0.1, "654321")

        model = with_detail(voxel_mesh(draw), 52, 0.45, (52, 3, 18))
        self.assertEqual(tuple(model.node().getCenter()), (52, 3, 18))
        self.assertEqual([vertex_count(c) for c in model.getChildren()], [48, 24])
