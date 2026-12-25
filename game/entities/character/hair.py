from .style import Appearance


def draw_hair(box, style: Appearance):
    hair = style.hair_color
    red = "da223c"
    if style.hairstyle == "ribbon":
        ribbon(box, hair, red)
        return
    box(0, 1.62, 0, 0.67, 0.18, 0.62, hair)
    box(0, 1.45, -0.246, 0.65, 0.31, 0.13, hair)
    length = {"fringe": 0.20, "knot": 0.24, "swept": 0.28}[style.hairstyle]
    for side in (-1, 1):
        box(side * 0.294, 1.48, 0, 0.068, length, 0.53, hair)
    if style.hairstyle == "fringe":
        box(-0.146, 1.53, 0.287, 0.25, 0.116, 0.05, hair)
        box(-0.093, 1.739, 0, 0.44, 0.075, 0.49, hair)
    elif style.hairstyle == "knot":
        box(0.18, 1.505, 0.28, 0.14, 0.11, 0.057, hair)
        box(0, 1.79, -0.14, 0.25, 0.18, 0.26, hair)
        box(0, 1.717, -0.14, 0.27, 0.045, 0.28, red)
    else:
        box(0.078, 1.742, 0.026, 0.46, 0.09, 0.48, hair)
        box(0.192, 1.803, 0.018, 0.21, 0.055, 0.37, hair)


def ribbon(box, hair, red):
    silver = hair == "ffffff"
    box(0, 1.625, 0, 0.69, 0.18, 0.64, hair)
    box(0, 1.73, 0, 0.53, 0.055, 0.52, "eef5ff" if silver else "1e1d2c")
    box(0, 1.325, -0.244, 0.68, 0.48, 0.19, hair)
    box(0, 1.48, 0.287, 0.16, 0.17, 0.055, hair)
    for side in (-1, 1):
        box(side * 0.3, 1.36, 0, 0.105, 0.46, 0.61, hair)
        box(
            side * 0.263,
            1.205,
            0.277,
            0.07,
            0.32,
            0.08,
            "dce5f3" if silver else "191825",
        )
        box(
            side * 0.205,
            1.39,
            -0.34,
            0.085,
            0.32,
            0.018,
            "cad5eb" if silver else "242334",
        )
        box(side * 0.112, 1.24, -0.37, 0.14, 0.115, 0.065, red)
        box(side * 0.068, 1.02, -0.315, 0.125, 0.34, 0.16, hair)
        box(
            side * 0.056,
            0.81,
            -0.288,
            0.1,
            0.14,
            0.13,
            "dce5f3" if silver else "1c1c29",
        )
    box(0, 1.245, -0.395, 0.085, 0.08, 0.06, "ffb856")
    box(0, 0.786, -0.29, 0.22, 0.036, 0.14, red)
