# Publishing to lhmstaging

Publishing shows the page to the client. Only publish when the person asks for it in the conversation. Approval to build is not approval to publish.

## Where it goes

- Repository: `michaellhm/lhm-prototype`, branch `main`. Every push to `main` triggers the "Deploy to lhmstaging" action, which copies the repository to `https://lhmstaging.net/prototypes/`.
- Paths: `<client-slug>/<slug>/index.html` for each page (slug `homepage` for the homepage), with its `assets/` folder (`css/style.css`, `js/main.js`, `images/`) beside it, `<client-slug>/design-system/MASTER.md` for the design system, and `<client-slug>/homepage/sitemap.html` for the matching proposed sitemap (the Better Backs and Eyecentric convention). Older prototypes use `<client-slug>/sitemap/index.html`, which is also fine. Any asset path in the sitemap, such as the brand logo, must resolve from where the file is published. Only touch those paths, `<client-slug>/README.md` and the root `README.md`.
- Add `<meta name="robots" content="noindex, nofollow">` to each page before publishing.
- Add one row per page to the "Current contents" table in the root `README.md`.

## Steps

1. **Independent QA.** Have a separate subagent, which doesn't edit anything, check the file: balanced tags, one `h1`, every external URL returns 200, no placeholder text or em dashes, no secrets or tracking scripts, `check_no_inline.py` exits 0, every local `assets/` reference exists in the folder, plus the SHA-256 hash and byte size of each file. When republishing, also have it diff the file against the live version so only the intended changes go out. Fix anything it blocks.
2. Clone the repository fresh (or pull), copy the approved files into place, and confirm the copied hashes match the working-folder files.
3. Commit with a clear message and push to `main`.
4. Watch the deploy: `gh run list -R michaellhm/lhm-prototype --commit <sha>` then `gh run watch <id> --exit-status`.
5. Read back each live URL (the page, `assets/css/style.css` and `assets/js/main.js`) with `curl` and confirm each SHA-256 matches the working-folder file exactly. lhmstaging sits behind Cloudflare, whose email obfuscation rewrites `mailto:` links (`/cdn-cgi/l/email-protection`) and injects `email-decode.min.js`, so a page with an email address will not hash-match. When that happens, diff the live file against the published file and accept the publish only if those Cloudflare rewrites are the sole differences. Record that in the report.
6. Report the live URLs, the commit and anything QA flagged.

The deploy mirrors the whole repository to the server, so never delete or rewrite other clients' folders.
