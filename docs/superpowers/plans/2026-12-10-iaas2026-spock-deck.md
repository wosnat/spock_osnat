# IAAS 2026 Spock Talk Deck Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Load the `anthropic-skills:pptx` skill before Task 1.

**Goal:** A 12-slide, 16:9 .pptx for the 12-min IAAS 2026 talk, rebuilt by one
script so the *hli* slides can be refreshed after the re-run.

**Architecture:** One python-pptx script, `build_deck.py`, writes the deck. It
takes its figures by path from `docs/paper graphics/` and from the two *hli*
analyses, so a re-run followed by a rebuild refreshes them. Every number shown on
a slide lives in one `NUMBERS` dict at the top of the script. While
`PENDING_RERUN = True`, slides 6–11 carry a small amber "check after re-run"
tag. A small pytest file checks the deck's structure.

**Tech Stack:** python-pptx, matplotlib (the day/night clock figure only),
LibreOffice for rendering slide images to review. The project venv runs through
`uv run`.

**Spec:** `docs/talks/IAAS2026/spock-talk-outline.md`

## Global Constraints

- 16:9, 13.333 × 7.5 in; body text ≥ 18 pt, titles ≥ 32 pt. The room is a
  conference hall.
- Style: reuse the palette and `tb()` helper pattern from
  `analyses/2026-11-04-aa_utilization_genomics/slides/build_final_three.py`
  (HEAD Cambria, BODY Calibri; PRO green, HET blue, UP orange).
- Pillar badges: "INTEGRATION" (HET blue) and "DONE RIGHT" (PRO green), top
  right, on slides 3, 4 and 6–12 as given in the outline table.
- Slides 10 and 11 carry a visible "descriptive" label.
- Leave out: the DNA-damage wrong-genes issue and the 82%-negative MED4 table.
- No setup or how-to-install content. The deck is a showcase, not a user
  recruitment pitch.
- Every slide has speaker notes, taken from the outline's speaker points and
  bullets.
- KG numbers (alpha.9: 60 papers, 340 experiments, 123 organisms, 330,531
  genes) and all *hli* numbers sit in `NUMBERS`, each with a comment giving its
  source file.

## Review Focus

- **Long figure aspect ratios** (tall paper figures, e.g. non-MED4 `fig4.png`).
  The image must fit inside its box without distortion. `add_fig()` scales to
  fit and keeps the aspect ratio; a test checks that no picture extends past the
  slide edge.
- **Missing figure file** (a re-run renames or removes a figure). The build
  must fail loudly, naming the path, not drop the picture silently. A test
  checks that every path in `FIGS` exists.
- **Text overflow** at 18 pt in a fixed box. Caught at the render-and-look
  step in Task 3.
- **Pending tag left on** after the re-run. Task 4 sets it off; a test checks
  the tag shape is absent when `PENDING_RERUN = False`.
- **Italics for gene and organism names** (*hli*, *Prochlorococcus*). `tb()`
  run segments support `italic`; review on the rendered images.

---

### Task 1: Builder skeleton, structure test

**Files:**
- Create: `docs/talks/IAAS2026/build_deck.py`
- Create: `docs/talks/IAAS2026/test_deck.py`
- Output (committed): `docs/talks/IAAS2026/spock_IAAS2026.pptx`

**Interfaces:**
- Produces:
  - `build(out: Path, pending: bool = PENDING_RERUN) -> Path`
  - `SLIDES: list[dict]` with keys `title`, `badge` (`None` | `"INTEGRATION"` |
    `"DONE RIGHT"` | `"BOTH"`), `pending: bool`, `notes: str`
  - `FIGS: dict[str, Path]`
  - `NUMBERS: dict[str, str]`
  - helpers `tb(...)` (as in the aa script), `add_fig(slide, path, x, y, w, h)`
    (fit inside the box, keep the aspect ratio), `badge(slide, kind)` and
    `pending_tag(slide)`; the pending tag shape is named `"pending_tag"`.
- CLI: `uv run python docs/talks/IAAS2026/build_deck.py [out.pptx]`

- [ ] **Step 1:** Write `test_deck.py` with these tests:
  - `test_twelve_slides`: `len(prs.slides) == 12`
  - `test_every_slide_has_notes`: notes text is non-empty on each slide
  - `test_badges_match_outline`: badge kinds by slide number:
    `{3: "INTEGRATION", 4: "DONE RIGHT", 6: "INTEGRATION", 7: "DONE RIGHT", 8: "DONE RIGHT", 9: "DONE RIGHT", 10: "INTEGRATION", 11: "INTEGRATION", 12: "BOTH"}`;
    find them by the shape name `badge_<kind>`
  - `test_figs_exist`: every `FIGS` path exists
  - `test_pictures_inside_slide`: each picture satisfies `left + width <= slide_width`
    and `top + height <= slide_height`
  - `test_pending_tag_toggle`: the tag is on slides 6–11 when `pending=True`,
    and on no slide when `pending=False`

  Each test builds into `tmp_path`.
- [ ] **Step 2:** Run `uv run pytest docs/talks/IAAS2026/test_deck.py -v`.
  Expected: FAIL (module missing).
- [ ] **Step 3:** Implement the skeleton:
  - the 12 slide titles from the outline;
  - badges, notes and the pending tag;
  - a title-only body (content comes in Tasks 2–3);
  - `FIGS` filled with every path used in Tasks 2–3 (listed below), so
    `test_figs_exist` covers them from the start.
- [ ] **Step 4:** Run the tests. Expected: all PASS.
- [ ] **Step 5:** Commit the script, the test and the .pptx.

