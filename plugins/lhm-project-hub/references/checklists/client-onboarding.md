# Client Onboarding Checklist Contract

Use [sale to delivery](../sales-to-delivery.md) and the client records Readiness, Access register and Checks layout. Map the following content into `20 Clients/<Client>/project-management/Onboarding.md`. Use the handover and purchased services to generate detailed checks. Preserve the instantiated file as version-stable client state.

## Required properties

- Type: `client-onboarding`
- Status: `active`
- Client link
- Overall owner: Kristalyn
- Current phase
- Started, created and updated dates

## Partner-managed finance applicability

For Marlon-sold clients, record Marlon as finance owner and LHM billing as `N/A — partner-managed`. Do not create Josephine billing work or infer that payment is complete. Start with Kristalyn at Client Contact & Strategy unless later progress is verified. The seven gates below are the reference model, not a requirement to create inapplicable cards. If Michael removes the separate service-kickoff card, preserve readiness checks in Obsidian and link actual delivery work.

## Top-level gates

- [ ] Michael handover and client introduction completed.
- [ ] Applicable payment/clearance check completed; invoice setup only where LHM owns billing.
- [ ] Kristalyn welcome email and strategy call completed.
- [ ] Required access and assets confirmed.
- [ ] Tracking and configuration confirmed.
- [ ] Purchased services kicked off.
- [ ] Client onboarding completed.

## Detailed checklist sections

### Handover and client contact

- Verify the sales handover and Michael's delivery brief.
- Verify Michael's client introduction was sent.
- Draft and confirm Kristalyn's welcome email.
- Confirm the practice-side contact for access, assets and feedback.
- Ask or confirm the client’s expected website go-live timeline when a website is in scope. Record requested timing separately from prototype-review meetings and agreed delivery dates; assess scope, dependencies and capacity before committing.
- Kristalyn schedules and coordinates the strategy call; include Michael when strategic decisions require him.
- Reuse completed interviews, existing packs and sourced Brain notes; do not create retrospective preparation tasks. For an upcoming session, create or reuse the nested `Prepare playbook strategy session` BasicOps task beneath the strategy-call top-level subtask. Assign Michael when he owns strategy/session leadership or Kristalyn when preparation has been explicitly delegated; confirm rather than guess when ownership is unclear.
- Run `lhm-marketing-hub:playbook-strategy-session` and save/link the tailored themed meeting pack and ChatGPT/Hermes meeting-coach prompt before the call.
- Verify the preparation task's discussion, parent, owner, due date or explicit unset state, linked artefacts and handoff to the session leader. Ask whether it should be moved to the assignee's personal board; never move it automatically.
- Complete the strategy call and record its decisions.
- Create or link the client campaign/project record: the canonical project brief or service record that turns the call decisions into delivery scope.

### Payment and billing

- Confirm signed scope, price, billing contact and payment arrangement.
- Resolve direct-LHM versus partner billing and the immediate owner. Issue an invoice only when LHM owns that work. When no LHM invoicing is required, mark invoice/collection setup N/A and keep partner receipt questions with Marlon, outside LHM billing. Unknown payment stays unconfirmed.
- Include GoCardless only when it applies to the agreed arrangement.
- Record clearance to proceed or the approved exception.

### Access, assets and configuration

Generate only the checks required by purchased services. Candidate branches include website/CMS, hosting, cPanel, domain/DNS, brand assets, GA4, GTM, GSC, Google Ads, GBP, Meta, booking platform, call tracking, Clarity, forms and CRM. For each included item, record owner and verification method.

### Website-specific intake (conditional on scope)

- Coordinator: confirm the existing website URL, actual CMS/builder or custom implementation, hosting provider, domain/registrar and authorised access. Do not label a host-provided builder as WordPress or a custom-coded site without evidence.
- Coordinator: collect existing logo/brand files and newly available professional photographs, original downloads and usage rights. Reuse the verified work folder and record assets received versus merely requested.
- Coordinator: resolve requested Cloudflare and GitHub setup, ownership, current accounts/repository and technical executor; record readiness and verified links. Never require these platforms for every client. DNS cutover, access grants and deployment retain their own authority boundaries.
- Specialist (Jaimee where assigned): verify GA4/GTM/GSC and the actual booking platform (for example Cliniko), current installation and supported measurement route. Analytics presence or booking-link clicks do not prove completed-booking tracking. Record missing setup, implementation and tested events separately; define baseline/new-booking measure with the commercial owner.
- Record each branch as requested / access verified / configured / tested, with evidence and remaining gaps. Do not mark live tracking complete from instructions or access alone.
- Create separate coordination tasks only for distinct owners, deliverables or approval boundaries. Keep the enduring Web Projects card separate. Nest only onboarding coordination under the applicable existing gate, preserving applicable top-level checks; use basicops-task-manager, deduplicate and ask before personal-board moves.

### Service kickoff

For every purchased service, record the kickoff skill, destination BasicOps task, delivery owner, initial schedule, next action, connected Drive folder and any explicit deferral.

## Applicability and verification

- Never assume a candidate branch applies merely because it appears here.
- Never omit an uncertain branch silently; confirm and record `N/A — <reason>` when it does not apply.
- If no tracking or configuration branch applies, complete the top-level gate only after recording `N/A — no tracking/configuration required for purchased scope` with human confirmation.
- Tick only after explicit human confirmation or successful system verification.
- Log every completed, deferred, failed or reconciled action with its date and evidence. Keep one current operational state: update superseded owners/instructions in place and preserve the prior decision in a dated history, without overwriting unrelated changes.

## System boundary

- Obsidian: detailed checklist, evidence, decisions and durable state.
- BasicOps: five phases, only applicable tasks from seven reference gates, immediate owner and next action.
- Google Drive: assets, working files and deliverables.


### Partner route precedence

For Marlon-managed sales, finance remains with Marlon and LHM billing is N/A. Unknown receipt may be recorded and referred to Marlon, but must not become an LHM payment gate or a Josephine assignment. Start/resume Client Contact & Strategy with Kristalyn or the evidenced later phase. This partner exception overrides generic payment-check wording above; retain only applicable tasks and preserve omitted-gate reasons in Obsidian.
