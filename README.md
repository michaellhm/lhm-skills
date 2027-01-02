# LHM Marketing Skills

A Claude Code plugin marketplace for structured marketing work sessions. Built by LHM Digital.

## What This Is

244 skills across fifteen Claude Code plugins (5 inbox, 69 marketing, 44 WordPress, 25 Astro, 19 GMB/local SEO, 10 content engine, 1 learn, 6 finance, 3 client updates, 2 skill ops, 31 project hub, 8 knowledge, 12 system operations, 1 loops skill and 8 Persistent Work skills) with a structured orchestration layer. The plugins enforce a consistent workflow: verify the client folder, load client context, route to the right skill, and save outputs in a predictable folder structure.

## How It Works

1. **Pre-flight** — Checks you're in a directory with client folders
2. **Client selection** — Finds or creates the client folder, runs onboarding if needed
3. **Context load** — Reads `client_profile.md` as authoritative context
4. **Task routing** — Matches your request to a skill from the catalog
5. **Skill execution** — Loads the skill, saves outputs to `client/skill_name/YYYY-MM/`

Use `/start` to begin a session, or just describe what you need.

## Loops

`/lhm-loops-hub:website-project-loop` runs the receipt-gated Monday board review. Hermes schedules it; the skill can prepare the same review manually in Claude or ChatGPT. Domain delivery stays in the existing hubs. Only the website loop is implemented; GMB, meta, article and social loops are future additions.

## Structure

