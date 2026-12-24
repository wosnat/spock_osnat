"""Generate the Spock paper schematics as SVG (then render_figures.sh -> PNG/PDF).

Sized for HALF AN A4 PAGE: canvas 960 units wide, printed at 170 mm text width
(1 unit ~ 0.177 mm). Font floor 13 units (~6.5 pt); body 14-16 (~7-8 pt).

Paper order: Fig 1 figOV_overview, Fig 2 figKG_questions (alternative under review:
figKG_questions_map, the KG map + one lit walk per question), Fig 3 fig3_five_points (the five
points: the framework mitigates known AI pitfalls; CARDS5), Fig 4 fig4_process (the five phases, each
with its concrete checks and the Fig 3 icons; B = the frozen plan, C = the loop in every phase), Fig 4
alternative fig4alt_process_lanes (researcher / AI / fresh-AI lanes; same B), Fig S1 figS1_agents (which
AI may do what), S2 figLL_lessons, S3 figCC_collaboration. The old six safeguard cards (CARDS) are
retired to drafts/fig1_concepts_cards; S2 still uses their names. Older file names keep their drafting numbers;
drafts/fig2_process_safeguards is the retired detailed Figure 4.

Colours: dataviz reference palette (light). Role encoding fixed across figures:
  researcher = orange, kg-coder = aqua, critic = violet, KG = blue, commits / discipline = ink.

Run:  uv run python "docs/paper graphics/make_figures.py"
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent

INK, INK2, LINE, BG = "#0b0b0b", "#52514e", "#c9c8c2", "#ffffff"
BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#e34948"
AQUA_TXT = "#0d7a53"  # aqua darkened for text on white
ORANGE_TXT = "#b4461a"  # orange darkened for text on its tint
MAGENTA, OCHRE = "#b0397a", "#8a6200"  # Fig 1 concepts 5-6 (no role meaning)
FONT = "Helvetica, Arial, 'Segoe UI', sans-serif"
MIN_FONT = 13


def tint(hex_, a):
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = lambda c: round(255 - (255 - c) * a)
    return f"#{m(r):02x}{m(g):02x}{m(b):02x}"


def wrap(s, width, size, k=0.5):
    n = max(8, int(width / (size * k)))
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []
        self.colors = {INK, INK2, BLUE, ORANGE, AQUA, AQUA_TXT, VIOLET, RED, MAGENTA, OCHRE,
                       SLATE, TEAL}

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, stroke=LINE, fill=BG, rx=8, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=14, weight="normal", fill=INK, anchor="start", style="normal"):
        assert size >= MIN_FONT, (s, size)
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'font-style="{style}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')

    def para(self, x, y, s, width, size=14, lh=1.28, **kw):
        lines = wrap(s, width, size)
        for i, ln in enumerate(lines):
            self.text(x, y + i * size * lh, ln, size=size, **kw)
        return y + len(lines) * size * lh

    def arrow(self, pts, color=INK2, sw=1.8, dash=None, both=False, curve=False):
        cid = color.lstrip("#")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        if curve:
            (x1, y1), (a, b), (c, e), (x2, y2) = pts
            path = f"M{x1},{y1} C{a},{b} {c},{e} {x2},{y2}"
        else:
            path = "M" + " L".join(f"{x},{y}" for x, y in pts)
        st = f' marker-start="url(#m{cid})"' if both else ""
        self.add(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{sw}"{d} '
                 f'marker-end="url(#m{cid})"{st}/>')

    def save(self, name):
        markers = "".join(
            f'<marker id="m{c.lstrip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
            f'markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
            f'fill="{c}"/></marker>' for c in sorted(self.colors))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}"><defs>{markers}</defs>'
               f'<rect width="100%" height="100%" fill="{BG}"/>' + "\n".join(self.parts) + "</svg>")
        (OUT / name).write_text(svg, encoding="utf-8")
        print("wrote", OUT / name)


CONCEPT_COLORS = [BLUE, ORANGE, AQUA_TXT, VIOLET, MAGENTA, OCHRE]   # Fig 1 rows 1-6
CONCEPT_SHORT = ["KG is the only data source", "pre-registered framing",
                 "doing split from judging", "fresh-context critic",
                 "describe before interpreting", "scripts + full history"]


def cbadge(s, cx, cy, n):
    """Numbered concept badge (n = Fig 1 row, 1-based)."""
    s.add(f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="{CONCEPT_COLORS[n - 1]}" '
          f'stroke="#fff" stroke-width="1.5"/>')
    s.text(cx, cy + 4.5, str(n), size=13, weight="bold", fill="#fff", anchor="middle")


# ---------------------------------------------------------------- Figure 1
# (risk, risk gloss, concept, concept colour, quote, source)
ROWS = [
    ("Facts from model memory",
     "gene names, values and experiments recalled, not queried",
     "The knowledge graph (KG) is the sole data source", BLUE,
     "Every claim must trace to a KG query. Never rely on intrinsic knowledge for data.",
     "Each finding is tagged: from the KG, interpretation, or a gap in the KG"),
    ("Confirming the hoped-for result",
     "success criteria chosen after the data are seen",
     "Pre-registered framing, locked before data", ORANGE,
     "…a pre-registered expected-negative — a class that should not score if the signal is "
     "genuine.",
     "Also fixed in advance: the statistical test and genes of known expected behavior"),
    ("Narrated, not measured",
     "the agent's own summary is trusted; its output files are never opened",
     "Execution separated from judgment", AQUA_TXT,
     "You execute; the main [agent] judges. You return artifacts, not conclusions.",
     "A coding sub-agent runs the scripts; the main agent judges from the output files"),
    ("Grading one's own story",
     "the author cannot see the holes in their own narrative",
     "Independent fresh-context critic", VIOLET,
     "The author who wrote the story cannot reliably see its holes; a fresh reader of the "
     "data files can.",
     "A separate agent, new to the analysis, must clear each result before the researcher sees it"),
    ("Overclaiming",
     "the language outruns the evidence",
     "Describe before interpreting", MAGENTA,
     "Words like “all”, “every”, “systematically” … require a query against the data file, "
     "not a heatmap glance.",
     "Evaluative words such as “striking” are held back until the final evaluation step"),
    ("Untraceable results",
     "arithmetic in chat; analyses silently revised",
     "Scripts and a complete history", OCHRE,
     "Chat-computed statistics are unreproducible — they can't be rerun, verified, or shared.",
     "All computation in saved scripts; every iteration committed to git, never rewritten"),
]


def figure1():
    s = SVG(960, 694)
    xr, wr = 12, 300          # risk column
    xc, wc = 352, 596         # concept column
    s.text(xr + 4, 28, "Threat to validity", size=16, weight="bold", fill=RED)
    s.text(xc + 4, 28, "Spock safeguard — quoted from its instructions to the AI", size=16, weight="bold")

    y, rh, gap = 42, 92, 8
    for n, (risk, gloss, concept, c, quote, src) in enumerate(ROWS, 1):
        s.rect(xr, y, wr, rh, stroke="none", fill=tint(RED, 0.07))
        s.add(f'<rect x="{xr}" y="{y}" width="4" height="{rh}" fill="{RED}"/>')
        s.text(xr + 16, y + 30, risk, size=16, weight="bold")
        s.para(xr + 16, y + 54, gloss, wr - 30, size=14, fill=INK2)

        s.arrow([(xr + wr + 6, y + rh / 2), (xc - 8, y + rh / 2)], INK2, sw=2)

        s.rect(xc, y, wc, rh, stroke=c, fill=tint(c, 0.06), sw=1.5)
        s.add(f'<rect x="{xc}" y="{y}" width="4" height="{rh}" fill="{c}"/>')
        s.text(xc + 16, y + 25, concept, size=16, weight="bold", fill=c)
        yy = s.para(xc + 16, y + 47, f"“{quote}”", wc - 30, size=14, style="italic")
        s.text(xc + 16, yy + 1, src, size=13, fill=INK2)
        y += rh + gap

    s.rect(xr, y + 4, xc + wc - xr, 38, stroke=ORANGE, fill=tint(ORANGE, 0.08), rx=19)
    s.text((xr + xc + wc) / 2, y + 28, "Throughout: the researcher agrees each step's scope "
           "and approves it; the assistant never closes a step alone.",
           size=14, weight="bold", fill=INK, anchor="middle")
    s.save("drafts/fig1_concepts.svg")


# ---------------------------------------------------------------- Figure 1b
# Same safeguards as Figure 1; the left column is framed unmistakably as failure modes
# (red header band, warning icon, threats phrased as what goes wrong).
PROBLEMS = [
    ("AI states facts from memory",
     "gene names, values and experiments are recalled, not queried, and may be wrong"),
    ("Criteria fitted to the result",
     "success is defined after seeing the data, so any outcome can pass"),
    ("Unchecked summaries",
     "the AI's own summary is trusted; its output files are never opened"),
    ("Self-grading",
     "the AI that wrote the story also checks it, and misses its holes"),
    ("Overclaiming",
     "the wording outruns the evidence"),
    ("Untraceable results",
     "numbers computed in chat; analyses silently revised"),
]
RED_TXT = "#b3261e"  # red darkened for text on a light tint


def warn_icon(s, x, y):
    """Red warning triangle, top-left corner at (x, y), 22 wide."""
    s.add(f'<polygon points="{x + 11},{y} {x + 22},{y + 19} {x},{y + 19}" fill="{RED}"/>')
    s.text(x + 11, y + 16.5, "!", size=13, weight="bold", fill="#fff", anchor="middle")


SLATE, TEAL = "#4a5a6c", "#0b7f99"
# Fig 1b safeguard colours: nothing red-adjacent (red is reserved for the problem column).
COLORS_1B = [BLUE, SLATE, AQUA_TXT, VIOLET, TEAL, OCHRE]


def icon(s, kind, x, y, c):
    """24x24 line icon in colour c, top-left at (x, y)."""
    g = f'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "database":      # the KG
        s.add(f'<g {g}><ellipse cx="{x + 12}" cy="{y + 5}" rx="9" ry="3.5"/>'
              f'<path d="M{x + 3},{y + 5} V{y + 19} a9,3.5 0 0 0 18,0 V{y + 5}"/>'
              f'<path d="M{x + 3},{y + 12} a9,3.5 0 0 0 18,0"/></g>')
    elif kind == "lock":        # locked framing
        s.add(f'<g {g}><path d="M{x + 7},{y + 11} V{y + 7} a5,5 0 0 1 10,0 V{y + 11}"/></g>'
              f'<rect x="{x + 4}" y="{y + 11}" width="16" height="12" rx="2" fill="{c}"/>')
    elif kind == "scales":      # judgment kept apart
        s.add(f'<g {g}><path d="M{x + 12},{y + 3} V{y + 22} M{x + 7},{y + 22} H{x + 17} '
              f'M{x + 3},{y + 6} H{x + 21} M{x + 3},{y + 6} L{x},{y + 14} M{x + 3},{y + 6} '
              f'L{x + 6},{y + 14} M{x + 21},{y + 6} L{x + 18},{y + 14} M{x + 21},{y + 6} '
              f'L{x + 24},{y + 14}"/>'
              f'<path d="M{x},{y + 14} a3,2.5 0 0 0 6,0 Z M{x + 18},{y + 14} a3,2.5 0 0 0 6,0 Z" '
              f'fill="{c}"/></g>')
    elif kind == "magnifier":   # fresh reader
        s.add(f'<g {g}><circle cx="{x + 10}" cy="{y + 10}" r="7"/>'
              f'<path d="M{x + 15},{y + 15} L{x + 22},{y + 22}" stroke-width="3"/></g>')
    elif kind == "bars":        # describe the data first
        s.add(f'<g fill="{c}"><rect x="{x + 3}" y="{y + 13}" width="4.5" height="8"/>'
              f'<rect x="{x + 10}" y="{y + 7}" width="4.5" height="14"/>'
              f'<rect x="{x + 17}" y="{y + 2}" width="4.5" height="19"/></g>'
              f'<path d="M{x + 1},{y + 22.5} H{x + 23}" {g}/>')
    elif kind == "check":       # verified
        s.add(f'<g {g}><circle cx="{x + 12}" cy="{y + 12}" r="10"/>'
              f'<path d="M{x + 7},{y + 12.5} L{x + 10.5},{y + 16} L{x + 17},{y + 8.5}"/></g>')
    elif kind == "code":        # everything in scripts
        s.add(f'<path d="M{x + 7},{y + 6} L{x + 1},{y + 12} L{x + 7},{y + 18} '
              f'M{x + 17},{y + 6} L{x + 23},{y + 12} L{x + 17},{y + 18} '
              f'M{x + 14},{y + 3} L{x + 10},{y + 21}" {g}/>')


ICONS_1B = ["database", "lock", "scales", "magnifier", "bars", "code"]


# ---------------------------------------------------------------- Figure 1 (cards)
# The new Figure 1: six safeguards in research-stage order. Quotes are verbatim from
# .claude/ (checked by check_quotes.py; [brackets] = editorial insertion, … = elision).
# No card is red: red is reserved for the danger line. Orange is the frame (researcher).
CARDS = [
    dict(stage="Plan", title="Look it up", danger="guessing",
         gloss="facts recalled, not looked up",
         quote="Never take data from memory … When the KG can’t answer, say so and log it "
               "as a gap.",
         source="skills/research-methodology/SKILL.md",
         how="Each finding is tagged: from the KG, interpretation, or a gap.",
         icon="kg_lookup", color=BLUE),
    dict(stage="Plan", title="Scope first", danger="the plan outruns the data",
         gloss="criteria set for data that can't deliver them",
         quote="… a throwaway test … of what the data and annotations can actually tell apart.",
         source="skills/research-methodology/references/plan-phase.md",
         how="Data, annotations and controls are checked before the criteria are set.",
         icon="bars", color=TEAL),
    dict(stage="Plan", title="Pre-register the test", danger="a test that can't fail",
         gloss="any outcome can pass",
         quote="Without both kinds [positive and negative controls], a true null and a blind method "
               "look the same.",
         source="skills/research-methodology/references/plan-phase.md",
         how="Controls and decision rule fixed before the answer is seen (Fig. 4B).",
         icon="clipboard_lock", color=SLATE),
    dict(stage="Run", title="Check the computation",
         danger="silent errors",
         gloss="tests pass, real data breaks it",
         quote="Toy tests catch logic errors; only an independent path catches wrong calls, "
               "defaults, filters and paging.",
         source="skills/research-methodology/references/research-notebook.md",
         how="Toy data, an independent answer and a code review; correct background and "
             "multiple-testing correction.",
         icon="flask_check", color=AQUA_TXT),
    dict(stage="Run", title="Claims match evidence", danger="narrative fabrication",
         gloss="the wording outruns the evidence",
         quote="[Words like] ‘every’, ‘none’ … need a query against the data file, "
               "not a glance at a heatmap.",
         source="skills/research-methodology/SKILL.md",
         how="Numbers first, interpretation after; each finding set against other KG studies.",
         icon="scales", color=OCHRE),
    dict(stage="Run", title="Separate the roles", danger="grading your own work",
         gloss="the author misses their own holes",
         quote="You execute; the main thread judges. You return artifacts, not conclusions.",
         source="agents/kg-coder.md",
         how="One AI runs the code, another judges the output, a third, new to the work, "
             "reviews.",
         icon="roles", color=VIOLET),
]


# Figure 2B: what "Pre-register the test" fixes. The skill's Framing headings, each with a few
# verbatim words (checked by check_quotes.py against FRAMING_SOURCE; … = elision).
FRAMING_SOURCE = "skills/research-methodology/references/plan-phase.md"
FRAMING = [
    ("Hypothesis", "in prose"),
    ("Approach", "how, and why"),
    ("Statistics plan", "test(s) and thresholds"),
    ("Positive controls", "must show the expected effect"),
    ("Negative controls", "should not score"),
    ("Decision rule", "every reading … named in advance"),
    ("Design comparability", "what each arm is compared against"),
]
FRAMING_FOOTER = "controls pass → method frozen → targets scored once, last."

def icon_cards(s, kind, x, y, c):
    """24x24 icons for the Figure 1 cards; falls back to icon() for the shared kinds."""
    g = f'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "kg_lookup":       # database + magnifier: look it up in the KG
        s.add(f'<g {g}><ellipse cx="{x + 9}" cy="{y + 5}" rx="7.5" ry="3"/>'
              f'<path d="M{x + 1.5},{y + 5} V{y + 18} a7.5,3 0 0 0 9,2.9"/>'
              f'<path d="M{x + 16.5},{y + 5} V{y + 9}"/>'
              f'<path d="M{x + 1.5},{y + 11.5} a7.5,3 0 0 0 9,2.9"/></g>'
              f'<circle cx="{x + 16}" cy="{y + 15}" r="5" fill="#fff" stroke="{c}" '
              f'stroke-width="2"/>'
              f'<path d="M{x + 19.5},{y + 18.5} L{x + 23.5},{y + 22.5}" fill="none" '
              f'stroke="{c}" stroke-width="3" stroke-linecap="round"/>')
    elif kind == "clipboard_lock":  # the plan, locked
        s.add(f'<g {g}><rect x="{x + 3}" y="{y + 3}" width="16" height="20" rx="2"/>'
              f'<rect x="{x + 7}" y="{y + 1}" width="8" height="4" rx="1" fill="#fff"/>'
              f'<path d="M{x + 7},{y + 10} H{x + 15} M{x + 7},{y + 14} H{x + 11}"/>'
              f'<path d="M{x + 16},{y + 15} V{y + 13} a3,3 0 0 1 6,0 V{y + 15}" fill="#fff"/></g>'
              f'<rect x="{x + 14}" y="{y + 15}" width="10" height="8" rx="1.5" fill="{c}"/>')
    elif kind == "flask_check":     # the computation, checked
        s.add(f'<g {g}><path d="M{x + 6},{y + 2} H{x + 14} M{x + 8},{y + 2} V{y + 9} '
              f'L{x + 2},{y + 21} a1.5,1.5 0 0 0 1.4,2 H{x + 12} M{x + 12},{y + 2} V{y + 9} '
              f'L{x + 14},{y + 13}"/></g>'
              f'<circle cx="{x + 18}" cy="{y + 18}" r="6" fill="{c}"/>'
              f'<path d="M{x + 15},{y + 18} L{x + 17.2},{y + 20.2} L{x + 21},{y + 15.8}" '
              f'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" '
              f'stroke-linejoin="round"/>')
    elif kind == "roles":           # three figures: runs, judges, reviews
        for cx in (x + 4, x + 12, x + 20):
            s.add(f'<g {g}><circle cx="{cx}" cy="{y + 8}" r="3"/>'
                  f'<path d="M{cx - 4},{y + 21} V{y + 17} a4,4 0 0 1 8,0 V{y + 21}"/></g>')
    elif kind == "person":
        person_icon(s, x, y, c)
    elif kind == "commits":
        icon_commits(s, x, y, c)
    elif kind == "gear":
        import math
        teeth = "".join(
            f'<path d="M{x + 12 + 7.5 * math.cos(a):.2f},{y + 12 + 7.5 * math.sin(a):.2f} '
            f'L{x + 12 + 11 * math.cos(a):.2f},{y + 12 + 11 * math.sin(a):.2f}" stroke="{c}" '
            f'stroke-width="3.4" stroke-linecap="round"/>'
            for a in (i * math.pi / 4 for i in range(8)))
        s.add(teeth + f'<circle cx="{x + 12}" cy="{y + 12}" r="7.5" fill="none" stroke="{c}" '
              f'stroke-width="2.2"/><circle cx="{x + 12}" cy="{y + 12}" r="2.8" fill="{c}"/>')
    else:
        icon(s, kind, x, y, c)


def _card_layout(card, variant, w):
    """Text blocks and total height of one card; w = card width."""
    inner = w - 32
    danger = f"against: {card['danger']}" + (f" — {card['gloss']}" if variant == "b" else "")
    blocks = dict(
        # k: average glyph width / size, measured on the render (regular 0.45, italic 0.48)
        danger=wrap(danger, inner, 13, k=0.46),
        quote=wrap(f"“{card['quote']}”", inner, 14, k=0.5),
        how=wrap(card["how"], inner, 13, k=0.46),
    )
    h = (20 + 24                                   # stage tag, title
         + 20 + len(blocks["danger"]) * 13 * 1.28  # danger line(s)
         + 6 + len(blocks["quote"]) * 14 * 1.28    # quote
         + 12 + len(blocks["how"]) * 13 * 1.28     # rule + how line(s)
         + 8)
    return blocks, h


def figure1_cards(variant):
    """New Figure 1: six safeguard cards (3 x 2) inside the researcher's frame.
    variant 'a' = terse danger line (chosen); 'b' = danger line with a gloss (not rendered)."""
    W, fx, fw = 960, 12, 936            # canvas; frame x and width
    cols, gap, pad = 3, 12, 16
    cw = (fw - 2 * pad - (cols - 1) * gap) / cols
    fy = 22                             # frame top (labels sit on it)
    rows = [CARDS[i:i + cols] for i in range(0, len(CARDS), cols)]
    lays = [[_card_layout(c, variant, cw) for c in row] for row in rows]
    rh = [max(h for _, h in row) for row in lays]
    H = fy + 26 + sum(rh) + gap * (len(rows) - 1) + 26 + 22
    s = SVG(W, round(H))

    fh = H - fy - 22
    s.rect(fx, fy, fw, fh, stroke=ORANGE, fill=BG, rx=18, sw=2.5)

    def pill(x, y, txt, anchor):
        tw = len(txt) * 14 * 0.52 + 24
        x0 = x if anchor == "start" else x - tw
        s.rect(x0, y - 13, tw, 26, stroke=ORANGE, fill=tint(ORANGE, 0.14), rx=13, sw=1.5)
        s.text(x0 + tw / 2, y + 5, txt, size=14, weight="bold", anchor="middle")

    pill(fx + 22, fy, "The researcher approves every step; the AI never moves on alone", "start")
    pill(fx + fw - 22, fy + fh, "Everything is on the record", "end")
    note = "quotes: Spock’s instructions to the AI"
    nw = len(note) * 13 * 0.5 + 14
    s.rect(fx + fw - 22 - nw, fy - 9, nw, 18, stroke="none", fill=BG, rx=0)
    s.text(fx + fw - 22 - nw / 2, fy + 4.5, note, size=13, fill=INK2, anchor="middle",
           style="italic")

    y = fy + 26
    for row, lay, h in zip(rows, lays, rh):
        for i, (card, (blocks, _)) in enumerate(zip(row, lay)):
            x, c = fx + pad + i * (cw + gap), card["color"]
            tx = x + 16
            # thick left edge that follows the rounded corners: colour, tint over it, outline
            s.rect(x, y, cw, h, stroke="none", fill=c)
            s.rect(x + 4, y, cw - 4, h, stroke="none", fill=tint(c, 0.06))
            s.rect(x, y, cw, h, stroke=c, fill="none", sw=1.5)
            assert MIN_FONT == 13      # stage tag sits at the font floor; lighter, not smaller
            s.add(f'<text x="{tx}" y="{y + 20}" font-size="13" letter-spacing="1.2" '
                  f'fill="{INK2}">{escape(card["stage"].upper())}</text>')
            k = 1.45                   # icons enlarged from their 24-unit grid
            s.add(f'<g transform="translate({x + cw - 14 - 24 * k},{y + 12}) scale({k})">')
            icon_cards(s, card["icon"], 0, 0, c)
            s.add('</g>')
            assert len(wrap(card["title"], cw - 32 - 24 * k - 6, 17)) == 1, card["title"]
            s.text(tx, y + 44, card["title"], size=17, weight="bold", fill=c)
            yy = y + 64
            for ln in blocks["danger"]:
                s.text(tx, yy, ln, size=13, fill=RED_TXT)
                yy += 13 * 1.28
            yy += 6
            for ln in blocks["quote"]:
                s.text(tx, yy, ln, size=14, style="italic")
                yy += 14 * 1.28
            s.add(f'<path d="M{tx},{yy - 6} H{x + cw - 16}" stroke="{tint(c, 0.4)}" '
                  f'stroke-width="1"/>')
            yy += 12
            for ln in blocks["how"]:
                s.text(tx, yy, ln, size=13, fill=INK)
                yy += 13 * 1.28
            assert yy - 13 * 1.28 + 8 <= y + h + 0.5, (card["title"], yy, y + h)
        y += h + gap

    s.save("drafts/fig1_concepts_cards.svg")


def figure1b():
    s = SVG(960, 706)
    xr, wr = 12, 300          # problem column
    xc, wc = 352, 596         # safeguard column
    s.rect(xr, 8, wr, 32, stroke="none", fill=RED, rx=6)
    s.text(xr + 14, 30, "What can go wrong", size=16, weight="bold", fill="#fff")
    s.rect(xc, 8, wc, 32, stroke="none", fill=INK, rx=6)
    s.text(xc + 16, 30, "How Spock prevents it", size=16, weight="bold", fill="#fff")
    s.text(xc + wc - 14, 30, "quoted from its instructions to the AI", size=13,
           fill="#e6e6e3", anchor="end", style="italic")

    y, rh, gap = 54, 92, 8
    for (prob, gloss), (_, _, concept, _, quote, src), c, ic in zip(
            PROBLEMS, ROWS, COLORS_1B, ICONS_1B):
        s.rect(xr, y, wr, rh, stroke=RED, fill=tint(RED, 0.08), sw=1.2, dash="5 3")
        warn_icon(s, xr + 12, y + 13)
        s.text(xr + 42, y + 29, prob, size=16, weight="bold", fill=RED_TXT)
        s.para(xr + 14, y + 54, gloss, wr - 26, size=14, fill=INK2)

        s.arrow([(xr + wr + 6, y + rh / 2), (xc - 8, y + rh / 2)], INK2, sw=2)

        s.rect(xc, y, wc, rh, stroke=c, fill=tint(c, 0.06), sw=1.5)
        s.add(f'<rect x="{xc}" y="{y}" width="4" height="{rh}" fill="{c}"/>')
        s.text(xc + 16, y + 25, concept, size=16, weight="bold", fill=c)
        icon(s, ic, xc + wc - 38, y + 10, c)
        yy = s.para(xc + 16, y + 47, f"“{quote}”", wc - 30, size=14, style="italic")
        s.text(xc + 16, yy + 1, src, size=13, fill=INK2)
        y += rh + gap

    s.rect(xr, y + 4, xc + wc - xr, 38, stroke=INK2, fill=tint(INK2, 0.08), rx=19)
    s.text((xr + xc + wc) / 2, y + 28, "Throughout: the researcher agrees each step's scope "
           "and approves it; the assistant never closes a step alone.",
           size=14, weight="bold", fill=INK, anchor="middle")
    s.save("drafts/fig1b_concepts.svg")


# ---------------------------------------------------------------- Figure 1c
# Six safeguards, ordered by research stage so the rows map onto Figure 2e.
# (stage, problem, gloss, safeguard, colour, icon, verbatim quote, how it is enforced)
# Quote sources: SKILL.md Rules 1, 5, 9 and the Plan framing; references/research-notebook.md
# (toy-data verification); references/step-protocol.md GATE C.
ROWS_1C = [
    ("PLAN", "AI states facts from memory",
     "gene names, values and experiments are recalled, not queried, and may be wrong",
     "Grounded in the knowledge graph (KG)", BLUE, "database",
     "Every claim must trace to a KG query. Never rely on intrinsic knowledge for data.",
     "Each finding is tagged by source; gaps in the KG are flagged, not filled"),
    ("PLAN", "Criteria fitted to the result",
     "success is defined after seeing the data, so any outcome can pass",
     "Pre-registered framing", SLATE, "lock",
     "The validation set says what a hit looks like; this [expected-negative] says what a "
     "miss looks like.",
     "Also fixed: the statistics plan · changed only by a recorded reopening · nulls reported"),
    ("METHOD", "Silent errors in the method",
     "the tests pass, yet the code is wrong on the real data files",
     "Methods verified before use", TEAL, "check",
     "Create small synthetic input, compute expected output by hand, run the utility, compare.",
     "Then a pilot against an independent answer key, and a random sample of every bin"),
    ("ANALYSIS", "Grading one's own work",
     "the AI that produced a result also judges it, and misses its holes",
     "Doing, judging and reviewing kept apart", VIOLET, "scales",
     "The author who wrote the story cannot reliably see its holes; a fresh reader of the "
     "data files can.",
     "A coding agent runs scripts, the main agent judges, a fresh-context critic reviews"),
    ("CLAIMS", "Overclaiming",
     "the wording outruns the evidence",
     "Verify before generalizing", AQUA_TXT, "magnifier",
     "Words like “all”, “every”, “systematically” … require a query against the data file, "
     "not a heatmap glance.",
     "Numbers and direction first; interpretive words wait for the evaluation step"),
    ("RECORD", "Untraceable results",
     "numbers computed in chat; earlier analyses silently overwritten",
     "Scripts and a complete history", OCHRE, "code",
     "Chat-computed statistics are unreproducible — they can't be rerun, verified, or shared.",
     "Every iteration is committed; wrong turns stay in the history, never rewritten"),
]


def figure1c():
    s = SVG(960, 722)
    xr, wr = 12, 300          # problem column
    xc, wc = 352, 596         # safeguard column
    s.rect(xr, 8, wr, 32, stroke="none", fill=RED, rx=6)
    s.text(xr + 14, 30, "What can go wrong", size=16, weight="bold", fill="#fff")
    s.rect(xc, 8, wc, 32, stroke="none", fill=INK, rx=6)
    s.text(xc + 16, 30, "How Spock prevents it", size=16, weight="bold", fill="#fff")
    s.text(xc + wc - 14, 30, "quoted from its instructions to the AI", size=13,
           fill="#e6e6e3", anchor="end", style="italic")

    y, rh, gap = 52, 96, 7
    for stage, prob, gloss, concept, c, ic, quote, how in ROWS_1C:
        s.rect(xr, y, wr, rh, stroke=RED, fill=tint(RED, 0.08), sw=1.2, dash="5 3")
        s.text(xr + 14, y + 19, stage, size=13, weight="bold", fill=INK2)
        warn_icon(s, xr + 12, y + 27)
        s.text(xr + 42, y + 43, prob, size=16, weight="bold", fill=RED_TXT)
        s.para(xr + 14, y + 66, gloss, wr - 26, size=14, fill=INK2)

        s.arrow([(xr + wr + 6, y + rh / 2), (xc - 8, y + rh / 2)], INK2, sw=2)

        s.rect(xc, y, wc, rh, stroke=c, fill=tint(c, 0.06), sw=1.5)
        s.add(f'<rect x="{xc}" y="{y}" width="4" height="{rh}" fill="{c}"/>')
        s.text(xc + 16, y + 25, concept, size=16, weight="bold", fill=c)
        icon(s, ic, xc + wc - 38, y + 10, c)
        yy = s.para(xc + 16, y + 48, f"“{quote}”", wc - 60, size=14, style="italic")
        s.text(xc + 16, yy + 3, how, size=13, fill=INK2)
        y += rh + gap

    s.rect(xr, y + 3, xc + wc - xr, 38, stroke=INK2, fill=tint(INK2, 0.08), rx=19)
    s.text((xr + xc + wc) / 2, y + 27, "Throughout: the researcher agrees each step's scope "
           "and approves it; the assistant never closes a step alone.",
           size=14, weight="bold", fill=INK, anchor="middle")
    s.save("drafts/fig1c_concepts.svg")


# ---------------------------------------------------------------- Figure 1e
# Figure 1c aligned with Figure 2h: safeguard names = the Fig 2h legend, stages = Fig 2h stages,
# plain-language enforcement lines, and the plainest verbatim quote from each rule
# (SKILL.md Rule 1; Plan step 4 "Check that the approach can work"; Two modes, control-validated
# order; research-notebook.md toy-data
# verification; step-protocol.md GATE C; Rule 9 "Describe before interpreting"; Rule 5).
ROWS_1E = [
    ("PLAN", "AI states facts from memory",
     "gene names, values and experiments are recalled rather than looked up",
     "KG data only", BLUE, "database",
     "Every claim must trace to a KG query. Never rely on intrinsic knowledge for data.",
     "Data come from the knowledge graph (KG); gaps are flagged, not filled"),
    ("PLAN", "Criteria fitted to the result",
     "success is defined after seeing the data, so any outcome can pass",
     "Criteria set first", SLATE, "lock",
     "controls pass → method frozen → targets scored once, last.",
     "Controls and decision rule fixed in the plan (Fig. 2B); anything seen earlier is exploratory"),
    ("PLAN", "Plan outruns the data",
     "success criteria are set for data or annotations that cannot deliver them",
     "Scope first", MAGENTA, "bars",
     "A quick, throwaway test … of what the data and annotations can actually tell apart.",
     "Data, annotations and controls are checked before the criteria are set"),
    ("BUILD METHOD", "Silent errors in the method",
     "the tests pass, yet the code is wrong on the real data",
     "Method tested", TEAL, "check",
     "Create small synthetic input, compute expected output by hand, run [the code], compare.",
     "Then checked against answers built independently, and on random samples of output"),
    ("ANALYSE", "Grading one's own work",
     "the AI that produced a result also judges it, and misses its holes",
     "Doing ≠ judging", VIOLET, "scales",
     "The author who wrote the story cannot reliably see its holes; a fresh reader of the "
     "data files can.",
     "One AI runs the code, another judges the output, a third, new to the work, reviews"),
    ("EVALUATE", "Overclaiming",
     "the wording outruns the evidence",
     "Claims checked", AQUA_TXT, "magnifier",
     "Numbers and direction first, interpretation second.",
     "Words such as “all” or “every” must be checked against the data first"),
    ("THROUGHOUT", "Untraceable results",
     "numbers computed in chat; earlier analyses silently overwritten",
     "Full history", OCHRE, "code",
     "Chat-computed statistics are unreproducible — they can't be rerun, verified, or shared.",
     "All computation in saved scripts; every version kept, never overwritten"),
]


def figure1e():
    s = SVG(960, 825)
    xr, wr = 12, 300
    xc, wc = 352, 596
    s.rect(xr, 8, wr, 32, stroke="none", fill=RED, rx=6)
    s.text(xr + 14, 30, "What can go wrong", size=16, weight="bold", fill="#fff")
    s.rect(xc, 8, wc, 32, stroke="none", fill=INK, rx=6)
    s.text(xc + 16, 30, "How Spock prevents it", size=16, weight="bold", fill="#fff")
    s.text(xc + wc - 14, 30, "quoted from its instructions to the AI", size=13,
           fill="#e6e6e3", anchor="end", style="italic")

    y, rh, gap = 52, 96, 7
    for stage, prob, gloss, concept, c, ic, quote, how in ROWS_1E:
        s.rect(xr, y, wr, rh, stroke=RED, fill=tint(RED, 0.08), sw=1.2, dash="5 3")
        s.text(xr + 14, y + 19, stage, size=13, weight="bold", fill=INK2)
        warn_icon(s, xr + 12, y + 27)
        s.text(xr + 42, y + 43, prob, size=16, weight="bold", fill=RED_TXT)
        s.para(xr + 14, y + 66, gloss, wr - 26, size=14, fill=INK)

        s.arrow([(xr + wr + 6, y + rh / 2), (xc - 8, y + rh / 2)], INK2, sw=2)

        s.rect(xc, y, wc, rh, stroke=c, fill=tint(c, 0.06), sw=1.5)
        s.add(f'<rect x="{xc}" y="{y}" width="4" height="{rh}" fill="{c}"/>')
        s.text(xc + 16, y + 25, concept, size=16, weight="bold", fill=c)
        icon(s, ic, xc + wc - 38, y + 10, c)
        yy = s.para(xc + 16, y + 48, f"“{quote}”", wc - 60, size=14, style="italic")
        s.text(xc + 16, yy + 3, how, size=13, fill=INK)
        y += rh + gap

    s.rect(xr, y + 3, xc + wc - xr, 38, stroke=INK2, fill=tint(INK2, 0.08), rx=19)
    s.text((xr + xc + wc) / 2, y + 27, "Throughout: the researcher approves every plan and "
           "every stage; the AI never moves on alone.",
           size=14, weight="bold", fill=INK, anchor="middle")
    s.save("drafts/fig1e_concepts.svg")


# ---------------------------------------------------------------- Figure 2f
COLORS_1C = dict((r[5], r[4]) for r in ROWS_1C)   # icon kind -> safeguard colour (Fig 1c)


def icon_badge(s, kind, cx, cy, r=11, c=None):
    """Fig 1c safeguard icon in a white disc ringed in its colour."""
    c = c or COLORS_1C[kind]
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{c}" stroke-width="1.8"/>')
    k = (r * 1.35) / 24
    s.add(f'<g transform="translate({cx - 12 * k},{cy - 12 * k}) scale({k})">')
    icon(s, kind, 0, 0, c)
    s.add("</g>")


def figure2f():
    """The research process as a swimlane flowchart: one lane per actor, the Plan, the lock,
    and one Run milestone expanded (methods, analysis and evaluation each repeat it). Badges
    mark where each Figure 1c safeguard acts. Sources: SKILL.md Rule 8,
    references/step-protocol.md (gates, GATE C, reopen and redo paths), .claude/agents/*.md."""
    W, H = 960, 646
    s = SVG(W, H)

    def node(x, y, w, h, lines, c, size=13):
        s.rect(x, y, w, h, stroke=c, fill=tint(c, 0.12), rx=7, sw=1.5)
        y0 = y + h / 2 - (len(lines) - 1) * size * 0.62 + size * 0.36
        for i, ln in enumerate(lines):
            s.text(x + w / 2, y0 + i * size * 1.24, ln, size=size, fill=INK, anchor="middle",
                   weight="bold" if i == 0 else "normal")

    def diamond(cx, cy, label, c, hw=40, hh=30):
        s.add(f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
              f'fill="{tint(c, 0.15)}" stroke="{c}" stroke-width="1.6"/>')
        s.text(cx, cy + 4.5, label, size=13, weight="bold", anchor="middle")

    def label(x, y, t, anchor="start", fill=INK2, bg=False):
        if bg:
            w = len(t) * 6.4 + 8
            x0 = {"start": x - 4, "middle": x - w / 2, "end": x - w + 4}[anchor]
            s.rect(x0, y - 12, w, 17, stroke="none", fill="#fff", rx=3)
        s.text(x, y, t, size=13, fill=fill, anchor=anchor, style="italic")

    def commit(x, y):
        s.add(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="{OCHRE}" '
              f'stroke-width="2.4"/>')

    def vtext(x, y, t, c, size=14):
        s.add(f'<text x="0" y="0" font-size="{size}" font-weight="bold" fill="{c}" '
              f'text-anchor="middle" transform="translate({x},{y}) rotate(-90)">'
              f'{escape(t)}</text>')

    # lanes
    lanes = [("Researcher", ORANGE, 50, 120), ("Main agent", INK2, 170, 140),
             ("Coding agent", AQUA_TXT, 310, 110), ("Critic agent", VIOLET, 420, 110)]
    for name, c, y, h in lanes:
        s.rect(12, y, W - 24, h, stroke="none", fill=tint(c, 0.06), rx=0)
        s.add(f'<line x1="12" y1="{y + h}" x2="{W - 12}" y2="{y + h}" stroke="{LINE}"/>')
        s.add(f'<rect x="12" y="{y}" width="4" height="{h}" fill="{c}"/>')
        vtext(44, y + h / 2, name, c)
    s.add(f'<line x1="72" y1="50" x2="72" y2="530" stroke="{LINE}"/>')

    # phase headers
    s.rect(80, 10, 302, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(231, 30, "PLAN", size=14, weight="bold", anchor="middle")
    s.rect(424, 10, 524, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(686, 30, "RUN — one milestone; methods, analysis, evaluation each repeat it",
           size=14, weight="bold", anchor="middle")

    # ---- Plan
    node(88, 88, 104, 44, ["Research", "question"], ORANGE)
    node(88, 212, 108, 56, ["List KG entries", "by query, not", "from memory"], INK2)
    node(210, 212, 112, 56, ["Write framing:", "hit, miss,", "statistics plan"], INK2)
    node(210, 447, 112, 56, ["Critic reads", "the plan cold"], VIOLET)
    diamond(346, 110, "agree?", ORANGE, hw=34)
    s.arrow([(140, 132), (140, 210)])
    s.arrow([(196, 240), (208, 240)])
    s.arrow([(266, 268), (266, 445)])
    s.arrow([(322, 475), (346, 475), (346, 142)])
    s.arrow([(312, 110), (238, 110), (238, 210)], dash="5 3")
    label(275, 102, "changes", anchor="middle")
    label(340, 336, "delta pass", anchor="end", fill=VIOLET)
    label(340, 352, "after each", anchor="end", fill=VIOLET)
    label(340, 368, "change", anchor="end", fill=VIOLET)
    s.text(170, 370, "not used in planning", size=13, fill=INK2, anchor="middle",
           style="italic")
    icon_badge(s, "database", 199, 207)
    icon_badge(s, "lock", 325, 207)

    # ---- the lock
    s.rect(392, 50, 22, 480, stroke="none", fill=INK, rx=4)
    vtext(407, 300, "PROPOSAL LOCKED", "#fff", size=13)
    s.arrow([(380, 110), (390, 110)], INK, sw=2)
    commit(385, 96)
    icon_badge(s, "lock", 403, 66)

    # ---- Run (one milestone)
    node(428, 88, 100, 44, ["Agree the", "scope"], ORANGE)
    node(428, 337, 130, 56, ["Run scripts and", "KG queries; return", "files + facts only"],
         AQUA_TXT)
    node(588, 212, 116, 56, ["Read the real", "files; judge what", "they show"], INK2)
    node(724, 447, 118, 56, ["Fresh critic", "re-checks claims", "against the files"], VIOLET)
    diamond(890, 110, "approve?", ORANGE, hw=44)

    s.arrow([(478, 132), (478, 335)])
    s.arrow([(558, 365), (620, 365), (620, 270)])
    label(589, 358, "manifest", anchor="middle")
    s.arrow([(588, 232), (534, 232), (534, 335)], dash="5 3")
    label(540, 290, "follow-ups")
    s.arrow([(704, 250), (783, 250), (783, 445)])
    s.arrow([(724, 490), (664, 490), (664, 270)], dash="5 3")
    label(656, 452, "blockers: fix,", anchor="end")
    label(656, 468, "or rebut with data", anchor="end")
    s.arrow([(842, 475), (890, 475), (890, 142)])
    label(896, 320, "clean", fill=VIOLET)
    s.arrow([(890, 80), (890, 68), (478, 68), (478, 86)], dash="5 3")
    label(684, 63, "no: iterate within the milestone, or redo it", anchor="middle")
    s.arrow([(934, 110), (947, 110)], INK, sw=2)
    label(940, 100, "yes", anchor="middle")
    commit(940, 124)
    commit(588, 268)

    # reopen path: a data reveal reopens the locked plan, on the record
    s.arrow([(646, 210), (646, 186), (296, 186), (296, 210)], INK, dash="2 3", sw=1.6)
    label(548, 203, "data contradict the plan → recorded reopening", anchor="middle",
          fill=INK, bg=True)

    icon_badge(s, "check", 425, 332)
    icon_badge(s, "database", 561, 332)
    icon_badge(s, "code", 561, 398)
    icon_badge(s, "magnifier", 708, 207)
    icon_badge(s, "scales", 846, 442)

    # ---- legend
    y = 556
    s.text(24, y + 5, "Safeguards (Fig. 1):", size=13, weight="bold")
    x = 164
    for kind, t in [("database", "KG only"), ("lock", "pre-registered"),
                    ("check", "methods tested"), ("scales", "roles kept apart"),
                    ("magnifier", "verify claims"), ("code", "scripts + history")]:
        icon_badge(s, kind, x + 10, y, r=10)
        s.text(x + 26, y + 5, t, size=13, fill=INK)
        x += 129
    y = 586
    commit(30, y)
    s.text(42, y + 5, "commit: every iteration and approval, never amended", size=13)
    s.arrow([(420, y), (460, y)], INK2, dash="5 3")
    s.text(468, y + 5, "loops back", size=13)
    s.arrow([(572, y), (612, y)], INK, dash="2 3", sw=1.6)
    s.text(620, y + 5, "reopening the locked plan", size=13)
    s.rect(12, 606, W - 24, 28, stroke="none", fill=tint(ORANGE, 0.14), rx=14)
    s.text(W / 2, 625, "The researcher's gates (orange) open and close every step; "
           "no agent closes a step alone.", size=13, weight="bold", anchor="middle")
    s.save("drafts/fig2f_process_swimlanes.svg")


# ---------------------------------------------------------------- Figure 2g
def figure2g():
    """Figure 2f simplified: two lanes (researcher, AI); the coding agent and the critic are
    steps in the AI lane; only the three loops that matter for validity are drawn."""
    W, H = 960, 428
    s = SVG(W, H)

    def node(x, y, w, h, lines, c, size=13):
        s.rect(x, y, w, h, stroke=c, fill=tint(c, 0.12), rx=7, sw=1.5)
        y0 = y + h / 2 - (len(lines) - 1) * size * 0.62 + size * 0.36
        for i, ln in enumerate(lines):
            s.text(x + w / 2, y0 + i * size * 1.24, ln, size=size, fill=INK, anchor="middle",
                   weight="bold" if i == 0 else "normal")

    def diamond(cx, cy, label, c, hw=40, hh=28):
        s.add(f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
              f'fill="{tint(c, 0.15)}" stroke="{c}" stroke-width="1.6"/>')
        s.text(cx, cy + 4.5, label, size=13, weight="bold", anchor="middle")

    def label(x, y, t, anchor="start", fill=INK2, bg=False):
        if bg:
            w = len(t) * 6.4 + 8
            x0 = {"start": x - 4, "middle": x - w / 2, "end": x - w + 4}[anchor]
            s.rect(x0, y - 12, w, 17, stroke="none", fill="#fff", rx=3)
        s.text(x, y, t, size=13, fill=fill, anchor=anchor, style="italic")

    def commit(x, y):
        s.add(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="{OCHRE}" '
              f'stroke-width="2.4"/>')

    def vtext(x, y, t, c, size=14):
        s.add(f'<text x="0" y="0" font-size="{size}" font-weight="bold" fill="{c}" '
              f'text-anchor="middle" transform="translate({x},{y}) rotate(-90)">'
              f'{escape(t)}</text>')

    # lanes
    for name, c, y, h in [("Researcher", ORANGE, 50, 110), ("AI", INK2, 160, 150)]:
        s.rect(12, y, W - 24, h, stroke="none", fill=tint(c, 0.06), rx=0)
        s.add(f'<line x1="12" y1="{y + h}" x2="{W - 12}" y2="{y + h}" stroke="{LINE}"/>')
        s.add(f'<rect x="12" y="{y}" width="4" height="{h}" fill="{c}"/>')
        vtext(44, y + h / 2, name, c)
    s.add(f'<line x1="72" y1="50" x2="72" y2="310" stroke="{LINE}"/>')

    # phase headers
    s.rect(80, 10, 302, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(231, 30, "PLAN", size=14, weight="bold", anchor="middle")
    s.rect(424, 10, 524, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(686, 30, "RUN — repeated for methods, analysis, evaluation",
           size=14, weight="bold", anchor="middle")

    # ---- Plan
    node(88, 83, 100, 44, ["Research", "question"], ORANGE)
    node(88, 207, 124, 56, ["Ground in the KG;", "write the framing"], INK2)
    node(234, 207, 100, 56, ["Fresh critic", "reviews plan"], VIOLET)
    diamond(284, 105, "agree?", ORANGE, hw=36)
    s.arrow([(138, 127), (138, 205)])
    s.arrow([(212, 235), (232, 235)])
    s.arrow([(284, 207), (284, 135)])
    s.arrow([(248, 105), (200, 105), (200, 205)], dash="5 3")
    label(224, 97, "changes", anchor="middle")
    icon_badge(s, "database", 108, 207)
    icon_badge(s, "lock", 212, 207)

    # ---- the lock
    s.rect(392, 50, 22, 260, stroke="none", fill=INK, rx=4)
    vtext(407, 180, "PROPOSAL LOCKED", "#fff", size=13)
    s.arrow([(320, 105), (390, 105)], INK, sw=2)
    label(356, 97, "yes", anchor="middle")
    commit(356, 118)

    # ---- Run
    node(432, 83, 96, 44, ["Agree the", "scope"], ORANGE)
    node(432, 207, 124, 56, ["Coding agent runs", "scripts; returns files"], AQUA_TXT)
    node(578, 207, 120, 56, ["Main AI reads the", "files and judges"], INK2)
    node(720, 207, 104, 56, ["Fresh critic", "checks claims"], VIOLET)
    diamond(884, 105, "approve?", ORANGE, hw=44)
    s.arrow([(480, 127), (480, 205)])
    s.arrow([(556, 235), (576, 235)])
    s.arrow([(698, 235), (718, 235)])
    s.arrow([(824, 235), (884, 235), (884, 135)])
    s.arrow([(884, 77), (884, 64), (480, 64), (480, 81)], dash="5 3")
    label(682, 58, "no: iterate, or redo the milestone", anchor="middle")
    s.arrow([(928, 105), (947, 105)], INK, sw=2)
    label(936, 136, "yes", anchor="middle")
    commit(938, 120)
    icon_badge(s, "check", 452, 207)
    icon_badge(s, "code", 556, 207)
    icon_badge(s, "magnifier", 698, 207)
    icon_badge(s, "scales", 824, 207)

    # reopen path
    s.arrow([(638, 263), (638, 288), (160, 288), (160, 265)], INK, dash="2 3", sw=1.6)
    label(560, 302, "data contradict the plan → recorded reopening", anchor="middle",
          fill=INK)

    # ---- legend
    y = 338
    s.text(24, y + 5, "Safeguards (Fig. 1):", size=13, weight="bold")
    x = 164
    for kind, t in [("database", "KG only"), ("lock", "pre-registered"),
                    ("check", "methods tested"), ("scales", "roles kept apart"),
                    ("magnifier", "verify claims"), ("code", "scripts + history")]:
        icon_badge(s, kind, x + 10, y, r=10)
        s.text(x + 26, y + 5, t, size=13, fill=INK)
        x += 129
    y = 366
    commit(30, y)
    s.text(42, y + 5, "commit: every iteration and approval, never amended", size=13)
    s.arrow([(420, y), (460, y)], INK2, dash="5 3")
    s.text(468, y + 5, "loops back", size=13)
    s.arrow([(572, y), (612, y)], INK, dash="2 3", sw=1.6)
    s.text(620, y + 5, "reopening the locked plan", size=13)
    s.rect(12, 388, W - 24, 28, stroke="none", fill=tint(ORANGE, 0.14), rx=14)
    s.text(W / 2, 407, "The researcher's gates (orange) open and close every step; "
           "the AI never closes a step alone.", size=13, weight="bold", anchor="middle")
    s.save("drafts/fig2g_process_simple.svg")


# ---------------------------------------------------------------- Figure 2h
# Reader-facing Figure 2g (panel A) plus panel B: what the frozen plan fixes in advance,
# shown on a worked example. Panel B source:
# analyses/2026-11-03-ntca_urea_response/proposal.md (Framing) and its plan commits
# (decision rule committed 792866c -> approved 71fc4ab -> control added 1958831 -> a reviewer
# saw MED4 ntcA during the delta pass; only the controls changed, disclosed -> re-approved 4236f21).
FRAMING_EXAMPLE = [
    ("Hypothesis", "the gene switches on with urea"),
    ("Positive control", "urea-use genes must switch on"),
    ("Negative control", "growth genes must stay flat"),
    ("Statistics plan", "no new test; the original study's verdicts"),
    ("Decision rule", "four outcomes, named in advance"),
    ("Fair comparison", "each strain vs its own control"),
]


def figure2h():
    W, H = 960, 622
    s = SVG(W, H)

    def node(x, y, w, h, lines, c, size=13):
        # uniform weight: node text is one sentence wrapped over lines, so no line is a title
        s.rect(x, y, w, h, stroke=c, fill=tint(c, 0.12), rx=7, sw=1.5)
        y0 = y + h / 2 - (len(lines) - 1) * size * 0.62 + size * 0.36
        for i, ln in enumerate(lines):
            s.text(x + w / 2, y0 + i * size * 1.24, ln, size=size, fill=INK, anchor="middle")

    def diamond(cx, cy, label, c, hw=40, hh=28):
        s.add(f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
              f'fill="{tint(c, 0.15)}" stroke="{c}" stroke-width="1.6"/>')
        s.text(cx, cy + 4.5, label, size=13, weight="bold", anchor="middle")

    def label(x, y, t, anchor="start", fill=INK2):
        s.text(x, y, t, size=13, fill=fill, anchor=anchor, style="italic")

    def commit(x, y):
        s.add(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="{OCHRE}" '
              f'stroke-width="2.4"/>')

    def vtext(x, y, t, c, size=14):
        s.add(f'<text x="0" y="0" font-size="{size}" font-weight="bold" fill="{c}" '
              f'text-anchor="middle" transform="translate({x},{y}) rotate(-90)">'
              f'{escape(t)}</text>')

    def panel_letter(x, y, t):
        s.text(x, y, t, size=18, weight="bold")

    # ================= panel A: the process
    panel_letter(14, 31, "A")
    s.rect(80, 10, 326, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(243, 30, "1 · Plan the study", size=14, weight="bold", anchor="middle")
    s.rect(446, 10, 502, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(697, 30, "2 · Run it, stage by stage: build the method, analyse, evaluate",
           size=14, weight="bold", anchor="middle")

    for name, c, y, h in [("Researcher", ORANGE, 50, 110), ("AI assistant", INK2, 160, 150)]:
        s.rect(12, y, W - 24, h, stroke="none", fill=tint(c, 0.06), rx=0)
        s.add(f'<line x1="12" y1="{y + h}" x2="{W - 12}" y2="{y + h}" stroke="{LINE}"/>')
        s.add(f'<rect x="12" y="{y}" width="4" height="{h}" fill="{c}"/>')
        vtext(44, y + h / 2, name, c)
    s.add(f'<line x1="72" y1="50" x2="72" y2="310" stroke="{LINE}"/>')

    # plan: three boxes, 18-unit gaps (same as the run lane)
    node(84, 83, 96, 44, ["Research", "question"], ORANGE)
    node(84, 200, 96, 70, ["Explore what", "the data can", "show"], INK2)
    node(198, 200, 92, 70, ["Set success", "criteria", "(see B)"], INK2)
    node(308, 200, 96, 70, ["AI reviewer,", "new to the", "work, checks", "the plan"], VIOLET)
    diamond(334, 105, "approve?", ORANGE, hw=40)
    s.arrow([(132, 127), (132, 198)])
    s.arrow([(180, 235), (196, 235)])
    s.arrow([(290, 235), (306, 235)])
    s.arrow([(334, 200), (334, 135)])
    s.arrow([(294, 105), (244, 105), (244, 198)], dash="5 3")
    label(269, 97, "revise", anchor="middle")
    icon_badge(s, "database", 100, 200)
    icon_badge(s, "bars", 180, 200, c=MAGENTA)
    icon_badge(s, "lock", 290, 200)

    # freeze
    s.rect(416, 50, 22, 260, stroke="none", fill=INK, rx=4)
    vtext(431, 180, "PLAN FROZEN", "#fff", size=13)
    s.arrow([(374, 105), (414, 105)], INK, sw=2)
    label(394, 97, "yes", anchor="middle")
    commit(394, 118)

    # run
    node(452, 80, 100, 50, ["Agree what this", "stage will do"], ORANGE)
    node(452, 200, 124, 70, ["Coding AI runs", "the analysis code;", "returns output files"],
         AQUA_TXT)
    node(594, 200, 118, 70, ["Main AI reads", "the output files", "and judges them"], INK2)
    node(730, 200, 108, 70, ["AI reviewer,", "new to the work,", "re-checks claims"], VIOLET)
    diamond(890, 105, "approve?", ORANGE, hw=42)
    s.arrow([(502, 130), (502, 198)])
    s.arrow([(576, 235), (592, 235)])
    s.arrow([(712, 235), (728, 235)])
    s.arrow([(838, 235), (890, 235), (890, 135)])
    s.arrow([(890, 77), (890, 64), (502, 64), (502, 78)], dash="5 3")
    label(696, 58, "no: revise, or redo this stage", anchor="middle")
    s.arrow([(932, 105), (947, 105)], INK, sw=2)
    label(940, 92, "yes", anchor="middle")
    commit(940, 120)
    icon_badge(s, "check", 470, 200)
    icon_badge(s, "code", 576, 200)
    icon_badge(s, "magnifier", 712, 200)
    icon_badge(s, "scales", 838, 200)

    s.arrow([(653, 270), (653, 290), (244, 290), (244, 272)], INK, dash="2 3", sw=1.6)
    label(696, 304, "results contradict the plan → plan reopened; the change is recorded",
          anchor="middle", fill=INK)

    # ================= legend (applies to panel A): an aligned grid, columns sized to text
    y = 330
    s.text(24, y + 5, "Safeguards (Fig. 1):", size=13, weight="bold")
    items = [("database", "KG data only", None), ("bars", "scope first", MAGENTA),
             ("lock", "criteria set first", None), ("check", "method tested", None),
             ("scales", "doing ≠ judging", None), ("magnifier", "claims checked", None),
             ("code", "full history", None)]
    ncol = 4
    colw = [max(len(items[i][1]) for i in range(c, len(items), ncol)) * 7 + 58
            for c in range(ncol)]
    for i, (kind, t, c) in enumerate(items):
        x = 160 + sum(colw[:i % ncol])
        yy = y + (i // ncol) * 26
        icon_badge(s, kind, x + 10, yy, r=10, c=c)
        s.text(x + 26, yy + 5, t, size=13, fill=INK)
    y = 384
    commit(30, y)
    s.text(42, y + 5, "saved to version history; never overwritten", size=13)
    s.arrow([(360, y), (400, y)], INK2, dash="5 3")
    s.text(408, y + 5, "revision loop", size=13)
    s.arrow([(530, y), (570, y)], INK, dash="2 3", sw=1.6)
    s.text(578, y + 5, "reopening the frozen plan", size=13)

    # ================= panel B: the frozen plan, drawn as a document (not a diagram)
    top, x0, x1, fold = 414, 12, W - 12, 18
    bot = top + 150
    s.add(f'<path d="M{x0},{top} H{x1 - fold} L{x1},{top + fold} V{bot} H{x0} Z" '
          f'fill="{tint(SLATE, 0.05)}" stroke="{SLATE}" stroke-width="1.5"/>')
    s.add(f'<path d="M{x1 - fold},{top} V{top + fold} H{x1}" fill="{tint(SLATE, 0.25)}" '
          f'stroke="{SLATE}" stroke-width="1.5"/>')
    s.add(f'<path d="M{x0},{top} H{x1 - fold - 1} V{top + 30} H{x0} Z" fill="{SLATE}"/>')
    s.text(x0 + 12, top + 21, "B", size=17, weight="bold", fill="#fff")
    s.text(x0 + 34, top + 21, "The frozen plan: fixed before the result is scored", size=15,
           weight="bold", fill="#fff")
    s.text(x1 - fold - 10, top + 21, "example: does a nitrogen-control gene switch on when "
           "bacteria are fed urea?", size=13, style="italic", fill="#fff", anchor="end")
    for i, (head, ex) in enumerate(FRAMING_EXAMPLE):
        x = x0 + 24 + (i // 3) * 462
        y = top + 56 + (i % 3) * 26
        s.rect(x, y - 11, 12, 12, stroke=SLATE, fill="#fff", rx=2, sw=1.4)
        s.add(f'<path d="M{x + 2.5},{y - 5} L{x + 5},{y - 2} L{x + 10},{y - 9}" fill="none" '
              f'stroke="{SLATE}" stroke-width="1.8" stroke-linecap="round"/>')
        s.add(f'<text x="{x + 20}" y="{y}" font-size="14" fill="{INK}">'
              f'<tspan font-weight="bold" fill="{SLATE}">{escape(head)}:</tspan> '
              f'{escape(ex)}</text>')
    s.add(f'<line x1="{x0 + 24}" y1="{top + 124}" x2="{x1 - 24}" y2="{top + 124}" '
          f'stroke="{tint(SLATE, 0.3)}"/>')
    commit(x0 + 30, top + 138)
    s.text(x0 + 44, top + 143, "History: decision rule committed and approved → control added → "
           "a reviewer saw one value → only the controls changed, disclosed → re-approved.",
           size=13, fill=INK2, style="italic")

    # ================= banner
    s.rect(12, 584, W - 24, 28, stroke="none", fill=tint(ORANGE, 0.14), rx=14)
    s.text(W / 2, 603, "The researcher approves every plan and every stage; the AI never "
           "moves on alone.", size=14, weight="bold", anchor="middle")
    s.save("drafts/fig2h_process_framing.svg")


# ---------------------------------------------------------------- Figure 2 (safeguards)
# The process (Plan -> Run) with each AI step wearing the Figure 1 card it carries, plus
# panel B: what "Pre-register the test" fixes. Spec:
# docs/superpowers/specs/2026-11-22-paper-process-figure-design.md
def card(title):
    """The Figure 1 card with this title (colour, icon, title stay in one place)."""
    return {**{c["title"]: c for c in CARDS}, **{c["title"]: c for c in CARDS5}}[title]


def figure2_safeguards():
    W = 960
    BW, BH, GAP = 112, 136, 10          # AI box width / height, gap between boxes
    AY = 172                            # AI box top
    PLAN_X = [64 + i * (BW + GAP) for i in range(4)]
    BAR_X = PLAN_X[-1] + BW + 10
    RUN_X = [BAR_X + 32 + i * (BW + GAP) for i in range(3)]
    assert RUN_X[-1] + BW <= W - 12

    # panel B layout first, so the canvas height is known
    WY, WH = 360, 50                    # write-up row (phase 3), under the lanes
    LEG_Y = WY + WH + 42                # the "on the record" legend line
    by = LEG_Y + 20
    bx, shw, RH = 40, 600, 25         # sheet x, width, row height
    bh = 34 + len(FRAMING) * RH + 10
    s = SVG(W, round(by + bh + 12))

    def vtext(x, y, t, c, size=14):
        s.add(f'<text x="0" y="0" font-size="{size}" font-weight="bold" fill="{c}" '
              f'text-anchor="middle" transform="translate({x},{y}) rotate(-90)">'
              f'{escape(t)}</text>')

    def label(x, y, t, anchor="start", fill=INK2):
        s.text(x, y, t, size=13, fill=fill, anchor=anchor, style="italic")

    def ring(x, y):                     # "on the record" (Fig 1's frame colour)
        s.add(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="{ORANGE}" '
              f'stroke-width="2.4"/>')

    def card_box(x, y, w, h, c):        # Fig 1 card treatment: thick left edge, tint, outline
        s.rect(x, y, w, h, stroke="none", fill=c, rx=8)
        s.rect(x + 4, y, w - 4, h, stroke="none", fill=tint(c, 0.06), rx=8)
        s.rect(x, y, w, h, stroke=c, fill="none", sw=1.5, rx=8)

    def ai_box(x, title, step):
        cd = card(title)
        c = cd["color"]
        card_box(x, AY, BW, BH, c)
        k = 1.1
        s.add(f'<g transform="translate({x + BW / 2 + 2 - 12 * k},{AY + 9}) scale({k})">')
        icon_cards(s, cd["icon"], 0, 0, c)
        s.add("</g>")
        cx, inner = x + BW / 2 + 2, BW - 16
        tl = wrap(cd["title"], inner, 14, k=0.56)
        assert len(tl) <= 2, tl
        ty = AY + 54 + (2 - len(tl)) * 8.5
        for i, ln in enumerate(tl):
            s.text(cx, ty + i * 17, ln, size=14, weight="bold", fill=c, anchor="middle")
        s.add(f'<path d="M{x + 12},{AY + 82} H{x + BW - 8}" stroke="{tint(c, 0.4)}"/>')
        sl = wrap(step, inner, 13, k=0.48)
        assert len(sl) <= 3, sl
        for i, ln in enumerate(sl):
            s.text(cx, AY + 100 + i * 16, ln, size=13, anchor="middle")

    def r_box(x, y, w, h, lines):       # researcher step (Fig 1's orange pill colours)
        assert all(len(ln) * 13 * 0.45 <= w - 10 for ln in lines), lines  # 0.45: measured
        s.rect(x, y, w, h, stroke=ORANGE, fill=tint(ORANGE, 0.14), rx=8)
        y0 = y + h / 2 - (len(lines) - 1) * 13 * 0.62 + 13 * 0.36
        for i, ln in enumerate(lines):
            s.text(x + w / 2, y0 + i * 13 * 1.24, ln, size=13, anchor="middle")

    def diamond(cx, cy, hw=40, hh=26):
        s.add(f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
              f'fill="{tint(ORANGE, 0.14)}" stroke="{ORANGE}" stroke-width="1.6"/>')
        s.text(cx, cy + 4.5, "approve?", size=13, weight="bold", anchor="middle")

    # ================= panel A
    s.text(14, 31, "A", size=18, weight="bold")
    px0, px1 = PLAN_X[0], PLAN_X[-1] + BW
    rx0, rx1 = RUN_X[0], W - 12
    s.rect(px0, 10, px1 - px0, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text((px0 + px1) / 2, 30, "1 · Plan the study", size=14, weight="bold", anchor="middle")
    s.rect(rx0, 10, rx1 - rx0, 30, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text((rx0 + rx1) / 2, 30, "2 · Run it ×3: build the method, analyse, evaluate", size=14,
           weight="bold", anchor="middle")
    LANE_END = 348
    for name, c, y, h in [("Researcher", ORANGE, 50, 100), ("AI", INK2, 150, LANE_END - 150)]:
        s.rect(12, y, W - 24, h, stroke="none", fill=tint(c, 0.06), rx=0)
        s.add(f'<line x1="12" y1="{y + h}" x2="{W - 12}" y2="{y + h}" stroke="{LINE}"/>')
        s.add(f'<rect x="12" y="{y}" width="4" height="{h}" fill="{c}"/>')
        vtext(38, y + h / 2, name, c)
    s.rect(BAR_X, 50, 22, LANE_END - 50, stroke="none", fill=INK, rx=4)
    vtext(BAR_X + 15, (50 + LANE_END) / 2, "PLAN FROZEN", "#fff", size=13)

    def mid(x):
        return x + BW / 2
    ym = AY + BH / 2
    # plan
    for x, (t, step) in zip(PLAN_X, [
            ("Look it up", "Show what the KG holds"),
            ("Scope first", "Check the approach can work"),
            ("Pre-register the test", "Fix controls and decision rule (B)"),
            ("Separate the roles", "Fresh AI reviews the plan")]):
        ai_box(x, t, step)
    for a, b in zip(PLAN_X, PLAN_X[1:]):
        s.arrow([(a + BW, ym), (b - 1, ym)])
    r_box(PLAN_X[0], 76, BW, 46, ["Research", "question"])
    for x in PLAN_X[:3]:                # each plan step is a dialog the researcher confirms
        s.arrow([(x + 26, 142), (x + 26, AY - 2)], ORANGE, sw=1.6, both=True)
    s.text(PLAN_X[1] + 6, 120, "a dialog: the researcher", size=13, fill=ORANGE_TXT, style="italic")
    s.text(PLAN_X[1] + 6, 136, "confirms each step", size=13, fill=ORANGE_TXT,
           style="italic")
    s.arrow([(mid(PLAN_X[0]), 122), (mid(PLAN_X[0]), AY - 2)])
    pa = mid(PLAN_X[3])
    diamond(pa, 100)
    s.arrow([(pa, AY), (pa, 128)])
    s.arrow([(pa - 40, 100), (mid(PLAN_X[2]), 100), (mid(PLAN_X[2]), AY - 2)], dash="5 3")
    label((pa - 40 + mid(PLAN_X[2])) / 2, 92, "revise", anchor="middle")
    s.arrow([(pa + 40, 100), (BAR_X - 2, 100)], INK, sw=2)
    ring((pa + 40 + BAR_X) / 2, 113)

    # run
    for x, (t, step) in zip(RUN_X, [
            ("Check the computation", "Coding AI runs it, returns files"),
            ("Claims match evidence", "Main AI reads files, judges"),
            ("Separate the roles", "Fresh AIs re-check claims and the paper")]):
        ai_box(x, t, step)
    s.arrow([(RUN_X[0] + BW, ym), (RUN_X[1] - 1, ym)])
    r_box(RUN_X[0], 76, BW, 46, ["Agree what this", "stage does"])
    s.arrow([(mid(RUN_X[0]), 122), (mid(RUN_X[0]), AY - 2)])
    r_box(RUN_X[1], 76, BW, 46, ["Explore the", "results together"])
    s.arrow([(mid(RUN_X[1]), AY), (mid(RUN_X[1]), 124)])
    xe = RUN_X[2] + 22
    s.arrow([(RUN_X[1] + BW, 99), (xe, 99), (xe, AY - 2)])
    ra = mid(RUN_X[2]) + 14
    diamond(ra, 100, hw=36)
    s.arrow([(ra, AY), (ra, 128)])
    s.arrow([(ra, 74), (ra, 70), (mid(RUN_X[0]), 70), (mid(RUN_X[0]), 74)], dash="5 3")
    label((ra + mid(RUN_X[0])) / 2, 64, "no: revise or redo this stage", anchor="middle")
    s.arrow([(ra + 36, 100), (W - 13, 100)], INK, sw=2)
    ring(ra + 36 + 6, 113)

    # reopen: results contradict the frozen plan
    yr = AY + BH + 14
    s.arrow([(mid(RUN_X[1]), AY + BH), (mid(RUN_X[1]), yr), (mid(PLAN_X[2]), yr),
             (mid(PLAN_X[2]), AY + BH + 2)], INK, dash="2 3", sw=1.6)
    s.add(f'<path d="M{BAR_X},{yr} H{BAR_X + 22}" stroke="#fff" stroke-width="1.6" '
          f'stroke-dasharray="2 3"/>')
    label(W - 20, yr + 17, "results contradict the plan → plan reopened, change recorded",
          anchor="end", fill=INK)
    # ================= phase 3: write-up (after the evaluation), one row under the lanes
    wy = WY + WH / 2
    HW_, B0, B1, G = 140, 150, 200, 16    # header, rewrite box, check boxes, gap
    s.rect(PLAN_X[0], WY, HW_, WH, stroke="none", fill=tint(INK2, 0.15), rx=6)
    s.text(PLAN_X[0] + HW_ / 2, wy - 3, "3 · Write up", size=14, weight="bold", anchor="middle")
    s.text(PLAN_X[0] + HW_ / 2, wy + 14, "after the evaluation", size=13, fill=INK2, anchor="middle",
           style="italic")

    def w_box(x, w, lines, title=None):   # an AI step in the write-up row
        if title:
            cd = card(title)
            card_box(x, WY, w, WH, cd["color"])
            s.add(f'<g transform="translate({x + 10},{wy - 12})">')
            icon_cards(s, cd["icon"], 0, 0, cd["color"])
            s.add("</g>")
            tx = x + 42 + (w - 50) / 2
        else:
            s.rect(x, WY, w, WH, stroke=INK2, fill="#fff", rx=8)
            tx = x + w / 2
        assert all(len(ln) * 13 * 0.48 <= (w - 50 if title else w - 12) for ln in lines), lines
        for i, ln in enumerate(lines):
            s.text(tx, wy - 3 + i * 16, ln, size=13, anchor="middle")

    x0 = PLAN_X[0] + HW_ + G
    xs = [x0, x0 + B0 + G, x0 + B0 + B1 + 2 * G]
    w_box(xs[0], B0, ["Main AI rewrites", "a paper section"])
    w_box(xs[1], B1, ["Fresh AI reads it cold,", "as the paper's reader"], "Separate the roles")
    w_box(xs[2], B1, ["Number or claim changed:", "a fresh AI re-checks it"],
          "Separate the roles")
    s.arrow([(PLAN_X[0] + HW_, wy), (xs[0] - 1, wy)])
    s.arrow([(xs[0] + B0, wy), (xs[1] - 1, wy)])
    s.arrow([(xs[1] + B1, wy), (xs[2] - 1, wy)])
    wa = xs[2] + B1 + G + 40
    diamond(wa, wy)
    s.arrow([(xs[2] + B1, wy), (wa - 41, wy)])
    s.arrow([(wa + 40, wy), (W - 13, wy)], INK, sw=2)
    ring(wa + 40 + 8, wy + 13)
    s.arrow([(wa, wy + 26), (wa, WY + WH + 10), (xs[0] + B0 / 2, WY + WH + 10), (xs[0] + B0 / 2, WY + WH + 1)],
            dash="5 3")
    label((wa + xs[0] + B0 / 2) / 2, WY + WH + 24, "revise", anchor="middle")
    assert wa + 40 + 20 <= W - 12

    ring(PLAN_X[0] + 6, LEG_Y)
    s.text(PLAN_X[0] + 18, LEG_Y + 4.5, "every approval is saved: everything is on the record",
           size=13, fill=INK2)

    # ================= panel B: the plan as a locked sheet (what "Pre-register the test" fixes)
    pr = card("Pre-register the test")
    c = pr["color"]
    s.text(14, by + 24, "B", size=18, weight="bold")
    s.rect(bx, by, shw, bh, stroke=c, fill="#fff", rx=8, sw=1.5)
    s.rect(bx, by, shw, 34, stroke="none", fill=c, rx=8)
    s.rect(bx, by + 20, shw, 14, stroke="none", fill=c, rx=0)
    s.add(f'<g transform="translate({bx + 12},{by + 6}) scale(0.92)">')
    icon_cards(s, pr["icon"], 0, 0, "#fff")
    s.add("</g>")
    s.text(bx + 44, by + 23, pr["title"], size=16, weight="bold", fill="#fff")
    sub = "— the plan, before the result is seen"
    sx = bx + 44 + len(pr["title"]) * 16 * 0.47 + 8
    assert sx + len(sub) * 14 * 0.5 <= bx + shw - 12
    s.text(sx, by + 23, sub, size=14, fill="#fff")
    stamp_l = bx + shw - 150
    for i, (head, frag) in enumerate(FRAMING):
        yy = by + 34 + i * RH
        s.text(bx + 16, yy + 18, head, size=14, weight="bold")
        assert bx + 196 + (len(frag) + 2) * 14 * 0.48 <= stamp_l, frag
        s.text(bx + 196, yy + 18, f"“{frag}”", size=14, style="italic")
        if i < len(FRAMING) - 1:
            s.add(f'<path d="M{bx + 16},{yy + RH} H{bx + shw - 16}" stroke="{tint(c, 0.25)}"/>')
    scx, scy = bx + shw - 82, by + 34 + 3.5 * RH
    s.add(f'<g transform="rotate(-10 {scx} {scy})">'
          f'<rect x="{scx - 62}" y="{scy - 20}" width="124" height="40" rx="6" fill="#fff" '
          f'fill-opacity="0.85" stroke="{c}" stroke-width="3"/>'
          f'<text x="{scx}" y="{scy + 7}" font-size="20" font-weight="bold" fill="{c}" '
          f'text-anchor="middle" letter-spacing="3">FROZEN</text></g>')
    # run order: the skill's sentence, split into its three steps
    x0, x1 = bx + shw + 36, W - 12
    s.text((x0 + x1) / 2, by + 18, "Run order", size=14, weight="bold", anchor="middle")
    steps = [t.strip().rstrip(".") for t in FRAMING_FOOTER.split("→")]
    shades = [c, "#6b7888", "#8c97a4"]
    ch, cy = 52, by + 30
    for t, f in zip(steps, shades):
        xm = (x0 + x1) / 2
        s.add(f'<polygon points="{x0},{cy} {x1},{cy} {x1},{cy + ch - 12} {xm},{cy + ch} '
              f'{x0},{cy + ch - 12}" fill="{f}"/>')
        assert len(t) * 14 * 0.55 <= x1 - x0 - 16, t
        s.text(xm, cy + (ch - 12) / 2 + 5, t, size=14, weight="bold", fill="#fff",
               anchor="middle")
        cy += ch + 4
    assert cy <= by + bh + 4, (cy, by + bh)
    s.save("drafts/fig2_process_safeguards.svg")   # retired: the detailed Figure 4


# ---------------------------------------------------------------- Figure 2
def figure2():
    s = SVG(960, 646)
    ph = 634
    s.rect(6, 6, 352, ph, stroke="none", fill="#f5f5f3", rx=10)
    s.rect(368, 6, 586, ph, stroke="none", fill="#f5f5f3", rx=10)
    s.text(22, 38, "PLAN", size=20, weight="bold")
    s.text(86, 38, "→ proposal.md", size=15, fill=INK2)
    s.text(384, 38, "RUN", size=20, weight="bold")
    s.text(436, 38, "three milestones", size=15, fill=INK2)

    def step(y, h, num, title):
        s.rect(20, y, 324, h, stroke=LINE, fill=BG)
        s.add(f'<circle cx="40" cy="{y + 21}" r="11" fill="{INK}"/>')
        s.text(40, y + 26, str(num), size=13, weight="bold", fill="#fff", anchor="middle")
        s.text(58, y + 27, title, size=16, weight="bold")

    step(56, 42, 1, "Question, locked")
    step(112, 42, 2, "KG entries, from the KG")
    step(168, 188, 3, "Framing, enumerated")
    for i, it in enumerate(["Hypothesis", "Approach", "Statistics plan",
                            "Validation set (named genes)", "Falsifiability + expected-negative",
                            "Design comparability"]):
        s.text(58, 222 + i * 22, "• " + it, size=15)
    for y in (98, 154, 356):
        s.arrow([(182, y + 1), (182, y + 13)], INK2)

    step(370, 172, 4, "Review before execution")
    for t, c, x, y in [("Self-review", INK2, 32, 410), ("Critic", VIOLET, 186, 410),
                       ("Delta critic", VIOLET, 32, 470), ("Design review", ORANGE, 186, 470)]:
        s.rect(x, y, 146, 40, stroke=c, fill=tint(c, 0.08), sw=2, rx=6)
        s.text(x + 73, y + 25, t, size=15, weight="bold", fill=INK if c == INK2 else c,
               anchor="middle")
    s.arrow([(179, 430), (185, 430)], INK2)
    s.arrow([(259, 451), (259, 469)], INK2)
    s.arrow([(185, 490), (179, 490)], ORANGE)
    s.arrow([(105, 511), (105, 528), (259, 528), (259, 512)], VIOLET)
    s.text(182, 524, "repeat until no change", size=13, fill=VIOLET, anchor="middle")
    s.arrow([(182, 543), (182, 557)], INK2)

    s.rect(20, 558, 324, 44, stroke=INK, fill=INK, rx=22)
    s.text(182, 586, "proposal locked (approval commit)", size=15, weight="bold",
           fill="#fff", anchor="middle")
    s.arrow([(345, 580), (362, 580), (362, 112), (382, 112)], INK, sw=2)

    ms = [("methods", "build the method; toy-tested", "critic if it emits data"),
          ("analysis", "run it: scores, figures", "critic: data + interpretation"),
          ("evaluation", "assess vs. framing; write paper", "critic: interpretation")]
    for i, (n, what, crit) in enumerate(ms):
        x = 384 + i * 190
        s.rect(x, 56, 172, 138, stroke=INK, fill=BG, sw=2)
        s.text(x + 12, 80, n, size=17, weight="bold")
        yy = s.para(x + 12, 102, what, 150, size=14)
        s.para(x + 12, yy + 2, crit, 150, size=13, fill=VIOLET)
        s.rect(x + 12, 176, 9, 9, stroke="none", fill=INK, rx=2)
        s.text(x + 26, 185, "approval commit", size=13, fill=INK2)
        if i < 2:
            s.arrow([(x + 173, 116), (x + 188, 116)], INK, sw=2)

    s.add(f'<path d="M470,195 L470,200 L850,200 L850,195 M660,200 L660,204" fill="none" '
          f'stroke="{INK2}" stroke-width="1.5"/>')
    s.rect(384, 204, 552, 300, stroke=LINE, fill=BG)
    s.text(398, 230, "Inside every milestone", size=16, weight="bold")

    loop = [("co-define", "researcher agrees the scope", ORANGE),
            ("do", "kg-coder runs it", AQUA),
            ("show", "tables, figures, reports", AQUA),
            ("explore", "follow the results", AQUA),
            ("decide", "researcher approves", ORANGE)]
    xs = [392 + i * 109 for i in range(5)]
    s.text(xs[0] + 49, 270, "researcher", size=13, weight="bold", fill=ORANGE, anchor="middle")
    s.text(xs[4] + 49, 270, "researcher", size=13, weight="bold", fill=ORANGE, anchor="middle")
    s.add(f'<path d="M{xs[1]},274 L{xs[1]},266 L{xs[3] + 98},266 L{xs[3] + 98},274" '
          f'fill="none" stroke="{AQUA}" stroke-width="1.5"/>')
    s.text(xs[2] + 49, 259, "delegated: artifacts, not conclusions", size=13, weight="bold",
           fill=AQUA_TXT, anchor="middle")
    for i, (t, sub, c) in enumerate(loop):
        x = xs[i]
        s.rect(x, 280, 98, 100, stroke=c, fill=tint(c, 0.1), sw=2)
        s.text(x + 49, 303, t, size=15, weight="bold", fill=AQUA_TXT if c == AQUA else c,
               anchor="middle")
        yy = 324
        for ln in wrap(sub, 86, 13):
            s.text(x + 49, yy, ln, size=13, anchor="middle")
            yy += 16
        if i < 4:
            s.arrow([(x + 99, 330), (x + 108, 330)], INK2, sw=2)

    s.arrow([(xs[3] + 49, 381), (xs[3] + 20, 430), (xs[1] + 78, 430), (xs[1] + 49, 381)],
            AQUA_TXT, curve=True)
    s.text(xs[2] + 49, 452, "iterate; every round committed", size=13, fill=AQUA_TXT,
           anchor="middle")
    s.rect(xs[4] - 24, 400, 132, 52, stroke=VIOLET, fill=tint(VIOLET, 0.08), sw=2, rx=6)
    s.arrow([(xs[4] + 49, 400), (xs[4] + 49, 382)], VIOLET, sw=2)
    for j, ln in enumerate(["critic before", "results are shown"]):
        s.text(xs[4] + 42, 422 + j * 17, ln, size=13, fill=VIOLET, anchor="middle")
    s.text(398, 490, "Exploration may exceed the plan; findings still pass the decide gate.",
           size=13, fill=INK2, style="italic")

    s.rect(384, 518, 552, 70, stroke=ORANGE, fill=BG, dash="6,4")
    s.text(398, 543, "Reopen:", size=15, weight="bold", fill=ORANGE)
    s.para(462, 543, "data that contradicts the locked proposal reopens it; the original, "
           "the reveal and the revision are all recorded.", 462, size=14)

    lx = 384
    for label, c in [("researcher gate", ORANGE), ("kg-coder", AQUA),
                     ("critic (fresh context)", VIOLET), ("commit", INK)]:
        s.rect(lx, 606, 14, 14, stroke="none", fill=c, rx=3)
        s.text(lx + 20, 618, label, size=14, fill=INK2)
        lx += 20 + len(label) * 7.2 + 24
    s.save("drafts/fig2_process.svg")


# ---------------------------------------------------------------- Figure 2b
# Concepts (rows, = Fig 1 rows) translated into the workflow (columns).
STAGES = [("Plan", "question, KG entries, framing"),
          ("Execute", "do, show, explore (kg-coder)"),
          ("Review", "critic, before the researcher sees results"),
          ("Decide & record", "researcher approves; commit")]
LANES = [  # one cell per stage; None = the concept has no mechanism at that stage
    ("KG is the only data source",
     ["KG entries enumerated from the KG, not memory", "every number comes from a KG query",
      "critic spot-checks claims in the KG", "findings tagged [KG], [interpretation] or [gap]"]),
    ("Pre-registered framing",
     ["test, validation set and expected-negative fixed before data",
      "method built to the locked approach",
      "results judged against validation set and expected-negative",
      "plan changes only by a recorded reopen"]),
    ("Doing split from judging",
     [None, "kg-coder returns artifacts, not conclusions",
      "judge reads the real files, not summaries", "only the main thread writes the notebook"]),
    ("Fresh-context critic",
     ["critic on the proposal; delta pass after each change", None,
      "cold reader per milestone; Blockers resolved first",
      "claims added after review get a delta pass"]),
    ("Describe before interpreting",
     [None, "numbers and direction first",
      "“all”, “every” checked against the data file",
      "tables, not prose; strong words only at evaluation"]),
    ("Scripts + full history",
     ["each design-review round committed", "all computation in scripts, not chat",
      "critic findings and dispositions saved", "every iteration committed, never amended"]),
]
RESEARCHER = ["design review: shapes the plan", "co-define: scope agreed before work",
              "sees work only after the critic", "explicit approval closes each step"]


def figure2b():
    s = SVG(960, 700)
    lx, lw = 12, 196                       # concept label column
    cx0, cw, cg = 218, 176, 8              # stage columns
    cols = [cx0 + i * (cw + cg) for i in range(4)]

    # correction loop over the header
    s.arrow([(cols[3] + cw / 2, 56), (cols[3] + cw / 2, 34), (cols[0] + cw / 2, 34),
             (cols[0] + cw / 2, 54)], INK2, sw=1.8)
    s.add(f'<rect x="{cols[1] + 8}" y="22" width="{2 * cw - 16}" height="22" fill="{BG}"/>')
    s.text((cols[1] + cols[2] + cw) / 2, 38, "corrections loop back: iterate, redo, reopen; "
           "all recorded", size=13, fill=INK2, anchor="middle", style="italic")

    for i, (name, sub) in enumerate(STAGES):
        x, y, h = cols[i], 58, 36
        notch = 0 if i == 0 else 12
        pts = [(x, y), (x + cw - 4, y), (x + cw + 8, y + h / 2), (x + cw - 4, y + h),
               (x, y + h), (x + notch, y + h / 2)]
        s.add('<polygon points="' + " ".join(f"{a},{b}" for a, b in pts) + f'" fill="{INK}"/>')
        s.text(x + cw / 2 + 2, y + 24, name, size=16, weight="bold", fill="#fff", anchor="middle")
        yy = 114
        for ln in wrap(sub, cw - 8, 13, k=0.48):
            s.text(x + cw / 2, yy, ln, size=13, fill=INK2, anchor="middle")
            yy += 16
    s.text(lx, 82, "Concept", size=16, weight="bold")
    s.text(lx, 101, "(numbered as in Fig. 1)", size=13, fill=INK2)

    y, rh, rg = 146, 70, 6
    for n, (concept, cells) in enumerate(LANES, 1):
        c = CONCEPT_COLORS[n - 1]
        s.rect(lx, y, cx0 - lx - 6, rh, stroke="none", fill=tint(c, 0.12), rx=6)
        cbadge(s, lx + 18, y + rh / 2, n)
        lines = wrap(concept, lw - 48, 15, k=0.52)
        ty = y + rh / 2 + 5 - (len(lines) - 1) * 9.5
        for j, ln in enumerate(lines):
            s.text(lx + 36, ty + j * 19, ln, size=15, weight="bold", fill=c)
        for i, txt in enumerate(cells):
            x = cols[i]
            if txt is None:
                s.rect(x, y, cw, rh, stroke=LINE, fill=BG, rx=6, sw=1, dash="3,3")
                continue
            s.rect(x, y, cw, rh, stroke=c, fill=tint(c, 0.06), rx=6, sw=1.2)
            lines = wrap(txt, cw - 18, 14, k=0.51)
            ty = y + rh / 2 + 5 - (len(lines) - 1) * 8.5
            for j, ln in enumerate(lines):
                s.text(x + 9, ty + j * 17, ln, size=14)
        y += rh + rg

    # researcher lane
    y += 6
    s.rect(lx, y, cx0 - lx - 6, rh, stroke=ORANGE, fill=BG, rx=6, sw=1.5, dash="6,4")
    for j, ln in enumerate(["Researcher", "in control"]):
        s.text(lx + 14, y + 30 + j * 19, ln, size=15, weight="bold", fill=ORANGE)
    for i, txt in enumerate(RESEARCHER):
        x = cols[i]
        s.rect(x, y, cw, rh, stroke=ORANGE, fill=BG, rx=6, sw=1.5, dash="6,4")
        lines = wrap(txt, cw - 18, 14, k=0.51)
        ty = y + rh / 2 + 5 - (len(lines) - 1) * 8.5
        for j, ln in enumerate(lines):
            s.text(x + 9, ty + j * 17, ln, size=14)
    s.save("drafts/fig2b_concepts_workflow.svg")


# ---------------------------------------------------------------- Figure 2c
# Simplified flow + WHY each stage serves the goal (own terms, not Fig 1's numbering).
WHY = [  # (span of boxes, heading, body)
    (("q", "kg"), "Grounded scope",
     "the question is sized to what the KG actually holds, not to memory"),
    (("fr",), "Hit and miss defined first",
     "a validation set must score and an expected-negative must not, so a null result "
     "stays interpretable"),
    (("rv",), "Fresh eyes",
     "a critic who did not write the plan, then the researcher"),
    (("me",), "Method proven", "tested on toy data before real data"),
    (("an",), "Checked first", "a cold reader re-counts the data before anyone sees it"),
    (("ev",), "Meaning last", "interpretive claims only once the evidence is in"),
]


def figure2c():
    s = SVG(960, 396)
    B = {"q": (12, 88, "Question", ["locked"]),
         "kg": (114, 104, "KG entries", ["from the KG"]),
         "fr": (232, 196, "Framing", ["hypothesis", "statistics plan", "validation set",
                                       "expected-negative"]),
         "rv": (442, 112, "Review", ["critic, then", "researcher"]),
         "me": (590, 110, "methods", ["build + test"]),
         "an": (714, 110, "analysis", ["run it"]),
         "ev": (838, 110, "evaluation", ["interpret,", "write paper"])}
    top, bh = 40, 112
    s.rect(4, 6, 560, 154, stroke="none", fill="#f5f5f3", rx=10)
    s.rect(582, 6, 374, 154, stroke="none", fill="#f5f5f3", rx=10)
    s.text(14, 28, "PLAN", size=15, weight="bold", fill=INK2)
    s.text(592, 28, "RUN", size=15, weight="bold", fill=INK2)
    for k, (x, w, title, lines) in B.items():
        s.rect(x, top, w, bh, stroke=INK, fill=BG, sw=1.6)
        s.text(x + w / 2, top + 26, title, size=16, weight="bold", anchor="middle")
        for j, ln in enumerate(lines):
            s.text(x + w / 2, top + 48 + j * 18, ln, size=14,
                   fill=INK if k == "fr" else INK2, anchor="middle")
    for u, v in [("q", "kg"), ("kg", "fr"), ("fr", "rv"), ("me", "an"), ("an", "ev")]:
        x1 = B[u][0] + B[u][1]
        s.arrow([(x1 + 1, top + bh / 2), (B[v][0] - 1, top + bh / 2)], INK2, sw=2)
    s.arrow([(555, top + bh / 2), (588, top + bh / 2)], INK, sw=2.4)

    # the lock, and why it matters
    s.rect(330, 170, 486, 28, stroke="none", fill=INK, rx=14)
    s.text(573, 189, "proposal locked: the framing cannot drift to fit the results",
           size=14, weight="bold", fill="#fff", anchor="middle")

    # why-cards, aligned under their stages
    cy, ch = 212, 124
    for keys, head, body in WHY:
        x = B[keys[0]][0]
        w = B[keys[-1]][0] + B[keys[-1]][1] - x
        s.rect(x, cy, w, ch, stroke=BLUE, fill=tint(BLUE, 0.07), sw=1.3)
        hl = wrap(head, w - 16, 15, k=0.55)
        yy = cy + 22
        for ln in hl:
            s.text(x + 8, yy, ln, size=15, weight="bold", fill=BLUE)
            yy += 18
        for ln in wrap(body, w - 16, 13, k=0.5):
            s.text(x + 8, yy + 2, ln, size=13)
            yy += 16

    # approvals + corrections
    y = 344
    xl, xr = B["fr"][0] + 98, B["ev"][0] + 55
    s.arrow([(xr, y), (xr, y + 32), (xl, y + 32), (xl, y + 2)], INK2, sw=1.8)
    s.text((xl + xr) / 2, y + 22, "each step approved by the researcher and committed; "
           "corrections loop back openly", size=13, fill=INK2, anchor="middle", style="italic")
    s.save("drafts/fig2c_flow_concepts.svg")


# ---------------------------------------------------------------- Figure 2d
# One row: each workflow step is labelled by the concept it carries.
STEPS_2D = [  # (key, width, step label, concept, how, examples); tuple example = (term, gloss)
    ("kg", 128, "SCOPE", "Grounded", "from the KG, not memory",
     ["experiments and publications listed by query", "genes resolved to locus tags",
      "KG gaps flagged, not filled"]),
    ("fr", 196, "FRAMING", "Pre-registered", "hit and miss set in advance",
     [("Hypothesis", "stated in prose"),
      ("Statistics plan", "the test and thresholds, or a reasoned “none”"),
      ("Validation set", "named genes and the behavior expected if it works"),
      ("Expected-negative", "a class that must not score"),
      ("Design comparability", "what each arm is compared against")]),
    ("rv", 124, "REVIEW", "Fresh eyes", "critic, then researcher",
     ["critic reads the plan cold", "researcher's design review", "delta pass after "
      "each change"]),
    ("me", 124, "METHODS", "Tested first", "on toy data",
     ["hand-computed toy cases", "pilot against an independent key", "a random sample of every bin checked"]),
    ("an", 124, "ANALYSIS", "Checked", "a cold critic re-counts",
     ["every number re-checked against the data files", "“all” and “every” verified, "
      "not glanced", "coder reports facts; the main thread judges"]),
    ("ev", 124, "EVALUATION", "Claims last", "interpret only now",
     ["judged by the pre-set hit and miss",
      "a negative result reported with its limits, not dropped", "strong words allowed only here"]),
]


def figure2d():
    s = SVG(960, 560)
    gap, x = 14, 12
    xs = {}
    for k, w, *_ in STEPS_2D:
        if k == "me":
            x += 30                      # room for the lock between plan and run
        xs[k] = (x, w)
        x += w + gap
    plan_l, plan_r = xs["kg"][0], xs["rv"][0] + xs["rv"][1]
    run_l, run_r = xs["me"][0], xs["ev"][0] + xs["ev"][1]

    for (l, r, lab) in [(plan_l, plan_r, "PLAN"), (run_l, run_r, "RUN")]:
        s.add(f'<path d="M{l},34 L{l},26 L{r},26 L{r},34" fill="none" stroke="{INK2}" '
              f'stroke-width="1.5"/>')
        s.add(f'<rect x="{(l + r) / 2 - 30}" y="16" width="60" height="20" fill="{BG}"/>')
        s.text((l + r) / 2, 31, lab, size=15, weight="bold", fill=INK2, anchor="middle")

    top = 46
    bodies, hmax = [], 0
    for k, w, step, concept, how, ex in STEPS_2D:
        x0 = xs[k][0]
        start = len(s.parts)
        s.text(x0 + 10, top + 22, step, size=13, weight="bold", fill=INK2)
        s.text(x0 + 10, top + 50, concept, size=17, weight="bold", fill=BLUE)
        yy = top + 74
        for ln in wrap(how, w - 20, 14, k=0.5):
            s.text(x0 + 10, yy, ln, size=14, weight="bold")
            yy += 18
        yy = top + 74 + 2 * 18                     # align dividers across boxes
        s.add(f'<line x1="{x0 + 10}" y1="{yy - 4}" x2="{x0 + w - 10}" y2="{yy - 4}" '
              f'stroke="{tint(BLUE, 0.45)}" stroke-width="1"/>')
        yy += 16
        for e in ex:
            if isinstance(e, tuple):
                term, gloss = e
                s.text(x0 + 10, yy, term, size=13, weight="bold", fill=BLUE)
                yy += 16
                for ln in wrap(gloss, w - 20, 13, k=0.5):
                    s.text(x0 + 10, yy, ln, size=13)
                    yy += 16
            else:
                for j, ln in enumerate(wrap(e, w - 30, 13, k=0.5)):
                    if j == 0:
                        s.text(x0 + 10, yy, "•", size=13, fill=BLUE)
                    s.text(x0 + 20, yy, ln, size=13)
                    yy += 16
            yy += 6
        bodies.append((x0, w, s.parts[start:]))
        del s.parts[start:]
        hmax = max(hmax, yy - top)
    h = hmax + 2
    for x0, w, body in bodies:
        s.rect(x0, top, w, h, stroke=BLUE, fill=tint(BLUE, 0.06), sw=1.6)
        s.parts.extend(body)

    order = [k for k, *_ in STEPS_2D]
    ay = top + 62
    for a, b in zip(order, order[1:]):
        xa, xb = xs[a][0] + xs[a][1], xs[b][0]
        s.arrow([(xa + 1, ay), (xb - 1, ay)], INK if a == "rv" else INK2,
                sw=2.4 if a == "rv" else 2)
    lx = xs["rv"][0] + xs["rv"][1] + 22
    s.rect(lx - 12, top + 10, 24, h - 20, stroke="none", fill=INK, rx=12)
    s.add(f'<text x="{lx + 5}" y="{top + h / 2}" font-size="13" font-weight="bold" '
          f'fill="#fff" text-anchor="middle" transform="rotate(-90 {lx + 5} {top + h / 2})">'
          f'PROPOSAL LOCKED</text>')

    y = top + h + 18
    for lab, c in [("Researcher agrees each step's scope before, and approves it after",
                    ORANGE),
                   ("Every step scripted and committed; nothing amended or overwritten", INK)]:
        s.rect(plan_l, y, run_r - plan_l, 28, stroke="none", fill=c, rx=14)
        s.text((plan_l + run_r) / 2, y + 19, lab, size=14, weight="bold", fill="#fff",
               anchor="middle")
        y += 38
    s.text((plan_l + run_r) / 2, y + 12, "Corrections loop back openly; the locked framing "
           "changes only by a recorded reopen.", size=13, fill=INK2, anchor="middle",
           style="italic")
    s.h = int(y + 26)
    s.save("drafts/fig2d_concepts_in_flow.svg")


# ---------------------------------------------------------------- Figure 2e
# Same content as 2d, laid out as a PLAN row and a RUN row (wider boxes, less wrapping).
def _concept_box(s, x0, top, w, step, concept, how, ex):
    """Draw box content; return (parts, height). Caller draws the frame behind it."""
    start = len(s.parts)
    s.text(x0 + 12, top + 22, step, size=13, weight="bold", fill=INK2)
    s.text(x0 + 12, top + 48, concept, size=18, weight="bold", fill=BLUE)
    s.text(x0 + 12, top + 70, how, size=14, weight="bold")
    s.add(f'<line x1="{x0 + 12}" y1="{top + 82}" x2="{x0 + w - 12}" y2="{top + 82}" '
          f'stroke="{tint(BLUE, 0.45)}" stroke-width="1"/>')
    yy = top + 102
    for e in ex:
        if isinstance(e, tuple):
            term, gloss = e
            lines = wrap(term + " — " + gloss, w - 24, 14, k=0.46)
            first = lines[0][len(term):]
            s.add(f'<text x="{x0 + 12}" y="{yy}" font-size="14" fill="{INK}">'
                  f'<tspan font-weight="bold" fill="{BLUE}">{escape(term)}</tspan>'
                  f'{escape(first)}</text>')
            yy += 18
            for ln in lines[1:]:
                s.text(x0 + 12, yy, ln, size=14)
                yy += 18
        else:
            for j, ln in enumerate(wrap(e, w - 34, 14, k=0.46)):
                if j == 0:
                    s.text(x0 + 12, yy, "•", size=14, fill=BLUE)
                s.text(x0 + 24, yy, ln, size=14)
                yy += 18
        yy += 5
    parts = s.parts[start:]
    del s.parts[start:]
    return parts, yy - top - 4


def figure2e():
    s = SVG(960, 700)
    steps = {k: (step, concept, how, ex) for k, _w, step, concept, how, ex in STEPS_2D}
    L, R, gap = 50, 948, 30
    rows = [("PLAN", [("kg", 240), ("fr", 356), ("rv", 242)]),
            ("RUN", [("me", 279), ("an", 280), ("ev", 279)])]
    y = 12
    geo = {}
    for ri, (lab, boxes) in enumerate(rows):
        x, drawn, hmax = L, [], 0
        for k, w in boxes:
            parts, h = _concept_box(s, x, y, w, *steps[k])
            drawn.append((k, x, w, parts))
            hmax = max(hmax, h)
            x += w + gap
        for k, x0, w, parts in drawn:
            s.rect(x0, y, w, hmax, stroke=BLUE, fill=tint(BLUE, 0.06), sw=1.6)
            s.parts.extend(parts)
            geo[k] = (x0, y, w, hmax)
        for (k1, x1, w1, _), (k2, x2, _w2, _) in zip(drawn, drawn[1:]):
            s.arrow([(x1 + w1 + 3, y + 44), (x2 - 3, y + 44)], INK, sw=3.2)
        # row label, rotated, in the left gutter
        cy = y + hmax / 2
        s.rect(12, y, 26, hmax, stroke="none", fill="#ececea", rx=8)
        s.add(f'<text x="{25 + 5}" y="{cy}" font-size="15" font-weight="bold" fill="{INK2}" '
              f'text-anchor="middle" transform="rotate(-90 30 {cy})">{lab}</text>')
        y += hmax
        if ri == 0:
            # lock between the rows
            rx, ry, rw, rh = geo["rv"]
            s.arrow([(rx + rw / 2, y + 2), (rx + rw / 2, y + 15)], INK, sw=3.2)
            s.rect(L, y + 16, R - L, 28, stroke="none", fill=INK, rx=14)
            s.text((L + R) / 2, y + 35, "PROPOSAL LOCKED — the framing cannot drift to fit "
                   "the results", size=14, weight="bold", fill="#fff", anchor="middle")
            s.arrow([(L + 140, y + 45), (L + 140, y + 58)], INK, sw=3.2)
            y += 60

    y += 16
    for lab, c in [("Researcher agrees each step's scope before, and approves it after",
                    ORANGE),
                   ("Every step scripted and committed; nothing amended or overwritten", INK)]:
        s.rect(12, y, R - 12, 28, stroke="none", fill=c, rx=14)
        s.text((12 + R) / 2, y + 19, lab, size=14, weight="bold", fill="#fff", anchor="middle")
        y += 38
    s.text((12 + R) / 2, y + 12, "Corrections loop back openly; the locked framing changes "
           "only by a recorded reopen.", size=13, fill=INK2, anchor="middle", style="italic")
    s.h = int(y + 26)
    s.save("drafts/fig2e_concepts_two_rows.svg")


# ---------------------------------------------------------------- Figure 3
def figure3():
    """Multi-agent design: who may do what (sources: .claude/agents/*.md, Rule 8)."""
    s = SVG(960, 452)

    def box(x, y, w, h, title, sub, bullets, c, tc=None):
        s.rect(x, y, w, h, stroke=c, fill=tint(c, 0.08), sw=2)
        s.text(x + 12, y + 26, title, size=17, weight="bold", fill=tc or c)
        yy = y + 46
        if sub:
            yy = s.para(x + 12, yy, sub, w - 24, size=13, fill=INK2) + 6
        for b in bullets:
            for k, ln in enumerate(wrap(b, w - 30, 14, k=0.46)):
                s.text(x + 12, yy, "•" if k == 0 else "", size=14)
                s.text(x + 24, yy, ln, size=14)
                yy += 19
            yy += 4

    box(12, 140, 124, 130, "Researcher", "owns the question", ["agrees scope", "approves"],
        ORANGE)
    box(186, 20, 200, 380, "Main thread", "Claude + research-methodology skill",
        ["owns all judgment", "reads the real data files", "writes notebook and paper",
         "commits each round", "only voice to the researcher"], INK2, INK)
    box(526, 20, 236, 180, "kg-coder", "coding subagent",
        ["kept alive across a milestone", "preloads the domain rules",
         "writes scripts, data, figures", "never interprets or commits"], AQUA, AQUA_TXT)
    box(526, 220, 236, 180, "critic", "reviewing subagent",
        ["fresh context every pass", "read-only: cannot edit",
         "sees only this milestone", "lens matched to the work"], VIOLET)

    # shared workspace
    s.rect(822, 20, 126, 380, stroke=LINE, fill="#f5f5f3")
    s.text(885, 46, "Shared", size=15, weight="bold", fill=INK2, anchor="middle")
    s.rect(834, 64, 102, 134, stroke=INK2, fill=BG)
    for j, ln in enumerate(["Files", "+ git"]):
        s.text(885, 100 + j * 20, ln, size=16 if j == 0 else 14, weight="bold" if j == 0
               else "normal", anchor="middle")
    for j, ln in enumerate(["every round", "committed"]):
        s.text(885, 150 + j * 17, ln, size=13, fill=INK2, anchor="middle")
    s.rect(834, 222, 102, 164, stroke=BLUE, fill=tint(BLUE, 0.08))
    for j, ln in enumerate(["Knowledge", "graph"]):
        s.text(885, 258 + j * 20, ln, size=16, weight="bold", fill=BLUE, anchor="middle")
    for j, ln in enumerate(["sole data", "source; MCP +", "Python API"]):
        s.text(885, 316 + j * 17, ln, size=13, fill=INK2, anchor="middle")

    # researcher <-> main
    s.arrow([(138, 205), (184, 205)], ORANGE, both=True, sw=2)
    s.text(161, 195, "gates", size=13, fill=ORANGE, anchor="middle")

    # main <-> subagents
    s.arrow([(388, 82), (524, 82)], INK2, sw=2)
    s.text(456, 74, "task", size=14, fill=INK2, anchor="middle")
    s.arrow([(524, 138), (388, 138)], AQUA_TXT, sw=2)
    s.text(456, 130, "run-manifest:", size=13, fill=AQUA_TXT, anchor="middle")
    s.text(456, 160, "facts, not", size=13, fill=AQUA_TXT, anchor="middle")
    s.text(456, 176, "conclusions", size=13, fill=AQUA_TXT, anchor="middle")
    s.arrow([(388, 282), (524, 282)], INK2, sw=2)
    s.text(456, 274, "scope + lens", size=14, fill=INK2, anchor="middle")
    s.arrow([(524, 338), (388, 338)], VIOLET, sw=2)
    s.text(456, 330, "findings", size=13, fill=VIOLET, anchor="middle")
    s.text(456, 360, "each one", size=13, fill=VIOLET, anchor="middle")
    s.text(456, 376, "dispositioned", size=13, fill=VIOLET, anchor="middle")

    # subagents -> shared
    s.arrow([(764, 110), (820, 110)], AQUA_TXT, sw=2, both=True)
    s.text(792, 96, "writes,", size=13, fill=AQUA_TXT, anchor="middle")
    s.text(792, 132, "queries", size=13, fill=AQUA_TXT, anchor="middle")
    s.arrow([(764, 310), (820, 310)], VIOLET, sw=2)
    s.text(792, 296, "reads,", size=13, fill=VIOLET, anchor="middle")
    s.text(792, 332, "checks", size=13, fill=VIOLET, anchor="middle")

    s.rect(12, 414, 936, 32, stroke="none", fill=tint(INK2, 0.1), rx=16)
    s.text(480, 435, "Doing and judging are split: the coder cannot conclude, the critic cannot "
           "edit, and only the main thread speaks to the researcher.", size=14, weight="bold",
           anchor="middle")
    s.save("drafts/fig3_agents.svg")

# ---------------------------------------------------------------- Supplementary Figure S1
# How Spock's AIs are wired, for technical reviewers (sources: .claude/agents/*.md,
# references/research-notebook.md "Code review", references/step-protocol.md). Same visual
# language as Figures 1-2: researcher orange, KG blue, record ring orange; helper AIs neutral.
def figureS1():
    W, H = 960, 556
    s = SVG(W, H)

    def box(x, y, w, h, title, sub, bullets, c, tc=None, size=14):
        s.rect(x, y, w, h, stroke=c, fill=tint(c, 0.07), sw=1.8, rx=8)
        s.text(x + 12, y + 22, title, size=16, weight="bold", fill=tc or c)
        yy = y + 22
        if sub:
            tw = len(title) * 16 * 0.55
            s.text(x + 12 + tw + 8, y + 22, sub, size=13, fill=INK2)
        yy += size + 6
        for b in bullets:
            for k, ln in enumerate(wrap(b, w - 34, size, k=0.46)):
                s.text(x + 14, yy, "•" if k == 0 else "", size=size)
                s.text(x + 26, yy, ln, size=size)
                yy += size * 1.3
            yy += 2
        assert yy - size * 1.3 <= y + h - 6, (title, yy, y + h)

    # researcher and main AI
    box(12, 176, 118, 160, "Researcher", None, ["owns the question", "agrees each step",
                                                "approves"], ORANGE, size=13)
    box(176, 20, 210, 472, "Main AI", None,
        ["Claude + the research-methodology skill", "owns all judgment",
         "reads the real data files", "writes notebook and paper",
         "records a response to every finding", "commits each approved step",
         "the only voice to the researcher"], INK, INK)
    s.arrow([(132, 256), (174, 256)], ORANGE, both=True, sw=2)
    s.text(153, 246, "dialog", size=13, fill=ORANGE_TXT, anchor="middle")

    # helper AIs: plan reviewer, then the run-stage helpers in the order they act
    AX, AW, AH, AG = 520, 262, 88, 8
    agents = [
        ("proposal-critic", "plan reviewer",
         ["fresh context; read-only",
          "limited KG tools: cannot open the results"],
         "plan", "findings", "reads"),
        ("kg-coder", "coding AI",
         ["kept across a stage; same rules", "writes scripts, data, figures",
          "never interprets or commits"],
         "task", "facts only", "writes"),
        ("code reviewer", "fresh AI",
         ["not the code's author", "reads method and statistics code against the plan "
          "and the data"],
         "code", "findings", "reads"),
        ("critic", "stage reviewer",
         ["fresh context every pass", "cannot edit; checks claims against the files"],
         "scope + lens", "findings", "reads"),
        ("cold reader", "paper reader",
         ["fresh context; a biologist's eye",
          "reads only the paper; reports what it could not follow"],
         "paper section", "findings", "reads"),
    ]
    for i, (name, sub, bullets, out, back, io) in enumerate(agents):
        y = 20 + i * (AH + AG)
        box(AX, y, AW, AH, name, sub, bullets, INK2, INK, size=13)
        s.arrow([(388, y + 30), (AX - 2, y + 30)], INK2, sw=1.8)
        s.text(453, y + 23, out, size=13, fill=INK2, anchor="middle")
        s.arrow([(AX - 2, y + 58), (388, y + 58)], INK2, sw=1.8)
        s.text(453, y + 76, back, size=13, fill=INK2, anchor="middle", style="italic")
        s.arrow([(AX + AW + 2, y + AH / 2), (820, y + AH / 2)], INK2, sw=1.6,
                both=(io == "writes"))
        s.text(801, y + AH / 2 - 8, io, size=13, fill=INK2, anchor="middle")

    # shared: files + git (on the record) and the KG (Look it up)
    s.rect(824, 20, 124, 472, stroke=LINE, fill="#f5f5f3", rx=8)
    s.text(886, 46, "Shared", size=15, weight="bold", fill=INK2, anchor="middle")
    s.rect(834, 64, 104, 160, stroke=ORANGE, fill=BG, rx=8)
    s.text(886, 98, "Files", size=16, weight="bold", anchor="middle")
    s.text(886, 118, "+ git", size=14, anchor="middle")
    s.add(f'<circle cx="886" cy="146" r="7" fill="#fff" stroke="{ORANGE}" stroke-width="2.6"/>')
    for j, ln in enumerate(["every approval", "saved: on the", "record"]):
        s.text(886, 176 + j * 16, ln, size=13, fill=INK2, anchor="middle")
    kg = card("Look it up")
    s.rect(834, 240, 104, 238, stroke=BLUE, fill=tint(BLUE, 0.08), rx=8)
    s.add('<g transform="translate(870,266) scale(1.3)">')
    icon_cards(s, kg["icon"], 0, 0, BLUE)
    s.add("</g>")
    for j, ln in enumerate(["Knowledge", "graph"]):
        s.text(886, 336 + j * 19, ln, size=16, weight="bold", fill=BLUE, anchor="middle")
    for j, ln in enumerate(["the only data", "source; MCP +", "Python API"]):
        s.text(886, 394 + j * 16, ln, size=13, fill=INK2, anchor="middle")

    # the Separate-the-roles message, in Figure 1's colour and icon
    sr = card("Separate the roles")
    s.rect(12, 506, W - 24, 36, stroke="none", fill=tint(sr["color"], 0.1), rx=18)
    s.add('<g transform="translate(28,511) scale(1.05)">')
    icon_cards(s, sr["icon"], 0, 0, sr["color"])
    s.add("</g>")
    msg = ("Separate the roles: the coder cannot conclude, the reviewers cannot edit, "
           "only the main AI speaks to the researcher.")
    assert 62 + len(msg) * 14 * 0.5 <= W - 24, len(msg)
    s.text(62, 529, msg, size=14, weight="bold", fill=sr["color"])
    s.save("figS1_agents.svg")


# ---------------------------------------------------------------- KG figure (questions)
# What the KG makes possible: five ILLUSTRATIVE questions on a cross-feeding story, each a
# short walk along named links (spec: docs/superpowers/specs/2026-11-22-paper-kg-figure-design.md).
# No real result is claimed: each card shows the shape of an answer. General audience: no
# species, strain or gene names. Cards are KG blue; organisms: phytoplankton green,
# partner bacterium brown; molecules teal.
PHYTO, BACT = "#3f9d4a", "#9a6a3a"
KG_QUESTIONS = [
    dict(title="One partner, or any?", tag="across studies",
         q="Does the bacterium react to this phytoplankton, or to any phytoplankton?",
         a="Shared by all partners, or unique to one.",
         against="one experiment read as the rule"),
    dict(title="In other strains too?", tag="across organisms",
         q="Do other strains switch on the same (ortholog) genes?",
         a="The same response across strains, or one strain’s quirk.",
         against="one strain standing for all"),
    dict(title="What was overlooked?", tag="beyond the paper",
         q="Which genes react strongly, but no paper mentions them?",
         a="Pale: genes no paper names, new candidates to study.",
         against="the paper’s narrative"),
    dict(title="From molecules to genes", tag="across data types",
         q="A molecule builds up in the water: who releases it, and who takes it up?",
         a="Two organisms, genes and molecules, in one walk.",
         against="claims resting on one kind of data"),
    dict(title="What do they do?", tag="by function",
         q="Which kinds of genes react: uptake, nutrient use…?",
         a="The response summed up by function, e.g. mostly uptake.",
         against="a story built from hand-picked genes"),
]


def figure_kg():
    W = 960
    cols, gap, x0 = 3, 12, 12
    cw = (W - 2 * x0 - (cols - 1) * gap) / cols
    inner = cw - 32
    SY = 104                              # cards start below the story strip
    DH = 128                              # drawing area height
    # card height from the longest texts
    def blocks(cq):
        return (wrap(f"“{cq['q']}”", inner, 14, k=0.48), wrap(cq["a"], inner, 13, k=0.46),
                wrap(f"against: {cq['against']}", inner, 13, k=0.46))
    nq = max(len(blocks(c)[0]) for c in KG_QUESTIONS)
    na = max(len(blocks(c)[1]) for c in KG_QUESTIONS)
    nr = max(len(blocks(c)[2]) for c in KG_QUESTIONS)
    CH = round(44 + nq * 14 * 1.28 + 20 + DH + 16 + na * 13 * 1.28 + 4 + nr * 13 * 1.28 + 8)
    TOP = 40                              # figure title band
    H = TOP + SY + 2 * CH + gap + 12
    s = SVG(W, H)
    s.colors |= {PHYTO, BACT}
    title = "How the knowledge graph counters bias"
    s.text(x0, 28, title, size=20, weight="bold")
    s.text(x0 + len(title) * 20 * 0.53 + 10, 28, "— questions no single paper can answer",
           size=16, fill=INK2)
    s.add(f'<g transform="translate(0,{TOP})">')

    def line(pts, c=LINE, sw=1.8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s.add(f'<path d="M' + " L".join(f"{x},{y}" for x, y in pts) +
              f'" fill="none" stroke="{c}" stroke-width="{sw}"{d}/>')

    def link(x, y, t, anchor="middle"):  # a named link: KG blue italic, on a white chip
        tw = len(t) * 13 * 0.46 + 6
        lx = x - tw / 2 if anchor == "middle" else (x if anchor == "start" else x - tw)
        s.rect(lx, y - 11, tw, 15, stroke="none", fill=BG, rx=3)
        s.text(x if anchor != "start" else x + 3, y, t, size=13, fill=BLUE, anchor=anchor,
               style="italic")

    def pill(cx, cy, t, c, fill=None, tc=INK, w=None, dash=None, bold=False):
        w = w or len(t) * 13 * 0.5 + 18
        s.rect(cx - w / 2, cy - 12, w, 24, stroke=c, fill=fill or tint(c, 0.18), rx=12,
               sw=1.6, dash=dash)
        s.text(cx, cy + 4.5, t, size=13, fill=tc, anchor="middle",
               weight="bold" if bold else "normal")
        return w

    def study(cx, cy, t="study", w=None):
        w = w or len(t) * 13 * 0.5 + 16
        s.rect(cx - w / 2, cy - 12, w, 24, stroke=INK2, fill=BG, rx=4, sw=1.6)
        s.text(cx, cy + 4.5, t, size=13, anchor="middle")

    def up(x, y, c):                       # ▲ = switched on in the coculture
        s.add(f'<polygon points="{x},{y + 5} {x + 5},{y - 4} {x + 10},{y + 5}" fill="{c}"/>')

    def phyto(cx, cy, r=9):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PHYTO}"/>')

    def bact(cx, cy, w=22, h=13):
        s.rect(cx - w / 2, cy - h / 2, w, h, stroke="none", fill=BACT, rx=h / 2)

    # ---- story strip
    px, bx, sy = 300, 660, 38
    phyto(px, sy, 18)
    s.text(px - 28, sy - 2, "phytoplankton", size=15, weight="bold", anchor="end")
    s.text(px - 28, sy + 15, "makes food from light", size=13, fill=INK2, anchor="end")
    bact(bx, sy, 44, 24)
    s.text(bx + 32, sy - 2, "partner bacterium", size=15, weight="bold")
    s.text(bx + 32, sy + 15, "lives on what it releases", size=13, fill=INK2)
    s.arrow([(px + 24, sy - 7), (bx - 28, sy - 7)], AQUA_TXT, sw=2.4)
    s.text((px + bx) / 2, sy - 15, "sugars, amino acids…", size=13, fill=AQUA_TXT,
           anchor="middle")
    s.arrow([(bx - 28, sy + 8), (px + 24, sy + 8)], INK2, sw=1.5, dash="5 4")
    s.text((px + bx) / 2, sy + 26, "…and something back?", size=13, fill=INK2,
           anchor="middle", style="italic")
    # key
    ky = 88
    s.text(x0, ky, "Each question is a short walk along named links:", size=13, fill=INK2)
    kx = x0 + 312
    link(kx, ky, "changed in", anchor="start")
    up(kx + 92, ky - 4, INK2)
    s.text(kx + 106, ky, "switched on in the coculture", size=13, fill=INK2)
    s.rect(kx + 300, ky - 11, 14, 14, stroke=BACT, fill=tint(BACT, 0.18), rx=7, sw=1.6)
    s.text(kx + 320, ky, "gene", size=13, fill=INK2)
    s.rect(kx + 362, ky - 11, 18, 14, stroke=INK2, fill=BG, rx=3, sw=1.6)
    s.text(kx + 386, ky, "study (one published table)", size=13, fill=INK2)
    assert kx + 386 + len("study (one published table)") * 13 * 0.46 <= W - 12

    # ---- the drawings, in local coordinates (ox, oy) = top-left of the drawing area
    def draw1(ox, oy):
        gx, gy = ox + 52, oy + DH / 2
        ys = [oy + 18, oy + DH / 2, oy + DH - 18]
        for i, yy in enumerate(ys):
            line([(gx + 30, gy), (ox + 160, yy)])
            study(ox + 214, yy, f"with partner {'ABC'[i]}", w=118)
        link(ox + 118, oy + DH / 2 + 4, "changed in")
        pill(gx, gy, "genes", BACT, w=60)

    def draw2(ox, oy):
        gy = oy + DH / 2
        line([(ox + 30, gy), (ox + 120, gy)])
        line([(ox + 120, gy), (ox + 180, oy + 22)])
        line([(ox + 120, gy), (ox + 180, oy + DH - 22)])
        pill(ox + 30, gy, "gene", BACT, w=56)
        up(ox + 2 + 56, gy - 18, BACT)
        pill(ox + 120, gy, "orthologs", INK2, fill="#f0f0ee", w=82)
        link(ox + 76, gy - 16, "ortholog")
        for yy, lab, on in ((oy + 22, "strain 2", True), (oy + DH - 22, "strain 3", False)):
            pill(ox + 180, yy, "gene", BACT, w=56)
            if on:
                up(ox + 211, yy - 4, BACT)
            s.text(ox + 226, yy + 4.5, lab, size=13, fill=INK2)

    def draw3(ox, oy):
        cx, cy = ox + 118, oy + DH / 2 + 10
        pts = [(ox + 40, oy + 30), (ox + 200, oy + 30), (ox + 28, cy + 6), (ox + 214, cy + 10),
               (ox + 62, oy + DH - 6), (ox + 180, oy + DH - 4)]
        named = {0, 1}
        for x, y in pts:
            line([(cx, cy), (x, y)], sw=1.4)
        # the paper names only two of them
        line([(ox + 118, oy + 6), (ox + 40, oy + 30)], INK2, sw=1.3, dash="3 3")
        line([(ox + 118, oy + 6), (ox + 200, oy + 30)], INK2, sw=1.3, dash="3 3")
        s.rect(ox + 94, oy - 6, 48, 22, stroke=INK2, fill="#f0f0ee", rx=3, sw=1.4)
        s.text(ox + 118, oy + 10, "paper", size=13, anchor="middle")
        link(ox + 160, oy + 6, "names", anchor="start")
        for i, (x, y) in enumerate(pts):
            if i in named:
                s.rect(x - 13, y - 8, 26, 16, stroke=BACT, fill=BACT, rx=8, sw=1.4)
            else:
                s.rect(x - 13, y - 8, 26, 16, stroke=BACT, fill=tint(BACT, 0.12), rx=8,
                       sw=1.2, dash="3 2")
        study(cx, cy)
        link(cx, cy + 30, "changed in")

    def draw4(ox, oy):
        mx = ox + 150
        y1, y2, y3 = oy + 12, oy + DH / 2, oy + DH - 12
        line([(mx, y1), (mx, y2)])
        line([(mx, y2), (mx, y3)])
        phyto(ox + 28, y1, 10)
        pill(mx, y1, "release gene", PHYTO, w=132)
        up(mx + 70, y1 - 4, PHYTO)
        s.rect(mx - 78, y2 - 20, 156, 40, stroke=TEAL, fill=tint(TEAL, 0.12), rx=6, sw=1.6)
        s.text(mx, y2 - 3, "molecule", size=13, weight="bold", fill=TEAL, anchor="middle")
        s.text(mx, y2 + 13, "measured in the water", size=13, fill=INK2, anchor="middle")
        bact(ox + 28, y3, 24, 14)
        pill(mx, y3, "uptake gene", BACT, w=132)
        up(mx + 70, y3 - 4, BACT)
        link(mx + 6, (y1 + 12 + y2 - 20) / 2 + 5, "moves", anchor="start")
        link(mx + 6, (y2 + 20 + y3 - 12) / 2 + 5, "moves", anchor="start")

    def draw5(ox, oy):
        gs = [oy + 16, oy + DH / 2, oy + DH - 16]
        f1, f2 = (ox + 128, oy + 34), (ox + 128, oy + DH - 34)
        pw = (ox + 228, oy + DH / 2)
        for i, gy in enumerate(gs):
            for f in ((f1,) if i == 0 else (f1, f2) if i == 1 else (f2,)):
                line([(ox + 24, gy), f])
        line([f1, pw]); line([f2, pw])
        for gy in gs:
            s.rect(ox + 11, gy - 8, 26, 16, stroke=BACT, fill=tint(BACT, 0.18), rx=8, sw=1.4)
        pill(*f1, "uptake", INK2, fill="#f0f0ee", w=78)
        pill(*f2, "nutrient use", INK2, fill="#f0f0ee", w=104)
        pill(*pw, "pathway", INK2, fill="#f0f0ee", w=74)
        link(ox + 92, oy + 6, "has function")
        link(ox + 196, oy + 30, "part of")

    def draw6(ox, oy):
        gy = oy + 26
        line([(ox + 40, gy), (ox + 220, gy)], BLUE, sw=3)
        pill(ox + 28, gy, "gene", BACT, w=56)
        study(ox + 232, gy)
        s.rect(ox + 22, gy + 22, inner - 28, 78, stroke=BLUE, fill=tint(BLUE, 0.07), rx=6, sw=1.4)
        s.add(f'<path d="M{ox + 130},{gy + 4} V{gy + 22}" stroke="{BLUE}" stroke-width="1.4"/>')
        rows = [("changed in", BLUE, "italic", "normal"),
                ("log2FC 2.6 · padj 0.001", INK, "normal", "bold"),
                ("rank 12 among all genes", INK, "normal", "normal"),
                ("from Table S2 of the paper", INK2, "normal", "normal")]
        for j, (t, c, st, wt) in enumerate(rows):
            s.text(ox + 36, gy + 40 + j * 17, t, size=13, fill=c, style=st, weight=wt)

    draws = [draw1, draw2, draw3, draw4, draw5]

    def card_frame(x, y, c):
        s.rect(x, y, cw, CH, stroke="none", fill=c)
        s.rect(x + 4, y, cw - 4, CH, stroke="none", fill=tint(c, 0.06))
        s.rect(x, y, cw, CH, stroke=c, fill="none", sw=1.5)

    for i in range(6):
        x = x0 + (i % cols) * (cw + gap)
        y = SY + (i // cols) * (CH + gap)
        tx = x + 16
        if i < 5:
            cq = KG_QUESTIONS[i]
            qb, ab, rb = blocks(cq)
            card_frame(x, y, BLUE)
            s.add(f'<text x="{tx}" y="{y + 20}" font-size="13" letter-spacing="1.2" '
                  f'fill="{INK2}">{escape(cq["tag"].upper())}</text>')
            assert len(cq["title"]) * 17 * 0.55 <= inner, cq["title"]
            s.text(tx, y + 42, cq["title"], size=17, weight="bold", fill=BLUE)
            yy = y + 64
            for ln in qb:
                s.text(tx, yy, ln, size=14, style="italic")
                yy += 14 * 1.28
            dy = y + 44 + nq * 14 * 1.28 + 24
            draws[i](tx, dy)
            yy = dy + DH + 14
            s.add(f'<path d="M{tx},{yy - 8} H{x + cw - 16}" stroke="{tint(BLUE, 0.4)}" '
                  f'stroke-width="1"/>')
            yy += 8
            for ln in ab:
                s.text(tx, yy, ln, size=13)
                yy += 13 * 1.28
            yy += 4
            for ln in rb:
                s.text(tx, yy, ln, size=13, fill=RED_TXT)
                yy += 13 * 1.28
            assert yy - 13 * 1.28 + 8 <= y + CH + 0.5, (cq["title"], yy, y + CH)
        else:                              # the sixth slot: what every link carries
            card_frame(x, y, BLUE)
            s.add(f'<text x="{tx}" y="{y + 20}" font-size="13" letter-spacing="1.2" '
                  f'fill="{INK2}">TRACED TO SOURCE</text>')
            s.text(tx, y + 42, "Where does it come from?", size=17, weight="bold", fill=BLUE)
            yy = s.para(tx, y + 64, "“How big is the change, how sure is it, and which table "
                        "says so?”", inner, size=14, style="italic")
            draw6(tx, y + 44 + nq * 14 * 1.28 + 24)
            yy = y + 44 + nq * 14 * 1.28 + 24 + DH + 14
            s.add(f'<path d="M{tx},{yy - 8} H{x + cw - 16}" stroke="{tint(BLUE, 0.4)}" '
                  f'stroke-width="1"/>')
            yy = s.para(tx, yy + 8, "Any claim traces back to a published table.", inner,
                        size=13) + 4
            s.text(tx, yy, "against: claims without numbers", size=13, fill=RED_TXT)
    s.add("</g>")
    s.save("figKG_questions.svg")


# ---------------------------------------------------------------- KG figure, map version
# Alternative to figKG_questions (side by side until one is chosen). Panel A draws the KG once
# (node types + named links, simplified from kg_schema; same map as the IAAS 2026 talk's
# kg_graph_* builds); panel B: five cards, each lighting ONE walk on a small copy of that map
# (card 1 = negative controls); panel C: the two-organism walk of one coculture study (both
# organisms measured in the same samples), drawn on its own layout. Generic and illustrative
# (invented values, plain words, no species or gene names).
# node: (cx, cy, w, card label, map label); card drawing frame is KGM_W x KGM_H units
KGM_W, KGM_H = 272, 170
KGM_NODES = {
    "paper": (30, 20, 56, "paper", "paper"),
    "func":  (110, 20, 70, "function", "function, pathway"),
    "og":    (210, 20, 104, "ortholog group", "ortholog group"),
    "exp":   (40, 92, 80, "experiment", "experiment"),
    "gene":  (146, 92, 48, "gene", "gene"),
    "gene2": (236, 92, 48, "gene", "gene"),
    "exp2":  (232, 144, 80, "experiment", "experiment"),
}
KGM_STACKED = {"paper", "exp", "gene", "exp2", "gene2"}   # there are many of these
# edge: (a, b, card label, map label, label pos 0-1, label dx, label dy, anchor); map labels
# take their own (dx, dy, anchor) from KGM_FULL_AT when given
KGM_EDGES = {
    "has_exp":  ("paper", "exp", "has", "has experiment", 0.5, -5, 4, "end"),
    "changes":  ("exp", "gene", "changes", "changes expression of", 0.5, 0, 22, "middle"),
    "discuss":  ("paper", "gene", "discusses", "discusses", 0.45, 6, -4, "start"),
    "func":     ("gene", "func", "has", "has function", 0.5, 5, 4, "start"),
    "og1":      ("gene", "og", "ortholog", "in ortholog group", 0.5, 6, 6, "start"),
    "og2":      ("gene2", "og", "", "", 0.5, 0, 0, "middle"),
    "changes2": ("exp2", "gene2", "changes", "changes expression of", 0.5, -6, 2, "end"),
}
# Panel A has its own aligned grid (the cards keep the compact layout above): columns
# paper/experiment | function/gene | ortholog group/gene/experiment of organism 2; node centres
# and link-name positions in units from the map's top-left.
KGM_MAP_AT = {"paper": (70, 20), "func": (240, 20), "og": (400, 20),
              "exp": (70, 108), "gene": (240, 108), "gene2": (400, 108),
              "exp2": (570, 108)}
KGM_FULL_AT = {   # link name: (x, y, anchor); diagonal names sit on their line
    "has_exp": (64, 68, "end"),
    "discuss": (157, 68, "middle"),
    "func": (234, 50, "end"),
    "og1": (320, 68, "middle"),
    "changes": (168, 135, "middle"),
    "changes2": (485, 135, "middle"),
}
KGM_CARDS = [
    dict(tag="with controls", title="Specific to this treatment?",
         q="Do these genes respond to this treatment only, or to any stress?",
         a="Only here, or also under other treatments (negative controls): "
           "a general stress response.",
         against="a stress response read as specific",
         nodes={"paper", "exp", "gene"}, edges={"has_exp", "changes"},
         notes=[("exp", -40, 40, "this treatment"), ("exp", -40, 57, "controls: other treatments")]),
    dict(tag="across organisms", title="In other organisms too?",
         q="Do related organisms switch on the same (ortholog) genes?",
         a="The same response across organisms, or one organism’s quirk.",
         against="one organism standing for all",
         nodes={"gene", "og", "gene2", "exp2"}, edges={"og1", "og2", "changes2"}),
    dict(tag="beyond the paper", title="What was overlooked?",
         q="Which genes react strongly, but no paper mentions them?",
         a="Genes the data flag but no paper discusses: new candidates.",
         against="the paper’s narrative",
         nodes={"paper", "exp", "gene"}, edges={"discuss", "has_exp", "changes"},
         dashed={"discuss"}),
    dict(tag="by function", title="What do they do?",
         q="Which kinds of genes react: uptake, nutrient use…?",
         a="The response summed up by function, e.g. mostly uptake.",
         against="a story built from hand-picked genes",
         nodes={"exp", "gene", "func"}, edges={"changes", "func"}),
    dict(tag="traced to source", title="Is every number grounded?",
         q="How big is the change, how sure is it, and which table says so?",
         a="Any claim traces back to a published table.",
         against="claims without numbers",
         nodes={"paper", "exp", "gene"}, edges={"has_exp", "changes"},
         callout=["hli, nitrogen starvation", "log2FC 7.7 · padj 6×10⁻²⁷",
                  "rank 2 of 1,849 · paper’s own table"]),
]
# Panel C: both organisms of one coculture, read from the same samples (one paper, one
# experiment per organism; e.g. a meta-transcriptome). Their genes meet at a molecule that one
# organism's genes make and the other's move. Not an ortholog walk: the genes are unrelated.
KGM_PAIR = dict(
    tag="both organisms, one study", title="Who gives, who takes?",
    q="Same samples, two organisms: does one switch on genes that make a molecule, "
      "the other genes that take it up?",
    a="Both sides of an exchange, from one study and one set of samples.",
    against="one side of the exchange read as the whole")
DIM_LINE, DIM_TXT = "#dddcd6", "#9e9d97"


def kg_map(s, ox, oy, kx=1.0, ky=1.0, kw=1.0, lit_nodes=None, lit_edges=None, full=False,
           dashed=(), hide=(), organisms=None, zones=True):
    """Draw the KG map at (ox, oy). lit_* None = the plain map (everything normal);
    otherwise lit nodes/edges are KG blue, the rest faded. full = map labels (panel A)."""
    plain = lit_nodes is None
    organisms = organisms or {}
    NH = 22

    def pos(n):
        cx, cy, w, lab, flab = KGM_NODES[n]
        text = flab if full else lab
        w = max(w * kw, len(text) * (14 if full else 13) * 0.53 + 18)
        if full:
            mx_, my_ = KGM_MAP_AT[n]
            return ox + mx_, oy + my_, w
        return ox + cx * kx, oy + cy * ky, w

    def border(n, tx, ty):
        cx, cy, w = pos(n)
        dx, dy = tx - cx, ty - cy
        sx = (w / 2 + 2) / abs(dx) if dx else 1e9
        sy = (NH / 2 + 2) / abs(dy) if dy else 1e9
        k = min(sx, sy)
        return cx + dx * k, cy + dy * k

    if zones:   # each organism's experiments and genes; paper, function, ortholog group are shared
        for nodes, zl, side in ((("exp", "gene"), "organism 1", "start"),
                                (("gene2", "exp2"), "organism 2", "end")):
            vis = [n for n in nodes if n not in hide]
            if not vis:
                continue
            xs = [(pos(n)[0] - pos(n)[2] / 2, pos(n)[0] + pos(n)[2] / 2 + 6) for n in vis]
            ys = [pos(n)[1] for n in vis]
            pad = 10 if full else 5          # cards: tight, so the two frames don't touch
            zx0, zx1 = min(a for a, _ in xs) - pad, max(b for _, b in xs) + pad - 2
            zy0 = min(ys) - NH / 2 - (16 if full else 12)
            zy1 = max(ys) + NH / 2 + (26 if full else 8)
            if full and zl == "organism 2":   # room for its name, right of the link name
                zx1 = max(zx1, 485 + ox + len("changes expression of") * 13 * 0.25
                          + len("organism 2") * 13 * 0.5 + 30)
            if not full and "exp" in vis:     # keep the 'changes' link name inside
                zy1 = max(zy1, pos("exp")[1] + 30)
            s.rect(zx0, zy0, zx1 - zx0, zy1 - zy0, stroke=LINE if full else DIM_LINE, fill="none",
                   rx=10, sw=1.2, dash="5 4")
            if full:
                s.text(zx0 + 10 if side == "start" else zx1 - 10, zy1 - 8, zl, size=13,
                       fill=INK2, anchor=side, style="italic")

    labels = []
    for key, (a, b, lab, flab, t, ldx, ldy, anchor) in KGM_EDGES.items():
        if a in hide or b in hide:
            continue
        on = plain or key in lit_edges
        (ax_, ay_, _), (bx_, by_, _) = pos(a), pos(b)
        p0, p1 = border(a, bx_, by_), border(b, ax_, ay_)
        col = (LINE if plain else BLUE) if on else DIM_LINE
        sw = 1.6 if plain else (2.6 if on else 1.3)
        dash = "5 3" if key in dashed else None
        s.colors.add(col)
        s.arrow([p0, p1], col, sw=sw, dash=dash)
        text = flab if full else lab
        if text and (on or full):
            lx = p0[0] + (p1[0] - p0[0]) * t + ldx
            ly = p0[1] + (p1[1] - p0[1]) * t + ldy
            if full:
                lx, ly, anchor = KGM_FULL_AT[key]
                lx, ly = ox + lx, oy + ly
            labels.append((lx, ly, text, anchor, BLUE if on else DIM_TXT))
    for lx, ly, text, anchor, c in labels:           # link names on white chips, above lines
        tw = len(text) * 13 * 0.46 + 6
        x0_ = lx - tw / 2 if anchor == "middle" else (lx - 3 if anchor == "start" else lx - tw + 3)
        s.rect(x0_, ly - 11, tw, 15, stroke="none", fill=BG, rx=3)
        s.text(lx, ly, text, size=13, fill=c, anchor=anchor, style="italic")
    for n, (cx, cy, w, lab, flab) in KGM_NODES.items():
        if n in hide:
            continue
        on = plain or n in lit_nodes
        x, y, w = pos(n)
        stroke = (INK2 if plain else BLUE) if on else DIM_LINE
        fill = (BG if plain else tint(BLUE, 0.10)) if on else BG
        if n in organisms and on:
            c = PHYTO if organisms[n] == "phyto" else BACT
            stroke, fill = c, tint(c, 0.18)
        if n in KGM_STACKED:
            for k in (2, 1):
                s.rect(x - w / 2 + 3 * k, y - NH / 2 - 3 * k, w, NH, stroke=stroke, fill=fill,
                       rx=6, sw=1.2)
        s.rect(x - w / 2, y - NH / 2, w, NH, stroke=stroke, fill=fill, rx=6,
               sw=2.0 if (on and not plain) else 1.4)
        s.text(x, y + 4.5, flab if full else lab, size=14 if full else 13,
               weight="bold" if on else "normal", fill=INK if on else DIM_TXT, anchor="middle")
    return pos


def figure_kg_map():
    W = 960
    cols, gap, x0 = 3, 12, 12
    cw = (W - 2 * x0 - (cols - 1) * gap) / cols
    inner = cw - 32
    assert KGM_W <= inner, (KGM_W, inner)

    def blocks(c, inner=inner):
        return (wrap(f"“{c['q']}”", inner, 14, k=0.48), wrap(c["a"], inner, 13, k=0.46),
                wrap(f"against: {c['against']}", inner, 13, k=0.46))
    nq = max(len(blocks(c)[0]) for c in KGM_CARDS)
    na = max(len(blocks(c)[1]) for c in KGM_CARDS)
    nr = max(len(blocks(c)[2]) for c in KGM_CARDS)
    DY = 44 + nq * 14 * 1.28 + 14                  # drawing top, from card top
    CH = round(DY + KGM_H + 14 + na * 13 * 1.28 + 4 + nr * 13 * 1.28 + 10)
    TOP = 6
    # panel A: the map, scaled up, link names in full
    KX, KY, KW = 1.72, 1.4, 1.3
    AH = 30 + max(y for _, y in KGM_MAP_AT.values()) + 11 + 26 + 4
    SY = AH + 14 + 30                              # cards start, under the panel B header
    cw2 = (W - 2 * x0 - gap) / 2                   # row 2: two wider cards, own height
    row2 = KGM_CARDS[cols:]
    TW2 = cw2 - 32 - KGM_W - 30                    # text column beside the map

    def side_h(c):
        qb, ab, rb = blocks(c, TW2)
        return len(qb) * 14 * 1.28 + 10 + len(ab) * 13 * 1.28 + 4 + len(rb) * 13 * 1.28
    DY2 = 54
    CH2 = round(DY2 + max(KGM_H + 8, max(side_h(c) for c in row2)) + 10)
    CY = SY + CH + gap + CH2 + 14 + 30             # panel C starts, under its header
    CHC = 222
    H = TOP + CY + CHC + 12
    s = SVG(W, H)
    s.colors |= {PHYTO, BACT, DIM_LINE}
    s.add(f'<g transform="translate(0,{TOP})">')

    # ---- panel A: the map
    s.text(x0, 18, "A", size=18, weight="bold")
    s.text(x0 + 22, 18, "The map: what the knowledge graph links", size=15, weight="bold",
           fill=BLUE)
    mx = x0 + 58
    kg_map(s, mx, 30, KX, KY, KW, full=True)
    map_right = mx + 652

    # ---- right of the map: how to read the cards
    rx = map_right + 16
    rw = W - x0 - rx
    ky = 56
    yy = s.para(rx, ky, "Each question below lights one walk on this map. "
                "A walk can join results from many papers.", rw, size=14)
    s.arrow([(rx, yy + 10), (rx + 40, yy + 10)], BLUE, sw=2.6)
    s.text(rx + 48, yy + 14, "a lit walk", size=13, fill=INK2)
    s.arrow([(rx + 4, yy + 32), (rx + 40, yy + 32)], DIM_LINE, sw=1.3)
    s.text(rx + 48, yy + 36, "the rest of the map", size=13, fill=INK2)
    assert rx + 48 + len("the rest of the map") * 13 * 0.5 <= W - x0

    # ---- panel B header, then the six cards
    s.text(x0, SY - 12, "B", size=18, weight="bold")
    s.text(x0 + 22, SY - 12, "Five questions, each one walk on the map", size=15,
           weight="bold", fill=BLUE)
    def card_frame(x, y, c, cw=cw, ch=CH):
        s.rect(x, y, cw, ch, stroke="none", fill=c)
        s.rect(x + 4, y, cw - 4, ch, stroke="none", fill=tint(c, 0.06))
        s.rect(x, y, cw, ch, stroke=c, fill="none", sw=1.5)

    cw1 = cw
    for i, c in enumerate(KGM_CARDS):
        if i < cols:
            cw, x, y, ch, dy0 = cw1, x0 + i * (cw1 + gap), SY, CH, DY
        else:
            cw, x, y, ch, dy0 = cw2, x0 + (i - cols) * (cw2 + gap), SY + CH + gap, CH2, DY2
        inner = cw - 32
        tx = x + 16
        wide = i >= cols
        qb, ab, rb = blocks(c, TW2 if wide else inner)
        card_frame(x, y, BLUE, cw, ch)
        s.add(f'<circle cx="{x + cw - 22}" cy="{y + 20}" r="11" fill="{BLUE}"/>')
        s.text(x + cw - 22, y + 24.5, str(i + 1), size=13, weight="bold", fill="#fff",
               anchor="middle")
        s.add(f'<text x="{tx}" y="{y + 20}" font-size="13" letter-spacing="1.2" '
              f'fill="{INK2}">{escape(c["tag"].upper())}</text>')
        assert len(c["title"]) * 17 * 0.55 <= inner, c["title"]
        s.text(tx, y + 42, c["title"], size=17, weight="bold", fill=BLUE)
        qx = tx + KGM_W + 20 if wide else tx        # wide cards: text right of the map
        yy = y + (DY2 + 14 if wide else 64)
        for ln in qb:
            s.text(qx, yy, ln, size=14, style="italic")
            yy += 14 * 1.28
        dx_, dy_ = (tx, y + dy0) if wide else (tx + (inner - KGM_W) / 2, y + dy0)
        hide = {"exp2"} if "callout" in c else c.get("hide", set())
        pos = kg_map(s, dx_, dy_, lit_nodes=c["nodes"], lit_edges=c["edges"],
                     dashed=c.get("dashed", ()), hide=hide, organisms=c.get("organisms"))
        for n, ndx, ndy, t in c.get("notes", []):
            nx, ny, _ = pos(n)
            s.text(nx + ndx, ny + ndy, t, size=13, fill=BLUE, style="italic")
        if "callout" in c:                          # the values one lit link carries
            ex, ey = dx_ + 128, dy_ + 104           # right of the 'changes' link name
            bx0, by0, bw, bh = dx_ + 48, dy_ + 124, KGM_W - 48, 3 * 15 + 8
            s.add(f'<path d="M{ex},{ey + 2} V{by0}" stroke="{BLUE}" stroke-width="1.4" '
                  f'stroke-dasharray="3 2"/>')
            s.rect(bx0, by0, bw, bh, stroke=BLUE, fill=tint(BLUE, 0.07), rx=6, sw=1.4)
            for j, t in enumerate(c["callout"]):
                if j == 0 and t.startswith("hli"):   # gene name in italics
                    s.add(f'<text x="{bx0 + 12}" y="{by0 + 17}" font-size="13" font-weight="bold" '
                          f'fill="{INK}"><tspan font-style="italic">hli</tspan>'
                          f'{escape(t[3:])}</text>')
                    continue
                s.text(bx0 + 12, by0 + 17 + j * 15, t, size=13,
                       weight="bold" if j == 0 else "normal", fill=INK2 if j == 2 else INK)
        if wide:
            yy += 6
        else:
            yy = dy_ + KGM_H + 14
            s.add(f'<path d="M{tx},{yy - 8} H{x + cw - 16}" stroke="{tint(BLUE, 0.4)}" '
                  f'stroke-width="1"/>')
            yy += 8
        for ln in ab:
            s.text(qx, yy, ln, size=13)
            yy += 13 * 1.28
        yy += 4
        for ln in rb:
            s.text(qx, yy, ln, size=13, fill=RED_TXT)
            yy += 13 * 1.28
        assert yy - 13 * 1.28 + 8 <= y + ch + 0.5, (c["title"], yy, y + ch)
    cw = cw1

    # ---- panel C: both organisms of one coculture, read from the same samples
    s.text(x0, CY - 12, "C", size=18, weight="bold")
    s.text(x0 + 22, CY - 12, "Both sides of a coculture", size=15, weight="bold",
           fill=BLUE)
    cwC = W - 2 * x0
    card_frame(x0, CY, BLUE, cwC, CHC)
    c = KGM_PAIR
    s.add(f'<circle cx="{x0 + cwC - 22}" cy="{CY + 20}" r="11" fill="{BLUE}"/>')
    s.text(x0 + cwC - 22, CY + 24.5, "6", size=13, weight="bold", fill="#fff", anchor="middle")
    # the diagram (left): paper -> two experiments (same samples) -> genes -> one molecule
    ox, oy = x0 + 24, CY + 16
    NH = 24
    P = {"paper": (255, 22, 170, "paper · one coculture", None),
         "e1": (95, 80, 180, "experiment · organism 1", None),
         "e2": (415, 80, 180, "experiment · organism 2", None),
         "g1": (95, 140, 90, "gene", PHYTO), "g2": (415, 140, 90, "gene", BACT),
         "mol": (255, 186, 100, "molecule", None)}

    def P_at(n):
        cx_, cy_, w_, *_ = P[n]
        return ox + cx_, oy + cy_, w_

    def P_edge(a, b, label, lx, ly, anchor, dash=None):
        (ax_, ay_, aw), (bx_, by_, bw_) = P_at(a), P_at(b)
        def brd(cx_, cy_, w_, tx_, ty_):
            dx, dy = tx_ - cx_, ty_ - cy_
            k = min((w_ / 2 + 2) / abs(dx) if dx else 1e9, (NH / 2 + 2) / abs(dy) if dy else 1e9)
            return cx_ + dx * k, cy_ + dy * k
        s.arrow([brd(ax_, ay_, aw, bx_, by_), brd(bx_, by_, bw_, ax_, ay_)], BLUE, sw=2.6, dash=dash)
        if label:
            tw = len(label) * 13 * 0.46 + 6
            x_ = ox + lx
            x0_ = x_ - tw / 2 if anchor == "middle" else (x_ - 3 if anchor == "start" else x_ - tw + 3)
            s.rect(x0_, oy + ly - 11, tw, 15, stroke="none", fill=tint(BLUE, 0.06), rx=3)
            s.text(x_, oy + ly, label, size=13, fill=BLUE, anchor=anchor, style="italic")

    P_edge("paper", "e1", "has experiment", 150, 46, "end")
    P_edge("paper", "e2", "has experiment", 360, 46, "start")
    P_edge("e1", "g1", "changes expression of", 101, 114, "start")
    P_edge("e2", "g2", "changes expression of", 409, 114, "end")
    P_edge("g1", "mol", "makes", 168, 180, "end")
    P_edge("g2", "mol", "moves", 342, 180, "start")
    # the same samples: one coculture, both organisms measured
    (e1x, e1y, e1w), (e2x, e2y, e2w) = P_at("e1"), P_at("e2")
    s.add(f'<path d="M{e1x + e1w / 2 + 4},{e1y} H{e2x - e2w / 2 - 4}" stroke="{INK2}" '
          f'stroke-width="1.3" stroke-dasharray="4 3"/>')
    s.rect((e1x + e2x) / 2 - 52, e1y - 9, 104, 17, stroke="none", fill=tint(BLUE, 0.06), rx=3)
    s.text((e1x + e2x) / 2, e1y + 4.5, "same samples", size=13, fill=INK2, anchor="middle",
           style="italic")
    for n, (cx_, cy_, w_, lab, org) in P.items():
        x_, y_, _ = P_at(n)
        stroke, fill = (org, tint(org, 0.18)) if org else (BLUE, tint(BLUE, 0.10))
        if n != "mol":
            for k in (2, 1):
                s.rect(x_ - w_ / 2 + 3 * k, y_ - NH / 2 - 3 * k, w_, NH, stroke=stroke, fill=fill,
                       rx=6, sw=1.2)
        s.rect(x_ - w_ / 2, y_ - NH / 2, w_, NH, stroke=stroke, fill=fill, rx=6, sw=2.0)
        s.text(x_, y_ + 4.5, lab, size=13, weight="bold", anchor="middle")
    # the text (right)
    tx = ox + 545
    tw_ = x0 + cwC - 16 - tx
    s.add(f'<text x="{tx}" y="{CY + 20}" font-size="13" letter-spacing="1.2" '
          f'fill="{INK2}">{escape(c["tag"].upper())}</text>')
    s.text(tx, CY + 42, c["title"], size=17, weight="bold", fill=BLUE)
    yy = s.para(tx, CY + 64, f"“{c['q']}”", tw_, size=14, style="italic")
    s.add(f'<path d="M{tx},{yy + 2} H{x0 + cwC - 16}" stroke="{tint(BLUE, 0.4)}" '
          f'stroke-width="1"/>')
    yy = s.para(tx, yy + 20, c["a"], tw_, size=13)
    yy = s.para(tx, yy + 4, f"against: {c['against']}", tw_, size=13, fill=RED_TXT)
    assert yy <= CY + CHC, ("panel C text", yy, CY + CHC)
    s.add("</g>")
    s.save("figKG_questions_map.svg")


# ---------------------------------------------------------------- Overview figure
# Spock's parts and how they fit (draft "Spock as a concept"). One red "against:" line per
# part names the bias it answers. KG counts from release 0.1.0-alpha.10 (kg_release_info, built 2026-12-09).
KG_RELEASE = "0.1.0-alpha.10"


def figure_overview_detailed():
    """Spock's three parts as large icons joined like a system, details as callouts.
    KG counts: release KG_RELEASE (kg_release_info)."""
    import math
    W, H, Y = 960, 520, 204
    s = SVG(W, H)
    s.text(12, 28, "Spock: an AI research assistant grounded in a knowledge graph", size=20,
           weight="bold")
    KG_C, MID_C, RES_C = (150, Y, 70), (455, Y, 80), (830, Y, 70)
    spans = []                             # (x0, y0, x1, y1) of every pill, for overlap checks

    def pill(px, py, t, c):
        w = len(t) * 13 * 0.47 + 22
        s.rect(px - w / 2, py - 12, w, 24, stroke=tint(c, 0.5), fill=BG, rx=12, sw=1.3)
        s.text(px, py + 4.5, t, size=13, anchor="middle")
        box = (px - w / 2, py - 12, px + w / 2, py + 12)
        for o in spans:
            assert box[2] <= o[0] or box[0] >= o[2] or box[3] <= o[1] or box[1] >= o[3], (t, o)
        assert 4 <= box[0] and box[2] <= W - 4, t
        spans.append(box)

    def stack(px, py, items, c, target=None):
        """Pills stacked downward from (px, py); one leader from the last pill to target."""
        if target:
            tx, ty, r = target
            ly = py + (len(items) - 1) * 32 + 12
            d = math.hypot(px - tx, ly - ty)
            ex, ey = tx + (px - tx) * (r + 3) / d, ty + (ly - ty) * (r + 3) / d
            s.add(f'<path d="M{px},{ly} L{ex:.1f},{ey:.1f}" stroke="{tint(c, 0.5)}" '
                  f'stroke-width="1.4"/>')
        for k, t in enumerate(items):
            pill(px, py + k * 32, t, c)

    def part(c, color, title, instead, tcolor=None):
        x, y, r = c
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{tint(color, 0.12)}" stroke="{color}" '
              f'stroke-width="2"/>')
        s.text(x, y + r + 28, title, size=17, weight="bold", fill=tcolor or color,
               anchor="middle")
        s.text(x, y + r + 47, f"instead of {instead}", size=13, fill=INK2, anchor="middle",
               style="italic")

    def label(x, y, t, c):
        s.text(x, y, t, size=13, fill=c, anchor="middle", style="italic")

    # links between the parts
    s.add(f'<path d="M{KG_C[0] + KG_C[2]},{Y} H{MID_C[0] - MID_C[2]}" stroke="{BLUE}" '
          f'stroke-width="3"/>')
    label((KG_C[0] + KG_C[2] + MID_C[0] - MID_C[2]) / 2, Y - 10, "queries", BLUE)
    s.add(f'<path d="M{MID_C[0] + MID_C[2]},{Y} H{RES_C[0] - RES_C[2]}" stroke="{ORANGE}" '
          f'stroke-width="3"/>')
    label((MID_C[0] + MID_C[2] + RES_C[0] - RES_C[2]) / 2, Y - 10, "dialog", ORANGE_TXT)

    # knowledge graph
    part(KG_C, BLUE, "Knowledge graph", "one paper’s story")
    x, y = KG_C[0], KG_C[1]
    nodes = [(x - 30, y - 16), (x + 22, y - 30), (x + 34, y + 16), (x - 18, y + 28), (x + 2, y - 2)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (4, 2), (1, 4)):
        s.add(f'<path d="M{nodes[a][0]},{nodes[a][1]} L{nodes[b][0]},{nodes[b][1]}" '
              f'stroke="{BLUE}" stroke-width="2.2"/>')
    for nx, ny in nodes:
        s.add(f'<circle cx="{nx}" cy="{ny}" r="8" fill="{BLUE}"/>')
    stack(130, 64, ["128 organisms · 330,531 genes", "340 experiments · 60 papers"], BLUE, KG_C)
    stack(150, 360, ["published tables, not narratives", "grows with a lab’s own data"], BLUE)

    # the AI agent and its research protocol (the harness)
    part(MID_C, VIOLET, "AI agent + protocol", "an AI that guesses and agrees")
    x, y = MID_C[0], MID_C[1]
    s.rect(x - 40, y - 46, 80, 46, stroke=INK, fill=BG, rx=8, sw=2)
    s.text(x, y - 18, "AI agent", size=14, weight="bold", anchor="middle")
    s.rect(x - 24, y + 8, 48, 44, stroke=VIOLET, fill=BG, rx=3, sw=2)
    for j, w in enumerate((32, 32, 22)):
        s.add(f'<path d="M{x - 16},{y + 19 + j * 10} H{x - 16 + w}" stroke="{VIOLET}" '
              f'stroke-width="2"/>')
    stack(370, 64, ["Claude Code", "connector: the KG’s tools"], VIOLET, MID_C)
    stack(580, 64, ["rules learned from failures", "plan, then run; a 2nd AI reviews"],
          VIOLET, MID_C)

    # researcher in charge
    part(RES_C, ORANGE, "Researcher in charge", "answers no one can check", INK)
    x, y = RES_C[0], RES_C[1]
    s.add(f'<circle cx="{x}" cy="{y - 18}" r="20" fill="{ORANGE}"/>'
          f'<path d="M{x - 36},{y + 40} a36,34 0 0 1 72,0 Z" fill="{ORANGE}"/>')
    stack(830, 64, ["asks the question", "approves every step"], ORANGE, RES_C)
    stack(830, 360, ["explores the results with the AI", "decides what the results mean"], ORANGE)

    # the record, below the dialog: the agent writes it, the researcher reviews it
    rx, ry = 606, 318
    wy = Y + 34                            # writes: elbow out of the agent, down onto the record
    s.arrow([(MID_C[0] + math.sqrt(MID_C[2] ** 2 - 34 ** 2), wy), (rx + 30, wy),
             (rx + 30, ry - 4)], INK2, sw=2)
    label(rx - 12, wy - 8, "writes", INK2)
    vx = 708                               # reviews: elbow out of the researcher, onto the record
    s.arrow([(RES_C[0] - math.sqrt(RES_C[2] ** 2 - 34 ** 2), wy), (vx, wy), (vx, ry + 40),
             (rx + 84, ry + 40)], ORANGE, sw=2, dash="5 4")
    s.text(vx + 8, wy + 22, "reviews", size=13, fill=ORANGE_TXT, style="italic")
    for k in range(3):
        s.rect(rx + k * 10, ry + k * 10, 56, 68, stroke=ORANGE, fill=BG, rx=4, sw=1.8)
        for j in range(3):
            s.add(f'<path d="M{rx + k * 10 + 10},{ry + k * 10 + 18 + j * 12} '
                  f'H{rx + k * 10 + (46 if j < 2 else 34)}" stroke="{tint(ORANGE, 0.5)}" '
                  f'stroke-width="2"/>')
    s.add(f'<circle cx="{rx + 12}" cy="{ry + 84}" r="6" fill="#fff" stroke="{ORANGE}" '
          f'stroke-width="2.4"/>')
    s.text(rx + 38, ry + 116, "The record", size=17, weight="bold", anchor="middle")
    stack(rx + 38, ry + 140, ["plan · code · data · figures · paper",
                              "in git: the files remember"], ORANGE)
    assert ry + 140 + 32 + 12 + 6 <= H
    s.save("drafts/figOV_overview_detailed.svg")

KG_ICON = "dots"   # overview KG circle: "map" (Figure 2 outline) or "dots"


def figure_overview():
    """First figure: Spock's three parts and the record, one line each, with a pointer to the
    figure that expands each part. Detail lives in those figures (detailed draft:
    figure_overview_detailed)."""
    import math
    W, H, Y = 960, 400, 132
    s = SVG(W, H)
    s.text(12, 28, "Spock: an AI research assistant grounded in a knowledge graph", size=20,
           weight="bold")
    KG_C, MID_C, RES_C = (150, Y, 80), (455, Y, 80), (830, Y, 70)

    def part(c, color, title, line, fig, tcolor=None, extra=None):
        x, y, r = c
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{tint(color, 0.12)}" stroke="{color}" '
              f'stroke-width="2"/>')
        s.text(x, y + r + 28, title, size=17, weight="bold", fill=tcolor or color,
               anchor="middle")
        s.text(x, y + r + 48, line, size=14, anchor="middle")
        yy = y + r + 68
        for ln in extra or []:             # KG sizes (release KG_RELEASE)
            s.text(x, yy, ln, size=13, fill=INK2, anchor="middle")
            yy += 18
        yy += 2 if extra else 0
        s.text(x, yy, fig, size=13, fill=INK2, anchor="middle", style="italic")

    def label(x, y, t, c):
        s.text(x, y, t, size=13, fill=c, anchor="middle", style="italic")

    s.add(f'<path d="M{KG_C[0] + KG_C[2]},{Y} H{MID_C[0] - MID_C[2]}" stroke="{BLUE}" '
          f'stroke-width="3"/>')
    label((KG_C[0] + KG_C[2] + MID_C[0] - MID_C[2]) / 2, Y - 10, "queries", BLUE)
    s.add(f'<path d="M{MID_C[0] + MID_C[2]},{Y} H{RES_C[0] - RES_C[2]}" stroke="{ORANGE}" '
          f'stroke-width="3"/>')
    label((MID_C[0] + MID_C[2] + RES_C[0] - RES_C[2]) / 2, Y - 10, "dialog", ORANGE_TXT)

    part(KG_C, BLUE, "Knowledge graph", "published results of 60 papers", "Figure 2",
         extra=["340 experiments · 128 organisms", "330,531 genes"])
    x, y = KG_C[0], KG_C[1]
    if KG_ICON == "map":
        # a few of Figure 2's things, named, joined by one lit walk; the rest of the graph pale
        NODES = {"paper": (-26, -46, 46, "paper"), "exp": (-26, 20, 80, "experiment"),
                 "gene": (44, -12, 42, "gene"),
                 "b1": (44, 34, 24, None), "b2": (2, 56, 24, None), "b3": (-60, -14, 20, None),
                 "b4": (30, -54, 22, None)}
        EDGES = [("paper", "exp", 1), ("exp", "gene", 1),
                 ("paper", "gene", 0), ("gene", "b1", 0), ("b1", "b2", 0), ("exp", "b2", 0),
                 ("paper", "b3", 0), ("exp", "b3", 0), ("gene", "b4", 0)]
        for a, b, on in sorted(EDGES, key=lambda e: e[2]):
            (ax_, ay_, *_), (bx_, by_, *_) = NODES[a], NODES[b]
            s.add(f'<path d="M{x + ax_},{y + ay_} L{x + bx_},{y + by_}" '
                  f'stroke="{BLUE if on else tint(BLUE, 0.35)}" stroke-width="{2.6 if on else 1.4}"/>')
        for n, (nx, ny, w, lab) in NODES.items():
            if lab:
                s.rect(x + nx - w / 2, y + ny - 11, w, 22, stroke=BLUE, fill=BG, rx=5, sw=2)
                s.text(x + nx, y + ny + 4.5, lab, size=13, weight="bold", anchor="middle")
            else:
                s.rect(x + nx - w / 2, y + ny - 7, w, 14, stroke=tint(BLUE, 0.5), fill="#fff",
                       rx=4, sw=1.4)
    else:
        # a small graph, one walk lit in blue (Figure 2's idea) and named; the rest pale
        N = {"p": (-34, -38), "e": (-4, 2), "g": (42, -16), "a": (30, -56), "b": (-60, -6),
             "c": (-32, 46), "d": (24, 48), "f": (58, 22)}
        E = [("p", "e"), ("e", "g"), ("p", "a"), ("a", "g"), ("p", "b"), ("b", "e"),
             ("e", "c"), ("e", "d"), ("c", "d"), ("d", "f"), ("g", "f")]
        WALK = {("p", "e"), ("e", "g")}
        for u, v in sorted(E, key=lambda e: e in WALK):
            on = (u, v) in WALK
            (ux, uy), (vx, vy) = N[u], N[v]
            s.add(f'<path d="M{x + ux},{y + uy} L{x + vx},{y + vy}" '
                  f'stroke="{BLUE if on else tint(BLUE, 0.35)}" stroke-width="{3 if on else 1.6}"/>')
        lit = {n for e in WALK for n in e}
        for n, (nx, ny) in N.items():
            if n in lit:
                s.add(f'<circle cx="{x + nx}" cy="{y + ny}" r="8" fill="{BLUE}"/>')
            else:
                s.add(f'<circle cx="{x + nx}" cy="{y + ny}" r="7" fill="#fff" '
                      f'stroke="{tint(BLUE, 0.5)}" stroke-width="1.8"/>')
        for n, dx, dy, anchor, lab in (("p", 12, -6, "start", "paper"),
                                       ("e", 0, 24, "middle", "experiment"),
                                       ("g", 0, -14, "middle", "gene")):
            nx, ny = N[n]
            # Halo as a separate text under the label: Word ignores
            # paint-order, so a stroke on the label itself hides the letters.
            s.add(f'<text x="{x + nx + dx}" y="{y + ny + dy}" font-size="13" '
                  f'fill="{tint(BLUE, 0.12)}" text-anchor="{anchor}" '
                  f'stroke="{tint(BLUE, 0.12)}" stroke-width="4" '
                  f'stroke-linejoin="round">{lab}</text>')
            s.add(f'<text x="{x + nx + dx}" y="{y + ny + dy}" font-size="13" '
                  f'fill="{INK}" text-anchor="{anchor}">{lab}</text>')

    part(MID_C, INK2, "AI agents + protocol", "rules and a plan they must follow",
         "Figures 3–4, S1", INK)
    x, y = MID_C[0], MID_C[1]
    # the agents as a small flow (Figure S1 in brief): the main agent hands work out, gets it back
    def abox(cx, cy, w, lab, main=False):
        s.rect(cx - w / 2, cy - 12, w, 24, stroke=INK, fill="#fff", rx=6, sw=2 if main else 1.5)
        s.text(cx, cy + 4.5, lab, size=13, weight="bold" if main else "normal", anchor="middle")
    abox(x, y - 44, 60, "main", main=True)
    for dx, lab in ((-38, "coder"), (38, "critic")):
        s.arrow([(x + dx * 0.45, y - 31), (x + dx * 0.9, y - 13)], INK2, sw=1.5, both=True)
        abox(x + dx, y + 0, 54, lab)
    # the protocol: three of Figure 3's safeguard icons
    for k, title in enumerate(("The test is fixed first", "Separate the roles",
                               "Built into the structure")):
        cd = card(title)
        cx_, cy_ = x + (k - 1) * 32, y + 40
        s.add(f'<circle cx="{cx_}" cy="{cy_}" r="13" fill="#fff" stroke="{cd["color"]}" '
              f'stroke-width="1.6"/>')
        s.add(f'<g transform="translate({cx_ - 9},{cy_ - 9}) scale(0.75)">')
        icon_cards(s, cd["icon"], 0, 0, cd["color"])
        s.add("</g>")

    part(RES_C, ORANGE, "Researcher in charge", "asks, explores, decides", "Figure 4", INK)
    x, y = RES_C[0], RES_C[1]
    # one large person, drawn as line art like every other mark in the figure
    s.add(f'<circle cx="{x}" cy="{y - 16}" r="17" fill="#fff" stroke="{ORANGE}" stroke-width="2.4"/>'
          f'<path d="M{x - 31},{y + 34} a31,29 0 0 1 62,0 Z" fill="#fff" stroke="{ORANGE}" '
          f'stroke-width="2.4" stroke-linejoin="round"/>')

    # the record: the agent writes it, the researcher reviews it
    rx, ry = 606, Y + 104
    wy = Y + 34
    s.arrow([(MID_C[0] + math.sqrt(MID_C[2] ** 2 - 34 ** 2), wy), (rx + 30, wy),
             (rx + 30, ry - 4)], INK2, sw=2)
    label(rx - 12, wy - 8, "writes", INK2)
    vx = 708
    s.arrow([(RES_C[0] - math.sqrt(RES_C[2] ** 2 - 34 ** 2), wy), (vx, wy), (vx, ry + 40),
             (rx + 84, ry + 40)], ORANGE, sw=2, dash="5 4")
    s.text(vx + 8, wy + 22, "reviews", size=13, fill=ORANGE_TXT, style="italic")
    for k in range(3):
        s.rect(rx + k * 10, ry + k * 10, 56, 68, stroke=ORANGE, fill=BG, rx=4, sw=1.8)
        for j in range(3):
            s.add(f'<path d="M{rx + k * 10 + 10},{ry + k * 10 + 18 + j * 12} '
                  f'H{rx + k * 10 + (46 if j < 2 else 34)}" stroke="{tint(ORANGE, 0.5)}" '
                  f'stroke-width="2"/>')
    # each approved step saved (the ring of Figures 4 and S1), a git-like line beside the pages
    gx = rx - 24
    s.add(f'<path d="M{gx},{ry + 10} V{ry + 82}" stroke="{ORANGE}" stroke-width="2"/>')
    for k in range(4):
        s.add(f'<circle cx="{gx}" cy="{ry + 10 + k * 24}" r="6" fill="#fff" stroke="{ORANGE}" '
              f'stroke-width="2.6"/>')
    s.text(rx + 38, ry + 116, "The record", size=17, weight="bold", anchor="middle")
    s.text(rx + 38, ry + 136, "every step on file", size=14, anchor="middle")
    assert ry + 136 + 12 <= H
    s.save("figOV_overview.svg")


F4_RH = 25                               # row height of the frozen-plan sheet
F4_BH = 34 + len(FRAMING) * F4_RH + 30   # its height


def f4_frozen_plan(s, bx, by, shw=600):
    """Panel B of Figure 4 (both versions): the frozen plan, quoted from plan-phase.md."""
    RH = F4_RH
    pr = card("Pre-register the test")
    c = pr["color"]
    s.text(14, by + 24, "B", size=18, weight="bold")
    s.rect(bx, by, shw, F4_BH, stroke=c, fill="#fff", rx=8, sw=1.5)
    s.rect(bx, by, shw, 34, stroke="none", fill=c, rx=8)
    s.rect(bx, by + 20, shw, 14, stroke="none", fill=c, rx=0)
    s.add(f'<g transform="translate({bx + 12},{by + 6}) scale(0.92)">')
    icon_cards(s, pr["icon"], 0, 0, "#fff")
    s.add("</g>")
    s.text(bx + 44, by + 23, "The frozen plan", size=16, weight="bold", fill="#fff")
    s.text(bx + 44 + 15 * 16 * 0.5 + 8, by + 23, "— fixed before the result is seen", size=14,
           fill="#fff")
    stamp_l = bx + shw - 150
    for i, (head, frag) in enumerate(FRAMING):
        yy = by + 34 + i * RH
        s.text(bx + 16, yy + 18, head, size=14, weight="bold")
        assert bx + 196 + (len(frag) + 2) * 14 * 0.48 <= stamp_l, frag
        s.text(bx + 196, yy + 18, f"“{frag}”", size=14, style="italic")
        s.add(f'<path d="M{bx + 16},{yy + RH} H{bx + shw - 16}" stroke="{tint(c, 0.25)}"/>')
    fy = by + 34 + len(FRAMING) * RH + 19
    s.text(bx + 16, fy, "Run order", size=14, weight="bold")
    s.text(bx + 196, fy, FRAMING_FOOTER.rstrip("."), size=14, style="italic")
    scx, scy = bx + shw - 82, by + 34 + 3.5 * RH
    s.add(f'<g transform="rotate(-10 {scx} {scy})">'
          f'<rect x="{scx - 62}" y="{scy - 20}" width="124" height="40" rx="6" fill="#fff" '
          f'fill-opacity="0.85" stroke="{c}" stroke-width="3"/>'
          f'<text x="{scx}" y="{scy + 7}" font-size="20" font-weight="bold" fill="{c}" '
          f'text-anchor="middle" letter-spacing="3">FROZEN</text></g>')


# ---------------------------------------------------------------- Figure 4 (the process)
# Premise: this is how valid research gets done. The process is the figure; the safeguards are
# small Figure 3 icons on it (Figure 3 explains them). B = the frozen plan, C = the loop in every phase.
def figure4_process():
    W = 960
    PY = 44                             # phase boxes: top (height from their checklists, below)
    bx, shw = 40, 600
    bh = F4_BH

    def ring(x, y):
        s.add(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="{ORANGE}" stroke-width="2.6"/>')

    def diamond(cx, cy, hw=40, hh=24):
        s.add(f'<polygon points="{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}" '
              f'fill="{tint(ORANGE, 0.14)}" stroke="{ORANGE}" stroke-width="1.6"/>')
        s.text(cx, cy + 4.5, "approve?", size=13, weight="bold", anchor="middle")

    def icons(cx, y, titles, k=0.9):
        step = 30
        x0 = cx - (len(titles) - 1) * step / 2
        for i, ti in enumerate(titles):
            cd = card(ti)
            s.add(f'<g transform="translate({x0 + i * step - 12 * k},{y}) scale({k})">')
            icon_cards(s, cd["icon"], 0, 0, cd["color"])
            s.add("</g>")

    # ================= panel A: the process
    PHASES = [   # (name, purpose, the concrete checks, Figure 3 points at work)
        ("1 · Plan", "turn the question into a test, built with the researcher",
         ["show what the KG holds", "a throwaway test: can the approach work?",
          "controls and decision rule fixed (B)", "plan reviewed by an AI blind to results"],
         ["Look it up", "The researcher steers", "The test is fixed first", "Separate the roles"]),
        ("2 · Build the method", "make the method and prove it works",
         ["toy data in the real file format", "an answer built another way",
          "a fresh review of the code"],
         ["Separate the roles", "Built into the structure"]),
        ("3 · Analyse", "run the planned test; the rest is exploratory",
         ["the package’s own statistics", "right background, multiple testing",
          "numbers before interpretation"],
         ["Look it up", "The test is fixed first", "Separate the roles"]),
        ("4 · Evaluate", "weigh the results against other studies",
         ["each finding set against other KG studies", "labelled tested or exploratory",
          "every claim re-checked against files"],
         ["Look it up", "The test is fixed first", "Separate the roles"]),
        ("5 · Write up", "the paper, written for its reader",
         ["‘all’, ‘therefore’ need a number", "numbers re-checked since review",
          "each section read cold"],
         ["Separate the roles", "Built into the structure"]),
    ]
    G, PW = 26, 146                      # gap between phases (holds the approval ring), box width
    CK = 13 * 1.22                       # checklist line height
    cks = [[wrap(t, PW - 30, 13, k=0.47) for t in ph[2]] for ph in PHASES]
    ck_h = max(sum(len(l) * CK + 5 for l in c) for c in cks)
    PH = 96 + ck_h + 50                  # purpose, checklist, icon row
    by = PY + PH + 118                   # panels B and C
    s = SVG(W, round(by + bh + 12))
    s.text(12, PY + 20, "A", size=18, weight="bold")
    xs, ws = [40], [PW]
    BAR = (xs[0] + PW + G, 20)           # PLAN FROZEN bar
    x = BAR[0] + BAR[1] + 14
    for _ in range(4):
        xs.append(x); ws.append(PW); x += PW + G
    assert xs[-1] + ws[-1] + G <= W - 8, xs
    ym = PY + PH / 2
    for (name, purpose, _, sg), ck, x, w in zip(PHASES, cks, xs, ws):
        s.rect(x, PY, w, PH, stroke=INK2, fill="#fff", rx=8)
        s.text(x + w / 2, PY + 24, name, size=14, weight="bold", anchor="middle")
        pl = wrap(purpose, w - 14, 13, k=0.48)
        assert len(pl) <= 3, pl
        for i, ln in enumerate(pl):
            s.text(x + w / 2, PY + 46 + i * 16, ln, size=13, fill=INK2, anchor="middle")
        s.add(f'<path d="M{x + 12},{PY + 90} H{x + w - 12}" stroke="{LINE}"/>')
        yy = PY + 108
        for lines in ck:
            s.add(f'<path d="M{x + 11},{yy - 5} l3,3 l5,-6" fill="none" stroke="{INK2}" '
                  f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
            for ln in lines:
                s.text(x + 24, yy, ln, size=13)
                yy += CK
            yy += 5
        s.add(f'<path d="M{x + 12},{PY + PH - 44} H{x + w - 12}" stroke="{LINE}"/>')
        icons(x + w / 2, PY + PH - 36, sg)
    # approvals between phases (and after the last), the frozen bar after the plan
    s.rect(BAR[0], PY - 10, BAR[1], PH + 20, stroke="none", fill=INK, rx=4)
    s.add(f'<text x="0" y="0" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle" '
          f'transform="translate({BAR[0] + 14.5},{ym}) rotate(-90)">PLAN FROZEN</text>')
    s.arrow([(xs[0] + ws[0], ym), (BAR[0] - 1, ym)], INK, sw=2)
    ring(xs[0] + ws[0] + 12, ym)
    s.arrow([(BAR[0] + BAR[1], ym), (xs[1] - 1, ym)], INK, sw=2)
    for i in range(1, 5):
        a = xs[i] + ws[i]
        end = xs[i + 1] - 1 if i < 4 else a + G - 4
        s.arrow([(a, ym), (end, ym)], INK, sw=2)
        ring(a + G / 2, ym)
    # reopen: results that contradict the plan send it back, on the record
    yr = PY + PH + 18
    s.arrow([(xs[2] + ws[2] / 2, PY + PH), (xs[2] + ws[2] / 2, yr), (xs[0] + ws[0] / 2, yr),
             (xs[0] + ws[0] / 2, PY + PH + 2)], INK, dash="2 3", sw=1.6)
    s.text(xs[2] + ws[2] / 2 + 10, yr + 5, "results contradict the plan → plan reopened, change recorded",
           size=13, fill=INK, style="italic")
    ly = yr + 36
    f4_legend(s, xs[0], W - 12, ly)
    ring(xs[0] + 6, ly + 24.5)
    s.text(xs[0] + 18, ly + 29, "the researcher approves the phase; every approval is saved",
           size=13, fill=INK2)

    f4_frozen_plan(s, bx, by, shw)

    # ================= panel C: inside every phase
    cx0 = bx + shw + 40
    s.text(cx0 - 4, by + 24, "C", size=18, weight="bold")
    s.text(cx0 + 18, by + 23, "Inside every phase", size=14, weight="bold")
    bw, bxx = 196, cx0 + 44
    mx = bxx + bw / 2
    s.rect(bxx, by + 40, bw, 38, stroke=INK2, fill="#fff", rx=8)
    s.text(mx, by + 64, "the AI does the work", size=13, anchor="middle")
    s.arrow([(mx, by + 78), (mx, by + 99)])
    sr = card("Separate the roles")
    s.rect(bxx, by + 100, bw, 38, stroke=sr["color"], fill=tint(sr["color"], 0.06), rx=8)
    s.add(f'<g transform="translate({bxx + 8},{by + 108}) scale(0.9)">')
    icon_cards(s, sr["icon"], 0, 0, sr["color"])
    s.add("</g>")
    s.text(mx + 12, by + 124, "a fresh AI checks it", size=13, anchor="middle")
    s.arrow([(mx, by + 138), (mx, by + 159)])
    dy = by + 184
    diamond(mx, dy)
    s.arrow([(mx + 40, dy), (W - 14, dy)], INK, sw=2)
    ring(mx + 40 + 22, dy)
    s.text((mx + 40 + W - 14) / 2 + 8, dy - 12, "next phase", size=13, fill=INK2, anchor="middle",
           style="italic")
    s.arrow([(mx - 40, dy), (cx0 + 20, dy), (cx0 + 20, by + 59), (bxx - 1, by + 59)], dash="5 3")
    s.text(cx0 + 26, dy + 22, "revise or redo", size=13, fill=INK2, style="italic")
    assert dy + 40 <= by + bh + 12
    s.save("fig4_process.svg")


def f4_legend(s, x0, x1, y):
    """One row: the five Figure 3 points (icon + name), spread evenly from x0 to x1."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    fp = FontProperties(family="Arial", weight="bold")   # what Chrome draws for FONT on Windows
    k, gap_min = 0.85, 14
    x = x0
    widths = [24 * k + 6 + TextPath((0, 0), c["title"], size=13, prop=fp).get_extents().width
              for c in CARDS5]
    gap = (x1 - x - sum(widths)) / (len(CARDS5) - 1)
    assert gap >= gap_min, gap
    for c, w in zip(CARDS5, widths):
        s.add(f'<g transform="translate({x},{y - 10}) scale({k})">')
        icon_cards(s, c["icon"], 0, 0, c["color"])
        s.add("</g>")
        s.text(x + 24 * k + 6, y + 5, c["title"], size=13, weight="bold", fill=c["color"])
        x += w + gap


# Figure 4 mockups, options 2 (three lanes) and 3 (table): same content, panel A only.
F4_ROWS = [  # name, AI does, fresh AI checks, researcher, safeguards (no Separate the roles: it is the layout)
    ("1 · Plan", "shows what the KG holds, tests the approach, drafts the plan",
     "reviews the plan, blind to the results", "asks the question, agrees each step",
     ["Look it up", "The researcher steers", "The test is fixed first"]),
    ("2 · Build the method", "builds the method, tests it on toy data and an independent answer",
     "reviews the code", "agrees what the stage does", ["Built into the structure"]),
    ("3 · Analyse", "runs the planned test; numbers before interpretation",
     "re-checks every claim against the files", "explores the results with the AI",
     ["Look it up", "The test is fixed first"]),
    ("4 · Evaluate", "sets the results against other studies",
     "re-checks every claim against the files", "decides what the results mean",
     ["Look it up", "The test is fixed first"]),
    ("5 · Write up", "drafts the paper", "reads each section cold, as a reader",
     "reads and approves the paper", ["Built into the structure"]),
]


def _f4_icons(s, cx, y, titles, k=0.9):
    step = 30
    x0 = cx - (len(titles) - 1) * step / 2
    for i, ti in enumerate(titles):
        cd = card(ti)
        s.add(f'<g transform="translate({x0 + i * step - 12 * k},{y}) scale({k})">')
        icon_cards(s, cd["icon"], 0, 0, cd["color"])
        s.add("</g>")


def _f4_lines(s, cx, y, text, w, size=13, fill=INK, max_lines=3):
    ls = wrap(text, w, size, k=0.48)
    assert len(ls) <= max_lines, ls
    for i, ln in enumerate(ls):
        s.text(cx, y + i * 16, ln, size=size, fill=fill, anchor="middle")


def figure4_lanes():
    """Figure 4, alternative: who works, who checks, who decides, phase by phase; same panel B."""
    W = 960
    by = 430
    s = SVG(W, by + F4_BH + 12)
    s.text(14, 38, "A", size=18, weight="bold")
    sr = card("Separate the roles")
    G = 14
    bar = 104 + 150 + 8
    cw = (W - 12 - (bar + 30) - 3 * G) / 4
    xs = [104] + [bar + 30 + i * (cw + G) for i in range(4)]
    ws = [150] + [cw] * 4
    lanes = [("Researcher", ORANGE, 58, 82), ("AI", INK2, 148, 128), ("Fresh AI", sr["color"], 284, 66)]
    for name, c, y, h in lanes:
        s.rect(12, y, W - 24, h, stroke="none", fill=tint(c, 0.07), rx=0)
        s.add(f'<rect x="12" y="{y}" width="4" height="{h}" fill="{c}"/>')
        ls = name.split()
        for i, ln in enumerate(ls):
            s.text(56, y + h / 2 + 5 - (len(ls) - 1) * 8 + i * 16, ln, size=14, weight="bold", fill=c,
                   anchor="middle")
    for (name, ai, chk, res, sg), x, w in zip(F4_ROWS, xs, ws):
        cx = x + w / 2
        s.rect(x, 14, w, 34, stroke="none", fill=tint(INK2, 0.15), rx=6)
        s.text(cx, 36, name, size=14, weight="bold", anchor="middle")
        s.rect(x + 4, 66, w - 8, 52, stroke=ORANGE, fill=tint(ORANGE, 0.14), rx=8)
        _f4_lines(s, cx, 87, res, w - 18, max_lines=2)
        s.add(f'<circle cx="{x + w - 8}" cy="128" r="6" fill="#fff" stroke="{ORANGE}" stroke-width="2.6"/>')
        s.rect(x + 4, 156, w - 8, 112, stroke=INK2, fill="#fff", rx=8)
        _f4_lines(s, cx, 178, ai, w - 18, max_lines=4)
        _f4_icons(s, cx, 236, sg)
        s.rect(x + 4, 292, w - 8, 50, stroke=sr["color"], fill=tint(sr["color"], 0.06), rx=8)
        _f4_lines(s, cx, 312, chk, w - 18, max_lines=2)
    s.rect(bar, 58, 22, 292, stroke="none", fill=INK, rx=4)
    s.add(f'<text x="0" y="0" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle" '
          f'transform="translate({bar + 15},{204}) rotate(-90)">PLAN FROZEN</text>')
    f4_legend(s, 24, W - 24, 370)
    s.add(f'<circle cx="30" cy="396" r="6" fill="#fff" stroke="{ORANGE}" stroke-width="2.6"/>')
    s.text(42, 400.5, "the researcher approves the phase; every approval is saved", size=13, fill=INK2)
    f4_frozen_plan(s, 40, by)
    # the one way back: results that contradict the frozen plan reopen it, on the record
    nx, nw = 680, W - 12 - 680
    s.rect(nx, by + 40, nw, 112, stroke=INK, fill="#fff", rx=8, dash="2 3")
    s.rect(nx + 14, by + 54, 12, 84, stroke="none", fill=INK, rx=3)
    for i, ln in enumerate(["If the results contradict", "the frozen plan, it is", "reopened and the change",
                            "recorded, never made", "silently."]):
        s.text(nx + 40, by + 72 + i * 16, ln, size=13, fill=INK, style="italic")
    s.save("fig4alt_process_lanes.svg")


def figure4_table():
    W = 960
    cols = [("", 150), ("The AI does", 250), ("A fresh AI checks", 210),
            ("The researcher", 190), ("Safeguards", 120)]
    x0, RH, HY = 30, 58, 14
    H = HY + 30 + 5 * RH + 30 + 40
    s = SVG(W, H)
    xs = [x0]
    for _, w in cols[:-1]:
        xs.append(xs[-1] + w)
    assert xs[-1] + cols[-1][1] <= W - 8
    sr = card("Separate the roles")
    head_c = [INK, INK2, sr["color"], ORANGE_TXT, INK2]
    for (h, w), x, c in zip(cols, xs, head_c):
        if h:
            s.text(x + w / 2, HY + 18, h, size=14, weight="bold", fill=c, anchor="middle")
    y = HY + 30
    for i, (name, ai, chk, res, sg) in enumerate(F4_ROWS):
        if i == 1:                       # the frozen plan sits between the plan and the run
            s.rect(x0, y, xs[-1] + cols[-1][1] - x0, 26, stroke="none", fill=INK, rx=4)
            s.text(x0 + 12, y + 18, "PLAN FROZEN", size=13, weight="bold", fill="#fff")
            s.text(xs[-1] + cols[-1][1] - 12, y + 18,
                   "results that contradict it reopen it, and the change is recorded", size=13,
                   fill="#fff", anchor="end", style="italic")
            y += 30
        fill = tint(INK2, 0.05) if i % 2 == 0 else "#fff"
        s.rect(x0, y, xs[-1] + cols[-1][1] - x0, RH - 4, stroke="none", fill=fill, rx=6)
        s.text(x0 + 12, y + RH / 2 + 3, name, size=14, weight="bold")
        for txt, x, (_, w), c in ((ai, xs[1], cols[1], INK), (chk, xs[2], cols[2], INK),
                                  (res, xs[3], cols[3], INK)):
            ls = wrap(txt, w - 16, 13, k=0.48)
            assert len(ls) <= 2, ls
            y0 = y + RH / 2 - 2 - (len(ls) - 1) * 8 + 4
            for j, ln in enumerate(ls):
                s.text(x + w / 2, y0 + j * 16, ln, size=13, fill=c, anchor="middle")
        s.add(f'<circle cx="{xs[4] - 10}" cy="{y + RH / 2 - 2}" r="6" fill="#fff" stroke="{ORANGE}" '
              f'stroke-width="2.6"/>')
        _f4_icons(s, xs[4] + cols[4][1] / 2 + 6, y + RH / 2 - 14, sg)
        y += RH
    s.text(x0, y + 22, "○ the researcher approves each phase; every approval is saved", size=13, fill=INK2)
    s.save("drafts/fig4_option3_table.svg")


# ---------------------------------------------------------------- Lessons figure (draft)
# Each safeguard set against a real failure from the record and how it was caught in each phase.
# Source: docs/lessons-learned-2026-12.md (every case and number is traced there).
LL_PHASES = [("Mar–May 2026", "researcher alone"),
             ("Jun–Oct", "+ a fresh AI reviewer"),
             ("Nov–Dec · Spock", "safeguards built in")]
# marker: res = caught by the researcher, rev = caught by a fresh AI reviewer,
#         built = prevented by design, late = found late or not at all
LL_ROWS = [   # grouped under Figure 3's five points (CARDS5 titles); danger = this row's failure
    dict(point="Look it up", danger="facts from memory",
         case="A paper credited to the wrong authors; a tool option ‘remembered’ as missing.",
         cells=[("res", "caught by the researcher, each time"),
                ("rev", "a made-up field, caught in review"),
                ("built", "each finding tagged KG, inference or gap")]),
    dict(point="Look it up", danger="misread data",
         case="A null built on rank_up, a field filled only for significant genes "
              "(111 of 3,947).",
         cells=[("late", "missing genes read as ‘not measured’"),
                ("rev", "caught in review of the plan"),
                ("built", "control QC drops bad data before results")]),
    dict(point="The researcher steers", danger="the AI runs ahead",
         case="The researcher got lost in a 104 KB plan; the analysis was paused.",
         cells=[("late", "paused for a methodology rethink"),
                ("res", "approves each step; plans still too long"),
                ("built", "five-step plan dialog; decisions log")]),
    dict(point="The test is fixed first", danger="criteria fitted to the result",
         case="Pathways spotted in the data nearly joined the list fixed in advance.",
         cells=[("res", "caught by the researcher"),
                ("rev", "a post-hoc verdict, caught in review"),
                ("built", "controls fixed; plan reviewer blind to results")]),
    dict(point="Separate the roles", danger="silent errors in code",
         case="bool(‘False’) is True: 27 tests passed while every gene fell into one class.",
         cells=[("res", "a scoring bug, found by the researcher"),
                ("late", "found after 27 tests passed"),
                ("built", "real-format tests, an answer built by another AI")]),
    dict(point="Separate the roles", danger="wording beyond the evidence",
         case="‘All 5 N-stress genes clearly UP’; the data file had them DOWN (glnB −2.58).",
         cells=[("late", "noticed two steps later"),
                ("rev", "a wrong number in a caveat, caught in review"),
                ("built", "wording self-check; 0 Blockers in review")]),
    dict(point="Separate the roles", danger="grading its own work",
         case="12 subagent tasks: ‘correct outputs without understanding’; analysis rebuilt.",
         cells=[("late", "no reviewer; rebuilt from scratch"),
                ("rev", "fresh critic finds Blockers at every stage"),
                ("built", "coder returns files; delta reviews; cold reader")]),
    dict(point="Built into the structure", danger="silent change",
         case="A KG upgrade changed results with no error: 427 → 1,139 transporter genes.",
         cells=[("late", "results parsed in chat, not reproducible"),
                ("late", "found later, by release testing"),
                ("built", "versions pinned, inputs frozen; reruns agree")]),
]


def person_icon(s, x, y, c, fill=False):
    """24x24 person (the researcher), top-left at (x, y)."""
    f = c if fill else "none"
    s.add(f'<g fill="{f}" stroke="{c}" stroke-width="2" stroke-linejoin="round">'
          f'<circle cx="{x + 12}" cy="{y + 7}" r="4.5"/>'
          f'<path d="M{x + 3},{y + 22} V{y + 19} a6,6 0 0 1 6,-6 H{x + 15} a6,6 0 0 1 6,6 '
          f'V{y + 22} Z"/></g>')


def ll_marker(s, kind, x, y, c):
    """Phase-cell marker, 22x22, top-left at (x, y)."""
    if kind == "res":
        person_icon(s, x - 1, y - 1, ORANGE, fill=True)
    elif kind == "rev":
        s.add(f'<g transform="translate({x},{y}) scale(0.92)">')
        icon(s, "magnifier", 0, 0, VIOLET)
        s.add('</g>')
    elif kind == "built":
        s.add(f'<circle cx="{x + 11}" cy="{y + 11}" r="10.5" fill="{c}"/>'
              f'<path d="M{x + 6},{y + 11.5} L{x + 9.5},{y + 15} L{x + 16},{y + 7.5}" fill="none" '
              f'stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    elif kind == "late":
        warn_icon(s, x, y + 1)


def figure_lessons():
    """Lessons figure: rows = safeguards (Fig 3 colours / icons), a real failure, and how it was
    caught in each of the three phases. Reads left to right: the catch moves upstream."""
    W = 960
    x0, aw, bw, gap = 12, 230, 192, 8
    gx = x0 + aw + gap + bw + gap                       # first phase column
    gw = (W - 12 - gx - 2 * 6) / 3                     # phase column width
    tw = gw - 36                                       # text width in a phase cell
    rows = []
    for r in LL_ROWS:
        c = card(r["point"])
        r = dict(r, title=c["title"], icon=c["icon"], color=c["color"])
        case = wrap(r["case"], bw - 6, 13, k=0.47)
        cells = [wrap(t, tw, 13, k=0.47) for _, t in r["cells"]]
        n = max(len(case), max(len(c) for c in cells), 2)
        rows.append((r, case, cells, 16 + n * 13 * 1.28 + 4))
    hy = 14                                            # header top
    top = hy + 62
    newgrp = [i == 0 or rows[i][0]["title"] != rows[i - 1][0]["title"] for i in range(len(rows))]
    H = top + sum(h for *_, h in rows) + sum(8 if g else 2 for g in newgrp[1:]) + 40
    s = SVG(W, round(H))

    # headers
    s.text(x0 + 4, top - 12, "Figure 3 point", size=14, weight="bold", fill=INK2)
    s.text(x0 + aw + gap, top - 12, "What went wrong (a real case)", size=14, weight="bold",
           fill=INK2)
    for i, (when, who) in enumerate(LL_PHASES):
        x = gx + i * (gw + 6)
        s.rect(x, hy + 14, gw, 38, stroke="none", fill=tint(INK2, 0.08), rx=6)
        s.text(x + gw / 2, hy + 30, when, size=14, weight="bold", anchor="middle")
        s.text(x + gw / 2, hy + 46, who, size=13, fill=INK2, anchor="middle")
    s.arrow([(gx + 8, hy + 4), (W - 18, hy + 4)], color=INK2, sw=1.4)
    lbl = "how the error was caught"
    lw = len(lbl) * 13 * 0.47 + 16
    s.rect(gx + (W - 12 - gx) / 2 - lw / 2, hy - 6, lw, 18, stroke="none", fill=BG, rx=0)
    s.text(gx + (W - 12 - gx) / 2, hy + 8.5, lbl, size=13, fill=INK2, anchor="middle",
           style="italic")

    y = top
    for n_, (r, case, cells, h) in enumerate(rows):
        if n_:
            y += 8 if newgrp[n_] else 2
        c = r["color"]
        # row band: thick coloured left edge, faint tint, as on the Figure 3 cards
        s.rect(x0, y, W - 24, h, stroke="none", fill=c, rx=6)
        s.rect(x0 + 4, y, W - 28, h, stroke="none", fill=tint(c, 0.06), rx=6)
        if newgrp[n_]:   # the point's name and icon only on the first row of its group
            s.add(f'<g transform="translate({x0 + 12},{y + 9})">')
            icon_cards(s, r["icon"], 0, 0, c)
            s.add('</g>')
            assert len(wrap(r["title"], aw - 46, 15, k=0.5)) == 1, r["title"]
            s.text(x0 + 44, y + 21, r["title"], size=15, weight="bold", fill=c)
            s.text(x0 + 44, y + 38, r["danger"], size=13, fill=RED_TXT)
        else:
            s.text(x0 + 44, y + 21, r["danger"], size=13, fill=RED_TXT)
        yy = y + 21
        for ln in case:
            s.text(x0 + aw + gap, yy, ln, size=13)
            yy += 13 * 1.28
        for i, ((kind, _), lines) in enumerate(zip(r["cells"], cells)):
            x = gx + i * (gw + 6)
            s.rect(x, y + 3, gw, h - 6, stroke="none", fill=BG, rx=5)
            ll_marker(s, kind, x + 6, y + 8, c)
            yy = y + 21
            for ln in lines:
                s.text(x + 34, yy, ln, size=13, fill=INK)
                yy += 13 * 1.28
            assert yy - 13 * 1.28 + 6 <= y + h, (r["title"], i)
        y += h

    # legend
    ly = y + 22
    items = [("res", "caught by the researcher"), ("rev", "caught by a fresh AI reviewer"),
             ("built", "prevented by design"), ("late", "found late, or not at all")]
    x = x0 + 4
    for kind, txt in items:
        ll_marker(s, kind, x, ly - 15, INK2)
        s.text(x + 30, ly + 1, txt, size=13, fill=INK2)
        x += 30 + len(txt) * 13 * 0.47 + 26
    s.save("figLL_lessons.svg")


# ---------------------------------------------------------------- Figure 3 v2: five points (draft)
# The five design points distilled from the lessons reports (docs/lessons-learned-*.md). Same card
# format as fig1_concepts_cards; quotes verbatim (check_quotes.py checks CARDS5 too).
CARDS5 = [
    dict(stage="Data", title="Look it up", danger="hallucination; misread data",
         quote="Never take data from memory … When the KG can’t answer, say so and log it "
               "as a gap.",
         source="skills/research-methodology/SKILL.md",
         how="Every value comes from the KG through MCP tools, never from memory; the tools "
             "flag truncated results and what each table can show. Gaps are logged, not filled.",
         icon="kg_lookup", color=BLUE),
    dict(stage="Researcher", title="The researcher steers", danger="over-autonomy",
         quote="Suggest, don’t run. Do what was asked, only that.",
         source="skills/research-methodology/SKILL.md",
         how="The plan is built together in five steps, each closed by a ‘so far’ summary; "
             "every result is shown and explored before it is approved.",
         icon="person", color=ORANGE),
    dict(stage="Plan", title="The test is fixed first", danger="p-hacking and HARKing",
         quote="Thresholds and normalisation are tuned on controls and reference experiments, "
               "never on targets.",
         source="skills/research-methodology/references/plan-phase.md",
         how="Positive and negative controls and a decision rule are fixed before the answer "
             "is seen; every finding is labelled tested as planned or exploratory.",
         icon="clipboard_lock", color=SLATE),
    dict(stage="Agents", title="Separate the roles",
         danger="failed self-correction",
         quote="You execute; the [main AI] judges. You return [files], not conclusions.",
         source="agents/kg-coder.md",
         how="One AI runs the code, the main AI judges the files, and a fresh AI with no prior "
             "context re-checks every claim, again after every change.",
         icon="roles", color=VIOLET),
    dict(stage="System", title="Built into the structure",
         danger="unreliable instruction-following",
         quote="[The plan reviewer] must not open the result the plan will test … So it [has] "
               "no shell, no file writes …",
         source="skills/critical-review/SKILL.md",
         how="When telling the AI was not enough, Spock takes the option away: the plan "
             "reviewer cannot run code, a script lists every number changed since review, and "
             "each approved step is saved and cannot be overwritten.",
         icon="gear", color=TEAL),
]


def icon_commits(s, x, y, c):
    """24x24 git-style history: a line of commits, the last one approved (ring)."""
    s.add(f'<path d="M{x + 1},{y + 12} H{x + 23}" stroke="{c}" stroke-width="2"/>'
          f'<circle cx="{x + 4}" cy="{y + 12}" r="3" fill="{c}"/>'
          f'<circle cx="{x + 12}" cy="{y + 12}" r="3" fill="{c}"/>'
          f'<circle cx="{x + 20}" cy="{y + 12}" r="4" fill="#fff" stroke="{c}" stroke-width="2"/>'
          f'<circle cx="{x + 20}" cy="{y + 12}" r="1.6" fill="{c}"/>')


def figure_concepts5():
    """Figure 3 v2: the five design points as cards (3 + 2) inside the researcher's frame."""
    W, fx, fw, gap, pad = 960, 12, 936, 12, 16
    rows_spec = [CARDS5[:3], CARDS5[3:]]
    widths = [(fw - 2 * pad - (len(r) - 1) * gap) / len(r) for r in rows_spec]
    lays = [[_card_layout(c, "a", w) for c in r] for r, w in zip(rows_spec, widths)]
    rh = [max(h for _, h in row) - 14 for row in lays]   # no stage tag
    fy = 22
    H = fy + 26 + sum(rh) + gap + 16 + 6
    s = SVG(W, round(H))
    fh = H - fy - 6
    s.rect(fx, fy, fw, fh, stroke=ORANGE, fill=BG, rx=18, sw=2.5)
    txt = "Built from the logged failures of about 30 real analyses"
    tw_ = len(txt) * 14 * 0.5 + 24
    s.rect(fx + 22, fy - 13, tw_, 26, stroke=ORANGE, fill=tint(ORANGE, 0.14), rx=13, sw=1.5)
    s.text(fx + 22 + tw_ / 2, fy + 5, txt, size=14, weight="bold", anchor="middle")
    note = "quotes: Spock’s instructions to the AI"
    nw = len(note) * 13 * 0.5 + 14
    s.rect(fx + fw - 22 - nw, fy - 9, nw, 18, stroke="none", fill=BG, rx=0)
    s.text(fx + fw - 22 - nw / 2, fy + 4.5, note, size=13, fill=INK, anchor="middle",
           style="italic")
    y = fy + 26
    for row, lay, h, cw in zip(rows_spec, lays, rh, widths):
        for i, (card, (blocks, _)) in enumerate(zip(row, lay)):
            x, c = fx + pad + i * (cw + gap), card["color"]
            tx = x + 16
            s.rect(x, y, cw, h, stroke="none", fill=c)
            s.rect(x + 4, y, cw - 4, h, stroke="none", fill=tint(c, 0.06))
            s.rect(x, y, cw, h, stroke=c, fill="none", sw=1.5)
            k = 1.45
            s.add(f'<g transform="translate({x + cw - 14 - 24 * k},{y + 8}) scale({k})">')
            icon_cards(s, card["icon"], 0, 0, c)
            s.add('</g>')
            s.text(tx, y + 30, card["title"], size=17, weight="bold", fill=c)
            yy = y + 50
            for ln in blocks["danger"]:
                s.text(tx, yy, ln, size=13, fill=RED_TXT)
                yy += 13 * 1.28
            yy += 6
            for ln in blocks["quote"]:
                s.text(tx, yy, ln, size=14, style="italic")
                yy += 14 * 1.28
            s.add(f'<path d="M{tx},{yy - 6} H{x + cw - 16}" stroke="{tint(c, 0.4)}" '
                  f'stroke-width="1"/>')
            yy += 12
            for ln in blocks["how"]:
                s.text(tx, yy, ln, size=13, fill=INK)
                yy += 13 * 1.28
            assert yy - 13 * 1.28 + 8 <= y + h + 0.5, (card["title"], yy, y + h)
        y += h + gap
    s.save("fig3_five_points.svg")


# ---------------------------------------------------------------- Collaboration figure (draft)
# Twelve friction patterns of working with Claude Code, in four groups. Quotes are verbatim from
# the gaps_and_friction files, reviews, CHANGELOG and commits; every one is traced in
# docs/lessons-learned-collaboration-2026-12.md. who: R = researcher / workshop (orange), else grey.
CC_GROUPS = [
    ("Pace and control", "Claude runs ahead", BLUE, [
        dict(t="Speed over understanding", q="I think we are running too fast", who="researcher",
             fix="each step: do → show → explore → decide, then the researcher approves"),
        dict(t="Building before the scope is set",
             q="I dont really understand the tier designation", who="researcher",
             fix="explore first, formalize just in time; a quick test that the approach works"),
        dict(t="Unasked work", q="irrelevant plots … changed things we didn’t ask",
             who="workshop", fix="suggest, don’t run; change only what was asked", dec=True),
    ]),
    ("Seeing the plan", "the researcher loses the thread", TEAL, [
        dict(t="A plan handed over, not built together",
             q="got lost in a 104KB plan with H1–H8 / P1–P4 / D1–D8 / T1–T4 labels",
             who="Claude, in its notes",
             fix="a five-step plan dialog; each step ends with a ‘so far’ summary"),
        dict(t="‘Approve?’ before the choices are clear",
             q="the approval prompt was answered with a design question four times running",
             who="methods review",
             fix="open choices at approval; the core result first, then each extra", dec=True),
        dict(t="Written for Claude, not the reader",
             q="a long paragraph that says we know nothing", who="researcher",
             fix="plain language, a one-line map, an overview page, a cold reader", dec=True),
    ]),
    ("Trust", "said, but not done", OCHRE, [
        dict(t="Process claimed, steps skipped", q="are you following the skill guidelines?",
             who="researcher",
             fix="the record comes before the next step; a skipped step is logged", dec=True),
        dict(t="Confident from memory", q="are you sure?", who="researcher",
             fix="look it up first; read what the KG holds before asking", dec=True),
        dict(t="Claude’s framing, not the question", q="axenic vs coculture, not omics",
             who="researcher",
             fix="the plan opens with what the result is for, and whose hypothesis it is"),
    ]),
    ("Agent mechanics", "Claude Code in the way", SLATE, [
        dict(t="Forgetting between sessions",
             q="The interactive exploration generates insights but they live in chat context",
             who="Claude, in its notes",
             fix="a decisions log, a notebook per step, a commit per iteration"),
        dict(t="Subagents overstep",
             q="the critic had opened the tested result while checking the plan",
             who="release notes",
             fix="agents limited by their tools; the coder returns files, not conclusions",
             dec=True),
        dict(t="Skills and plumbing", q="permission prompt on nearly every step",
             who="template review",
             fix="skill loaded before planning, trigger tests, preflight, an allow-list",
             dec=True),
    ]),
]


CC_POINT = {   # card title -> the Figure 3 point it is evidence for (shown as that point's icon)
    "Speed over understanding": "The researcher steers",
    "Building before the scope is set": "The researcher steers",
    "Unasked work": "The researcher steers",
    "A plan handed over, not built together": "The researcher steers",
    "‘Approve?’ before the choices are clear": "The researcher steers",
    "Written for Claude, not the reader": "Separate the roles",
    "Process claimed, steps skipped": "Built into the structure",
    "Confident from memory": "Look it up",
    "Claude’s framing, not the question": "The researcher steers",
    "Forgetting between sessions": "Built into the structure",
    "Subagents overstep": "Built into the structure",
    "Skills and plumbing": "Built into the structure",
}
CC_NEUTRAL = "#5f5e5a"   # one neutral for every group: Figure 3's colours keep their meaning


def _cc_card(c, tw):
    title = wrap(c["t"], tw - 30, 14, k=0.52)
    quote = wrap(f"“{c['q']}”", tw, 13, k=0.48)
    fix = wrap(c["fix"], tw - 22, 13, k=0.47)
    h = 14 + len(title) * 14 * 1.25 + 6 + len(quote) * 13 * 1.28 + 13 * 1.28 + 8 \
        + len(fix) * 13 * 1.28 + (13 * 1.28 + 2 if c.get("dec") else 0) + 8
    return title, quote, fix, h


def figure_collab():
    """Collaboration figure: four groups (columns) x three friction patterns (cards). Each card:
    the pattern, a verbatim quote and whose words they are, and what fixed it."""
    W, x0, gap = 960, 12, 10
    cw = (W - 2 * x0 - 3 * gap) / 4
    tw = cw - 26
    lays = [[_cc_card(c, tw) for c in cards] for *_, cards in CC_GROUPS]
    rh = [max(lays[g][r][3] for g in range(4)) for r in range(3)]
    top = 56
    H = top + sum(rh) + 2 * 8 + 44
    s = SVG(W, round(H))
    for g, (name, sub, _, cards) in enumerate(CC_GROUPS):
        col = CC_NEUTRAL
        x = x0 + g * (cw + gap)
        s.text(x + 4, 22, name, size=16, weight="bold", fill=INK)
        s.text(x + 4, 40, sub, size=13, fill=INK2, style="italic")
        y = top
        for r, (c, (title, quote, fix, _)) in enumerate(zip(cards, lays[g])):
            h = rh[r]
            s.rect(x, y, cw, h, stroke="none", fill=col)
            s.rect(x + 4, y, cw - 4, h, stroke="none", fill=tint(col, 0.06))
            s.rect(x, y, cw, h, stroke=col, fill="none", sw=1.3)
            tx, yy = x + 14, y + 14 + 12
            pc = card(CC_POINT[c["t"]])
            s.add(f'<g transform="translate({x + cw - 32},{y + 9}) scale(0.85)">')
            icon_cards(s, pc["icon"], 0, 0, pc["color"])
            s.add('</g>')
            for ln in title:
                s.text(tx, yy, ln, size=14, weight="bold", fill=INK)
                yy += 14 * 1.25
            yy += 6
            qc = ORANGE_TXT if c["who"] in ("researcher", "workshop") else INK
            for ln in quote:
                s.text(tx, yy, ln, size=13, fill=qc, style="italic")
                yy += 13 * 1.28
            s.text(cw + x - 12, yy, f"— {c['who']}", size=13, fill=INK2, anchor="end")
            yy += 13 * 1.28
            s.add(f'<path d="M{tx},{yy - 8} H{x + cw - 12}" stroke="{tint(col, 0.4)}" '
                  f'stroke-width="1"/>')
            yy += 8
            s.add(f'<circle cx="{tx + 7}" cy="{yy - 4.5}" r="7" fill="{pc["color"]}"/>'
                  f'<path d="M{tx + 3.5},{yy - 4.5} L{tx + 6},{yy - 2} L{tx + 10.5},{yy - 7.5}" '
                  f'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" '
                  f'stroke-linejoin="round"/>')
            for ln in fix:
                s.text(tx + 22, yy, ln, size=13)
                yy += 13 * 1.28
            if c.get("dec"):
                s.text(tx + 22, yy + 2, "still seen in December", size=13, fill=INK2,
                       style="italic")
                yy += 13 * 1.28 + 2
            assert yy - 13 * 1.28 + 8 <= y + h + 0.5, c["t"]
            y += h + 8
    # legend
    ly = H - 16
    s.text(x0 + 4, ly, "“…”", size=13, fill=ORANGE_TXT, style="italic", weight="bold")
    s.text(x0 + 38, ly, "researchers’ words", size=13, fill=INK2)
    s.text(x0 + 186, ly, "“…”", size=13, fill=INK, style="italic", weight="bold")
    s.text(x0 + 220, ly, "Claude’s notes or a review", size=13, fill=INK2)
    s.add(f'<circle cx="{x0 + 432}" cy="{ly - 4.5}" r="7" fill="{INK2}"/>'
          f'<path d="M{x0 + 428.5},{ly - 4.5} L{x0 + 431},{ly - 2} L{x0 + 435.5},{ly - 7.5}" '
          f'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>')
    s.text(x0 + 446, ly, "the fix", size=13, fill=INK2)
    s.text(W - 14, ly, "icon: the Figure 3 point it supports", size=13, fill=INK2,
           anchor="end", style="italic")
    s.save("figCC_collaboration.svg")


if __name__ == "__main__":
    figure_concepts5()
    figure_collab()
    figure_lessons()
    figure1_cards("a")
    figure_kg()
    figure_kg_map()
    figure_overview()
    figure_overview_detailed()
    figure2_safeguards()
    figure4_process()
    figure4_lanes()
    figure4_table()
    figureS1()
    figure1()
    figure1b()
    figure1c()
    figure1e()
    figure2f()
    figure2g()
    figure2h()
    figure2()
    figure2b()
    figure2c()
    figure2d()
    figure2e()
    figure3()
