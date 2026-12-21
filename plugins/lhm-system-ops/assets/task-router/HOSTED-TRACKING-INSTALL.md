# Scoped existing-session tracking rollout

Candidate builds on approved bridge commit 4d9e52b. This package adopts the saved
verified Anthropic Cloud pilot; it does not launch a new model session, enable
unattended Antigravity, merge main or replace provider authentication.

## Immutable package and preimages
Use a clean exact approved commit. Run prepare_hosted_repair.py against current
installed preimages, never against a guessed baseline. It must refuse drift.

| File | Required preimage SHA-256 | Expected generated SHA-256 |
| --- | --- | --- |
| Host router.py | 86f3740e1319b80d83f791bfdc8149e02e28140b6b12e493b1a4e22e0afa8862 | 226cebcbbe50685142bd69b3b20891b0642849c7aa5e792c54eab18c170b2d40 |
| Ted profile router.py | 0409c9a84ad74493814caf79b1756feb737ec4a483d7efaa43b9190a7d7432d3 | 08f0057faea667521754a8867ab5254bfef81f4ff37437342fded177340f9889 |
| Host dispatch.py | fa76a77b66ecf0e69dd388773128401f26273a0b9e62a0a4353f6f49e031b6dd | 5729febc89e9b2776a6352e2071273db8da9e613f1ec22271b4ecf9f6d488c97 |

Back up exact files, ownership/mode and task-router.json. Stage on the same
filesystem and replace atomically. Install hosted_dispatch.py and hosted_state.py
in /usr/local/libexec/lhm-task-router/ and the Ted profile task-router/ first.
Install the generated dispatcher and two generated routers, preserving their
existing ownership/modes. No existing worker or timer restart is required.
Do not use install.py or copy the whole canonical router over the drifted profile.

## Operational binding/evidence
The root-controlled profile task-router.json gains one hosted_bindings entry keyed
by ted-route-2227075-dm2712798. Fields are validated in hosted_dispatch.binding:
exact IDs and raw human message SHA-256, mhealth client, claude_cloud target,
existing_session mode, prepare_for_review ceiling, anthropic_hosted runtime,
verified source commit, saved session ID and its exact claude.ai/code URL.
Get identity/hash from Ted's authenticated connector; do not reconstruct HTML.
Keep unrelated configuration keys intact. This binding grants no other task.

Root-owned /var/lib/lhm-task-router/hosted-evidence/<request_id>.json includes the
same immutable identity/session/source fields, runtime_verified true, observed
status and bounded verified result text. Import from the protected pilot receipt
only after independently reading the saved Cloud command/output. File mode 0640,
root ownership and no group/world write. Evidence directory root-owned 0750.
Never put the bridge token, project key, private founder context or Google tokens
in either binding or evidence. A provider cannot submit its own trusted attestation.

## Acceptance and task ownership
68 source regressions pass, including local-worker refusal, receipt target
mismatch, later stop, restart tracking and idempotent result handback. The staged
profile candidate also previewed the real task through Ted's authenticated API as
mhealth/claude/claude_cloud/prepare_for_review without dispatch or mutation.

After installation, first repeat read-only preview and file/hash checks. Task
2227075 currently belongs to Michael with Accepted status. Do not claim it silently.
If Michael authorises Ted ownership/In Progress, use the normal task route submit
once, then observe the existing dispatcher adopt the saved session and post its
verified link/result exactly once. Keep the business task open for human review;
query success does not approve migration implementation. Verify saved session ID,
no additional Cloud launch and no VPS provider worker. If task ownership remains
with Michael, retain read-only preview and report tracking not yet submitted.

## Rollback
Restore only the backed-up generated files/config, removing only this binding if
new. Retain hosted evidence/reservations, queue and Cloud session for reconciliation.
Do not erase state and retry a launch. Leave the independently approved GSC bridge
and Funnel unchanged. A new provider environment/repository connection needs its
own verification and access decision; this package does not approve it.


## Follow-up for an already installed fcbb39a
The fcbb39a deployment and its mhealth handback are verified. A transient initial
status read exposed a race: queued/starting hosted requests had no receipt target
and appeared failed until the first full receipt. Current source permits only
those two pending states to lack target metadata; running/terminal mismatches
remain failed. prepare_hosted_status_repair.py accepts only fcbb39a's exact two
router preimages. Do not replay the full original deployment over newer files.

The current Codex Cloud browser surface uses exact chatgpt.com/local/<UUID> URLs,
verified by a neutral Cloud terminal probe. These are distinct from legacy
/codex/tasks/task_* URLs and from local-host codex:// links. URL alone is never
runtime proof: the same root-controlled runtime/source/evidence requirements apply.
No runtime environment ID is substituted for a saved configuration ID. No new
unattended launch API is asserted from browser success.

Deploying this follow-up requires a NEW exact-commit approval. Install only the
two generated router candidates and current hosted_dispatch.py in both module
roots. Dispatcher, bindings, active queues, task ownership, permissions, credentials
and services are unchanged. hosted_dispatch.py SHA-256 is
646b68ff11291f5f2bdcda4e46e63c842931d57d5efe8b65fb3ea79f780d98b3.
The generated router hashes are the current table above. Back up the four exact
files and restore them for rollback; no worker restart or session replay.
