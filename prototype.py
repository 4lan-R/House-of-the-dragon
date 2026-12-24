"""House of Dragons — a tiny orthographic voxel game."""
from math import pi, sin

import pygame as pg

from game.core.settings import GAME_TITLE

HEIGHTS = (
    "..11122..",
    ".1111222.",
    "111111221",
    "111111111",
    "221111111",
    "221111111",
    "111111122",
    ".1111122.",
    "..11111..",
)
WORLD = {(x, y): int(h) for y, row in enumerate(HEIGHTS)
         for x, h in enumerate(row) if h != "."}
EMBERS = {(0, 4), (5, 0), (7, 6), (3, 8), (2, 2)}
MOVES = [(pg.K_w, pg.K_UP, (0, -1)), (pg.K_d, pg.K_RIGHT, (1, 0)),
         (pg.K_s, pg.K_DOWN, (0, 1)), (pg.K_a, pg.K_LEFT, (-1, 0))]


def project(x, y, z):
    return round(200 + 18 * (x - y)), round(55 + 9 * (x + y) - 13 * z)


def box(surface, x, y, z, width, height, colors):
    r = width / 2
    corners = [(x-r, y-r), (x+r, y-r), (x+r, y+r), (x-r, y+r)]
    top = [project(a, b, z + height) for a, b in corners]
    base = [project(a, b, z) for a, b in corners]
    for i in (1, 2):
        pg.draw.polygon(surface, colors[i], [top[i], top[i+1], base[i+1], base[i]])
    pg.draw.polygon(surface, colors[0], top)


def background():
    sky = pg.Surface((400, 240))
    for y in range(240):
        color = pg.Color("#342754").lerp("#ff9b76", (y // 8) / 30)
        pg.draw.line(sky, color, (0, y), (399, y))
    pg.draw.circle(sky, "#ffdb98", (330, 66), 27)
    for x, y in [(25, 90), (105, 51), (337, 79), (376, 150), (48, 173)]:
        for dx, dy, w in [(-32, 0, 64), (-15, -4, 34), (-6, -8, 16)]:
            sky.fill("#ffc0a1", (x+dx, y+dy, w, 4))
    return sky


def render(frame, sky, font, player, remaining, time):
    frame.blit(sky, (0, 0))
    px, py, pz = player
    for x, y in sorted(WORLD, key=sum):
        h = WORLD[x, y]
        box(frame, x, y, -1, 1, h+.7, ("#513653", "#392b49", "#714460"))
        grass = "#91cd91" if (x+y) % 2 else "#7fc38a"
        box(frame, x, y, h-.3, 1, .3, (grass, "#286065", "#438773"))
        if (x, y) in remaining:
            u, v = project(x, y, h+.8+.15*sin(time*4+x))
            pg.draw.polygon(frame, "#ed572e", [(u,v-8),(u+6,v),(u,v+7),(u-6,v)])
            pg.draw.polygon(frame, "#ffda54", [(u,v-8),(u,v+5),(u-5,v)])
            frame.fill("#fff6c5", (u-3,v-3,3,4))
        if (x, y) == (round(px), round(py)):
            box(frame, px, py, pz, .49, .65, ("#ff7762","#962f51","#dc4450"))
            box(frame, px, py, pz+.65, .57, .66, ("#fff5cf","#a895b9","#edd8cb"))
            u, v = project(px, py, pz+.9)
            frame.fill("#29253e", (u-8,v,16,5))
            for dx in (-5, 3):
                frame.fill("#6affef", (u+dx,v+1,2,3))
    title = f"{GAME_TITLE.upper()}    {len(EMBERS)-len(remaining)}/{len(EMBERS)}"
    if not remaining:
        title = "ALL EMBERS FOUND!    R TO REPLAY"
    for label, y in [(title, 9), ("WASD  MOVE      R  RESET      ESC  EXIT", 220)]:
        text = font.render(label, False, "#fff2d6", "#302442")
        frame.blit(text, text.get_rect(midtop=(200, y)))


def main():
    pg.display.init()
    pg.font.init()
    screen = pg.display.set_mode((1200, 720), pg.RESIZABLE)
    pg.display.set_caption(GAME_TITLE)
    frame = pg.Surface((400, 240))
    sky = background()
    font = pg.font.Font(None, 16)
    clock = pg.time.Clock()
    pos = target = (4, 4)
    remaining = EMBERS.copy()
    progress = 0
    while True:
        dt = clock.tick(60) / 1000
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                pg.quit()
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_r:
                pos = target = (4, 4)
                remaining = EMBERS.copy()
                progress = 0
        keys = pg.key.get_pressed()
        if pos == target and remaining:
            for key, arrow, (dx, dy) in MOVES:
                if keys[key] or keys[arrow]:
                    dest = pos[0]+dx, pos[1]+dy
                    if dest in WORLD and WORLD[dest] <= WORLD[pos]+1:
                        target = dest
                        break
        if target != pos:
            progress = min(1, progress + dt / .19)
            if progress == 1:
                pos = target
                remaining.discard(pos)
                progress = 0
        player = pg.Vector3(*pos, WORLD[pos]).lerp(pg.Vector3(*target, WORLD[target]), progress)
        player.z += .8 * sin(pi * progress)
        render(frame, sky, font, player, remaining, pg.time.get_ticks()/1000)
        pg.transform.scale(frame, screen.get_size(), screen)
        pg.display.flip()


if __name__ == "__main__":
    main()
