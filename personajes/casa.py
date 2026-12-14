"""Una pulgada. Generador 3D con personajes ilustrados en planos orientables."""

import sys, subprocess
from pathlib import Path
from math import *
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = Path("salida/casa")
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(out / "lib"))
import moderngl as gl

W, H = 720, 1280
ctx = gl.create_standalone_context(backend="egl")
fb = ctx.simple_framebuffer((W, H))
fb.use()
ctx.enable(gl.DEPTH_TEST | gl.BLEND)
ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
prog = ctx.program(
    vertex_shader="""#version 330
in vec3 pos,normal,center,extent,tint;
in vec2 turn;
uniform mat4 vp;
out vec3 col,n,p;
out vec2 uv;
void main(){
 mat3 rot=mat3(turn.x,0,-turn.y,0,1,0,turn.y,0,turn.x);
 p=center+rot*(pos*extent);
 n=rot*normal;col=tint;uv=(tint.y<0.?pos.xz:pos.xy)*vec2(.5,-.5)+.5;
 gl_Position=vp*vec4(p,1.);
}""",
    fragment_shader="""#version 330
in vec3 col,n,p;
in vec2 uv;
uniform float night;
uniform sampler2D tex;
out vec4 pixel;
void main(){
 vec3 c=col;float alpha=1.;
 if(col.x<0.){
  vec4 a=texture(tex,uv);if(a.a<.1)discard;
  c=a.rgb*mix(vec3(1.),vec3(.82,.86,1.),night);alpha=a.a;
 }else if(col.y<0.){
  float r=length((uv-.5)*2.);
  alpha=.63*(1.-smoothstep(.15,1.,r));if(alpha<.01)discard;c=vec3(.07,.04,.15);
 }else if(col.z<0.){c=vec3(col.xy,-col.z);}
 else{
  vec3 N=normalize(n);
  float key=max(0.,dot(N,normalize(vec3(-.42,.8,.48))));
  float bounce=max(0.,dot(N,normalize(vec3(.9,.45,-.3))));
  vec3 warm=vec3(1.,.62,.23)*exp(-.69*length(p-vec3(-2.38,1.7,-.6)));
  vec3 light=mix(vec3(.68,.61,.62)+key*vec3(.5,.51,.52),vec3(.21,.28,.66)+key*vec3(.26,.3,.51),night);
  c=c*(light+vec3(.09,.15,.24)*bounce+warm*1.7)+warm*.31;
  if(p.y<.01)c*=.97+.03*cos(91.*p.x+sin(6.*p.z));
 }
 vec2 st=gl_FragCoord.xy/vec2(720.,1280.)-.5;
 pixel=vec4(c*(1.-.43*dot(st,st)),alpha);
}""",
)


def norm(x):
    return x / np.linalg.norm(x)


def cube(rounding):
    vertices = []
    for axis in range(3):
        for sign in (-1, 1):
            for i in range(len(rounding) - 1):
                for j in range(len(rounding) - 1):
                    for a, b in [(0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)]:
                        q = np.roll([sign, rounding[i + a], rounding[j + b]], axis)
                        v = np.clip(q, -0.84, 0.84)
                        n = norm(q - v)
                        vertices.append([*(v + 0.16 * n), *n])
    return vertices


buf = ctx.buffer(reserve=1024 * 64)


def mesh(points):
    return ctx.vertex_array(
        prog,
        [
            (ctx.buffer(np.array(points, "f4").tobytes()), "3f 3f", "pos", "normal"),
            (buf, "3f 3f 3f 2f /i", "center", "extent", "tint", "turn"),
        ],
    )


flat = mesh(
    [
        [a, b, 0, 0, 0, 1]
        for a, b in [(-1, -1), (-1, 1), (1, 1), (-1, -1), (1, 1), (1, -1)]
    ]
)
hard = mesh(
    [
        [*np.sign(v[:3]), *np.roll([s, 0, 0], axis)]
        for axis in range(3)
        for s in [-1, 1]
        for v in [
            [*np.roll([s, a, b], axis)]
            for a, b in [(-1, -1), (-1, 1), (1, 1), (-1, -1), (1, 1), (1, -1)]
        ]
    ]
)
soft = mesh(cube([-1, -0.84, 0.84, 1]))
ground = mesh(
    [
        [a, 0, b, 0, 1, 0]
        for a, b in [(-1, -1), (-1, 1), (1, 1), (-1, -1), (1, 1), (1, -1)]
    ]
)


