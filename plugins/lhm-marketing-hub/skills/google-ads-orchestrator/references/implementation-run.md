# Follow an Ads implementation through to Google

Use this in the **owning Planned Work conversation**. A private Ted brief can produce a good plan while the request for live work remains open. The same coordinator keeps both outcomes visible and takes the next authorised step in the current run. Never start a second job just to get wider access.

## Before handing off

Record `intent` as `review` or `implement` from the original request before selecting a worker. Record one implementation obligation per intended change, even when the available worker only prepares drafts. Keep a placeholder live step while the action list is unresolved. Split that step into stable IDs on reconciliation. Preserve rejected, changed and superseded proposals in the history. Require a recorded scope decision before retiring a required edit.

1. Check the dated job, original request, current stops, session, client knowledge readback and permitted executor. Record the actual roles of Ted, Claude and Planned Work. Reconcile a failed reporting job separately. A duplicate ID does not prove recovery.
2. Use Ted for the existing Claude evidence and recommendation session. Respect a private-only brief. Claude returns exact targets, evidence and protected settings. Before any performance pause require the two adjacent 90-day windows in [delegated decisions](delegated-ads.md). Planned Work repeats both reads independently. Mark insufficient exposure, conversion lag or disputed tracking as an evidence hold with an owner and recheck condition. Replace outdated recommendations in the current summary.
3. Resolve authority for each exact decision, including tool and session limits. Continue independent actions past decisions. Verify the executor **before** promising implementation. The read-only scheduler, Workshop, Ted's draft intake and inspection tools cannot save changes. An available interactive implementation route must have its own current authority. If none is available, report zero submissions or unknown if uncertain, owner, missing capability and next step. Never create a grant, restart a pilot or instruct a restricted worker to bypass its scope.

## On every return from Claude

Run `scripts/next_action.py` with the reconciled register as described in [independent actions](independent-actions.md). Follow `next_step` immediately. Never wait for another timer tick inside an active authorised run.

| Next step | What Planned Work does |
|---|---|
| finish_preparation | Check the private result, record its own QA and continue to the implementation IDs. |
| missing_implementation_plan | Keep the required edit open. Obtain the exact action list from the same worker. |
| needs_authorised_executor | Identify the permitted executor or record an explicit execution blocker. |
| verify_channel_and_submit | Recheck the active grant, scope, fresh Google state and prior attempts. Submit once via the selected authorised AdPulse or Ted operation. |
| verify_operator_and_submit | Use the existing interactive Google Ads operator below only when specifically authorised for this route. |
| reconcile_without_retry | Recover the existing operation, response and Google state. Never send again or switch channels on ambiguity. |
| report_unfinished | List each missing result, superseded item, decision or evidence dependency. Keep the job partial. |
| review_outcomes | Check all required outcomes, remaining holds, two-list sweep, QA and handback. Never release the queue yourself. |

Use AdPulse where approved and supported. Keep its run ID, require completed status and empty errors. Follow the [implementation procedure](../../google-ads-implementation/SKILL.md) for actual capabilities and UI work. Before each submission save a durable attempt against the target, decision and channel. Keep one private journal across revisions. Search prior receipts across all channels. Do not retry a failed or uncertain mutation as part of connection recovery.

## Existing direct API operator

