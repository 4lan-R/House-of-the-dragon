"""Quest journal and in-world guidance."""

from math import hypot

from ursina import Entity, Text, Vec3, camera, color

from game.systems.quest import GOLD_PER_QUEST
from game.ui.hud import tile
from game.world import dragon_pit, forest_trail, kings_landing
from game.world.frontier import ORIGIN
from game.world.stables import layout

GOLD = "#efc376"
IVORY = "#fff1d8"
MUTED = "#b5aabb"


def label(parent, x, y, text="", tint=IVORY, size=1):
    return Text(
        parent=parent,
        position=(x, y, -0.04),
        origin=(-0.5, 0),
        color=color.hex(tint),
        scale=size,
        text=text,
    )


class QuestUI:
    def __init__(self):
        self.book = Entity(parent=camera.ui, z=-5, enabled=False)
        tile(self.book, 0, 0, 0.03, 4, 1.1, "#100f19").alpha = 0.82
        tile(self.book, 0, 0, 0.02, 1.22, 0.81, GOLD)
        tile(self.book, 0, 0, 0.01, 1.214, 0.804, "#1c1826")
        label(self.book, -0.54, 0.33, "QUEST JOURNAL", GOLD, 1.45)
        label(self.book, 0.31, 0.33, "J  /  ESC   Close", MUTED, 0.85)
        self.footer = label(self.book, -0.54, -0.36, tint=GOLD, size=0.78)
        self.confirming = False
        self.rows = []
        for i in range(3):
            y = 0.23 - i * 0.19
            tile(self.book, 0, y + 0.046, 0, 1.08, 0.002, "#514052")
            self.rows.append(
                (
                    label(self.book, -0.54, y),
                    label(self.book, 0.28, y),
                    label(self.book, -0.54, y - 0.077, size=0.85),
                )
            )
        self.hint = label(camera.ui, 0.42, 0.202, "[J]  Quest journal", GOLD, 0.75)

        self.hint.create_background(padding=(0.032, 0.012))
        self.banner = Entity(parent=camera.ui, y=0.325, enabled=False)
        tile(self.banner, 0, 0, 0, 0.56, 0.104, "#1c1826")
        tile(self.banner, 0, 0.052, -0.01, 0.56, 0.004, GOLD)
        self.notice = label(self.banner, 0, 0.017, tint=GOLD, size=0.87)
        self.notice.origin = (0, 0)
        self.prize = label(self.banner, 0, -0.019, size=0.8)
        self.prize.origin = (0, 0)
        self.remaining = 0
        self.anchor = Entity()
        self.marker = Entity(parent=camera.ui, enabled=False)
        tile(self.marker, 0, 0, 0, 0.024, 0.024, "#352019").rotation_z = 45
        tile(self.marker, 0, 0, -0.01, 0.019, 0.019, "#ffca49").rotation_z = 45
        tile(self.marker, 0, 0, -0.02, 0.009, 0.009, "#573422").rotation_z = 45
        self.distance = label(self.marker, 0, -0.03, "000", size=0.77)
        self.distance.origin = (0, 0)
        self.distance.create_background(padding=(0.024, 0.012))

    def announce(self, entry):
        self.notice.text = "QUEST COMPLETE   /   " + entry["title"].upper()
        self.prize.text = f"+{GOLD_PER_QUEST} gold coins   /   +{entry['quiver']} capacity   /   Quiver refilled"
        self.remaining = 4
        self.banner.enabled = True

    def advance(self, dt):
        if self.banner.enabled:
            self.remaining -= dt
            self.banner.enabled = self.remaining > 0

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
        self.footer.text = (
            "Erase quest progress and rewards?    ENTER   Confirm     ESC   Cancel"
        )

    def open(self, quest):
        self.confirming = False
        state = (
            "Save unavailable"
            if quest.save_error
            else "Autosave on"
            if quest.path
            else "Session only"
        )
        self.footer.text = f"{state}     /     {quest.gold} gold coins     /     +{quest.bonus} arrow capacity         N   New campaign"
        for i, (title, status, details) in enumerate(self.rows):
            entry = quest.chain[i]
            done = entry["id"] in quest.completed
            active = not done and i == quest.index
            title.text = (
                entry["title"].upper()
                + f"   /   +{GOLD_PER_QUEST} gold   /   +{entry['quiver']} arrows"
            )
            status.text = "COMPLETE" if done else "ACTIVE" if active else "LOCKED"
            status.color = color.hex(GOLD if active else MUTED)
            lines = []
            for n, step in enumerate(entry["steps"]):
                prefix = "[x]" if done or (active and n < quest.stage) else "[ ]"
                if active and n == quest.stage:
                    prefix = " > "
                lines.append(prefix + "   " + step["detail"].splitlines()[0])
            details.line_height = 1.25
            details.text = "\n".join(lines)
            details.color = color.hex(IVORY if active else MUTED)
        self.book.enabled = True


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
