"""QC (frozen rerun, fix R.1-b): per diel cluster, approved stated_peak_h (commit 2812093) vs the value parsed
from the KG alpha.10 wording (22_explore_diel_figs.py). Facts only.

Writes analysis/data/qc_diel_peaks_vs_approved.csv: diel_cluster, approved and new temporal_pattern,
approved_peak_h, new_peak_h, stated_clock_h (X in the new text), delta_h (circular, new - approved, in -12..12),
flag (differs_gt_1h / newly_gained_peak / lost_peak / same_within_1h / no_peak_either).

Run from the repo root (after 22_explore_diel_figs.py):
    uv run python -X utf8 analyses/2026-12-10-hli_light_stress_rerun/analysis/scripts/26_qc_diel_peaks_vs_approved.py
"""
import io
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

ANALYSIS = Path(__file__).resolve().parents[1]
REPO = ANALYSIS.parents[2]
REL = ANALYSIS.relative_to(REPO).as_posix() + "/data/explore_E_diel_clusters_all.csv"
APPROVED = "2812093"
KW = dict(keep_default_na=False, na_values=[""])


def main():
    txt = subprocess.run(["git", "show", f"{APPROVED}:{REL}"], capture_output=True, encoding="utf-8",
                         cwd=REPO, check=True).stdout
    old = pd.read_csv(io.StringIO(txt), **KW)
    new = pd.read_csv(REPO / REL, encoding="utf-8", **KW)
    m = old[["diel_cluster", "temporal_pattern", "stated_peak_h"]].merge(
        new[["diel_cluster", "temporal_pattern", "stated_peak_h"]], on="diel_cluster", how="outer",
        suffixes=("_approved", "_new"))
    m["stated_clock_h"] = [float(x.group(1)) if isinstance(t, str) and (x := re.search(r"Mean peak expression at ([\d.]+) h", t))
                           else np.nan for t in m.temporal_pattern_new]
    d = (m.stated_peak_h_new - m.stated_peak_h_approved + 12) % 24 - 12
    m["delta_h"] = d.round(3)
    a, b = m.stated_peak_h_approved.notna(), m.stated_peak_h_new.notna()
    m["flag"] = np.select([a & b & (d.abs() > 1), a & b, ~a & b, a & ~b],
                          ["differs_gt_1h", "same_within_1h", "newly_gained_peak", "lost_peak"], "no_peak_either")
    m = m.rename(columns={"stated_peak_h_approved": "approved_peak_h", "stated_peak_h_new": "new_peak_h"})
    m = m[["diel_cluster", "approved_peak_h", "stated_clock_h", "new_peak_h", "delta_h", "flag",
           "temporal_pattern_approved", "temporal_pattern_new"]].sort_values("diel_cluster")
    m.to_csv(ANALYSIS / "data" / "qc_diel_peaks_vs_approved.csv", index=False, encoding="utf-8")
    print(m[["diel_cluster", "approved_peak_h", "stated_clock_h", "new_peak_h", "delta_h", "flag"]].to_string(index=False))
    print(m.flag.value_counts().to_string())


if __name__ == "__main__":
    main()
