"""IAAS 2026 talk deck: SPOCK — literature-grounded AI research assistance.

Spec: docs/talks/IAAS2026/spock-talk-outline.md
Run from the repo root:
    uv run --no-project --with python-pptx --with matplotlib \
        python docs/talks/IAAS2026/build_deck.py [out.pptx]
Figures are read by path from docs/paper graphics/ and the hli analyses, so a
rebuild after a re-run refreshes them. Every number on a slide is in NUMBERS.
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "spock_IAAS2026.pptx"

# Slides 6-11 carry a "check after re-run" tag until the hli numbers are re-checked.
PENDING_RERUN = True

MED4 = ROOT / "analyses/2026-11-16-hli_light_stress"
NM = ROOT / "analyses/2026-12-04-hli_non_med4"
PG = ROOT / "docs/paper graphics"
FIGS = {
    "overview": PG / "figOV_overview.png",
    "kg_questions": PG / "figKG_questions.png",
    "safeguards": PG / "fig1_concepts_cards.png",
    "process": PG / "fig2_process_safeguards.png",
    "med4_sets": MED4 / "analysis/figures/paper_fig1.png",
    "med4_timing": MED4 / "analysis/figures/paper_fig4.png",
    "nm_controls": NM / "analysis/figures/paper/figS1.png",
    "nm_summary": NM / "analysis/figures/paper/fig4.png",
    "nm_groups": NM / "analysis/figures/paper/fig3.png",
    "daynight": HERE / "figs/daynight.png",
    "steglich_fig4": HERE / "figs/steglich2006_fig4.png",
}

NUMBERS = {
    # KG release 0.1.0-alpha.9, from docs/paper graphics/figOV_overview.svg — refresh from new release
    "kg_papers": "60", "kg_experiments": "340", "kg_organisms": "123", "kg_genes": "330,531",
    # analyses/2026-11-16-hli_light_stress/paper.md (Question, Methods)
    "med4_comparisons": "27", "med4_papers": "10", "med4_hli": "23",
    # analyses/2026-12-04-hli_non_med4/paper.md (Abstract, Background)
    "nm_strains": "6", "hli_min": "9", "hli_max": "41",
    "share_pro_specific": "30%", "share_conserved": "11%", "share_other": "5.8%",
    "p_with_dark": "0.12", "p_without_dark": "0.18",
    # analyses/2026-11-16-hli_light_stress/paper.md (timing; Methods, 2025 coculture)
    "cocult_peak_day": "31", "cocult_decline_day": "89", "axenic_dying_day": "18",
}

# palette: ocean navy dominant, Pro green, Alteromonas blue, signal orange
NAVY = RGBColor(0x0B, 0x2E, 0x4A); INK = RGBColor(0x1F, 0x23, 0x28); MUTED = RGBColor(0x59, 0x63, 0x6E)
PRO = RGBColor(0x1F, 0x8A, 0x4C); PRO_L = RGBColor(0xE5, 0xF4, 0xEA)
HET = RGBColor(0x1D, 0x5F, 0xAE); HET_L = RGBColor(0xE6, 0xEE, 0xF9)
UP = RGBColor(0xD9, 0x71, 0x1C); UP_L = RGBColor(0xFD, 0xF1, 0xE6)
AMBER = RGBColor(0xB8, 0x86, 0x0B); WHITE = RGBColor(0xFF, 0xFF, 0xFF); PANEL = RGBColor(0xF3, 0xF5, 0xF7)
HEAD, BODY = "Cambria", "Calibri"
BADGE_COLOR = {"INTEGRATION": HET, "DONE RIGHT": PRO}

# slide list: title, badge, pending, notes. Bodies are drawn by BODIES[i].
SLIDES = [
    dict(title="SPOCK", badge=None, pending=False, notes="Title."),
    dict(title="Decades of data, one question at a time", badge=None, pending=False, notes="Hook."),
    dict(title="Integration: one knowledge graph", badge="INTEGRATION", pending=False, notes="KG."),
    dict(title="Done right: the researcher stays in charge", badge="DONE RIGHT", pending=False, notes="Process."),
    dict(title="hli: Prochlorococcus' light shield", badge=None, pending=False, notes="Meet hli."),
    dict(title="Act 1 — MED4", badge="INTEGRATION", pending=True, notes="Act 1."),
    dict(title="Act 2 — the real test", badge="DONE RIGHT", pending=True, notes="Act 2."),
    dict(title="Broad responder, not (yet) a stress sensor", badge="DONE RIGHT", pending=True, notes="Answer."),
    dict(title="Caught: the day/night trap", badge="DONE RIGHT", pending=True, notes="Day/night."),
    dict(title="The Prochlorococcus-specific copies carry it", badge="INTEGRATION", pending=True, notes="Twist."),
    dict(title="With its helper: stress peaks, then eases", badge="INTEGRATION", pending=True, notes="Test bed."),
    dict(title="Two pillars", badge="BOTH", pending=False, notes="Close."),
]


# ---------------------------------------------------------------- helpers
def tb(s, x, y, w, h, paras, size=20, color=INK, font=BODY, bold=False,
       align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None, after=8):
    """Text box. paras: str | list of (str | list of (text, opts))."""
    t = s.shapes.add_textbox(x, y, w, h)
    if name:
        t.name = name
    tf = t.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, p in enumerate(paras if isinstance(paras, list) else [paras]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align; para.space_after = Pt(after)
        for seg in (p if isinstance(p, list) else [(p, {})]):
            txt, o = seg if isinstance(seg, tuple) else (seg, {})
            r = para.add_run(); r.text = txt
            r.font.size = Pt(o.get("size", size)); r.font.name = o.get("font", font)
            r.font.bold = o.get("bold", bold); r.font.italic = o.get("italic", False)
            r.font.color.rgb = o.get("color", color)
    return t


def box(s, x, y, w, h, fill, name=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    b = s.shapes.add_shape(shape, x, y, w, h)
    b.fill.solid(); b.fill.fore_color.rgb = fill; b.line.fill.background(); b.shadow.inherit = False
    if name:
        b.name = name
    return b


def add_fig(s, path, x, y, w, h, name=None):
    """Picture fitted inside the box, aspect kept, centred. Missing file -> FileNotFoundError."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"figure missing: {path}")
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = int(iw * scale), int(ih * scale)
    pic = s.shapes.add_picture(str(path), x + (w - pw) // 2, y + (h - ph) // 2, pw, ph)
    if name:
        pic.name = name
    return pic


def pill(s, x, y, text, fill, name, w=Inches(1.9)):
    b = box(s, x, y, w, Inches(0.42), fill, name=name)
    tf = b.text_frame; tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(14); r.font.bold = True; r.font.name = BODY; r.font.color.rgb = WHITE
    return b


def badge(s, kind, W):
    if kind == "BOTH":
        w = Inches(3.9)
        b = box(s, W - w - Inches(0.5), Inches(0.35), w, Inches(0.42), NAVY, name="badge_BOTH")
        tf = b.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        for txt, col in (("INTEGRATION", RGBColor(0x9C, 0xC3, 0xF0)), ("  +  ", WHITE),
                         ("DONE RIGHT", RGBColor(0x9F, 0xDB, 0xB5))):
            r = p.add_run(); r.text = txt
            r.font.size = Pt(14); r.font.bold = True; r.font.name = BODY; r.font.color.rgb = col
        return b
    return pill(s, W - Inches(2.4), Inches(0.35), kind, BADGE_COLOR[kind], f"badge_{kind}")


def pending_tag(s, W, H):
    return pill(s, W - Inches(3.0), H - Inches(0.6), "check after re-run", AMBER,
                "pending_tag", w=Inches(2.5))


def label(s, x, y, text, name):
    b = box(s, x, y, Inches(1.7), Inches(0.36), PANEL, name=name)
    tf = b.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(14); r.font.italic = True; r.font.name = BODY; r.font.color.rgb = MUTED
    return b


def title(s, text_or_runs, W):
    runs = text_or_runs if isinstance(text_or_runs, list) else [(text_or_runs, {})]
    return tb(s, Inches(0.6), Inches(0.35), W - Inches(3.4), Inches(1.0), [runs],
              size=34, font=HEAD, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE, name="title")


# ---------------------------------------------------------------- bodies
def body_default(s, i, W, H):
    title(s, SLIDES[i]["title"], W)


BODIES = {}


# ---------------------------------------------------------------- day/night figure
def make_daynight(out: Path = FIGS["daynight"]) -> Path:
    """Two clocks at the same moment: treated cells in the dark, control cells in daylight."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    import math

    fig, axes = plt.subplots(1, 2, figsize=(8, 4.2), dpi=200)
    specs = [("kept in the dark", "#0B2E4A", "#FFFFFF", "moon"),
             ("control: in its daytime", "#FFF4D6", "#1F2328", "sun")]
    for ax, (lab, face, ink, icon) in zip(axes, specs):
        ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.55, 1.3); ax.set_aspect("equal"); ax.axis("off")
        ax.add_patch(Circle((0, 0), 1, facecolor=face, edgecolor="#1F2328", lw=3))
        for h in range(12):
            a = math.radians(90 - h * 30)
            ax.plot([0.85 * math.cos(a), 0.95 * math.cos(a)], [0.85 * math.sin(a), 0.95 * math.sin(a)],
                    color=ink, lw=2)
        for ang, ln, lw in ((90 - 10 * 30 - 15, 0.5, 5), (90 - 6 * 30, 0.75, 3)):  # 10:30
            a = math.radians(ang)
            ax.plot([0, ln * math.cos(a)], [0, ln * math.sin(a)], color=ink, lw=lw, solid_capstyle="round")
        if icon == "sun":
            ax.add_patch(Circle((0.0, 0.42), 0.16, color="#D9711C"))
        else:
            ax.add_patch(Circle((0.0, 0.42), 0.16, color="#E8E8E8"))
            ax.add_patch(Circle((0.07, 0.47), 0.14, color=face))
        ax.text(0, -1.3, lab, ha="center", va="center", fontsize=18, color="#1F2328", family="Calibri")
    fig.suptitle("same moment, different time of day", fontsize=16, color="#59636E", y=0.04,
                 family="Calibri", style="italic")
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


# ---------------------------------------------------------------- build
def build(out: Path = OUT, pending: bool = PENDING_RERUN) -> Path:
    if not FIGS["daynight"].exists():
        make_daynight()
    for k, p in FIGS.items():
        if not Path(p).exists():
            raise FileNotFoundError(f"figure '{k}' missing: {p}")
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    W, H = prs.slide_width, prs.slide_height
    blank = prs.slide_layouts[6]
    for i, spec in enumerate(SLIDES):
        s = prs.slides.add_slide(blank)
        BODIES.get(i + 1, body_default)(s, i, W, H)
        if spec["badge"]:
            badge(s, spec["badge"], W)
        if pending and spec["pending"]:
            pending_tag(s, W, H)
        s.notes_slide.notes_text_frame.text = spec["notes"]
    out = Path(out)
    prs.save(out)
    return out


if __name__ == "__main__":
    print("wrote", build(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT))
