"""Closing overview slide: how the KG sits inside a checked research process.

A simplified panel A of docs/paper graphics/fig2_process_safeguards (a ~30 s slide):
one row of AI steps (3 Plan | PLAN FROZEN | 3 Run; the plan reviewer, the loops and the
three Run stages are left out), the researcher lane reduced to the question and the two
approvals, and the KG as a band under everything, feeding the steps
that take data from it. Card colours and icons come from the paper figure script, so the
slide matches the paper.

Run from this directory:  uv run python fig_process_overview.py
Writes figs/process_overview.svg and .png (transparent, 300 dpi), sized for a 16:9 slide.
"""
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "paper graphics"))
import make_figures as mf  # noqa: E402  (icons, card colours, tint)

WIDTH_CM = 32.0
W = 960                       # canvas units; 1 unit = WIDTH_CM / W cm
PT = WIDTH_CM / W / 2.54 * 72  # points per unit
MIN_PT = 14
FONT = "Calibri"
_FP = {w: FontProperties(family=FONT, weight=w) for w in ("normal", "bold")}


def text_w(s, size, weight="normal"):
    return TextPath((0, 0), s, size=size, prop=_FP[weight]).get_extents().width


def wrap(s, width, size, weight="normal"):
    lines, cur = [], ""
    for w in s.split():
        t = f"{cur} {w}".strip()
        if cur and text_w(t, size, weight) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


parts = []
min_size = [99]


def add(s):
    parts.append(s)


def text(x, y, s, size, weight="normal", fill=mf.INK, anchor="middle", style="normal",
         rotate=False):
    min_size[0] = min(min_size[0], size)
    tr = f' transform="rotate(-90 {x} {y})"' if rotate else ""
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
        f'font-style="{style}" fill="{fill}" text-anchor="{anchor}"{tr}>{escape(s)}</text>')


def rect(x, y, w, h, fill, stroke="none", rx=8, sw=2):
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def arrow(pts, color=mf.INK2, sw=2.4):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
        f'marker-end="url(#m{color.lstrip("#")})"/>')


# ---------------------------------------------------------------- layout
CW, GAP, BAR, BGAP = 134, 12, 28, 10          # card width, gap, frozen bar, bar margin
X0 = 52
PLAN_X = [X0 + i * (CW + GAP) for i in range(3)]
BAR_X = PLAN_X[-1] + CW + BGAP
RUN_X = [BAR_X + BAR + BGAP + i * (CW + GAP) for i in range(3)]
assert RUN_X[-1] + CW <= W - 8

HEAD_Y, HEAD_H = 4, 36
R_Y, R_H = 50, 92                 # researcher lane
A_Y, A_H = R_Y + R_H, 172         # AI lane
CY, CH = A_Y + 16, 140            # cards
KG_Y, KG_H = A_Y + A_H + 26, 68   # KG band
H = KG_Y + KG_H + 6
F_HEAD, F_TITLE, F_LANE, F_R, F_KG = 24, 20, 19, 19, 21

STEPS_PLAN = [("Look it up", "kg"), ("Scope first", "kg"), ("Pre-register the test", None)]
STEPS_RUN = [("Check the computation", "kg"), ("Claims match evidence", "kg"),
             ("Separate the roles", None)]
SHOW = {}
SHOW_RUN = {"Separate the roles": "A second AI re-checks"}   # who, not the principle

# phase headers
for x0, x1, t in [(PLAN_X[0], PLAN_X[-1] + CW, "1 · Plan the study"),
                  (RUN_X[0], RUN_X[-1] + CW, "2 · Run the analysis")]:
    rect(x0, HEAD_Y, x1 - x0, HEAD_H, mf.tint(mf.INK2, 0.15), rx=6)
    text((x0 + x1) / 2, HEAD_Y + 25, t, F_HEAD, "bold")

