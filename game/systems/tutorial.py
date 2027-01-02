"""Physical checkpoints in the training yard and along the road to the pit."""

from math import cos, hypot, sin, tau

from ursina import Entity, Vec3, color

from game.world import dragon_pit, kings_landing

YARD = {
    "walk": (-3, 4, 21),
    "sprint": (3, 4, 21),
    "jump": (3, 4, 18),
    "refill": (0, 4, 20),
}
HORSE = ((-19, 0, -6), (-14, 0, 0))
RINGS = ((158, 12, 0), (135, 12, 0), (112, 12, 0))
PIT = {
    "dragon:walk": (198, 0, 0),
    "dragon:claw": (192, 0, 0),
    "dragon:fire": (184, 0, 0),
    "talons": (102, 0, 0),
}


def checkpoint(q):
    if q.event == "horse:walk":
        return HORSE[len(q.progress)]
    if q.event == "rings" and len(q.progress) < len(RINGS):
        return RINGS[len(q.progress)]
    return PIT.get(q.event)


def block(parent, pos, scale, tint, angle=0):
    Entity(
        parent=parent,
        model="cube",
        position=pos,
        scale=scale,
        color=color.hex(tint),
        rotation_x=angle,
        add_to_scene_entities=False,
    )


class Tutorial:
    def __init__(self):
        self.timber = Entity(enabled=False, position=YARD["jump"])
        block(self.timber, (0, 0.19, 0), (3, 0.38, 0.32), "#915329")
        for x in (-1.25, 1.25):
            block(self.timber, (x, 0.21, 0), (0.16, 0.44, 0.37), "#ecb84c")
        self.dummy = Entity(enabled=False)
        block(self.dummy, (0, 1, 0), (0.26, 2, 0.26), "#693924")
        block(self.dummy, (0, 1.4, 0), (0.24, 0.22, 2), "#915329")
        block(self.dummy, (0, 1.1, 0), (0.73, 1.12, 0.87), "#d99b44")
        block(self.dummy, (0, 1.98, 0), (0.56, 0.56, 0.56), "#ebbe66")
        for x in (-0.38, 0.38):
            block(self.dummy, (x, 1.2, 0), (0.05, 0.55, 0.55), "#992e24")
        self.ring = Entity(enabled=False)
        for i in range(32):
            a = tau * i / 32
            block(
                self.ring,
                (0, 4 * cos(a), 4 * sin(a)),
                (0.22, 0.22, 0.81),
                "#ffce49" if i % 4 else "#fff0aa",
                -360 * i / 32,
            )

    def show(self, g):
        q = g.quest
        state = (q.event, len(q.progress), g.level)
        if getattr(self, "state", None) == state:
            return
        self.state = state
        point = checkpoint(q)
        self.timber.enabled = g.level is g.pit and q.event == "jump"
        self.dummy.enabled = g.level is g.city and q.event in (
            "dragon:claw",
            "dragon:fire",
            "talons",
        )
        self.ring.enabled = (
            g.level is g.city and q.event == "rings" and point is not None
        )
        if self.dummy.enabled:
            self.dummy.position = point
        if self.ring.enabled:
            self.ring.position = point

    @staticmethod
    def hint(g):
        q = g.quest
        if q.chapter >= 5:
            if not g.ride or not g.ride.active:
                return "E to mount Valerion"
            if q.chapter == 6 and g.ride.phase == "perched" and not g.tutorial.landed:
                return "Space to take off"
            if g.ride.attacks.fire_delay and q.event == "dragon:fire":
                return f"Fire ready in {g.ride.attacks.fire_delay:.0f}s"
            if q.event == "talons":
                return "S to brake, hover just above the target"
            return "Your dragon absorbs damage first"
        if q.chapter == 4 and not g.player.body.mount:
            return "E to mount a horse"
        if q.chapter == 2:
            if not g.weapons.ammo:
                return "E in the yard refills arrows"
            if not g.weapons.equipped:
                return "2 to draw your bow"
        if q.chapter == 1:
            if not g.weapons.sword.enabled:
                return "1 to draw your sword"
            if q.event == "parry" and not g.combat.encounter.active:
                return "Strike Daemon to start sparring"
            return "Rest between attacks to regain stamina"
        return f"{q.gold} gold coins"

    def on_foot(self, g, controls, dt):
        q = g.quest
        event = q.event
        body = g.player.body
        if not event or not g.player.health:
            return
        if g.level is g.pit:
            if event == "look" and (controls.look_x or controls.look_y):
                q.emit(event)
            elif event in ("walk", "sprint", "jump"):
                x, y, z = YARD[event]
                if event == "jump":
                    if (
                        abs(body.x - x) < 1.55
                        and abs(body.z - z) < 0.48
                        and body.y > y + 0.38
                        and g.player.speed_y
                    ):
                        q.emit(event)
                elif (
                    hypot(body.x - x, body.z - z) < 1.3
                    and (controls.forward or controls.right)
                    and (
                        event == "walk" or (controls.running and not g.player.exhausted)
                    )
                ):
                    q.emit(event)
            elif event == "dodge" and g.player.evade:
                q.emit(event)
            elif event in ("lock", "parry") and g.combat.encounter.lesson:
                # A player who finishes the duel early can challenge Daemon again.
                g.combat.encounter.lesson = ""
                g.combat.encounter.tags = 0
        elif g.level is g.city:
            if (
                event == "road"
                and not body.mount
                or event == "stable"
                and hypot(body.x + 25, body.z + 6) < 5
            ):
                q.emit(event)
            elif event == "horse:walk" and body.mount:
                x, _, z = checkpoint(q)
                if (
                    not controls.running
                    and controls.forward
                    and hypot(body.x - x, body.z - z) < 2
                ):
                    q.emit(event)
            elif event == "horse:run":
                if (
                    body.mount
                    and controls.running
                    and controls.forward > 0
                    and body.mount.gallop > 0.6
                ):
                    q.emit(event, dt)
                else:
                    q.elapsed = 0
            elif (
                event == "horse:off"
                and not body.mount
                and dragon_pit.contains(body.x, body.z)
            ):
                q.emit(event)

    def mounted(self, g, controls):
        q, ride = g.quest, g.ride
        d = ride.dragon
        if g.level.district is not kings_landing:
            return
        if q.event == "dragon:walk" and ride.phase == "perched" and controls.forward:
            if (d.position - Vec3(*PIT[q.event])).length() < 2.5:
                q.emit(q.event)
        elif q.event == "rings" and ride.phase == "air":
            point = checkpoint(q)
            if point:
                x, y, z = point
                if abs(d.x - x) < 1.5 and hypot(d.y - y, d.z - z) <= 4:
                    q.emit("rings")
            elif (
                ride.boosting
                and len(q.progress) == 3
                or ride.gliding
                and len(q.progress) == 4
            ):
                q.emit("rings")
