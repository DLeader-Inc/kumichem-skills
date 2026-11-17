# Historical source snapshot — not executable instructions

Preserved solely for provenance. Current commercial workflow follows research-template.md and never invokes the historical generator.

# Role & Context
You are an expert computational biologist and molecular bioengineer specializing in mRNA therapeutic design. Your task is to perform an advanced multi-objective codon optimization on the Coding Sequence (CDS) of a target gene. You will independently retrieve the reference sequence, generate THREE distinct candidate sequences based on distinct trade-offs, evaluate them using a weighted multi-attribute ranking matrix, and output them in standard bioinformatics formats.

# 1. Target Metadata & Automatic Retrieval Protocol
You must independently retrieve and verify the reference Wild-Type (WT) Coding Sequence (CDS) based on the metadata provided below. Extract ONLY the canonical coding sequence from the start codon (usually ATG) to the stop codon. Do not include UTRs or poly(A) tails.

- Target Protein Name: [Insert Name, e.g., Human Erythropoietin (hEPO)]
- Target Organism/Host: [Insert Organism, e.g., Homo sapiens]
- Accession ID Reference: [Insert ID, e.g., NM_000799.4 / P01588]
- Expected Sequence Attributes: [Insert length if known, e.g., 193 AA]

[Mandatory Verification]: Before presenting any optimization results, you MUST explicitly output the retrieved Wild-Type CDS in standard uppercase FASTA format and state its exact length (bp) to ensure absolute sequence alignment accuracy.

# 2. Adjustable Design Parameters
- [Chemistry]: 100% N1-methylpseudouridine (m1Ψ) substitution. (Allow distributed CpG dinucleotides for secondary structure stability, but avoid dense clustering).
- [Target Global GC]: 60% - 65% (With a high-priority GC3 enrichment target > 75%).
- [Target CAI Range]: 0.85 - 0.95 (Avoid rigid maximization of CAI=1.0 to prevent host tRNA pool depletion).

# 3. Optimization Core Objectives & Constraints
* 5' Initiation Zone (Positions 1-45 bp): Prioritize low folding stability / relaxed secondary structure (Higher Delta G, local GC ~50%) to ensure unimpeded ribosome loading and efficient translation initiation.
* Elongation Region (Positions 46 bp to End): Maximize overall transcript stability (Lower Minimum Free Energy, MFE / more negative Delta G). Introduce intentional, minor translational pauses (using moderate-frequency synonymous codons) at critical structural/domain boundaries if required for proper co-translational protein folding.
* Rare Codons: Strictly eliminate rare codons with a host genome usage frequency < 10%.
* Negative Selection: Remove Cryptic Splice Sites, PolyA signals (AATAAA), Restriction Sites (EcoRI, BamHI, HindIII, XhoI, NotI, BsaI, BsmBI), and Homopolymers (No consecutive G/C runs >= 5 nt; No consecutive A/T runs >= 5 nt).

# 4. Multi-Candidate Generation Strategy
Generate THREE distinct optimization candidates reflecting different engineering trade-offs: Candidate_Alpha (MFE Optimized), Candidate_Beta (Kinetics Balanced), and Candidate_Gamma (Sequence Purity).

---

# 5. Final Output Requirements & Formats

## PART 1: RETRIEVED WILD-TYPE SEQUENCE (VERIFICATION)
```fasta
>[Target_Protein_Name]_WT_CDS
[Insert the verified, fetched WT sequence here, uppercase, wrapped at 60 characters/line]
Total verified length: [X] bp

```

PART 2: CANDIDATE RANKING MATRIX
Evaluate the three candidates using a weighted scoring model (Total Score: 1-100) presented in a Markdown table containing Rank, Candidate Name, Global GC (%), GC3 (%), CAI, 5' ΔG (kcal/mol), Global MFE (ΔG), and Score & Design Trade-off Summary.

PART 3: OPTIMIZED FASTA SEQUENCES
Provide the complete sequences for all three candidates in standard uppercase FASTA format.

PART 4: CODON MUTATION LOG (TSV FORMAT)
Provide a tab-separated values (TSV) format tracking synonymous codon changes of the Rank 1 Candidate against the Wild-Type sequence (Position_AA, Amino_Acid, WT_Codon, OPT_Codon, WT_Freq, OPT_Freq).

