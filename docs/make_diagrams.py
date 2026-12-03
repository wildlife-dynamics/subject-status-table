"""Writes the README's Excalidraw drawings (docs/images/*.excalidraw).

The style follows the Event Attachments README: Excalifont, pastel step circles, sketched UI,
violet hand-written notes. To change a drawing, either edit this script and re-run it (it
overwrites the .excalidraw files), or open the .excalidraw file on https://excalidraw.com,
edit it there, and export it as SVG with "Embed scene" off over docs/images/<name>.svg.
The sample names in the dashboard drawing are made up.
"""

import json
import random
from pathlib import Path

IMAGES = Path(__file__).parent / "images"
LOGOS = IMAGES / "logos.json"  # EarthRanger and Ecoscope logos as Excalidraw files
random.seed(23)

INK = "#1e1e1e"
MUTED = "#495057"
GREY = "#868e96"
NOTE = "#6741d9"  # hand-written notes
WHITE = "#ffffff"
GREEN = ("#2b8a3e", "#d3f9d8")
AMBER = ("#e67700", "#fff3bf")
RED = ("#c92a2a", "#ffe3e3")
BLUE = ("#1971c2", "#d0ebff")
MINT, PAPER, CREAM = "#e6f6f4", "#f1f3f5", "#fff9db"  # step circles
CHAR = 0.6  # Excalifont glyph width as a share of font size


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


def rect(x, y, w, h, stroke=INK, fill=WHITE, width=1.5, round_=True, dashed=False):
    return _base("rectangle", x, y, w, h, stroke, fill, strokeWidth=width,
                 roundness={"type": 3} if round_ else None, strokeStyle="dashed" if dashed else "solid")


def ellipse(cx, cy, w, h, stroke=INK, fill="transparent", width=1.5):
    return _base("ellipse", cx - w / 2, cy - h / 2, w, h, stroke, fill, strokeWidth=width)


def _path(kind, pts, color, width, dashed, head):
    x0, y0 = pts[0]
    rel = [[px - x0, py - y0] for px, py in pts]
    xs, ys = [p[0] for p in rel], [p[1] for p in rel]
    e = _base(kind, x0, y0, max(xs) - min(xs), max(ys) - min(ys), color, strokeWidth=width,
              strokeStyle="dashed" if dashed else "solid", roundness={"type": 2})
    e.update(points=rel, lastCommittedPoint=None, startBinding=None, endBinding=None,
             startArrowhead=None, endArrowhead=head)
    return e


def line(*pts, color=INK, width=1.5, dashed=False):
    return _path("line", list(pts), color, width, dashed, None)


def arrow(*pts, color=INK, width=2.5, dashed=False):
    return _path("arrow", list(pts), color, width, dashed, "arrow")


def note_arrow(*pts):
    return arrow(*pts, color=NOTE, width=1.5)


def text(x, y, s, size=16, color=INK, align="left"):
    """One element per line, so every Excalidraw renderer places multi-line text the same."""
    out = []
    for i, ln in enumerate(s.split("\n")):
        w = len(ln) * size * CHAR
        e = _base("text", x - (w / 2 if align == "center" else w if align == "right" else 0),
                  y + i * size * 1.3, w, size * 1.25, color)
        e.update(text=ln, originalText=ln, fontSize=size, fontFamily=5, textAlign=align, verticalAlign="top",
                 containerId=None, lineHeight=1.25, autoResize=True)
        out.append(e)
    return out


def ctext(cx, y, s, size=16, color=INK):
    return text(cx, y, s, size, color, "center")


def image(file_id, x, y, w, h):
    return _base("image", x, y, w, h, "transparent", fileId=file_id, status="saved", scale=[1, 1], crop=None)


# --- little drawings ----------------------------------------------------------------------

def collar(cx, cy, color=INK):
    return [ellipse(cx, cy, 52, 24, color, width=3), rect(cx - 9, cy + 7, 18, 14, color, WHITE),
            line((cx + 6, cy + 9), (cx + 18, cy - 12), color=color)]


