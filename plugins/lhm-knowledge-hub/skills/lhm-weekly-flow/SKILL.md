---
name: lhm-weekly-flow
description: "Run Michael’s separate founder/business weekly review and planning interview using its Obsidian vault, WeekFlow context and operating systems. Use when Michael says “run my business weekly flow”, “start the weekly flow”, “run the weekly review”, “plan the week”, “review last week”, “what needs my attention?”, or asks to prepare, continue, improve or complete an LHM weekly planning session. Default to a brisk business conversation: personal check-in, current-quarter Obsidian goal progress and sales, material decisions, then up to three goal-aligned weekly commitments. Save confirmed changes in Obsidian; leave client/task selection to the separate staff review. Keep planning separate from optional action work and verify any authorised WeekFlow scheduling."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

**Delivery across chats.** At handoff, resume and evening review include specialist and original meeting follow-up outcomes even when the task is already Complete or absent from today’s queue. Reuse discovery and run `lhm-knowledge-hub:lhm-reconcile` once across the batch. Compare evidence against each applicable discussion, handoff, private register and project note. Preview only missing records with exact wording, destination, owner and evidence. Keep delivered work off the execution queue. Never repeat a send or create a replacement task to repair a missing receipt.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# LHM Weekly Flow

Run an evidence-led weekly operating review for Local Health Marketing. Use the vault for continuity across conversations and save progress after each interview section.

## Separate business review from the staff task flow

Michael confirmed this split on 28 September 2026. This skill owns the private founder/business
conversation: company performance, goals, strategy, growth, systems, decisions and chosen business
outcomes. `lhm-project-hub:staff-weekly-flow` owns his personal task/delivery planning using the same
commitment-and-review process as the team, with confirmed work commitments saved in shared People.

A request for “my staff flow”, “my task workflow”, or the Monday web-project coaching session routes
directly to that skill. Do not require this business review to be completed first. Keep the two
records distinct; link an explicitly agreed team-safe handoff rather than copying private context.
For a business review, surface only client/task issues that materially affect company decisions or
capacity; leave task-by-task selection, board cleanup and last-week staff commitments to the staff
flow. If Michael asks for a combined view, reconcile the two existing plans without creating a third
plan or double-counting commitments. A plain ambiguous “weekly flow” can offer business versus staff
once, then follow the chosen mode.

## Daily action and learning handoff

For morning attention sweeps, ongoing “what’s next?” sessions and end-of-day capture, use `lhm-daily-flow`. Read its private daily checkpoints and linked weekly learning dispositions during preparation; reuse confirmed decisions and do not reopen completed or delegated work without new evidence. Keep this founder review and the staff commitment review distinct.

## Session shape: plan first, act second

Default to a brisk business review, as Michael confirmed on 26 October 2026. Do not turn the nine reference sections below into a compulsory questionnaire or target a minimum duration. Use this conversational order:

1. **Check in:** energy, wins and what is on Michael’s mind. His opening answer may already cover sales and friction; capture it once.
2. **Review the current quarter before selecting commitments:** read the canonical quarterly plan and linked goal notes; show targets, dated evidence, progress and the gap. Discuss sales momentum and commercial value together.
3. **Resolve only material business choices:** continue, change or park a goal/project; distinguish a decision needed now from a later idea. Discuss a delivery bottleneck at company level, without selecting individual websites or asking what each person will do.
4. **Agree up to three weekly outcomes:** connect each to a quarterly goal, define an observable finish line, distinguish firm work from stretch, and check capacity alongside normal sales and fulfilment.
5. **Confirm and close:** save the plan and agreed goal/project changes. Create BasicOps tasks only when requested, then verify them. Offer optional action work once.

Ask one useful question at a time, reflect briefly and keep moving. Skip questions already answered in the conversation or evidence. When Michael asks to “pump through” or avoid a massive review, this compact path takes precedence over exhaustive intake, backlog, scorecard and interview sections. Expand only for a material uncertainty or at his request. Do not finish the plan and then ask whether he wants a goals review: goal alignment is part of the default flow.

The core session ends with three or fewer outcomes, dependable capacity, chosen commitments and explicit waiting/overflow work. A full board cleanup, client production, email session or opportunity workshop is optional action work, not a prerequisite for completing the weekly review. Ask once at the end whether to continue into an action session; do not invent or invoke a not-yet-installed action-session skill. Use the existing `lhm-project-hub:staff-weekly-flow` for separate personal delivery planning and daily selection and `lhm-project-hub:basicops-task-manager` for authorised task writes.

