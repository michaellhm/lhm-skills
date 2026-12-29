# Update a pending review and continue Planned Work

Use this procedure in the owning Planned Work chat for a specifically authorised queue. Treat execution, review delivery and human approval as separate states. A scheduled read, a due date, a decision returned by the helper or a worker’s claim confers no new authority. Honour current holds and the limits on each task. Use the existing BasicOps task manager and original task.

## Reconcile the exact revision

1. Verify the requested outcome against the actual latest artefacts and independent checks. Use a stable revision such as the commit or an artefact digest. Avoid volatile timestamps. A partial comparison, substitute draft or failed check cannot stand in for the requested work.
2. Read the original task, current owner, due date, internal visibility, pending reviewers, review message, attachments and all relevant replies. Verify authorship and the pending decision. Distinguish changes to the same deliverable from unrelated requests. A new human decision, changed ownership, unresolved reply or uncertain prior write needs reconciliation before another write.
3. For Michael’s authorised internal handbacks, verify Michael Colman alone as the requested reviewer. Preserve unrelated reviewers, assignment, deadline and status. For a genuinely first handback with no review or competing request, use BasicOps `request_review` once. Record the returned review message ID. Never close, submit, approve, withdraw, replace or reopen a review to refresh it.
4. For a newer verified revision on the same pending review, use `update_message` on the original review message that the authorised account owns. Read it immediately before writing. Put the current revision first with what changed, tests and limits, team-safe evidence and a short decision checklist. Preserve earlier scope as history, outstanding decisions, attachments and human contributions. Preserve message formatting using one supported format. Omit the attachments field unless the tool requires the complete existing list. Never put private paths or private evidence in a shared task.
5. If a confirmed tool limitation prevents that edit, check for any successful write again. Only when authorised, add one versioned `create_reply_in_message` on the same review. Disclose when only a reply was possible. An access denial, timeout, changed human text or ambiguous response is not a reason to post a fallback. Read back first. If native state is unclear, leave it open and report once.
6. Read back the exact saved summary and checklist, review ID, task, still-pending reviewer, attachments, replies and unchanged ownership and deadline. Confirm the latest revision is actually visible. For unchanged work, including a verified reply already delivered, make no new edit or request. Update the matching team-safe Obsidian project note and verify it. Record the checks and private evidence in the private register. Separately verify a single authorised Daily Flow FYI for that material revision. Use the established relay only with direct permission. Keep each receipt keyed by task, review and revision across dates. Resume only missing steps after a restart.

## Choose the queue policy

For explicit [Workshop supervision](supervised-work.md), use the supervised checker for all starts. Keep the review safeguards above. The following immediate advance policy and stdin queue decisions apply only to ordinary queues.

## Advance in the same run

At every handback or confirmed blocker, refresh the selected queue and the permitted time window. Keep the original task pending for the reviewer. Save a separate next check for missing delivery receipts. A human decision or a blocked handback must not occupy the execution slot. Skip done, deferred, held, unauthorised and already delivered work. Recover a running or uncertain execution before starting anything else. Otherwise take the first fresh eligible item in the agreed order, check authority again and perform its next allowed step immediately. Record the transition, reason, evidence and first actual result. Continue until work is running, the authorised window closes or there is no eligible item. Never loop on unchanged state, invent backlog work or expand provider, budget or publishing authority.

New actionable feedback re-enters the queue once for its own revision after scope checks. A pending human review alone never reopens work. Review the transition and any incomplete deliveries at the end of the day.

## Check the decision locally

Run `python3 -B scripts/review_queue.py` from this skill with a minimal JSON object on standard input for the review and queue decisions. Keep evidence outside the helper. It performs no writes or provider calls. Verify the live conditions independently before following any action. A hold on the handback still allows the next eligible task.

```json
{
  "handback": {
    "task": "website", "revision": "v2", "supersedes": "v1", "reviewer": "owner",
    "authorised": true, "internal": true, "verified": true, "fresh": true, "uncertain": false,
    "review": {
      "id": "review-1", "task": "website", "reviewers": ["owner"], "pending": true,
      "revision": "v1", "same_deliverable": true, "ours": true, "conflict": false, "editable": true
    }
  },
  "queue": [
    {"task": "website", "state": "awaiting_review"},
    {"task": "next", "state": "ready", "authorised": true, "fresh": true}
  ]
}
```

Use string IDs, including for numeric keys. Omit handback for queue-only checks. Set review to `"absent"` and first to true only for a verified first request. Derive the live revision from the latest verified review text or linked reply. Set editable false only for a confirmed unsupported edit, and reply_allowed true only for an independently authorised fallback. Use uncertain for an unresolved write. Queue states are ready, running, uncertain, awaiting_review, handback_pending, done, blocked and deferred. Running or uncertain execution takes precedence. Ambiguous queues require reconciliation. For this example the expected decisions are update_message and continue with next. On readback the review becomes current. An already running next task must be reconciled, never launched twice.
