# TED central provider routing

Michael can ask `@Ted can we work on this?` on an identified client task. The installed webhook skill acknowledges, previews the central decision, claims the task, and submits the exact personal instruction. No provider wording or TED plan is required for ordinary draft execution. Assignment alone is not a work request.

Policy v3 selects Claude for Google Ads tasks before incidental website/Workspace references, plus research, writing, analysis and planning; Codex for other website/code or connected Workspace work, including mixed document/website tasks. Only the verified personal instruction may override the provider. There is no silent fallback. Client lookup comes from the shared Obsidian client index and canonical overviews, including documented YAML aliases. Existing task bindings are preserved; the original Discussion brief is included in intake and worker context. Unknown or genuinely ambiguous clients use governed handback registration rather than guessed paths. `task_client_lookup` exposes names and source pointers without copying full client notes into TED’s prompt. Existing pilot sessions are preserved.

The MCP surface is `task_route_preview`, `task_route_submit`, `task_route_status`, `task_client_lookup`. `server.py` reuses TED's authenticated connector. `router.py` verifies author, exact message, owner, live task, instruction digest and client. The host re-verifies the whole contract immediately before execution. The admission receipt is durable before process launch; restart never resubmits an admitted run. New personal feedback after a terminal result resumes the same provider/session. A later stop blocks admission; already-running work requires explicit worker/chat interruption and verification.

`dispatch.py` runs from a systemd timer, snapshots at most 32 registered client markdown files/160KB and starts non-root systemd workers. Private homes, strict filesystem protection and task-specific write directories isolate the runtime from Hermes/root. Protected Codex workspace anchors remain root-owned. Queue result directories are root-owned and not group-writable. Untrusted queue/output reads reject symlinks and oversized files; request IDs never become shell code.

Codex uses the maintained native app-server conversation function and saves the chat on paired `hermes-vps`. Its central route allows read tools only on Workspace/GitHub MCP; the worker prepares files locally. Claude uses the existing authenticated account, installed skills and Read/Write/Edit/Skill tools, with no MCP or shell and session persistence enabled. Its transcript is resumable on the VPS; it does not automatically appear in the Claude app. An unavailable live tool is an evidence gap, not a fabricated completed action.

The supervisor copies the actual result and returns it once to the source BasicOps Discussion, with the selected provider/session. It leaves the task open. A draft is not verified Drive delivery or business completion; TED must use the existing governed delivery route for already-authorised file delivery. Publishing, main pushes and client sends remain separately scoped actions. Full arbitrary-task live write integration is not claimed by this initial central route.

## Install / rollback

Stage `router.py`, `server.py`, `worker.py`, `dispatch.py`, `client_directory.py`, `refresh_knowledge.py`, `workspaces.py`, `delivery.py`, `install.py`, the host `lhm-codex-session-worker` and the BasicOps webhook `SKILL.md` together. Stage the shared `lhm-project-hub/skills/drive-artifact-delivery/assets/publisher.py` as `drive_publisher.py` alongside them. Run `install.py` as root. Preserve the root-owned `/etc/lhm-task-router/drive-delivery.json` policy with verified Workspace/Current Clients IDs and the existing OAuth remote; do not invent another destination or copy credentials. It backs up the previous files/config, adds the MCP server to both server configuration and webhook toolsets, and installs `lhm-task-router.timer`. Reload only TED's gateway when idle. Verify MCP discovery through the webhook runtime, both providers, source/live hashes and timer health.

Rollback: stop/disable the new timer, stop only the `lhm-task-ted-route-*` units admitted by this route, stop/disable `lhm-task-router-knowledge.timer`, restore the backed-up TED config/skill/pilot worker and lookup assets, then reload only TED. Keep saved sessions/results and existing pilot services. Do not erase credentials or revert unrelated configuration.

## Recorded role passes (same runtime)

