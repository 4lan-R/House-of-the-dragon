from math import atan2, cos, degrees, exp, hypot, radians, sin

from ursina import Vec3, camera, window

from game.camera.occlusion import camera_limit
from game.core.settings import DEFAULT_ZOOM, FOV, MAX_ZOOM, MIN_ZOOM, MOUSE_SENSITIVITY
from game.world.layout import LIMIT
from game.world.terrain import ground


class ThirdPersonCamera:
    def __init__(self, obstacles: list, *, surface=ground, limit=LIMIT):
        self.ground = surface
        self.limit = limit
        self.obstacles = obstacles
        camera.fov = FOV
        camera.ui_lens.set_film_size(
            camera.ui.scale_x * window.aspect_ratio, camera.ui.scale_y
        )
        self.reset()

    def reset(self) -> None:
        self.pitch = 15
        self.aiming = False
        self.yaw = 0
        self.zoom = self.distance = DEFAULT_ZOOM

    def scroll(self, amount: int) -> None:
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, self.zoom + amount))

    def frame_defeat(self, body, dt: float):
        # Keep the player's chosen heading while raising the camera over the fall.
        blend = 1 - exp(-3.5 * dt)
        self.pitch += (53 - self.pitch) * blend
        self.zoom += (6 - self.zoom) * blend
        # The character pivot is at the feet. Track the torso as it tips over.
        self.follow(body.position + body.up * 0.85 - Vec3(0, 0.95, 0), dt)

    def look(self, x: float, y: float) -> None:
        self.yaw = (self.yaw + x * MOUSE_SENSITIVITY) % 360
        self.pitch = max(2, min(70, self.pitch - y * MOUSE_SENSITIVITY))

    def track(self, heading: float, delta: Vec3, dt: float):
        blend = 1 - exp(-12 * dt)
        self.yaw += ((heading - self.yaw + 180) % 360 - 180) * blend
        slope = degrees(atan2(delta.y, hypot(delta.x, delta.z)))
        self.pitch += (max(5, min(50, 22 - slope * 0.55)) - self.pitch) * blend

    def follow(self, position: Vec3, dt: float) -> None:
        s, c = sin(radians(self.yaw)), cos(radians(self.yaw))
        focus = position + Vec3(0, 1.68 if self.aiming else 0.95, 0)
        tilt = radians(self.pitch)
        offset = Vec3(-s * cos(tilt), sin(tilt), -c * cos(tilt))
        distance = 0.6
        while distance < self.zoom:
            point = focus + offset * distance
            h = self.ground(point.x, point.z)
            if (h is not None and point.y < h + 0.2) or max(
                abs(point.x), abs(point.z)
            ) > self.limit:
                break
            distance += 0.2
        # Pull in immediately at self.obstacles, ease back out as the view clears.
        limit = min(self.zoom, max(0.6, distance - 0.2))
        limit = camera_limit(self.obstacles, focus, offset, limit, dt)
        self.distance = min(
            limit, self.distance + (limit - self.distance) * (1 - exp(-6 * dt))
        )
        camera.position = focus + offset * self.distance
        camera.rotation = (self.pitch - 5, self.yaw, 0)
