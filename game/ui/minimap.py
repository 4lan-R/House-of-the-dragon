"""Heading or north-up radar. Bake static geometry once, then scroll under the hero."""

from math import cos, radians, sin

from PIL import Image, ImageDraw
from ursina import Entity, Texture, camera, window

from game.ui.atlas import SCALE, directions, draw_map, project
from game.world import (
    dragon_pit,
    dragonstone,
    forest_trail,
    hinterland,
    kings_landing,
    lower_ward,
    north_road,
    reach,
    riverlands,
    southern,
    winterfell,
)
from game.world.frontier import CAMPS, SPANS, TILES, absolute, yard
from game.world.layout import ARENA_CENTER
from game.world.regions import ROUTES
from game.world.terrain import river
from game.world.wilderness import RIVERS, WOODS

SIZE = 288
C = SIZE // 2
INK = "#211b29"
GOLD = "#e6bd78"
ROAD = "#e0c696"
BUILDINGS = {
    "stable": "#ffcc52",
    "winter_cottage": "#836653",
    "forge": "#bc582c",
    "northern_hall": "#546886",
    "basalt": "#494254",
    "house": "#985348",
    "cottage": "#9c7148",
    "ship": "#c69341",
    "arcade": "#1c7c82",
    "roof": "#556679",
    "arch": "#76615b",
    "tower": "#594255",
    "gate_tower": "#594255",
    "wall": "#695260",
    "gate": "#695260",
    "wall_stairs": "#e7bc75",
    "city_wall": "#574656",
    "stall": "#ae5142",
    "well": "#467b88",
    "throne": "#261d2a",
    "tree": "#396044",
    "fence": "#6d493c",
}


