# Client Onboarding Checklist Contract

Instantiate this structure into `20 Clients/<Client>/project-management/Onboarding.md`. Use the handover and purchased services to generate detailed checks. Preserve the instantiated file as version-stable client state.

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
- [ ] Invoice and payment setup completed.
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
- Create or reuse the nested `Prepare playbook strategy session` BasicOps task beneath the strategy-call top-level subtask. Assign Michael when he owns strategy/session leadership or Kristalyn when preparation has been explicitly delegated; confirm rather than guess when ownership is unclear.
- Run `lhm-marketing-hub:playbook-strategy-session` and save/link the tailored themed meeting pack and ChatGPT/Hermes meeting-coach prompt before the call.
- Verify the preparation task's discussion, parent, owner, due date or explicit unset state, linked artefacts and handoff to the session leader. Ask whether it should be moved to the assignee's personal board; never move it automatically.
- Complete the strategy call and record its decisions.
- Create or link the client campaign/project record: the canonical project brief or service record that turns the call decisions into delivery scope.

### Payment and billing

- Confirm signed scope, price, billing contact and payment arrangement.
- Issue the invoice and record payment status.
- Include GoCardless only when it applies to the agreed arrangement.
- Record clearance to proceed or the approved exception.

### Access, assets and configuration

Generate only the checks required by purchased services. Candidate branches include website/CMS, hosting, cPanel, domain/DNS, brand assets, GA4, GTM, GSC, Google Ads, GBP, Meta, booking platform, call tracking, Clarity, forms and CRM. For each included item, record owner and verification method.

### Service kickoff

For every purchased service, record the kickoff skill, destination BasicOps task, delivery owner, initial schedule, next action, connected Drive folder and any explicit deferral.

## Applicability and verification

- Never assume a candidate branch applies merely because it appears here.
- Never omit an uncertain branch silently; confirm and record `N/A — <reason>` when it does not apply.
- If no tracking or configuration branch applies, complete the top-level gate only after recording `N/A — no tracking/configuration required for purchased scope` with human confirmation.
- Tick only after explicit human confirmation or successful system verification.
- Log every completed, deferred, failed or reconciled action with its date and evidence.

## System boundary

- Obsidian: detailed checklist, evidence, decisions and durable state.
- BasicOps: five top-level phases, seven top-level checks, immediate owner and next action.
- Google Drive: assets, working files and deliverables.
