# Tasks for your agent

Install the suite first, then ask for the task. Values below are examples; replace
them with your real inputs. Your agent should discover current schemas and build
the payload without asking you to hand-write JSON.

| Capability | Example request |
|---|---|
| ASO activity | Compare my supplied 16-nt LNA 3–10–3 PS gapmers at a model-supported dose and delivery context. Do not raise the dose to meet an inhibition target. |
| RNA structure | Fold GGGAAACCC, save the actual structure and identify the method. |
| Sequence search | Search my supplied 20-nt ASOs in mature and precursor human RNA at edit distance ≤3, count-only. Confirm intended-target exclusions. |
| Short seed search | Extract the specified 7-nt seed from my guide and search its complement with zero edits. |
| siRNA candidates | Generate siDirect rule-based candidates from my versioned transcript and explain the rule evidence. |
| mRNA CDS optimize | Optimize my complete CDS synonymously using my cited codon counts and real folding feedback; preserve protein, start and stop. |
| Oligo design | Check length, GC, homopolymers and chemistry notation for my supplied oligos. Label the Tm algorithm and its limits. |
| Target safety | Retrieve GWAS positional associations and gnomAD constraint for TTR; distinguish association from a causal or safety claim. |
| DNA optimize | Optimize my CDS under the explicit GC and forbidden-motif constraints while preserving its translation. |
| RNA probing | Process my SHAPE/DMS experimental FASTQ files with the specified controls and report coverage and failed QC. |
| Orthrus | Compute a representation of my complete mature mRNA with the released checkpoint and report its input identity. |
| NA-MPNN | Generate sequences conditioned on my supplied nucleic-acid structure, respecting current chain/length limits. |
| structRFM | Extract RNA features or secondary-structure predictions for my sequences; identify the selected output. |
| RiboDiffusion | Generate RNA sequences from my supplied 3D backbone using the supported sampling settings. |
| mRNABERT | Compute embeddings for my supplied UTR/CDS input and record the tokenization boundaries. |
| DERNA | Design synonymous RNA for my protein using the declared MFE/CAI objective. |
| RhoDesign | Generate RNA inverse-folding candidates from my supplied 3D structure and save complete sequences. |
| ClinASO evidence | Add supported RNase H preference and mapped SNP/ortholog evidence to my supplied gapmers. |
| Hosted Agent | Discover my account's hosted-research entitlement, available templates and quote policy before submitting a study. |

## Complete research templates — noncommercial license

For noncommercial research, or with a separate commercial template grant:

* ASO: Use the complete interactive ASO Skill to design human MAP4K1 LNA gapmers.
  Confirm transcript/isoforms, chemistry, supported model context, candidate counts
  and budget together. Save evidence and deliver a PDF with reviewed findings.
* siRNA: Use the complete interactive siRNA Skill for human TTR. Confirm the
  transcript, guide lengths, seed analysis and budget, then write the integrated
  report with candidate evidence and limitations.
* mRNA: Use the complete interactive mRNA Skill for hEPO with my supplied/cited
  protein and codon-count reference, without LinearDesign. Preserve complete WT
  and candidate sequences and distinguish modified-base requests from supported
  unmodified-RNA calculations.

For replay, identify the original inputs and frozen method. A retired model or
changed optimizer must be disclosed as a method difference. Resume an accepted
job by its operation/job ID rather than re-submitting after a timeout.

Detailed model-specific JSON examples and full instructions are inside each
Skill's assets/ and references/ directories. Scientific parameters are editable;
their support must be checked against the live schema and model evidence.
