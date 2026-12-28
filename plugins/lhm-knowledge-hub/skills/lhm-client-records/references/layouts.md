# Record layouts for a single client

Keep the current answer above the fold. After existing YAML and one title, lead with one short line and relevant navigation. Use one H2 per section below, in order. Use an ordinary Markdown table under each named table section, with the exact headers shown. Use brief cells and descriptive links. Escape pipes in aliased Obsidian links inside tables. Keep tables visible even when empty, with a plain-language row such as “No confirmed client wait”. Reuse the existing notes. No blank files, generic boilerplate or fabricated dates. Optional History is always last.

## overview · existing client-name file

Answer “Who is this client and where are their systems?” State scope, live state, delivery owner and next decision. Link Profile, Goals, Current Projects, Onboarding, working folder and each active service.
Keep twelve separate H2s, even for unknowns. Use Field | Details except where specified.
- **Business** — identity, trading name, industry, summary, URL, locations and core note links.
- **People** — Role | Person | Responsibility. Include decision-maker, stakeholders, manager and appropriate contact routes. Keep private contacts restricted.
- **Engagement** — Service | Status | LHM owner | Project. Record purchased scope, start, exclusions, billing route and proposal or handover evidence.
- **Google Ads** — customer name, ID, manager, link, timezone, currency and access.
- **Google Analytics** — account, property name and ID, stream, domain, measurement ID, link and access.
- **Google Search Console** — exact property, type, verified owner, access and link.
- **Other platforms** — Platform | Account or purpose | Access. Include GTM, GBP, GHL, CRM, bookings, Meta, call tracking and relevant integrations.
- **Website** — production and staging, platform, CMS, admin, launch and delivery links.
- **Development** — GitHub owner, repo, branches, deployment platform, project, preview and developer.
- **Infrastructure** — host and account, server region, registrar, DNS, Cloudflare zone, email and recovery.
- **Brain** — status, owner, required service, source path and link, last review and approved exceptions.
- **Working files** — Resource | Location. Workspace, Drive, boards, decisions, assets and applicable project notes.

Separate live and staging URLs, platform, repository, working and production branches, host, server/region if known, registrar, DNS, Cloudflare account and project. Include Brain status, owner and authoritative folder or repository path. Require it for full builds, SEO and content unless explicitly deferred. Routine Ads and maintenance can use the profile. Match Ads customer/manager, currency, timezone, GA4 account/property/stream, GSC property, GTM, GBP, CRM, booking, call tracking and pixels to the correct site. A tag ID does not establish account access. Keep credentials out.

## profile · client_profile.md

Answer “What do they do and who do they serve?” Use public business facts and sources. Separate a service area from a physical branch.
- **Business** — Topic | Detail. Include distinct rows Services, Programmes, Differentiators and Sources. Verify against the current Brain, including Services and To Confirm, or named discovery evidence when no Brain exists. Explain who each offering serves and where it is available. Separate paused or future offers from current services. Use a reason for exclusions. Include audience, services, relevant conditions or needs, differentiators, enquiry fit and booking route. Confirm claims before publication.
- **Locations** — Location | Services | Contact and hours | Booking or listing. One row per confirmed site including address, public phone, hours, direct booking and GBP link where applicable. Declare gaps explicitly. Never invent a clinic for a virtual business.

- **Marketing context** — Topic | Detail. Record priority services, revenue drivers, objections, trust factors, brand positioning, voice, CTA and seasonality. In Business cover target market, ideal customer, services, conditions or needs, USPs and restrictions. In Locations include public email, daily hours, practitioner mix, service areas and location page per site.

## goals · Goals.md

Answer “What result matters and how will we know?”
- **Outcomes** — Service | Outcome | Measure | Target or status
- **Measurement notes** — dates, sources, baseline, limitations, owner and next decision. Separate confirmed targets from proposals. Record dated changes below. Include distinct Ads outcomes when applicable.

## current · Current Projects.md

Answer “What can move today?” Begin with the onboarding phase or completion and link, what can continue, hold and next owner. Keep a link to existing support history or the relevant history section. One row per outcome including one-off support. Link details once. Distinguish client waits from unacknowledged internal tasks.
- **Active projects and support** — Work | Stage | Next owner | Next action | Checklist or task
- **Waiting on the client** — Waiting for | Last verified contact | Follow-up owner | Next check | Evidence
- **Internal blockers** — What needs resolving | Owner | What it affects | What can continue | Evidence
- **Recently completed · last 30 days** — Date | Result | Client communication | Record

