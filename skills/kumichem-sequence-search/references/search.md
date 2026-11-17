# Count modes

For ordinary screening/count requests, explicitly send `count_mode: "indexed"`, `summary_only: true`. This is the new UI/Skill default. Omitted-mode API requests also use indexed counts. Do not change the meaning of an old study's stored count.

Version 2 indexed mode uses the complete streaming interval verifier, including intended exclusions, observed-distance bins, N assessment and pre-mRNA boundaries. Its count unit is `distinct_reference_start_end_strand_alignment_intervals`, the same as exact mode. Count-only output avoids returning alignment records; it does not skip verification. Historical `indexed_start_count_v1` raw-start results are retained only as historical evidence and must not be relabelled.

Replay also uses count-only: `count_mode: "exact", summary_only: true`. Only when the user explicitly requests detailed alignments send `count_mode: "exact"`, `summary_only: false` and `detail_limit: 20` (editable 1–100). The function bounds details before response serialization while counting all intervals. Exact mode never requires unlimited alignment output. Version 2 indexed and exact share verified interval counts under identical conditions. Indexed omits alignment records but retains interval verification. Historical version 1 indexed_start_count_v1 counted starts and must not be compared as the same unit.

# Search arguments and result semantics

Use `sequence_search` with `items: [{id, sequence}]`, `databases`, `max_errors`, `summary_only`, optional `detail_limit`, `intended_gene_ids` and `intended_accessions`. A batch contains 1–100 unique items, with IDs of 1–80 letters/digits/underscore/hyphen. Discover live sequence bounds: older schemas accept 10–100 A/C/G/T/U bases; a short-exact-capable schema accepts 6–100, with 6–9 nt allowed only at explicit `max_errors=0`. It normalizes sequence spelling as appropriate for the reference.

References are `hs_gencode_mature` and `hs_gencode_premrna`, individually or together. The audited release is GENCODE49/GRCh38 primary assembly. Use returned `reference_manifest` release, checksums and exclusions as authoritative for the actual run. This is annotated transcript/precursor complementarity search, not an unrestricted all-genomic-DNA search. Mature RNA contains spliced transcripts; pre-mRNA uses gene-span sequence storage with mandatory transcript-boundary filtering. Coverage is not every alternative locus, patch, unannotated transcript or individual variant.

## Radius and counts

`max_errors` is an integer 0–4 (default 3): one Levenshtein edit budget covering substitutions plus inserted bases plus deleted bases. A substitution and a two-base gap consume 3 edits together; “three mismatches plus three gaps” is not this contract. The SaaS route does not expose independently configurable gap/mismatch budgets or a percent-identity threshold.

`summary_only: true` is the default. `false` requests bounded detail alignments with `detail_limit`1–100 (default 20); complete counts are still needed separately from any truncated details. Smaller response size does not mean less reference search or a fixed fast runtime. For 6–9 nt inputs no nonzero radius is allowed; longer short oligos with a broad radius can still yield very large counts. Quote units are query count × selected database count.

In a valid `count_summary`, preserve `aggregation_complete`, `count_unit`, `alignment_counts_by_distance`, `unintended_gene_count`, unknown/ambiguous-reference counts and intended exclusions. The audited count unit is distinct reference/start/end/strand alignment intervals. It is not unique transcripts, unique loci or confirmed biological events. Distances are disjoint bins. Nearby alignment endpoints, isoforms and references may produce several intervals for a biological site.

Keep `unintended_complementary`, `intended_complementary` and `same_orientation` separate. Do not call same-orientation matches antisense binding. Gene-level summaries and interval counts answer different questions. Do not sum mature and precursor counts as unique genes/sites.

## Intended-target exclusions

`intended_gene_ids` accepts human ENSG identifiers and canonicalizes bare/versioned forms to **`Ensembl:ENSG###########` without a version**. For MAP4K1 this is `Ensembl:ENSG00000104814`. This declaration reclassifies all matched reference records belonging to that gene as intended. It does not establish that one ASO covers all the gene's isoforms, and it can mask biologically undesired isoforms if the user only intended one.

`intended_accessions` are **exact stored reference identities**, with no RefSeq-to-Ensembl mapping:

- Mature-reference IDs are versioned ENST transcript accessions from the deployed GENCODE FASTA.
- Precursor-reference IDs are versioned ENSG gene accessions followed by `:premrna`.
- A RefSeq `NM_...` or `NR_...` design accession is not interchangeable with either. Do not invent an ENST version or copy an unrelated accession just to obtain zero intended counts.

For isoform-specific intent, obtain the exact mapping from real reference evidence before adding accessions. A broad gene exclusion is a different choice; ask rather than silently broadening it. If no mapping is yet available, perform explicitly unfiltered exploratory counting and label the result accordingly. Empty exclusion arrays are legitimate, but then “unintended” includes any actual target hits and cannot be interpreted as a non-target-only result.

Before a large targeted panel, verify expected intended mature matches with one known exon-contained candidate. Reuse that planned query rather than automatically duplicating it. An absent expected mature hit points to sequence, mapping or reference-coverage uncertainty. Precursor exact absence can reflect an exon junction and is not a universal failure.

## Uncertainty and biological interpretation

Unknown reference bases (`N`) remain uncertain alignment evidence; they are not exact matches, even against query N (this route rejects query N). Preserve ambiguous-reference counts, failed searches and incomplete aggregation. Do not turn them into zero hits, stop report writing merely because they exist, or claim the candidate is cleared. Potential complementarity is not measured off-target knockdown, and count-only output cannot identify particular affected genes without detail evidence. Exact non-intended complementarity is a material concern to disclose, not a universal automatic rejection rule supplied by this tool.

[provenance.json](provenance.json) pins the audited source snapshot. Runtime result manifests take precedence for the deployed reference version.

## Discover gene choices without inference

The authenticated read-only endpoint `/api/reference/genes?q=MAP4K1` exposes gene choices for the reference picker. It does not run a sequence search, certify transcript isoform mapping, or replace checking intended hits. Inspect its returned identifiers/labels instead of deriving an accession from a gene symbol. From the runtime setup in `api.md`, the included client's Python interface can query it:

```bash
python3 - <<'PY'
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.join(os.environ['SKILL_DIR'], 'scripts'))
from client import Client
client = Client(os.environ['KUMICHEM_RUN'])
query = urllib.parse.urlencode({'q': 'MAP4K1'})
print(json.dumps(client.request('GET', '/reference/genes?' + query), indent=2))
PY
```

This request uses the configured key internally; never print the client key or environment. If the chosen deployment lacks this endpoint, use current reference evidence and exact IDs rather than guessing.

Default output shows one complementary match count per query/library (`off_target_hits` with explicit target exclusions, otherwise `complementary_hits`). Detailed categories remain in the archived full evidence; read them only when needed. A missing count is null, and unknown reference bases trigger a brief warning.

In contract v2, indexed means count-only output with the same verified interval definition as exact. It is not a promise to skip scientific verification or of a particular latency.

## Short exact and canonical seed requests

See [short exact queries](short-exact.md) for schema gating, guide extraction, complete JSON examples, the distinct legacy wrapper parameters, and separate full-guide/seed radii. The canonical 7-nt seed uses explicit `max_errors=0`; `count_mode=exact` alone does not set zero errors. Mature-RNA matches cover the selected whole reference, not only 3′UTRs. Do not add a seed search to an ASO study automatically.
