---
name: client-onboarding
description: "Run LHM's resumable new-client onboarding workflow. Use when the user says 'client onboarding', 'onboard [client]', 'continue onboarding', 'where is onboarding up to', 'billing setup', 'strategy call', 'client access', 'tracking setup', 'campaign master', 'design system', 'website prototype', or 'service kickoff'. Reads and updates the detailed, scope-aware Obsidian onboarding checklist first, then mirrors five top-level phases and applicable checks from the seven-gate model to the BasicOps *Client Onboarding board: Payment & Billing, Client Contact & Strategy, Access Assets & Config, Service Kickoff, and Onboarding Complete."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

**Onboarding evidence.** Before suggesting or applying a phase change, check the purchased scope against `70 SOPs/Client Onboarding.md`, the canonical onboarding checklist and every applicable prerequisite through the current phase. Read the latest parent and child discussions including replies and verify the underlying outcome or explicit owned exception. A Complete flag, checkbox, acknowledgement or parallel website work cannot clear a gate. Respect partner-managed billing exclusions without inferring receipt. When clearance is explicitly required, verify it with the responsible finance owner. Route contact and strategy to Kristalyn and configuration to the responsible specialist. Submit the ordered gates under the onboarding contract in `lhm-knowledge-hub:lhm-reconcile`. Hold missing or contradictory evidence privately with one precise question and owner. Never infer approval to move a card.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Client Onboarding

Route every BasicOps creation or mutation through `lhm-project-hub:basicops-task-manager`. This skill prepares the onboarding-specific payload; the shared skill owns wording, approval, deduplication, mutation and verification.

Resume a newly sold client's onboarding from canonical Obsidian state. This workflow is service-neutral: generate detailed checks from what the client purchased rather than assuming Google Ads, Maps, GoCardless or any other service applies.

## Partner/Marlon clients — finance ownership and applicable tasks

For a client sold by Marlon, Marlon manages the finances. Record `Finance owner: Marlon` and `LHM billing: N/A — partner-managed` in the handover and onboarding note. Do not create or assign Josephine an invoice/payment task, introduce her as billing contact, request payment, or put the parent in Josephine's billing queue. This routing decision does not prove payment was received; keep receipt status unknown unless supported by evidence. Refer commercial questions to Marlon without making them an LHM billing gate.

For this route, start the parent in `2 — Client Contact & Strategy`, assigned to Kristalyn, unless verified progress places it in a later phase. Michael's introduction remains a separate applicable check. Apply this exception wherever the default below says Josephine, Payment & Billing or exactly seven subtasks. Preserve the five board phases and seven reference gates as the general model, but create only applicable tasks. Keep omitted gates in Obsidian with their reason; never mark unperformed work complete.

When Michael explicitly removes the separate `Purchased services kicked off` task, retain service-start readiness in the Obsidian completion checklist and link the actual delivery task instead. Do not recreate the removed card. A website sitemap/prototype task is a distinct delivery outcome owned by the confirmed strategist; it does not reinstate a generic kickoff card.

When reconciling an existing Marlon client, inspect the parent, billing task and discussions. Propose cancellation (not completion or deletion) of unnecessary open LHM billing work and reassignment of a billing-owned parent through basicops-task-manager. Preserve legitimate billing history and unrelated admin work. Do not bulk-change clients whose sales route is unverified.

## 1. Load canonical state

Follow `references/folder-convention.md`. Read, in order:

1. `20 Clients/<Client>/Current Projects.md`.
2. `20 Clients/<Client>/project-management/Handover YYYY-MM-DD.md`.
3. `20 Clients/<Client>/project-management/Onboarding.md`.
4. The relevant purchased-service project files.

If `Onboarding.md` does not exist, instantiate it from `references/checklists/client-onboarding.md`, the handover and purchased scope. Preserve the instantiated checklist as the client's detailed execution state; future reference changes must not silently rewrite it.

Obsidian is authoritative when detailed state disagrees with BasicOps. Report the mismatch and reconcile BasicOps only after confirming the Obsidian evidence.

## Website intake and production handoff

For a newly sold website, follow [website intake and production](references/website-production-handoff.md). Capture sales and strategy calls separately, resolve the salesperson/payment route, prepare the internal handover and client next-steps email, then coordinate campaign master → required UI UX Pro Max design system → representative prototype. Reuse the existing website/task records. This is a delivery lane inside onboarding, not an eighth onboarding gate or automatic full-site launch.

## 2. Confirm the BasicOps parent card

Use `*Client Onboarding` (project ID `68921`). Find the client-level card and its subtasks. Search for and migrate an older `*Client Flow` onboarding card before creating a new one.

The parent card must:

- Follow basicops-task-manager title and Description/Discussion rules for the client-level onboarding outcome.
- Be assigned to the owner of the immediate next gate while Kristalyn remains overall onboarding owner in Obsidian and the governed metadata/Discussion.
- Sit in the section matching the canonical Obsidian phase.
- Contain one next action, one blocker or `none`, the Obsidian onboarding path and Google Drive client folder.