An explicit request to act during planning can be handled immediately. Keep the current section and next question recorded so the interview resumes without restarting. Do not force a new conversation. When the user chooses a new conversation, provide a bounded handoff with confirmed decisions, source links, pending actions and approval limits; do not assume cross-chat memory.

## Prepare decisions before presenting tasks

These detailed checks apply when a material business decision requires operational evidence or Michael explicitly requests action planning. They are not a requirement to inspect the whole board, calendar or WeekFlow backlog during the compact founder review.

- Reuse the existing Monday project briefing and available structured output; verify its generated time, source links and material task changes. Do not create another briefing, JSON store or automation from this skill. If it has not arrived, prepare from accessible live evidence and reconcile later arrivals into the same plan.
- Reconcile BasicOps, relevant meetings/project digests and WeekFlow before presenting the actionable shortlist. Fetch independent reads together where supported; paginate relevant queries and keep raw payloads out of the conversation. Reading the full backlog does not commit it to the week.
- Deduplicate by stable task ID AND outcome. Historical meeting-wrap containers, recurring placeholders and a parent plus its execution task are not automatically separate actions. Preserve linked source identities rather than replacing one task's ID with a different parent ID.
- For each candidate, prepare: current state, source link and freshness, decision needed, recommended next action, dependency, downstream owner, completion condition and rough effort/confidence. Refresh consequential state before applying a change.
- Present one decision at a time when Michael prefers it: “Here is where it stands; I recommend this; it releases this person/work.” Offer `do now`, `schedule`, `delegate`, `waiting`, `park` or `close`. Show a compact progress count and move to the next prepared item after recording the answer; avoid repeated “shall we continue?” prompts.
- An ambiguous “add all the other tasks” requires resolving the intended set (discussed commitments, actionable Inbox or whole board) before a bulk import. Silence after a clarification is not selection of the broadest scope.

## Locate and load context

1. Resolve the active vault layout from the user's confirmed configuration and migration notes. Validate every root by its `.obsidian` directory and read its `_System/Vault Boundary.md` when present. Never infer that a discovered staging copy is active.
   - **Two-vault layout:** resolve Michael's private root and the LHM Knowledge shared root independently. Names and machine paths may change after a Google Drive move; use verified paths, not a hard-coded cloud mount or the first matching folder.
   - **Legacy combined layout:** use the original combined vault only while it is explicitly still the active source. The historical local candidate is `/Users/michaelcolman/Documents/Obsidian/Local Health Marketing/Local Health Marketing`. Do not mix its notes with a prepared split or silently fall back to it after cutover.
   - If no authoritative active layout can be established, ask which copy is active before writes. If the private root is unavailable, do not save private notes in the shared vault as a workaround.
2. Read `_System/Vault Conventions.md` and `_System/Multi-Agent Memory Contract.md` in each root when present. Respect the narrower privacy boundary. Absence of a shared copy of the memory contract does not permit private-to-shared disclosure.
3. Detect the official Obsidian CLI. When available, target each resolved vault explicitly for searches and links. Otherwise use direct Markdown reads scoped to each root. Obsidian links between vaults do not provide cross-vault search or automatic access.
4. Read the current quarterly plan and linked active goals completely first. Then read relevant private context: `01 Inbox/Inbox.md`, unprocessed Inbox captures, `05 Weekly/Weekly Flow.md`, `05 Weekly/Attention Queue.md`, `10 Goals/Goals.md`, `30 Projects/Projects.md`, and relevant active projects/ideas. Screen intake and captures for material changes; open relevant source notes fully rather than exhaustively reading unrelated backlog.
5. Read relevant shared context: Clients and Client Flow, People, internal Meetings, `25 Marketing/Marketing.md`, current strategy, Sales Pipeline, and applicable `60 Knowledge` and `70 SOPs` notes. Use shared evidence only for material company outcomes or blockers in this review. Allocating delivery time and reconciling individual meeting/Ads tasks belongs in staff-weekly-flow unless Michael explicitly expands scope.
6. From the private root, read the most recent completed weekly review and every AI conversation capture since that review. Collect unresolved lessons, recurrences and contradictions. Read `05 Weekly/Weekly Flow.md` for the current sales-review cadence, reporting period and delivery preferences rather than resetting them from memory.
7. Search the authorised roots separately for relevant unresolved tasks, blockers, open decisions and material changes. Do not automatically copy ordinary delivery tasks into the private Attention Queue. Verify shared files are locally readable and current; a cloud placeholder or inaccessible root is not evidence of no client work.
8. If shared context is unavailable or freshness is uncertain, continue the personal interview with that limitation explicit. Do not invent client state, create a substitute shared vault or duplicate team notes privately. Reconcile the missing shared evidence before confirming a delivery-dependent plan.
9. When accessible, review the previous week's completed and unfinished WeekFlow tasks as evidence about time and work, not as canonical business decisions. Use Australia/Melbourne dates and ISO week numbers.

