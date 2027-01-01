from ursina import Mesh


def voxel_mesh(draw, *, shaded=True) -> Mesh:
    vertices, triangles, colors = [], [], []

    def box(x, y, z, w, h, d, tint):
        rgb = tuple(v / 255 for v in bytes.fromhex(tint))
        corners = [
            (x + i * w / 2, y + j * h / 2, z + k * d / 2)
            for j in (-1, 1)
            for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        faces = (
            (0, 1, 2, 3),
            (4, 7, 6, 5),
            (0, 4, 5, 1),
            (3, 2, 6, 7),
            (0, 3, 7, 4),
            (1, 5, 6, 2),
        )
        for face, light in zip(faces, (0.55, 1, 0.88, 1, 0.72, 0.82)):
            if not shaded:
                light = 1
            n = len(vertices)
            vertices.extend(corners[i] for i in face)
            colors.extend([tuple(c * light for c in rgb) + (1,)] * 4)
            triangles.extend([(n, n + 1, n + 2), (n, n + 2, n + 3)])

    draw(box)
    return Mesh(vertices=vertices, triangles=triangles, colors=colors)