def phone(cx, cy, color=INK):
    return [rect(cx - 13, cy - 22, 26, 44, color, WHITE), rect(cx - 9, cy - 17, 18, 27, color, BLUE[1], width=1),
            line((cx - 4, cy + 15), (cx + 4, cy + 15), color=color)]


def radio(cx, cy, color=INK):
    return [rect(cx - 12, cy - 16, 24, 38, color, WHITE), line((cx - 6, cy - 16), (cx - 6, cy - 36), color=color, width=2.5),
            *[line((cx - 6, cy - 6 + k * 7), (cx + 6, cy - 6 + k * 7), color=color, width=1) for k in range(3)]]


def pin(cx, cy, color=RED[0]):
    return [ellipse(cx, cy - 10, 20, 20, color, color), line((cx - 8, cy - 5), (cx, cy + 10), (cx + 8, cy - 5), color=color, width=2),
            ellipse(cx, cy - 10, 7, 7, WHITE, WHITE, width=1)]


def clock(cx, cy, r=22, color=INK):
    return [ellipse(cx, cy, 2 * r, 2 * r, color, WHITE), line((cx, cy), (cx, cy - r * 0.62), color=color, width=2),
            line((cx, cy), (cx + r * 0.48, cy + r * 0.2), color=color, width=2)]


def tag(x, y, label, colors, size=14):
    """The status tag as the table shows it: tinted pill, coloured border, dot."""
    w = len(label) * size * CHAR + 34
    return [rect(x, y, w, size + 12, colors[0], colors[1], width=1), ellipse(x + 12, y + (size + 12) / 2, 7, 7, colors[0], colors[0], width=1),
            *text(x + 21, y + 5, label, size, colors[0])], w


def file_icon(x, y, label, colors=GREEN, w=62, h=66):
    return [rect(x, y, w, h, INK, WHITE, round_=False), line((x + w - 16, y), (x + w, y + 16)),
            rect(x + 5, y + h - 28, w - 10, 18, colors[0], colors[1], width=1), *ctext(x + w / 2, y + h - 27, label, 12, colors[0])]


def toggle(x, y, on=True):
    return [rect(x, y, 34, 18, GREY, GREEN[1] if on else WHITE, width=1), ellipse(x + (25 if on else 9), y + 9, 13, 13, INK, WHITE, width=1)]


def check(cx, cy):
    return [line((cx - 9, cy), (cx - 2, cy + 8), (cx + 11, cy - 9), color=GREEN[0], width=3)]


def cross(cx, cy):
    return [line((cx - 8, cy - 8), (cx + 8, cy + 8), color=RED[0], width=3), line((cx + 8, cy - 8), (cx - 8, cy + 8), color=RED[0], width=3)]


def save(name, elements, files=None):
    scene = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": elements,
             "appState": {"viewBackgroundColor": WHITE, "gridSize": 20}, "files": files or {}}
    (IMAGES / f"{name}.excalidraw").write_text(json.dumps(scene, indent=1))


# --- 1. How it works: three steps --------------------------------------------------------

