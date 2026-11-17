# Calling the scientific tools and full research template

This Skill already includes `references/research-template.md`. Ask the installed host agent to use `kumichem-aso-gapmer` and read that file for complete ASO research. The host owns the conversation, planning, file reading, scientific tool calls, report and review; no old production Agent is started. A request is not a shell command. API input JSON is a different format from these natural-language agent requests.

The original recorded Codex acceptance request was:

> Design five LNA RNase-H gapmers targeting human MAP4K1; research inhibition target >60%, not guaranteed.

For a new exploratory study, use this editable example (MAP4K1 and LNA can be changed):

> Use $kumichem-aso-gapmer. Read references/research-template.md and perform the complete ASO workflow. Design five exploratory LNA RNase-H gapmers targeting human MAP4K1. Rank activity predictions within their supported assay context; do not impose an absolute inhibition cutoff unless I specify one. Confirm transcript/isoform, LNA pattern, supported dose/delivery, screening counts and credit budget before computing. Produce the local full report, candidate CSV, figures, raw evidence and review/repair record. Explain unmet requirements, preserve exploratory versus qualified status, and record time, accepted jobs, credits and measurable host tokens.

In Claude Code, ask naturally to use the installed `kumichem-aso-gapmer` skill. The downloadable package works with both host layouts; the recorded full study was accepted on Codex, and a full Claude Code host run was deferred.

Full copyable prompts, including one-function requests, are in `assets/agent-queries.json`. Use `kumichem-rna-structure` for supplied-sequence folding, `kumichem-sequence-search` for supplied-sequence complementarity counts, and `kumichem-aso-activity` for supplied designs and experimental context. Do not invoke a full research workflow for an explicitly scoped single-function request.

The recorded study used human MAP4K1 NM_007181.6; 40 initial candidates, 15 dual-library searches, 16 nt LNA 3–10–3 PS, intended gene Ensembl:ENSG00000104814, and edit distance≤3. It produced five exploratory recommendations; the best base-candidate inhibition prediction was58.52%, below the requested60% target. The 200nM/Other activity context was computational replay of training metadata with missing delivery information, not a recommended laboratory protocol. Its49.4minutes included integration failures and recovery, so it is not a clean speed benchmark. The replay prompt in the JSON states those settings explicitly; the general request leaves consequential choices interactive.

These prompts reproduce the workflow scope and deliverable types. Numerical parity additionally requires the same inputs, model/reference versions, settings and selection method. Missing evidence or a supported tool mismatch must be reported rather than invented. Do not assume that the complete current production template is byte-identical to this portable host template.

API/tool identifiers and accepted wire shapes should remain compatible. The installed suite quietly maintains compatible packages during pre-task preparation; copied queries contain only the task. An old integration should keep working through retained compatible calls; incompatible parameter/unit changes require a separately versioned contract. Compatible package instructions/scripts update with backups and the existing credentials; breaking migrations and local edits need a concrete decision. Refer to the existing installer rather than deleting the private configuration.

## All individual functions in the suite

`assets/agent-queries.json` includes editable requests for every scientific tool: ASO activity, sequence search, ViennaRNA and RNA-FM structure, RNAhybrid energy and binding sites, RNA reactivity, oligonucleotide toxicity, RNA transcript retrieval, Ensembl annotation, biomedical literature search, public web search, paper PDFs and supplements. Use the dedicated activity/search/structure Skills where available; the gapmer Skill's API client can call the remaining functions directly without starting a full study. Read the selected live schema and only its relevant references. Examples are inputs to customize, not recommended experimental conditions or evidence of current model applicability.

## Report format

Complete-study requests deliver a PDF by default. Users may ask for editable Word (.docx) or both. Markdown remains a source file. The Skill handles local export and checks using [report-format guidance](report-formats.md); no extra scientific computation is required for conversion. Individual-tool requests keep their normal results unless the user asks for a document.

Complete reports follow [production-style presentation](report-presentation.md): bundled PDF CSS, separate decision figures, exact strand/coordinate profiles, references and visual checks. Read this before making figures; do not wait until export to discover missing inputs.
