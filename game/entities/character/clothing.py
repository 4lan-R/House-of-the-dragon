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


def army_uniform(box):
    red, black, trim = "da2134", "16151e", "ffb950"
    # Black cuirass, red surcoat and rank chevrons.
    box(0, 0.76, 0, 0.61, 0.64, 0.41, black)
    box(0, 0.75, 0.21, 0.32, 0.64, 0.035, red)
    box(0, 0.62, 0, 0.65, 0.104, 0.49, "0c0b11")
    box(0, 0.62, 0.25, 0.133, 0.095, 0.034, trim)
    box(0, 1.06, 0, 0.63, 0.105, 0.49, red)
    box(0, 0.73, -0.238, 0.63, 0.73, 0.065, "9e1427")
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


CLOTH = {"linen": "c6ac84", "ochre": "a35f3d", "sage": "72816a"}


def tunic(box, tint):
    box(0, 0.76, 0, 0.59, 0.75, 0.42, tint)
    box(0, 0.64, 0, 0.63, 0.08, 0.46, "594037")
    box(0.18, 0.49, 0.22, 0.14, 0.12, 0.03, "856543")
    box(0, 1.06, 0.01, 0.36, 0.12, 0.44, "e1c39b")


OUTFITS = {"dragon_dress": dragon_dress, "army_uniform": army_uniform}
for name, tint in CLOTH.items():
    OUTFITS[name] = lambda box, tint=tint: tunic(box, tint)


def sleeve(box, outfit, skin):
    if outfit in CLOTH:
        box(0, -0.16, 0, 0.17, 0.42, 0.33, CLOTH[outfit])
    elif outfit == "army_uniform":
        box(0, -0.21, 0, 0.16, 0.46, 0.33, "16151e")
        box(0, -0.01, 0, 0.21, 0.164, 0.44, "da2134")
        box(0, -0.085, 0, 0.215, 0.036, 0.449, "8f1625")
        box(0, -0.32, 0, 0.17, 0.08, 0.35, "da2134")
    else:
        box(0, -0.14, 0, 0.16, 0.39, 0.32, "242432")
        box(0, -0.32, 0, 0.17, 0.05, 0.33, "da223c")
    box(0, -0.4, 0.025, 0.135, 0.12, 0.18, skin)


def boots(box, outfit):
    if outfit in CLOTH:
        box(0, 0.29, 0, 0.23, 0.47, 0.3, "534441")
        box(0, 0.09, 0.04, 0.25, 0.18, 0.39, "392c2a")
    elif outfit == "army_uniform":
        box(0, 0.29, 0, 0.24, 0.48, 0.31, "272532")
        box(0, 0.13, 0.03, 0.26, 0.26, 0.395, "16151e")
        box(0, 0.26, 0, 0.27, 0.05, 0.34, "da2134")
    else:
        box(0, 0.16, 0, 0.21, 0.32, 0.32, "211e2a")
