---
name: wp-project-manager
description: "Read, create, or update the project-management/website.md file for a full WordPress or Astro website build. Use this when the user mentions 'WP project status', 'Astro project status', 'where are we at with the website', 'update website project', 'create the website PM doc', 'website progress', 'what's left on the build', or 'website project management'. Also called by phase agents after task completion to mark off checkboxes, and by wp-start at session start to detect current state."
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill’s narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Website Project Manager

Route every BasicOps creation or mutation through `lhm-project-hub:basicops-task-manager`. This skill prepares the website-project payload; the shared skill owns wording, approval, deduplication, mutation and verification.

Manages the per-client `project-management/website.md` file that tracks the full state of a WordPress or Astro website build: phase, step, completed tasks, page inventory, approval log, environments, schedule changes, and the continuation prompt.

## Before Starting

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/wp-project-manager/LEARNED.md`
2. Identify the project location from platform: `[client_root]/wordpress/` or `[client_root]/astro/`
3. Resolve the existing canonical note using [completion reconciliation](../../references/website-completion-reconciliation.md). Every `website.md` example below means that resolved path. Never create or migrate another note when a canonical Website Rebuild/Build/Redevelopment note already exists.
4. Read `platform:` from `[client_root]/client_profile.md` YAML frontmatter. Surface this at session start: "Platform: WordPress" or "Platform: Astro". For Astro, follow the Astro PM template and never route through WordPress-only build skills.

## Legacy migration

Before reading state, check the legacy locations
(`wordpress/**/project-management*.md` for website;
`landing-pages/**/landing-page-project-management.md` /
`lp/**/landing-page-project-management.md` for LP). If found there and not at
the new path: move the file to the new path, write a one-line pointer at the
old path ("Moved to <new path> on YYYY-MM-DD"), and add/update the process
block in current-projects.md using this format (see references/folder-convention.md):

```markdown
## Website — Status: <active | blocked | complete>
- Phase: <phase name>
- Owner: <team member>
- Next action: <one line>
- Detail: project-management/website.md
- Updated: YYYY-MM-DD
```

## Modes

This skill operates in six modes:

1. **Kickoff Create** — generate a new PM doc immediately after project setup
2. **Read/Status** — display current phase, step, completed tasks, next action
3. **Mark Complete** — tick off a specific task with today's date (called by phase agents)
4. **Phase Gate-Check** — before any phase advance, scan earlier phases for unresolved items
5. **Session-End Sweep** — scan recent conversation, surface drift, batch user prompts
6. **Website Handoff Reconciliation** — record a verified BasicOps stage transition in the PM file and `Current Projects.md`

## Mode 1: Create

Triggered by `wp-project-setup` as soon as the kickoff brief and folder scaffold exist. The PM doc is an operating schedule, so it must exist before Phase 1 begins. Spec and plan links may be `TBD` until those files exist.

Inputs:
- `[client_root]/client_profile.md` (read)
- `[client_root]/playbook.md` (read)
- `[client_root]/website-brief.md` (read)
- `docs/superpowers/specs/[filename].md` (read if present)
- `docs/superpowers/plans/[filename].md` (read if present)

Generate `[client_root]/project-management/website.md` using the relevant template below, populating:
- Client name from `client_profile.md`
- Platform from `client_profile.md` YAML frontmatter `platform:` field (`wordpress` or `astro`)
- Owner names from defaults: Aiya (Astro/Decap implementation, technical review, merge and launch), Kristalyn (PM, copy workflow triggers/review, client approvals and internal-gate closure), Jaimee (SEO and formal QA), Michael (strategy, sitemap sign-off, homepage approval, five-template selection/approval and rendered-site review). Confirm only if the kickoff brief says otherwise.
- Reference paths to the spec and plan files
- Page inventory rows from `seo/sitemap.md` if it exists, otherwise leave empty
- Kickoff brief fields: client relationship, strategy-call requirement, design scope, copy scope, deadline/constraint, special considerations, and Michael's approval-meeting attendance
- Continuation prompt with `[auto-filled]` placeholder pointing to the first incomplete kickoff task

For `platform: astro`, use the Astro template below. For `platform: wordpress`, use the legacy WordPress template unless the user explicitly requests the new Astro-style delivery workflow.

## Mode 2: Read/Status

When called for status display:

1. Read the PM doc
2. Read `platform:` from `../client_profile.md` YAML frontmatter
3. Identify the active phase and next ready action from recorded dependencies and approval gates; checkbox order alone does not establish readiness.
4. Display:

```
Project: [Client Name]
Platform: [WordPress | Astro]
Current Phase: Phase [N] — [Phase Name]
Current Step: Step [X.Y] — [Step Name]