`FIGS` (paths relative to the repo root):
- `overview`: `docs/paper graphics/figOV_overview.png`
- `kg_questions`: `docs/paper graphics/figKG_questions.png`
- `safeguards`: `docs/paper graphics/fig1_concepts_cards.png`
- `process`: `docs/paper graphics/fig2_process_safeguards.png`
- `med4_sets`: `analyses/2026-11-16-hli_light_stress/analysis/figures/paper_fig1.png`
- `med4_timing`: `analyses/2026-11-16-hli_light_stress/analysis/figures/paper_fig4.png`
- `nm_controls`: `analyses/2026-12-04-hli_non_med4/analysis/figures/paper/figS1.png`
- `nm_summary`: `analyses/2026-12-04-hli_non_med4/analysis/figures/paper/fig4.png`
- `nm_groups`: `analyses/2026-12-04-hli_non_med4/analysis/figures/paper/fig3.png`
- `daynight`: `docs/talks/IAAS2026/figs/daynight.png` (made in Task 3)
- `steglich_fig4`: `docs/talks/IAAS2026/figs/steglich2006_fig4.png`
  - Cropped once from `papers/steglich-et-al-2006-…pdf`, page 6 (Fig. 4, lower
    right), by `docs/talks/IAAS2026/crop_paper_figs.py`.
  - The crop runs with `uv run --no-project --with pymupdf`, so pymupdf is not
    added to the project.
  - The PNG is committed. The papers stay local: they are publisher PDFs, so
    keep them out of git in this public fork (gitignore `papers/`).

### Task 2: Spock slides 1–4 and 12

**Files:** Modify `build_deck.py`.

- [ ] **Step 1:** Fill in the slides, with content and notes verbatim in intent
  from the outline:
  - **Slide 1, title:** the talk title, *Prochlorococcus* and *Alteromonas* in
    italics, name, lab.
  - **Slide 2, hook:** three short lines and no figure.
  - **Slide 3, the KG:** `overview` figure plus a stat strip built from
    `NUMBERS` (papers, experiments, organisms, genes).
  - **Slide 4, how Spock works:** `safeguards` figure plus a four-word-per-line
    list:
    - researcher decides
    - plan fixed first
    - critic checks claims
    - everything recorded
  - **Slide 12, close:** the two pillars in one line each, then the next
    questions (`kg_questions` thumbnail), then acknowledgements as a placeholder
    line "Acknowledgements — TBD by Osnat".
- [ ] **Step 2:** Run the tests. Expected: PASS.
- [ ] **Step 3:** Commit.

### Task 3: *hli* slides 5–11, day/night figure, render and look

**Files:** Modify `build_deck.py`. Create `docs/talks/IAAS2026/figs/daynight.png`
(drawn by `make_daynight(out: Path)` in the same script, matplotlib, at ≥ 8 pt).

- [ ] **Step 1:** Implement `make_daynight`:
  - two clock faces side by side at the same time;
  - left: "kept in the dark" (dark face, moon);
  - right: "control: in its daytime" (light face, sun);
  - caption: "same moment, different time of day".
- [ ] **Step 2:** Fill in slides 5–11 per the outline. Each slide has a one-line
  takeaway headline as its title and one figure:
  - **5:** title "*hli*: *Prochlorococcus*' light shield".
    - Left: `steglich_fig4`.
    - Right, three cited bullets:
      - one-helix relatives of plant light-harvesting proteins that dump excess
        light energy and protect photosystem II as it is built (Komenda &
        Sobotka 2016);
      - surface strains carry ~2× more than deep strains (Hess et al. 2001),
        and induction is ~70× stronger than in *Synechococcus* (Berg et al.
        2011);
      - hints beyond light: in a model cyanobacterium they are also induced by
        N or S starvation and cold (He et al. 2001, via Komenda & Sobotka
        2016).
    - Bottom line: "Light genes, or a general stress gauge?"
    - Note: Steglich 2006 is one of Act 1's 27 comparisons. Use it as the
      bridge to slide 6.
  - **6:** `med4_sets`, with the headline "27 comparisons, 10 papers: *hli*
    responds beyond light", labelled "exploratory".
  - **7:** `nm_controls`, with the headline "Rule fixed before the results;
    controls first".
  - **8:** `nm_summary`, with the headline "Broad responder, not (yet) a stress
    sensor".
  - **9:** `daynight`, with the headline "Caught: the day/night trap".
  - **10:** `nm_groups`, with the headline "The *Prochlorococcus*-specific copies
    carry it" and a stat strip of 30% / 11% / 5.8%, labelled "descriptive".
  - **11:** `med4_timing`, with the headline "With its helper: stress peaks,
    then eases", labelled "descriptive".

  All numbers come from `NUMBERS`.
- [ ] **Step 3:** Run the tests. Expected: PASS.
- [ ] **Step 4:** Render the deck:
  `soffice --headless --convert-to pdf`, then page PNGs (the pptx skill's
  thumbnail route). Look at every slide for:
  - text overflow;
  - type under 18 pt;
  - figures too small to read from the back of the room;
  - italics on gene and organism names.

  Fix what you find. A paper figure that is unreadable at slide size gets an
  explicit note in the speaker notes ("simplify after re-run"). Don't redraw it
  now.
- [ ] **Step 5:** Commit the script, the figure and the .pptx.

### Task 4: After the re-run (later, triggered by Osnat)

- [ ] **Step 1:** Re-check every `NUMBERS` entry against the re-run
  `paper.md` files and the new KG release. Update each entry and its source
  comment.
- [ ] **Step 2:** Rebuild with `PENDING_RERUN = False`, run the tests and render
  for a look.
- [ ] **Step 3:** Simplify any figure flagged in Task 3, then commit.
