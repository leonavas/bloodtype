#!/usr/bin/env python3
"""Desenha toda a mídia do WhatsApp demo. Precisa de rsvg-convert, magick e ffmpeg."""

import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "media"
TMP = Path(tempfile.mkdtemp(prefix="bloody-demo-media-"))
META = {}


def run(*cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, capture_output=True, **kw).stdout


def svg(w, h, body, defs=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>'
            % (w, h, w, h, defs, body))


def grad(i, *stops, vertical=True):
    s = "".join('<stop offset="%s" stop-color="%s"/>' % st for st in stops)
    return '<linearGradient id="%s" x1="0" y1="0" x2="%d" y2="1">%s</linearGradient>' % (i, 0 if vertical else 1, s)


def png(name, text, w, h):
    src, dst = TMP / (name + ".svg"), TMP / (name + ".png")
    src.write_text(text)
    run("rsvg-convert", "-w", w, "-h", h, src, "-o", dst)
    return dst


def photo(name, text, w, h, grain=True, q=80):
    src = png(name, text, w, h)
    noise = ["-seed", "7", "-attenuate", "0.12", "+noise", "Gaussian"] if grain else []
    run("magick", src, "-background", "white", "-flatten", *noise, "-strip", "-quality", q, OUT / (name + ".jpg"))
    run("magick", src, "-background", "white", "-flatten", "-resize", "96x96", "-strip", "-quality", "70", OUT / (name + ".t.jpg"))
    META[name + ".jpg"] = {"mime": "image/jpeg", "w": w, "h": h}


SKIN = ["#f4d4bf", "#f1c9a5", "#e2b590", "#c58b62", "#a86f4a", "#7b4e34", "#5d3a27"]
HAIR = ["#1d1412", "#3a2416", "#6b4326", "#a8622e", "#d8a24a", "#8b8f98", "#7a2f2a"]


def face(bg, skin, hair, shirt, style, glasses=False, beard=False, earring=False):
    s, k = SKIN[skin], HAIR[hair]
    back = {
        "long": '<path d="M168 300c0-120 50-190 152-190s152 70 152 190v190c0 20-20 30-40 30H208c-20 0-40-10-40-30z" fill="%s"/>' % k,
        "bun": '<circle cx="320" cy="96" r="52" fill="%s"/>' % k,
        "afro": '<circle cx="320" cy="236" r="172" fill="%s"/>' % k,
    }.get(style, "")
    top = {
        "short": '<path d="M192 280c-10-110 50-166 130-166s140 56 126 166c-14-50-44-74-80-80-50 26-120 20-176 80z" fill="%s"/>' % k,
        "long": '<path d="M190 300c-6-120 50-178 130-178s136 58 130 178c-24-60-60-92-104-104-30 44-90 60-156 104z" fill="%s"/>' % k,
        "bun": '<path d="M192 276c0-104 54-152 128-152s128 48 128 152c-40-60-82-76-128-76s-88 16-128 76z" fill="%s"/>' % k,
        "afro": '<path d="M200 270c10-80 60-110 120-110s110 30 120 110c-40-40-80-52-120-52s-80 12-120 52z" fill="%s"/>' % k,
        "fringe": '<path d="M188 300c-10-126 52-184 132-184s142 58 132 184c-6-24-14-40-24-50H212c-10 10-18 26-24 50z" fill="%s"/>' % k,
        "bald": "",
    }[style]
    ink = "#2a2230"
    extra = ""
    if beard:
        extra += '<path d="M198 330c4 100 56 142 122 142s118-42 122-142c-20 40-50 50-122 50s-102-10-122-50z" fill="%s"/>' % k
    if glasses:
        extra += ('<g fill="#ffffff22" stroke="%s" stroke-width="9"><circle cx="264" cy="308" r="40"/><circle cx="376" cy="308" r="40"/>'
                  '<path d="M304 304q16-12 32 0" fill="none"/></g>' % ink)
    if earring:
        extra += '<circle cx="190" cy="356" r="9" fill="#f5c542"/><circle cx="450" cy="356" r="9" fill="#f5c542"/>'
    mouth = '<path d="M276 388q44 42 88 0" fill="none" stroke="%s" stroke-width="10" stroke-linecap="round"/>' % (ink if not beard else "#f3e4da")
    return svg(640, 640,
               '<rect width="640" height="640" fill="url(#b)"/><circle cx="520" cy="110" r="170" fill="#ffffff" opacity=".10"/>'
               + '<path d="M60 660c10-130 110-196 260-196s250 66 260 196z" fill="%s"/>' % shirt
               + back
               + '<rect x="272" y="400" width="96" height="120" rx="44" fill="%s"/>' % s
               + '<path d="M272 452q48 36 96 0v-30h-96z" fill="#000" opacity=".12"/>'
               + '<rect x="194" y="150" width="252" height="296" rx="126" fill="%s"/>' % s
               + '<circle cx="194" cy="318" r="26" fill="%s"/><circle cx="446" cy="318" r="26" fill="%s"/>' % (s, s)
               + '<circle cx="240" cy="362" r="24" fill="#e8705a" opacity=".22"/><circle cx="400" cy="362" r="24" fill="#e8705a" opacity=".22"/>'
               + (extra if beard else "") + top
               + '<circle cx="264" cy="310" r="15" fill="%s"/><circle cx="376" cy="310" r="15" fill="%s"/>' % (ink, ink)
               + '<circle cx="269" cy="305" r="5" fill="#fff"/><circle cx="381" cy="305" r="5" fill="#fff"/>'
               + '<path d="M240 266q24-16 48-2M352 264q24-14 48 2" fill="none" stroke="%s" stroke-width="9" stroke-linecap="round"/>' % (k if hair != 5 else ink)
               + mouth + ("" if beard else extra),
               grad("b", ("0", bg[0]), ("1", bg[1]), vertical=False))


