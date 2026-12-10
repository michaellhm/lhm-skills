# Shared Obsidian inputs for scheduled Ads reviews

The shared LHM Knowledge Google Drive is the knowledge source. TED's Claude tasks and scheduled
Ads research use `/home/hermes/.hermes/profiles/lhm_brain/vault-task-router`, maintained by the
existing `lhm-task-router-knowledge` service/timer. The old `vault` / `vault-lhm-knowledge` tree is
not a fallback source for scheduled Ads research. It remains unchanged for report staging/delivery
and other existing consumers; this patch does not merge trees or alter sync settings.

The host adapter `scripts/ads_context.py` reads under the refresh service's shared lock, requires a
successful `lhm-knowledge:` refresh within 15 minutes, and supplies the registered profile, Current
Projects and Ads service files plus required `Goals.md` and the canonical overview when present.
Missing registered records fail before an analyst starts. Canonical sources up to 512KB use TED-style bounded head/tail extracts, with omissions disclosed. An absent additional Goals.md (for example LHM’s internal account) is a named evidence gap, never a fabricated file or inferred goal. Workers receive bounded,
SHA-256-labelled snapshots rather than filesystem or sync credentials.

Collect up to ten recent Ads-related records from `project-management/` and `Task Close-outs/`,
within 100 days and 60KB, prioritising close-outs before other history. Long records retain bounded
change/implementation sections and are explicitly marked excerpted. The history coverage receipt
lists included and skipped records. The source receipt records the knowledge root, refresh time and
canonical paths. Missing history is not proof no changes occurred; state gaps in the report.

Compare the documented applied changes with live account settings and outcomes. Distinguish applied,
proposed, held and unverifiable work. Explain what worked, what did not and how it changes this
review's recommendations. Honour recorded test dates and success/stop criteria. An implementation
made yesterday may be too early to assess. Retain the existing read-only review and approval gates.

## Scoped host installation

After validating and publishing the exact source commit, transfer an archive of this skill from
that commit to an immutable `/opt/lhm-plugin-releases/ads-context-COMMIT/` release directory. Verify
its bytes. Run `scripts/install-context-host.py RELEASE_ROOT COMMIT` as the existing authorised
operator. The installer requires the recorded predecessor dispatcher hash and replaces only the
scheduled Ads context block. It preserves all other profiles, permissions, schedules, running
sessions, report staging and delivery, and stores rollback bytes and an installation receipt in
`/var/lib/lhm-task-router/ads-context-backup-COMMITPREFIX/`.

Validate the deployed adapter read-only against M Health, Wellness Chiropractic and The Heel Centre:
require Goals.md, the source/freshness receipt and every available relevant recent close-out. Test
freshness failure and boundary fixtures without launching a provider or creating external records.
Existing running tasks keep their original snapshots; the new input route applies to future runs.

Rollback: verify the recorded installation hashes, restore the backed-up dispatcher bytes and
metadata atomically, and retain the release and receipts. The dispatcher is a one-shot service;
no gateway restart, cron edit, report replay or broad plugin installation is required.
