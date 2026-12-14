"""Una estrella en la mano · 30 s. Ejecutar desde la raíz."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, random, sys, subprocess, wave
from math import sin, cos, pi, exp
from pathlib import Path
from functools import lru_cache

out = Path("salida/luz")
R = random.Random(321)
W, H = 720, 1280
ink = "#231e38"
gold = "#ffda76"


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def ramp(t, a, b):
    return smooth((t - a) / (b - a))


def mix(a, b, q):
    return a + (b - a) * q


@lru_cache(None)
def font(n):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)


def label(d, x, y, txt, n, c, stroke=0):
    d.text(
        (x, y),
        txt,
        font=font(n),
        anchor="mm",
        fill=c,
        stroke_width=stroke,
        stroke_fill="#100f22",
    )


def gradient(stops, w, h):
    a = np.array(
        [
            np.interp(np.arange(h), [v[0] for v in stops], [v[1][j] for v in stops])
            for j in range(3)
        ]
    )
    return Image.fromarray(a.T.astype("uint8")[:, None, :]).resize((w, h))


sky = gradient(
    [
        (0, (7, 10, 41)),
        (530, (28, 37, 99)),
        (960, (108, 86, 165)),
        (1260, (255, 141, 134)),
    ],
    1400,
    1600,
)
d = ImageDraw.Draw(sky)
for i in range(1500):
    x, y = R.randrange(1400), R.randrange(1050)
    r = R.choice([1, 1, 1, 2])
    d.ellipse((x - r, y - r, x + r, y + r), R.choice(["#acccff", "#7278bc", "#ffffff"]))
for i in range(19):
    x = R.randrange(1350)
    y = R.randrange(450, 1000)
    d.rounded_rectangle(
        (x, y, x + R.randrange(60, 310), y + R.randrange(3, 16)), 6, "#8176b6"
    )
sky = sky.filter(ImageFilter.GaussianBlur(0.75))
layers = []
for k in range(3):
    a = Image.new("RGBA", (1800, 1400))
    d = ImageDraw.Draw(a)
    x = 0
    while x < 1800:
        w = R.randint(42, 100) + 50 * k
        y = R.randint(440, 790) + 100 * k
        color = R.choice(
            [["#565399", "#60599b"], ["#333975", "#403875"], ["#1c204d", "#232854"]][k]
        )
        d.rectangle((x, y, x + w, 1400), color)
        d.rectangle((x + 10, y - 23, x + 34, y), color)
        if R.random() < 0.55:
            d.line((x + 22, y, x + 22, y - 78), color, 4)
            d.ellipse((x + 19, y - 81, x + 25, y - 75), "#ff8295")
        for yy in range(y + 15, 1250, 25 + 6 * k):
            for xx in range(x + 7, x + w - 12, 16 + k * 5):
                d.rectangle(
                    (xx, yy, xx + 8 + k * 4, yy + 11),
                    (
                        R.choice(["#ffcf8b", "#96ceff", "#fff1c3", "#ff99a6"])
                        if R.random() < 0.31
                        else "#373b72"
                    ),
                )
        d.rectangle((x, y, x + w, y + 4), "#9792cc")
        if k == 2:
            d.rectangle((x + w - 27, y + 5, x + w, 1400), "#171b40")
            if R.random() < 0.65:
                d.rectangle(
                    (x - 4, y + 45, x + 40, y + 194),
                    "#e34b87",
                    outline="#ffa6cf",
                    width=3,
                )
                for j, c in enumerate(R.choice(["LUNA", "CAFÉ", "CINE"])):
                    label(d, x + 18, y + 68 + j * 33, c, 24, "white")
        x += w + R.randint(0, 9)
    layers.append(a.filter(ImageFilter.GaussianBlur([2.8, 1.6, 0.8][k])))
parts = {}
for i in range(1, 11):
    a = Image.open(out / f"{i}.png").convert("RGBA")
    a = a.crop(a.getbbox())
    parts[i] = ImageChops.multiply(a, Image.new("RGBA", a.size, (241, 239, 255, 255)))


@lru_cache(160)
def sprite(i, w):
    a = parts[i]
    return a.resize((w, round(w * a.height / a.width)), Image.Resampling.LANCZOS)


@lru_cache(150)
def halo(r):
    y, x = np.ogrid[-r:r, -r:r]
    v = np.sqrt(x * x + y * y) / r
    return Image.fromarray((np.maximum(0, 1 - v) ** 3 * 255).astype("uint8"))


def glow(im, x, y, r, col):
    r = max(2, int(r))
    im.paste(col, (int(x) - r, int(y) - r, int(x) + r, int(y) + r), halo(r))


def light(im, x, y, r):
    glow(im, x, y, 6 * r, "#ffa333")
    glow(im, x, y, 3 * r, "#ffdb46")
    ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), "#fffbd2")


lines = [
    (0, "La estrella fugaz"),
    (1.55, "frenó en seco."),
    (3.4, "Esa noche,"),
    (4.85, "salí tarde otra vez."),
    (7.1, "Vi una luz"),
    (8.4, "y pedí un deseo."),
    (10.6, "«Por una vez…"),
    (12.25, "que alguien"),
    (13.45, "me acompañe». "),
    (15.45, "La luz dio la vuelta."),
    (17.6, "Y aterrizó…"),
    (19, "en mi mano."),
    (20.65, "Era una luciérnaga."),
    (22.9, "Se fue."),
    (24.35, "Bueno…"),
    (25.65, "Eso creí."),
    (27.25, "Volvió con TODAS."),
    (29.8, ""),
]
swarm = [(R.random(), R.random(), R.random() * 6, R.uniform(2, 8)) for i in range(115)]


def frame(t):
    im = sky.crop(
        (
            int(315 + 65 * sin(t * 0.29)),
            int(126 + 85 * cos(t * 0.43)),
            int(315 + 65 * sin(t * 0.29)) + W,
            int(126 + 85 * cos(t * 0.43)) + H,
        )
    )
    d = ImageDraw.Draw(im)
    for i in range(16):
        x = (i * 179 + 41 + 10 * sin(0.4 * t)) % W
        y = (i * 131 + 70) % 710
        r = 3 + 3 * sin(i + 3 * t)
        d.line((x - r, y, x + r, y), "#fff9ee", 1)
        d.line((x, y - r, x, y + r), "#fff9ee", 1)
    # Cámara multiplano, escala y centro de mirada en coordenadas de azotea.
    if t < 3.4:
        z = 1 + 0.13 * t
        cx = 180
        cy = 70
        pan = -100 + 50 * t
    elif t < 7.1:
        u = (t - 3.4) / 3.7
        z = 0.79 + 0.28 * u
        cx = 112 + 58 * u
        cy = 335 - 45 * u
        pan = -165 + 160 * u
    elif t < 10.6:
        u = (t - 7.1) / 3.5
        z = 1.14 + 0.36 * u
        cx = 162 - 8 * u
        cy = 202 - 32 * u
        pan = 80 - 115 * u
    elif t < 15.45:
        u = (t - 10.6) / 4.85
        z = 1.9 + 0.38 * u
        cx = 142 + 6 * u
        cy = 290 - 15 * u
        pan = 35 + 65 * u
    elif t < 19:
        u = (t - 15.45) / 3.55
        z = 1.05 + 0.32 * u
        cx = 204 - 14 * u
        cy = 134 + 110 * smooth(u)
        pan = 60 - 108 * u
    elif t < 22.9:
        u = (t - 19) / 3.9
        z = 3.15 + 0.75 * sin(pi * u)
        cx = 242 + 14 * u
        cy = 292 - 8 * u
        pan = -60 + 80 * u
    elif t < 25.65:
        u = (t - 22.9) / 2.75
        z = 1.75 + 0.32 * u
        cx = 190 - 38 * smooth(u)
        cy = 256 + 21 * u
        pan = 35 - 80 * u
    else:
        u = (t - 25.65) / 4.35
        z = 1.69 - 0.83 * smooth(u)
        cx = 145 + 23 * u
        cy = 254 + 43 * u
        pan = -48 + 120 * u

    def P(x, y):
        return (round(360 + 2 * z * (x - cx)), round(640 + 2 * z * (y - cy)))

    for k, a in enumerate(layers):
        x = int(-540 + pan * (k + 1) * 0.78)
        y = int(95 + (320 - cy) * z * 1.05 + k * 30)
        im.paste(a, (x, y), a)

    def stroke(pts, c, w):
        d.line([P(*p) for p in pts], c, max(1, round(w * 2 * z)), joint="curve")

    def box(x, y, w, h, c):
        d.rectangle((*P(x, y), *P(x + w, y + h)), c)

    def oval(x, y, w, h, c):
        d.ellipse((*P(x - w, y - h), *P(x + w, y + h)), c)

    if t >= 3.4:
        box(-500, 468, 1500, 670, "#393c70")
        for j in range(-9, 10):
            stroke([(180 + j * 53, 468), (180 + j * 230, 980)], "#242950", 1.5)
        for j in [492, 532, 590, 681, 830]:
            box(-500, j, 1500, 2, "#242950")
        for x in range(-360, 800, 46):
            box(x, 356, 4, 125, "#1e2144")
            box(x, 356, 1, 125, "#8d95cd")
        for y in [352, 409, 467]:
            box(-600, y, 1600, 7, "#191b3d")
            box(-600, y, 1600, 2, "#9ba4e4")
        for x in [-109, 353]:
            box(x, 255, 107, 240, "#171b44")
            box(x + 5, 261, 97, 229, "#495480")
            box(x + 9, 265, 89, 225, "#253258")
            box(x + 20, 288, 68, 44, "#ffcf88")
            for j in range(5):
                box(x + 20, 408 + j * 9, 68, 4, "#11162f")
            label(d, *P(x + 54, 310), "PISO 12", int(26 * z), ink)
            box(x + 90, 362, 6, 24, "#a7b3e2")
        for x in [-15, 327]:
            box(x - 24, 455, 48, 48, "#ac5257")
            box(x - 28, 450, 56, 10, "#f59973")
            for j in range(11):
                dx = sin(j * 17) * 32
                dy = 30 + 25 * cos(j * 12)
                stroke(
                    [(x, 450), (x + 0.5 * dx, 410), (x + dx, 405 - dy)],
                    ["#204f62", "#397d83", "#55ad94"][j % 3],
                    7,
                )
        walk = ramp(t, 3.35, 6.78)
        x = -48 + 191 * walk if t < 7.1 else 143
        phase = walk * 5 * pi
        step = sin(phase) * 23
        bob = 4 * abs(sin(phase)) + 2 * sin(3 * t)
        oval(x, 539, 68, 7, "#232749")
        for sign in [-1, 1]:
            px = x + sign * (17 + step)
            py = 537 - 13 * max(0, sign * cos(phase)) * sin(walk * pi)
            stroke(
                [
                    (x + sign * 12, 396 - bob),
                    (px + step * 0.33, 468),
                    (px, py),
                    (px + sign * 13, py - 1),
                ],
                ink,
                7,
            )

        def part(i, x, y, w, angle):
            a = sprite(i, int(w * z * 2)).rotate(
                angle, Image.Resampling.BICUBIC, expand=True
            )
            X, Y = P(x, y)
            im.paste(a, (X - a.width // 2, Y - a.height // 2), a)

        part(10, x, 339 - bob, 83, 1.8 * sin(t * 2))
        mood = (
            9
            if t < 6.35
            else (
                3
                if t < 7.8
                else (
                    4
                    if t < 10.6
                    else (
                        9
                        if t < 15.45
                        else (
                            4
                            if t < 21
                            else (
                                7
                                if t < 23
                                else (
                                    3
                                    if t < 24.25
                                    else 9 if t < 26.6 else 4 if t < 27.55 else 8
                                )
                            )
                        )
                    )
                )
            )
        )
        pray = ramp(t, 10.6, 11.45) - ramp(t, 15.45, 16.23)
        hand = ramp(t, 15.85, 18.63) - ramp(t, 23.18, 24.55)
        joy = ramp(t, 26.6, 27.85)
        part(mood, x - 3, 229 - bob, 137, 6 * sin(t * 1.7) - 10 * hand + 9 * pray)
        for sign in [-1, 1]:
            reach = hand if sign == 1 else 0
            hx = x + sign * (38 + step * 0.63 + 69 * reach + 70 * joy - 32 * pray)
            hy = 404 - bob - 95 * reach - 95 * pray - 193 * joy + 7 * joy * sin(11 * t)
            a = (x + sign * 33, 300 - bob)
            b = (
                x + sign * (51 + 13 * reach + 29 * joy),
                365 - bob - 14 * reach - 84 * joy,
            )
            c = (hx, hy)
            stroke(
                [
                    tuple(
                        (1 - q) ** 2 * A + 2 * q * (1 - q) * B + q * q * C
                        for A, B, C in zip(a, b, c)
                    )
                    for q in np.linspace(0, 1, 18)
                ],
                ink,
                7,
            )
            oval(hx, hy, 7 + reach * 6, 7, ink)
            if sign == 1:
                tip = (hx, hy - 10)
    if t < 3.4 or 7.1 <= t < 10.6:
        u = t if t < 3.4 else t - 7.1
        q = 1 - (1 - min(u / 1.62, 1)) ** 2
        X = 32 + 474 * q + 8 * sin(5 * u)
        Y = 128 + 269 * q + 9 * cos(5 * u)
        for k in reversed(range(18)):
            m = k * (1 - q) * 14
            light(im, X - m, Y - m * 0.56, 1 + 8 * (1 - k / 18) ** 2)
        light(im, X, Y, 14 + 2 * sin(t * 6))
    elif 15.45 <= t < 25.65:
        q = ramp(t, 15.45, 18.91)
        leave = ramp(t, 22.73, 23.58)
        X, Y = P(
            mix(248, tip[0], q) + sin(q * 2 * pi) * 80 + leave * 180,
            mix(65, tip[1], q) - sin(pi * q * 2) * 40 - leave * 250,
        )
        r = z * (2 + 6 * q)
        light(im, X, Y, r * (1.1 + 0.2 * sin(9 * t)))
        if q > 0.63:
            for j in [-1, 1]:
                a = X + j * r * (0.75 + 0.35 * cos(44 * t))
                b = Y - r * 1.42
                d.ellipse(
                    (a - r * 0.62, b - r * 0.87, a + r * 0.62, b + r * 0.87),
                    "#bcefff",
                    ink,
                    2,
                )
            d.ellipse((X - r * 0.86, Y - r * 1.69, X + r * 0.86, Y - r * 0.19), ink)
            for j in [-1, 1]:
                d.ellipse(
                    (
                        X + j * 0.38 * r - 2,
                        Y - r * 1.22,
                        X + j * 0.38 * r + 2,
                        Y - r * 1.22,
                    ),
                    "white",
                )
    if t >= 25.65:
        for j, (a, b, k, r) in enumerate(swarm):
            q = ramp(t, 25.65 + k * 0.32, 27.8 + k * 0.29)
            X = mix(820, 720 * a, q) + 35 * sin(t * 2 + k)
            Y = mix(110, 1170 * b, q) + 55 * cos(t + k * 3)
            if (X - P(140, 225)[0]) ** 2 + (Y - P(140, 225)[1]) ** 2 < (155 * z) ** 2:
                continue
            light(im, X, Y, r * (1 + 0.34 * sin(6 * t + k)))
    txt = next(v for start, v in reversed(lines) if start <= t).strip()
    if txt:
        start = max(a for a, v in lines if a <= t)
        n = int(57 + 5 * sin(pi * min(1, (t - start) * 5)))
        while font(n).getlength(txt) > 655:
            n -= 1
        label(
            d, 360, 953, txt, n, gold if t >= 27.25 or 10.6 <= t < 15.45 else "white", 6
        )
    return im


if "test" in sys.argv:
    a = Image.new("RGB", (900, 960))
    for j, t in enumerate([1, 4.8, 6, 8, 11, 14, 16, 18, 20, 22, 24, 26, 27, 28, 29.5]):
        a.paste(frame(t).resize((180, 320)), (j % 5 * 180, j // 5 * 320))
    a.save(out / "planos.jpg", quality=94)
    quit()
# Caja de música, colchón de acordes y aleteos sintetizados.
sr = 44100
audio = np.zeros(sr * 30)


def note(at, hz, length, amp, bend=0, flutter=0):
    i = int(at * sr)
    a = audio[i : i + int(length * sr)]
    t = np.arange(len(a)) / sr
    env = (
        (1 - np.exp(-t * 160))
        * np.exp(-4 * t / length)
        * np.minimum(1, (length - t) * 24)
    )
    phase = 2 * pi * (hz * t + bend * t * t / 2)
    a += (
        amp
        * env
        * (np.sin(phase) + 0.26 * np.sin(phase * 2.006) + 0.1 * np.sin(phase * 3.02))
        * (1 + 0.5 * np.sin(2 * pi * flutter * t))
    )


for j, base in enumerate(
    [146.83, 110, 123.47, 98, 146.83, 110, 98, 123.47, 110, 146.83]
):
    for k, ratio in enumerate([1, 1.5, 2, 3, 4, 3, 2, 1.5]):
        at = j * 3 + k * 0.375
        if 23 < at < 25.6:
            continue
        note(at, base * ratio, 2.3, 0.105 if k == 0 else 0.052)
        if j >= 9 or j in (0, 2, 5):
            note(at + 0.035, base * ratio * 2, 1.5, 0.032)
for i in range(5):
    note(3.82 + i * 0.49, 122, 0.14, 0.11, -380)
for at in [1.56, 9.1, 18.83, 25.72, 27.28]:
    for j, hz in enumerate([880, 1318.5, 1760]):
        note(at + j * 0.095, hz, 1.65, 0.072)
for at in [0, 7.15, 15.5, 22.8]:
    note(at, 450, 1.5, 0.047, 620, 16)
for j in range(22):
    note(26 + j * 0.135, R.choice([587, 740, 880, 1175, 1480, 1760]), 1, 0.038)
audio[-sr:] *= np.linspace(1, 0, sr)
with wave.open(str(out / "luz.wav"), "wb") as f:
    f.setparams((1, 2, sr, 0, "NONE", ""))
    f.writeframes((audio * 28000 / np.max(abs(audio))).astype("<i2").tobytes())
cmd = [
    "ffmpeg",
    "-y",
    "-v",
    "error",
    "-f",
    "rawvideo",
    "-pix_fmt",
    "rgb24",
    "-s",
    "720x1280",
    "-r",
    "30",
    "-i",
    "-",
    "-i",
    str(out / "luz.wav"),
    "-c:v",
    "libx264",
    "-threads",
    "2",
    "-crf",
    "16",
    "-preset",
    "veryfast",
    "-pix_fmt",
    "yuv420p",
    "-c:a",
    "aac",
    "-b:a",
    "160k",
    "-movflags",
    "+faststart",
    str(out / "Una-estrella-en-la-mano.mp4"),
]
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
    for i in range(900):
        im = frame(i / 30)
        if i in [102, 213, 318, 464, 570, 687, 770]:
            prev = last
            cut = i
        if i >= 102 and i - cut < 5:
            im = Image.blend(prev, im, (i - cut + 1) / 6)
        p.stdin.write(im.tobytes())
        last = im
        if i % 90 == 0:
            print(i, flush=True)
    p.stdin.close()
    if p.wait():
        raise RuntimeError("FFmpeg")
