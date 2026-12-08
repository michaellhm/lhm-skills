---
name: blog-migration-plan
description: "Prepare an evidence-led blog migration plan before a website rebuild or CMS move, including URL-by-URL keep/update/combine/retire decisions and draft redirect CSVs. Use this when the user says 'blog migration plan', 'audit old blog posts before migration', 'which blogs should we keep', 'consolidate legacy articles' or 'plan blog redirects'. Works for Astro, WordPress and other target platforms; planning only, not redirect implementation or post-launch repair."
---

# Blog migration plan

Produce a reviewable migration decision for every discovered current post and historical alias, with explicit evidence gaps. Preserve useful questions and search equity; do not optimise for an arbitrary smaller post count.

## Context and authority

Read [client knowledge routing](../../references/obsidian-context-contract.md) and [artefact delivery](../../references/delivery-artifact-contract.md). Resolve the registered knowledge, work and repository destinations. Read current service scope, goals, website state, approved sitemap, actual target routes/copy, blog production plan and prior migration work. Reuse verified existing work, reporting conflicts between older plans and later decisions. If a supplied meeting explains the migration, retrieve its relevant transcript before interpreting the brief.

This invocation authorises investigation and planning. It does not authorise blog rewriting/deletion, image removal, redirects, indexing submissions, publication, DNS or client emails. Task creation, attachment or updates require the user's authorisation or an explicit calling workflow; otherwise prepare the resume brief locally. Reuse an appropriate existing task when authorised, put detailed context in its discussion, and verify the saved files and message. Do not silently change dates, owners or status.

Default output: the verified client work folder's existing website planning/migration area, otherwise `blog-migration-plan/YYYY-MM/<run-id>/`. Keep raw evidence, reviewed plan and generated drafts together. Read only applicable details in [evidence and decisions](references/evidence-and-decisions.md).

## Establish the real inventory

Verify the live origin from client records and the site itself. Enumerate sitemap indexes and all relevant post sitemaps, including pagination. Cross-check against read-only published CMS exports/API, blog pagination, crawl exports and historical redirect/URL lists where available. Respect crawl limits. Never treat a configured crawler as a successful crawl.

Record source membership, exact URL, title, topic, publication/modification dates, useful material, internal links, clinical/content concerns and featured/inline media references. Preserve URL variants and historical aliases in a separate reconciliation. Compare URL sets, not just counts. Clearly distinguish current published posts, historical URLs, drafts and unverified discoveries; do not revive removed posts automatically. Use full post text for editorial decisions, plus targeted rendered checks of important or suspicious pages. Report any incomplete content/crawl coverage.

## Verify performance access and relevance

Discover available GSC tools and existing authorised read-only routes. A configured server, existing key file or third-party traffic estimate is not verified property access. Confirm the exact property and permission through an authenticated read. If access fails, continue inventory/content analysis and mark GSC unavailable; never turn missing data into zero traffic. Do not print or copy credentials into reports.

Aim for up to 16 months of final web-search page/query data, with equal recent/prior periods and a year-ago period when useful. Record actual dates, filters, country, timezone, pagination, extraction date, returned coverage and cohort definition. Use the client's relevant market (Australia for Australian clients) separately from global figures; country is not a local patient or conversion. Preserve numeric zero only for a returned row; use null plus explicit status for absent/unavailable data. Explain query privacy/internal limits and avoid summing queries as though they equal page totals. Compare query intent and ranking mix, not just total clicks. For important live pages with no performance row, use read-only URL Inspection if available; keep its indexing evidence separate from traffic and do not request indexing.

Use analytics, conversions and external-link evidence when available and authorised. Do not infer bookings from search clicks or call internal links backlinks. Missing backlink data is a gap, not zero links. Use demand tools selectively in the correct market with a bounded credit budget; estimated demand supports editorial judgement, not site traffic. Record spend and failures.

## Decide per URL

- **Keep:** distinct useful intent; preserve URL where practical. A new article is not weak merely because traffic has not appeared.
- **Update:** retain useful intent/URL but improve outdated facts, clinical evidence, usefulness or imagery. Diagnose before promising a metadata-only fix.
- **Combine:** genuinely overlapping intent and useful content can be incorporated into an equivalent destination. Name what to carry across. Verify actual target copy, not just its slug or sitemap presence.
- **Retire:** obsolete, out-of-scope or unhelpful content without an equivalent destination. State the loss/trade-off and link uncertainty; low traffic alone is insufficient.

Map overlap to actual condition/service/audience pages and planned articles. Keep useful informational guides distinct from conversion pages. Do not call overlap proven cannibalisation or claim blog volume caused ranking loss without evidence. Avoid commissioning duplicates of already approved upcoming articles.

For each destination record `built`, `placeholder`, `not_built`, `unknown` or `not_applicable`. Built is not proof of content equivalence or approval. Never propose an irrelevant homepage/service redirect just to preserve metrics. Retained same-origin/path URLs need no redirect. A changed retained URL or equivalent combine may need a one-hop 301. Where no equivalent exists, propose 404/410 after review rather than inventing a redirect. Record existing bad mappings separately; observation does not authorise repair. Preserve useful aliases and reject chains, cycles, conflicts and self-redirects.

Where relevant, flag clinical guarantees, unsupported mechanisms, treatment comparisons, discontinued services and unsafe/outdated guidance for professional review. Consult current authoritative guidance for high-stakes conclusions; screening flags are not clinical/legal verdicts. Record image URLs and provenance evidence, not guessed rights based on filename, age, branding or hosting. Unknown rights can justify proposing replacement imagery while preserving useful text. Include videos/theme assets as an explicit coverage limit when not examined.

## Generate and verify the planning pack

Assemble the plan using [the input/output contract](references/plan-schema.md). Do not copy client data, IDs or credentials into the reusable skill. Run:

```bash
python3 <skill-dir>/scripts/export_plan.py --input <reviewed-plan.json> --output <verified-run-directory>
```

The exporter is offline: it validates structural/redirect invariants and writes the inventory, 301-only draft, all-URL disposition draft, image manifest, clinical register and URL table. It does not choose editorial decisions, fetch evidence, certify equivalence, approve or deploy. Every route stays `approved_for_implementation=NO`. It refuses to overwrite existing generated files; use a new run directory for a revised plan. No server-specific import is produced.

Write `report.md` alongside the exports: recommendation, exact inventory reconciliation, GSC access/coverage and market trends, prioritised rewrites/consolidations, lost-traffic/link trade-offs, image/clinical findings, destination dependencies and uncertainties. Include a source register with retrieval dates, URLs/IDs and exact request/filter/period metadata; retain permitted raw exports. Clearly label blog-only scope versus a whole-site map. Link the old whole-site map as historical evidence and require reconciliation before launch.

Verify one disposition per discovered URL, exact source-set reconciliation, counts, null versus zero, correct market/date/cohort labels, no redirect-to-placeholder claim, and that each material decision traces to evidence. Inspect output CSVs and read back durable file metadata/parent/URL using the delivery contract. Update the existing canonical website note with the evidenced result, pack references, next owner and open gates. Do not claim complete if files or required evidence were not verified; return the partial work and exact gap.

Hand back a concise recommendation, pack links, a resume brief and one next owner. A migration plan is ready for review even with clearly marked evidence gaps; deployment readiness requires separately approved decisions, equivalent finished targets, clinical/image review as applicable, final whole-site reconciliation and implementation/launch QA. Routing through `astro-lead` does not turn this planning artefact into customer copy or implementation authority.
