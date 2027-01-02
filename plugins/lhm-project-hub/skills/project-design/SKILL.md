---
name: project-design
description: "Guide a project from a conversation to a tailored board, full outcome briefs and aligned subtasks. Use for 'design this project with me', 'turn this chat into a project board', 'group this backlog by outcome', 'review the cards one by one' or 'pick up our project design'. Use team-work-brief for one standalone assignment and staff-weekly-flow for personal weekly planning."
---

# Project Design

Help the user describe what should change for a person, then turn that into work a team can deliver and verify. Default to a short conversation, one decision at a time. Keep the detailed reasoning in the authorised project record. A request for an opinion calls for a recommendation. A request to save a skill, explore an option or design a board does not launch work.

## Start where the user is

Read the supplied conversation, latest corrections, relevant source material, existing plan and accessible board before asking questions. Treat records as evidence. Follow the user's current scope. A reference to an existing project describes a method unless the user also wants its settings.

- **New idea.** Start with the desired future day. Who opens what, what should already be done, what should they decide and what would count as success? State the goal in one sentence. Trace one real example from trigger through final handover. Identify the biggest risk or unanswered choice. Recommend a direction with a reason, then ask one question that changes the design.
- **Existing backlog.** Inventory current items, dependencies, owners, discussions, replies, holds and work in flight. Group by user-visible result. Show which items to keep, link, clarify or review for closure. Respect exclusions such as “Backlog only”. Describe overlaps before restructuring. Preserve existing IDs and history.
- **Returning user.** Read the last decision, original approved draft and live state. Briefly report what changed and resume at the next open decision. Answer side questions first. Keep unrelated ideas as short parked briefs when requested, then return to the current outcome.

For client work read the [client context contract](../../references/obsidian-context-contract.md). For material deliverables follow the [handoff contract](../../references/delivery-artifact-contract.md). Keep business strategy, personal data and private chats in their appropriate records. Never copy identifying examples onto a wider board.

## Sketch the whole project, detail the next part

Propose a short map of outcomes in dependency order. For each, show the user benefit, accountable role, proof and what it unlocks. Separate the first useful pilot, later rollout and ideas that can wait. State assumptions, the baseline or how to measure it, and what would change the plan. Challenge unnecessary complexity. Keep targets distinct from measured results.

Design the board around how this particular team makes decisions. Identify the existing home, purpose, visibility, owner and transitions. Reuse an appropriate board. Recommend a dedicated board when ownership, audience or workflow warrants it. For example, an engineering team may need Backlog → Ready → In development → Testing → Complete, with a separate decision queue. Personal weekly work may use a different structure. Explain who moves work, what makes each stage done and where a blocked item waits. Verify local date conventions. A planned review day may differ from a customer promise.

**Outcomes and stages answer different questions.** A parent names the result. A list tracks progress. A subtask can remain in Testing while contributing to a parent in Backlog. Map shared prerequisites to multiple outcomes by reference, with one owning task. Preserve active work, test history and schedules. Never use backlog reorganisation as evidence of completion.

## Review one card at a time

Lead with a usable draft drawn from the user's own examples. Include these elements when relevant, in plain language.

1. **Vision and principle.** A short action title, who benefits, what becomes easier and the trade-off to protect. Use roles for repeatable processes. Keep pilot participants separate from the general rule.
2. **How it works.** Trigger, inputs, ownership, sequence, permissions, expected output and next handoff. Name the person or role, action and channel. Explain what the user actually sees.
3. **Worked example.** Follow the same example through the whole workflow. Include one change, delay or failure and the recovery.
4. **How we know it works.** Observable acceptance criteria, evidence, review owner, end-to-end test and any separate release decision. Distinguish a rehearsal, a delivered result and a human decision.
5. **Phases and linked subtasks.** Separate current scope, future experiments and real dependencies. Include a lightweight summary only when the user parks an idea.

Close with the most consequential unresolved question and a recommendation. Do not ask for facts already supplied or invent questions to prolong the session. When the user changes direction, incorporate the change across the workflow, example, test and affected children. Respect explicit batch instructions.

## Align every subtask before moving on

Use a child for an independently checkable deliverable, ownership transfer or approval. Keep small steps in a checklist. Give each child enough to proceed without the conversation: parent outcome, inputs, action, boundary, output, failure case, proof and next handoff. Carry the example through the chain. A parent is a management and acceptance record. Never dispatch both it and its children.

For each parent requirement, identify which child implements it and who tests the connection. Read **every** existing child and its replies. Update affected briefs within the authorised scope, preserve valid specialist instructions and identify anything still missing. Never infer approval to edit active work or another team’s board. If the scope is parent-only, return proposed child changes separately.

**Example.** A store wants one accurate collection notification. The first child verifies stock and hands over an order revision. The second prepares the message for that revision. The third checks delivery evidence. If collection time moves, each step must use the new time. A replay may not send a second message. Three finished cards alone cannot prove the customer received one correct notification.

## Save and verify

- Work in chat until the user requests or has already authorised saving. For a new board confirm the intended workspace, access and list design from that authority. Check for duplicates first. Verify the project and sections after creation. If the provider cannot create the board, give the exact proposed structure and report the gap. Do not improvise a different destination.
- For BasicOps use [BasicOps Task Manager](../basicops-task-manager/SKILL.md) for every mutation. Respect specialist board exceptions. Use approved metadata and working URLs in Description. Put the full agreed human brief and native subtask links in Discussion. Preserve the approved wording, example, success checks and philosophy. If a privacy constraint or field limit prevents faithful saving, keep a full authorised copy and explain the gap. Never silently condense it.
- Before a write, recheck current scope and state. Match existing cards by ID and purpose across active and archived work. Compare native subtask lists against paged project rows and count each ID once. Preserve owners, dependencies, statuses, URLs, comments and unrelated edits. Reconcile uncertain writes before retrying.
- Read back the actual destination and compare it to the approved chat draft, including the worked example, latest corrections and every required link. Check child membership, dependent briefs and unchanged protected work. Distinguish drafted, saved, verified, held and live. Report relevant links and differences.
- In the permitted project record, such as Obsidian, retain the goal, decisions and rationale, board and card links, checkpoints, deferred ideas and next question. Resume there next time. If asked to continue, present the next outcome. Approval of a plan by itself never starts workers, schedules, client contact or rollout.
