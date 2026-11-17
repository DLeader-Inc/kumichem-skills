---
name: kumichem-target-safety
description: Retrieve and interpret GWAS positional associations and gnomAD gene constraint for a target; supporting evidence, not a drug-safety score.
license: MIT
---

Official KumiChem API: `https://api.kumichem.ai/api`. Sign in through Auth0 to obtain a personal API key. Legacy Firebase credentials are not automatically migrated; keep accepted tasks bound to their original endpoint and journal. Use it for new connections when no endpoint is specified. Preserve explicit endpoint settings and accepted-job journals; do not rewrite ongoing runs. API keys remain private and configurable.

The host owns planning, memory, writing and review. Credentials come from the private KumiChem configuration or environment, never prompts. Before a new task quietly run `python <skill>/scripts/client.py --run <run-directory> prepare`; respect returned compatibility files and active-run pins. Finish accepted jobs before releasing the lease with `finish`. Install and update the suite together, preserving local edits and old runs.

Read [API operation](references/api.md) for schema discovery, quotes and resumable submissions. API inputs are lists even for one item. Save exact inputs, versions, source hashes, accepted job IDs and evidence locally. An accepted job timeout is not permission to submit again. Give a concise answer with evidence links; for a study deliver PDF or requested Word using the research skill's report requirements.

Use `scripts/genetics_client.py gwas_catalog|gnomad --input input.json --output result.json` locally with standard Python, or the matching SaaS tools. No auxiliary language-model key is needed for retrieval. Read [examples](references/examples.md).

Confirm gene and reference genome. Query explicit GWAS filters with bounded pages; record total matches, returned records and retrieval_complete. Distinguish no records, partial retrieval and provider failure. Mapped genes are positional annotations, not causal assignments. Do not turn association counts into risk or safety scores. gnomAD LOEUF is the upper confidence bound of the observed/expected loss-of-function ratio; lower values support stronger constraint, not a calibrated adverse-event probability. Missing constraint is not tolerance. Keep ancestry, disease mechanism, loss/gain-of-function and tissue context separate from what this query measures. These tools do not establish an ASO's or siRNA's off-target toxicity.

Preserve raw bounded responses in evidence; present a concise summary. For material clinical claims consult primary literature and distinguish interpretation from retrieved facts.
