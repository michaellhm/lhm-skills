---
name: inner-pages-prototype
description: "Build the standard batch of inner prototype pages (About, Services overview, one service page, one condition page and Contact) from a client's approved homepage prototype, reusing the components in the client's brand system (brain/Brand.md, design-system MASTER.md) and homepage, with LHM's standard section flows and background rhythm, then QA and publish them to lhm-prototype. Use this when the user says 'build the inner pages', 'next five pages', 'about, services and contact pages', 'service and condition page prototypes', 'extend the homepage prototype', 'inner page prototypes' 'build out the prototype pages', 'what we treat page', 'condition page layout' or 'service page layout'. Also the section flow and design rules for condition (What we treat) and service pages built directly in a client's Astro site after the prototype stage (Astro mode). Runs after the homepage prototype exists. Needs interview transcripts for copy; publishing needs explicit approval."
---

Reuse the homepage's blocks exactly; never design a variant of an existing block. Record any genuinely new block in the Brand Design System component list (`brain/Brand.md`) so `astro-build` makes it a component. See [Brand Design System and component library](../../references/design-system-components.md).

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder.

# Inner Pages Prototype

Before drafting use the [page writing guide](../../references/page-writing.md). Service and condition pages share a visual rhythm but answer different reader questions. Apply the matching flow for About, directories and Contact. Use the documented client recipe and appointment path. Generic example details are illustrative.

For clinic and suburb detail pages use [astro-location-pages](../astro-location-pages/SKILL.md) for the mini homepage flow, offer placement and rendered checks. Keep the real practice address on nearby suburb pages.

Apply the [clinic copy rules](../../references/clinic-copy.md) to every prototype. Do not carry emergency prompts over from example pages.

Turns an approved homepage prototype into five working inner pages that look like the homepage and follow LHM's standard flows. The design rules come from Michael's review of the first batch (Better Backs, December 2026). Apply them without being asked.

**Read first:** the client's brand system (Step 1), [references/design-rules.md](references/design-rules.md) and [references/page-flows.md](references/page-flows.md). Also read `LEARNED.md` in this folder.

Reference implementation: `lhm-prototype/better-backs/` (about, services, spinal-decompression-therapy, conditions/neck-pain, contact-us), live at `https://lhmstaging.net/prototypes/better-backs/<slug>/`.

## Astro mode: condition and service pages in an existing Astro site

When the client's site is already built in Astro (the `astro-build` stage or later), don't make static prototype pages. Apply the same service and condition flow ([references/page-flows.md](references/page-flows.md)) and [references/design-rules.md](references/design-rules.md) inside `site/`, together with `content-rollout`, which owns the brief, copy, review and tracker:

1. Map every section to an existing component in `site/src/components` and `brain/components/`. Where one is missing (page hero with breadcrumb, card band, ruled columns, goals split, prose section), add one Astro component per section, styled only with the site's tokens. Append the matching rules from [assets/inner-pages-additions.css](assets/inner-pages-additions.css) to the site stylesheet with the token names mapped (navy to the brand's dark colour, cyan to its accent).
2. Record each new component and the page recipe in `brain/Brand.md` (Components and Page recipes) and `brain/components/`. The first condition page and first service page become the template pages for the rest of the rollout.
3. Run `scripts/check_section_rhythm.py` on the built `dist/<page>/index.html`. Use the inner-pages class vocabulary on section elements (`page-hero`, `problem-light`, `sec-alt`, `problem on-dark`, `faq-dark`, `related-white`) so the checker reads the backgrounds.
4. Skip Steps 3 and 6 (lhm-prototype assets and publishing). Deployment follows `content-rollout` and the client's Cloudflare route, each with its own approval.

Reference implementation: Rediscover Physio, `lhmorg/rediscover-physio`, `site/src/pages/knee-pain.astro` (condition) and `site/src/pages/exercise_physiology/index.astro` (service), 9 December 2026.

## Before starting

