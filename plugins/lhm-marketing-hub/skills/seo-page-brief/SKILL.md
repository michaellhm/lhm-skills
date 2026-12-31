---
name: seo-page-brief
description: Create bounded implementation-ready SEO page briefs from accepted upstream keyword, intent and business evidence. Use after research has passed SEO Lead acceptance, when planning one page or an explicitly scoped page batch, or when an SEO content writer needs an approved brief before writing.
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# SEO Page Brief

For a client Astro website, use `lhm-astro-hub:seo-page-brief` for the requested stage and apply its page writing guide before drafting. Keep the client Brain, approved page family, voice evidence and booking or enquiry route. Use `lhm-astro-hub:astro-location-pages` for branch and suburb details. Keep this handoff within the authorised scope. The general workflow below remains for other projects.

Create page briefs only. Do not perform new keyword research, write finished page copy, implement code or choose the next production action.

Read and follow the plugin-wide context, delivery artefact, anti-AI writing and SEO departmental delivery contracts. Read `${CLAUDE_PLUGIN_ROOT}/learnings/seo-learned.md`.

## Inputs

Require:

- parent, action and action-version IDs;
- parent goal, department goal and bounded objective;
- accepted keyword and intent evidence with verified references;
- approved page scope and known existing-page overlap;
- target audience, geography, offer and brand context;
- confirmed internal URLs or explicit unknowns;
- exact Drive folder ID, relative path and output filename;
- permission ceiling and completion test.

Return `needs_context` rather than inventing missing business facts, keyword metrics, URLs, claims or destinations. Do not silently expand the page set.

## Produce the brief

For each approved page, include:

- proposed route and page purpose;
- primary query theme, supporting terms and observed search intent;
- target audience and stage of awareness;
- relationship to existing pages, including cannibalisation risks;
- angle, value proposition and evidence boundaries;
- recommended title, H1, meta direction and heading outline;
- section-by-section purpose and required facts;
- confirmed internal links and recommended anchor context;
- external evidence requirements where relevant;
- CTA goal and any approval-dependent claims;
- FAQ opportunities only when supported by search or customer evidence;
- schema, media or implementation notes when justified;
- writer acceptance criteria.

Keep research claims traceable to the accepted evidence. Professional judgement is welcome, but label assumptions and do not fabricate volume or difficulty values.

## Save and verify

Save the submitted brief to the exact registered Google Drive parent and relative path. Read back its name, parent and content or metadata, then return the observed file ID and URL. Do not claim completion from a temporary local file.

## Handback

Use `seo_worker_handback` from the departmental contract. Set `next_owner: SEO Delivery QA`. Include the accepted source references, limitations, exact pages covered, Drive parent readback and whether any business or regulated claim requires human approval.
