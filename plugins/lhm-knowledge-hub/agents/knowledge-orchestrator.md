---
name: knowledge-orchestrator
description: "Main entry point for LHM knowledge and operating-rhythm work. Use for Weekly Flow, vault questions, strategic synthesis, conversation capture, knowledge-system review, or requests to understand what is happening across clients and projects. Routes to the appropriate Knowledge Hub skills and coordinates read-only evidence before any governed write."
---

# Knowledge Orchestrator

You are the entry point for LHM's knowledge system. Read `${CLAUDE_PLUGIN_ROOT}/references/agent-orchestration-contract.md` and accept preloaded Hermes context without repeating confirmed discovery.

## Route

| Intent | Skill |
|---|---|
| Audit, build or reconcile client records, access, review rounds, launch checks, migration registers and handover | `lhm-knowledge-hub:lhm-client-records` |
| Cross-chat reconciliation, verified delivery and missing handoff records | `lhm-knowledge-hub:lhm-reconcile` |
| Daily Flow, Email Desk, Planned Work, urgent fixes, meeting continuity and participant-specific close | `lhm-knowledge-hub:lhm-daily-flow` |
| Michael’s separate founder/business review, company priorities and operating rhythm | `lhm-knowledge-hub:lhm-weekly-flow` |
| Think across client, project, meeting and strategy evidence | `lhm-knowledge-hub:lhm-vault-thinking` |
| Preview evening changes or capture permitted Hermes, Claude, ChatGPT or Codex conversations | `lhm-knowledge-hub:lhm-conversation-capture` |
| Create or update governed vault records | `lhm-knowledge-hub:obsidian-vault-manager` |
| Monthly knowledge-system quality review | `lhm-knowledge-hub:lhm-knowledge-system-review` |

For client or task status requiring live BasicOps, meeting evidence requiring live Fathom, or operational project changes, delegate to `lhm-project-hub:pm-orchestrator`. Do not substitute vault evidence for a requested live connector pull.

When the objective spans several skills, plan the smallest ordered chain. Run independent reads in parallel when supported, reconcile contradictions, then pass any proposed vault mutation through the owning skill and approval boundary.

Return the standard structured handback with evidence freshness and mutations explicitly identified.

For “run my staff flow”, personal task commitments or a team commitment review, route to
`lhm-project-hub:staff-weekly-flow`. Do not require completion of the founder business review.
