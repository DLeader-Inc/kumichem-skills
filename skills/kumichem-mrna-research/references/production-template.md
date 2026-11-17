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
The script must be fully dynamic and adaptive to the sequence length [X] retrieved in Part 1. It must compute using real sequence and folding calculations:

A sliding window (window size = 30 bp, step = 1 bp) of Local GC Content (%) for both WT and Rank 1 across the entire length.

A twin-axis profile of Local Folding Free Energy (ΔG) showing a relaxed 5' end.

Shading (axvspan) highlighting the 5' Ribosome Entry Window (0-45 bp).
Ensure the script uses a clean, publication-ready style and saves the chart as mRNA_optimization_profile.png.

And add other key plots for information support, keep clean, reliable and good quality

PART 6: SCIENTIFIC RATIONALE
Provide a concise molecular biology defense for why the Rank 1 Candidate was selected as the superior design, addressing 5' translation initiation and CpG density optimization.


# Independent execution contract

## Independent CDS optimization

Use `kumichem_synonymous_search_v1`, not LinearDesign or the historical `mrna_design` API. Run the bundled `scripts/mrna_optimize.py --input <input.json> --output <new-output.json>` locally, or discover/quote/submit `mrna_optimize` when the configured API exposes it. Both paths run the same implementation and accept batches at the API boundary. Never substitute the historical endpoint when the new endpoint is unavailable. Local execution has no provider credits; host costs remain separate.

Supply a complete versioned `wt_cds` (start and stop included), optional independently verified `protein_sequence`, `codon_counts` for every synonymous codon of every encoded amino acid, and a resolvable `codon_usage_source`. Fractions and CAI weights are calculated from counts within each amino acid. Do not copy a restricted optimizer's bundled table or invent organism weights. See `assets/mrna_optimize.json` for a complete toy example; its uniform counts demonstrate syntax and are NOT a human reference table.

`configuration` supports `seed` (17), `iterations` (120 per profile), `profiles` (structure/balanced/purity), `temperature_c` (37), `gc_bounds` ([60,65]), `gc3_min` (75), `cai_bounds` ([0.85,0.95]), `initiation_nt` (45), `window_nt` (90), `maximum_windows` (4), `maximum_homopolymer` (4), and `rare_fraction_min` (0.1). These are editable defaults. The script validates its explicit work budget and records the actual configuration. Read output `objective_definition` for the exact declared heuristic; profile-specific losses are not a shared ranking score.

The independent greedy multi-start search mutates synonymous codons, preserving the exact protein and original start/stop. It uses real seqfold 0.10.2 RNA folding feedback for the initiation region and sampled windows. Sampled-window mean energy is never global MFE. Final WT and candidate full structures are calculated separately. Record actual local-search convergence, unmet objectives and coincident candidates rather than guaranteeing distinct or successful designs. GC/GC3/CAI, motif and splice-proxy goals are engineering conventions, not calibrated expression or safety predictions.

Install `seqfold==0.10.2` in the host Python environment if missing. Its MIT license is at https://github.com/Lattice-Automation/seqfold/blob/main/LICENSE ; preserve attribution when distributing that dependency. Our own optimizer is independent code; no LinearDesign source, binary, seed output, table or network call is used. This replacement removes that software dependency; it does not establish patent freedom or blanket clearance for other models.

Keep the original complete research deliverables: verified WT and all complete candidate FASTAs, ranking and constraint matrix, synonymous mutation TSV for the selected candidate, real GC/folding profiles, runnable plotting code, figures, scientific rationale, PDF (Word on request), raw evidence and review/repair record. Rank candidates using explicit common study criteria and final metrics, never losses from different profiles. Report all failed/missing conditions. A sequence change invalidates its old predictions.

Unmodified RNA calculations do not predict m1Psi chemistry. Treat the template's m1Psi as a design request, not validated modified-base energies. For commercial studies use only individually cleared optional model dependencies. ViennaRNA has its own commercial-product terms; RNA-FM/RibonanzaNet weights require separate authorization verification. Their absence must not prevent producing candidates and a complete draft with disclosed evidence gaps. Do not silently enable a restricted model to satisfy an old mandatory addendum.

Historical LinearDesign replay cannot be an exact reproduction with this replacement: record `method_changed`, keep the baseline immutable, and offer a comparison under the new method. Do not call LinearDesign even for replay in this version. The frozen historical audit/repair helpers are solely for inspecting old evidence and must not be used to claim a new method reproduces old candidates or scores.
