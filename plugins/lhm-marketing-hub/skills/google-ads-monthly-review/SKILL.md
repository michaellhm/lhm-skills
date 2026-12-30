---
name: google-ads-monthly-review
description: "Analyse Google Ads performance, determine the AdPulse zone and measurement confidence, reconcile prior commitments, and rank all justified recommendations for small accounts. Use this for monthly AdPulse reviews, optimisation timing and keyword expansion. Use for monthly reviews, zone checks, account health checks, or the review stage of a Google Ads Lead session. The Google Ads Lead owns subsequent action selection and skill chaining."
license: MIT
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Google Ads Monthly Review

For an existing BasicOps review, implementation, sweep or close-out, return to the [Ads orchestrator](../google-ads-orchestrator/SKILL.md) with the existing register. For a new Ted review return the diagnostic result to that same orchestrator. Never perform the save, dispatch or posting steps in test mode.

For a direct or scheduled run, follow the [AdPulse preflight](../google-ads-orchestrator/references/adpulse-preflight.md) after verifying the customer and before the first diagnostic unless the orchestrator already checked this run. Keep the existing delivery limits.

## Purpose

Analyse Google Ads account performance, determine the performance zone and measurement confidence,
run the mandatory diagnostic specialists, and return the full ranked action plan. Only the executive summary shows up to five. The
persistent `google-ads` Lead owns authority classification, sequencing and subsequent implementation.

## Scheduled evidence and delivery

In the scheduled worker use the supplied versioned reference pack in place of opening local files. Invoke the actual specialist skills as usual. Apply [AdPulse detail checks](references/adpulse-detail.md) and [monthly learning and growth](references/monthly-learning-and-growth.md). The host supplies the same-month register separately from the three earlier monthly reviews. Retain the IDs of existing subjects. Put any explanation under a separate heading after the full action list. Use the [delivery rules](references/existing-review.md) for the separate Codex delivery step.

## Monthly operating rules

Read [Monthly priorities](references/monthly-priorities.md) before analysis. This is the required frequency, coverage and output contract for monthly runs. Include the three previous Ads reviews and relevant implementation evidence. Keep unrelated project context out. Scheduled delivery ends at the verified BasicOps handoff.

During every monthly run start with alerts, then review the budget, all paginated AdPulse Optimize and Insights items, and the zone checklist. Check all monthly performance signals in this one pass. Hold routine copy and landing-page optimisation until 90 days, sitelinks, callouts and structured snippets until six calendar months, competitors and campaign structure until three calendar months. Keep healthy work unchanged. Verify Search Console queries and use Keywords Everywhere within the established limits. Prioritise every justified opportunity. Include the short learning recap and keep the first five only in the executive summary. See the monthly priorities contract for details.

## When to Use

- **Quick zone check** — "What zone are we in?"
- **Health check** — Quick account status before a meeting
- **Start of month** — Lightweight analysis without full execution
- **After major changes** — Reassess zone after budget or performance shifts

Read and follow `${CLAUDE_PLUGIN_ROOT}/references/google-ads-monthly-operating-model.md` before starting.
Read `${CLAUDE_PLUGIN_ROOT}/references/google-ads-zone-action-library.md` before selecting actions.

## Prerequisites

- Client name and account details
- Campaign performance data for the last 30 days
- Target CPA or ROAS goal
- Monthly budget target

## How It Works

### Step 1: Load canonical context

Use the canonical Obsidian context envelope supplied by Hermes. It must cover objectives, conversion definitions, service area, budget/targets, campaign strategy, open issues, prior decisions and commitments, Drive destination and any existing BasicOps task. Do not create blank local context files. Report precise gaps.

### Step 2: Data access and comparison

**Option A: Google Ads MCP (Preferred)**
If Google Ads MCP is available, fetch campaign performance data automatically. All accounts live under **MCC 394-736-1921**. Unless the brief specifies another convention, use the last 30 complete calendar days ending yesterday and the immediately preceding 30 complete days. State both inclusive date ranges.

**Option B: CSV Export (Fallback)**
If MCP isn't available, ask the user to provide a campaign performance CSV with columns: Campaign, Cost, Conversions, Conv. Value, CPA, ROAS, Budget. Date range: last 30 days.

