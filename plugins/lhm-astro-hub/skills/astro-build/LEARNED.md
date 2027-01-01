# Learned

<!-- Auto-maintained by Claude. Max 50 entries. Oldest/unused entries pruned after 3 months. -->
- (2026-12-01) Astro 7 `astro dev` detaches into the background when stdin is not a TTY (agent shells, preview tools), so a preview tool loses the process; for QA run `npm run build` and serve `site/dist` with a static server instead, and stop stray dev servers with `astro dev stop`.
- (2026-12-01) Astro 7.4 requires Node >=22.23.4 (`engines` in package.json); the scaffold and every astro command abort on older Node. Check `node -v` first and install an LTS with nvm, then put its bin first on PATH, because a system Node can shadow the nvm one.
- (2026-12-01) `npm create astro@latest .` in `site/` writes a template `site/AGENTS.md` (and README) that conflicts with the client repo's root agent instructions; delete it straight after scaffolding.
