"""Oriented roads and land footprints shared by the four coastal and alpine maps."""

from dataclasses import dataclass
from itertools import pairwise
from math import atan2, ceil, degrees, floor
from random import Random

from game.world import strongholds
from game.world.stables import SPUR

# Distances from the center of the Lower Ward, measured along each road.
CENTER = 398
HANDOFF = CENTER - 58
BRIDGE_START = CENTER - 84
ROAD_HALF = 3


@dataclass(frozen=True)
class Realm:
    NAME: str
    ATLAS: tuple
    CAPTION: tuple
    SKY: str
    FOG: tuple
    direction: tuple
    shift: int
    land: tuple
    palette: tuple
    sea: str
    depth: int
    UNIFORM: str
    castle: object
    LIMIT = 86

    @property
    def precipitation(self):
        return getattr(self.castle, "precipitation", None)

    def sheltered(self, x, z):
        shelter = getattr(self.castle, "sheltered", None)
        return bool(shelter and shelter(*self.local(x, z)))

    def xy(self, u, v):
        # Local +v follows the road from the capital. u is the traveler's right.
        a, b = self.direction
        return b * u + a * v, b * v - a * u

    def local(self, x, z):
        a, b = self.direction
        return b * x - a * z, a * x + b * z

    @property
    def origin(self):
        a, b = self.xy(0, CENTER)
        return a, b + self.shift

    @property
    def yaw(self):
        return degrees(atan2(*self.direction))

    @property
    def SPAWN(self):
        x, z = self.xy(0, -37)
        return x, 0, z

    @property
    def GUARD_POSTS(self):
        return [
            self.xy(side * u, v)
            for side in (-1, 1)
            for u, v in getattr(self.castle, "POSTS", ((5, -10), (5, 2), (4, 10)))
        ]

    @property
    def approach_path(self):
        # The eastern roads branch around the dragon terraces before turning
        # back towards the two distant castles.
        if self.shift:
            gate = 78 if self.shift > 0 else -78
            return (
                (78, gate),
                (184, gate),
                (184, self.shift),
                (BRIDGE_START, self.shift),
            )
        return (self.xy(0, 78), self.xy(0, BRIDGE_START))

    def approach(self, x, z):
        u, d = self.local(x, z - self.shift)
        return abs(u) <= ROAD_HALF and BRIDGE_START <= d <= CENTER - 35

    def ground(self, x, z):
        u, v = self.local(x, z)
        if (
            -15 <= u <= -5
            and abs(v - SPUR) <= 6
            or -5 <= u <= 0
            and abs(v - SPUR) <= 2.5
        ):
            return 0
        # At open junctions the planks meet the side street at the full deck width.
        half = 3.5 if floor(v) in getattr(self.castle, "JUNCTION", ()) else ROAD_HALF
        if abs(u) <= half and -84 <= v <= 0:
            return 0
        if any(l <= u <= r and back <= v <= front for l, back, r, front in self.land):
            return 0
        return None

    def block(self, b, city=False):
        ox, oz = self.origin if city else (0, 0)

        def place(u, y, v, w, h, d, tint):
            x, z = self.xy(u, v)
            if self.direction[0]:
                w, d = d, w
            b(ox + x, y, oz + z, w, h, d, tint)

        return place

    def road(self, b, finish=None, city=False):
        place = self.block(b, city)
        start, end = (-82, -34) if city else (-84, -20)
        if finish:
            for v in range(-78, end, 10):
                for s in (-1, 1):
                    if (
                        city != (v < HANDOFF - CENTER)
                        or v == -68
                        or v in getattr(self.castle, "JUNCTION", ())
                    ):
                        continue
                    x = s * 3.23
                    place(x, 0, v, 0.38, 1.55, 0.38, "443942")
                    place(x, 1.55, v, 0.51, 0.46, 0.51, "ffbd55")
                    place(x, 2.01, v, 0.65, 0.17, 0.65, self.palette[1])
                    finish("trail_lamp")
            return
        planks = getattr(self.castle, "BRIDGE", ("aa805b", "936950"))
        for v in range(start, end):
            place(0, -1.15, v + 0.5, 7, 1.15, 1, "534449")
            place(0, 0, v + 0.5, 6.9, 0.04, 0.96, planks[int(v % 3 == 0)])
            for s in (-1, 1):
                if v in getattr(self.castle, "JUNCTION", ()):
                    continue
                if s < 0 and abs(v + 0.5 - SPUR) < 2.5:
                    continue
                place(s * 3.36, 0.04, v + 0.5, 0.24, 0.23, 1, "624f49")
                if v % 5 == 0:
                    place(s * 3, -self.depth, v, 0.58, self.depth, 0.65, "504550")
        if city:
            place(0, -self.depth - 1, -53, 61, 1, 60, self.sea)

    def paving(self, b):
        rng = Random(self.NAME)
        place = self.block(b)
        place(0, -self.depth - 1, 0, 198, 1, 198, self.sea)
        strongholds.horizon(place, rng, self.depth)
        for i, (l, back, r, front) in enumerate(self.land):
            place(
                (l + r) / 2,
                -self.depth,
                (front + back) / 2,
                r - l,
                self.depth - 0.05,
                front - back,
                self.palette[1],
            )
            for column in range(ceil((r - l) / 2)):
                u = l + column * 2
                for v in range(back, front, 2):
                    w, d = min(2, r - u), min(2, front - v)
                    tint = rng.choice(self.palette[2:])
                    place(u + w / 2, -0.055, v + d / 2, w, 0.055 + i * 0.001, d, tint)
        self.road(b)
        for v in range(-20, 16):
            place(0, 0.01, v + 0.5, 4.9, 0.018, 0.97, self.palette[0])
        self.castle.landscape(place, rng)

    def buildings(self, b, finish):
        self.road(b, finish)
        self.castle.build(self.block(b), finish)

    def chart(self, square, rect):
        square(self.LIMIT, "#" + self.sea)
        for l, back, r, front in self.land:
            x, z = self.xy(l, back)
            a, b = self.xy(r, front)
            rect(min(x, a), min(z, b), max(x, a), max(z, b), "#" + self.palette[2])
        x, z = self.xy(-15, SPUR - 6)
        a, b = self.xy(-5, SPUR + 6)
        rect(min(x, a), min(z, b), max(x, a), max(z, b), "#ae8558")
        self.draw_road(rect, False)
        for path in getattr(self.castle, "ROADS", ()):
            for start, end in pairwise(path):
                x, z = self.xy(*start)
                a, b = self.xy(*end)
                rect(
                    min(x, a) - 1.5,
                    min(z, b) - 1.5,
                    max(x, a) + 1.5,
                    max(z, b) + 1.5,
                    "#f8ce84",
                )

    def draw_road(self, rect, city=True):
        ox, oz = self.origin if city else (0, 0)
        x, z = self.xy(-3, -84)
        a, b = self.xy(3, -34 if city else 16)
        rect(ox + min(x, a), oz + min(z, b), ox + max(x, a), oz + max(z, b), "#dfb67b")
