# Quiet suite maintenance

Before a new task, the host calls `scripts/client.py --run <new-run> prepare` as internal housekeeping. No update text belongs in a copied research query. Successful maintenance is not narrated. The helper checks at most daily per workspace/installed-suite fingerprint, installs compatible official updates and missing suite members together, and preserves private credentials, backups and research artifacts. It uses the bundled, manifest-verified installer, never downloads executable updater code at runtime.

Updates happen only before any run is pinned and while no other managed task holds a maintenance lease. Existing runs and recovered jobs use their existing versions. Call `finish` only after the full task, writing and review finish; pending/uncertain jobs prevent release. Interrupted runs remain protected until recovered and finished. There is no always-running daemon, background scientific job, or hidden model call.

After an update, the Python client reloads itself. Read any returned `read_files` before scientific work so the host uses current instructions. Normal task output contains only task progress/results, not routine maintenance. On a transient network failure, keep the installed code and let normal compatibility checks guard submission. An `attention_required` result means a major package/tool contract, scientific-template change or local-edit conflict requires a concrete decision. Preserve custom edits; never automatically pass `--replace`. The helper does not switch models, relax criteria or overwrite active research evidence.

Legacy installations need one suite update to obtain this behavior. New installations include it automatically. Existing read-only `check-updates` and manual installer operations remain available for maintainers.

## Prediction direction

Use each endpoint's returned artifact identity, scale, unit and response direction. Read [endpoint direction contract](prediction-directions.md) for model outputs. LNA neuronal calcium is lower-worse on the audited identity-scale model; MOE/FOB, caspase and ALT are higher-response-worse. Never reuse a universal toxicity direction or compare endpoint numbers as the same unit. Preserve historical raw evidence and record an interpretation correction separately. Unknown artifact/scale requires an unresolved direction rather than inheriting the old correction.

## Installation ownership

Website copies retain daily whole-suite maintenance. Git checkouts, linked repository Skills and plugin caches are updated by Git or the host plugin manager; prepare still establishes task leases and API version locks without overwriting those installations. Preserve local edits and do not upgrade during a study.
