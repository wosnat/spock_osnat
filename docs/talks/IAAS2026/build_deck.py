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
PENDING_RERUN = False

MED4 = ROOT / "analyses/2026-12-10-hli_light_stress_rerun"
NM = ROOT / "analyses/2026-12-10-hli_non_med4_rerun"
PG = ROOT / "docs/paper graphics"
FIGS = {
    "overview": PG / "figOV_overview.png",
    "kg_questions": PG / "figKG_questions.png",
    "med4_sets": MED4 / "analysis/figures/paper_fig1.png",
    "med4_timing": MED4 / "analysis/figures/paper_fig4.png",
    "nm_summary": NM / "analysis/figures/paper/fig4.png",
    "daynight": HERE / "figs/daynight.png",
    "steglich_fig4": HERE / "figs/steglich2006_fig4.png",
}
# crops (fractions of width/height: left, top, right, bottom) — re-check after a re-run
CROPS = {
    "overview": (0.0, 0.10, 1.0, 1.0),        # drop the figure's own title
    "kg_band": (0.12, 0.06, 0.90, 0.145),     # phytoplankton <-> partner bacterium band
    "med4_sets": (0.0, 0.025, 0.384, 0.385),  # panel a, row labels + hli up/down (below the "a")
    "med4_timing": (0.0, 0.435, 0.365, 0.885),  # panel d, lowN coculture
    "nm_summary": (0.0, 0.0, 1.0, 0.93),       # drop the footnote line
}

