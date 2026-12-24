---
name: email-drafts
description: Draft an email or reply in Michael's voice from the evidence-based voice profile. Use when the user says 'draft a reply to', 'write an email to', 'reply to this', 'draft this in my voice', 'email the client about', or when another skill needs a Michael-voice draft. Creates a Gmail draft, never sends.
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

# Email drafts

Write it the way Michael writes it, then save it as a Gmail draft on the right thread.

Read `${CLAUDE_PLUGIN_ROOT}/references/voice-profile.md` before writing. Read `routing.md` to pick the register (warm list vs default) and whether Kristalyn is CC'd. Read the "Learned adjustments" section at the bottom of the voice profile last; it overrides anything above it.

## Inputs

Any of: a thread (link or ID), a recipient plus what to say, or a task completed that the client needs to hear about. If the input is a thread, read the whole thread first, including Michael's earlier messages in it; match his register from those before anything else.

## Method

1. Decide the audience: client-formal, client-warm, team, partner, prospect. This sets opener, length band, and close (voice-profile.md, "Register by audience").
2. Decide the shape: quick reply (1 to 4 lines), status (three beats), ask (list with reasons plus a soft yes/no), pushback (constraint then workaround), miss (one-line own, fix, timing), brief (CAPS headings, numbered Please), prospect (price plain, call offered, phone in body).
3. Write the first line as a thank-you or context anchor tied to the thread. Never a generic pleasantry. For a simple client acknowledgement, start directly with the action and timing when sufficient; do not automatically add a thank-you or apology.
4. Write the body in the length band. Bullets past two items. Bold lead-in labels for confirmations. Reasons attached to asks. Use short bullets for client results and tracking updates; omit unnecessary administrative narration and explanatory clauses. Use commas and full stops instead of em dashes, especially for partners, while preserving informal hyphens Michael adds himself.
When reporting enquiries or leads, ask how many became actual appointments or jobs, unless that outcome is already known. Use the client’s business terminology.
5. Close per audience. "Thanks,\nMichael" for asks, "Cheers,\nMichael" for updates.
6. Run the Never list. If any phrase on it is present, rewrite that sentence.
7. If a fact is needed that is not in the thread or the client's Obsidian profile (a price, a date, a decision), leave `[confirm: ...]` in the draft. Do not invent.
8. Save as a Gmail draft on the thread (or a new draft with the subject given). Return the draft link and the full text.

## Client-update emails

When the input is "we did X for client Y", use `lhm-project-hub:client-update-email` for the substance (plain-language explanation of the work) and this skill for the voice. Do not restate the technical detail; Michael's clients get the outcome and what it means for them.

## Do not

- Do not sign as anyone but Michael.
- Do not send.
- Do not add a signature block; Gmail appends it.
- Do not exceed the length band to seem thorough. Michael's long emails have headers; his thorough emails are still short.
