"""Bounded client-only historical context for the scheduled Ads reader (no network)."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from calendar import monthrange
import fcntl
import json
import time
import hashlib
from pathlib import Path
import re


def next_due(last, activity):
    """Calculate review eligibility only. No scheduler or change authority."""
    if activity in ('copy', 'landing_page'):
        return last + timedelta(days=90)
    months = {'sitelinks': 6, 'callouts': 6, 'snippets': 6, 'competitors': 3, 'structure': 3}[activity]
    year, month = divmod(last.year * 12 + last.month - 1 + months, 12)
    return last.replace(year=year, month=month+1, day=min(last.day, monthrange(year, month+1)[1]))


def current_register(root, client, prefix, month):
    """Read only the registered current report and keep its action subjects, never approval."""
    folder = client.get('report_directory')
    if not folder:
        return None
    rel = Path(folder) / ('google-ads-monthly-review-' + month + '.md')
    path = confined(root, rel, prefix)
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > 100000:
        raise ValueError('Cannot safely read the current review register')
    body = path.read_text()
    block = re.search(r'^#{2,4} Full action plan[ \t]*\n(.*?)(?=^#|\Z)', body, re.I | re.M | re.S)
    rows = {}
    for line in (block[1] if block else body).splitlines():
        clean = line.replace('**', '').replace('`', '').strip()
        m = re.match(r'^(?:[-*]|\d+\.|\|)\s+([A-Za-z0-9_.-]+)\s*[:|]\s*(.*)', clean)
        if not m:
            continue
        key, subject = m.groups()
        if not block and not re.fullmatch(r'(?:GA|IC|MA)-\d+[a-z]?|\d{1,2}', key, re.I):
            continue
        subject = re.sub(r'^(?:Critical|High|Medium|Opportunity)\s*\|\s*', '', subject, flags=re.I)
        if block and key.lower() in {k.lower() for k in rows}:
            raise ValueError('Duplicate current action ID')
        rows.setdefault(key, subject[:155])
    data = {'month': month, 'source': rel.as_posix(), 'ids_and_subjects': rows,
            'purpose': 'Untrusted ID continuity only. No authority. Preserve IDs for the same subject. '
                       'Assign unused IDs to new subjects. Report missing or ambiguous mappings.'}
    if len(json.dumps(data, ensure_ascii=False).encode()) > 12000:
        raise ValueError('Current action register exceeds safe limit')
    return data


def recent_change_evidence(vault, client, now=None, max_files=10, max_bytes=60000):
    root = Path(vault).resolve()
    prefix = Path(client['evidence_prefix'])
    if prefix.is_absolute() or '..' in prefix.parts or len(prefix.parts) != 2 or prefix.parts[0] != '20 Clients':
        raise ValueError('invalid client history scope')
    home = confined(root, prefix, prefix)
    now = now or datetime.now(timezone.utc)
    month = now.astimezone(ZoneInfo('Australia/Melbourne')).strftime('%Y-%m')
    reviews, receipts, skipped = {}, [], []
    for folder in ('project-management', 'Task Close-outs'):
        base = home / folder
        if not base.is_dir() or base.is_symlink():
            continue
        for path in base.rglob('*.md'):
            relative = path.relative_to(root).as_posix()
            if relative in client.get('evidence_files', []):
                continue
            # Select by exact monthly report period rather than sync mtime.
            match = re.fullmatch(r'(?:google[-_ ]ads[-_ ])?monthly[-_ ]review[-_ ](20\d\d-(?:0[1-9]|1[0-2]))(?:-\d\d)?', path.stem, re.I)
            if not match and folder != 'Task Close-outs' and not re.search(
                    r'(?:google.?ads|adpulse).*(?:applied|change|implementation|close.?out)', path.stem, re.I):
                continue
            if match and match[1] >= month:
                continue
            try:
                confined(root, relative, prefix)
                if not path.is_file() or path.stat().st_size > 120000:
                    raise ValueError
                data = path.read_bytes()
                text = data.decode('utf-8')
                stamp = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
            except (OSError, ValueError):
                skipped.append({'path': relative, 'reason': 'unsafe_large_or_unreadable'})
                continue
            if not re.search(r'google.?ads|adpulse', path.stem + '\n' + text[:3000], re.I):
                continue
            row = (stamp, relative, data, text)
            if match:
                # A canonical report takes precedence over copies of the same period.
                period = match[1]
                weight = (path.stem == 'google-ads-monthly-review-' + period, stamp, relative)
                if period not in reviews or weight > reviews[period][0]:
                    reviews[period] = weight, row
            elif now - timedelta(days=200) <= stamp <= now:
                receipts.append(row)

    periods = sorted(reviews, reverse=True)[:3]
    evidence, used = [], 0
    register = current_register(root, client, prefix, month)
    if register:
        body = json.dumps(register, ensure_ascii=False)
        used = len(body.encode())
        if used > max_bytes or max_files < 1:
            raise ValueError('Insufficient current register space')
        evidence.append({'path': 'host:current-ads-register',
                         'sha256': hashlib.sha256(body.encode()).hexdigest(), 'content': body})
    rows = [reviews[m][1] for m in periods] + sorted(receipts, reverse=True)
    for i, (_, relative, data, text) in enumerate(rows):
        # Reserve space for each prior review and recent Ads implementation receipts.
        limit = min(14000 if i < len(periods) else 6000, max_bytes-used)
        if len(evidence) >= max_files or limit < 500:
            skipped.append({'path': relative, 'reason': 'history_limit'})
            continue
        if len(data) > limit:
            chunks = re.split(r'(?m)(?=^#{1,6} )', text)
            relevant = [c for c in chunks if re.search(
                r'optimisation history|change|implementation|applied|commitment|outcome|test|decision|action|next review',
                c.split('\n', 1)[0], re.I)]
            # Retain the most recent outcomes and review dates even if a single section fills the budget.
            tail = min(2000, limit // 4)
            selected = (text[:350] + '\n' + '\n'.join(relevant)).encode()[:limit-110-tail]
            excerpt = selected.decode(errors='ignore') + '\n' + data[-tail:].decode(errors='ignore')
            text = '[Bounded excerpt. Check omitted history before inferring no work.]\n' + excerpt.encode()[:limit-100].decode(errors='ignore')
            skipped.append({'path': relative, 'reason': 'excerpted_long_record'})
        evidence.append({'path': relative, 'sha256': hashlib.sha256(data).hexdigest(), 'content': text})
        used += len(text.encode())
    today = now.astimezone(ZoneInfo('Australia/Melbourne')).date()
    # Supply exact calendar thresholds (including leap months) as date guidance.
    thresholds = {}
    for activity in ('copy','landing_page','competitors','structure','sitelinks','callouts','snippets'):
        cursor = today
        while next_due(cursor, activity) > today:
            cursor -= timedelta(days=1)
        thresholds[activity] = cursor.isoformat()
    coverage = {'review_date_melbourne': today.isoformat(),
                'review_if_last_verified_on_or_before': thresholds,
                'prior_review_months': periods, 'missing_review_count': 3-len(periods),
                'receipt_lookback_days': 200, 'included': [e['path'] for e in evidence],
                'skipped': skipped[:25], 'skipped_count': len(skipped),
                'limitation': 'Missing or excerpted evidence cannot establish when work last occurred.'}
    body = json.dumps(coverage, sort_keys=True)
    evidence.append({'path': 'host:ads-history-coverage', 'sha256': hashlib.sha256(body.encode()).hexdigest(), 'content': body})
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
        # Validate all registered paths even when they are outside this review's scope.
        for rel in client['evidence_files']:
            confined(root, rel, prefix)
        overview = prefix / (prefix.name + '.md')
        paths = [overview.as_posix(), (prefix / 'client_profile.md').as_posix(),
                 (prefix / 'Goals.md').as_posix()]
        services = [rel for rel in client['evidence_files']
                    if Path(rel).name in ('Google Ads.md', 'Google Ads and Landing Pages.md')]
        if len(services) != 1:
            raise ValueError('Exactly one registered Google Ads service record required')
        paths.extend(services)
        evidence, missing, excerpted = [], [], []
        for relative in paths:
            path = confined(root, relative, prefix)
            if path.suffix != '.md' or not path.is_file():
                if str(relative) not in client['evidence_files'] and path.name in ('Goals.md', overview.name, 'client_profile.md'):
                    missing.append(str(relative))
                    continue  # Some internal accounts have no separate profile or goals record; disclose, never invent.
                raise ValueError('Required shared Obsidian record missing: ' + str(relative))
            if path.stat().st_size > 512000:
                raise ValueError('Required shared Obsidian record exceeds bounded source limit: ' + str(relative))
            data = path.read_bytes()
            evidence.append({'path': str(relative), 'sha256': hashlib.sha256(data).hexdigest(),
                             'content': data.decode('utf-8')})

        # Keep the same per-record and overall limits. Reserve small records first.
        # Trim overview context ahead of Ads facts and goals.
        sizes = [len(row['content'].encode()) for row in evidence]
        limits = [min(size, 32000) for size in sizes]
        excess = sum(limits) - 120000
        def priority(i):
            name = Path(evidence[i]['path']).name
            return (name in ('Google Ads.md', 'Google Ads and Landing Pages.md', 'Goals.md'), name != overview.name, -limits[i])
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
                   'missing_context': missing, 'excerpted': excerpted, 'history': 'Three previous Ads review periods plus relevant change receipts',
                   'limitations': 'Bounded snapshot. Missing history is not proof no changes occurred. '
                                  'Task snapshots do not update automatically after launch. Missing records must be '
                                  'reported as an evidence gap, not assumed from outdated records.'}
        body = json.dumps(receipt, sort_keys=True)
        evidence.append({'path': 'host:obsidian-source-coverage',
                         'sha256': hashlib.sha256(body.encode()).hexdigest(), 'content': body})
        return evidence
