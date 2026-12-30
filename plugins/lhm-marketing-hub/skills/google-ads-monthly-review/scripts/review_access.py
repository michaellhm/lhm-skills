"""Build scheduled inputs from pinned release files. No filesystem tool for the analyst."""
from pathlib import Path
import hashlib
import json
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
REVIEW = 'skills/google-ads-monthly-review/references/'
PACK = (
    'references/obsidian-context-contract.md',
    'references/google-ads-monthly-operating-model.md',
    'references/google-ads-zone-action-library.md',
    'references/adpulse-integration.md',
    'references/anti-ai-writing-guidelines.json',
    'references/guided-task-execution.md',
    'skills/google-ads-orchestrator/references/adpulse-preflight.md',
    'skills/pmax-optimizer/references/gaql-queries.md',
    'skills/pmax-optimizer/references/monthly-checklist.md',
    'skills/pmax-optimizer/references/90-day-checklist.md',
    'skills/pmax-optimizer/references/adpulse-pmax-mapping.md',
    'skills/pmax-optimizer/references/ahpra-pmax-quick-ref.md',
    'skills/pmax-banner-generator/references/ahpra-pmax.md',
    REVIEW+'monday-digest.md', REVIEW+'monthly-learning-and-growth.md',
    REVIEW+'monthly-priorities.md', REVIEW+'adpulse-detail.md',
)


def reference_pack(root=ROOT):
    """Only called during installation. Embed immutable text, never runtime paths."""
    parts = []
    for name in PACK:
        path = root / name
        if path.resolve() != path or not path.is_file():
            raise ValueError('Missing or linked reference: '+name)
        body = path.read_text()
        if not body.strip() or len(body.encode()) > 24000:
            raise ValueError('Empty or oversized reference: '+name)
        parts.append('--- REFERENCE '+name+' sha256='+hashlib.sha256(body.encode()).hexdigest()+' ---\n'+body)
    text = '\n\n'.join(parts)
    if len(text.encode()) > 115000:
        raise ValueError('Excessive reference pack')
    return text


def action_ids(report):
    part = re.search(r'^#{2,4} Full action plan[ \t]*\n(.*?)(?=^#|\Z)', report, re.M | re.S | re.I)
    if not part:
        raise ValueError('No action plan')
    rows = part[1].replace('**', '').strip()
    if rows.lower().startswith('none justified'):
        return []
    ids = re.findall(r'^[-*]\s+([\w.-]+)\s*\|',rows,re.M)
    if not ids or len(ids)!=len({i.lower() for i in ids}):
        raise ValueError('Missing or duplicate action IDs')
    return ids


def verify_delivery(report, client, result):
    blocks = re.findall(r'^```ads_delivery[ \t]*\n(.*?)^```[ \t]*$',result,re.M | re.S)
    if len(blocks)!=1:
        return False
    try:
        r = json.loads(blocks[0])
        if not isinstance(r,dict):
            return False
        urls = [urlsplit(r[k]) for k in ('verified_drive_url','verified_basicops_url')]
        return (r['client']==client and r['delivery_status']=='complete'
                and all(r[k] is True for k in ('readback_verified','workflow_preserved',
                                              'all_files_verified','ancestry_verified'))
                and r['action_ids']==action_ids(report)
                and all(u.scheme=='https' for u in urls)
                and urls[0].netloc in ('drive.google.com','docs.google.com')
                and bool(re.fullmatch(r'/(?:file|document)/d/[A-Za-z0-9_-]+(?:/edit|/view)?',urls[0].path))
                and urls[1].netloc=='app.basicops.com' and urls[1].query.startswith('l=')
                and bool(urls[1].query[2:]))
    except (ValueError,KeyError,TypeError,AttributeError):
        return False