def how_it_works():
    el = []
    cy = 290
    for cx, fill in [(240, MINT), (720, PAPER), (1200, CREAM)]:
        el.append(ellipse(cx, cy, 380, 330, "transparent", fill))
    el.append(image("earthranger", 130, 78, 220, 58))
    el.append(image("ecoscope", 624, 80, 192, 56))
    el += ctext(1200, 88, "Results", 24)

    # 1. subjects in EarthRanger, each with its latest location
    for k in range(3):
        x, y = 92 + k * 12, 172 + k * 14
        el.append(rect(x, y, 252, 66, INK, WHITE))
    x, y = 116, 200
    el += collar(x + 34, y + 26)
    el += text(x + 72, y + 10, "Kito · Lion", 15)
    el += text(x + 72, y + 34, "last seen 8 Nov, 18:35", 12, MUTED)
    el += pin(400, 226)
    for dx, icon in [(150, collar), (225, phone), (300, radio)]:
        el += icon(dx, 330)
    el += ctext(240, 480, "1 · Subjects and their last location", 17)
    el += ctext(240, 506, "every active subject in the group, with the time\nand place of its latest location", 15, MUTED)

    # 2. what you choose in Ecoscope
    el.append(rect(585, 165, 270, 230, INK, WHITE))
    rows = [("Subject group", "Lions  ▾", WHITE), ("Time range", "last 90 days", WHITE),
            ("Amber after", "1d", AMBER[1]), ("Red after", "3d", RED[1])]
    for i, (label, value, fill) in enumerate(rows):
        y = 185 + i * 40
        el += text(603, y + 3, label, 15)
        el.append(rect(733, y, 104, 26, GREY, fill, width=1))
        el += text(741, y + 4, value, 14, MUTED)
    el += text(603, 348, "CSV", 15)
    el += toggle(643, 349)
    el += text(703, 348, "Parquet", 15)
    el += toggle(773, 349)
    el += ctext(720, 480, "2 · Choose the group and thresholds", 17)
    el += ctext(720, 506, "how far back to look, and how long a silence\nturns a subject amber, then red", 15, MUTED)

    # 3. results: the table and the files
    el.append(rect(1080, 165, 240, 150, INK, WHITE))
    for i, (colors, label) in enumerate([(RED, "Silent"), (RED, "Silent"), (AMBER, "Late"), (GREEN, "Reporting")]):
        y = 182 + i * 32
        el.append(rect(1096, y + 8, 56, 8, GREY, "#ced4da", width=1))
        shapes, _ = tag(1165, y, label, colors, 12)
        el += shapes
        el.append(rect(1262, y + 8, 42, 8, GREY, "#ced4da", width=1))
    el += ctext(1200, 322, "dashboard", 13, MUTED)
    el += file_icon(1128, 350, "CSV")
    el += file_icon(1218, 350, "Parquet")
    el += ctext(1200, 422, "Files tab", 13, MUTED)
    el += ctext(1200, 480, "3 · See who has gone quiet", 17)
    el += ctext(1200, 506, "a table, longest silence first, and the\nsame rows as CSV or Parquet", 15, MUTED)

    el += [arrow((440, 290), (520, 290)), arrow((920, 290), (1000, 290))]
    files = json.loads(LOGOS.read_text())
    return el, files


# --- 2. The dashboard, annotated ---------------------------------------------------------

def dashboard():
    el = []
    el += text(30, 0, "The dashboard", 30)
    X, Y, W = 30, 190, 1180
    el.append(rect(X, Y, W, 360, INK, WHITE, width=2))
    for k, c in enumerate(["#ff6b6b", "#fcc419", "#51cf66"]):
        el.append(ellipse(X + 18 + k * 18, Y + 16, 11, 11, INK, c, width=1))
    el.append(line((X, Y + 32), (X + W, Y + 32)))
    el += text(X + 80, Y + 8, "Time Since Last Reported", 15, MUTED)

    cols = {"name": 24, "type": 170, "status": 320, "since": 470, "when": 720, "where": 960}
    heads = [("Subject", "name", True), ("Type", "type", True), ("Status", "status", True),
             ("Time Since Last Reported ↓", "since", False), ("Last Reported (UTC+03:00)", "when", True),
             ("Last Location", "where", False)]
    hy = Y + 50
    el.append(rect(X + 12, hy, W - 24, 40, GREY, PAPER, width=1))
    for name, key, filt in heads:
        el += text(X + cols[key], hy + 11, name, 14)
        if filt:
            el += text(X + cols[key] + len(name) * 14 * CHAR + 10, hy + 11, "≡", 14, MUTED)
    el += text(X + W - 44, hy + 8, "⤓", 18)

    rows = [("Kito", "Lion", RED, "Silent", "25d 2h 11m", "8 Nov 2026, 18:35", "-2.37001°, 37.32910°"),
            ("Naserian", "Elephant", RED, "Silent", "13d 0h 9m", "20 Nov 2026, 19:55", "-2.54941°, 37.53521°"),
            ("Collar 12", "Elephant", RED, "Silent", "6d 21h 34m", "26 Nov 2026, 22:30", "-2.37341°, 37.33333°"),
            ("Ranger 4", "ER Mobile", AMBER, "Late", "1d 18h 27m", "2 Dec 2026, 01:37", "-2.67907°, 37.72245°"),
            ("Truck 2", "Vehicle", GREEN, "Reporting", "4h 58m", "3 Dec 2026, 15:06", "-2.39467°, 37.53741°")]
    for i, (name, kind, colors, status_, since, when, where) in enumerate(rows):
        y = hy + 52 + i * 46
        el.append(line((X + 12, y + 36), (X + W - 12, y + 36), color="#dee2e6", width=1))
        el += text(X + cols["name"], y + 8, name, 15)
        el += text(X + cols["type"], y + 8, kind, 15)
        shapes, _ = tag(X + cols["status"], y + 4, status_, colors)
        el += shapes
        el += text(X + cols["since"], y + 8, since, 15)
        el += text(X + cols["when"], y + 8, when, 15)
        el += text(X + cols["where"], y + 8, where, 14)

    # notes above the table, each pointing straight down at what it explains
    above = [
        (X + 20, "click a header to sort, ≡ to filter,\ndrag a header to move a column", (X + cols["type"] + 60, hy - 4)),
        (X + 400, "longest silence first:\nsorted by the real duration", (X + cols["since"] + 110, hy - 4)),
        (X + 700, "dates in the time range's\ntimezone, named in the header", (X + cols["when"] + 120, hy - 4)),
        (X + 960, "download the\ntable as CSV", (X + W - 36, hy - 4)),
    ]
    for nx, s_, (ax, ay) in above:
        el += text(nx, 70, s_, 17, NOTE)
        el.append(note_arrow((ax, 128), (ax, ay)))
    # and one below, pointing up at the status tags
    el += text(X + cols["status"] - 60, Y + 380, "Reporting · Late · Silent, from your amber and red thresholds", 17, NOTE)
    el.append(note_arrow((X + cols["status"] + 40, Y + 374), (X + cols["status"] + 40, hy + 52 + 4 * 46 + 34)))
    return el, {}


