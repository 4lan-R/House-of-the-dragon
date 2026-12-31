# Winged dragon with swept horns and a curling tail.
DRAGON = (
    "......r...r......",
    "....r..rrr..r....",
    "..rr..rrrrr..rr..",
    ".rr...r.r.r...rr.",
    "rrr....rrr....rrr",
    "rrrrr...r...rrrrr",
    "rr.rrrrrrrrrrr.rr",
    "r...rr.rrr.rr...r",
    "....r.rrrrr.r....",
    ".....r.rrr.r.....",
    "....rr..rr.rr....",
    ".........rr......",
    "......r..rr......",
    ".......rrr.......",
)


def dragon_dress(box):
    black, red = "191924", "da223c"
    # Fitted bodice, belt and stepped skirt.
    box(0, 0.87, 0, 0.56, 0.46, 0.38, black)
    box(0, 0.655, 0, 0.58, 0.065, 0.41, "942038")
    box(0, 0.655, 0.215, 0.09, 0.065, 0.02, "ffb856")
    for i in range(3):
        box(0, 0.56 - i * 0.115, 0, 0.6 + i * 0.07, 0.12, 0.43 + i * 0.055, black)
    box(0, 0.285, 0, 0.75, 0.035, 0.55, red)
    for row, line in enumerate(DRAGON):
        for col, pixel in enumerate(line):
            if pixel == "r":
                box(
                    (8 - col) * 0.028,
                    1.045 - row * 0.025,
                    0.195,
                    0.028,
                    0.025,
                    0.012,
                    "ff4438" if row < 7 else "e82535",
                )
    for side in (-1, 1):
        box(side * 0.26, 0.427, -0.256, 0.045, 0.27, 0.04, "393747")


def royal_gown(box):
    velvet, silk, gold = "103948", "167283", "efbf64"
    box(0, 0.86, 0, 0.55, 0.5, 0.4, velvet)
    for i in range(6):
        y = 0.6 - 0.1 * i
        depth = 0.43 + 0.046 * i
        box(0, y, 0, 0.59 + 0.072 * i, 0.105, depth, velvet)
        box(0, y, depth / 2, 0.16 + 0.048 * i, 0.102, 0.018, silk)
        for side in (-1, 1):
            box(side * (0.09 + 0.024 * i), y, depth / 2, 0.024, 0.103, 0.029, gold)
    box(0, 0.063, 0, 0.962, 0.047, 0.68, gold)
    box(0, 0.68, 0, 0.6, 0.06, 0.45, gold)
    box(0, 0.68, 0.24, 0.1, 0.085, 0.035, "b72644")
    for side in (-1, 1):
        box(side * 0.26, 1.06, 0, 0.17, 0.11, 0.45, silk)
        for i in range(4):
            box(
                side * (0.21 - 0.055 * i),
                1.065 - 0.034 * i,
                0.228,
                0.065,
                0.044,
                0.024,
                gold,
            )
    box(0, 0.922, 0.23, 0.117, 0.14, 0.034, gold)
    box(0, 0.922, 0.25, 0.074, 0.086, 0.025, "49ded3")


def army_uniform(box, red="da2134", black="16151e", trim="ffb950", cape="9e1427"):
    # Black cuirass, red surcoat and rank chevrons.
    box(0, 0.76, 0, 0.61, 0.64, 0.41, black)
    box(0, 0.75, 0.21, 0.32, 0.64, 0.035, red)
    box(0, 0.62, 0, 0.65, 0.104, 0.49, "0c0b11")
    box(0, 0.62, 0.25, 0.133, 0.095, 0.034, trim)
    box(0, 1.06, 0, 0.63, 0.105, 0.49, red)
    box(0, 0.73, -0.238, 0.63, 0.73, 0.065, cape)
    for side in (-1, 1):
        for i in range(3):
            box(
                side * (0.04 + i * 0.071),
                0.80 + i * 0.048,
                0.24,
                0.08,
                0.055,
                0.026,
                trim,
            )


def northern_guard(box):
    army_uniform(box, "315482", "293344", "d7e2eb", "243e63")
    for side in (-1, 1):
        for i in range(3):
            box(
                side * (0.09 + 0.095 * i),
                1.054 - 0.04 * i,
                0,
                0.115,
                0.135,
                0.51,
                "bfcbd5" if i % 2 else "e7eef4",
            )