```
.claude-plugin/marketplace.json         # Marketplace manifest
plugins/lhm-persistent-work/                # Independent supervised queues
  skills/                              # All 8 skills
    persistent-work/                   # Shared role checks and oversight
    cto/                               # Engineering manager and supervision
    engineering-worker/                # Bounded task and handback
    chief-of-staff/                    # Queue and verified handoff
    google-ads/                        # Review and implementation checks
    web-delivery/                      # Brain, rollout and browser QA
    strategy/                          # Evidence and decision
    automation-workshop/               # Process assurance and recovery
plugins/lhm-loops-hub/                  # 1 reusable loop skill
  skills/website-project-loop/          # Monday dependency, snapshots and verified summaries
plugins/lhm-marketing-hub/             # The plugin
  .claude-plugin/plugin.json            # Plugin manifest
  agents/start.md                       # General/cross-domain marketing orchestrator
  agents/google-ads.md                  # Direct Google Ads specialist entry
  agents/seo.md                         # Direct SEO specialist entry
  agents/content.md                     # Direct content specialist entry
  agents/wordpress.md                   # Direct WordPress content specialist entry
  agents/marketing-assistant.md         # (legacy alias) — routes to start agent
  skills/                              # All 69 skills
    client-onboarding/                 # Client profile setup
    ad-copy-generator/                 # Google Ads RSA generation
    bid-budget-optimizer/              # Budget and bid strategy
    keyword-optimizer/                 # Keyword and wasted spend analysis
    landing-page-optimizer/            # Landing page audits
    google-ads-monthly-review/          # Monthly AdPulse detail checks, stable action IDs and in-place delivery
    google-ads-delivery-qa/             # Review coverage, protected settings and independent Ads readback
    google-ads-implementation/          # Apply verified copy corrections and independent Ads actions once
    google-ads-orchestrator/            # Verify delegated Ads wording, exclusions and scoped label tests
    quarterly-adversarial-review/       # 90-day red-team review: reconstructs prior work, tests assumptions, assigns AdPulse zone
    competitive-analysis/               # Competitor evaluation and market positioning
    keyword-research/                  # Keyword discovery, intent analysis, topic clusters
    start-seo/                         # Reusable SEO Lead and staged departmental entry point
    seo-page-brief/                    # Page briefs from accepted keyword research
    seo-delivery-qa/                   # Independent SEO artefact and handoff verification
    client-content-learn/             # Learn a client writing guide from approved pages and GitHub edits
    website-content-agent/            # Client website orchestration, independent reviews, content tracker and feedback learning
    lhm-page-rollout/                  # End-to-end website page batches: research, copy, FAQ and schema, internal links, staging build and review email
    site-rollout/                      # Config-driven phased rollout (build: cluster batch on a branch + PR; check: weekly Search Console status, email on problems)
    content-gap-analysis/              # Keyword, topic, and content gap identification
    prospect-sitemap-opportunity/      # Prospect pitch: proposed sitemap + interactive impressions-to-leads widget
    client-sitemap-plan/               # Existing client: same architecture as a phased content plan, no widget, --since progress view
    homepage-prototype/                # Homepage concept from the sitemap and live site: personas brief, anti-AI design rules, clinic layout v2, logo tracing, QA, approved lhmstaging publish
    seo-content-writer/                # SEO-optimized blog posts and articles
    ai-recommendation-loop/            # Buyer-question AI visibility baseline, diagnosis, staging review and monthly measurement
    geo-content-optimizer/             # AI citation and GEO optimization
    meta-tags-optimizer/               # Title tags, meta descriptions, OG tags
    meta-tag-refresh/                  # Site-wide meta refresh from Ads/GSC data, slug audit, Rank Math push + 301s
    content-quality-auditor/           # CORE-EEAT 80-item quality audit
    pr-content-auditor/                # Rewrite rejected Digital PRs
    content-refresher/                 # Identify and refresh underperforming content
    gtm-audit/                         # MCP-first GTM, GA4, Ads and booking tracking audit with authorised fixes
    ga-event-config/                   # GA4 event discovery and conversion classification
    ga-dashboard-artifact/             # Analytics dashboard artifact with period comparison
    campaign-playbook-generator/       # Campaign & sales playbooks from transcripts
    playbook-strategy-session/         # Theme-led strategy meeting preparation and live coaching
    pmax-banner-generator/             # Performance Max creative assets (CSV)
    pmax-campaign-setup/               # Performance Max campaign build spec for local businesses
    pmax-optimizer/                    # Performance Max monthly + 90-day optimisation passes
    copywriting/                       # Marketing copy for any page
    email-sequence/                    # Drip campaigns and email flows
    seo-audit/                         # SEO diagnostics
    pricing-strategy/                  # Pricing and packaging
    service-page-generator/             # Full service/condition page generation
    taya-question-discovery/            # They Ask, You Answer question bank
    ... and 20 more
plugins/lhm-wordpress-hub/             # WordPress build plugin
  .claude-plugin/plugin.json            # Plugin manifest
  agents/                               # 11 orchestrator and phase agents
    website-orchestrator.md             # Front door — classifies full build, LP, post-launch, or content-only work
    website-build-orchestrator.md       # Full WordPress/Astro build phase router
    landing-page-orchestrator.md        # PPC landing-page lifecycle router
    client-intake.md                    # Phase A — client context extraction
    seo-strategist.md                   # Phase B — sitemap and briefs
    content-writer.md                   # Phase C — page copywriting
    web-copy-orchestrator.md            # Phase C copy-production coordinator
    design-system.md                    # Phase D — brand, design, prototype
    wordpress-builder.md                # Phase E — theme scaffold and page build
    qa-and-launch.md                    # Phase F — QA, performance, security and launch
    site-extension.md                   # Post-launch page management
  skills/                               # All 44 skills
    wp-start/                           # Entry point — /wp-start command
    wp-project-setup/                   # Initialize project folder structure (platform choice)
    wp-project-manager/                 # PM doc — create, read, mark complete, gate-check
    client-data-collection/             # Phase 0 — Drive folder, BasicOps checklist, data-gathering email, weekly follow-up
    digital-audit/                      # Phase 4 — GA4 checks (data, key events, Ads link) + manual GTM/GSC checklist
    client-context-intake/              # Extract facts from call notes
    sitemap-architect/                  # Site IA and keyword map
    page-brief-generator/               # Per-page content briefs
    page-copywriter/                    # Write page copy from briefs
    brand-discovery/                    # Brand guidelines extraction
    design-system-generator/            # Design tokens and theme.json specs
    html-prototype/                     # Static HTML/CSS prototypes → pushes to prototype repo
    block-architect/                    # Gutenberg block specifications
    theme-scaffold/                     # Custom block theme scaffolding
    css-sync-check/                     # Validate theme CSS matches prototype
    wp-page-builder/                    # Build pages in WordPress
    wp-rest-operator/                   # Operate registered WordPress REST content safely
    wp-blog-publisher/                  # Publish blog posts via WP-CLI
    visual-qa/                          # Browser design checks + Jaimee’s real-device review
    wp-performance/                     # Performance audit and optimization
    wp-security/                        # Security hardening checklist
    astro-security-audit/               # Astro source/build/preview security gate, API and integration review
    site-launch-qa/                     # Coached completion QA: full-site SEO, sitemap/GSC, phone and tracking
    repo-init/                          # Create GitHub repos and scaffold docs/ for a new client
    repo-install/                       # Clone client repos onto a new machine
    client-review-release/              # Client review toolkit, release batches, questions and preview handbacks
    astro-build/                        # Phase 5 for Astro — scaffold, convert prototype, SEO, deploy
    decap-cms-astro/                    # Decap CMS setup for Astro on Cloudflare Pages — Git-backed editing, drafts, previews
    lp-project-manager/                 # LP campaign PM doc — create, read, mark complete
    lp-subsite-setup/                   # Configure multisite subsite for LP campaign
    lp-copy/                            # Write landing page copy per ad group
    lp-prototype/                       # Build HTML/CSS landing page prototypes → pushes to prototype repo
    lp-deploy-1/                        # Push first LP prototype to WordPress
    lp-deploy-2/                        # Convert LP to native Gutenberg blocks
    lp-deploy-3/                        # Deploy remaining LP pages
    lp-subsite-deploy/                  # Deploy subsite from Docker to live server
    wp-ssh-deploy/                      # General WordPress SSH deployment
    contact-form-submissions/           # Cloudflare Pages forms — D1, Turnstile, private R2 uploads, email, admin
    post-launch-redirect-review/        # GSC/GA4 404 evidence, reviewed mappings and approved platform handoff
    rankmath-redirects/                 # Rank Math 301 redirect creation, import, cleanup, and verification
plugins/lhm-gmb-hub/                   # GMB/Local SEO plugin
  .claude-plugin/plugin.json            # Plugin manifest
  agents/                               # 6 agents
    gmb-orchestrator.md                 # Master agent — phase detection and routing
    onboarding-agent.md                 # Month 0 — GBP foundation
    service-optimizer-agent.md          # Month 1 — service pages
    content-expansion-agent.md          # Month 2 — FAQ or overlay pages
    link-building-agent.md              # Month 3 — link acquisition
    content-writer.md                   # 8-pass writing utility
  skills/                               # All 19 skills
    gmb-project-manager/                # Project tracking and status
    run-local-diagnostic/               # Grid scans + competitor audit
    gbp-optimiser/                      # GBP profile optimisation
    gbp-post-generator/                 # Weekly posts (13, matched to 3-month cycle)
    citation-audit/                     # Directory NAP check
    entity-mapper/                      # Competitor entity extraction
    site-architecture-mapper/           # GBP-mirrored silo
    blog-schedule-builder/              # 3-month blog content schedule
    monthly-loop-setup/                 # Monthly GMB automation and CLI-only Monday SEO runtime, verified delivery and Lily HTML digest
    service-priority-selector/          # Pick 3 services per cycle
    consistency-signal-audit/           # 8 homepage signals
    service-page-writer/                # Goal-completion content
    technical-page-audit/               # Schema, speed, indexing
    faq-content-builder/                # PAA to supporting pages
    neighbourhood-overlay-writer/       # Geo pages
    link-gap-finder/                    # Pages missing links
    local-authority-finder/             # Chambers, sponsorships
    pr-brief-generator/                 # Press release drafts
    monthly-cycle-report/               # Client SEO reports, local phase status and AI coaching
  references/                           # 10 reference files
    anti-ai-writing-guidelines.json
    ahpra-compliance-framework.md
    gmb-ranking-principles.md
    mcp-setup-guide.md
    8-pass-writing-engine.md
    content-guardrails/                 # 4 content type guardrails
plugins/lhm-content-engine/            # Content pipeline plugin
  .claude-plugin/plugin.json            # Plugin manifest
  agents/content-orchestrator.md        # Batch pipeline orchestrator
  skills/                               # All 10 skills
    generate-outline/                   # Structured article outline from CSV row
    write-blog/                         # Full blog article from outline
    generate-social-posts/              # GMB social posts from blog content
    instagram-audit/                    # Profile, post and Insights review with one weekly test
    weekly-social-carousel/             # Two-post SOP-led social workflow plus prioritised idea backlog
    schedule-social-posts/              # Approved LHM packages scheduled through the protected GoHighLevel API
    quality-controller/                 # Anti-AI refinement and compliance gate
    publish-google-doc/                 # Create formatted Google Doc for review
    update-csv/                         # Update tracking CSV with results
    run-batch/                          # Orchestrate full pipeline for all rows
plugins/lhm-finance-hub/               # Financial operating rhythm
  .claude-plugin/plugin.json            # Plugin manifest
  agents/finance-orchestrator.md        # Weekly/monthly/quarterly finance entry point
  skills/                               # Cashflow, profit, allocation, overhead and planning workflows
plugins/lhm-knowledge-hub/             # Knowledge and operating-rhythm hub
  .claude-plugin/plugin.json            # Plugin manifest
  agents/knowledge-orchestrator.md      # Weekly Flow, vault thinking, capture and review entry point
  skills/                               # All 8 knowledge-system skills
    lhm-daily-flow/                     # Daily Flow, delegated Ads wording and Workshop receipt checks
    lhm-client-records/                 # Audit, build and reconcile client records and website rounds
    lhm-reconcile/                      # Cross-chat evidence and approved record updates
    lhm-conversation-capture/           # Evening review including resumed sessions and source coverage
    lhm-weekly-flow/                    # Brisk business check-in, quarterly goals/sales and three weekly outcomes
plugins/lhm-learn/                    # Session learning capture plugin
  .claude-plugin/plugin.json            # Plugin manifest
  skills/                               # All 1 skill
    learn/                              # /learn — capture session learnings
plugins/lhm-client-updates-hub/       # (deprecated — skills migrated to lhm-project-hub; shims remain)
  .claude-plugin/plugin.json            # Plugin manifest
  skills/                               # All 3 skills — shims that route to lhm-project-hub
    post-meeting-review/                # Post-meeting follow-up triage — state files, BasicOps subtasks, agent routing, team email (shim → lhm-project-hub)
    client-update/                      # Propagate a client data change across all client files
    client-update-email/                # Plain-language client-facing update emails
plugins/lhm-inbox-hub/                # Michael's inbox system — triage, voice drafts, timed sessions, tidy, corrections loop (drafts only, never sends)
  .claude-plugin/plugin.json            # Plugin manifest
  agents/inbox.md                       # Entry point — four-line state summary, routes to a skill
  commands/start-email.md               # /lhm-inbox-hub:start-email
  references/                           # voice-profile, routing, labels, brief-format, safety-rules
  chatgpt/                              # Project instructions + scheduled task prompts for the ChatGPT mirror
  skills/                               # All 5 skills
    inbox-triage/                       # Email Desk sweeps, verified ownership and capacity-aware planning
    email-drafts/                       # One Michael-voice draft from the evidence-based voice profile
    email-session/                      # Prepare replies without starting a waiting clock
    inbox-tidy/                         # Review delivery and preview archiving
    email-learn/                        # Diff drafts vs sent mail, log corrections, propose voice/routing rules

plugins/lhm-project-hub/              # Agency process hub — sales handover through monthly/quarterly reviews
  .claude-plugin/plugin.json            # Plugin manifest
  agents/pm-orchestrator.md             # Main entry point — status, SOP discovery and governed multi-skill coordination
  skills/                               # All 31 skills
    project-design/                     # Guided project discovery, board design and outcome reviews
    basicops-task-manager/              # Shared BasicOps boundary — plain-English task briefs, routing, website cockpit handoffs, approvals and verification
    team-work-brief/                    # Context-check rough team requests, resolve gaps and learn from handoff feedback
    hermes-production-plan/             # Match an Obsidian SOP, plan and verify a BasicOps outcome; includes the Hermes PM dispatch source asset
    drive-artifact-delivery/             # Deliver approved production files to client Drive with exact create/readback evidence
    staff-weekly-flow/                  # Verified Monday brief, role-informed commitments, weekly-board cleanup and immediate follow-ups
    sales-handover/                     # Four core notes, scoped onboarding and conditional web handoff
    client-onboarding/                  # Scope-aware onboarding, client coordination/timeline expectations, Marlon finance routing and reviewed website production
    website-kickoff/                    # Reuse Website Build and one Web Projects card
    existing-client-website-handover/   # Michael → Kristalyn website brief for an existing client
    landing-page-kickoff/               # New PPC landing page campaign kickoff → handoff to WordPress hub
    seo-kickoff/                        # New SEO engagement kickoff → handoff to the SEO specialist
    gmb-kickoff/                        # New GMB/local SEO cycle kickoff → handoff to the GMB hub
    blog-kickoff/                       # New blog/article content pipeline kickoff → handoff to the content engine
    google-ads-kickoff/                 # New Google Ads campaign build kickoff — gates on conversion tracking
    monthly-review/                     # Monthly per-client review engine (3 modes: wrap, prep, account review)
    quarterly-review/                   # Quarterly strategy review — 3-month data pull + next-quarter plan
    pre-client-meeting/                 # Meeting agenda and same-chat transition to approved follow-up
    client-meeting-email/               # Review-only meeting email preparation; authorised post-meeting-review owns the BasicOps card
    meeting-to-action/                 # Interactive reconciliation, delegation, execution and verified session close-out
    post-meeting-review/                # Josephine captures one card with the full email in Discussion; Michael reviews and delegates through meeting-to-action
    client-update/                      # Propagate a client data change across all client files (migrated from client updates hub; shim remains)
    client-update-email/                # Plain-language client-facing update emails (migrated from client updates hub; shim remains)
    wp-project-manager/                 # Website PM state plus verified BasicOps handoff reconciliation
    weekly-web-project-brief/           # Lily Monday 08:00 Melbourne brief: 07:00 preparation, visible clarifications, current-week failure supervision, explicit missed-week recovery and verified shared weekly Obsidian archive
    website-project-cockpit/            # Website status and three-layer Obsidian/Web Projects/personal-task stage handoffs
    lp-project-manager/                 # Landing page campaign PM doc (migrated from WordPress hub; shim remains)
    gmb-project-manager/                # GMB optimisation cycle PM doc (migrated from GMB hub; shim remains)
  references/                           # 5 reference files + checklists/ + templates/
    folder-convention.md                # Canonical client folder + current-projects.md structure
    team-roster.md                      # Team roles, contacts, retired-tool warnings
    cadences.md                         # Review/report cadence rules per client tier
    kickoff-pattern.md                  # Shared kickoff skill pattern (intake → state → BasicOps → email → handoff)
    anti-ai-writing-guidelines.json     # Shared anti-AI writing guardrails
    checklists/                         # 4 onboarding checklists (billing, platform access, tracking, first 30 days)
    templates/                          # 6 email/doc templates (kickoff, billing, welcome, handover, meeting agenda)
plugins/lhm-astro-hub/                # Astro website delivery plugin
  .claude-plugin/plugin.json            # Plugin manifest
  agents/                               # astro-lead (stage detection, one stage at a time) and content (all writing)
  commands/start-astro.md               # /lhm-astro-hub:start-astro entry point
  skills/                               # All 25 skills
    astro-orchestrator/                 # Read-only Ted preview and private Brain and round decisions
    start-astro/                        # Stage detection and routing
    client-repo-setup/                  # One client repo with brain/, skills/, site/ and staging on main
    astro-sitemap/                      # Approved sitemap, page family and routed writing brief
    blog-migration-plan/                # Evidence-led legacy blog decisions and draft redirect CSVs
    icon-design/                        # Brand-fit family research, solid people silhouettes and matching custom icons for every prototype
    astro-prototype/                    # UI UX Pro Max-driven static prototype and brand style guide
    inner-pages-prototype/              # Standard inner pages with practical FAQs and clinic copy rules
    astro-location-pages/               # Local mini homepages for real clinics and nearby suburbs
    astro-build/                        # Astro build and native Cloudflare Pages Git staging by default
    astro-form/                         # Contact form on Cloudflare Pages
    build-brain/                        # Website interviews, client voice evidence and writing rules
    update-content-brain/               # Review sourced feedback and refresh approved Brain rules
    content-rollout/                    # Page rounds checked against the original family layouts
    client-review-release/              # Client setup, reusable install/review/finish prompts and review releases
    site-launch-qa/                     # Completion and pre-launch QA
    website-delivery-qa/                # Verify layouts and scan clinic copy across the rendered site
    ... and 8 content and SEO skills (copywriting, keyword-research, seo-page-brief, seo-content-writer, seo-delivery-qa, content-quality-auditor, taya-question-discovery, client-update-email)
plugins/lhm-skill-ops/                # Team skill-improvement pipeline plugin
  .claude-plugin/plugin.json            # Plugin manifest
  skills/                               # All 2 skills
    sync-observations/                  # Push local Task Observer logs to observations/<person>/
    weekly-skill-review/                # Cross-team review — applies learnings on a branch, opens a PR
plugins/lhm-system-ops/               # Governed CTO engineering and release operations
  assets/meeting-prep/                  # Lily profile skill, wrap/task/vault reconciliation, verified delivery
  .claude-plugin/plugin.json            # Claude plugin manifest
  .codex-plugin/plugin.json             # Codex plugin manifest
  skills/                               # All 12 skills
    lhm-cto/                            # Capability incident owner and team router
    lhm-skill-maintainer/               # Canonical skill edits, tests, PR, approved deployment and hotfix reconciliation
    lhm-plugin-release-manager/         # Immutable GitHub and Hermes release handoff
    ... and 9 specialised engineering, QA, security and source-handoff skills
```

