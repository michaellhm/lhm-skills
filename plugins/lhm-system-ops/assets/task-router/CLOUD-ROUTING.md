# Hosted routing repair — task2227075 / dm2712798

## Research pass
Direct human instruction is independently recovered from BasicOps, author 36398.
Both nested reply threads were read; Ted reports an escalation but no incident ID.
No incoming CTO repair was found in the existing CTO queue. Do not invent a parent
run ID or resume token. Original return point:
https://app.basicops.com/481630853364967730?l=_805_31C_1BQF762B836

Root cause: admission rejects every “do not” anywhere in a work request.
Repair removes only a bounded vocabulary of prohibited side effects from the
stop check. The complete original instruction and hash remain intact.
AI-authored relay and identity checks remain unchanged. Assistant handoffs are
still denied until a separate authenticated user-approval contract exists.

| Target | Official route | Observed host capability | Remaining gap |
| --- | --- | --- | --- |
| Anthropic-hosted Claude | claude --cloud in a terminal | CLI 2.1.351; existing first-party account; non-TTY attempt refused before launch | Cloud repository/environment and connector readback; session/result reconciliation |
| Codex Cloud | installed codex cloud exec --env ID | CLI 0.147.0 has exec/status/list | Verified environment ID, repository binding, Cloud GSC connector |
| Google Antigravity | agy --remote-agent, remote project resources | agy not found on host PATH | Install/authenticate official CLI and project; verify headless + hosted combination before automation |

Sources checked:
https://code.claude.com/docs/en/claude-code-on-the-web
https://learn.chatgpt.com/docs/developer-commands?surface=cli
https://antigravity.google/docs/remote-agents/
https://antigravity.google/docs/cli/headless/

## Engineering pass
Explicit target detection runs before default VPS selection. Until there is a
verified hosted supervisor, intake fails closed with the exact target and no VPS
substitution. cloud_adapters.py builds supported Claude and installed-version
Codex launch argv. Antigravity returns a concrete hosted project handoff rather
than guessing that two separately documented flags work together.
These are launch plans, NOT a completed integrated hosted supervisor.
A submitted session URL is not runtime proof, successful GSC access or completion.
Do not auto-retry launch_unknown: reconcile provider sessions first.

## QA pass
36 router tests pass, including bounded prohibition, explicit Cloud refusal,
stop/negated-work denial, duplicate/restart and existing callback tests.
4 adapter tests pass: no self-hosted override, exact Codex environment required,
Antigravity unattended gap, URL receipt is not runtime proof.
Run with PYTHONPATH=plugins/lhm-system-ops/assets/task-router.
Version and script-parity checks pass. Same runtime performed all passes;
there is no independent review.

## Security pass
No credentials copied, read or committed. No provider permissions broadened.
GSC remains https://www.mhealth.com.au/ with webmasters.readonly scope.
Host-only stdio MCP cannot be treated as Cloud access. A new Cloud credential
transfer/Google grant is an approval boundary, not covered by the pilot.
Do not expose a new unauthenticated bridge or upload founder/private context.

## Release and installation
Feature branch cto/ted-cloud-admission. No merge or installation implied.
IMPORTANT: live router policy_version=4; candidate baseline policy_version=5
contains other changes. Do not run the broad install.py or overwrite live router
with this whole file. Prepare a scoped, preimage-hash-checked delta for BOTH
Ted profile task-router/router.py and /usr/local/libexec/lhm-task-router/router.py.
Back up exact files, ownership and mode. Deploy only an approved immutable commit.
No service restart is needed for a new short-lived MCP process; preserve active
processes and workers. Reverify dm2712798 via Ted's authenticated BasicOps bridge,
then verify actual target runtime before claiming restored capability.
Rollback restores the exact two backups; do not change queue/session state.
Source/live drift and remaining hosted supervisor prevent a restoration claim.

## Learning handback
Do not treat safety restrictions as a global cancellation. Distinguish provider
from execution environment and session URL from runtime attestation. Use installed
CLI help alongside current official docs: Claude --environment selects a
self-hosted ccpool in the inspected release, and --cloud refuses non-TTY launch.
Existing unrelated LEARNED.md entries were reviewed and preserved outside scope.

