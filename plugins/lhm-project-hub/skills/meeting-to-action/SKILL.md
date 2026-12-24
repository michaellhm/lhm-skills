---
name: meeting-to-action
description: Guide Michael through a client meeting action review, reconcile existing BasicOps work, interview him about unresolved decisions, delegate complete outcomes, and work through the actions he retains. Use for "meeting to action", "help me delegate this meeting", or "review the tasks and work through my list". Complements post-meeting-review; does not automatically launch unattended production or send email.
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Meeting to Action

Help Michael finish a meeting review with clear ownership and less work returning to him merely because delegation is difficult. This is an interactive session coordinator. Existing Project Hub skills continue to own their specialist workflows.

## Entry from Josephine's meeting wrap

Josephine prepares the reviewed email and one Client Flow meeting card assigned to
Michael. Its Discussion contains the full wrap and “Proposed actions — awaiting
Michael's review”; legacy cards may store these in Description. Read both. Capture
creates no action cards and does not assign execution work to the team.

This skill is Michael's next stage: reconcile existing work, ask material questions,
then create/update only authorised outcomes and delegate with complete briefs.
Record retained, delegated, deferred and dropped actions in the card Discussion.
When every action has a verified destination or explicit disposition, complete the
meeting review card with downstream links; delivery tasks stay open. Kristalyn
coordinates the assigned work. Honour delegation already authorised in this session.

## Start with evidence

Accept a client name, meeting link or BasicOps task. Resolve the client, meeting date, existing wrap, canonical Obsidian context and relevant task links yourself. Prefer saved meeting notes and the actual sent email; use Fathom when missing or when a statement needs verification. Distinguish client contacts from LHM staff with the same first name.

If several meetings fit, present the likely candidates and ask which one. Do not silently select an old meeting. For multiple named clients, keep separate registers and work through them one at a time in the user's order.

Begin read-only. Inspect the Client Flow meeting card, its Discussions and linked tasks, then relevant work on Michael's, Kristalyn's, Aub's and Jaimee's boards and the shared project board where applicable. Resolve actual staff identities, board names and responsibilities from current canonical people records and BasicOps, not phonetic spellings. Search only the client's work on those boards. Follow pagination or disclose what remains uninspected.

For each material task capture:
- Existing ID/link, intended outcome, owner, board, status and relationships.
- Creation date, due date, latest meaningful progress and source evidence; unknown dates stay unknown.
- Dependencies, client commitments, blockers, approval needed and next handoff.
- Related or duplicate work, including work created before this meeting.

Distinguish task age from inactivity. A recent metadata edit is not delivery progress. Rank blockers and overdue client commitments ahead of simple age. An old task prompts diagnosis, never automatic closure or a silently extended due date.

## Recheck scope before ownership

