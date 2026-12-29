"""Check recorded Ads evidence. Only an independent operator can verify its sources."""
from datetime import datetime
import re


def present(value):
    return isinstance(value, str) and value.strip().lower() not in (
        '', '-', '?', 'none', 'null', 'unknown', 'missing', 'pending', 'n/a', 'tbd')


def scope_for(job, row):
    return dict({k: job[k] for k in ('parent_id', 'customer_id', 'campaign_id', 'session')},
                action_id=row['id'], approval_ref=row['approval_ref'], change=row['change'],
                channel=row.get('channel', job.get('channel')))


def valid_receipt(scope, receipt):
    try:
        if not all(present(scope[k]) for k in ('parent_id', 'customer_id', 'campaign_id',
                                               'session', 'action_id', 'approval_ref')):
            return False
        change = scope['change']
        if (not all(present(change[k]) for k in ('operation', 'target', 'before', 'after'))
                or change['before'] == change['after'] or scope != receipt['scope']):
            return False
        cid, campaign = scope['customer_id'], scope['campaign_id']
        if not re.fullmatch(r'[0-9]{10}', cid) or not re.fullmatch(r'[0-9]+', campaign):
            return False
        resource = receipt['resource']
        prefix = 'customers/' + cid + '/'
        if not re.fullmatch(re.escape(prefix) + r'[A-Za-z]+/[0-9]+(?:~[0-9]+)*', resource):
            return False
        target = change['target']
        op = change['operation']
        if op in ('pause_ad_group', 'pause_keyword') and (
                change['before'] != 'ENABLED' or change['after'] != 'PAUSED'):
            return False
        if op == 'add_exact_negative' and (target != campaign or change.get('match') != 'EXACT'
                or not present(change.get('term')) or change['before'] != 'ABSENT'
                or change['after'] != 'PRESENT'):
            return False
        if op == 'pause_ad_group' and resource != prefix + 'adGroups/' + target:
            return False
        if op == 'pause_keyword' and resource != prefix + 'adGroupCriteria/' + target:
            return False
        if op in ('add_exact_negative', 'exclude_url') and not resource.startswith(
                prefix + 'campaignCriteria/' + campaign + '~'):
            return False
        read = receipt['readback']
        refs = (receipt['write_ref'], read['ref'], receipt['qa_ref'])
        sent, checked = (datetime.fromisoformat(t.replace('Z', '+00:00'))
                         for t in (receipt['submitted_at'], read['at']))
        return (all(map(present, refs)) and len(set(refs)) == 3
                and sent.tzinfo is not None and checked.tzinfo is not None and checked > sent
                and receipt['channel'] == scope['channel']
                and receipt['channel'] in ('google_ads_api', 'adpulse', 'ted_ui')
                and receipt['status'] == 'accepted' and receipt['qa'] == 'pass'
                and read['source'] in ('google_ads_gaql', 'google_ads_ui')
                and read['resource'] == resource and read['campaign_id'] == campaign
                and read['change'] == change and read['protected_unchanged'] is True)
    except (KeyError, ValueError, TypeError, AttributeError):
        return False
