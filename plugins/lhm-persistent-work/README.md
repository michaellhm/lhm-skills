# Persistent Work

Eight coordinated skills for Codex and Claude Code. Chief of Staff runs a selected queue in Planned Work. The specialists check Google Ads, web delivery or strategy against the agreed outcome. Automation Workshop releases the next commitment after checking completion evidence. Personal sign-off can happen later.

## Engineering shifts

For a supervised engineering shift start with [Persistent Work](skills/persistent-work/SKILL.md). The design chat can audit a single CTO. That CTO owns the standing schedule and any short-lived checks. Each feature chat checks its own assignment and returns evidence. Use the [host procedure](references/engineering.md) with the existing private shift ledger. These roles have no authority over a Planned Work queue.

## Try it locally

From the plugin directory, run `python3 -B -m unittest discover -s tests -v` with Python 3.9+ on macOS or Linux. The tests create temporary registers and simulate a three-job day, interruptions, corrections and verified handoffs. No network or credentials are required.

Start in the original Planned Work thread with a request such as “Use Persistent Work to prepare today's selected tasks in order. Show the intended outcomes and blockers. Keep the queue paused.” In the separate Workshop thread ask “Use Automation Workshop to check today's execution reports and show what's missing.” Verify the actual thread identities and private directory on each invocation.

| Skill | Scope |
|---|---|
| [Persistent Work](skills/persistent-work/SKILL.md) | Role checks and read-only oversight |
| [CTO](skills/cto/SKILL.md) | [Outcome parents and subtasks](references/outcomes.md), one dispatcher and finite checks |
| [Engineering worker](skills/engineering-worker/SKILL.md) | Scoped delivery and verification receipts |
| [Chief of Staff](skills/chief-of-staff/SKILL.md) | Dated queue, duplicate prevention, handoff and review |
| [Google Ads](skills/google-ads/SKILL.md) | Account evidence, action scope, write verification |
| [Web Delivery](skills/web-delivery/SKILL.md) | Content source, rollout, per-page browser checks |
| [Strategy](skills/strategy/SKILL.md) | Options, trade-offs and measurable decisions |
| [Automation Workshop](skills/automation-workshop/SKILL.md) | Process checks, recovery, release and retrospective |

## Operation

Follow [the register instructions](references/register.md) and [the handoff procedure](references/handoff.md). The helper persists the date, commitments, references, reservations, holds, revisions and release evidence locally. It checks the supplied data. It cannot authenticate the caller, attest to the underlying evidence or grant permissions. Use one trusted host with protected storage, keeping real records outside this repository.

Installing the plugin creates no schedules, accounts or background workers. A host may invoke the two owning chats on an explicitly authorised schedule. When you authorise monitoring at start or takeover, Chief of Staff [sets up or reuses a five-minute check](references/register.md#schedule-checks) in Planned Work. For active takeovers, request supervision in Workshop every 15 minutes. Each needs a host with thread scheduling and an approved end time. Use the approved local window and stop on pauses or completion. Never continue an expired pilot automatically.

The local checks are portable. Live execution requires approved provider integrations. The LHM setup uses Daily Flow and System Ops for selection and grants, Project Hub for Ted and BasicOps, Claude for execution, the relevant Marketing, Astro or WordPress specialists and a separate reviewer. Other teams must map equivalent roles and tools, validate authority and use their own private workspace. Never include personal configuration or customer data in the package.

## Decisions after a run ends

When explicitly authorised to relay decisions, Workshop [returns the decision reference once](references/register.md#return-a-decision) to the original idle Planned Work conversation. That conversation verifies the user's answer and continues the same job within its original limits. This requires a host with permission to read and message that thread. Monitoring alone cannot run client operations.

## Finishing a job

[After verified release](references/register.md#after-release), checks leave the finished task immediately. The owner continues the next authorised commitment. When the queue is empty both daytime checks stop. The scheduled end time is a cutoff. A pending personal review does not block the queue.