## Scoped installation preparation readback
prepare_cloud_repair.py accepts only the two observed SHA256 preimages.
Both candidates parse and pass bounded-prohibition/Cloud-target checks.
It preserves the profile's existing scoped_approval and feedback_authority work;
the two live copies differ materially. This is source drift, not evidence of a
new concurrently running CTO repair. Candidate generation never installs files.
Profile candidate SHA256: 0409c9a84ad74493814caf79b1756feb737ec4a483d7efaa43b9190a7d7432d3.

Pilot attempts: non-TTY --cloud refused; terminal launch refused because the
isolated repository had no revision. Worker HTTPS fetch then failed for lack of
an existing GitHub login; operator SSH GitHub route failed host-key verification.
No hosted session was created, and no Cloud GSC query ran. Do not alter known_hosts,
transfer tokens or claim local/VPS results as Cloud evidence. Next setup owner
must connect the registered repository through the provider's supported account
route and approve any new scoped GSC credential/connector grant.

## Follow-up implementation (not installed)
gsc_cloud_readonly.py binds one active account and requires a verified exact
webmasters.readonly grant before calls. It permits only Search Analytics and
URL inspection on the exact mhealth URL-prefix property; rejects write tools,
generic proxies, list-sites and property variants. This facade is tested source,
not yet a Cloud-exposed endpoint: enabling generic Composio tools would bypass it.
OAuth connection alias mhealth-readonly-cloud was initiated at Michael's explicit
request; consent and granted-scope readback remain pending. No GSC query ran.
hosted_state.py persists launch_unknown before submission, retains the existing
receipt on replay/restart, and rejects a competing instruction/provider. It is
a tested component, not a completed Ted supervisor or trusted callback endpoint.
A regression now preserves stop/cancel/hold/pause within a prohibited-side-effect
clause. This new candidate is not part of ce7c39f's installation approval.

## Corrected Platform account and driver
Browser readback confirms corrected auth config ac_GfY6Jku4-0SK has only
webmasters.readonly, with active account ca_YGvxE2ji9qlM bound to generated
Platform user pg-test-6e45232f-2c16-4e16-96ee-f8cf6ad981e7.
Saved/reloaded execution allowlist contains only Search Analytics Query and
Inspect URL. This verifies configured scopes and active binding, not the actual
token's granted scopes. The Connect MCP's separate session lists no account;
do not confuse the Platform connection with the default Connect account.

gsc_composio_transport.py is the account-bound driver behind ReadOnlyGSC.
It reads an owner-only runtime key file, refuses redirects and sensitive error
bodies, checks active account/config binding and exact actual grant evidence,
and sends only the fixed account/user plus validated query to Composio.
Its response-field assumptions are covered by mocked tests, not a real API
readback; fail closed if scope metadata is absent or differs. No provider token
is extracted. The driver is source only, not installed or Cloud-exposed.

No project API key exists. Prepared key name ted-mhealth-gsc-readonly-bridge:
Connected accounts READ, Auth configs READ, Tool execution (Legacy) WRITE only.
“WRITE” here means permission to invoke tools, while the Google token and
saved tool allowlist restrict invocation to the two read operations. No proxy,
account/config writes, generic MCP or session-management access is selected.
Key creation and secure host provisioning must be completed without a secret
in chat. The key must remain server-side behind the property facade; exposing
the raw project key or unrestricted Composio connection to Cloud would bypass
the mhealth property boundary.

Codex Cloud list endpoint is reachable under existing ChatGPT login (no tasks).
An environment/repository binding is still required before any authorised pilot.
Antigravity official Remote Agents limitations explicitly exclude --print:
https://antigravity.google/docs/remote-agents/#current-limitations
Use its supported interactive hosted project handoff; never claim unattended
print-mode hosted dispatch. No Antigravity session has been launched.

