---
name: icon-design
description: Research, select and extend a brand-matched SVG icon family for websites and healthcare content. Use when the user asks for custom icons, better icons, icon research, Streamline, solid people silhouettes, clinical or body-area icons, or says icons look like stick figures, childish, babyish or inconsistent. Compare families, default to solid human silhouettes, create missing icons in the selected family style, and deliver source/licence records and visual previews. Includes pinned Font Awesome Free solid, Phosphor, Health Icons and Lucide starter assets. Does not cover logos or full medical illustrations.
---

# Icon Design

Build a recognisable icon system that suits the client's brand and reads clearly at the size it will appear. A heavier stroke cannot repair weak geometry or an ambiguous metaphor.

## Check for clipped icons

- (2026-12-22) Font Awesome 7 solid glyphs such as person and person-running draw outside their viewBox (path bbox y from -32 to 544 in a 512 box), so the head is cropped. Set `.icon { overflow: visible; }` and check each icon's getBBox() against its viewBox at phone width.

## Required prototype integration

Astro Hub owns this skill. Invoke `/lhm-astro-hub:icon-design` on every homepage, alternate-version, revision and inner-page prototype run, including marketing `homepage-prototype`. Build a client-specific set from the real page concepts and brand tokens; reuse approved assets and extend missing concepts. Deliver SVG assets, a labelled comparison preview, licence notices and an icon register. Record the set and reuse decisions in the local brand system and prototype handback. Custom sets may include upstream, adapted and original artwork; identify each accurately. Do not redraw an approved icon merely to make a revision appear new.

## Research the brand and icon families

Read the existing brand system, user references, actual page headings, card layouts and icon sizes. Preserve established brand tokens and approved assets. Resolve the verified output destination and use the existing website asset structure. Analyse reference images by silhouette, filled/outlined treatment, limb/body proportions, corner style and detail; do not treat them as permission to copy unknown artwork.

