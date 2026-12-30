#!/usr/bin/env python3
"""Desenha a mídia do elenco `dexter`. Precisa de rsvg-convert e magick."""

import json
import math
import random
import shutil

import gen_media as g

g.OUT = g.HERE / "media/dexter"

FLAT = '<path d="M284 402h72" stroke="{c}" stroke-width="11" stroke-linecap="round"/>'
SMIRK = '<path d="M280 398q44 24 84-12" fill="none" stroke="{c}" stroke-width="11" stroke-linecap="round"/>'
FROWN = '<path d="M280 410q40-26 80 0" fill="none" stroke="{c}" stroke-width="11" stroke-linecap="round"/>'
STUBBLE = '<path d="M196 344c6 74 58 102 124 102s118-28 124-102c-20 26-60 22-124 22s-104 4-124-22z" fill="{h}" opacity=".26"/>'
GOATEE = '<path d="M262 404c0-44 24-50 58-50s58 6 58 50c0 34-22 52-58 52s-58-18-58-52z" fill="{h}"/><path d="M288 396q32 22 64 0" fill="none" stroke="#f3e4da" stroke-width="9" stroke-linecap="round"/>'
HAT = '<path d="M212 214c-4-96 34-130 108-130s112 34 108 130z" fill="#e9dcc0"/><path d="M211 186h218v34H211z" fill="#8a1a14"/><path d="M130 226c40-24 340-24 380 0-30 30-350 30-380 0z" fill="#f4ead2"/>'
ANGRY = '<path d="M234 258l58 20M406 258l-58 20" stroke="{c}" stroke-width="13" stroke-linecap="round"/>'
FLOWERS = '<g fill="#ffd9a0" opacity=".9"><circle cx="170" cy="560" r="20"/><circle cx="470" cy="556" r="22"/><circle cx="240" cy="606" r="16"/><circle cx="410" cy="612" r="16"/></g>'
HENLEY = '<path d="M320 516v90" stroke="#00000055" stroke-width="8"/><circle cx="320" cy="540" r="6" fill="#efe6d2"/><circle cx="320" cy="574" r="6" fill="#efe6d2"/>'
LAPELS = '<path d="M262 486l58 90 58-90 40 20-98 150-98-150z" fill="#f7ece4"/>'
SMILE = "M276 388q44 42 88 0"

PEOPLE = {
    "dexter": ((("#ff5a4f", "#7a0508"), 1, 3, "#66703f", "short"), SMIRK, STUBBLE + HENLEY),
    "deb": ((("#f7bd6c", "#c8442b"), 1, 2, "#2c2624", "long"), FLAT, ""),
    "rita": ((("#ffe0bd", "#e58a6a"), 0, 4, "#fff6ea", "long"), None, ""),
    "astor": ((("#f2a0ae", "#a8324f"), 0, 4, "#ffcf5c", "fringe"), SMIRK, ""),
    "cody": ((("#c3d69b", "#5d8040"), 0, 2, "#e2543c", "short"), None, ""),
    "angel": ((("#f0b04a", "#9a4a18"), 3, 0, "#c23b2e", "short"), "", GOATEE + HAT + FLOWERS),
    "laguerta": ((("#d2606a", "#5a1020"), 3, 0, "#2b1a1a", "long", False, False, True), SMIRK, LAPELS),
    "masuka": ((("#a9d0bd", "#2f6a58"), 2, 0, "#f2e2b8", "bald", True), None, FLOWERS.replace("#ffd9a0", "#c8442b")),
    "doakes": ((("#d8a48a", "#8a3a2a"), 6, 0, "#141010", "bald"), "", GOATEE.replace("M288 396q32 22 64 0", "M288 404q32-14 64 0") + ANGRY),
    "quinn": ((("#dcbd9f", "#80543a"), 1, 1, "#ede4d6", "short"), SMIRK, STUBBLE),
    "camilla": ((("#ead2c0", "#b0705a"), 0, 5, "#8a2a3a", "bun", True), None, ""),
    "harry": ((("#cfc4b0", "#6a5a4a"), 1, 5, "#4a4238", "short"), FLAT, '<path d="M470 540l12 24 26 4-19 18 5 26-24-12-24 12 5-26-19-18 26-4z" fill="#f2c35a"/>'),
    "brian": ((("#f2f6f2", "#8fb3a8"), 1, 1, "#3b2a28", "short"), SMIRK, ""),
    "lila": ((("#e0202a", "#2a0508"), 0, 0, "#140a0a", "long"), SMIRK, ""),
    "arthur": ((("#e4dac4", "#8a7650"), 0, 5, "#a8967a", "bald", True), FLAT, ""),
}

