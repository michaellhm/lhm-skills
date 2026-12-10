# What we learned since last review

Every monthly review, including a scheduled Hermes run, must include a short section titled
`What we learned since last review` immediately after Highlights. Use about 60–120 words in
three to five short bullets or connected sentences. This is a memory refresher for Michael,
not another technical audit or a substitute for the current performance summary.

Cover:
- **Last time:** what was actually changed and what we expected it to achieve.
- **What worked:** the observed outcome, with one useful comparison where available.
- **What did not work:** what missed the expectation or failed to improve.
- **Still unclear:** anything not applied, too early to judge or unsupported by evidence.
- **This time:** how those lessons inform the proposed next steps.

Combine points when there is little to say; do not invent a success or failure to fill a heading.
Use verified changes and recorded expectations. If an expectation was never recorded, say so.
Separate proposals from implementation, phone clicks from connected calls or confirmed bookings,
and an account-wide trend from proof that one change caused it. Respect conversion lag and tests
still running. Missing logs mean cannot assess, not nothing happened. Prefer since last review
to claiming a change happened last month when it was older.

Keep the detailed change/outcome table, object IDs, source paths and evidence gaps in supporting
sections below the short recap. A table by itself does not satisfy this requirement.

Include the same short recap in the BasicOps Discussion under **What we learned since last review**,
after Performance summary and before Proposed actions. Preserve its evidence qualifications.
Do not add fields to the five-field ads_digest or change schedules, approval gates or delivery rules.
Apply to future reports only; do not rewrite or rerun an existing report for this formatting change.

## Scoped host rollout

`scripts/install-commentary-host.py RELEASE_ROOT SOURCE_COMMIT` applies the published wording to
the existing Ads analyst prompt, delivery prompt and existing portfolio cron prompt. It verifies
the predecessor hashes, records rollback copies and checks that schedule, enabled state, model,
provider and delivery settings are preserved. It does not edit installed plugin caches, rewrite
existing reports, start a review or send an email. The canonical skill/template change is shipped
in this source release; the runtime prompt injection makes the wording effective immediately
without reinstalling unrelated plugin features.