- Research: existing role policies were workflow-specific, pilot admission was task-specific, and the old Claude worker disabled session persistence. Reused native Codex app-server and normal Claude CLI authentication rather than introducing a new credential service.
- Engineering / skill maintenance: central deterministic policy, shared MCP, live-contract re-verification, isolated provider workers, persistent feedback and additive installer. Canonical branch only; no unrelated source edits.
- QA: routing/identity/duplicates/client ambiguity/stops/restarts/feedback unit tests, existing pilot regressions, and isolated fictional live-provider smoke checks. Both providers created `drafts/smoke.md` containing the required `ROUTER_OK` text and returned `needs_review`; Codex retained a native app-server thread and Claude retained a resumable session. Feedback on both providers retained the original session ID and produced `ROUTER_RESUME_OK`. The three MCP tools were discovered through the live container SDK; TED’s profile gateway was refreshed through its normal supervisor command. A fabricated human BasicOps comment is never used as approval evidence.
- Security: credential contents are never copied; existing authenticated homes remain provider-specific. Preparation has a fixed review ceiling. Central tools do not authorise publication or client sends. No shell interpolation of task data; root consumer reads bounded regular files only.
- Release: source patch/version/catalogue validation and exact installed-asset/remote-commit checks; scoped live router installation only. No merge to main or blanket plugin rollout.

## Canonical client lookup repair — same-runtime role passes

- Research: Alpha task 2216399 used “Alpha:” in its title and only metadata/tracker link in Description. The full brief named Alpha Sports Med in Discussion; v1 ignored it. The existing shared index was present, but the legacy bidirectional mirror was stale behind a malformed rclone lock. No lock was removed and no bisync resync was attempted.
- Engineering/skill maintenance: v2 reads the pre-instruction Discussion as bounded task context, not authority; indexes canonical overviews/aliases and pointers; adds client lookup. A separate one-way rclone **sync** reads shared `20 Clients` and `30 Projects` into `vault-task-router`, without remote writes or changes to the legacy mirror. It removes obsolete files only from this disposable local cache, so deleted client notes cannot remain falsely current. Knowledge refresh runs every five minutes; admission rejects a directory older than fifteen minutes. New client folders must already have their canonical overview. Inactive/prospect notes are not automatically enrolled.
- QA: regressions cover the actual Alpha title/Description/Discussion shape, aliases, real ambiguity, injected agent instructions, stale directory, source symlinks, identifier collisions, missing index, unchanged work-folder registrations and preserved feedback/idempotency. Large priority notes become labelled bounded extracts instead of silently disappearing. Source/live hashes and the original authenticated Alpha preview are checked after install.
- Security: the read-only cache uses the existing host rclone connection without exporting credentials. The generated directory carries names/aliases, paths and recorded links, not private fees or whole index prose. Drive/GitHub pointers are evidence, never permission. Knowledge and working folders remain distinct. Only canonical shared notes are eligible; no private founder vault is read.
- Release/return point: scoped source branch, normal validation and remote-SHA verification. Install the new lookup/refresh assets and additive MCP allowlist, reload only TED, then verify the original personal instruction can resolve Alpha. Live verification resolved the original Alpha instruction (`dm2678748`) to `alpha-sports-med`, preserved the complete Discussion brief in the worker contract, and found its recorded Drive root and migrated `lhmorg` repository. The directory had 25 entries, including existing internal registrations. Source-note hashes matched the refreshed cache. Original business production is not silently launched by this capability check.

## Session-link handback test — same-runtime role passes

- Research: official OpenAI Commands documents `codex://threads/<thread-id>` for desktop. The installed desktop receiver additionally accepts `hostId` on that route; its paired inventory identified the real Hermes host. The Alpha worker already had a native saved thread. A local Claude UUID is not its Remote Control web-session ID.
- Engineering: `task_route_status` now returns the existing-session `chat_url` when the provider/host mapping is known. Reconciliation posts a separate session-link message while the worker is running, then retains that link in the final handback. It never creates another worker or conversation. `codex_host_id` is resolved from the paired inventory, persisted in VPS configuration and preserved by reinstall; it is not hard-coded into source.
- QA: tests cover early running-state link delivery, anchor readback, duplicate suppression, terminal result delivery, encoded host identity, unknown hosts/invalid IDs, plain-text false positives and no fabricated Claude mapping. Live BasicOps anchor readback is the handback acceptance check; opening the desktop link is a separate user-side test and is not claimed from server readback alone.
- Security: private authenticated session navigation only; no public snapshot/share link or new teammate permissions. The link always names the admitted existing session. Claude app links are emitted only from a recorded `claude.ai/code/session_*` Remote Control URL.
- Release: scoped router/installer and TED instruction update, required versions/catalogues/tests, exact source deployment and feature-branch publication. Keep existing task status/assignee and worker unchanged. The original Alpha task is the concrete link test; no duplicate production is launched. Live TED message `dm2678771` preserved the full Codex anchor, including the paired host ID, after BasicOps HTML conversion. Desktop opening remains a user-side test.

