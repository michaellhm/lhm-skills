"""Pure scope checks for a recorded Persistent Work decision. No API or grant creation."""
from datetime import date, timedelta
from decimal import Decimal

from ads_receipt import valid_rsa_change


def present(value):
    return isinstance(value, str) and value.strip().lower() not in (
        '', '-', 'none', 'unknown', 'pending', 'tbd', 'n/a')


def number(value):
    if type(value) not in (int, float, str):
        raise ValueError('Missing metric')
    n = Decimal(str(value))
    if not n.is_finite() or n < 0:
        raise ValueError('Invalid metric')
    return n


def history_ok(change, proof, job):
    """Compare matching worker and independent reads for the exact pause target."""
    today = date.fromisoformat(job['account_today'])
    if not present(job['time_zone']) or date.fromisoformat(proof['end']) >= today:
        return False
    history = proof['history']
    if not all(history[k] is True for k in ('tracking_healthy', 'lag_checked',
                                            'adequate_exposure', 'comparable')):
        return False
    worker, check = history['worker'], history['independent']
    if not (present(worker['ref']) and present(check['ref']) and worker['ref'] != check['ref']):
        return False
    for read in (worker, check):
        if (read['target'] != change['target'] or read['operation'] != change['operation']
                or any(read[k] != job[k] for k in ('customer_id', 'campaign_id', 'time_zone'))):
            return False
        for name, offset in [('recent', 0), ('previous', 90)]:
            window = read[name]
            if (window['start'] != (today - timedelta(days=offset + 90)).isoformat()
                    or window['end'] != (today - timedelta(days=offset + 1)).isoformat()
                    or window['complete'] is not True):
                return False
            for field in ('impressions', 'clicks', 'spend', 'conversions'):
                value = number(window[field])
                if value != number(check[name][field]):
                    return False
                if field in ('impressions', 'clicks') and value != value.to_integral_value():
                    return False
            if number(window['impressions']) == 0:
                return False
    recent, previous = check['recent'], check['previous']
    if (number(recent['conversions']) != 0 or number(recent['clicks']) == 0
            or number(recent['spend']) == 0):
        return False
    if number(previous['conversions']) > 0 and not present(history.get('decline_review')):
        return False
    if date.fromisoformat(proof['start']) >= date.fromisoformat(recent['start']):
        if number(recent['spend']) < number(proof['metrics'][change['target']]['spend']):
            return False
    return True


def performance(change, proof, strategy, job):
    """The agreed test can be per entity or per explicitly named cohort."""
    if set(change) != {'operation', 'target', 'before', 'after'}:
        return False
    if (change['before'], change['after']) != ('ENABLED', 'PAUSED'):
        return False
    start, end = (date.fromisoformat(proof[k]) for k in ('start', 'end'))
    if (not start <= end or type(strategy['days']) is not int or
            (end - start).days + 1 != strategy['days']):
        return False
    ids = strategy['entities']
    if not (isinstance(ids, list) and ids and all(map(present, ids))
            and len(set(ids)) == len(ids) and change['target'] in ids):
        return False
    values = proof['metrics']
    if not isinstance(values, dict) or set(values) != set(ids):
        return False
    target = values[change['target']]
    if number(target['conversions']) != 0 or number(target['spend']) <= 0:
        return False
    spend = sum(number(x['spend']) for x in values.values())
    conversions = sum(number(x['conversions']) for x in values.values())
    goal = number(strategy['max_cpa'])
    if goal <= 0 or proof['coverage_preserved'] is not True:
        return False
    protected = strategy['protected']
    if not isinstance(protected, list) or not all(map(present, protected)) or change['target'] in protected:
        return False
    # Preserve at least one serving alternative in this coverage set across the batch.
    serving = proof['serving']
    if not isinstance(serving, list) or not all(map(present, serving)) or change['target'] not in serving:
        return False
    planned = {a['change']['target'] for a in job['actions']
               if a.get('decision') == 'approved'
               and a.get('change', {}).get('operation') == change['operation']}
    if not set(serving).difference(planned):
        return False
    if not history_ok(change, proof, job):
        return False
    if conversions == 0:
        # Never treat an undefined CPA as a failure by itself.
        floor = number(strategy['zero_conversion_spend'])
        return floor > 0 and spend >= floor
    return spend > conversions * goal


