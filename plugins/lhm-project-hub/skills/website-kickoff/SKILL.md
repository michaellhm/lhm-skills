---
name: website-kickoff
description: "Kick off a new website build (WordPress or Astro) — reuse the master checklist and Web Projects card, confirm dependencies and draft kickoff communications. Use this when the user says 'website kickoff', 'kick off the website', 'start the website project', 'new website for [client]', or 'begin the site build process'. Delivery work itself belongs to lhm-wordpress-hub:website-build-orchestrator, never this skill."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Website Kickoff

Route every BasicOps creation or mutation through `lhm-project-hub:basicops-task-manager`. This skill prepares the website-kickoff payload; the shared skill owns wording, approval, deduplication, mutation and verification.

Follow [sale to delivery](../../references/sales-to-delivery.md) and `lhm-knowledge-hub:lhm-client-records` before writing. These website-specific instructions replace generic kickoff scaffolding. Never trigger delivery, sending, deployment or publication here.

## Step 1. Intake

Verify a full website is in scope. Ads landing pages and support alone do not qualify. Read the sale, strategy evidence, approved scope, access register, source site and existing project records. Check existing-client handover acceptance where required. Ask one material question at a time only for missing facts. Distinguish current CMS and target platform, rebuild versus new site, content owner, rights, DNS, hosting and launch constraints. Preserve specific client commitments, agreed CMS workflows, learning guides and approval gates.

## Step 2. State

Reuse the linked master in place, including legacy names, continuation prompts, decisions and outstanding checks. If missing and authorised, use the shared 17-phase Website Build layout. Preserve platform-specific exceptions. Resolve separate migration and developer handover notes. Update the existing Current Projects row. Validate staged and saved records through client records.

## Step 3. Board and timing

Reuse the one `*Web Projects` card (68635) through `lhm-project-hub:website-project-cockpit`. Check linked personal work and historical cards before proposing anything. No duplicate project, milestone tree or stage move by inference. Plan backwards only from confirmed commitments, protecting QA time. Otherwise show the two planning windows and leave deadlines unset.

**Astro BasicOps authority:** default to `prepare-only`. Present the exact proposed task, owner, context, dependency, due date and acceptance test to Kristalyn before creating or assigning it. Create automatically only when the canonical project record contains Michael's explicit graduation of routine task creation for this workflow. That graduation never covers scope, strategy, client commitments, publishing, merge, deployment or launch.

## Step 4. Communication

Check sent correspondence first. If needed prepare the Website section of [kickoff emails](../../references/templates/kickoff-emails.md) for review. Remove unconfirmed commitments. Do not repeat a client introduction. Draft only.

## Step 5. Handoff

Return record paths, verified board links, evidence gaps, proposed versus performed work and immediate owner. Keep production held until released. For released work pass the exact approved scope and canonical paths to the appropriate website lead. Preserve explicit project-specific WordPress or Astro decisions. Never force a particular CMS or batch size.

## Rules

- Client-facing emails are drafts only, never sent.
- Checklist items tick only on explicit human confirmation or successful MCP verification.
- Missing or unauthenticated MCP → print manual instructions, never silently skip.
- Credentials by reference only (password manager pointer), never plaintext.
- No fabricated metrics or client data.
- This skill never does delivery work itself — sitemap, copy, design, and build all belong to `lhm-wordpress-hub`.
