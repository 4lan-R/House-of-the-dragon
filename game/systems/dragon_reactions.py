"""Keeper interception and territorial attacks in the training rings."""

from math import atan2, cos, degrees, hypot, pi, sin

from ursina import Mesh, Vec3

from game.entities.character.defeat import ease
from game.entities.wyvern_style import GARNET, SHEEPSTEELER
from game.systems.collision import update_hitbox


def turn(actor, heading, dt):
    error = (heading - actor.rotation_y + 180) % 360 - 180
    limit = 250 * dt
    if hasattr(actor, "handling"):
        limit *= actor.handling.turn
    actor.rotation_y += max(-limit, min(limit, error))


def move(actor, goal, speed, dt, body, clearance):
    delta = goal - actor.position
    distance = min(delta.length(), speed * dt)
    if distance:
        next_position = actor.position + delta.normalized() * distance
        # Never sweep the returning keeper or wyvern over a stationary player.
        if (
            abs(next_position.x - body.x) < clearance
            and abs(next_position.z - body.z) < clearance
        ):
            return 0
        actor.position = next_position
    return distance


def update_bounds(dragon):
    x, y, z = dragon.position
    s = dragon.scale_x
    head = dragon.head.world_position
    if dragon.style is SHEEPSTEELER:
        head += dragon.head.forward.normalized() * 1.4 * s
    r = 3.3 * s
    dragon.boxes = [
        ((x - r, x + r), (y, y + 4.2 * s), (z - r, z + r)),
        (
            (head.x - 1.45 * s, head.x + 1.45 * s),
            (head.y - 1.1 * s, head.y + 1.1 * s),
            (head.z - 1.45 * s, head.z + 1.45 * s),
        ),
    ]
    # The moving head can sweep over the hero. Only the planted body blocks walking.
    dragon.walk_boxes = dragon.boxes[:1]
    dragon.hitbox = tuple(
        (min(a, c), max(b, d)) for (a, b), (c, d) in zip(*dragon.boxes)
    )


class Greeting:
    def __init__(self, dragon, keeper):
        self.dragon = dragon
        self.keeper = keeper
        self.origin = Vec3(dragon.position)
        self.post = Vec3(keeper.position)
        keeper.mobile_obstacle = True
        self.reset()

    def reset(self):
        self.dragon.position = self.origin
        self.keeper.position = self.post
        self.keeper.rotation_y = self.keeper.facing
        self.keeper.left_leg.rotation_x = self.keeper.right_leg.rotation_x = 0
        self.keeper.grip.rotation = (26, 0, 0)
        update_hitbox(self.keeper)
        self.elapsed = 0
        self.seen = False
        self.pace = 0
        self.brace = 0
        self.blocking = False

    def tick(self, body, dt, training):
        d, k = self.dragon, self.keeper
        delta = body.position - self.origin
        delta.y = 0
        distance = delta.length()
        if distance > 18:
            self.seen = False
        if training or distance > 17:
            self.elapsed = 0
        elif (
            not self.seen
            and 3 < distance < 16
            and delta.x < 0
            and abs(body.y - self.origin.y) < 3
        ):
            self.seen = True
            self.elapsed = 0.01
            self.direction = delta.normalized()
        self.blocking = False
        if self.elapsed:
            self.elapsed += dt
            if self.elapsed > 4.8:
                self.elapsed = 0
        t = self.elapsed
        if t:
            # Follow a moving hero until the keeper plants the staff.
            if t < 1.3 and distance > 3 and delta.x < 0:
                self.direction = (
                    self.direction
                    + (delta.normalized() - self.direction) * min(1, dt * 5)
                ).normalized()
            direction = self.direction
            turn(d, degrees(atan2(direction.x, direction.z)), dt)
            advance = min(3.6, max(0, distance - 4.5))
            # Approach, check the stride at the staff, then give a little ground.
            check = ease((t - 1.76) / 0.35)
            travel = advance * ease((t - 0.4) / 1.4) - 0.33 * check
            goal = self.origin + direction * max(0, travel) * (
                1 - ease((t - 3.6) / 1.2)
            )
            stop = (
                self.origin
                + direction * (advance + 2.95)
                + Vec3(-direction.z, 0, direction.x) * 0.52
            )
            stop.y = self.post.y
            self.blocking = 1.05 < t < 3.9
            self.brace = ease((t - 0.72) / 0.6) * (1 - ease((t - 3.32) / 0.72))
            turn(k, degrees(atan2(-direction.x, -direction.z)), dt)
            if t > 3.9:
                stop = self.post
        else:
            stop, goal = self.post, self.origin
            self.brace = 0
            turn(k, k.facing, dt)
            turn(d, d.facing * 90, dt)
        step = move(k, stop, 6.5, dt, body, 1.0)
        self.pace += step * 3.7
        stride = sin(self.pace) * min(1, step / max(dt * 3, 0.001))
        k.left_leg.rotation_x = 25 * stride + 12 * self.brace
        k.right_leg.rotation_x = -k.left_leg.rotation_x
        # Rotate the staff across both palms as the handler widens his stance.
        if not training:
            lift = 66 * self.brace
            k.right_arm.rotation_x = -26 - lift
            k.left_arm.rotation_x = -92 * self.brace + 18 * stride * (1 - self.brace)
        k.grip.rotation = (26 + 66 * self.brace, 0, -88 * self.brace)
        update_hitbox(k)
        before = Vec3(d.position)
        move(d, goal, 7 if training else 4.4, dt, body, 1.65)
        d.step((d.position - before).dot(d.forward.normalized()), dt)
        if t:
            attention = ease(t / 0.4) * (1 - ease((t - 3.8) / 0.85))
            d.neck.rotation_x += attention * (-12 + 23 * check + 4 * sin(5 * t))
            d.head.rotation_x += attention * (8 - 14 * check)
            d.head.rotation_z += 13 * sin((t - 1.8) * 3) * self.brace
            d.jaw.rotation_x += 14 * attention * (1 - check)