PEOPLE = {
    "marina": (("#f59a5b", "#d8487a"), 2, 1, "#24344f", "long", True),
    "rafael": (("#4f7cf0", "#36c5b0"), 3, 0, "#f2efe6", "short", False, True),
    "helena": (("#ffd36e", "#f28b50"), 0, 5, "#6a4c93", "bun", True),
    "otavio": (("#6fbf73", "#2c7a5a"), 1, 5, "#33415c", "bald", True, True),
    "bia": (("#b388eb", "#5b5fc7"), 4, 0, "#ffb703", "afro", False, False, True),
    "caio": (("#8ecae6", "#2f6f9f"), 1, 4, "#c8553d", "fringe"),
    "dora": (("#f7a9a8", "#d1495b"), 5, 0, "#1d3557", "long", False, False, True),
    "enzo": (("#95d5b2", "#40916c"), 2, 2, "#3d405b", "short"),
    "livia": (("#ffafcc", "#a06cd5"), 0, 3, "#2a9d8f", "fringe", True),
    "nando": (("#e9c46a", "#e76f51"), 6, 0, "#264653", "bald", False, True),
    "paula": (("#a2d2ff", "#7371fc"), 3, 1, "#ef476f", "bun"),
    "tiago": (("#cbd5e1", "#475569"), 2, 1, "#0f766e", "short", True, True),
    "yara": (("#bde0a8", "#5a8f29"), 4, 0, "#fb8500", "long"),
    "igor": (("#ffd6a5", "#b56576"), 1, 6, "#355070", "short", False, True),
    "sofia": (("#c0fdff", "#4895ef"), 5, 0, "#f8edeb", "afro", True),
}


def mark(bg, shape):
    return svg(640, 640, '<rect width="640" height="640" fill="url(#b)"/>' + shape, grad("b", ("0", bg[0]), ("1", bg[1]), vertical=False))


MARKS = {
    "g_familia": (("#ff9f68", "#ff5d73"), '<path d="M320 150L520 320h-50v170H170V320h-50z" fill="#fff"/><path d="M320 440c-60-40-80-66-80-94a42 42 0 0 1 80-20 42 42 0 0 1 80 20c0 28-20 54-80 94z" fill="#ff5d73"/>'),
    "g_trilha": (("#2d6a4f", "#95d5b2"), '<path d="M60 500L240 210l90 140 60-90 190 240z" fill="#fff"/><path d="M240 210l-46 74 46 26 40-38z" fill="#2d6a4f"/><circle cx="470" cy="180" r="46" fill="#ffd166"/>'),
    "g_projeto": (("#3a0ca3", "#4cc9f0"), '<g fill="#fff"><rect x="150" y="170" width="150" height="300" rx="28"/><rect x="340" y="170" width="150" height="130" rx="28" opacity=".85"/><rect x="340" y="340" width="150" height="130" rx="28" opacity=".65"/></g>'),
    "b_padaria": (("#7f4f24", "#dda15e"), '<path d="M120 380c0-120 90-190 200-190s200 70 200 190c0 40-30 60-70 60H190c-40 0-70-20-70-60z" fill="#ffe8c2"/><g stroke="#b5762f" stroke-width="22" stroke-linecap="round"><path d="M230 260l30 70M310 240l30 80M400 250l24 70"/></g>'),
    "b_rota": (("#023e8a", "#00b4d8"), '<path d="M110 220h270v210H110z" fill="#fff"/><path d="M400 280h80l60 80v70H400z" fill="#fff" opacity=".9"/><circle cx="210" cy="440" r="44" fill="#023e8a" stroke="#fff" stroke-width="18"/><circle cx="450" cy="440" r="44" fill="#023e8a" stroke="#fff" stroke-width="18"/>'),
}