## Skills Catalog

### [Persistent Work](plugins/lhm-persistent-work/README.md)

- `lhm-persistent-work:persistent-work` checks the oversight, manager and task roles against the existing engineering watch.
- `lhm-persistent-work:cto` manages outcome parents, delegates eligible subtasks and verifies the complete workflow.
- `lhm-persistent-work:engineering-worker` checks the original task binding and returns evidence to the CTO.
- `lhm-persistent-work:chief-of-staff` coordinates delivery and review, resumes approved work and moves five-minute checks to the next commitment or stops them.
- `lhm-persistent-work:google-ads` separates analysis from applied changes and checks independent Google readback.
- `lhm-persistent-work:web-delivery` checks the Brain, exact rollout and desktop and mobile evidence.
- `lhm-persistent-work:strategy` compares options and records decisions against client goals.
- `lhm-persistent-work:automation-workshop` verifies delivery, returns decisions and wakes the owner once for the next released commitment.


[Ted Ads pilot](plugins/lhm-system-ops/assets/ted-ads-pilot/README.md) tracks a single approved conversion change through login, recovery and independent verification.

[Ted’s AdPulse check](plugins/lhm-system-ops/assets/ted-ads-orchestrator/README.md) retries the saved connection before a Google Ads job starts.

[Claude Ads close-out](plugins/lhm-system-ops/assets/task-router-closeout/README.md) verifies implementation reports against the active task and preserves both delivery receipts.