CLOTH = {"linen": "c6ac84", "ochre": "a35f3d", "sage": "72816a"}


def tunic(box, tint):
    box(0, 0.76, 0, 0.59, 0.75, 0.42, tint)
    box(0, 0.64, 0, 0.63, 0.08, 0.46, "594037")
    box(0.18, 0.49, 0.22, 0.14, 0.12, 0.03, "856543")
    box(0, 1.06, 0.01, 0.36, 0.12, 0.44, "e1c39b")


HOUSE_COLORS = {
    "tyrell": ("186638", "c59838", "ffdc69", "12472f"),
    "hightower": ("185e49", "abbaca", "dae6ef", "575d68"),
    "martell": ("d66420", "ca8933", "ffd366", "ad441d"),
    "greyjoy": ("242328", "171619", "e6b243", "0d0d10"),
}
GUARD_TRIM = {
    **{name: colors[2] for name, colors in HOUSE_COLORS.items()},
    "tully": "d8e4ef",
    "strong": "777982",
    "wall_watch": "22232a",
    "army_uniform": "da2134",
    "northern_guard": "869db4",
    "storm_guard": "177654",
    "tide_guard": "15958e",
}
OUTFITS = {
    "tully": lambda box: army_uniform(box, "23569d", "acbdcf", "ebf5ff", "ae2237"),
    "strong": lambda box: army_uniform(box, "34303b", "595964", "90929a", "292832"),
    "wall_watch": lambda box: army_uniform(box, "16171b", "0f1014", "2b2c33", "08090b"),
    "storm_guard": lambda box: army_uniform(
        box, "177654", "252f35", "e8ae35", "0e463c"
    ),
    "tide_guard": lambda box: army_uniform(box, "15958e", "173746", "f5c55e", "115763"),
    "royal_gown": royal_gown,
    "dragon_dress": dragon_dress,
    "army_uniform": army_uniform,
    "northern_guard": northern_guard,
}
for name, colors in HOUSE_COLORS.items():
    OUTFITS[name] = lambda box, colors=colors: army_uniform(box, *colors)
for name, tint in CLOTH.items():
    OUTFITS[name] = lambda box, tint=tint: tunic(box, tint)


def sleeve(box, outfit, skin):
    if outfit == "royal_gown":
        box(0, -0.16, 0, 0.18, 0.4, 0.34, "103948")
        box(0, 0, 0, 0.22, 0.17, 0.4, "167283")
        for y in (-0.07, -0.325):
            box(0, y, 0, 0.225, 0.042, 0.405, "efbf64")
    elif outfit in CLOTH:
        box(0, -0.16, 0, 0.17, 0.42, 0.33, CLOTH[outfit])
    elif outfit in GUARD_TRIM:
        accent = GUARD_TRIM[outfit]
        box(0, -0.21, 0, 0.16, 0.46, 0.33, "16151e")
        box(0, -0.01, 0, 0.21, 0.164, 0.44, accent)
        box(
            0,
            -0.085,
            0,
            0.215,
            0.036,
            0.449,
            HOUSE_COLORS[outfit][0]
            if outfit in HOUSE_COLORS
            else "42414b"
            if outfit == "strong"
            else "111115"
            if outfit == "wall_watch"
            else "8f1625"
            if outfit == "army_uniform"
            else "315482",
        )
        box(0, -0.32, 0, 0.17, 0.08, 0.35, accent)
    else:
        box(0, -0.14, 0, 0.16, 0.39, 0.32, "242432")
        box(0, -0.32, 0, 0.17, 0.05, 0.33, "da223c")
    box(0, -0.4, 0.025, 0.135, 0.12, 0.18, "111115" if outfit == "wall_watch" else skin)


def boots(box, outfit):
    if outfit in CLOTH:
        box(0, 0.29, 0, 0.23, 0.47, 0.3, "534441")
        box(0, 0.09, 0.04, 0.25, 0.18, 0.39, "392c2a")
    elif outfit in GUARD_TRIM:
        accent = GUARD_TRIM[outfit]
        box(0, 0.29, 0, 0.24, 0.48, 0.31, "272532")
        box(0, 0.13, 0.03, 0.26, 0.26, 0.395, "16151e")
        box(0, 0.26, 0, 0.27, 0.05, 0.34, accent)
    else:
        box(0, 0.16, 0, 0.21, 0.32, 0.32, "211e2a")