**Zone data specifically: use AdPulse MCP directly, don't hand-calculate pacing when it is available.** Read `${CLAUDE_PLUGIN_ROOT}/references/adpulse-integration.md` and pull `pacing`/`kpiPercentage` from AdPulse for Steps 3-4. AdPulse `pacing` controls the pacing axis. The canonical business CPA/ROAS target controls the performance axis; treat `kpiPercentage` as supporting evidence unless canonical context explicitly defines it against that same target. That reference also covers a known gap in the zone matrix (Under-pacing + Poor performance) and how to handle it.

Also reconcile every open commitment from the previous review against live settings. When Ads conversions are zero, falling, inconsistent or suspicious, query GA4 for the same date windows before diagnosing demand or tracking.

### Step 3: Calculate metrics

If AdPulse MCP is connected, pull `pacing` and `kpiPercentage` directly (see `references/adpulse-integration.md`) and skip the manual math below. Only calculate by hand if AdPulse isn't available for this account:

- **Budget Pacing %**: (Actual Spend / Expected Spend) x 100
- **Performance Variance %**: (Actual CPA / Target CPA) x 100 — or ROAS equivalent
- **Remaining Budget**: Monthly Budget - Actual Spend
- **Required Daily Spend**: Remaining Budget / Days Remaining

### Step 4: Determine performance zone and measurement confidence

Judge `Good` or `Poor` against the canonical business target CPA/ROAS. Show current-versus-prior movement separately as trend context; do not use a worsening prior-period comparison to redefine an otherwise on-target result as Poor.

| Budget Pacing | Performance | Zone |
|--------------|-------------|------|
| >110% | Poor (CPA >110% of target or ROAS <90% of target) | Red — CRITICAL |
| ≤110% | Poor | Orange — High |
| <90% | Good (CPA ≤110% of target or ROAS ≥90% of target) | Yellow — Scaling |
| >110% | Good | Blue — Low |
| 90-110% | Good | Green — Maintain |

Under pace with poor performance is Orange. Resolve the cause before scaling. Keep this performance judgement separate from measurement confidence.

Assign measurement confidence independently:

- `high` — core conversion definitions reconcile and Ads/GA4 evidence is consistent
- `medium` — a bounded discrepancy exists but directional performance remains usable
- `low` — missing or conflicting evidence materially affects CPA or action selection

A tracking concern does not by itself make the performance zone Red. Use `unclassified` if evidence cannot support a zone.

If the mechanical matrix produces Yellow but unfinished commitments or a negative trend make scaling unwise, retain `performance_zone=yellow` and add an operational caution such as `treat as orange`. Do not replace the mechanical classification.

See the **Zone Reference** section below for full zone decision trees and execution checklists.

### Step 5: Run the mandatory diagnostic specialists

Before ranking recommendations, dispatch these read-only or prepare-only skill slices and return each
result to the Lead:

1. Run `bid-budget-optimizer` for every active campaign. Return the current bid strategy, observed
   constraints, and one of `keep`, `change`, or `insufficient_evidence`, with the proposed strategy or
   value when change is supported. Include PMax in this assessment.
2. When any PMax campaign is active, run the read-only monthly tactical slice of `pmax-optimizer`.
   Resolve conversion mix, asset/listing constraints, search themes, audience signals and scaling
   evidence. Do not defer this diagnostic until after the monthly handoff.
3. When any Search campaign is active, run the read-only/prepare-only slice of `keyword-optimizer`,
   even when the first-pass evidence does not yet show obvious waste. Return retain/pause/add
   decisions, negative-keyword candidates and match-type findings or an explicit
   `insufficient_evidence` result. Produce the Editor CSV and negative TXT whenever supported by the
   evidence; these files are preparation artefacts and do not authorise an Ads mutation.
4. Run `google-ads-conversion-audit` for the account and every active campaign. Use GA4 evidence when
   the Ads configuration or event firing is unclear. Return its one-page content to the monthly Lead
   for inclusion in the consolidated review; do not create a separate conversion file in this mode.
