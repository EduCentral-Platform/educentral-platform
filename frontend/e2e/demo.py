"""Create an offline walkthrough from EDU_SHOTS and the local HT-006 archive.

Run python frontend/e2e/demo.py <shots> <HT-006.zip> <output.html>.
Use only the synthetic captures produced by interface.py, roles.py and attendance.py.
"""

from argparse import ArgumentParser
from base64 import b64encode
from pathlib import Path
from zipfile import ZipFile

CAPTURES = [
    ("Ingreso", "login-1280.png", "login-360.png"),
    ("Administración de roles", "roles-1440.png", "roles-375.png"),
    ("Configuración académica", "catalog-1280.png", "catalog-360.png"),
    ("Asistencia", "1440.png", "375.png"),
    ("Calificaciones", "grades-1280.png", "grades-360.png"),
]
PROTOTYPES = [
    ("Cierre", "closed"),
    ("Boletín", "pdf"),
    ("Panel de rectoría", "rector"),
]


def uri(data, mime):
    if mime == "png" and not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Captura PNG inválida")
    return f"data:image/{mime};base64,{b64encode(data).decode('ascii')}"


def slide(title, origin, desktop, mobile):
    return f"""<section><p>{origin}</p><h2>{title}</h2>
    <picture><source media="(max-width: 600px)" srcset="{mobile}">
    <img src="{desktop}" alt="{title} · {origin}"></picture></section>"""


def build(shots, prototype):
    slides = []
    for title, desktop, mobile in CAPTURES:
        slides.append(
            slide(
                title,
                "Interfaz · API simulada",
                uri((shots / desktop).read_bytes(), "png"),
                uri((shots / mobile).read_bytes(), "png"),
            )
        )
    with ZipFile(prototype) as archive:
        for title, key in PROTOTYPES:
            images = []
            for prefix in ("SVG/Escritorio/D", "SVG/Movil/M"):
                path = next(
                    name for name in archive.namelist() if name.startswith(prefix + key + "_")
                )
                images.append(uri(archive.read(path), "svg+xml"))
            slides.append(slide(title, "Prototipo HT-006 · Sin integración", *images))
    return (
        """<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy"
content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>EduCentral · Recorrido de respaldo</title>
<style>
body{margin:auto;padding:0 4vw 6rem;max-width:1100px;font:1rem system-ui;color:#102544;background:#f2f6fa}
header{padding:1rem 0}section{margin:1rem auto 3rem;scroll-margin:1rem}
h1,h2{letter-spacing:-.03em;margin:.3rem 0 1rem}p{color:#224f92;margin:0}
img{display:block;width:100%;max-height:78vh;object-fit:contain;object-position:left top}
a{display:inline-block;padding:.65rem;color:#1647a6}nav{background:white;border-radius:.8rem}
</style><header><h1>EduCentral · Recorrido de respaldo</h1>
<p>Datos sintéticos. Las capturas y el prototipo son estáticos.</p></header><nav>"""
        + "".join(
            f'<a href="#paso{i}">{i}. {name}</a>'
            for i, (name, *_) in enumerate([*CAPTURES, *PROTOTYPES, ("Eddi",)], 1)
        )
        + "</nav>"
        + "".join(
            f'<div id="paso{i}">{content}<a href="#top">Volver al inicio</a></div>'
            for i, content in enumerate(slides, 1)
        )
        + """<section id="paso9"><p>Pendiente de integración</p><h2>Eddi</h2>
    La interfaz del asistente no está disponible en esta demo.
    En el ensayo integrado, consultar cómo registrar asistencia y verificar el alcance del manual.
    <a href="#top">Volver al inicio</a></section></html>"""
    )


if __name__ == "__main__":
    parser = ArgumentParser()
    for argument in ("shots", "prototype", "output"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    html = build(args.shots, args.prototype)
    with args.output.open("x", encoding="utf-8") as target:
        target.write(html)
