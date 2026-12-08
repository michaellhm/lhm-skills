#!/usr/bin/env python3
"""Validate and export an analyst-reviewed migration plan. Offline; never deploys."""
import argparse
import csv
import datetime
import io
import json
import math
from pathlib import Path
from urllib.parse import urlsplit


class PlanError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise PlanError(message)


def origin(url):
    require(isinstance(url, str) and not any(c.isspace() for c in url), 'URL must be a string without whitespace')
    p = urlsplit(url)
    require(p.scheme in {'http', 'https'} and p.hostname and not p.username and not p.password,
            'Expected absolute HTTP(S) URL without credentials: ' + url)
    require(not p.fragment, 'Fragments are not server redirect sources/destinations: ' + url)
    return p.scheme + '://' + p.netloc


def validate(plan):
    require(plan.get('schema_version') == 1, 'schema_version must be 1')
    for key in ['source_origin', 'target_origin']:
        require(origin(plan.get(key)) == plan[key].rstrip('/'), key + ' must contain only an origin')
    require(bool(plan.get('scope')), 'Describe inventory scope')
    evidence = plan.get('evidence')
    require(isinstance(evidence, list) and evidence, 'Provide an evidence register, including access failures')
    ids = set()
    for e in evidence:
        require(all(e.get(k) for k in ['id', 'source', 'retrieved_at']), 'Evidence needs id/source/retrieved_at')
        require(e['id'] not in ids, 'Duplicate evidence ID: ' + e['id'])
        ids.add(e['id'])
    periods = plan.get('periods', {})
    require(isinstance(periods, dict), 'periods must be an object')
    for name, period in periods.items():
        require(all(period.get(k) for k in ['start', 'end', 'country', 'type', 'data_state', 'timezone', 'property']),
                'Period metadata incomplete: ' + name)
        start, end = datetime.date.fromisoformat(period['start']), datetime.date.fromisoformat(period['end'])
        require(start <= end, 'Reversed period dates: ' + name)
    rows = plan.get('urls')
    require(isinstance(rows, list) and rows, 'urls must be a non-empty list')
    by_url = {}
    for r in rows:
        require(isinstance(r, dict), 'Every URL row must be an object')
        for key in ['source_url', 'source_kind', 'title', 'topic', 'useful_content', 'action',
                    'destination_readiness', 'rationale', 'priority', 'clinical_review', 'image_rights']:
            require(isinstance(r.get(key), str) and r[key].strip(), 'Missing text field: ' + key)
        url = r['source_url']
        require(origin(url) == plan['source_origin'].rstrip('/'), 'Source origin mismatch: ' + url)
        require(url not in by_url, 'Duplicate source URL: ' + url)
        by_url[url] = r
        require(r['source_kind'] in {'current_post', 'historical_alias'}, 'Unknown source_kind: ' + url)
        require(r['action'] in {'keep', 'update', 'combine', 'retire'}, 'Unknown action: ' + url)
        require(r['priority'] in {'P1', 'P2', 'P3'}, 'Unknown priority: ' + url)
        require(isinstance(r.get('evidence_refs'), list) and r['evidence_refs'], 'URL needs evidence references: ' + url)
        require(set(r['evidence_refs']) <= ids, 'Unknown evidence reference: ' + url)
        require(isinstance(r.get('uncertainties'), list), 'uncertainties must be a list: ' + url)
        dest = r.get('destination')
        if r['action'] == 'retire':
            require(dest is None, 'Retire has no equivalent destination; do not invent one: ' + url)
            require(r['destination_readiness'] == 'not_applicable', 'Retire readiness must be not_applicable')
        else:
            require(origin(dest) == plan['target_origin'].rstrip('/'), 'Target origin mismatch: ' + str(dest))
            require(r['destination_readiness'] in {'built', 'placeholder', 'not_built', 'unknown'}, 'Unknown destination readiness')
            require(r['action'] != 'combine' or dest != url, 'Combine cannot redirect to itself: ' + url)
        for group, metric in r.get('gsc', {}).items():
            require(group in periods, 'Undeclared metric period: ' + group)
            require(metric.get('status') in {'returned_row', 'no_returned_row', 'unavailable'}, 'Missing metric status')
            if metric['status'] == 'returned_row':
                for k in ['clicks', 'impressions']:
                    v = metric.get(k)
                    require(type(v) is int and v >= 0, 'Returned rows need non-negative integer ' + k)
                require(metric['clicks'] <= metric['impressions'], 'Clicks exceed impressions')
                for k in ['ctr', 'position']:
                    v = metric.get(k)
                    require(v is None or (type(v) in {int, float} and math.isfinite(v) and v >= 0), 'Invalid metric ' + k)
                require(metric.get('ctr') is None or metric['ctr'] <= 1, 'CTR must be a fraction')
            else:
                require(all(metric.get(k) is None for k in ['clicks', 'impressions', 'ctr', 'position']),
                        'Absent/unavailable data cannot carry numeric metrics')
        for image in r.get('images', []):
            origin(image.get('url'))
            require(image.get('role') and image.get('rights_status'), 'Image needs role and rights status')
            require(set(image.get('evidence_refs', [])) <= ids, 'Unknown image evidence reference')
    for r in rows:
        dest = r.get('destination')
        if dest and dest != r['source_url'] and dest in by_url:
            target = by_url[dest]
            require(target['action'] != 'retire' and target.get('destination') == dest,
                    'Redirect chain/cycle or retired target: ' + r['source_url'] + ' -> ' + dest)
    return rows


