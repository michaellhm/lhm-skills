---
title: Google Ads desktop checks through Ted
description: Screen locations for an approved operation on Hermes.
---

# Desktop checks through Ted

Use the [Ted desktop contract](../../google-ads-orchestrator/references/desktop.md). The following paths are reference material for an installed, separately approved operation. They grant no access. During inspection never interact with an editor or save. Stop on changed scope or a partial failure.

- Sitelinks and callouts. Check Assets, association level, source, linked campaigns, duplicates and destinations. Verify the association separately from the asset itself.
- Automated assets. Check the exact account-level toggle and source. Do not disable other categories.
- Scripts and rules. Check schedule, timezone, next run, end date and overlapping budget instructions. Never run a script to inspect it.
- Conversion count. Verify ID, source and name, then Count separately from goal inclusion, call duration and action optimisation.

## UI paths

**PMax audience signals and search themes**

- Path: Campaigns > (PMax campaign) > Asset groups > table view > pencil icon in the "Audience signal" column. This opens "Edit signals".
- Search themes: expand the "Search themes" panel, type into "Add search themes", press Enter.
- Audiences: under "Audience signal", click "Additional signals" > "Interests and detailed demographics", then type into the search box.
  - Results show their type (Affinity, In-market). Pick the type that was approved.
  - Names differ slightly from how people say them: in-market is "Sport & Fitness", not "Sports & Fitness". Use `find` to locate options by label and type.
  - The search box keeps the previous query. Triple-click it before typing a new one.
- Click "Save" at the bottom. On success it returns to the asset groups table, and the "Audience signal" column shows the new signal.
- **Health policy:** Google rejects health-intent search themes (for example "physio appointment booking") under "Health in personalised advertising", and highlights them in red. Stop, reconcile the remaining selection and ask Michael before changing scope. Don't propose health-condition or booking-intent themes, or custom/past-patient health audiences.

**Account default call conversion action**

- Path: Goals > Conversions > Conversion settings (`/aw/conversions/customersettings`) > "Call conversion action" > choose from the dropdown > Save.
- The summary row shows the selected action when saved.
- GAQL check: `SELECT customer.call_reporting_setting.call_conversion_action FROM customer`.

**Conversion action primary/secondary and campaign goals**

- Path: Goals > Conversions > Summary, or the campaign's settings > Goals.
- This is a consequential change. Get explicit approval for the exact action and state.

## Known behaviours

- "Confirm it's you" re-authentication can appear before saves. Only Michael can complete it. If a previous session's pending draft is waiting on it, don't resubmit it without asking.
- Google Ads Editor changes Michael makes himself count as done only on his confirmation. Record them as owner-reported until they're read back.
- Screenshots come back at the full coordinate frame. Use `scale: 0.5` for quick looks, and full scale before precise clicks.
