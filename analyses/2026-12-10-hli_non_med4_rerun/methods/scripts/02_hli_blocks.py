"""Methods phase A, deliverable 2: hli blocks (proposal step 7, decision 5.51), and the final hli_set.csv.

Annotation only — no expression values are read.

Block rule: a block is a run of hli genes with at most 3 other genes between neighbouring hli
genes, in the gene order gene_neighbors returns (rank by start on the same contig; all gene
types it lists count as "other genes"; no joining across contigs or the origin — gene_neighbors
ranks by start position on one contig and does not wrap). Two hli genes of one strain are
linked when |rank_offset| <= 4 (i.e. at most 3 genes between them); blocks are the connected
components. Singletons are blocks of size 1. Kind-B genes are not in the main set and count as
other genes.

Worked example: hli genes at ranks 10, 12, 17, 30 on one contig -> 10-12 (1 gene between) linked;
12-17 (4 genes between) not linked; blocks {10,12}, {17}, {30}.

Inputs: methods/data/hli_set_noblocks.csv (01_hli_set.py)
Outputs (methods/data/):
  hli_blocks.csv          one row per hli gene: contig, start, end, strand, block_id, block_size
  hli_blocks_summary.csv  per strain: genes, blocks, singletons, largest block, size distribution
  hli_set.csv             hli_set_noblocks.csv + block_id, block_size
  qc_hli_overlaps.csv     pairs of hli genes whose coordinates overlap or abut (bp_gap == 0)
  qc_hli_set_vs_spike.csv rebuild vs spike/data/hli_set.csv + med4_hli_set.csv
Run from the repo root:
  uv run python analyses/2026-12-10-hli_non_med4_rerun/methods/scripts/02_hli_blocks.py
"""
from pathlib import Path

import pandas as pd
from multiomics_explorer import GraphConnection, gene_neighbors, to_dataframe

A = Path("analyses/2026-12-10-hli_non_med4_rerun")
OUT = A / "methods/data"
MAX_BETWEEN = 3
WINDOW = MAX_BETWEEN + 1

hs = pd.read_csv(OUT / "hli_set_noblocks.csv", encoding="utf-8")
tags = hs["locus_tag"].tolist()
org = dict(zip(hs["locus_tag"], hs["organism"]))

with GraphConnection() as conn:
    r = gene_neighbors(locus_tags=tags, window=WINDOW, limit=None, conn=conn)
print(f"gene_neighbors: total_matching={r['total_matching']} returned={r['returned']} truncated={r['truncated']} "
      f"not_found={r['not_found']} not_matched={r['not_matched']} warnings={r['warnings']}")
assert r["returned"] == r["total_matching"]
anchors = pd.DataFrame(r["anchors"])
nb = to_dataframe(r)
assert set(anchors["locus_tag"]) == set(tags), "every hli gene must come back as an anchor"
short = anchors[anchors["neighbors_returned"] < 2 * WINDOW]
print(f"anchors with fewer than {2 * WINDOW} neighbours (contig end): {len(short)}")
print(short[["locus_tag", "organism_name", "contig", "start", "neighbors_returned"]].to_string(index=False))

# union-find over hli-hli links within WINDOW
parent = {t: t for t in tags}


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


hl = nb[nb["neighbor_locus_tag"].isin(set(tags))].copy()
hl = hl[hl["anchor_locus_tag"].map(org) == hl["neighbor_locus_tag"].map(org)]
assert (hl["rank_offset"].abs() <= WINDOW).all()
for a, b in zip(hl["anchor_locus_tag"], hl["neighbor_locus_tag"]):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb

# links must be symmetric (a sees b iff b sees a)
pairs = set(zip(hl["anchor_locus_tag"], hl["neighbor_locus_tag"]))
asym = [(a, b) for a, b in pairs if (b, a) not in pairs]
print(f"asymmetric hli-hli neighbour links: {len(asym)} {asym[:10]}")

coord = anchors.set_index("locus_tag")[["contig", "start", "end", "strand"]]
bl = hs[["locus_tag", "organism"]].join(coord, on="locus_tag")
bl["root"] = bl["locus_tag"].map(find)
# every block on one contig
assert bl.groupby("root")["contig"].nunique().max() == 1
bl = bl.sort_values(["organism", "contig", "start"]).reset_index(drop=True)
order = bl.drop_duplicates("root")[["organism", "root"]].copy()
order["n"] = order.groupby("organism").cumcount() + 1
short_name = {o: o.split()[-1] for o in bl["organism"].unique()}
order["block_id"] = [f"{short_name[o]}_B{n:02d}" for o, n in zip(order["organism"], order["n"])]
bl = bl.merge(order[["root", "block_id"]], on="root", how="left", validate="many_to_one")
bl["block_size"] = bl.groupby("block_id")["locus_tag"].transform("size")
bl = bl.drop(columns="root")
bl.to_csv(OUT / "hli_blocks.csv", index=False, encoding="utf-8")

