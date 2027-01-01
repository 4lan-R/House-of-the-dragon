"""Quest journal and in-world guidance."""

from math import hypot

from ursina import Entity, Vec3, camera, color, window

from game.core.settings import MAX_ARROWS
from game.systems.quest import GOLD_PER_QUEST
from game.ui.heraldry import (
    CREAM,
    GOLD,
    INK,
    RED,
    award_art,
    frame,
    lettering,
    pennant,
    plate,
    volume,
)
from game.ui.hud import tile
from game.world import dragon_pit, forest_trail, kings_landing
from game.world.frontier import ORIGIN
from game.world.stables import layout


class QuestUI:
    def __init__(self):
        self.book = Entity(
            parent=camera.ui,
            z=-5,
            enabled=False,
            scale=min(1, window.aspect_ratio / 1.46),
        )
        tile(self.book, 0, 0, 0.04, 5, 1.6, "#100c12").alpha = 0.85
        plate(self.book, volume(), z=0.02)
        lettering(
            self.book,
            -0.407,
            0.324,
            "T H E   R O Y A L   R E C O R D",
            GOLD,
            0.61,
            center=True,
        )
        lettering(
            self.book,
            -0.407,
            0.281,
            "Quest Journal",
            CREAM,
            1.54,
            center=True,
            bold=True,
        )
        self.selection = plate(self.book, frame(456, 132), -0.407, 0, 0.01)
        self.rows = []
        for i in range(3):
            y = 0.163 - i * 0.147
            plate(self.book, pennant(i), -0.572, y, scale=0.00074)
            title = lettering(self.book, -0.507, y + 0.016, size=1.03, bold=True)
            status = lettering(self.book, -0.507, y - 0.024, size=0.68)
            self.rows.append((title, status))
        self.footer = lettering(
            self.book, -0.407, -0.268, tint=GOLD, size=0.86, center=True
        )
        self.save = lettering(
            self.book, -0.407, -0.314, tint="#d7b598", size=0.74, center=True
        )
        self.controls = lettering(self.book, 0, -0.449, size=0.89, center=True)
        self.chapter = lettering(
            self.book, 0.256, 0.295, tint=RED, size=0.78, center=True, bold=True
        )
        self.heading = lettering(
            self.book, 0.256, 0.245, tint=INK, size=1.56, center=True, bold=True
        )
        self.story = lettering(
            self.book, 0.256, 0.151, tint="#663b2c", size=0.93, center=True
        )
        self.tasks = []
        for i in range(3):
            y = 0.067 - i * 0.093
            dot = tile(self.book, -0.031, y, -0.01, 0.019, 0.019, "#925837")
            dot.rotation_z = 45
            core = tile(self.book, -0.031, y, -0.02, 0.012, 0.012, "#ead0a0")
            core.rotation_z = 45
            title = lettering(self.book, 0.003, y, tint=INK, size=0.98, bold=True)
            hint = lettering(self.book, 0.003, y - 0.035, tint="#633f2e", size=0.86)
            self.tasks.append((dot, core, title, hint))
        self.reward_heading = lettering(
            self.book, -0.032, -0.237, tint=RED, size=0.77, bold=True
        )
        self.reward = lettering(self.book, -0.032, -0.282, tint=INK, size=0.94)
        self.confirming = False
        self.banner = Entity(parent=camera.ui, y=0.327, enabled=False)
        plate(self.banner, award_art(), scale=0.00092)
        lettering(
            self.banner,
            0,
            0.034,
            "Q U E S T   C O M P L E T E",
            GOLD,
            0.71,
            center=True,
            bold=True,
        )
        self.notice = lettering(
            self.banner, 0, 0.002, size=1.15, center=True, bold=True
        )
        self.prize = lettering(self.banner, 0, -0.04, tint=GOLD, size=0.78, center=True)
        self.remaining = 0
        self.anchor = Entity()
        self.marker = Entity(parent=camera.ui, enabled=False)
        tile(self.marker, 0, 0, 0, 0.024, 0.024, "#352019").rotation_z = 45
        tile(self.marker, 0, 0, -0.01, 0.019, 0.019, "#ffca49").rotation_z = 45
        tile(self.marker, 0, 0, -0.02, 0.009, 0.009, "#573422").rotation_z = 45
        self.distance = lettering(self.marker, 0, -0.03, "000", size=0.77)
        self.distance.origin = (0, 0)
        self.distance.create_background(padding=(0.024, 0.012))

    def announce(self, entry):
        self.notice.text = entry["title"]
        self.prize.text = f"+{GOLD_PER_QUEST} gold coins   /   +{entry['quiver']} arrow slots   /   Quiver refilled"
        self.remaining = 4
        self.banner.y = 0.365
        self.banner.enabled = True

    def advance(self, dt):
        if self.banner.enabled:
            self.remaining -= dt
            self.banner.enabled = self.remaining > 0
            self.banner.y = 0.327 + 0.038 * max(0, (self.remaining - 3.7) / 0.3) ** 2

    def guide(self, game):
        q = game.quest
        point = None if q.finished or not game.player.health else destination(game)
        self.marker.enabled = point is not None
        if point is None:
            return
        self.anchor.position = point
        delta = point - camera.world_position
        edge = camera.aspect_ratio / 2 - 0.065
        if delta.dot(camera.forward) <= 0:
            x, y = (edge if delta.dot(camera.right) >= 0 else -edge), 0
        else:
            x, y = self.anchor.screen_position
            x = max(-edge, min(edge, x))
            y = max(-0.32, min(0.37, y))
        self.marker.position = (x, y, 0)
        offset = point - game.player.body.position
        distance = str(round(hypot(offset.x, offset.z)))
        if self.distance.text != distance:
            self.distance.text = distance

    def confirm_reset(self):
        self.confirming = True
        self.controls.text = (
            "Erase quest progress and rewards?      ENTER   Confirm      ESC   Cancel"
        )
        self.controls.color = color.hex(GOLD)

    def open(self, quest):
        self.confirming = False
        self.controls.color = color.hex(CREAM)
        self.controls.text = "UP / DOWN    Browse chapters          J / ESC    Close          N    New campaign"
        self.footer.text = f"{quest.gold} gold coins     /     Quiver of {MAX_ARROWS + quest.bonus} arrows"
        self.save.text = (
            "Save unavailable"
            if quest.save_error
            else "Autosave on"
            if quest.path
            else "Session only"
        )
        self.selected = quest.index
        self.browse(quest, 0)
        self.book.enabled = True

    def browse(self, quest, direction):
        if self.confirming:
            return
        self.selected = (self.selected + direction) % len(quest.chain)
        self.selection.y = 0.163 - self.selected * 0.147
        for i, (title, status) in enumerate(self.rows):
            entry = quest.chain[i]
            done = entry["id"] in quest.completed
            active = not done and i == quest.index
            title.text = entry["title"]
            title.color = color.hex(CREAM if i == self.selected else "#dac2aa")
            status.text = "COMPLETE" if done else "ACTIVE" if active else "LOCKED"
            status.color = color.hex(
                "#9fcca8" if done else GOLD if active else "#c3a594"
            )
        entry = quest.chain[self.selected]
        done = entry["id"] in quest.completed
        active = not done and self.selected == quest.index
        number = ("I", "II", "III")[self.selected]
        self.chapter.text = (
            f"CHAPTER  {number}     /     {self.rows[self.selected][1].text}"
        )
        self.heading.text = entry["title"]
        self.story.text = entry["story"]
        self.story.scale = min(0.93, 0.655 / self.story.width)
        for i, (dot, core, title, hint) in enumerate(self.tasks):
            past = done or (active and i < quest.stage)
            current = active and i == quest.stage
            dot.color = color.hex(RED if current else "#375640" if past else "#9a7754")
            core.color = color.hex(
                "#e5ae52" if current else "#375640" if past else "#ead0a0"
            )
            title.text, hint.text = entry["steps"][i]["detail"].splitlines()
            title.color = color.hex(RED if current else "#375640" if past else INK)
            if past:
                hint.text = "Completed"
        self.reward_heading.text = "REWARD CLAIMED" if done else "QUEST REWARD"
        self.reward.text = (
            f"{GOLD_PER_QUEST} gold coins   +   {entry['quiver']} arrow slots"
        )


