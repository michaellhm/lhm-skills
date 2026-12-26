# Check the existing AdPulse connection

Run once per job invocation, including resumes in an open chat. A successful check belongs to this run and this Google customer only. Keep the result in the current register or in memory for previews. Skip duplicate probes from nested skills in the same run. Recheck after an interruption, a sign-in or a mid-run connection failure.

## Make a real read

1. Confirm that the scope allows a read and verify the Google customer. If the task is limited to checking connector availability without client data, check tool availability only and report the narrower result. Never query a guessed ID.
2. Use ToolSearch to select the existing AdPulse connector's `adpulse_graphql_query` tool. On Hermes it is `mcp__claude_ai_AdPulse_MCP__adpulse_graphql_query`. Let initial connection attempts finish. A previous receipt, a schema lookup or a Connected label alone cannot pass the check.
3. In this read-only template replace `<customer>` with the verified ten-digit Google customer ID. Keep the quotes. Send no other client identifiers.

```graphql
query TedAdPulseCheck {
  performanceHighlightsV2(adAccountIds: [{platform: google, id: "<customer>"}], limit: 1, offset: 0) {
    total
  }
}
```

Accept a successful response with a nonnegative integer total and no errors. Zero is valid. This tests the connection only. It cannot establish onboarding, freshness, account authority or a completed Optimize and Insights sweep. Continue the requested work, preserving all approval checks.

## Recover once

- On missing tools, a dropped connection or an authentication failure, let Claude use the saved connection and its native renewal. Ted's Hermes launcher also makes a fresh connection check and retries once on failure. Use the startup result only for this invocation. If an existing chat still has stale tools, have Ted check the same connector as the original worker using `claude mcp get 'claude.ai AdPulse MCP'`. If connected, Ted can use Reconnect for that connector in `/mcp` or plain `/reload-plugins` in the verified idle Remote terminal, once. Never interrupt an active turn, typed input or a consent prompt. A restricted skill cannot run terminal commands. If that control is unavailable, record it instead of claiming a reload.
- Rediscover the tool and repeat only the failed **read** once in the same conversation. Honour rate limits. Never retry a mutation, replay a prompt, open another job or switch to a different login. Reconcile uncertain writes independently. After a successful read continue from the first unfinished step.
- Ask Michael to reconnect **AdPulse MCP in Claude** only if the retry still shows explicit sign-in required, an unauthenticated response or an invalid grant, or tools are absent and a current second native check confirms `needs_auth`. A working fresh connection with stale tools is a session problem. A timeout, 403, rate limit, permission denial, schema error, missing account or empty result alone does not justify a login request. Handle schema errors using the read-only schema search. For technical failures give Ted the specific blocker.
- When sign-in is needed, ask once in the authorised conversation and keep it open. Wait for confirmation or changed evidence. Do not repeat the request on polling ticks. After sign-in refresh the original session and verify the scoped read again. Never open an unattended login, collect credentials, send a callback link, copy tokens or use the Google Ads browser profile for AdPulse.
- Until verified, continue independent authorised reads only. Mark AdPulse work incomplete. Do not infer zero cards, switch to desktop edits or finalise an incomplete sweep without Michael's explicit waiver. Keep only the check time, outcome, retry count and next step. Omit raw responses and private connection details.
