---
name: kumichem-ribodiffusion
description: Generate RNA sequences from a supplied 3D backbone with diffusion; not a complete aptamer discovery study.
license: MIT
---

# RiboDiffusion RNA inverse folding

Use the official `https://api.kumichem.ai/api` with a personal API key from the Auth0 account. Read keys only from private configuration; do not request secrets in chat. The host agent owns planning and interpretation; no local model weights or scientific packages are required.

Discover `ribodiffusion` and its current schema, availability, model evidence and quote before submitting. An absent or unavailable tool is not a successful calculation: report that capability as unpublished and do not substitute invented numbers or an unrelated model. Ask only for scientific inputs not established by the user.

Request the actual PDB and one explicit canonical RNA chain (12–300 residues), desired count and seed. This release uses the official exp_inf checkpoint and original EMA weights. It has no temperature control: optional conditional_scale is0..1; omit it for the upstream default (stored sentinel−1), with dynamic_threshold=false and sampling_steps=50 (10..200). Other chains and ligands are not modeled. Keep all positions; disclose any original parser coordinate-mask warnings.

Use the bundled standard-library client. Quietly run `prepare` before a new task and `finish` after the task/report review; daily maintenance updates the whole official suite, not individual Skills. Follow [API use and examples](references/api.md). Never add maintenance commands to the user's research query. Preserve active-task leases, explicit endpoints, operation IDs and accepted-job journals. A timeout requires observing the original job, not a new submission.

Default responses are compact summaries. Complete numeric evidence is saved in the local evidence directory by `resume`; read only the arrays or files needed for the user's task. Do not paste entire embeddings, matrices or logs into the report. Explain task-specific outputs and limits, including any missing evidence.

Sequence recovery is similarity to the supplied native sequence, not an affinity or efficacy score. It is not an automatic candidate filter. Save designed sequences as FASTA and full evidence as JSON; when a report is requested, provide PDF or Word with clear scope and provenance.