[Claude client context](plugins/lhm-system-ops/assets/planned-work/README.md) checks new delegated briefs for early notification risks, selects relevant shared notes for Ted and checks Claude’s full Read results before Planned Work releases drafting.

**Hermes profile assets:** System Ops also governs Lily meeting preparation with bounded research, retry checkpoints and verified email delivery. This deployed profile asset does not add a desktop skill.

**Client Management** (3 skills): Client onboarding and profile setup, theme-led campaign-playbook strategy session preparation and coaching, and campaign playbook generation from transcripts.

**Google Ads & PPC** (12 skills) includes Ted’s Google Ads orchestrator with [a Planned Work implementation procedure](plugins/lhm-marketing-hub/skills/google-ads-orchestrator/references/implementation-run.md), delegated corrections for opening hours and booking wording, a personal label verification route and a single-use interactive operator that checks existing exclusions for an authorised exact negative, typed submission and readback receipts, scoped Persistent Work delegation, independent action selection, resumable decisions, AdPulse connection checks and recovery, verified Obsidian and BasicOps close-out, implementation through AdPulse and the Hermes desktop, Optimize and Insights triage, ad copy, bid and budget optimisation, keyword analysis, landing page audits, [monthly account reviews](plugins/lhm-marketing-hub/skills/google-ads-monthly-review/references/monthly-priorities.md) with scoped reference packs, Fathom summary search, ranked actions, AdPulse detail checks and verified in-place delivery, quarterly adversarial review and PMax creative, setup and optimisation.