DROP = '<path transform="translate({x} {y}) scale({s})" d="M0-100C34-46 62-14 62 26a62 62 0 0 1-124 0C-62-14-34-46 0-100z" fill="{c}"/>'


def drop(x, y, s, c="#d31113"):
    return DROP.format(x=x, y=y, s=s, c=c)


MARKS = {
    "g_family": (("#ff7a5c", "#b3101a"), '<path d="M320 140L530 320h-54v180H164V320h-54z" fill="#fff3ec"/>' + drop(320, 396, 1.0)),
    "g_build": (("#f0b04a", "#8a4a1a"), '<path d="M320 150L520 320h-50v170H170V320h-50z" fill="#fff3ec"/><path d="M250 330h140v50h-46v100h-48V380h-46z" fill="#6c0306"/>'),
    "b_donut": (("#ffd9b0", "#e07a4a"), '<circle cx="320" cy="320" r="190" fill="#c9803c"/><path d="M320 146c100 0 178 76 178 172 0 40-30 26-46 58s-50 22-70 50-60 0-90 14-50-24-84-34-28-46-46-68-20-20-20-48c0-88 78-144 178-144z" fill="#e8405a"/><circle cx="320" cy="320" r="62" fill="#f0a878"/>'
                '<g stroke="#fff3ec" stroke-width="13" stroke-linecap="round"><path d="M220 240l18 20M300 190h26M410 236l-16 20M440 320v26M236 380l24-10M388 410l18-18"/></g>'),
    "b_marine": (("#8a2a20", "#2a0a0a"), '<circle cx="320" cy="320" r="190" fill="#f3e4d2"/><circle cx="320" cy="320" r="150" fill="none" stroke="#cdb49a" stroke-width="10"/><circle cx="320" cy="320" r="110" fill="none" stroke="#cdb49a" stroke-width="10"/><circle cx="320" cy="320" r="70" fill="#5a1512"/><path d="M500 380l80 130h-130l-30-60z" fill="#f3e4d2"/>'),
    "t_metro": (("#b3101a", "#3a0508"), '<path d="M320 110l170 60v150c0 110-76 176-170 216-94-40-170-106-170-216V170z" fill="#f2c35a"/><path d="M320 156l128 46v118c0 84-56 134-128 168-72-34-128-84-128-168V202z" fill="#5a0a0c"/>' + drop(320, 330, 1.15, "#ff4a42")),
    "t_bowl": (("#f0b04a", "#b04a18"), '<circle cx="320" cy="330" r="190" fill="#7a0a10"/><circle cx="270" cy="250" r="60" fill="#fff" opacity=".12"/><g fill="#1d0506"><circle cx="300" cy="250" r="22"/><circle cx="366" cy="240" r="22"/><circle cx="344" cy="306" r="24"/></g>' + drop(320, 430, .5, "#ff5a4f")),
    "u_case": (("#5a2a24", "#1d0c0c"), '<path d="M140 200h130l40 44h190v220H140z" fill="#e8c48a"/><path d="M140 280h360v184H140z" fill="#f6dcae"/>' + drop(320, 378, .55)),
    "u_dispatch": (("#4a1a1a", "#160808"), '<path d="M210 420V320a110 110 0 0 1 220 0v100z" fill="#ff3b34"/><path d="M170 420h300v56H170z" fill="#f3e4d2"/><g stroke="#ffb0a0" stroke-width="20" stroke-linecap="round"><path d="M320 120v50M160 180l36 36M480 180l-36 36"/></g>'),
}


