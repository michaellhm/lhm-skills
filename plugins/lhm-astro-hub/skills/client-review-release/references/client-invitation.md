# First-time and repeat client invitations

Prepare the client email from verified repository, review-release, recipient and account evidence. Reuse the operator's latest manual edits, including cuts. Drafting never authorises sending, access grants, installations on the client's computer or publication. Use `lhm-inbox-hub:email-drafts` for the sender's voice and email record; this reference owns the website setup and review instructions.

## Choose the right stage

First distinguish an account/signup request, a local-setup follow-up, an approved first review release and a later review round. A setup email must not imply an approved release or client-ready pages exist. An approved first release includes the actual release ID, page list/count, questions and coverage limitations. Do not send the entire onboarding sequence again to an established reviewer.

Resolve GitHub account, invitation and repository access separately for each person from existing correspondence and task evidence before asking again. Unknown account state needs one concise check. When the operator confirms the client has no account, give direct signup instructions at https://github.com/signup and ask for their username; omit unnecessary "if you already have an account" wording. An account or an issued invitation does not prove accepted access. Never infer usernames from email addresses or use shared accounts. Keep operator-reported grants distinct from provider-verified grants.

Check the chosen app, operating system, existing project, package manager, tool versions, installed workflow paths and actual sharing/deployment configuration. Use the client's agreed tool: Antigravity, Codex, Claude Code or Gemini CLI. Never substitute a new app merely because the template names one. Verify current vendor instructions before naming menu paths or account eligibility. Existing Gemini access does not establish Antigravity entitlement, quota or successful local Git authentication.

## Client-facing structure

Use short numbered steps, followed by **three separately quoted copyable prompts**: install/start, review, and finish/share. Render them as HTML `<blockquote>` elements in Gmail, not code fences or Markdown quote characters pasted literally. Keep named people and usernames in the greeting and account-specific instructions; make the prompts reusable by each authorised reviewer, asking them to identify themselves. Do not hard-code the first reviewer's identity for another person. Insert only verified client/repository/release/contact values; no client-specific examples or private correspondence in the reusable skill.

For first-time setup, include these steps only where still needed:

1. **Accept the GitHub invitation.** Use the verified invitation state and repository link. If access is still being arranged, say so and make installation conditional on access. Do not write "I added you" from a proposed grant.
2. **Create a local folder.** Suggest `Documents/website`, outside Google Drive/OneDrive. If Documents is synced, choose a genuinely local folder. Preserve existing contents; do not clone over a populated folder.
3. **Connect GitHub in the chosen app.** For Antigravity, verify the current options/settings GitHub connection or documented Plugins > Marketplace > GitHub > Add route. Complete OAuth in the official browser with the reviewer's own account and return to the app. Select only the intended repository where supported. Missing repository or organisation approval is a blocker to report, not a reason to broaden access. A plugin connection may not authenticate local Git; check local download access separately.
4. **Create/open the local project.** For Antigravity, use the verified New Project > Add Folder > Create flow, point to the chosen folder and use Local mode when offered. Do not accidentally choose a remote/cloud project. Existing projects should be reopened, not duplicated.
5. **Install/start prompt.** Run in that project's chat.
6. **Review prompt.** Start another chat in the same local project once the website opens; explicitly read the repo guidance because chats need not share context.
7. **Finish/share prompt.** Paste in the review chat when ready to stop or hand work back; partial reviews are allowed. Keep this separate from installation and ongoing review.

Explain the benefit plainly: give AI feedback in ordinary language, see requested changes locally, then refine them. Mention built-page navigation indicators only if verified or explicitly supplied by the operator; never assume every client's site has green dots. Include a real staging URL only if verified, with any unfinished-page limits. Close with the sender's practical help offer; mention a meeting/day only if evidenced. Use one sign-off, and do not duplicate a stored Gmail signature.

Permission guidance: expect app/OS approval prompts, read each request, approve only understood actions for the agreed setup, and ask LHM about unexpected access, payments or changes. Never tell a client to accept every prompt or weaken their app's review controls. Required software comes from official sources; explain administrator approval and stop at unavailable authority.

## Prompt 1: install/start

Adapt tool names and paths to the verified repository; include GEMINI.md for Gemini/Antigravity, and Python only when the shipped review toolkit requires it. Prefer this concise wording over a long account tutorial inside the prompt:

> Help me set up the existing [client] website from [verified repository URL] in this project's local website folder. I have connected my own GitHub account through [chosen app]. Check that local Git can also download this private repository. If another sign-in is needed, guide me through the official browser flow. Never ask me to paste passwords or tokens into chat. If access is missing or the invitation is pending, stop and explain what I need from LHM.
>
> Clone directly into the website folder only if it is empty; preserve existing files and reuse an existing checkout if present. Read the repository's README.md, AGENTS.md, applicable app guidance, brain/Profile.md, brain/Project.md and .lhm-review/workflows.md where present. Check my operating system, Git, the Node version required by the package files and the review toolkit's Python requirement. Help install required software from official sources following the repository instructions, explaining any administrator approval needed. Use the declared package manager and lockfile; use npm ci from site/ only if this repository specifies that setup. Start the documented local website, verify its responding URL and open it in my browser or give me the URL. Do not redesign or rebuild the website. Tell me what worked, anything still needed and the exact folder to use for my review chat.

## Prompt 2: review

Populate the verified release ID and appropriate paths. Do not bypass an unconfigured identity or invent a release to let review proceed.

> Help me review the [client] website using its existing repository workflows for [verified release ID]. Read the applicable app guidance, skills/start-website/SKILL.md, skills/review-website/SKILL.md, .lhm-review/workflows.md, .lhm-review/client-review.json and brain/Project.md. Ask my name and verify my own GitHub account and repository-local Git identity against the review configuration. Do not assume I am the other reviewer. If required identity or configuration is missing, explain the exact gap for LHM; do not invent it or silently change shared configuration. Follow the repository's identity checks before editing or recording approvals.
>
> Start the local site safely and guide me through the registered built pages one at a time. Read brain/Profile.md and the content/compliance rules before changing copy. Let me give feedback in plain English, make requested changes in the correct source files and show the result in the browser. Ask rather than invent services, fees, staff or clinical claims. Ask each page's design and content questions together. Only record approval when I explicitly approve it; an edit or "next" is not approval. Preserve other reviewers' decisions and flag conflicts. Help undo only my requested change if needed. Save progress locally so I can resume. Leave sharing and the final handback for the separate finish-review prompt.

## Prompt 3: finish/share

Use the actual deployment/sharing contract. Astro staging normally shares via `main`; never assume that is safe for a production-connected repository. Inspect `.lhm-review/DEPLOYMENT.md` where present and retain explicit client go-ahead. Do not automatically mark every page approved, share unfinished work, send email or deploy because the client finishes a session.

> I've finished reviewing for now. Read skills/finish-review/SKILL.md, .lhm-review/workflows.md, the deployment instructions if present, the current review register and brain/Project.md. Follow finish-review. Summarise my changes, pages explicitly approved, edits not approved, unanswered questions and anything LHM needs to check. Preserve unfinished work and tell me how to resume.
>
> If I want to share changes, show the exact files and diff and ask for my go-ahead to commit and push through this repository's verified sharing route. Check for newer remote work first, run the required checks and stop at conflicts. Do not overwrite another reviewer's work or force-push. After an authorised push, verify the remote commit and report whether sharing succeeded. A push is not proof that staging was deployed; report the actual deployment state.
>
> Prepare an email to [verified LHM contact], copying [verified CCs only], covering my changes, approvals, questions, unfinished work and the verified commit if pushed. Include a preview URL only when actually deployed and verified. Show me the email to review and send myself. Do not send automatically or deploy the website.

## Later review rounds

Reuse the existing local project and verified accounts; omit signup, folder creation and installation unless a new device or actual error requires them. Include the exact verified round label, release ID, page list/count, reopened approvals and unanswered questions. Keep the review and finish/share prompts separate. The start/review prompt must preserve local edits and sync only when safe. A later release is not automatically round two.

## Review and handback

Show every email draft inside the operator's chat, with To, CC, Subject and Body, using an editable form when available or a complete plain-text fallback. For Michael, save the Markdown record in the verified client work folder; never open an external editor. A Gmail-only draft does not fulfil review. Sending requires separate authority; when the operator reports manual sending, accept that report immediately and reconcile the latest sent message without resending. Read final sent wording before extracting reusable lessons; distinguish their edits from the assistant's earlier draft.

Record source message/thread IDs in the client's authorised records, not in this generic template. Keep drafted, sent, invitation pending, access accepted, local setup tested, client approvals, pushed and deployed states distinct. Confirm changed drafts/records by readback and keep manual edits. No invitation, installation, page approval, push or deployment may be inferred from an email being sent.

## Manual acceptance checks

- Confirmed no account: direct signup; confirmed access: no repeated signup; pending access: no claim installation is ready.
- Two reviewers receive the same prompts, each verifies their own identity; one person's login is never reused for the other.
- Antigravity instructions use a local folder/project and distinguish plugin OAuth from local Git; permissions remain enabled.
- Populated folder: preserve/reuse; unsupported tool/device: exact blocker, no fabricated setup success.
- Three HTML blockquotes; no review/push mixed into installation; finishing a partial review preserves remaining work.
- Sharing uses only the verified branch/deployment contract and client go-ahead; conflicts stop, no force-push; remote SHA read back.
- Email handback stays draft-only; operator sees full draft, one sign-off; manual sent edits become the evidence baseline.
