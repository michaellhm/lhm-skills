# Brand Design System and component library

The client's site is built like a theme: every block is designed once, built once as an Astro component and documented once. Pages are assembled from those components. An AI writing or adding a page reuses them and never designs a new block when one fits. Reference implementation: Caloundra Movement Lab (`lhmorg/caloundra-movement-lab-site`, commit dbdf9fd).

## Where things live

| What | Where |
|---|---|
| Visual style, component index, page recipes | `brain/Brand.md`, titled **Brand Design System** |
| One doc per component | `brain/components/<slug>.md` |
| Block components (hero, page hero, team profile, FAQ item, service card, final CTA...) | `site/src/components/sections/` |
| Small UI parts (Book and Call buttons, button pair, dividers, icons) | `site/src/components/ui/` |
| Practice details used by components (booking URL, phone, email, address) | `site/src/data/site.ts`, defined once |
| All styling | the site stylesheet; no inline CSS or JS |

## Brand.md sections

Colours (hex, role, contrast), Typography, Spacing and layout, **Component library** (table linking every `components/<slug>.md`), **Page recipes** (section order for each page type: homepage, inner page, service, condition, team), Imagery, Do and don't, Design-system decisions. Open with the rule: never design a new component when one here fits; if nothing fits, stop and ask.

## Component doc template (`brain/components/<slug>.md`)

Frontmatter `type: component`, `client`, `updated`, `sources` (the page and stylesheet it came from). Then:

1. **Purpose**: when to use it, one or two lines.
2. **CSS**: the classes it uses in the stylesheet. Do not add new CSS for it.
3. **Astro component**: file path and props.
4. **Rules**: content limits, accessibility, required attributes (for example Book links: booking URL from `site.ts`, `rel="noopener"`, `data-track`, an `aria-label` naming the booking system), plus anything an AI would get wrong (for example section divider colours matching the next section's background).
5. **How it's used**: a real usage example copied from a page.

Always include the rule: change only props and slot content; never paste a component's HTML into a page or restyle it.

## Building components

- Components take text through props (inline HTML via `set:html`) and richer content through slots (icons, bio paragraphs, FAQ answers, media).
- Shared values come from `src/data/site.ts`, never hard-coded in a page.
- Single-use sections still become components so every block is defined.
- When converting existing pages, prove the refactor is visual-neutral: build before and after, then compare each page's HTML with whitespace and comments normalised. All pages must match before pushing.

## Adding a new component

Only with the operator's approval. Then create the `.astro` file, its CSS in the stylesheet, its `brain/components/<slug>.md` doc, and add it to the Brand.md component table (and to a page recipe if it belongs to one).
