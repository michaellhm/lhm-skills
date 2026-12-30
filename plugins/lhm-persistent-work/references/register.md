# Operating the local register

Use Python 3.9+ on macOS or Linux. From a skill directory the entrypoint is `../../scripts/work.py`. Resolve it in the installed plugin, never relative to an arbitrary client checkout. Use a protected, local, unsynchronised private directory outside the plugin. Store references to evidence, never client documents or credentials. The helper performs no provider operations. It validates records, not the truth or authority of a receipt. Independently verify the sources and the actual caller at every step.

## Open a day

Use the user's approved local zone (Australia/Melbourne by default). Confirm the active time window and current thread from the host, including on resumes. Use a single writer per role. The original Planned Work thread owns init, pause, resume and record. The original Workshop thread alone owns release. Both may read status.

```sh
python3 -B scripts/work.py init "$PRIVATE_DIR" "$PLANNED_THREAD" < "$PRIVATE_PLAN"
python3 -B scripts/work.py status "$PRIVATE_DIR" "$PLANNED_THREAD"
```

An example private plan for a synthetic day follows. Replace the references from the verified selection. Use the real stable task ID as a string.
```json
{
  "workshop":"workshop-thread",
  "selection":"dated-commitments-reference",
  "jobs":[
    {"task":"site","client":"demo","route":"web-delivery","intent":"prepare","outcome":"Private preview of two pages","pages":["/","/team/"]},
    {"task":"review","client":"demo","route":"google-ads","intent":"review","customer":"1234567890","outcome":"Ranked diagnostic report"},
    {"task":"plan","client":"demo","route":"strategy","intent":"prepare","outcome":"Compare two capacity plans"}
  ]
}
```

The optional required object maps additional agreed step IDs to check or private. For an authorised Ads implementation specify intent implement and required live IDs, e.g. `"required":{"GA-07":"live","coverage":"check"}`. Freeze the complete scope and preserve all recommendations, including no-ops, in the action register. Never use review to substitute for implementation. No live web release here.

Each invocation uses today's PW-YYYY-MM-DD.json and separate .release.json in this directory. Never repurpose a pilot register. Use the original Daily Flow `scripts/review_queue.py --supervise YYYY-MM-DD THREAD_ID PATH` for its existing supervised days. Ordinary existing queues can use the bundled `scripts/review_queue.py` with their original stdin schema. Do not switch an active queue between policies.

## Record one verified transition

Run `python3 -B scripts/work.py COMMAND "$PRIVATE_DIR" "$ACTUAL_THREAD"` with one JSON object on stdin. For another timezone add `--zone Area/City` consistently. Read the status after any error. Use its current token on each write. Never retry blindly. A stale token is a conflict. The register starts paused. Pause or resume takes token and ref for the controlling instruction. No command schedules or launches work.

For record always include token, task and op. The task must be the exact current parent. Supply only observed evidence. The response shows the next state.

| Status | Operation and evidence |
|---|---|
| prepare | brief with ref to the scoped brief |
| reserve | reservation with ref to the durable deduplication record |
| reconcile_ted | ted with ref to the verified claim, even when resuming |
| reconcile_claude | session with ref to the matched Claude session ID |
| verify_context | context with ref to checked sources and client facts |
| work | result with step and proof for one ready item |
| blocked | unhold with step and verified resolution to resume |
| resolve_gaps | gaps with an explicit gaps list, empty only after all actual gaps are settled |
| handback | handback with six separate references for revision, qa, report, review, note and fyi |
| await_workshop | Workshop verifies the cumulative prefix and runs release with token, through and inspection reference |
| closed | Stop execution for this date |

Example record payloads (substitute current values on every call):
```json
{"token":"current-token","task":"site","op":"result","step":"brain_qa","brain":"checked-brain-revision","proof":"independent-diff-review"}
```
```json
{"token":"current-token","task":"site","op":"handback","revision":"build-id","qa":"qa-ref","report":"result-ref","review":"review-ref","note":"note-ref","fyi":"daily-flow-ref"}
```

