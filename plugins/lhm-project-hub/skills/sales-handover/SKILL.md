---
name: sales-handover
description: "Hand a newly closed client from Michael or Marlon into LHM delivery. Use after a sale closes or when the user says 'sales handover', 'handover to KP', 'we signed a client', 'closed a deal', 'new client handover', or 'hand this client over'. Captures sales context in canonical Obsidian records, drafts Michael's client introduction, creates one client-level card on the BasicOps *Client Onboarding board assigned to the applicable immediate owner, adds scope-applicable top-level checks, and hands the detailed workflow to client-onboarding."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Sales Handover

Route every BasicOps creation or mutation through `lhm-project-hub:basicops-task-manager`. This skill prepares the handover-specific payload; the shared skill owns wording, approval, deduplication, mutation and verification.

Capture what sales knows and start the approved Obsidian-first client-onboarding flow. Read the supplied sales email, sales and strategy transcripts, existing Brain and canonical records before asking questions. Build a known / partial / missing evidence map; ask only material unanswered questions, one at a time. If the operator says “use those sources” or “go ahead”, continue from available evidence and record gaps rather than restarting a fixed interview. An inaccessible source is a gap, not a reason to ask for facts already supplied elsewhere.

## Partner/Marlon clients — finance ownership and applicable tasks

For a client sold by Marlon, Marlon manages the finances. Record `Finance owner: Marlon` and `LHM billing: N/A — partner-managed` in the handover and onboarding note. Do not create or assign Josephine an invoice/payment task, introduce her as billing contact, request payment, or put the parent in Josephine's billing queue. This routing decision does not prove payment was received; keep receipt status unknown unless supported by evidence. Refer commercial questions to Marlon without making them an LHM billing gate.

For this route, start the parent in `2 — Client Contact & Strategy`, assigned to Kristalyn, unless verified progress places it in a later phase. Michael's introduction remains a separate applicable check. Apply this exception wherever the default below says Josephine, Payment & Billing or exactly seven subtasks. Preserve the five board phases and seven reference gates as the general model, but create only applicable tasks. Keep omitted gates in Obsidian with their reason; never mark unperformed work complete.

When Michael explicitly removes the separate `Purchased services kicked off` task, retain service-start readiness in the Obsidian completion checklist and link the actual delivery task instead. Do not recreate the removed card. A website sitemap/prototype task is a distinct delivery outcome owned by the confirmed strategist; it does not reinstate a generic kickoff card.

When reconciling an existing Marlon client, inspect the parent, billing task and discussions. Propose cancellation (not completion or deletion) of unnecessary open LHM billing work and reassignment of a billing-owned parent through basicops-task-manager. Preserve legitimate billing history and unrelated admin work. Do not bulk-change clients whose sales route is unverified.

## 1. Confirm the sale

Confirm the client name, purchased services, fee, add-ons, payment arrangement and whether the client is genuinely new to LHM. Validate standard recurring pricing against `references/team-roster.md`; preserve explicitly agreed exceptions and flag contradictions rather than silently correcting them.

If an existing client has bought a new project, do not run new-client onboarding. Create an internal project handover and route to the applicable service kickoff.

## Commercial route and ownership

Resolve direct LHM versus partner/Marlon work from the evidence. For direct LHM billing, Josephine handles applicable invoice/payment setup. When the operator confirms no LHM invoicing for a partner sale, mark invoice issuance and LHM collection setup N/A; do not issue a duplicate invoice or force GoCardless/Xero setup. Record any remaining payment-status check with the partner, coordinated by Kristalyn unless another owner is explicitly retained. Keep unknown payment unconfirmed; human receipt confirmation must identify who confirmed it, without claiming bank verification.

Resolve ownership once and propagate corrections to Current Projects, Onboarding, handover, BasicOps parent/checks and email recipients. “KP coordinates everything” replaces stale operational ownership; do not merely append a contradictory note. Retain source/decision history in a dated log. Preserve genuine unresolved conflicts rather than silently choosing one. No paid status, phase advancement or broad production clearance follows from an N/A invoice branch.

## 2. Create or locate canonical Obsidian records

Follow `references/folder-convention.md`. Use the LHM Obsidian vault, not Google Drive Markdown, for durable context and state:

- `20 Clients/<Client>/<Client>.md`
- `20 Clients/<Client>/Current Projects.md`
- `20 Clients/<Client>/Goals.md`
- `20 Clients/<Client>/project-management/Handover YYYY-MM-DD.md`
- `20 Clients/<Client>/project-management/Onboarding.md`

Google Drive remains the asset, working-file and deliverable store. Never copy credentials; reference the approved password-manager entry.

## 3. Gather sales evidence

Pull the recent sales call from Fathom when available and obtain the proposal or GHL deal notes. If the call cannot be retrieved, ask the salesperson for the notes and state the gap.

Ask the salesperson only the remaining material questions, one at a time; skip answers already established in the evidence:

1. What exact promises or commitments were made?
2. What client communication preferences or quirks matter?
3. What risks or sensitivities should delivery know?
4. What has the client tried before, and why did it fail?

Keep important wording close to verbatim. Ask follow-ups when an answer is thin.

