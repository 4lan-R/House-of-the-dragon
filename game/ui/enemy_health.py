"""World-space health meters that face the camera and respect scene depth."""

from ursina import Entity, Vec3, camera, color


def update_bars(bars, dt):
    """Keep closer bars by their owner's head and lift overlapping ones."""
    visible = []
    for bar in bars:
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
    def __init__(self, npc):
        self.npc = npc
        self.width = 1.22 if npc.shield else 1.0
        self.anchor = Entity()
        self.marker = Entity(
            parent=self.anchor,
            model="quad",
            y=0.28,
            scale=0.19,
            rotation_z=45,
            color=color.hex("#ffcc39"),
            enabled=False,
        )
        rim = "#efbf70" if npc.shield else "#b19472"
        for padding, height, z, tint in (
            (0.10, 0.175, 0, "#160f1e"),
            (0.064, 0.136, -0.006, rim),
            (0.033, 0.108, -0.012, "#302130"),
        ):
            Entity(
                parent=self.anchor,
                model="quad",
                z=z,
                scale=(self.width + padding, height),
                color=color.hex(tint),
            )
        self.trail = self.layer("#ffcb69", -0.018)
        self.fill = self.layer("#ee4152", -0.024)
        self.shine = Entity(
            parent=self.fill, model="quad", x=0.5, y=0.35, z=-0.006, scale=(1, 0.25)
        )
        self.waiting = None
        self.reset()

    def layer(self, tint, z):
        return Entity(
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
        if self.waiting != npc.waiting:
            self.waiting = npc.waiting
            self.fill.color = color.hex("#88879b" if npc.waiting else "#e53c50")
            self.shine.color = color.hex("#cac5d2" if npc.waiting else "#ff9290")
        self.anchor.enabled = npc.enabled and npc.hp > 0 and npc.opacity > 0.5
        if not self.anchor.enabled:
            return
        self.anchor.position = npc.position + Vec3(0, 2.43 if npc.shield else 2.15, 0)
        self.anchor.rotation = camera.world_rotation
        width = self.width * npc.hp / npc.max_hp
        self.fill.scale_x = width
        self.trail.scale_x = max(width, self.trail.scale_x - dt * self.width * 1.25)
