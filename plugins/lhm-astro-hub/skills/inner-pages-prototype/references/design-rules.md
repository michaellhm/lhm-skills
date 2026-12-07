# Inner-page design rules

Source: Michael Colman's review of the first inner-page batch built from an approved homepage prototype (8 December 2026). Each rule records the feedback it came from. These rules override generic layout habits. A homepage-specific pattern wins only where these rules don't cover it.

## 1. The brand system and homepage are the design system

- Start from the client's brand system: `brain/Brand.md` (canonical), then UI UX Pro Max `design-system/MASTER.md` and page overrides, then the homepage markup. Run `scripts/component_inventory.py` and reuse every component it marks `reuse` or `reuse+doc`. Propose `new` and undocumented components back to Brand.md through the handback.

- Copy the homepage CSS (tokens and components) unchanged into a shared `assets/css/style.css`, then append `assets/inner-pages-additions.css`. Do not invent colours, card types or button styles.
- Reuse homepage components with their exact markup and copy wherever the same content appears:
  - **New patient offer card** (`.offer-card`): same price, inclusions, button and terms.
  - **Services grid** (`.bento` / `.svc`): the Services page uses the homepage "How we help" cards exactly, the same items and text. *Feedback: extra cards ("Kids", "Not sure? Call us") looked awkward.*
  - **Condition cards** (`.cond`): white cards on beige, as on the homepage.
  - **First visits** (`.outcome` image plus numbered `.ticks`), **CTA card** (`.cta`), **FAQ** (`details/summary`), **footer**.
- Only one new colour pair is allowed: an alert pair for urgent-care notices.

## 2. No side callout boxes

- Never put a boxed callout beside or below body text ("Visiting us", "New patient fees", "Who it may suit", "Costs"). Write it as normal text: an `h3` and paragraphs in the same column. *Feedback: "I really don't like two column content… we should just have that as normal text."*
- Text-plus-photo splits are allowed (About story; a treatment photo **right-aligned** beside the plain-language explanation).
- The offer card is not a callout. It's the homepage component and is encouraged (rule 5).

## 3. Section background rhythm

- **Never two consecutive sections with the same background.** Hero counts as navy. *Feedback: "we should never repeat two background colours after the other."*
- **The first section after the hero is white.** *Feedback: neck page second section "should be white background".*
- **The section directly before the final CTA is white**, so it blends into the CTA's white-to-navy split. *Feedback: the FAQ (navy) and Keep reading (beige) sections into the CTA "look awkward".*
- Navy bands carry: the assessment section (dark `.prob` cards) and the FAQ on service and condition pages. Beige carries the condition cards on Services. Mist carries goals and practitioners.
- Check with `scripts/check_section_rhythm.py`.

## 4. Hero

- Breadcrumb, then H1, lede and buttons (book plus phone). **No eyebrow (kicker) under a breadcrumb.** *Feedback: "the breadcrumbs followed by the eyebrow, that doesn't go".* Recommended over a blue breadcrumb because of contrast on navy.
- Keep the breadcrumb visible at every width. The homepage's `nav{display:none}` media rule also hides `<nav class="crumbs">`, so add `nav.crumbs{display:block}`.

## 5. The offer appears early, and again at costs

- Service and condition pages: the offer card sits at the bottom of section 2 ("Sound familiar?"), inside the same white section, and again under "Your care" beside the cost text. *Feedback: "have the $75 offer a bit higher up the page".*
- Services page: the offer card sits directly under "Where to start", in the same section. Don't add it as a separate section, because that breaks the rhythm.

## 6. Problem section (section 2)

- White background with light cards: `.problem-light`, mist cards, navy rounded-square icons. Four cards of recognisable, everyday difficulties in the patient's words from the interview, then one short line of extra context, then the offer card.

## 7. Navigation

- The top nav matches the homepage. Built pages get dropdowns under their parent (for example Services: Services overview, a named service; Conditions: a named condition), so reviewers can click through. Add the same dropdowns to the homepage nav.
- Inner pages need a mobile menu button (`aria-expanded`, Escape closes); built sub-links show indented in the mobile menu.
- Planned pages keep root paths (`/fees/`) and show the homepage's "Prototype link" notice instead of a 404.

## 8. Review banners and status

- Default: no visible review banner on inner pages. Michael removed it from the inner pages and the homepage. Keep `noindex,nofollow`. Record review status in the handback and project file, not on the page.

## 9. Small details that were corrected

- Notes on navy bands use white text (`.on-dark .scope`).
- Links inside dark cards use cyan (`.on-dark .inline-link`).
- Bump the `?v=` query on the CSS and JS each publish. Cached old CSS made a correct deploy look broken.
- Contact page includes a form (name, phone, email, topic, message, health-information hint). It doesn't submit until a backend is approved (`astro-form` at build stage): submit shows an on-page notice and sends nothing.

## 10. Imagery

- Use the client's own photos first. Look on the client's current site for equipment and room photos (for example a decompression table). If an image looks like manufacturer stock, use it as a placeholder, and ask the client for their own photo and whether they have permission. Don't pull images from random websites.
