"""Writes the README's two hand-drawn pictures (docs/images/table and threshold .excalidraw).

1. table: the Subject Status table, written out by hand.
2. threshold: how a threshold is typed, split into its days, hours and minutes parts.

Text widths here are rough; the committed .excalidraw files have them measured with Excalifont
at export. To change a picture, open its .excalidraw file on https://excalidraw.com, edit it,
and export it as SVG ("Embed scene" off) over docs/images/<name>.svg. Re-running this script
overwrites edits made in Excalidraw. The sample names are made up.
"""

import json
import random
from pathlib import Path

IMAGES = Path(__file__).parent / "images"
random.seed(41)

INK = "#1e1e1e"
MUTED = "#495057"
RULE = "#adb5bd"
GREEN = "#2b8a3e"
AMBER = "#e67700"
RED = "#c92a2a"
BLUE = "#1971c2"
WHITE = "#ffffff"
CHAR = 0.55  # rough Excalifont glyph width (layout only)


def _base(kind, x, y, w, h, stroke=INK, fill="transparent", **kw):
    e = {
        "id": f"{kind}-{random.getrandbits(40):x}", "type": kind, "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": stroke, "backgroundColor": fill, "fillStyle": "solid", "strokeWidth": 1.5,
        "strokeStyle": "solid", "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None, "roundness": None,
        "seed": random.getrandbits(31), "version": 1, "versionNonce": random.getrandbits(31), "isDeleted": False,
        "boundElements": None, "updated": 1, "link": None, "locked": False,
    }
    e.update(kw)
    return e


def line(*pts, color=INK, width=1.5):
    x0, y0 = pts[0]
    rel = [[px - x0, py - y0] for px, py in pts]
    xs, ys = [p[0] for p in rel], [p[1] for p in rel]
    e = _base("line", x0, y0, max(xs) - min(xs), max(ys) - min(ys), color, strokeWidth=width, roundness={"type": 2})
    e.update(points=rel, lastCommittedPoint=None, startBinding=None, endBinding=None, startArrowhead=None, endArrowhead=None)
    return e


def text(x, y, s, size=18, color=INK, align="left"):
    w = len(s) * size * CHAR
    e = _base("text", x - (w / 2 if align == "center" else 0), y, w, size * 1.25, color)
    e.update(text=s, originalText=s, fontSize=size, fontFamily=5, textAlign=align, verticalAlign="top",
             containerId=None, lineHeight=1.25, autoResize=True)
    return [e]


def ctext(cx, y, s, size=18, color=INK):
    return text(cx, y, s, size, color, "center")


def dot(cx, cy, color, r=5):
    return [_base("ellipse", cx - r, cy - r, 2 * r, 2 * r, color, color, strokeWidth=1)]


def save(name, elements):
    scene = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": elements,
             "appState": {"viewBackgroundColor": WHITE, "gridSize": 20}, "files": {}}
    (IMAGES / f"{name}.excalidraw").write_text(json.dumps(scene, indent=1))


# 1. The table, by hand -----------------------------------------------------------------------

TINT = {GREEN: "#d3f9d8", AMBER: "#fff3bf", RED: "#ffe3e3"}


def rect(x, y, w, h, stroke=INK, fill="transparent", width=1.5, round_=True):
    return _base("rectangle", x, y, w, h, stroke, fill, strokeWidth=width, roundness={"type": 3} if round_ else None)


def tag(x, y, label, color, size=19):
    """The status tag as the table draws it: tinted pill, coloured border, dot."""
    w = len(label) * size * CHAR + 38
    return [rect(x, y, w, size + 14, color, TINT[color], width=1.2),
            *dot(x + 15, y + (size + 14) / 2, color, 5),
            *text(x + 26, y + 6, label, size, color)]


