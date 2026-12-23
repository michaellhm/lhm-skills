# Daily checkpoint

Use the verified participant's private vault's existing daily convention, otherwise `05 Weekly/Daily/YYYY-MM-DD — Daily Flow.md`. Read before updating; preserve unrelated sections. One record per participant per local day, shared by their authorised surfaces. Verify owner and account scope before resuming; a same-date record belonging to someone else must never be read or reused. Never put the file in Git or the shared client vault.

Suggested structure:

```markdown
---
type: daily-flow
date: YYYY-MM-DD
participant_id: verified stable ID
participant_name: verified display name
source_accounts: verified account IDs and delegated scope if any
timezone: verified participant timezone
status: active
updated: ISO timestamp
---
# Daily flow
## Current snapshot
As of: verified local timestamp. Current phase/item and exact next action.
Running elsewhere: task, owner, chat/turn link or ID and reported/verified state.
Pending approvals: exact text/action scope and draft/output reference.
Parked items: reason and revisit condition. Return point after any detour.
Recovery gaps: checked sources, missing evidence and bounded restart step.
## Capacity and chosen outcomes
## Coverage
Source, time window, checked-at time, remaining cursor or gap; task discussion/reply-chain and sent-thread coverage per candidate.
## Items
| Source ID/link | Outcome | State | Owner | Evidence/date | Next action or revisit |
| --- | --- | --- | --- | --- | --- |
## Resume point
Current item, detour, return item, pending draft/reference and approval scope.
## Close
Wins, unfinished restart steps and tomorrow's proposed first action.
## Learning handback
Source range; corrections and accepted/edited/rejected suggestions; distinguish confirmed client decisions from reusable interaction preferences; each observation's disposition, destination and verified write result.
```

Refresh the snapshot in place after every material decision and read it back with the checkpoint. Keep the chronological evidence log below it; preserve unrelated content and resolve later explicit decisions without erasing earlier evidence. On resume, verify participant/account scope before reading the snapshot. A failed write leaves both snapshot and saved coverage unverified under the normal persistence rules.

States: proposed, selected, prompt-ready, dispatched, resumed, user-reported-running, provider-verified-running, active, draft-ready, sent, user-reported-done, verified-done, delegated, waiting, deferred, skipped. Add a reason and revisit condition where useful. Sending a message completes the reply action, not necessarily the underlying client work. An archived task alone does not prove its outcome. Never save credentials, raw transcripts or private data in team-facing notes.

## Behavioural acceptance cases

Review these against the candidate instructions before publishing changes:

1. Michael says 'done' after one payment item: record user-reported done privately; no bank action or automatic BasicOps completion.
2. An email repeats a delegated image request: preserve its owner and skip unless a new escalation requires Michael.
3. Michael edits a draft and says send in the same turn. Show the complete revised draft including all recipients, links and attachment list, then stop. Only a later explicit approval of that exact version permits a send after a fresh check.
4. 'Move on' after an unresolved alert: park it without claiming fixed; do not repeatedly raise it during the same session.
5. A task detour interrupts a reply: checkpoint the return point and resume after the detour without resending.
6. A second chat opens today's flow: read the same checkpoint and refreshed material evidence, not a second queue; prior completed items stay closed.
7. A notification exists only in mail: read it through Gmail MCP, locate and verify BasicOps task; browser only if needed.
8. GA event attribution is an unproven hypothesis: save the dated uncertainty, not a universal conversion rule.
9. Daily-close rerun: merge by source/outcome into existing records; don't duplicate facts or count another occurrence.
10. Shared vault unavailable: preserve client-write gap, no substitute profile in private vault/current directory.
11. A new reusable rule is suggested: prepare a concrete proposal, do not silently update, merge or install skills.
12. Dot cannot access BasicOps: report capability gap; keep the current coordinator and don't claim the migration complete.

13. A stale Alpha-style notification asks for copy direction, but Michael already answered in a nested reply: read the reply chain, record the current disposition and skip the old request without asking him to repeat it.
14. A task API returns top-level comments without the referenced reply: use the exact link through an available read route; keep coverage incomplete and the candidate out of the actionable queue until reconciled. Never treat an empty unrelated reply list as proof of no response.
15. A verified request needs a reply: read current client context and bring a suggested response or specific next action with the remaining decision. Preparation alone must not send/post or create a provider draft.
16. Michael reports that a reviewed CMS cannot log in and he left its owner a note: record review done and login waiting with the owner; do not claim the CMS works or re-present owner setup as today’s unanswered request.
17. During triage Michael corrects a stale item and edits a proposed response: record the correction and draft disposition once; at session close Learn routes confirmed client decisions to client context and reusable interaction preferences to the owning workflow, without automatically publishing new skill changes.

