# Evidence contract

Use one JSON array of current provider snapshots as stdin, with no raw mail, transcripts, access tokens or credentials. Resolve the latest disposition across chats first. Hold conflicting snapshots of the same key for review. The planner never writes and its output grants no authority.

```json
[{
  "participant": "user-1", "client": "sample", "task": "42",
  "outcome": "send-review-round-1", "event": "sent",
  "current": true, "matched": true, "verified": true,
  "source_id": "mail-thread-1/message-1",
  "source_url": "https://example.org/message-1",
  "task_url": "https://example.org/task-42",
  "task_status": "Accepted", "recipient_match": true,
  "deliverable_match": true, "draft_approval": true,
  "scope_done": true, "checks_passed": true,
  "separate_task_verified": true, "waiting_on": "Client review",
  "sent_local_date": "2026-12-24",
  "targets": {"receipt": "missing", "handoff": "missing", "waiting": "missing", "project_note": "missing"}
}]
```

- The four string identity fields must identify the same authorised participant, client, task and outcome revision. A separately owed second round gets a distinct outcome. The source ID includes the stable provider object and event ID. Keep source and task URLs from provider responses.
- Set current only for fresh coverage including newer decisions and replies. Set matched only for a unique matching scope and account. Set verified for an independently checked send or actual work product. For sent mail record whether the precise recipient and requested deliverable match, and whether separate draft approval was evidenced. Set checks_passed only after all verification including required links. scope_done means all work owed on this task is satisfied apart from recording the receipt. For a handoff verify the distinct task and owner before setting separate_task_verified.
- event is sent, verified_work, draft, ack, reported, prepared, running, unknown, bounce, reply, blocked or deferred. Use the latest applicable event. Mark deferred true for an explicitly parked outcome. A hold on contact alone leaves delivery valid and remains on the private waiting row. Keep next contact separate from internal check. Use agreed_check (YYYY-MM-DD) when known, otherwise sent_local_date in the participant timezone. Never reset dates based on a draft.
- Only include applicable targets. Each is present, missing (verified absent), or unknown. Check stable source IDs and equivalent content in replies and current notes before declaring absence. Exclude private destinations when unavailable. Keep original delivery evidence for partial progress without inferring approval of any additional action. A new reply suppresses stale waiting and closure recommendations until reassessed.

## Onboarding and missing delivery records

For any onboarding gate or phase decision set workflow to onboarding. Set scope_checked true only after comparing the purchased scope, current SOP, canonical checklist and all preceding and current applicable gates. Derive required_gates independently from that checklist as an ordered array of unique names. Supply gates in that order. Include each gate's name, owner, current (boolean), source_url, basis (specific evidence beyond task status), and state (verified, exception, reported, unknown or conflicting). An exception requires authorised true and the decision source. Partner-managed invoicing can be N/A without proving payment. An explicit clearance requirement still needs evidence. Keep separate delivery milestones separate from the gate. No stage mutation is produced here.

Set conflicting true for unresolved provider contradictions even in a single merged snapshot. A later correction superseding an older report is not a conflict. Verified, Reported and Conflicting describe the evidence. Unverified indicates insufficient checks or a hold.

For each independently verified delivery inspect all applicable targets even on Complete tasks. Compare the exact milestone, source ID and equivalent links in the task discussion including replies, distinct handoff, private register and canonical project section. Missing means checked and absent. Unknown means unread or ambiguous. Supply each applicable target explicitly. Render only proposed differences with exact record link or vault path and heading, proposed wording, source link, owner and next check. Leave unrelated targets untouched. A verified historic send with an approval gap stays sent and the exception stays private.