## Reusable multi-client bridge
Michael authorised a reusable bridge and an additional agency analytics identity.
gsc_registry.py requires an explicit approved client/property/identity mapping.
The generalised facade validates the exact bound property and inspection prefix
before outbound calls. Transport now requires a registry binding; no production
account ID/user is embedded as a default in the driver. Identities marked pending
cannot be selected. Unregistered properties and cross-client queries fail closed.
Ten GSC tests pass, including reuse and cross-client isolation.

Shared records conflict on analytics identity: verified sign-ins and explicit
prior confirmations identify lhmktganalytics@gmail.com; onboarding templates also
record lhmanalytics@gmail.com. User clarification requested before a second
Google connection. Email text alone never establishes access.
Do not mark all properties approved or enumerate unrelated accounts merely
because the bridge supports multiple clients. Preserve one task-bound property.

Native Antigravity app is installed and has an existing running execution.
No interactions were made with that execution; do not restart or interrupt it.
Native app activity is not proof of a Google-hosted Remote Agents runtime.
The bridge key creation/provisioning and exact-commit deployment of follow-up
source remain pending; no GSC query has run and hosted dispatch is incomplete.

## Live account/preflight reconciliation
Bridge key is provisioned root:root 0600; its contents were never displayed.
Both actual account grants and configured scopes are exactly webmasters.readonly.
Live API readback locates configured scopes under credentials.scopes and the
execution restriction under tool_access_config.tools_available_for_execution;
the driver and tests now use these observed fields.

Agency analytics ca_Odt2HTZmvAGp is active but has insufficient mhealth property
permission (Google 403). Primary ca_YGvxE2ji9qlM succeeds: final web/page query,
2026-12-11 through 2026-12-17, row_limit=1, one row, 22 clicks/417 impressions.
This is a VPS backend preflight only, NOT Cloud query evidence.
No site permission grants or unrelated property reads were made.

Engineering: gsc_http_bridge.py provides loopback-only POST facade, task-bound
hashed bearer with expiry and fixed property injected server-side. Project key
stays in systemd credentials, outside the Cloud VM. Candidate unit uses
DynamicUser and filesystem/process hardening.
QA: fourteen GSC tests pass, including invalid bearer, expiry, fixed-property,
unknown write route, registry isolation and actual-grant fail-closed fixtures.
Security: no nginx/Caddy or existing Tailscale Serve/Funnel config is active.
Proposed new public transport requires explicit network-boundary approval.
Release: exact scoped install, acceptance and rollback are in GSC-CLOUD-INSTALL.md.
Same runtime performed these recorded passes; no independent review claimed.
Cloud pilot and Ted hosted supervisor remain incomplete.

## Approved deployment attempted; systemd credential compatibility repair
adfafd8's five files were installed with exact manifest hashes, root-only
task capability/config and the approved hardened DynamicUser unit.
Invalid token returned 401; property injection and write-route returned 400.
The positive installed HTTP check returned 400 because systemd LoadCredential
mounts are root:root 0440 on this host, unlike the 0600 source credential.
The original driver rejected the mounted credential. The new bridge service
was stopped before Funnel/public exposure. No existing worker was restarted.

Candidate repair accepts 0440 only at CREDENTIALS_DIRECTORY, with root-owned
file, root/service group, protected directory, regular single-link bounded file.
Ordinary group-readable files remain rejected. Root-only source key is unchanged.
Regression coverage includes ordinary 0440 refusal and protected credential
acceptance. This is a new immutable candidate; adfafd8 approval does not name it.
No Funnel configuration was created; the saved Cloud pilot is still pending.

Real systemd QA passed with DynamicUser UID 64301, mounted credential mode 0440,
actual grant/config checks and one returned mhealth Search Analytics row.
All sixteen GSC tests and version/parity/diff checks pass. Same-runtime QA/security
passes; no independent review claimed. Rollback retains adfafd8 source and leaves
its new unexposed bridge unit stopped. Existing Ted router hashes remain intact.