NUMBERS = {
    # kg_release_info, KG 0.1.0-alpha.10 (built 2026-12-10); list_publications summary
    "kg_version": "0.1.0-alpha.10",
    "kg_papers": "60", "kg_experiments": "340", "kg_organisms": "128", "kg_genes": "330,531",
    "kg_expression": "359,582", "kg_coculture_papers": "14", "kg_alteromonas_papers": "13",
    # analyses/2026-12-10-hli_light_stress_rerun/paper.md (Question, Methods) — KG alpha.10 re-run
    "med4_comparisons": "27", "med4_papers": "10", "med4_hli": "23",
    # analyses/2026-12-10-hli_non_med4_rerun/paper.md (Abstract, Background) — KG alpha.10 re-run
    "nm_strains": "6", "hli_min": "9", "hli_max": "41",
    "share_pro_specific": "33%", "share_conserved": "16%", "share_other": "11%",
    "p_with_dark": "0.17", "p_without_dark": "0.24",
    # analyses/2026-12-10-hli_light_stress_rerun/paper.md (timing; Methods, 2025 coculture)
    "cocult_peak_day": "31", "cocult_decline_day": "89",
    "axenic_dying_day": "11",  # paper.md Methods: axenic MED4 lost viability around day 11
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
N = NUMBERS
SLIDES = [
    dict(title="SPOCK", badge=None, pending=False, notes=(
        "Title. One line: Spock is an AI research assistant grounded in the published literature, "
        "and we built and tested it on Prochlorococcus and its helper Alteromonas.")),
    dict(title="Decades of data, one question at a time", badge=None, pending=False, notes=(
        "Prochlorococcus is the most abundant photosynthetic cell on Earth; Alteromonas is a heterotroph "
        "that lives with it and can keep it alive. Decades of omics on the pair sit in separate papers, each "
        "answering its own question in its own table. Questions that cut across papers - who feeds whom, "
        "who helps whom survive, which genes always respond - rarely get asked.")),
    dict(title="Integration: one knowledge graph", badge="INTEGRATION", pending=False, notes=(
        f"All of it in one graph: {N['kg_papers']} papers, {N['kg_experiments']} experiments, "
        f"{N['kg_organisms']} organisms, {N['kg_genes']} genes, release {N['kg_version']}. "
        f"{N['kg_coculture_papers']} of the papers are coculture studies - the graph was built around the "
        "Prochlorococcus-Alteromonas system. For this room: it is data fusion. "
        "It lets us ask questions no single paper can answer.")),
    dict(title="Done right: the researcher stays in charge", badge="DONE RIGHT", pending=False, notes=(
        "You ask in plain English; an AI agent queries the graph, runs the statistics, makes the figures. "
        "The researcher decides every step. The plan and the decision rule are fixed before the results. "
        "A separate AI critic re-checks every claim against the data files. Everything is on the record, "
        "down to a paper with references and versions. Does the AI make things up? This is how we keep it honest.")),
    dict(title="hli: Prochlorococcus' light shield", badge=None, pending=False, notes=(
        "hli genes encode tiny one-helix proteins related to plant light-harvesting proteins; they dump "
        "excess light energy and protect photosystem II as it is built (Komenda & Sobotka 2016). The family "
        "is expanded in Prochlorococcus: the surface strain MED4 has about twice as many as the deep strain "
        "MIT9313 (Hess et al. 2001), and they are induced far more strongly than in Synechococcus (Berg et al. 2011). "
        "This chart is Steglich et al. 2006: about half of MED4's 22 hli genes rose 10-40 fold in high light - and this very "
        "experiment is one of the comparisons in the knowledge graph. In Synechocystis they also "
        "respond to nitrogen or sulfur starvation and cold. So: light genes, or a general stress gauge?")),
    dict(title="Act 1 — MED4", badge="INTEGRATION", pending=True, notes=(
        f"One analysis brought together {N['med4_comparisons']} MED4 comparisons from {N['med4_papers']} papers. "
        "hli rises with light, as expected - and also under CO2 limitation, nitrogen starvation and other "
        "stresses. This first pass was exploratory: we had looked at the experiments while planning. "
        "So we did not stop here.")),
    dict(title="Act 2 — the real test", badge="DONE RIGHT", pending=True, notes=(
        f"Six other strains. Before looking at any hli result, the prediction, the controls and the decision "
        "rule were written down and frozen. Positive control: the method must find the known light response "
        "in MED4 - it did. Where marker genes exist (nitrogen, iron, phosphate, DNA repair) they confirm the "
        "cells were stressed; salt and plastic leachate have none. Only then did we look.")),
    dict(title="Broad responder, not (yet) a stress sensor", badge="DONE RIGHT", pending=True, notes=(
        "As a set, hli rose under salt (in one of two strains), nitrogen deprivation and plastic leachate - "
        "not under iron or phosphate starvation, and under DNA damage it did not stand out, because most genes "
        "changed. It also rose on urea, classed in advance as not a stress, and stress versus "
        f"not-stress was not significant (p = {N['p_without_dark']}). So: a broad responder, not shown to be "
        "stress-specific. An honest answer beats a hyped one.")),
    dict(title="Caught: the day/night trap", badge="DONE RIGHT", pending=True, notes=(
        "To test extended darkness, the cells kept in the dark were compared with control cells that were in "
        "their daytime - so the comparison mixed 'dark' with 'time of day'. The critic flagged it after the "
        "results; the study design confirmed it; the experiment was set aside and disclosed, and the answer was the same with it "
        f"(p = {N['p_with_dark']}) and without it (p = {N['p_without_dark']}).")),
    dict(title="The Prochlorococcus-specific copies carry it", badge="INTEGRATION", pending=True, notes=(
        "Descriptive. The rise comes mainly from the hli copies found only in Prochlorococcus: they rose in "
        f"{N['share_pro_specific']} of stress cases, against {N['share_conserved']} for the four copies shared "
        f"with Synechococcus and {N['share_other']} for all other genes. Copy number alone does not seem to explain it. "
        "But in MIT9313 they rose just as often without stress (6 of 15 vs 6 of 20 cases), so this is where "
        "to look next for a sensor, not a finished answer.")),
    dict(title="With its helper: stress peaks, then eases", badge="INTEGRATION", pending=True, notes=(
        "Descriptive. Back to the test bed: in our months-long low-nitrogen coculture with Alteromonas "
        f"(Weissberg et al. 2025), hli induction peaks around day {N['cocult_peak_day']} and declines by day "
        f"{N['cocult_decline_day']}. Without Alteromonas, the culture lost viability around day "
        f"{N['axenic_dying_day']}; the coculture lived on. The stress signal and the helper, in one picture.")),
    dict(title="Two pillars", badge="BOTH", pending=False, notes=(
        "Integration: decades of scattered omics become one graph, so you can ask questions no single paper "
        "could. Done right: the researcher decides, the plan is fixed first, a critic checks every claim, "
        "everything is recorded. Next: the interaction questions the graph now makes askable. Thanks.")),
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


def add_fig(s, path, x, y, w, h, name=None, crop=None, image=None, blank=()):
    """Picture fitted inside the box, aspect kept, centred. Missing file -> FileNotFoundError.
    crop: (l, t, r, b) fractions; image: a ready PIL image instead of a path."""
    import io
    from PIL import Image
    if image is None:
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"figure missing: {path}")
        image = Image.open(path)
        image.load()
    if crop:
        iw, ih = image.size
        image = image.crop((int(crop[0] * iw), int(crop[1] * ih), int(crop[2] * iw), int(crop[3] * ih)))
    if blank:
        from PIL import ImageDraw
        image = image.convert("RGB"); d = ImageDraw.Draw(image); iw, ih = image.size
        for b in blank:
            d.rectangle((int(b[0] * iw), int(b[1] * ih), int(b[2] * iw), int(b[3] * ih)), fill="white")
    iw, ih = image.size
    buf = io.BytesIO(); image.save(buf, format="PNG"); buf.seek(0)
    scale = min(w / iw, h / ih)
    pw, ph = int(iw * scale), int(ih * scale)
    pic = s.shapes.add_picture(buf, x + (w - pw) // 2, y + (h - ph) // 2, pw, ph)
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


I = {"italic": True}
CM = Inches  # alias for readability


def overview_image():
    """figOV_overview with its stale KG numbers and 'Figure N' pointers replaced (pixel boxes on 2400x1000)."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(FIGS["overview"]).convert("RGB")
    d = ImageDraw.Draw(im)
    for bx in ((90, 640, 660, 785), (1030, 668, 1250, 714), (1990, 642, 2160, 690)):
        d.rectangle(bx, fill="white")
    f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 32)
    for txt, y in ((f"{N['kg_experiments']} experiments · {N['kg_organisms']} organisms", 664),
                   (f"{N['kg_genes']} genes", 709)):
        d.text((375, y), txt, fill=(89, 89, 89), font=f, anchor="mm")
    return im


def stat(s, x, y, w, value, lab, color=NAVY, size=44, name=None):
    tb(s, x, y, w, Inches(0.8), [[(value, {"size": size, "bold": True, "color": color, "font": HEAD})]],
       align=PP_ALIGN.LEFT, name=name, after=0)
    tb(s, x, y + Inches(0.8), w, Inches(0.5), lab, size=18, color=MUTED, after=0)


def card(s, x, y, w, h, head, body, fill=HET_L, head_color=HET, size=18):
    box(s, x, y, w, h, fill)
    tb(s, x + Inches(0.25), y + Inches(0.2), w - Inches(0.5), Inches(0.5),
       [[(head, {"bold": True, "color": head_color, "size": 20})]], after=0)
    tb(s, x + Inches(0.25), y + Inches(0.75), w - Inches(0.5), h - Inches(0.9), body, size=size, after=6)


def body_1(s, i, W, H):
    bg = box(s, 0, 0, W, H, NAVY, shape=MSO_SHAPE.RECTANGLE, name="bg")
    tb(s, Inches(0.9), Inches(1.9), Inches(11.5), Inches(1.2), "SPOCK", size=66, font=HEAD, bold=True,
       color=WHITE, name="title")
    tb(s, Inches(0.9), Inches(3.15), Inches(11.5), Inches(1.4),
       [[("Literature-grounded AI research assistance, tested on ", {}),
         ("Prochlorococcus", I), ("–", {}), ("Alteromonas", I), (" interactions", {})]],
       size=28, color=RGBColor(0xCF, 0xE3, 0xF5))
    tb(s, Inches(0.9), Inches(5.3), Inches(11.5), Inches(0.5), "Osnat Weissberg", size=22, color=WHITE, bold=True)
    tb(s, Inches(0.9), Inches(5.8), Inches(11.5), Inches(0.5),
       "Israel marine science conference · Advanced Monitoring, Sensing & Algae Biotechnology",
       size=16, color=RGBColor(0xA9, 0xBC, 0xCC))


def body_2(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    add_fig(s, FIGS["kg_questions"], Inches(0.6), Inches(1.5), Inches(12.1), Inches(1.6),
            crop=CROPS["kg_band"], name="fig_band")
    tb(s, Inches(0.8), Inches(3.4), Inches(5.6), Inches(3.4), [
        [("Prochlorococcus", {"italic": True, "bold": True, "color": PRO}),
         (" — the most abundant photosynthetic cell on Earth", {})],
        [("Alteromonas", {"italic": True, "bold": True, "color": RGBColor(0x8B, 0x5A, 0x2B)}),
         (" — a heterotroph that lives on what it releases, and can keep it alive", {})],
    ], size=22, after=16)
    box(s, Inches(6.9), Inches(3.4), Inches(5.8), Inches(3.2), PANEL)
    tb(s, Inches(7.2), Inches(3.6), Inches(5.2), Inches(2.9), [
        [("Decades of omics, ", {}), ("each paper its own question", {"bold": True})],
        [("Questions across papers rarely asked:", {"color": MUTED})],
        [("who feeds whom?  ·  who helps whom survive?  ·  which genes always respond?",
          {"italic": True, "color": NAVY})],
    ], size=22, after=14)


def body_3(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    xs = [Inches(0.7 + k * 3.1) for k in range(4)]
    for x, (v, lab) in zip(xs, [(N["kg_papers"], "papers"), (N["kg_experiments"], "experiments"),
                                (N["kg_organisms"], "organisms"), (N["kg_genes"], "genes")]):
        stat(s, x, Inches(1.55), Inches(3.0), v, lab, color=HET)
    tb(s, Inches(0.7), Inches(3.0), Inches(12), Inches(0.5),
       [[("Built around the pair: ", {"bold": True}),
         (f"{N['kg_coculture_papers']} coculture studies · genes, expression, orthologs, metabolites — linked", {})]],
       size=20, color=INK)
    cw, gap = Inches(3.85), Inches(0.25)
    qs = [("Across studies", "Does the bacterium react to this phytoplankton — or to any?"),
          ("Across organisms", "Do other strains switch on the same genes?"),
          ("Molecules to genes", "A molecule builds up in the water: who releases it, who takes it up?")]
    for k, (h, b) in enumerate(qs):
        card(s, Inches(0.7) + k * (cw + gap), Inches(3.8), cw, Inches(2.4), h, [[(b, I)]], size=20)
    tb(s, Inches(0.7), Inches(6.45), Inches(9), Inches(0.5), "Questions no single paper can answer",
       size=18, color=MUTED, after=0)


def body_4(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    add_fig(s, None, Inches(0.6), Inches(1.4), Inches(12.1), Inches(4.4), image=overview_image(),
            crop=CROPS["overview"], name="fig_overview")
    pills = ["plan fixed before results", "positive + negative controls", "AI critic checks every claim",
             "everything on the record"]
    pw, gap = Inches(2.9), Inches(0.17)
    for k, t in enumerate(pills):
        b = box(s, Inches(0.6) + k * (pw + gap), Inches(6.0), pw, Inches(0.7), PRO_L)
        tf = b.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = t
        r.font.size = Pt(18); r.font.bold = True; r.font.name = BODY; r.font.color.rgb = PRO


def body_5(s, i, W, H):
    title(s, [("hli", I), (": ", {}), ("Prochlorococcus", I), ("’ light shield", {})], W)
    add_fig(s, FIGS["steglich_fig4"], Inches(0.6), Inches(1.5), Inches(6.2), Inches(4.3), name="fig_steglich")
    tb(s, Inches(0.6), Inches(5.85), Inches(6.2), Inches(0.4),
       [[("hli", I), (" genes, fold change dark → high light (Steglich et al. 2006)", {})]],
       size=14, color=MUTED, after=0)
    tb(s, Inches(7.2), Inches(1.6), Inches(5.6), Inches(4.4), [
        [("Tiny relatives of plant light-harvesting proteins: dump excess light energy, guard photosystem II ",
          {}), ("(Komenda & Sobotka 2016)", {"size": 14, "color": MUTED})],
        [("High-light MED4 carries ~2× more than low-light MIT9313 ", {}),
         ("(Hess et al. 2001)", {"size": 14, "color": MUTED}),
         ("; induced far more strongly than in ", {}), ("Synechococcus", I), (" WH8102 ", {}),
         ("(Berg et al. 2011)", {"size": 14, "color": MUTED})],
        [("Hints beyond light: in ", {}), ("Synechocystis", I), (", also up under N or S limitation and cold ", {}),
         ("(He et al. 2001)", {"size": 14, "color": MUTED})],
    ], size=20, after=16)
    b = box(s, Inches(0.6), Inches(6.35), Inches(12.1), Inches(0.75), UP_L)
    tb(s, Inches(0.9), Inches(6.35), Inches(11.5), Inches(0.75),
       [[("Light genes — or a general ", {}), ("stress gauge", {"bold": True, "color": UP}), ("?", {})]],
       size=26, anchor=MSO_ANCHOR.MIDDLE, after=0)


def body_6(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    add_fig(s, FIGS["med4_sets"], Inches(0.6), Inches(1.45), Inches(6.4), Inches(5.0),
            crop=CROPS["med4_sets"], name="fig_med4")
    stat(s, Inches(7.5), Inches(1.6), Inches(2.5), N["med4_comparisons"], "comparisons", color=HET)
    stat(s, Inches(10.0), Inches(1.6), Inches(2.5), N["med4_papers"], "papers", color=HET)
    tb(s, Inches(7.5), Inches(3.2), Inches(5.3), Inches(2.6), [
        [("Up with light onset — as expected", {})],
        [("Also up under ", {}), ("CO₂ limitation", {"bold": True}), (", ", {}),
         ("nitrogen starvation", {"bold": True}), (", iron", {})],
        [("A first, exploratory look", {"italic": True, "color": MUTED})],
    ], size=20, after=14)
    label(s, Inches(7.5), Inches(5.95), "exploratory", "label_exploratory")


def chevrons(s, steps, x, y, w, h, fill, color):
    cw = (w - Inches(0.1) * (len(steps) - 1)) // len(steps)
    for k, t in enumerate(steps):
        c = s.shapes.add_shape(MSO_SHAPE.CHEVRON if k else MSO_SHAPE.PENTAGON,
                               x + k * (cw + Inches(0.1)), y, cw, h)
        c.fill.solid(); c.fill.fore_color.rgb = fill; c.line.fill.background(); c.shadow.inherit = False
        tf = c.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.4 if k else 0.1); tf.margin_right = Inches(0.25)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = t
        r.font.size = Pt(18); r.font.bold = True; r.font.name = BODY; r.font.color.rgb = color


def body_7(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    tb(s, Inches(0.6), Inches(1.45), Inches(12), Inches(0.6),
       [[(f"{N['nm_strains']} other strains — the rule written ", {}), ("before", {"bold": True}),
         (" any ", {}), ("hli", I), (" result was seen", {})]], size=22)
    chevrons(s, ["Prediction", "Controls", "Decision rule", "Then look"],
             Inches(0.6), Inches(2.3), Inches(12.1), Inches(1.1), PRO, WHITE)
    card(s, Inches(0.6), Inches(3.9), Inches(5.9), Inches(2.5), "Positive control ✓",
         [[("The method must find the known light response in MED4 — ", {}), ("it did", {"bold": True})]],
         fill=PRO_L, head_color=PRO, size=20)
    card(s, Inches(6.8), Inches(3.9), Inches(5.9), Inches(2.5), "Stress markers ✓",
         [[("Where marker genes exist (N, Fe, P, DNA repair), they confirm the cells were stressed", {})]],
         fill=PRO_L, head_color=PRO, size=20)


def body_8(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    add_fig(s, FIGS["nm_summary"], Inches(0.6), Inches(1.4), Inches(12.1), Inches(5.4), name="fig_summary",
            crop=CROPS["nm_summary"])


def body_9(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    add_fig(s, FIGS["daynight"], Inches(0.6), Inches(1.5), Inches(6.6), Inches(4.6), name="fig_daynight")
    tb(s, Inches(7.6), Inches(1.7), Inches(5.2), Inches(4.6), [
        [("Extended darkness was tested against controls ", {}), ("in their daytime", {"bold": True})],
        [("“Dark” and “time of day” were mixed", {"color": MUTED})],
        [("Caught after the results, from the study design → set aside, disclosed", {})],
        [("Same answer with it and without it ", {}),
         (f"(p = {N['p_with_dark']} / {N['p_without_dark']})", {"color": MUTED})],
    ], size=22, after=16)


def body_10(s, i, W, H):
    title(s, [("The ", {}), ("Prochlorococcus", I), ("-specific copies carry it", {})], W)
    tb(s, Inches(0.6), Inches(1.5), Inches(12), Inches(0.5),
       "Share of stress cases in which a gene rose", size=20, color=MUTED)
    rows = [(f"{N['share_pro_specific']}", [[("Prochlorococcus", I), ("-specific ", {}), ("hli", I)]], UP),
            (f"{N['share_conserved']}", [[("4 ", {}), ("hli", I), (" shared with ", {}), ("Synechococcus", I)]],
             RGBColor(0xE8, 0xA8, 0x72)),
            (f"{N['share_other']}", "all other genes", RGBColor(0x9A, 0xA1, 0xA8))]
    top = max(float(r[0].rstrip("%")) for r in rows)
    full = Inches(7.5)
    for k, (v, lab, col) in enumerate(rows):
        frac = float(v.rstrip("%")) / top * 0.30
        y = Inches(2.3 + k * 1.3)
        tb(s, Inches(0.6), y, Inches(4.0), Inches(0.9), lab, size=20, anchor=MSO_ANCHOR.MIDDLE, after=0)
        box(s, Inches(4.7), y + Inches(0.15), full, Inches(0.6), PANEL, shape=MSO_SHAPE.RECTANGLE)
        box(s, Inches(4.7), y + Inches(0.15), int(full * frac / 0.30 * 0.8), Inches(0.6), col,
            shape=MSO_SHAPE.RECTANGLE)
        tb(s, Inches(4.7) + int(full * frac / 0.30 * 0.8) + Inches(0.2), y, Inches(1.5), Inches(0.9),
           [[(v, {"bold": True, "size": 28, "color": INK})]], anchor=MSO_ANCHOR.MIDDLE, after=0)
    tb(s, Inches(0.6), Inches(6.2), Inches(9), Inches(0.6),
       "Copy number alone does not seem to explain it — where to look next", size=20, color=NAVY)
    label(s, Inches(10.4), Inches(6.25), "descriptive", "label_descriptive")


def body_11(s, i, W, H):
    title(s, SLIDES[i]["title"], W)
    add_fig(s, FIGS["med4_timing"], Inches(0.6), Inches(1.45), Inches(6.6), Inches(5.0),
            crop=CROPS["med4_timing"], name="fig_timing", blank=[(0.0, 0.0, 0.09, 0.09)])
    tb(s, Inches(7.6), Inches(1.6), Inches(5.2), Inches(4.4), [
        [("Months-long low-nitrogen coculture with ", {}), ("Alteromonas", I),
         (" (Weissberg et al. 2025)", {"size": 14, "color": MUTED})],
        [("hli", I), (f" induction peaks ~day {N['cocult_peak_day']}, declines by day {N['cocult_decline_day']}", {})],
        [("Alone, ", {}), ("Prochlorococcus", I),
         (f" lost viability ~day {N['axenic_dying_day']}; with its helper it lived on", {})],
    ], size=22, after=16)
    label(s, Inches(7.6), Inches(6.1), "descriptive", "label_descriptive")


def body_12(s, i, W, H):
    box(s, 0, 0, W, H, NAVY, shape=MSO_SHAPE.RECTANGLE, name="bg")
    tb(s, Inches(0.6), Inches(0.35), Inches(8), Inches(1.0), "Two pillars", size=40, font=HEAD,
       bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, name="title")
    for k, (h, b, col) in enumerate([
            ("Integration", "Scattered literature → one graph: questions no single paper could ask",
             RGBColor(0x9C, 0xC3, 0xF0)),
            ("Done right", "Researcher in charge · plan fixed first · critic checks · all on record",
             RGBColor(0x9F, 0xDB, 0xB5))]):
        y = Inches(1.7 + k * 1.35)
        tb(s, Inches(0.6), y, Inches(3.2), Inches(1.0), [[(h, {"bold": True, "color": col, "size": 30})]],
           anchor=MSO_ANCHOR.MIDDLE, after=0)
        tb(s, Inches(3.9), y, Inches(8.9), Inches(1.0), b, size=22, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, after=0)
    tb(s, Inches(0.6), Inches(4.6), Inches(12), Inches(0.5),
       [[("Next: ", {"bold": True, "color": WHITE}),
         ("who feeds whom · who helps whom survive · in which strains", {"italic": True})]],
       size=22, color=RGBColor(0xCF, 0xE3, 0xF5))
    tb(s, Inches(0.6), Inches(6.2), Inches(12), Inches(0.5), "Thank you", size=24, bold=True, color=WHITE)


BODIES = {k: globals()[f"body_{k}"] for k in range(1, 13)}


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