## 4. Write the handover

Use `references/templates/handover-doc.md`. Record:

- Package, fee, add-ons and payment arrangement.
- One block per purchased service with an explicit success outcome.
- Client contacts and approval path.
- Promises, risks, preferences and failed prior approaches.
- Access references without secrets.
- The first three dated actions.
- Kristalyn as overall onboarding owner, the verified immediate owner from the commercial route, and Michael's retained decisions. Josephine owns applicable direct-LHM billing, not every partner handover.

Merge confirmed facts into the client overview and Goals without overwriting conflicting existing content. Record unresolved contradictions explicitly.

## 5. Initialise the detailed Obsidian onboarding checklist

Create or update `project-management/Onboarding.md` from `references/checklists/client-onboarding.md`.

- Include all universal checks.
- Include only service-specific access, configuration and kickoff checks that apply to the purchased scope.
- Mark confirmed non-applicable branches with the reason; never silently omit uncertainty.
- Record the five top-level phases and the seven top-level gates separately from the detailed checklist. Treat Michael's handover/introduction and the applicable payment/clearance check as the two parallel checks required to leave Phase 1. Mark invoicing N/A when it does not apply; keep any unresolved payment check open.
- Start at `1 — Payment & Billing`; Kristalyn is overall owner. Resolve the immediate owner from the commercial route above. No invoicing required does not imply paid or clearance granted.

Update `Current Projects.md` with separate `Overall owner: Kristalyn` and `Immediate owner: <verified immediate owner>` fields, plus the current phase, next action and onboarding-note link.

## 6. Create or migrate the BasicOps onboarding card

Use the BasicOps project `*Client Onboarding` (project ID `68921`), not `*Client Flow`.

1. Find a matching onboarding card on `*Client Onboarding` and search older client-flow tasks before creating anything.
2. Reuse or migrate the existing client-level task when one exists; never create a duplicate.
3. Use the title and Description/Discussion rules from basicops-task-manager; record the client-level onboarding outcome without creating a competing format.
4. Place it in the first unresolved phase, assign the verified immediate owner and record Kristalyn as overall owner in the governed metadata/Discussion. Do not leave a non-applicable billing assignment blocking the coordinator.
5. Link the canonical Obsidian onboarding path and Google Drive client folder.
6. State one immediate next action and exact blocker or `none`.

Create or reuse exactly these top-level subtasks:

- Michael handover and client introduction completed — Michael.
- Applicable payment/clearance check completed — verified owner (Josephine for direct LHM billing; Kristalyn coordinates partner confirmation where billing is not LHM-owned).
- Kristalyn welcome email and strategy call completed — Kristalyn.
- Required access and assets confirmed — Kristalyn.
- Tracking and configuration confirmed — Jaimee or the applicable specialist.
- Purchased services kicked off — Kristalyn.
- Client onboarding completed — Kristalyn.

BasicOps carries only these top-level checks, current phase, immediate owner and next action. Detailed, conditional checklists and evidence remain in Obsidian.

If BasicOps is unavailable, print the exact parent card and seven subtasks as manual instructions and leave the intended BasicOps write pending in the Obsidian onboarding log.

## 7. Draft communications

Prepare but do not send:

- First, an internal handover email to the verified coordinator and salesperson/partner, with the applicable specialist (for example Jaimee for analytics). List each owner's actions in dot points. Include Josephine only when her work applies.
- Then Michael's client introduction email introducing Kristalyn and the applicable specialist. Copy the actual partner when appropriate; do not introduce billing staff by default. Use the shared email templates below.
- Human-sent WhatsApp team notification.

Use [welcome and handover email templates](../../references/templates/welcome-access-email.md) and preserve the latest approved text, recipients and availability/timing. Distinguish tentative targets from commitments. Keep internal commercial discussion out of the client introduction unless requested. Resolve actual deliverable links and existing access; do not broaden sharing without authorisation.

Draft-ready, approved, sent and provider-verified are separate states. Explicit approval to send the exact reviewed email authorises that send only. Verify SENT and recipients, record its link, then complete only the corresponding check. Do not mark `Michael handover and client introduction completed` from an internal email, draft or task assignment.

## 8. Hand off

Finish with `Handover complete. Next: run lhm-project-hub:client-onboarding` and name the verified resume phase. For Marlon clients, use Client Contact & Strategy or the evidenced later phase, not the LHM billing queue.

## Rules

- Obsidian is canonical for detailed state and evidence; BasicOps is canonical for visible assignment, stage and next action; Google Drive holds assets and deliverables.
- Client-facing emails are drafts only.
- Tick items only after explicit human confirmation or successful system verification.
- Never fabricate dates, data, access or completion.
- Never create the same live onboarding or delivery task twice.
- Ask the sales interview questions one at a time.


### Partner route precedence

For Marlon-managed sales, finance remains with Marlon and LHM billing is N/A. Unknown receipt may be recorded and referred to Marlon, but must not become an LHM payment gate or a Josephine assignment. Start/resume Client Contact & Strategy with Kristalyn or the evidenced later phase. This partner exception overrides generic payment-check wording above; retain only applicable tasks and preserve omitted-gate reasons in Obsidian.