For a new set or changed visual direction, research real candidates before building. Read [sources-and-licences.md](references/sources-and-licences.md), browse [Streamline](https://www.streamlinehq.com/) and relevant official catalogues/repositories, and compare two or three credible families. Search actual concepts, including the hardest clinical or audience symbols, rather than choosing from a homepage sample or the bundled starter set alone. The bundled [manifest](assets/manifest.json) provides pinned offline examples, not a prescribed family or a complete catalogue.

Save `icon-research.md` in the verified work folder with the date, search concepts, source/set URLs, candidate names and exact styles/weights. Compare:

| Candidate family + variant | Brand fit and tone | Coverage of required concepts | Clarity at real sizes | Licence/access verified | Select/reject and reason |
|---|---|---|---|---|---|

Use actual candidates in a labelled visual comparison, recoloured with the client tokens. A provider is not a family: choose the exact set and variant (for example a specific Streamline Solid set), not simply “Streamline”. Check current download, modification and client-use rights for those assets. An unlicensed premium preview is research evidence, not a production SVG. Use a suitable accessible alternative when access is unavailable; do not purchase a plan automatically.

On a routine revision, read the existing research and family rules, reuse the approved family, and research only missing concepts or changed requirements. Record reuse and any gaps; do not restart family selection or replace approved artwork without a reason. If browsing is unavailable, record that limitation and use verified existing assets as a provisional option rather than claiming new research.

## Prefer solid human silhouettes

For people, walking/running, pregnancy, children, family and posture, default to solid filled silhouettes with substantial body mass, broad rounded limbs, a clear separate head and minimal internal detail. Avoid thin stick figures, wire-like limbs and cartoon faces. A “Bold” library label does not guarantee this treatment: inspect the actual geometry. Do not thicken an outline with CSS and call it a solid silhouette.

The bundled Font Awesome Free solid people set is a useful starting candidate. It is not mandatory for every brand. Explicit user direction or an already approved client family takes precedence; explain and record a deliberate exception. This preference concerns human figures, not a requirement to make every interface or clinical symbol solid.

## Select one family and record its rules

Choose one primary family and variant that fits the brand and covers the site. Keep the same family within a section and across related human concepts. Do not build a set by picking unrelated favourites from several libraries. If a clinically accurate symbol cannot be covered or extended responsibly, document a limited specialist secondary family and compare it in context before using it.

Write `icon-family.md` (or the existing brand system's icon section) before creating missing artwork: exact family/set/weight, reference asset IDs, native grid/viewBox, safe zone, optical scale, fill or stroke construction, body/limb mass, cap/join and corner treatment, negative space, detail level, colour/duotone rules, intended sizes and accessibility. These are the construction rules for every extension.

Map every page concept to an existing family asset or a named gap in the icon register. Search the selected family's full catalogue for aliases and neighbouring concepts first. Preserve an anatomical landmark and orientation; do not use a generic leg as an exact knee illustration. Use a broader truthful metaphor if a precise drawing would be misleading.

## Create missing icons in the selected style

After checking family coverage, create an original extension or a permitted adaptation for each remaining gap. Read [custom-design-and-qa.md](references/custom-design-and-qa.md). Match the recorded grid, proportions, fill/weight, curves, negative space and detail. Compare each addition beside at least three native family icons at 24/32/48px and in the actual cards. Revise the geometry until it belongs with the set; do not solve a gap by importing a visibly different family.

Mark assets `upstream`, `adapted`, or `original extension in the selected style`. An original extension is not an official library asset, and recoloured stock is not bespoke. Verify rights before editing source geometry and retain required attribution/comments and notices. Do not trace an unlicensed premium preview to bypass download rights. Record unmatched or clinically uncertain concepts as pending rather than inventing accuracy.

## Preview and refine

Generate a comparison sheet from all bundled assets or selected IDs:

```bash
python3 scripts/icon_sheet.py --output /verified/work-folder/icon-review.html
python3 scripts/icon_sheet.py --ids fontawesome-solid-person-walking fontawesome-solid-person-pregnant fontawesome-solid-children fontawesome-solid-user-group --color '#003899' --surface '#EBF3FA' --output /verified/work-folder/audience-icon-review.html
```

Run from this skill folder, or use the script's absolute path. The output is self-contained and contains source/licence details. It is a visual aid, not an approval or a semantic-quality test. It only renders bundled manifest assets: create a separate client comparison for researched candidates and original extensions; do not edit the skill manifest to store client assets.

Read [custom-design-and-qa.md](references/custom-design-and-qa.md) when drawing new shapes, adapting a source, or reviewing rejected icons. Compare at 24/32/48px and at the real card size on desktop and phone. Correct the metaphor, silhouette, proportion and spacing before adjusting weight. For outlined strokes, tune within that family's construction. Never add a blanket CSS stroke to filled path artwork to make it heavier.

Use a labelled comparison when the user is choosing a style or a previous treatment was rejected. Continue authorised implementation when the direction is clear; do not introduce an automatic permission gate for ordinary reversible icon changes.

## Integrate and hand back

- Use local SVG files or deliberate inline SVGs, with explicit CSS width/height. Preserve viewBox and aspect ratio. Check first/last/nth-child padding rules, not only the generic card rule.
- Decorative icons beside visible headings: `aria-hidden="true"`, `focusable="false"`. Standalone meaningful icons need an accessible name; controls need a named button/link and adequate hit area.
- Keep `icon-research.md`, the family rules and an asset register with concept, file, exact family/variant, upstream version/revision or dated export, source URL, checksum, licence/access evidence, adaptation/original-extension notes and decision. Link these from the local brand system and handback. Copy required notices into the website's third-party notices, not only this skill folder.
- Visually inspect the page at desktop and phone sizes. Check equal card dimensions, internal padding, clipping, colour contrast, recognisability and consistency. Do not claim visual quality from an automated count or stroke-width check.
- Save a preview, screenshots and a short selected/pending list in the verified work folder. Report what is stock/adapted/custom and which pages changed. Skill use does not itself authorise deployment, client messages or changes to other pages.
