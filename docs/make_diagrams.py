"""Writes the README's Excalidraw diagrams (docs/*.excalidraw).

Open a .excalidraw file on https://excalidraw.com to edit it; then export it as SVG
(docs/<name>.svg, "Embed scene" off, background on) so the README picks it up.
Re-running this script overwrites hand edits, so edit either here or in Excalidraw.
"""

import json
import random
from pathlib import Path

DOCS = Path(__file__).parent
random.seed(7)

# Excalidraw's own palette: (stroke, fill)
GREEN = ("#2f9e44", "#b2f2bb")
AMBER = ("#f08c00", "#ffec99")
RED = ("#e03131", "#ffc9c9")
BLUE = ("#1971c2", "#a5d8ff")
VIOLET = ("#6741d9", "#d0bfff")
GREY = ("#868e96", "#e9ecef")
INK = "#1e1e1e"


def _base(kind: str, x: float, y: float, w: float, h: float, stroke: str = INK, fill: str = "transparent") -> dict:
    return {
        "id": f"{kind}-{random.getrandbits(40):x}",
        "type": kind,
        "x": x,
        "y": y,
        "width": w,
        "height": h,
        "angle": 0,
        "strokeColor": stroke,
        "backgroundColor": fill,
        "fillStyle": "solid",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": {"type": 3} if kind == "rectangle" else None,
        "seed": random.getrandbits(31),
        "version": 1,
        "versionNonce": random.getrandbits(31),
        "isDeleted": False,
        "boundElements": None,
        "updated": 1,
        "link": None,
        "locked": False,
    }


def box(x, y, w, h, colors=GREY, dashed=False):
    e = _base("rectangle", x, y, w, h, colors[0], colors[1])
    if dashed:
        e["strokeStyle"] = "dashed"
    return e


def _text_line(x, y, s, size, color, align, width):
    e = _base("text", x, y, width, size * 1.25, color)
    e.update(
        text=s,
        originalText=s,
        fontSize=size,
        fontFamily=2,  # Helvetica: renders the same on GitHub as in Excalidraw
        textAlign=align,
        verticalAlign="top",
        containerId=None,
        lineHeight=1.25,
        baseline=round(size * 0.9),
    )
    return e


def text(x, y, s, size=20, color=INK):
    """Left-aligned text; one element per line, which every Excalidraw renderer places the same."""
    return [
        _text_line(x, y + i * size * 1.3, line, size, color, "left", len(line) * size * 0.55)
        for i, line in enumerate(s.split("\n"))
    ]


def centered(cx, y, s, size=20, color=INK):
    out = []
    for i, line in enumerate(s.split("\n")):
        w = len(line) * size * 0.55
        out.append(_text_line(cx - w / 2, y + i * size * 1.3, line, size, color, "center", w))
    return out


def arrow(x1, y1, x2, y2, color=INK, dashed=False, head="arrow"):
    e = _base("arrow", x1, y1, abs(x2 - x1), abs(y2 - y1), color)
    e.update(
        points=[[0, 0], [x2 - x1, y2 - y1]],
        lastCommittedPoint=None,
        startBinding=None,
        endBinding=None,
        startArrowhead=None,
        endArrowhead=head,
        roundness={"type": 2},
    )
    if dashed:
        e["strokeStyle"] = "dashed"
    return e


def line(x1, y1, x2, y2, color=INK, dashed=False, width=2):
    e = arrow(x1, y1, x2, y2, color, dashed, head=None)
    e["type"] = "line"
    e["strokeWidth"] = width
    e["id"] = e["id"].replace("arrow", "line")
    return e


def dot(cx, cy, colors, r=11):
    return _base("ellipse", cx - r, cy - r, 2 * r, 2 * r, colors[0], colors[0])


def save(name: str, elements: list) -> None:
    scene = {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None},
        "files": {},
    }
    (DOCS / f"{name}.excalidraw").write_text(json.dumps(scene, indent=1))