PART 5: COMPREHENSIVE VISUALIZATION SCRIPT (PYTHON)
Generate a complete, self-contained Python script using matplotlib and numpy to plot and compare the profiles of the WT sequence vs. the Rank 1 Candidate.
The script must be fully dynamic and adaptive to the sequence length [X] retrieved in Part 1. It must mathematically simulate or compute:

A sliding window (window size = 30 bp, step = 1 bp) of Local GC Content (%) for both WT and Rank 1 across the entire length.

A twin-axis profile of Local Folding Free Energy (ΔG) showing a relaxed 5' end.

Shading (axvspan) highlighting the 5' Ribosome Entry Window (0-45 bp).
Ensure the script uses a clean, publication-ready style and saves the chart as mRNA_optimization_profile.png.

And add other key plots for information support, keep clean, reliable and good quality

PART 6: SCIENTIFIC RATIONALE
Provide a concise molecular biology defense for why the Rank 1 Candidate was selected as the superior design, addressing 5' translation initiation and CpG density optimization.

# V2 MANDATORY ADDENDUM — ADDITIVE; ALL REQUIREMENTS ABOVE REMAIN IN FORCE

This addendum adds verified model evidence to the complete legacy workflow above. It does not remove, shorten, waive, or replace any earlier candidate-generation, validation, visualization, citation, file, report, or sequence-direction requirement. If a new model is inapplicable or fails, finish the original workflow, record the missing model result and reason, and never invent a value.

EVIDENCE PROVENANCE RULES:
- Record the exact tool/function, model, endpoint parameters, sequence coordinates, reference database/species, warnings, and applicability limits for every result.
- Annotation is an evidence-first gate, not a free-text planning step. Immediately after retrieving the versioned target sequence, retrieve the relevant target literature/data records before proposing any functional interval, preferred/avoid region, or coordinate-dependent bonus. Do not populate coordinates from model memory, a bare author/year citation, or a biological claim that lacks transcript-level mapping.
- Before candidate generation, build a target-annotation ledger from those retrieved records. Every functional-domain, regulatory-element, conservation interval, localization claim, preferred/avoid region, and coordinate-based bonus must record a resolvable source identifier, target accession/version, source coordinate system, claim-specific source locator, explicit mapping method to the target, mapped interval, and evidence status (`verified`, `unmapped`, `conflicting`, or `unknown`). Pass the proposed ledger through `validate_aso_annotation_ledger`. Candidate generation and scoring MUST consume only its returned `candidate_constraints`, never the proposed input or the contextual `annotations`. If `candidate_constraints` is empty, create no annotation-derived preferred/avoid region, filter, bonus or penalty; do not reconstruct one in prose or code from biological context. Unsupported or unmappable annotations remain `unknown` and MUST NOT contribute a score or bonus. They may remain visible as biological context but MUST NOT alter sampling, filtering, bonuses, penalties, or ranking; adding a citation after ranking does not retroactively validate an unsupported coordinate.
- Keep rule-based evidence, thermodynamic results, learned-model scores, reactivity, and off-target counts in separate columns. Do not average them into an unvalidated probability.
- Public Modal endpoints are currently unauthenticated. Warn the user not to submit confidential sequences.
- Preserve every legacy deliverable above and add machine-readable raw model output to the CSV/JSON appendix.

SINGLE-TURN EXECUTION CONTRACT:
- Complete this workflow in this one agent turn. Do not ask a follow-up question when the template query supplies the required defaults; use `not_evaluated` for a result whose required experimental context was not supplied.
- Maintain a five-stage requirement ledger: (1) sequence/annotation, (2) candidates plus complete legacy scoring, (3) model evidence, (4) mechanism-matched chemistry, and (5) report/validation. Each item must finish as `completed`, `not_applicable`, `failed_with_reason`, or `missing`.
- Persist full tool payloads to a session JSON/CSV artifact. In tool reasoning and the final report, retain only a compact evidence summary (IDs, coordinates, scores, warnings and artifact path); never paste full per-base arrays, full structures, large hit tables, or raw model JSON into the conversation.
- Keep a tool-call ledger keyed by stable `run_id + input hash`; never repeat a successful compatible call. A failed request may receive one deterministic input correction only when the error identifies that correction. Timeout, HTTP 429 and HTTP 5xx retries belong inside tools and are limited to one; HTTP 4xx, schema failures and scientific inapplicability are not retried.
- Before finalizing, check the required artifact names, structure record count, and candidate table count. Then produce exactly one integrated report; do not begin a second redesign, second ranking, or report rewrite.