bs = bl.drop_duplicates("block_id").groupby("organism")["block_size"]
summ = pd.DataFrame({
    "hli_genes": bl.groupby("organism").size(),
    "blocks": bs.size(),
    "singletons": bs.apply(lambda s: int((s == 1).sum())),
    "multi_gene_blocks": bs.apply(lambda s: int((s > 1).sum())),
    "genes_in_multi_gene_blocks": bl[bl["block_size"] > 1].groupby("organism").size(),
    "largest_block": bs.max(),
    "size_distribution": bs.apply(lambda s: "; ".join(f"{k}x{v}" for k, v in sorted(s.value_counts().items()))),
}).fillna(0)
summ["genes_in_multi_gene_blocks"] = summ["genes_in_multi_gene_blocks"].astype(int)
summ.to_csv(OUT / "hli_blocks_summary.csv", encoding="utf-8")
pd.set_option("display.width", 250)
print(summ.to_string())

# overlapping / abutting hli genes (possible double annotation)
ov = hl[hl["bp_gap"] == 0][["anchor_locus_tag", "neighbor_locus_tag", "rank_offset", "bp_gap"]].copy()
ov = ov[ov["anchor_locus_tag"] < ov["neighbor_locus_tag"]]
ov = ov.join(coord.add_prefix("a_"), on="anchor_locus_tag").join(coord.add_prefix("n_"), on="neighbor_locus_tag")
ov["organism"] = ov["anchor_locus_tag"].map(org)
ov["overlap_bp"] = [max(0, min(ae, ne) - max(as_, ns)) for as_, ae, ns, ne in
                    zip(ov["a_start"], ov["a_end"], ov["n_start"], ov["n_end"])]
ov.to_csv(OUT / "qc_hli_overlaps.csv", index=False, encoding="utf-8")
print(f"\nhli gene pairs with bp_gap == 0: {len(ov)}; of these overlapping by > 0 bp (shown):")
print(ov[ov["overlap_bp"] > 0].to_string(index=False))

final = hs.merge(bl[["locus_tag", "contig", "start", "end", "strand", "block_id", "block_size"]],
                 on="locus_tag", how="left", validate="one_to_one")
assert final["block_id"].notna().all()
final["copies_in_strain"] = final["copies_in_strain"].astype("Int64")  # integer, blank where no group
final.to_csv(OUT / "hli_set.csv", index=False, encoding="utf-8")
(OUT / "hli_set_noblocks.csv").unlink()
print(f"\nhli_set.csv rows: {len(final)}")

# diff against the spike
sp = pd.read_csv(A / "spike/data/hli_set.csv", encoding="utf-8")
sp_in = sp[(sp["status"] == "core") | sp["locus_tag"].isin(final["locus_tag"])]
sp_m4 = pd.read_csv(A / "spike/data/med4_hli_set.csv", encoding="utf-8")
spk = pd.concat([sp_in[["locus_tag", "organism", "group_id", "breadth", "copies_in_strain"]],
                 sp_m4.assign(organism="Prochlorococcus MED4")[["locus_tag", "organism", "group_id", "breadth", "copies_in_strain"]]])
spk["breadth"] = spk["breadth"].replace({"no_cyanorak_group": "no_group"})
new = final[["locus_tag", "organism", "group_id", "breadth", "copies_in_strain"]].copy()
d = new.merge(spk, on="locus_tag", how="outer", suffixes=("_methods", "_spike"), indicator=True)
d["group_id_spike"] = d["group_id_spike"].fillna("")
d["group_id_methods"] = d["group_id_methods"].fillna("")
diffs = []
for _, x in d.iterrows():
    if x["_merge"] != "both":
        diffs.append({"locus_tag": x["locus_tag"], "field": "presence", "methods": x["_merge"], "spike": ""})
        continue
    for f in ["group_id", "breadth", "copies_in_strain"]:
        a, b = x[f + "_methods"], x[f + "_spike"]
        if f == "copies_in_strain":
            a = None if pd.isna(a) else float(a)
            b = None if pd.isna(b) else float(b)
        if a != b:
            diffs.append({"locus_tag": x["locus_tag"], "field": f, "methods": a, "spike": b})
dd = pd.DataFrame(diffs, columns=["locus_tag", "field", "methods", "spike"])
dd.to_csv(OUT / "qc_hli_set_vs_spike.csv", index=False, encoding="utf-8")
print(f"\nspike comparison: methods {len(new)} genes, spike core+added {len(spk)} genes; differences: {len(dd)}")
print(dd.groupby(["field", "methods", "spike"]).size().to_string() if len(dd) else "none")