**Strategy & Research** (3 skills): Competitive analysis with Porter's 5 Forces, keyword research with intent analysis and topic clustering, They Ask You Answer question discovery.

**SEO & Content** (20 skills): Reusable staged SEO department entry and Lead, accepted-research page briefs, independent SEO delivery QA, proposed sitemap and opportunity model for prospect pitches (live site crawl, demand research, interactive HTML sitemap with an editable impressions-to-leads widget and ongoing-SEO slider, optional workbook), phased website content plan for existing clients (same architecture, build-order grouping, no sales widget, and a `--since` mode that renders a progress band and per-page change chips against a previous version so monthly reviews show what moved), content gap analysis, service page generation, SEO content writing, GEO/AI citation optimization, generic AI recommendation measurement and improvement with fixed buyer panels, captured answers/citations, staging verification, reviewer email and BasicOps handoff (`ai-recommendation-loop`), meta tags optimization, site-wide meta tag refresh (Ads conversion + GSC decline data, slug audit, Rank Math REST push with 301 redirects), CORE-EEAT content quality auditing, PR content rewriting for rejected distributions, content refresh planning. End-to-end website page batch rollout to staging (`lhm-page-rollout`): research, copy, FAQ and schema, internal links, build and review email. Config-driven phased rollout for any client repo (`site-rollout`): `build` writes the next cluster on a branch and opens a PR, `check` reads Search Console weekly and emails only on stalled pages, defects or decisions. Client content learning (`client-content-learn`) refreshes a client-local how-to-write guide from approved pages and evidenced GitHub edits, separating voice patterns, explicit preferences and scoped factual corrections. Client website content orchestration (`website-content-agent`) loads this guide with the client profile and campaign document and adds source comparison, user-selected reference templates, sitemap keyword/H1 mapping, independent editing and healthcare review, Astro integration, revision-bound client approvals, feedback learning and canonical project handback. Homepage concept prototypes for pitches and redesigns (`homepage-prototype`): reads the proposed sitemap and live site, writes three target-market personas and a homepage brief, builds a conservative single-file homepage in the client's own brand with anti-AI design rules (two proven layouts: multi-location Healthstin and the single-clinic Better Backs v2, plus a logo-to-SVG tracing script), verifies desktop and phone, and publishes to lhmstaging only on approval.

**Analytics & Reporting** (3 skills): `gtm-audit` for MCP-first container and runtime audits, event-source tracing, cross-domain and call tracking, evidence-rated findings and authorised implementation with rollback; recommends connecting GTM MCP when unavailable. GA4 event discovery and conversion classification, analytics dashboard artifact with period comparison and visual output.

**SaaS & Growth Marketing** (25 skills): A/B testing, analytics tracking (GTM/GA4/Ads source investigation, success tracking and import validation), competitor pages, content strategy, copy editing, copywriting, email sequences, form CRO, free tool strategy, launch strategy, marketing ideas, marketing psychology, onboarding CRO, page CRO, paid ads, paywall CRO, popup CRO, pricing strategy, product marketing, programmatic SEO, referral programs, schema markup, SEO audit, signup flow CRO, social content.

**Pricing** (1 skill): Standalone pricing strategy and monetization.

**System Operations** (12 skills): Governed CTO incident ownership, capability research, platform engineering, QA, security review, canonical skill maintenance, immutable plugin release management, release publishing and bounded source handoffs.

### GMB Hub (Local SEO)

**Month 0 — Onboarding** (8 skills): Project management and tracking, 169-point grid scan diagnostics, GBP profile optimisation, weekly post generation (13 posts, matched to the 3-month cycle), citation audit, competitor entity mapping, GBP-mirrored site architecture, 3-month blog content schedule builder.

**Month 1 — Service Pages** (4 skills): Priority service selection, homepage consistency signal audit, goal-completion service page writing (via 8-pass engine), technical page audit with schema and indexing checks.

**Month 2 — Content Expansion** (2 skills): FAQ and supporting content from PAA/Reddit questions, hyper-local neighbourhood overlay pages for proximity problems.

**Month 3 — Link Building** (3 skills): Link gap analysis, local authority opportunities (chambers, sponsorships, .edu links), PR brief generation.

**Cross-Phase** (2 skills): Goal-led monthly SEO investigation, per-location phase close-out, consolidated work plans and AI coaching, scheduled automation setup for the recurring monthly GMB cycle (Telegram + email notifications, BasicOps task creation, site-change staging).