## Persistent named client workspaces — same-runtime role passes

- Research: the central runner used `<request>/workspace` as native Codex CWD, so unrelated tasks appeared under the generic Workspace name. Existing Wellness and RTB pilots already had stable client roots.
- Engineering/skill maintenance: reuse `/var/lib/lhm-client-workspaces/<provider>/<client-id>` as the native CWD. Keep immutable per-request context/drafts under `tasks/<request-id>` and logs/receipts in the original run directory. Preserve the existing Wellness and RTB Codex roots and original pilot admission routes. Lookup exports deterministic workspace pointers; notes cannot grant arbitrary filesystem paths. A fixed generated `30 Projects/TED Client Workspaces.md` records newly provisioned locations using the existing host Drive connection, with readback and a generated-note guard. No client overview is automatically rewritten. Root-owned registrations and a client/provider lock prevent path collisions and concurrent writers. Already-admitted client metadata remains frozen when new lookup fields are introduced.
- QA: task/router/directory regressions, stable reuse, separate provider roots, traversal/invalid identity, retained drafts, duplicate admission, symlink rejection, guarded registry writes and unchanged admitted contracts. The live fictional workspace check verifies selected-client writes, masks other client workspaces and other run directories, and excludes a second writer. Migration preserves prior files and old path aliases; changing an existing chat CWD requires its native writer to be released, never an extra model turn.
- Security: provider homes remain separate; temporary filesystem masks expose only the selected client root and run. Registry writes target one generated note, contain locations only, verify existing ownership marker and read back content. No secrets or private founder notes enter the registry. This does not enable publishing, sends, Drive deliverable mutation or main pushes.
- Release: scoped live asset/skill update, canonical feature branch, required patch versions, validation and remote-SHA verification. No main merge or blanket plugin installation. Root-owned backups retain previous supervisor assets; each migrated run retains its original workspace backup. Stop new admission before rollback and retain all new drafts and sessions.

## Google Ads policy and explicit provider handoff — same-runtime role passes

- Research: Voyager / Sleep Eazie task 2214551 was routed to Codex because the prior review mentioned website chat leads. Michael’s personal `dm2678785` requested Claude and a future Google Ads default; “push this to Claude” was not recognised, and existing sessions could not change providers. Source Codex run `ted-route-2214551-dm2678778` was already terminal with review drafts; proposed A1–A5 account changes were not approved.
- Engineering/skill maintenance: policy v3 prioritises Google Ads title/service metadata over incidental tools. Positive send/push/switch/move/reroute instructions are parsed only from verified personal messages. A newer explicit request can hand off a terminal run, preserving its source request/session, history and fixed review ceiling. Same-provider feedback still resumes its session; cross-provider handoff creates a fresh target session and never sends a foreign UUID to `--resume`. Already-admitted contracts retain their original policy/client metadata.
- QA: exact Voyager wording, Google Ads with website/Drive mentions, explicit override precedence, active-source rejection, AI-authorship rejection, conflicting/negated selections, preserved original history, repeated submission, host exact-contract regeneration, separate provider IDs and bounded draft transfer. Prior copies reject cross-client/ceiling/session mismatches, symlinks, oversized files and unregistered roots; no credentials or another provider home are mounted.
- Security: handoff copies only bounded text result/drafts from the exact terminal source into `prior-work/`, with manifest/source identity and an evidence-only label. It grants no Ads mutation, send, publication or main-push authority. The unchanged Claude draft runner’s tool limitations remain explicit; migration is not a claim of live Ads/GA4 access or automatic Claude Remote Control linking.
- Release/return point: install exact tested router/server/host worker modules and TED instructions with scoped backups; reload only TED, preview and submit the original verified personal request, then verify target session, prior-work manifest and BasicOps handback. Preserve the original Codex conversation. Publish the canonical feature branch with version/catalogue checks, not main.

Live rollout audit: a preview/submit reached the previous route before the scoped reload completed. The unstarted admission had no model events, receipt or session in its provider run; it was withdrawn and retained under a root-only rollback/audit directory. The completed original source state was restored. A fresh process then required `preview.provider == claude` before submitting the exact personal instruction. Host re-verification returned Claude, the original Codex source ID and the unchanged prepare-for-review ceiling. No duplicate model work was launched.

