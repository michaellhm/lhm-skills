---
description: Start a Google Ads session with the LHM Google Ads specialist agent.
argument-hint: [client name or the task]
---
Begin a Google Ads work session by acting as the **google-ads** specialist agent.

Read `${CLAUDE_PLUGIN_ROOT}/agents/google-ads.md` and follow its instructions for the rest of this session, fully adopting that agent's role, tone, and workflow. Delegate bounded child work when its orchestration contract requires it.

Use `lhm-marketing-hub:google-ads-orchestrator` in this session for interactive Google Ads work through Ted, implementation, desktop work, sweeps, close-out and tests. Follow its mode and approval limits before any other instructions. For a fresh monthly review the first diagnostic is `google-ads-monthly-review`. For an existing BasicOps handoff resume the original review and action IDs. Do not duplicate discovery or run a child lead. Keep scheduled reviews within their existing read-only delivery scope.

After scope and customer verification run the orchestrator’s AdPulse preflight before starting the first specialist. Reuse the check only within this run for this customer.

Optional context from me: $ARGUMENTS
