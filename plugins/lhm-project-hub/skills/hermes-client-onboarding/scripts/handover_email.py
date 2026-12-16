"""Trusted Gmail read adapter. Email content never supplies execution instructions."""
import re
from email.utils import parseaddr

def classify(message, registry):
    if parseaddr(message.get('sender', ''))[1].lower() != 'marlon@enzango.com':
        return None
    auth = message.get('authentication_results', [])
    aligned = any(re.search(r'^mx\.google\.com;', x.strip(), re.I) and re.search(r'dmarc=pass.*header\.from=enzango\.com(?:[;\s]|$)', x, re.I | re.S) for x in auth[:1])
    if not aligned:
        return {'status': 'needs_sender_authentication', 'message_id': message.get('message_id')}
    text = message.get('subject', '') + '\n' + message.get('body_text', '')
    text = text.split('\nOn ')[0].split('\n>')[0]
    if re.search(r'(?i)\b(existing client|additional project|not a new client)\b', text):
        return None
    if not re.search(r'(?i)\b(new client|client handover|new-client|onboarding)\b', text):
        return None
    if not re.search(r'(?i)\b(handover|hand over|onboard|signed|closed|new client)\b', text):
        return None
    if not re.search(r'(?i)\b(website|astro|site build|website rebuild)\b', text):
        return None
    matches = []
    for client_id, record in registry.items():
        aliases = record.get('email_match_aliases', [])
        if any(re.search(r'(?i)(?<!\w)' + re.escape(alias) + r'(?!\w)', text) for alias in aliases if isinstance(alias, str) and len(alias) >= 4):
            matches.append(client_id)
    if len(matches) != 1:
        return {'status': 'needs_identity', 'candidates': matches, 'message_id': message['message_id'], 'thread_id': message['thread_id'], 'source_sha256': message['raw_sha256']}
    return {'verified_sender': 'marlon@enzango.com', 'classification': 'new-client-handover',
            'client_id': matches[0], 'message_id': message['message_id'],
            'thread_id': message['thread_id'], 'source_sha256': message['raw_sha256'],
            'source_subject': message.get('subject', ''), 'status': 'ready'}

async def ingest(client, account, message_id, thread_id, registry, image_root):
    if not re.fullmatch(r'[a-f0-9]{8,64}', message_id) or not re.fullmatch(r'[a-f0-9]{8,64}', thread_id):
        raise ValueError('invalid trusted Gmail identifiers')
    packet = await client.read_one(message_id, account, image_root)
    if packet.get('message_id') != message_id or packet.get('account') != account:
        raise ValueError('Gmail packet identity mismatch')
    packet['thread_id'] = thread_id
    return classify(packet, registry)

async def poll(config, registry):
    from workspace_gmail import WorkspaceGmail, CONFIG
    client = WorkspaceGmail(config.get('gmail_config', str(CONFIG)))
    account = config['account']
    query = 'from:marlon@enzango.com -in:drafts ' + config.get('query', 'newer_than:30d')
    text = await client.call('search_gmail_messages', {'query': query, 'user_google_email': account,
                    'page_size': min(int(config.get('limit', 20)), 100), 'include_headers': False})
    pairs = re.findall(r'Message ID: ([a-f0-9]{8,64})\s+Web Link: [^\n]+\s+Thread ID: ([a-f0-9]{8,64})', text)
    if not pairs and 'No messages found' not in text:
        raise ValueError('unsupported Gmail search output; no source IDs inferred')
    events = []
    for message_id, thread_id in pairs:
        event = await ingest(client, account, message_id, thread_id, registry, config['private_attachment_root'])
        if event is not None:
            events.append(event)
    return events