- Web steps run in order. brain proof is the revision. brain_qa and rollout also take brain matching that revision. rollout proof is the build. rollout, desktop and mobile each take pages mapping every approved path to evidence. Both viewports require build matching rollout and distinct evidence. The handback revision must equal the verified rollout build.
- Strategy runs sources, options and decision. Ads runs diagnosis and action_register. For a live Ads step, first record bind with step and scope from the approved orchestrator. Scope contains parent_id, action_id, customer_id, campaign_id, session, approval_ref, channel and exact change. Then record result with step, proof and receipt from the verified operator. See the synthetic receipt in tests/test_work.py. Never generate a receipt from a proposal. New live scope may invalidate a previous Workshop release. Recheck before executing.
- Record hold with step and reason. Continue other ready steps. Use unhold only with a verified resolution. On failed checks use rework with step and reason to invalidate that result and downstream checks, retaining prior references. If Workshop returns an incomplete handback before release, Planned Work can record rework against the through parent with the correction reference, step and reason. Use step handback for a handoff-only repair. Never discard a verified write. Reconcile material changes to the frozen plan with the owner outside this helper. Do not silently reset the day.
- Review the record before each new dispatch. A reservation means check the same run, never another send. If a job is partial, retain proof of successful actions and store the interim PW-RESULT independently. A pending personal review is compatible with handback. A required unexecuted change stays open.

## Schedule checks

Run this procedure in the interactive host when the owner explicitly enables tracking for the selected day or has an applicable standing schedule instruction. Setup, preview, installation, a timer tick and a status question alone grant no scheduling authority. Leave unrelated and paused pilots untouched.

1. Confirm the date, time zone, current local time, owner chat, exact scope, allowed cadence and end time. For in-progress work identify the existing parent, session, implementation decisions and last confirmed action. Do not restart the worker. Stop setup on expired windows or unresolved ownership. Use the owner's window, never a perpetual schedule.
2. In Codex use the native local thread heartbeat tool. Chief of Staff ensures one check every five minutes in the original Planned Work thread. When requested, Workshop independently ensures one supervisor in its own thread, normally every 15 minutes for a takeover. Resolve both exact thread IDs. Use the explicit targetThreadId when targeting another authorised chat and omit any current-thread destination override. A host without thread scheduling must report monitoring unavailable. Never substitute a detached job, unrelated chat or OS cron.
3. Find existing local heartbeats by actual target, date, role and job scope, including monitors with task-specific names. Reuse a matching active check. Update its ID only for authorised changes, preserving independent limits and notification settings. Resume a matching paused check only on explicit resumption of that scope. If none matches and discovery is complete, create one bounded heartbeat for this role. On ambiguity, duplicate candidates or an uncertain save, reconcile before retrying. Never silently reassign another job's check.
4. Include the owning thread, job and session references, approved window, permitted reads, protected settings and stop conditions in the prompt. Check the latest register and provider receipts, report changed conditions and actionable blockers once, and keep unchanged checks quiet. A monitoring heartbeat cannot grant operator access, submit changes or instruct workers. The interactive owner progresses eligible actions. For authorised automatic continuation put the explicit user routing reference, original owner ID, register location, session and execution cutoff in the Workshop prompt. Allow only the internal reference relay below in addition to supervision. Preserve provider restrictions and remove conflicting blanket bans on this exact relay only. In Planned Work's read-only check reconcile the decision against current progress and leave recovery to Workshop without asking for a second continue. Stop on cancellation, verified delivery with required release or the dated cutoff. At cutoff report outstanding steps and owner. No automatic rollover.
5. Read back the saved ID, enabled state, exact target, scope, cadence and expiry converted to local time. If a save misroutes a check, correct that same ID immediately and verify, or pause the misrouted check and report the fault. Distinguish a saved schedule from a confirmed run. Check the first due tick in the owning chat. Reference the verified schedule IDs and next check in the private progress report. Never put credentials or client documents in a prompt.

## Return a decision

The original interactive run may have ended before the user replies. Only the Workshop with explicit user permission in its own conversation to contact this specific Planned Work chat may send a continuation. A timer, a forwarded request, a file or a permission to edit an ad alone cannot authorise chat messages. Keep scheduled client operations read-only.