def covered(job, row):
    """Match one trusted decision to its exact action. Caller verifies source and state."""
    try:
        policy = job['delegation']
        item = policy['items'][row['id']]
        change = row['change']
        op = change['operation']
        if row['authority'] != 'persistent_work' or row['mutation_scope'] != 'manual_execution':
            return False
        if (job['workflow'] != 'persistent_work' or job['mode'] != 'interactive_execution'
                or policy['issuer'] != 'michael' or policy['current'] is not True
                or policy['verified'] is not True or policy['stopped'] is not False):
            return False
        for field in ('parent_id', 'customer_id', 'session', 'campaign_id', 'strategy_ref'):
            if not present(job[field]) or policy[field] != job[field] or row.get(field, job[field]) != job[field]:
                return False
        if (not present(policy['source']) or not present(row['approval_ref'])
                or row['approval_ref'] != item['decision_ref'] or item['change'] != change
                or not present(change['target']) or not isinstance(policy['allowed'], list)
                or op not in policy['allowed']):
            return False
        for other in job['actions']:
            if other['id'] == row['id']:
                continue
            if other.get('approval_ref') == row['approval_ref'] or other.get('change') == change:
                return False
        if not all(present(item[k]) for k in ('evidence', 'rollback', 'review_trigger', 'reason')):
            return False
        if not all(item[k] is True for k in ('fresh', 'within_strategy', 'locks_checked',
                                             'no_conflict', 'protected_settings_unchanged')):
            return False
        if row['execution_status'] == 'complete':
            if not present(row.get('write_receipt')) or row['verified_change'] != change:
                return False
        elif item['before_verified'] is not True or item['unused'] is not True:
            return False
        if op in ('pause_ad_group', 'pause_keyword'):
            return performance(change, item, policy['thresholds'][op], job)
        if op == 'update_rsa_copy':
            if not valid_rsa_change(change) or not present(policy.get('copy_source')):
                return False
            if any(other['id'] != row['id'] and other.get('change', {}).get('target') == change['target']
                   for other in job['actions']):
                return False
            if not all(item[k] is True for k in ('existing_ad', 'unpinned', 'single_group',
                                                'unchanged_offer', 'no_new_claims', 'sources_agree',
                                                'editorial_pass', 'verified_destination')):
                return False
            if not all(present(item[k]) for k in ('worker_ref', 'independent_ref', 'source_fact')):
                return False
            protected = item['protected_ad']
            if (not isinstance(protected, list) or len(protected) != 6
                    or not all(isinstance(urls, list) and all(map(present, urls)) for urls in protected[:2])
                    or not protected[0] or not all(isinstance(t, str) for t in protected[2:])):
                return False
            if item['worker_ref'] == item['independent_ref']:
                return False
            if item['purpose'] == 'booking_cta':
                return item['capacity_confirmed'] is True and present(item['capacity_ref'])
            return item['purpose'] == 'correct_hours_or_availability' and item['removes_unsupported_claim'] is True
        if op == 'add_exact_negative':
            return (set(change) == {'operation', 'target', 'before', 'after', 'term', 'match'}
                    and change['target'] == job['campaign_id'] and present(change['term'])
                    and change['term'] == item['observed_query']
                    and change['match'] == 'EXACT' and change['before'] == 'ABSENT'
                    and change['after'] == 'PRESENT' and item['irrelevant'] is True
                    and item['positive_and_brand_safe'] is True and number(item['conversions']) == 0)
        return False
    except (KeyError, TypeError, AttributeError, ValueError, ArithmeticError):
        return False