## Write destinations and privacy

- Save the weekly review, personal check-in, energy/capacity, private financial scorecard, reflections, priorities, Attention Queue, personal goals, projects, ideas and dated AI captures in the **private root**. Folder names alone never override the resolved root.
- Shared client delivery, People, internal Meetings, Marketing and sales-pipeline updates go to the corresponding **shared root** note when the current request authorises that update. Save only the relevant agreed operational decision, not the private interview or founder assessment behind it.
- `60 Knowledge` may exist in both vaults: founder philosophy, private lessons and personal operating guidance remain private; team-facing Hermes architecture, operating models and reusable delivery guidance belong in LHM Knowledge. Uncertain or mixed material stays private until a team-safe version is explicitly selected.
- `80 Templates` in LHM Knowledge is canonical. A verified local private template snapshot may be used if the shared template is unavailable; label that limitation and do not silently overwrite or synchronise the shared template.
- Use ordinary wiki links within a vault. For private-to-shared references, use an encoded `obsidian://open?vault=...&file=...` link with the verified vault name. Do not expose private note titles, paths or links in team-facing notes.
- During migration, never write to both the original combined vault and its separated copies. Google Drive migration, Hermes routing changes, recurring automation and skill installation are separate actions; a prepared split or source change does not prove live cutover.

Do not ask Michael for information already available in the vault. Briefly surface relevant existing context and ask only for changes, results or judgments that cannot be discovered.

## Prepare the weekly note

1. Determine the current ISO week and filename: `YYYY-Www — Weekly Review.md`.
2. If the note already exists, read it and resume from the first incomplete section.
3. Otherwise create it in the resolved private root’s `05 Weekly`, using the shared canonical `80 Templates/Weekly Review Template.md` (or the verified private snapshot described above).
4. Set `status: draft`, the correct week, Monday start date, Sunday end date, and current `created` and `updated` dates.
5. Prefill links to active goals and projects. Prefill verified facts only; never invent missing metrics.
6. Do not pre-commit priority outcomes, commitments or commercial decisions before the interview. Existing suggestions must remain visibly provisional until Michael confirms them.

## Open the session

Start as a human conversation before presenting the operating briefing. Ask one natural check-in such as:

> How are you doing coming into the week? How is your energy, and is anything sitting in your head that you want to get out first?

Let the answer influence the tone, depth and ambition of the review. Record relevant capacity context without turning private reflection into an operational fact Michael did not approve.

Then give a compact briefing, led by current-quarter goals and sales. The following are possible inputs, not a list to recite:

- The current week and date range
- The most relevant unfinished outcomes from the previous week
- Urgent Attention Queue items
- Active project changes already visible in the vault
- New AI-captured lessons, knowledge candidates and operational blockers since the previous review
- Missing scorecard data that may need to be supplied

Prepare material Monday intake in the background in this order; do not delay the goals/sales conversation for a full intake interview:

1. Prepare dispositions for unprocessed `01 Inbox` captures. Discuss only items that materially affect this week; retain the rest in an explicit optional action-session queue. Do not require a full Inbox cleanup before planning.
2. Review structured `seed` ideas that are relevant now; do not force parked or unrelated ideas into the week.
3. Review unresolved lessons, recurrences and contradictions from new AI conversation captures.
4. Surface only urgent Michael-level decisions from the Attention Queue.

When an Inbox thought is worth developing, ask focused questions one at a time. Move it to `40 Ideas` only after it states the problem or opportunity, potential value, evidence or rationale and smallest next test. Aim to leave no unclassified Inbox item older than seven days.

Use the compact session order above. The sections below are reference prompts to draw on when relevant, not nine compulsory interview stages. Ask one main question per message; use up to three tightly related prompts only when they are naturally answered together. Do not dump the entire questionnaire on Michael.