def table():
    el = []
    X, W = 20, 1380
    # the widget's title and download button
    el += text(X, 0, "Time Since Last Reported", 30)
    # download button: an arrow into a tray, drawn
    dx = X + W - 26
    el += [line((dx, 6), (dx, 30), width=2.5), line((dx - 9, 21), (dx, 31), (dx + 9, 21), width=2.5),
           line((dx - 14, 30), (dx - 14, 38), (dx + 14, 38), (dx + 14, 30), width=2.5)]

    cols = [("Subject", 22, True), ("Type", 190, True), ("Status", 345, True),
            ("Time Since Last Reported ↓", 525, False), ("Last Reported (UTC+03:00)", 815, True),
            ("Last Location", 1150, False)]
    rows = [("Kito", "Lion", "Silent", RED, "25d 2h 11m", "8 Nov 2026, 18:35", "-2.37001°, 37.32910°"),
            ("Collar 12", "Elephant", "Silent", RED, "6d 21h 34m", "26 Nov 2026, 22:30", "-2.37341°, 37.33333°"),
            ("Ranger 4", "ER Mobile", "Late", AMBER, "1d 18h 27m", "2 Dec 2026, 01:37", "-2.67907°, 37.72245°"),
            ("Naserian", "Elephant", "Reporting", GREEN, "9h 12m", "3 Dec 2026, 10:52", "-2.54941°, 37.53521°"),
            ("Truck 2", "Vehicle", "Reporting", GREEN, "47m", "3 Dec 2026, 19:17", "-2.39467°, 37.53741°")]
    top, head_h, row_h = 60, 58, 62
    bottom = top + head_h + row_h * len(rows)

    el.append(rect(X, top, W, bottom - top, INK, WHITE, width=2))
    el.append(rect(X + 3, top + 3, W - 6, head_h - 3, "transparent", "#f1f3f5", round_=False))
    el.append(line((X, top + head_h), (X + W, top + head_h), width=2))
    for i in range(1, len(rows)):
        y = top + head_h + i * row_h
        el.append(line((X + 12, y), (X + W - 12, y), color="#dee2e6", width=1))

    for name, cx, filt in cols:
        el += text(X + cx, top + 17, name, 20)
        if filt:
            el += text(X + cx + len(name) * 20 * CHAR + 14, top + 17, "≡", 20, MUTED)

    for i, (name, kind, status, color, since, when, where) in enumerate(rows):
        y = top + head_h + i * row_h
        el += text(X + 22, y + 18, name, 22)
        el += text(X + 190, y + 18, kind, 22, MUTED)
        el += tag(X + 345, y + 14, status, color)
        el += text(X + 525, y + 18, since, 22)
        el += text(X + 815, y + 18, when, 21, MUTED)
        el += text(X + 1150, y + 18, where, 19, MUTED)
    return el


# 2. A threshold, in its three parts ------------------------------------------------------------

def brace(x1, x2, y, color):
    """A hand-drawn bracket under a part, opening downwards to its label."""
    mid = (x1 + x2) / 2
    return [line((x1, y), (x1 + 6, y + 12), (mid - 8, y + 12), (mid, y + 22), (mid + 8, y + 12), (x2 - 6, y + 12), (x2, y),
                 color=color, width=2)]


def threshold():
    el = []
    el += ctext(560, 10, "type a threshold in up to three parts", 22, MUTED)

    # the example, written large, one part at a time
    parts = [(330, "1d", BLUE, "days", "a number, then d"),
             (560, "6h", GREEN, "hours", "a number, then h"),
             (790, "30m", AMBER, "minutes", "a number, then m")]
    for cx, part, color, unit, how in parts:
        el += ctext(cx, 60, part, 72, color)
        el += brace(cx - 70, cx + 70, 160, color)
        el += ctext(cx, 196, unit, 26, color)
        el += ctext(cx, 232, how, 17, MUTED)
    el += ctext(560, 280, "= 1 day, 6 hours and 30 minutes", 22)

    # the rules, in a line each
    rules = ["always in this order: days, then hours, then minutes",
             "each part at most once, and leave out any you don't need",
             "spaces are optional: 1d 6h 30m and 1d6h30m are the same"]
    for i, r in enumerate(rules):
        el += ctext(560, 340 + i * 32, r, 18, INK)

    # more examples, and some that won't work
    el += ctext(300, 460, "these work", 20, GREEN)
    for i, (typed, means) in enumerate([("3d", "3 days"), ("36h", "36 hours"), ("90m", "90 minutes"), ("2d 12h", "2 days 12 hours")]):
        el += text(180, 500 + i * 34, typed, 20, INK)
        el += text(290, 500 + i * 34, means, 18, MUTED)
    el += ctext(820, 460, "these don't", 20, RED)
    for i, (typed, why) in enumerate([("3 days", "write 3d"), ("1.5d", "write 1d 12h"), ("1h 1d", "days come first")]):
        y = 500 + i * 34
        el += text(700, y, typed, 20, INK)
        el.append(line((696, y + 14), (700 + len(typed) * 20 * CHAR + 6, y + 12), color=RED, width=2))
        el += text(820, y, why, 18, MUTED)
    return el


if __name__ == "__main__":
    IMAGES.mkdir(exist_ok=True)
    save("table", table())
    save("threshold", threshold())
    print("wrote", sorted(p.name for p in IMAGES.glob("*.excalidraw")))
