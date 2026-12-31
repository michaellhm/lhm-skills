# Page flows

Section order and background for each page type. Classes are the inner-pages vocabulary that `check_section_rhythm.py` reads. Content comes from the client interviews; see SKILL.md for sourcing and compliance.

## Service page and condition page (same template)

Use the [page writing guide](../../../references/page-writing.md) to give the two families distinct copy. Follow the approved client recipe and source the actual visit sequence, offer terms, people and conversion path. Row names are purposes, not compulsory headlines.

The flow follows the patient-centred sales mock (problem, goals, who, explanation, assessment, first visit, practitioners, care, cost, FAQ, related, CTA), restyled to the homepage.

| # | Section | Background / class | Content |
|---|---|---|---|
| 1 | Hero | navy `page-hero` | Breadcrumb, H1 naming the everyday problem, lede, book and phone buttons, photo at low opacity |
| 2 | Sound familiar? | white `sec problem-light` | Section head with a one-line lead; then 4 **ruled columns** (`.lines-grid`): no icons, no filled cards, a top rule and thin vertical dividers, large h3 and one sentence each, in patient language; **offer card** if the client has one |
| 3 | What we work towards | mist `sec sec-alt` (`goals-split`) | Two columns. Left: section head with lead; "What we aim for" h3 with a round-tick list (`.tick-list`) of 4 functional goals; small results-vary note; optional "Who we often see" h3 and paragraph. Right: tall photo (4:5 at desktop, 4:3 stacked), rounded, soft shadow |
| 4 | In plain language | white `sec` (`split-2` when there's a photo, photo on the right) | What it is or what causes it, without diagnosing; for treatments, a neutral "what the research says" paragraph |
| 5 | Assessment | navy `sec problem on-dark` | Short intro; 2 to 4 dark `.prob` cards (use the team’s own checks, explanation and verified options); white note line |
| 6 | First two visits | white `sec outcome` | Use the actual visit sequence. Describe how findings, options and costs are explained. Include a preliminary call only when required |
| 7 | Practitioners | mist `sec sec-alt` | Shared bios in the client’s voice with verified details and profile links where available |
| 8 | Your care | white `sec` (`wrap stack`) | Show how the team reviews an everyday goal. Use verified costs and the authorised offer placement only |
| 9 | FAQ | navy `sec faq-dark on-dark` | 5 or 6 practical questions about the topic, assessment or appointments. Apply the [clinic copy rules](../../../references/clinic-copy.md). |
| 10 | Keep reading | white `sec related-white` | 4 `.cond` cards (mist on white): related conditions and services |
| 11 | CTA | `cta` | Homepage CTA card |

## About

| # | Section | Background | Content |
|---|---|---|---|
| 1 | Hero | navy | Breadcrumb, H1, lede, buttons |
| 2 | Our story | white `split-2` text and photo | Verified history only |
| 3 | Practitioners | mist | Bio cards |
| 4 | How we work | navy `problem on-dark` | 4 dark cards: approach, technique, checks, scope |
| 5 | Who we see | white | Plain text and links to Services and a condition page |
| 6 | CTA | `cta` | |

## Services overview

| # | Section | Background | Content |
|---|---|---|---|
| 1 | Hero | navy | |
| 2 | Where to start | white | Assessment-first text; health funds line; **offer card** inside this section |
| 3 | Our services | mist | Homepage "How we help" bento, verbatim; link built service pages |
| 4 | Concerns we see most | beige `sec-sand` | Homepage condition cards; scope line |
| 5 | FAQ | white `sec` | Getting-started questions |
| 6 | CTA | `cta` | |

## Contact

| # | Section | Background | Content |
|---|---|---|---|
| 1 | Hero | navy, no buttons | Breadcrumb, H1, lede |
| 2 | Ways to get in touch | white | 3 contact cards: phone, book online (existing route), email |
| 3 | Ask us a question | mist | Prototype-only form |
| 4 | Getting here | beige `sec-sand visit` | Address, transport, "call us about parking" unless verified; map embed |
| 5 | Opening days and first visit | white `wrap stack` | Days table (times only if verified); what to bring and know |
| 6 | CTA | `cta` | |
