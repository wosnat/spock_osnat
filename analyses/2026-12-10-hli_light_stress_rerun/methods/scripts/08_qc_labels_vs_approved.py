"""QC (frozen rerun, fix R.1-a): label_detailed and the light columns in methods/data/experiments.csv
must equal the approved values (commit 2812093, the copy of the approved analysis).

Compares, per experiment_id: label_detailed, light_treatment_umol, light_control_umol, light_parse_flag
(and the *_source / *_note columns, reported but not asserted). Writes methods/data/qc_label_light_vs_approved.csv
(one row per experiment x column that differs; empty except the header when all match) and fails
loudly if any asserted column differs.

Run from the repo root:
    uv run python -X utf8 analyses/2026-12-10-hli_light_stress_rerun/methods/scripts/08_qc_labels_vs_approved.py
"""
import io
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

METHODS = Path(__file__).resolve().parents[1]
REPO = METHODS.parents[2]
REL = METHODS.relative_to(REPO).as_posix() + "/data/experiments.csv"
APPROVED = "2812093"
ASSERTED = ["label_detailed", "light_treatment_umol", "light_control_umol", "light_parse_flag"]
REPORTED = ["light_treatment_source", "light_control_source", "light_treatment_note", "light_control_note"]
KW = dict(keep_default_na=False, na_values=[""])
# Differences that are KG value changes, not parsing: the KG's own light_intensity field changed.
# Coculture HOT1A3 (2016): light_intensity "10 umol photons m-2 s-1" (KG alpha.9) -> "27 umol photons m-2 s-1"
# (KG alpha.10); both arms read it. The experiment is dropped from all displays (decision A.8).
KNOWN_KG_CHANGES = {
    ("10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_med4_rnaseq", "light_treatment_umol"),
    ("10.1038/ismej.2016.70_coculture_alteromonas_hot1a3_med4_rnaseq", "light_control_umol"),
}


def same(a, b):
    if isinstance(a, (float, int, np.floating)) and isinstance(b, (float, int, np.floating)):
        return (np.isnan(a) and np.isnan(b)) or np.isclose(a, b)
    na = lambda v: v is None or (isinstance(v, float) and np.isnan(v))
    return (na(a) and na(b)) or str(a) == str(b)


def main():
    txt = subprocess.run(["git", "show", f"{APPROVED}:{REL}"], capture_output=True, encoding="utf-8",
                         cwd=REPO, check=True).stdout
    old = pd.read_csv(io.StringIO(txt), **KW).set_index("experiment_id")
    new = pd.read_csv(REPO / REL, encoding="utf-8", **KW).set_index("experiment_id")
    assert set(old.index) == set(new.index), set(old.index) ^ set(new.index)
    rows = []
    for eid in sorted(new.index):
        for c in ASSERTED + REPORTED:
            a, b = old.at[eid, c], new.at[eid, c]
            if not same(a, b):
                rows.append(dict(experiment_id=eid, label=new.at[eid, "label"], column=c,
                                 asserted=c in ASSERTED and (eid, c) not in KNOWN_KG_CHANGES,
                                 known_kg_change=(eid, c) in KNOWN_KG_CHANGES, approved=a, now=b))
    out = pd.DataFrame(rows, columns=["experiment_id", "label", "column", "asserted", "known_kg_change",
                                      "approved", "now"])
    seen = {(r.experiment_id, r.column) for r in out.itertuples()}
    assert KNOWN_KG_CHANGES <= seen, f"listed KG changes no longer differ: {KNOWN_KG_CHANGES - seen}"
    out.to_csv(METHODS / "data" / "qc_label_light_vs_approved.csv", index=False, encoding="utf-8")
    print(f"experiments compared: {len(new)}; differing cells: {len(out)} "
          f"(asserted columns: {int(out.asserted.sum()) if len(out) else 0})")
    if len(out):
        print(out.to_string(index=False))
    bad = out[out.asserted] if len(out) else out
    assert bad.empty, f"{len(bad)} asserted label/light cells differ from {APPROVED}"
    print("ALL ASSERTED COLUMNS MATCH", APPROVED)


if __name__ == "__main__":
    main()
