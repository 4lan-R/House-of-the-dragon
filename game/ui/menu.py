"""Pause overlay with a controls reference and interactive world map."""

from ursina import Button, Entity, Text, Texture, application, camera, color, mouse

from game.entities.character.clothing import DRAGON
from game.ui.atlas import HEIGHT, WIDTH, draw_map, project
from game.world import dragon_pit
from game.world.kings_landing import NAME as CITY_NAME
from game.world.layout import ARENA_CENTER, MAP_NAME
from game.world.regions import REGIONS

GOLD = "#f1c47a"
CREAM = "#fff1d8"
MUTED = "#c5bfce"
CONTROLS = (
    ("W A S D", "Move", "1 / 2", "Sword / Bow"),
    ("Shift", "Sprint", "X", "Attack / Chain"),
    ("Space", "Jump", "Hold Z", "Block"),
    ("C", "Quickstep", "Tap Z", "Parry"),
    ("H", "Stow / Draw", "E", "Dragon command"),
    ("Mouse", "Look around", "O", "Toggle lock"),
    ("Wheel", "Zoom", "E", "Refill / Train"),
    ("Esc", "Pause / Resume", "F", "Guard drill"),
    ("M", "Maps", "R", "Restart"),
    ("E", "Mount / Dismount", "F", "Land"),
    ("Space", "Take off / Rise", "Ctrl", "Descend"),
    ("W / S", "Walk / Fly / Brake", "A / D", "Turn / Bank"),
    ("Mouse", "Steer dragon", "Shift", "Boost"),
)


def label(parent, text, x, y, size=1, tint=CREAM, centered=False):
    return Text(
        parent=parent,
        text=text,
        origin=(0 if centered else -0.5, 0),
        position=(x, y, -0.04),
        scale=size,
        color=color.hex(tint),
    )


def panel(parent, x, y, width, height, tint, z=0):
    return Entity(
        parent=parent,
        model="quad",
        position=(x, y, z),
        scale=(width, height),
        color=color.hex(tint),
    )


def button(parent, title, x, y, width, callback, tint="#332e40"):
    control = Button(
        parent=parent,
        model="quad",
        position=(x, y, -0.025),
        scale=(width, 0.065),
        color=color.hex(tint),
        highlight_color=color.hex("#994050"),
        pressed_color=color.hex("#762238"),
        on_click=callback,
    )
    label(parent, title, x, y, 1.04, centered=True)
    return control


