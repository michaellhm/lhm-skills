---
name: pre-client-meeting
description: "Prepare short, evidence-backed speaking bullets before an existing client's meeting. Use when asked to 'prep for the client meeting', 'pre-client meeting', 'sweep the meeting wrap, emails and boards', 'give an update then what is next', or summarise campaign wins and losses for a meeting. Keep the agenda and later requested meeting actions in the same conversation, routing follow-up separately. Reconciles client correspondence, BasicOps, Obsidian and implementation evidence, then creates or refreshes a shared Google Doc and meeting link after host feedback is finished; not a post-meeting wrap or full account audit."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

# Pre-client meeting

Give the meeting host a brief they can read directly in the meeting: what the client sent, what LHM has done about it, what is underway, what comes next and what needs a decision. Use short, sharp bullets throughout the speaking notes. The evidence sweep supports the conversation; it is not the conversation itself.

This skill works for any existing LHM client. Discover their contacts, delivery team, services and reporting sources from current context. Do not carry over names, locations, budgets, campaign structures or agenda topics from another client.

## Resolve the client and meeting

- Use the confirmed client and meeting from the conversation; do not repeat answered questions. Resolve ambiguous acronyms against canonical client records before searching broadly.
- Read [the knowledge/work routing contract](../../references/obsidian-context-contract.md) and [folder convention](../../references/folder-convention.md). Resolve the existing shared LHM Knowledge client root and separate verified Claude Workspace / Current Clients work root. Preserve existing names/case; do not create a client root or use the private vault as client knowledge.
- Read the overview/profile, Goals.md, Current Projects.md and relevant project notes. Find the last meeting record/wrap and subsequent decisions.
- Verify the upcoming date/time and attendees from the available calendar when needed. Flag a material calendar conflict internally; do not change events or let it derail preparation once attendance is confirmed.
- Start from the last relevant meeting through today. Follow older threads only for carried decisions, unresolved delivery or source conflicts. Avoid a lifetime inbox sweep by default.

## Sweep and reconcile

Use available read-only connectors or verified local sources. A missing source does not block useful preparation from the others; identify the gap precisely.

### Meeting wraps and client email

- Read the latest meeting-wrap email and relevant client replies, including named contacts requested by the user. Search by verified identities and client context rather than first names alone.
- Read complete relevant threads, including later replies and HTML bodies where plain text is absent. A search preview or old message does not establish the latest decision.
- Extract requests, feedback, approvals, supplied assets, promised follow-ups, holds and client dependencies. Check attachments or linked documents only when their contents affect a claim.
- Preserve prior approvals. Do not ask the client to approve a sitemap or budget again because an older note still says pending.

### BasicOps across boards

- Verify current user, team roster and actual board names/IDs. Sweep Client Flow, relevant delivery/project boards and personal boards containing this client's work. Discover the relevant assignees from the client's current projects and task ownership; include any additional people/boards the user requests. Do not hard-code staff names or IDs, or assume every client uses the same team.
- Paginate task inventories or use an equivalent complete client-filtered search. Match aliases, linked project parents and delivery-specific titles, not only the client acronym. Inspect relevant archived/completed work when needed to establish a recent outcome.
- Read task descriptions, discussions, relevant replies and linked subtasks. Follow evidence links to the delivered work where completion matters.
- Accepted means assigned/accepted, not finished. A completed card without an artefact may still need verification; an open card may have documented implementation. Reconcile dates and delivery evidence rather than copying status labels.
- Deduplicate the same work spread across boards. Separate current work, completed work, awaiting client input, paused work and stale internal administration. Keep internal runtime/connector failures out of client-facing bullets unless they materially affect delivery; never imply work happened when it did not.

### Obsidian and Claude/Cowork work evidence

