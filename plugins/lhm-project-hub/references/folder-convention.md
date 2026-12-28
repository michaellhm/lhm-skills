# Client Folder Convention (Project Hub contract)

Every PM skill reads/writes client state beneath the active **shared LHM Knowledge Obsidian vault** using this structure. This is separate from the client work folder under **Claude Workspace/Current Clients/<verified client folder>/**. Read `obsidian-context-contract.md` first.

    20 Clients/<Client>/
    ├── <Client>.md                  # canonical client overview
    ├── client_profile.md            # audience, offerings, locations and contact routes
    ├── Current Projects.md          # at-a-glance index; EVERY PM skill updates it
    ├── Goals.md                     # goals and targets
    └── project-management/          # ALL process state lives here
        ├── Onboarding.md            # scope-aware onboarding state, evidence and detailed checklist
        ├── Handover YYYY-MM-DD.md   # sales-handover output
        ├── Website Build.md         # single master, preserve existing equivalents including website.md
        ├── Website Migration.md     # routes, SEO, QA and release evidence when applicable
        ├── Website Handover.md      # client and developer acceptance when applicable
        ├── landing-pages.md         # LP campaign PM state (lp-project-manager)
        ├── gmb.md                   # GMB cycle PM state (gmb-project-manager)
        ├── seo.md / google-ads.md / blog.md   # created by kickoff skills
        └── meetings/                # meeting wraps + review reports (YYYY-MM-DD-<type>.md)

## Rules

1. `Current Projects.md` holds one row per active outcome:
   status, phase, owner, next action, and a link into `project-management/`.
   Read the index first; then open only the file your skill owns.
2. Per-process Obsidian files are canonical for detailed context, checklist state, evidence and decisions. BasicOps owns visible stage, assignment and due action. Google Drive owns assets, working files and deliverables.
3. Legacy work-folder state is migration evidence. Resolve the existing canonical Obsidian record first. Reconcile differing facts and provenance before a separately authorised migration; never move over a canonical record or leave a second active profile. Do not treat lowercase legacy examples as permission to create case-variant duplicates.
4. Never store credentials in any of these files — reference the password
   manager entry by name instead.

## Current Projects.md

Use the current `lhm-knowledge-hub:lhm-client-records` layout. Keep phase, overall and immediate owners, hold and next action at the top. Update the linked row in Active projects and support. Separate client waits, internal blockers and recent completions. Preserve older anchors and decisions in a single final History section. See [sale to delivery](sales-to-delivery.md) for onboarding and website intake.