5. Trigger other specialists only where account evidence supports them.

These diagnostics do not authorise live mutations. They resolve preliminary observations into exact
recommendations for the Lead.

### Step 6: Rank the full action plan

Cover every matched checklist item. A finding can support keeping an existing setting. Rank its highest-impact
candidates first, then filter them through live evidence, client economics, prior commitments and
campaign-level exceptions. A failing campaign may justify Orange/Red repair actions inside a Yellow
account, but the account's mechanical zone must remain unchanged.

Provide every justified action in priority order after the relevant diagnostic skill has run. A
final action must state the actual change, retention decision, or bounded investigation. Do not use
“run [skill]”, “confirm whether”, “review”, or “clean up” as the action when the available specialist
can resolve it now. Each recommendation must include:
- Action title and urgency
- Estimated impact
- Specific metrics to target
- Reasoning
- Owning specialist skill
- Dependencies and verification method
- Authority class: `lead` or `michael`
- Mutation scope: `read_only`, `prepare_only`, `manual_execution`, or `consequential_approval`

### Step 7: Dispatch, save and verify delivery

Saving the read-only monthly report and creating its review record are part of delivery, not consequential Google Ads actions. Do this **before** asking for approval.

1. Read the client's canonical service file and use its exact Google Drive destination for Google Ads deliverables. Do not infer a folder from the client name when a destination is recorded.
2. Return the completed consolidated review and any evidence-supported implementation files to Hermes. Include every promised CSV/TXT body under `## Supporting file bodies`, with `### EXACT_FILENAME` and one csv/text fence per file, so the bounded delivery worker can save and verify all manifest items. Hermes submits one bounded monthly-review delivery job to the configured ChatGPT/Codex bridge; it must not require a direct Drive or BasicOps connector in the Hermes session.
3. The delivery worker validates the required manifest, saves and reads back every manifest item, then captures the observed Drive file IDs/URLs, byte counts and parent folder. Missing specialist completion, a missing required file or failed readback is a delivery failure, not an optional omission.
4. In the same job, the worker invokes `lhm-project-hub:basicops-task-manager`, deduplicates and creates or updates the review parent, writes the discussion and reads it back.
5. Hermes polls the recorded delivery run ID and resumes it rather than submitting duplicates. It may proceed to the approval gate only after receiving verified Drive and BasicOps URLs.

If the destination is missing, dispatch is unavailable, either connector is unavailable, or either readback fails:

- preserve the completed report content in the worker result;
- set the business work state to `needs review` (or `failed` when no report was produced);
- state the exact missing destination, permission or verification problem;
- say `analysis complete; delivery incomplete`, preserve the delivery run ID and do not silently save somewhere else.

### Weekly highlights and Monday email

For scheduled reviews, the report must contain exactly one literal `ads_digest` fenced JSON object with exactly these five keys: `light`, `status_reason`, `stage`, `highlights`, `next_action`. `light` is red/orange/yellow/blue/green/unknown; `highlights` contains one to four strings copied verbatim from `## Highlights`; `next_action` is copied verbatim from `## Start here`. Keep analytics, actions and handback metadata outside this object. Do not wrap it in an `ads_digest` envelope or label the fence `json ads_digest`. Read `references/monday-digest.md` in this skill even when it is not supplied in the evidence pack. Have the router run `scripts/validate-report.py REPORT_PATH` before delivery when the reader cannot run it directly; correct formatting against the existing evidence rather than rerunning research. A consequential action awaiting approval does not prevent delivery of its review.

For the scheduled weekly flow, follow `references/monday-digest.md`. Include a short Highlights section and Start here action in the report and return the matching `ads_digest` JSON block. The registered deterministic email script sends one Lily HTML/text digest only after terminal child results and verified delivery receipts. Report-only requests never send email.

### Step 8: Hermes overview, BasicOps record and approval gate

Return the compact overview and structured handback defined in the operating model after the delivery
worker returns all verified links. Put the key metrics, campaign breakdown including bid-strategy
verdicts, performance zone, measurement confidence, full ranked action list, matched-zone
checklist, artefact URLs, authority classes and any exact consequential decision in the BasicOps
discussion; do not create execution subtasks merely
from report delivery. If a Michael decision is actually required, set the governed waiting-on-Michael
state. Otherwise hand the action register to the Google Ads Lead for sequential dispatch.