- Read affected project notes, recent meeting records and reports. Use targeted reads to avoid treating truncated notes as a complete sweep.
- Inspect relevant saved implementation logs, monthly reviews, change records and deliverables under the verified work root. These can contain completed changes missing from task cards or Obsidian.
- When the user asks about Claude/Cowork, use an available authorised conversation route if useful. If only saved Claude files are available, identify them as saved logs; do not claim to have read the chat itself.
- Resolve conflicting facts by recency, source purpose and actual evidence. Client correspondence establishes approval; implementation logs establish reported execution; direct platform or artefact inspection verifies current state. Preserve unresolved differences and source dates.

## Results, wins and watch-outs, when relevant

Use only the workstreams relevant to this client: for example website delivery, SEO/local visibility, content, paid campaigns or another agreed service. Do not require Google Ads or a fixed set of topics. When performance is part of the meeting, prepare a quick balanced snapshot rather than a full audit.

- Find what changed, when, approval evidence and verification evidence. Separate completed changes from recommendations and follow-up checks.
- Read fresh platform metrics when available. Confirm the correct account, currency, timezone, conversion definitions and comparable date windows. Use existing reports if access is unavailable, with explicit dates and limits.
- Compare like-for-like periods. Keep full calendar months separate from rolling windows. Select meaningful measures for the service and client goals, such as delivery milestones, traffic, enquiries, bookings, sales or paid-campaign spend/cost per outcome. Calculate straightforward differences from retrieved figures.
- Split bookings, phone actions and other conversions where the distinction changes the story. Do not label blended conversions as unique leads, bookings or patients. Identify attributed/fractional values and round sensibly for speaking notes.
- Show wins and losses/watch-outs together. Improved blended CPA can coexist with falling online bookings. Account cleanup is a completed improvement in configuration, not proof of more leads, customers or patients.
- Do not attribute a full month's improvement to changes made at month-end. A short post-change window is an early signal; allow for conversion lag and volume before drawing conclusions.
- End with the next monitoring/check action and any decision genuinely needed. Do not change campaigns, bidding, tracking, budgets or live assets during preparation.

### Google Ads: top-level work, results and next steps

When Google Ads is an active client priority, include one compact Google Ads summary in the speaking notes. Read the canonical Obsidian Ads project note and follow its links to saved monthly reviews, implementation logs and close-outs under the verified work root. Do not rely on an old summary or board status alone. Reconcile newer approvals and execution evidence before presenting recommendations, budgets or completion.

State the latest **verified reporting month**, report preparation date and covered period near the section heading. The month in a folder or filename is not enough: distinguish calendar-month reports from rolling windows and from work performed in another month. If the host is unsure whether November or December is complete, inspect the records and state which review was actually found. Say “December review completion not verified” when appropriate; absence in the inspected records does not prove no work occurred. Keep exact comparison windows, currency, conversion definitions and source links in internal evidence; make the reporting period and any historical-data limitation clear in the speaking notes.

Use this order, with standalone bold labels and short flat bullets:

1. **We've done:** Two to four material, evidenced completed actions, each prefixed with its verified owner. Give implementation dates where they explain the sequence. A completed review is analysis; proposed fixes inside it remain recommendations until execution is evidenced.
2. **Wins:** One or two supported improvements from comparable periods, or a clearly described delivery milestone when outcome evidence is unavailable. Do not manufacture a win, credit a change for results preceding implementation, or label blended/fractional conversions as confirmed patients. If no defensible performance win exists, say so briefly rather than force a positive claim.
3. **Watch-outs:** The material declines, cost/booking concerns and measurement or reporting limitations needed to balance the wins. Historical results must not sound current. A saved report's obsolete budget baseline must not override later approved budgets or create a false overspend claim.
4. **Next:** A few immediate owner-led checks or actions arising from the work and results, including the next review checkpoint where evidenced. Separate proposed changes from agreed work and preserve approvals already given. Inspect newer execution evidence before repeating a recommendation as unfinished.

Use the same summary in chat, the canonical agenda and the final Google Doc. Apply the ownership rules below to each action; pure result bullets need no invented owner. Prefer fresh relevant metrics when available, but keep this a meeting summary, not a full audit or authority for live changes. If current metrics or a newer review cannot be verified, use explicitly dated saved evidence and record the precise coverage gap internally.

## Build the speaking notes

