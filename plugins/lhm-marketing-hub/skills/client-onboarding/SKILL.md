---
name: client-onboarding
description: "Gather client marketing context and enrich the canonical Obsidian client profile through its owning Project Hub workflow. Use when context is missing, incomplete, or needs updating."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

**Onboarding evidence.** Before suggesting or applying a phase change, check the purchased scope against `70 SOPs/Client Onboarding.md`, the canonical onboarding checklist and every applicable prerequisite through the current phase. Read the latest parent and child discussions including replies and verify the underlying outcome or explicit owned exception. A Complete flag, checkbox, acknowledgement or parallel website work cannot clear a gate. Respect partner-managed billing exclusions without inferring receipt. When clearance is explicitly required, verify it with the responsible finance owner. Route contact and strategy to Kristalyn and configuration to the responsible specialist. Submit the ordered gates under the onboarding contract in `lhm-knowledge-hub:lhm-reconcile`. Hold missing or contradictory evidence privately with one precise question and owner. Never infer approval to move a card.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Client Onboarding

Gather or enrich client marketing context in the canonical Obsidian client profile. Resolve that profile under the Obsidian-first context contract. If it does not exist, prepare the gathered facts and route creation through the owning Project Hub onboarding/client-update workflow; do not create a profile in the current working directory.

## Rules

- **Never overwrite** existing content in `client_profile.md`
- If the file exists and has content, read it first and only ask about missing fields
- If the canonical file does not exist or is empty, gather the fields below for an explicit Project Hub handoff; do not create a local substitute

## Fields to Gather

Ask the user for the following. Skip any that already exist in `client_profile.md`.

### Business Basics
- **Business name**
- **Website URL**
- **Industry / vertical**
- **Location(s)** — where they operate or serve clients
- **Business type** — e.g. local service, SaaS, ecommerce, agency

### Marketing Context
- **Primary goal** — e.g. more bookings, more leads, brand awareness, revenue growth
- **Target audience** — who are they trying to reach
- **Key services or products** — what they sell or offer
- **Competitors** — who they compete with (if known)

### Advertising
- **Google Ads account ID** — (if applicable)
- **Monthly ad budget** — approximate
- **Other ad platforms** — e.g. Meta, LinkedIn, TikTok (if any)

### Compliance (if applicable)
- **Regulatory requirements** — e.g. AHPRA for healthcare, ASIC for finance
- **Practitioner type** — e.g. physiotherapist, chiropractor, dentist (if healthcare)

### Notes
- Any other context the user wants to record

## Output

Write the gathered information to `client_profile.md` in the client folder using this format:

```markdown
# Client Profile: [Business Name]

## Business
- **Website:** [url]
- **Industry:** [industry]
- **Location:** [location]
- **Type:** [business type]

## Marketing
- **Primary Goal:** [goal]
- **Target Audience:** [audience]
- **Key Services/Products:** [services]
- **Competitors:** [competitors]

## Advertising
- **Google Ads ID:** [id or N/A]
- **Monthly Budget:** [budget]
- **Other Platforms:** [platforms or None]

## Compliance
- **Regulatory:** [requirements or None]
- **Practitioner Type:** [type or N/A]

## Notes
[any additional context]
```

If enriching an existing file, append new sections or fill in missing fields without disturbing existing content.

Narrate when done: "Client profile saved."
