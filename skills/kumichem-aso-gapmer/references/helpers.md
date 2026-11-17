# Local deterministic helpers

All commands take JSON files and emit JSON (CSV for `export-csv`). No calls to a model, agent loop or scientific service occur inside `science.py`.

```sh
python scripts/science.py defaults --output config.proposed.json
python scripts/science.py generate --input generation_input.json --output pool.json
python scripts/science.py rank --input rank_input.json --output ranked.json
python scripts/science.py select-check --input selection_input.json --output selection_check.json
python scripts/science.py export-csv --input ranked.json --output candidates.csv
python scripts/science.py report-check --input report_manifest.json --root /path/to/study --output validation.json
```

`generate` input: `{target_rna, configuration, annotations: []}`. Configuration starts from `defaults`; pin `target_accession`, user choices and chemistry. Coordinates are zero-based half-open. Frozen annotation validator accepts verified mapped evidence or explicitly user-supplied constraints; unconstrained generation scans the full target. Standard local generation is capped at 500 by the extracted generator, not a universal API limit. Configurable cohorts can be smaller than requested when available distinct windows are exhausted. Default generation IDs include genomic-within-transcript start coordinates for stable reuse.

`accessibility` input: `{target_rna, candidates, structure:{sequence,dot_bracket,...}}`. It validates exact target identity, length, pairing syntax and candidate reverse complements, then extracts per-site unpaired fractions with structure/target hashes. RNAFM window results require explicit mapping before use; they cannot be passed off as a full-target fold. Example: `python scripts/science.py accessibility --input accessibility_input.json --output accessibility.json`.

`rank` input: `{metrics: [candidate rows], accessibility: [{candidate_id,target_start,target_end,unpaired_fraction}], configuration}`. Accessibility must come from actual folding, with upstream target identity recorded. Output has independent QC flags and accessibility, no opaque weighted total. Proposed search order balances spatial bins then accessibility; users may change the cohort with rationale. Binding energy, activity, toxicity and actual off-target counts remain separate evidence.

`select-check` input: `{pool: <ranked result>, selection: {pool_sha256, candidates:[{id,aso_sequence_5_to_3,rationale,search_status,recommendation_class,limitations,unknown_reference_bases}], no_recommendations_reason}}`. Obtain `pool_sha256` with `client.digest(pool)` (canonical JSON SHA). Search status is `complete`, `unresolved`, `not_searched` or `failed`. Noncomplete searches and known N cannot be claimed cleared; only exploratory discussion is accepted. This checker validates identity/declarations, not the truth of host-supplied search interpretations; attach original receipts and have the reviewer inspect them.

`report-check` expects `{report:{path,sha256}, evidence:[{path,sha256}], sections:{...}, claims:[{evidence_path,interpretation}], scientific_goal_status, independent_review:{status}}`. Paths are relative to the study; symlink escape is rejected. Section keys are `target_and_context`, `methods_parameters`, `candidates_and_rationale`, `off_target`, `activity_applicability`, `toxicity_advisory`, `chemistry_variants`, `structures`, `limitations`, `references`; values are exact corresponding headings in the Markdown. A nonapplicable or missing evidence section still explains that fact rather than disappearing. Goal status is `met`, `unmet` or `uncertain`. Checks report all issues together. `artifact_checks_passed` covers integrity and declared coverage only, never full semantic validation.

## Explicit historical scoring

```sh
python scripts/science.py legacy-score --input historical_input.json --output historical_scores.json
```

Input fields: `{metrics, accessibility, target_rna, binding, method}`. `method.version` must explicitly be `bound_aso_method_v2`; use the frozen method specification from a known study. Binding must cover every candidate and carry the target hash, exact sequence/coordinates, completed status and finite MFE. Missing evidence or constant-MFE normalization raises an error.

This preserves 30A+25S+20C+15T+10Q plus declared bonuses/penalties. S counts nonoverlapping occurrences in the target transcript, **not transcriptome off-target clearance**; C is the historical imputed 0.5; T is pool-relative RNAhybrid MFE; Q has three sequence checks and excludes Tm. Historical imputation is explicitly confined to replay. Changing the pool changes T normalization. It is not a calibrated potency/safety score. Full generation parity and report wording are separate from scoring parity.

`chemistry` converts `{aso_sequence_5_to_3,chemistry_template}` or explicit sugar/backbone arrays into validated HELM plus arrays. Backbones have N−1 linkages; the activity service accepts these and adds its terminal marker. Example: `python scripts/science.py chemistry --input chemistry_input.json --output chemistry.json`. This reuses the frozen validated representation code, not a model prediction or a declaration of training coverage.