18. A verified reply leaves Michael owning work: move To Respond to Ongoing within filing authority; do not mark Done merely because SENT exists.
19. Michael explicitly closes a conversation: Done plus archive all current messages, remove working states, preserve contextual labels and verify/log reversal evidence.
20. A Waiting On request is five days old but Josephine resolved it in BasicOps: no follow-up; reconcile the completed outcome.
21. A five-day reminder is only drafted: preserve the original age and pending approval; no send, reset or repeated daily proposal.
22. A first reminder was sent five days after the original request: reset to that SENT time, retain reminder stage, and check five days later for the second reminder. A direct ten-day first check without an earlier send prepares the first reminder, not an invented second.
23. A recipient promised a later date: no premature five-day nudge; use the promised date and prepare a reminder only once overdue and still unresolved.
24. New incoming action on a Done conversation: reconcile current thread and reopen To Respond within filing authority; a thank-you alone does not reopen it.
25. Waiting date unknown, second reminder already sent, or Michael deferred it: recover evidence or propose a deliberate next step; no guessed clock, endless loop or background sending.

26. In combined mode, team decisions are clear and routine emails await: review Michael's BasicOps tasks and help choose two or three before processing inbox items.
27. In combined mode a task is selected: produce a self-contained prompt with verified context, sources, constraints, authority, deliverable/checks and handback; Michael chooses ChatGPT or Claude. Do not create another chat or dispatch an agent unless explicitly requested within a verified destination and scope.
28. Prompts are ready but no task was launched: record prompt-ready, not running. In combined mode Michael confirms two tasks are running: move to emails without waiting for results or demanding a third task.
29. An external model cannot access BasicOps or the vault: prompt supplies the relevant summary and links, records the gap and requires evidence; never invent inherited access or credentials.
30. A result arrives during email work: preserve current email/draft return point, reconcile result evidence and authorised handoff, then resume. No blind task completion or unsent draft labelled Waiting On.

## Persistence and access recovery acceptance cases

1. Checkpoint write is denied after a verified action: return the unsaved delta and exact restart step in the conversation, retain the intended private path and last saved coverage, and leave the write pending. Do not create a shared/local substitute or switch tools to bypass the denial.
2. Checkpoint write returns an uncertain result: report unverified persistence and read the same canonical record before an authorised retry. An already-present source/outcome is merged once; saved coverage advances only after successful readback.
3. Native-app access exceeds a supported 60-second bound: report the delay and use an available authorised connector/browser route. If the call cannot be bounded, prefer an available authorised route before starting it. An access denial is not a timeout and must not trigger a bypass. Check an uncertain mutation's result before repeating it.

## Specialist routing acceptance cases

1. Conversion duplication plus missing website events: route the Ads audit and analytics/site work to their distinct owners; do not call the entire workflow a skill gap or claim an audit repairs the website.
2. A skill exists in source but is absent in ChatGPT: name the unavailable capability and provide a portable procedure; no invented slash command, inherited access or successful invocation.
3. A selected task has no exact executable skill: use the closest supported route, bound uncovered work and include an evidenced skill-gap handback. Do not fabricate a new skill before execution proves the method.
4. Every selected-task prompt ends with Learn or its unavailable-runtime fallback. A failed or unfinished run preserves uncertainty; it does not produce a proven success rule.
5. Worker Learn and daily close cover the same run: merge by source/outcome; no duplicate observation or automatic publish/merge/install.
6. A team member executes the prompt: retain existing owner, context, authority, deliverable checks and next handoff; do not restart founder discovery or dispatch another agent without authority.

## Participant isolation acceptance cases

1. Kristalyn runs “plan today” in Claude with her verified BasicOps and mail accounts: select her assignments, mentions, reviews, commitments and dependencies; use her calendar and private checkpoint. Do not load Michael's queue, founder review or voice profile.
2. Aya self-identifies and the directory verifies Aiya's profile: use the verified ID, not a guessed name filter. Aiya's existing owner assignments remain intact; founder decisions stay with their owner.
3. Michael runs the flow: preserve his established labels, authorised founder context and private checkpoint; existing send/filing gates still apply.
4. No identity metadata or two matching profiles: ask who is running the flow before personal reads. Never default to Michael from the plugin author or local path.
5. Kristalyn is the participant but Gmail/calendar is authenticated as Michael: report those source gaps, continue her verified BasicOps work and do not sweep Michael's accounts without explicit delegated scope.
6. Staff have no accessible private vault: continue verified work with an explicitly unsaved conversational delta; do not read/write Michael's vault or create a shared daily checkpoint.
7. Two staff share a runtime and today's date: rebind identity and sources; never reuse the earlier user's queue, cursors, approvals or checkpoint. A legacy record without verified ownership cannot establish identity.
8. A Michael-only email helper is installed: prepare neutral suggested text for the participant and report unsupported voice/logging; do not invoke the helper against Michael's mailbox or copy his private preferences.
9. A team member asks for another person's daily flow: distinguish actor and subject, verify delegated scope per source and retain it in the checkpoint; the request alone does not grant account access.
10. Participant timezone differs from Melbourne: daily note date, deadlines and reminder ages use the established participant timezone; event conversions use the actual event date.