Startup regression: the live systemd `UMask=0027` reduced a newly created `0444` lock to `0440`, denying the Claude UID access before it could write a running receipt. Provisioning now explicitly chmods the root-owned lock to `0444`; the regression fixture runs under `0027`. Recovery requires an unchanged verified human contract and absence of provider receipt/events/session, retains the failed admission audit, and relaunches the already-prepared request. It never automatically retries an existing model session.

Live acceptance: Claude worker session `dda52a51-3a5a-4756-b7c1-cb2fb116b8ae` reached running in the persistent `voyager-sleep-eazie` Claude workspace. The prior result and three drafts matched the source bytes. TED message `dm2678807` confirmed the repair on the original task and was read back through TED’s authenticated connector. Routing/handoff/workspace tests (39) and the selected native session, TED pilot and RTB delivery regressions (20) passed; source/live module hashes matched. The unrelated pytest-based execution-bridge suite was not run in this macOS Python environment because pytest is unavailable. Existing prospect-sitemap LEARNED entries were reviewed and retained without unrelated edits.

## Durable Drive files — same-runtime role passes

- Research: Alpha chat `01a1665c-d9f3-7460-8bc8-a257fc417517` had seven draft files, but central handback never invoked durable delivery. Its exact canonical work folder was verified as `Alpha Sports Med` directly under Claude Workspace/Current Clients; the existing `client_updates` service structure is preserved. Canonical knowledge and proposed changes remain separate from delivered work files.
- Engineering/skill maintenance: worker receipts bind every draft by name/bytes/SHA-256. The root Head of Production adapter validates the original admitted contract, registered task directory, current client ancestry and producer manifest; snapshots bytes privately; invokes the shared `google-drive-file-publish` backend; and records per-file full-content, identity, parent, MIME and hash receipts. Names/paths never select another client. Missing registrations use normal bounded client onboarding and a real required file for smoke evidence; unrelated capability fields are preserved. Scoped service/month/request folders are created only beneath the exact verified root. No overwrite, move, delete, sharing or content rewrite operation is provided.
- QA: duplicate-name conflicts, idempotent identical-file reuse, corrupted readback, wrong ancestry, changed producer files, linked ancestors/files, hardlinks, hidden outputs, credential-like JSON/keys, bounded packages and delivery-before-handback gating. Existing complete runs require a root-owned digest-bound backfill request. A delivery-only repair never creates or resumes a model session. Source snapshots, logs, credentials, tool configs and context notes are not uploaded as deliverables.
- Security: root retains the normal existing Drive OAuth connection; neither worker gains Drive write tools or credential files. Staging snapshots and onboarding evidence are root-only. Canonical capability registration is read back. A Drive file is an internal review artefact, not approval to publish a website, send email or apply proposed client-record/live-account changes.
- Release/return point: scoped source versions/catalogues/tests, feature-branch publication, exact source/live hashes, additive installer and scoped rollback backups. Alpha is the explicit existing-pack backfill; future TED-produced files use automatic delivery. Partial failures remain delivery_incomplete and retry safe delivery rather than duplicate production. Successful handback includes clickable Drive links, with local file references rewritten where matched. Keep the source chat, staging copies and existing task state open for feedback.

Live Alpha acceptance: all seven existing files were delivered to `client_updates/2026-10/ted-route-2216399-dm2678765`, folder ID `1D9cSTwQO1jfG47nih6zXiXqoVXyjL-zv`. Each readback SHA-256 matched the explicit source manifest. TED message `dm2678818` was read back with seven intact Drive anchors. The live check exposed a receipt group-ownership mismatch: shared `0640` delivery/capability receipts now explicitly use Hermes group 10000; private snapshots/evidence stay root-only. A regression checks that ownership request. The partial-retry test proves already verified files are retained and only incomplete items upload. No model was rerun, no source file deleted, and no proposed Alpha client-record changes applied.

## Provider-owned approval handoff — same-runtime role passes

