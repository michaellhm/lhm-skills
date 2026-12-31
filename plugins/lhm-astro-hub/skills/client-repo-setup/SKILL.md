---
name: client-repo-setup
description: "Create the single GitHub repo for a new Astro website client and scaffold it with README.md, brain/, skills/ and site/. Use this when the user says 'set up the repo', 'create the client repo', 'init the client repo', 'new client repo', 'set up GitHub for this client', 'client-repo-setup', or is starting a new Astro website project. Runs first, at project start, before the sitemap and the prototype, because the brand style guide is written into brain/ at the prototype stage. Creates one private repo named after the client slug, never a separate prototype repo, and refuses to overwrite anything that already exists."
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill's narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.

# Client Repo Setup

Before reserving a hostname or proposing the first shared preview, read [Cloudflare staging](../../references/cloudflare-staging.md). Use native Pages Git integration for new sites. For writing or briefing, use the [page writing guide](../../references/page-writing.md) to select the page family and voice evidence.

Create the one GitHub repo a client's whole website project lives in, and scaffold it.

```
<client-slug>/
  README.md              written for an AI assistant
  .gitignore             .DS_Store, the review lock, site/.dev.vars, node_modules/, site/dist/
  AGENTS.md CLAUDE.md GEMINI.md   same setup overview for Codex/ChatGPT (AGENTS.md), Claude and Gemini: start with brain/Profile.md, follow Content Rules, use skills/
  brain/                 Profile (the hub), Project, Services, Staff, What We Do,
                         How We Treat, Who We Serve, Brand, Content Rules,
                         AHPRA Compliance, To Confirm, Marketing and Ideas, Change Log,
                         topics/ (one note per condition) and sources/ (call transcripts)
  skills/                the client's own review skills (installed in Step 6)
  site/                  the Astro website (Cloudflare Pages builds from here)
  .lhm-review/           review toolkit, register and config (installed in Step 6)
  .claude/ .agents/      short skill pointers for Claude Code and Codex (installed in Step 6)
```

One repo holds both the brain and the site, so the client's AI project needs one GitHub connection. Run this first, at project start: the order is repo-setup, then the sitemap, then the prototype. It needs no approved sitemap.

The rule: **Git syncs code. Drive syncs everything else. They never overlap.** The repo lives at `~/Documents/Projects/<client>/<slug>/` (Mac) or `C:\Users\<you>\Documents\Projects\<client>\<slug>\` (Windows), outside any Drive-synced folder.

## Before Starting

Read `LEARNED.md` in this skill folder and apply any entries.

## Step 1: Check GitHub access

```bash
gh auth status
```

If it fails or says not logged in, stop. Tell the user: "GitHub CLI is not authenticated. Run `gh auth login`, then run client-repo-setup again." Do not continue.

## Step 2: Confirm details with the user

Ask, and wait for the answers. Never assume a default for any of them.

1. **GitHub owner:** the username or org the repo goes under.
2. **Client name and slug:** the display name, and the slug (lowercase, hyphens only, e.g. `woodlands-physio`). Suggest the slug from the client's knowledge record, but confirm it.
3. **Operating system:** Mac or Windows, for the path.
4. **Drive check:** show the target path and ask "Is this path outside your Google Drive / OneDrive sync folder?" If the answer is no or not sure, stop. Do not create anything until it is confirmed.
5. **Setup approval:** show the owner, slug, path and what will be created (the private repo, the scaffold and the client review toolkit), and ask "Set up this repo?" Wait for an explicit yes. Record it (who approved, when, where, for example "Michael approved repo setup for <slug> in chat, YYYY-MM-DD"); this is the approval evidence for the toolkit install in Step 6.

## Step 3: Create the repo

```bash
gh repo create <owner>/<slug> --private
```

If it fails because the repo already exists, or for any other reason, stop and report the exact error. Do not carry on against a repo you did not just create without the user's say-so.

## Step 4: Clone it

```bash
mkdir -p ~/Documents/Projects/<client>
cd ~/Documents/Projects/<client>
gh repo clone <owner>/<slug>
```

On Windows, use `New-Item -ItemType Directory -Force` and `Set-Location` under `$env:USERPROFILE\Documents\Projects\<client>`.

## Step 5: Run the scaffold

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/client-repo-setup/scripts/scaffold_client_repo.py \
  --root ~/Documents/Projects/<client>/<slug> \
  --client-name "<Client Name>" \
  --client-slug <slug> \
  --github-owner <owner>
```

The script fills `{{client_name}}`, `{{client_slug}}` and the scaffold date. If any target file already exists it refuses, lists every existing path and writes nothing. If that happens, tell the user which files exist. Never delete or overwrite them. Either stop, or (only if the user agrees) add just the missing files by hand.

Every brain note starts with empty `> gap: not yet captured` sections. They are filled later from the client's own material, and never guessed. Do not edit the gap lines here.

## Step 6: Install the client review toolkit

Before the first push, install the client's review skills so the repo the client receives already has them:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/client-review-release/scripts/install_kit.py \
  --root ~/Documents/Projects/<client>/<slug> \
  --approval-evidence "<the recorded setup approval from Step 2>"
```

It writes `skills/<name>/SKILL.md` for each client skill (start-website, review-website, share-preview, finish-review), short pointers in `.claude/skills/` and `.agents/skills/`, a marked skill list in `GEMINI.md` for Gemini CLI, and `.lhm-review/` (workflows, `review_release.py`, an example `client-config.json` and `manifest.json`). It never touches `README.md` or `brain/`. If it stops on a conflicting file, report the exact message and stop; never delete or overwrite the file to get past it. Read back `.lhm-review/manifest.json`. The example config is replaced by the verified one at the first review release (`client-review-release`).

## Step 7: Commit and push to `main`

```bash
cd ~/Documents/Projects/<client>/<slug>
git status --short
# Stage only the reviewed scaffold paths using git add -- followed by those paths.
git diff --cached --check
git commit -m "chore: scaffold client repo"
git branch -M main
git push -u origin main
```

For shared staging use [GitHub and Cloudflare staging](../../references/cloudflare-staging.md). Push checked changes directly to `main`. Record the intended `clientname.pages.dev` address and hand off to `astro-build` for automatic deployment once `site/` builds. An empty scaffold is not a deployed site.

## Step 8: Record the repo URL

Per the routing contract, add the repo URL (`https://github.com/<owner>/<slug>`) to the client's canonical overview in the shared LHM Knowledge vault, under its Systems and files links, and read the note back to confirm. If the overview does not exist or the vault is unavailable, say so plainly. Do not create a blank profile or a fallback note.

## Step 9: Add collaborators (optional)

Ask the user who else should have access to the repo, and with what permission. Do not assume a default list. Use only confirmed GitHub usernames, and never guess a username from an email address. If a username is unknown, record the invitation as a follow-up.

```bash
gh api --method PUT repos/<owner>/<slug>/collaborators/<username> -f permission=push
```

## Step 10: Verify and report

```bash
gh repo view <owner>/<slug>
git -C ~/Documents/Projects/<client>/<slug> status
```

The working tree should be clean and the repo visible on GitHub, with `.lhm-review/manifest.json` and the four client skills committed. Tell the user the repo URL, the local path, the toolkit version from the manifest, and which collaborator invitations are still pending. Say that the next step is the sitemap.