The Google Ads Lead classifies each action before building the review pack. Lead-authorised actions become
`approved` automatically and enter the sequential queue. Consequential actions remain
`waiting_approval` and Hermes asks Michael only for the exact decision required. Do not stop the
entire action register merely because one action requires Michael.

### Step 9: Record specialist provenance

For every selected action, name the skill that produced or owns it:

| Issue Identified | Recommended Skill |
|-----------------|-------------------|
| Budget cuts/increases | `bid-budget-optimizer` |
| Keyword waste/negatives | `keyword-optimizer` |
| Ad performance/refresh | `ad-copy-generator` |
| Landing page issues | `landing-page-optimizer` |
| Conversion definitions, imports, firing or campaign goals | `google-ads-conversion-audit` |

Include specific parameters to pass to the next skill.

### Separate interactive execution requests

Scheduled runs stop at delivery. Only for a separately authorised interactive implementation, hand off to the shared guided
task execution protocol. Lead-authorised actions may begin immediately; Michael-authorised actions
wait at their exact consequential gate:

`${CLAUDE_PLUGIN_ROOT}/references/guided-task-execution.md`

Read it and follow it. Hermes dispatches exactly one approved action at a time. After every worker handback, record evidence and status in Obsidian and BasicOps before dispatching another action.

Respect the intake's execution ceiling. If it says review-only, prepare-only, manual implementation,
or no Ads mutations, build and deliver the complete pack but do not start live execution. Mark the
next approved manual item `waiting_manual_execution`; this is an execution handoff, not a strategy
approval gate.

## Required review pack

Save and verify one decision document in `google_ads/YYYY-MM/` before the BasicOps handoff:

`google-ads-monthly-review-YYYY-MM.md`

It combines the executive review, conversion audit, bid/budget findings, keyword findings, PMax
findings, other triggered specialist findings and the atomic implementation checklist. Keep the
executive section to one page; supporting sections may continue below it. Include a distinct
`Michael approval required` section for consequential actions. Every checklist item must name the
exact object, current state, proposed state and verification step.

Create separate files only when they are directly useful for implementation. When Search is active
and the evidence supports changes, these normally include:

- `keyword-changes-<client-slug>-YYYY-MM.csv` for Google Ads Editor;
- `negative-keywords-<client-slug>-YYYY-MM.txt` for reviewed, paste-ready negatives.

Other specialist implementation artefacts are conditional. Store every generated file in the same
canonical folder, link it from the combined review, and read it back. Internal worker evidence and
QA receipts remain in the structured handback rather than becoming extra human-facing reports.

The delivery manifest must contain the combined review plus every implementation file promised by
a specialist result. A run may reach the decision handoff only when every manifest item has a
verified Drive URL and the required specialist child runs are terminal and QA-passed. Otherwise say
`analysis complete; delivery incomplete`, identify the first incomplete stage and preserve its run
ID for resumption.

### Consolidated monthly review format

**File**: `google_ads/YYYY-MM/google-ads-monthly-review-YYYY-MM.md`

Keep the opening executive review to one printed page. Lead with data and avoid a preamble or
wrap-up. The specialist findings and implementation sections follow beneath it in the same file.

Include the **Execution Checklist for the matched zone only** (see Zone Reference section below). Do not paste all five zone checklists — only the one that applies.