def scene_beach(w, h):
    return svg(w, h, '<rect width="%d" height="%d" fill="url(#s)"/><circle cx="%d" cy="%d" r="%d" fill="#fff3c4"/>' % (w, h, w * .66, h * .42, h * .075)
               + '<rect y="%d" width="%d" height="%d" fill="url(#w)"/>' % (h * .52, w, h * .3)
               + "".join('<rect x="%d" y="%d" width="%d" height="4" rx="2" fill="#ffe9b8" opacity=".5"/>' % (w * .66 - (90 - i * 9), h * .55 + i * 26, 180 - i * 18) for i in range(9))
               + '<path d="M0 %d Q%d %d %d %d T%d %d V%d H0z" fill="#e8c593"/>' % (h * .8, w * .25, h * .75, w * .5, h * .8, w, h * .78, h)
               + '<path d="M0 %d Q%d %d %d %d T%d %d" fill="none" stroke="#fff" stroke-width="10" opacity=".7"/>' % (h * .8, w * .25, h * .75, w * .5, h * .8, w, h * .78)
               + '<g transform="translate(%d %d)"><path d="M0 0q18-150 70-260" stroke="#4a2c1a" stroke-width="22" fill="none"/>' % (w * .14, h * .84)
               + '<g fill="#1f4d3a"><path d="M70-260q-90-60-160 10 90-30 160-10z"/><path d="M70-260q10-110 120-110-90 40-120 110z"/><path d="M70-260q110-40 170 50-80-50-170-50z"/><path d="M70-260q-40-100-130-90 90 20 130 90z"/></g></g>',
               grad("s", ("0", "#33245f"), (".5", "#d6587a"), ("1", "#ffc184")) + grad("w", ("0", "#f19a74"), ("1", "#2c3f73")))


def scene_mountain(w, h):
    rnd = random.Random(4)
    trees = "".join('<path d="M%d %d l-%d %d h%d z" fill="%s"/>' % (x, h * .72 + rnd.randint(-10, 60), s, s * 2.4, s * 2, rnd.choice(["#1b4332", "#2d6a4f", "#24523d"]))
                    for x, s in ((rnd.randint(0, w), rnd.randint(18, 44)) for _ in range(70)))
    return svg(w, h, '<rect width="%d" height="%d" fill="url(#s)"/>' % (w, h)
               + '<path d="M0 %d L%d %d L%d %d L%d %d L%d %d L%d %d V%d H0z" fill="#7d8fb3"/>' % (h * .55, w * .2, h * .3, w * .36, h * .46, w * .58, h * .18, w * .8, h * .44, w, h * .32, h)
               + '<path d="M%d %d l-%d %d 40-14 30 26 36-30 44 24z" fill="#fff" opacity=".9"/>' % (w * .58, h * .18, w * .055, h * .1)
               + '<path d="M0 %d Q%d %d %d %d T%d %d V%d H0z" fill="#4f7a5c"/>' % (h * .66, w * .3, h * .54, w * .6, h * .66, w, h * .6, h) + trees
               + '<path d="M%d %d q60-120-40-200 q-40-50 30-100" stroke="#d9c49a" stroke-width="34" fill="none" stroke-linecap="round"/>' % (w * .52, h),
               grad("s", ("0", "#5fa8d3"), ("1", "#e8f4ea")))


def scene_night(w, h):
    rnd = random.Random(9)
    out = '<rect width="%d" height="%d" fill="url(#s)"/><circle cx="%d" cy="%d" r="54" fill="#fdf3d0"/>' % (w, h, w * .8, h * .18)
    out += "".join('<circle cx="%d" cy="%d" r="%d" fill="#fff" opacity=".7"/>' % (rnd.randint(0, w), rnd.randint(0, int(h * .5)), rnd.randint(1, 3)) for _ in range(90))
    x = 0
    while x < w:
        bw, bh = rnd.randint(70, 150), rnd.randint(int(h * .25), int(h * .62))
        out += '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x, h - bh, bw, bh, rnd.choice(["#1b1f3a", "#232850", "#15182e"]))
        for wy in range(h - bh + 18, h - 20, 34):
            for wx in range(x + 12, x + bw - 18, 28):
                if rnd.random() < .45:
                    out += '<rect x="%d" y="%d" width="13" height="18" fill="%s"/>' % (wx, wy, rnd.choice(["#ffd27a", "#ffb35c", "#9ad1ff"]))
        x += bw + rnd.randint(0, 10)
    return svg(w, h, out, grad("s", ("0", "#0b1030"), ("1", "#5a3d7a")))