Create or reuse exactly seven top-level subtasks:

1. Michael handover and client introduction completed.
2. Applicable payment/clearance check completed (invoicing N/A when confirmed outside LHM).
3. Kristalyn welcome email and strategy call completed.
4. Required access and assets confirmed.
5. Tracking and configuration confirmed.
6. Purchased services kicked off.
7. Client onboarding completed.

Do not copy the detailed Obsidian checklist into BasicOps.

## 3. Resume the first unresolved phase

Use the first incomplete canonical phase:

### 1 — Payment & Billing

Immediate owner: verified billing/clearance owner; Josephine for applicable direct-LHM billing, Kristalyn for partner coordination when LHM does no invoicing.

Resolve whether this is a direct LHM or partner/Marlon sale from supplied sales evidence; ask one question if unclear. For a Marlon client, check whether he collected upfront. Explicit human confirmation of receipt can satisfy the payment check; record who confirmed and when without claiming bank verification. Do not send a duplicate invoice or collection request, force GoCardless, or leave Josephine blocking a paid deal.

Work the applicable billing checks in Obsidian. GoCardless is conditional, not universal. Michael's handover/introduction check runs in parallel but is also required to leave Phase 1. When no LHM invoicing is required, mark invoice/collection setup N/A and obtain any outstanding payment/clearance confirmation through the partner, coordinated by Kristalyn unless explicitly assigned otherwise. Advance only when both top-level checks are verified, or an explicit Michael-approved exception is recorded.

Kristalyn may coordinate welcome and scheduling in parallel. Keep the parent with the actual next owner. If LHM invoicing is N/A, do not leave Josephine assigned as a default blocker. Unknown partner payment remains an open confirmation, not an unpaid assertion or implicit clearance.

### 2 — Client Contact & Strategy

Immediate owner: Kristalyn.

Draft the welcome email for review. Confirm who at the practice will coordinate access, assets and feedback, and ask about the expected website go-live timeline when it is not already established. Keep the client’s requested timing separate from an agreed delivery date; record the answer and assess scope, dependencies and capacity before promising a launch date. A discovery or prototype-review meeting date does not establish a go-live expectation. Kristalyn schedules and coordinates the strategy call; include Michael when strategic decisions require him.

Before the call, create or reuse one nested BasicOps preparation task beneath `Kristalyn welcome email and strategy call completed`:

- Title: `<CLIENT LABEL>: Onboarding - Prepare playbook strategy session`.
- Invoke `lhm-marketing-hub:playbook-strategy-session` to read the client context and create the tailored themed meeting pack and ChatGPT/Hermes meeting-coach prompt.
- Assign Michael when the handover or canonical client record says he owns strategy or will lead the session.
- Assign Kristalyn when preparation or facilitation has been explicitly delegated to her.
- If ownership is not evidenced, do not guess. Make confirming whether Michael or Kristalyn owns preparation the first next step and leave the task uncreated until the owner is resolved.
- Use a confirmed internal preparation deadline when one exists. If only the meeting date is known, do not invent a due date; record that the pack must be reviewed before the call and leave the BasicOps due date unset pending an authorised date.
- Put the meeting pack, coach prompt and useful canonical source links in the task Description only as working URLs. Put the outcome, ordered steps, owner/handoff, dependencies and completion condition in Discussion.
- Treat the task as complete only when the tailored pack and prompt are saved, linked and ready for the session owner to review.
- On completion, hand off to the person leading the strategy call through the confirmed team channel.

Route the task through `lhm-project-hub:basicops-task-manager`. Use stable key `basicops:<client-slug>:onboarding:prepare-playbook-strategy-session`, deduplicate before creating, add its verified native BasicOps link to a clearly labelled linked-subtasks list in the strategy subtask's Discussion, verify the complete record, and ask whether the user wants it moved to the assignee's individual board. Never move it automatically.

If the strategy call already happened, read its supplied transcript and record the questionnaire answers rather than repeating discovery or creating retrospective preparation work. Keep sales promises separate from strategy decisions, preserve unresolved contradictions, and distinguish phrase preferences from approval of final copy.

Complete the call, record decisions in Obsidian, and create or link the client campaign/project record—the canonical project brief or service record that converts those decisions into delivery scope. Mark the BasicOps top-level check complete only after the preparation task, strategy call, recorded decisions and campaign/project record are verified.

### 3 — Access, Assets & Config

Immediate owner: Kristalyn for coordination; Jaimee or the applicable specialist owns technical checks.

Generate and work only the access, asset and configuration items required by purchased services. Verify access directly where connected tools allow. A request sent is not verified access. Record missing items with an owner and follow-up date. If no tracking/configuration branch applies, complete that top-level gate only after a human confirms and Obsidian records `N/A — no tracking/configuration required for purchased scope`.