- Intake: incident `ted-approved-work-courier`, parents `ted-route-2214552-dm2678856` and `ted-route-2214569-dm2678857`. Michael approved implementation, but the print runner imposed prepare-only and empty MCP settings. Return point: each exact saved Claude UUID and original personal message/hash. Acceptance: same conversation opens by a genuine Remote Control URL, receives task JSON and available sources, exposes native tool approval and does not require TED to approve again. Missing source/tool access must be described inside the provider conversation.
- Research: native Claude account connectors already authenticate AdPulse, Drive and Gmail; the isolated supported Google Ads bridge is read-only. No tokens are copied. Codex already has its native app-server conversation path.
- Engineering / skill maintenance: policy v4 carries personal implementation intent without interpreting action details. All new Claude work uses an interactive PTY under the existing isolated systemd worker. Task JSON includes name, description, exact personal instruction/hash, Discussion, original HTML source links, available snapshots and missing-context notes. Missing context or connector profiles no longer prevent opening the conversation; fallback limitations are explicit. Existing admissions remain immutable. Root-only explicit recovery resumes completed draft-only approvals, preserving their original UUID and receipts.
- QA: personal vs agent/AI-authored instructions, immutable policy-v3 verification, same-session resume, no print-only execution, missing-profile conversation fallback, full/partial Remote Control URLs, and atomic heartbeat state. Interactive status is not completion; the process holds the existing per-client writer lock. A 24-hour lease bounds unattended session lifetime. The host supervises process health and fresh heartbeat, without replaying mutations.
- Security: exact client/task roots, root-owned recovery marker bound to the original instruction digest and client, no duplicate recovery admission, existing systemd isolation, registered-workspace trust only, no automatic answers to tool/auth prompts, AdPulse mutation set to ask, no generic Bash or silent Google Ads mutation capability. Missing business evidence remains a Claude question, not a fabricated operation.
- Release: update canonical source and relevant versions/catalogue descriptions, scoped live backup and hash verification, and feature-branch push. Do not merge main. Preserve unrelated weekly-brief edits and the five unrelated prospect-sitemap learnings. Recovery explicitly authorised by Michael in this conversation; no business mutation is executed by the repair operator.

Live acceptance: both original local Claude UUIDs resumed, without creating a fresh task or replaying a business mutation. Morr Remote Control `session_017LCbxVDtXbF5PKztv58zj6` reached a real Drive-read approval; EHP `session_017nXS8uA6e2jzphW3pJoPop` began the linked Gmail investigation. TED posted genuine links on both original tasks, read back as messages dm2678869 and dm2678868. The first plain-PTY startup produced no forwarded user/model event in either native conversation; a guarded startup-only recovery replaced it with a private tmux terminal inside the same systemd isolation. No account action was replayed. The worker terminal socket stays in the selected run directory; the wrapper never answers tool approvals. Fifty-four task/router/terminal/delivery regressions passed, including a simulated native tool-approval screen proving it receives no automated keystrokes.

### Registry admission recovery
The workspace registry accepts the original generated marker and the known curated marker. Merge preserves existing guidance and entries, appends missing workspaces, and rejects unknown ownership or conflicting workspace paths. Failed admissions must not claim a saved provider session without a thread ID.

For the exact pre-launch registry failure, an authorised host administrator can run `python3 /usr/local/libexec/lhm-task-router/recover_admission.py ted-route-2216403-dm2679721` after installing the reviewed source changes. Recovery re-verifies the personal instruction and context, excludes existing sessions/results/drafts, locks the dispatcher, publishes and reads back the merged registry, then launches the original prepared request once. It never deletes or re-provisions the task directory. A partial recovery remains visible and requires inspection before any further retry.


## Specialist agent capability contract (2026-10-27)

New Claude requests carry the registered `agent`, `entry_skill`, required and optional skill and
connector lists, and capability contract version 1. These are derived centrally and included in
preview, immutable intake and task-context JSON. No source message can name an executable or a
connector URL. Historical intake remains byte-compatible on re-verification; the worker derives
and records its startup contract without changing the saved authority.

`capabilities.py` verifies enabled user plugins and readable agent/skill files, fingerprints their
contents, then probes MCP health as the worker UID with the task CWD, launch settings and MCP
configuration. Both use `--setting-sources user` plus explicit task settings so project/local
settings cannot silently change plugin selection. The connector allowlist is part of readiness: account-level login alone is not
sufficient. The GoogleAds launch-only stdio server is checked with initialize/tools-list, never
GAQL or a mutation. Health checks create no task model turn and export no credentials. The task
still verifies live account identity and evidence when work starts.

