# Offline plan contract

The analyst assembles `reviewed-plan.json` from the actual evidence. It is an input snapshot, not an approval. All URLs are exact absolute HTTP(S) URLs; preserve variants. `source_origin` and `target_origin` are verified origins (scheme plus host, optional port). Paths are not normalised automatically. Cross-domain migrations are supported only by explicitly setting the intended target origin.

```json
{
  "schema_version": 1,
  "source_origin": "https://old.example.test",
  "target_origin": "https://new.example.test",
  "scope": "Current published blog posts plus verified historical aliases; not whole-site",
  "evidence": [{"id": "cms-1", "source": "published CMS export", "retrieved_at": "2026-12-08", "path": "sources/posts.json"}],
  "periods": {"recent_au": {"start": "2026-09-07", "end": "2026-12-05", "country": "aus", "type": "web", "data_state": "final", "timezone": "America/Los_Angeles", "property": "https://old.example.test/"}},
  "urls": [{
    "source_url": "https://old.example.test/old-guide/",
    "source_kind": "current_post",
    "title": "Example guide",
    "topic": "Example topic",
    "useful_content": "Question and practical examples to preserve",
    "action": "combine",
    "destination": "https://new.example.test/guides/combined/",
    "destination_readiness": "placeholder",
    "rationale": "Same intent; preserve the examples in the planned destination",
    "priority": "P2",
    "evidence_refs": ["cms-1"],
    "uncertainties": ["Target content unfinished", "External backlinks unavailable"],
    "clinical_review": "Not assessed; professional review if applicable",
    "image_rights": "Unverified",
    "gsc": {"recent_au": {"status": "no_returned_row", "clicks": null, "impressions": null}},
    "images": [{"url": "https://old.example.test/media/example.jpg", "role": "featured", "rights_status": "unverified", "evidence_refs": []}]
  }]
}
```

Required per row: `source_url`, `source_kind` (`current_post` or `historical_alias`), `title`, `topic`, `useful_content`, `action` (`keep`, `update`, `combine`, `retire`), `destination_readiness`, `rationale`, `priority` (`P1`/`P2`/`P3`), `evidence_refs`, `uncertainties`, `clinical_review`, `image_rights`. For historical URLs with no body/title, explicitly record that limitation rather than fabricate a title or content. Add source membership, dates, overlap, target carry-over, representative queries, inlinks, backlinks and indexing evidence as extra fields when available; these are retained in the machine inventory.

`destination` is an exact target URL for keep/update/combine. Same-URL keep/update produces 200; a changed URL produces a proposed 301. `retire` has null destination and proposes `404_or_410_pending_review` (no made-up target). `combine` cannot point to itself. `not_applicable` readiness belongs only to retire. `built`, `placeholder`, `not_built`, `unknown` are valid for other targets. Placeholder/unknown targets are allowed in a draft but visibly blocked. A built target still needs equivalence/approval; the exporter cannot certify that judgement.

`evidence_refs` must reference top-level evidence IDs. Each evidence item needs `id`, `source`, `retrieved_at`; add source URL, file/record ID, request parameters, coverage and access failures as applicable. `periods` records the actual extraction contract; empty is allowed only when no GSC metrics are supplied and the report explains the access gap. Metric groups must reference a declared period. Status is `returned_row`, `no_returned_row` or `unavailable`. Returned rows need non-negative integer clicks/impressions (clicks <= impressions); absent/unavailable rows must not contain numeric metrics. Position/CTR may be included when measured. Missing groups never become zero.

Generated files (all review artefacts):

- `migration-inventory.json`: complete input, preserving evidence and extra per-URL fields.
- `migration-inventory.csv`: all source URLs, structured evidence fields preserved as JSON cells, no null-to-zero conversion.
- `proposed-url-dispositions-DRAFT.csv`: all URLs; proposed response, target, readiness, blockers and rationale.
- `proposed-301-redirects-DRAFT.csv`: only proposed 301 rows, including blocked targets and changed retained URLs; never an import file.
- `image-rights-manifest.csv` and `clinical-review-register.csv`: per-URL review queues; no permission inferred.
- `url-by-url-migration-table.md`: readable action/evidence/destination/priority table, with all approvals marked NO.

The CSVs include `approved_for_implementation=NO` and `deployment_blockers`. A CSV formula-like text cell is prefixed with an apostrophe for spreadsheet safety; exact source values remain in JSON. The tool validates before writing and refuses existing output filenames. An empty 301 set still produces a header-only CSV. It rejects conflicting duplicate sources, unknown evidence IDs, cross-origin destination mistakes, redirect chains and cycles rather than silently repairing them. Source inventory reconciliation and substantive clinical/editorial review remain the analyst's responsibility.