class PauseMenu:
    def __init__(self, start_pit, start_city, locate, start_dragon, start_region):
        self.start_region = start_region
        self.start_dragon = start_dragon
        self.locate = locate
        self.page = None
        self.start_pit = start_pit
        self.start_city = start_city
        root = self.root = Entity(parent=camera.ui, z=-1, enabled=False)
        shade = panel(root, 0, 0, 5, 2, "#100d19", 0.02)
        shade.alpha = 0.78
        panel(root, 0, 0, 1.26, 0.78, "#211e2d")
        panel(root, -0.46, 0, 0.34, 0.78, "#181622", -0.005)
        panel(root, 0, 0.388, 1.26, 0.004, GOLD, -0.01)
        for row, line in enumerate(DRAGON):
            for col, pixel in enumerate(line):
                if pixel == "r":
                    panel(
                        root,
                        -0.46 + (col - 8) * 0.008,
                        0.338 - row * 0.008,
                        0.0081,
                        0.0081,
                        "#ed4859",
                        -0.015,
                    )
        label(root, "HOUSE OF DRAGONS", -0.46, 0.188, 0.91, GOLD, True)
        self.settings_tab = button(
            root, "Settings", -0.46, 0.074, 0.278, lambda: self.show("settings")
        )
        self.maps_tab = button(
            root, "Maps", -0.46, -0.006, 0.278, lambda: self.show("maps")
        )
        button(root, "Resume", -0.46, -0.187, 0.278, self.close)
        button(root, "Quit game", -0.46, -0.267, 0.278, application.quit)
        self.settings = Entity(parent=root)
        self.maps = Entity(parent=root)
        label(self.settings, "SETTINGS", -0.23, 0.312, 0.94, GOLD)
        label(self.settings, "PAUSED", 0.47, 0.312, 0.85, MUTED)
        panel(self.settings, 0.17, 0.265, 0.8, 0.002, "#574655", -0.012)
        label(self.settings, "Controls", -0.23, 0.198, 1.62)
        for i, (key, action, other, second) in enumerate(CONTROLS):
            y = 0.129 - i * 0.039
            for x, k, a in ((-0.23, key, action), (0.19, other, second)):
                panel(self.settings, x + 0.058, y, 0.116, 0.037, "#393344", -0.01)
                label(self.settings, k, x + 0.058, y, 0.85, GOLD, True)
                label(self.settings, a, x + 0.14, y, 0.96)
        self.atlas = None

    @staticmethod
    def coordinates(u, v):
        return 0.17 + (u / WIDTH - 0.5) * 0.92, 0.043 + (0.5 - v / HEIGHT) * 0.69

    def build_map(self):
        page = self.maps
        self.atlas = Entity(
            parent=page,
            model="quad",
            texture=Texture(draw_map(), filtering="bilinear"),
            position=(0.17, 0.043, -0.008),
            scale=(0.92, 0.69),
        )
        ink = "#432a24"
        for text, u, v, size in (
            ("WORLD MAP", 205, 84, 1.1),
            ("N", 1220, 61, 0.9),
            ("Forest Trail", 841, 346, 0.9),
            ("Lower Ward", 1143, 553, 0.95),
        ):
            label(page, text, *self.coordinates(u, v), size, ink, True)
        self.sites = {}
        self.tags = {}
        for name, point, caption in (
            *((r.NAME, r.ATLAS, r.CAPTION) for r in REGIONS),
            (MAP_NAME, project(*ARENA_CENTER, False), (958, 141)),
            (CITY_NAME, project(0, 0), (212, 642)),
            (dragon_pit.NAME, project(dragon_pit.CENTER, 0), (1190, 865)),
        ):
            x, y = self.coordinates(*point)
            tx, ty = self.coordinates(*caption)

            def choose(site=name):
                self.select(site)

            panel(page, (x + tx) / 2, y, abs(tx - x) - 0.076, 0.002, ink, -0.013)
            if ty != y:
                panel(page, tx - 0.038, (y + ty) / 2, 0.002, abs(ty - y), ink, -0.013)
            panel(page, tx, ty, 0.22, 0.05, GOLD, -0.016)
            tag = button(page, name, tx, ty, 0.215, choose, "#592532")
            self.tags[name] = tag
            tag.scale_y = 0.046
            self.sites[name] = Button(
                parent=page,
                model="quad",
                position=(x, y, -0.028),
                scale=0.085,
                color=color.clear,
                highlight_color=color.rgba32(255, 224, 136, 48),
                pressed_color=color.clear,
                on_click=choose,
            )
        self.focus = Entity(parent=page)
        for sx in (-1, 1):
            for sy in (-1, 1):
                panel(self.focus, sx * 0.035, sy * 0.042, 0.016, 0.004, ink, -0.022)
                panel(self.focus, sx * 0.042, sy * 0.035, 0.004, 0.016, ink, -0.022)
        self.marker = Entity(parent=page, z=-0.055)
        for parent in (
            self.marker,
            Entity(parent=page, position=(*self.coordinates(103, 1000), -0.055)),
        ):
            for depth, size, tint in (
                (0, 0.026, ink),
                (-0.002, 0.021, "#fff6cd"),
                (-0.004, 0.015, "#08777b"),
            ):
                panel(parent, 0, 0, size, size, tint, depth).rotation_z = 45
        label(page, "You", *self.coordinates(178, 1000), 0.91, ink)
        self.selection = label(page, "", -0.252, -0.346, 0.97)
        self.confirm = Entity(parent=page)
        button(
            self.confirm,
            "Restart here",
            0.478,
            -0.346,
            0.246,
            self.restart_selected,
            "#902a40",
        )

    def select(self, name):
        self.selected = name
        self.confirm.enabled = name is not None
        self.selection.text = (
            f"Restart your run in {name}?"
            if name
            else "Select a landmark to choose your starting point."
        )
        self.focus.enabled = bool(name)
        if name:
            self.focus.x, self.focus.y = self.sites[name].x, self.sites[name].y
        for site, tag in self.tags.items():
            tag.color = color.hex("#a2273a" if name == site else "#592532")

    def restart_selected(self):
        if self.selected == MAP_NAME:
            self.enter()
        elif self.selected == dragon_pit.NAME:
            self.close()
            self.start_dragon()
        elif self.selected == CITY_NAME:
            self.enter_city()
        else:
            for region in REGIONS:
                if self.selected == region.NAME:
                    self.close()
                    self.start_region(region)
                    break

    def enter_city(self):
        self.close()
        self.start_city()

    def show(self, page):
        if self.page is None:
            self.was_locked = mouse.locked
            if self.was_locked:
                mouse.locked = False
        if page == "maps":
            if self.atlas is None:
                self.build_map()
            self.select(None)
            self.marker.x, self.marker.y = self.coordinates(*project(*self.locate()))
        self.page = page
        self.root.enabled = True
        self.settings.enabled = page == "settings"
        self.maps.enabled = page == "maps"
        for tab, selected in (
            (self.settings_tab, self.settings.enabled),
            (self.maps_tab, self.maps.enabled),
        ):
            tab.color = color.hex("#902a40" if selected else "#332e40")

    def close(self):
        self.root.enabled = False
        self.page = None
        if self.was_locked:
            mouse.locked = True

    def enter(self):
        self.close()
        self.start_pit()
