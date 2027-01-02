"""Pause overlay with a controls reference and interactive world map."""

from panda3d.core import WindowProperties
from PIL import ImageDraw
from ursina import (
    Button,
    Entity,
    Text,
    Texture,
    application,
    camera,
    color,
    mouse,
    window,
)

from game.entities.character.clothing import DRAGON
from game.ui.atlas import (
    HEIGHT,
    SITES,
    WIDTH,
    YARDS,
    directions,
    draw_map,
    project,
    unproject,
)
from game.world import dragon_pit
from game.world.kings_landing import NAME as CITY_NAME
from game.world.layout import MAP_NAME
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
    ("M", "Maps", "R", "Retry checkpoint"),
    ("E", "Mount / Dismount", "Shift", "Gallop"),
    ("X / Z", "Fire / Claws", "F", "Land"),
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


def set_cursor_lock(locked):
    # Ursina's mouse.locked setter resubmits the entire startup window, including
    # its original size and origin. Only request the two cursor properties.
    props = WindowProperties()
    props.set_mouse_mode(
        WindowProperties.M_confined if locked else WindowProperties.M_absolute
    )
    props.set_cursor_hidden(locked)
    application.base.win.requestProperties(props)
    mouse._locked = locked
    mouse._locked_mouse_last_frame = True