## Verified Cloud query and hosted tracking candidate
Current state supersedes the historical pending entries above: Michael approved
4d9e52b, its exact five-file bridge package is installed, and the authenticated
Funnel is active. The SAME saved Anthropic-hosted session returned HTTP 200 and
one row from the exact task/property-bound bridge. Expanded command output was
read independently: final web/page data, 2026-12-11 to 2026-12-17, row_limit 1.
The clean source checkout remained unchanged. Completed task capability disabled;
Composio project key never left the host. Metrics are client evidence retained in
the protected operational receipt and canonical client note, not this source repo.

Research: Codex environment discovery returns only a runnable default environment
with no repository attached. Do not reuse that identifier as proof of a VPS CLI
Cloud environment/repository binding. No Codex Cloud task was started. Antigravity
still requires its supported interactive remote-project handoff, not --print.

Engineering: hosted_dispatch.py now integrates exact registered existing-session
adoption with router admission, durable reservation, dispatcher polling and normal
Ted status/handback. Bind instruction hash, task, client, provider/runtime, source
commit and session URL. Unregistered requests remain fail-closed. There is NO new
unattended launch claim: Claude's already-verified session is adopted; Codex and
Antigravity still need their own repository/runtime/connector evidence. Provider
result text alone cannot attest runtime. Only bounded root-owned evidence files
are accepted; this is an operator evidence import, not an unauthenticated callback.
Hosted requests cannot enter prepare()/launch() for a local worker. Hosted polling
has no local systemd worker timeout; evidence/authority failures retain the saved
session and return blocked_on_evidence without terminating unrelated work.

QA: exact-session admission, restart/progress/result tracking, fixed identity,
missing runtime/result evidence, client mismatch, provider-writable/symlink refusal,
existing-local-executor refusal, later human stop and idempotent BasicOps handback
are tested. Same runtime executes separate research/engineering/QA/security passes;
no independent review claimed.

Security: task-scoped configured adoption does not enable arbitrary Cloud launch
or change OAuth scopes. No project credentials or private vault snapshots enter
hosted session bindings. Existing root-controlled task-router.json gains one exact
binding; new evidence files live under /var/lib/lhm-task-router/hosted-evidence/.
Live profile's scoped-approval and prototype-feedback policies must survive the
scoped delta. Never replace the profile with the canonical whole router.

Release: prepare_hosted_repair.py accepts only the observed two router preimages
and installed dispatcher preimage, produces candidates without installing, and
preserves unrelated feedback-completion logic. Install modules hosted_dispatch.py
and hosted_state.py in both module roots, the exact generated router candidates
in their two destinations, and the generated host dispatcher candidate. Root-owned
binding/evidence registration is separate from source. No active worker restart,
main merge or automatic task claim is implied. The current BasicOps task is
Accepted and owned by Michael; preview is read-only. Dispatch requires normal Ted
ownership/In Progress authority and must not overwrite a human handoff silently.
Rollback restores exact backed-up files/config and retains queues and saved Cloud
session. The new tracking candidate still requires exact-commit deployment approval.

Final QA/security: 66 focused regressions pass. A staged generated profile router
successfully previewed the live task via Ted's authenticated BasicOps API without
mutation. Target-mismatched local receipts cannot masquerade as hosted sessions.
Version/parity/diff checks pass. Exact preimages, generated hashes, registration,
rollout and rollback are recorded in HOSTED-TRACKING-INSTALL.md. No candidate files
were installed by the staged QA. Existing task ownership remains with Michael.


## Installed fcbb39a and current-provider follow-up
Michael approved fcbb39a and Ted/In Progress. Installation verified nine exact
files/config/evidence records under the normal dispatcher lock. The normal route
adopted the same Anthropic session, reached needs_review, and posted one genuine
session link plus one result under Ted's identity. Queue entry is processed and
there is no local provider workspace. Source changes were not merged to main.

Research: current official Codex Cloud documentation distinguishes its current
workspace runtime from Legacy Cloud. A neutral browser probe selected Cloud Default
environment and executed five read-only commands; command receipts were expanded.
Current chatgpt.com/local/<UUID> session URLs are genuine Cloud chats when runtime
attestation confirms it; the word local in the URL is not host proof. The installed
legacy CLI's cloud list does not enumerate this current browser session. Never
claim that cloud-exec controls it or use a running ccarenv ID as a reusable config ID.
Source: https://learn.chatgpt.com/docs/environments/cloud-environments