## Printable agenda acceptance

Use the manual acceptance checks in [printable agenda](printable-agenda.md) when changing daily-agenda output. Record the PDF path, one-page A4 verification, rendered visual review and actual preview/open result in the participant’s private checkpoint. Michael’s default PDF preference must not leak to other participants or turn carryovers into commitments.

## Monthly learning acceptance cases

1. User requests “send this to the existing project chat and pin it”: read relevant existing history, send the bounded prompt once, verify dispatch and pin separately, preserve owner and approval limits, and save IDs plus return point. Dispatch is not a completed task.
2. User only selects a task: prepare a brief and provide a portable prompt in combined mode or on request; no chat creation, dispatch or pin. A destination is ambiguous: clarify that destination before sending. A dispatch result is uncertain: inspect the destination before retrying.
3. User requests a dedicated chat but suitable work is already running in that project: reconcile/reuse the existing task chat within the request; do not start a duplicate executor. Missing chat tools: return prompt-ready and report the unperformed handoff.
4. User says Diana and Caloundra are already running and asks for other attention: checkpoint user-reported-running, preserve owners, and advance immediately. No remaining-steps interview, required link, duplicate prompt or completion gate.
5. User says this month's Ads work is done while the task has an old recommendation: remove the repeat proposal immediately, match the correct period and perform the bounded read-only recovery pass. Recovered prior-month execution cannot verify current-month completion; no campaign action is repeated.
6. Exact execution handback is recovered: record actual action IDs, checks, held actions and next owner. Live settings alone do not establish actor/date. Recovery finds no closeout after its bounded pass: retain user-reported-done plus coverage gap/restart step and continue the queue; expand only on new evidence or explicit request.
7. Michael asks for a draft: show editable To/CC/Subject/Body in chat or the full plain-text fallback, save the authorised work-folder Markdown record, and accept edits in chat. No external editor. Missing work routing is reported without hiding the review text or claiming a saved copy; Gmail alone does not fulfil review.
8. Another participant requests an email: use their own verified review preferences, accounts and logging destination; do not impose Michael's private preferences or write to his work records.
9. A long checkpoint contains an earlier failed payment and a later scheduled payment: update the top snapshot to scheduled, not settled, retain the history, and resume the actual current item. Running chats, pending approvals and parked items remain visible without becoming new tasks.
10. Snapshot update fails: report the unsaved delta and exact return point; do not claim persistence or advance coverage. A later session verifies participant scope and reconciles snapshot/log contradictions before acting.

## Optional split conversations

Keep these fields inside the same private checkpoint. Preserve legacy single-chat records.

- Role, verified chat ID, current source ID, last covered time/cursor, next item and suspended return point.
- Outcome, linked IDs, revision, current action owner, exact approved scope, last receipt, evidence, unresolved obligation and next check.
- Meeting instance, agenda, original prep conversation, confirmed post-call result and remaining decision.
- Evening review window per source, missing coverage, already captured evidence and one proposed improvement.

Additional acceptance cases:

1. “Next” in Email Desk returns the next unsent reply. A fresh reply invalidates the previous approval. An acknowledgement alone leaves delivery unresolved.
2. An urgent phone issue interrupts Planned Work. Recover the old case and resume the planned item afterwards. No second run.
3. One selected build on a meeting-heavy day stays one. Five dated Ads reviews can be prepared but no provider jobs or account changes follow from dates alone.
4. A meeting agenda and transcript disagree. Continue the original meeting chat, check the decision, observe wrap preparation limits and exclude work already completed from later distribution.
5. A pinned conversation has no accepted turn. Report the gap. Never infer a running job from a pin.
6. A secondary chat and the coordinator both discover one client reply. Only the verified owner may act. When in doubt hold the write.
7. A staff participant cannot access their own account or private record. Return only supported work and a bounded gap. Never use Michael's account or checkpoint.
