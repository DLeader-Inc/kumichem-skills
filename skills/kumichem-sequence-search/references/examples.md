New count-only requests: add `"count_mode": "indexed"` to the JSON examples below. For any example requesting alignment details, add `"count_mode": "exact"`. Omission also selects indexed counts; explicitly choose exact for detailed evidence.

# Complete search examples

The input sequences are archived public MAP4K1 sequence examples, not experimentally validated ASOs. Exclusions in targeted examples declare the entire MAP4K1 gene intended; they are not isoform-specific.

| Asset | Demonstrates |
| --- | --- |
| [single-dual-summary.json](../assets/single-dual-summary.json) | One ASO, both references, shared edit radius 3, complete counts and canonical gene exclusion. |
| [batch-dual-summary.json](../assets/batch-dual-summary.json) | Two ASOs submitted together; quote has 4 sequence × reference units. |
| [single-mature-details.json](../assets/single-mature-details.json) | One mature-reference query, complete count summary plus at most 20 returned details. The count is not capped at 20. |
| [single-exact-accessions.json](../assets/single-exact-accessions.json) | Both references at edit distance0; excludes only the two explicitly named reference records, not the whole gene. |
| [single-unfiltered-summary.json](../assets/single-unfiltered-summary.json) | No intended exclusions; potential intended hits remain in the non-intended-labelled category and must be interpreted as unfiltered counts. |

The first query is the 5′→3′ ASO sequence AGCAGGTCATAGTGGT, not the 5′→3′ target RNA. `intended_accessions` is empty in the gene-wide examples: an unrelated RefSeq or guessed GENCODE transcript version must not be added. To use exact-isoform exclusion, retrieve its exact deployed reference identity first and edit a project copy of the JSON.

After runtime setup in [api.md](api.md), choose an example:

```bash
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote sequence_search "$SKILL_DIR/assets/single-dual-summary.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit sequence_search "$SKILL_DIR/assets/single-dual-summary.json" --operation example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote sequence_search "$SKILL_DIR/assets/batch-dual-summary.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit sequence_search "$SKILL_DIR/assets/batch-dual-summary.json" --operation example-2
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-2
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote sequence_search "$SKILL_DIR/assets/single-mature-details.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit sequence_search "$SKILL_DIR/assets/single-mature-details.json" --operation example-3
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-3
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote sequence_search "$SKILL_DIR/assets/single-unfiltered-summary.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit sequence_search "$SKILL_DIR/assets/single-unfiltered-summary.json" --operation example-4
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-4
```

Create the session once using the API workflow before submission. Each block names a separate example; do not execute every block unless all computations were requested. Completed results are stored in the run directory under `evidence/`. A lost response is recovered with the same operation, not a new one.

## Exact reference-record exclusions

`single-exact-accessions.json` uses verified stored MAP4K1 reference IDs `ENST00000396857.7` (mature) and `ENSG00000104814.14:premrna` (precursor), with an empty gene exclusion list. This is a complete format demonstration for **selected records**, not a claim that these represent every MAP4K1 isoform or a verified principal/RefSeq-transcript mapping. Other MAP4K1 transcript records remain in the non-intended-labelled category. Confirm the intended scope and current stored versions for the actual task before using these IDs. Its radius0 is a chosen exact-match demonstration, not a new default.

```bash
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote sequence_search "$SKILL_DIR/assets/single-exact-accessions.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit sequence_search "$SKILL_DIR/assets/single-exact-accessions.json" --operation example-exact-records
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-exact-records
```

## Short exact / guide seed

[Short exact examples](short-exact.md) include a two-seed mature-RNA batch, a direct 6-mer query and a legacy full-guide-plus-coordinates call. They are capability-gated examples: discover the configured schema before quoting/submitting them. Do not run the short examples against a schema with a 10-nt minimum.
