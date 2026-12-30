# Clinic website copy

Routine clinic pages should explain the topic and what happens at a visit. Do not generate emergency instructions, symptom checklists for urgent assessment, emergency phone prompts or urgency-based contact text. This includes hero banners, inline warnings, goals, FAQ entries, metadata, structured data and links. Keep the layout and replace any inherited emergency FAQ with a useful, sourced question about the visit.

Keep clinical concerns in private review notes. Never imply a routine booking replaces medical care. Preserve ordinary referral context, general disclaimers and required notices. If a specific notice is required or expressly approved, keep it separate from the default template and record the source, scope and clinical review. Do not silently remove mandatory notices.

Run the [wording check](../skills/website-delivery-qa/scripts/check_clinic_copy.py) against the complete rendered site, including older routes, before handback.

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/website-delivery-qa/scripts/check_clinic_copy.py" site/dist
```

Review each match in context, including wording inside closed accordions and FAQ schema. Resolve unrequested copy at its source, rebuild and check again. Record any justified exceptions. Review equivalent phrasing by eye as well. The check flags text for editorial review and never edits pages.
