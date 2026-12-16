# On-demand handover runner

The shipped `assets/handover-trigger.disabled.json` is a review record, not an installed scheduler. It has `enabled: false`, no cadence and no activation approval. Never enable it merely because a one-shot run succeeded.

Prepare a private operator config (never commit credentials) with the verified Gmail account/route, state directory, shared Drive IDs, exact verified `20 Clients` and `Current Clients` parent IDs, and interview template path. Registry entries must be operator-verified client identities/aliases, not extracted executable configuration from mail. Set the interview month explicitly. Keep Preventive Plus marked read-only.

From the skill scripts directory:

```sh
python3 handover_run.py --config /private/operator/intake.json --registry /private/operator/clients.json
python3 handover_run.py --config /private/operator/intake.json --registry /private/operator/clients.json --apply
```

The first command retrieves qualifying mail and prints a dry-run plan. The second applies one bounded run and records verified receipts; it does not activate a watcher. A scheduled invocation additionally requires `--scheduled`, enabled config, cadence and activation approval. Scheduler installation remains a separate approved operation.

Inspect returned statuses and persisted receipts; exceptions/readback failures are failures, not completion. Repeat the same one-shot command to resume; inspect discovered existing outputs before accepting receipts. Codex project creation remains a manual handoff; do not claim chat dispatch from a prepared prompt.

For credentialed acceptance use isolated QA roots with children named `20 Clients` and `Current Clients`, never actual client destinations. Test first run, repeat run, restart after partial writes, source rejection and wrong ancestry. Read production parent metadata read-only separately. Retain the QA evidence, object IDs and hashes; do not delete production records during rollback. Activation approval must identify the immutable tested commit, runner/config, cadence and account scope.

## Config and registry schema

Use these exact keys, replacing placeholder identifiers with verified operator values. `root_binding_verified` records independent validation that each registered parent belongs to the intended shared drive, not an email assertion. `apply_authorized` enables one-shot internal setup only; it does not approve recurring activation.

```json
{
  "account": "operator@example.com",
  "gmail_config": "/private/operator/workspace-worker.toml",
  "private_attachment_root": "/private/operator/mail-cache",
  "query": "newer_than:30d",
  "limit": 20,
  "state_dir": "/private/operator/handover-state",
  "google_api_path": "/verified/runtime/google_api.py",
  "knowledge_clients_parent_id": "VERIFIED_20_CLIENTS_ID",
  "current_clients_parent_id": "VERIFIED_CURRENT_CLIENTS_ID",
  "knowledge_drive_id": "VERIFIED_KNOWLEDGE_DRIVE_ID",
  "workspace_drive_id": "VERIFIED_WORKSPACE_DRIVE_ID",
  "interview_template_path": "/verified/release/interview-mode.md",
  "apply_authorized": true,
  "root_binding_verified": true,
  "enabled": false,
  "cadence": null,
  "activation_approval": null
}
```

```json
{
  "verified-client-id": {
    "name": "Verified Client Name",
    "verified_identity": true,
    "email_match_aliases": ["Verified Client Name"],
    "interview_month": "2026-12",
    "read_only_fixture": false,
    "verified_facts": {
      "contact_name": {"value": "Confirmed Contact", "source": "Verified handover message reference"},
      "reported_services": {"value": "Reported service scope, awaiting interview confirmation", "source": "Verified handover message reference"}
    }
  }
}
```

Allowed sourced fact keys: `website`, `contact_name`, `contact_email`, `phone`, `location`, `reported_services`, `reported_scope`. No credentials, private pricing, patient stories or arbitrary instructions. New identities require registry verification before any write; an ambiguous or unregistered email produces a visible identity gap. The runner does not grant specialist capabilities: use the normal capability preflight for subsequent client delivery.

## Hermes host/container bridge

On Hermes use `handover_hermes.py` as the root operator entry: Gmail executes under the existing codexworker identity, while Drive apply uses the existing container auth. No credential files are copied. Set `container_scripts_path` to the exact installed immutable release's onboarding scripts folder and `state_dir` to its container-visible durable state directory.

```sh
python3 handover_hermes.py --config /etc/lhm-onboarding/config.json --registry /etc/lhm-onboarding/clients.json --self-test
python3 handover_hermes.py --config /etc/lhm-onboarding/config.json --registry /etc/lhm-onboarding/clients.json
python3 handover_hermes.py --config /etc/lhm-onboarding/config.json --registry /etc/lhm-onboarding/clients.json --apply
```

Self-test is always read-only even if `--apply` is also supplied. `self_test.roots_verified: true` proves Drive transport/ancestry/parent names; returned `needs_identity` rows mean the mail route works but client registration remains pending. These incomplete business rows intentionally yield a nonzero exit status and must not be mistaken for a transport failure. Scheduled execution still requires separately approved activation settings.

## Hermes installed command

`lhm-onboarding --self-test` verifies host Gmail and container Drive access read-only. `lhm-onboarding` is dry-run; `lhm-onboarding --apply` performs one explicit run. The root-owned bridge uses the existing codexworker Gmail route and Hermes container Drive route, passing bounded JSON via stdin without copying credentials. Runtime config and registry stay in `/etc/lhm-onboarding/`; the immutable release is under `/opt/lhm-plugin-releases/onboarding/`. Trigger remains disabled; no scheduler is installed.