# 1. How it works: form -> EarthRanger -> status -> table + files
def how_it_works() -> list:
    el = []
    cols = [(20, "You choose", VIOLET), (330, "EarthRanger", BLUE), (640, "The workflow works out", AMBER)]
    bodies = [
        "Data source\nTime range + timezone\nSubject group\nThresholds: amber, red\nFile formats",
        "Active subjects in the group:\n· name, type\n· time of last location\n· last location (lat, lon)",
        "Time since = now − last location\nStatus: Reporting / Late / Silent\nIn the time range? (else left out)",
    ]
    for (x, title, colors), body in zip(cols, bodies):
        el.append(box(x, 60, 280, 190, colors))
        el += centered(x + 140, 75, title, 22, colors[0])
        el += text(x + 20, 120, body, 17)
    el.append(arrow(305, 155, 325, 155))
    el.append(arrow(615, 155, 635, 155))
    el.append(box(980, 30, 300, 110, GREEN))
    el += centered(1130, 45, "Dashboard", 22, GREEN[0])
    el += centered(1130, 82, "Table: Time Since Last Reported\nlongest silence first", 18)
    el.append(box(980, 170, 300, 110, GREEN))
    el += centered(1130, 185, "Files tab", 22, GREEN[0])
    el += centered(1130, 222, "CSV and/or Parquet\nsame subjects as the table", 18)
    el.append(arrow(925, 130, 975, 90))
    el.append(arrow(925, 180, 975, 220))
    el += centered(650, 285, "One call to EarthRanger's subjects API per run: no observations are downloaded.", 18, GREY[0])
    return el


# 2. Status rule: bands along "time since last location"
def status_rule() -> list:
    el = []
    x0, x1, x2, x3, y = 40, 360, 680, 1080, 70
    bands = [(x0, x1, GREEN, "Reporting", "e.g. 5h 41m"), (x1, x2, AMBER, "Late", "e.g. 1d 19h 9m"), (x2, x3, RED, "Silent", "e.g. 25d 2h 11m")]
    for a, b, colors, name, eg in bands:
        el.append(box(a, y, b - a, 90, colors))
        el += centered((a + b) / 2, y + 15, name, 26, colors[0])
        el += centered((a + b) / 2, y + 55, eg, 18)
    el.append(arrow(x0, 200, x3 + 30, 200))
    el += text(x3 - 260, 210, "time since last location →", 18, GREY[0])
    for x, label in [(x0, "0"), (x1, "amber after\n(default 1d)"), (x2, "red after\n(default 3d)")]:
        el.append(line(x, 185, x, 215))
        el += centered(x, 225, label, 18)
    el += centered((x0 + x3) / 2, 20, "Every subject starts green; it turns amber, then red, the longer it goes without a location", 18, GREY[0])
    el += centered((x0 + x3) / 2, 290, "Measured from when the workflow runs. Thresholds are set per run as d / h / m, e.g. 1d 6h 30m.", 18, GREY[0])
    return el


# 3. Time range: who is listed
def time_range() -> list:
    el = []
    ax_y, since, until, now = 70, 380, 820, 1010
    el.append(box(since, ax_y - 40, until - since, 330, GREY, dashed=True))
    el += centered((since + until) / 2, ax_y - 30, "time range", 18, GREY[0])
    el.append(arrow(200, ax_y, now + 60, ax_y))
    el += centered(since, ax_y + 8, "since", 18)
    el += centered(until, ax_y + 8, "until", 18)
    el.append(line(now, ax_y - 6, now, ax_y + 300, BLUE[0], dashed=True))
    el += centered(now, ax_y - 48, "now\n(run)", 18, BLUE[0])
    rows = [
        ("Collar A", 600, GREEN, "listed", "last location inside the range"),
        ("Phone B", 920, GREEN, "listed", "last location after 'until' still counts"),
        ("Collar C", 270, RED, "left out", "last location before 'since'"),
        ("Tag D", None, RED, "left out", "never reported"),
    ]
    for i, (name, x, colors, verdict, why) in enumerate(rows):
        y = ax_y + 80 + i * 60
        el += text(20, y - 12, name, 18)
        el.append(line(150, y, now + 40, y, GREY[1], width=1))
        if x is not None:
            el.append(dot(x, y, colors))
        el += text(now + 80, y - 22, verdict, 18, colors[0])
        el += text(now + 80, y + 2, why, 17, GREY[0])
    el += centered(640, ax_y + 330, "Only subjects with a location on or after 'since' are listed, in the table and in the files.", 18, GREY[0])
    return el


if __name__ == "__main__":
    save("how-it-works", how_it_works())
    save("status-rule", status_rule())
    save("time-range", time_range())
    print("wrote", sorted(p.name for p in DOCS.glob("*.excalidraw")))