Antigravity hosted sign-in succeeded. A neutral empty-resource project/probe was
created without client code or GitHub grants. The provider stopped before commands
with organization prepaid credits empty. This is a billing prerequisite, not a
verified runtime or permission to purchase credits. Its GitHub OAuth requested
repo and read:user; that grant was not accepted.

Engineering/QA: current source accepts both exact legacy and current Codex URLs
behind the same independent runtime/source binding. A reproduced first-status race
is repaired: only queued/starting hosted receipts may omit a target. A running or
terminal mismatch still fails. 68 focused regressions pass. New scoped generator
accepts only installed fcbb39a router hashes. No new code is installed by these
tests; the working fcbb39a handback remains intact.

Security/release: new candidate changes no scopes, keys, networking or task claims.
Publication and any approved installation follow the same immutable-commit route.
The four-file follow-up rollout/rollback is in HOSTED-TRACKING-INSTALL.md. Same
runtime performed separate recorded passes; no independent review claimed.

## Native launch follow-up to installed cbb755f

Research: the current official CLI 0.179.0 implements native `exec --cloud`, saved
configuration selection, JSON thread identity and UUID resume. Existing worker
authentication passed both resume and fresh neutral Cloud launch. A real launch
also completed through the proposed codexworker systemd sandbox. Global CLI and
client tasks were unchanged; source verification was independently reviewed.

Engineering: added a pinned official CLI worker, exact read-only repository binding,
reserve-before-submit integration and immutable first-thread observation. Added
idempotent uncertain-launch blocker handback and scoped client interruption on
authority loss. No blanket provider registration or mhealth relaunch is included.

Security/QA: no shell invocation or prompt on process arguments; root-controlled
CLI, bounded requests/output, worker-owned bounded receipts, no local fallback,
no retry after uncertainty. Source text is explicitly not automatic attestation;
configuration version is expected rather than API-pinned. Separate same-runtime
QA covers binding mismatch, restart/replay, timeout, callbacks, blocker recovery
and worker isolation. No independent reviewer is claimed. Antigravity remains
blocked on prepaid credits; no purchase or broad GitHub grant was made.

Release: source candidate only, with scoped preimage-gated deployment instructions
in NATIVE-CODEX-INSTALL.md. Exact-commit approval is required before installing
these new adapter files. cbb755f itself is installed and its queued-status fix and
existing single mhealth handback were verified.

## Verified Claude follow-up contract

The official Claude CLI's native new-session `--cloud <description>` launch was
verified using its required terminal mode and a tiny neutral repository. A piped
new-session launch was rejected before submission. Do not drop `--cloud`, add
`--environment ccpool_...`, or treat a local print run as a hosted substitute.

The existing-session interface is different: `-p --cloud <session_id>
--output-format json`, with the bounded prompt on stdin. Actual neutral testing
returned `{ok:true,session_id,url}` and the same saved Cloud session visibly
replied. This validates message delivery, not a generic unattended result poller.
Official contract: https://code.claude.com/docs/en/claude-code-on-the-web#send-follow-ups-from-the-cli

Engineering: `claude_followup_plan` accepts only an exact supported saved session
ID. `claude_followup_receipt` binds both JSON receiver and canonical Claude URL,
accepts the observed official CLI query suffix, and returns queued with runtime
and result verification false. It cannot claim running/completed work, teleport a
session, select another environment or execute a local fallback. Callers must
reserve before send and reconcile any ambiguous send without automatic retry.
These are reusable adapter primitives, not an enabled production send path; no
new root binding, task message or automatic polling is registered by this change.
The proven mhealth handback remains on its original verified adoption route.

QA/security/release: four new negative/identity/queue-state tests join 85 passing
focused regressions. Same runtime performed recorded engineering, QA and security
passes; no independent review claimed. The source follow-up is feature-branch only
until separately approved for installation. No credentials, client data, support
case content, scopes, services or account settings enter this source change.
