---
name: kumichem-sirna-research
description: Design and evaluate complete siRNA research with interactive planning or frozen-method replay; host-owned memory and report review.
license: CC-BY-NC-4.0
---

Commercial template license: the complete research instructions and template documents are CC BY-NC 4.0. Commercial template use requires a separate DLeader grant; purchasing API credits alone does not grant it. The bundled Python code remains MIT. See LICENSE.


Official KumiChem API: `https://api.kumichem.ai/api`. Sign in through Auth0 to obtain a personal API key. Legacy Firebase credentials are not automatically migrated; keep accepted tasks bound to their original endpoint and journal. Use it for new connections when no endpoint is specified. Preserve explicit endpoint settings and accepted-job journals; do not rewrite ongoing runs. API keys remain private and configurable.

The host owns memory, planning, file reading, tool use, writing and review. Do not launch the old Agent loop or a separately billed author model. Credentials come only from private configuration/environment, never from prompts. Use this Skill's `scripts/client.py` for schema discovery, quote, submit and resume. Read [API operation](references/api.md) before the first call. Calls use list inputs even for one item.

Before a new task, quietly run `python <skill>/scripts/client.py --run <run-directory> prepare`; obey returned `read_files` and `attention_required`. It checks for compatible whole-suite updates at most daily, keeps backups and leaves running studies pinned. Do not add update instructions to user queries. After the task and review, recover pending jobs then call `finish` to release the lease. Keep versions.lock.json with evidence.

Save inputs, input hashes, accepted task IDs, exact schemas, versions, raw results and downloaded artifacts in an independent local run directory. A timeout is not permission to resubmit: resume the accepted task. Never bypass the configured authenticated API or fall back to old Modal URLs. No S3 or production MongoDB. Provider GCP results are temporary; download promptly. Use count-only searches by default in ordinary work and replay; bounded hit identities/positions require an explicit user request.

## Mode selection
Use **interactive** for a new study unless the user asks to replay. Ask only for missing consequential choices: target/accession/species, intended isoforms, design goals, chemistry, candidate counts and budget. Offer editable defaults; given choices override them. Present a combined execution plan before costly calls, then execute the accepted scope. Hypotheses, hard requirements and preferences must be distinct.

Use **replay** to recompute a specified historical study in a fresh directory. Read [replay contract](references/replay.md); freeze the original inputs, candidate-generation/selection method, reference and model versions, repair seeds and score definitions. Do not merely reformat an old report. Reuse only successful calls within this new run after interruption, not old predictions as if freshly computed. If a historical component is retired or incompatible, preserve that discrepancy; never silently replace the model/reference/ranking rule and claim parity.

Read [local helper inputs](references/helpers.md) before composing deterministic computations. The complete [research template](references/research-template.md) and exact source snapshot ship locally. Follow its scientific requirements while replacing server-specific execution with these portable helpers. Read only the evidence needed at each stage. Build one requirement ledger with completed/not_applicable/failed_with_reason/missing states.

Host writes and reviews one full integrated report using the same local evidence files. Deliver PDF by default, Word on request or when PDF export is unavailable, with Markdown source, complete candidate files, code, figures, raw evidence and a review/repair record. Read [presentation](references/report-presentation.md) and [formats](references/report-formats.md); share the bundled production CSS/exporter. Never use ASO-specific figures or scores in another workflow. Review all issues together, repair affected work only, default at most three rounds. Record whether review was independent; deterministic checks alone are not independent scientific review. Changing sequence invalidates its metrics, structures and predictions. Prose-only edits reuse evidence.

Record elapsed wall time, accepted job counts, API requests/retries, credits and measurable host tokens. Report unknown host usage as unknown; do not invent token/cost estimates. Scientific gaps do not excuse omitting the complete draft or required file inventory.

## siRNA method
Default species human, duplex length19bp, supported design range16–20bp, overhang3′dTdT (UU editable), pool100 and five research recommendations. These are hyperparameters, not API limits. Preserve the original seed-GC/overall-GC, motif, homopolymer, asymmetry, diversity, strand, cleavage and report requirements; do not silently weaken them to return five qualified designs.

Use `sirna_candidates` for siDirect Ui-Tei/Reynolds/Amarzguioui evidence. It is a19bp rule-based design method, **not learned activity or inhibition**. Other16–20bp candidates remain eligible for independently calculated evidence; mark exact siDirect joins not applicable or missing. Do not use the retired activity endpoint. Source `guide_19mer` is historically target-oriented: derive the actual5′→3′ antisense synthesis strand by reverse complement of the target core and validate coordinates; do not treat the field name as proof of direction. Join by exact target core and absolute coordinates, not nearest position.

The default tool call is rules-only; explicitly enable/meter integrated specificity if needed, or submit selected guides/passengers through `sirna_specificity`. That operation is RefSeq RNA **substitutions only**, reporting complementary-strand counts with same-orientation evidence separate. The older ASO both-orientation summary is not accepted as strand-specific siRNA evidence. GENCODE edit-distance searches are a different method, not a drop-in replay equivalent. Seed searches use guide positions2–8 by default (canonical7nt);6–9nt explicit segments require zero mismatches. Short-segment and full-guide searches need separate batches. Mature whole-transcript counts are not3′UTR-only evidence. Exclude intended accessions/gene explicitly; use the exact scope accepted by the researcher. Unknown/incomplete counts are not zero. The native compatibility card's ASO80% annotation is not the siRNA selection rule.

siDirect seed Tm is an unmodified RNA/RNA nearest-neighbor rule, distinct from ASO Tm. Preserve its formula/salt/concentration and both-strand seed definition;21.5°C is a method-specific reference threshold, not automatically a hard user constraint. Never mix it with chemically modified duplex Tm. Toxicity, if requested and applicable, is additional ranking evidence; missing toxicity does not veto recommendations.

Full-target ViennaRNA and RNA-FM where length-supported; each final candidate gets exactly one final local record from each, unique1-based candidate_idx and transcript coordinates. For long targets predict RNA-FM on ±300nt context≤1022nt, then slice to ±100nt. Intermediate predictions do not carry candidate_idx. Retain source hashes and boundary-pair removal metadata. Reactivity is a companion2A3/DMS track, not dot-bracket. Save complete CSV, target FASTA, pool, strand-labelled duplex/profile PNGs, position/comparison figures and raw evidence.

`scripts/rna_research.py` supplies generation, duplex direction/QC, pairing-aware slices, replay comparison and artifact checks. Its default `portable_sirna_rules_v1` is transparent sequence-priority sampling, not the old report's arbitrary learned ranking. Replay must supply the frozen original pool and selection contract, compare recomputed measurements and disclose incompatible ranking components. Annotation-derived intervals must come from the bundled provenance gate; do not invent coordinates from memory.

For plain-language task examples and editable settings, read [natural-language requests](references/natural-language-examples.md). Interpret the request and build tool arguments internally; do not ask the researcher to write a payload when the scientific inputs are already clear.

For a new Interactive study, also read [Interactive evidence extensions](references/interactive-extensions.md). These are additive evidence requirements within tool availability and the agreed budget; historical Replay remains pinned to its original template.
