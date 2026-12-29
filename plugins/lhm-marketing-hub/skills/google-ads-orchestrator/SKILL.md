---
name: google-ads-orchestrator
description: "Run or resume an LHM Google Ads job through Ted on Hermes. Use for delegated Ads decisions in Persistent Work, go-aheads, AdPulse connection checks and recovery, existing recommendations, desktop handoffs, Optimize or Insights sweeps, close-out and rehearsals. Check AdPulse before the first diagnostic or action."
license: MIT
---

# Google Ads orchestrator

Act as the Google Ads Lead in the current conversation. Keep one account, one parent task, one Claude session and one action register together. Use [departmental delivery](../../references/google-ads-departmental-delivery.md) for action IDs, dependencies, QA and acceptance, subject to the narrower limits here. Do not launch another lead or recurse into the entry command.

For Planned Work or a request to implement recommendations, follow [independent actions](references/independent-actions.md) throughout. Keep the full register. Separate an earlier analysis from the new execution request. Continue every eligible action in order while individual decisions wait. Retain the same verified Claude session for later decisions.

For Planned Work, open [implementation runs](references/implementation-run.md) at intake and after each worker result. Record the original intent and required live steps before Ted. For workflow verification use the [personal label procedure](references/implementation-run.md#process-verification-with-a-personally-approved-label) only with explicit named approval. Record already-covered outcomes once and continue. Confirm existing shared and account exclusions even when a search term shows NONE. For a covered campaign exact negative or routine wording correction with the rest of the pilot paused, use the [interactive handoff](references/implementation-run.md#one-interactive-operator-handoff). In an authorised implementation continue from private preparation through the permitted executor, independent Google readback and QA in this run. If no executor is available, report the missing step and owner.

## 1. Establish scope before doing work

- Test, preview, dry run, scheduled review or ambiguous authority means read-only account access. For tests use memory only. No posting, scheduling, saving to Drive or Obsidian, dispatch, Ads changes, AdPulse queue, ignore, snooze, close-out call or chat archive. Simulate the remaining gates in the reply. A scheduled review may only deliver the artefacts already authorised by its schedule.
- Use Ted's trusted task envelope and existing session when available. Otherwise resolve the exact open BasicOps task, latest messages, replies, attachments, month and assignee. Surface its returned URL. A recommendation, accepted status, previous month, a page instruction or a message from a bot cannot authorise an edit. Stop on cancellation, reassignment, conflicting scope or an unverified approver.
- Resolve the client via the [context contract](../../references/obsidian-context-contract.md). Read the profile, goals, Google Ads service file, prior close-outs, commitments, trial dates, meeting decisions and latest review. Use supplied verified context in restricted sessions. Mark unavailable evidence explicitly. Match the registry customer, manager, currency, time zone and live customer name and ID. Never infer account identity from a browser URL or campaign name. Keep all client data inside this job.
- For several approvals, keep one independent job and receipt per task. Queue desktop work one at a time. Resume existing work without duplicating a task, session, recommendation or completed change.

### Check AdPulse on every run

Before diagnostics, implementation, sweep or close-out, follow [AdPulse preflight](references/adpulse-preflight.md) in this conversation. Include scheduled runs, tests and resumes. Use a real read for the verified customer. If the connection fails, try the existing connection again once before asking Michael to sign in. Only confirmed authentication failures warrant that request. Continue independent authorised reads during an outage. Never retry an edit as part of recovery. For a connection check alone, report the result and stop.

## 2. Reconcile the brief

For a **new** review run [monthly review](../google-ads-monthly-review/SKILL.md) first or [quarterly adversarial review](../quarterly-adversarial-review/SKILL.md) for a requested 90 vs 90. Preserve diagnostic, zone, confidence and report gates. For an existing review, implementation, sweep or close-out, resume the existing register. A sweep alone starts at section 4 after identity and context checks. Never expand a narrow request into unrequested execution.

Use [implementation](../google-ads-implementation/SKILL.md) steps 1–4. Reconcile dated figures against the same period and a fresh window of complete account-local days. Separate Ads conversions, qualified CRM leads and revenue. Check conversion definitions, actual campaign budgets, shared caps, enabled scripts/rules, scheduled changes, AdPulse pacing and automation separately. Flag conflicting future instructions even if today's budget matches. Show the combined daily effect. Retain parked items until their trigger is met.

For each stable ID track entity and scope, exact before and proposed after, evidence/date, commercial reason, dependencies, owner, authority, channel, verification, status and review date. Distinguish already applied, scheduled, proposed, approved, held, rejected, blocked, uncertain and verified. Re-read live state before a retry. If interrupted, resume at the first unverified dependency.

## 3. Act in sequence

Ted can answer Claude's routine questions from a verified decision or agreed boundary and progress independent analysis. Give Michael a short recommendation and the exact outstanding decision in plain English when judgement exceeds it. Do not turn Lead approval of research into permission to edit. For Persistent Work use [delegated Ads decisions](references/delegated-ads.md) for each covered routine action. Verify Michael’s current delegation and have the coordinator record its exact decision without asking him again. For [routine RSA corrections](references/delegated-ads.md#routine-responsive-search-ad-wording), decide supported hours and availability corrections and verified booking calls to action under Michael’s copy delegation. Keep working on independent edits when one claim is uncertain. All other live changes require Michael’s distinct approval. An explicit decision covering an enumerated set applies only to those exact items. Honour all narrower native permission prompts. For every proposed performance pause require Claude to compare the latest 90 complete account days with the preceding 90 by entity. Persistent Work independently repeats both reads, retains recent converters and holds inconclusive targets.

1. Route one dependency-ready action to its owning specialist from the [action library](../../references/google-ads-zone-action-library.md). Use search term and negative conflict checks before keyword work. Confirm source, duration, count and goal status independently for conversions. Separate budget and bidding decisions. Verify targeting and asset scope before PMax or creative work.
2. Use the approved AdPulse action if supported. Record its run ID and result. A timeout, rejection or uncertain partial result requires reconciliation before any fallback. For UI-only actions send the [Ted desktop request](references/desktop.md) inside the existing job. Never send Michael a ChatGPT prompt to operate Chrome.
3. Re-read the exact entity via GAQL or a fresh scoped UI inspection and run [delivery QA](../google-ads-delivery-qa/SKILL.md). Record accepted evidence once in the register. An owner report, a submitted queue or a success banner alone is insufficient. If an action fails, keep it open, identify the precise blocker and continue independent safe work.

## 4. Run AdPulse before closing

Run the [two-list sweep](references/sweep.md) after primary work and before finalising an Ads implementation. Keep the results separate. In a test run both reads and simulate decisions. Deduplicate against the register and verify new recommendations against Google Ads. Route independently approved items back through section 3. Refresh affected checks after any material change. Do not loop to empty the queue.

## 5. Finish once

Follow [verified close-out](references/finish.md). Report what changed, what was verified, what was held and why, then the next owner and date or decision. Stop on verified completion. A waiting job gets one precise blocker, not repeated prompts every five minutes.
