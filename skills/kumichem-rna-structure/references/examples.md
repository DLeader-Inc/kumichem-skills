# Complete structure examples

All examples use the common `rna_structure` route. JSON contains actual input sequences, not predicted folds. The 116-nt context is a public sequence example; the short 9-nt hairpin is synthetic.

| Asset | Demonstrates |
| --- | --- |
| [single-vienna.json](../assets/single-vienna.json) | One complete supplied RNA context folded with ViennaRNA. |
| [single-rnafm-window.json](../assets/single-rnafm-window.json) | The same 116-nt supplied context explicitly folded by RNAFM. It is not a complete MAP4K1 transcript. |
| [batch-vienna.json](../assets/batch-vienna.json) | Two independent supplied sequences with distinct IDs and one common method. |

For this archived sequence context, the MAP4K1 RefSeq NM_007181.6 slice is zero-based[51,167), containing the ASO target at local[50,66). Preserve these coordinates locally when using it as a biological example. Do not attach them as extra fields to the current API request. A synthetic hairpin is a transport/structure demonstration, not a therapeutic candidate.

After runtime setup in [api.md](api.md), choose an example:

```bash
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote rna_structure "$SKILL_DIR/assets/single-vienna.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit rna_structure "$SKILL_DIR/assets/single-vienna.json" --operation example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote rna_structure "$SKILL_DIR/assets/single-rnafm-window.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit rna_structure "$SKILL_DIR/assets/single-rnafm-window.json" --operation example-2
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-2
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote rna_structure "$SKILL_DIR/assets/batch-vienna.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit rna_structure "$SKILL_DIR/assets/batch-vienna.json" --operation example-3
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-3
```

Create the session once using the API workflow before submission. Each block names a separate example; do not execute every block unless all computations were requested. Completed results are stored in the run directory under `evidence/`. A lost response is recovered with the same operation, not a new one.