Group by the client's actual priorities, not by source system or staff board. Put the most material progress and decisions first. Use a topic heading, then bold labels on separate lines with a blank line before a flat bullet list. Group all related bullets under each label once; do not repeat “We've done” or “Next” on every bullet. Use only labels that add information:

- **Request:** Feedback, request or supplied input. A single short request may follow this label on the same line; multiple inputs use bullets below it.
- **Already approved:** Established decisions; do not reopen approvals.
- **We've done:** Evidenced completed work.
- **We're working on:** Work actually underway. Use “Next” for accepted but unstarted tasks.
- **We need from you:** Specific client delivery inputs.
- **Next:** Immediate agreed or proposed work; distinguish proposals from commitments.
- **Today:** Decisions to resolve in the meeting.
- **Win:** Dated positive results.
- **Watch-out:** Dated declines, uncertainties or material constraints.

### Show who owns each action

Start each task/action bullet with the verified person's name in bold: `- **Owner name:** Action.` Apply this to completed work, underway work, next actions, client inputs and meeting decisions. Discover names from current client records, task assignments and implementation evidence; never hard-code an example client's team. Use the host's familiar display names consistently (for example, Michael, Kristalyn or Jaimee Lee when those are the verified people).

Distinguish execution, coordination, review and client input. For completed work, credit the evidenced responsible person; do not infer that an assignee executed it. For next work, identify the immediate action owner. Split a handoff into separate bullets when different people have different actions. Name a reviewer separately where useful. Shared ownership is appropriate only when the evidence supports a joint action. If ownership is missing or conflicting, write **Owner to confirm:** and record the precise evidence gap internally; do not invent an assignment or mutate BasicOps. Metrics and factual watch-outs do not need artificial owners unless they include an action.

Example layout (replace placeholders with verified names and evidence):

```markdown
## Current website

**Request:** Client corrections and follow-up.

**We've done:**

- **Verified delivery owner:** Corrected the supplied opening hours.
- **Verified communication owner:** Sent the completion update.

**We need from you:**

- **Verified client contact:** Supply the remaining booking details.

**Next:**

- **Verified action owner:** Check form delivery.
```

Use this same grouped format and ownership detail in the initial chat notes, saved canonical agenda and final Google Doc. Formatting feedback alone does not signal that host feedback is finished or authorise sharing.

Use Australian English, one idea per bullet and short sentences. Split multi-part feedback into separate bullets. No narrative scripts, tables, long nested lists or internal task IDs in the speaking section. Avoid mechanically using every label, repeating the same action under several labels or presenting an exhaustive backlog. Keep paused/low-priority work brief and include it only when a decision is useful. Do not revive cancelled tasks or turn client-owned operations into LHM commitments.

Close with the few owner/date decisions needed and the immediate work ahead. Dates are confirmed commitments only when the sources support them; otherwise say working target or proposed review date.

Below a clear **Internal evidence — not for reading aloud** divider, keep compact source links, exact reporting periods/definitions, unresolved evidence conflicts and coverage gaps. Keep private staff/founder information out of any shared/client-facing artefact. Mention incomplete pagination, unread attachments or unverified delivery only where they limit a conclusion; do not claim a complete sweep when it was partial.

## Finish host feedback, then update the shared agenda