### WordPress Hub

**Website Build Pipeline** (26 skills): Project setup (with WordPress/Astro platform choice), Phase 0 client data collection (Drive folder, BasicOps access checklist, data-gathering email, weekly automated follow-up), client context intake, sitemap architecture, page briefs, page copywriting, brand discovery, design system generation, HTML prototyping, block architecture, theme scaffolding, CSS sync checking, page building, registered WordPress REST operation, blog publishing, visual QA, performance optimization, security hardening, evidence-based Astro pre-launch security review (`astro-security-audit`: injection, redirects, CSP, secrets, APIs and integrations, access controls and deployed retests), the /wp-start entry point, the Astro build skill (scaffold, prototype conversion, SEO, deployment), Decap CMS setup for Astro on Cloudflare Pages (Git-backed editing, drafts, scheduled publishing, deploy previews), the combined site-launch-qa workflow (automated checks, Jaimee’s manual phone review, source-linked client requirements, adaptive coaching, full-site SEO, sitemap/robots repair and GSC evidence, tracking/search evidence and website-delivery-qa handback, for WordPress and Astro), Rank Math 301 redirect management, post-launch GSC/GA4 404 investigation, confident automatic fixes, Jaimee-reviewed ambiguous mappings and verified main/deploy delivery (`post-launch-redirect-review`), and the Phase 4 digital audit (automated GA4 checks — data, key events, Ads link — plus a manual GTM/Search Console checklist).

**Git Repo Workflow** (3 skills): First-time client repo setup — creates GitHub repos, scaffolds docs/ context folder, commits the initial scaffold, and invites confirmed default LHM collaborators with write access (`repo-init`). Clones an existing client project onto a new machine or pulls the latest (`repo-install`). Prepares approved client review releases and installs portable local review skills, a persistent approval register, README guidance, staged access/setup/review emails and explicitly configured pre-launch sharing (`client-review-release`).

**Landing Page Pipeline** (7 skills): Subsite setup for LP campaigns, landing page copywriting per ad group, HTML/CSS prototype generation (auto-pushed to prototype repo), WordPress deployment (HTML blocks), Gutenberg block conversion, multi-page deployment, and live server deployment via SSH.

**Deployment** (1 skill): General-purpose WordPress SSH deployment (theme, pages, CPTs, media, customizer, menus, options).

**Cloudflare Pages Forms** (1 skill): End-to-end contact form implementation for Astro/Cloudflare Pages — Cloudflare D1 persistence, Turnstile spam protection, Mailgun/Postmark/Resend email notifications, GA-trackable thank-you pages, and a Basic Auth protected admin submissions view.

### Astro Hub

**Astro Website Delivery** (25 skills)

[Astro website writing](plugins/lhm-astro-hub/references/page-writing.md) starts with the client's Brain and the reader's decision. The sitemap seed supports `--route FAMILY`. The brief, writer and auditor keep the same voice examples, approved recipe and primary action. Home uses `astro-prototype`. About, service, condition and overview pages use distinct instructions in `inner-pages-prototype`. Marketing Hub website briefs and writing requests for Astro use the corresponding Astro Hub workflow.

[`astro-location-pages`](plugins/lhm-astro-hub/skills/astro-location-pages/SKILL.md) builds short homepages for real branches and nearby suburbs. Introduce the team, follow common concerns with the authorised offer, then cover services, local directions, FAQs and booking. Verify the real clinic address and section order on every rendered page.

Choose native Cloudflare Pages Git integration before the first preview. Keep existing Direct Upload hostnames on verified external CI. Test a real push and the served revision. For shared staging, `client-repo-setup` and `astro-build` use [GitHub and Cloudflare staging](plugins/lhm-astro-hub/references/cloudflare-staging.md). Push checked work directly to `main`, prefer `clientname.pages.dev` and verify automatic deployments in `content-rollout` and `website-delivery-qa`.

For healthcare sites, `inner-pages-prototype`, `seo-page-brief`, `copywriting`, `seo-content-writer`, `content-rollout`, `content-quality-auditor` and `website-delivery-qa` share [clinic copy rules](plugins/lhm-astro-hub/references/clinic-copy.md) and a rendered-site check for unrequested emergency prompts.

Service and condition rounds check the full original family layout before writing and again on the rendered pages. For website feedback, verify the sources, run `update-content-brain` and independently check an applied or unchanged Brain before `content-rollout`. Assess legacy migrations first. For delegated drafts follow [private content decisions](plugins/lhm-astro-hub/references/private-content-decisions.md) for supported Brain, template and batch choices before human review. Check actual specialist runs and candidate evidence in `website-delivery-qa`. `astro-orchestrator` previews Ted’s next action for a website and prepares the build owner’s review decision without dispatch. Canonical `/lhm-astro-hub:start-astro` entry and `astro-lead` Department Lead detect the stage a client's site is at and run one stage at a time, stopping at every approval. Stages: single client GitHub repo setup (`client-repo-setup`), approved sitemap (`astro-sitemap`), UI UX Pro Max-driven static prototype and brand style guide (`astro-prototype`) with mandatory brand-fit family research, solid human silhouette defaults, matching custom extensions, comparison previews and registers (`icon-design`) on every prototype run, the standard five inner prototype pages with house section flows and background rhythm (`inner-pages-prototype`), Astro build from the approved prototype (`astro-build`), Cloudflare Pages contact form (`astro-form`), website onboarding interview preparation and live coaching, then client brain from Fathom calls and approved copy, with sourced mission/vision/values in Profile and client confirmation tracked in To Confirm (`build-brain`, `update-content-brain`), content rounds (`content-rollout`) with all writing handed to the `content` agent, client review release with reusable quoted install, review and finish/share email prompts for the verified client tool (`client-review-release`) and launch QA (`site-launch-qa`, `website-delivery-qa`). Legacy blog rebuilds use `blog-migration-plan` for current/historical inventories, verified GSC evidence, clinical/image flags, keep/update/combine/retire decisions and non-deployable redirect drafts across Astro or other target platforms. Supporting content and SEO skills: `copywriting`, `keyword-research`, `seo-page-brief`, `seo-content-writer`, `seo-delivery-qa`, `content-quality-auditor`, `taya-question-discovery` and `client-update-email`.

