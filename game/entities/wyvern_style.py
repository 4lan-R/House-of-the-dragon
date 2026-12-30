"""Individual scales, horn silhouettes and wing proportions for each roost."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Handling:
    speed: float
    turn: float
    lift: float

    @classmethod
    def for_size(cls, size, baseline):
        # Sublinear scaling keeps the largest dragons useful for long flights.
        ratio = baseline / round(size, 5)
        return cls(ratio**0.30, ratio**0.42, ratio**0.38)


@dataclass(frozen=True)
class WyvernStyle:
    label: str
    hide: str
    scales: str
    ridge: str
    belly: str
    bone: str
    iris: str
    pupil_light: str
    side_eye: str
    membrane: tuple[str, str, str, str]
    horns: str
    wingspan: float = 1.0


BLACK = WyvernStyle(
    "Valerion",
    "171621",
    "292838",
    "424054",
    "302938",
    "cab397",
    "ff8d16",
    "ffe678",
    "ffaf26",
    ("300a12", "781f29", "541421", "470f17"),
    "swept",
)
GOLD = WyvernStyle(
    "Solflare",
    "c77a19",
    "f2b62f",
    "ffdc69",
    "ffe597",
    "fff1bb",
    "116875",
    "79fff1",
    "22ccbd",
    ("8e360d", "ffcc48", "f58b19", "bf550f"),
    "crown",
    1.32,
)
AMBER = WyvernStyle(
    "Zyrax",
    "ad5018",
    "e38325",
    "f4ae49",
    "ebad69",
    "eac493",
    "673624",
    "eff48c",
    "a6d765",
    ("733115", "e39744", "c45720", "923718"),
    "stub",
)
GARNET = WyvernStyle(
    "Karaxes",
    "730d20",
    "aa1025",
    "da2833",
    "ffe2ae",
    "eed598",
    "097a76",
    "abffdf",
    "41cdba",
    ("420d27", "c43151", "861529", "521126"),
    "streamer",
)
SCARLET = WyvernStyle(
    "Melys",
    "a11924",
    "e03728",
    "ff682f",
    "512331",
    "fff1b2",
    "4463ce",
    "deffff",
    "7dc9ff",
    ("401629", "f76c3c", "af2632", "6e1424"),
    "blade",
)
SHEEPSTEELER = WyvernStyle(
    "Sheepsteeler",
    "505055",
    "858584",
    "805c44",
    "987458",
    "e6cd9c",
    "ffa92d",
    "ffda69",
    "d59d36",
    ("3d3938", "967054", "724932", "514e50"),
    "none",
)
VEGAAR_SCALE = 2
VEGAAR = WyvernStyle(
    "Vegaar",
    "505535",
    "71764a",
    "89875b",
    "a69a69",
    "c5b98c",
    "ce8b29",
    "f1ce7d",
    "9a712e",
    ("393923", "8c804f", "645e39", "53492f"),
    "none",
)
STYLES = ((BLACK, GOLD), (AMBER, GARNET), (SCARLET,))


def horns(b, style):
    def spike(start, step, count, width):
        for j in range(count):
            x, y, z = (v + j * d for v, d in zip(start, step))
            w = width * (1 - 0.75 * j / count)
            b(
                x,
                y,
                z,
                w,
                max(w, abs(step[1]) + 0.08),
                max(w, abs(step[2]) + 0.09),
                style.ridge if j < count * 0.55 else style.bone,
            )

    if style.horns == "crown":
        spike((0, 0.85, 0.41), (0, 0.32, -0.10), 9, 0.56)
    for s in (-1, 1):
        if style.horns == "swept":
            for j in range(5):
                w = 0.53 - j * 0.084
                b(
                    s * (0.76 + j * 0.15),
                    0.76 + j * 0.26,
                    -0.49 - j * 0.33,
                    w,
                    0.47,
                    0.55,
                    style.ridge if j < 3 else style.bone,
                )
        elif style.horns == "crown":
            spike((s * 0.5, 0.8, 0.1), (s * 0.105, 0.32, -0.15), 7, 0.52)
            spike((s * 0.88, 0.66, -0.29), (s * 0.21, 0.29, -0.23), 6, 0.56)
        elif style.horns == "stub":
            spike((s * 0.74, 0.73, -0.42), (s * 0.1, 0.22, -0.22), 4, 0.48)
        elif style.horns == "streamer":
            # Pale, low cheek fins.
            spike((s * 0.94, 0.15, -0.16), (s * 0.08, 0.04, -0.32), 7, 0.42)
        elif style.horns == "blade":
            for j in range(3):
                spike(
                    (s * 0.84, 0.73 - 0.36 * j, -0.36),
                    (s * 0.22, 0.15 - 0.055 * j, -0.33),
                    7 - j,
                    0.47,
                )
