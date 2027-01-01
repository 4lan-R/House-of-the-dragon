"""World-space health meters that face the camera and respect scene depth."""

from math import radians, tan

from ursina import Entity, Vec3, camera, color


def update_bars(bars, dt):
    """Keep closer bars by their owner's head and lift overlapping ones."""
    visible = []
    for bar in bars:
        if getattr(bar.npc, "dormant", False):
            if bar.anchor.enabled:
                bar.anchor.enabled = False
            continue
        bar.sync(dt)
        if bar.anchor.enabled:
            pos = bar.anchor.get_position(camera)
            if pos.z > 0.1:
                visible.append((pos, bar))
    occupied = []
    for pos, bar in sorted(visible, key=lambda pair: pair[0].z):
        x, y = pos.x / pos.z, pos.y / pos.z
        w, h = (bar.width + 0.09) / pos.z, 0.19 / pos.z
        bottom = y - h / 2
        for left, right, low, high in sorted(occupied, key=lambda rect: rect[2]):
            if (
                x + w / 2 > left
                and x - w / 2 < right
                and bottom < high
                and bottom + h > low
            ):
                bottom = high
        occupied.append((x - w / 2, x + w / 2, bottom, bottom + h))
        bar.anchor.position += camera.up * ((bottom + h / 2 - y) * pos.z)


class EnemyHealth:
    def __init__(self, npc, *, dragon=False):
        self.npc = npc
        self.dragon = dragon
        if dragon:
            self.width = 1.45 + npc.scale_x
            self.height = 8.5 * npc.scale_x + 0.35
        else:
            self.width = 1.22 if npc.shield else 1.0
            self.height = 2.43 if npc.shield else 2.15
            if getattr(npc, "knight", False):
                self.height = 3.4
        self.anchor = Entity(add_to_scene_entities=False)
        self.marker = Entity(
            add_to_scene_entities=False,
            parent=self.anchor,
            model="quad",
            y=0.28,
            scale=0.19,
            rotation_z=45,
            color=color.hex("#ffcc39"),
            enabled=False,
        )
        rim = "#efbf70" if dragon or npc.shield else "#b19472"
        for padding, height, z, tint in (
            (0.10, 0.175, 0, "#160f1e"),
            (0.064, 0.136, -0.006, rim),
            (0.033, 0.108, -0.012, "#302130"),
        ):
            Entity(
                add_to_scene_entities=False,
                parent=self.anchor,
                model="quad",
                z=z,
                scale=(self.width + padding, height),
                color=color.hex(tint),
            )
        self.trail = self.layer("#ffcb69", -0.018)
        self.fill = self.layer("#ee4152", -0.024)
        self.shine = Entity(
            add_to_scene_entities=False,
            parent=self.fill,
            model="quad",
            x=0.5,
            y=0.35,
            z=-0.006,
            scale=(1, 0.25),
        )
        self.waiting = None
        self.reset()

    def layer(self, tint, z):
        return Entity(
            add_to_scene_entities=False,
            parent=self.anchor,
            model="quad",
            origin=(-0.5, 0),
            position=(-self.width / 2, 0, z),
            scale=(self.width, 0.092),
            color=color.hex(tint),
        )

    def reset(self):
        self.trail.scale_x = self.width
        self.sync(0)

    def sync(self, dt):
        npc = self.npc
        waiting = not self.dragon and npc.waiting
        if self.waiting != waiting:
            self.waiting = waiting
            self.fill.color = color.hex("#88879b" if waiting else "#e53c50")
            self.shine.color = color.hex("#cac5d2" if waiting else "#ff9290")
        visible = npc.enabled and npc.hp > 0 and npc.opacity > 0.5
        if visible and self.dragon:
            visible = (
                bool(npc.boxes)
                and (camera.world_position - npc.world_position).length() <= 32
            )
        if self.anchor.enabled != visible:
            self.anchor.enabled = visible
        if not visible:
            return
        if hasattr(npc, "steed"):
            self.height = 3.4 if npc.mount else 2.15
        self.anchor.position = npc.position + Vec3(0, self.height, 0)
        if self.dragon:
            # Keep the meter below the HUD when the horns extend past the viewport.
            pos = self.anchor.get_position(camera)
            limit = pos.z * tan(radians(camera.fov / 2)) * 0.71 / camera.aspect_ratio
            self.anchor.scale = 1
            if pos.z > 0 and pos.y > limit:
                self.anchor.position -= camera.up * (pos.y - limit)
                # Bring the clamped meter in front of the snout without enlarging it.
                self.anchor.world_position = (
                    camera.world_position
                    + (self.anchor.world_position - camera.world_position) * 0.42
                )
                self.anchor.scale = 0.42
        self.anchor.rotation = camera.world_rotation
        target = getattr(npc, "mount", None) or npc
        width = self.width * target.hp / target.max_hp
        self.fill.scale_x = width
        self.trail.scale_x = max(width, self.trail.scale_x - dt * self.width * 1.25)