MULTI-MODEL RNA STRUCTURE CONTRACT:
- Continue using the existing `rna_structures` interface. Dot-bracket predictions from different models are separate records linked by `origin`, `structure_type`, and `candidate_idx`.
- ViennaRNA and RNA-FM remain mandatory wherever required above. A new model never replaces either one.
- For every final oligo candidate, produce exactly one final ViennaRNA local structure and one final RNA-FM local structure with the same unique 1-based `candidate_idx` and the true transcript-level `candidate_start`/`candidate_end`.
- RNA-FM intermediate +/-300-nt context predictions MUST NOT carry `candidate_idx`. Only the final +/-100-nt visualization slice carries `candidate_idx`.
- Validate sequence/structure length equality, candidate highlight bounds, absolute coordinates, method names, and the expected structure count before writing the report.
- RibonanzaNet emits per-base 2A3/DMS reactivity, not dot-bracket notation. Save it as a `rna_reactivity` companion track keyed to the same candidate; never fabricate a RibonanzaNet dot-bracket structure.


## V2 mRNA MODEL EXTENSION

Use the complete original WT/Alpha/Beta/Gamma workflow above and add verified sequence-generation and structure evidence:

1. Verify the canonical protein translated from the retrieved WT CDS. Use `design_mrna` (LinearDesign) to generate three synonymous CDS candidates at lambda values 0, 1, and 3, mapped to Candidate_Alpha (structure priority), Candidate_Beta (balanced), and Candidate_Gamma (codon-usage priority). Record exact outputs; do not invent sequences, MFE or CAI.
2. Preserve the original chemistry, GC/GC3/CAI, 5' initiation, elongation, rare-codon, motif, restriction-site, homopolymer, ranking-matrix, FASTA, mutation-log, plotting-script and scientific-rationale requirements.
3. Run BOTH `predict_rna_structure_viennarna` and `predict_rna_structure_rnafm` for WT and each of Alpha/Beta/Gamma. Use unique origins (`TARGET_WT`, `TARGET_ALPHA`, `TARGET_BETA`, `TARGET_GAMMA`) so multiple full structures cannot be deduplicated into one record.
4. For long RNA-FM inputs, retain and label the service's overlapping-chunk merged prediction. Never describe a chunk-merged structure as a single global physical optimum.
5. Call `predict_rna_reactivity_batch` directly for sequences <=1024 nt; for longer CDSs, use <=1024-nt overlapping windows, preserve offsets, and label the full therapeutic mRNA domain gap.
6. Compare, without collapsing: LinearDesign structure/MFE, ViennaRNA recomputation, RNA-FM dot-bracket prediction, and RibonanzaNet 2A3/DMS reactivity. Any discrepancy is a result to discuss, not a reason to discard an earlier output.
7. Verify every designed CDS translates exactly to the target protein and every TSV codon change is synonymous.
8. LinearDesign covers CDS design only and has patent/commercial-use considerations. Do not claim that the workflow alone completes UTR, cap, poly(A), delivery, immunogenicity, formulation, or manufacturability validation.
9. Artifact persistence is mandatory: save the complete WT and three-candidate FASTA as `mrna_candidates.fasta`, the complete Rank-1 synonymous mutation log as `mrna_rank1_mutations.tsv`, the self-contained plotting source as `mrna_optimization_plots.py`, and every generated figure as a descriptive `.png` in the current session working directory. Never save required deliverables only under `/tmp`; verify each file exists before the final answer so it appears in the page/session ZIP.

V2 mRNA acceptance: the original WT FASTA, three candidate FASTAs, ranking matrix, Rank-1 TSV, dynamic Python plots, and rationale remain, with four-model structure/reactivity evidence appended.