1. **Delivery contract:** read `${CLAUDE_PLUGIN_ROOT}/references/website-departmental-delivery.md`. `astro-lead` owns state and approvals; this skill is the procedure for the inner-page batch inside the prototype stage.
2. **Page set:** confirm the five pages with the user. Default: About, Services overview, the priority service, the priority condition, Contact. The user's selection overrides the task wording.
3. **Slugs:** take them from the client's `sitemap.json` in `lhm-prototype/<client>/homepage/`, never invented. Prototype paths mirror the slugs (`<client>/about/`, `<client>/conditions/<slug>/`).
4. **Sources:** if a client repo exists, start at `brain/Profile.md` (the brain hub and its For-the-AI instructions), then `Brand.md`, `How We Treat.md`, `AHPRA Compliance.md`, `Services.md`, `Staff.md` and `To Confirm.md`. Then read the client's knowledge records, the interview transcripts (Fathom; check speaker attribution, since diarisation merges co-located clinicians and gives answers to the interviewer), the current website, and any sales mock. Read the task thread, including nested replies.
5. **Writing rules:** `${CLAUDE_PLUGIN_ROOT}/references/anti-ai-writing-guidelines.json`. Australian English, no em or en dashes, AHPRA rules.

## Step 1: Brand system and component inventory

Design consistency comes from the client's brand system, not from memory. Before any build work:

1. **Read the brand sources, in this order:**
   - the client repo's `brain/Brand.md`: Colours, Typography, Spacing and layout, **Components** (with prototype class names), Do and don't, and the design-system decisions table. This is canonical once the prototype is approved.
   - the UI UX Pro Max output, if it exists: `design-system/<client>/MASTER.md` and any `pages/*.md` overrides (often in the client's work or knowledge folder). Use it for tokens, component specs and anti-patterns that Brand.md doesn't cover yet.
   - the approved homepage prototype: the source of the exact markup and CSS.
2. **Run the inventory:**

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/inner-pages-prototype/scripts/component_inventory.py" \
     --homepage <lhm-prototype>/<client>/homepage/index.html \
     --brand <client repo>/brain/Brand.md \
     --design-system <path>/design-system/<client>
   ```

   For each component the page flows need, it reports `reuse` (copy the homepage markup and classes exactly), `reuse+doc` (reuse it; Brand.md doesn't document it yet) or `new` (nothing exists), plus Brand.md gaps and drift (classes Brand.md names that the homepage doesn't define).
3. **Build with what exists.** Map every section in the page flows to an inventoried component before writing markup. Use `new` only when nothing exists. New components use existing tokens only, start from `assets/inner-pages-additions.css`, and follow Brand.md's Do and don't.
4. **Never contradict the brand system.** If Brand.md or MASTER.md conflicts with a rule in design-rules.md, follow the brand system for visual tokens (colours, type, radius, spacing) and design-rules.md for layout and flow. List the conflict in the handback.
5. **Feed the brand system back.** Save the inventory as `component-inventory.md` in the batch folder. List the `reuse+doc` and `new` components (class names, purpose, tokens used) as **proposed Brand.md additions** in the handback. If a client repo exists, update the local `brain/Brand.md` Components section to match, but commit or push it only with explicit approval. Brain updates are an approval point for `astro-lead`, and astro-prototype pushes Brand.md only after prototype approval. If Brand.md is missing or still has gaps, say so in the handback rather than inventing entries.

## Step 1a: Review and extend the icon set (required every run)

Invoke `/lhm-astro-hub:icon-design` and read `${CLAUDE_PLUGIN_ROOT}/skills/icon-design/SKILL.md` for every inner-page batch or revision. Review the homepage icon research, family rules and register against the concepts required by these pages. Search the selected family for missing concepts, then create matching extensions; retain the skill’s solid human silhouette preference. Reuse the approved set exactly, then create original or adapted SVGs for missing concepts in its established style. Label upstream, adapted and original assets accurately. If coverage is complete, record reuse after the review.

Save the updated SVG set, labelled comparison preview, icon register and required licence notices with the shared prototype assets. Check recognisability, consistency, dimensions and accessibility in the actual desktop and phone layouts. Include icon-system additions and asset paths in the proposed local Brand.md updates and handback; retain the existing publishing and brain approval rules.

## Step 2: Source map

Before writing, list every material fact (prices, visit process, equipment, exclusions, hours, address, qualifications) against its transcript timestamp or record. Unverified facts become handback questions, not copy. Check them against `brain/To Confirm.md` first, and propose new open questions for it in the handback rather than writing to the brain without approval. Apply `brain/AHPRA Compliance.md` where it exists. Exclude cure, percentage, superiority, surgery or medication scare, and unsupported paediatric or pregnancy claims. Adding "may" doesn't make a claim acceptable. For treatment pages, add a neutral line on the state of the research.

## Step 3: Shared assets

In the fresh lhm-prototype clone (never a working copy with someone else's uncommitted work; deploys rsync `--delete` from the repo root):

1. Copy the homepage `<style>` into `<client>/assets/css/style.css` unchanged, then append [assets/inner-pages-additions.css](assets/inner-pages-additions.css). Map token names if the homepage differs.
2. Move the homepage SVG `<symbol>`s into `<client>/assets/icons.svg`, referenced as `<use href="../assets/icons.svg#i-name">`. Add missing `menu`, `close`, `mail`, `alert`, `bed`, `screen` concepts through the required `icon-design` workflow, preserving approved geometry and the icon register. Resolve SVG asset URLs relative to each page depth.
3. Copy [assets/main.js](assets/main.js) to `<client>/assets/js/main.js`.
4. Version the CSS and JS (`style.css?v=YYYYMMDDx`) and bump it on every publish.

## Step 4: Build the pages

Follow [references/page-flows.md](references/page-flows.md) exactly. A small Python generator with shared header, footer, hero, offer card, practitioners, first visits, FAQ, related and CTA functions keeps the pages consistent (see the Better Backs work folder `website-pages/2026-12/batch-2-2026-12-08/build/build.py` for a worked example). Every page has:

- `noindex,nofollow`, its own title (about 60 to 68 characters) and meta description (about 120 to 155 characters), one H1, no heading skips.
- Header and nav matching the homepage, with dropdowns for built pages and a mobile menu button. Add the same dropdowns and relative links to the homepage (link and nav edits only).
- Use the client's agreed booking destination for this environment and `tel:` for phone links. Keep prototype journeys on staging when specified. No new backend, CRM or test submission.
- The homepage offer card where the flows say, with the confirmed price only.
- No side callouts, no hero eyebrow under the breadcrumb, no review banner.

## Step 5: Checks (all must pass before publishing)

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

## Step 6: Publish (explicit approval required)

Commit only the client's new page folders, `assets/`, and link edits to `homepage/index.html` and `homepage/sitemap.html`. Push `main` and wait for the "Deploy to lhmstaging" workflow. Then read back every live URL and compare it with the repo (Cloudflare rewrites `mailto:` into `/cdn-cgi/l/email-protection`; check in a browser that it decodes). A push alone isn't proof of deployment.

## Step 7: Save and hand back

Save to `Claude Workspace/Current Clients/<client>/website-pages/YYYY-MM/<batch>/`: `component-inventory.md`, `copy-deck.md`, `source-map.md`, `qa-report.md` (commits, deploy run, live readback, checks passed and not done), `review-handback.md` (numbered clinic questions, proposed Brand.md additions and a draft coordinator note, not posted). Add a short dated entry with links to the client's `Current Projects.md` and project file and read it back. Don't mark tasks complete or contact the client.

## Feedback loop

Michael reviews the live pages and sends design notes. Apply each note to every page that shares the pattern (service and condition pages are one template), re-run Step 5, publish, read back, and record the revision in `qa-report.md`. When a note is a reusable rule, add it to `LEARNED.md` for the next maintainer review.
