"""Bounded client-only historical context for the scheduled Ads reader (no network)."""
from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path
import re


def recent_change_evidence(vault, client, now=None, max_files=10, max_bytes=60000):
    root = Path(vault).resolve()
    prefix = Path(client['evidence_prefix'])
    if prefix.is_absolute() or '..' in prefix.parts or len(prefix.parts) < 2:
        raise ValueError('invalid client history scope')
    home = root / prefix
    if home.is_symlink() or not home.resolve().is_relative_to(root):
        raise ValueError('client history escapes vault')
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(days=100)
    existing = set(client.get('evidence_files', []))
    candidates, skipped = [], []
    for folder in ('project-management', 'Task Close-outs'):
        base = home / folder
        if not base.is_dir() or base.is_symlink():
            continue
        for path in base.rglob('*.md'):
            relative = path.relative_to(root).as_posix()
            if relative in existing:
                continue
            # Reject linked files and linked parent directories, including cross-client links.
            if any(p.is_symlink() for p in (path, *path.parents) if p != root):
                skipped.append({'path': relative, 'reason': 'linked_path'})
                continue
            if not path.resolve().is_relative_to(home.resolve()):
                continue
            # Only Ads-related filenames/directories; close-outs must mention Ads in their text.
            try:
                if path.stat().st_size > 120000:
                    skipped.append({'path': relative, 'reason': 'history_limit'})
                    continue
                data = path.read_bytes()
                text = data.decode('utf-8')
            except (OSError, UnicodeError):
                skipped.append({'path': relative, 'reason': 'unreadable'})
                continue
            if not re.search(r'google.?ads|adpulse|implementation.log|monthly.review', str(path.relative_to(home)) + '\n' + text[:3000], re.I):
                continue
            dates = re.findall(r'20\d{2}-\d{2}(?:-\d{2})?', path.name)
            try:
                stamp = datetime.fromisoformat(dates[-1] + ('-01' if len(dates[-1]) == 7 else '')).replace(tzinfo=timezone.utc) if dates else datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
            except (ValueError, OSError):
                skipped.append({'path': relative, 'reason': 'invalid_date'})
                continue
            if cutoff <= stamp <= now:
                if len(data) > 20000:
                    # Preserve the baseline and applied-change sections of long review packs.
                    chunks = re.split(r'(?m)(?=^#{1,6} )', text)
                    relevant = [c for c in chunks[1:] if re.search(
                        r'change|implementation|applied|commitment|outcome|test|decision|action',
                        c.split('\n', 1)[0], re.I)]
                    excerpt = chunks[0][:5000] + '\n' + '\n'.join(relevant)
                    text = '[Bounded excerpt; full-source SHA-256 supplied. Omitted sections are not evidence of no work.]\n' + excerpt.encode('utf-8')[:19000].decode('utf-8', errors='ignore')
                    skipped.append({'path': relative, 'reason': 'excerpted_long_record'})
                candidates.append((stamp, relative, data, text))
    evidence, used = [], 0
    for _, relative, data, text in sorted(candidates, key=lambda x: (x[0], x[1]), reverse=True):
        content_bytes = len(text.encode('utf-8'))
        if used + content_bytes > max_bytes or len(evidence) >= max_files:
            skipped.append({'path': relative, 'reason': 'history_limit'})
            continue
        evidence.append({'path': relative, 'sha256': hashlib.sha256(data).hexdigest(), 'content': text})
        used += content_bytes
    coverage = {'lookback_days': 100, 'included': [e['path'] for e in evidence], 'skipped': skipped,
                'limitation': 'Bounded registered-client Ads history; absence is not proof no changes occurred.'}
    evidence.append({'path': 'host:ads-history-coverage', 'sha256': hashlib.sha256(str(coverage).encode()).hexdigest(),
                     'content': __import__('json').dumps(coverage, ensure_ascii=False)})
    return evidence