# --- 3. The status bands -----------------------------------------------------------------

def status():
    el = []
    el += text(40, 10, "How the status is decided", 30)
    x0, x1, x2, x3, top = 150, 450, 750, 1090, 80
    el += clock(70, 175, 30)
    el += ctext(70, 218, "last\nlocation", 15, MUTED)
    for a, b, colors, label, eg in [(x0, x1, GREEN, "Reporting", "5h 41m"), (x1, x2, AMBER, "Late", "1d 19h 9m"), (x2, x3, RED, "Silent", "25d 2h 11m")]:
        el.append(rect(a + 4, top, b - a - 8, 110, colors[0], colors[1]))
        shapes, w = tag((a + b) / 2 - 50, top + 22, label, colors, 16)
        el += shapes
        el += ctext((a + b) / 2, top + 68, eg, 18)
    el += [arrow((x0 - 25, 230), (x3 + 30, 230))]
    el += text(x3 - 230, 242, "time since last location", 15, MUTED)
    for x, label in [(x1, "amber after\n(default 1d)"), (x2, "red after\n(default 3d)")]:
        el.append(line((x, top - 12), (x, 244), dashed=True))
        el += ctext(x, 252, label, 15)
    el += text(x3 + 50, top + 4, "you set both per run:\n1d, 36h, 90m or 1d 6h 30m", 17, NOTE)
    el.append(note_arrow((x3 + 44, top + 40), (x2 + 20, top - 6)))
    el += text(x3 + 50, 200, "measured from when the\nworkflow runs, not from\nthe end of the time range", 17, NOTE)
    el.append(note_arrow((x3 + 44, 214), (x3 + 10, 228)))
    return el, {}


# --- 4. Setting the thresholds (the form section, annotated) ------------------------------

