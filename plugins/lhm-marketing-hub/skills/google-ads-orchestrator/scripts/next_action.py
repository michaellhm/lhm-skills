"""Read a single account's reconciled action register. Never dispatch or authorise."""
import json
import sys

from delegation import covered
from ads_receipt import scope_for, valid_receipt


def text(value):
    return isinstance(value, str) and bool(value.strip())


def transition(job, rows, groups):
    """Name the next responsibility, without granting permission to carry it out."""
    if groups['reconcile']:
        return 'reconcile_without_retry'
    if groups['ready']:
        row = rows[groups['ready'][0]]
        if row['mutation_scope'] in ('read_only', 'prepare_only'):
            return 'finish_preparation'
        if job.get('intent') != 'implement' or job.get('mode') != 'interactive_execution':
            return 'needs_authorised_executor'
        channel = row.get('channel', job.get('channel'))
        if channel in ('adpulse', 'ted_ui'):
            return 'verify_channel_and_submit'
        if channel == 'google_ads_api' and row.get('authority') == 'persistent_work':
            return 'verify_operator_and_submit'
        return 'needs_authorised_executor'
    if job.get('intent') == 'implement':
        live = {k for k, r in rows.items() if r['mutation_scope'] in
                ('manual_execution', 'consequential_approval')}
        if not live:
            return 'missing_implementation_plan'
        if not live.issubset(groups['verified']):
            return 'report_unfinished'
    return 'review_outcomes'


def plan(register):
    if not isinstance(register, dict) or not all(text(register.get(k)) for k in
                                                  ('parent_id', 'customer_id', 'session')):
        raise ValueError('Verify parent, customer and session')
    actions = register.get('actions')
    if not isinstance(actions, list) or not actions:
        raise ValueError('Reconcile actions first')
    rows = {}
    for row in actions:
        if not isinstance(row, dict) or not text(row.get('id')) or row['id'] in rows:
            raise ValueError('Missing or duplicate ID')
        for field in ('parent_id', 'customer_id', 'session'):
            if row.get(field, register[field]) != register[field]:
                raise ValueError('Conflicting job')
        rows[row['id']] = row

    groups = {key: [] for key in ('verified', 'decisions', 'held', 'dependent',
                                  'ready', 'reconcile', 'parked')}
    for key, row in rows.items():
        state = row.get('execution_status')
        decision = row.get('decision')
        scope = row.get('mutation_scope')
        deps = row.get('dependencies')
        if (not isinstance(deps, list) or key in deps
                or any(not text(d) or d not in rows for d in deps)):
            raise ValueError('Invalid dependency')
        if scope not in ('read_only', 'prepare_only', 'manual_execution', 'consequential_approval'):
            raise ValueError('Unknown scope')
        if decision not in ('pending', 'approved', 'modified', 'deferred', 'rejected'):
            raise ValueError('Unknown decision')
        live = scope in ('manual_execution', 'consequential_approval')
        authorised = (row.get('authority') == 'michael' and text(row.get('approval_ref')))
        if row.get('authority') == 'persistent_work':
            if not live:
                raise ValueError('Delegated edits require live scope')
            authorised = covered(register, row)
        if state in ('running', 'uncertain', 'qa') or (
                live and state != 'complete' and any(row.get(field) for field in
                                                     ('attempt_ref', 'write_receipt', 'receipt'))):
            bucket = 'reconcile'
        elif state == 'complete':
            verified = (decision == 'approved' and row.get('qa') == 'pass'
                        and text(row.get('evidence')))
            if live:
                verified = (verified and text(row.get('live_readback'))
                            and authorised and text(row.get('write_receipt'))
                            and isinstance(row.get('change'), dict)
                            and text(register.get('campaign_id'))
                            and valid_receipt(scope_for(register, row), row.get('receipt'))
                            and row['receipt']['qa_ref'] == row['evidence']
                            and row['receipt']['write_ref'] == row['write_receipt']
                            and row['receipt']['readback']['ref'] == row['live_readback'])
            bucket = 'verified' if verified else 'held'
        elif state not in ('not_started', 'waiting_approval', 'blocked', 'waiting_manual_execution'):
            raise ValueError('Unknown execution status')
        elif decision in ('deferred', 'rejected'):
            bucket = 'parked'
        elif state in ('blocked', 'waiting_manual_execution'):
            bucket = 'held'
        elif (decision != 'approved' or state == 'waiting_approval'
              or (live and not authorised)):
            bucket = 'decisions'
        elif row.get('eligible') is not True:
            bucket = 'held'
        else:
            bucket = 'ready'
        groups[bucket].append(key)

    verified = set()
    while True:
        previous = len(verified)
        for key in groups['verified']:
            if verified.issuperset(rows[key]['dependencies']):
                verified.add(key)
        if len(verified) == previous:
            break
    for key in list(groups['verified']):
        if key not in verified:
            groups['verified'].remove(key)
            groups['held'].append(key)
    for key in list(groups['ready']):
        if not verified.issuperset(rows[key]['dependencies']):
            groups['ready'].remove(key)
            groups['dependent'].append(key)
    # Never dispatch across an unresolved run or ambiguous write.
    pending = groups['reconcile'] or groups['ready']
    mode = 'reconcile' if groups['reconcile'] else 'check_next' if pending else 'handoff'
    step = transition(register, rows, groups)
    return dict(groups, mode=mode, next_id=pending[0] if pending else None,
                next_step=step,
                all_verified=(len(verified) == len(rows)
                              and step == 'review_outcomes'))


if __name__ == '__main__':
    try:
        print(json.dumps(plan(json.load(sys.stdin))))
    except (TypeError, ValueError):
        print(json.dumps({'mode': 'reconcile', 'next_id': None, 'all_verified': False}))
        sys.exit(2)