Invoke `lhm-project-hub:hermes-client-onboarding` during this phase. Create or resume the canonical `_System/Hermes/clients/<client-id>/capabilities.json` preflight, mark only capabilities required by the purchased scope, and run the applicable real-boundary smoke tests. Discovered identifiers without a passing test remain `configured`; never promote them to `verified` from configuration or a sent access request alone. Do not advance to Service Kickoff while a required capability returns `client_onboarding_required` unless the service is explicitly deferred with an owner and reason in canonical Obsidian state.

### 4 — Service Kickoff

Immediate owner: Kristalyn.

For every purchased service:

- Run the applicable Project Hub kickoff skill.
- Create or identify its destination-board task.
- Confirm delivery owner, initial schedule and next action.
- Connect Obsidian, BasicOps and Google Drive records.
- Record an explicit deferral reason when a purchased service cannot start.

The onboarding card may overlap with destination tasks during this gate, but it must not repeat their delivery checklist.

### 5 — Onboarding Complete

Immediate owner: Kristalyn.

Complete only when every purchased service is underway or explicitly deferred and all earlier top-level gates are verified. Record the completion date in Obsidian, move the parent card to `5 — Onboarding Complete`, complete the final top-level subtask and parent card, and hand first-30-day client success to its follow-on checklist or recurring rhythm.

## 4. Work detailed items safely

For each detailed Obsidian item:

- Prepare drafts or tool actions first.
- Tick only on explicit human confirmation or successful system verification.
- Mark conditional items `N/A — <reason>` only after applicability is confirmed.
- Log the date, result and verification method.
- If a tool fails, leave the item open, record the failed write or verification and name who must retry.

Prepare editable internal handover and client introduction/next-steps emails for review using `lhm-inbox-hub:email-drafts` where available. Use a writing block when supported, otherwise show the full draft. Keep edits exact; verify recipients, especially the actual partner and coordinator. An explicit send instruction authorises the approved latest text through a supported sending tool; verify SENT and recipients before completing the introduction check. Draft approval does not authorise unrelated emails or task changes. A review-first instruction freezes those mutations until separately approved.

## Keep one current state

Read existing source evidence before asking questions. Skip known answers and reuse completed interviews and preparation assets. Follow an explicit “use the sources” instruction by recording remaining gaps rather than restarting discovery. A missing Brain/repo/prototype is a production dependency, not evidence that the interview did not happen; link the verified existing draft without inventing completion or forcing a new duplicate.

Apply ownership and billing corrections to current operational fields, actionable checklists, BasicOps assignments and unsent drafts together. Move superseded instructions to dated decision history; do not leave several competing “current” instructions. Verify the actual deliverable folder before linking, and reconcile moved folders without creating a replacement. Sharing and access changes require their own authority; a link alone does not prove access.

Prepare the internal team handover first, with named owners and dot-point actions, then the client introduction. Use the [email templates](../../references/templates/welcome-access-email.md), actual coordinator/specialist/partner recipients, known availability and qualified timing. Do not introduce Josephine when billing is out of scope. Verify the sent email and recipients before completing only its corresponding gate.

## 5. Mirror only top-level operational state

After a verified gate change:

1. Update `Onboarding.md` and `Current Projects.md` first.
2. Update the matching BasicOps top-level subtask.
3. Move the parent card to the new section.
4. Reassign the parent to the immediate next owner.
5. Update governed metadata and Discussion with phase, next action and blocker, following basicops-task-manager; keep working URLs in Description.

If the BasicOps update fails, keep the canonical Obsidian state, record the pending reconciliation and tell Kristalyn.

## Rules

- Rule of thumb: detailed, conditional checklists, evidence and applicability decisions live in Obsidian; BasicOps holds top-level gates, current phase, immediate owner and next action.
- Do not force Tier 1 Ads/Maps checks onto website-only or other differently scoped clients.
- Do not create duplicate onboarding or destination tasks.
- Keep the playbook strategy-session preparation task nested beneath the existing strategy-call top-level subtask; never add it as an eighth top-level onboarding gate.
- Credentials are references only, never plaintext.
- Never fabricate data, access, dates or completion.
- Instantiated client checklists are version-stable; propose reference improvements separately rather than silently rewriting active onboarding files.

## Shared-board accountability

Kristalyn owns Client Onboarding board accuracy and unresolved handoffs; the immediate assignee still owns the current action. During a weekly reconciliation, use the [Monday reconciliation contract](../weekly-web-project-brief/references/board-reconciliation.md). Require independent live onboarding coverage and verified evidence before stage changes. Summarise on the enduring onboarding overview, not every child task; verify all authorised writes.


### Partner route precedence

For Marlon-managed sales, finance remains with Marlon and LHM billing is N/A. Unknown receipt may be recorded and referred to Marlon, but must not become an LHM payment gate or a Josephine assignment. Start/resume Client Contact & Strategy with Kristalyn or the evidenced later phase. This partner exception overrides generic payment-check wording above; retain only applicable tasks and preserve omitted-gate reasons in Obsidian.
