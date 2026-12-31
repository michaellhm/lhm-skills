---
name: astro-form
description: "Wire up the contact or enquiry form on an Astro site in the client repo's site/ folder, on Cloudflare Pages. Asks first whether the client has a GoHighLevel account. If yes, a Turnstile-checked Pages Function posts JSON to a GoHighLevel inbound webhook. If no, it saves submissions to Cloudflare D1 with email notification, an admin page and optional private R2 uploads. Use this when the user says 'set up the contact form', 'wire up the form', 'form handling', 'GoHighLevel form', 'GHL webhook', 'save form submissions to D1', 'add Turnstile spam protection', 'form uploads to R2', 'create a thank-you page', 'form email notifications', or when astro-build reaches the form step. Both paths include the thank-you page and GA tracking."
---
## Client file routing

For client-specific work, first read [Client knowledge and working-file routing](../../references/obsidian-context-contract.md). Resolve knowledge records in the shared LHM Knowledge vault and deliverables under the verified Claude Workspace/Current Clients folder. These routing rules override legacy single-folder examples; preserve this skill's narrower approval and privacy rules. For non-client work, retain the appropriate private or internal destination.


# Astro Form: Cloudflare Pages

For shared staging preserve the [verified Pages deployment path](../../references/cloudflare-staging.md). A Pages Function, D1 binding or local Wrangler test does not require a separate Workers deployment.

Contact form handling for the Astro project in the `site/` folder of the client repo, on Cloudflare Pages. Every command below runs from `site/`, and `functions/` means `site/functions/`.

There are two paths, chosen by the first question. Both share the same anti-spam stack, the same form markup and client JS, a thank-you page and GA tracking.

## Step 0: Ask the account question

Read `LEARNED.md` in this skill folder first. Then use the `AskUserQuestion` tool:

> "Does the client have a GoHighLevel account?"

Options: "Yes", "No".

- **Yes: GoHighLevel path.** Turnstile-checked Pages Function, then POST JSON to the GoHighLevel inbound webhook. The client's Workflow uses the "Inbound Webhook" trigger. The URL lives in the Cloudflare secret `GHL_WEBHOOK_URL` and is never committed. If the client's plan lacks inbound webhooks, use the API v2 contact upsert fallback with the secret `GHL_PRIVATE_TOKEN`. Follow [references/gohighlevel.md](references/gohighlevel.md) for the whole path, then do Steps 5, 6 and 7 below (Turnstile, form markup, thank-you page) and the GA tracking step. Skip D1, R2, email and the admin page.
- **No: D1 path.** The flow in Steps 1 to 9 below: Cloudflare D1 persistence, email notification, admin view and optional R2 uploads.

LHM does the GoHighLevel setup (the Workflow, the webhook URL, the private integration). The client never does, and is never asked to paste a URL or token. Record the answer in the client's internal project file (`20 Clients/<client>/project-management/` in the LHM Knowledge vault, per `${CLAUDE_PLUGIN_ROOT}/references/obsidian-context-contract.md`). Never write secret values there.

## GA tracking (both paths)

The thank-you page is the conversion. Confirm the site's GA4 setup (usually GTM in the shared layout) records the thank-you page view as a key event, once per submission, and that the thank-you page is not indexed. Test with GA4 Realtime or DebugView and record the evidence for `site-launch-qa`. Do not fire the event on form load or on a failed submit.

The D1 path adds D1 persistence, private R2 file storage, email notifications and a protected admin view to the shared spam protection (Turnstile) and GA-trackable thank-you pages.

**Default for all Astro builds (both paths):** include the full anti-spam stack from the start, not as a later hardening pass. The D1 items apply to the D1 path only; on the GoHighLevel path rejections go to the function log:
- Server-side Turnstile verification
- Honeypot field with silent pass plus rejection logging
- Browser-side submission timing token and server-side "too fast" rejection
- Email and phone validation
- Lightweight content filtering for obvious outreach/spam terms and excessive links
- D1 logging for rejected attempts
- Admin visibility for both accepted submissions and rejected attempts
- For forms accepting images/files: private R2 storage, D1 object metadata, and authenticated downloads

## Before Starting — Gather Project Details

