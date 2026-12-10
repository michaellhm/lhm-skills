#!/usr/bin/env python3
"""Fixed-recipient adapter to the existing Lily Mailgun route; called by the root broker only."""
import importlib.util
import json
from pathlib import Path
import re
import sys

RECIPIENT = 'michael@localhealthmarketing.com.au'
SENDER = 'Lily | Local Health Marketing <lily@mg.brieflyflow.io>'

def run(mode, packet, mailgun):
    if mode == 'send':
        if set(packet) != {'email', 'followup_id'} or not re.fullmatch(r'ads-followup-[a-f0-9]{24}', packet['followup_id']):
            raise ValueError('Exact follow-up email required')
        e = packet['email']
        if set(e) != {'to', 'subject', 'text', 'html'} or e['to'] != RECIPIENT:
            raise ValueError('Only Michael may receive this follow-up')
        if any(not isinstance(e[k], str) or not e[k].strip() or len(e[k]) > 30000 for k in ['subject', 'text', 'html']):
            raise ValueError('Bounded nonempty email content required')
        if '\n' in e['subject'] or '\r' in e['subject']: raise ValueError('Invalid email subject')
        result = mailgun('/messages', {'from': SENDER, 'to': RECIPIENT, 'h:Reply-To': RECIPIENT,
            'subject': e['subject'], 'text': e['text'], 'html': e['html'],
            'o:tag': 'lhm-ads-followup', 'v:followup_id': packet['followup_id']})
        return {'id': result['id']}
    if mode != 'status' or set(packet) != {'message_id'} or not isinstance(packet['message_id'], str) or len(packet['message_id']) > 500:
        raise ValueError('Exact message ID required')
    result = mailgun('/events', query={'message-id': packet['message_id'], 'limit': 100})
    events = [e for e in result.get('items', []) if e.get('recipient') == RECIPIENT and
        e.get('message', {}).get('headers', {}).get('message-id', '').strip('<>') == packet['message_id'].strip('<>')]
    state = 'queued'
    if any(e.get('event') == 'delivered' for e in events): state = 'delivered'
    elif any(e.get('event') == 'failed' and e.get('severity') == 'permanent' for e in events): state = 'failed'
    return {'state': state}

if __name__ == '__main__':
    spec = importlib.util.spec_from_file_location('existing_lily_mail', '/opt/data/profiles/lhm_brain/skills/weekly-web-project-brief/scripts/brief.py')
    module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    packet = json.loads(sys.stdin.read(40000))
    print(json.dumps(run(sys.argv[1], packet, module.mailgun)))
