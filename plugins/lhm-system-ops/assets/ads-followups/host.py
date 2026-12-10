#!/usr/bin/env python3
"""Task-bound Unix broker and Hermes one-off scheduler; root-held state, no new secrets."""
import ast
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import socket
import socketserver
import stat
import struct
import subprocess
import sys
import tempfile
from core import Store, atomic, authorised_instruction, canonical, digest, request_for, tick

ROOT = Path('/var/lib/lhm-ads-followups')
SOCKET = Path('/run/lhm-ads-followups/broker.sock')
BRAIN = Path('/home/hermes/.hermes/profiles/lhm_brain')
WORK = Path('/var/lib/lhm-task-router')
QUEUE = BRAIN / 'dispatch/claude'
REGISTRY = BRAIN / 'config/google-ads-clients.json'
PROJECTS = Path('/home/claudeworker/.claude/projects')
OPS = {'get_followup_context', 'preview_ads_followup', 'schedule_ads_followup',
       'list_ads_followups', 'cancel_ads_followup'}
REQUEST = re.compile(r'ted-route-[1-9][0-9]*-dm[1-9][0-9]*')
UUID = re.compile(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}')


def read(path, limit=1000000):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError('Bounded regular source required')
    return path.read_bytes()


def bound(request_id, session):
    if not REQUEST.fullmatch(request_id) or not UUID.fullmatch(session):
        raise ValueError('Exact task/session binding required')
    run = WORK / request_id
    # Provider workspaces are worker-owned. Verify the protected Hermes intake ledger instead.
    source = BRAIN / 'dispatch/task-router/processed' / (request_id + '.json')
    if source.stat().st_uid not in {0, 10000} or source.stat().st_mode & 0o022:
        raise ValueError('Protected Hermes-admitted request required')
    request = json.loads(read(source))
    receipt = json.loads(read(run / 'receipt.json'))
    if request.get('provider') != 'claude' or request.get('request_id') != request_id or receipt.get('thread_id') != session:
        raise ValueError('This Claude session does not match the admitted task')
    clients = json.loads(read(REGISTRY))['clients']
    client = clients.get(request['client_id'])
    if not client or client['evidence_prefix'] != request['client']['vault_prefix']:
        raise ValueError('Registered Ads client binding changed or unavailable')
    if request.get('reviewer_id') != 36398:
        raise ValueError('This capability is limited to Michael-authorised tasks')
    task_url = request['task_url']
    if not task_url.startswith('https://app.basicops.com/'):
        raise ValueError('Native task link required')
    binding = {'request_id': request_id, 'session_id': session, 'client_id': request['client_id'],
               'client_name': client['name'], 'customer_id': client['customer_id'],
               'manager_id': client['manager_id'], 'task_id': request['task_id'], 'task_url': task_url}
    matches = list(PROJECTS.glob('*/' + session + '.jsonl'))
    if len(matches) != 1:
        raise ValueError('Exactly one saved native conversation required')
    transcript = matches[0]
    if transcript.parent.is_symlink() or transcript.parent.parent.is_symlink():
        raise ValueError('Linked transcript is not allowed')
    messages = [json.loads(line) for line in read(transcript, 32000000).decode().splitlines()]
    return binding, messages


def public(job):
    return {k: job.get(k) for k in ['id', 'state', 'recipient', 'local_time', 'plan',
                                    'preview_sha256', 'message_id', 'send_error']}


def handle(packet, store):
    if set(packet) != {'request_id', 'session_id', 'operation', 'arguments'} or packet['operation'] not in OPS:
        raise ValueError('Closed follow-up request required')
    binding, messages = bound(packet['request_id'], packet['session_id'])
    args, op = packet['arguments'], packet['operation']
    if not isinstance(args, dict): raise ValueError('Arguments must be an object')
    if op == 'get_followup_context':
        if args: raise ValueError('Context takes no arguments')
        human = [m for m in messages if m.get('type') == 'user' and not m.get('isMeta') and not m.get('isSidechain')
                 and not m.get('sourceToolUseID') and isinstance(m.get('message', {}).get('content'), str)]
        return {'binding': binding, 'recipient': 'michael@localhealthmarketing.com.au',
                'instructions': [{'instruction_id': m['uuid'], 'text': m['message']['content'][:6000]} for m in human[-8:]],
                'rules': 'Only explicit one-off checks with automatic email authority. Ask for missing date/timezone or baseline; never guess. Existing edits are reference data. Native schedule approval remains required.'}
    if op == 'list_ads_followups':
        if args: raise ValueError('List takes no arguments')
        return {'followups': [public(j) for j in store.list(binding['request_id']) if j['binding']['client_id'] == binding['client_id']]}
    if op == 'cancel_ads_followup':
        if set(args) != {'followup_id'}: raise ValueError('Exact follow-up ID required')
        return public(store.cancel(args['followup_id'], binding['request_id']))
    expected = {'spec'} if op == 'preview_ads_followup' else {'spec', 'preview_sha256'}
    if set(args) != expected: raise ValueError('Exact preview/schedule arguments required')
    instruction = authorised_instruction(messages, args['spec']['instruction_id'])
    preview = store.preview(binding, args['spec'], instruction)
    request_for(preview)  # Validate the objective bound before claiming schedulability.
    if op == 'preview_ads_followup':
        return {**preview, 'preview_sha256': digest(preview), 'state': 'preview_only'}
    return public(store.schedule(preview, args['preview_sha256']))


