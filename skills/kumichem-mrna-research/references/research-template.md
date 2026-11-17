# Portable mRNA complete research template

Research baseline: mRNA Design; source snapshot is [complete production text](production-template.md). Scientific requirements remain; the following portable execution rules override conflicting server-only instructions.


## Independent CDS optimization

Use `kumichem_synonymous_search_v1`, not LinearDesign or the historical `mrna_design` API. Run the bundled `scripts/mrna_optimize.py --input <input.json> --output <new-output.json>` locally, or discover/quote/submit `mrna_optimize` when the configured API exposes it. Both paths run the same implementation and accept batches at the API boundary. Never substitute the historical endpoint when the new endpoint is unavailable. Local execution has no provider credits; host costs remain separate.

Supply a complete versioned `wt_cds` (start and stop included), optional independently verified `protein_sequence`, `codon_counts` for every synonymous codon of every encoded amino acid, and a resolvable `codon_usage_source`. Fractions and CAI weights are calculated from counts within each amino acid. Do not copy a restricted optimizer's bundled table or invent organism weights. See `assets/mrna_optimize.json` for a complete toy example; its uniform counts demonstrate syntax and are NOT a human reference table.

`configuration` supports `seed` (17), `iterations` (120 per profile), `profiles` (structure/balanced/purity), `temperature_c` (37), `gc_bounds` ([60,65]), `gc3_min` (75), `cai_bounds` ([0.85,0.95]), `initiation_nt` (45), `window_nt` (90), `maximum_windows` (4), `maximum_homopolymer` (4), and `rare_fraction_min` (0.1). These are editable defaults. The script validates its explicit work budget and records the actual configuration. Read output `objective_definition` for the exact declared heuristic; profile-specific losses are not a shared ranking score.

The independent greedy multi-start search mutates synonymous codons, preserving the exact protein and original start/stop. It uses real seqfold 0.10.2 RNA folding feedback for the initiation region and sampled windows. Sampled-window mean energy is never global MFE. Final WT and candidate full structures are calculated separately. Record actual local-search convergence, unmet objectives and coincident candidates rather than guaranteeing distinct or successful designs. GC/GC3/CAI, motif and splice-proxy goals are engineering conventions, not calibrated expression or safety predictions.

Install `seqfold==0.10.2` in the host Python environment if missing. Its MIT license is at https://github.com/Lattice-Automation/seqfold/blob/main/LICENSE ; preserve attribution when distributing that dependency. Our own optimizer is independent code; no LinearDesign source, binary, seed output, table or network call is used. This replacement removes that software dependency; it does not establish patent freedom or blanket clearance for other models.

Keep the original complete research deliverables: verified WT and all complete candidate FASTAs, ranking and constraint matrix, synonymous mutation TSV for the selected candidate, real GC/folding profiles, runnable plotting code, figures, scientific rationale, PDF (Word on request), raw evidence and review/repair record. Rank candidates using explicit common study criteria and final metrics, never losses from different profiles. Report all failed/missing conditions. A sequence change invalidates its old predictions.

Unmodified RNA calculations do not predict m1Psi chemistry. Treat the template's m1Psi as a design request, not validated modified-base energies. For commercial studies use only individually cleared optional model dependencies. ViennaRNA has its own commercial-product terms; RNA-FM/RibonanzaNet weights require separate authorization verification. Their absence must not prevent producing candidates and a complete draft with disclosed evidence gaps. Do not silently enable a restricted model to satisfy an old mandatory addendum.

Historical LinearDesign replay cannot be an exact reproduction with this replacement: record `method_changed`, keep the baseline immutable, and offer a comparison under the new method. Do not call LinearDesign even for replay in this version. The frozen historical audit/repair helpers are solely for inspecting old evidence and must not be used to claim a new method reproduces old candidates or scores.

## Mode selection
Use **interactive** for a new study unless the user asks to replay. Ask only for missing consequential choices: target/accession/species, intended isoforms, design goals, chemistry, candidate counts and budget. Offer editable defaults; given choices override them. Present a combined execution plan before costly calls, then execute the accepted scope. Hypotheses, hard requirements and preferences must be distinct.

Use **replay** to recompute a specified historical study in a fresh directory. Read [replay contract](references/replay.md); freeze the original inputs, candidate-generation/selection method, reference and model versions, repair seeds and score definitions. Do not merely reformat an old report. Reuse only successful calls within this new run after interruption, not old predictions as if freshly computed. If a historical component is retired or incompatible, preserve that discrepancy; never silently replace the model/reference/ranking rule and claim parity.

The complete [research template](references/research-template.md) and exact source snapshot ship locally. Follow its scientific requirements while replacing server-specific execution with these portable helpers. Read only the evidence needed at each stage. Build one requirement ledger with completed/not_applicable/failed_with_reason/missing states.

Host writes and reviews one full integrated report using the same local evidence files. Deliver PDF by default, Word on request or when PDF export is unavailable, with Markdown source, complete candidate files, code, figures, raw evidence and a review/repair record. Read [presentation](references/report-presentation.md) and [formats](references/report-formats.md); share the bundled production CSS/exporter. Never use ASO-specific figures or scores in another workflow. Review all issues together, repair affected work only, default at most three rounds. Record whether review was independent; deterministic checks alone are not independent scientific review. Changing sequence invalidates its metrics, structures and predictions. Prose-only edits reuse evidence.

Record elapsed wall time, accepted job counts, API requests/retries, credits and measurable host tokens. Report unknown host usage as unknown; do not invent token/cost estimates. Scientific gaps do not excuse omitting the complete draft or required file inventory.

## Source-specific execution adaptations

- Replace production finalizers/viewer persistence with local artifact inventory, numerical checks and host report review. No production uploads or cleanup.
- The copied source warning about unauthenticated Modal is historical; use only configured authenticated scientific APIs.
- Interactive mode may ask consequential questions. Candidate counts are editable; the source five/100 or three-CDS defaults are not universal hard-coded API limits.
- Do not import the source generic100-candidate oligo gate into mRNA. Do not reintroduce retired siRNA activity.
- Fold/plot/score arithmetic is deterministic helper work; host remains responsible for choosing methods and explaining evidence.

## Local validation entrypoints

Import `scripts/report_checks.py` for the extracted production `finalize_design_report` and `build_sirna_report_evidence` functions. Finalize only after all evidence and figures are written; repair the complete returned issue list. Run `scripts/mrna_audit.py --archive <run-directory> --output <new-audit.json>` only when inspecting a compatible historical archive. The frozen audit is for historical evidence only; new-method runs must verify the recorded method, exact translation, counts-derived CAI, structures, objectives and mutation log directly. Do not run an old score/LinearDesign-specific acceptance gate on independent optimization.