# lanes
for name, c, y, h in [("Researcher", mf.ORANGE, R_Y, R_H), ("AI", mf.INK2, A_Y, A_H)]:
    rect(8, y, W - 16, h, mf.tint(c, 0.06), rx=0)
    rect(8, y, 5, h, c, rx=0)
    text(34, y + h / 2, name, F_LANE if name == "AI" else 17, "bold", c, rotate=True)

# frozen bar
rect(BAR_X, R_Y, BAR, A_Y + A_H - R_Y, mf.INK, rx=4)
text(BAR_X + BAR / 2 + 6, (R_Y + A_Y + A_H) / 2, "PLAN FROZEN", 16, "bold", "#fff",
     rotate=True)


def card(x, title, shown):
    cd = {c["title"]: c for c in mf.CARDS}[title]
    c = cd["color"]
    rect(x, CY, CW, CH, c, rx=8)
    rect(x + 5, CY, CW - 5, CH, mf.tint(c, 0.07), rx=8)
    rect(x, CY, CW, CH, "none", c, rx=8, sw=2)
    k = 1.6
    add(f'<g transform="translate({x + CW / 2 + 2.5 - 12 * k},{CY + 14}) scale({k})">')
    mf.icon_cards(_Sink, cd["icon"], 0, 0, c)
    add("</g>")
    lines = wrap(shown, CW - 14, F_TITLE, "bold")
    assert len(lines) <= 2, lines
    y0 = CY + 84 + (2 - len(lines)) * 11
    for i, ln in enumerate(lines):
        assert text_w(ln, F_TITLE, "bold") <= CW - 10, ln
        text(x + CW / 2 + 2.5, y0 + i * 23, ln, F_TITLE, "bold", c)


class _Sink:                       # lets make_figures' icon code write into this figure
    add = staticmethod(add)


ym = CY + CH / 2
for xs, steps, show in [(PLAN_X, STEPS_PLAN, SHOW), (RUN_X, STEPS_RUN, SHOW_RUN)]:
    for x, (t, _) in zip(xs, steps):
        card(x, t, show.get(t, t))
    for a, b in zip(xs, xs[1:]):
        arrow([(a + CW, ym), (b - 2, ym)])


# researcher: the question, and the two approvals
def r_box(x, y, w, h, lines):
    rect(x, y, w, h, mf.tint(mf.ORANGE, 0.14), mf.ORANGE, rx=8)
    for i, ln in enumerate(lines):
        text(x + w / 2, y + h / 2 + 6 + (i - (len(lines) - 1) / 2) * 21, ln, F_R)


def diamond(cx, cy, label, hw=52, hh=30):
    add(f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
        f'fill="{mf.tint(mf.ORANGE, 0.14)}" stroke="{mf.ORANGE}" stroke-width="2"/>')
    text(cx, cy + 6, label, F_R, "bold")


rcy = R_Y + R_H / 2
r_box(PLAN_X[0], R_Y + 16, CW, R_H - 32, ["Research", "question"])
arrow([(PLAN_X[0] + CW / 2, R_Y + R_H - 16), (PLAN_X[0] + CW / 2, CY - 2)])
pa = PLAN_X[2] + CW / 2
diamond(pa, rcy, "approve")
arrow([(pa, CY), (pa, rcy + 32)])
arrow([(pa + 52, rcy), (BAR_X - 2, rcy)], mf.INK)
ra = RUN_X[2] + CW / 2
diamond(ra, rcy, "approve")
arrow([(ra, CY), (ra, rcy + 32)])

# the KG band: the only data source, feeding every step that takes data
kx0, kx1 = PLAN_X[0], RUN_X[-1] + CW
rect(kx0, KG_Y, kx1 - kx0, KG_H, mf.BLUE, rx=10)


def kg_graph_values():
    """NODES, EDGES, FILL, EDGE from fig_kg_graph.py, read without running it (it renders on import)."""
    import ast
    tree = ast.parse((HERE / "fig_kg_graph.py").read_text(encoding="utf-8"))
    want, got = {"NODES", "EDGES", "FILL", "EDGE"}, {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name) and t.id in want:
                    got[t.id] = ast.literal_eval(n.value)
    assert set(got) == want, got.keys()
    return got