### Content Engine

**Content Pipeline** (10 skills): `instagram-audit` reviews profile evidence and hands one test to `weekly-social-carousel`. CSV-driven batch processing for allied health clinics plus a weekly LHM social-carousel workflow and direct GoHighLevel scheduling for explicitly approved LHM packages. Includes structured article outline generation, blog writing with anti-AI refinement, GMB social post generation, safe meeting and current-topic insight selection, branded HTML and PNG carousel packages, approval-bound feed and Story scheduling with duplicate protection, compliance quality gates, Google Doc publishing, tracking CSV updates, and full batch orchestration.

### Learn

**Session Capture** (1 skill): Capture evidenced client context in canonical shared Obsidian records, private daily/weekly reflections and approved reusable skill improvements; supports end-of-day close without duplicate approval interviews.

### Client Updates Hub (deprecated — moved to Project Hub)

**Inbox Hub** (5 skills): `inbox-triage` — Email Desk sweeps with verified handoffs, follow-up dates and task chat planning; `email-drafts` — Michael-voice Gmail draft; `email-session` — timed reply session; `inbox-tidy` — archive preview only; `email-learn` — corrections loop that proposes voice and routing updates. Entry: `/lhm-inbox-hub:start-email`.

**Client Communication** (3 skills, shims only): All three skills now live in `lhm-project-hub`; the entries here route straight there. See the Project Hub catalog below for current descriptions. Kept in place so existing muscle memory and any external references to `lhm-client-updates-hub:*` keep working.

### Project Hub

**Project Design** (1 skill) — `project-design` turns a conversation into a tailored project board. Review one outcome at a time, preserve the full approved brief and align each subtask with the end-to-end test.

**Personal Work Flow** (1 skill): Personal weekly planning and daily selection for Michael and the team, with overwhelmed mode, project/client priority ranking, optional mini stand-ups and a full BasicOps inbox review. The inbox flow presents client-risk rescue, stale/likely closure, delegate, keep and needs-decision groups, then applies only confirmed mutations through the shared BasicOps task manager with read-back verification.

**Team Handoffs** (4 skills): A universal team-work briefing flow reads requester, client, assignee and project context; checks access, dependencies, authority, completion and review; asks one material question at a time; and learns carefully from assignee feedback. The Hermes production-plan flow lets Monica preflight an existing BasicOps outcome, prepare a concise version-bound execution chain for Waylon, answer “where are we at?” from authoritative checkpoints, explain CTO blockers in plain English, verify durable artefact delivery and reconcile the returned work. The shared Drive artefact delivery capability moves approved files from bounded staging into the registered client folder and proves exact metadata and content through readback. The shared BasicOps task manager then applies LHM naming, short plain-English task briefs for the team, discussion-first actionable next steps, existing-client website routing, parent-discussion subtask links, personal-board confirmation, approval, deduplication and read-back verification to every task mutation.

**Client Lifecycle** (3 skills): `sales-handover` reconciles four core records, separate partner finance, applicable onboarding gates and one website checklist with migration and handover evidence. Includes scope-aware client onboarding with practice-side coordination and go-live expectation checks and an existing-client website handover that transfers a newly scoped website project from Michael to Kristalyn without restarting general onboarding.

**Delivery Kickoffs** (6 skills): Website build kickoff (WordPress or Astro), PPC landing page campaign kickoff, SEO engagement kickoff, GMB/local SEO cycle kickoff, blog/article content pipeline kickoff, and Google Ads campaign build kickoff (gated on conversion tracking being live). Website kickoff reuses the Web Projects card and verified delivery dates. Other kickoffs use intake, a project-management state file, a BasicOps scaffold with backwards-scheduled milestones, a client kickoff email, and handoff to the delivery specialist hub.

**Client Success** (8 skills): `pre-client-meeting` retains the agenda chat for later action review and sweeps meeting wraps, client replies, cross-board work, Obsidian and saved implementation evidence into grouped Request / progress / next-step / decision sections with named action owners and a reporting-month-labelled Google Ads summary of completed work, wins, watch-outs and next steps and balanced campaign wins/watch-outs, then creates or refreshes the shared Google Doc and meeting link after host feedback is finished. `meeting-to-action` guides Michael through evidence-led task reconciliation, end-to-end delegation, his retained actions and verified BasicOps/Obsidian/Drive session close-out. Monthly per-client review engine with three modes (KP wrap-up, meeting prep, full account review). Quarterly strategy review — pulls three months of GA4/Ads/GSC data plus the quarter's monthly reports and drafts the next 3/6-month plan. Client-ready meeting follow-up email and meeting capture — turns the Fathom summary and transcript into a polished Gmail-ready wrap with decisions verified against the transcript, action items grouped by owner, and next steps; also saves the structured meeting record and stands up the client's BasicOps card with a matching summary note. Post-meeting follow-up triage — reads that saved meeting record to update client state files, sweep the client folder for stale artefacts, and capture one review card assigned to Michael, who uses meeting-to-action to reconcile existing work and approve complete task briefs and delegation (migrated from Client Updates Hub). Propagates a client data change across every file that references it (migrated from Client Updates Hub). Plain-language client-facing update emails after completing work (migrated from Client Updates Hub).

**Project Managers** (5 skills): Weekly website portfolio email with project-only traffic lights, inactivity checks, concise client-grouped owner Inbox actions, source reconciliation, approval-based targets and a BasicOps feedback loop; Website project cockpit for concise, evidence-based status and handoff readiness; website build PM doc; landing page campaign PM doc; and GMB optimisation cycle PM doc. The three state-file managers are migrated from their originating hubs; shims remain in place there so existing routing keeps working.

