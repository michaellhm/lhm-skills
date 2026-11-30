---
name: astro-prototype
description: "Design and build the homepage prototype for an Astro website project using the proven LHM homepage flow (Clinic Layout V2 for single-location clinics, the section library for multi-location providers): research the live site and discovery call, write three target-market personas and a homepage brief, set the design system with UI UX Pro Max, build a conservative, non-AI-looking homepage in the client's own brand with the sitemap's top-level navigation only, verify desktop and phone, then extract the CSS and JavaScript into assets, save design-system/MASTER.md and the brain/Brand.md style guide, and publish to lhm-prototype for client approval. Use this when the user says 'prototype', 'homepage prototype', 'homepage mock-up', 'homepage concept', 'homepage redesign', 'HTML prototype', 'static prototype', 'mockup', 'preview the design', 'design the site', 'the Better Backs layout', 'the Eyecentric layout', 'Clinic Layout V2', 'style guide' or 'brand guide' for an Astro build. Runs after the sitemap is approved. Requires the ui-ux-pro-max design-system run, a passing check_no_inline.py on the finished prototype, a brain/Brand.md style guide, and explicit approval before anything is published to lhm-prototype."
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill's narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.

# Astro Prototype

This skill turns the client's live site, discovery call and approved sitemap into one polished, clickable homepage that looks like it belongs to a well-run, established business: calm, credible, specific to that client, and free of the tells that make a page read as AI-generated. The design decisions made here are the ones the Astro build inherits, so the finished prototype is plain HTML with external CSS and JS, and the design is recorded in `design-system/MASTER.md` and the client's `brain/Brand.md`.

Every client is different. The layouts and section library here are a starting kit, not a template to fill in. Decide what this business's homepage needs from the research, then pick, reorder, drop or invent sections to suit.

**Proven layouts.** Two worked examples are bundled:

- [Clinic Layout V2](references/clinic-layout-v2.md) with `assets/better-backs-homepage-example.html`: the single-location clinic layout Michael approved on Better Backs and refined on Eyecentric. Start from this when he asks for "the Better Backs layout", "the Eyecentric layout" or "the Rediscover layout", and by default for one-clinic allied health, chiro or optometry practices.
- [Section library](references/section-library.md) with `assets/healthstin-homepage-example.html`: multi-location providers with funding schemes and referrers.

Keep the chosen layout's structure and replace every word, colour and photo with the client's own. The example files are single-file builds; use them for patterns and code, not as a skin to recolour.

A local prototype that has not been pushed and has no observed commit is not published.

---

## Before Starting

1. **Delivery contract** — read `${CLAUDE_PLUGIN_ROOT}/references/website-departmental-delivery.md` and validate the envelope. Read `${CLAUDE_PLUGIN_ROOT}/references/delivery-artifact-contract.md` before producing the artefact.
2. **Client context** — read and follow `${CLAUDE_PLUGIN_ROOT}/references/obsidian-context-contract.md`. Inspect the canonical client folder and any existing prototype or brand material. Preserve history and any established design. Never overwrite an existing prototype; add a new version.
3. **Approved sitemap** — read the approved `sitemap.json` from `astro-sitemap`. If the sitemap is not approved, stop and say so. At this stage the prototype uses only the sitemap's **top-level navigation** (the first-level page names, slugs and order) plus the business type, services and audience. Do not build dropdowns, mega menus or inner pages from it yet.
4. **Client repo** — the client repo made by `client-repo-setup` must exist, with `brain/Brand.md` present. If it does not, stop and run that skill first.
5. **Writing rules** — read `${CLAUDE_PLUGIN_ROOT}/references/anti-ai-writing-guidelines.json`. Australian English, no em or en dashes in customer copy, no invented facts, prices, staff or results, and AHPRA rules wherever they apply.
6. **Own learnings** — read `LEARNED.md` in this skill folder and apply any entries.

## Step 1: Scope

Use the `AskUserQuestion` tool:

> "Which pages should I prototype?"

Options: "Homepage only" (most common), "Homepage plus one service page", "All core pages", "Specific page".

Also ask whether the client already has an established brand (logo, colours, fonts), and which layout to start from if it is not obvious (Clinic Layout V2 or the section library). The brand answer decides how Step 4 treats the design-system output.

## Step 2: Gather the inputs