FIRE_RANGE = 8.0
WINDUP = 0.8
TRAVEL = 0.44


def claw_offset(phase, side, extent):
    lift = ease(phase / 0.36)
    cut = ease((phase - 0.34) / 0.38)
    settle = 1 - ease((phase - 0.72) / 0.28)
    x = side * (1.3 * lift - 7.7 * cut)
    y = lift * (4.6 - 3.9 * cut)
    z = lift * 0.55 + sin(pi * cut) * max(0, extent - 4.15)
    return Vec3(x, y, z) * settle


def talon_offset(phase, side):
    """Reach forward, hook down through contact, then rake back and tuck."""
    reach = ease(phase / 0.38)
    cut = ease((phase - 0.34) / 0.4)
    recover = 1 - ease((phase - 0.71) / 0.29)
    return (
        Vec3(
            side * 0.42 * reach,
            -1.4 * reach - 2.65 * sin(pi * cut),
            4.15 * reach - 5.25 * cut,
        )
        * recover
    )


def talon_trail(dragon, phase):
    if not 0.36 < phase < 0.86:
        return

    def paths():
        for foot in dragon.feet:
            base = foot.position - talon_offset(phase, foot.side)
            for toe in (-1, 0, 1):
                tip = base + Vec3(
                    foot.side * 1.56 + toe * 0.41, 0.19, 1.255 - abs(toe) * 0.17
                )
                yield [tip + talon_offset(t, foot.side) for t in trail_times(phase)]

    draw_trail(dragon.slash, phase, paths(), Vec3(1, 0, 0))


def trail_times(phase):
    return [max(0.34, min(0.72, phase - i * 0.022)) for i in range(9)]


def claw_trail(dragon, phase, side, extent):
    if not 0.36 < phase < 0.86:
        return
    offsets = [claw_offset(t, side, extent) for t in trail_times(phase)]
    paths = (
        [offset + Vec3(3.1 * side, 0.16 + toe * 0.29, 3.45) for offset in offsets]
        for toe in (-1, 0, 1)
    )
    draw_trail(dragon.slash, phase, paths, Vec3(0, 1, 0))


def draw_trail(trail, phase, paths, axis):
    vertices, triangles, colors = [], [], []
    # Sample the claw path in animation time so the ribbons stay smooth at low FPS.
    fade = 1 - ease((phase - 0.69) / 0.17)
    for path in paths:
        for i, tip in enumerate(path):
            edge = axis * (0.065 * (1 - i / 9) * fade)
            n = len(vertices)
            vertices.extend((tip - edge, tip + edge))
            colors.extend([(1, 0.94 - i * 0.04, 0.69 - i * 0.055, 1)] * 2)
            if i:
                triangles.extend(((n - 2, n - 1, n), (n - 1, n + 1, n)))
    if not trail.model:
        trail.model = Mesh(vertices=vertices, triangles=triangles, colors=colors)
    else:
        if len(trail.model.vertices) != len(vertices):
            trail.model.triangles = triangles
            trail.model.colors = colors
        trail.model.vertices = vertices
        trail.model.generate()
    trail.enabled = True


