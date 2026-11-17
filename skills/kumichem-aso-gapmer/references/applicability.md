# Model, chemistry and search boundaries

- This skill targets RNase H gapmer knockdown. Steric-blocking/PMO/splice-switching require another workflow; MMSplice variant effects do not measure ASO-induced exon skipping.
- Chemical strings supported by a function are not evidence of training coverage. Retrieve model evidence and compare length, sugar/backbone, delivery and dose before interpreting activity.
- MOE 5–10–5 PS is a proposed default, LNA overrides it when requested. Dose and delivery remain unset until coverage and user context are reconciled.
- Activity/toxicity are advisory ranking evidence. Unknown toxicity and modest validation R² do not justify an absolute safety threshold or automatic rejection.
- RNAFM length/context limitations and reference versions come from tool schema/evidence; missing full-length support must be disclosed and windows mapped to the pinned target.
- Current known search references are human GENCODE mature/pre-mRNA. Discover deployed metadata; do not call them RefSeq or all genome DNA. Only annotated/reference-covered sequence is searched. Alternate assembly, unannotated transcripts and personal variation may be absent.
- Mature and pre-mRNA overlap: do not claim that summing counts deduplicates genes, isoforms or genomic sites. Intended isoforms differ from other candidates; other transcript hits are not comparisons against the candidate list.
- Unknown N in an alignment is reference uncertainty. Request bounded detail when needed, retain a distinct uncertainty status, exclude that evidence from a cleared recommendation and continue reporting the rest.
- Do not label a ≤3 edit search as proof that ≥4 edits cannot bind. Mismatch/bulge positions, RNase H gap and biological context matter. Secondary detail review is optional and explicitly budgeted.
- Existing activity inference may execute outside Tokyo. Local host memory is local, but necessary scientific inputs reach GCP inference; the SaaS retention policy is not zero cloud processing.

- Automated opaque chemistry suggestion is disabled in the first SaaS release because its upstream output cap is not a computation cap. Host-proposed bounded chemical variants remain supported through fresh activity and toxicity batch evaluations.

- The deployed GENCODE reference canonical gene identifier is `Ensembl:ENSG…` with the numeric gene version removed. Bare Ensembl IDs must be normalized by the API; inspect the echoed exclusion list. A RefSeq NM/NR accession alone does not exclude GENCODE transcript IDs. When excluding only specified isoforms, use the exact versioned ENST identifiers supplied by the selected reference, not an invented cross-reference. Zero intended hits for an otherwise valid target-complementary candidate is a reconciliation signal, not proof of specificity.
