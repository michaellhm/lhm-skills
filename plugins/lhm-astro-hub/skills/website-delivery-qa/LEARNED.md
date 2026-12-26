# Learned

<!-- Auto-maintained by Claude. Max 50 entries. Oldest/unused entries pruned after 3 months. -->
- (2026-12-01) A site's own `public/_headers` with `X-Frame-Options: DENY` also blocks same-origin iframes, so iframe-based layout checks fail under `wrangler pages dev` or on Pages. Measure overflow and layout with viewport emulation on the real page instead.