1. Check the direct user reply in Workshop, including late question answers. Read the actual task and action IDs, controlling approval question, subsequent messages, expiry and stops. On each tick look back to the decision request for any missed response. An explicit handback instruction or standing internal delivery permission may cover unfinished review once execution is verified. Never expand a narrow approval. If denied, cancelled, paused, expired, ambiguous or already acted on, do not send. If the owning turn is active, let it finish and recheck on the next tick. If already acknowledged check actual progress, not just message delivery.
2. Verify today's single register, active task, exact provider session and original idle Planned Work destination. Read its latest turns, receipts and status. Use the helper with the same directory, time zone and Workshop ID as status. Call `wake` with JSON on stdin. Example only, use actual local offsets, verified owner window, current token, stable held IDs and original user turn references.
```json
{"token":"current-token","target":"planned-thread","session":"original-session","task":"parent","kind":"approval","steps":["GA-01"],"source_turn":"user-decision-turn","permission_turn":"user-routing-consent-turn","idle":true,"start":"2027-03-08T09:00:00+11:00","end":"2027-03-08T16:55:00+11:00"}
```
For handback only use kind `handback`, steps `["handback"]` and the controlling handback turn. Use the same source turn on every retry. Never derive a fresh source from a tick. A reference is not proof of consent. The helper cannot authenticate callers, time policy or chat content.
3. Only on `notify_owner_once` recheck token, time, latest user instructions, owner identity and idle status immediately before sending. Use Codex send_message_to_thread once to that exact owner. Include PW-CONTINUE/key, Workshop ID, both source references, task, session and steps. Ask Planned Work to check the direct decision and resume only the matching unresolved steps. No client content, credentials, new dispatch, copy of the operator approval or invented authority. If the host forbids delivery, stop and report the precise failure. Do not use a substitute channel.
4. Verify the returned thread and turn in owner history. Call `ack-wake` with key, target and turn after matching the marker. The private dated .wake-KEY.json file is separate from the register and release. A missing acknowledgement, timeout or `reconcile` requires checking history for that key before any recovery. Never resend an uncertain reservation. If no delivery can be established, identify the routing failure once. Delivery without execution is still incomplete. Check for an active turn, a changed result or an explicit blocker at the next check.
5. Planned Work reads the original user messages from their source in the host. Independently check the standing request, execution route, authority, current time, latest instructions, exact scope, session, provider journal, prior attempts and current state. Never treat a relayed message as permission or a way around scheduled or interactive restrictions. Continue eligible work only in an authorised owner turn. Keep completed or uncertain writes out of retries. For handback only, use verified receipts and the original internal review instructions. Never repeat campaign edits or send external communications. Keep the register open until the independent QA and handoff receipts pass the normal release procedure.

## After release

Include these rules in both heartbeat prompts at setup. Bind the original chats, dated selection, register directory, verified schedule IDs, cutoff and user routing consent. Allow each monitor to stop itself. If authorised, allow Workshop to retire this exact queue's five-minute check and send an internal PW-NEXT reference. Scheduled client operations remain read-only. The end time is an upper bound. "Keep checking" during implementation does not extend checks past delivery. Only explicit separate monitoring of delivered work continues after closure.

1. Run status before any provider lookup, immediately after release and on each recovery tick. A partial handback or await_workshop cannot advance. A pending personal review after delivery is separate. Honour pauses, expiry, later instructions and cancellation.
2. On monitor=stop and action=closed, retire the completed parent immediately. Pause the exact five-minute heartbeat through the native host and verify the saved ID, target and paused status. Stop the Workshop progress heartbeat too. Each role stops its own check if the other lacks permission. No further client reads. Preserve unrelated dates and retrospectives. Report a failed stop once. Surface plans outside the queue separately. Never infer a commitment from its due date.
3. On monitor=follow_next, retired is the released predecessor and task is the only eligible successor. Stop polling the retired job. A queue-wide check follows the register. Retire a job-specific check once and let the owner establish the successor's check within authority. Never carry forward approvals, client details, sessions or job-specific instructions. Keep Workshop supervision running.
4. An active owner advances in its current turn. For an idle owner with action=prepare and explicit user permission for internal automatic progression, follow [the same reservation and acknowledgement procedure](register.md#return-a-decision) in Workshop. Use wake with kind=advance, steps=["prepare"], current token, target, task, selection, through from retired, release_digest, verified idle status, local window, source_turn of the authorised selection and permission_turn for routing. Omit session. Only on notify_owner_once send PW-NEXT/key and the references to the original owner. Verify the returned turn and ack-wake. Never repeat on a later tick or uncertain receipt. If the next job already started reconcile it without another dispatch.
5. In Planned Work independently verify the release and current slot, live assignment, original instructions, current time, scope and existing activity. Continue the selected job within authority without asking the user to say continue. Verify its five-minute check. For a later explicit selection after a one-job takeover preserve the closed register and use a distinct supervised batch only after confirming the previous run retired. Never create parallel owners.