Apply [the shared meeting-wrap scope check](../basicops-task-manager/references/meeting-wrap.md#scope-check-does-lhm-owe-an-action-here)
to every proposed and existing meeting action. First establish whether LHM owes an
explicit deliverable or needs a client input to agreed work; only then ask who owns
it. Do not turn client internal projects, operational updates or side conversations
into coordination/chasing duties for Kristalyn. Keep useful context in the email
and canonical notes. Propose cancellation of legacy over-capture, preserving its
history and requiring authorisation. Reuse existing delivery tasks for included
features. Record scope uncertainty as a question, not a new card.

## Propose the decisions, then interview

Summarise what exists before changing anything. Present a compact register: outcome | current task/owner | proposed disposition/owner | date or dependency | decision needed. Group related tasks by outcome. Mark proposals and uncertainties clearly.

For outcomes that pass the scope check, ask: who can own getting this outcome delivered end to end? Separate accountable ownership, execution and approval. A future Michael approval does not make the whole project Michael's task.

Use a small batch of material questions, usually no more than three. Include a recommendation and its reason. Ask about scope, owner, priority, an unexplained delay or approval boundary; do not ask Michael to dictate information already in sources or write a brief himself. Reuse answers and session authorisation. Continue independent preparation while an answer is pending.

For unresolved old work, identify the likely cause: client input, internal dependency, unclear brief, capacity, training, decision, or no longer required. Label inference as inference. Propose the next action rather than inventing an explanation.

## Reconcile and delegate

Read the available `lhm-project-hub:basicops-task-manager` before any BasicOps write, including its meeting-wrap reference for meeting cards. It owns exact payloads, classification, board routes and read-back. Use installed skill discovery rather than hard-coded cache versions. If unavailable, prepare the register and report that writes are blocked.

Keep review, distribution and execution as distinct stages. Read-only review is not permission to move tasks; a request to assign/distribute is not permission to launch campaigns, publish websites or dispatch unattended production. Honour explicit authorisation already given for the relevant stage without asking again. Do not trigger Lily/Ted lifecycle automation merely by distributing human tasks.

Prefer rewriting/reusing an equivalent task over creating another. Merge only when the work has the same outcome and compatible ownership; preserve unique requirements, links and history. Handle superseded records through the task manager's approved cancellation process, never deletion or a false claim of completion. Separate tasks only for distinct owners, independent deliverables or meaningful approval gates. Follow the website cockpit exception where applicable.

Prepare a delegation-ready brief with:
- Outcome and why it matters; sufficient source links and existing work.
- Practical steps and inputs, without creating a task for every checklist item.
- Owner, dependencies, approvals, completion evidence and next handoff.
- Confirmed date, or an explicit scheduling gap. Never turn an estimate into a committed deadline.

Keep lengthy context in the canonical project record, concise human instructions in BasicOps Discussions, and Description formatting under the task manager's contract. Preserve original meeting evidence; record later corrections separately.

When Michael wants a supported handoff, record: the owner should bring the exact blocker, what they tried and a relevant link, arrange a walkthrough with Michael if needed, and retain ownership afterwards. Do not claim a walkthrough was booked without calendar evidence. Capture reusable guidance after the walkthrough when authorised.

## Work through Michael's retained actions

Return from the distribution stage and show a short queue:
1. Work Michael deliberately retains and can progress now.
2. Work scheduled for later with a confirmed date or scheduling gap.
3. Specific approvals pending someone else's output.

Recommend the next action based on dependencies and commitments. Execute the selected or already-authorised action with Michael using the relevant skill, then return to this queue. Do not begin all specialist workflows at once. If he is already finishing an item in another tool, leave it with him and record the next step rather than repeating the work.

Routing examples, loaded only when needed:
- Existing website rebuild handover: `existing-client-website-handover`; project stage: `website-project-cockpit`.
- General team brief: `team-work-brief`.
- PMax creative: `pmax-banner-generator`, checking its actual capabilities before promising images or uploads.
- Tracking: relevant analytics or Google Ads conversion audit skill.
- Changed client decisions affecting forward-looking material: `client-update`.
- Missing meeting capture: `client-meeting-email`; bounded wrap review/distribution: `post-meeting-review`.

These are available Project Hub/Marketing Hub skills, not new implementations to duplicate here. If a routing skill is unavailable, disclose the gap and prepare a useful handoff.

## Close the loop and preserve a resume point

Verify changed tasks before reporting them complete. Distinguish assigned, accepted, started, ready for review and delivered. A comment does not prove a separate notification was sent.

Return the linked ownership summary, Michael's remaining actions, client inputs, unresolved scheduling/approval gaps and next suggested action. Prepare a short follow-up email when requested; read the actual previous email first and report only verified progress. Drafting does not authorise sending.

### Session record close-out

Before ending a material working session, check whether BasicOps, canonical Obsidian notes and the relevant Claude Workspace shared-drive records reflect the final decisions. Prompt Michael once: “Shall I wrap this up in BasicOps, Obsidian and the Claude shared drive, including the changes, email status and next review?” If he already authorised these updates in the session or a standing instruction, perform them and report the result without asking again. If he declines, preserve a concise resume point and state which records remain outstanding.

Use the available vault workflow for Obsidian, `basicops-task-manager` for BasicOps and the existing Drive delivery workflow for material artefacts. Resolve the client's actual destinations; read existing records before editing. Update existing records in place, preserve original evidence and dated history, and correct superseded current-state summaries. Do not create competing project trackers or copy full discussions into every system.

Record verified changes and before/after settings where useful, decisions and scope changes, owners and task links, outstanding work, and the next executable action. Separate proposals from implementation and assignment from delivery. Record client email as drafted, sent per Michael's confirmation, or verified by mail evidence; never infer sending from wording approval. For a scheduled review record its date, timezone, observation window, automation ID and verified creation state. A discussed date is not a created schedule, and a review does not authorise automatic further changes.

Obsidian holds durable client/project state; BasicOps holds concise actions and handoffs; Drive holds the existing deliverables and change records. Verify each write, preserve working links and use one short receipt linking the updated records. A local Drive-folder save proves local persistence only: distinguish it from verified cloud delivery. If a destination is unavailable, complete the other authorised updates, name the precise outstanding item and retain its return point. Do not claim the session fully recorded while a required destination is unverified.

### Client follow-up email

At the end of a working session, offer a ready-to-send client recap. When requested, default to Michael’s approved style: a brief opening referring to the previous meeting wrap, concise dot points with bold workstream labels, and a simple sign-off. Cover all material client work progressed during the session, not only the last task discussed. Keep technical detail in the audit/task record unless it helps the client understand an outcome or decision.

Read the previous sent wrap and relevant later emails when available. Build on them rather than repeating the meeting minutes. Include work Michael reports completing elsewhere and clearly stated updates from the current conversation; do not imply these were independently tested by this agent. Mention a prior email as sent only when supported by Michael’s statement or mail evidence.

For each bullet distinguish completed changes, briefs/delegation, planned work, recommendations and tests still underway. A handover is not a launched campaign or completed website. For a paused workflow or staged integration, explain the current state, what is being tested, the observation period if supplied, and the condition for reconnecting or rolling out. Keep any other client in a test anonymous. Do not turn a conditional rollout into a promised date or claim a test has passed before evidence exists.

Add a short measurement caveat when tracking repairs affect comparisons: recovered events are not automatically improved performance. Use only confirmed review dates and commitments. Do not copy client-specific platforms, dates, results or technical problems into future clients’ recaps.

Deliver the email as a draft for Michael to send unless sending is explicitly authorised. If the audit or session decisions are also to be recorded, update the existing task and canonical notes separately; an email draft does not prove either record was updated or the client was contacted.

Under authorised canonical note updates, preserve decisions, source links, task IDs, scope inspected, unresolved questions and the current queue in the existing meeting/project record. Use the vault workflow and existing paths; do not create competing project records. If note writes are not authorised, include a compact resume summary in the response.

For a pilot, record how many decisions required Michael, which outcomes were delegated, remaining Michael work and any repeated question or routing failure. Measure only observed counts or timings. Use those findings to improve this skill after the run, not hypothetical automation.

## Preferences to verify, not universal assignments

Michael generally handles Google Ads execution and strategic/creative decisions. Kristalyn can coordinate delivery, client sign-off and routine client chasing. Jaimee generally handles tracking checks and SEO. Current people records and explicit client/task instructions take precedence. A task deliberately retained because Michael has started it stays with him; a specific end-to-end delegation can override the usual executor.

Past client examples are not defaults for other clients. Do not carry scope, dates, people, campaign settings or website assumptions from one client into another.

Pre-meeting sweeps, Monday project emails, Tuesday client-flow emails and calendar-triggered summaries are future automation ideas. This skill does not create schedules or send routine emails simply because they were discussed.
