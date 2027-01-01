from math import atan2, cos, degrees, exp, hypot, radians, sin

from ursina import Vec3, camera, window

from game.camera.occlusion import CameraObstacles, camera_limit
from game.core.settings import DEFAULT_ZOOM, FOV, MAX_ZOOM, MIN_ZOOM, MOUSE_SENSITIVITY
from game.entities.wyvern_style import GARNET, SCARLET
from game.world.layout import LIMIT
from game.world.terrain import ground


class ThirdPersonCamera:
    def __init__(self, obstacles: list, *, surface=ground, limit=LIMIT):
        self.ground = surface
        self.limit = limit
        self.obstacles = obstacles
        self.index = CameraObstacles(obstacles)
        camera.fov = FOV
        camera.ui_lens.set_film_size(
            camera.ui.scale_x * window.aspect_ratio, camera.ui.scale_y
        )
        self.reset()

    def reset(self) -> None:
        self.shoulder = self.duel = self.orbit = 0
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

    def look(self, x: float, y: float, dt: float = 1 / 60) -> None:
        del dt
        deadzone = 0.002
        if abs(x) > deadzone:
            self.yaw = (self.yaw + x * MOUSE_SENSITIVITY) % 360
        if abs(y) > deadzone:
            self.pitch = max(2, min(70, self.pitch - y * MOUSE_SENSITIVITY))

    def track(self, heading: float, delta: Vec3, dt: float):
        blend = 1 - exp(-12 * dt)
        self.yaw += ((heading - self.yaw + 180) % 360 - 180) * blend
        slope = degrees(atan2(delta.y, hypot(delta.x, delta.z)))
        self.pitch += (max(5, min(50, 22 - slope * 0.55)) - self.pitch) * blend

    def follow(
        self,
        position: Vec3,
        dt: float,
        encounter=False,
        *,
        proximity=0,
        locked=False,
        flying=False,
    ) -> None:
        # Keep the control heading independent of the lock-on camera orbit.
        blend = 1 - exp((-9 if proximity > self.duel else -3.2) * dt)
        self.duel += (proximity - self.duel) * blend
        self.orbit += ((proximity if locked else 0) - self.orbit) * blend
        if self.aiming:
            self.duel = self.orbit = 0
        s, c = sin(radians(self.yaw)), cos(radians(self.yaw))
        focus = position + Vec3(0, 1.68 if self.aiming else 0.95, 0)
        self.shoulder += (float(encounter and not self.aiming) - self.shoulder) * (
            1 - exp(-6 * dt)
        )
        focus += Vec3(-c * 1.7, 0.98, s * 1.7) * self.shoulder
        focus += Vec3(s * 0.63, 0, c * 0.63) * self.duel
        yaw = self.yaw + 54 * self.orbit
        s, c = sin(radians(yaw)), cos(radians(yaw))
        tilt_deg = (
            self.pitch
            + self.shoulder * 6
            + max(0, 38 - self.pitch) * self.duel
            - 14 * self.orbit
        )
        tilt = radians(tilt_deg)
        offset = Vec3(-s * cos(tilt), sin(tilt), -c * cos(tilt))
        zoom = self.zoom - max(0, self.zoom - 5.4) * self.shoulder
        zoom -= max(0, zoom - 5.25) * self.duel
        distance = 0.6
        while distance < zoom:
            point = focus + offset * distance
            h = self.ground(point.x, point.z)
            if (h is not None and point.y < h + 0.2) or (
                not flying and max(abs(point.x), abs(point.z)) > self.limit
            ):
                break
            distance += 0.2
        # Pull in immediately at self.obstacles, ease back out as the view clears.
        limit = min(zoom, max(0.6, distance - 0.2))
        limit = camera_limit(self.index.nearby(focus, limit), focus, offset, limit, dt)
        self.distance = min(
            limit, self.distance + (limit - self.distance) * (1 - exp(-6 * dt))
        )
        camera.position = focus + offset * self.distance
        camera.rotation = (tilt_deg - 5 + self.shoulder * 2 + 4 * self.duel, yaw, 0)

    def frame_lift(self, fall):
        d = fall.dragon
        # Favor the open side of the ring and keep the jaw and ground in shot.
        side = d.right.normalized()
        if side.z * d.z > 0:
            side = -side
        focus = (d.position + fall.start) * 0.5 + Vec3(
            0, 1.65 + 0.45 * (fall.body.y - fall.floor), 0
        )
        camera.position = (
            focus
            + side * (8 + 2 * d.scale_x)
            + d.forward.normalized() * 3
            + Vec3(0, 2.5, 0)
        )
        camera.look_at(focus)
        camera.rotation_z = 0

    def frame_drill(self, school):
        # A side view keeps the flame above the trainers visible.
        dragon = school.keepers[school.cue].target
        size = dragon.scale_x
        offset, height, side, focus_y = (
            (-11, 4.8, 14, 3),
            (-17, 6.4, 0, 3.4),
            (-8, 6, -18, 5.8),
        )[school.cue % 3]
        if dragon.style is SCARLET and school.cue % 3 == 2:
            offset, height, side, focus_y = -9, 13, -16, 5.9
        elif dragon.style is GARNET:
            offset, height, side, focus_y = -10, 7, -21, 6.5
        elif dragon.style.wingspan > 1:
            offset, height, side = -19, 8, -16
        camera.position = (
            dragon.position + Vec3(-dragon.facing * offset, height, side) * size
        )
        camera.look_at(dragon.position + Vec3(3 * dragon.facing, focus_y, 0) * size)
        camera.rotation_z = 0
