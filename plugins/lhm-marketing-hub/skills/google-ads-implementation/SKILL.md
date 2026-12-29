---
name: google-ads-implementation
description: "Reconcile a Google Ads implementation brief and apply each directly approved or delegated routine Ads action with live verification. Use inside the Google Ads orchestrator for action-level execution and Ted desktop handbacks."
license: MIT
---

# Google Ads Implementation

For a direct Ted or BasicOps request start with the [orchestrator](../google-ads-orchestrator/SKILL.md). When called by it, execute only the requested stage and return to the same register. Its read-only, delivery and close-out gates apply throughout.

## Purpose

Turn a Google Ads BasicOps task (usually a monthly review with proposed actions) into verified, logged account changes, with a separate verified decision for every change.

The review skills decide *what* should change. This skill does the *doing*:

1. read the task and its history
2. confirm the live account still matches it
3. present each pending change in plain language
4. apply approved changes through AdPulse
5. route unsupported actions through Ted on Hermes
6. verify every change in Google Ads
7. return the evidence for the authorised final receipt

It also runs an **AdPulse sweep**: it pulls the AdPulse Insights and Optimize recommendations, checks each one against the account data, and sorts them into apply, reject or hold.

Read `${CLAUDE_PLUGIN_ROOT}/references/google-ads-departmental-delivery.md` for approval authority and evidence rules. This skill follows them; it does not relax them.

Supporting references in this skill folder:

- `references/adpulse-actions.md`: working AdPulse GraphQL calls (sweep, apply, ignore, run status)
- `references/browser-changes.md`: Ted’s desktop procedure and UI paths for changes AdPulse cannot make

## Hard rules

- **Verify direct item approval or an eligible [delegated Ads decision](../google-ads-orchestrator/references/delegated-ads.md).** Before executing a delegated change match the exact typed request and trusted source, then recheck current evidence, limits, locks and eligibility. A proposal in a task, a review manifest or an AdPulse recommendation is not approval. Approval covers only the item it names.
- **Budget, bidding strategy, conversion settings and campaign pauses are always consequential.** Only Michael can approve them. Ask for them by name.
- **Verify every change in Google Ads.** An AdPulse run with no errors is not proof. Read the change back with GAQL, or with a fresh Ted receipt for UI-only settings.
- **Keep one register.** Use the authorised final receipt for the task. Never duplicate the broker’s message.
- **Write for Michael in plain language.** Spell out every item in full sentences: what it is, what's done, what's pending, and what you need from him. Never compress the status into a dense multiple-choice question. He has had to reply "what are you asking?" when this was ignored.

## When to Use

- Michael shares a BasicOps task URL for a Google Ads review or implementation task
- "Implement the recommendations for [client]", "make the changes", "action A1-A5"
- "Do an AdPulse sweep", "check the Optimize tab", "review the AdPulse insights"
- Not for producing the monthly review itself: use `google-ads-monthly-review` for that
- Not for campaign builds: use `pmax-campaign-setup` or the Google Ads Lead

## Step 1: Resolve the BasicOps task

BasicOps links look like `https://app.basicops.com/481630853364967730?l=_805_31C_...`.

- The number in the path is the **workspace** ID, not the task ID. It also exceeds JavaScript integer precision, so passing it to `get_task` fails.
- The `l=` token can't be decoded. Find the task by listing: `list_tasks` with `filter_title` set to the client name, then match on the `url` field. Results can be large, so save them and filter by URL with a script.
- Then read `get_task`, `list_subtasks_in_task` and `list_messages_in_task`.

Read the messages newest first. Check the latest handoff against the current scope, author and explicit approvals. Earlier messages may be superseded: an earlier manifest can list $12.27/day as the budget while a later message records the live value as $11.64. Extract:

- actions already completed and verified
- actions approved but not yet applied
- actions still waiting on a decision
- open questions, trials in progress and their review dates
- the Drive review file and any local records it names

## Step 2: Load client context

From the client's canonical Obsidian folder, or the Drive client folder if that is what's connected:

- `client_profile.md` or the Google Ads service file: **Customer ID and login (MCC) customer ID**. Example: Any Stage Physio is 5308308105 with MCC 3947361921.
- Targets: the booking CPA goal and what counts as a conversion.
- Any live trial record (for example `google_ads/YYYY-MM/*-trial-*.md`) and its rules on what must not change mid-trial.

## Step 3: Reconcile with the live account (read-only)

Before proposing anything, confirm the task still matches reality using the Google Ads MCP (`execute_gaql`, with `login_customer_id` set to the MCC). Always check:

- campaign status, budget, bidding strategy, impression share and budget/rank lost share (last 30 days)
- ad group status and `primary_status` for every group the task mentions
- keywords in those groups, including paused ones
- the campaign negatives and shared negative lists attached to each campaign, with member counts
- the conversion actions: primary vs secondary, and included in conversions or not
- the account default call conversion: `customer.call_reporting_setting.call_conversion_action`

