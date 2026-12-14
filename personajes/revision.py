"""Puesta en escena de Una pulgada, capas de Empleado y cámara de casa."""

import sys, subprocess
from pathlib import Path

out = Path("salida/revision")
sys.path.insert(0, str(out / "lib"))
import casa as g
from casa import box, shadow, camera, font, smooth, gl
import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageFilter, ImageOps
from math import sin, cos, pi, atan2, degrees, hypot
from functools import lru_cache

ink = "#20182e"


def part(i):
    a = Image.open(out / f"{i}.png").convert("RGBA")
    return a.crop(a.getbbox())


pieces = {i: part(i) for i in range(1, 14)}


@lru_cache(None)
def suit(role):
    a = pieces[10].resize((244, 368))
    col = {"dad": "#037f89", "mom": "#df6396", "cop": "#143c89", "man": "#24233b"}[role]
    img = Image.new("RGBA", a.size, col)
    d = ImageDraw.Draw(img)
    if role == "man":
        for x in range(9, 244, 19):
            d.line((x, 0, x, 368), "#353250", 5)
        d.rectangle((4, 291, 242, 324), ink)
        d.rectangle((51, 293, 93, 320), "#daad4d", ink, 4)
    if role == "cop":
        d.rectangle((0, 290, 243, 327), ink)
        d.rectangle((96, 290, 146, 326), "#ffcb52", ink, 4)
        for x in (26, 150):
            d.rectangle((x, 132, x + 65, 181), "#13336b", ink, 4)
            d.line((x, 150, x + 65, 150), ink, 4)
        d.regular_polygon((183, 105, 24), 5, fill="#ffcc54")
    if role == "dad":
        d.rectangle((127, 142, 195, 202), "#076b74", ink, 5)
        for j in range(3):
            d.rectangle(
                (135 + j * 16, 119, 145 + j * 16, 151),
                ["#ff7443", "#68caff", "#fffde2"][j],
                ink,
                2,
            )
        d.line((127, 152, 194, 152), ink, 5)
    img.putalpha(a.getchannel("A"))
    ar = np.array(img)
    ar[:, :, :3] = (
        ar[:, :, :3] * (1.11 - 0.37 * (np.arange(244) / 244) ** 2)[None, :, None]
    ).astype("uint8")
    img = Image.fromarray(ar)
    outline = Image.new("RGBA", img.size, ink)
    outline.putalpha(a.getchannel("A"))
    outline.alpha_composite(img.resize((222, 347)), (11, 9))
    return outline


@lru_cache(None)
def face(role, i):
    a = pieces[i].resize((360, 350))
    if role == "man":
        hood = Image.new("RGBA", a.size, "#202039")
        hood.putalpha(a.getchannel("A"))
        d = ImageDraw.Draw(hood)
        for x in range(10, 360, 19):
            d.line((x, 0, x, 350), "#302c48", 5)
        hood.putalpha(a.getchannel("A"))
        if i != 13:
            X = {11: 103, 12: 56}.get(i, 168)
            mask = Image.new("L", a.size)
            m = ImageDraw.Draw(mask)
            m.rounded_rectangle((X - 101, 111, X + 92, 208), 34, 255)
            m.ellipse((X - 44, 219, X + 36, 267), 255)
            hood.paste(a, (0, 0), mask)
            hood.putalpha(a.getchannel("A"))
        return hood
    if i == 13:
        b = Image.new("RGBA", a.size, "#573342")
        b.putalpha(a.getchannel("A"))
        return b
    d = ImageDraw.Draw(a)
    if role == "dad":
        for x in (120, 223):
            d.ellipse((x - 45, 128, x + 44, 214), outline=ink, width=6)
        d.line((164, 159, 178, 159), ink, 6)
    if role == "cop":
        d.polygon(
            [(16, 103), (4, 45), (175, 4), (353, 38), (340, 102)], "#173775", ink, 9
        )
        d.rounded_rectangle((12, 86, 347, 121), 13, ink)
        d.line((30, 91, 330, 91), "#ffb82c", 6)
        d.regular_polygon((176, 52, 28), 5, fill="#ffcf43")
    return a


