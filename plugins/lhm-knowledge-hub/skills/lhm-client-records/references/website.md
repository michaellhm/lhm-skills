# Website delivery and review rounds

Use [individual outcomes](checks.md) for separate checkboxes, exceptions and skill routes. Keep a single Website Build record. Keep the technical migration brief, URL map, SEO plan, redirects, ad paths, QA findings, release and recovery evidence in Website Migration. Create Website Handover for the client and future developer when applicable. Cross-link these records. Never let an existing technical note substitute for the master checklist. Reuse existing equivalent notes. Store permanent short jobs in Support history only when needed.

## Clock and ownership

Use Australia/Melbourne calendar dates. Record strategy/kickoff evidence, first two-week prototype target, exact full prototype approval, forecast, both original target windows, any agreed date and reason for a variance. Aim for launch 6–8 weeks from strategy and 4–6 weeks from full prototype sign-off. Never substitute homepage approval, a board move, a rollback or a QA date. Treat as planning targets until a commitment is evidenced. Flag a forecast beyond either window. Keep the original dates when blocked. Show next decision, blocker, wait owner, days waiting and what can continue. New standards never create retrospective obligations. Stop launch tracking on verified stable delivery. A rollback reopens the hold.

For each pending internal review (including Marlon), record who requested what, the decision maker, accountable LHM owner and verified request date. At seven days prompt the LHM owner privately once, e.g. Michael chases Marlon. No client escalation sequence for this wait.

## Repeat for every client batch

1. Aiya selects the highest-value services and conditions with the client’s priorities in mind. Aim for 15 pages in the first review including approved prototypes, then batches of around 15 or the remaining scope. Do not invent a page quota. Polish and get internal clearance first. Hand the batch to the client immediately on clearance. Record round ID, pages, version, decision sought, actual handoff evidence, response promise, status and next check. Staging or a draft starts no clock.
2. Lily checks all authorised threads, review register, approved GitHub evidence and BasicOps first. For each genuinely unanswered round, use days 7 and 14 for a private internal email preview to Michael, Kristalyn and Aiya. Day 21 is urgent and includes Marlon too. Include requested decision, review link, age, impact on target, last contact and proposed owner. Kristalyn coordinates client follow-up with Aiya. Distinguish these from onboarding and prototype reminders.
3. Respect holidays, promised dates, booked reviews and existing holds. At return, recheck evidence and surface only the highest due unsurfaced checkpoint. Key by project, round, version, handoff and day. Check existing drafts, receipts and prior flags before surfacing. A resend never resets the clock. Stop silence reminders on a reply, supersession or acceptance. Track partial answers separately. If access is unclear, ask the owner to check instead of concluding silence.
4. Aiya records page-specific feedback and evidence. For changed business facts route through `lhm-project-hub:client-update`. For approved content and attributable client edits use `lhm-astro-hub:update-content-brain` under its evidence and approval rules. Preserve exceptions, resolve conflicting instructions, and record accepted changes, declined changes or no change with reason. Never infer a client preference from team edits. For a deferred Brain retain decisions against pages and source, without creating one. Lily checks this outcome before the next batch.
5. After every client or team edit Aiya checks the rendered diff, nearby pages and shared components, mobile/desktop wrapping, hierarchy, copy, spacing, imagery, contrast, navigation, links, forms and CTAs. Fix regressions and verify the updated preview. Record the version and review result. Request reapproval where material. Start a fresh clock only on the next evidenced request for review, including a revised batch. Repeat until all in-scope pages are approved.

Use `python3 scripts/review_dates.py --today YYYY-MM-DD` with verified --strategy, --approval, --forecast, --sent and applicable --blocked, --hold-until (inclusive), --closed (round), --recorded 7 14, or --internal --owner NAME. Supply only known dates. Run separately per open round. Missing dates remain unknown. Verify actual agreed deadlines separately. The helper only calculates dates and private suggestions. Never send or schedule from this workflow. Email requires full in-chat review including recipients, links and attachments, then explicit approval of the exact draft.

## Required checklist phases

Use one H3 per phase, exactly as below. Write several concrete owner-first checks for relevant work, link evidence and tick only verified results. For historical gaps use a plain evidence note starting “Unverified ·”, “Deferred ·” or “Not applicable ·” instead of fabricating completed or overdue work.

### 1. Strategy and planning

Michael and Marlon confirm scope, strategy, discovery, Brain phases, sitemap, audiences, conversion journeys and migration dependencies.

### 2. Existing website baseline

Jaimee measures the old site, traffic, search, bookings and ad destinations. Save baseline, report and delivery proof.

### 3. Homepage prototype

Michael schedules Brain and homepage in week one, checks brand, mobile and CTA, then chooses homepage-first or combined review.

### 4. Remaining prototypes

Michael builds the agreed sample set (often five pages). Link version, brief, navigation checks and actual handoff with Kristalyn copied.

### 5. Client prototype approval

Kristalyn tracks feedback. Check internally at day 3, follow up at 7, flag Michael and Marlon at 14 and urgently at 21 where unanswered. Verify exact approved pages and version.

### 6. Astro handover

Lily prepares one brief for the existing task at 4 pm on approval day. Confirm Aiya’s acceptance, timing and links. Flag Michael, Kristalyn and Aiya if no brief by day three.

### 7. Astro development

Aiya verifies repo, deployment, CMS, Astro components, responsive design, integrations and staging.

### 8. Initial content rollout

Aiya delivers the initial page set. Check links, copy and visual polish. Record internal approval and handoff.

### 9. Client review and feedback

Confirm GitHub and ChatGPT setup where agreed. Demonstrate one page. Apply the repeat review process above to every round.

### 10. Remaining website rollout

Repeat for remaining pages, posts, resources and policies. Match sitemap and scope. Kristalyn records full approval.

### 11. Astro security and final polish

Aiya sweeps the whole site after final edits, then runs Astro security review and build checklist before Jaimee’s final QA. Record version and retests.

### 12. SEO and QA

Jaimee verifies SEO, routes, mobile, redirects, bookings, paid traffic, delivery and tracking. Link Migration and independently retest fixes.

### 13. Ready to launch

Require release-specific client sign-off, Michael’s release authority, DNS, backup, operator, rollback and launch window.

### 14. Launch

Aiya records release, production HTTPS, forms, tracking, ads, redirects, security and recovery decision.

### 15. Post-launch verification

Jaimee verifies Search Console, sitemap, indexing, canonicals, conversions, 404s and suitable 301s. Manual 24h review and two-week monitoring from verified launch only.

### 16. Client handover

Kristalyn and Aiya document ownership, editing, repository, deployment, integrations, maintenance, training and receipt for client and future developer.

### 17. Reporting and strategy

Jaimee compares to baseline on days 30, 60 and 90 after launch. Track report delivery, joint Michael/Marlon strategy call and next actions separately. Close against goals.
