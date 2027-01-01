"""Reusable quest artwork. Draw the ornament once, then render it as a quad."""

from functools import lru_cache
from math import cos, pi, sin
from os import environ
from pathlib import Path

from panda3d.core import Filename, FontPool
from PIL import Image, ImageDraw
from ursina import Entity, Text, Texture, color

GOLD = "#efc77f"
CREAM = "#fff0cd"
INK = "#382221"
RED = "#852c2b"
BRASS = "#bb874c"


@lru_cache
def typeface(bold):
    name = "georgiab.ttf" if bold else "georgia.ttf"
    path = Path(environ.get("WINDIR", "C:/Windows")) / "Fonts" / name
    if path.is_file():
        font = str(Filename.fromOsSpecific(str(path.resolve())))
        if FontPool.loadFont(font):
            return font
    return Text.default_font


def lettering(parent, x, y, text="", tint=CREAM, size=1, *, center=False, bold=False):
    # Set the font before assigning the text so Ursina uses its actual metrics.
    node = Text(
        parent=parent,
        position=(x, y, -0.05),
        origin=(0 if center else -0.5, 0),
        color=color.hex(tint),
        scale=size,
        font=typeface(bold),
    )
    node.text = text
    return node


def plate(parent, art, x=0, y=0, z=0, scale=0.001):
    return Entity(
        add_to_scene_entities=False,
        parent=parent,
        model="quad",
        position=(x, y, z),
        texture=Texture(art, filtering="bilinear"),
        scale=(art.width * scale, art.height * scale),
    )


def diamond(d, x, y, r, tint, edge=None):
    d.polygon(
        [(x, y - r), (x + r, y), (x, y + r), (x - r, y)],
        fill=tint,
        outline=edge,
        width=2,
    )


def rule(d, x, y, r, tint):
    for s in (-1, 1):
        d.line((x + 14 * s, y, x + r * s, y), tint, 2)
        diamond(d, x + 24 * s, y, 4, tint)
    diamond(d, x, y, 9, tint)


