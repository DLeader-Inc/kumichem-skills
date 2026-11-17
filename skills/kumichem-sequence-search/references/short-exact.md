# Short exact queries and guide-segment extraction

Read the configured deployment's current `sequence_search` schema before using this capability. A downloaded Skill, source branch or native test revision does not prove that the customer API, gateway and worker are all deployed. Older schemas have a 10-nt minimum. If the current schema rejects a short query, explain that deployment limitation, preserve local extraction and do not submit, pad the query, route around authentication or switch to an unrelated endpoint. Production/test promotion is managed separately from this Skill update.

## Two different search questions

| Question | Query | Error budget | Reference and interpretation |
|---|---|---|---|
| Canonical siRNA seed | Guide positions 2–8 inclusive, 7 nt | Explicit `max_errors=0`; no substitutions or indels | Mature RNA complementarity; not a full-guide specificity or biological knockdown result |
| Other explicitly selected short segment | 6–9 nt, with its coordinates declared | Explicit `max_errors=0` | Describe it as the selected segment; a 9-mer is not the canonical 7-mer seed |
| Full guide/window | For example the existing 19-nt screen | Its separately accepted radius; the MYD88 example used at most 3 substitutions | Preserve the chosen reference and mismatch-only versus edit-distance contract |

The 19-nt radius of three substitutions is an existing screening choice, not an inherent requirement of every original query or a default for seeds. The portable SaaS API uses a combined substitution/indel edit budget and currently has no independent `mismatch_only` selector. Where a full-guide request specifically requires substitutions only, use a function/schema exposing that selector and explicitly set it, or disclose the capability gap. Do not relabel a Levenshtein edit-distance result as a substitution-only screen.

For a short-exact-capable schema, 6–9 nt requires unambiguous A/C/G/T/U and explicit zero edits. Nonzero edits require at least 10 nt; inputs outside the API's 6–100 nt range remain invalid. Omitted `max_errors` must not silently become zero. `count_mode="exact"` controls representation/verification, not error tolerance. Normal calls and replay remain count-only: `summary_only=true`, with `count_mode=indexed` or a justified replay mode. Only an explicit user request for hit inspection permits bounded details. A batch has one error budget; split zero-edit seeds and radius-3 full guides into separately quoted batches. A batch containing both lengths is valid at zero only when exact full-length matching is itself the accepted task.

## Extraction and wire shapes

Keep the original guide in its 5′→3′ orientation, with coordinates **1-based inclusive**: `guide[start-1:end]`. Normalize letter case and T/U spelling without reverse-complementing. The search service handles complementarity orientation; do not reverse-complement twice. Save guide, selected coordinates, extracted query and reference identity with the evidence.

For `CAUUCCUUGUUCUGCAGGU`, positions 2–8 produce `AUUCCUU`; positions 2–10 produce `AUUCCUUGU` (9 nt). Both the portable local extraction helper and the updated legacy Agent helper support **6–9 nt**; the canonical default remains positions 2–8. A legacy installation may still have the old 6–8 helper, so inspect its description/version rather than assuming source changes are loaded in a running Agent.

The portable batch API accepts `items:[{id,sequence}]`, not full-guide extraction arguments. The host can use the bundled `scripts/seed_query.py` helper:

```bash
python <skill>/scripts/seed_query.py --guide CAUUCCUUGUUCUGCAGGU --start 2 --end 10 --output <run>/seed-extraction.json
python <skill>/scripts/client.py --run <run> schema sequence_search > <run>/search-schema.json
python <skill>/scripts/seed_query.py --guide CAUUCCUUGUUCUGCAGGU --start 2 --end 10 --schema <run>/search-schema.json --intended-gene Ensembl:ENSG00000172936 --output <run>/seed-extraction.json --arguments-output <run>/seed-search.json
```

These commands are for the host agent, not instructions for the user to type. The first command extracts only, without network calls. The third writes API arguments only when the supplied schema confirms the sequence length and zero-error/count-only fields; it never submits a job. Read the current schema directly when its shape is unfamiliar. After normal setup, quote/submit/resume the saved `seed-search.json` with the existing client and saved operation ID. Do not change accepted job inputs during recovery.

Only the **legacy Agent function**, when its current description exposes these fields, can take the original guide directly:

```python
search_rna_sequence_seqan3(
    sequence="CAUUCCUUGUUCUGCAGGU", database="hs_refseq",
    max_errors=0, mismatch_only=True, summary_only=True,
    seed_start=2, seed_end=10,
)
```

This extracts a 9-mer before the scientific request. `seed_start`/`seed_end`, legacy `database` and `mismatch_only` are not fields to copy into portable SaaS batch JSON. Legacy RefSeq record counts and GENCODE verified-interval counts retain their different declared count units; do not expect numerical parity across different references/contracts. Automatic extraction is local orchestration, not an additional remote scientific service.

## Complete portable examples

Use only after schema discovery confirms short-exact support. `assets/seed-mature-exact.json` contains this count-only batch:

```json
{
  "items": [
    {"id": "S243N_seed_2_8", "sequence": "AUUCCUU"},
    {"id": "L265P_seed_2_8", "sequence": "UCGGUCG"}
  ],
  "databases": ["hs_gencode_mature"],
  "max_errors": 0,
  "count_mode": "indexed",
  "summary_only": true,
  "intended_gene_ids": ["Ensembl:ENSG00000172936"],
  "intended_accessions": []
}
```

`assets/short6-mature-exact.json` supplies a direct 6-mer example. `assets/short9-mature-exact.json` supplies the 9-mer from positions 2–10 above. These are editable request examples, not evidence of biological efficacy or an instruction to run every example. A generic request can be: “Extract positions 2–8 from this 5′→3′ guide and search exact mature-RNA complementary counts, with no mismatches or gaps. Check deployed support first, confirm intended-target exclusions, and report the counts and their limitations.”

## RNA scope and interpretation

Use a mature-RNA reference for this seed assessment. Whole-transcript matches must not be called 3′UTR-only hits; UTR-restricted assessment requires matching, versioned UTR annotations. Genome/pre-mRNA counts do not substitute for this RNA question. Preserve intended/unintended complementary categories and same-orientation evidence; count-only display may remain concise, with full category evidence archived locally.

Counts are intervals/transcripts/genes only as declared by the result contract, not measured silenced RNAs. Short exact matches may be numerous and need not be fast simply because the input is short. Missing expected intended matches require mapping/variant/reference investigation. For a mutation-containing seed, absent intended matches against a WT reference can be legitimate; retain a known reference-compatible control. A zero count alone does not establish safety, and a large count is not measured off-target knockdown. No seed-only result replaces full-guide specificity or other accepted scientific evaluations.
