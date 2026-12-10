#!/usr/bin/env python3
"""Credential-free task-bound scheduling tools for native Claude Code sessions."""
import importlib.util
import json
import socket
from core import FIELDS

SOCKET = '/run/lhm-ads-followups/broker.sock'
BINDING_HELPER = '/usr/local/libexec/lhm-task-router/closeout/closeout_mcp.py'
SPEC = {'type': 'object', 'additionalProperties': False, 'required': sorted(FIELDS),
        'properties': {k: {'type': 'string'} for k in sorted(FIELDS)}}
SPEC['properties'].update({
    'check_key': {'type': 'string', 'description': 'Stable unique slug for this check in the current task; reuse on retry.'},
    'instruction_id': {'type': 'string', 'description': 'Native human instruction UUID returned by get_followup_context, explicitly requesting the check and automatic email.'},
    'run_at': {'type': 'string', 'description': 'Exact future ISO timestamp WITH offset. Resolve the human date; ask only if materially ambiguous.'},
    'timezone': {'type': 'string', 'description': 'Explicit IANA timezone, e.g. Australia/Melbourne. Offset must match run_at.'},
    'baseline': {'type': 'string', 'description': 'Dated pre-change values and conversion definition; explicitly say not recorded when unavailable.'},
    'changes': {'type': 'string', 'description': 'Actual applied changes, object IDs, before/after, applied dates and evidence. Distinguish unverified/proposed work.'},
    'expected_outcome': {'type': 'string', 'description': 'Expected result or exact budget targets; do not invent a historical expectation.'},
    'success_stop_criteria': {'type': 'string', 'description': 'Recorded success/stop criteria, sample/lag constraints and what the check should assess; no execution authority.'}})
EMPTY = {'type': 'object', 'properties': {}, 'additionalProperties': False}
TOOLS = [
 {'name': 'get_followup_context', 'description': 'Read current task/account binding and native human instruction IDs before scheduling. No writes.', 'inputSchema': EMPTY},
 {'name': 'preview_ads_followup', 'description': 'Prepare a one-off read-only Google Ads check using Hermes VPS, fresh Obsidian and automatic email to Michael only. Carries current task changes/baseline; no schedule or email yet. Do not use Anthropic cloud routines for this local MCP follow-up.',
  'inputSchema': {'type': 'object', 'properties': {'spec': SPEC}, 'required': ['spec'], 'additionalProperties': False}},
 {'name': 'schedule_ads_followup', 'description': 'Create the exact previewed one-off Hermes Ads follow-up when the human requested the check AND automatic email. Normal native approval applies; do not ask for a second go in chat. Returns a durable schedule receipt. No Ads changes, BasicOps posts, task completion or arbitrary recipients. Repeat the same check_key/spec/hash to reconcile, never duplicate.',
  'inputSchema': {'type': 'object', 'properties': {'spec': SPEC, 'preview_sha256': {'type': 'string'}}, 'required': ['spec', 'preview_sha256'], 'additionalProperties': False}},
 {'name': 'list_ads_followups', 'description': 'Read scheduled, running and email-delivery states for THIS task only. Queued email is not delivered.', 'inputSchema': EMPTY},
 {'name': 'cancel_ads_followup', 'description': 'Cancel a follow-up for THIS task before its email is submitted. Cannot recall email or mutate Ads.',
  'inputSchema': {'type': 'object', 'properties': {'followup_id': {'type': 'string'}}, 'required': ['followup_id'], 'additionalProperties': False}}]


def call(name, arguments):
    spec = importlib.util.spec_from_file_location('existing_task_binding', BINDING_HELPER)
    helper = importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    session = helper.session_id()
    packet = {'request_id': helper.request_id(), 'session_id': session, 'operation': name, 'arguments': arguments}
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(25);connection.connect(SOCKET)
        connection.sendall((json.dumps(packet) + '\n').encode())
        with connection.makefile('rb') as stream: raw = stream.readline(65000)
    if not raw.endswith(b'\n'): raise ValueError('Incomplete follow-up receipt')
    response = json.loads(raw)
    if response.get('error'): raise ValueError(response['error'])
    return response['result']


def dispatch(message):
    method = message.get('method')
    if method == 'initialize':
        version = message.get('params', {}).get('protocolVersion')
        return {'protocolVersion': version if version in {'2024-11-05', '2025-03-26', '2025-06-18'} else '2024-11-05',
                'capabilities': {'tools': {}}, 'serverInfo': {'name': 'LHMFollowup', 'version': '1.0.0'}}
    if method == 'ping': return {}
    if method == 'tools/list': return {'tools': TOOLS}
    if method == 'tools/call':
        p = message.get('params', {})
        try:
            if p.get('name') not in {t['name'] for t in TOOLS}: raise ValueError('Unsupported follow-up tool')
            return {'content': [{'type': 'text', 'text': json.dumps(call(p['name'], p.get('arguments', {})))}]}
        except Exception as exc:
            return {'isError': True, 'content': [{'type': 'text', 'text': str(exc)}]}
    raise ValueError('Method not found')

if __name__ == '__main__':
    import sys
    for raw in sys.stdin.buffer:
        if len(raw) > 20000: break
        try:
            msg = json.loads(raw)
            if 'id' not in msg: continue
            try: result = {'jsonrpc': '2.0', 'id': msg['id'], 'result': dispatch(msg)}
            except ValueError: result = {'jsonrpc': '2.0', 'id': msg['id'], 'error': {'code': -32601, 'message': 'Method not found'}}
            print(json.dumps(result), flush=True)
        except (ValueError, TypeError): break