`worker.py` saves `capability-preflight.json` to both task and run. Missing requirements return
`status=failed`, `failure_kind=blocked_on_capability`, the exact missing capabilities, no new
session ID and no delivery claim. Legacy offline launch modes also fail closed because their
strict empty MCP configuration cannot expose the declared dependencies. Existing TED failure reconciliation preserves the original
task; capability repair and an authorised resume are separate from production replay. Optional
capabilities do not block independent work. The main agent is loaded with `--agents`/`--agent`;
Skill and ToolSearch remain available and mutation tools keep native approvals.

Google Ads monthly review requires the Google Ads Lead, monthly-review and BasicOps skills,
and BasicOps/Drive/GoogleAds/AdPulse connectors. Gmail and Fathom are checked as optional unless
explicitly required by the task intent. The settings allowlist adds the already-connected
BasicOps and Fathom endpoints; no OAuth scopes, credentials or mutation auto-approval are added.

Dry Eye regression, read-only staged candidate: existing launch settings blocked BasicOps and
Fathom. Candidate settings made all six checked connectors available; required skills/Lead passed.
The installed older marketing plugin lacks the optional google-ads-implementation skill; that
remains visible as unavailable and a dependent implementation task must not proceed without it.
No Claude task, campaign action or email was launched by these probes. Startup checks outside the
systemd sandbox are diagnostic evidence; post-install acceptance must repeat under the real worker.

Rollout requires explicit deployment approval. Install the new capabilities module alongside both
copies of router.py (host and TED profile), worker.py, dispatch.py, interactive.py and the additive
launch settings, with backups and exact hashes. Reload TED only after both module copies exist.
Do not restart or replay active tasks. Smoke-test the real worker with an isolated no-model
preflight, then a separately authorised new/resumed task; verify the named agent and entry skill
from its startup/transcript before claiming live task acceptance. Roll back the same files and
reload TED, retaining all task drafts, requests, reports and sessions.

## Claude handover defaults

TED starts Claude conversations and draft workers with the pinned model `claude-opus-5-5`, low reasoning effort, and `acceptEdits` permission mode. These startup flags also apply when TED resumes a saved conversation. File edits are accepted automatically; existing connector approval rules still apply. Claude Code must support Opus 5.5 (v2.1.280 or later) before rollout.

## GA4 and Fathom handover connections

The handover allowlist includes the official Fathom connector (`https://api.fathom.ai/mcp`) and the existing local `analytics-mcp` GA4 server. Fathom uses the Claude account connection. GA4 uses the `analytics-mcp` entry in the installed `voyager-review.mcp.json` launch profile; reuse the existing entry from `google-ads-review-readonly.mcp.json`, including its existing worker-owned authentication environment. Do not put credentials into source or copy another runtime's authentication. Preserve the GoogleAds entry and other live settings when updating this profile. The installer leaves the local MCP launch profile intact.

Verification must use the handover settings and worker identity. Check Fathom with `claude mcp list`. For the local GA4 server, test MCP initialize, tools/list and the read-only `get_account_summaries` call; the Claude connector-status list may omit local servers supplied through the launch flag. Report authentication failures separately from allowlist omissions. Existing sessions need a fresh handover or reconnection before newly available tools can be assumed.

Live verification on 2026-11-07 (Australia/Melbourne): Fathom reported Connected; GA4 initialization, tool discovery and account-summary read passed under claudeworker. No client reports or transcripts were retrieved for this check.

## Registered hosted-session tracking

Explicit hosted requests can adopt an existing independently verified session via
an exact root-controlled `hosted_bindings` entry. See `hosted_dispatch.py` for its
binding fields. Evidence is read only from the supervisor's root-owned
`hosted-evidence/<request_id>.json`; providers have no callback write access.
The durable reservation prevents duplicate executors across restarts. Ted uses the
same status and idempotent handback machinery, with the genuine hosted session URL.
Unregistered Cloud requests and unsupported Antigravity session URLs remain gated;
this adoption path does not claim unattended launch or connector provisioning.
Use `prepare_hosted_repair.py` for the observed drifted installation, not install.py.

## Native unattended Codex Cloud

`codex_native_cloud.py` adds an exact registered, read-only repository launch via
pinned official CLI 0.179.0 and a non-root transient systemd worker. Durable
reservation precedes submission, and ambiguous launches require reconciliation.
This is distinct from adopting an existing session. No native binding is enabled
by installation alone. See [NATIVE-CODEX-INSTALL.md](NATIVE-CODEX-INSTALL.md) for
verified provider behavior, source/config limits, the eleven-file scoped rollout
and rollback. Existing mhealth adoption remains unchanged.
