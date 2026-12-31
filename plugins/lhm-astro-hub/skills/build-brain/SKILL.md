---
name: build-brain
description: "Fill the client's brain notes from their Fathom calls, the approved prototype copy and the brand style guide, with every fact sourced and every unknown left as a gap. Use this when the user says 'website onboarding interview', 'prepare the Brain interview', 'coach the discovery call', 'build the brain', 'fill the brain', 'brain draft', 'populate brain notes', 'extract client info from calls', or when the prototype is approved and the client repo needs its knowledge notes written before page copy rounds begin."
---
# Build Brain

Use the [page writing guide](../../references/page-writing.md) to populate the Website writing section of Content Rules. Capture sourced speech patterns, terms to use and avoid, an approved example for each available family, how the team explains its help and the real primary action. Mark gaps explicitly. Keep shared editorial guidance separate from evidence of client preference. Older Brains can use the guide immediately. Include the missing section at the next authorised Brain update.

The brain is the client repo's `brain/` folder: what we know about the business, written once from real sources and then kept current by the content rounds. `Profile.md` is the hub the AI always reads first; it summarises everything and links to the detail notes, the condition topics in `topics/` and the call transcripts in `sources/`. This skill writes the first version. Everything in it must come from a source; what is not known stays a gap.

## Interview preparation and live coaching

For website onboarding or a Brain interview, read [interview mode](references/interview-mode.md) and prepare the prompt before running the extraction workflow below. This mode needs verified client context, not an approved prototype or an existing repo. It produces an internal sourced brief, not an approved Brain. General campaign/playbook interviews remain owned by the marketing team’s `playbook-strategy-session` skill.

## Before Starting

For a private legacy migration, follow [private content decisions](../../references/private-content-decisions.md) before setup. Keep any missing source or unapproved prototype out of the evidence. Apply the canonical prerequisites below before any shared Brain workflow. Never initialise over the original site.

