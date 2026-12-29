"""Single-action adapter for an existing authorised interactive Google Ads operator.

No credential loader, scheduler or command-line write mode. The owning operator
supplies a verified decision, live authority check and already permitted client.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from ads_receipt import present, scope_for, valid_receipt, valid_rsa_change
from next_action import plan


def now():
    return datetime.now(timezone.utc)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def record(path, data):
    with path.open('x', encoding='utf8') as file:
        json.dump(data, file, sort_keys=True)
        file.flush()
        os.fsync(file.fileno())
    sync_dir(path.parent)


def sync_dir(folder):
    fd = os.open(str(folder), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def build(client, scope):
    """Only the listed delegated operations. Derive every resource from the verified IDs."""
    cid, campaign = scope['customer_id'], scope['campaign_id']
    change = scope['change']
    key, target = change['operation'], change['target']
    require(re.fullmatch('[0-9]{10}', cid) and re.fullmatch('[0-9]+', campaign), 'Invalid IDs')
    base = 'customers/' + cid + '/'
    if key == 'update_rsa_copy':
        require(valid_rsa_change(change), 'Unexpected RSA fields')
        model, method = 'Ad', 'mutate_ads'
        resource = base + 'ads/' + target
        op = client.get_type('AdOperation')
        op.update.resource_name = resource
        for field in ('headlines', 'descriptions'):
            if change['before'][field] == change['after'][field]:
                continue
            assets = getattr(op.update.responsive_search_ad, field)
            for text in change['after'][field]:
                asset = client.get_type('AdTextAsset')
                asset.text = text
                assets.append(asset)
            op.update_mask.paths.append('responsive_search_ad.' + field)
    elif key == 'pause_ad_group':
        require(re.fullmatch('[0-9]+', target), 'Invalid group')
        model, method = 'AdGroup', 'mutate_ad_groups'
        resource = base + 'adGroups/' + target
        op = client.get_type('AdGroupOperation')
        op.update.resource_name = resource
        op.update.status = client.enums.AdGroupStatusEnum.PAUSED
        op.update_mask.paths.append('status')
    elif key == 'pause_keyword':
        require(re.fullmatch('[0-9]+~[0-9]+', target), 'Invalid group and keyword')
        model, method = 'AdGroupCriterion', 'mutate_ad_group_criteria'
        resource = base + 'adGroupCriteria/' + target
        op = client.get_type('AdGroupCriterionOperation')
        op.update.resource_name = resource
        op.update.status = client.enums.AdGroupCriterionStatusEnum.PAUSED
        op.update_mask.paths.append('status')
    else:
        require(key == 'add_exact_negative' and target == campaign, 'Unsupported operation')
        model, method = 'CampaignCriterion', 'mutate_campaign_criteria'
        resource = base + 'campaignCriteria/' + campaign + '~'
        op = client.get_type('CampaignCriterionOperation')
        op.create.campaign = base + 'campaigns/' + campaign
        op.create.negative = True
        op.create.keyword.text = change['term']
        op.create.keyword.match_type = client.enums.KeywordMatchTypeEnum.EXACT
    return getattr(client.get_service(model + 'Service'), method), op, resource


def inspect_live(client, scope, resource):
    """Read the actual target, campaign and protected settings, independent of mutate."""
    cid, campaign = scope['customer_id'], scope['campaign_id']
    change = scope['change']
    service = client.get_service('GoogleAdsService')

    def search(fields, table, where=''):
        query = ('SELECT ' + fields + ' FROM ' + table +
                 ' WHERE campaign.id = ' + campaign + where)
        return list(service.search(customer_id=cid, query=query, timeout=30))

    match, = search('customer.id, customer.time_zone, campaign.status, campaign.campaign_budget, '
                    'campaign_budget.amount_micros, campaign.bidding_strategy_type', 'campaign')
    require(str(match.customer.id) == cid and match.campaign.status.name == 'ENABLED',
            'Wrong account or inactive campaign')
    settings = [match.customer.time_zone, match.campaign.campaign_budget,
                match.campaign_budget.amount_micros, match.campaign.bidding_strategy_type.name]
    if change['operation'] == 'update_rsa_copy':
        # AdService edits the underlying ad. Refuse an ad reused by another group.
        query = ('SELECT campaign.id, ad_group.id, ad_group.status, ad_group_ad.status, '
                 'ad_group_ad.ad.type, ad_group_ad.ad.resource_name, ad_group_ad.ad.final_urls, '
                 'ad_group_ad.ad.final_mobile_urls, ad_group_ad.ad.tracking_url_template, '
                 'ad_group_ad.ad.final_url_suffix, ad_group_ad.ad.responsive_search_ad.path1, '
                 'ad_group_ad.ad.responsive_search_ad.path2, ad_group_ad.ad.responsive_search_ad.headlines, '
                 'ad_group_ad.ad.responsive_search_ad.descriptions FROM ad_group_ad '
                 "WHERE ad_group_ad.status != 'REMOVED' AND ad_group_ad.ad.id = " + change['target'])
        row, = service.search(customer_id=cid, query=query, timeout=30)
        ad = row.ad_group_ad.ad
        require(str(row.campaign.id) == campaign and str(row.ad_group.id) == change['group_id']
                and row.ad_group.status.name == 'ENABLED' and row.ad_group_ad.status.name == 'ENABLED'
                and ad.type_.name == 'RESPONSIVE_SEARCH_AD' and ad.resource_name == resource,
                'Unexpected ad, group or status')
        rsa = ad.responsive_search_ad
        settings.extend([list(ad.final_urls), list(ad.final_mobile_urls), ad.tracking_url_template,
                         ad.final_url_suffix, rsa.path1, rsa.path2])
        observed = {}
        for field in ('headlines', 'descriptions'):
            assets = getattr(rsa, field)
            require(all(asset.pinned_field.name == 'UNSPECIFIED' for asset in assets),
                    'Pinned assets require separate review')
            observed[field] = [asset.text for asset in assets]
        return observed, ad.resource_name, settings
    if change['operation'] == 'add_exact_negative':
        rows = search('campaign_criterion.resource_name, campaign_criterion.keyword.text, '
                      'campaign_criterion.keyword.match_type', 'campaign_criterion',
                      " AND campaign_criterion.type = 'KEYWORD' AND campaign_criterion.negative = TRUE"
                      " AND campaign_criterion.status != 'REMOVED'")
        matches = [r.campaign_criterion for r in rows
                   if r.campaign_criterion.keyword.text.casefold() == change['term'].casefold()]
        if not matches:
            return 'ABSENT', resource, settings
        item, = matches
        require(item.keyword.text == change['term'] and item.keyword.match_type.name == 'EXACT',
                'Conflicting negative')
        return 'PRESENT', item.resource_name, settings
    group = change['operation'] == 'pause_ad_group'
    table = 'ad_group' if group else 'ad_group_criterion'
    extra = '' if group else ', ad_group_criterion.type, ad_group_criterion.negative, ad_group.status'
    row, = search(table + '.resource_name, ' + table + '.status' + extra, table,
                  " AND " + table + ".resource_name = '" + resource + "'")
    item = getattr(row, table)
    if not group:
        require(item.type_.name == 'KEYWORD' and not item.negative and row.ad_group.status.name == 'ENABLED',
                'Expected a positive keyword in an active group')
    return item.status.name, item.resource_name, settings


def execute(job, *, client, journal, confirm):
    """Return a QA candidate. Never complete an action from the mutation response."""
    job = deepcopy(job)
    choice = plan(job)
    require(choice['next_step'] == 'verify_operator_and_submit', 'No executable action or pending reconciliation')
    row = next(r for r in job['actions'] if r['id'] == choice['next_id'])
    require(row.get('authority') == 'persistent_work' and job.get('intent') == 'implement'
            and row.get('channel', job.get('channel')) == 'google_ads_api' and callable(confirm),
            'Requires the authorised interactive implementation route')
    scope = scope_for(job, row)
    change = scope['change']
    cid = scope['customer_id']
    identity = [cid, scope['campaign_id'], change['operation'], change['target'],
                change.get('term', '').casefold()]
    if change['operation'] == 'update_rsa_copy':
        identity.append(change['after'])
    root = Path(journal)
    require(root.is_absolute() and root.is_dir(), 'Missing private operator journal')
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    folder = root / key
    require(not folder.exists(), 'Reconcile the recorded attempt first')
    mutate, op, expected = build(client, scope)
    request = dict(customer_id=cid, operations=[op], partial_failure=False, validate_only=True)
    require(confirm() == job, 'No matching current operator authority')
    mutate(request=request, retry=None, timeout=30)
    before, target, settings = inspect_live(client, scope, expected)
    if change['operation'] == 'update_rsa_copy':
        proof = job['delegation']['items'][row['id']]
        require(settings[4:] == proof['protected_ad'], 'Destination or tracking drift')
    require(before == change['before'] and target == expected, 'Drift or pre-existing result')
    require(settings[0] == job['time_zone'] and
            now().astimezone(ZoneInfo(settings[0])).date().isoformat() == job['account_today'],
            'Refresh local date and evidence')
    require(confirm() == job, 'Stop, changed evidence or lost authority')
    folder.mkdir(mode=0o700)
    sync_dir(root)
    sent = now().isoformat()
    record(folder / 'attempt.json', dict(scope=scope, submitted_at=sent, protected=settings))
    # From here any interruption, including a lost response, is reconciliation only.
    try:
        response = mutate(request=dict(request, validate_only=False), retry=None, timeout=30)
        result, = response.results
        resource = result.resource_name
        write = folder / 'response.json'
        record(write, dict(resource=resource, submitted_at=sent, scope=scope))
        require((resource == expected if not expected.endswith('~') else
                 re.fullmatch(re.escape(expected) + '[0-9]+', resource)), 'Unexpected receipt')
        after, actual, protected = inspect_live(client, scope, expected)
        read = folder / 'readback.json'
        checked = now().isoformat()
        record(read, dict(resource=actual, observed=after, protected=protected, at=checked))
        require(actual == resource and after == change['after'] and settings == protected,
                'Verify outcome and protected settings')
        return dict(scope=scope, resource=resource, channel='google_ads_api', status='accepted',
                    submitted_at=sent, write_ref=str(write),
                    readback=dict(ref=str(read), at=checked, source='google_ads_gaql',
                                  resource=actual, campaign_id=scope['campaign_id'],
                                  change=change, protected_unchanged=True))
    except Exception as exc:
        raise RuntimeError('Uncertain outcome. Reconcile without replay at ' + str(folder)) from exc


def accept(job, action_id, candidate, qa_ref):
    """Called only after independent delivery QA. Return a new register for persistence."""
    updated = deepcopy(job)
    row = next(r for r in updated['actions'] if r['id'] == action_id)
    require(row['execution_status'] != 'complete' and row['decision'] == 'approved',
            'Already completed or superseded decision')
    receipt = dict(candidate, qa='pass', qa_ref=qa_ref)
    require(present(qa_ref) and valid_receipt(scope_for(updated, row), receipt),
            'Incomplete evidence or wrong action')
    row.update(receipt=receipt, write_receipt=receipt['write_ref'], qa='pass', evidence=qa_ref,
               live_readback=receipt['readback']['ref'], verified_change=row['change'],
               execution_status='complete')
    if row['authority'] == 'persistent_work':
        updated['delegation']['items'][action_id]['unused'] = False
    require(action_id in plan(updated)['verified'], 'Reconcile decision and dependencies')
    return updated
