"""Bounded client-only historical context for the scheduled Ads reader (no network)."""
from datetime import datetime, timedelta, timezone
import fcntl
import json
import time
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
                candidates.append((folder == 'Task Close-outs', stamp, relative, data, text))
    evidence, used = [], 0
    for _, _, relative, data, text in sorted(candidates, key=lambda x: (x[0], x[1], x[2]), reverse=True):
        content_bytes = len(text.encode('utf-8'))
        if used + content_bytes > max_bytes or len(evidence) >= max_files:
            skipped.append({'path': relative, 'reason': 'history_limit'})
            continue
        evidence.append({'path': relative, 'sha256': hashlib.sha256(data).hexdigest(), 'content': text})
        used += content_bytes
    coverage = {'lookback_days': 100, 'included': [e['path'] for e in evidence], 'skipped': skipped,
                'limitation': 'Bounded registered-client Ads history; absence is not proof no changes occurred.'}
    evidence.append({'path': 'host:ads-history-coverage', 'sha256': hashlib.sha256(json.dumps(coverage, sort_keys=True).encode()).hexdigest(),
                     'content': __import__('json').dumps(coverage, ensure_ascii=False)})
    return evidence


BRAIN = Path('/home/hermes/.hermes/profiles/lhm_brain')
REFRESHED_VAULT = BRAIN / 'vault-task-router'
REFRESH_STATUS = BRAIN.parent / 'lhm_chief_of_staff/task-router-knowledge-refresh.json'
REFRESH_LOCK = Path('/var/lib/lhm-task-router/knowledge-refresh.lock')


def confined(root, relative, prefix):
    path = Path(relative)
    if path.is_absolute() or '..' in path.parts or not path.is_relative_to(prefix):
        raise ValueError('Canonical evidence escapes registered client')
    target = root / path
    if any(p.is_symlink() for p in (target, *target.parents) if p != root and p.is_relative_to(root)):
        raise ValueError('Linked canonical evidence is not allowed')
    return target


def load_refreshed_evidence(client, vault=REFRESHED_VAULT, status_path=REFRESH_STATUS,
                            lock_path=REFRESH_LOCK, now=None, wait_seconds=0):
    """Same cache/lock as TED; never refresh, mutate, or fall back to the old vault."""
    vault, status_path, lock_path = Path(vault), Path(status_path), Path(lock_path)
    if vault.is_symlink():
        raise ValueError('Refreshed knowledge cache must not be linked')
    root = vault.resolve()
    prefix = Path(client['evidence_prefix'])
    if prefix.is_absolute() or '..' in prefix.parts or len(prefix.parts) != 2 or prefix.parts[0] != '20 Clients':
        raise ValueError('Exact registered client knowledge prefix required')
    # The existing refresh writer takes this lock exclusively. Never read half a sync.
    with lock_path.open('rb') as lock:
        deadline = time.monotonic() + min(wait_seconds, 30)
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise ValueError('Shared knowledge refresh in progress; retry this unlaunched request later')
                time.sleep(0.25)
        status = json.loads(status_path.read_text())
        observed = time.time() if now is None else now
        refreshed = status.get('completed_at', 0)
        if (status.get('status') != 'ready' or status.get('source') != 'lhm-knowledge:'
                or Path(status.get('cache', '')).resolve() != root or not 0 <= observed - refreshed <= 900):
            raise ValueError('Shared Obsidian cache unavailable or stale; no fallback to the legacy vault')
        paths = list(dict.fromkeys([*client['evidence_files'], (prefix / 'Goals.md').as_posix()]))
        # Match TED's overview/profile/goals/current-projects context where available.
        overview = prefix / (prefix.name + '.md')
        if confined(root, overview, prefix).is_file() and overview.as_posix() not in paths:
            paths.append(overview.as_posix())
        evidence, missing, excerpted = [], [], []
        for relative in paths:
            path = confined(root, relative, prefix)
            if path.suffix != '.md' or not path.is_file():
                if str(relative) not in client['evidence_files'] and path.name == 'Goals.md':
                    missing.append(str(relative))
                    continue  # Some internal accounts have no separate goals record; disclose, never invent.
                raise ValueError('Required shared Obsidian record missing: ' + str(relative))
            if path.stat().st_size > 512000:
                raise ValueError('Required shared Obsidian record exceeds bounded source limit: ' + str(relative))
            data = path.read_bytes()
            evidence.append({'path': str(relative), 'sha256': hashlib.sha256(data).hexdigest(),
                             'content': data.decode('utf-8')})

        # Keep the same per-record and overall limits. Reserve small records first.
        # Trim general project context ahead of Ads facts and goals.
        sizes = [len(row['content'].encode()) for row in evidence]
        limits = [min(size, 32000) for size in sizes]
        excess = sum(limits) - 120000
        def priority(i):
            name = Path(evidence[i]['path']).name
            return (name in ('Google Ads.md', 'Goals.md'), name != 'Current Projects.md', -limits[i])
        for i in sorted(range(len(limits)), key=priority):
            if excess <= 0:
                break
            trim = min(excess, max(0, limits[i] - 16000))
            limits[i] -= trim
            excess -= trim
        if excess > 0:
            raise ValueError('Canonical shared Obsidian pack exceeds 120KB')
        for row, size, limit in zip(evidence, sizes, limits):
            if size <= limit:
                continue
            data = row['content'].encode()
            head = limit // 4
            tail = limit - head - 1000
            row['content'] = (data[:head].decode('utf-8', errors='ignore') +
                              '\n[Bounded extract: middle omitted; not evidence of no work.]\n' +
                              data[-tail:].decode('utf-8', errors='ignore'))
            excerpted.append(row['path'])
        history_client = {**client, 'evidence_files': paths}
        evidence.extend(recent_change_evidence(root, history_client,
                        now=datetime.fromtimestamp(observed, timezone.utc)))
        receipt = {'source': 'lhm-knowledge:', 'knowledge_root': str(root),
                   'refreshed_at': refreshed, 'max_age_seconds': 900,
                   'canonical_files': [p for p in paths if p not in missing],
                   'missing_context': missing, 'excerpted': excerpted, 'history': 'Recent Ads records; latest task close-outs first',
                   'limitations': 'Bounded snapshot. Missing history is not proof no changes occurred. '
                                  'Task snapshots do not update automatically after launch. Missing goals must be '
                                  'reported as an evidence gap, not assumed from outdated records.'}
        body = json.dumps(receipt, sort_keys=True)
        evidence.append({'path': 'host:obsidian-source-coverage',
                         'sha256': hashlib.sha256(body.encode()).hexdigest(), 'content': body})
        return evidence
