# Gaps and friction

Tagged entries: [KG] [explorer] [template] [process]. Release test run (template 0.2.0-alpha.2, explorer 0.1.0-alpha.6, local dev KG 2aef5f4f-dirty).

- [KG] Three Synechococcus (PCC 7002, PCC 7942, UTEX 2973) are not in Cyanorak, so curated hli groups give zero members; hli there only by name/product. PCC 7942 locus tags are H6G84_* (non-reference assembly; cf. explorer ask X9).
- [KG] Psb34 product is spelled "high ligh-induced protein family" in five strains; a phrase search for "high light" misses it (here that is the desired outcome, by luck).
- [KG] 13 bare "chlorophyll a/b-binding protein" genes, mostly RS-only locus tags with annotation_quality 0, sit outside the Cyanorak hli groups in Prochlorococcus; possibly unassigned hli.
- [KG] MIT9301 thermal acclimation experiment has no DE table (table_scope null, gene_count 0).
- [explorer] list_experiments(organism="Prochlorococcus", limit=80) overflowed the MCP output limit (111k chars); summary + jq worked. A compact non-verbose row would help.
