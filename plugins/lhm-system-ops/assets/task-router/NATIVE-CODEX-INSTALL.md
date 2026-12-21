# Native Codex Cloud candidate

This is a scoped follow-up to installed cbb755f, not a main-branch merge or a
blanket Cloud enablement. Deployment requires approval for the resulting immutable
commit. Existing mhealth registration stays bound to its completed Claude session.

## Provider proof

Official Codex CLI 0.179.0 supports `exec --cloud --env <saved-config> --json -` and
`exec resume --cloud --json <UUID> -`. Both need `--skip-git-repo-check` outside a
local checkout. Resume omits environment/model overrides. Legacy `cloud exec` and
runtime IDs are not interchangeable with this interface.

A neutral saved private repository environment passed fresh unattended launch,
resume, and launch through the proposed non-root systemd sandbox. Actual hosted
command receipts showed Linux, the expected checkout, clean status and passing
repository validators. No client task, connected-service query or site mutation
was used for provider QA. Tests of router callbacks use fixtures, separately from
these actual provider probes.

Pinned binary: `/opt/lhm-provider-tools/codex/0.179.0/codex`, root-owned 0755.
Binary SHA256: `edfc602904a8b44824d8741ee1c38574ba880734157e17181de72aa56deac316`.
Official release archive SHA256:
`8b465d21c85547983e2b4c789f5c05075b746fcff7cd67455b65481c78c93e74`.
The global worker CLI is unchanged. Existing codexworker authentication is reused;
no credential extraction or cross-runtime transfer is involved.

## Boundaries

Only exact root-controlled human-instruction bindings can launch. The initial
native mode permits read-only repository work, with no connected services or
network tools. It requires the verified saved environment, repository, expected
source commit and expected published config version. `--env` selects the saved
configuration; the version is an audit expectation, not a hard-pinned API version.
Read-only limits are task instructions and registered scope; this CLI does not
provide the local sandbox flags as a remote enforcement mechanism. Do not treat
the prompt as a provider-level filesystem ACL.
Source remains `source_verified=false` until independent receipt review: a model's
text is not machine source attestation. No production native binding is added by
this installation. Future tasks still need their genuine human instruction and
exact scoped registration. The existing mhealth task is not moved or relaunched.

Root reserves before submission. A timed-out, crashed or ambiguous launch never
automatically retries. First thread identity is immutable. Ted posts an idempotent
blocker without suppressing a later reconciled result. Authority loss interrupts
only the request's native client; this does not prove remote cancellation. Inspect
the saved Cloud session before proceeding. No local provider fallback exists.

## Eleven-file installation

Acquire the normal dispatcher lock; do not restart workers or replay queues.
Back up every destination, recording absence for new modules. Copy these four
modules to BOTH `/usr/local/libexec/lhm-task-router/` and
`/home/hermes/.hermes/profiles/lhm_chief_of_staff/task-router/`:

- cloud_adapters.py
- codex_native_cloud.py
- hosted_dispatch.py
- hosted_state.py

Generate the two router candidates and host dispatch candidate with
`prepare_native_cloud_repair.py`, using actual installed files. It refuses any
preimage outside these approved cbb755f hashes:

| Destination | Installed SHA256 |
| --- | --- |
| Host router.py | 226cebcbbe50685142bd69b3b20891b0642849c7aa5e792c54eab18c170b2d40 |
| Profile router.py | 08f0057faea667521754a8867ab5254bfef81f4ff37437342fded177340f9889 |
| Host dispatch.py | 5729febc89e9b2776a6352e2071273db8da9e613f1ec22271b4ecf9f6d488c97 |

Keep unrelated installed scoped-approval/prototype-feedback changes. Copy modules
from the approved commit, never from an installed plugin cache. Preserve existing
ownership/modes; new modules root-owned 0644. Compare all eleven installed hashes
with the staged manifest and compile/import without writing bytecode. Run a
read-only preview/status for mhealth; require the same Claude session, needs_review,
one link and one result, no duplicate executor. Queued/starting target omission
must remain accepted; running target omission must remain rejected.

Rollback under the same lock restores exact backups and removes only modules
recorded absent before installation. Retain reservations, evidence, queue history
and all Cloud sessions. Never retry an uncertain launch as part of rollback.

Validation: 81 focused router, provider, reservation, callback and GSC regressions
pass, with ResourceWarning treated as an error. Plugin version 0.9.138, script
parity and diff checks pass. The broad unittest discovery also encountered eight
unrelated pytest-module import errors because pytest is absent from the system
Python; it is not claimed as a passing full plugin suite.
