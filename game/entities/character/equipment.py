"""Reusable equipment models in character-local coordinates."""

from functools import lru_cache

from ursina import Entity, color

from .animations import shield_pose, sword_pose
from .base import instance
from .mesh import voxel_mesh


def arm_sentry(body, *, archer=False, shield=False):
    """Use the hero's equipment models without granting player controls."""
    body.sword = body.bow = body.shield = None
    if archer:
        body.bow = make_bow(body)
        body.bow.rotation = (0, 67, 12)
        body.bow.position = (0.42, 0.72, 0.32)
        body.right_arm.rotation_x = -20
    else:
        body.sword = make_sword(body)
        sword_pose(body, body.sword, 0)
        body.sword.rotation_z = 12
    if shield:
        body.shield = make_shield(body)
        shield_pose(body, body.shield, 0)
    body.gear_parts = tuple(
        part
        for gear in (body.sword, body.bow, body.shield)
        if gear is not None
        for part in gear.visual.children
    )


def block(parent, position, scale, tint):
    return Entity(
        add_to_scene_entities=False,
        parent=getattr(parent, "visual", parent),
        model="cube",
        position=position,
        scale=scale,
        color=color.hex(tint),
    )


def grip_node(body, **kwargs):
    grip = Entity(add_to_scene_entities=False, parent=body, **kwargs)
    grip.visual = Entity(add_to_scene_entities=False, parent=grip)
    return grip


def make_shield(body):
    shield = grip_node(body)
    # Stepped kite shield with a brass rim, red chevrons and steel boss.
    for y, width, height in (
        (0.1, 0.76, 0.65),
        (-0.29, 0.60, 0.13),
        (-0.41, 0.40, 0.12),
        (-0.52, 0.19, 0.1),
    ):
        block(shield, (0, y, 0), (width, height, 0.10), "#ecb558")
        block(shield, (0, y, 0), (width - 0.09, height - 0.01, 0.115), "#263349")
    block(shield, (0, 0.39, 0), (0.76, 0.065, 0.13), "#ffd37d")
    for side in (-1, 1):
        for i in range(4):
            block(
                shield,
                (side * (0.255 - i * 0.067), 0.20 - i * 0.068, 0),
                (0.085, 0.12, 0.13),
                "#d62d43",
            )
        for y in (-0.14, 0.30):
            block(shield, (side * 0.285, y, 0), (0.038, 0.038, 0.145), "#ffda85")
    block(shield, (0, -0.16, 0), (0.09, 0.49, 0.13), "#bf223a")
    block(shield, (0, 0, 0), (0.20, 0.20, 0.17), "#f2ba5a").rotation_z = 45
    block(shield, (0, 0, 0), (0.12, 0.12, 0.21), "#c4d9e6").rotation_z = 45
    return shield


def draw_weapon(kind, piece):
    if kind == "bow":
        piece((0, 0, 0), (0.08, 0.32, 0.09), "#552a2b")
        for side in (-1, 1):
            for i in range(5):
                piece(
                    (0, side * (0.18 + 0.104 * i), -0.014 * i * i),
                    (0.076, 0.12, 0.093),
                    "#ffbf57" if i in (0, 4) else "#a55828",
                )
        return
    if kind in ("axe", "spear"):
        length = 1.65 if kind == "spear" else 1.12
        piece((0, 0.98 - length / 2, 0), (0.074, length, 0.074), "#73432b")
        if kind == "axe":
            piece((0, 0.96, 0), (0.15, 0.26, 0.46), "#88939c")
            piece((0, 0.96, 0.25), (0.11, 0.43, 0.13), "#dde3e9")
        else:
            piece((0, 0.93, 0), (0.14, 0.12, 0.14), "#e8ac3c")
            for i in range(4):
                w = 0.16 - i * 0.035
                piece((0, 1 + i * 0.105, 0), (w, 0.11, w), "#dae5ed")
        return
    piece((0, 0, 0), (0.065, 0.34, 0.07), "#71383a")
    piece((0, -0.17, 0), (0.095, 0.08, 0.09), "#ffc35f")
    piece((0, 0.16, 0), (0.36, 0.07, 0.10), "#e39b36")
    piece((0, 0.16, 0), (0.09, 0.105, 0.12), "#cd273b")
    piece((0, 0.64, 0), (0.122, 0.90, 0.06), "#a6c5e5")
    piece((0.045, 0.64, 0), (0.038, 0.90, 0.065), "#effaff")
    piece((0, 1.14, 0), (0.069, 0.10, 0.05), "#e8faff")


@lru_cache(maxsize=4)
def weapon_mesh(kind):
    # Fixed parts share a single draw call. Bow strings still move independently.
    def draw(box):
        def piece(position, size, tint):
            box(*position, *size, tint[1:])

        draw_weapon(kind, piece)

    return voxel_mesh(draw, shaded=False)


def weapon_grip(body, position, kind):
    grip = grip_node(body, position=position)
    Entity(
        add_to_scene_entities=False,
        parent=grip.visual,
        model=instance(weapon_mesh(kind)),
        double_sided=True,
    )
    return grip


def make_sword(body):
    return weapon_grip(body, (0.40, 0.61, 0.14), getattr(body, "weapon_kind", "sword"))


def make_bow(body):
    grip = weapon_grip(body, (0.44, 0.74, 0.22), "bow")
    grip.strings = [
        block(grip, (0, side * 0.3, -0.24), (0.014, 0.014, 0.6), "#fce9bd")
        for side in (-1, 1)
    ]
    for string in grip.strings:
        string.rotation_x = 90
    return grip
