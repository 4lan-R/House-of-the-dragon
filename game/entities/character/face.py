from .style import Appearance


def draw_face(box, style: Appearance):
    box(0, 1.36, 0, 0.59, 0.54, 0.54, style.skin)
    for side in (-1, 1):
        x = side * 0.141
        if style.eye_highlight:
            box(x, 1.34, 0.276, 0.116, 0.105, 0.018, "fff1df")
        box(x, 1.34, 0.29, 0.078, 0.112, 0.016, style.eye_color)
        box(x, 1.41, 0.298, 0.125, 0.03, 0.02, "181215")
        if style.eye_highlight:
            box(x, 1.31, 0.302, 0.078, 0.046, 0.014, style.eye_highlight)
            box(x - 0.017, 1.367, 0.304, 0.029, 0.029, 0.015, "ffffff")
    box(0, 1.19, 0.275, 0.082, 0.021, 0.016, "ad544e")