- **Current website.** Fetch the homepage and two or three inner pages (a service page, a location or clinic page, the team page). Extract their hero line and any messaging worth keeping, services, funding schemes, locations and addresses, phone number, reviews and testimonials (verbatim), partner and accreditation logos, awards, team members, and every reasonably sized photo and video. Photos on service and location pages are often better than the homepage ones, so check them. `scripts/scan_site_assets.py` lists images with their pixel sizes. Many clinic sites sit behind Cloudflare or WP Engine and block a burst of `curl` requests to inner pages: read inner pages through the real browser and space out asset downloads by a few seconds. Also pull partner, supplier and brand logos from their products or partners pages.
- **Brand.** Take colours from the live site itself, especially the footer, buttons and clinic or location pages, not just the logo. Note the site's current fonts. Run `scripts/contrast.py` on every text/background pair you plan to use. If the only logo is a small PNG, run `scripts/trace_logo.py` to make crisp `logo.svg` and `logo-white.svg` files, check them zoomed in, and ask the client for their vector originals.
- **Discovery call.** If there is a Fathom recording of the onboarding or strategy call, read the transcript. Take the headline the client approved, their own words about what makes them different, their real new-patient process and the technology they use.
- **Navigation.** Copy the top-level items from the approved sitemap, in its order. No dropdowns at this stage.
- **Reference sites.** If the person names reference sites or earlier LHM prototypes (for example on lhmstaging.net/prototypes/), look at them for structure and tone, not for copy.

## Step 3: Write the personas and homepage brief

Identify the three main target markets who land on this homepage (plus referrers if referrals matter to the business, as they do for NDIS, aged care and most allied health). For each, write a short persona: who they are, what they search, what they need to see quickly, what worries them, and what wins them. Then build a table mapping each need to a homepage section.

Save it as `personas-and-homepage-brief.md` next to the prototype, using `assets/personas-brief-template.md`. `assets/healthstin-personas-example.md` shows a finished one. This brief is the spec for the page. If a section on the page does not serve a need in the brief, cut it.

## Step 4: Set the design system with UI UX Pro Max (required)

This step is not optional. Do not pick colours, fonts or a style from memory.

1. Invoke the `ui-ux-pro-max` skill and use its design-system step: `search.py --design-system "<product type> <industry> <keywords>" -p "<Client Name>" --persist`, run from that skill's own folder, using the exact command form the skill documents. Use the business type, services and audience from the sitemap and the personas brief as the query. `--persist` writes its `design-system/MASTER.md`; keep that file beside the prototype (Step 9 finalises it).
2. If the run returns something that does not fit (wrong industry, wrong tone), re-run with different keywords rather than forcing it. Use its `--domain` searches (style, typography, colour, ux) to settle any single dimension you are unsure about.
3. **Record an adopt, override or reject table** covering every recommendation: pattern, style, colours, typography, effects, and the anti-patterns it lists. For each, write `adopt`, `override` or `reject`, and one line of reasoning. This table goes into `design-system/MASTER.md` and `brain/Brand.md` in Step 9.

Rules for the table:

- **The client's brand and [the anti-AI design rules](references/anti-ai-design.md) win every conflict.** UI UX Pro Max's style and pattern picks (for example "exaggerated minimalism" or "before and after") often produce exactly the AI look this skill exists to avoid. Mark those `reject`.
- **Existing clients keep their established brand tokens.** Use their palette: a dark neutral for headings, dark bands and footer; their brand colour as the accent; a darker shade of it for buttons on white (at least 4.5:1); a neutral light grey for alternate sections. Add a secondary brand colour only for one specific job. Mark the matching recommendation `override` and use UI UX Pro Max for what the brand does not cover (spacing, component style, interaction).
- **Fonts.** A readable, professional pairing. Lexend for headings with Source Sans 3 for body works well for health and ageing audiences. Matching the client's current font is also fine; ask if unsure.
- **AHPRA-regulated clients: reject testimonial and social-proof patterns.** If the recommended pattern or the chosen layout includes testimonials, star ratings, patient reviews, before-and-after, or "trusted by" counters, mark each `reject` with the reason "AHPRA advertising rules", and drop or replace that layout section. Use credentials, process and plain service information instead.
- **Check contrast and tap targets** before adopting a palette. Reject a combination that fails.
- **Never ship placeholder claims.** Real copy from the sitemap, client site and call, not lorem ipsum, and not invented numbers.

## Step 5: Build the homepage

Read [the anti-AI design rules](references/anti-ai-design.md) before writing any markup, then the layout reference you chose for the proven sections and how each one is built.

Design and iterate the page as one `index.html` with its CSS in a `<style>` block and its JS in a `<script>` block, so changes are quick. Step 8 splits it into `assets/` before anything is checked or published. To keep that split mechanical:

- **Never use `style="..."` attributes.** Give the element a descriptive class and put the rule in the `<style>` block.
- **Class names are descriptive and stable** (`.hero-section`, `.card-grid`). The Astro build reuses them, so do not rename them after approval.
- **Every colour, font and spacing value comes from `:root` tokens** taken from the adopted/overridden rows of the table. No one-off hex values in components.
- Classic scripts only (no `type="module"`). JS is for menus, tabs, carousels and similar interactions. FAQ sections use `<details>` and `<summary>`.

Page rules:

- `<html lang="en-AU">`, Google Fonts `<link>` (or self-hosted fonts), inline SVG icons or CSS pseudo-elements for decorative icons.
- **Navigation:** the sitemap's top-level items only, one row at 1280 and 1440, a Menu button on phones. No dropdowns yet.
- Container around 1400px wide. Mobile-first CSS with breakpoints at roughly 640, 960 and 1200px.
- Copy: plain, specific, Australian spelling, no em dashes. Keep the client's best existing lines. Quote reviews word for word where AHPRA allows reviews at all. Never invent statistics, response times, awards or claims; take figures only from the client's own site and say where they came from.
- Add `<meta name="robots" content="noindex, nofollow">`. Do not add a visible "concept for review" banner or a "Homepage concept by Local Health Marketing" footer credit; the noindex tag and the staging URL already mark it as a draft.
- Images may be hotlinked from the client's site while iterating (check they load with a staging referrer), but save the final images into `assets/images/` before publishing.
- If a section needs a photo the client does not have yet, use a free-licence stock photo (for example Unsplash, Unsplash Licence) saved in `assets/images/`, and record the photographer and licence in the brief's open questions so it gets replaced. Never ship a "photo to come" placeholder panel.
- **Accessible:** visible focus states, sufficient contrast, labelled controls, `alt` text, `prefers-reduced-motion` respected, semantic headings, one `h1`.

Save it in the client working folder, resolved through the routing contract: `astro-prototype/YYYY-MM/<slug>/index.html` (slug `homepage` for the homepage) with the brief beside it. For several directions, use `v1.html`, `v2.html` in the same folder sharing one `assets/`, and add a floating `<nav class="version-nav">` before `</body>` with `aria-current="page"` on the current pill.

## Step 6: Verify before showing anyone

Follow [QA and verification](references/qa-and-verification.md). In short: the nav stays on one row at 1280 and 1440, nothing scrolls sideways at 375, all images and video load, interactive pieces work by mouse and keyboard, contrast passes, and the copy has no AI tells. Look at real screenshots, not just DOM numbers; `scripts/screenshot.sh` captures and crops full-page desktop shots. Check the page against the personas brief and the sitemap's top-level navigation, and that nothing in the copy is invented.

## Step 7: Iterate with feedback

Expect several rounds. Typical feedback and the fixes that worked are in [feedback patterns](references/feedback-patterns.md); read it when feedback arrives, because the same comments come up client after client. Keep iterating on the single file. Changes after the client has seen a version go in as a new version, never by overwriting history.

## Step 8: Extract the CSS and JavaScript into assets

When the design is settled and before publishing, split each page:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/astro-prototype/scripts/extract_inline_assets.py" <prototype folder>/index.html
```

It moves every `<style>` block into `assets/css/style.css` and every inline script into `assets/js/main.js`, in document order, and replaces them with one `<link rel="stylesheet" href="./assets/css/style.css">` and one `<script src="./assets/js/main.js"></script>`. `<script type="application/ld+json">` stays inline. It refuses to overwrite asset files that already have content (use `--force` only when replacing your own earlier extraction), and it lists any `style="..."` attribute it finds: move each one to a named class by hand. For `v1.html`/`v2.html`, extract the first version, then merge the others' differences into the same shared files by hand.

The finished folder:

```
<slug>/
  index.html          (or v1.html, v2.html)
  personas-and-homepage-brief.md
  assets/
    css/style.css
    js/main.js
    images/
```

Then run the inline check:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/astro-prototype/scripts/check_no_inline.py" <prototype folder>
```

It prints `<file>:<line>: <reason>` for each inline style attribute, inline style block or inline script, and exits 1 if there are any. Fix every finding and re-run until it exits 0. Do not continue while it fails, and do not argue the check down. Re-take the Step 6 screenshots at 1440 and 375 and confirm the page looks identical to the single-file version.

## Step 9: Save the design files

Write both files from the same decisions. Never invent a value; every token comes from `assets/css/style.css` and the Step 4 table.

