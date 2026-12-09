---
name: icon-design
description: Select, adapt and review professional SVG icon sets for websites and healthcare content. Use when the user asks for custom icons, better icons, clinical or body-area icons, icon libraries, or says icons look childish, babyish, sketchy or inconsistent. Includes pinned Phosphor, Health Icons and Lucide starter assets, licence records and a comparison-sheet generator. Does not cover logos or full medical illustrations.
---

# Icon Design

Build a recognisable icon system that suits the client's brand and reads clearly at the size it will appear. A heavier stroke cannot repair weak geometry or an ambiguous metaphor.

## Required prototype integration

Astro Hub owns this skill. Invoke `/lhm-astro-hub:icon-design` on every homepage, alternate-version, revision and inner-page prototype run, including marketing `homepage-prototype`. Build a client-specific set from the real page concepts and brand tokens; reuse approved assets and extend missing concepts. Deliver SVG assets, a labelled comparison preview, licence notices and an icon register. Record the set and reuse decisions in the local brand system and prototype handback. Custom sets may include upstream, adapted and original artwork; identify each accurately. Do not redraw an approved icon merely to make a revision appear new.

## Choose the approach

Read the existing project/design context and inspect the actual headings, card layout and icon sizes. Preserve the current site and established brand. Use the verified output destination; for an existing website, keep its established asset structure rather than creating a duplicate site.

Read [sources-and-licences.md](references/sources-and-licences.md) when choosing or adapting a library. The bundled [manifest](assets/manifest.json) records pinned upstream revisions, original filenames, licences and SHA-256 hashes.

- **Phosphor:** start here for general audience, activity, workplace and service concepts. Compare Bold and Duotone before drawing anything.
- **Health Icons:** start here for anatomical and clinical subjects. Its outline icons can be filled SVG geometry, not editable strokes.
- **Lucide:** use for restrained interface symbols and as a reference for consistent custom construction. Its rules describe the Lucide family, not a requirement to redraw every other family onto a 24px grid.

These sources form a toolkit. Do not assemble a section by picking an unrelated favourite from each. Prefer one family and weight within a section. Mixing families across sections can work after comparing optical size, corner treatment, detail and weight in the actual page.

## Select before drawing

Map each heading to a literal, recognisable concept and compare existing candidates. A runner, workstation or family symbol is usually clearer than a small scene with many stick figures. For anatomical subjects, use an accurate body-area symbol; a generic leg is not an exact knee illustration. If no accurate candidate exists, record that gap and choose a broader truthful symbol or create a considered adaptation.

Do not describe recoloured stock artwork as bespoke. Label output as upstream, adapted, or original. Keep upstream licence notices with redistributed assets, including adaptations.

The starter set is a small offline sample, not the complete catalog. Search the official repository for missing concepts, verify the selected asset and its licence, and pin the source revision when adding it to a project. Avoid shipping an entire icon package for a handful of icons.

## Preview and refine

Generate a comparison sheet from all bundled assets or selected IDs:

```bash
python3 scripts/icon_sheet.py --output /verified/work-folder/icon-review.html
python3 scripts/icon_sheet.py --ids phosphor-bold-person-simple-run phosphor-bold-desktop phosphor-bold-users-three phosphor-bold-first-aid-kit --color '#003899' --surface '#EBF3FA' --output /verified/work-folder/audience-icon-review.html
```

Run from this skill folder, or use the script's absolute path. The output is self-contained and contains source/licence details. It is a visual aid, not an approval or a semantic-quality test.

Read [custom-design-and-qa.md](references/custom-design-and-qa.md) when drawing new shapes, adapting a source, or reviewing rejected icons. Compare at 24/32/48px and at the real card size on desktop and phone. Correct the metaphor, silhouette, proportion and spacing before adjusting weight. For outlined strokes, tune within that family's construction. Never add a blanket CSS stroke to filled path artwork to make it heavier.

Use a labelled comparison when the user is choosing a style or a previous treatment was rejected. Continue authorised implementation when the direction is clear; do not introduce an automatic permission gate for ordinary reversible icon changes.

## Integrate and hand back

- Use local SVG files or deliberate inline SVGs, with explicit CSS width/height. Preserve viewBox and aspect ratio. Check first/last/nth-child padding rules, not only the generic card rule.
- Decorative icons beside visible headings: `aria-hidden="true"`, `focusable="false"`. Standalone meaningful icons need an accessible name; controls need a named button/link and adequate hit area.
- Keep an asset register with concept, file, family/weight, pinned source, licence, adaptation notes and decision. Copy required notices into the website's third-party notices, not only this skill folder.
- Visually inspect the page at desktop and phone sizes. Check equal card dimensions, internal padding, clipping, colour contrast, recognisability and consistency. Do not claim visual quality from an automated count or stroke-width check.
- Save a preview, screenshots and a short selected/pending list in the verified work folder. Report what is stock/adapted/custom and which pages changed. Skill use does not itself authorise deployment, client messages or changes to other pages.