def chart(level, scale):
    center = C + level.collisions.limit * scale
    image = Image.new("RGB", (center * 2, center * 2), "#34424a")
    pen = ImageDraw.Draw(image)

    def rect(left, back, right, front, fill, outline=None):
        pen.rectangle(
            (
                center + left * scale,
                center - front * scale,
                center + right * scale,
                center - back * scale,
            ),
            fill,
            outline,
            width=2,
        )

    def square(radius, fill):
        rect(-radius, -radius, radius, radius, fill)

    if level.region:
        level.region.chart(square, rect)
        cx, cz = yard(level.region)
        if level.region is winterfell:
            rect(0, cz - 2.5, cx, cz + 2.5, ROAD)
        else:
            a, b = level.region.xy(0, -44)
            rect(
                min(a, cx) - 2.5,
                min(b, cz) - 2.5,
                max(a, cx) + 2.5,
                max(b, cz) + 2.5,
                ROAD,
            )
        rect(cx - 10, cz - 9, cx + 10, cz + 9, "#b3824b", GOLD)
    elif level.district:
        square(lower_ward.LIMIT, "#899261")
        for i, j in hinterland.TILES:
            size = hinterland.CELL
            rect(
                i * size,
                j * size,
                (i + 1) * size,
                (j + 1) * size,
                "#315947" if j >= 0 else "#78604b",
            )
        for i, j in southern.LAND:
            rect(i * 10, j * 10, i * 10 + 10, j * 10 + 10, "#c58e52")
        for u, r in southern.ISLES:
            rect(u - r, -158 - r, u + r, -158 + r, "#60657a")
        for x, z in riverlands.WATER:
            rect(x - 1, z - 1, x + 1, z + 1, "#448aa3")
        for x, z in (riverlands.SITES | reach.SITES | southern.SITES).values():
            rect(x - 6, z - 6, x + 6, z + 6, "#ffdb94")
        for l, s, r, n in (*riverlands.SPANS, *reach.SPANS, *southern.SPANS):
            rect(l - 2, s - 2, r + 2, n + 2, ROAD)
        for l, s, r, n in hinterland.ROADS:
            rect(l - 3, s - 3, r + 3, n + 3, ROAD)
        for i, j in dragonstone.CELLS:
            x, z = dragonstone.CENTER[0] + 3 * i, dragonstone.CENTER[1] + 2 * j
            rect(x - 1.5, z - 1, x + 1.5, z + 1, "#56494b")
        for l, s, r, n in WOODS:
            rect(l, s, r, n, "#315947" if s > 0 else "#78604b")
        for x, z, length, vertical in RIVERS:
            if vertical:
                rect(x - 3, z, x + 3, z + length, "#448aa3")
            else:
                rect(x, z - 3, x + length, z + 3, "#448aa3")
        for a, b in TILES:
            rect(a - 2.5, b - 2.5, a + 2.5, b + 2.5, ROAD)
        for a, b in CAMPS.values():
            rect(a - 4, b - 4, a + 4, b + 4, "#78d4ab")
        for l, s, r, n in SPANS:
            rect(l - 2.5, s - 2.5, r + 2.5, n + 2.5, ROAD)
        rect(90, -6, dragon_pit.CENTER, 6, "#be9272")
        rect(dragon_pit.CENTER, -4, dragon_pit.CENTERS[-1], 4, "#ac9791")
        for level_index, pit in enumerate(dragon_pit.CENTERS):
            u = center + scale * pit
            r = scale * dragon_pit.RADIUS
            pen.ellipse((u - r, center - r, u + r, center + r), "#8b7980")
            for z in dragon_pit.ROOSTS[level_index]:
                v = center - scale * z
                r = scale * dragon_pit.RINGS[level_index]
                pen.ellipse(
                    (u - r, v - r, u + r, v + r),
                    "#be9272",
                    "#fbc461",
                    3,
                )
        for route in ROUTES:
            route.draw_road(rect)
        square(lower_ward.ROAD + 2, ROAD)
        square(lower_ward.ROAD - 2, "#899261")
        rect(-4, 60, 4, 90, ROAD)
        square(lower_ward.WALL, "#bca380")
        rect(-5, -60, 5, 60, ROAD)
        rect(-60, -5, 60, 5, ROAD)
        square(15, "#b39097")
        rect(-2, -15, 2, 8, "#9c3946")
    else:
        square(level.collisions.limit, "#81945f")
        rect(-1.5, -19, 1.5, 15, ROAD)
        for x in range(-29, 30):
            z = river(x)
            rect(
                x - 0.5,
                z - 2.5,
                x + 0.5,
                z + 2.5,
                "#447e93" if abs(x) > 1 else "#ad7750",
            )
        x, z = ARENA_CENTER
        rect(x - 9.5, z - 7, x + 9.5, z + 7, "#ad8176")
        pen.ellipse(
            (
                center - 6 * scale,
                center - (z + 6) * scale,
                center + 6 * scale,
                center - (z - 6) * scale,
            ),
            ROAD,
            "#963745",
            4,
        )
    if not level.region:
        south = forest_trail.start(level.district)
        rect(-13, south, 13, south + forest_trail.LENGTH, "#749354")
        for i in range(forest_trail.LENGTH):
            x = forest_trail.path_center(i)
            rect(x - 2.5, south + i, x + 2.5, south + i + 1, ROAD)
    if level.district in (kings_landing, winterfell):
        north_road.chart(rect, level.district is winterfell)
    for item, bounds in level.obstacles:
        tint = BUILDINGS.get(item.name)
        if not tint:
            continue
        # Perimeter meshes contain several walls sharing one large bounding box.
        for (left, right), _, (back, front) in (
            item.boxes if item.name in ("city_wall", "wall", "fence") else [bounds]
        ):
            rect(
                left,
                back,
                right,
                front,
                tint,
                "#593c37" if item.name in ("house", "cottage") else None,
            )
    return image


