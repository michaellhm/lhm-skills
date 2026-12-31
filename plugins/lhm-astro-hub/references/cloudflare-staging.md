# GitHub and Cloudflare staging

## Decide before creating the first project

1. Verify the client’s private GitHub repository, owner, latest `main`, Cloudflare account and actual project list. Inspect the Pages source, domains, branch, build settings, GitHub workflows and any existing deployment hooks. Record the old working URL and rollback revision. A `pages.dev` address alone does not tell you how it deploys. A `_worker.js` file can be part of a Pages build.
2. Confirm sharing permission, access requirements and included usage. Keep private drafts local until access is ready. Noindex controls indexing only. Stop for explicit launch approval if any push can affect a live domain. Keep existing protections, billing and access boundaries. Never send credentials in chat, publish the Brain or put secrets in logs, files or build output.
3. For new staging request `clientname.pages.dev` using the short name in lowercase without spaces or punctuation. Check availability and confirm the assigned hostname. If taken use a recognisable short alternative. Retain any agreed existing URL. **Never reserve a name by uploading a ZIP, running Wrangler project creation or creating a Worker.** Direct Upload cannot be converted to Git integration in place. If access to the repository is missing, resolve that specific permission first.

## New project or existing Git-connected Pages

Use **Workers & Pages → Create application → Continue to Pages → Import an existing Git repository**. Choose the correct GitHub organisation and authorise only the intended repo. For an existing Git-connected project repair its settings in place. A required deploy command indicates the wrong flow. Back out and select Pages. Do not add a Workers deploy command, an API token, an Actions uploader or a staged Worker wrapper to a standard static Astro site.

- Select `main` as the Pages production branch for this staging-only host. Enable automatic production builds. Check build watch paths allow every push to main, including changes outside the app folder. Check branch previews separately against the client’s sharing rules.
- Inspect the lockfile, scripts and Node version. For the standard npm layout use root `site`, build `npm run build` and output `dist` relative to that root. Leave root blank for a repo-root app. Match the actual package manager and runtime. Keep deploy command empty. Check Functions under the effective root, redirects and headers. Publish only built public assets.
- If an existing Worker, adapter or custom runtime is essential, verify its purpose with the owner before changing it. Keep a working setup intact. Never move a domain or replace an existing project to fit the default.

## Existing Direct Upload with an agreed URL

Keep the hostname. Use the existing authorised GitHub Actions and Wrangler route or set it up once if authorised. Do not enable competing uploaders. If native Git is requested for this project, explain that a separate Git-connected project and a planned URL change are required before taking action.

- Trigger on every push to `main`, without path filters. Check the expected repo and branch. Give Actions read-only repository contents access. Build and validate in the app root without the token. Preserve the correct publish directory, Functions, headers, redirects and environment protections.
- Use a dedicated Cloudflare Pages Write token limited to the client account. Store it in that private repo’s Actions secret `CLOUDFLARE_API_TOKEN` and expose it only during deployment. Check authorisation before changing access. Record rotation responsibility. Never copy a personal login token.
- Fail the job on missing credentials, API errors or any mismatch in account, project, source, branch or exact authorised staging domains. A warning with exit code zero is a false success. Deploy with a pinned Wrangler version using `wrangler pages deploy`, explicit output path, project, branch and commit hash. Require a successful upload and a separate verification step. A manual ZIP is not the release process.

## Prove the trigger

After the repo and host checks, build and inspect the scoped changes locally. For authorised staging commit the checked batch and push directly to `main` where permitted. Honour branch protections and preserve unrelated edits. Never force-push. Use a real scoped change for the test or an approved reversible, non-sensitive marker if needed.

Compare the remote commit on `main` to a new **push-triggered** deployment, excluding the initial import, a manual dispatch and skipped steps. For native Pages inspect the deployment source and commit in Pages. For Actions check the push event, upload, verification and Cloudflare deployment. Fetch the stable staging hostname independently. Check a changed page and booking route, mobile navigation, indexing headers and access restrictions. Match the returned revision header where available, otherwise match a distinctive changed passage or public asset to the tested build. A cached 200 or green build alone is insufficient.

Record deployment mode, repo, branch, project, exact hostname, revision, deployment evidence, public checks and previous good deployment. If anything fails, distinguish pushed, built and served. Repair and retest the same path. Do not claim success or switch hosting models to hide a failed check. A later production cutover needs separate approval.

[Pages Git setup](https://developers.cloudflare.com/pages/get-started/git-integration/) · [Branch controls](https://developers.cloudflare.com/pages/configuration/branch-build-controls/) · [Build watch paths](https://developers.cloudflare.com/pages/configuration/build-watch-paths/) · [Direct Upload constraints](https://developers.cloudflare.com/pages/get-started/direct-upload/) · [External CI](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/)
