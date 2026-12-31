---
name: astro-location-pages
description: "Build and verify Astro location and suburb pages as short homepages. Use this when a user asks for a location page, nearby suburb page, catchment rollout, or mini homepage for a clinic. Distinguish a real branch from a neighbourhood served by a practice elsewhere."
---

# Astro location pages

Apply the [page writing guide](../../references/page-writing.md) to each place. Brief from this client’s own language, the actual serving team and a verified local need. Preserve the homepage voice and shared components. Keep the branch or catchment distinction through metadata and schema.

A visitor landing here first should be able to choose a practitioner, explore a concern, locate the real practice and book. Keep the areas directory as a directory unless the user includes it. Service detail pages, condition pages and migration work have their own flows.

## Establish the location

Read the client Brain, approved sitemap and current homepage components. Reconcile the address, hours, services, roster, phone, booking route and offer against the client's records. Preserve existing slugs, practical travel information and approved copy. Use another client's example for structure only.

- **Physical branch.** Use “in [place]” only for a verified address there. Scope staff, treatments, hours, map, booking destination and structured data to that branch.
- **Nearby suburb.** Use “near [suburb]” or “serving [suburb]” in the title and single H1. Name the actual clinic suburb and street in the opening copy. Keep the real address in directions, maps, footer and any business schema. Never invent branches, local phone numbers, patient numbers, partnerships or travel times. A keyword alone does not establish a branch.

## Build the short homepage

Use the site's Astro components, tokens, photography and content schema. Use one shared composition with typed per-place content. Keep an existing approved layout when specified, including subsequent placement changes. The default order is:

1. Local hero with breadcrumb, real location, booking and phone. Follow with a compact strip of practical information and links.
2. Local introduction with the actual team, short bios and profile links.
3. Common concerns with four relevant, linked condition cards where available.
4. **Place the shared new patient offer immediately after the concerns and before services.** Render once. Use the current authorised price, inclusions, exclusions, eligibility and booking destination for this location. Confirm terms separately for live use. When no offer is authorised, use a factual first-appointment panel in that position. Omit unsupported claims. Never inherit another page's promotional or funding assumptions.
5. Compact service highlights with photos and links, plus the first visit guide.
6. Getting here from this suburb. Include the actual entrance, local route, parking or access, hours, map and any verified directions video. Check transport links with the operator. Make the route useful in both directions where appropriate.
7. Short, practical accordion FAQs, including one specific to this journey. Close with booking and phone at the actual clinic.

Use [clinic copy rules](../../references/clinic-copy.md). Give each suburb a distinct introduction, everyday context, journey and local question. If only a place-name substitution is possible, flag the gap for review. Avoid padding with generic local history.

## Approve and verify

Use [content rollout](../content-rollout/SKILL.md) for briefing and editorial review. For a new pattern, show one working example first when approval is pending. Use an already approved example and the user's latest edits directly for an authorised batch. Freeze the expected order from that decision before checking candidates.

Run the Astro checks and build. For pages with a main landmark and top-level sections, run the bundled checker on every rendered detail page. Use the actual section identifiers, including the offer or appointment panel immediately after concerns. Each identifier comes from data-location-block, aria-labelledby or id, in that order. Example with illustrative identifiers:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/astro-location-pages/scripts/check_location_flow.py" \
  --order hero,team,concerns,offer,services,visit,faq,closing \
  --booking /book-online/ --clinic "Actual clinic suburb" \
  site/dist/areas/*/index.html
```

Group branches by actual destination and locality. On other markup, compare the same roles in the rendered DOM. The checker covers section order, booking and phone links at both ends, the real locality in the hero, and conflicting business addresses in JSON-LD. Manually check the offer terms and booking destination, profile and travel links, address, FAQ schema, mobile wrapping, menu and local details. Verify unaffected pages. Follow [website QA](../website-delivery-qa/SKILL.md) and [staging](../../references/cloudflare-staging.md) for authorised delivery. Report approval state, tested URLs and any gaps separately from launch.