# a small copy of the KG graph slide (same nodes, places and colours) on a white tile
g = kg_graph_values()
TW, TH, TP = 124, 56, 5                 # tile size, padding (units)
tx, ty = kx0 + 10, KG_Y + (KG_H - TH) / 2
rect(tx, ty, TW, TH, "#fff", rx=6)
gx = lambda x: tx + TP + x / 30 * (TW - 2 * TP)      # graph frame is 30 x 14 cm
gy = lambda y: ty + TP + (14 - y) / 14 * (TH - 2 * TP)
for a, b, *_ in g["EDGES"].values():
    (xa, ya, *_), (xb, yb, *_) = g["NODES"][a], g["NODES"][b]
    add(f'<path d="M{gx(xa):.1f},{gy(ya):.1f} L{gx(xb):.1f},{gy(yb):.1f}" stroke="#59636E" '
        f'stroke-width="1.5"/>')
for x, y, w, h, kind, *_ in g["NODES"].values():
    nw, nh = w / 30 * (TW - 2 * TP) * 0.92, h / 14 * (TH - 2 * TP) * 1.2
    rect(gx(x) - nw / 2, gy(y) - nh / 2, nw, nh, g["FILL"][kind], g["EDGE"][kind], rx=2, sw=1.4)
kg_msg = "Knowledge graph: every fact and number is looked up, never recalled"
mx = (tx + TW + kx1) / 2                # centred in the band right of the tile
text(mx, KG_Y + KG_H / 2 + 7, kg_msg, F_KG, "bold", "#fff")
assert mx - text_w(kg_msg, F_KG, "bold") / 2 > tx + TW + 12, "KG text hits the tile"
for xs, steps in [(PLAN_X, STEPS_PLAN), (RUN_X, STEPS_RUN)]:
    for x, (_, kg) in zip(xs, steps):
        if kg:
            arrow([(x + CW / 2 + 2.5, KG_Y), (x + CW / 2 + 2.5, CY + CH + 3)], mf.BLUE, sw=3)
assert min_size[0] * PT >= MIN_PT, (min_size[0], min_size[0] * PT)

# ---------------------------------------------------------------- save
colors = {mf.INK, mf.INK2, mf.BLUE, mf.ORANGE}
markers = "".join(
    f'<marker id="m{c.lstrip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.5" '
    f'markerHeight="4.5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
    f'fill="{c}"/></marker>' for c in sorted(colors))
h_cm = WIDTH_CM * H / W
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH_CM}cm" height="{h_cm:.2f}cm" '
       f'viewBox="0 0 {W} {H}" font-family="{FONT}, Arial, sans-serif"><defs>{markers}</defs>'
       + "\n".join(parts) + "</svg>")
out = HERE / "figs" / "process_overview.svg"
out.write_text(svg, encoding="utf-8")

# PNG at 300 dpi via headless Chrome (transparent background)
chrome = shutil.which("chrome") or r"C:\Program Files\Google\Chrome\Application\chrome.exe"
scale = 300 / 2.54 * WIDTH_CM / W
html = out.with_suffix(".html")
html.write_text(f'<!doctype html><style>html,body{{margin:0;background:transparent}}'
                f'img{{display:block;width:{W}px;height:{H}px}}</style><img src="{out.name}">',
                encoding="utf-8")
png = out.with_suffix(".png")
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--default-background-color=00000000", f"--force-device-scale-factor={scale}",
                f"--window-size={W},{H}", f"--screenshot={png}", html.as_uri()],
               check=True, capture_output=True)
html.unlink()
from PIL import Image  # noqa: E402
im = Image.open(png)
im.save(png, dpi=(300, 300))
print(f"wrote {out.name} + png: {WIDTH_CM} x {h_cm:.1f} cm, {im.size[0]}x{im.size[1]} px, "
      f"smallest text {min_size[0] * PT:.1f} pt")