class Threat:
    def __init__(self, dragon):
        self.dragon = dragon
        self.elapsed = 0
        self.kind = None
        self.hit = False
        self.recovery = 0
        self.swipes = 0
        self.evaded = False
        self.burn = 0.0
        self.aim = None
        self.burning = False
        size = dragon.scale_x
        self.burst = dragon.stats.burst
        self.pause = (
            2.5 if size < 0.45 else 2.0 if size < 0.65 else 1.75 if size < 0.8 else 1.5
        )

    def fire_damage(self, dt):
        # Accumulate fractional damage only after the flame reaches the hero.
        exposure = max(0, min(dt, self.elapsed - WINDUP - TRAVEL))
        self.burn += self.dragon.fire_dps * exposure
        points = int(self.burn + 1e-9)
        self.burn -= points
        return points

    def claw_combo(self, body, distance, reach):
        d = self.dragon
        beat = (self.elapsed - WINDUP) / 0.66
        index = int(beat)
        if index >= 3:
            self.kind = None
            self.swipes = 0
            self.elapsed = -0.45
            return False
        phase = beat - index
        side = -1 if index % 2 == 0 else 1
        wing = d.wings[0 if side < 0 else 1]
        lift = ease(phase / 0.36)
        cut = ease((phase - 0.34) / 0.38)
        settle = 1 - ease((phase - 0.72) / 0.28)
        drive = sin(pi * cut)
        extent = min(reach, distance) / d.scale_x
        # Arc up outside the shoulder and cross the centre at the strike beat.
        wing.rake(claw_offset(phase, side, extent))
        claw_trail(d, phase, side, extent)
        d.chest.z = drive * 0.5
        d.neck.rotation_x -= 10 * lift * settle
        d.head.rotation_y += side * (16 * lift - 32 * cut) * settle
        d.jaw.rotation_x = 5 + 18 * drive
        if phase >= 0.54 and self.swipes == index:
            self.swipes += 1
            incoming = body.position - d.position
            incoming.y = 0
            landed = (
                distance <= reach + 0.45
                and body.y - d.y < 1.45
                and incoming.normalized().dot(d.forward.normalized()) > 0.76
            )
            self.evaded = not landed
            return landed
        return False

    def tick(self, body, dt, *, counterfire=None):
        d = self.dragon
        self.elapsed += dt
        self.burning = False
        if self.kind == "fire" and self.elapsed >= WINDUP + self.burst:
            # Count the next windup as part of the pause between visible bursts.
            self.elapsed -= self.burst + self.pause
            self.kind = None
            self.aim = None
        if self.elapsed < 0:
            return False
        target = self.aim if self.aim is not None else body.position + Vec3(0, 0.98, 0)
        delta = target - d.position
        distance = hypot(delta.x, delta.z)
        turn(d, degrees(atan2(delta.x, delta.z)), dt)
        long_neck = d.style is GARNET
        reach = (8.5 if long_neck else 6.5) * d.scale_x
        close_range = min(reach + 1, 3 + 3 * d.scale_x)
        if self.elapsed >= WINDUP and not self.kind:
            if counterfire is None and distance <= close_range:
                self.kind = "claw" if d.scale_x < 0.65 else "bite"
            else:
                self.kind = "fire"
                self.aim = Vec3(target)
        if self.kind == "claw":
            return self.claw_combo(body, distance, close_range)
        windup = ease(self.elapsed / 0.76)
        progress = ease((self.elapsed - WINDUP) / TRAVEL)
        coil = windup * (1 - progress)
        d.chest.y -= 0.46 * coil
        d.chest.z = -0.55 * coil
        d.neck.rotation_x -= 14 * coil
        d.jaw.rotation_x += 35 * windup
        for wing in d.wings:
            wing.scale_y = 1 - 0.11 * coil
        if self.elapsed < WINDUP:
            return False
        if self.kind == "bite":
            # Hold the open jaw briefly, then snap forward into the target.
            lunge = ease((self.elapsed - 0.89) / 0.31)
            d.neck.rotation_x += (31 if long_neck else 46) * lunge
            d.chest.z += max(-1.2, min(1.45, (distance - reach) / d.scale_x)) * lunge
            d.jaw.rotation_x = 43 * (1 - ease((self.elapsed - 1.12) / 0.12))
            if progress >= 1 and distance > reach + 1.15:
                self.evaded = True
                self.elapsed = 0
                self.kind = None
                return False
        else:
            d.neck.rotation_x += 14 * progress
            d.jaw.rotation_x = 34
        # Aim in the sagittal plane. A full look_at flips the skull at close range.
        pitch = degrees(
            atan2(
                d.head.world_y - target.y,
                max(
                    0.35,
                    distance
                    - (d.head.world_position - d.position).dot(d.forward.normalized()),
                ),
            )
        )
        d.head.rotation = (progress * (min(60, pitch) - d.neck.rotation_x), 0, 0)
        if self.kind == "fire":
            # Sweep the displayed stream against the hero's standing body.
            clear = True
            if counterfire is not None:
                mouth = self.mouth()
                line = counterfire(mouth, target - mouth)
                clear = (mouth + line - target).length_squared() < 1e-6
                self.flame(mouth + line, progress, extend=False)
            else:
                mouth, line = self.flame(target, progress)
            self.burning = clear and progress >= 1 and self.touches(body, mouth, line)
            if progress >= 1:
                self.evaded = not self.burning
            return self.burning
        return progress >= 1

    def touches(self, body, mouth, line):
        length2 = line.length_squared()
        for height in (0.35, 0.98, 1.55):
            offset = body.position + Vec3(0, height, 0) - mouth
            f = max(0, min(1, offset.dot(line) / max(length2, 0.0001)))
            radius = 0.45 + (0.19 + 0.46 * f) * (0.7 + self.dragon.scale_x) * 0.5
            if (offset - line * f).length() <= radius:
                return True
        return False

    def mouth(self):
        d = self.dragon
        return (
            d.head.world_position
            + d.head.forward.normalized()
            * (3.3 if d.style is SHEEPSTEELER else 1.7)
            * d.scale_x
            - d.head.up.normalized() * 0.56 * d.scale_x
        )

    def flame(self, target, progress, *, extend=True):
        d = self.dragon
        mouth = self.mouth()
        line = target - mouth
        # Continue along the committed aim until the stream hits ground or reaches its limit.
        remaining = FIRE_RANGE - hypot(target.x - d.x, target.z - d.z)
        extension = max(0, remaining) / max(0.1, hypot(line.x, line.z))
        if line.y < 0:
            extension = min(extension, max(0, target.y - d.y) / -line.y)
        if extend:
            line *= 1 + extension
        length = line.length()
        yaw = atan2(line.x, line.z)
        pitch = atan2(-line.y, hypot(line.x, line.z))
        right = Vec3(cos(yaw), 0, -sin(yaw))
        up = line.normalized().cross(right)
        t = self.elapsed
        # Overlapping slices keep the core connected even during a fast sweep.
        count = len(d.fire)
        for i, spark in enumerate(d.fire):
            f = (i + 0.5) / count
            angle = f * 17 - t * 21
            width = (0.22 + f * 0.62) * (0.7 + d.scale_x) * progress
            drift = right * sin(angle) + up * cos(angle * 1.3)
            spark.enabled = True
            spark.world_position = (
                mouth + line * (f * progress) + drift * (width * 0.14)
            )
            size = width * (1 + 0.14 * cos(angle))
            spark.scale = Vec3(size, size, length * progress * 1.32 / count) / d.scale_x
            spark.world_rotation = (degrees(pitch), degrees(yaw), angle * 21)
        for i, ember in enumerate(d.embers):
            f = (i / len(d.embers) + t * 1.63) % 1
            angle = i * 2.4 + t * 3
            spread = (0.13 + f * 0.85) * progress
            ember.enabled = True
            ember.world_position = (
                mouth
                + line * (f * progress)
                + (right * cos(angle) + up * sin(angle)) * spread
                + up * (0.6 * f * f * progress)
            )
            width = (0.11 + 0.24 * sin(pi * f)) * progress
            ember.scale = Vec3(width, width, width * 2.3) / d.scale_x
            ember.world_rotation = (degrees(pitch), degrees(yaw), angle * 35)

        return mouth, line

    def recover(self, dt):
        d = self.dragon
        self.recovery += dt
        relax = min(1, dt * 9)
        for part in (d.neck, d.head, d.jaw):
            part.rotation *= 1 - relax
        d.chest.z *= 1 - relax
        if self.kind == "claw":
            d.slash.enabled = False
            for wing in d.wings:
                wing.pose(0)
        for spark in (*d.fire, *d.embers):
            if spark.enabled:
                spark.world_y += dt * 1.7
                spark.scale *= 1 - relax
        if self.recovery > 0.45:
            d.chest.z = 0
            d.pose(0, None, 0, dt)
            return True
        return False
