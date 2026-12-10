# V3 external-agent client

V3 release preparation: confirm the published endpoint and deployment receipt before use. This client does not configure or replace the current V1/V2 service.

Use `PYTHONPATH=scripts` from the downloaded Skill package, or `PYTHONPATH=clients` from the repository snapshot. The client requires Python 3.9+ and its standard library, an issued customer Skills API key, and the operator's explicitly published V3 HTTPS base ending in `/api`. A model-provider key is not required by the caller. Keep credentials in a private key file; never include them in research prompts or files.

```python
from kumichem_skills_v3 import Client, SubmissionUncertain

# Environment: KUMICHEM_V3_API_URL and KUMICHEM_API_KEY_FILE.
client = Client()
capabilities = client.capabilities()
```

## 1. Atomic tools

The external host selects individual tools and owns scientific composition. Discover the exact schema and applicability before requesting a quote or submitting. Preserve accepted job IDs and the operation key in the host's private research ledger.

When a tool supports batches, group compatible inputs from the same authorized account and research attempt. Read the current schema for the array field, its size limits, and which options apply to the whole request. Follow any additional limit in the tool contract. Start another batch when a shared option differs or a limit is reached. A lone input can be sent as a batch of one where the contract allows it.

Preserve each item's identifier, original input, requested seed where supported, and any returned item status or error. If identifiers are unavailable, keep an ordered input manifest and associate results with inputs only as the tool contract specifies. A successful job status does not establish that every item succeeded. Quote every item in each planned batch and submit those same arguments under one operation key for that batch. Keep separate attempts, accounts, and accepted jobs separate.

```python
schema = client.tool('rna_structure')
# Build arguments with the compatible inputs and shared options from the current schema.
quote = client.quote('rna_structure', arguments)
job = client.submit_tool('rna_structure', arguments, operation_key=operation_key)
state = client.tool_job(job['job_id'])
# Later: client.tool_result(job['job_id'], full=True).
```

After an ambiguous submission, call `recover_tool(operation_key)`. Observe the accepted job; do not create a new key and repeat it simply because a status request timed out.

## 2. Interactive workflow

Read the package’s `execution_contract` before its archival source files. It preserves scientific requirements while replacing legacy installer, update, prepare and network instructions with the explicit V3 client/origin. Do not execute an old client that defaults to another service.

The external host retrieves the complete immutable workflow, interprets its scientific requirements, calls tools independently, and records evidence one step at a time. This mode does not run our hosted author/reviewer loop behind the caller's back.

```python
workflow = client.workflow('aso-gapmer-research')
run = client.start_interactive(workflow_id, revision, inputs,
                               operation_key=operation_key)
# Retain returned run_id and record_version. Step IDs come from the package.
run = client.record_step(run['run_id'], step_id,
    expected_version=run['record_version'], status='completed',
    evidence=[{'kind':'tool_job', 'job_id':job_id}])
```

Use `interactive_run(run_id)` to resume reading the ledger and `recover_interactive(operation_key)` to reconcile initial submission. An optimistic-version conflict requires reading and reconciling the current ledger. A host-reported completed step or report is not independent scientific approval. Not-applicable/failed steps retain explicit reasons; individual model applicability and toxicity endpoint units/directions must remain separate.

Host-generated artifacts and citations may also be recorded, with their provenance:

```python
# actual_sha256 is computed from the host's existing artifact bytes.
evidence = [
    {'kind':'host_artifact', 'uri':'host-artifact:annotation-ledger',
     'sha256':actual_sha256, 'description':'Host-generated annotation ledger'},
    {'kind':'citation', 'uri':source_url, 'description':'Source supporting this step'},
]
```

These references do not upload local artifact bytes, grant the server access to them, or prove a scientific claim independently. The ledger labels host assertions accordingly. For a step update whose response was lost, call `interactive_run(run_id)` and compare the returned step, evidence and record_version against the intended update. Reconcile any concurrent change; do not silently obtain a newer version and overwrite it. A retry with the original expected_version may conflict if the earlier update was committed.

## 3. Hosted Agent Loop

Check `agent_entitlements()` for the current account’s hosted execution grant and limits. Service configuration and account authorization are separate; owned reads/cancellation remain available when new-run access is withdrawn.

Retrieve native hosted templates with `agent_templates()`. These IDs and prompt hashes come from the published Chat templates, independently from Interactive workflow package hashes. To use a template explicitly, retain both fields from the selected catalogue record.

```python
templates = client.agent_templates()
accepted = client.start_agent_run(query, operation_key=operation_key,
    template_id=selected['template_id'],
    template_sha256=selected['prompt_sha256'])
execution_id = accepted['execution_id']
# Save accepted.session_id, execution_id and operation_key before observing.
plan = client.agent_plan(execution_id)
events = client.agent_events(execution_id)
state = client.wait_agent(execution_id, timeout=1800)
result = client.agent_result(execution_id)
```

Without a pinned ID, `template_mode="auto"` requests semantic matching against the current native catalogue using the configured agent model. Weak keyword overlap is not sufficient evidence to attach a workflow; unavailable classification is surfaced rather than silently attaching an unrelated template. For a focused custom task, `template_mode="none"` explicitly skips template augmentation while retaining the complete hosted execution/review/report machinery. It cannot be combined with a pinned template ID/hash. Omitting this client argument keeps the server default `auto`.

The hosted service executes the original Chat loop on Cloud Run Jobs, with its real validators, review/repair strategy and normal MongoDB/S3 persistence. A completed execution may still require scientific revision. Read native result validation and repair provenance separately; absent historical values remain unknown. Do not infer success from a report file or a completed checklist.

`wait_agent` returns the terminal execution state, including failure/cancellation, without manufacturing a scientific PASS. `ObservationTimeout` retains `run_id`; resume with `agent_run` or `wait_agent` on that same execution ID. After ambiguous initial submission use `recover_agent(operation_key)`. After ambiguous continuation use `recover_agent(operation_key, session_id=the_existing_session)`.

Switching from Interactive to hosted starts an independent hosted run. Its ledger and local files are not imported automatically: include the selected candidates, evidence summary and requested scope explicitly in the hosted query. A hosted session ID and an Interactive run ID are different resources.

Explicit follow-up uses `continue_agent(session_id, query, operation_key=new_turn_key)`. Cancelling uses `cancel_agent(execution_id)`. These are mutations chosen for the actual user request, not automatic consequences of a local timeout. `agent_artifacts` and `agent_structures` return the original evidence for the owned execution/turn. Hosted model usage/cost, when present, is distinct from atomic-tool credits; do not convert between them without an advertised price policy.

## Artifact downloads

Use only actual URLs returned by authorized results. The client never constructs links from a local path or S3 key. Credentials attach only to the configured API origin and `/api/` path; external presigned URLs receive no bearer, and redirects are refused. Download into an explicit new file in a private directory.

```python
receipt = client.download_artifact(advertised_file, private_directory / 'report.pdf')
```

The returned digest records downloaded bytes. `source_sha256_verified` is true only when the service advertised a checksum and those bytes matched it. A computed digest alone does not prove source integrity or scientific correctness. Downloading an existing file refuses to overwrite it; oversize, bad checksum, or mismatched-size downloads leave no partial output.

## Error semantics

`SubmissionUncertain` retains the submitted operation key after transport errors, invalid submission JSON or HTTP 5xx; it never automatically retries. `APIError` reports a sanitized status without exposing scientific payloads, signed URLs or credentials. An observation failure is distinct from a failed remote study. Hosted continuation creates a new turn; observe/recover never submits one. Events use the advertised polling interface, without an invented SSE replay cursor.
