"""Roots of Blood. Stage the family portraits separately from the live arena."""

import json
import wave
from math import pi, sin
from pathlib import Path

from panda3d.core import Filename
from ursina import Entity, Text, Vec3, application, camera, color, destroy, scene

from game.core.origins import Origins
from game.entities.character import HERO, Appearance, Character
from game.entities.wyvern import Wyvern, part
from game.entities.wyvern_style import BLACK, GOLD

DATA = Path(__file__).resolve().parents[2] / "data" / "prologue"
BRASS = "d6a356"


def hall(b):
    b(0, -0.12, 0, 32, 0.24, 24, "998275")
    for i in range(-7, 8):
        b(i * 1.6, 0, 0, 0.028, 0.01, 22, "64525a")
    b(0, 0.008, 0, 4, 0.014, 15, "782337")
    b(0, 4, -6, 32, 10, 0.6, "352e41")
    for side in (-1, 1):
        b(side * 1.88, 0.022, 0, 0.05, 0.012, 15, BRASS)
        for j in (2.6, 5.6, 8.6):
            x = side * j
            b(x, 3, -5.58, 1.65, 6, 0.24, "ffce8a")
            for v in (-0.6, 0, 0.6):
                b(x + v, 3, -5.39, 0.09, 6, 0.15, "6e5360")
            for y in (0.9, 3.6, 4.9):
                b(x, y, -5.3, 1.7, 0.1, 0.1, "6e5360")
            for z in (-4, -1.6):
                b(x + side, 3, z, 0.55, 7, 0.6, "574859")
                for y in (0.2, 0.6, 3.8, 4):
                    b(x + side, y, z, 0.75, 0.14, 0.75, BRASS)
        # Rival house standards with a stepped diamond and contrasting borders.
        x = side * 1.45
        tint = "941f39" if side > 0 else "146476"
        b(x, 3.96, -2, 1.65, 0.09, 0.1, BRASS)
        b(x, 2.36, -2, 1.4, 3.15, 0.08, tint)
        for j in (-1, 1):
            b(x + j * 0.63, 2.36, -1.94, 0.04, 3.15, 0.05, BRASS)
        for i in range(-5, 6):
            b(x, 2.63 + i * 0.1, -1.92, 0.11 * (6 - abs(i)), 0.1, 0.05, BRASS)
            b(
                x + i * 0.12,
                0.78 - abs(i) * 0.055,
                -2,
                0.12,
                0.2 + abs(i) * 0.11,
                0.08,
                tint,
            )


def wing_shadow(b):
    for i in range(-12, 13):
        reach = abs(i) / 12
        b(i * 0.28, 0.047, 0.8 * reach, 0.29, 0.01, 2.4 - 1.95 * reach, "331d2a")
    b(0, 0.046, 0, 0.5, 0.01, 4.3, "331d2a")
    b(0, 0.046, 2, 0.8, 0.01, 0.65, "331d2a")


def throne(b):
    for i in range(-6, 7):
        h = 3.3 - 0.17 * abs(i)
        b(i * 0.16, h / 2, -1.28, 0.154, h, 0.28, "211d2a")
        b(i * 0.16, h, -1.28, 0.07, 0.17, 0.1, BRASS)
    b(0, 0.33, -0.96, 2, 0.65, 1, "302836")
    for side in (-1, 1):
        b(side * 0.96, 0.54, -0.96, 0.24, 1, 1.15, "201d2b")


def altar(b):
    b(0, 0.58, 0.68, 2.8, 0.15, 0.72, "6c3e32")
    b(0, 0.67, 0.68, 0.78, 0.04, 0.75, "d9af71")
    for side in (-1, 1):
        b(side * 1.15, 0.29, 0.68, 0.2, 0.58, 0.5, "462d31")
        for i in range(3):
            h = 0.26 + i * 0.13
            x = side * (0.89 + i * 0.16)
            b(x, 0.65 + h / 2, 0.68, 0.09, h, 0.09, "ffe4ac")
            b(x, 0.73 + h, 0.68, 0.065, 0.14, 0.065, "ffac32")
        b(side * 0.16, 0.76, 0.68, 0.19, 0.16, 0.17, BRASS)