def pennant(kind):
    im = Image.new("RGBA", (100, 128))
    d = ImageDraw.Draw(im)
    for inset, tint in [(0, "#331821"), (3, BRASS), (6, "#761c31"), (10, "#b94242")]:
        d.polygon(
            [
                (inset, 0),
                (99 - inset, 0),
                (99 - inset, 94 - inset // 2),
                (50, 126 - inset),
                (inset, 94 - inset // 2),
            ],
            tint,
        )
    d.polygon([(50, 0), (89, 0), (89, 89), (50, 116)], "#962638")
    d.line((6, 8, 94, 8), GOLD, 3)
    if kind == 0:
        for s in (-1, 1):

            def sword(points, tint, s=s):
                d.polygon([(50 + s * x, y) for x, y in points], tint)

            sword([(-29, 84), (-24, 89), (29, 34), (30, 24), (20, 27)], CREAM)
            sword([(-30, 60), (-26, 56), (-5, 78), (-9, 82)], GOLD)
            diamond(d, 50 - 28 * s, 86, 6, GOLD)
    elif kind == 1:
        for x, y, w in [(20, 40, 19), (38, 24, 24), (61, 40, 19)]:
            d.rectangle((x, y + 7, x + w, 84), GOLD)
            for a in (0, (w - 5) // 2, w - 5):
                d.rectangle((x + a, y, x + a + 5, y + 8), GOLD)
            d.rectangle((x + w // 2 - 2, y + 15, x + w // 2 + 2, y + 24), RED)
        d.polygon([(42, 85), (42, 68), (50, 61), (58, 68), (58, 85)], RED)
    else:
        # A pair of swept wings and a pointed tail.
        for s in (-1, 1):
            d.polygon(
                [
                    (50 + s * x, y)
                    for x, y in [
                        (0, 54),
                        (18, 30),
                        (37, 23),
                        (26, 42),
                        (36, 65),
                        (23, 56),
                        (18, 69),
                        (11, 57),
                        (0, 74),
                    ]
                ],
                GOLD,
            )
        d.polygon(
            [
                (46, 73),
                (45, 36),
                (40, 23),
                (50, 29),
                (62, 25),
                (54, 40),
                (53, 75),
                (63, 86),
                (49, 97),
                (54, 86),
            ],
            CREAM,
        )
    return im


def frame(width, height):
    im = Image.new("RGBA", (width, height))
    d = ImageDraw.Draw(im)
    for m, tint in [
        (0, "#23131a"),
        (3, BRASS),
        (5, "#503230"),
        (9, "#281c24"),
        (12, "#95653b"),
        (13, "#241b23"),
    ]:
        w, h = width - 1 - m, height - 1 - m
        d.polygon(
            [
                (m + 14, m),
                (w - 14, m),
                (w, m + 14),
                (w, h - 14),
                (w - 14, h),
                (m + 14, h),
                (m, h - 14),
                (m, m + 14),
            ],
            tint,
        )
    for x in (14, width - 15):
        for y in (14, height - 15):
            diamond(d, x, y, 6, GOLD)
    return im


def tracker_art():
    im = frame(540, 172)
    d = ImageDraw.Draw(im)
    d.line((104, 57, 507, 57), "#875e40", 2)
    diamond(d, 499, 57, 5, GOLD)
    d.line((104, 128, 507, 128), "#593e35", 1)
    return im


def award_art():
    im = frame(600, 154)
    d = ImageDraw.Draw(im)
    for x in (72, 528):
        rule(d, x, 42, 38, GOLD)
    rule(d, 300, 99, 220, BRASS)
    return im


def seal():
    im = Image.new("RGBA", (130, 132))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        d.polygon(
            [
                (65 + s * x, y)
                for x, y in [(1, 64), (34, 64), (47, 130), (24, 115), (10, 130)]
            ],
            "#711e2a",
        )
    for radius, tint in [
        (53, "#5e2122"),
        (50, "#a63228"),
        (44, "#7f231e"),
        (39, "#ce5340"),
        (36, "#922825"),
    ]:
        d.polygon(
            [
                (
                    65 + cos(i * pi / 24) * (radius + i % 2 * 2),
                    55 + sin(i * pi / 24) * (radius + i % 2 * 2),
                )
                for i in range(48)
            ],
            tint,
        )
    d.polygon(
        [(40, 43), (55, 54), (65, 32), (75, 54), (90, 43), (83, 68), (47, 68)], GOLD
    )
    d.line((47, 73, 83, 73), GOLD, 3)
    return im


def volume():
    im = Image.new("RGBA", (1400, 810))
    d = ImageDraw.Draw(im)
    for m, tint in [
        (0, "#1a1016"),
        (5, "#65412e"),
        (11, "#301c20"),
        (17, BRASS),
        (20, "#3a2023"),
    ]:
        d.rounded_rectangle((m, m, 1399 - m, 809 - m), 24, fill=tint)
    d.rectangle((36, 36, 565, 774), "#291c23", "#96633f", 2)
    for m in (0, 5, 10, 15):
        d.rectangle((560, 37 - m // 2, 1367 - m, 783 - m), "#ac7742", "#633c28", 2)
    paper = Image.new("RGB", (793, 734))
    p = ImageDraw.Draw(paper)
    for x in range(793):
        shade = int(68 * max(0, 1 - x / 75) ** 2 + 30 * max(0, (x - 743) / 50) ** 2)
        p.line((x, 0, x, 734), (239 - shade, 213 - shade, 166 - shade))
    grain = Image.effect_noise(paper.size, 48).convert("RGB")
    im.paste(Image.blend(paper, grain, 0.085), (560, 32))
    for m in (14, 19):
        d.rectangle((560 + m, 32 + m, 1352 - m, 765 - m), outline="#aa7e4b", width=1)
    for x in (590, 1322):
        for y in (62, 735):
            sx = 1 if x < 900 else -1
            sy = 1 if y < 400 else -1
            d.line(
                [
                    (x + sx * 53, y),
                    (x + sx * 17, y),
                    (x, y + sy * 17),
                    (x, y + sy * 53),
                ],
                "#966034",
                3,
            )
            diamond(d, x + sx * 15, y + sy * 15, 6, RED)
    for x in (51, 541):
        for y in (51, 758):
            diamond(d, x, y, 9, BRASS)
            diamond(d, x, y, 4, CREAM)
    for y in (97, 253, 410, 567, 711):
        d.rounded_rectangle((540, y - 8, 578, y + 8), 6, "#4c2b21", "#bc8751", 2)
        d.line((544, y - 3, 574, y - 3), GOLD, 2)
    rule(d, 293, 162, 202, BRASS)
    rule(d, 293, 626, 202, BRASS)
    rule(d, 956, 202, 235, "#996036")
    rule(d, 956, 594, 296, "#996036")
    im.alpha_composite(seal(), (1166, 603))
    return im
