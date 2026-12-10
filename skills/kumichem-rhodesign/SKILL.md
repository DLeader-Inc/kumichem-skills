---
name: kumichem-rhodesign
description: Design RNA sequences conditioned on a supplied RNA 3D structure; not de novo affinity prediction.
license: MIT
---

# RhoDesign RNA inverse folding

Use the official `https://api.kumichem.ai/api` with a personal API key from the Auth0 account. Read keys only from private configuration; do not request secrets in chat. The host agent owns planning and interpretation; no local model weights or scientific packages are required.

Discover `rhodesign` and its current schema, availability, model evidence and quote before submitting. An absent or unavailable tool is not a successful calculation: report that capability as unpublished and do not substitute invented numbers or an unrelated model. Ask only for scientific inputs not established by the user.

Request the actual PDB and one explicit canonical RNA chain (12–300 residues), desired count and seed. This release uses the official no-2D checkpoint; it does not accept a secondary-structure contact map. Temperature (default1.0) controls autoregressive sampling. The coordinate atoms are C4-prime/C1-prime/N1/C2/C5-prime/O5-prime/P. Only the first residue may omit P: the original model mask handles this absent terminal phosphate without fabricated coordinates; all other required atoms and every sequence position must remain. Other chains and ligands are not modeled. Keep all positions; reject unsupported input rather than truncate.

Use the bundled standard-library client. Quietly run `prepare` before a new task and `finish` after the task/report review; daily maintenance updates the whole official suite, not individual Skills. Follow [API use and examples](references/api.md). Never add maintenance commands to the user's research query. Preserve active-task leases, explicit endpoints, operation IDs and accepted-job journals. A timeout requires observing the original job, not a new submission.

Default responses are compact summaries. Complete numeric evidence is saved in the local evidence directory by `resume`; read only the arrays or files needed for the user's task. Do not paste entire embeddings, matrices or logs into the report. Explain task-specific outputs and limits, including any missing evidence.

Sequence recovery is similarity to the supplied native sequence, not an affinity or efficacy score. It is not an automatic candidate filter. Save designed sequences as FASTA and full evidence as JSON; when a report is requested, provide PDF or Word with clear scope and provenance.