def cell(value):
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    text = str(value)
    # Prevent arbitrary copied text from becoming spreadsheet formulas.
    return "'" + text if text.lstrip().startswith(('=', '+', '-', '@')) else text


def csv_text(rows, columns):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    for r in rows:
        writer.writerow({k: cell(r.get(k)) for k in columns})
    return stream.getvalue()


def disposition(r):
    action, dest = r['action'], r.get('destination')
    response = '404_or_410_pending_review' if action == 'retire' else '200' if dest == r['source_url'] else '301'
    blockers = ['Decision and implementation approval required']
    if response == '301':
        blockers.append('Equivalent target content and redirect QA required')
        if r['destination_readiness'] != 'built':
            blockers.append('Destination unfinished or unverified: ' + r['destination_readiness'])
    if action == 'retire':
        blockers.append('Review backlink loss and choose 404 or 410')
    return {'source_url': r['source_url'], 'destination': dest, 'action': action,
            'proposed_http_status': response, 'destination_readiness': r['destination_readiness'],
            'approved_for_implementation': 'NO', 'deployment_blockers': blockers,
            'priority': r['priority'], 'rationale': r['rationale'], 'evidence_refs': r['evidence_refs'],
            'uncertainties': r['uncertainties']}


def md(value):
    return str(value if value is not None else 'None proposed').replace('|', '\\|').replace('\n', ' ').replace('\r', ' ')


def export(plan, output):
    rows = validate(plan)
    dispositions = [disposition(r) for r in rows]
    images = [dict(image, source_url=r['source_url']) for r in rows for image in r.get('images', [])]
    clinical = [{k: r[k] for k in ['source_url', 'clinical_review', 'image_rights', 'priority']} for r in rows]
    columns = list(dict.fromkeys(k for r in rows for k in r))
    table = ['# Proposed blog migration decisions', '', 'DRAFT: planning only. Every implementation approval is NO.',
             'Scope: ' + md(plan['scope']), '',
             '| Source URL | Action | Destination | Readiness | Proposed HTTP | Priority | Evidence | Rationale | Uncertainties |',
             '|---|---|---|---|---|---|---|---|---|']
    for r in dispositions:
        table.append('| ' + ' | '.join(md(r[k]) for k in ['source_url', 'action', 'destination', 'destination_readiness',
                     'proposed_http_status', 'priority', 'evidence_refs', 'rationale', 'uncertainties']) + ' |')
    artefacts = {
        'migration-inventory.json': json.dumps(plan, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
        'migration-inventory.csv': csv_text(rows, columns),
        'proposed-url-dispositions-DRAFT.csv': csv_text(dispositions, list(dispositions[0])),
        'proposed-301-redirects-DRAFT.csv': csv_text([r for r in dispositions if r['proposed_http_status'] == '301'], list(dispositions[0])),
        'image-rights-manifest.csv': csv_text(images, ['source_url', 'url', 'role', 'rights_status', 'evidence_refs']),
        'clinical-review-register.csv': csv_text(clinical, list(clinical[0])),
        'url-by-url-migration-table.md': '\n'.join(table) + '\n',
    }
    output = Path(output)
    require(not any((output / name).exists() for name in artefacts), 'Generated files already exist; use a new run directory')
    output.mkdir(parents=True, exist_ok=True)
    for name, text in artefacts.items():
        (output / name).write_text(text, encoding='utf-8')
    return {'urls': len(rows), 'proposed_301s': sum(r['proposed_http_status'] == '301' for r in dispositions),
            'implementation_approved': False, 'files': sorted(artefacts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(export(json.loads(args.input.read_text()), args.output), indent=2))
    except (PlanError, ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, 'Plan export failed: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