def destination(game):
    """Project targets from their home region into the current map."""
    event = game.quest.step["events"][0]
    ox, oz = ORIGIN[game.level.district]

    def local(region, pos, lift=2.5):
        x, z = ORIGIN[region]
        return Vec3(pos[0] + x - ox, pos[1] + lift, pos[2] + z - oz)

    if event == "guard" or event.startswith("dialogue:"):
        return local(None, game.pit.trainer.position)
    if event == "arrow:warrior":
        targets = [t for t in game.practice_targets if t.enabled]
        if targets:
            return min(
                (local(None, t.position, 1) for t in targets),
                key=lambda p: (p - game.player.body.position).length(),
            )
    if event == "walk:kings_landing":
        if game.level is game.pit and game.player.body.z > forest_trail.NORTH + 2:
            return Vec3(0, 3, forest_trail.NORTH)
        return local(kings_landing, (0, 0, 57))
    if event == "mount:horse" or (
        event == "ride:dragon_pit" and not game.player.body.mount
    ):
        horses = game.level.collisions.horses
        if game.level is game.city and horses:
            horse = min(
                horses, key=lambda h: (h.position - game.player.body.position).length()
            )
            return horse.position + Vec3(0, 1.6, 0)
        x, z, *_ = layout(kings_landing)
        return local(kings_landing, (x, 0, z))
    if event == "ride:dragon_pit":
        return local(kings_landing, dragon_pit.SPAWN)
    if event in ("near:valerion", "mount:valerion", "flight:valerion"):
        if game.ride:
            if not game.ride.active:
                return local(game.ride.level.district, game.ride.dragon.position, 4)
        else:
            return local(kings_landing, dragon_pit.SPAWN)
    return None