def scene_coffee(w, h):
    cx, cy = w * .5, h * .52
    return svg(w, h, '<rect width="%d" height="%d" fill="url(#s)"/>' % (w, h)
               + "".join('<path d="M0 %d q%d %d %d 0" stroke="#5b3a21" stroke-width="3" fill="none" opacity=".35"/>' % (y, w / 2, 20 if y % 80 else -20, w) for y in range(30, h, 46))
               + '<ellipse cx="%d" cy="%d" rx="330" ry="330" fill="#000" opacity=".18"/><circle cx="%d" cy="%d" r="310" fill="#f4efe6"/><circle cx="%d" cy="%d" r="250" fill="#e6ddcf"/>' % (cx + 18, cy + 26, cx, cy, cx, cy)
               + '<path d="M%d %d h90 a60 60 0 0 1 0 120 h-90" fill="none" stroke="#fff" stroke-width="34"/>' % (cx + 170, cy - 60)
               + '<circle cx="%d" cy="%d" r="195" fill="#fff"/><circle cx="%d" cy="%d" r="172" fill="#8a5430"/><circle cx="%d" cy="%d" r="172" fill="none" stroke="#6b3e20" stroke-width="10"/>' % ((cx, cy) * 3)
               + '<path d="M%d %d c-90-60-120-110-90-150 26-34 76-24 90 16 14-40 64-50 90-16 30 40 0 90-90 150z" fill="#f3dcbd"/>' % (cx, cy + 90)
               + '<path d="M%d %d v130" stroke="#8a5430" stroke-width="8" opacity=".5"/>' % (cx, cy - 40)
               + '<rect x="70" y="80" width="190" height="260" rx="14" fill="#264653" transform="rotate(-9 160 210)"/><rect x="100" y="120" width="130" height="16" rx="8" fill="#e9c46a" transform="rotate(-9 160 210)"/>',
               grad("s", ("0", "#a9744a"), ("1", "#7b4d2b"), vertical=False))


def scene_cake(w, h):
    cx = w / 2
    candles = "".join('<rect x="%d" y="%d" width="16" height="90" rx="6" fill="%s"/><path d="M%d %d q-18-26 0-54 q18 28 0 54z" fill="#ffd166"/>' % (cx + dx - 8, h * .30, c, cx + dx, h * .30 - 6)
                      for dx, c in ((-140, "#ef476f"), (-70, "#06d6a0"), (0, "#118ab2"), (70, "#ffd166"), (140, "#8338ec")))
    drip = "M%d %d" % (cx - 260, h * .44) + "".join(" q16 %d 32 0 t32 0" % d for d in (70, 110, 60, 90, 120, 70, 96, 60)) + " V%d H%d z" % (h * .42, cx - 260)
    return svg(w, h, '<rect width="%d" height="%d" fill="url(#s)"/><rect y="%d" width="%d" height="%d" fill="#7a4a6b"/>' % (w, h, h * .78, w, h * .22)
               + "".join('<circle cx="%d" cy="%d" r="%d" fill="#fff" opacity=".12"/>' % (x, y, r) for x, y, r in ((90, 120, 60), (w - 120, 200, 90), (w * .3, 90, 34), (w * .8, 70, 44)))
               + '<ellipse cx="%d" cy="%d" rx="330" ry="46" fill="#f8f1f4"/>' % (cx, h * .8)
               + '<rect x="%d" y="%d" width="520" height="%d" rx="24" fill="#fbe4c9"/><rect x="%d" y="%d" width="520" height="34" fill="#e8809c"/>' % (cx - 260, h * .42, h * .37, cx - 260, h * .6)
               + '<path d="%s" fill="#6b3a2e"/>' % drip + candles, grad("s", ("0", "#ffcad4"), ("1", "#b56b93")))


