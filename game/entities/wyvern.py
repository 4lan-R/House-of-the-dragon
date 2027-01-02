"""Articulated two-legged wyvern. In rig space the muzzle points along +Z."""

from array import array
from itertools import pairwise
from math import cos, pi, sin
from random import Random

from ursina import Entity, Mesh, Vec3

from game.entities.character.defeat import ease
from game.entities.character.mesh import voxel_mesh
from game.entities.wyvern_style import (
    BLACK,
    GARNET,
    GOLD,
    SCARLET,
    SHEEPSTEELER,
    VEGAAR,
    horns,
)


def part(parent, draw, position=(0, 0, 0)):
    return Entity(
        add_to_scene_entities=False,
        parent=parent,
        position=position,
        model=voxel_mesh(draw),
        double_sided=True,
    )


def spine(b, y, z, height, style):
    for j in range(5):
        w = 0.54 - 0.095 * j
        b(
            0,
            y + height * j / 5,
            z - 0.1 * j,
            w,
            height / 5 + 0.1,
            w,
            style.ridge if j < 3 else style.bone,
        )


def saddle(b):
    b(0, 1.64, 0, 2.9, 0.34, 2.65, "772627")
    b(0, 1.91, 0, 2.12, 0.24, 1.85, "47251f")
    for side in (-1, 1):
        b(side * 1.46, 1.17, 0, 0.22, 1.24, 2.6, "892c29")
        b(side * 1.59, 1.16, 0, 0.09, 1.28, 0.28, "e8b962")
        b(0, 2.11, side * 0.95, 2.1, 0.33, 0.25, "62382b")


def dewlap(b, style):
    # Overlapping pleats beneath the jaw move with the neck when it bows.
    for j in range(10):
        t = j / 9
        drop = 0.52 + 1.72 * sin(pi * t)
        width = 1.65 - 0.65 * t
        y = 1.65 * t - 0.15
        z = 0.7 + 2.34 * t
        b(0, y - drop / 2, z, width, drop + 0.25, 0.36, style.belly)
        b(0, y - drop, z, width + 0.08, 0.24, 0.33, style.ridge if j % 2 else "8c8153")
        for side in (-1, 1):
            b(
                side * width / 2,
                y - drop * 0.48,
                z,
                0.12,
                drop,
                0.19,
                style.scales if j % 2 else style.ridge,
            )


def neck_ropes(b):
    """Lengths of old hemp draped over the shoulders, with two long climbing lines."""
    rng = Random(481)
    for side in (-1, 1):
        for k, length in enumerate((1.6, 2.65, 3.68, 2.1, 3.2, 1.32, 2.45, 0.94)):
            # Each line runs down from the neck, over the scales, then hangs free.
            x = 1.07 + k * 0.183
            z = 3.35 - abs(k - 2) * 0.15 - max(0, k - 4) * 0.29
            width = 0.102 if k == 2 else rng.uniform(0.044, 0.079)
            tint = rng.choice(("917a55", "6d6046", "a38b60", "78674e", "806f50"))
            if k != 2:
                length += rng.uniform(-0.42, 0.34)
            for j in range(22):
                t = j / 21
                a = 0.73 + (x - 0.73) * t
                c = 1.56 + (z - 1.56) * t
                y = 1.62 - 0.32 * t * t + 0.05 * sin(6 * t + k)
                b(side * a, y, c, 0.11, 0.09, 0.115, tint)
            phase = rng.uniform(0, 6)
            count = int(length / 0.085)
            for j in range(count + 1):
                t = j / count
                a = x + 0.09 * sin(t * 5 + phase) * t
                c = z + 0.11 * sin(t * 7 + phase) * t
                y = 1.3 - length * t
                b(
                    side * a,
                    y,
                    c,
                    width,
                    0.105,
                    width,
                    tint if rng.random() > 0.16 else "ac9973",
                )
                if (k == 2 and j % 7 == 3) or rng.random() < 0.045:
                    b(side * a, y, c, width * 1.7, 0.12, width * 1.65, "60523c")
                    b(side * a, y + 0.04, c, width * 1.82, 0.04, width * 1.8, "96805c")
            for strand in (-1, 0, 1):
                for n in range(rng.randint(2, 6)):
                    b(
                        side * a + strand * n * 0.025,
                        y - n * 0.055,
                        c + 0.014 * n,
                        0.032,
                        0.068,
                        0.035,
                        "b09b72" if strand else "736349",
                    )