**Before proposing a performance pause**, follow the [two-period check](../google-ads-orchestrator/references/delegated-ads.md#compare-two-periods-before-any-delegated-performance-pause). Claude returns per-ID evidence for the last 90 complete account days versus the preceding 90 alongside the agreed strategy test. Include conversion timing, actual exposure and a reasoned keep, hold or pause decision for each candidate. Wait for the independent Persistent Work check before any delegated pause.

**Report drift before acting.** Examples found on Any Stage Physio:

- All three budgets had risen by about 13.6% since they were recorded.
- Ad groups the notes described as "serving zero" were actually paused.
- A group described as "empty" had ads but no keywords, while a sister group had keywords but no ads.

**GAQL gotchas**

- `DURING LAST_90_DAYS` is invalid. Use `BETWEEN 'YYYY-MM-DD' AND 'YYYY-MM-DD'`.
- `OR` is not supported in `WHERE`. Run separate queries.
- Selecting `ad_group_ad.ad.final_urls` currently makes the MCP call fail. Check that landing URLs are live with `landing_page_view.unexpanded_final_url`, or confirm them in the UI.
- `change_event` only reaches back 30 days and needs a `LIMIT`.
- PMax search terms: `search_term_view` returns nothing for PMax. Use `campaign_search_term_insight` (category level), and split conversions by action with `segments.conversion_action_name` on the campaign.

## Step 4: Build the action list and present it

List every pending item in full. For each one give:

- what the change is, in plain words, including the exact entities (campaign, ad group, keyword, list, IDs)
- the evidence behind it
- the channel it will go through: **AdPulse**, **Ted on Hermes**, **existing authorised direct operator**, or **blocked**, using the capability table below
- whether it is consequential

Continue independent authorised work immediately using [the action procedure](../google-ads-orchestrator/references/independent-actions.md). Ask only for unresolved decisions. A hold affects the matching action and its dependencies. If Michael asks a strategy question mid-flow (for example "should we add PMax converting terms to Search?"), answer it with data before continuing.

### Capability table

UI availability describes Google Ads itself. Check Ted’s installed operations separately before promising execution.

| Change | AdPulse | Chrome UI |
|---|---|---|
| Pause or enable an ad group, keyword or ad | yes | yes |
| Add keywords to an ad group | yes | yes |
| Add or remove campaign negatives | yes | yes |
| Add or remove shared negative list keywords | yes | yes |
| Change an ad's final URL | yes | yes |
| Change a campaign budget | yes | yes |
| Change a campaign bidding strategy | yes | yes |
| Location targeting | yes | yes |
| PMax audience signals and search themes | **no** | yes |
| Account default call conversion action | **no** | yes |
| Conversion action primary/secondary, goals | **no** | yes |
| RSA copy edits and new assets | limited (`adCreate`) | yes |

For Planned Work follow [implementation runs](../google-ads-orchestrator/references/implementation-run.md). Separate a private Ted return from the outstanding edit. Use the chosen authorised route once. For an expressly authorised existing direct Google Ads operator, use the bounded adapter for covered decisions and skip the AdPulse submission of that action. Preserve preflight, sweep, QA and handback. Never change routes on an uncertain result.

For [delegated routine RSA copy](../google-ads-orchestrator/references/delegated-ads.md#routine-responsive-search-ad-wording), Planned Work owns the decision. Use the verified in-place operator. Preserve pins, URLs, order and unrelated text. Check the returned ad and review status separately. Do not ask again for covered text edits.

## Step 5: Apply through AdPulse

Follow `references/adpulse-actions.md`.

1. Submit only the current verified action with its personal or delegated decision via `actionsQueueGoogle`. Keep its run ID.
2. Wait about 45-60 seconds, then check `actionRunInfo` for `ActionRunStatusRan` with an empty `errors` list.
3. Verify each change with GAQL (keyword status, ad group status, shared set `member_count`, `campaign.bidding_strategy_type`, budget).
4. Anything you can't read back (such as RSA final URLs): request a scoped readback through Ted.

## Step 6. Desktop work

Send one [scoped request to Ted](../google-ads-orchestrator/references/desktop.md). Reconcile any uncertain AdPulse result before fallback. Use the UI checklist only for permitted operations.

## Step 7. AdPulse sweep

Run [Optimize and Insights](../google-ads-orchestrator/references/sweep.md) separately before closing. A rejection in the analysis leaves AdPulse untouched.

## Step 8. Record and close

Return evidence to the current register. Follow the [single verified close-out](../google-ads-orchestrator/references/finish.md) and keep the BasicOps task status unchanged.

## Related skills

- `google-ads-monthly-review`: produces the review this skill implements
- `google-ads-delivery-qa`: independent check of a worker's action and evidence before the Lead records it as done. Use it for high-stakes changes, or when a change was prepared by another worker.
- `keyword-optimizer`, `bid-budget-optimizer`, `pmax-optimizer`: specialist analysis when an item needs deeper work before approval
- `lhm-project-hub:basicops-task-manager`: BasicOps mutation conventions