def Q(x, y, z):
    v = g.vp @ np.array((x, y, z, 1))
    return np.array((360 + 360 * v[0] / v[3], 640 - 640 * v[1] / v[3]))


def E(a, b):
    return smooth((t - a) / (b - a))


def put(sprite, p, w, angle=0, h=None):
    w = max(2, int(w))
    h = int(h or w * sprite.height / sprite.width)
    a = sprite.resize((w, h), Image.Resampling.BILINEAR)
    if night:
        a = ImageChops.multiply(
            a,
            Image.new(
                "RGBA", a.size, (int(255 - 64 * night), int(255 - 57 * night), 255, 255)
            ),
        )
    if angle:
        a = a.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    im.paste(a, (round(p[0] - a.width / 2), round(p[1] - a.height / 2)), a)


def dot(p, r, col=ink):
    x, y = p
    d.ellipse((x - r, y - r, x + r, y + r), col)


def limb(a, b, k, r, col=ink):
    points = [
        tuple((1 - u) ** 2 * a + 2 * u * (1 - u) * k + u * u * b)
        for u in np.linspace(0, 1, 21)
    ]
    d.line(points, col, max(2, round(2 * r)), joint="curve")
    dot(a, r, col)
    dot(b, r, col)


def puppet(role, hip, s, m, lean=0, nod=0, hands=None, feet=None, stride=0, bed=False):
    a = lean * pi / 180
    up = np.array([-sin(a), -cos(a)])
    side = np.array([cos(a), -sin(a)])
    neck = hip + up * 0.59 * s
    head = hip + up * 0.86 * s
    r = 0.017 * s
    if not bed:
        for k, j in enumerate([-1, 1]):
            A = hip + side * j * 0.059 * s
            B = (
                feet[k]
                if feet
                else hip
                + s
                * np.array(
                    [j * (0.1 + 0.18 * stride), 0.775 - 0.14 * max(0, j * stride)]
                )
            )
            limb(
                A,
                B,
                (A + B) / 2
                + s * np.array([-0.21 if feet else -0.055 * abs(stride), 0]),
                r,
            )
            limb(B, B + s * np.array([j * 0.082, -0.006]), B, r * 1.14)
    put(suit(role), hip + up * 0.307 * s, 0.434 * s, lean, 0.66 * s)
    for k, j in enumerate([-1, 1]):
        A = neck + side * j * 0.165 * s
        B = (
            hands[k]
            if hands is not None
            else hip + s * np.array([j * (0.238 - 0.12 * stride), 0.02])
        )
        elbow = (A + B) / 2 + s * np.array([j * 0.11, 0.13 if hands else 0.02])
        limb(A, B, elbow, r)
        dot(B, r * 2.02)
    if role == "mom":
        dot(head + [0, s * 0.099], 0.325 * s, "#593546")
    put(face(role, m), head, 0.65 * s, lean + nod + 2 * sin(4 * t))
    if role == "man" and 2.6 < t < 4.6:
        p = head + [-s * 0.235, -s * 0.167]
        light(*p, 128, "#ffca6f", 204)
        for j in range(10, 0, -1):
            dot(p, 0.007 * j * s, "#ffae53" if j > 8 else "#fff3b8")
    if role == "cop" and 18 < t < 21.18:
        dot(head + [0, 0.119 * s], s * (0.017 + 0.022 * abs(sin(t * 15))))


def stand(role, x, z, m, lean=0, nod=0, hands=None, stride=0, y=0.79, feet=None):
    hip = Q(x, y, z)
    s = hypot(*(Q(x, 1, z) - Q(x, 0, z)))
    puppet(role, hip, s, m, lean, nod, hands, feet, stride)