Completed in current phase: X/Y tasks
[List completed tasks with ✅]
[List outstanding tasks with ⬜]

Next action: [first incomplete task]
Owner: [task owner]

Approval gates outstanding:
[Any phase-end gates with status]
```

## Mode 3: Mark Complete

Called after a discrete task completes. Follow [completion reconciliation](../../references/website-completion-reconciliation.md). An authenticated team member’s explicit request to record the named completion is confirmation; do not ask again. A worker merely producing an artefact is not approval of downstream review or launch.

Inputs:
- `task_id` (e.g. "5.2.3" or unique task description)
- `date` (defaults to today)
- `notes` (optional)

Action:
1. Locate the matching `- [ ]` line in the PM doc
2. Replace with `- [x] (YYYY-MM-DD) [original task text]`
3. If notes provided, append a dated line to the Notes & Decisions section
4. Update the "Last Updated" field in Overview
5. Recalculate the `[auto-filled]` placeholder in the Continuation Prompt — find the next action whose dependencies and approvals allow it, write its phase/step/task name and owner into the prompt; record the blocker when none is ready
6. Save the file
7. Read the saved canonical note back, verify the exact checkbox/date/evidence and untouched approval gates, then report the verified result. Never claim success from a write response alone.

## Mode 4: Phase Gate-Check

Called before any phase advance. Logic mirrors `lp-project-manager` Step 5:

1. Read the PM doc
2. Scan all phases up to and including the current one
3. Identify any tasks still marked `- [ ]`
4. If incomplete tasks exist, present them to the user:

> **Phase gate-check:** Before we move to Phase [N], these tasks from earlier phases are still open:
>
> - [ ] [Task description] (Phase X, Step X.Y)
> - [ ] [Task description] (Phase Y, Step Y.Z)
>
> For each one, would you like to:
> - **Complete it now** — we do the work before moving on
> - **Mark as done** — if it's actually been completed outside this session
> - **Skip it** — not applicable or deferring (note the reason)
> - **Defer it** — keep it open but proceed anyway (flag as a known gap)

5. Wait for the user to respond for each task
6. Update the PM file accordingly:
   - Mark as done: `- [x] (YYYY-MM-DD)`
   - Skip: `- [~] (YYYY-MM-DD) Skipped — [reason]`
   - Defer: leave as `- [ ]` but add a note in Notes & Decisions

## Mode 5: Session-End Sweep

Called by orchestrators at session end (or on user request). Logic:

1. Scan the conversation for evidence of completed work (file writes, deployments, approvals logged, etc.)
2. Match each piece of evidence to PM doc tasks
3. Identify drift — tasks done by Claude in the conversation that aren't ticked
4. Present a single batched prompt:

> Looks like we completed the following but haven't ticked them off yet:
>
> - [ ] Step X.Y — [task name]
> - [ ] Step Y.Z — [task name]
>
> Mark all complete? (yes / no / let me pick)

5. Apply the user's response

## Mode 6: Website Handoff Reconciliation

Use this mode after `website-project-cockpit` and `basicops-task-manager` have verified a website stage handoff.

Inputs:

- shared `*Web Projects` cockpit URL, section and assignee
- personal execution-task URL, owner and outcome
- source update or evidence for completed work
- unresolved dependencies and approvals

Action:

1. Re-read the current PM file after any user edits; never overwrite fresher user changes from an earlier read.
2. Update the frontmatter date, current phase/step, current state, immediate owner and next action.
3. Tick only tasks supported by the user's explicit update or linked evidence. A created task proves a handoff, not completion or approval of the underlying deliverable.
4. Record the dated handoff and both BasicOps links in the appropriate systems/decision section.
5. Preserve open blockers, distinguishing staging placeholders from blockers to client approval, production or launch.
6. Update the website block in `Current Projects.md` with the same phase, immediate owner, next action, blockers, detail link and date.
7. Read both files back and report exactly what changed.

Use the operating sequence:

`read PM state → reconcile evidence → verified BasicOps handoff → update PM file → align Current Projects`

Do not edit a website repository, CMS, client content or approval evidence in this mode.

## Astro PM Doc Template

Use this template for `platform: astro`. Dates are scheduled from kickoff using seven weeks of active delivery time. Waiting for client feedback is not active delivery time. Every client delay moves all dependent dates by the same amount. Never compress QA or launch to recover client delay.

At kickoff, Kristalyn places every client decision point in the calendar. Strategy and prototype approval may occur by email. Copy approval occurs through Decap CMS once available. The client may approve before the event and cancel the call, or attend the call to review and approve. The calendar event remains the deadline and alert. Its description must name the artefact, the decisions required, the approval method and the effect of late feedback.

````markdown
# Website Project Management — [Client Name]

## Overview
- **Client:** [Name]
- **Platform:** Astro
- **Client relationship:** [New | Existing]
- **Design scope:** [Redesign | Improve | Migrate]
- **Copy scope:** [Rewrite | Selective rewrite | Migrate]
- **Active delivery target:** 7 weeks
- **Fixed deadline / constraint:** [value or None]
- **Owners:** Aiya (Astro + Decap implementation, technical review, merge + launch), Kristalyn (PM, copy workflow + approvals), Jaimee (SEO + formal QA), Michael (strategy, sitemap, homepage + five-template decisions)
- **Last Updated:** [date]
- **Current Phase:** Phase 0 — Kickoff & Scheduling
- **Current Step:** Step 0.1 — Confirm brief and book approval holds

## Kickoff Brief
- **Strategy call required:** [Yes | No]
- **Reason:** [New client mandatory | Existing client decision]
- **Special requirements / sensitivities:** [notes]
- **Michael attending:** [approval meetings or case-by-case]
- **Homepage prototype:** Michael-approved homepage copy; Aiya-built lightweight HTML mock
- **Five-template batch:** To be chosen by Michael at sitemap sign-off; use materially different reusable page types, not five pages of one type
- **BasicOps mode:** Website cockpit handoff — one shared `*Web Projects` task plus one current personal-board execution task

## Reference Documents
- Client Profile: ../client_profile.md
- Campaign Playbook: ../playbook.md
- Website Brief: ../website-brief.md
- Site Architecture: seo/sitemap.md
- Prototype Copy: content/prototype/
- Remaining Copy: content/remaining/
- Client Copy Learning Guide: ../Copy Learning Guide.md
- Decap Configuration: [repository path or TBD]
- Design Spec: docs/superpowers/specs/[filename or TBD]
- Implementation Plan: docs/superpowers/plans/[filename or TBD]

## Schedule & Client Holds

| Target | Event / milestone | Required decision | Status |
|---|---|---|---|
| End Week 1 | Strategy sign-off hold | Approve playbook + website brief by email | Scheduled |
| End Week 3 | Homepage prototype sign-off hold | Approve homepage design, copy, hierarchy and direction | Scheduled |
| Post-prototype Week 1 | Five-template CMS review hold | Edit/approve the five representative pages through Decap | Scheduled after prototype approval |
| Post-prototype Week 3 | Full-site Decap review hold | Edit/approve remaining copy and complete-site direction | Scheduled after five-template learning approval |
| Post-prototype Week 4 | Final site sign-off hold | Confirm feedback resolved and authorise formal QA + launch | Scheduled after full-site review |

**Scheduling rule:** Prototype approval starts a new four-week clock. Client delay moves every dependent date day-for-day. QA time is never compressed.

## Approval Log

| Date | Artefact | Sent | Approval method | Evidence/version | Notes |
|---|---|---|---|---|---|

## Phase 0 — Kickoff & Scheduling
**Owner:** Kristalyn
- [ ] Kickoff brief confirmed with Michael
- [ ] New/existing client recorded
- [ ] Strategy-call requirement recorded (mandatory for new clients)
- [ ] Design and copy scope recorded
- [ ] Fixed deadline and special considerations recorded
- [ ] Michael's meeting attendance decided case by case
- [ ] Team tasks scheduled with dependencies
- [ ] Client approval holds placed in calendar with sign-off requirements
- [ ] BasicOps website cockpit mode confirmed and personal-board mappings verified

## Phase 1 — Week 1: Strategy
**Owner:** Kristalyn, with Michael when a strategy call is required
**Gate:** Client approves playbook and website brief by email before SEO begins
- [ ] Client profile complete (minimum required context)
- [ ] Strategy call scheduled (mandatory for new clients; as agreed for existing clients)
- [ ] Strategy call completed or documented as not required
- [ ] Campaign playbook prepared
- [ ] Website brief prepared
- [ ] Internal accuracy review complete
- [ ] Strategy documents sent to client
- [ ] Client approval received by email and logged

## Phase 2 — Week 2: SEO Architecture
**Owner:** Jaimee
**Gate:** Michael approves sitemap and chooses the five-template validation set
- [ ] Jaimee creates SEO sitemap from approved strategy documents
- [ ] Sitemap saved to seo/sitemap.md
- [ ] Michael reviews and approves sitemap
- [ ] Michael chooses five materially different reusable page types required by the sitemap (for example About, Service, Location, Condition and Practitioner/Contact/another required template)
- [ ] Five-template set recorded; do not choose five examples of one page type
- [ ] Michael records homepage and template direction Aiya needs

## Phase 3 — Week 3: Prototype
**Owners:** Kristalyn (workflow, review + client communication), Michael (homepage approval), Aiya (prototype)
**Gate:** Client approves the homepage HTML prototype by email
- [ ] Kristalyn triggers homepage copy preparation from approved strategy, brief, sitemap and client context
- [ ] Kristalyn reviews the homepage copy
- [ ] Michael reviews and approves the versioned homepage copy
- [ ] Aiya builds a lightweight HTML homepage prototype from the approved sitemap, copy, brief and playbook
- [ ] Aiya posts prototype to team WhatsApp
- [ ] Team collectively reviews prototype
- [ ] Aiya applies internal feedback
- [ ] Kristalyn sends prototype to client
- [ ] Client approves homepage design, copy, hierarchy and direction by email
- [ ] Kristalyn schedules four-week post-prototype plan from approval date

## Phase 4 — Post-Prototype Week 1: Astro, Decap & Five-Template Learning Batch
**Owners:** Kristalyn (workflow + copy review), Michael (five-template approval), Aiya (manual Astro/Decap implementation during pilot)
**Gates:** Five-template Markdown batch approved internally; client then approves/edits the rendered pages through Decap
- [ ] Aiya builds the approved homepage direction in Astro
- [ ] Aiya installs/configures Decap CMS using `lhm-wordpress-hub:decap-cms-astro`
- [ ] Decap authentication, role/merge permissions, previews and approval control tested internally
- [ ] Client approval cannot merge, deploy or publish the production site
- [ ] Kristalyn triggers Markdown copy for Michael's five selected template pages
- [ ] Kristalyn reviews the five-page Markdown batch first
- [ ] Michael reviews and approves the versioned five-page Markdown batch
- [ ] Aiya builds the five pages in Astro behind Decap
- [ ] Internal Decap edit, preview, approval and GitHub evidence path passes
- [ ] Kristalyn gives the client Decap access and concise direct-edit instructions
- [ ] Client edits and approves the five pages through Decap
- [ ] GitHub commit/PR evidence and approval event logged in this project record

## Phase 5 — Post-Prototype Weeks 2–3: Copy Learning, Remaining Rollout & Final Approval
**Owner:** Kristalyn, with Aiya applying/reviewing repository changes
**Gate:** Kristalyn closes the team staging review; client approves the complete site/copy through Decap
- [ ] Kristalyn deliberately triggers original-versus-approved GitHub comparison for the five-template batch
- [ ] AI drafts client-specific Copy Learning Guide with evidence links
- [ ] Kristalyn reviews and approves the guide
- [ ] Approved guide saved at `../Copy Learning Guide.md`
- [ ] Kristalyn chooses one remaining-page rollout or smaller batches based on client fit, complexity, guide confidence and output consistency
- [ ] Kristalyn triggers remaining copy through the approved worker route using the Copy Learning Guide
- [ ] Kristalyn reviews remaining Markdown before build; Michael is not a raw-Markdown gate
- [ ] Aiya manually builds the remaining pages, or reviews worker-prepared registered-branch changes only where that route has been explicitly graduated
- [ ] Forms, metadata, redirects, analytics and tracking implemented
- [ ] Aiya self-tests throughout build
- [ ] Kristalyn posts the complete staging site to the team WhatsApp group
- [ ] Team reviews desktop, mobile, rendered copy, page flow, design and usability
- [ ] Aiya resolves agreed internal feedback
- [ ] Kristalyn confirms feedback resolved and closes the internal review gate
- [ ] Material strategy, scope or unresolved quality disagreements escalated to Michael; routine closure does not
- [ ] Kristalyn sends the complete site to the client through Decap
- [ ] Client edits and approves the remaining pages through Decap
- [ ] Approval method, date and GitHub evidence/version logged
- [ ] Kristalyn optionally triggers incremental learning comparison for later client edits
- [ ] AI proposes only additions, refinements or contradictions to the current guide
- [ ] Kristalyn approves the delta before `../Copy Learning Guide.md` changes
- [ ] Any client delay recorded and downstream dates moved day-for-day

## Phase 6 — Post-Prototype Week 4: QA & Launch
**Owners:** Jaimee (QA), Aiya (fixes + launch), Kristalyn (coordination)
**Gate:** Client Decap approval logged + Jaimee QA passed + team final sanity check. No second client approval required.
- [ ] Jaimee completes formal pre-launch QA
- [ ] SEO: metadata, slugs, schema, sitemap and redirects verified
- [ ] Technical: responsive layouts, speed, links, SSL, 404 and assets verified
- [ ] Forms tested end-to-end
- [ ] Analytics and tracking verified
- [ ] Content, compliance and placeholders checked
- [ ] Aiya resolves QA issues
- [ ] Team completes final WhatsApp sanity check
- [ ] Aiya launches site
- [ ] Jaimee completes post-launch QA on live domain
- [ ] Aiya resolves live issues
- [ ] Kristalyn sends completion confirmation and closes project

## BasicOps Task Authority
- **Current mode:** Website cockpit handoff
- Read this project record before every handoff.
- Keep one enduring project task on `*Web Projects`; its section and assignee show the current stage and immediate owner.
- Keep one current outcome-based task in the verified owner's personal `Inbox`; put its checklist in Discussion rather than creating checklist subtasks.
- Link every personal task from a dated Discussion update on the shared cockpit.
- Authenticated current LHM team members may authorise ordinary operational task creation and assignment within verified client scope. Scope, strategy, client commitments, publishing, merge, deployment and launch remain separately approval-bound.

## Notes & Decisions
[date]: Project kicked off. Seven-week active-delivery schedule created. Client delays move dependent dates day-for-day. Astro uses the Decap five-template learning workflow and the shared-cockpit plus personal-execution-task BasicOps model.

## Continuation Prompt
```text
I'm continuing the [Client Name] Astro website build. Read client_profile.md, playbook.md, website-brief.md, project-management/website.md, seo/sitemap.md if present, Copy Learning Guide.md if present, and the current Astro repository/Decap configuration. Report the current phase, outstanding gate, first incomplete task, owner, BasicOps authority mode and any schedule movement caused by client delay. Then ask whether to continue with that task or work elsewhere.
```
````

## Legacy WordPress PM Doc Template

When creating a new PM doc (Mode 1), use this template. Replace placeholder `[Client Name]` etc. with real values.

````markdown
# Website Project Management — [Client Name]

## Overview
- **Client:** [Name]
- **Platform:** [WordPress | Astro]
- **Primary URL:** [URL or "TBD"]
- **Project slug:** [slug]
- **Owners:** Aiya (build), Kristalyn (PM), Jaimee (SEO), Michael (strategy)
- **Last Updated:** [Today's date]
- **Current Phase:** Phase 1 — Client Onboarding & Strategy
- **Current Step:** Step 1.6 — Confirm Phase 1 closure

## Reference Documents
- Campaign Playbook: ../playbook.md
- Website Brief: ../website-brief.md
- Client Profile: ../client_profile.md
- Brand Guidelines (internal): ../design/brand_guidelines.md
- Brand Style Guide (client): ../design/brand_style_guide.pdf
- Design System: ../design/design_system.md
- Block Architecture: wp/blocks.md
- Site Architecture: seo/sitemap.md
- Design Spec (Superpowers): docs/superpowers/specs/[filename].md
- Implementation Plan (Superpowers): docs/superpowers/plans/[filename].md

## Environments

### Local
- **URL:** —
- **WP Admin:** —
- **Local site name:** —
- **Environment:** Local by Flywheel / wp-env / Docker

### LHM Design Staging (Phase 4 prototype)
- **URL:** lhmstaging.net/design/[client]/
- **SSH access:** See credentials at [path or vault reference]

### LHM Site Staging (Phase 5 site)
- **URL:** staging.lhm.com.au/[client]/ (TBD)
- **SSH access:** See credentials at [path or vault reference]

### Production
- **URL:** —
- **DNS provider:** —
- **SSH access:** —

## Page Inventory

| Page | Type | URL Slug | Primary Keyword | Status | WP Post ID |
|------|------|----------|-----------------|--------|------------|

Status values: Brief / Copy-Locked / Built / QA-Passed / Live

## Approval Log

| Date | Phase | Artefact | Sent to Client | Approved | Notes |
|------|-------|----------|----------------|----------|-------|

---

## Phase 1 — Client Onboarding & Strategy

**Owner:** Kristalyn (with Michael for Step 1.2)
**Approval gate:** Playbook + Website Brief client-approved in writing

### Step 1.1 — Collect Client Assets
- [ ] Client logo (PNG or SVG)
- [ ] Brand image library
- [ ] Existing brand guidelines (if available)
- [ ] Current website credentials (if rebuild)
- [ ] 2–4 competitor URLs from client
- [ ] Email Client Questionnaire in preparation for meeting

### Step 1.2 — Strategy Session Call
- [ ] Confirm Fathom on calendar invite
- [ ] ChatGPT open during call
- [ ] Michael runs discovery, Kristalyn captures notes
- [ ] Download ChatGPT transcript
- [ ] Download Fathom transcript

### Step 1.3 — Generate Campaign Playbook
- [ ] Run Campaign Playbook Skill in Claude with both transcripts
- [ ] Review draft for accuracy
- [ ] Send to client (3-business-day turnaround)
- [ ] Incorporate feedback
- [ ] **Client approval confirmed in writing**
- [ ] Save approved playbook to ../playbook.md

### Step 1.4 — Generate Website Brief
- [ ] Run Client Onboarding Skill referencing approved Playbook
- [ ] Review draft against strategy session notes
- [ ] Send to client (3-business-day turnaround)
- [ ] Incorporate feedback
- [ ] **Client approval confirmed in writing**
- [ ] Save approved brief to ../website-brief.md

### Step 1.5 — Generate Spec, Plan & PM Doc (Superpowers)
- [ ] Run Superpowers brainstorming + writing-plans skills
- [ ] Spec saved to docs/superpowers/specs/
- [ ] Plan saved to docs/superpowers/plans/
- [ ] PM doc generated by wp-project-manager (this file)
- [ ] Aiya / web developer reviews spec + plan
- [ ] **Project underway** — proceed to Phase 2

---

## Phase 2 — SEO Architecture & Content Planning

**Owner:** Jaimee
**Approval gate:** Michael internal sign-off on architecture and blog schedule

### Step 2.1 — Keyword Research & Site Architecture
- [ ] Run keyword research using approved Brief and Playbook
- [ ] Identify primary service pages, location pages, supporting pages
- [ ] Confirm number of blog posts in initial build
- [ ] Run TAYA Question Discovery Skill
- [ ] Cross-reference TAYA output with Reddit / niche forums
- [ ] Build blog content schedule (topic, target keyword, publish date)
- [ ] Compile site architecture document (page name, slug, type, primary keyword)
- [ ] Save to seo/sitemap.md, seo/keyword_map.md, seo/blog_schedule.md
- [ ] Send architecture to Michael for sign-off
- [ ] **Michael internal sign-off**

---

## Phase 3 — Web Copy Production

**Owner:** Jaimee
**Approval gate:** Home page client-approved; rest internal-only

### Step 3.1 — Generate Copy Briefs for All Pages
- [ ] Reference approved sitemap from Phase 2
- [ ] Generate copy briefs for all pages (title tag, slug, meta desc outline, H1, sections)
- [ ] Review against Playbook for tone and accuracy
- [ ] Save brief set to seo/page_briefs/

### Step 3.2 — Write Home Page Copy
- [ ] Use home page brief as input
- [ ] Reference Playbook for voice
- [ ] Run page-copywriter (routes through content-writer 8-pass agent)
- [ ] AHPRA compliance review (no outcome claims, guarantees, testimonial language)
- [ ] Internal review by Michael
- [ ] Send to client for approval
- [ ] **Client approval confirmed in writing**
- [ ] Mark home as copy-locked in Page Inventory above

### Step 3.3 — Write Remaining Page Copy (Batches)
For each batch of 3–4 pages:
- [ ] Core service pages first
- [ ] Then location pages
- [ ] Then supporting pages
- [ ] Run page-copywriter per page (routes through content-writer)
- [ ] AHPRA compliance review per page
- [ ] Internal review by Michael per batch
- [ ] Mark each page copy-locked in Page Inventory

---

## Phase 4 — Brand, Design System & Prototype

**Owner:** Aiya
**Approval gate:** Homepage variant client-approved + style guide client-approved (parallel)

### Step 4.1 — Brand Guidelines & Client Style Guide
- [ ] Reference approved Playbook and Website Brief
- [ ] Confirm what brand assets already exist
- [ ] Run Brand Discovery Skill
- [ ] Generate ../design/brand_guidelines.md (internal)
- [ ] Generate ../design/brand_style_guide.pdf (client-shareable)
- [ ] Internal review by Michael
- [ ] Send style guide to client (3-business-day turnaround) — runs in parallel with Steps 4.2–4.5
- [ ] **Client approval of style guide logged when received**

### Step 4.2 — Design System
- [ ] Confirm brand_guidelines.md finalised
- [ ] Run Design System Generator Skill
- [ ] Output: colour tokens, fluid type scale, spacing scale, breakpoints, radius, shadow, component specs
- [ ] Spacing scale uses fluid clamp() values
- [ ] Save to ../design/design_system.md

### Step 4.3 — Block Architecture
- [ ] Confirm sitemap and copy available
- [ ] Run Block Architect Skill
- [ ] Output: native blocks list, custom blocks list, block patterns list
- [ ] Flag any custom blocks to Michael
- [ ] Save to wp/blocks.md

### Step 4.4 — Build Homepage Prototype Variants (Internal)
- [ ] Confirm variant count with Michael (1, 2, or 3)
- [ ] Use approved homepage copy as content input (real copy, no placeholder)
- [ ] Reference brand_guidelines.md, design_system.md, blocks.md
- [ ] Run HTML Prototype Skill
- [ ] Each variant is self-contained: prototype/v1/index.html, v2/, v3/
- [ ] Mobile responsive verified per variant
- [ ] Internal review (Michael, Kristalyn, Aiya)
- [ ] Apply internal feedback
- [ ] Decide which variant(s) go to client

### Step 4.5 — Publish to LHM Staging & Client Approval
- [ ] Upload variants to lhmstaging.net/design/[client]/
- [ ] Multiple variants get separate subfolders /v1/, /v2/, /v3/
- [ ] Verify desktop, tablet, mobile rendering
- [ ] Verify all assets resolve
- [ ] Prepare review email (staging links, 3-day turnaround, specific questions)
- [ ] Send review email
- [ ] Capture feedback, apply refinements
- [ ] Re-upload refined version
- [ ] Roll out remaining template designs (about, service, location, contact)
- [ ] **Homepage direction client-approved in writing**
- [ ] **Style guide approval confirmed (from Step 4.1)**

---

## Phase 5 — WordPress Build

**Owner:** Aiya
**Approval gate:** Milestone 5-page client review (Step 5.7) + final staging walkthrough (Step 5.10)

### Step 5.1 — Local WordPress Instance
- [ ] Confirm Local by Flywheel installed (or document Docker/wp-env fallback)
- [ ] Create local site with project slug
- [ ] Confirm local site loads
- [ ] Record environment details in this PM doc (Environments section)

### Step 5.2 — Theme Scaffold & Install
- [ ] Confirm brand_guidelines.md, design_system.md, blocks.md, prototype available
- [ ] Run Theme Scaffold Skill
- [ ] Install and activate theme on local WP
- [ ] Upload client logo via Site Identity
- [ ] Upload favicon as site icon
- [ ] Set up WP Menu — main navigation (register `primary` location, walker + nav shortcode in header, core/shortcode unautop filter, create + assign classic menu; managed from Appearance → Menus)
- [ ] Set up WP Menu — footer navigation(s) (register footer location(s), footer nav shortcode in footer, create + assign classic menu(s))
- [ ] Run CSS Sync Check Skill — fix any missing classes
- [ ] Confirm header/footer template parts render

### Step 5.3 — Homepage Raw HTML Push (Design Verification)
- [ ] Extract body content from approved homepage prototype
- [ ] Wrap each section in wp:html block
- [ ] Push to WordPress via WP Page Builder Skill (Step 1)
- [ ] Run Visual QA Skill — desktop, tablet, mobile
- [ ] Fix any CSS or layout differences
- [ ] Internal review by Michael — confirm pixel parity

### Step 5.4 — Convert Homepage to Gutenberg Blocks
- [ ] Run WP Page Builder Skill (Step 2, native conversion)
- [ ] Verify each section editable in block editor, no console errors
- [ ] Run Visual QA Skill — confirm parity at all breakpoints
- [ ] Fix any visual regressions
- [ ] Internal review by Michael

### Step 5.5 — Dynamic Menu & Site Identity
- [ ] Reference approved sitemap from Phase 2
- [ ] Create primary menu in WordPress
- [ ] Add menu items for top-level pages
- [ ] Configure sub-menus for service / location hierarchies
- [ ] Assign menu to Primary location
- [ ] Test desktop nav and mobile hamburger
- [ ] Configure footer menu if design includes one

### Step 5.6 — Global Styles & Theme Customisation
- [ ] Confirm colour palette in theme.json settings.color.palette
- [ ] Confirm font families/sizes in settings.typography
- [ ] Verify Site Editor → Styles shows all brand colours as editable tokens
- [ ] Verify font choices appear as editable typography tokens
- [ ] Test colour token change updates site globally; revert
- [ ] Document client edit path: Appearance → Editor → Styles

### Step 5.7 — Milestone Build: 5 Pages in Gutenberg (Client Review)
- [ ] About page
- [ ] Contact page (including contact form)
- [ ] Services hub or parent page
- [ ] One Service detail page
- [ ] One Location page (if applicable)
- [ ] Use approved Phase 3 copy for each
- [ ] Apply SEO metadata per page (title, meta desc, slug)
- [ ] Run Visual QA Skill across all 5 pages
- [ ] Internal review by Michael
- [ ] Share preview with client (use Step 5.10 staging mirror if a live URL is needed)
- [ ] **Client approval to proceed with full build**

### Step 5.8 — Complete Remaining Pages
- [ ] All remaining service pages (priority order from sitemap)
- [ ] All remaining location pages
- [ ] All supporting pages (FAQ, resources, privacy, terms)
- [ ] SEO metadata applied per page (title, meta desc, slug, schema)
- [ ] Images optimised (compress, alt text, file naming)
- [ ] Internal linking per Phase 2 architecture plan
- [ ] Visual QA per page across breakpoints
- [ ] Fix visual regressions
- [ ] Update Page Inventory with built status

### Step 5.9 — Forms, SEO Metadata & Tracking
- [ ] Set up all contact forms — submissions to client's email
- [ ] Test every form end-to-end on local
- [ ] Final Yoast SEO settings site-wide
- [ ] GA4 configured, tracking pageviews
- [ ] GSC property configured (sitemap submission post-launch)
- [ ] XML sitemap generated and reachable
- [ ] robots.txt blocks indexing on staging

### Step 5.10 — Deploy to Staging Website
- [ ] Confirm SSH credentials for LHM staging server
- [ ] Confirm staging path allocated
- [ ] Run WP SSH Deploy Skill
- [ ] Verify staging loads on desktop/mobile
- [ ] Verify all assets resolve on staging URL
- [ ] Test forms end-to-end on staging
- [ ] Confirm robots.txt still blocks indexing
- [ ] Send staging URL to client for final walkthrough
- [ ] Capture and apply final feedback (re-deploy as needed)
- [ ] **Client signed off on staging site**

---

## Phase 6 — QA & Go-Live

**Owner:** Jaimee (complete) + Kristalyn (verify) + Michael (sign-off)
**Approval gate:** Michael go-live sign-off → DNS cutover → client confirmation

### Step 6.1 — Pre-Launch QA
- [ ] **SEO:** All title tags, meta descriptions, slugs match sitemap
- [ ] **SEO:** No duplicate title tags or meta descriptions
- [ ] **SEO:** XML sitemap generated and accessible
- [ ] **SEO:** robots.txt — staging blocks removed
- [ ] **SEO:** Schema markup on relevant pages, validated
- [ ] **Technical:** Mobile, tablet, desktop review per page
- [ ] **Technical:** Page speed tested — flag slow pages
- [ ] **Technical:** All internal links work
- [ ] **Technical:** Forms tested end-to-end
- [ ] **Technical:** SSL active
- [ ] **Technical:** 404 page configured
- [ ] **Content:** All copy matches Phase 3 copy-locked versions
- [ ] **Content:** Images compressed, alt text applied, no placeholders
- [ ] **Content:** AHPRA final check — no outcome claims, guarantees, comparatives
- [ ] **Tracking:** GA4 confirmed tracking pageviews on staging
- [ ] **Tracking:** GSC property configured, sitemap submitted

### Step 6.2 — Michael Sign-Off & Go-Live
- [ ] Share QA checklist with Michael
- [ ] **Michael go-live approval confirmed**
- [ ] Kristalyn notifies client of go-live window
- [ ] Jaimee points domain DNS to live server
- [ ] Confirm site live, all pages resolve
- [ ] Re-test forms on live domain
- [ ] Confirm GA4 tracking on live domain
- [ ] Send go-live confirmation email to client
- [ ] Archive project files to client folder in Google Drive
- [ ] Log project completion in agency project tracker
- [ ] **Project complete**

---

## Notes & Decisions

[Today's date]: Project kicked off. PM doc created via wp-project-manager (Phase 1 Step 1.5).

---

## Continuation Prompt

Copy-paste this into a new Claude Code session to pick up the project:

\```
I'm continuing the [Client Name] WordPress website build. Read these files in order:

1. ../client_profile.md
2. ../playbook.md
3. ../website-brief.md
4. ../design/brand_guidelines.md (if exists)
5. ../design/design_system.md (if exists)
6. project-management/website.md
7. docs/superpowers/specs/[filename].md (if exists)
8. docs/superpowers/plans/[filename].md (if exists)

After reading, tell me which phase and step we're up to based on the PM doc. The next incomplete task is [auto-filled: phase, step, task]. Are you ready to continue with that, or do you want to work on something else?
\```
````

## Output

- Creates: `[client_root]/project-management/website.md`
- Modifies the file via Modes 3, 4, 5
- Auto-updates the `[auto-filled]` placeholder in the Continuation Prompt on every change
