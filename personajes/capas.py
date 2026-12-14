"""Ejecutar desde la raíz tras generar empleado.blend con repertorio.py."""

from pathlib import Path

source = Path("personajes/render_toon.py").read_text().split("args=['ffmpeg'")[0]
exec(
    source.replace(" s.frame_set(f)", "").replace(
        "fb.clear(.95,.97,1)", "fb.clear(0,0,0,0)"
    )
)
head = next(o for o in s.objects if "Cara paso" in o.name).parent
body = head.parent
for o in (head, body, body.parent):
    o.animation_data_clear()
    o.rotation_euler.y = 0
for f in range(1, 11):
    s.frame_set(f)
    for ob in s.objects:
        ancestors = []
        p = ob
        while p:
            ancestors.append(p)
            p = p.parent
        if ob.type in ("CURVE", "MESH") and (
            body not in ancestors
            or any("Brazo" in a.name for a in ancestors)
            or (head in ancestors) != (f != 10)
        ):
            ob.hide_render = True
        elif not ob.animation_data:
            ob.hide_render = False
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            f"{w}x{h}",
            "-i",
            "-",
            "-vf",
            "vflip",
            "-frames:v",
            "1",
            str(out / f"{f}.png"),
        ],
        input=draw(f),
        check=True,
    )
