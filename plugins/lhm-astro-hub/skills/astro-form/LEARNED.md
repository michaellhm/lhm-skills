# Learned

<!-- Auto-maintained by Claude. Max 50 entries. Oldest/unused entries pruned after 3 months. -->
- (2026-12-01) The reference `findContentSpamReason` counts links across name, email, phone and message, so the email domain itself counts as a link and a message with one URL plus an email is rejected; exclude the email field from `countLinks` (still check it against SPAM_PATTERNS).
- (2026-12-01) The reference `verifyTurnstile` returns success when `TURNSTILE_SECRET_KEY` is unset; on the GoHighLevel path that lets bots straight into the CRM. Fail closed: return 500 when either the delivery secret or the Turnstile secret is missing.