1. **`design-system/MASTER.md`** beside the page folders (`astro-prototype/YYYY-MM/design-system/MASTER.md`). Start from the UI UX Pro Max `--persist` output and rewrite it so it describes the design actually built, not the raw recommendation: colour tokens with hex, role and contrast note; fonts, scale, weights and line height; spacing scale, content widths and breakpoints; components with their class names; the do and don't list including AHPRA rejections and anti-AI rules; and the adopt, override and reject table. `astro-build` reads this file from `lhm-prototype/<client>/design-system/MASTER.md` to write the client repo's design rules, so it is published with the prototype.
2. **`brain/Brand.md`** in the client repo, keeping its frontmatter (`type: brand`, `client`, `updated`, `sources`). Replace each `> gap:` line with real content, so that no `> gap:` line remains: colours, typography, spacing and layout, components, do and don't, and the design-system decisions table. Set `updated` to today's date and fill `sources` with the UI UX Pro Max run (with the query used), the prototype path, `design-system/MASTER.md` and any client brand material. A `Brand.md` with no `> gap:` lines is treated as "brand written" by the stage detector, so do not leave a placeholder behind, and do not remove a gap that you have not filled.

**Write `Brand.md` locally only. Do not commit or push it yet.** A pushed `Brand.md` moves the stage detector on to `astro-build`, so it is committed in Step 12, only after the client approves the prototype. If the design changes during review, update `MASTER.md` and the local `Brand.md` to match the version being reviewed.

## Step 10: Publish the prototype (after explicit approval)

Ask first, and wait for a clear yes:

> "Publish the prototype to `github.com/michaellhm/lhm-prototype` under `<client>/`?"

Approval to build is not approval to publish, and publishing needs explicit approval every time. On a yes, follow [publishing](references/publishing.md): independent QA, the `lhm-prototype` repository conventions, the deploy watch and the hash readback of the live URL. In short:

1. Check whether `lhm-prototype` is cloned locally. If not, clone `github.com/michaellhm/lhm-prototype`. Never create a separate per-client prototype repo.
2. Copy each page folder into `<lhm-prototype clone>/<client>/<slug>/` and `design-system/MASTER.md` into `<lhm-prototype clone>/<client>/design-system/MASTER.md`. One folder per client. Do not touch other clients' folders.
3. Commit and push:

   ```bash
   cd <lhm-prototype clone>
   git add <client>/<slug>/ <client>/design-system/
   git commit -m "feat(<client>): add <slug> prototype"
   git push
   ```

4. Confirm with the observed commit, the deploy run and the live URL, with its hash checked. A prototype without an observed commit and URL is not live. Offer to publish the matching sitemap at the same time.

## Step 11: Approval stop

Stop here for client approval of the prototype and its copy. Use the `AskUserQuestion` tool:

> "Review the prototype. Does the design direction and the copy look right?"

Options: "Approved", "Changes needed", "Create another page prototype", "Create an alternate version to compare".

If several versions exist, record which one was approved (for example "v2 approved"). The Astro build starts only from an approved prototype. Changes go in as a new version or a revised page, never by overwriting history; re-run Steps 6, 8 and 9 for each new version.

## Step 12: Record the approval, then push `Brand.md`

Only after the client's explicit approval:

1. Record the prototype approval in the internal project file (LHM Knowledge vault, per the routing contract): the approved version and its `lhm-prototype/<client>/` path, who approved it, when, and the evidence (for example the email or call). Read it back. `astro-lead`, `build-brain` and `astro-build` read the approved version from there.
2. Make sure the local `brain/Brand.md` and the published `design-system/MASTER.md` match the approved version, then commit and push the client repo to `main`:

   ```bash
   git add brain/Brand.md
   git commit -m "docs(brain): write brand style guide from approved prototype"
   git push
   ```

3. Read the push result back and report the actual commit. If the push failed, say so.

If the client has not approved, leave `Brand.md` uncommitted and report the prototype as awaiting approval.

## Handback

Return the departmental handback per the delivery contract:

- the prototype path and the personas brief;
- what each section is for, in a sentence or two, tied to the personas;
- what was checked and at what widths;
- the `extract_inline_assets.py` and `check_no_inline.py` results;
- the `design-system/MASTER.md` path and where the adopt, override and reject table is recorded;
- the publish commit and URL (or "not published");
- the approval status and where it is recorded;
- the `Brand.md` commit (or "not pushed: awaiting approval");
- anything that needs the client: missing photos, claims to confirm, services only some locations offer.
