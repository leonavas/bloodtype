#!/usr/bin/env python3
"""uv run --no-project --with pillow,fonttools,skia-pathops python docs/marca/gerar.py"""

import base64
import io
import subprocess
from pathlib import Path

import pathops
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.svgLib.path import parse_path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "icone"
LEFT = "M468 1021C468 1021 465 1017 460 1013C424 977 406 928 412 880C418 839 436 804 484 738C540 663 555 622 555 554C556 511 550 488 529 446C523 434 507 411 483 381C429 313 412 281 407 234C397 156 443 68 526 5C531 1 530 1 503 2C363 9 253 56 160 149C26 281 -26 466 20 640C27 666 31 679 45 713C94 838 221 956 352 1000C391 1013 468 1027 468 1021Z"
RIGHT = "M828 1022C894 1020 939 1000 976 956C1010 915 1019 879 1019 794C1020 460 1018 173 1016 160C1003 68 949 10 870 2C865 1 801 1 716 1L572 1L567 5C464 86 438 174 490 275C501 298 517 320 564 380C623 456 641 513 626 588C617 634 596 676 543 746C503 800 489 824 478 857C460 909 464 968 488 1010C494 1021 495 1022 498 1022C501 1023 797 1022 828 1022Z"
SHEETS = {
    "e": (
        ("#C4122C", LEFT),
        ("#EC1F3C", "M183 902C200 830 270 780 400 702C500 650 545 580 545 500C545 480 542 470 538 462L620 400V-10H-10V902Z"),
        ("#FF4258", "M46 715C60 650 120 610 200 588C300 550 340 550 400 515C460 480 480 440 480 405C480 385 476 372 470 362L620 300V-10H-10V715Z"),
        ("url(#f)", "M500 24C430 78 365 160 365 255C366 305 382 340 402 366L500 400Z"),
    ),
    "d": (
        ("#70081C", RIGHT),
        ("#9C0A2A", "M596 420C650 500 660 560 720 625C800 715 860 740 920 780C970 815 995 850 1010 893H1034V-10H400V420Z"),
        ("#FFF3EC", "M500 72H400V195L466 200C480 290 540 340 620 372C700 405 790 430 850 470L900 400Z"),
        ("#DC1F3A", "M500 72C465 140 475 200 530 255C600 320 720 380 800 435C900 500 1000 600 1018 720H1034V-10H500Z"),
    ),
}


def cut(d, shape):
    """The Qt SVG reader ignores clipPath, so each sheet is cut here."""
    a, b, pen = pathops.Path(), pathops.Path(), SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    parse_path(d, a.getPen(glyphSet=None))
    parse_path(shape, b.getPen(glyphSet=None))
    pathops.op(a, b, pathops.PathOp.INTERSECTION).draw(pen)
    return pen.getCommands()


def small():
    body = "".join(
        f'  <path fill="{c}" d="{d if d == shape else cut(d, shape)}"/>\n'
        for shape, sheets in ((LEFT, SHEETS["e"]), (RIGHT, SHEETS["d"]))
        for c, d in sheets
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 1024 1024">\n'
        '  <defs><linearGradient id="f" x1="0" y1="20" x2="0" y2="370" gradientUnits="userSpaceOnUse"><stop offset="0.3" stop-color="#C4122C"/><stop offset="1" stop-color="#C4122C" stop-opacity="0"/></linearGradient></defs>\n'
        f"{body}</svg>\n"
    )


def mono():
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 1024 1024"><path fill="#ffffff" d="{LEFT}"/><path fill="#ffffff" d="{RIGHT}"/></svg>\n'


def embed(im, size):
    buf = io.BytesIO()
    im.resize((size, size), Image.LANCZOS).save(buf, "PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}"><image width="{size}" height="{size}" href="data:image/png;base64,{data}"/></svg>\n'


def main():
    OUT.mkdir(exist_ok=True)
    im = Image.open(HERE / "papel/metades.png").convert("RGBA")
    flat = small()
    (OUT / "icone-pequeno.svg").write_text(flat)
    for size in (16, 24, 32):
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", OUT / f"icone-{size}.png"], input=flat.encode(), check=True)
    for size in (48, 64, 128, 256, 512):
        im.resize((size, size), Image.LANCZOS).save(OUT / f"icone-{size}.png", optimize=True)
    (ROOT / "assets/bloody-chat.svg").write_text(embed(im, 512))
    (ROOT / "plugin/assets/color.svg").write_text(flat)
    (ROOT / "plugin/assets/mono.svg").write_text(mono())


if __name__ == "__main__":
    main()
