---
name: kumichem-oligo-design
description: Prepare oligonucleotide QC, candidate windows, chemistry representations, DNA/DNA Tm or seed/contiguous scans; not learned activity or a complete study.
license: MIT
---

Official KumiChem API: `https://api.kumichem.ai/api`. Sign in through Auth0 to obtain a personal API key. Legacy Firebase credentials are not automatically migrated; keep accepted tasks bound to their original endpoint and journal. Use it for new connections when no endpoint is specified. Preserve explicit endpoint settings and accepted-job journals; do not rewrite ongoing runs. API keys remain private and configurable.

The host owns planning, memory, writing and review. Credentials come from the private KumiChem configuration or environment, never prompts. Before a new task quietly run `python <skill>/scripts/client.py --run <run-directory> prepare`; respect returned compatibility files and active-run pins. Finish accepted jobs before releasing the lease with `finish`. Install and update the suite together, preserving local edits and old runs.

Read [API operation](references/api.md) for schema discovery, quotes and resumable submissions. API inputs are lists even for one item. Save exact inputs, versions, source hashes, accepted job IDs and evidence locally. An accepted job timeout is not permission to submit again. Give a concise answer with evidence links; for a study deliver PDF or requested Word using the research skill's report requirements.

Lightweight operations run locally with standard Python: `python <skill>/scripts/sequence_core.py design --input input.json --output result.json`. For supplied FASTA use `scan --input input.json --fasta reference.fa --output result.json`. Read [examples](references/examples.md). Cloud equivalents are `oligo_design` and `complementarity_scan`; discover availability before submitting.

`generate` tiles a supplied target in transcript order and returns antisense candidates. It is enumeration, not ranking or a claim that candidates pass specificity. Respect the user's candidate budget; chemistry plans are representations, not potency predictions. ASO wings and DNA gap must fit the sequence. siRNA input is target-oriented; the generated guide is its reverse complement. Seed coordinates are 1-based inclusive, 6–9 nt with zero edits. Keep overhangs separate from core sugar/backbone arrays. GalNAc planning does not establish delivery or activity-model applicability.

The supplied-reference scan reports maximal exact complementary intervals and transcript counts. It is not the GENCODE edit-distance interval count contract. Defaults return counts only; details require a request. Whole-transcript seed scans are not 3′UTR-only evidence. Exclude intended accessions explicitly; unknown reference bases do not establish clearance. Do not silently replace a frozen Replay search method.

`tm_dna_nn` is SantaLucia DNA/DNA nearest-neighbor Tm with explicit sodium and total strand concentration. Never substitute it for RNA/RNA seed Tm, ASO Wallace screening descriptors or chemically modified gapmer Tm.

Indexed human references are available through `complementarity_scan` with `database: hs_gencode_mature` or `hs_gencode_premrna`, `mode: contiguous`, `minimum_match` at least 10, and no inline references. This counts maximal exact complementary intervals per reference record, not edit-distance hits. For pre-mRNA, transcript boundaries constrain intervals; the record count is not the number of distinct biological isoforms. Preserve the reference release/hash. Use `sequence_search` for indexed 6–9 nt exact seed searches.