def cat(x, z):
    p = Q(x, 0.04, z)
    s = abs(Q(x, 1, z)[1] - p[1]) / 180

    def pt(x, y):
        return p + np.array([x, y]) * s

    c = "#ed9232"
    for w, col in [(12, ink), (8, c)]:
        limb(pt(-17, -31), pt(-78, -45 - 11 * sin(6 * t)), pt(-101, -8), w * s, col)
    for x, y, r in [(-13, -41, 43), (4, -87, 43)]:
        dot(pt(x, y), r * s)
        dot(pt(x, y), (r - 4) * s, c)
    for j in [-1, 1]:
        d.polygon(
            [tuple(pt(4 + j * k, v)) for k, v in [(9, -115), (36, -145), (37, -98)]],
            c,
            ink,
            max(1, int(s * 3)),
        )
        dot(pt(5 + 17 * j, -88), 13 * s, "#fffbd9")
        dot(pt(5 + 17 * j + 6 * sin(5 * t), -88), 7 * s)
        dot(pt(j * 17, -7), 9 * s, "#fff7e5")
    dot(pt(6, -67), 12 * s, "white")
    dot(pt(6, -73), 4 * s)


def light(X, Y, r, c, alpha):
    mask = (
        Image.radial_gradient("L")
        .resize((2 * r, 2 * r))
        .point(lambda v: int(alpha * (1 - v / 255) ** 2))
    )
    im.paste(c, (int(X - r), int(Y - r), int(X + r), int(Y + r)), mask)


