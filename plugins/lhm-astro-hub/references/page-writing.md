# Writing an Astro website page

Use this before the first outline, on direct rewrites and for every page in a batch. The reader's decision determines the content. The client's own words determine how it sounds. Keep this work inside the assigned step. A brief uses the planning instructions of the relevant skill without building or publishing anything.

## Decide which instructions apply

Read the approved sitemap row, page purpose, current page, Brain and any accepted prototype. Identify the page's main job. A place in a service keyword does not make it a suburb page. A service mentioned on About does not make it a service page. Keep directories distinct from detail pages. If intent conflicts with the approved mapping, resolve that page before drafting.

For a mapped page use the [brief seed](../skills/astro-sitemap/scripts/page_brief_seed.py) with the agreed family. This example selects a condition page.

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/astro-sitemap/scripts/page_brief_seed.py" sitemap.json "Example page" --route condition
```

Use `--route` alone to select the recorded family when available. Use the returned skill’s instructions within the current task. A missing, unknown or conflicting family needs resolution before writing. For older sites or a small edit, identify it from verified intent and the approved recipe. Keep the existing scope. Invoke the matched skill and apply the relevant section below once. If already inside it, continue in place. Never restart the orchestrator or run a second writing pipeline.

| Page family | Required skill and reference | Reader's decision |
| --- | --- | --- |
| home | [astro-prototype](../skills/astro-prototype/SKILL.md) and approved homepage | Can this team help me? Show whom they serve, where, what they offer, credible reasons to choose them and clear routes to help. |
| about | [inner-pages-prototype](../skills/inner-pages-prototype/SKILL.md), [About flow](../skills/inner-pages-prototype/references/page-flows.md#about) | Who will I meet? Use the team's verified story, approach, short bios and links to relevant profiles or services. |
| service | [inner-pages-prototype](../skills/inner-pages-prototype/SKILL.md), [service flow](../skills/inner-pages-prototype/references/page-flows.md) | What does this involve and might it suit me? Name the service early. Explain what the team actually does, what the person experiences, suitability, limits and how the team recommends options. |
| condition | [inner-pages-prototype](../skills/inner-pages-prototype/SKILL.md), [condition flow](../skills/inner-pages-prototype/references/page-flows.md) | Can you help with what I feel? Start with symptoms and daily impact. Explain the condition without diagnosing, what gets checked, how findings guide options and how progress can be reviewed. |
| location | [astro-location-pages](../skills/astro-location-pages/SKILL.md) | Can I get help nearby? First verify branch or catchment. Use the mini homepage, real team and local directions. Follow concerns with the authorised offer or factual first-visit panel, then services. |
| overview | [inner-pages-prototype](../skills/inner-pages-prototype/SKILL.md), directory or Services overview recipe | Which page do I need? Use distinct summaries and working child links. Preserve the approved directory. |

For Contact apply the Contact flow. For other types use their approved page-specific recipe. Preserve optional sections, approved custom flows and evidence boundaries. For an existing site use the matching Astro components in the client's Brand note. Check service and condition details independently against their original full examples using [content-rollout](../skills/content-rollout/SKILL.md). Share components and layout within a family. Never borrow another client's language, offers, visit count or facts.

## Carry the client's voice from brief to review

Read the client's Profile, Content Rules, relevant topic, staff and service notes, Brand recipes, compliance guidance and latest scoped corrections. Check approved pages and interview sources. Separate an owner's speech from patient language, editorial preferences and clinical claims. A writing reference cannot substantiate a treatment claim.

In the existing private brief record the following for each page. For an isolated edit keep a short working note. Pass the same evidence to every section writer, editor and reviewer. Keep client material within authorised systems.

- **Page and decision**. Record route, family, invoked skill and section, source layout or component order, approved H1 or keyword fallback and the question a visitor needs answered.
- **Voice evidence**. Record the Brain revision and preferably two attributed examples with source locations. Describe observable choices such as “we” versus “I”, terminology, rhythm, directness and formality. Identify one phrase the client would avoid. Apply those choices to the opening and the explanation of help. Keep quotes private unless approved for publication.
- **What the team can offer**. Pair a broad concern or goal with an evidenced action by this team. Include the source, limits, uncertainties and a practical way the client reviews progress if relevant.
- **Next step**. Record the agreed action, label, working destination and alternatives. Prefer Book online for a clinic with an approved online route. Use a consultation, referral, phone or enquiry route where that is how this client works. Mark demo availability accurately.

When voice evidence is thin, use the strongest approved passage and flag the gap privately. With no sample, keep any authorised draft provisional, use plain language and request one specific example before accepting the voice. Continue unrelated pages. Never invent a signature phrase.

## Write and check

Open broadly enough for people with different routines. Show how this client helps on the first screen. Put a short optional example later when it illustrates a useful distinction. Describe functional goals as aims. Make the practitioner responsible for explaining what they check, what it means, the choices and costs where verified. Preserve relevant medical guidance and required notices. Avoid a series of questions coaching the visitor to ask for an explanation. Put necessary administration where it answers a real booking question.

For example, two fictional practices might both assess shoulder movement. One owner uses short, conversational questions. “Is a sore shoulder making everyday jobs harder? I’ll check which movements hurt and show you what we can work on.” A team whose interviews use precise, measured explanations might say “We assess how comfortably you can lift and rotate your arm. We then explain the findings and discuss your options.” These illustrate different voices. Never reuse them as default copy.

Check the rendered hero, sections, cards, FAQs, search description, structured data, related links and final action. Would the client say this aloud? With names removed, which observed language choices and service details still belong to this client? Could someone outside the example still recognise their concern? Compare siblings for repeated openings, identical lists and interchangeable FAQs. Return specific mismatches to the writer before integration. Record brief evidence and the review decision privately. Preserve approved wording unless a change is authorised.
