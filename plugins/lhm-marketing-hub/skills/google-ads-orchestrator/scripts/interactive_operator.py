"""Interactive operator integration for one reviewed campaign exact negative.

No credential discovery or standing authority. The operator independently
reviews the original instruction and the completed Ted/Claude evidence before
binding one immutable decision to a specific Planned Work handoff.
"""
from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from xml.etree import ElementTree

from implementation import execute, require, sync_dir
from next_action import plan


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def read_threads(ids):
    """Read persisted turn content only. A separate reader cannot infer foreground status."""
    # Keep messages, tool results and client info private. Never print a transcript.
    with subprocess.Popen(['codex', 'app-server', '--listen', 'stdio://'],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True) as server:
        try:
            def call(n, method, params):
                server.stdin.write(json.dumps(dict(id=n, method=method, params=params)) + '\n')
                server.stdin.flush()
                for line in server.stdout:
                    response = json.loads(line)
                    if response.get('id') == n:
                        return response['result']
                raise RuntimeError('No authenticated thread read')
            call(1, 'initialize', dict(clientInfo=dict(name='pw_authority',
                                                       title='Planned Work', version='1.0.0')))
            return [call(i, 'thread/read', dict(threadId=key, includeTurns=True))['thread']
                    for i, key in enumerate(ids, 2)]
        finally:
            server.terminate()


def read_latest(source, keys):
    """Keep only the user message fingerprints and the first line for handoff matching."""
    threads = read_threads(keys)
    result = []
    for key, thread in zip(keys, threads):
        require(thread['id'] == key and thread['turns'], 'Thread not available')
        turn = thread['turns'][-1]
        texts = [part['text'].strip() for item in turn['items'] if item['type'] == 'userMessage'
                 for part in item['content'] if part['type'] == 'text']
        if key == keys[1]:
            # Only a native cross-thread handoff from the verified origin.
            item = turn['items'][0]
            require(not texts and item['type'] == 'functionCallOutput'
                    and item['namespace'] == 'codex_app' and item['name'] == 'send_message_to_thread',
                    'Missing native Planned Work handoff')
            packet = ElementTree.fromstring(item['output'])
            require(packet.tag == 'codex_delegation'
                    and [c.tag for c in packet] == ['source_thread_id', 'input']
                    and packet[0].text == keys[0] and not len(packet[1]),
                    'Wrong operator or handoff')
            texts = [packet[1].text]
        require(len(texts) == 1 and texts[0], 'Ambiguous or interrupted instruction')
        result.append([turn['id'], digest(texts[0].encode()), texts[0].splitlines()[0]])
    old, = [turn for turn in threads[0]['turns'] if turn['id'] == source]
    messages = [part['text'].strip() for item in old['items'] if item['type'] == 'userMessage'
                for part in item['content'] if part['type'] == 'text']
    return result, [digest(msg.encode()) for msg in messages]


def snapshot(source, keys):
    data = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--read', source,
                           *keys], capture_output=True, timeout=25, check=True)
    return json.loads(data.stdout)


def covers(keyword, term):
    """Conservative veto for existing exclusions, never a positive eligibility test."""
    words = re.findall(r"\w+", keyword.text.casefold())
    query = re.findall(r"\w+", term.casefold())
    require(words and query, 'Check unusual keyword syntax')
    kind = keyword.match_type.name
    if kind == 'EXACT':
        return words == query
    if kind == 'PHRASE':
        return any(query[n:n + len(words)] == words for n in range(len(query)))
    require(kind == 'BROAD', 'Unrecognised negative type')
    return set(words).issubset(query)


def check_exclusions(get, campaign, term):
    """Read active campaign, group, shared and account exclusions separately."""
    links = get('SELECT shared_set.id, shared_set.type, shared_set.status '
                'FROM campaign_shared_set WHERE campaign.id = ' + campaign +
                " AND campaign_shared_set.status = 'ENABLED'")
    ids = {str(r.shared_set.id) for r in links if r.shared_set.status.name == 'ENABLED'
           and r.shared_set.type_.name == 'NEGATIVE_KEYWORDS'}
    account = get('SELECT customer_negative_criterion.type, '
                  'customer_negative_criterion.negative_keyword_list.shared_set '
                  'FROM customer_negative_criterion')
    for row in account:
        item = row.customer_negative_criterion
        if item.type_.name == 'NEGATIVE_KEYWORD_LIST':
            ids.add(item.negative_keyword_list.shared_set.split('/')[-1])
    require(all(re.fullmatch('[0-9]+', i) for i in ids), 'Invalid shared list')
    if ids:
        rows = get('SELECT shared_set.id, shared_criterion.keyword.text, '
                   'shared_criterion.keyword.match_type FROM shared_criterion '
                   'WHERE shared_set.id IN (' + ','.join(sorted(ids)) + ')')
        for row in rows:
            require(not covers(row.shared_criterion.keyword, term), 'Existing shared exclusion')
    for table in ('ad_group_criterion', 'campaign_criterion'):
        rows = get(f'SELECT {table}.keyword.text, {table}.keyword.match_type FROM {table} '
                   f"WHERE campaign.id = {campaign} AND {table}.type = 'KEYWORD' "
                   f"AND {table}.negative = TRUE AND {table}.status != 'REMOVED'")
        for row in rows:
            require(not covers(getattr(row, table).keyword, term), 'Existing local exclusion')