def portrait(look, mouth, extra):
    hair = g.HAIR[look[2]]
    s = g.face(*look)
    old = next(p for p in s.split("<path") if SMILE in p)
    if mouth is not None:
        s = s.replace("<path" + old.split("/>")[0] + "/>", mouth.format(c="#2a2230"))
    return s.replace("</svg>", extra.format(h=hair, c="#120a08") + "</svg>")


def scene_boat(w, h):
    rnd = random.Random(5)
    sea = h * .62
    out = '<rect width="%d" height="%d" fill="url(#s)"/><circle cx="%d" cy="%d" r="%d" fill="#ffd9b8"/>' % (w, h, w * .7, h * .28, h * .11)
    x = 0
    while x < w:
        bw, bh = rnd.randint(40, 100), rnd.randint(int(h * .06), int(h * .26))
        out += '<rect x="%d" y="%d" width="%d" height="%d" fill="#2a0a10"/>' % (x, sea - bh, bw, bh)
        for wy in range(int(sea - bh + 12), int(sea - 12), 22):
            for wx in range(x + 8, x + bw - 10, 18):
                if rnd.random() < .4:
                    out += '<rect x="%d" y="%d" width="8" height="10" fill="#ffb36a"/>' % (wx, wy)
        x += bw + rnd.randint(0, 6)
    out += '<rect y="%d" width="%d" height="%d" fill="url(#w)"/>' % (sea, w, h - sea)
    for i in range(16):
        ww = 210 - i * 9
        out += '<rect x="%d" y="%d" width="%d" height="6" rx="3" fill="#ffc9a0" opacity=".55"/>' % (w * .7 - ww / 2 + 20 * math.sin(i * 1.7), sea + 12 + i * 21, ww)
    out += ('<g transform="translate(%d %d)"><path d="M-330 0h620c10 0 16 10 8 20l-70 90h-480c-40 0-70-50-78-110z" fill="#fff3ec"/><path d="M-322 34h588l-14 18h-566z" fill="#d31113"/>'
            '<path d="M-120 0l40-110h210l70 110z" fill="#f6e2d4"/><path d="M-62-90h80v70h-108zM40-90h80l44 70H40z" fill="#4a1216"/><path d="M-90-110h230v-16H-90z" fill="#d9c0b0"/>'
            '<text x="-250" y="90" font-family="Unbounded" font-weight="600" font-size="38" fill="#4a0a0c">Slice of Life</text></g>' % (w * .42, h * .74))
    return g.svg(w, h, out + '<path d="M0 %d q%d -26 %d 0 t%d 0 V%d H0z" fill="#2a060c" opacity=".7"/>' % (h * .86, w / 8, w / 4, w / 4 * 3, h),
                 g.grad("s", ("0", "#3a0a1a"), (".6", "#b3282a"), ("1", "#ff9a5c")) + g.grad("w", ("0", "#8a2226"), ("1", "#23060c")))


def spatter(rnd, cx, cy, n, reach):
    out = ""
    for _ in range(n):
        a, d = rnd.uniform(-.9, .5), reach * rnd.random() ** .7
        r = max(3, 26 * (1 - d / reach) * rnd.uniform(.4, 1.1))
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        out += '<ellipse cx="%.0f" cy="%.0f" rx="%.1f" ry="%.1f" transform="rotate(%.0f %.0f %.0f)" fill="%s"/>' % (x, y, r * 1.7, r, math.degrees(a), x, y, rnd.choice(["#d31113", "#b00c10", "#e8262a"]))
    return out


