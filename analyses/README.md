# analyses/

Your research output lives here — **one directory per analysis**. This folder
ships empty (just this README); each analysis is scaffolded by the
`research-methodology` skill when you start it.

The skill's `references/step-protocol.md` and `references/artifacts.md` own the
authoritative structure. In brief, an analysis directory looks like:

```
analyses/YYYY-MM-DD-short_slug/
  overview.html            # plain-language page for the researcher: where we are, plan, decisions, findings
  index.html               # front page linking every report + the paper (generated)
  paper.md / paper.html    # paper-ready writeup, grows across the arc (html generated)
  gaps_and_friction.md     # friction + what worked
  .gitignore               # per-analysis ignores (created at scaffold)
  decisions_log.md         # the Plan dialog, step by step: decisions + who decided
  spike/                   # "can the approach work?" checks from Plan step 4
  proposal.md              # the plan, written after the five Plan steps
  methods/
    notebook.md            # lab notebook + decide-gate checklist (main-thread owned)
    versions.json          # KG build, explorer, template this milestone ran on (scripts/versions.py)
    <module_name>.py       # ad-hoc methods module
    scripts/ data/ figures/ reports/    # (qc_* prefix for QC artifacts)
  analysis/  evaluation/
    ...
```

The arc is two phases: a **Plan** phase (a five-step conversation with the
researcher, ending in a reviewed `proposal.md`) and a **Run** phase (three
milestones — methods → analysis → evaluation — each advancing **co-define → do →
show → explore → decide**). Every iteration is committed, and each approval gets
its own commit. Don't hand-scaffold this — let the skill drive it so the gates
and manifests stay consistent. Analyses started under the old layout keep
`proposal_notebook.md`.

Commit the repo-root `usage/` logs alongside your analysis commits.