def thresholds():
    el = []
    el += text(40, 10, "Setting the thresholds", 30)
    X, Y, W = 40, 75, 560
    el.append(rect(X, Y, W, 330, INK, WHITE, width=2))
    el += text(X + 22, Y + 18, "Thresholds", 20)
    el += text(X + 22, Y + 50, "Every subject starts green. It turns amber, then red,\nafter this long without a location.", 14, MUTED)
    fields = [
        ("Turn amber when no location for more than *", "1d 6h 30m", "Use numbers with d, h or m, e.g. 1d 6h 30m, 36h or 90m"),
        ("Turn red when no location for more than *", "3d", "Use numbers with d, h or m, e.g. 3d or 2d 12h. Must be longer than amber."),
    ]
    for i, (label, value, hint) in enumerate(fields):
        y = Y + 110 + i * 105
        el += text(X + 22, y, label, 15)
        el.append(rect(X + 22, y + 26, W - 44, 34, GREY, WHITE, width=1))
        el += text(X + 34, y + 33, value, 16)
        el += text(X + 22, y + 66, hint, 12, MUTED)

    # a mistake, as the form shows it
    EY = Y + 360
    el.append(rect(X, EY, W, 120, RED[0], RED[1], width=1.5, dashed=True))
    el += text(X + 22, EY + 14, "Turn amber when no location for more than *", 15, RED[0])
    el.append(rect(X + 22, EY + 40, W - 44, 34, RED[0], WHITE, width=1))
    el += text(X + 34, EY + 47, "3 days", 16)
    el += text(X + 22, EY + 82, "must match pattern \"^\\s*(?:\\d{1,6}\\s*d …\"", 12, RED[0])

    nx = X + W + 60
    notes = [
        (Y + 100, "a number with d (days), h (hours)\nor m (minutes): in that order,\neach at most once", (X + 150, Y + 152)),
        (Y + 190, "1d · 36h · 90m · 1d 6h 30m\nall work; the defaults are 1d and 3d", (X + 120, Y + 255)),
        (Y + 280, "red must be longer than amber,\nor the run stops and says so", (X + W - 20, Y + 270)),
        (EY + 20, "a wrong format turns the field red;\nthe message is the form's own,\nthe hint above says what to type", (X + W - 20, EY + 60)),
    ]
    for ny, s, (ax, ay) in notes:
        el += text(nx, ny, s, 17, NOTE)
        el.append(note_arrow((nx - 8, ny + 12), (ax, ay)))
    return el, {}


# --- 5. Who is listed ----------------------------------------------------------------------

def time_range():
    el = []
    el += text(40, 10, "Who is listed", 30)
    ax, since, until, now, right, gap = 120, 420, 840, 990, 1050, 78
    el.append(rect(since, ax - 38, until - since, 100 + 4 * gap, GREY, PAPER, dashed=True))
    el += ctext((since + until) / 2, ax - 30, "time range", 16, MUTED)
    el += [arrow((220, ax), (now + 45, ax))]
    el += ctext(since, ax + 8, "since", 15)
    el += ctext(until, ax + 8, "until", 15)
    el.append(line((now, ax + 4), (now, ax + 60 + 4 * gap), color=BLUE[0], dashed=True))
    el += ctext(now, ax - 32, "now", 15, BLUE[0])
    rows = [(collar, "Collar A", 630, True, "located in the range"),
            (phone, "Phone B", 920, True, "after 'until': reporting now"),
            (collar, "Collar C", 300, False, "last location before 'since'"),
            (radio, "Radio D", None, False, "never reported")]
    for i, (icon, name, x, listed, why) in enumerate(rows):
        y = ax + 82 + i * gap
        el += icon(40, y, INK if listed else GREY)
        el += text(80, y - 10, name, 17)
        el.append(line((200, y), (now + 25, y), color="#dee2e6", width=1))
        if x is not None:
            c = GREEN[0] if listed else RED[0]
            el.append(ellipse(x, y, 20, 20, c, c))
        el += (check if listed else cross)(right, y)
        el += text(right + 24, y - 12, "listed" if listed else "left out", 17, (GREEN if listed else RED)[0])
        el += text(right + 24, y + 10, why, 14, MUTED)
    el += text(since + 10, ax + 60 + 4 * gap + 20, "watch out: a collar that stopped just before 'since' is left out too.\nuse a range longer than your red threshold, e.g. the last 90 days", 17, NOTE)
    return el, {}


if __name__ == "__main__":
    for name, fn in [("how-it-works", how_it_works), ("dashboard", dashboard), ("status", status),
                     ("thresholds", thresholds), ("time-range", time_range)]:
        els, files = fn()
        save(name, els, files)
    print("wrote", sorted(p.name for p in IMAGES.glob("*.excalidraw")))