class PauseMenu:
    def __init__(
        self, start_pit, start_city, locate, start_dragon, start_region, new_campaign
    ):
        self.new_campaign = new_campaign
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
        self.new_game = button(
            root, "New Game", -0.46, -0.086, 0.278, lambda: self.show("new_game")
        )
        button(root, "Resume", -0.46, -0.187, 0.278, self.close)
        button(root, "Quit game", -0.46, -0.267, 0.278, application.quit)
        self.confirm_game = Entity(parent=root, enabled=False)
        label(self.confirm_game, "Start a new game?", 0.17, 0.15, 1.55, GOLD, True)
        label(
            self.confirm_game,
            "This replaces your current save.",
            0.17,
            0.065,
            1.06,
            CREAM,
            True,
        )
        label(
            self.confirm_game,
            "Quest progress, gold and rewards will be lost.",
            0.17,
            0.018,
            0.96,
            MUTED,
            True,
        )
        self.cancel_game = button(
            self.confirm_game,
            "Cancel",
            0.001,
            -0.105,
            0.28,
            lambda: self.show("settings"),
        )
        self.start_fresh = button(
            self.confirm_game,
            "Start Fresh",
            0.34,
            -0.105,
            0.28,
            self.confirm_new_game,
            "#902a40",
        )
        self.settings = Entity(parent=root)
        self.maps = Entity(parent=root)
        label(self.settings, "SETTINGS", -0.23, 0.312, 0.94, GOLD)
        label(self.settings, "PAUSED", 0.47, 0.312, 0.85, MUTED)
        panel(self.settings, 0.17, 0.265, 0.8, 0.002, "#574655", -0.012)
        label(self.settings, "Controls", -0.23, 0.198, 1.62)
        for i, (key, action, other, second) in enumerate(CONTROLS):
            y = 0.134 - i * 0.037
            for x, k, a in ((-0.23, key, action), (0.19, other, second)):
                panel(self.settings, x + 0.058, y, 0.116, 0.037, "#393344", -0.01)
                label(self.settings, k, x + 0.058, y, 0.85, GOLD, True)
                label(self.settings, a, x + 0.14, y, 0.96)
        self.atlas = None
        self.waypoint = None
        self.alternate = False
        self.airborne = lambda: False
        self.rotate_radar = True

    def build_map(self):
        page = self.maps
        self.atlas = Button(
            parent=page,
            model="quad",
            position=(0.17, 0.043, -0.008),
            scale=(0.92, 0.69),
            color=color.white,
            highlight_color=color.white,
            pressed_color=color.white,
            on_click=self.pin,
        )
        self.sites = {}
        for name in SITES:
            self.sites[name] = Button(
                parent=page,
                model="quad",
                z=-0.028,
                scale=0.036,
                color=color.clear,
                highlight_color=color.rgba32(255, 206, 92, 75),
                pressed_color=color.clear,
                on_click=lambda site=name: self.select(site),
            )
        self.selection = label(page, "", -0.26, -0.345, 0.85)
        self.confirm = Entity(parent=page)
        button(
            self.confirm,
            "Restart here",
            0.50,
            -0.346,
            0.238,
            self.restart_selected,
            "#902a40",
        )
        label(page, "N   Rotate radar", -0.46, -0.33, 0.8, MUTED, True)
        label(page, "T   Switch route", -0.46, 0.139, 0.8, GOLD, True)
        label(page, "Wheel   Zoom", -0.46, -0.065, 0.82, MUTED, True)
        label(page, "Arrows   Pan", -0.46, -0.097, 0.82, MUTED, True)
        label(page, "Right click   Clear", -0.46, -0.129, 0.8, MUTED, True)

    def pin(self):
        if mouse.point is None:
            return
        u = self.cx + mouse.point.x * WIDTH / self.zoom
        v = self.cy - mouse.point.y * HEIGHT / self.zoom
        for name, point in YARDS.items():
            a, b = project(*point)
            if abs(u - a) < 20 and abs(v - b) < 20:
                self.waypoint = point
                self.select(None)
                self.selection.text = name + " training arena marked"
                return
        self.waypoint = unproject(u, v)
        self.select(None)

    def map_input(self, key):
        if key == "n":
            self.rotate_radar = not self.rotate_radar
            self.selection.text = (
                "Radar follows heading" if self.rotate_radar else "Radar faces north"
            )
            return
        if key == "t" and self.waypoint and not self.airborne():
            self.alternate = not self.alternate
            self.selection.text = (
                "Alternate route" if self.alternate else "Shortest route"
            )
            self.render_map()
            return
        if key == "right mouse down":
            self.waypoint = None
            self.select(None)
            return
        if key in ("scroll up", "scroll down"):
            self.zoom = max(1, min(4, self.zoom * (2 if key == "scroll up" else 0.5)))
        elif key in ("left arrow", "right arrow", "up arrow", "down arrow"):
            self.cx += (
                WIDTH
                / self.zoom
                * 0.25
                * ((key == "right arrow") - (key == "left arrow"))
            )
            self.cy += (
                HEIGHT
                / self.zoom
                * 0.25
                * ((key == "down arrow") - (key == "up arrow"))
            )
        else:
            return
        self.render_map()

    def render_map(self):
        w, h = WIDTH / self.zoom, HEIGHT / self.zoom
        self.cx = max(w / 2, min(WIDTH - w / 2, self.cx))
        self.cy = max(h / 2, min(HEIGHT - h / 2, self.cy))
        left, top = self.cx - w / 2, self.cy - h / 2
        view = draw_map().crop((left, top, left + w, top + h)).resize((WIDTH, HEIGHT))
        pen = ImageDraw.Draw(view)

        def screen(p):
            u, v = p
            return (u - left) * self.zoom, (v - top) * self.zoom

        for name, button in self.sites.items():
            u, v = screen(project(*SITES[name]))
            button.enabled = 0 < u < WIDTH and 0 < v < HEIGHT
            button.x = 0.17 + (u / WIDTH - 0.5) * 0.92
            button.y = 0.043 + (0.5 - v / HEIGHT) * 0.69
        here = project(*self.locate())
        if self.waypoint:
            start = tuple(round(i) for i in unproject(*here))
            route = (
                [start, self.waypoint]
                if self.airborne()
                else directions(start, self.waypoint, self.alternate)
            )
            if route:
                pen.line([screen(project(*p)) for p in route], "#dc77ff", 8)
            x, y = screen(project(*self.waypoint))
            pen.ellipse((x - 20, y - 20, x + 20, y + 20), outline="#f581ff", width=7)
        x, y = screen(here)
        pen.polygon(
            [(x, y - 19), (x + 15, y), (x, y + 19), (x - 15, y)],
            "#42ffdf",
            "#0b1722",
            4,
        )
        self.atlas.texture = Texture(view, filtering="bilinear")

    def select(self, name):
        self.alternate = False
        self.selected = name
        self.confirm.enabled = name is not None
        if name:
            self.waypoint = SITES[name]
        self.selection.text = (
            name + " marked"
            if name
            else "Waypoint set   /   M to resume"
            if self.waypoint
            else "Click a landmark or road to set a waypoint"
        )
        self.render_map()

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
                set_cursor_lock(False)
        if page == "maps":
            if self.atlas is None:
                self.build_map()
            self.cx, self.cy = project(*self.locate())
            self.zoom = 1
            self.selected = None
            self.confirm.enabled = False
            self.selection.text = (
                "Waypoint set   /   M to resume"
                if self.waypoint
                else "Click a landmark or road to set a waypoint"
            )
            self.render_map()
        self.root.scale = min(1.23, window.aspect_ratio / 1.28) if page == "maps" else 1
        self.page = page
        self.root.enabled = True
        self.confirm_game.enabled = page == "new_game"
        self.settings.enabled = page == "settings"
        self.maps.enabled = page == "maps"
        for tab, selected in (
            (self.settings_tab, self.settings.enabled),
            (self.maps_tab, self.maps.enabled),
            (self.new_game, self.confirm_game.enabled),
        ):
            tab.color = color.hex("#902a40" if selected else "#332e40")

    def confirm_new_game(self):
        if self.page == "new_game":
            self.close()
            self.new_campaign()

    def close(self):
        self.root.enabled = False
        self.page = None
        if self.was_locked:
            set_cursor_lock(True)

    def enter(self):
        self.close()
        self.start_pit()
