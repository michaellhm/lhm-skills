# Custom construction and visual QA

Use this when the library lacks a suitable concept or a user rejects an existing treatment. Treat feedback such as “babyish” as a sign to review geometry and metaphor, not simply increase stroke weight.

## Construction

Read the selected `icon-family.md` rules and reference assets first. Define its grid, safe zone, cap/join treatment, detail level, visual weight and intended display size. Lucide's official guide uses a 24×24 canvas, 1px safe zone and 2px rounded strokes. Those relationships are a useful discipline for new Lucide-style work; retain the original grid when adapting Phosphor or Health Icons.

For human figures, use the skill’s solid-silhouette default: broad rounded limbs, substantial body mass and minimal internal detail, unless the user or approved client family explicitly requires another treatment. A family labelled Bold can still contain stick-like figures; judge the shapes.

Start with one clear silhouette. Avoid tiny props, floating anatomy, uneven stick limbs and miniature narrative scenes. Recognisability takes precedence over literal coverage of every word in a heading. Use simpler object metaphors where people would become an awkward drawing. Anatomical illustrations need a correct landmark and orientation; avoid inventing an inaccurate joint to satisfy a label.

Reuse repeated radii and alignments. Balance circles against rectangles by eye. Equal CSS boxes do not mean equal optical sizes: a dense joint can look heavier than a simple spine. Adjust the artwork's placement/scale inside a consistent wrapper, never distort its aspect ratio. Keep the effective weight consistent across the set.

For filled-path sources, choose the upstream bold/filled variant if more weight is needed. For stroke sources, inspect corners and enclosed gaps after any stroke change. One percentage increase across a mixed set is not reliable.

## Review in context

Use a comparison sheet for early selection, then place the finalists into the actual cards. Inspect:

- Does each icon communicate its heading without needing an explanation? Is it accurate enough for the clinical context?
- Do the icons share a coherent family, silhouette, detail level and optical weight?
- Are curves smooth and joints intentional? Do shapes remain clear at the real size, rather than only zoomed in?
- Are all cards equal-sized with consistent icon position, text alignment and breathing room? Inspect computed padding on every card, including first/last/nth-child overrides.
- Does the design read on phone as well as desktop, on the actual surfaces? Meaningful non-text graphics need sufficient contrast; icons that repeat an adjacent text label remain decorative.
- Are names, source revisions, modifications and required notices recorded? Does standalone SVG use preserve its accessible purpose?

Automated checks can detect dimensions, missing assets, invalid XML, overflow and some accessibility defects. They cannot certify that an icon looks professional, that a family is cohesive or that a body-area metaphor is accurate. Save the visual evidence and state any unreviewed limitation.

## Extending a family

Create an explicit gap list after searching the selected family's complete catalogue. For each gap, choose a truthful metaphor and sketch it using the family's native grid, safe zone, proportions, negative space and fill/stroke construction. Do not force a 48px clinical source onto a 24px utility grid or add a blanket outline to filled artwork.

Place every proposed extension beside at least three native family references at 24/32/48px, on light/dark brand surfaces and in the actual component. Check silhouette mass, limb/head proportions, corner radius, cap/join treatment, internal gaps and level of detail. A file that passes SVG parsing can still fail this comparison. Revise or leave it pending if it does not fit or is clinically misleading.

Record whether the result is an adaptation (with the original source and rights) or an original extension in the selected style. Do not label it an official library icon. Do not trace unlicensed previews. Retain original source files, required comments/notices and modification records.

## Example selection exercise

For a healthcare homepage, research two or three families against walking, pregnancy, family, workstation and the hardest clinical concept. Compare solid human silhouettes (the bundled Font Awesome Free candidates are one option) with alternatives from Streamline or another official catalogue. Pick the family that fits the brand and concept coverage, document its construction rules, then create any genuinely missing symbols to match it. Do not automatically combine Font Awesome people, Phosphor utilities and Health Icons anatomy simply because all are available.

A custom icon handoff records: concept and label, selected family and variant, research evidence, family rules, upstream/adapted/original-extension status, geometry/colour edits, visual comparison with native references, sizes tested, accessibility, licence notices and reviewer decision. Keep client-specific approvals in the project record rather than baking them into this reusable skill.