A team fix, a client reply and acceptance are separate outcomes. For support retain request, fix, response, promise and proof in searchable history.

## onboarding · project-management/Onboarding.md

Answer “What is verified and what does a gap stop?” Name coordinator, next action and the current or historic completion result.
- **Readiness** — Phase | Verified | Open or excluded | Owner
- **Access register** — System or asset | Location | Owner | Access or status | Last verified | Evidence or next check. Keep this table after onboarding. Use one row per individual system, account, domain or asset. Separate person with verified access from person responsible for verification. Use actual dates for observed access and explicitly mark unknown dates. Distinguish requested, granted, tested, blocked, revoked and excluded. Preserve prior verification when access changes. Do not infer access from installed tags, shared links or a closed collection task. No credentials. Reopen only the affected dependency.
- **Checks** — seven top-level checkboxes for handover, applicable billing clearance, welcome/discovery, access and assets, configuration tests, service kickoff and final confirmation. Detail applicable dependencies underneath. Keep exceptions, evidence and deferrals. Verify GitHub, Cloudflare and paid landing paths early. Preserve prior work and check only what applies. Never restart onboarding because old evidence is incomplete.

## website · project-management/Website Build.md

Read [website workflow](website.md) before drafting. Keep the first screen focused on the live site, owner, next action and launch hold.
- **Onboarding and readiness** — Requirement | Status | Owner | Link
- **Outcome and scope** — sold work, evidence, exclusions, pages, integrations, launch criteria and changes.
- **Current position** — Field | Current position. Include both clocks, forecast, health, blocker, next date and owner. Follow with H3 Client review rounds and a second table using Round and version | Handoff and request | Response and next action | Calendar checks. If no handoff is confirmed, record that once with no due dates.
- **Project checklist** — all 17 H3 phases in website.md with owner, proof and the next verifiable result. Use [individual checks and skill references](checks.md).
- **Decisions and evidence** — Date | Decision | Owner | Evidence
- **Completion and handover** — check final URL, actual stable release, exceptions, handover, support, next review and lessons.

## handover · project-management/Website Handover.md

- **Client guide** — ownership, training, editing and support checks.
- **Developer guide** — code, deployment, integrations, testing, rollback and maintenance checks. No secrets.
- **Acceptance** — verify delivery separately from acceptance.

## migration · project-management/Website Migration.md

Keep the technical brief, SEO plan, inventory and URL map under Delivery status. Record scope and unresolved gaps with links. Preserve existing issue identifiers and release history.


Answer “Can this version go live, and who does what next?” Lead with the live platform, actual stage, immediate owner and decision. Link onboarding, board, execution, preview and QA.
- **Delivery status** — Milestone | State | Owner | Evidence or next step. Cover kickoff, Brain, prototype, build, content, client feedback, QA, launch and handover as applicable. Surface conflicts with board labels and any rollback immediately.
- **Next actions** — owner-first checkboxes. Separate confirmed results and open dependencies. Each open item states the outcome or retest required. Keep supplied counts, versions, IDs and review dates. Record missing QA acknowledgement and the escalation owner.
- **Customer journeys** — Route | Expected result | Evidence or gap. Include paid and organic paths, forms, notifications, bookings, events and duplicate checks. Live embeds may cause real activity. Documentation never authorises testing.
- **Release and recovery** — checkboxes for applicable security review before SEO/QA, fixes, independent retests, exact version approval, launch authority, recovery, public verification and monitoring. Carry site-specific conditions. For live sites reconcile 404s, conversions and actual launch dates. Do not schedule from staging or a failed release.
- **Handover and reviews** — checkboxes for the client/developer guide, editing setup and acceptance, monitoring owner and applicable 30/60/90 reports and strategy calls. Record any scoped exclusions.

## Scan test

For a rolled-back site the first line might read “WordPress is live. Astro is on hold. Aiya returns the corrected booking path for review.” A report deadline belongs beside the QA task. It never becomes the go-live date. Use the client's own evidence and names. If a reader needs to search History for today's owner or the next decision, revise the top.
