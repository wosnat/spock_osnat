"""Review fix 4: what light state the control arm of the NATL2A extended-darkness experiments (coculture and
axenic) was in at each sampled time point, as the KG states it. Nothing inferred: where the KG text does not
state the control's light state, the script stops (assert). The KG control text (KG alpha.10) carries a
"Light phase at sampling: ..." sentence; that sentence, quoted as written, fills control_light_state.

KG calls: list_experiments(experiment_ids=[both], verbose=True, limit=None); list_publications(DOI).
Every text field of the two experiments and their time points is dumped to qc_natl2a_dark_experiment_fields.json
for the reader. The per-time-point table is filled from fields that name the control's light state per time
point; the matching is printed so the main thread can check it.

Outputs (analysis/data/): qc_natl2a_dark_experiment_fields.json, qc_natl2a_dark_control_light_state.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/analysis/scripts/05_natl2a_dark_control_light.py
"""
import json
import re
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, list_experiments, list_publications

AN = Path("analyses/2026-12-10-hli_non_med4_rerun/analysis")
OUT = AN / "data"
IDS = ["10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_coculture",
       "10.1128/mSystems.00040-18_darkness_extended_darkness_natl2a_rnaseq_axenic"]
with GraphConnection() as conn:
    le = list_experiments(experiment_ids=IDS, verbose=True, limit=None, conn=conn)
    pub = list_publications(publication_dois=["10.1128/mSystems.00040-18"], verbose=True, limit=None, conn=conn)
print(f"list_experiments total_matching={le['total_matching']} returned={le['returned']} not_found={le.get('not_found')}")
print(f"list_publications total_matching={pub['total_matching']} returned={pub['returned']}")
dump = {"experiments": le["results"], "publication": pub["results"], "warnings": le.get("warnings", []) + pub.get("warnings", [])}
(OUT / "qc_natl2a_dark_experiment_fields.json").write_text(json.dumps(dump, indent=1, default=str), encoding="utf-8")
for r in le["results"]:
    print("\n==", r["experiment_id"])
    for k, v in r.items():
        if k != "experiment_id":
            print(f"  {k}: {json.dumps(v, default=str)[:1500]}")
for p in pub["results"]:
    print("\n== publication")
    for k, v in p.items():
        print(f"  {k}: {json.dumps(v, default=str)[:1500]}")

# ---------------------------------------------------------------- per time point table (no inference)
# Fields read: control, design_notes, experiment_name, timepoints[].timepoint / timepoint_hours / growth_phase,
# data_notes, and the publication abstract/description. On KG alpha.10 the control field states the control's
# light phase at sampling in one sentence ("Light phase at sampling: ..."); it is quoted as written, the same text
# on every time point of the experiment (no per-time-point parsing). The axenic data_notes "light library" wording
# is still quoted, not used.
LIGHT_RE = re.compile(r"Light phase at sampling: ([^.]*\.)")
LIGHT = {}
for r in le["results"]:
    m_ = LIGHT_RE.search(r["control"] or "")
    assert m_, f"no 'Light phase at sampling:' sentence in the KG control text of {r['experiment_id']}"
    LIGHT[r["experiment_id"]] = "Light phase at sampling: " + m_.group(1)
assert sorted(LIGHT) == sorted(IDS), LIGHT.keys()
for k_, v_ in LIGHT.items():
    print("control_light_state", k_, "->", v_)
tp = pd.read_csv(OUT / "hli_timepoints.csv", encoding="utf-8")
SRC = ("list_experiments verbose: control, design_notes, experiment_name, timepoints, data_notes; "
       "list_publications verbose: abstract, description")
rows = []
for r in le["results"]:
    arm = "axenic" if r["experiment_id"].endswith("axenic") else "coculture"
    for t in r["timepoints"]:
        h = tp[(tp.experiment_id == r["experiment_id"]) & (tp.timepoint == t["timepoint"])].set_index("direction")
        rows.append({
            "experiment_id": r["experiment_id"], "arm": arm, "timepoint": t["timepoint"],
            "timepoint_hours": t["timepoint_hours"], "growth_phase_field": t["growth_phase"],
            "control_field": r["control"], "design_notes": r["design_notes"],
            "control_light_state": LIGHT[r["experiment_id"]], "source_fields_read": SRC,
            "related_text_not_used": ("axenic data_notes: '... reads per light library and 0 or 1 in every 40 h dark library'"
                                      if arm == "axenic" else ""),
            "hli_k_up": int(h.loc["up", "k_hli_changed"]), "hli_p_up": float(h.loc["up", "pvalue"]),
            "hli_k_down": int(h.loc["down", "k_hli_changed"]), "hli_p_down": float(h.loc["down", "pvalue"]),
            "n_hli_in_background": int(h.loc["up", "n_hli_in_background"]),
            "hli_direction_p_lt_0.05": ";".join(d for d in ("up", "down") if float(h.loc[d, "pvalue"]) < 0.05) or "neither"})
ls = pd.DataFrame(rows).sort_values(["arm", "timepoint_hours"])
ls.to_csv(OUT / "qc_natl2a_dark_control_light_state.csv", index=False, encoding="utf-8")
print("\n" + ls[["arm", "timepoint", "control_light_state", "hli_k_up", "hli_p_up", "hli_k_down", "hli_p_down",
                 "hli_direction_p_lt_0.05"]].to_string(index=False))
