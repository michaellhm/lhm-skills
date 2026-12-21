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