Before editing any files, ask the user for the items below. On the GoHighLevel path only items 7 to 9 apply (plus the webhook details in [references/gohighlevel.md](references/gohighlevel.md)); items 1 to 6 and 10 to 12 are for the D1 path.

1. **DB name** — what Cloudflare D1 database name should be used? (e.g. `myclient-contact-db`)
2. **Database ID** — the D1 database ID from the Cloudflare dashboard (or confirm it needs to be created)
3. **Notification email** — which email address should receive form submissions?
4. **CC email** — should any address be CC'd? (leave blank if not)
5. **Sender address** — what should the From address be? (e.g. `website@clientdomain.com.au`)
6. **Email provider** — Mailgun, Postmark, Resend, or other?
7. **Turnstile site key** — the public site key from the Cloudflare Turnstile dashboard
8. **Forms to connect** — which pages/forms should be wired up?
9. **Thank-you URLs** — what URL should each form redirect to on success? (e.g. `/contact/thank-you/`)
10. **Admin username** — what username for the `/admin/submissions` page? Do not ask for the admin password in chat — tell the user to add `ADMIN_PASSWORD` as a secret in Cloudflare Pages settings.
11. **File uploads** — which forms accept files, allowed formats, and maximum size?
12. **R2 bucket** — what private bucket name should store uploads (e.g. `project-form-uploads`), or confirm it needs creating?

Do not proceed to editing files until these answers are confirmed.

---

## Step 1 — Discover Project Structure

Before touching anything:

- Check for `wrangler.toml` at the project root
- Check for a `functions/` directory (Pages Functions live here, not in `src/pages/`)
- Locate the shared layout component (commonly `src/layouts/BaseLayout.astro`)
- Find all existing contact form markup — search for `<form` across `src/`
- Identify if forms are generated from a renderer (content collections, markdown page renderer) rather than static HTML — if so, update the renderer, not just one page
- Check for existing thank-you pages
- Read the build command and output directory from `wrangler.toml` or `package.json`

**Deployment model check:** Determine if this is Git-connected Cloudflare Pages (most common) or Wrangler direct upload. Do not change the deployment model. See [deployment warnings](references/deployment-warnings.md).

---

## Step 2 — D1 Migration

Create `migrations/0001_contact_submissions.sql` (or the next numbered migration if one already exists — inspect the `migrations/` folder first):

```sql
CREATE TABLE IF NOT EXISTS contact_submissions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  submitted_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  name TEXT NOT NULL,
  phone TEXT,
  email TEXT NOT NULL,
  preferred_time TEXT,
  message TEXT NOT NULL,
  source_path TEXT,
  form_name TEXT,
  user_agent TEXT,
  turnstile_verified INTEGER NOT NULL DEFAULT 0,
  email_status TEXT NOT NULL DEFAULT 'pending',
  crm_status TEXT NOT NULL DEFAULT 'not_configured',
  admin_notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_contact_submissions_submitted_at
  ON contact_submissions (submitted_at);
CREATE INDEX IF NOT EXISTS idx_contact_submissions_source_path
  ON contact_submissions (source_path);
CREATE INDEX IF NOT EXISTS idx_contact_submissions_email_status
  ON contact_submissions (email_status);
CREATE INDEX IF NOT EXISTS idx_contact_submissions_crm_status
  ON contact_submissions (crm_status);

CREATE TABLE IF NOT EXISTS contact_spam_rejections (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  rejected_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  reason TEXT NOT NULL,
  detail TEXT,
  name TEXT,
  phone TEXT,
  email TEXT,
  message_preview TEXT,
  source_path TEXT,
  user_agent TEXT,
  ip_address TEXT
);

CREATE INDEX IF NOT EXISTS idx_contact_spam_rejections_rejected_at
  ON contact_spam_rejections (rejected_at);
CREATE INDEX IF NOT EXISTS idx_contact_spam_rejections_reason
  ON contact_spam_rejections (reason);
```

`crm_status` is included even if no CRM integration is planned — it avoids a schema migration when GHL/HubSpot is added later. `contact_spam_rejections` is mandatory for future Astro builds so blocked enquiries are inspectable rather than disappearing silently.

If any form accepts files, also add:

```sql
ALTER TABLE contact_submissions ADD COLUMN upload_key TEXT;
ALTER TABLE contact_submissions ADD COLUMN upload_file_name TEXT;
ALTER TABLE contact_submissions ADD COLUMN upload_content_type TEXT;
ALTER TABLE contact_submissions ADD COLUMN upload_size INTEGER;

CREATE INDEX IF NOT EXISTS idx_contact_submissions_upload_key
  ON contact_submissions (upload_key);
```

Use form-specific names such as `logo_key` when that makes the admin UI clearer. For a new table, include these columns in `CREATE TABLE`; use `ALTER TABLE` only for existing deployments.

Apply this via `wrangler d1 execute`. For clients wary of installing/authenticating Wrangler, the migration SQL above is additive (`CREATE TABLE IF NOT EXISTS`) and can instead be run manually in the Cloudflare dashboard's D1 console.

---

## Step 3 — Update `wrangler.toml`

Ensure the file contains (fill in real values from the answers above):

```toml
compatibility_date = "YYYY-MM-DD"
pages_build_output_dir = "dist"

[[d1_databases]]
binding = "DB"
database_name = "PROJECT_CONTACT_DB_NAME"
database_id = "REPLACE_WITH_D1_DATABASE_ID"
migrations_dir = "migrations"

[[r2_buckets]]
binding = "FORM_UPLOADS"
bucket_name = "PROJECT_FORM_UPLOADS_BUCKET"

[vars]
CONTACT_NOTIFICATION_TO = "client@example.com"
CONTACT_NOTIFICATION_FROM = "website@example.com"
CONTACT_NOTIFICATION_CC = ""
PUBLIC_TURNSTILE_SITE_KEY = "REPLACE_WITH_TURNSTILE_SITE_KEY"
MAILGUN_DOMAIN = "REPLACE_WITH_MAILGUN_DOMAIN"
MAILGUN_REGION = "us"
```

Set `compatibility_date` to the current date when first configuring the project and verify it is supported by the deployed Wrangler version. This is mandatory for file forms: without a date on older Pages projects, uploaded multipart files can be converted to strings instead of `File` objects. Do not add `formdata_parser_supports_files` when the date is `2021-11-03` or newer; current Cloudflare deploys reject that redundant flag.

Create the R2 bucket before deploying. Keep public access disabled. When bindings are managed through `wrangler.toml`, do not duplicate the R2 binding in the dashboard.

**Secrets — never in `wrangler.toml`.** Tell the user to add these in Cloudflare Pages → Settings → Environment variables → Secrets:
- `TURNSTILE_SECRET_KEY`
- `MAILGUN_API_KEY`
- `ADMIN_USERNAME`
- `ADMIN_PASSWORD`

---

## Step 4 — Pages Function: Form Handler

Create `functions/api/contact.js`. See the full reference implementation in [references/contact-function.md](references/contact-function.md).

Key requirements:
- Accept POST only; return 405 for other methods
- Parse `FormData` from the request
- Silently pass (return success, store nothing in `contact_submissions`) if honeypot field `website` is filled, but log the attempt to `contact_spam_rejections` with reason `honeypot`
- Validate required fields: `name`, `phone`, `email`, `message`
- Clean and truncate all fields to sane lengths (name: 100, email: 254, message: 5000, etc.)
- Verify Turnstile token via `TURNSTILE_SECRET_KEY`; if key is missing (local dev), allow but set `turnstile_verified = 0`
- Reject submissions that fail Turnstile and log reason `turnstile_failed`
- Require and validate `form_started_at`; reject unrealistically fast submissions (default: under 3 seconds) and log reason `timing_check_failed`
- Validate email format and phone shape server-side; log `invalid_email` / `invalid_phone`
- Apply lightweight content filtering for obvious spam terms and excessive links; log reason `content_filter`
- **Save to D1 first**, before attempting email
- Attempt email via `sendNotification(submission, env)` — email failure must not fail the user-facing response; update `email_status = 'failed'` on error
- Return `{ ok: true, message: "..." }` or `{ ok: false, message: "..." }`

For file forms:
- Parse and validate the upload as a `File`/Blob-like object using `arrayBuffer()` and `stream()`, not only enumerable properties
- Enforce allowed content types/extensions and a server-side size limit
- Save the object to private R2 **before** inserting D1
- Save object key, original filename, type, and size in D1
- If D1 insert fails, delete the newly created R2 object
- Treat email attachments as optional convenience; R2 is the durable source
- Include an authenticated download link in notifications/admin
- Reject false-success submissions when the client says a file was selected but the file field is absent

