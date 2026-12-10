---
name: kumichem-skills-v3
description: >-
  Use KumiChem V3 scientific APIs from an external agent: compose atomic tools, follow a host-executed Interactive workflow, or delegate a complete research run to the hosted Agent Loop.
license: MIT
---

Use the bundled standard-library `kumichem_skills_v3` client with the official `https://api.kumichem.ai/api` base. It reads the private Auth0-account configuration or `KUMICHEM_API_KEY_FILE`; explicit endpoint settings remain respected. Do not put the key in a research prompt. Old Firebase keys are not Auth0 credentials; obtain a new key through the Auth0 website rather than silently rebinding an old account or task.

This Skill is installed and updated with the whole KumiChem suite. Before a new task quietly run the bundled `scripts/client.py --run <private-run> prepare`; read any returned updated files before continuing. After the research/report and review are complete run `finish`. Do not rewrite accepted-job origins or put maintenance commands in the user's query.

Discover `client.capabilities()` before selecting an execution form. Respect the user's chosen form; when unspecified, choose based on how much scientific execution they want their own agent to perform:

- **Atomic:** discover tool schemas and applicability. Prefer one quoted batch per tool for compatible inputs within the same account and research attempt. The host owns the research method and interpretation.
- **Interactive:** retrieve a versioned workflow, read its `execution_contract` first, and execute its steps in the host agent, recording evidence in the run ledger. Retained source files preserve scientific requirements; their legacy bootstrap/network instructions are archival and do not override V3 transport. Use the frozen package when resuming; it is not a hidden hosted author loop.
- **Agent Loop:** delegate the research query to our hosted Chat-equivalent loop, including its validators and bounded repairs. Read the hosted template catalogue separately; Interactive workflow revisions are not hosted-template IDs. Use a discovered ID/hash for a known native workflow; otherwise choose automatic matching or explicit `template_mode="none"` for a custom task. Check account eligibility with `agent_entitlements()`; an atomic-tool key alone does not grant hosted execution.

Read [references/api.md](references/api.md) for client setup, examples, observation/recovery, continuation and downloads. Discover exact tool schemas and returned step IDs instead of inventing signatures. Model applicability, toxicity units/directions, scientific judgment and missing evidence remain explicit across forms.

Persist operation keys and returned job/run/session IDs in the host's private research directory. A timeout means observation stopped, not that the remote study failed or was cancelled. Recover an accepted operation and observe the same ID; explicit continuation creates a new turn. Execution completion, host-reported step completion and scientific validation are distinct.

Download only advertised artifact URLs. The client sends no bearer to external signed file URLs and does not infer links from bucket keys/local paths. Model-provider credentials, model weights and the full local Chat runtime are not required by the external caller.
