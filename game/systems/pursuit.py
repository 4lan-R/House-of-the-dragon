"""One shared distance field for the squad, rebuilt when the hero changes tile."""

from collections import deque
from math import floor, hypot

from game.core.settings import ARCHER_RETREAT_SPEED, NPC_SPEED
from game.world.layout import LIMIT
from game.world.terrain import ground


class Pursuit:
    def __init__(self, world):
        self.world = world
        self.tiles = {}
        self.goal = None
        for x in range(-LIMIT, LIMIT + 1):
            for z in range(-LIMIT, LIMIT + 1):
                h = ground(x, z)
                if h is not None and world.clearance(x, z, h)[0] <= h:
                    self.tiles[x, z] = h

    def track(self, hero):
        goal = (floor(hero.x + 0.5), floor(hero.z + 0.5))
        if goal not in self.tiles:
            gx, gz = goal
            goal = min(self.tiles, key=lambda p: (p[0] - gx) ** 2 + (p[1] - gz) ** 2)
        if goal == self.goal:
            return
        self.goal = goal
        self.distance = {goal: 0}
        queue = deque([goal])
        while queue:
            x, z = queue.popleft()
            for p in ((x - 1, z), (x + 1, z), (x, z + 1), (x, z - 1)):
                if p in self.distance or p not in self.tiles:
                    continue
                if abs(self.tiles[p] - self.tiles[x, z]) <= 1:
                    self.distance[p] = self.distance[x, z] + 1
                    queue.append(p)

    def retreat(self, npc, hero, dt):
        x, y, z = npc.position
        dx, dz = x - hero.x, z - hero.z
        distance = hypot(dx, dz)
        if distance < 0.001:
            return False
        step = ARCHER_RETREAT_SPEED * dt / distance
        # Try straight back first, then diagonal steps around obstructions.
        for c, s in ((1, 0), (0.8, 0.6), (0.8, -0.6), (0.28, 0.96), (0.28, -0.96)):
            nx = x + (dx * c - dz * s) * step
            nz = z + (dz * c + dx * s) * step
            if ground(nx, nz) is None:
                continue
            support, _ = self.world.clearance(nx, nz, y)
            if not y <= support <= y + 1 or not float(support).is_integer():
                continue
            if self.world.walkable(nx, nz, support, ignore=npc):
                npc.position = (nx, support, nz)
                return True
        return False

    def advance(self, npc, hero, dt):
        x, y, z = npc.position
        cell = floor(x + 0.5), floor(z + 0.5)
        others = [
            (a.x, a.z) for a in self.world.actors if a != npc and a.enabled and a.hp
        ]
        choices = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                p = cell[0] + i, cell[1] + j
                if p not in self.distance or abs(self.tiles[p] - y) > 1:
                    continue
                if (
                    i
                    and j
                    and (
                        (p[0], cell[1]) not in self.tiles
                        or (cell[0], p[1]) not in self.tiles
                    )
                ):
                    continue
                tx, tz = p if p != self.goal else (hero.x, hero.z)
                dx, dz = tx - x, tz - z
                length = hypot(dx, dz)
                if length < 0.01:
                    continue
                crowd = sum(
                    3 for ox, oz in others if (tx - ox) ** 2 + (tz - oz) ** 2 < 0.85
                )
                choices.append(
                    (self.distance[p] + crowd + length * 0.1, dx, dz, length)
                )
        # Steer around a teammate occupying the direct route.
        dx, dz = hero.x - x, hero.z - z
        length = hypot(dx, dz)
        if 0.01 < length < 3.5 and self.distance.get(cell, 99) <= 5:
            for priority, (c, s) in enumerate(
                ((1, 0), (0.8, 0.6), (0.8, -0.6), (0.28, 0.96), (0.28, -0.96))
            ):
                choices.append((priority - 6, dx * c - dz * s, dx * s + dz * c, length))
        for _, dx, dz, length in sorted(choices):
            step = min(1, dt * NPC_SPEED / length)
            nx, nz = x + dx * step, z + dz * step
            if (nx - hero.x) ** 2 + (nz - hero.z) ** 2 < 0.98**2:
                continue
            if any((nx - ox) ** 2 + (nz - oz) ** 2 < 0.95**2 for ox, oz in others):
                continue
            if ground(nx, nz) is None:
                continue
            support, _ = self.world.clearance(nx, nz, y)
            # Only step onto terrain, never onto props or through walls.
            if abs(support - y) > 1 or support != int(support):
                continue
            npc.position = (nx, support, nz)
            return True
        return False
