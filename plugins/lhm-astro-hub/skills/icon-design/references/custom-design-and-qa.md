# Custom construction and visual QA

Use this when the library lacks a suitable concept or a user rejects an existing treatment. Treat feedback such as “babyish” as a sign to review geometry and metaphor, not simply increase stroke weight.

## Construction

Choose a reference family first. Define its grid, safe zone, cap/join treatment, detail level, visual weight and intended display size. Lucide's official guide uses a 24×24 canvas, 1px safe zone and 2px rounded strokes. Those relationships are a useful discipline for new Lucide-style work; retain the original grid when adapting Phosphor or Health Icons.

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

## Example selection exercise

For a physiotherapy homepage, compare a running figure, desktop, people/group and first-aid kit from Phosphor Bold as a coherent audience set. These are candidate metaphors, not an automatically approved mapping. Compare Health Icons' joints, spine, arm and foot for clinical coverage. A joints icon may cover a joint category but must not be presented as a clinically exact illustration of every named joint.

A custom icon handoff records: concept and label, selected reference family, upstream asset or original status, geometry/colour edits, visual sizes tested, accessibility treatment, licence notice and reviewer decision. Keep client-specific approvals in the project record rather than baking them into this reusable skill.