```
# Google Ads Monthly Review: [Client Name]
Date: [Today's Date]

## Performance Zone: [Emoji] [Zone] — [Priority]

Measurement confidence: [High/Medium/Low] — [one-line reason]

## Highlights
- [Evidence-backed result or change, with the comparison period]
- [Main issue or opportunity, preserving measurement uncertainty]

## Start here
[First concrete action or exact approval needed]

### Key Metrics
- Monthly Budget: $X,XXX | Actual Spend: $X,XXX (XX% of month elapsed)
- Budget Pacing: XXX% | Target CPA: $XX | Actual CPA: $XX | Performance vs Target: XX%
- Prior 30d CPA: $XX | Change: XX%

### Prior Commitments
| Commitment | Live verification | Status |
|------------|-------------------|--------|
| ... | ... | Applied/Partial/Not applied/Unknown |

### Campaign Breakdown
| Campaign | Spend | Conv | CPA | vs Target | Bid strategy | Verdict |
|----------|-------|------|-----|-----------|--------------|---------|
| ... | ... | ... | ... | ... | ... | ... |

## Top opportunities
- GA-01 | High | [Highest-impact supported action]

## Review coverage
[Complete or Partial, then evidence and blockers]

## AdPulse recommendations
[Counts, IDs, decisions and reasons for Optimize and Insights]

## Zone checklist
[Every relevant finding, with status, evidence and any action ID]

## Optimisation history
[Last verified work, outcomes, due dates and exceptions]

## Keyword expansion
[Search Console, Keywords Everywhere, demand, overlap and budget fit]

## Full action plan
- GA-01 | High | [Finding, impact, owner, authority, verification, date]
[Continue for every justified recommendation]

## Next review
[Dates, pending tests, decisions and evidence to collect]

## Conversion Tracking Findings
[Current versus recommended goal state, firing/import evidence, confidence and exact action.]

## Bid & Budget Findings
[Campaign verdicts and supporting evidence.]

## Keyword Findings
[Retain/pause/add, negatives, match-type and blocked-term findings, or not applicable.]

## PMax Findings
[Monthly tactical checklist findings, or not applicable when no PMax campaign is active.]

## Implementation Checklist
[Approved routine work with exact object/current/proposed/verification fields.]

## Michael Approval Required
[Consequential actions only, or "None".]

## Implementation Files
- [Editor CSV URL when produced]
- [Negative keyword TXT URL when produced]
```

## Tips

- Follow the registered monthly rotation for each client
- Do not skip consequential approval gates
- Follow zone priorities: Red/Orange before Yellow/Green
- For execution across skills, return to the persistent `google-ads` Lead

## Related Skills

- **Bid & Budget Optimizer**: Run when budget issues are identified
- **Keyword Optimizer**: Run when wasted spend is flagged
- **Ad Copy Generator**: Run when ad performance is poor
- **Landing Page Optimizer**: Run when conversion rate needs improvement

---

*Quick zone check — let AdPulse guide your priorities*

---

## Zone Reference

### Zone Determination Matrix

| Budget Pacing | Performance | Zone | Priority |
|--------------|-------------|------|----------|
| >110% (Over) | >110% CPA or <90% ROAS (Poor) | Red | CRITICAL |
| ≤110% (Under or on pace) | >110% CPA or <90% ROAS (Poor) | Orange | High |
| <90% (Under) | ≤110% CPA or ≥90% ROAS (Good) | Yellow | Medium |
| >110% (Over) | ≤110% CPA or ≥90% ROAS (Good) | Blue | Low |
| 90-110% (On Pace) | ≤110% CPA or ≥90% ROAS (Good) | Green | Maintain |

Use these lists as diagnostic questions within the monthly cadence. Proposals must respect history, minimum intervals and existing approval limits. Never make changes during a scheduled run.

### Red Zone Execution Checklist

Stabilise the patient: check vitals, treat life-threatening issues first, then stabilise.

**Check baseline or changed circumstances**
- [ ] Budget reduced to 80-90% of ideal daily calculation
- [ ] Budget allocation tweaked to favour best performers
- [ ] Conversion actions are firing (check GA4 directly via `analytics-mcp` before asking the client — see "Conversion quality before volume" in the philosophy doc)
- [ ] Geo-targeting tight enough
- [ ] Search partners performance checked
- [ ] Ad extensions - all relevant types exist
- [ ] Search term audit - wasted spend focus
- [ ] Blocked search terms checked
- [ ] Competitor analysis - check ads and special deals
- [ ] Best campaigns - can they be expanded? (duplicate with different bid strategy / match type upgrade / demographics / audiences / geo)