Read [references/file-uploads-r2.md](references/file-uploads-r2.md) whenever a form accepts files.

Email provider abstraction: wrap provider logic in `sendNotification()` so swapping providers only changes one function. Default: Mailgun. The Mailgun, Postmark and Resend implementations are in [references/contact-function.md](references/contact-function.md).

---

## Step 5 — Turnstile Setup

In the shared layout (`src/layouts/BaseLayout.astro`):

```astro
---
const { robots } = Astro.props;
const turnstileSiteKey = import.meta.env.PUBLIC_TURNSTILE_SITE_KEY;
---
<head>
  <!-- existing head content -->
  {robots && <meta name="robots" content={robots} />}
  {turnstileSiteKey && <meta name="turnstile-site-key" content={turnstileSiteKey} />}
  <script src="https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit" async defer></script>
</head>
```

**Hostname gotcha:** Turnstile validates by hostname. Add every hostname that will be tested:
- Production domain (e.g. `www.clientsite.com.au`)
- Apex domain (e.g. `clientsite.com.au`)
- Pages.dev domain (e.g. `project-name.pages.dev`)
- Any active preview hash (e.g. `9b71b720.project-name.pages.dev`) — each hash is a separate hostname

If the Turnstile widget is regenerated, update both the site key in code and the secret key in Cloudflare.

---

## Step 6 — Form Markup

Update every contact form to use the `data-contact-form` pattern:

```html
<form
  class="contact-form"
  data-contact-form
  data-thank-you="/contact/thank-you/"
  action="/api/contact"
  method="post"
  enctype="multipart/form-data"
>
  <input type="hidden" name="source_path" value="/contact/">
  <input type="hidden" name="form_name" value="Contact Form">
  <input type="hidden" name="form_started_at" value="">

  <!-- Honeypot — hidden from real users, traps bots -->
  <div class="contact-form__field contact-form__field--hidden" aria-hidden="true">
    <label for="cf-website">Website</label>
    <input type="text" id="cf-website" name="website" tabindex="-1" autocomplete="off">
  </div>

  <!-- Turnstile widget injected here by JS -->
  <div class="contact-form__turnstile" data-turnstile-container hidden></div>

  <!-- visible fields here -->
</form>
```

Each form needs a unique `data-thank-you`, `source_path`, and `form_name`. If forms are generated by a renderer (e.g. Astro content collections), update the renderer rather than individual static files.

CSS for honeypot (add to global styles):
```css
.contact-form__field--hidden { display: none !important; visibility: hidden !important; }
```

**Client-side JS** (`src/scripts/contact-form.js` or equivalent): set `form_started_at` when the form is initialised, intercept submit → POST FormData → on success redirect to `form.dataset.thankYou` → on error show inline message and reset Turnstile. Do not redirect on API failure. See [references/client-js.md](references/client-js.md) for the full implementation.

For file inputs, explicitly put the selected `File` into `FormData`, set a companion `upload_expected` filename, and implement drag/drop if the UI claims to support it. Never advertise drag/drop without wiring `DataTransfer.files` into the input. See [references/file-uploads-r2.md](references/file-uploads-r2.md).

---

## Step 7 — Thank-You Pages

Create a dedicated Astro page for each form under `src/pages/`:

```
src/pages/contact/thank-you/index.astro
src/pages/quote/thank-you/index.astro
```

Template:
```astro
---
import BaseLayout from '../../layouts/BaseLayout.astro';
---
<BaseLayout title="Thank You" robots="noindex, nofollow">
  <main>
    <h1>Thanks, we've received your message.</h1>
    <p>We'll be in touch within 1 business day.</p>
    <a href="/">Back to home</a>
  </main>
</BaseLayout>
```

Every thank-you page must pass `robots="noindex, nofollow"` to the layout. Ensure `BaseLayout` renders `<meta name="robots" content={robots}>` when the prop is set.

---

## Step 8 — Protected Admin Page

Create `functions/admin/submissions.js`. See [references/admin-function.md](references/admin-function.md) for full implementation.