def render():
    global im, d
    g.prog["night"].value = night
    g.render(g.hard, g.batches[0])
    g.render(g.soft, g.batches[1])
    g.render(g.ground, g.shadows)
    im = Image.frombytes("RGB", (720, 1280), g.fb.read(components=3)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    # Contornos del decorado por contraste local.
    y = im.convert("L")
    edge = ImageChops.subtract(y, y.filter(ImageFilter.MinFilter(3))).point(
        lambda v: min(190, v * 3)
    )
    im.paste("#201935", (0, 0, 720, 1280), edge)
    if t < 5.5:
        im = ImageChops.multiply(im, Image.new("RGB", im.size, (139, 164, 255)))
        light(315, 572, 697, "#8bcbff" if t < 2.63 else "#ffbb61", 62)
        if t >= 2.63:
            glow = Image.new("RGB", im.size)
            mask = ImageOps.invert(Image.radial_gradient("L")).resize((890, 890))
            glow.paste((118, 69, 22), (-246, 212, 644, 1102), mask)
            im = ImageChops.add(im, glow)
    d = ImageDraw.Draw(im)


def text(p, txt, n=58, col="white"):
    while font(n).getlength(txt) > 659:
        n -= 1
    d.text(
        tuple(p),
        txt,
        font=font(n),
        anchor="mm",
        fill=col,
        stroke_width=max(1, n // 10),
        stroke_fill=ink,
    )


def salon(x):
    g.lounge(x)
    for j in range(4):
        X = -1.96 + 0.36 * j
        Y = 2.69 + 0.17 * sin(j * 2)
        box(X, Y, -1.75, 0.31, 0.38, 0.08, "604354")
        box(X, Y, -1.69, 0.27, 0.34, 0.045, "fff6ca")
        box(
            X,
            Y,
            -1.65,
            0.16,
            0.19,
            0.03,
            ["d79176", "6a98c3", "e5a743", "9f6282"][j],
            1,
        )
    for j in [-1, 1]:
        box(-2.24 + j * 0.29, 0.36, -0.39, 0.06, 0.7, 0.09, "4d3140")
    box(-2.24, 0.7, -0.4, 0.83, 0.09, 0.57, "794634")
    for j in range(4):
        box(
            -2.05,
            0.78 + j * 0.062,
            -0.35,
            0.35,
            0.053,
            0.21,
            ["f0b45a", "da6070", "604976", "fae1be"][j],
        )
    shadow(-1.62, 0.2, 0.53, 0.35, 0.057)


def cook(x):
    g.kitchen(x)
    for i in range(-7, 7):
        for j in range(-3, 6):
            box(
                i * 0.56,
                0.01,
                j * 0.56,
                0.552,
                0.013,
                0.552,
                "158b9b" if (i + j) % 2 else "ffeed3",
            )
    for i in range(4):
        X = -3.22 + i * 0.52
        box(X, 0.47, -1.24, 0.51, 0.91, 0.94, "57b7bf")
        box(X, 0.94, -1.24, 0.53, 0.08, 1, "fff6e3")
        box(X, 0.8, -0.74, 0.23, 0.036, 0.04, "654052")
        box(
            X,
            1.09,
            -1.35,
            0.17,
            0.26,
            0.21,
            ["efa647", "dc3951", "f5cf5f", "8760a4"][i],
            1,
        )
    box(-1.63, 1.62, -1.75, 0.34, 0.49, 0.18, "c63239", 1)
    box(-1.66, 1.62, -1.59, 0.2, 0.21, 0.1, "fff5d0", 1)
    box(-2.51, 2.29, -1.82, 0.59, 0.76, 0.05, "fffbd9")
    for i in range(5):
        box(-2.51, 2.2 - 0.051 * i, -1.78, 0.43, 0.022, 0.02, "59718b")
    box(-2.51, 2.59, -1.76, 0.59, 0.14, 0.05, "e25243")
    box(-0.67, 3.21, -0.5, 0.03, 1, 0.025, "222038")
    for j in range(6):
        box(
            -0.67,
            2.78 + j * 0.05,
            -0.5,
            0.59 - j * 0.069,
            0.06,
            0.58 - j * 0.068,
            "247d8f",
            1,
        )


def frame(i):
    global t, night
    t = i / 30
    g.t = t
    night = float(t < 5.5)
    if 23.25 <= t < 26:
        night = 0.12 + 0.88 * E(24.4, 25.9)
    g.night = night
    g.batches = [[], []]
    g.shadows = []
    g.fb.clear(0.14, 0.17, 0.33)
    if t < 2.63:
        u = E(0, 1.45)
        v = E(1, 1.84)
        w = E(1.91, 2.6)
        g.room()
        g.window(0)
        box(0, 0.019, 1, 12, 0.03, 6, "277d55")
        g.plant(1.35, -1.24)
        box(-0.73, 0.33, -1.23, 0.81, 0.66, 0.63, "909fb8", 1)
        for j in range(12):
            box(-1.04 + j * 0.055, 0.34, -0.9, 0.023, 0.47, 0.04, "323b59")
        for j in range(7):
            box(
                1.31, 0.22 + j * 0.022, -0.36, 0.41 - j * 0.027, 0.25, 0.33, "f28627", 1
            )
        camera(
            1.31 - 2.35 * u + 0.9 * w,
            1.54 - 0.85 * w,
            3.12 - 0.51 * u,
            -0.45 + 0.4 * u,
            1.17 + 0.52 * v,
            -1,
        )
        shadow(-0.39, -0.32, 0.6, 0.3)
        render()
        x = -0.29 - 0.34 * u + 0.68 * v
        z = -0.44 - 0.94 * v + 0.98 * w
        y = 0.8 + 0.88 * v - 0.9 * w
        stand(
            "man",
            x,
            z,
            11 if t < 0.57 else 12 if t < 0.94 else 13 if t < 1.69 else 3,
            8 * sin(5 * t),
            3,
            stride=0.88 * sin(8 * t),
            y=y,
        )
    elif t < 4.6:
        u = E(2.68, 4.55)
        x = -0.38 - 0.18 * u
        salon(x)
        camera(1.25 - 0.92 * u, 1.46 + 0.39 * u, 3.62 - 0.37 * u, x + 1.65, 0.89, -0.07)
        X = x + 2.16 - 0.05 * u
        shadow(X, 0, 0.6, 0.33, 0.055)
        render()
        stand(
            "man",
            X,
            0,
            9 if u > 0.44 else 5,
            24 + 26 * u,
            10,
            [Q(x + 1.45, 0.99, -0.35), Q(x + 1.49, 0.83, -0.09)],
            y=0.84 - 0.17 * u,
            feet=[Q(1.38, 0.06, 0.08), Q(2.04, 0.05, 0.11)],
        )
    elif t < 5.5:
        u = E(4.6, 5.5)
        salon(-0.56)
        camera(0.9 + 0.32 * u, 0.61, 0.79 - 0.17 * u, 0.79, 0.115, -0.099, 42)
        box(0.85, 0.058, -0.047, 0.46, 0.025, 0.079, "f6ad2b")
        for j in range(30):
            box(
                0.635 + j * 0.015,
                0.072,
                -0.05,
                0.004,
                0.004,
                0.063 if j % 5 == 0 else 0.034,
                "352033",
            )
        render()
        p = Q(1.05 - 0.16 * u, 0.087, -0.04)
        limb(p, np.array([740, 185]), np.array([659, 379]), 14)
        dot(p, 30)
    elif t < 9.16:
        u = E(5.7, 6.74)
        v = E(6.7, 9.16)
        salon(-0.56)
        camera(
            -0.16 - 1.69 * v,
            1.53 - 0.74 * v,
            4.91 - 2.43 * v,
            -1.04 - 0.52 * v,
            1.03 - 0.59 * v,
            -0.17,
        )
        shadow(-0.48, 0.08, 0.72, 0.36, 0.054)
        render()
        stand(
            "dad",
            -0.6,
            -0.02,
            1 if t < 6.6 else 7,
            15 * sin(u * pi),
            -5,
            feet=[Q(-0.88, 0.05, 0.29), Q(-0.3, 0.05, 0.33)],
            y=0.86 - 0.18 * u,
        )
        cat(-1.57, 0.29)
    elif t < 15.29:
        u = E(9.21, 11.47)
        v = E(10.36, 14.94)
        x = 0.71 - 1.01 * u
        cook(x)
        camera(
            1.14 - 3.39 * v,
            2.36 - 0.77 * v,
            6.86 - 3.06 * v,
            -0.59 - 1.18 * v,
            1.3,
            -0.44,
            51,
        )
        shadow(-1.89, -0.36, 0.54, 0.25, 0.029)
        render()
        h = Q(-1.89, 0.82, -0.36)
        p = Q(-1.61, 1.6, -1.57)
        q = E(13.46, 14.38)
        B = p * (1 - q) + (Q(-1.6, 1.53, -0.36)) * q
        stand(
            "dad",
            -1.89,
            -0.36,
            3 if t < 12.24 else 4 if t < 13.93 else 6,
            5 * sin(t * 4),
            7,
            [h + [-65, 15], B] if t > 13.4 else None,
        )
        if t > 13.4:
            for j in range(14):
                dot(p + [6 * sin(j * 3), 12 * j], 4)
            limb(p + [0, 156], B, p + [2, 199], 4)
            limb(B - [0, 44], B + [0, 44], B, 13, "#982636")
            for k in [-1, 1]:
                dot(B + [0, k * 44], 19, "#d1413d")
        if t < 11.61:
            text(Q(x + 0.1, 1.19, -0.016), "NO TOCAR", 17, "#fff2bd")
    elif t < 21.83:
        u = E(17.23, 18.04)
        v = E(18.1, 21.83)
        roll = E(15.29, 17.29)
        salon(1.85)
        box(-1.24, 1.28, -1.54, 1.76, 2.56, 0.1, "fff0ce")
        box(-1.24, 1.25, -1.45, 1.6, 2.5, 0.08, "ffd078")
        for j in range(4):
            box(-1.84 + j * 0.4, 0.35, -1.32, 0.38, 0.66, 0.1, "4bced4")
        camera(
            -1.22 + 0.51 * roll + 0.92 * u - 0.62 * v,
            0.29 + 1.08 * u,
            2.89 - 0.22 * roll + 0.04 * u + 0.35 * v,
            -0.38 + 0.34 * u,
            0.39 + 0.97 * u,
            0.08,
            49,
        )
        shadow(-0.18, 0.04, 0.51, 0.27, 0.055)
        render()
        stand("dad", -0.82, -1.01, 3 if t < 19 else 4, nod=-9)
        rise = E(17.26, 18.13)
        s = abs(Q(0, 1, 0.09)[1] - Q(0, 0, 0.09)[1])
        hip = Q(0.23 - 0.21 * rise, 0.25 + 0.61 * rise, 0.09)
        hand = Q(0.62, 0.12, 0.01) * (1 - rise) + (hip + [0.21 * s, 0]) * rise
        gesture = E(19.43, 20.35) - E(20.97, 21.57)
        puppet(
            "cop",
            hip,
            s,
            9 if t < 15.68 else 3 if t < 16.9 else 1 if t < 21.15 else 8,
            80 * (1 - rise),
            -9 * sin(t * 4),
            [hip + s * np.array([-0.22 - 0.26 * gesture, 0.02 - 0.58 * gesture]), hand],
            feet=[Q(0.52 - 0.64 * rise, 0.05, 0.1), Q(0.4 - 0.23 * rise, 0.05, 0.12)],
        )
    elif t < 23.25:
        u = E(21.83, 23.25)
        g.car()
        box(0, 0.011, 1, 21, 0.016, 1.2, "526175")
        box(0, -0.045, 0, 20, 0.09, 12, "8591a4")
        for j in range(-3, 4):
            box(j * 2.01, 0.92, -2.9, 1.93, 1.84, 1, "f8c18b")
            box(j * 2.01, 1.89, -2.9, 2, 0.25, 1.1, "a94241")
            for k in [-0.47, 0.47]:
                box(j * 2 + 0.01 + k, 1.1, -2.35, 0.37, 0.52, 0.03, "6a80a6")
        for j in (-1, 1):
            box(j * 1.56, 1.42, -0.41, 0.045, 2.84, 0.045, "2c2537")
            box(j * 1.56, 2.82, -0.41, 0.32, 0.16, 0.32, "+ffda66", 1)
            box(j * 1.95, 0.33, 1.82, 0.68, 0.66, 0.48, "547f4b", 1)
        g.fb.clear(1, 0.66, 0.33)
        camera(-0.82 + 0.6 * u, 1.4, 8.71 - u, 0.16, 1, 0.92, 54)
        render()
        stand("cop", -0.92 + 1.44 * u, 1, 8, 6 * sin(11 * t), 9, stride=sin(t * 12))
        mask = Image.new("L", im.size, 255)
        md = ImageDraw.Draw(mask)
        md.ellipse((17, 297, 703, 983), 0)
        im.paste(
            "#100d20", (0, 0, 720, 1280), mask.filter(ImageFilter.GaussianBlur(25))
        )
        d.ellipse((-188, 92, 908, 1188), outline="#9c693c", width=18)
    elif t < 26:
        u = E(23.25, 26)
        salon(-1.18)
        g.door(0.56)
        box(0.12, 1.28, -1.2, 0.1, 2.56, 0.08, "643842")
        box(0.12, 1.91, -1.2, 0.62, 0.62, 0.54, "+ffdb8a", 1)
        for y in [0.46, 0.72, 1.04, 0.84]:
            box(0.31, y + 0.25, -1.34, 0.42, 0.09, 0.14, "53344a")
            box(0.41 - 0.14 * u, y + 0.25, -1.25, 0.3, 0.05, 0.1, "f5b940")
        box(0.65, 0.5, -0.12, 0.79, 0.088, 0.68, "844529")
        for j in [-1, 1]:
            box(0.65 + 0.29 * j, 0.26, -0.12, 0.08, 0.51, 0.12, "562f3a")
        camera(0.3 - 0.9 * u, 1.93, 6.76 - 0.89 * u, 0.05, 1.31, -0.38)
        render()
        light(*Q(0.12, 1.97, -1.2), 350, "#ffcc65", int(162 * (1 - night)))
        stand(
            "mom",
            -0.79,
            -0.19,
            13,
            5 * sin(t * 6),
            0,
            [Q(-1.24, 2.4, -1), Q(-0.16, 2.35, -1)],
            y=1.46,
        )
        stand(
            "dad",
            1.02,
            0.23,
            3,
            8,
            4,
            [Q(0.38, 1.3 - 0.41 * u, -1.24), Q(1.32, 1.03, 0.05)],
        )
    else:
        u = E(26, 29.84)
        x = 0.59 - 1.04 * u
        g.bedroom(x)
        box(x + 1.37, 0.64, -1.09, 0.63, 1.28, 0.72, "91452e")
        box(x + 1.37, 1.32, -1.09, 0.18, 0.07, 0.39, "513957", 1)
        camera(0.41 - 0.69 * u, 6.53 - 0.51 * u, 0.146, 0.41 - 0.69 * u, 0, 0.04, 48)
        render()
        s = abs(Q(1, 1.23, 0)[0] - Q(0, 1.23, 0)[0])
        for k, role in enumerate(["dad", "mom"]):
            X = x + (-0.37 if k == 0 else 0.35) - (0.23 if k == 0 else 0.32) * u
            hip = Q(X, 1.24, -0.17)
            puppet(
                role,
                hip,
                s * 0.81,
                9 if t < 26.64 else 4 if k == 0 else 3 if t < 28 else 8,
                (9 if k else 7) * u,
                6 * sin(t * 5),
                [
                    hip + [-0.25 * s, -0.08 * s],
                    hip + [0.24 * s, -0.06 * s - 0.4 * s * E(28.88, 29.96)],
                ],
                bed=True,
            )
        y = Q(x, 1.21, -0.33)[1]
        a = Q(x - 0.98, 1.21, 0)[0]
        b = Q(x + 0.98, 1.21, 0)[0]
        d.rectangle((a, y, b, y + 1.8 * s), "#fff2d9", ink, 4)
        for k in range(12):
            Y = y + (0.12 + k * 0.14) * s
            d.line((a + 5, Y, b - 5, Y), "#e8b978", 6)
            d.line((a + 5, Y + 11, b - 5, Y + 11), "#91b9dd", 4)
    start, txt = next(k for k in reversed(g.caps) if t >= k[0])
    text((360, 938), txt, 55 + int(5 * sin(pi * min(1, (t - start) * 6))))
    return im


cuts = [0, 79, 138, 165, 275, 459, 655, 698, 780, 900]
if sys.argv[-1] == "test":
    sheet = Image.new("RGB", (1080, 9 * 282))
    for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
        for k, i in enumerate([a + 5, (a + b) // 2, b - 3]):
            src = Path(f"/tmp/burg{min(59,round(i/15))}.jpg")
            if src.exists():
                sheet.paste(Image.open(src).resize((157, 280)), (k * 360, j * 282))
            sheet.paste(frame(i).resize((157, 280)), (k * 360 + 158, j * 282))
    sheet.save(out / "control.jpg", quality=96)
else:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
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
        sys.argv[1],
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        str(out / "Pulgada-v2.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
        for i in range(900):
            f = frame(i)
            if i in cuts[1:]:
                source = prev
                mark = i
            if i >= cuts[1] and i - mark < 5:
                f = Image.blend(source, f, smooth((i - mark + 1) / 6))
            p.stdin.write(f.tobytes())
            prev = f
            if i % 90 == 0:
                print(i, flush=True)
        p.stdin.close()
        if p.wait():
            raise RuntimeError("FFmpeg")