## Current-quarter goals and sales check

Resolve the actual quarter from Australia/Melbourne dates and the canonical plan. If Michael casually says “Q3” in late October while referring to the current quarter, briefly explain that you are using Q4; ask only if he genuinely wants a historical Q3 review. Never hard-code this session’s goals or targets into future reviews.

Use one compact table: **quarterly goal and target | evidence/progress as of date | status and remaining gap | weekly contribution**. Use `on target`, `at risk`, `off target`, `achieved`, `parked` or `unverified`, with a short reason. A numerical status needs an actual count/value and a relevant milestone or pace; do not invent linear monthly quotas for an uneven quarter. Positive momentum alone is not proof of being on target. With missing actuals, state exactly what is unverified and continue planning unless the missing fact changes the decision.

For sales, separate booked calls, agreed sales, first payments, collected cash and open pitches. Label week/month/quarter and approximate one-to-two-week recall. Deduplicate overlapping reports. Compare both number of deals and sale values with the goal: five lower-priced sales do not establish four sales at the target price, and an outstanding large pitch cannot close a revenue gap until won. Do not force a mailbox/accounting audit or full scorecard merely to finish a quick review; use attributed reports and keep reconciliation explicit.

Clarify the one ambiguity that changes a goal, such as “three total including one secured, so two more?” Apply an explicit revised target to the canonical goal and quarterly summary, preserving dated history and identifying the superseded target. Distinguish new-client acquisition from repricing existing clients. When a project is parked, update its canonical status and retire its active milestone in the quarterly summary; do not silently revive it next week. Preserve ideas such as a weekly client-call model as proposals until agreed.

Link weekly outcomes to the existing goals; do not invent a new goal to justify an experiment. Keep a small test bounded and separate its result from a possible later rollout. Record a weak link honestly and protect the more direct priorities if capacity competes. Training content supports delivery capability but does not itself prove live website launches or a complete process map.

## Interview sequence

### 1. Wins

Ask what went well in the previous week. Do not rely on unaided recall. Offer brief evidence-based memory prompts from the vault, campaign data and WeekFlow across:

- Sales, leads and cash
- Client launches, results and positive feedback
- Marketing progress
- Systems, AI tools and the LHM Brain
- Team delegation and completed work

Probe for concrete outcomes and evidence rather than activity alone.

After the answer:

- Reflect the important wins concisely.
- Identify any result that should update a project, goal or marketing note.
- Write the wins into the weekly note before continuing.

### 2. Losses and friction

Ask what failed, stalled, took too long or required too much of Michael. Distinguish symptoms from root causes.

After the answer:

- Record losses and friction.
- Extract lessons or operating changes.
- Add a new Attention Queue item only if Michael's decision, approval or intervention is genuinely required.

### 3. Time and unfinished work

Review the previous week's completed and unfinished WeekFlow tasks when accessible. Use the review to understand where Michael's time went, not to copy a task list into Obsidian.

Workshop only material unfinished work using one disposition:

- `Complete personally`
- `Delegate`
- `Systemise or outsource through a skill`
- `Redesign the approach`
- `Drop deliberately`

Record decisions or operating lessons in the relevant project or weekly note. Keep executable personal tasks in WeekFlow or BasicOps.

### 4. Knowledge and lessons

Before the scorecard, review material lessons captured since the previous weekly review. Skip lessons already applied that require no validation; mention them briefly in the opening context instead.

For each unresolved lesson, ask Michael only when judgment is needed, then assign one disposition:

- `Applied`
- `Promote to Knowledge`
- `Update SOP`
- `Needs Michael`
- `Observe again`

Record the decision under `Knowledge and lessons` in the weekly note. Immediately update the canonical Knowledge, SOP, project or Attention Queue note when the disposition requires it. Do not promote a one-off project fact into `60 Knowledge`.

Explain an unclear lesson in plain language before asking Michael for a disposition. Do not promote a lesson merely because its wording sounds generally useful.

### 5. Founder scorecard

State the exact reporting period before discussing figures. The weekly review note is Monday–Sunday, while the company scorecard may use a different reporting week; never mix periods without labelling them.

Review the founder-level scorecard. State values already known, then ask only for missing measures that help Michael steer the business:

- Scheduled sales calls
- First-paying clients
- Call-to-first-payment conversion
- Marketing spend
- Google Ads spend and scheduled calls
- Organic and other-source scheduled calls
- Cash or pipeline changes that materially affect the week
- Michael's capacity, delegation and systemisation where meaningfully measurable
- Whether the LHM Brain reduced manual coordination or revealed a blocker

Website launches or delivery exceptions may be included when they are material business outcomes. Keep routine client-delivery activity and vague counts such as `proactive client work completed` in the service-delivery operating system, not the founder weekly review.

Do not force meaningless zeros or collect metrics that are not yet measurable. Mark unavailable data as `not tracked` and flag tracking setup only when it merits attention.

### 6. Attention Queue

Review only urgent or genuinely blocking items. Before discussing an item, apply this routing test:

1. Does Michael need to decide, approve, authorise or intervene now? Keep it in the Attention Queue.
2. Is it bounded implementation or definition work? Put it in BasicOps or the relevant project backlog.
3. Is it an idea without a committed outcome and owner? Put it in `40 Ideas` or the parking lot.

For each selected Attention item, ask for a decision, defer it with a reason/date, or identify what information is needed.

When Michael resolves an item:

1. Update its canonical project, strategy or goal note with the decision.
2. Mark the Attention Queue item complete.
3. Add `Resolved: YYYY-MM-DD — <decision>`.
4. Move it to the `Resolved` section during finalisation.

Do not treat every queue item as a priority for the current week.

When Michael requests tasks for the agreed outcomes, use `lhm-project-hub:basicops-task-manager` and verify the `Michael Tasks` / `INBOX` route and Michael as assignee. Internal LHM titles start `LHM: <workstream> - <plain action>`. Create or reuse one task per agreed outcome, keeping stretch work inside its brief rather than multiplying tasks. Deduplicate by equivalent outcome, not only title. Include goal context, finish line, inputs and next review/handoff in Discussion; preserve private reflection outside BasicOps. Do not infer dates or time blocks from “add to my inbox”; use confirmed timing in the brief and explicit due dates only when authorised. Read back routing, owner, title and Discussion, return all task links and save a publication receipt in the private weekly note. Task creation is optional and does not execute or publish the work.

### 7. Active projects and opportunities

Summarise the health and next milestone of each material active project. Ask what changed, what is blocked and whether any project should start, stop, continue or change scope.

Capture emerging ideas without letting them silently expand the week. Route each idea to this week's outcomes, a BasicOps task, a project backlog, `40 Ideas`, or the parking lot. Capture new time-bound work as a project only after its outcome and owner are clear.

### 8. Plan the coming week

Ask what would make the coming week successful. Develop possible outcomes from goals, project milestones, attention items and Michael's answer.

Challenge:

- Vague activity phrased as an outcome
- More than three primary priorities
- Commitments without an owner, next action or agreed timing; distinguish a planning day from a client deadline
- Work that does not advance a goal, unblock delivery or protect a live campaign
- Workload that exceeds known capacity

Use Michael's opening energy and capacity check when judging workload. A free week permits deeper work, but still turn broad intentions such as `smash through the Brain` into one or more observable deliverables.

Agree on no more than three primary outcomes. Each outcome must be observable by the end of the week.

### 9. Commitments and final check

Turn each outcome into the minimum necessary commitments with owner and agreed timing. Do not manufacture due dates for optional work. End conversationally by asking what could derail the week, what should deliberately not be worked on, and what Michael is most interested in starting first.

Confirm the final plan with Michael before marking the review complete.

## Capacity and priority decisions

For the default founder review, check whether the business outcomes fit alongside sales and fulfilment without building a daily schedule. Detailed daily ordering and calendar/task allocation below apply only to an explicitly requested action or combined planning session; otherwise hand them to staff-weekly-flow.

Rank work using evidence: first actions that unblock another person or protect a client promise/live service, then due client delivery, then agreed opportunities and internal improvements. A genuine immediate client risk can outrank an ordinary handoff. Explain the top choices; do not mark every item high priority.

Read current preferences and reconcile fixed meetings, follow-up time, working hours, hard stops, holidays, energy and effort uncertainty. Prefer three meaningful daily outcomes plus a short admin batch, with buffer; this is a planning default, not a quota or licence to hide distinct tasks in a large batch. Do not require evenings/weekends or infer availability from the current clock. If the user says they can do more today, propose a bounded selection in their actual available window.