# UV radiales para la sombra en el plano horizontal
def render(m, data):
    if data:
        buf.write(np.array(data, "f4").tobytes())
        m.render(instances=len(data))


@lru_cache(None)
def color(c):
    v = [x / 255 for x in bytes.fromhex(c[-6:])]
    if c.startswith("+"):
        v[2] *= -1
    return v


def box(x, y, z, w, h, l, c, r=0, a=0):
    batches[r].append((x, y, z, w / 2, h / 2, l / 2, *color(c), cos(a), sin(a)))


def shadow(x, z, w, l, y=0.012):
    shadows.append((x, y, z, w, 1, l, 0, -1, 0, 1, 0))


def smooth(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


def ease(a, b):
    return smooth((t - a) / (b - a))


def camera(x, y, z, X, Y, Z, fov=49):
    global vp
    eye = np.array([x, y, z])
    back = norm(eye - [X, Y, Z])
    right = norm(np.cross([0, 1, 0], back))
    up = np.cross(back, right)
    view = np.eye(4)
    view[:3, :3] = [right, up, back]
    view[:3, 3] = -view[:3, :3] @ eye
    f = 1 / tan(radians(fov / 2))
    vp = (
        np.array(
            [[f * H / W, 0, 0, 0], [0, f, 0, 0], [0, 0, -1.004, -0.10], [0, 0, -1, 0]]
        )
        @ view
    )
    prog["vp"].write(vp.T.astype("f4").tobytes())
    return eye


ink = "#211b31"


@lru_cache(None)
def font(n):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)