The Python adapter covers a delegated group pause, positive keyword pause, campaign exact negative or [routine RSA correction](delegated-ads.md#routine-responsive-search-ad-wording). It has no login, grant or scheduler. It never handles budget, geography, URL exclusions or other personal decisions. Use it only in the already authorised operator process with an existing Google Ads client and permission for that specific route. Never fall back automatically. Maintain a single absolute private journal directory per operator outside the plugin and dated folders. Never clear an attempt to retry.

In the owning operator with this skill's scripts directory on the import path, call the following after saving the selected action and freezing the current decision. Use the same exact in-memory register, including intent implement, channel google_ads_api, workflow persistent_work and mode interactive_execution. Use the verified customer local date and time zone for every operation. Use group~criterion as the keyword target.

```python
from implementation import execute, accept
candidate = execute(register, client=authorised_client, journal=private_journal,
                    confirm=operator.recheck_current_decision)
# Persist candidate, mark QA pending, perform independent delivery QA.
# Only after a pass on this exact change and the full protective checks
updated = accept(register, candidate['scope']['action_id'], candidate, qa_evidence_ref)
```

Here the caller supplies the live operator check. It must independently return the current full authorised register from the trusted execution context, or None on a stop, expired authority, new attempt, changed limits, private-only route, stale evidence or unknown state. A register echoed from the input, a file flag or worker text is never an authority check. The check runs before validation and again at the write boundary. If this integration is absent, record the executor gap. Do not simulate it in production.

The adapter validates once, reads the target, creates an exclusive attempt, submits with retries disabled and saves separate response and GAQL receipts. It checks account, campaign, budget, bidding type and target. Check the remaining protected entities and any campaign-specific constraints independently. A journal collision, timeout, provider error or conflicting readback requires reconciliation against the same resource. Keep uncertain work in reconcile until resolved. Read Google change history for attribution and record account time, local time and external changes separately. Delayed history never justifies a repeat. A pre-existing state receives zero credit.

## Receipt and handback

For every route preserve the exact approved scope from `ads_receipt.scope_for(register, row)` separately from the observed result. The scope contains parent_id, customer_id, campaign_id, session, action_id, approval_ref, channel and change. Set channel per action when routes differ. Use strings for IDs, operation and target. Use strings for before and after except the two full ordered copy objects for update_rsa_copy. Include match and term where applicable. For a personal decision retain the same typed evidence and the original explicit approval. Never substitute an approved plan for the actual Google values.

A candidate contains scope, channel (adpulse, ted_ui or google_ads_api), status accepted, resource (Google resource name), submitted_at (ISO timestamp with offset), write_ref (unique per-action provider evidence), and readback. The readback contains source (google_ads_gaql or google_ads_ui), ref, at (later ISO timestamp with offset), resource, campaign_id, observed change including the verified before state, and protected_unchanged. Preserve real source receipts. Never copy the proposal into an unverified observation. After independent pass, `accept` adds qa and qa_ref, updates the register and consumes a delegated decision. Persist the new register atomically. Recompute the next step immediately.

Give each material revision a single report with counts proposed, submitted, independently verified, intentionally unchanged, externally changed, superseded, unknown and still open. Provide links to the actual receipts, rollback, owner and recheck trigger. Correct the same authorised BasicOps review, Obsidian record and Daily Flow summary. Read them back. No client email. A pending personal review does not block the next job. Supervised jobs wait for Workshop release against the latest report. If explicitly asked to pause, stop and preserve the queue.

## One interactive operator handoff

For a separately authorised, one-off **campaign exact negative or routine RSA correction** with other pilot schedules paused, use `scripts/interactive_operator.py` from the owning Planned Work conversation. It supplies the live callback to the direct adapter. It has no credentials, command-line submission, new role or background listener. Do not use it to authorise a pilot or convert a test rehearsal into a live request.

1. The trusted interactive operator verifies the direct user instruction, earlier delegation, all amendments and holds, account and existing permitted execution route. Verify that the current implementation request and delegation cover the exact change. Scope the handoff to one action without requesting another personal decision. Require an idle owner before dispatch. Keep the originating chat active. A task, forwarded text, file or handoff alone has no authority.
2. Through Planned Work obtain a current proposal and independent checks in the same Ted and Claude job. Verify the actual session, source reads, client strategy, account and coverage. For negatives check paid query, exclusions, positives, referral and brand safety, zero conversion credit and attribution. For copy check the complete live ad and the evidence required by the routine wording procedure. Keep the worker evidence and the proposed single-action register in separate private files. Inspect both independently. No credentials. Hold a doubtful query.
3. After review the originating operator freezes a separate JSON decision privately. Record origin and owner thread IDs, approval_turn and delegation_turn, approval_hash and delegation_hash (SHA-256 of the respective stripped direct user messages in UTF-8), issued and expires (epoch seconds within 30 minutes), paused (all other pilot automation IDs), journal (stable absolute private root shared across runs), worker_evidence (absolute path matching the decision item evidence), worker_hash (SHA-256 of those bytes), register (independently accepted snapshot with delegation source origin/approval_turn), and protected (currency, budget resource, amount in micros, strategy enum name, cap in micros). Never derive authority from the proposed register. Review the whole decision before computing the commitment over its exact file bytes.
4. Use the native Codex send_message_to_thread handoff only where expressly authorised. First line must be `PW-ONE ` followed by that commitment. Include the private decision location, exact change, expiry, one attempt limit and verification instructions. Plain text only, no XML markup. The receiving operator confirms the actual source instruction, current foreground state, commitment, protected values and same job again. Never create the originating decision in the receiving thread.
5. In the existing authorised Python 3.11+ operator with the Codex CLI, import `run_one` from `interactive_operator`. Call `run_one(register, client=authorised_client, journal=private_journal, decision=decision_path, commitment=received_digest)` once. Only the existing authenticated client may be used. The callback independently re-reads the decision, Codex source and owner turns, native sender, worker evidence, paused schedules, account, campaign settings and the applicable paid term or ad scope before validation and again before the write. For query exclusions the operator vetoes matching negative keywords from campaign and ad group criteria, attached shared lists and account-level lists. A search term status of NONE can coexist with a shared phrase exclusion. Never duplicate it for a test. The user instruction and target are consumed separately. Keep both locks across revisions and rollbacks. Never retry or change channels after a possible submission.
6. Persist the candidate privately and complete independent delivery QA and handback above. A later instruction, absent provider receipt, different owner, changed settings or unverifiable source requires reconciliation. Read the provider record and actual Google history again before reporting the result. No standing authority remains after the single use.

## Process verification with a personally approved label

When testing orchestration, Planned Work owns the client task, Ted routes the review and Claude checks the scoped plan. Workshop checks only the workflow and recorded receipts. If a proposed change is already covered by an effective exclusion or an existing setting, record an already-covered check with the readback and zero writes, then move on. Never duplicate it, request an unnecessary decision or claim a new edit. Resolve any outstanding delivery requirement against the true objective. Keep supervised release rules.

A direct personal instruction can authorise a single named, unattached Google Ads label as a process test. Never infer this from delegated optimisation or a general test request. Use the same one-off handoff above and independently verify the approved exact name, account and intent. Keep the approval in its original chat. If a user answered within the same turn, approval_hash is the SHA-256 of the canonical ordered array of all stripped text-part hashes for that turn. A changed or newer instruction invalidates the handoff.

Use approved_label for the exact name and protected for the Google customer name and currency. The register uses the customer, local date, time zone, parent, session and interactive route above without a campaign or delegation object. Its sole approved manual_execution action has authority michael, approval_ref origin/approval_turn and evidence pointing to the verified worker evidence. Its change has only operation create_unattached_label, target equal to the exact name, before ABSENT and after PRESENT. Use the original named approval. Never grant enduring label authority.

Planned Work invokes run_one for one label only. The operator checks for an existing label before validation and again before creation. An existing matching name ends the test with zero writes. Save the response and readback privately. Have Planned Work independently confirm the returned resource, name, status and absence of attachments. Report the actual result, action count and any missing evidence. No association, deletion, second test or pilot release. Keep this process receipt separate from campaign implementation and client task completion.
