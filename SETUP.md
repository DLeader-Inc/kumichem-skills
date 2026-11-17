# Agent setup instructions

Install the complete KumiChem suite for the current Codex or Claude Code host;
do not ask the user to select individual tools. If already installed, use the
existing copy and preserve its original update manager.

1. Read README.md, LICENSE and licensing.json before installation. Explain the
   noncommercial restriction when the user chooses a complete research template.
   MIT tools and clients allow commercial use. Ask only when intended template
   usage is unclear; reuse an already stated purpose or authorization.
2. The user registers at https://www.kumichem.ai/api-skills through Auth0 and
   creates their own key. Ask for the path to the private downloaded configuration,
   never its contents. Keep it outside the project with permissions 600. Existing
   private configuration and an explicit API endpoint must be preserved.
3. For the Python-only website installer, review connect.py and have the host
   execute it with --config PRIVATE_FILE and --host codex or --host claude.
   It installs the full suite from https://api.kumichem.ai, validates hashes and
   checks the account without submitting a scientific job. Never paste a key in
   a shell argument or prompt. No model SDK or local GPU is required.
4. For a GitHub/plugin installation, keep the source checkout or plugin cache
   managed by Git/the host plugin manager; the API installer must not overwrite it.
   Configure the existing client using KUMICHEM_CONFIG_FILE or the private default
   ~/.config/kumichem/credentials.json. New API connections default to
   https://api.kumichem.ai/api; accepted jobs stay at their original API origin.
5. Discover the tools and schemas, and perform the free identity/capability
   checks. A paid scientific operation is separate from setup. Run the user's
   actual task only after its inputs and applicable budget are established.

Use the Skill's prepare/finish hooks around a task. Website installations check
compatible updates daily between tasks. GitHub and plugin copies use their
original manager and still pin API contracts per run. Do not replace local edits
or update dependencies during an active study. The user need not put maintenance
instructions into each scientific request.
