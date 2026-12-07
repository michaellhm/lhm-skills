---
name: inner-pages-prototype
description: "Build the standard batch of inner prototype pages (About, Services overview, one service page, one condition page and Contact) from a client's approved homepage prototype, using LHM's standard section flows, homepage components and background rhythm, then QA and publish them to lhm-prototype. Use this when the user says 'build the inner pages', 'next five pages', 'about, services and contact pages', 'service and condition page prototypes', 'extend the homepage prototype', 'inner page prototypes' or 'build out the prototype pages'. Runs after the homepage prototype exists. Needs interview transcripts for copy; publishing needs explicit approval."
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder.

# Inner Pages Prototype

Turns an approved homepage prototype into five working inner pages that look like the homepage and follow LHM's standard flows. The design rules come from Michael's review of the first batch (Better Backs, December 2026). Apply them without being asked.

**Read first:** [references/design-rules.md](references/design-rules.md) and [references/page-flows.md](references/page-flows.md). Also read `LEARNED.md` in this folder.

Reference implementation: `lhm-prototype/better-backs/` (about, services, spinal-decompression-therapy, conditions/neck-pain, contact-us), live at `https://lhmstaging.net/prototypes/better-backs/<slug>/`.

## Before starting

1. **Delivery contract:** read `${CLAUDE_PLUGIN_ROOT}/references/website-departmental-delivery.md`. `astro-lead` owns state and approvals; this skill is the procedure for the inner-page batch inside the prototype stage.
2. **Page set:** confirm the five pages with the user. Default: About, Services overview, the priority service, the priority condition, Contact. The user's selection overrides the task wording.
3. **Slugs:** take them from the client's `sitemap.json` in `lhm-prototype/<client>/homepage/`, never invented. Prototype paths mirror the slugs (`<client>/about/`, `<client>/conditions/<slug>/`).
4. **Sources:** read the client's knowledge records, the interview transcripts (Fathom; check speaker attribution, since diarisation merges co-located clinicians and gives answers to the interviewer), the current website, and any sales mock. Read the task thread, including nested replies.
5. **Writing rules:** `${CLAUDE_PLUGIN_ROOT}/references/anti-ai-writing-guidelines.json`. Australian English, no em or en dashes, AHPRA rules.

## Step 1: Source map

Before writing, list every material fact (prices, visit process, equipment, exclusions, hours, address, qualifications) against its transcript timestamp or record. Unverified facts become handback questions, not copy. Exclude cure, percentage, superiority, surgery or medication scare, and unsupported paediatric or pregnancy claims. Adding "may" doesn't make a claim acceptable. For treatment pages, add a neutral line on the state of the research.

## Step 2: Shared assets

In the fresh lhm-prototype clone (never a working copy with someone else's uncommitted work; deploys rsync `--delete` from the repo root):

1. Copy the homepage `<style>` into `<client>/assets/css/style.css` unchanged, then append [assets/inner-pages-additions.css](assets/inner-pages-additions.css). Map token names if the homepage differs.
2. Move the homepage SVG `<symbol>`s into `<client>/assets/icons.svg`, referenced as `<use href="../assets/icons.svg#i-name">`. Add `menu`, `close`, `mail`, `alert`, `bed`, `screen` if needed.
3. Copy [assets/main.js](assets/main.js) to `<client>/assets/js/main.js`.
4. Version the CSS and JS (`style.css?v=YYYYMMDDx`) and bump it on every publish.

## Step 3: Build the pages

Follow [references/page-flows.md](references/page-flows.md) exactly. A small Python generator with shared header, footer, hero, offer card, practitioners, first visits, FAQ, related and CTA functions keeps the pages consistent (see the Better Backs work folder `website-pages/2026-12/batch-2-2026-12-08/build/build.py` for a worked example). Every page has:

- `noindex,nofollow`, its own title (about 60 to 68 characters) and meta description (about 120 to 155 characters), one H1, no heading skips.
- Header and nav matching the homepage, with dropdowns for built pages and a mobile menu button. Add the same dropdowns and relative links to the homepage (link and nav edits only).
- Booking links to the client's existing booking route (new tab), phone `tel:` links. No new backend, CRM or test submission.
- The homepage offer card where the flows say, with the confirmed price only.
- No side callouts, no hero eyebrow under the breadcrumb, no review banner.

## Step 4: Checks (all must pass before publishing)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/astro-prototype/scripts/check_no_inline.py" <client>/<page-folder>
python3 "${CLAUDE_PLUGIN_ROOT}/skills/inner-pages-prototype/scripts/check_section_rhythm.py" <client>/*/index.html <client>/conditions/*/index.html
```

Then in a browser (local static server):
- links and assets return 200; planned links show the notice
- no horizontal overflow at 375, 768, 1024, 1280 and 1440 px; screenshots at phone, tablet and desktop
- mobile menu opens and closes; dropdowns open on hover and keyboard focus; breadcrumb visible at every width
- focus states, alt text, contrast from tokens
- the contact form submits nothing (no POST in the network log)

Scan the copy for claims with `scripts/extract_copy.py <client folder> <slugs…>` and check every fact against the source map.

## Step 5: Publish (explicit approval required)

Commit only the client's new page folders, `assets/`, and link edits to `homepage/index.html` and `homepage/sitemap.html`. Push `main` and wait for the "Deploy to lhmstaging" workflow. Then read back every live URL and compare it with the repo (Cloudflare rewrites `mailto:` into `/cdn-cgi/l/email-protection`; check in a browser that it decodes). A push alone isn't proof of deployment.

## Step 6: Save and hand back

Save to `Claude Workspace/Current Clients/<client>/website-pages/YYYY-MM/<batch>/`: `copy-deck.md`, `source-map.md`, `qa-report.md` (commits, deploy run, live readback, checks passed and not done), `review-handback.md` (numbered clinic questions and a draft coordinator note, not posted). Add a short dated entry with links to the client's `Current Projects.md` and project file and read it back. Don't mark tasks complete or contact the client.

## Feedback loop

Michael reviews the live pages and sends design notes. Apply each note to every page that shares the pattern (service and condition pages are one template), re-run Step 4, publish, read back, and record the revision in `qa-report.md`. When a note is a reusable rule, add it to `LEARNED.md` for the next maintainer review.