1. **Client context** - read and follow [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve the client's internal vault folder and the client repo.
2. **Client repo** - `brain/` must exist, made by `client-repo-setup`. If not, stop and run that skill first. An older brain with `Overview.md` and no `How We Treat.md` uses the legacy layout: add the missing notes from `client-repo-setup/assets/brain/`, move the hub content into `Profile.md`, and leave `Overview.md` as a one-line pointer to Profile.
3. **Brand** - `brain/Brand.md` is written by `astro-prototype` before this skill runs. Read it. Do not overwrite it. The only change allowed is appending to its `sources`.
4. **Writing rules** - read `${CLAUDE_PLUGIN_ROOT}/references/anti-ai-writing-guidelines.json`. Australian English, no em or en dashes, no invented facts, prices, staff or results, AHPRA rules where they apply.
5. **Own learnings** - read `LEARNED.md` in this skill folder and apply any entries.

## Step 1: Gather sources

Read, in this order:

1. **The client's Fathom calls.** Use the Fathom connector, read-only: `search_meetings` or `list_meetings` to find the client's calls, `get_meeting_summary` to orient, then `get_meeting_transcript` for every fact you will write. Never state what was said on a call from memory or from a summary alone. Facts come from transcripts only. If the connector is unavailable, say so and stop; do not substitute recollection.
2. **The approved prototype copy**, from `lhm-prototype/<client>/`: the approved version recorded in the internal project file (for example `v2 approved`). If the internal file records no approved version, stop and ask; do not guess which version was approved.
3. **`brain/Brand.md`.**
4. **The internal vault overview** for the client (from the routing contract), for context, links and the verified contact and location details. Do not copy private notes, pricing, credentials or staff-private material into the client repo.

Record each source as you go: call title and date, "prototype copy", "Brand.md".

**Save the call transcripts into the brain.** For each client call used (normally the strategy/onboarding call and the follow-up content call), save the full Fathom transcript as `brain/sources/YYYY-MM-DD <Call name>.md` with frontmatter (`type: source-transcript`, the Fathom URL in `sources`) and timestamps as `**[mm:ss]**`. Leave out sales calls and internal pricing calls. If a call can't be retrieved, say so, list it in `To Confirm.md` and keep going; never paraphrase it from memory. Other client material such as voice memos stays in the internal work folder unless the operator asks for it in the repo; cite it by title and timestamp.

## Step 2: Draft the notes

Fill the notes as mapped in [extraction categories](references/extraction-categories.md), and answer every question in [coverage checklists](references/coverage-checklists.md) from the sources or mark it `> gap:`. There is no word target: `check_brain` prints soft length warnings (short usually means unanswered questions, long usually means repetition); never pad to clear one. Every line is a fact, a rule or a real quote with its source. Rules:

- **Mission, vision, values and audiences.** Fill them in Profile from what the client said. If they never stated a mission, vision or named values, write clear working statements from the sourced material and cite the sources they were built from. Present them directly in Profile, without inline "drafted by LHM" or "client to confirm" labels. Record in To Confirm that LHM composed the statements from those sources, and ask the client to confirm or adjust them. These sourced working statements can guide content once the operator approves the Brain; pending client confirmation alone does not block content production. Do not present composed wording as a verbatim client quote or invent facts, clinical claims or promises.
- **Brand overview.** Summarise Brand.md in Profile (feel, key colours, fonts, the component rule) and link to it. Read Brand.md; don't change it.
- **Profile.md is the hub.** Keep its `For the AI` section. Summarise the business, contact, top-level services, how we treat, audiences and voice, and link every note, topic and transcript. Long enough to be complete, short enough to always read in full (no thousands of lines).
- **Cite inline.** End each fact with its source: a relative link to the transcript with the timestamp, for example `([F27 29:51](sources/2026-11-27%20Follow-up%20Call.md))`, or the memo or document title and timestamp.
- **Publishable by default.** Assume a fact can be published in an AHPRA-compliant way unless a call or note says otherwise. Mark only those as **Do not publish**, and list them in `AHPRA Compliance.md` under client specifics. Patient stories, outcomes and criticism of other providers are always Do not publish.
- **How We Treat.md** holds the philosophy, what the clinician asks, the first appointment, follow-up and assessment. It is the core of unique copy. Fill what the calls support; leave the rest as gaps for the second (treatment) interview.
- **topics/** gets one note per main condition (for example `topics/Back Pain.md`): who comes in, the clinician's approach in their words, and that topic's Do not publish items. Each links back to How We Treat.
- **Content Rules.md, Client in their own words:** pull 8 to 15 short real quotes from the transcripts with timestamps, plus speech patterns. Cut swearing and digs at others.
- **To Confirm.md:** keep LHM authorship and pending client confirmation for composed mission, vision and values here, rather than as caveats in Profile. Phrase every unanswered checklist question the copy needs as a quick question for the client, plus every conflict between sources (years, addresses, figures, staff names) and every gap the copy needs goes in the table, so the client can confirm it in one batch.
- **Marketing and Ideas.md:** hooks, campaign ideas, future programmes and prices discussed on calls. Context only.

Also:

- Write only what a source states. Quote the client's own words where wording matters (voice, values).
- Each note lists its sources in `sources`, as an inline list (`sources: [a, b]`) or a block list. Update `updated` to today.
- Where nothing was said, keep the `> gap: not yet captured` line under that heading. Several gaps are expected and are better than a guess.
- A note that has facts must have at least one source. `check_brain` fails otherwise.
- Do not write the Change Log entry yet. It is written in Step 4, only after the draft is approved, because the stage detector treats it as the signal that the brain is built.
- Leave `Project.md` alone. `client-review-release` rewrites it.
- Use standard markdown links with `%20` for spaces (`[What We Do](What%20We%20Do.md)`) so they work in Obsidian and on GitHub.
- Keep the `Anti-AI writing (LHM standard, every client)` section in `Content Rules.md` exactly as scaffolded. If an older brain lacks it, add it under Formatting preferences. `check_brain` fails without it.

## Step 3: Approval stop

For delegated Planned Work use [private content decisions](../../references/private-content-decisions.md). The coordinator can accept a sourced private draft and validate it in isolation. Keep canonical creation, shared writes and publication separate. Use the following interactive approval and publication steps only for their authorised scope.

Show the draft to the operator: each note, its facts with sources, the Do not publish items, the To Confirm list and every gap. Ask: "This is the brain draft. Approve it, or tell me what to change?" Do not run `check_brain`, commit or push before an explicit yes. Apply changes they ask for and show again.

## Step 4: Check, commit, push

After approval, add the brain-created entry to `brain/Change Log.md` under Entries, as a heading line in exactly this form, followed by the sources used:

```markdown
## YYYY-MM-DD — Brain created

Sources: <call titles and dates>, prototype copy (<approved version>), Brand.md, client overview.
```

Use today's date. The heading is a fixed marker read by `detect_stage.py` (it matches `— Brain created` or `- Brain created`), so keep the wording. Leave the `<!-- last-processed: ... -->` marker as it is. Then run:

```sh
python3 ${CLAUDE_PLUGIN_ROOT}/skills/build-brain/scripts/check_brain.py CLIENT_REPO/brain
```

It exits 1 and names each problem as `Note.md: reason`, including any transcript timestamp that doesn't exist in the cited file. Lines starting `warn:` are length warnings: review them against the checklist, don't pad. Fix them and rerun until it prints `brain ok`. Then commit the `brain/` changes and push to `main` (staging uses one branch; no review branches). Read the push result back and report the actual commit; if the push failed, say so.

## Step 5: Link from the internal vault

Add a link to the client's brain (the repo's `brain/Profile.md`) in the client overview in the internal vault. Link only. Do not copy brain facts into the vault, so there is one source of truth. Read the overview back to confirm the link is there.

## Self-review before finishing

- [ ] Every fact traces to a transcript, the prototype copy, Brand.md or the client overview.
- [ ] `## YYYY-MM-DD — Brain created` added to `Change Log.md` only after approval.
- [ ] No gap filled by assumption.
- [ ] Call transcripts saved in `sources/` (or listed in To Confirm if unavailable) and linked from Profile.
- [ ] Conflicts listed in To Confirm; Do not publish items listed in AHPRA Compliance.
- [ ] Brand.md and Project.md untouched apart from `sources`.
- [ ] `check_brain` printed `brain ok` after approval.
