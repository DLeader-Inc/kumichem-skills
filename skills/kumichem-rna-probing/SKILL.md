---
name: kumichem-rna-probing
description: Process supplied experimental SHAPE or DMS FASTQ reads with hosted ShapeMapper or SEISMIC-RNA, including controls, coverage checks and resumable result downloads. Not sequence-only reactivity prediction.
license: MIT
---

Official KumiChem API: `https://api.kumichem.ai/api`. Sign in through Auth0 to obtain a personal API key. Legacy Firebase credentials are not automatically migrated; keep accepted tasks bound to their original endpoint and journal. Use it for new connections when no endpoint is specified. Preserve explicit endpoint settings and accepted-job journals; do not rewrite ongoing runs. API keys remain private and configurable.

The host owns planning, memory and reporting. Use the installed suite's private configuration or environment; never request keys in prompts. Quietly run `python <skill>/scripts/client.py --run <run-directory> prepare` before new work. Respect compatibility pins; finish accepted jobs before releasing the lease with `finish`. Update the whole suite together.

This tool runs native dependencies in Tokyo cloud jobs. The user needs only standard Python locally. Read [execution and examples](references/execution.md) before uploading. Discover `rna_probing` availability and schema; do not submit when unavailable. Ask for the reference, reagent, library preparation, sample roles and control files if missing. A predicted reactivity array is not experimental sequencing data.

Use ShapeMapper for normalized per-base reactivity with an untreated control. Use SEISMIC for mutation-profile clustering of one modified sample. DMS and SHAPE must be declared correctly. Do not silently combine controls, lower depth requirements, enable paired dovetails, discard reads or treat no usable evidence as a negative biological result. Target sequence must match the library; lower-case primer annotations are preserved for ShapeMapper amplicons.

Upload files through the bundled client and save their hashes and identifiers locally. Prefer one batch for compatible complete sample sets from the same authorized account and research attempt, within the current schema limits. Keep each set's ID, requested seed and reported status separately. Quote the exact batch before submitting. Long jobs use the dedicated scientific endpoint. After interruption, recover with the original operation key and continue polling the accepted job ID.

After completion, use `download-files` to fetch verified artifacts before expiry. Read coverage, normalization and retained-read evidence before interpreting profiles or clusters. A successful process exit alone is insufficient. Report incomplete evidence and pipeline failures explicitly. For a study deliver a readable PDF (or requested Word), relevant profile/quality figures and linked raw evidence; do not paste all files into the model context. Clusters do not establish drug efficacy, and these pipelines do not establish chemically modified RNA folding or calibrated toxicity.
