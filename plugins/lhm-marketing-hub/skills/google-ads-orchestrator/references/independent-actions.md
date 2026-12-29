# Continue independent Google Ads actions

A weekly review answers what happened. A request to carry out the recommendations also needs a record for each action. Preserve an earlier review receipt separately. Match each register to one parent task, verified customer, execution brief and Claude conversation. Never use another account's execution as authority.

## Start or resume

1. In Planned Work verify the interactive instruction, task, existing reviews, stops and exact scope. Distinguish a scheduled analysis from explicit follow-through. Respect private-only, holiday, trial, spend and publication constraints. A later implementation request may permit additional preparation without permitting any live edit.
2. For delegated work use the approved Ted route. Reuse the verified session, or dispatch once if eligible. If Ted cannot claim a parent under review, preserve that review. Only where authorised and supported, check for an existing linked execution subtask before creating one, with one parent, account and route. Reconcile ambiguous submissions before retrying. Verify actual claim, session, context packet and cited readback before supplying work. Never issue authority on a timer. Report any route failure separately and keep independent permitted checks moving. A local check cannot stand in for a requested Claude job.
3. Follow the orchestrator's AdPulse preflight and current evidence checks. Keep all recommendations, even when there are more than five. Split a diagnostic, preparation and any proposed live edit into separate IDs when they have different evidence or authority. A missing decision holds only that action and its genuine dependants. An unavailable tool holds only checks that need it. Keep the execution session available for the next decision.

For Persistent Work follow [implementation runs](implementation-run.md) before dispatch and on every return. Set intent, operating mode and verified channel. Act on the helper’s next_step. A completed preparation row can never discharge an outstanding implementation.

## Select one action at a time

Use the departmental register. For a deterministic check run `python3 -B scripts/next_action.py` from the orchestrator folder with JSON on standard input. Use string IDs. No client names, credentials or personal records are needed.

```json
{
  "parent_id":"parent", "customer_id":"customer", "session":"verified-session",
  "actions":[
    {"id":"GA-01","decision":"pending","execution_status":"waiting_approval","mutation_scope":"consequential_approval","dependencies":[]},
    {"id":"GA-02","decision":"approved","execution_status":"not_started","mutation_scope":"read_only","dependencies":[],"eligible":true},
    {"id":"GA-03","decision":"approved","execution_status":"not_started","mutation_scope":"prepare_only","dependencies":["GA-02"],"eligible":true}
  ]
}
```

Here GA-02 can proceed while GA-01 waits. GA-03 follows a verified GA-02. Derive eligibility from current scope, authority, owner, evidence, account and session checks. Review the helper's decisions bucket inside Planned Work. Resolve routine evidence gaps with the same worker or a dated recheck. Send only genuine reserved decisions to Michael. The helper only sorts supplied evidence. It cannot approve, submit or verify work.

- Reconcile running, uncertain and QA states first. Resolve ambiguous writes by inspecting the same entity and operation. Never repeat an unverified mutation. Once a job is safely parked, select independent work. Resolve circular dependencies before releasing affected items.
- For `check_next`, independently verify the exact action again and use its owning skill. For each live change verify [a covered Persistent Work decision](delegated-ads.md) or Michael's exact item approval, the reference, permitted channel and matching before-state. A lead's preparation approval or general request to finish work cannot satisfy this. Never elevate the provider's permission ceiling. Keep a changed proposal pending until the new version is approved.
- Record QA verdict and evidence reference at each step. A completed action requires independent QA pass and evidence. Live actions also require the exact live readback reference. Verify post-change state against intended values. Record unrelated automation separately. Do not count a proposed edit, a preparation pack or pre-existing state as an applied change.
- Give a bounded correction to the same session on a specific QA failure. Retest the actual revision. Keep an unchanged failure held with its reason. Recompute after every result and continue in the same run. Skip settled actions on resume. After an explicit decision, update only the matching IDs, recheck actual state and dependencies, and resume through that session.

## Hand back progress

When nothing else can run, compare every action to its acceptance test. Show separately what was verified, prepared, changed live, deliberately left unchanged, waiting on evidence and awaiting Michael. For each decision include target, current and proposed values, rationale, impact, rollback and the exact choice. Keep a dated owner and trigger for dependencies. Include the verified resumable Claude link privately and in the authorised internal review where appropriate.

Update the existing internal review in place under Planned Work's handback rules for verified progress. Label unfinished implementation explicitly. Keep project notes and private receipts current. Never duplicate a broker receipt. Leave the review and session open while decisions remain and follow the active queue policy. Supervised work waits for Workshop release before the next account. An exhausted queue or all verified helper output never authorises final close-out. Preserve the two-list sweep, acceptance, explicit close-out and broker requirements.
