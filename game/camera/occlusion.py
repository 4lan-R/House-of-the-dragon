from math import floor


class CameraObstacles:
    """Index static boxes and keep live hitboxes and fading objects in view."""

    def __init__(self, obstacles):
        self.obstacles = obstacles
        self.count = -1
        self.fading = set()

    def rebuild(self):
        self.cells = {}
        self.moving = set()
        self.fading.clear()
        self.count = len(self.obstacles)
        for index, (item, bounds) in enumerate(self.obstacles):
            if hasattr(item, "hitbox"):
                self.moving.add(index)
                continue
            if item.opacity != 1:
                self.fading.add(index)
            (left, right), _, (back, front) = bounds
            for i in range(floor(left / 16), floor(right / 16) + 1):
                for j in range(floor(back / 16), floor(front / 16) + 1):
                    self.cells.setdefault((i, j), set()).add(index)

    def nearby(self, focus, length):
        # Actors are appended at level preparation. Dragon transfers also
        # change the obstacle lists of both the old and the new region.
        if self.count != len(self.obstacles):
            self.rebuild()
        x, _, z = focus
        r = length + 0.16
        indices = self.fading.copy()
        for i in range(floor((x - r) / 16), floor((x + r) / 16) + 1):
            for j in range(floor((z - r) / 16), floor((z + r) / 16) + 1):
                indices.update(self.cells.get((i, j), ()))
        for index in self.moving:
            yield self.obstacles[index]
        for index in indices:
            item, bounds = self.obstacles[index]
            yield item, bounds
            if item.opacity != 1:
                self.fading.add(index)
            else:
                self.fading.discard(index)


def entry(bounds, origin, direction, length: float) -> float | None:
    """Sweep a small camera probe against an axis-aligned box."""
    near, far = 0, length
    for (low, high), start, delta in zip(bounds, origin, direction):
        low -= 0.16
        high += 0.16
        if abs(delta) < 1e-6:
            if not low <= start <= high:
                return None
            continue
        a, b = (low - start) / delta, (high - start) / delta
        near, far = max(near, min(a, b)), min(far, max(a, b))
        if near > far:
            return None
    return near


def camera_limit(obstacles, focus, offset, length: float, dt: float) -> float:
    """Shorten the camera arm. Fade only geometry inside the minimum framing distance."""
    origin, direction = tuple(focus), tuple(offset)
    limit = length
    # Reject distant boxes before the ray test. Previously faded objects still
    # need to recover opacity when the camera turns away.
    x, _, z = origin
    reach = length + 0.16
    left, right = x - reach, x + reach
    back, front = z - reach, z + reach
    for item, bounds in obstacles:
        bounds = getattr(item, "hitbox", bounds)
        if item.opacity == 1.0 and (
            bounds[0][1] < left
            or bounds[0][0] > right
            or bounds[2][1] < back
            or bounds[2][0] > front
        ):
            continue
        if not item.enabled or getattr(item, "hp", 1) == 0:
            continue
        target = 1.0
        if entry(bounds, origin, direction, length) is not None:
            hits = (entry(box, origin, direction, length) for box in item.boxes)
            hit = min((d for d in hits if d is not None), default=None)
            if hit is not None:
                if hit < 2.6:
                    target = 0.23
                else:
                    limit = min(limit, hit)
        if item.opacity != target:
            step = dt * (7 if target < item.opacity else 4)
            item.opacity += max(-step, min(step, target - item.opacity))
            if abs(item.opacity - target) < 0.001:
                item.opacity = target
            if hasattr(item, "set_opaque"):
                item.set_opaque(item.opacity == 1)
            for part in getattr(item, "fade_parts", (item,)):
                part.alpha = item.opacity
            for part in getattr(item, "gear_parts", ()):
                part.alpha = item.opacity
    return limit
