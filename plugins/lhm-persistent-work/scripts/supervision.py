"""Check reported execution receipts. Only Workshop may record a release."""
from datetime import date
import hashlib
import json
from pathlib import Path

from ads_receipt import valid_receipt

KINDS = ('check', 'private', 'live')
RECEIPTS = ('revision', 'report', 'qa', 'review', 'note', 'fyi')


def text(value):
    return isinstance(value, str) and value.strip().lower() not in (
        '', '-', '?', 'none', 'null', 'unknown', 'missing', 'pending', 'n/a', 'tbd')


def require(condition):
    if not condition:
        raise ValueError('Reconcile the dated scope, identities and report format')


def audit(row, parent, dated):
    required = row['required']
    require(isinstance(required, dict) and required and all(
        text(key) and kind in KINDS for key, kind in required.items()))
    results = row.get('results', {})
    require(isinstance(results, dict) and results.keys() <= required.keys())
    live = {step for step, kind in required.items() if kind == 'live'}
    ads = row.get('ads_scope', {})
    require(isinstance(ads, dict))
    # Keep old, already issued release digests readable. New live work declares its service.
    if dated >= '2026-12-30' and live and row.get('service') not in ('google_ads', 'other'):
        return ['service']
    if row.get('service') == 'google_ads' or 'ads_scope' in row:
        if row.get('intent') not in ('review', 'implement') or bool(live) != (row['intent'] == 'implement'):
            return ['reconcile implementation intent']
        if set(ads) != live or row.get('service') != 'google_ads':
            return ['ads scope']
    missing = []
    writes = set()
    for step, kind in required.items():
        result = results.get(step)
        if not (isinstance(result, dict) and result.get('kind') == kind
                and text(result.get('proof'))):
            missing.append('step/' + step)
        elif step in ads:
            scope, receipt = ads[step], result.get('receipt')
            if (not valid_receipt(scope, receipt) or scope['parent_id'] != parent
                    or scope['action_id'] != step or receipt['write_ref'] in writes):
                missing.append('receipt/' + step)
            else:
                writes.add(receipt['write_ref'])
    missing.extend(key for key in RECEIPTS if not text(row.get(key)))
    gaps = row.get('gaps')
    if gaps is None:
        missing.append('gaps declaration')
    else:
        require(isinstance(gaps, list) and all(map(text, gaps)))
        missing.extend('gap/' + gap for gap in gaps)
    return missing


def check(data, today, thread, release=None):
    """Match a Workshop decision to the completed prefix, including its scope."""
    require(date.fromisoformat(today).isoformat() == today and text(thread))
    require(data['date'] == today and data['thread'] == thread)
    order, tasks = data['order'], data['tasks']
    require(isinstance(order, list) and order and all(map(text, order))
            and isinstance(tasks, dict) and len(set(order)) == len(order)
            and set(order) == set(tasks))
    missing = {key: audit(tasks[key], key, today) for key in order}
    current = next((key for key in order if missing[key]), None)
    prefix = order[:order.index(current)] if current else order
    result = dict(total=len(order), complete=sum(not issues for issues in missing.values()),
                  task=current, missing=missing)
    if prefix:
        context = [today, thread, [(key, tasks[key]['required']) for key in order],
                   [tasks[key] for key in prefix]]
        if any('service' in tasks[k] or 'ads_scope' in tasks[k] for k in order):
            context.append([(k, tasks[k].get('service'), tasks[k].get('intent'), tasks[k].get('ads_scope')) for k in order])
        digest = hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()
        candidate = dict(date=today, thread=thread, through=prefix[-1],
                         next=current, digest=digest)
        if release != candidate:
            return dict(result, action='await_workshop', candidate=candidate)
    if not current:
        return dict(result, action='closed')
    # Eligibility only selects a job. It is never a new dispatch instruction.
    started = any(key in tasks[current] for key in (*RECEIPTS, 'results', 'gaps'))
    return dict(result, action='reconcile_existing' if started else 'eligible')


def unique(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def from_files(today, thread, path):
    source = Path(path)
    require(source.name == 'PW-' + today + '.json')
    receipt = source.with_suffix('.release.json')

    def load(file):
        return json.loads(file.read_text(encoding='utf-8'), object_pairs_hook=unique)

    return check(load(source), today, thread, load(receipt) if receipt.exists() else None)