- Return the initial speaking notes for the host's review. Incorporate corrections, missing inputs and requested decision sections in the canonical agenda before client distribution.
- Treat “that is final”, “finished with feedback”, “ready to share” or an explicit request to save/share the final agenda as the completion signal. Do not distribute the first draft while feedback is underway. If completion is unclear, ask one short clarification; do not infer it from elapsed time or silence.
- Once feedback is finished, create or refresh one native Google Doc containing the final client-facing speaking notes. Exclude the internal evidence divider, private staff/founder information, source conflicts and proposed internal handback. Keep meeting proposals marked as proposals, not outcomes.
- Resolve the verified client work folder and existing meeting-document location. Preserve an existing document ID and URL; search the meeting/date and canonical agenda's saved link before creating anything. Do not make a new document for each feedback round.
- Read the existing document before editing and preserve unrelated notes or collaborator additions. Update the preparation section only. When the host supplies later corrections to an already shared agenda, refresh the same document after that feedback is complete.
- Read the exact calendar event and confirm the meeting date, timezone and attendees. Add or update the document link in that event's description or attachment when supported, preserving existing description, timing, attendees and recurrence. For a recurring meeting, update only that meeting instance. Do not move the meeting or notify extra recipients.
- Discover the intended client contact from verified correspondence/calendar context. Grant view access to the confirmed client email when sharing is authorised; use the existing permission if already granted. A saved standing sharing instruction or an explicit request to invite that contact is sufficient authority. Without it, prepare and link the private document, then ask for the recipient/sharing approval; do not infer external-sharing authority solely from calendar attendance. Never hard-code this example client's email or use public-link sharing by default.
- This workflow's finalisation authorises document creation/update and adding its link to the confirmed meeting. Sending unrelated email, changing attendees/times, editing BasicOps or launching campaigns remains outside preparation scope.
- Verify document content, saved Drive location, sharing result and calendar link by readback. Save the stable Google Doc URL and calendar event identity in the canonical agenda. Return the shared agenda link and any precise gap. If one step fails, preserve successful work and report which of document save, access or meeting link remains incomplete.

## Save and hand back

- Save the meeting-preparation process record beneath the existing canonical client root at `project-management/meetings/YYYY-MM-DD-meeting-agenda.md`, or update the existing agenda for that meeting. Mark it prepared, not meeting outcomes. This process record belongs in knowledge; a separately requested presentation/export belongs under the verified work root.
- Hand back evidenced changes to existing affected project notes and Current Projects.md under the shared routing contract. Preserve historical reports; add dated current facts and supersede stale assumptions rather than erasing provenance. Do not turn preparation into a broad vault cleanup.
- Respect review-only or immutable-snapshot environments: return proposed content instead of bypassing their boundary. If a save fails or a destination is unavailable, deliver the brief in chat and state the precise unsaved gap.
- Read back changed records before claiming they were saved. Return the agenda link and a short list of material gaps, if any. The user should not need to read the internal evidence to use the speaking bullets.
- Preparation only updates the shared agenda and meeting link through the finalisation workflow above. It does not send unrelated email, create Gmail drafts, mutate BasicOps, move calendar events, delegate work or deploy changes. Those actions require their own requested workflow. After the meeting, use `client-meeting-email` for the transcript-backed wrap and `meeting-to-action` for authorised action reconciliation; do not treat pre-meeting proposals as meeting decisions.

## Continue the meeting in this chat

Keep the same conversation for preparation, the live agenda and follow-through. Preserve the verified client, event instance, agenda link, open questions and return point in the authorised preparation record. Use the existing agenda. Send the daily coordinator only the link, cutoff and decisions needed when an authorised return path exists. Do not create or pin another chat by default.

When the user returns with “we just had the meeting” or “work through these actions”, resume that event here. Check actual notes, host corrections or transcript against the agenda. Never infer attendance, approval or commitments from planned bullets. Separate confirmed LHM actions, client dependencies and ideas. If meeting identity is ambiguous, resolve the one missing fact first.

- End preparation before doing any downstream work. Same chat does not mean same operation. For a wrap use the separate preparation-only client-meeting-email workflow, without BasicOps reads or writes, vault writes, Gmail drafts or sending during that run. Follow its distinct approval and application steps. Use post-meeting-review on the saved record. Distribution is separate and never starts Ted.
- For direct instructions to handle an individual action outside wrap preparation, do the scoped work here via its owning skill or prepare the requested delegation. Recheck existing owners and results first. Record the result against that action so subsequent review does not assign it again. Keep any requested follow-up email subject to final draft approval.
- Leave the agenda intact as preparation history. Return completed actions with evidence, waits with owners, and one next decision. Link future work to existing BasicOps tasks via basicops-task-manager when authorised. Only confirmed scheduled work enters Planned Work. Urgent items go to Daily Flow and replies to Email Desk without duplicating execution.