**Account health in this monthly review**
- [ ] Budget reduced to 80-90% of ideal daily calculation
- [ ] Budget allocation tweaked to favour best performers
- [ ] All ads approved
- [ ] No 404 errors on landing pages

**Delivery and traffic in this monthly review**
- [ ] Budgets lasting all day - adjust bids down if not
- [ ] Search terms - wasted spend focus
- [ ] Check troubleshooter to find weak metrics

**Investigate performance within the monthly review**
- [ ] Check performance & add bid modifiers on anomalies (devices / locations / audiences / demographics)
- [ ] Pause/exclude poor performers (landing pages / ad groups / ads / keywords / search terms)
- [ ] Bid strategy - change/experiment?
- [ ] Landing page speed
- [ ] Bounce rate or time-on-page metrics

### Orange Zone Execution Checklist

Flip the Red Zone priorities: performance fixes on top, budget increases only once performance is back on track.

**Check baseline or changed circumstances**
- [ ] Budget allocation tweaked to favour best performers
- [ ] Conversion actions are firing (check GA4 directly via `analytics-mcp` before asking the client — see "Conversion quality before volume" in the philosophy doc)
- [ ] Feed issues checked
- [ ] Geo-targeting tight enough
- [ ] Search partners performance checked
- [ ] Ad extensions - all relevant types exist
- [ ] Search term audit - wasted spend focus
- [ ] Blocked search terms checked
- [ ] Competitor analysis - check ads and special deals
- [ ] Best campaigns - can they be expanded? (duplicate with different bid strategy / match type upgrade / demographics / audiences / geo)

**Account health in this monthly review**
- [ ] Budget allocation tweaked to favour best performers
- [ ] All ads approved
- [ ] No 404 errors on landing pages

**Delivery and traffic in this monthly review**
- [ ] Budgets lasting all day - adjust bids down if not
- [ ] Search terms - wasted spend focus
- [ ] Check troubleshooter to find weak metrics

**Investigate performance within the monthly review**
- [ ] Check performance & add bid modifiers on anomalies (devices / locations / audiences / demographics)
- [ ] Pause/exclude poor performers (landing pages / ad groups / ads / keywords / search terms)
- [ ] Bid strategy - change/experiment?
- [ ] Landing page speed
- [ ] Bounce rate or time-on-page metrics

### Yellow Zone Execution Checklist

Easy zone: increase budgets where impactful, expand existing campaigns, then add new campaign types/networks.

**Check baseline or changed circumstances**
- [ ] Budget allocation - increase where impactful
- [ ] Raise bids in best campaigns
- [ ] Blocked search terms checked
- [ ] Turn on search partners?
- [ ] Ad extensions - all relevant types exist
- [ ] Best campaigns - can they be expanded? (duplicate with different bid strategy / match type upgrade / keyword expansion / new ad formats / demographics / audiences / geo)
- [ ] Remarketing campaigns?
- [ ] Pay-for-conversions (display)?
- [ ] Add new campaign types?
- [ ] New networks (Bing)?

**Account health in this monthly review**
- [ ] Budget allocation - ensure top performers are not limited
- [ ] All ads approved
- [ ] No 404 errors on landing pages

**Delivery and traffic in this monthly review**
- [ ] Budgets lasting all day? Increase budgets if not

**Investigate performance within the monthly review**
- [ ] Check performance & add positive bid modifiers on anomalies (devices / locations / audiences / demographics)
- [ ] Bid strategy - change/experiment?

### Blue Zone Actions (ordered steps)

Assess the Blue options in order. Record where the sequence should stop.

1. [ ] Assess the commercial case for more budget
2. [ ] Consider lower bids on weaker campaigns, then exclusions for verified poor segments
3. [ ] Decrease budget on poorer performers if bids alone do not pull spend back
4. [ ] Turn off worst-performing keywords / ad groups / campaigns as a last resort

### Green Zone Maintenance

- [ ] Test a new strategy or experiment (use the stability to learn)
- [ ] Incremental optimisation - small, low-risk improvements
- [ ] Monitor competitor impression share and offers
- [ ] Plan for next month / anticipate seasonal shifts
- [ ] Document what is working as a template for other accounts