def scene_dog(w, h):
    cx, cy = w / 2, h * .5
    return svg(w, h, '<rect width="%d" height="%d" fill="url(#s)"/><rect y="%d" width="%d" height="%d" fill="#c58b5a"/>' % (w, h, h * .74, w, h * .26)
               + '<ellipse cx="%d" cy="%d" rx="250" ry="240" fill="#b9743c"/>' % (cx, h * .86)
               + '<ellipse cx="%d" cy="%d" rx="130" ry="150" fill="#f7e6cf"/>' % (cx, h * .9)
               + '<ellipse cx="%d" cy="%d" rx="210" ry="190" fill="#c9833f"/>' % (cx, cy)
               + '<path d="M%d %d q-120-20-130 150 q10 60 60 50 q50-60 70-200z" fill="#8a4f24"/><path d="M%d %d q120-20 130 150 q-10 60-60 50 q-50-60-70-200z" fill="#8a4f24"/>' % (cx - 130, cy - 130, cx + 130, cy - 130)
               + '<ellipse cx="%d" cy="%d" rx="110" ry="90" fill="#f7e6cf"/><ellipse cx="%d" cy="%d" rx="42" ry="30" fill="#2b1c14"/>' % (cx, cy + 80, cx, cy + 40)
               + '<circle cx="%d" cy="%d" r="24" fill="#2b1c14"/><circle cx="%d" cy="%d" r="24" fill="#2b1c14"/><circle cx="%d" cy="%d" r="8" fill="#fff"/><circle cx="%d" cy="%d" r="8" fill="#fff"/>' % (cx - 78, cy - 20, cx + 78, cy - 20, cx - 70, cy - 28, cx + 86, cy - 28)
               + '<path d="M%d %d q40 40 80 0 q0 90-40 90 t-40-90z" fill="#e86a7a"/><path d="M%d %d v26 q-50 40-90 4 M%d %d q50 40 90 4" stroke="#2b1c14" stroke-width="9" fill="none" stroke-linecap="round"/>' % (cx - 40, cy + 104, cx, cy + 68, cx, cy + 94)
               + '<path d="M%d %d q170 60 340 0 l-6 40 q-160 60-328 0z" fill="#e63946"/><circle cx="%d" cy="%d" r="28" fill="#ffd166"/>' % (cx - 170, cy + 160, cx, cy + 226),
               grad("s", ("0", "#cfe8ef"), ("1", "#8bb8c9")))


def scene_plants(w, h):
    rnd = random.Random(12)
    out = '<rect width="%d" height="%d" fill="#efe6d8"/><rect x="%d" y="%d" width="%d" height="%d" fill="#bfe0ea"/><rect x="%d" y="%d" width="14" height="%d" fill="#fff"/><rect y="%d" width="%d" height="%d" fill="#b98a5e"/>' % (
        w, h, w * .2, h * .08, w * .6, h * .45, w * .495, h * .08, h * .45, h * .74, w, h * .26)
    for i, (x, c) in enumerate(((w * .22, "#e07a5f"), (w * .5, "#3d405b"), (w * .78, "#f2cc8f"))):
        for _ in range(11):
            a, ln = rnd.uniform(-1.1, 1.1), rnd.randint(150, 330)
            ex, ey = x + math.sin(a) * ln, h * .7 - math.cos(a) * ln
            out += '<path d="M%d %d Q%d %d %d %d Q%d %d %d %dz" fill="%s"/>' % (x, h * .7, x + math.sin(a) * ln * .3 - 34, h * .7 - ln * .6, ex, ey, x + math.sin(a) * ln * .7 + 34, h * .7 - ln * .3, x, h * .7, rnd.choice(["#2d6a4f", "#40916c", "#52b788", "#1b4332"]))
        out += '<path d="M%d %d h150 l-20 170 h-110z" fill="%s"/>' % (x - 75, h * .68, c)
    return svg(w, h, out)


