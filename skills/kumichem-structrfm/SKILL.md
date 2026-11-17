---
name: kumichem-structrfm
description: Extract RNA features or predict secondary structure with released structRFM weights; not potency or toxicity.
license: MIT
---

# structRFM RNA features and secondary structure

Use the official `https://api.kumichem.ai/api` with a personal API key from the Auth0 account. Read keys only from private configuration; do not request secrets in chat. The host agent owns planning and interpretation; no local model weights or scientific packages are required.

Discover `structrfm` and its current schema, availability, model evidence and quote before submitting. An absent or unavailable tool is not a successful calculation: report that capability as unpublished and do not substitute invented numbers or an unrelated model. Ask only for scientific inputs not established by the user.

Use up to 512 nt/item and 2048 nt/batch. Embeddings are not accessibility or activity scores. Secondary structure uses an explicit bpRNA1m/RNAStrAlign checkpoint; do not report an MFE that this model does not produce.

Use the bundled standard-library client. Quietly run `prepare` before a new task and `finish` after the task/report review; daily maintenance updates the whole official suite, not individual Skills. Follow [API use and examples](references/api.md). Never add maintenance commands to the user's research query. Preserve active-task leases, explicit endpoints, operation IDs and accepted-job journals. A timeout requires observing the original job, not a new submission.

Default responses are compact summaries. Complete numeric evidence is saved in the local evidence directory by `resume`; read only the arrays or files needed for the user's task. Do not paste entire embeddings, matrices or logs into the report. Explain task-specific outputs and limits, including any missing evidence.