### Skill Ops

**Team Skill Improvement** (2 skills): Weekly sync of each person's local Task Observer observation logs into `observations/<person>/` in this repo, and a cross-team weekly review that deduplicates observations, applies clear improvements to plugin skills on a branch, bumps versions, and opens a PR for sign-off (see TEAM-SETUP.md).

## Key Behaviours

- **Client context is mandatory** — `client_profile.md` is loaded before any skill runs
- **No hallucination** — the plugin refuses to invent metrics, files, or context
- **Google Ads via MCP first** — falls back to CSV if MCC 394-736-1921 can't be reached
- **Structured outputs** — all work saved to `client/skill_name/YYYY-MM/` as `.md`, `.csv`, or `.json`
- **Confirm-then-act** — narrates state changes, confirms before executing

## Usage

```
/start                              # Begin a structured work session
"I need to work on [client name]"   # The agent picks up from there
"Write ad copy for my physio client" # Routes directly to the right skill
```

### Client knowledge and work routing

Client-facing skills read and update shared LHM Knowledge client records; deliverables use verified Claude Workspace/Current Clients folders. `client-meeting-email`, `post-meeting-review`, `client-update` and `drive-artifact-delivery` distinguish these roots, preserve meeting approval gates and report canonical-record writeback gaps. Local, Cowork and Hermes runs must use verified platform-specific roots rather than a current-directory fallback.

**Founder Weekly Flow** (`lhm-knowledge-hub:lhm-weekly-flow`): Brisk founder check-in, current-quarter Obsidian goals with evidenced target/gap assessment, sales volume/value review, and up to three goal-aligned weekly commitments. Saves confirmed goal changes and parked projects; creates verified LHM-prefixed BasicOps inbox tasks when requested. Client/task selection stays in the independent staff flow; deeper reviews and WeekFlow scheduling are optional.

Meeting wraps apply an LHM scope check before proposing tasks: explicit LHM commitments and client inputs required for agreed delivery qualify; client internal projects and other discussion remain context. Existing project requirements are reused rather than duplicated.

**Client records** (`lhm-knowledge-hub:lhm-client-records`) audits, builds and reconciles one client’s core notes, onboarding, 17-phase Website Build, separate migration QA and handover. Checks sourced offers, a permanent access register, individual launch checks and skill references. Reconciles WordPress changes and planned routes against Astro previews and review records. Includes a review date calculator.

**Cross-chat reconciliation** (`lhm-knowledge-hub:lhm-reconcile`) compares each task with verified delivery and unresolved dependencies. Morning and evening runs preview differences. Interactive approvals cover exact comments, scoped completion and canonical notes only. Email, archive and production actions stay outside reconciliation. Michael’s outgoing mail requires later approval and an exact payload check. Onboarding requires supporting evidence for each applicable gate. Include completed specialist work when checking for missing delivery records.

**Conversation Capture** (`lhm-knowledge-hub:lhm-conversation-capture`) checks resumed work across authorised Codex, local and VPS Claude Code, hosted handbacks and Hermes, reporting gaps separately. Reconcile resumed project conversations and verified outcomes before Learn or weekly capture. A preview never writes.

**Daily Flow** (`lhm-knowledge-hub:lhm-daily-flow`) refreshes the existing review for verified revisions and routes delegated routine ad wording, checks Ads implementation receipts and supports delegated routine Ads actions and supervised Planned Work with dated completion reports and Workshop release before the next job. Ordinary queues continue immediately. It distinguishes Ads reviews from verified execution, routes website feedback through platform skills, checks internal decisions and supports Michael's four email states, linked BasicOps follow-ups and archive previews across Daily Flow, Email Desk and Planned Work conversations sharing a participant checkpoint. Keep meeting follow-through in the original prep chat and execution authority separate from scheduling. Combined mode follows. Resolves the person running it and scopes tasks, accounts, role, labels, private checkpoints and learning to that participant. MCP-first full task/reply and email-thread pre-sweep, prepared suggested replies or next actions, team blockers first, two or three chosen BasicOps tasks with portable execution prompts with verified agent/skill routing and per-task Learn before emails, durable private resume checkpoint, specialist action handoffs, outcome-based email filing, reviewed 5/10-day Waiting On follow-ups and end-of-day Learn for confirmed client decisions and reusable interaction preferences. Reuses weekly commitments and saves verified client context to shared Obsidian. Portable to Your Dot after access and continuity checks. Michael’s agenda requests produce a verified one-page A4 PDF with three quick wins, grouped checkboxes and a meetings/systems/carryover sidebar, saved privately; other participants retain their own format preferences. Supports explicitly authorised existing-chat handoffs with separate dispatch/pin verification, immediate continuation for work running elsewhere, bounded completion-evidence recovery, a refreshed top-of-checkpoint snapshot and Michael’s in-chat email review preference.


Daily Flow returns an unsaved delta and restart point on checkpoint failure, and bounds native-app access with authorised capability fallbacks that cannot bypass permission denials.

`website-content-agent` orchestrates reusable client website content batches with persistent page plans, client approval history, user-selected template contracts, sitemap keyword/H1 mapping, independent editing and healthcare review, Astro integration and project-local feedback learning and a canonical Obsidian/BasicOps batch handback.


Monday coordination uses a separate receipt-gated board reconciliation after the read-only website report. It posts deduplicated project summaries; Kristalyn owns shared-board accuracy, and Staff Weekly Flow confirms personal weekly commitments.

### Agency loops

| Skill | Purpose |
| --- | --- |
| `website-project-loop` | Read-only evidence snapshot, report dependency gate and one verified weekly summary per mapped project overview. |

Hermes client onboarding includes authenticated Marlon handover ingestion, a dry-run/one-shot runner, shared bounded Drive folder provisioning, canonical knowledge/prompt creation with readback and restart handling. The recurring trigger ships disabled; Codex project creation remains a manual handoff.