def scene_board(w, h):
    notes = ["#ffd166", "#06d6a0", "#ef476f", "#73c2fb", "#ffd166", "#c8b6ff"]
    out = '<rect width="%d" height="%d" fill="#d8d3c8"/><rect x="50" y="50" width="%d" height="%d" rx="18" fill="#fbfbf8" stroke="#8d99ae" stroke-width="16"/>' % (w, h, w - 100, h - 100)
    for i in range(6):
        x, y = 110 + (i % 3) * (w - 260) / 3, 130 + (i // 3) * (h - 220) / 2
        out += '<g transform="rotate(%d %d %d)"><rect x="%d" y="%d" width="210" height="190" fill="%s"/>' % ((i * 37 % 9) - 4, x + 105, y + 95, x, y, notes[i])
        out += "".join('<rect x="%d" y="%d" width="%d" height="12" rx="6" fill="#1d2433" opacity=".6"/>' % (x + 24, y + 36 + k * 32, 160 - (k * 47 + i * 13) % 80) for k in range(4)) + "</g>"
    return svg(w, h, out + '<path d="M%d %d q120-90 260 0" fill="none" stroke="#1d2433" stroke-width="7" stroke-dasharray="16 12"/>' % (w * .36, h * .48))


def scene_map(w, h):
    rnd = random.Random(3)
    out = '<rect width="%d" height="%d" fill="#e9ecdf"/><path d="M0 %d q%d -60 %d 20 t%d -30 V%d H0z" fill="#a9d3e8"/><rect x="60" y="50" width="150" height="110" rx="14" fill="#bfe0b4"/>' % (w, h, h * .78, w * .3, w * .6, w * .5, h)
    for i in range(7):
        out += '<path d="M%d 0 L%d %d" stroke="#fff" stroke-width="%d"/>' % (i * 100 + 20, i * 100 + rnd.randint(-40, 60), h, rnd.choice([8, 12, 18]))
        out += '<path d="M0 %d L%d %d" stroke="#fff" stroke-width="%d"/>' % (i * 70 + 10, w, i * 70 + rnd.randint(-20, 30), rnd.choice([8, 12]))
    return svg(w, h, out + '<path d="M%d %d c-50-60-60-80-60-110a60 60 0 0 1 120 0c0 30-10 50-60 110z" fill="#e63946"/><circle cx="%d" cy="%d" r="22" fill="#fff"/>' % (w / 2, h / 2 + 30, w / 2, h / 2 - 80))


def wave_of(path):
    raw = run("ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "8000", "-")
    n = len(raw) // 2
    peaks = []
    for i in range(64):
        a, b = i * n // 64 * 2, (i + 1) * n // 64 * 2
        seg = raw[a:b]
        peaks.append(max((abs(int.from_bytes(seg[j:j + 2], "little", signed=True)) for j in range(0, len(seg) - 1, 2)), default=0))
    top = max(peaks) or 1
    return [round(p * 100 / top) for p in peaks]


def voice(name, secs, base, seed):
    rnd = random.Random(seed)
    gates, t = [], 0.15
    while t < secs - 0.3:
        d = rnd.uniform(0.09, 0.34)
        gates.append("%.2f*between(t,%.2f,%.2f)*sin(PI*(t-%.2f)/%.2f)" % (rnd.uniform(.35, 1), t, t + d, t, d))
        t += d + rnd.choice([.04, .06, .1, .1, .38])
    env = "+".join(gates)
    f = "%d+22*sin(5*t)+14*sin(13*t)" % base
    expr = "(%s)*0.32*(sin(2*PI*(%s)*t)+0.55*sin(4*PI*(%s)*t)+0.35*sin(6*PI*(%s)*t)+0.2*sin(2*PI*1150*t))" % (env, base, base, base)
    dst = OUT / (name + ".ogg")
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc='%s':s=24000:d=%s" % (expr, secs), "-af", "vibrato=f=5:d=0.4,lowpass=f=3400",
        "-c:a", "libopus", "-b:a", "20k", "-application", "voip", "-fflags", "+bitexact", dst)
    META[name + ".ogg"] = {"mime": "audio/ogg; codecs=opus", "secs": secs, "wave": wave_of(dst)}


def music():
    chords = [(220, 277, 330), (196, 247, 294), (175, 220, 262), (196, 247, 330)]
    parts = []
    for i, c in enumerate(chords * 2):
        for k, hz in enumerate(c):
            s = i * 1.5 + k * .25
            parts.append("between(t,%.2f,%.2f)*exp(-2.2*(t-%.2f))*sin(2*PI*%d*t)" % (s, s + 1.4, s, hz * 2))
    dst = OUT / "musica.mp3"
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc='0.22*(%s)':s=32000:d=12" % "+".join(parts), "-b:a", "48k", "-map_metadata", "-1", dst)
    META["musica.mp3"] = {"mime": "audio/mpeg", "secs": 12}


def video(name, w, h, secs, frame, fps=15, audio=False, crf=30):
    d = TMP / name
    d.mkdir()
    for i in range(int(secs * fps)):
        (d / ("%04d.svg" % i)).write_text(frame(i / fps, secs, w, h))
        run("rsvg-convert", d / ("%04d.svg" % i), "-o", d / ("%04d.png" % i))
    sound = ["-f", "lavfi", "-i", "sine=f=330:d=%s,tremolo=f=3:d=0.7,volume=0.25" % secs, "-c:a", "aac", "-b:a", "48k"] if audio else ["-an"]
    head = ["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", d / "%04d.png"]
    run(*head, *sound, "-c:v", "libx264", "-crf", crf, "-preset", "veryslow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-map_metadata", "-1", "-shortest", OUT / (name + ".mp4"))
    mid = d / ("%04d.png" % int(secs * fps / 2))
    run("magick", mid, "-strip", "-quality", "82", OUT / (name + ".f.jpg"))
    run("magick", mid, "-resize", "96x96", "-strip", "-quality", "70", OUT / (name + ".t.jpg"))
    META[name + ".mp4"] = {"mime": "video/mp4", "w": w, "h": h, "secs": secs}


def f_waves(t, d, w, h):
    p = t / d
    out = '<rect width="%d" height="%d" fill="url(#s)"/><circle cx="%d" cy="%d" r="44" fill="#fff0bd"/>' % (w, h, w * (.2 + .6 * p), h * (.42 - .22 * math.sin(math.pi * p)))
    for k, c in enumerate(("#3f7cac", "#2f6690", "#16425b")):
        pts = " ".join("L%d %d" % (x, h * (.58 + .13 * k) + 16 * math.sin(x / 70 + t * (2 + k) + k)) for x in range(0, w + 20, 20))
        out += '<path d="M0 %d %s V%d H0z" fill="%s"/>' % (h, pts, h, c)
    bx = w * (.1 + .75 * p)
    return svg(w, h, out + '<g transform="translate(%d %d) rotate(%.1f)"><path d="M-50 0h100l-20 30h-60z" fill="#e63946"/><path d="M0-6v-90l56 84z" fill="#fff"/></g>' % (bx, h * .58 + 10 * math.sin(t * 3), 5 * math.sin(t * 2.4)),
               grad("s", ("0", "#ffb385"), ("1", "#ffe8d6")))


def f_ptv(t, d, w, h):
    base = face(("#ffd36e", "#f28b50"), 4, 0, "#ffb703", "afro", False, False, True)
    body = base.split("</defs>", 1)[1].rsplit("</svg>", 1)[0]
    defs = base.split("<defs>", 1)[1].split("</defs>", 1)[0]
    s = w / 640
    return svg(w, h, '<g transform="scale(%.3f)"><g transform="translate(%.1f %.1f) rotate(%.2f 320 400) translate(-45 -45) scale(1.14)">%s</g></g>' % (s, -14 + 10 * math.sin(t * 2), -10 + 8 * math.sin(t * 5), 3 * math.sin(t * 2.6), body), defs)


def f_gif(t, d, w, h):
    a = 2 * math.pi * t / d
    out = '<rect width="%d" height="%d" fill="#2b2d42"/>' % (w, h)
    for i in range(12):
        b = a + i * math.pi / 6
        out += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="hsl(%d 90%% 62%%)"/>' % (w / 2 + math.cos(b) * h * .32, h / 2 + math.sin(b * 2) * h * .2, 13 + 6 * math.sin(b), i * 30)
    return svg(w, h, out)


def sticker(name, body, frames=None):
    if not frames:
        run("magick", "-background", "none", png(name, svg(512, 512, body), 512, 512), "-strip", "-quality", "82", OUT / (name + ".webp"))
        META[name + ".webp"] = {"mime": "image/webp", "w": 512, "h": 512}
        return
    files = [png("%s%02d" % (name, i), svg(512, 512, body(i / frames)), 512, 512) for i in range(frames)]
    run("magick", "-background", "none", "-delay", "8", "-dispose", "background", *files, "-loop", "0", "-strip", "-quality", "70", OUT / (name + ".webp"))
    META[name + ".webp"] = {"mime": "image/webp", "w": 512, "h": 512, "animated": True}


def blob(color, eyes, mouth, extra="", dy=0, sx=1.0):
    return ('<g transform="translate(256 %.1f) scale(%.3f %.3f)"><path d="M0-190c120 0 190 90 190 200S120 200 0 200-190 120-190 10-120-190 0-190z" fill="%s" stroke="#fff" stroke-width="18"/>%s%s</g>%s'
            % (266 + dy, sx, 2 - sx, color, eyes, mouth, extra))


EYES = '<circle cx="-62" cy="-20" r="20" fill="#2a2230"/><circle cx="62" cy="-20" r="20" fill="#2a2230"/><circle cx="-55" cy="-28" r="7" fill="#fff"/><circle cx="69" cy="-28" r="7" fill="#fff"/>'
HAPPY = '<path d="M-60 46q60 70 120 0z" fill="#2a2230"/><circle cx="-108" cy="40" r="22" fill="#fff" opacity=".35"/><circle cx="108" cy="40" r="22" fill="#fff" opacity=".35"/>'
HEART = '<path d="M%d %d c-46-34-62-56-62-78a32 32 0 0 1 62-14 32 32 0 0 1 62 14c0 22-16 44-62 78z" fill="#ef476f" stroke="#fff" stroke-width="10"/>'


def document():
    lines = ["Roteiro da viagem", "", "Dia 1: chegada e centro historico", "Dia 2: trilha do mirante", "Dia 3: praia e feira de artesanato", "", "Documento inventado para demonstracao."]
    pages = []
    for title in ("", "Hospedagem", "Contas"):
        rows = lines if not title else [title, "", "Conteudo de exemplo."]
        pages.append("BT /F1 18 Tf 72 760 Td 26 TL " + " ".join("(%s) Tj T*" % r for r in rows) + " ET")
    objs = ["<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join("%d 0 R" % (4 + 2 * i) for i in range(len(pages))), len(pages)),
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, body in enumerate(pages):
        objs.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>" % (5 + 2 * i))
        objs.append("<< /Length %d >>\nstream\n%s\nendstream" % (len(body), body))
    out, offs = "%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += "%d 0 obj\n%s\nendobj\n" % (i, o)
    x = len(out)
    out += "xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + "".join("%010d 00000 n \n" % o for o in offs)
    out += "trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
    (OUT / "roteiro.pdf").write_text(out)
    META["roteiro.pdf"] = {"mime": "application/pdf", "pages": 3}
    page = '<rect width="480" height="270" fill="#fff"/><rect x="40" y="36" width="230" height="22" rx="6" fill="#33415c"/>' + "".join('<rect x="40" y="%d" width="%d" height="11" rx="5" fill="#c4ccd8"/>' % (84 + i * 26, 380 - (i * 71) % 150) for i in range(7))
    src = png("roteiro", svg(480, 270, page), 480, 270)
    run("magick", src, "-strip", "-quality", "75", OUT / "roteiro.t.jpg")


def main():
    OUT.mkdir(exist_ok=True)
    for p in OUT.iterdir():
        if p.is_file():
            p.unlink()
    for name, look in PEOPLE.items():
        photo("p_" + name, face(*look), 640, 640, grain=False, q=78)
    for name, (bg, shape) in MARKS.items():
        photo(name, mark(bg, shape), 640, 640, grain=False, q=78)
    L, P = (1280, 960), (960, 1280)
    for name, scene, size in (("praia", scene_beach, L), ("montanha", scene_mountain, L), ("cidade", scene_night, P), ("cafe", scene_coffee, L),
                              ("bolo", scene_cake, P), ("cachorro", scene_dog, P), ("plantas", scene_plants, L), ("quadro", scene_board, L)):
        photo(name, scene(*size), *size, q=62)
    photo("mapa", scene_map(600, 400), 600, 400, grain=False)
    video("barco", 640, 360, 6, f_waves, audio=True)
    video("recado", 400, 400, 4, f_ptv, audio=True)
    video("danca", 320, 240, 2, f_gif, fps=20)
    voice("voz1", 7, 170, 1)
    voice("voz2", 23, 120, 2)
    voice("voz3", 3, 210, 3)
    music()
    sticker("s_feliz", blob("#ffd166", EYES, HAPPY))
    sticker("s_amor", blob("#ff8fab", EYES, HAPPY, HEART % (390, 170) + HEART % (120, 140)))
    sticker("s_sono", blob("#90a8ed", '<g stroke="#2a2230" stroke-width="12" fill="none" stroke-linecap="round"><path d="M-86-16q24 22 48 0M38-16q24 22 48 0"/></g>', '<circle cy="60" r="20" fill="#2a2230"/>',
                           '<g fill="#fff" stroke="#4a5fb0" stroke-width="6"><path d="M370 60h70l-50 60h54v20h-90l54-62h-38z"/><path d="M440 10h44l-30 38h32v14h-58l34-40h-22z"/></g>'))
    sticker("s_pulo", lambda p: blob("#06d6a0", EYES, HAPPY, "", -46 * abs(math.sin(math.pi * p * 2)), 1.0 + .07 * math.cos(math.pi * p * 4)), 12)
    sticker("s_tchau", lambda p: blob("#c8b6ff", EYES, HAPPY, '<g transform="rotate(%.1f 420 330)"><rect x="396" y="170" width="52" height="160" rx="26" fill="#c8b6ff" stroke="#fff" stroke-width="14"/><circle cx="422" cy="150" r="44" fill="#c8b6ff" stroke="#fff" stroke-width="14"/></g>' % (24 * math.sin(2 * math.pi * p))), 12)
    document()
    (OUT / "gastos.csv").write_text("item,valor\nhospedagem,840.00\ngasolina,212.50\nmercado,318.90\n")
    META["gastos.csv"] = {"mime": "text/csv"}
    (OUT / "meta.json").write_text(json.dumps(META, indent=1, sort_keys=True))
    print("%d arquivos, %.2f MB" % (len(list(OUT.iterdir())), sum(p.stat().st_size for p in OUT.iterdir() if p.is_file()) / 1e6))


if __name__ == "__main__":
    sys.exit(main())
