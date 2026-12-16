#!/usr/bin/env python3
"""Offline planner only. Verified envelope/identity/parents come from trusted adapters."""
import hashlib
import json
import sys

STEPS = ('overview', 'profile', 'work_folder', 'interview_prompt', 'codex_project', 'codex_chat')

def plan(event, registry):
    if event.get('verified_sender') != 'marlon@enzango.com' or event.get('classification') != 'new-client-handover':
        return {'status': 'ignored', 'steps': []}
    client = registry.get(event.get('client_id'))
    if not client or not event.get('message_id') or not event.get('thread_id'):
        return {'status': 'needs_identity', 'steps': []}
    if client.get('read_only_fixture'):
        return {'status': 'read_only_fixture', 'steps': []}
    if not all(client.get(k) for k in ('verified_identity', 'knowledge_parent_id', 'work_parent_id', 'knowledge_root', 'work_root')) or client['knowledge_root'] == client['work_root']:
        return {'status': 'needs_verified_roots', 'steps': []}
    rows = []
    for step in STEPS:
        key = hashlib.sha256(json.dumps([event['thread_id'], event['client_id'], step]).encode()).hexdigest()
        existing = client.get('receipts', {}).get(step)
        state = 'verify_existing' if existing else 'prepare'
        if step == 'codex_project':
            state = 'manual_project_creation_required'
        if step == 'codex_chat':
            state = 'pending_verified_project_and_connector'
        rows.append({'step': step, 'key': key, 'state': state, 'existing': existing})
    return {'status': 'dry_run', 'source_message': event['message_id'], 'source_thread': event['thread_id'], 'steps': rows}

if __name__ == '__main__':
    with open(sys.argv[1]) as f: event = json.load(f)
    with open(sys.argv[2]) as f: registry = json.load(f)
    print(json.dumps(plan(event, registry), indent=2))