def check_account(client, job, protected):
    """Verify campaign, original observed query and absence of new conversion credit."""
    customer, campaign = job['customer_id'], job['campaign_id']
    require(re.fullmatch('[0-9]{10}', customer) and re.fullmatch('[0-9]+', campaign),
            'Invalid customer or campaign')
    service = client.get_service('GoogleAdsService')

    def get(query):
        return service.search(customer_id=customer, query=query, timeout=20)

    row, = get('SELECT customer.id, customer.currency_code, customer.time_zone, campaign.id, '
               'campaign.status, campaign.advertising_channel_type, campaign.campaign_budget, '
               'campaign_budget.amount_micros, campaign.bidding_strategy_type, '
               'campaign.target_spend.cpc_bid_ceiling_micros FROM campaign WHERE campaign.id = '
               + campaign)
    c = row.campaign
    require(str(row.customer.id) == customer and str(c.id) == campaign
            and row.customer.time_zone == job['time_zone'] and c.status.name == 'ENABLED'
            and c.advertising_channel_type.name == 'SEARCH', 'Campaign drift')
    actual = dict(currency=row.customer.currency_code, budget=c.campaign_budget,
                  amount=row.campaign_budget.amount_micros, strategy=c.bidding_strategy_type.name,
                  cap=c.target_spend.cpc_bid_ceiling_micros)
    require(actual == protected, 'Protected settings changed')
    term = job['actions'][0]['change']['term']
    # No user-supplied text enters GAQL. Inspect every returned group in this account.
    end = date.fromisoformat(job['account_today'])
    start = end - timedelta(days=90)
    rows = get('SELECT campaign.id, search_term_view.search_term, search_term_view.status, '
               'metrics.clicks, metrics.all_conversions, metrics.conversions '
               f"FROM search_term_view WHERE segments.date BETWEEN '{start}' AND '{end}'")
    found = False
    for r in rows:
        if r.search_term_view.search_term.casefold() != term.casefold():
            continue
        require(r.metrics.conversions == 0 and r.metrics.all_conversions == 0,
                'New conversion evidence')
        if str(r.campaign.id) == campaign:
            require(r.search_term_view.status.name == 'NONE', 'Term already targeted or excluded')
            found |= r.metrics.clicks > 0 and r.search_term_view.search_term == term
    require(found, 'No matching paid query')
    check_exclusions(get, campaign, term)


def paused(keys):
    import tomllib
    require(isinstance(keys, list) and keys and len(set(keys)) == len(keys),
            'Missing pilot controls')
    for key in keys:
        require(re.fullmatch('[a-f0-9-]{36}', key), 'Bad automation identity')
        path = Path.home() / '.codex' / 'automations' / key / 'automation.toml'
        with path.open('rb') as stream:
            schedule = tomllib.load(stream)
        require(schedule['id'] == key and schedule['status'] == 'PAUSED',
                'Pilot control changed')


def run_one(job, *, client, journal, decision, commitment):
    """Use only from the owning foreground operator. Caller supplies a trusted commitment."""
    file = Path(decision)
    root = Path(journal)
    require(root.is_absolute() and root.is_dir() and file.is_absolute(), 'Private paths required')
    require(re.fullmatch('[0-9a-f]{64}', commitment), 'Missing operator commitment')

    def approved():
        raw = file.read_bytes()
        require(digest(raw) == commitment, 'Operator decision changed')
        return json.loads(raw)

    frozen = approved()
    keys = [frozen['origin'], frozen['owner']]
    require(keys[0] != keys[1] and os.environ.get('CODEX_THREAD_ID') == keys[1],
            'Run in the owning Planned Work thread only')
    require(frozen['issued'] <= time.time() < frozen['expires'] <= frozen['issued'] + 1800,
            'Expired operator decision')
    require(root.resolve() == Path(frozen['journal']).resolve(), 'Wrong attempt journal')
    require(canonical(job) == canonical(frozen['register']), 'Different operator register')
    action, = job['actions']
    require(job['delegation']['items'][action['id']]['evidence'] == frozen['worker_evidence']
            and digest(Path(frozen['worker_evidence']).read_bytes()) == frozen['worker_hash'],
            'Missing or changed worker evidence')
    require(action['change']['operation'] == 'add_exact_negative'
            and action['authority'] == 'persistent_work'
            and job.get('channel') == 'google_ads_api'
            and plan(job)['next_step'] == 'verify_operator_and_submit',
            'One covered exact negative required')
    source = frozen['approval_turn']
    require(job['delegation']['source'] == keys[0] + '/' + source,
            'Unbound source instruction')
    lock = root / ('instruction-' + digest(canonical([keys[0], source])))
    require(not lock.exists(), 'Source already consumed. Reconcile only')
    first = None

    def current():
        nonlocal first
        saved = approved()
        expected = saved['register']
        check_account(client, expected, saved['protected'])
        (origin, owner), messages = snapshot(saved['delegation_turn'], keys)
        require(origin[:2] == [source, saved['approval_hash']]
                and saved['delegation_hash'] in messages, 'Changed or superseded authority')
        require(owner[2] == 'PW-ONE ' + commitment and (first is None or first == owner),
                'Changed handoff or active instruction')
        paused(saved['paused'])
        require(digest(Path(saved['worker_evidence']).read_bytes()) == saved['worker_hash'],
                'Changed worker evidence')
        require(saved['issued'] <= time.time() < saved['expires'] and approved() == saved, 'Expired or changed')
        if first is None:
            first = owner
        else:
            lock.mkdir(mode=0o700)
            sync_dir(root)
        return expected

    return execute(job, client=client, journal=root, confirm=current)


if __name__ == '__main__':
    if len(sys.argv) != 5 or sys.argv[1] != '--read':
        raise SystemExit('Read-only thread probe. No command line submission.')
    print(json.dumps(read_latest(sys.argv[2], sys.argv[3:])))
