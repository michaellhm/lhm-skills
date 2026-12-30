---
name: web-delivery
description: Use in Persistent Work for website feedback, Content Brain changes, a scoped content rollout and independent desktop and mobile QA before review. Keeps staging and live publishing separate.
---

# Web Delivery

From [Chief of Staff](../chief-of-staff/SKILL.md), verify platform, approved source material, exact repository, branch, revision, private preview destination, feedback owner and canonical page paths. Map each feedback item to a requirement and test. Resolve page-count conflicts against the approved list before rollout. Keep unrelated pages out of scope.

1. Invoke the native route. For Astro use `lhm-astro-hub:astro-orchestrator`. Verify the project state and use `client-repo-setup` only for authorised missing setup. Invoke `build-brain` on first adoption or `update-content-brain` for an existing Brain. Use service facts, approved feedback and source references. Separate unresolved claims from accepted rules. For WordPress use `lhm-wordpress-hub:start-wordpress` and the site's approved content source. Record its revision as the Brain equivalent.
2. Independently inspect the Brain diff, identifiers, claims, audience, locations, exclusions and examples. Confirm what changed and what remained protected. Return failures through the [same session](../../references/handoff.md). Record the exact checked revision. Do not begin content rollout before it passes.
3. Apply `content-rollout` against that revision and the exact paths. Call `copywriting`, `content-quality-auditor`, `seo-page-brief` and `seo-delivery-qa` where applicable, or WordPress `page-copywriter` and `visual-qa`. Verify actual calls, scoped diff, rendered output, build and link checks. Preserve existing work that already meets the requirement. Record a single build revision and evidence per page.
4. Invoke the platform's `website-delivery-qa`. Independently exercise every approved page on the same private build using Playwright or the authorised browser. Check desktop and mobile viewports, nav, text and image clipping, overflow, links, booking destinations, forms up to submission, headings, metadata, keyboard focus and console errors. Capture distinct per-page evidence at each viewport. Avoid real bookings, submissions, tracking changes and outbound messages. A screenshot alone does not verify interaction.
5. Feed discrepancies to the existing Claude session with the page, requirement, observed failure, expected result and retest. Reopen dependent checks via `rework` when a source or build changes. Reconcile every feedback item, including omissions, against the latest revision. Return the changed pages, before and after evidence, preview, diff and tests for [review](../../references/handoff.md#review-and-report). Keep public deployment separate.
