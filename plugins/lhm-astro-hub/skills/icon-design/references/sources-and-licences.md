# Sources and licences

Verified 8 December 2026. The manifest pins the bundled files to upstream commits, allowing them to work offline without a moving CDN dependency.

| Source | Useful role | Licence for bundled icons |
|---|---|---|
| [Phosphor core](https://github.com/phosphor-icons/core) | Activity, audience, workplace and general-purpose symbols, with designed weights | MIT. Preserve the copyright and permission notice. |
| [Health Icons](https://github.com/resolvetosavelives/healthicons) | Healthcare, anatomy and clinical concepts | Icon assets CC0 1.0. Website code has a separate MIT licence. |
| [Lucide](https://github.com/lucide-icons/lucide) | Interface symbols and consistent custom geometry | ISC, with MIT notices for Feather-derived icons. Preserve the complete bundled upstream licence. |

Bundled copies: `assets/licenses/phosphor.txt`, `healthicons.txt`, `lucide.txt`. These files contain the upstream notices, not a newly invented LHM licence. The manifest and review sheet link every sample to its original source. Do not remove notices when copying assets into a client repo. CC0 icons do not require credit, but source records remain useful for maintenance.

Phosphor Bold and Duotone are complete designed variants, not a CSS weight control. Its filled path geometry should not acquire `stroke-width` from a global website SVG rule. Health Icons has 48px assets and smaller variants; many outlines are path fills. Keep the source grid and use a presentation wrapper for consistent visual size. Lucide is a stroke-based family: preserve its grid, rounded caps/joins and intended stroke relationships.

Recolouring monochrome assets with `currentColor` is usually sufficient. Retain intentional `none`, duotone opacity and source geometry. Use family-specific CSS classes, never `svg { stroke-width: ... }` across a site.

## Extending the starter set

1. Search the official repo/site for the exact concept and compare candidate silhouettes.
2. Read the selected revision's licence before copying. Pin the full commit SHA and original path.
3. Store the original SVG, source URL and checksum. Mark edits separately. Use relative local paths in client output, avoiding a runtime GitHub/CDN dependency.
4. Review the SVG before inline use: no scripts, event handlers, external resources or foreignObject content. Do not embed arbitrary downloaded SVG markup on trust alone.
5. Add its notice to the destination's third-party notices and record the upstream/adapted status.

Official references: [Phosphor SVG assets](https://github.com/phosphor-icons/core), [Health Icons usage](https://healthicons.org/how-to-use), [Lucide design language](https://lucide.dev/contribute/icons/design-principles), [Lucide design specification](https://lucide.dev/contribute/icons/design-specification).
