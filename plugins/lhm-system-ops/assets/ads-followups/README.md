# Claude to Hermes Ads follow-ups

## Outcome and native capability choice

In an existing TED-routed, VPS-backed Claude task conversation, Michael can say:
“Check these changes in 12 days at 8am Melbourne and email me the results.”
Claude uses the task-bound LHMFollowup tools to hand an explicit one-off plan to Hermes. The
server later uses the existing scheduled `google_ads_readonly` worker, which has Google Ads MCP,
fresh shared Obsidian context, the installed diagnostic skills and their provenance checks. It
then emails the result to Michael through the existing Lily Mailgun route. No public MCP endpoint,
new OAuth credentials, Gmail sending permission or Anthropic-cloud routine is required.

The existing general scheduled-work registry currently supports a fixed SEO handler and no email
operation. This small Ads-specific broker is therefore a bounded adapter to the working reader
and sender, rather than an extension that widens the SEO handler's scope. A persistent systemd
timer checks due one-off records each minute; missed jobs resume on the next tick after restart.
This is not a reminder to open a task manually. Existing monthly cron jobs remain unchanged.

## Claude-facing workflow

1. `get_followup_context`: read the current task, registered account and native human message IDs.
2. `preview_ads_followup`: resolve the explicit date/timezone, capture changes, applied dates,
   object IDs, baseline/conversion definition, expected result and success/stop criteria. Unknown
   values are disclosed as not recorded, not invented. Preview creates no job or email.
3. `schedule_ads_followup`: submit the exact preview hash using normal native tool approval.
   An explicit human request is not followed by another typed “go” prompt. Return the durable ID,
   local timestamp and fixed recipient. Repeat the same key/plan to reconcile rather than duplicate.
4. `list_ads_followups`: read this task's schedule, reader and email delivery states.
5. `cancel_ads_followup`: cancel before the email is submitted; it cannot recall a sent email.

The tool is loaded by `voyager-review.mcp.json` and permitted by `task-execution.settings.json`.
New task sessions load it automatically. Existing task chats may need `/mcp` to reconnect the new
server. The feature requires an admitted TED task/session binding, not an arbitrary Default
Anthropic-cloud session or an environment whose name merely resembles the VPS.

## Engineering and authority boundary

- The MCP facade holds no credentials. It reuses the existing close-out helper to discover the
  task and native session UUID; a root broker independently checks the protected Hermes-admitted intake
  request, worker receipt, registered client/account and saved native conversation.
- Only uid 10002 can connect. Workers already share that UID; like LHMCloseout, this is not a new
  kernel isolation boundary between workers. No arbitrary task, account, path, command, recipient,
  CC, API operation, budget change or recurrence is an input.
- Native human messages authorise both a future check and automatic email. Synthetic/skill/tool
  content and later stop/hold instructions cannot supply that authority. Native approval is also
  required on schedule creation and cancellation; read/preview/status tools are allowed.
- One-off timestamps must have an explicit offset matching the named IANA zone and fall between
  one minute and 366 days ahead. The broker returns the local time and stores UTC. This handles
  Melbourne DST without permanently pinning UTC+10/11. Relative dates are resolved by Claude from
  the human instruction; ambiguity needs clarification before scheduling.
- The host creates a unique `claude-gads-followup-<24 hex>` run ID. The dispatcher admits that ID
  only on its existing `google_ads_readonly` profile, with the same skills, tool allowlist, budget,
  timeout, account registry and fresh Obsidian adapter. No read/write permission is added to the
  analyst. It is explicitly forbidden to send email, post to BasicOps or schedule another job.
- The baseline and expected outcome are frozen with source instruction/hash; fresh live settings
  and comparable post-change data are requested at execution. Conversion lag, sample size and
  confirmed-patient limitations remain explicit. Missing data yields UNABLE TO ASSESS, never PASS.

## QA, persistence and email reliability

Root-only records live in `/var/lib/lhm-ads-followups`. Admission is durable before queue creation;
queue writes are create-only and exact replays reconcile across incoming/processed/runs/failed.
The reader result must be terminal and skill-provenance-verified, with one schema-validated
`ads_followup` assessment. Otherwise the email reports the failed capability rather than guessing.
An unreturned reader produces a failure assessment after two hours; no duplicate read is launched.

Only `michael@localhealthmarketing.com.au` receives email, through the existing Lily sender, with
no CC. Text is escaped into deterministic HTML. A sending intent and content hash are stored
before the remote call. A timeout/crash becomes delivery_uncertain and is never automatically
resent. Provider acceptance is email_queued, not delivered; subsequent ticks poll the existing
Mailgun events route to record delivered or permanently failed. Retained evidence supports manual
reconciliation. No Ads mutations, task completion or BasicOps writes occur.

Run the regression suite with:

```sh
python3 -B -m unittest discover -s plugins/lhm-system-ops/tests -p test_ads_followups.py -v
```

Fixtures cover date/DST validation, task/account/recipient boundaries, explicit native authority,
preview/idempotency, cancellation, restart-safe queue admission, complete check-to-email flow,
reader failures, uncertain sends, delivery reconciliation and the exact dispatcher ID extension.
All email and analyst effects are mocked. Installation smoke tests use only tool discovery,
read-only task context and empty-queue timer ticks; never create a live follow-up or send test mail
without a separate explicit request.

## Source release and deployment

Install only from an immutable, hash-verified archive of the published canonical source commit:
`python3 -B RELEASE/plugins/lhm-system-ops/assets/ads-followups/install.py RELEASE COMMIT`.
The root installer checks exact dispatcher/instruction predecessor hashes; backs up the dispatcher,
worker instructions and the two connector profiles privately; adds this MCP definition and native
approval rules; installs the broker and minute timer; and retains an installation receipt. Existing
Claude conversations and gateways are not restarted. Source files and unit files are root-owned.

Rollback: stop/disable `lhm-ads-followups-tick.timer` and `lhm-ads-followups.service`; atomically
restore the four backed-up files and their original metadata; remove the three installed units and
runtime symlink; reload systemd. Retain private jobs, results and sending receipts. Never delete,
replay or resend an uncertain job as part of rollback. Existing schedules must be accounted for
before disabling a deployed service.