def torso(b, style):
    b(0, 0, 0, 3.15, 2.48, 4.8, style.hide)
    b(0, 0.94, 0, 2.54, 1.18, 4.4, style.scales)
    b(0, -0.78, 0.34, 2.57, 1.25, 4, style.belly)
    if style is VEGAAR:
        # The old dragon carries its weight low, tapering at both shoulders and hips.
        for j in range(-5, 6):
            z = j * 0.48
            w = 4.85 - 0.066 * j * j
            b(0, -0.54, z, w, 2.54 - 0.033 * j * j, 0.48, style.hide)
            b(0, -1.62, z, w - 0.48, 1.24 - 0.03 * j * j, 0.48, style.belly)
            b(0, 0.63, z, w - 0.59, 1.62 - 0.032 * j * j, 0.48, style.scales)
            for side in (-1, 1):
                for row in range(3):
                    b(
                        side * (w / 2 - 0.11 * row),
                        -0.76 + row * 0.58,
                        z,
                        0.31,
                        0.44,
                        0.42,
                        style.ridge if (j + row * side) % 4 == 0 else style.scales,
                    )
                b(
                    side * (w / 2 - 0.48),
                    1.24 - 0.014 * j * j,
                    z,
                    0.45,
                    0.35,
                    0.39,
                    style.ridge,
                )
        return
    for i in range(7):
        if style is SCARLET:
            spine(b, 1.48, -2.1 + i * 0.65, 1.9 - 0.18 * abs(3 - i), style)
        elif style is not GARNET or i in (1, 5):
            b(0, 1.57, -2.1 + i * 0.65, 0.4, 0.78, 0.39, style.ridge)
        for s in (-1, 1):
            b(s * 1.54, 0.16, -2 + i * 0.65, 0.22, 0.95, 0.51, style.scales)


def eyes(b, style):
    for s in (-1, 1):
        b(s * 0.81, 0, 0.994, 0.49, 0.34, 0.17, style.iris)
        b(s * 0.81, 0.01, 1.095, 0.29, 0.27, 0.06, style.pupil_light)
        b(s * 0.81, 0.015, 1.136, 0.085, 0.28, 0.035, "120d17")
        b(s * 1.09, 0.02, 0.64, 0.08, 0.26, 0.56, style.side_eye)


def crocodile(b, style, lower=False):
    # A low, broad snout with matching rows of short teeth.
    for i in range(9):
        x = 0
        z = 0.78 + i * 0.32
        width = 1.9 - 0.105 * i + (0.34 if i >= 7 else 0)
        b(
            x,
            0 if lower else -0.27,
            z,
            width,
            0.31 if lower else 0.53,
            0.32,
            style.belly if lower else style.hide,
        )
        if not lower:
            b(x, 0.015, z, width * 0.8, 0.12, 0.32, style.scales)
        for s in (-1, 1):
            if not lower and i % 2 == 0:
                b(
                    x + s * width * 0.48,
                    -0.6,
                    z,
                    0.135,
                    0.19,
                    0.14,
                    style.bone,
                )
    if not lower:
        b(0, 0.05, 0, 2.2, 1.29, 1.97, style.hide)
        for s in (-1, 1):
            b(s * 0.82, 0.62, 0.54, 0.69, 0.31, 1.1, style.ridge)
            b(s * 0.43, 0.12, 3.14, 0.31, 0.22, 0.32, "271d16")
        for i in range(5):
            b(-1.03, 0.39 - i * 0.17, 0.82 - i * 0.27, 0.24, 0.12, 0.35, "b68668")