def elder(b):
    for side in (-1, 1):
        b(side * 0.147, 1.416, 0.307, 0.163, 0.046, 0.026, "d5d2ce")
        b(side * 0.162, 1.26, 0.279, 0.125, 0.014, 0.018, "b17d69")
        b(side * 0.25, 1.26, 0.22, 0.092, 0.235, 0.15, "c7c6c9")
        b(side * 0.179, 1.162, 0.273, 0.134, 0.17, 0.084, "e5e1dc")
        b(side * 0.074, 1.219, 0.322, 0.136, 0.045, 0.05, "f4f1e9")
    for y in (1.48, 1.526):
        b(0, y, 0.274, 0.307, 0.012, 0.013, "bc8770")
    for i in range(4):
        b(
            0,
            1.119 - 0.056 * i,
            0.307,
            0.412 - 0.075 * i,
            0.061,
            0.083,
            "dedde2" if i % 2 else "f5f1ec",
        )


def crown(b):
    b(0, 1.65, 0, 0.72, 0.09, 0.72, BRASS)
    for i in range(-2, 3):
        b(i * 0.15, 1.74, 0.33, 0.08, 0.24 if i % 2 == 0 else 0.13, 0.08, "f8cb6c")
    b(0, 1.68, 0.39, 0.09, 0.09, 0.05, "bc1836")


def royal(parent, x, hair, cut, outfit="dragon_dress", size=1):
    style = Appearance("edb488", hair, "443879", cut, outfit, "a9afff")
    return Character(style, parent=parent, x=x, scale=size)