class Minimap:
    def __init__(self):
        self.frame = Image.new("RGBA", (SIZE, SIZE))
        self.texture = Texture(self.frame, filtering="bilinear")
        self.display = Entity(
            parent=camera.ui,
            model="quad",
            texture=self.texture,
            scale=0.31,
            position=(-window.aspect_ratio / 2 + 0.185, -0.315, -0.06),
        )
        self.mask = Image.new("L", self.frame.size)
        ImageDraw.Draw(self.mask).ellipse((3, 3, SIZE - 4, SIZE - 4), fill=255)
        self.navigation = None
        self.timer = 0

    def refresh(self, level, body, dt=0, flying=False):
        self.timer -= dt
        if dt and self.timer > 0:
            return
        self.timer = 1 / 20
        scale = 4
        if not hasattr(level, "chart"):
            level.chart = chart(level, scale)
        base = level.chart
        x, z = body.x, body.z
        left = round(base.width / 2 + x * scale) - C
        top = round(base.height / 2 - z * scale) - C
        gx, gz = absolute(level.district, x, z)
        if flying:
            scale = SCALE
            u, v = project(gx, gz)
            self.frame.paste(draw_map().crop((u - C, v - C, u + C, v + C)))
        else:
            self.frame.paste(base.crop((left, top, left + SIZE, top + SIZE)))
        pen = ImageDraw.Draw(self.frame)

        if self.navigation and self.navigation.waypoint:
            goal = self.navigation.waypoint
            route = (
                [(gx, gz), goal]
                if flying
                else directions((round(gx), round(gz)), goal, self.navigation.alternate)
            )
            if route:
                points = [
                    (C + (a - gx) * scale, C - (b - gz) * scale) for a, b in route
                ]
                pen.line(points, "#d461fc", 6)
                u, v = points[-1]
                pen.ellipse((u - 8, v - 8, u + 8, v + 8), "#f4baff", INK, 2)

        def dot(px, pz, r, tint):
            u = C + (px - x) * scale
            v = C - (pz - z) * scale
            pen.ellipse((u - r, v - r, u + r, v + r), tint, INK, 2)

        for npc in level.collisions.actors:
            if npc.enabled and npc.hp:
                dot(npc.x, npc.z, 6, "#ff5450" if not npc.waiting else "#fff2ca")
        for npc in level.collisions.residents:
            dot(npc.x, npc.z, 5, "#85ead2")
        for mount in level.collisions.moving:
            if getattr(mount, "away", False):
                dot(mount.x, mount.z, 12, "#70ffe3")
        if level.gate:
            dot(0, level.gate.z, 9, "#ffbf3f")
            for dragon in level.school.dragons:
                if getattr(dragon, "away", False):
                    continue
                if dragon is level.school.player_dragon:
                    dot(dragon.x, dragon.z, 12, "#70ffe3")
                dot(dragon.x, dragon.z, 8, "#" + dragon.style.scales)
            for trainer in level.school.keepers:
                if trainer.enabled and trainer.boxes:
                    dot(trainer.x, trainer.z, 6, "#ffbf3f")
            for rage in level.school.rages.values():
                for trainer in rage.reserves:
                    if trainer.enabled and trainer.boxes:
                        dot(trainer.x, trainer.z, 6, "#ffbf3f")
        for pad, width, tint in ((3, 13, INK), (6, 3, GOLD), (14, 2, "#b88b53")):
            pen.ellipse(
                (pad, pad, SIZE - pad - 1, SIZE - pad - 1), outline=tint, width=width
            )
        for angle in range(0, 360, 15):
            a = radians(angle)
            r = 125 if angle % 90 == 0 else 131
            pen.line(
                (C + cos(a) * r, C + sin(a) * r, C + cos(a) * 137, C + sin(a) * 137),
                GOLD,
                3,
            )
        pen.ellipse((C - 13, 4, C + 13, 30), INK, GOLD, 2)
        pen.line([(C - 5, 23), (C - 5, 11), (C + 5, 23), (C + 5, 11)], "#fff2c0", 3)
        yaw = radians(body.rotation_y)
        if self.navigation and self.navigation.rotate_radar:
            self.frame.paste(self.frame.rotate(body.rotation_y))
            pen = ImageDraw.Draw(self.frame)
            yaw = 0

        def arrow(size, tint):
            pen.polygon(
                [
                    (
                        C + (i * cos(yaw) - j * sin(yaw)) * size,
                        C + (i * sin(yaw) + j * cos(yaw)) * size,
                    )
                    for i, j in ((0, -1.2), (0.81, 0.86), (0, 0.51), (-0.81, 0.86))
                ],
                tint,
            )

        arrow(19, INK)
        arrow(13, "#fff9e1")
        self.frame.putalpha(self.mask)
        self.texture.apply()