def scene_spatter(w, h):
    rnd = random.Random(11)
    out = '<rect width="%d" height="%d" fill="#e9e0d6"/><rect x="40" y="40" width="%d" height="%d" rx="10" fill="#fffaf5"/>' % (w, h, w - 80, h - 80)
    out += "".join('<path d="M%d 40v%d" stroke="#e8d8cc" stroke-width="2"/>' % (x, h - 80) for x in range(120, w - 40, 80)) + "".join('<path d="M40 %dh%d" stroke="#e8d8cc" stroke-width="2"/>' % (y, w - 80) for y in range(120, h - 40, 80))
    ox, oy = w * .16, h * .62
    out += spatter(rnd, ox, oy, 150, w * .74)
    for a in (-.62, -.3, .02, .3):
        out += '<path d="M%d %d L%d %d" stroke="#2a0a0a" stroke-width="4" stroke-dasharray="14 9"/>' % (ox, oy, ox + math.cos(a) * w * .7, oy + math.sin(a) * w * .7)
    out += '<circle cx="%d" cy="%d" r="22" fill="none" stroke="#2a0a0a" stroke-width="6"/>' % (ox, oy)
    tags = "".join('<g transform="translate(%d %d)"><path d="M-34 40L0-40 34 40z" fill="#f2c35a" stroke="#2a0a0a" stroke-width="5"/><text y="28" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="40" fill="#2a0a0a">%d</text></g>' % (x, y, n)
                   for n, x, y in ((1, w * .3, h * .8), (2, w * .58, h * .8), (3, w * .84, h * .72)))
    return g.svg(w, h, out + tags + '<g font-family="DejaVu Sans" font-weight="700" fill="#7a0a0c"><text x="%d" y="130" font-size="54">27°</text><text x="%d" y="182" font-size="30">one blow, left-handed</text></g>' % (w * .52, w * .52))


def scene_slides(w, h):
    out = '<rect width="%d" height="%d" fill="url(#s)"/><rect x="120" y="150" width="%d" height="%d" rx="26" fill="#4a2414"/><rect x="156" y="186" width="%d" height="%d" rx="12" fill="#1d0c08"/>' % (w, h, w - 240, h - 300, w - 312, h - 372)
    n = 17
    step = (w - 360) / n
    for i in range(n):
        x = 180 + i * step
        out += '<g transform="skewX(-6) translate(%d 0)"><rect x="%d" y="210" width="%d" height="%d" rx="4" fill="#ffe9dc" opacity=".88"/><circle cx="%d" cy="%d" r="%d" fill="#c40d12"/></g>' % (h * .05, x, step * .62, h - 430, x + step * .31, h * .47 + 12 * math.sin(i * 2.1), step * .24)
    return g.svg(w, h, out, g.grad("s", ("0", "#8a5a3a"), ("1", "#4a2a1a")))


def scene_donuts(w, h):
    out = '<rect width="%d" height="%d" fill="#b3282a"/><rect x="110" y="110" width="%d" height="%d" rx="20" fill="#fff3ec"/>' % (w, h, w - 220, h - 220)
    glaze = ["#e8405a", "#6a2a18", "#fff0d8", "#d31113", "#f2b366", "#e58aa0"]
    k = 0
    for r in range(3):
        for c in range(4):
            k += 1
            x, y = 110 + (w - 220) * (c + .5) / 4, 110 + (h - 220) * (r + .5) / 3
            if k in (6, 11):
                out += '<circle cx="%d" cy="%d" r="92" fill="#ecd8c8"/>' % (x, y) + "".join('<circle cx="%d" cy="%d" r="%d" fill="#c9803c"/>' % (x + dx, y + dy, q) for dx, dy, q in ((-30, 10, 6), (22, -18, 5), (8, 34, 7)))
                continue
            out += '<circle cx="%d" cy="%d" r="104" fill="#c9803c"/><circle cx="%d" cy="%d" r="88" fill="%s"/><circle cx="%d" cy="%d" r="34" fill="#fff3ec"/>' % (x, y, x, y - 3, glaze[k % 6], x, y)
    return g.svg(w, h, out)


def main():
    shutil.rmtree(g.OUT, ignore_errors=True)
    g.OUT.mkdir(parents=True)
    for name, (look, mouth, extra) in PEOPLE.items():
        g.photo("p_" + name, portrait(look, mouth, extra), 512, 512, grain=False, q=80)
    for name, (bg, shape) in MARKS.items():
        g.photo(name, g.mark(bg, shape), 512, 512, grain=False, q=80)
    for name, scene in (("boat", scene_boat), ("spatter", scene_spatter), ("slides", scene_slides), ("donuts", scene_donuts)):
        g.photo(name, scene(1280, 800), 1280, 800, grain=False, q=80)
    (g.OUT / "meta.json").write_text(json.dumps({"dexter/" + k: v for k, v in g.META.items()}, indent=1, sort_keys=True))
    shutil.rmtree(g.TMP)


if __name__ == "__main__":
    main()
