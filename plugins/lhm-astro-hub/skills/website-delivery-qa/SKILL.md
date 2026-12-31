---
name: website-delivery-qa
description: "Verify sitemap, prototype or Astro build delivery against its dispatch envelope, artefact, approval boundary and completion test. Use this when the user says 'verify the handback', 'website delivery QA', 'check the website handback', or for final completion QA after site-launch-qa and Jaimee’s review."
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Website Delivery QA

Use the [page writing guide](../../references/page-writing.md) in review mode on every changed page. Compare rendered content with accepted wording, family, voice evidence and links, including metadata, FAQ schema, shared cards and mobile booking. For staging, require the triggering push, deployed revision and response on the actual hostname. A green build with a skipped upload fails.

For clinic and suburb detail pages use [astro-location-pages](../astro-location-pages/SKILL.md) for the mini homepage flow, offer placement and rendered checks. Keep the real practice address on nearby suburb pages.

For clinic websites run the [rendered copy check](scripts/check_clinic_copy.py) from the [clinic copy rules](../../references/clinic-copy.md) on the full build. Verify flagged pages and repeat the sweep on the deployed output.

Independently verify the named Lead (`astro-lead`) and the required entry skill (`astro-sitemap`, `astro-prototype`, `astro-build`, `astro-form` or `site-launch-qa`), source and artefact readback, the correct specialist skill, the mutation boundary, relevant checks, and any publication's observed remote commit SHA, branch and Cloudflare deployment URL. Contract: [Website departmental delivery](../../references/website-departmental-delivery.md). Code under test is the Astro project in `site/` of the client repo. Do not repair during QA.

Return exactly one verdict: `pass`, `correction_required`, `waiting_approval`, or `blocked`, with evidence. Missing entry-skill evidence is `correction_required`; unavailable destination or permission is `blocked`; prepared but unapproved publishing is `waiting_approval`. A production deploy without explicit approval is `correction_required`.

## Content revisions

For service and condition detail pages, independently recover the original family recipe and full prototype from the pre-round evidence. Rerun the [template checks](../content-rollout/SKILL.md#template-contract) against both the chosen reference and every rendered route. Compare source order, section purpose, card and FAQ counts, media, appointment blocks and CTA positions and destinations. Return `correction_required` for missing evidence, an unapproved deviation or a comparison only to the latest draft. A matching abbreviated brief or passing background rhythm cannot clear this check.

For shared staging verify [GitHub and Cloudflare staging](../../references/cloudflare-staging.md). Match the remote `main` SHA to a successful automatic deployment and check the agreed hostname. Report manual uploads separately.

For a content round verify the actual [content-rollout](../content-rollout/SKILL.md) run, [feedback review](../astro-orchestrator/SKILL.md#feedback-before-content), Brain revision and applicable rules, authorised pages and templates, `copywriting` work and `content-quality-auditor` results. Cross-check the actual diff against the feedback and previously reviewed pages. Distinguish human decisions from generated work. Missing execution evidence requires correction. Check delegated drafts against [private content decisions](../../references/private-content-decisions.md). Independently verify the two decisions and the actual private revision. Keep a pending Brain decision at waiting_approval. A private pass covers only the checked draft. Check the same candidate in desktop and mobile browsers, inspect screenshots, navigation, FAQ interactions, metadata, images, layout and safe CTA destinations. Identify the build and untested areas. Repeat affected checks after corrections. Separate private renders, staging and published results. No form submission or external action.

## Completed-site handback

For a finished website, apply [Website completion QA](../../references/website-completion-qa.md). Verify the combined `site-launch-qa` report includes source-linked approved client requests, browser evidence, Jaimee’s actual real-device results, performance, full-page SEO coverage, sitemap/robots validation and any repair/live/GSC submission state, and GTM/GA4/event/GSC evidence, required production rechecks and fix/retest disposition. Use the declared scope for an intermediate prototype/build handback; do not require live-site evidence for that stage or label an intermediate pass as project completion.

Missing required results or pending manual checks are `correction_required`; unavailable required source/account/device access is `blocked`. Failed mandatory checks need correction or documented authorised acceptance. Do not convert a prepared checklist, simulated phone viewport or published GTM snippet into a completed human or tracking test. Link the verified report in the handback; no repair, publication or automatic message is authorised by this review.