class Prologue:
    def __init__(self, game):
        self.game = game
        self.hidden = [e for e in camera.ui.children if e.enabled]
        for e in self.hidden:
            e.enabled = False
        game.world.enabled = game.player.body.enabled = False
        self.stage = Entity()
        self.hall = part(self.stage, hall)
        self.groups = [Entity(parent=self.stage, enabled=False) for _ in range(7)]
        sky, bond, court, heir, wedding, rival, childhood = self.groups
        self.origins = Origins(sky, bond, game.trainer.style, crown, elder)
        self.fog = scene.fog_density
        silver = "e6ddec"
        part(court, throne)
        king = royal(court, 0.63, silver, "swept", size=1.12)
        part(king, crown)
        part(king.head, elder)
        queen = Character(
            Appearance("edb488", "08080e", "050507", "ribbon", "royal_gown", "14141a"),
            parent=court,
            x=-0.63,
        )
        part(queen, crown)
        self.mother = Character(queen.style, parent=childhood, x=-1.85, rotation_y=27)
        part(self.mother, crown)
        self.child = Character(
            HERO, parent=childhood, x=-1.02, scale=0.63, rotation_y=-32
        )
        self.mother.right_arm.rotation_x = -32
        self.hero = Character(HERO, parent=heir, x=0.59)
        self.black = Wyvern(heir, (-0.83, 0, -1.52), 0.27, 1, BLACK)
        self.black.rotation_y = 10
        part(wedding, altar)
        self.pair = [
            Character(
                game.trainer.style, parent=wedding, x=0.55, scale=game.trainer.scale
            ),
            royal(wedding, -0.55, silver, "knot"),
        ]
        self.rival = royal(rival, 0.33, silver, "swept", "army_uniform")
        self.gold = Wyvern(rival, (-0.83, 0, -3.45), 0.46, 1, GOLD)
        self.gold.rotation_y = 0
        self.black.reset_idle()
        self.gold.reset_idle()
        self.shadow = part(rival, wing_shadow)
        self.ui = Entity(parent=camera.ui)
        for side in (-1, 1):
            Entity(
                parent=self.ui,
                model="quad",
                scale=(4, 0.16),
                y=side * 0.425,
                color=color.hex("#0e0c15"),
            )
        self.title = Text(
            parent=self.ui,
            origin=(0, 0),
            y=0.411,
            z=-0.1,
            scale=1.12,
            color=color.hex("#edc37f"),
        )
        self.caption = Text(
            parent=self.ui,
            origin=(0, 0),
            y=-0.42,
            z=-0.1,
            scale=1.25,
            color=color.hex("#fff1de"),
        )
        Text(
            parent=self.ui,
            text="Esc   Skip",
            x=0.81,
            y=0.41,
            z=-0.1,
            origin=(0.5, 0),
            scale=0.8,
            color=color.hex("#c6b5aa"),
        )
        self.fade = Entity(
            parent=self.ui, model="quad", scale=(4, 2), z=-0.3, color=color.black
        )
        self.shots = json.loads((DATA / "shots.json").read_text(encoding="utf-8-sig"))
        self.index = -1
        self.voice = None
        self.next_shot()

    def next_shot(self):
        if self.voice:
            self.voice.stop()
        self.index += 1
        if self.index == len(self.shots):
            self.finish()
            return
        self.elapsed = 0
        shot = self.shots[self.index]
        self.title.text = "ROOTS OF BLOOD     /     " + shot["title"].upper()
        self.captions = shot["captions"]
        path = DATA / (shot["audio"] + ".wav")
        with wave.open(str(path)) as clip:
            self.duration = clip.getnframes() / clip.getframerate() + 1.35
        self.voice = application.base.loader.loadSfx(Filename.fromOsSpecific(str(path)))
        for i, group in enumerate(self.groups):
            group.enabled = i == self.index
        self.hall.enabled = self.index != 0
        scene.fog_density = (42, 103) if self.index == 0 else self.fog
        self.frame(0)

    def advance(self, dt):
        if self.elapsed < 0.45 <= self.elapsed + dt and self.voice:
            self.voice.play()
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.next_shot()
        else:
            self.frame(dt)

    def frame(self, dt):
        t = self.elapsed
        u = t / self.duration
        s = u * u * (3 - 2 * u)
        self.fade.alpha = max(0, 1 - min(t, self.duration - t) / 0.55)
        line = next(
            text
            for start, text in reversed(self.captions)
            if t >= start + 0.45 or start == 0
        )
        if self.caption.text != line:
            self.caption.text = line
        if self.index == 0:
            eye, focus = self.origins.founding(t, u, dt)
        elif self.index == 1:
            eye, focus = self.origins.touch(t, u, dt)
        elif self.index == 2:
            eye = (0.45 * (1 - s), 1.55, 5.65 - 1.85 * s)
            focus = (0, 1.23, 0)
        elif self.index == 3:
            self.hero.right_arm.rotation_x = -62 * sin(pi * u)
            self.hero.head.rotation_y = -14 * sin(pi * u)
            self.black.pose(t, 1, u, dt)
            eye = (0.58 - 0.8 * s, 1.48, 2.42 - 0.34 * s)
            focus = (0.06, 1.27, 0)
        elif self.index == 4:
            for i, person in enumerate(self.pair):
                person.rotation_y = (2 * i - 1) * (22 + 25 * s)
                arm = person.right_arm if i else person.left_arm
                arm.rotation_x = -65 * sin(pi * u)
            eye = (-0.6 + 1.2 * s, 1.85, 3.95 - 0.46 * s)
            focus = (0, 1.19, 0)
        elif self.index == 5:
            self.gold.pose(t, -1, 0, dt, flight=min(1, 0.28 + t * 0.53))
            reveal = min(1, t / 3)
            reveal = reveal * reveal * (3 - 2 * reveal)
            self.shadow.z = -2 + 3 * reveal
            self.shadow.scale = (0.4 + reveal, 1, 1)
            self.gold.neck.rotation_x += 14 * s
            self.rival.head.rotation_y = 16 * (1 - s)
            eye = (0.52, 5 - 3.8 * reveal, 4.25 - 1.8 * s)
            focus = (0, 0.2 + 1.42 * reveal, 0.8 * (1 - reveal))
        else:
            homecoming = self.captions[2][0] + 0.25
            self.fade.alpha = max(self.fade.alpha, 1 - abs(t - homecoming) / 0.48)
            if t < homecoming:
                progress = t / homecoming
                self.child.head.rotation_y = 28 * progress
                eye = (-1.95 + progress, 1.42, 4.45 - 0.91 * progress)
                focus = (-1.44, 1.03, 0)
            else:
                if self.stage.enabled:
                    self.stage.enabled = False
                    self.game.world.enabled = self.game.player.body.enabled = True
                progress = (t - homecoming) / (self.duration - homecoming)
                body = self.game.player.body
                eye = body.position + Vec3(-3.4, 5.8 - 3 * progress, -3.4)
                focus = body.position + Vec3(1 - progress, 1.26, 1 - progress)
        camera.position = eye
        camera.look_at(Vec3(*focus))
        camera.rotation_z = 0

    def finish(self):
        if self.voice:
            self.voice.stop()
        scene.fog_density = self.fog
        destroy(self.ui)
        destroy(self.stage)
        for e in self.hidden:
            e.enabled = True
        g = self.game
        g.world.enabled = g.player.body.enabled = True
        g.prologue = None
        g.view.follow(g.player.body.position, 0)