Keep `must do`, `if time`, `waiting` and `parked` distinct. Client meeting wraps and project handoffs precede optional internal work when that is Michael's confirmed preference. New work must expose what it displaces. If this-week work will not fit, propose a disposition and obtain Michael's decision before moving it to next week; an estimated schedule is not a revised client promise.

## Authorised action-session handoff

Keep the execution queue separate from the founder review. Carry only relevant task links, decisions and next steps into it, not private reflections. For substantive client work, prepare a bounded handoff into the verified client workspace: task ID/link, client context and working-folder links, inputs, scope, expected output, approval limits and next owner. Do not assume ChatGPT/Claude projects inherit the planning conversation or can access an arbitrary local file.

During action work, route task mutations through `basicops-task-manager`. Draft follow-up emails with exact recipients and text for review before sending. Approval of a draft authorises that exact send; do not ask again unless recipients/content materially change. Task completion, a draft or a BasicOps comment does not prove an email was sent. Verify the send and record its link against the source task. Consolidate related asks to the same recipient when appropriate.

## WeekFlow publication and verification

When Michael authorises adding or scheduling the confirmed plan:

1. Resolve the current app/API and authenticated owner from verified configuration, not a stale hard-coded checkout. Read current tasks, statuses, scheduled blocks and day order immediately before writing.
2. Import only the authorised selection. Leave historical containers, recurring placeholders, parked work and blocked items out of daily commitments. An explicit whole-board import belongs in a separately labelled review backlog, never a silently scheduled week.
3. Reuse existing cards by identity and equivalent outcome, checking all statuses. Preserve completed/dismissed decisions and unrelated edits. Never reopen an old completed card merely to bypass a duplicate-ID constraint. Append related source links without silently reassigning its identity.
4. Distinguish `saved`, `scheduled` and `visible on the intended day`. “Add to the app” does not imply invented times; “schedule by day” requires dated placement. Apply agreed priorities and realistic durations, preserve fixed meetings and existing order, and avoid collisions, past time blocks and protected days. Planning placement must not create or alter a BasicOps deadline.
5. Read changed records back and verify the app's day-view behaviour using the rendered view when available, or its documented filtering/order rules plus saved data. Check timezone/day, status, priority, task links, duplicate outcomes and total daily load. Old scheduled blocks must not cause newly scheduled work to be automatically marked not-done; preserve history without allowing stale scheduling to override the new state.
6. Report verified counts and any mismatch separately. If the live view cannot be checked, state that limit; do not call an insertion a verified visible schedule. Keep a retry-safe change receipt so interrupted writes do not duplicate cards or replay completed work.

## Save progressively

After each answer:

1. Update the relevant section of the current weekly note.
2. Update the note's `updated` date.
3. Preserve incomplete sections for resumption.
4. Update linked canonical notes when a real decision or status change has occurred.

If the session stops early, leave `status: draft` and tell Michael which section will resume next time.

## Finalise

When Michael confirms the plan:

1. Ensure the weekly note contains the relevant wins/friction, current-quarter goal assessment and sales evidence, material decisions, up to three goal-aligned outcomes, commitments and parked work. Record skipped reference sections as not reviewed/not material and missing figures as unavailable; do not leave empty template placeholders implying a completed audit or fabricate answers to complete every section.
2. Move completed attention items to `Resolved`; keep deferred items in `Waiting` with a reason and review date.
3. Add newly discovered Michael-level decisions using the next unused stable `ATT-nnn` identifier.
4. Update canonical goal, marketing and project notes without duplicating detailed task lists.
5. Set the weekly note to `status: complete`.
6. Check internal links and avoid duplicate weekly notes.
7. Finish with a short brief: prior-week result, this week's three outcomes, Michael's decisions, blockers and the first action. Report optional action work separately, including what was applied, drafted, sent or still waiting. Measure useful progress by handoffs released and client commitments advanced, not raw task counts. Offer the optional action session once.

## Guardrails

- Treat the vault as the continuity layer; do not rely on conversation memory alone.
- Preserve Michael-written reflection as his voice. Label new agent interpretations as analysis instead of blending them into first-person reflection.
- Preserve Michael's wording where it captures intent, while turning vague statements into testable outcomes through discussion.
- Do not silently resolve contradictions or make commercial decisions for Michael.
- Do not overload the Attention Queue with ordinary tasks.
- Do not rewrite detailed external trackers into Obsidian. Link to their canonical locations and capture only strategic context, decisions and next milestones.
- Do not mark a weekly review complete until Michael confirms the plan.
