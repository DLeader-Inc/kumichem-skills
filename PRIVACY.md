# Client data handling

The public package contains no account, API key, model-provider credential,
customer result or server implementation. Installing it from GitHub does not
register an account or submit a scientific task.

The client reads a user-selected private configuration or environment variable.
Keep the configuration outside source control, with private file permissions.
Do not paste the secret into an agent prompt, report or support issue. The API
bearer is sent to the configured API origin; the client refuses API redirects.
Artifact downloads follow their separately documented credential rules and never
send the API bearer to an unrelated signed download URL.

When a user requests cloud work, the necessary sequences, chemical designs,
structures or experimental files are sent to that API. Task IDs, version locks,
evidence and reports are saved in the user's selected local research directory.
Client call logs record method/path/timing, not the key or request body.

Cloud operations have server-side task records, account authorization and usage
metering. Delegating a complete study to the hosted Agent uses that service's
storage and model-provider policies, including its existing object/database
storage. Installing local Skills is not a claim that hosted research never uses
S3/MongoDB or that remote inputs are never stored. Consult the current service
terms and model evidence before sending restricted data.

The host agent (such as Codex or Claude Code) has its own data handling and token
policy. This repository does not control it. Version discovery and website
downloads contact KumiChem; plugin/GitHub installers may contact their own hosts
and have their own update/telemetry settings.

See https://api.kumichem.ai/api/terms and https://www.dleader.co.jp/ for service
information and contact. This notice describes the client; it does not replace
the service terms accepted during registration.
