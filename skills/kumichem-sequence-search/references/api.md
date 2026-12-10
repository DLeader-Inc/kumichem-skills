# Runtime API workflow

For inputs in the same authorized account and research attempt, prefer one quoted batch when the current schema supports it and the shared options match. Follow the advertised batch limits, retain each input's ID and requested seed where supported, and reconcile each returned item status. Keep the original operation key and observe accepted jobs by ID.

The official service endpoint is `https://api.kumichem.ai/api` (hostname root is also accepted by the client). New connections default to this endpoint. Explicit URL arguments, environment settings and existing private configurations take precedence; existing Google URLs and accepted jobs remain valid. Do not change a running task’s endpoint or copy its job journal to another URL.

Requires Python 3.11+ on Linux/macOS (the client uses `fcntl`), an API account/key, and outbound HTTPS. A native Windows shell is not supported by this client; use a compatible Linux environment. No scientific package is required locally.

The host sets `KUMICHEM_API_URL` to the chosen SaaS base URL (with or without `/api`) and either `KUMICHEM_API_KEY_FILE` or `KUMICHEM_API_KEY`. Prefer a private key file with mode 0600 or 0400; the file takes precedence if both are set. Never place a real key in arguments JSON, prompts, reports or this skill folder. Changing these environment variables changes the service/key without editing the skill. HTTPS is required except for loopback-only testing; redirects are refused.

Set `SKILL_DIR` to this installed skill directory and `KUMICHEM_RUN` to a new local project/run directory outside the skill. Use the same directory to resume this run. The examples below are complete CLI invocations once these runtime variables are set. The JSON files are request arguments, not wrappers containing an API key or session ID.

```bash
python3 "$SKILL_DIR/scripts/client.py" --help
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" identity
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" schema sequence_search
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" usage
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote sequence_search "$SKILL_DIR/assets/single-dual-summary.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" session "Individual sequence_search task"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit sequence_search "$SKILL_DIR/assets/single-dual-summary.json" --operation example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-1
```

The quote does not submit inference. Inspect its units, credits, price version and available account balance before paid work. Run only the requested example(s), not every bundled example by default. Copy and edit example JSON in the user's project for real inputs.

`resume` performs one status poll. Repeat at an appropriate interval while accepted/running; avoid tight polling. Completion/partial completion saves `evidence/example-1.json` and its SHA256. Inspect partial and failed item outcomes before interpreting results. Failed/needs-reconciliation states are not successful scientific evidence.

Before a submission the client persists the input hash and stable `Idempotency-Key` in `api_state.json`. After a lost response, resume the **same operation**; do not create a new name to guess whether submission happened. Changed input requires a deliberately new operation. Ambiguous session creation stops for recovery of the existing session ID rather than duplicating sessions. Check account status/credits on 429 or transient errors; do not hammer retries or blindly resubmit. Contact the service operator for unresolved accepted work.

Local state is locked against simultaneous writes and pinned to the API URL. Rotating a key for the same account is supported; using a different account requires a new run directory. Local logs contain HTTP method/path/timing, not authorization headers or bodies. Evidence hashes are checked on later resumes; do not overwrite archived evidence. This does not promise zero server-side retention: task records and result retention follow the selected SaaS deployment policy.

## Simple connection

Use the website's **API & skills → Download private config → Copy setup instructions** flow. The installer checks the connection without submitting scientific work and puts credentials in `~/.config/kumichem/credentials.json` with mode 0600. This client reads that file automatically; no environment exports are required. Do not read or print its secret into the conversation. Use `--config /private/path/credentials.json` (before the command) or `KUMICHEM_CONFIG_FILE` for a different configuration. Explicit API URL/key environment variables remain supported and override default-file values.

The local skill installation is for Codex or Claude Code on macOS/Linux/WSL with Python 3.10+. Restart the host session after installation. Read only the scientific references needed for the user's request.

## Concise results

Tool discovery returns a small index. Read the selected tool's schema/model evidence only when needed. Result retrieval defaults to a concise summary; use `GET /api/jobs/{job_id}/result?view=full` for complete evidence. The client downloads and hashes full evidence once during `resume`, stores it locally, and prints a short summary plus its local file path. Read only the relevant fields from that file for chemistry checks, per-base arrays, alignment details or provenance; do not paste the whole evidence file into the conversation. `resume` reuses the archived evidence on later checks. The website offers a result table and separate summary/full JSON downloads.