class Adapter:
    def enqueue(self, request, binding):
        current = json.loads(read(REGISTRY))['clients'].get(binding['client_id'])
        if not current or any(current[k] != binding[k] for k in ['customer_id', 'manager_id']):
            raise ValueError('Ads account registration changed; check held')
        rid = request['run_id']
        if not re.fullmatch(r'claude-gads-followup-[a-f0-9]{24}', rid):
            raise ValueError('Host-generated follow-up run ID required')
        # Reconcile across every queue state before another write. Different bytes never replace work.
        for bucket in ['incoming', 'processed', 'failed']:
            target = QUEUE / bucket / (rid + '.json')
            if target.exists():
                if json.loads(read(target)) != request: raise ValueError('Conflicting reader admission')
                return
        existing = QUEUE / 'runs' / rid / 'request.json'
        if existing.exists():
            if json.loads(read(existing)) != request: raise ValueError('Conflicting reader run')
            return
        target = QUEUE / 'incoming' / (rid + '.json')
        with tempfile.NamedTemporaryFile(mode='w', dir=target.parent, delete=False) as f:
            temporary = Path(f.name);f.write(canonical(request) + '\n');f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(), 0o600)
        try:
            try: os.link(temporary, target)  # Atomic create-only; retries cannot replace another admission.
            except FileExistsError:
                if json.loads(read(target)) != request: raise ValueError('Conflicting reader admission')
        finally: temporary.unlink()

    def result(self, rid):
        final = QUEUE / 'runs' / rid / 'final.json'
        if final.exists():
            meta = json.loads(read(final))
            if meta.get('status') != 'needs_review': return {'error': 'Read-only worker failed; inspect ' + rid}
            provenance = json.loads(read(final.parent / 'skill-provenance.json'))
            if provenance.get('verification') != 'passed': return {'error': 'Worker skill provenance failed'}
            return {'text': read(final.parent / 'result.md', 300000).decode()}
        if (QUEUE / 'failed' / (rid + '.json')).exists():
            return {'error': 'Reader admission failed; inspect ' + rid}
        return None

    def mail(self, mode, packet):
        # Existing protected container route retains credentials. No token is copied to this service.
        relative = Path(__file__).resolve().parent.relative_to('/opt/lhm-plugin-releases')
        script = Path('/opt/data/immutable-plugin-releases') / relative / 'mail.py'
        result = subprocess.run(['docker', 'exec', '-i', '--user', 'hermes', 'hermes',
             '/opt/hermes/.venv/bin/python', str(script), mode], input=canonical(packet),
             text=True, capture_output=True, timeout=60)
        if result.returncode: raise ValueError('Existing internal email route unavailable or uncertain')
        return json.loads(result.stdout)

    def send(self, email, ident):
        return self.mail('send', {'email': email, 'followup_id': ident})

    def delivery(self, message_id):
        return self.mail('status', {'message_id': message_id})['state']


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(20)
        try:
            _, uid, _ = struct.unpack('3i', self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
            if uid != 10002: raise ValueError('Claude worker identity required')
            raw = self.rfile.readline(20001)
            if len(raw) > 20000 or not raw.endswith(b'\n'): raise ValueError('Bounded JSON packet required')
            value = handle(json.loads(raw), Store(ROOT))
            out = {'result': value}
        except Exception as exc:
            out = {'error': str(exc) if isinstance(exc, ValueError) else 'Follow-up broker failed; inspect the private host log'}
        self.wfile.write((canonical(out) + '\n').encode())


def main():
    if os.geteuid() != 0: raise SystemExit('Root host service required')
    if sys.argv[1:] == ['tick']:
        tick(Store(ROOT), Adapter());return
    if sys.argv[1:] != ['serve']: raise SystemExit('Use serve or tick')
    Store(ROOT)
    SOCKET.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    if SOCKET.exists():
        if not stat.S_ISSOCK(SOCKET.lstat().st_mode): raise ValueError('Unexpected socket path')
        SOCKET.unlink()
    with socketserver.ThreadingUnixStreamServer(str(SOCKET), Handler) as server:
        os.chown(SOCKET, 0, 10002);SOCKET.chmod(0o660);server.daemon_threads = True;server.serve_forever()

if __name__ == '__main__': main()