def skull(b, style):
    if style is SHEEPSTEELER:
        crocodile(b, style)
        return
    horns(b, style)
    if style is VEGAAR:
        for side in (-1, 1):
            for j in range(4):
                b(side * 1.04, -0.44 + j * 0.19, 0.05, 0.36, 0.13, 1.5, style.ridge)
        for j in range(5):
            b(0.16 + j * 0.11, 0.924, 0.62 - j * 0.22, 0.16, 0.035, 0.26, "b0a679")
    b(0, 0, 0, 2.18, 1.46, 1.95, style.hide)
    b(0, 0.44, 0, 1.7, 0.95, 1.84, style.scales)
    b(0, -0.19, 1.22, 1.64, 0.73, 1.56, style.hide)
    b(0, 0.13, 1.02, 1.23, 0.31, 1.28, style.scales)
    for s in (-1, 1):
        b(s * 0.53, 0.11, 1.91, 0.32, 0.22, 0.22, "080810")
        b(s * 0.89, 0.53, 0.76, 0.69, 0.24, 0.96, style.ridge)
        b(s * 0.59, 0.43, 1.04, 0.39, 0.16, 0.21, style.scales)
        for j in range(3):
            b(
                s * (1.04 + 0.19 * j),
                -0.17 + j * 0.2,
                -0.25 - j * 0.34,
                0.49,
                0.43,
                0.83,
                style.scales,
            )
            b(s * 0.71, -0.65, 1.16 + 0.34 * j, 0.13, 0.31, 0.15, style.bone)