def actor(role, mood, walk, gesture, look):
    im = Image.new("RGBA", (640, 900))
    d = ImageDraw.Draw(im)

    def oval(x, y, w, h, c):
        d.ellipse((x - w, y - h, x + w, y + h), c)

    def line(points, w, c=ink):
        d.line(points, c, w, joint="curve")
        for x, y in [points[0], points[-1]]:
            oval(x, y, w / 2, w / 2, c)

    def curve(a, b, c, w=14, col=ink):
        line(
            [
                (
                    int((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * b[0] + u * u * c[0]),
                    int((1 - u) ** 2 * a[1] + 2 * u * (1 - u) * b[1] + u * u * c[1]),
                )
                for u in np.linspace(0, 1, 22)
            ],
            w,
            col,
        )

    def rect(x, y, X, Y, r, c, b=6):
        d.rounded_rectangle((x, y, X, Y), r, c, ink, b)

    coat = {"dad": "#f39839", "cop": "#3862af", "man": "#414361", "girl": "#e35d69"}[
        role
    ]
    bob = int(12 * abs(walk) + 5 * sin(4 * t))
    for j in [-1, 1]:
        px = 320 + j * (37 + 62 * walk)
        py = 874 - 23 * max(j * walk, 0)
        curve((320 + 23 * j, 569 - bob), (320 + j * 45 + 20 * walk, 722), (px, py))
        line([(px, py), (px + j * 31, py - 2)], 18)
    body = Image.new("RGBA", im.size)
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle((226, 340, 414, 599), 80, coat, ink, 10)
    bd.rounded_rectangle((240, 408, 249, 536), 5, "#ffffff39")
    if role == "cop":
        bd.polygon([(284, 401), (358, 401), (320, 481)], "#f1f3ff")
        bd.polygon([(310, 422), (330, 422), (339, 498), (320, 525), (301, 498)], ink)
        bd.rectangle((230, 539, 409, 562), ink)
        bd.rectangle((300, 540, 340, 560), "#ffcb54")
        bd.regular_polygon((374, 468, 19), 5, fill="#ffdb6c")
    if role == "man":
        for y in [444, 492, 540]:
            bd.rectangle((233, y, 406, y + 18), "#999eb5")
    if role == "dad":
        bd.line([(297, 404), (316, 460), (342, 403)], ink, 6)
        bd.line([(319, 451), (319, 575)], "#b66b40", 4)
        for k in range(3):
            bd.ellipse((324, 471 + 34 * k, 333, 480 + 34 * k), ink)
    im.alpha_composite(body, (0, -bob))
    for j in [-1, 1]:
        hx = 320 + j * (101 - 40 * walk)
        hy = 596 - bob - 9 * sin(t * 4)
        if gesture == "push":
            hx = 320 + j * 27 - 142
            hy = 482 + 12 * j + 12 * sin(6 * t)
        if gesture == "lock" and j == 1:
            hx = 596
            hy = 332 + 14 * sin(12 * t)
        if gesture == "shrug":
            hx = 320 + j * 230
            hy = 364 + 23 * sin(t * 8)
        if gesture == "shock":
            hx = 320 + j * 134
            hy = 274 + 15 * sin(t * 8)
        if gesture == "point" and j == -1:
            hx = 53
            hy = (339 if t > 23 else 454) + 24 * sin(t * 6)
        if gesture == "phone" and j == 1:
            hx = 463
            hy = 301
        if gesture == "laugh":
            hx = 320 - j * 32
            hy = 496 + 19 * sin(t * 14)
        curve((320 + j * 80, 414 - bob), (320 + j * 166, 551 - bob), (hx, hy))
        oval(hx, hy, 16, 16, ink)
    face = Image.new("RGBA", (400, 421))
    d = ImageDraw.Draw(face)
    if role == "girl":
        rect(28, 76, 374, 411, 100, "#633742")
    oval(200, 229, 165, 162, ink)
    oval(200, 228, 156, 153, "#f2dcd7")
    oval(194, 219, 151, 148, "#fff7ed")
    hair = "#693c32" if role in ("dad", "girl") else "#2b2332"
    if role in ("dad", "girl"):
        d.pieslice((37, 58, 364, 346), 180, 360, hair, ink, 8)
        d.polygon([(48, 214), (336, 172), (353, 246), (63, 241)], "#fff7ed")
        for k in range(4):
            d.arc((58, 82 + k * 16, 340, 284), 194, 311, "#a9674d", 5)
        line([(44, 213), (323, 170), (350, 228)], 8)
    if role == "cop":
        d.polygon(
            [
                (43, 198),
                (16, 124),
                (59, 67),
                (200, 29),
                (336, 67),
                (384, 126),
                (352, 196),
            ],
            "#234783",
            ink,
            10,
        )
        rect(33, 150, 367, 188, 13, "#f9c354")
        rect(28, 177, 372, 207, 15, "#24243e")
        d.regular_polygon((200, 111, 35), 5, fill="#ffcf55", outline=ink, width=5)
    if role == "man":
        d.pieslice((40, 55, 360, 326), 180, 360, "#30304c", ink, 10)
        rect(33, 141, 367, 194, 21, "#494965")
        for x in range(57, 350, 22):
            line([(x, 154), (x, 181)], 5)
        rect(49, 206, 351, 292, 41, ink)
    for j in [-1, 1]:
        x = 200 + 54 * j + look * 14
        y = 252
        if role == "man":
            oval(x, y, 40, 29, "#fff7eb")
        if mood == "laugh" or sin(t * 4.2) > 0.994:
            curve((x - 23, y), (x, y - 32), (x + 23, y), 9)
        elif mood == "shock":
            oval(x, y, 29, 32, ink)
            oval(x, y, 23, 26, "white")
            oval(x + look * 8, y, 10, 13, ink)
        else:
            oval(x + look * 10, y, 12, 17, ink)
        if role != "man":
            h = 209 + (15 * j if mood == "doubt" else 0)
            curve((x - 23, h), (x, h - 10), (x + 22, h + 4), 10)
    if mood == "shock" or mood == "talk":
        oval(200, 318, 15, 21 + 8 * sin(32 * t), ink)
    elif mood == "laugh":
        oval(200, 314, 45, 29, ink)
        oval(200, 328, 24, 9, "#fc8482")
        rect(165, 292, 235, 309, 7, "white", 2)
    elif mood == "doubt":
        curve((178, 325), (198, 304), (225, 316), 8)
    else:
        curve((174, 309), (200, 334), (229, 307), 8)
    angle = (
        4 * sin(t * 3)
        + (-11 if mood == "doubt" else 0)
        + (9 * sin(14 * t) if mood == "laugh" else 0)
    )
    im.alpha_composite(face.rotate(angle, Image.Resampling.BILINEAR), (120, 32 - bob))
    if gesture == "phone":
        d = ImageDraw.Draw(im)
        rect(431, 242, 487, 358, 10, "#29436b")
        oval(449, 262, 7, 7, "#c2ecff")
    return im


texture = ctx.texture((640, 900), 4)


def person(x, z, role, mood, gesture="", walk=0, look=-1, height=2.08):
    people.append((x, z, role, mood, walk, gesture, look, height))
    shadow(x, z, 0.55, 0.31)


def paint():
    render(hard, batches[0])
    render(soft, batches[1])
    render(ground, shadows)
    for x, z, role, mood, walk, gesture, look, h in people:
        im = actor(role, mood, walk, gesture, look)
        texture.write(im.tobytes())
        texture.use()
        a = atan2(eye[0] - x, eye[2] - z) * 0.65
        render(flat, [(x, h / 2, z, h * 320 / 900, h / 2, 1, -1, 1, 1, cos(a), sin(a))])


def room():
    box(0, 2, -2.16, 11, 7, 0.21, "b8d8d5")
    for i in range(-14, 15):
        box(i * 0.43, -0.061, 2, 0.426, 0.12, 11, ["d19367", "c98961", "db9e73"][i % 3])
        for k in range(4):
            box(i * 0.43, 0.001, k * 2 - 2 + i % 3 * 0.6, 0.425, 0.003, 0.009, "945c4d")
    for i in range(-20, 21):
        box(i * 0.26, 0.47, -2.015, 0.25, 0.94, 0.10, "527d86")
    for y in [0.08, 0.94, 3.18]:
        box(0, y, -1.94, 11, 0.085, 0.12, "fff0d0")
    for x in [-3.9, 3.9]:
        box(x, 2, -0.5, 0.1, 4, 3, "aacbc8")


def window(x):
    box(x, 1.94, -1.9, 1.85, 1.88, 0.17, "443a52")
    box(x, 1.94, -1.8, 1.73, 1.78, 0.06, "+254082" if night else "+8fdbfd")
    for k in range(6):
        X = x - 0.72 + k * 0.286
        h = 0.35 + 0.16 * (k % 4)
        box(X, 1.09 + h / 2, -1.76, 0.284, h, 0.02, "384880")
        for i in range(2):
            for j in range(3):
                box(
                    X - 0.07 + i * 0.14,
                    1.16 + j * 0.1,
                    -1.74,
                    0.06,
                    0.055,
                    0.02,
                    "+ffda73" if (k + j + i) % 2 else "5672ae",
                )
    for X in [x - 0.87, x, x + 0.87]:
        box(X, 1.93, -1.68, 0.061, 1.88, 0.09, "fff6dc")
    for y in [1.07, 1.96, 2.84]:
        box(x, y, -1.68, 1.9, 0.07, 0.12, "fff6dc")
    for j in [-1, 1]:
        for i in range(4):
            box(
                x + j * (0.81 + i * 0.072),
                1.9,
                -1.59 + 0.035 * (i % 2),
                0.11,
                2.09,
                0.15,
                ["b34557", "e37361"][i % 2],
                1,
            )


def door(x):
    box(x, 1.29, -1.84, 1.56, 2.58, 0.28, "fce2c3")
    box(x, 1.24, -1.66, 1.38, 2.48, 0.11, "256675")
    for y in [0.64, 1.81]:
        box(x, y, -1.59, 1.12, 0.94, 0.055, "529896")
        box(x, y, -1.55, 0.99, 0.81, 0.05, "367983")
    box(x + 0.49, 1.17, -1.47, 0.12, 0.32, 0.10, "533651")
    box(x + 0.49, 1.17, -1.37, 0.14, 0.14, 0.15, "ffc45f", 1)


def plant(x, z):
    shadow(x, z, 0.4, 0.32)
    box(x, 0.215, z, 0.43, 0.43, 0.43, "c5604e", 1)
    box(x, 0.38, z, 0.48, 0.1, 0.48, "ffac74", 1)
    for j in range(10):
        a = j * 2.4
        for k in range(3):
            r = 0.08 + k * 0.067
            box(
                x + r * sin(a),
                0.48 + k * 0.12 + 0.13 * sin(j * 4),
                z + r * cos(a),
                0.14,
                0.27,
                0.09,
                ["2e967d", "57b06d", "216b66"][j % 3],
                1,
                a,
            )


def art(x):
    box(x, 2.04, -1.861, 1.39, 1.08, 0.12, "573449")
    box(x, 2.04, -1.79, 1.31, 1, 0.04, "fff0c7")
    box(x, 2.04, -1.76, 1.18, 0.86, 0.03, "fcb17e")
    box(x + 0.25, 2.21, -1.73, 0.29, 0.29, 0.04, "fff3ac", 1)
    for k in range(6):
        box(
            x - 0.49 + 0.193 * k,
            1.74 + 0.055 * sin(k * 4),
            -1.71,
            0.21,
            0.32 + 0.11 * sin(k * 4),
            0.04,
            "356680",
            1,
        )


def lounge(x):
    room()
    window(1.86)
    art(-0.63)
    box(-0.2, 0.012, 0.62, 3.85, 0.016, 2.02, "a64146")
    box(-0.2, 0.024, 0.62, 3.68, 0.01, 1.88, "f9b968")
    box(-0.2, 0.031, 0.62, 3.59, 0.01, 1.79, "eed6bc")
    for k in range(15):
        for z in [-0.12, 1.36]:
            box(-1.88 + 0.24 * k, 0.041, z, 0.1, 0.01, 0.1, "bf937e", 0, 0.78)
    shadow(x, -0.67, 1.88, 0.88, 0.046)
    for j in [-1, 1]:
        for z in [-0.2, -1.05]:
            box(x + 1.19 * j, 0.13, z, 0.13, 0.24, 0.13, "4a2635")
    box(x, 0.31, -0.65, 2.88, 0.33, 1.16, "97303b", 1)
    box(x, 0.79, -1.11, 2.88, 1.02, 0.38, "a52e39", 1)
    for j in [-1, 1]:
        box(x + j * 0.62, 0.545, -0.55, 1.22, 0.21, 0.89, "f57554", 1)
        box(x + j * 0.61, 0.997, -0.929, 1.20, 0.62, 0.29, "e54a3d", 1)
        box(x + j * 1.34, 0.64, -0.62, 0.31, 0.68, 1.19, "d7463f", 1)
    box(x - 0.85, 0.897, -0.55, 0.52, 0.5, 0.20, "f5ad42", 1, -0.26)
    box(x + 0.81, 0.87, -0.57, 0.54, 0.46, 0.22, "ec7157", 1, 0.25)
    plant(2.57, -0.51)
    box(-2.38, 0.81, -0.6, 0.05, 1.6, 0.05, "63434c")
    box(-2.38, 0.07, -0.6, 0.51, 0.09, 0.51, "57354b", 1)
    for i in range(7):
        box(
            -2.38,
            1.46 + 0.066 * i,
            -0.6,
            0.71 - 0.04 * i,
            0.08,
            0.71 - 0.04 * i,
            "+ffce79",
            1,
        )
    for j in range(3):
        box(-2.8, 0.31 + 0.63 * j, 1.42, 0.82, 0.08, 0.51, "713e3d")
    for j in range(7):
        box(
            -3.1 + j * 0.1,
            0.56,
            1.42,
            0.09,
            0.42,
            0.3,
            ["dc5952", "38a2bb", "ffcf62"][j % 3],
        )


def kitchen(x):
    room()
    door(-0.64)
    window(2.31)
    for i in range(4):
        X = 1.61 + i * 0.58
        box(X, 0.43, -1.38, 0.56, 0.86, 0.9, "426684")
        box(X, 0.84, -1.38, 0.58, 0.08, 0.98, "f6e7cb")
        box(X, 0.69, -0.912, 0.28, 0.038, 0.08, "ffc871")
        box(X, 0.98, -1.28, 0.17, 0.25, 0.17, ["e3784b", "bc6557", "ffe085"][i % 3], 1)
    shadow(x, -0.66, 1, 0.8)
    box(x, 1.09, -0.78, 1.22, 2.18, 1.16, "869cb0", 1)
    for y, h in [(0.754, 1.44), (1.84, 0.655)]:
        box(x, y, -0.155, 1.23, h, 0.18, "e0f3ee", 1)
        box(x - 0.47, y + 0.035, -0.016, 0.065, 0.51, 0.12, "435877", 1)
    for i in range(3):
        box(
            x + 0.06 + 0.112 * i,
            1.96,
            -0.047,
            0.075,
            0.075,
            0.04,
            ["fb594a", "fed542", "388cd8"][i],
            1,
        )
    box(x + 0.18, 1.16, -0.045, 0.34, 0.38, 0.031, "ffe476")
    for j in range(4):
        box(x + 0.18, 1.25 - 0.06 * j, -0.024, 0.21 - 0.02 * j, 0.014, 0.018, "80564c")


def outside():
    box(0, -0.06, 0, 22, 0.12, 19, "4d5173")
    box(0, 2.5, -2.45, 12, 5.5, 0.75, "ac6e5f")
    for j in range(15):
        box(0, j * 0.29, -2.065, 10, 0.014, 0.04, "74405a")
        for k in range(-4, 5):
            box(
                k * 0.75 + 0.375 * (j % 2),
                j * 0.29 + 0.145,
                -2.062,
                0.013,
                0.29,
                0.035,
                "74405a",
            )
    for x in [-2.34, -0.26]:
        box(x, 1.94, -1.9, 0.25, 0.51, 0.29, "402942")
        box(x, 1.94, -1.78, 0.16, 0.36, 0.24, "+ffce78")
    box(-1.3, 2.74, -1.81, 2.69, 0.16, 1.14, "312a46")
    box(-1.3, 2.65, -1.31, 2.71, 0.09, 0.18, "ba4556")
    door(-1.3)
    window(1.3)
    for i in range(7):
        box(-2 + i * 0.4, 0.012, 1, 0.388, 0.02, 5, "948698")
    for s in [-1, 1]:
        box(s * 2.06, 0.28, 1, 1.26, 0.49, 3.45, "214a4b", 1)
        plant(s * 1.52, -1.12)


def car():
    box(1.55, 0.58, 0.97, 2.05, 0.77, 3.42, "244675", 1)
    box(1.55, 1.12, 0.59, 1.84, 0.88, 1.92, "a1cde2", 1)
    box(1.55, 1.24, 0.62, 1.88, 0.51, 1.75, "243456", 1)
    box(1.55, 1.58, 0.62, 1.81, 0.086, 1.75, "eae5de", 1)
    for j in [-1, 1]:
        box(
            1.55 + j * 0.32,
            1.71,
            0.66,
            0.62,
            0.16,
            0.32,
            "+ff394b" if j < 0 else "+418dff",
            1,
        )
        box(1.55 + j * 0.7, 0.69, 2.68, 0.45, 0.22, 0.13, "+fff3ab", 1)
        for Z in [-0.11, 1.97]:
            box(1.55 + j * 0.94, 0.35, Z, 0.4, 0.68, 0.68, "211c34", 1)


def bedroom(x):
    room()
    window(1.8)
    art(-1.52)
    box(-1.54, 1.46, 0.22, 0.16, 3, 4.76, "8f7486")
    shadow(x, 0.21, 1.35, 2.1)
    box(x, 0.44, 0.01, 1.96, 0.48, 3.03, "603746", 1)
    box(x, 0.8, -1.45, 1.99, 1.5, 0.17, "8e5248", 1)
    box(x, 0.84, 0, 1.94, 0.36, 2.98, "ffeddb", 1)
    for j in [-1, 1]:
        box(x + j * 0.45, 1.08, -0.93, 0.84, 0.24, 0.56, "fff7e1", 1)
    box(x, 1.01, 0.61, 2.01, 0.21, 1.96, "ba4059", 1)
    for j in range(6):
        box(x, 1.117, -0.19 + j * 0.3, 1.97, 0.015, 0.053, "ff986d")


caps = [
    (0, "Un hombre"),
    (0.76, "entraba en una casa"),
    (1.83, "cada noche."),
    (2.59, "Y lo movía TODO"),
    (4, "una pulgada"),
    (4.72, "a la izquierda."),
    (5.47, "La primera noche"),
    (6.22, "nadie lo notó."),
    (7.14, "¿Quién mide"),
    (7.95, "su sofá?"),
    (8.74, "Al cabo de una semana,"),
    (9.91, "la nevera bloqueaba"),
    (10.83, "la puerta trasera."),
    (11.68, "Y papá creía"),
    (12.6, "que se estaba"),
    (13.03, "volviendo loco."),
    (13.95, "Llamaron a la policía."),
    (15.22, "El agente miró el sofá,"),
    (16.63, "luego al padre"),
    (17.47, "y le dijo…"),
    (18.14, "«¿Alguien entró"),
    (19.44, "para mover los muebles"),
    (20.35, "UNA pulgada?»"),
    (21.23, "Se fue riendo"),
    (22.13, "hasta el auto."),
    (23.22, "Cada noche cerraban"),
    (24.12, "puertas y ventanas."),
    (25.45, "Pero cada mañana"),
    (26.33, "todo se había movido"),
    (27.42, "un poco más."),
    (28.34, "Hasta que la cama"),
    (29.26, "quedó pegada a…"),
]


def frame(i):
    global t, batches, shadows, people, eye, night
    t = i / 30
    batches = [[], []]
    shadows = []
    people = []
    night = float(t < 5.47 or 23.22 <= t < 25.45 or t >= 28.34)
    fb.clear(0.12, 0.13, 0.25)
    prog["night"].value = night
    if t < 1.83:
        u = t / 1.83
        outside()
        person(-1.34 + 0.54 * u, -1.02 + 1.64 * u, "man", "smile", "", sin(t * 10), 1)
        eye = camera(
            -2.39 + u * 2.5, 1.28 + 0.46 * u, 3.82 + 0.76 * u, -1.23 + 0.46 * u, 1.22, 0
        )
    elif t < 5.47:
        u = ease(1.83, 5.47)
        s = ease(2.64, 4.95)
        lounge(-0.28 - 0.31 * s)
        person(
            1.79 - 0.24 * ease(1.83, 2.67) - 0.31 * s,
            -0.01,
            "man",
            "doubt" if t < 4.79 else "smile",
            "push" if t > 2.35 else "",
            sin(t * 10) * (0.85 if t < 2.67 else 0.19),
        )
        if t < 4:
            eye = camera(
                2.1 - u * 3,
                1.81 + 0.46 * u,
                5.06 + 0.56 * u,
                0.99 - u * 0.69,
                1.12,
                -0.32,
            )
        else:
            eye = camera(
                -1.38 - u, 1.55, 2.81 - u * 0.46, -1.31 - 0.31 * s, 0.69, -0.43
            )
    elif t < 8.74:
        u = (t - 5.47) / 3.27
        lounge(-0.59)
        person(
            1.02 - 0.36 * u,
            0.02,
            "dad",
            "smile" if t < 7.17 else "doubt",
            "" if t < 7.17 else "shrug",
            0.22 * sin(8 * t),
        )
        person(-0.98 - 0.07 * u, 0.26, "girl", "smile", "", sin(7 * t) * 0.27, 1, 1.52)
        eye = camera(
            -1.08 + 2.3 * u, 1.43 + 0.65 * u, 6.65 - 0.79 * u, -0.04 + 0.06 * u, 1.08, 0
        )
    elif t < 11.68:
        u = (t - 8.74) / 2.94
        s = sum(ease(8.91 + 0.265 * j, 9.13 + 0.265 * j) for j in range(7)) / 7
        kitchen(0.67 - 1.05 * s)
        eye = camera(1.92 - 3.06 * u, 2.46 - u, 4.63 - 0.88 * u, -0.25, 1.23, -0.7)
    elif t < 15.22:
        u = (t - 11.68) / 3.54
        kitchen(-0.38)
        person(
            0.68,
            0.48,
            "dad",
            "shock" if t < 13.96 else "talk",
            "shock" if t < 13.96 else "phone",
        )
        eye = camera(
            -1.06 + 2.37 * u,
            1.51 + 0.28 * u,
            4.15 - 1.6 * u,
            0.38 + 0.3 * u,
            1.29 + 0.21 * u,
            0.34,
            46,
        )
    elif t < 21.23:
        lounge(-0.59)
        person(-0.88, 0.64, "dad", "doubt", "shrug" if 17.1 < t < 18.1 else "", 0, 1)
        person(
            0.79,
            0.47,
            "cop",
            "doubt" if t < 18.18 else "talk",
            "point" if t < 16.67 else "shrug" if t > 18.19 else "",
            0,
            -1,
        )
        if t < 18.15:
            u = ease(15.22, 18.15)
            eye = camera(2.75 - 3.56 * u, 2.31 - 0.57 * u, 5.48, -0.19, 1.13, 0.04)
        else:
            u = ease(18.15, 21.23)
            eye = camera(
                -0.34 + 1.85 * u,
                1.28 + 0.42 * u,
                4.13 - 1.11 * u,
                0.72,
                1.32 + 0.18 * u,
                0.46,
            )
    elif t < 23.22:
        u = (t - 21.23) / 1.99
        outside()
        car()
        person(
            -1.04 + 1.12 * u, -0.54 + 2.53 * u, "cop", "laugh", "laugh", sin(t * 10), 1
        )
        eye = camera(
            -2.1 + 2 * u,
            1.37 + 0.42 * u,
            4.37 + 2.84 * u,
            -0.6 + 1.03 * u,
            1.04,
            0.54 + u,
        )
    elif t < 25.45:
        u = ease(23.22, 25.45)
        room()
        door(-0.98)
        window(1.18)
        person(
            0.21,
            -1.12,
            "dad",
            "doubt",
            "point" if t < 24.43 else "lock",
            0,
            -1 if t < 24.43 else 1,
        )
        for x, at in [(-0.42, 23.56), (0.75, 24.49)]:
            box(x, 1.29, -1.39, 0.44, 0.14, 0.1, "2d2940")
            box(
                x - 0.15 + 0.31 * ease(at, at + 0.29),
                1.29,
                -1.31,
                0.29,
                0.08,
                0.09,
                "ffca63",
            )
        eye = camera(
            -1.74 + 3.71 * u,
            1.53 + 0.24 * u,
            1.94 + 0.63 * sin(u * pi),
            -0.32 + 1.17 * u,
            1.43,
            -1.35,
        )
    elif t < 28.34:
        u = (t - 25.45) / 2.89
        v = sum(ease(25.7 + j * 0.74, 26.15 + j * 0.74) for j in range(3)) / 3
        lounge(-0.59 - 0.51 * v)
        person(1.02, 0.42, "dad", "shock", "shock" if t > 26.59 else "point")
        eye = camera(-1.31 + 2.91 * u, 3.53 - 1.72 * u, 6.18 + 0.69 * u, 0.03, 1, -0.26)
    else:
        u = (t - 28.34) / 1.66
        bedroom(0.76 - 1.21 * ease(28.43, 29.68))
        eye = camera(
            1.53 - 2.58 * u,
            3.22 - 0.95 * u,
            5.39 - 2.21 * u,
            0.22 - 1.43 * u,
            0.97,
            0.41,
        )
    paint()
    im = Image.frombytes("RGB", (W, H), fb.read(components=3)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    d = ImageDraw.Draw(im)

    def caption(txt, y, n, c):
        while font(n).getlength(txt) > 650:
            n -= 1
        d.text(
            (360, y),
            txt,
            font=font(n),
            anchor="mm",
            fill=c,
            stroke_width=6,
            stroke_fill="#171324",
        )

    start, txt = next(k for k in reversed(caps) if t >= k[0])
    caption(
        txt,
        949,
        61 + int(4 * sin(pi * min(1, (t - start) * 6))),
        "#ffe070" if start in [2.59, 4, 4.72, 20.35, 29.26] else "white",
    )
    if 4 <= t < 5.47:
        y = 768
        d.line((208, y, 491, y), "#ffd04b", 9)
        d.polygon([(174, y), (224, y - 27), (224, y + 27)], "#ffd04b")
        caption("2,54 cm", 699, 44, "#fff3ac")
    if 8.74 <= t < 11.68:
        caption("DÍA " + str(min(7, 1 + int((t - 8.74) / 0.265))), 173, 54, "#ffda68")
    return im


if __name__ == "__main__":
    if sys.argv[-1] == "test":
        sheet = Image.new("RGB", (1080, 1280))
        for j, T in enumerate(
            [
                0.1,
                1.6,
                2,
                3.6,
                4.7,
                5.9,
                8,
                9,
                11,
                12.6,
                14.7,
                15.5,
                17.2,
                18.8,
                20.85,
                21.4,
                22.97,
                23.7,
                24.96,
                25.7,
                27.9,
                28.45,
                29,
                29.9,
            ]
        ):
            sheet.paste(
                frame(round(T * 30)).resize((180, 320)), (180 * (j % 6), 320 * (j // 6))
            )
        sheet.save(out / "planos.jpg", quality=94)
    else:
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-s",
            "720x1280",
            "-pix_fmt",
            "rgb24",
            "-r",
            "30",
            "-i",
            "-",
            "-i",
            sys.argv[1],
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            str(out / "Una-pulgada.mp4"),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
            for i in range(900):
                im = frame(i)
                if i in (55, 165, 263, 351, 457, 545, 637, 697, 764, 851):
                    before = last
                    cut = i
                if i >= 55 and i - cut < 4:
                    im = Image.blend(before, im, (i - cut + 1) / 5)
                p.stdin.write(im.tobytes())
                last = im
                if i % 90 == 0:
                    print(i, flush=True)
            p.stdin.close()
            if p.wait():
                raise RuntimeError("FFmpeg")
