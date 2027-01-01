"""Shared humanoid rig. +Z faces forward and the origin is between the feet."""

from panda3d.core import NodePath, TransparencyAttrib
from ursina import Entity

from . import body
from .style import Appearance


def instance(mesh) -> NodePath:
    # Ursina reparents the supplied node. Give each limb its own transform.
    node = NodePath("character-part")
    mesh.instanceTo(node)
    return node


class Character(Entity):
    def set_opaque(self, opaque):
        # Ursina normally draws transparent models in two passes.
        if opaque:
            self.setTransparency(TransparencyAttrib.M_none, 1)
        else:
            self.clearTransparency()

    def __init__(self, style: Appearance, **kwargs):
        super().__init__(
            add_to_scene_entities=False,
            model=instance(body.torso(style.outfit)),
            double_sided=True,
            **kwargs,
        )
        self.style = style
        self.mount = None
        self.head = Entity(
            add_to_scene_entities=False,
            parent=self,
            model=instance(body.head(style)),
            double_sided=True,
        )
        self.left_arm, self.right_arm = [
            Entity(
                add_to_scene_entities=False,
                parent=self,
                position=(side * 0.36, 1, 0),
                model=instance(body.arm(style.outfit, style.skin)),
                double_sided=True,
            )
            for side in (-1, 1)
        ]
        self.left_hand, self.right_hand = [
            Entity(
                add_to_scene_entities=False,
                parent=arm,
                position=(side * 0.04, -0.39, 0.12),
            )
            for side, arm in ((-1, self.left_arm), (1, self.right_arm))
        ]
        self.left_leg, self.right_leg = [
            Entity(
                add_to_scene_entities=False,
                parent=self,
                x=side * 0.15,
                model=instance(body.leg(style.outfit)),
                double_sided=True,
            )
            for side in (-1, 1)
        ]
        self.fade_parts = (
            self,
            self.head,
            self.left_arm,
            self.right_arm,
            self.left_leg,
            self.right_leg,
        )