class Wing(Entity):
    """Grounded wrists support the chest. The long wing fingers fold back over the hips."""

    def __init__(self, parent, side):
        super().__init__(parent=parent, double_sided=True)
        self.side = side
        self.torn = False
        folded = self.geometry(False)
        opened = self.geometry(True)
        self.model = Mesh(vertices=folded, triangles=self.triangles, colors=self.colors)
        self.start = [axis for v in folded for axis in v]
        self.delta = [axis for a, b in zip(folded, opened) for axis in b - a]
        self.last = None
        self.pose(0)

    def geometry(self, opened):
        style = self.parent.style

        def point(x, y, z):
            return Vec3(self.side * x, y, z)

        shoulder = point(1.2, 3.2, 1.3)
        hip = point(1.4, 2, -1.9)
        if opened:
            elbow, wrist = point(3.1, 4.8, 0.5), point(5.7, 5.7, 2)
            tips = [point(10, 4.1, 0), point(8, 2.6, -2), point(5, 2, -3.6), hip]
        else:
            elbow, wrist = point(2.6, 3.8, -0.6), point(3.1, 0.32, 2.55)
            tips = [
                point(2.8, 5.3, -1.7),
                point(3.1, 3.6, -3.6),
                point(2.6, 1.35, -4.1),
                hip,
            ]

        # Extend the fingers from the wrist so the planted claws never slide.
        if style.wingspan != 1:
            tips = [wrist + (tip - wrist) * style.wingspan for tip in tips[:-1]] + [hip]

        # Skin each voxel to the wrist so a swipe leaves the shoulder attached.
        weights = []

        def bones(b):
            def rod(a, end, width, count, start_weight, end_weight):
                for i in range(count + 1):
                    t = i / count
                    weights.extend(
                        [start_weight + (end_weight - start_weight) * t] * 24
                    )
                    pos = a + (end - a) * t
                    w = width * (1 - t * 0.23)
                    b(*pos, w, w, w, style.hide if i % 5 else style.scales)

            rod(shoulder, elbow, 0.95, 6, 0, 0.42)
            rod(elbow, wrist, 0.76, 10, 0.42, 1)
            for j, tip in enumerate(tips):
                rod(wrist, tip, 0.45 if not j else 0.27, 32, 1, 0)
            weights.extend([1] * 24 * 4)
            b(*wrist, 0.95, 0.64, 0.94, style.scales)
            for j in (-1, 0, 1):
                toe = wrist + point(j * 0.32, -0.16, 0.58 - abs(j) * 0.11)
                b(*toe, 0.24, 0.29, 0.68, style.bone)

        mesh = voxel_mesh(bones)
        vertices = [Vec3(*v) for v in mesh.vertices]
        self.triangles = list(mesh.triangles)
        self.colors = list(mesh.colors)
        self.membrane_start = len(vertices)
        for panel, (a, b) in enumerate(pairwise(tips)):
            # A ring of triangles around a ragged opening. Matching wrist weights
            # keep the holes open during folding, flight and claw strikes.
            rim = [
                wrist,
                (wrist + a) / 2,
                a,
                (a + b) * 0.42 + wrist * 0.16,
                b,
                (b + wrist) / 2,
            ]
            center = (wrist + a + b) / 3
            n = len(vertices)
            for k, (point_on_edge, weight) in enumerate(
                zip(rim, (1, 0.5, 0, 0.16, 0, 0.5))
            ):
                r = (0.22, 0.46, 0.31, 0.36, 0.26, 0.51)[(k + panel + self.side) % 6]
                vertices.extend((point_on_edge, center + (point_on_edge - center) * r))
                weights.extend((weight, (1 - r) / 3 + weight * r))
                inner = style.ridge if style is VEGAAR else style.membrane[2]
                for tint in (style.membrane[k % 4], inner):
                    self.colors.append((*[c / 255 for c in bytes.fromhex(tint)], 1))
                u, v = n + 2 * k, n + 2 * ((k + 1) % 6)
                self.triangles.extend(((u, v, u + 1), (v, v + 1, u + 1)))
        self.weights = weights
        return vertices

    def rake(self, offset):
        self.last = None
        positions = array(
            "f",
            (
                a + self.weights[i // 3] * offset[i % 3]
                for i, a in enumerate(self.start)
            ),
        )
        self.upload(positions)

    def pose(self, amount):
        if amount == self.last:
            return
        self.last = amount
        # Ursina 7 keeps positions in the first array, separate from colors and indices.
        positions = array("f", (a + d * amount for a, d in zip(self.start, self.delta)))
        self.upload(positions)

    def upload(self, positions):
        # Each panel alternates six outer and inner vertices. Closing the inner
        # ring to a single point fills the panel without rebuilding the mesh.
        elder = self.parent.style is VEGAAR
        if self.torn == elder:
            for start in range(self.membrane_start * 3, len(positions), 36):
                for axis in range(start, start + 3):
                    center = (
                        positions[axis] + positions[axis + 12] + positions[axis + 24]
                    ) / 3
                    for i in range(axis + 3, axis + 36, 6):
                        if elder:
                            # Vegaar has old tears even at full health.
                            positions[i] = center + (positions[i] - center) * 1.4
                        else:
                            positions[i] = center
        upload_positions(self.model, positions)


def upload_positions(mesh, positions):
    geom = mesh.geomNode.modify_geom(0)
    data = geom.modify_vertex_data().modify_array(0)
    data.modify_handle().set_data(positions.tobytes())


def leg(b, style, s):
    b(s * 1.37, 2.06, -0.68, 1.17, 1.95, 1.75, style.hide)
    b(s * 1.54, 1.44, -0.23, 0.91, 1.1, 1.04, style.scales)
    b(s * 1.56, 0.87, -0.7, 0.72, 1.23, 0.76, style.hide)
    b(s * 1.56, 0.33, -0.16, 1.12, 0.61, 1.74, style.scales)
    for j in (-1, 0, 1):
        b(
            s * 1.56 + j * 0.41,
            0.19,
            0.88 - abs(j) * 0.17,
            0.28,
            0.36,
            0.75,
            "ad967e" if style is BLACK else style.bone,
        )


class HindLeg(Entity):
    """Keep the hip attached while the hock and talons reach below the body."""

    def __init__(self, dragon, side):
        mesh = voxel_mesh(lambda b: leg(b, dragon.style, side))
        super().__init__(
            parent=dragon, model=mesh, double_sided=True, add_to_scene_entities=False
        )
        self.side = side
        self.extended = False
        # The toes and paw travel together. Blend the shin into a fixed hip.
        self.weights = [ease((2.85 - y) / 2.23) for _, y, _ in mesh.vertices]

    def strike(self, offset):
        self.extended = True
        self.position += offset
        positions = array("f")
        for (x, y, z), weight in zip(self.model.vertices, self.weights):
            # Counter the foot translation above the knee.
            positions.extend(
                (
                    x + offset.x * (weight - 1),
                    y + offset.y * (weight - 1),
                    z + offset.z * (weight - 1),
                )
            )
        upload_positions(self.model, positions)

    def retract(self):
        if self.extended:
            self.extended = False
            self.x = 0
            upload_positions(
                self.model, array("f", (a for v in self.model.vertices for a in v))
            )


class Wyvern(Entity):
    def __init__(self, parent, position, size, facing, style):
        super().__init__(
            parent=parent, position=position, scale=size, rotation_y=90 * facing
        )
        self.style = style
        self.facing = facing
        self.fire_recoil = 0
        self.rng = Random(int(self.x * 100 + self.z))
        self.feet = [HindLeg(self, side) for side in (-1, 1)]

        # Keep the contact shadow with the moving body.
        def shadow(b):
            for j in range(-4, 5):
                b(
                    0,
                    0.065,
                    j,
                    6.6 - abs(j) * 0.74,
                    0.015,
                    1,
                    "29262c" if style is VEGAAR else "77564f",
                )

        self.shadow = part(self, shadow)
        self.chest = part(self, lambda b: torso(b, style), (0, 2.68, 0))

        if style is BLACK:
            self.saddle = part(self.chest, saddle)
            self.saddle.enabled = False
        if style is VEGAAR:
            self.ropes = part(self.chest, neck_ropes)
        long_neck = style is GARNET

        def neck(b):
            if style is VEGAAR:
                dewlap(b, style)
            if long_neck:
                for j in range(15):
                    t = j / 14
                    y = 2.5 * t - 0.56 * sin(t * 2 * pi)
                    z = 4.6 * t
                    w = 1.5 - 0.55 * sin(t * pi)
                    b(0, y, z, w, w, 0.8, style.hide)
                    b(0, y - w * 0.42, z, w * 0.66, 0.33, 0.72, style.belly)
                    b(0, y + w * 0.4, z, w * 0.7, 0.35, 0.72, style.scales)
                return
            for i in range(6):
                w = 1.86 - i * 0.135
                b(0, 0.36 * i, 0.39 * i, w, 1.21, w, style.hide)
                b(
                    0,
                    0.36 * i - 0.25,
                    0.39 * i + w * 0.43,
                    w * 0.78,
                    0.54,
                    0.43,
                    style.ridge,
                )
                if style is SCARLET:
                    spine(b, 0.36 * i + 0.7, 0.39 * i - 0.14, 1.1, style)
                else:
                    b(
                        0,
                        0.36 * i + 0.81,
                        0.39 * i - 0.14,
                        0.34,
                        0.58,
                        0.35,
                        style.scales,
                    )

        self.neck = part(self.chest, neck, (0, 0.28, 1.85))
        head_position = (0, 2.5, 4.6) if long_neck else (0, 2.03, 2.47)
        self.head = part(self.neck, lambda b: skull(b, style), head_position)
        self.eyes = part(self.head, lambda b: eyes(b, style), (0, 0.23, 0))
        self.jaw = part(
            self.head,
            lambda b: (
                crocodile(b, style, True)
                if style is SHEEPSTEELER
                else b(0, 0, 0.92, 1.43, 0.32, 1.96, style.scales)
            ),
            (0, -0.79, 0.02),
        )
        self.wings = [Wing(self, side) for side in (-1, 1)]
        self.stride = 0
        self.slash = Entity(parent=self, double_sided=True, enabled=False)
        self.tail = []
        parent = self.chest
        tail_count = 16 if long_neck else 9
        for i in range(tail_count):
            w = 1.7 - i * 1.36 / (tail_count - 1)

            def segment(b, w=w):
                b(0, 0, -0.48, w, w * 0.85, 1.23, style.hide)
                if style is SCARLET:
                    spine(b, w * 0.4, -0.5, w * 0.85, style)
                elif not long_neck:
                    b(0, w * 0.49, -0.5, w * 0.25, w * 0.35, 0.42, style.ridge)

            parent = part(parent, segment, (0, -0.24, -2 if not i else -1))
            self.tail.append(parent)
        self.embers = [
            part(self, lambda b: b(0, 0, 0, 1, 1, 1, "ffbc35")) for _ in range(12)
        ]
        self.fire = []
        for i in range(17):
            tint = ("fff097", "ffb72a", "ff641e")[i % 3]
            self.fire.append(part(self.head, lambda b, c=tint: b(0, 0, 0, 1, 1, 1, c)))

    def step(self, distance, dt):
        # Opposite wing and hind foot swing together. Settle into stance at rest.
        self.stride += distance / (self.scale_x * 0.95)
        self.weight += (
            min(1, abs(distance) / max(0.001, dt * 1.8)) - self.weight
        ) * min(1, dt * 14)
        for wing, foot in zip(self.wings, self.feet):
            phase = self.stride + (pi if wing.side < 0 else 0)
            swing = sin(phase) * self.weight
            reach = cos(phase) * self.weight
            wing.y = max(0, swing) * 0.68
            wing.z = -reach * 0.88
            foot.y = max(0, -swing) * 0.55
            foot.z = reach * 0.88
        self.chest.y += self.weight * (0.11 - 0.11 * cos(2 * self.stride))
        self.chest.rotation_z = 3 * self.weight * sin(self.stride)
        self.neck.rotation_x += 4 * self.weight * cos(2 * self.stride)

    def flying_pose(self, t, spread, beat, bank):
        self.rotation_z = bank
        self.shadow.enabled = spread < 0.12
        self.neck.rotation_x += 25 * spread
        self.head.rotation_x -= 20 * spread
        for wing, foot in zip(self.wings, self.feet):
            # Rotate about the shoulder, compensating for the rig's ground origin.
            angle = spread * (0.32 + beat * 0.55 * sin(t * 7))
            wing.rotation_z = wing.side * angle * 180 / pi
            wing.x = wing.side * (1.2 * (1 - cos(angle)) - 3.2 * sin(angle))
            wing.y = 3.2 * (1 - cos(angle)) + 1.2 * sin(angle)
            foot.x = 0
            if not spread:
                foot.retract()
            foot.y = spread * 0.85
            foot.z = -spread * 1.12
        for segment in self.tail:
            segment.y += 0.21 * spread
            segment.rotation_y *= 1 - 0.75 * spread

    def reset_idle(self):
        self.fire_recoil = 0
        self.stride = self.weight = 0
        self.step(0, 0)
        self.idle = "watch"
        self.remaining = self.rng.uniform(1, 7)
        self.preen = 0
        self.sleep = 1 if self.style is VEGAAR else 0
        self.side = self.facing
        self.pose(0, None, 0, 0)

    def update_idle(self, dt, called):
        if self.style is VEGAAR and not called:
            self.idle = "sleep"
            self.remaining = 10
        self.remaining -= dt
        if called:
            self.idle = "watch"
            self.remaining = 3
        elif self.remaining <= 0:
            if self.idle != "watch":
                self.idle = "watch"
                self.remaining = self.rng.uniform(3, 7)
            elif self.rng.random() < 0.4:
                self.idle = "sleep"
                self.remaining = self.rng.uniform(8, 14)
            else:
                self.idle = "preen"
                self.side *= -1
                self.remaining = self.rng.uniform(3, 5)
        # Ease back to attention before the keeper finishes raising the staff.
        wake_time = 0.6 if called else 1.3
        if self.idle == "sleep":
            self.sleep = min(1, self.sleep + dt / 1.8)
        else:
            self.sleep = max(0, self.sleep - dt / wake_time)
        if self.idle == "preen":
            self.preen = min(1, self.preen + dt / 0.95)
        else:
            self.preen = max(0, self.preen - dt / 0.6)

    def pose(self, t, cue, progress, dt, *, flight=0):
        self.slash.enabled = False
        self.fire_recoil = max(0, self.fire_recoil - dt)
        recoil = min(1, self.fire_recoil * 2)
        self.update_idle(dt, cue is not None or recoil > 0)
        sleep, preen = ease(self.sleep), ease(self.preen)
        peck = preen * (0.5 + 0.5 * sin(t * 7)) ** 3
        action = ease(progress * 4) * ease((1 - progress) * 4)
        bow = action if cue == 0 else 0
        spread = action if cue == 1 else 0
        flame = action if cue == 2 else 0
        alert = (1 - sleep - preen) * (1 - action)
        self.chest.y = (
            2.68
            + 0.08 * sin(t * 2) * (1 - sleep)
            + sleep * (0.055 * sin(t * 1.1) - 0.24)
            - bow * 0.23
        )
        long_neck = self.style is GARNET
        rest_angle = 47 if long_neck else 73
        self.neck.rotation = (
            bow * (28 if long_neck else 39)
            - flame * 27
            + 2 * sin(t * 1.6) * alert
            + rest_angle * sleep
            + 22 * preen
            + peck * 5,
            7 * sin(t * 0.8) * alert
            + 12 * sleep
            + self.side * ((112 if long_neck else 80) * preen + 6 * peck),
            0,
        )
        self.head.rotation = (
            bow * 7 - flame * 7 - rest_angle * sleep - 9 * preen + peck * 17,
            self.side * ((103 if long_neck else 77) * preen + 17 * peck),
            self.side * 10 * preen,
        )
        if self.style is VEGAAR:
            self.eyes.enabled = sleep < 0.8
        self.eyes.scale_y = max(0.025, 1 - ease(sleep * 2))
        self.jaw.rotation_x = (
            (3 + 2 * sin(t * 2)) * alert + flame * 30 + 11 * (preen - peck)
        )
        if recoil:
            self.neck.rotation_x -= 23 * recoil
            self.head.rotation_y += 14 * sin(t * 12) * recoil
            self.jaw.rotation_x += 30 * recoil
            spread = max(spread, 0.65 * recoil)
        if self.style is GOLD:
            spread += flame
        torn = (
            hasattr(self, "max_hp")
            and getattr(self, "hp", self.max_hp) * 4 <= self.max_hp
        )
        for wing in self.wings:
            if wing.torn != torn:
                wing.torn = torn
                wing.last = None
            wing.scale_y = 1
            wing.pose(flight or spread * (0.94 + 0.06 * sin(progress * 6 * pi)))
        for i, segment in enumerate(self.tail):
            segment.rotation_y = (
                8 + sleep * 7 + (1 - sleep) * 6 * sin(t * 1.4 - i * 0.41)
            )
            segment.y = -0.24 + 0.035 * sleep
            if long_neck:
                segment.y *= 0.57
                segment.rotation_y *= 0.54
        for ember in self.embers:
            ember.enabled = False
        for i, spark in enumerate(self.fire):
            spark.enabled = flame > 0.42
            if spark.enabled:
                f = (t * 1.8 + i / 17) % 1
                spark.position = (
                    sin(i * 7) * f,
                    -0.69 + cos(i * 5) * f * 0.7,
                    1.89 + f * 7 * flame,
                )
                spark.scale = (0.32 + f) * flame
                spark.rotation_z = t * 113 + i * 41