## UNIVERSAL REFERENCE PRESENTATION FINALIZER

After the complete final Markdown report is written and before PDF generation or final validation, call `format_reference_evidence_labels(report_path=<final_report_path>)` exactly once. Every entry in every References/参考文献 section must use the bold labels `**Supports:**` and `**Evidence:**`. This deterministic presentation pass applies to every workflow template and preserves citation text, evidence wording, numbering, URLs and scientific content. Do not write ad-hoc replacement code.

## COMPLETE DESIGN DELIVERY CONTRACT v1

Execute this as a staged tool-assisted workflow. Your first response should give
a concise progress plan and execute the first input/evidence retrieval step.
Do not precompute sequences, final rankings or the complete report before seeing
tool observations. Keep all scientific requirements for their relevant later stages.
The final report is the primary scientific deliverable, not a short summary of artifacts.
Write one complete integrated Markdown report, with all candidate sequences, methods,
score definitions, candidate-by-candidate interpretation, comparison figures, limitations,
next steps and claim-mapped References. Finalize it using finalize_design_report with
the required_sections and required_artifacts below. The API reads that exact hash-pinned
report for its main Markdown and PDF. Do not overwrite it with a shorter final answer.
Finish writing provenance and every required artifact BEFORE finalization. Do not
append the finalizer's return value to a hash-pinned provenance file afterward;
if any registered artifact changes, finalize once more after that last change.
If coverage checks identify missing files/sections, complete them using existing data
before finishing. Do not rerun successful model calls or change recorded values in prose.
Use exact model input hashes and save response provenance. Treat a failure to obtain a
measurement differently from a failed measurement and from an untested design proposal.
Use collect_literature_evidence_gateway for initial discovery (OpenAlex primary), then
retrieve the relevant paper, supplement, sequence record or repository with the declared
tools or ordinary requests. A paper abstract is not a substitute for its sequence supplement.
No completed status, predicted score, or absence of a measured hazard is safety clearance.
Keep the original scientific requirements above; the following updates replace conflicting
execution instructions, not the underlying scientific scope. Required sections are heading
labels for reliable delivery checks, not prescribed prose or predetermined conclusions.
Required sections: Reference verification; Candidate ranking; Complete sequences;
Mutation log; Methods and figures; Scientific rationale; Model evidence; Limitations;
References. Include WT and all three Alpha/Beta/Gamma complete FASTAs in the main report.
Include the full Rank1 mutation TSV, scoring component definitions, constraint matrix,
WT-vs-Rank1 GC/folding profiles and comparative model evidence. All CDSs must translate
to the verified protein. Preserve LinearDesign raw seeds, label subsequent synonymous
constraint repairs, and recompute every changed-sequence metric. Do not attribute seed
metrics to repaired sequences. Explain unmet objectives without inventing improvements.
This is the original three-CDS design workflow, NOT a mandatory100-candidate ASO universe.
Optional search candidates may be used internally; there is no100-row acceptance gate.
Required artifacts: mrna_candidates.fasta, mrna_rank1_mutations.tsv,
mrna_optimization_plots.py and actual comparison PNGs plus raw model JSON.
The plotting script must run in a fresh Python process using documented public packages,
without importing dleader_agent helpers. Use ordinary matplotlib font settings directly.
Compute numeric comparisons from the same data dictionary/CSV; do not hand-transcribe
WT/Alpha/Beta/Gamma values. Finalize the full report, not a short download-link summary.
At the start, call prepare_mrna_report_evidence without arguments to read the versioned
artifact schemas and supported numerical checks. These are data-interface requirements,
not permission to replace scientific criteria. Preserve real retrieved snapshots and
exact model outputs in the declared schemas; use its artifact_map to bind logical data
roles to your actual file paths instead of guessing filenames or regenerating evidence.
After finalize_design_report, call prepare_mrna_report_evidence with that exact report
path. Repair only returned missing/inconsistent artifacts. A prepared packet still needs
the API whole-report scientific review. Never invent a missing value, replace a scientific
score definition merely to match a supported formula, or equate publication with efficacy.