Key requirements:
- HTTP Basic Auth using `ADMIN_USERNAME` / `ADMIN_PASSWORD` env vars
- If credentials missing, return 403 (do not guess or skip auth)
- Query latest 100 rows from D1: `SELECT * FROM contact_submissions ORDER BY submitted_at DESC LIMIT 100`
- Also query latest 100 rows from `contact_spam_rejections` and render them in a separate "Rejected Attempts" section
- Render a plain HTML table — no JS frameworks
- Escape every user-submitted value before rendering (replace `&`, `<`, `>`, `"`, `'`)
- Response headers: `cache-control: no-store`, `x-robots-tag: noindex, nofollow`
- `<meta name="robots" content="noindex, nofollow">` in HTML head
- Do not add this route to site navigation

For file forms, add an authenticated `/admin/upload?key=...` Function that reads from the private R2 binding. Validate the key format, reuse the same Basic Auth credentials, force `Content-Disposition: attachment`, and send `cache-control: private, no-store`. Show the filename and download link prominently beside the submitter name; do not hide it after a wide message column.

---

## Step 9 — Verification Checklist

### Local
- [ ] `npm run build` passes without errors
- [ ] `node --check functions/api/contact.js` — no syntax errors
- [ ] `node --check functions/admin/submissions.js` — no syntax errors
- [ ] Start `wrangler pages dev` with local D1/R2 bindings
- [ ] Submit a real small PNG/PDF with `curl -F` or browser automation
- [ ] Confirm the local R2 object exists and D1 has the exact key, filename, type, and non-zero size

### Post-Deploy
- [ ] Submit each form → confirm redirect to correct thank-you URL
- [ ] Check D1 in Cloudflare dashboard → confirm row created
- [ ] Confirm `source_path` and `form_name` values are correct
- [ ] Confirm `email_status = sent` in D1 row
- [ ] Confirm notification email received (check spam)
- [ ] Visit `/admin/submissions` → confirm Basic Auth challenge appears
- [ ] Confirm login works with configured credentials
- [ ] Confirm table shows latest rows
- [ ] Submit a real allowed file and confirm the live private R2 bucket size/object count changes
- [ ] Confirm the latest D1 row has a non-empty upload key and non-zero size
- [ ] Download the file through the authenticated admin link and verify it opens
- [ ] Confirm a selected-but-missing file returns an error instead of a success redirect
- [ ] Trigger or manually insert a rejected attempt → confirm `/admin/submissions` shows it under "Rejected Attempts"
- [ ] Confirm honeypot, Turnstile, timing, validation, and content-filter rejections write reason codes to `contact_spam_rejections`
- [ ] Confirm thank-you pages return `noindex, nofollow` in `<head>`
- [ ] If testing on a Cloudflare Pages preview URL, confirm that hostname is registered in Turnstile widget

---

## Files Commonly Edited

| File | Purpose |
|---|---|
| `wrangler.toml` | D1 binding, env vars |
| `migrations/000N_contact_submissions.sql` | D1 schema |
| `functions/api/contact.js` | Form handler Pages Function |
| `functions/admin/submissions.js` | Admin view Pages Function |
| `functions/admin/upload.js` | Authenticated private R2 download |
| `src/layouts/BaseLayout.astro` | Turnstile script, robots meta prop |
| `src/scripts/contact-form.js` | Client-side form intercept + Turnstile |
| `src/pages/**/thank-you/index.astro` | Thank-you pages per form |
| Content renderer (if applicable) | Form markup generation |

---

## Additional Resources

- [references/contact-function.md](references/contact-function.md) — Full D1-path `functions/api/contact.js` implementation, including the email senders
- [references/admin-function.md](references/admin-function.md) — Full `functions/admin/submissions.js` implementation
- [references/client-js.md](references/client-js.md) — Client-side form JS
- [references/gohighlevel.md](references/gohighlevel.md) — GoHighLevel inbound webhook path, secrets and API v2 fallback
- Mailgun / Postmark / Resend senders are inside `contact-function.md`
- [references/deployment-warnings.md](references/deployment-warnings.md) — Cloudflare Pages deployment gotchas
- [references/file-uploads-r2.md](references/file-uploads-r2.md) — Private R2 upload, metadata, download, and real multipart testing
