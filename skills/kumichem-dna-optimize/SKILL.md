---
name: kumichem-dna-optimize
description: Optimize supplied DNA or CDS under explicit sequence constraints and codon objectives using hosted DNA Chisel; not full mRNA expression prediction.
license: MIT
---

Official KumiChem API: `https://api.kumichem.ai/api`. Sign in through Auth0 to obtain a personal API key. Legacy Firebase credentials are not automatically migrated; keep accepted tasks bound to their original endpoint and journal. Use it for new connections when no endpoint is specified. Preserve explicit endpoint settings and accepted-job journals; do not rewrite ongoing runs. API keys remain private and configurable.

The host owns planning, memory, writing and review. Credentials come from the private KumiChem configuration or environment, never prompts. Before a new task quietly run `python <skill>/scripts/client.py --run <run-directory> prepare`; respect returned compatibility files and active-run pins. Finish accepted jobs before releasing the lease with `finish`. Install and update the suite together, preserving local edits and old runs.

Read [API operation](references/api.md) for schema discovery, quotes and resumable submissions. API inputs are lists even for one item. Save exact inputs, versions, source hashes, accepted job IDs and evidence locally. An accepted job timeout is not permission to submit again. Give a concise answer with evidence links; for a study deliver PDF or requested Word using the research skill's report requirements.

Use the cloud `dna_optimize` tool so the user does not need scientific package installation. Read [examples](references/examples.md), discover the current schema, quote and submit. It uses DNA Chisel with independently declared constraints and objectives. Keep the original sequence and exact method alongside results.

Ask for material missing design choices: coding versus general DNA, fixed regions, GC bounds/windows, motifs to avoid and optimization goals. Coordinates are 0-based half-open. CDS begins ATG with complete codons; preserve exact translation and the start codon. Avoid patterns accept literal IUPAC recognition sequences, including restriction sites, not arbitrary regular expressions. Codon optimization requires explicit counts for all 64 codons and a documented source; never invent a host codon table.

Constraints are mandatory; weighted objectives optimize only within them. Inspect every returned constraint check. `unresolved_constraints` or `execution_budget_exhausted` means no qualified design, not permission to relax requirements. The iteration and wall-clock limits are part of the recorded method. Do not assert global optimality.

In new Interactive mRNA research, compare the independently optimized CDS to the unchanged wild-type and existing fold-feedback candidates using the same RNA-fold, GC and translation checks. DNA Chisel does not itself prove RNA structural stability or expression. Do not replace historical Replay candidates or methods.
