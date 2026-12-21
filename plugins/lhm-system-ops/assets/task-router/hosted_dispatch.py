"""Adopt and track operator-verified hosted sessions; never launch a local fallback.

Bindings are exact human-instruction contracts in root-controlled profile config.
Receipts are operator evidence, not callbacks writable by the provider runtime.
"""
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import urlsplit
from hosted_state import HostedState

PROVIDERS = {'claude_cloud': 'claude', 'codex_cloud': 'codex', 'antigravity': 'antigravity'}
RUNTIMES = {'claude_cloud': 'anthropic_hosted', 'codex_cloud': 'openai_hosted', 'antigravity': 'google_hosted'}
IDENTITY = ('request_id', 'task_id', 'instruction_message_id', 'instruction_sha256', 'client_id', 'execution_target')


def binding(config, *, task_id, instruction_id, instruction_sha256, target):
    request_id = f'ted-route-{task_id}-{instruction_id}'
    value = config.get('hosted_bindings', {}).get(request_id)
    if not isinstance(value, dict) or value.get('enabled') is not True:
        raise ValueError(f'Explicit execution target {target} requires a verified hosted adapter; not submitted; no VPS substitution')
    expected = {'request_id': request_id, 'task_id': task_id, 'instruction_message_id': instruction_id,
                'instruction_sha256': instruction_sha256, 'execution_target': target}
    if target not in PROVIDERS or any(value.get(k) != v for k, v in expected.items()):
        raise ValueError('Hosted binding does not match the exact human instruction')
    if (value.get('mode') not in {'existing_session','native_codex_launch'} or value.get('permission_ceiling') != 'prepare_for_review'
            or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,79}', value.get('client_id', ''))
            or not re.fullmatch(r'[0-9a-f]{40}', value.get('source_commit', ''))
            or value.get('runtime') != RUNTIMES[target]):
        raise ValueError('Verified hosted runtime/source and review-only binding required')
    fields=(*IDENTITY,'mode','permission_ceiling','source_commit','runtime')
    if value['mode']=='native_codex_launch':
        from codex_native_cloud import validate_binding
        validate_binding(value)
        fields+=('work_policy','environment_verified','environment_config_id','repository','environment_config_version')
    else:
        validate_session(value)
        fields+=('thread_id','chat_url')
    return {k:value[k] for k in fields}


def validate_session(value):
    target, thread = value.get('execution_target'), value.get('thread_id', '')
    url = urlsplit(value.get('chat_url', ''))
    if target == 'claude_cloud':
        valid = (re.fullmatch(r'session_[A-Za-z0-9]+', thread) and url.scheme == 'https'
                 and url.netloc == 'claude.ai' and url.path == '/code/' + thread)
    elif target == 'codex_cloud':
        legacy = re.fullmatch(r'task_[A-Za-z0-9]+', thread) and url.path == '/codex/tasks/' + thread
        current = (re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', thread)
                   and url.path == '/local/' + thread)
        valid = url.scheme == 'https' and url.netloc == 'chatgpt.com' and (legacy or current)
    else:
        # No verified Antigravity session URL contract yet; never invent it.
        valid = False
    if not valid or url.query or url.fragment:
        raise ValueError('Exact supported hosted session URL required')


def read_evidence(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_nlink != 1
                or info.st_mode & 0o022 or info.st_size > 32768):
            raise ValueError('Root-controlled bounded hosted evidence required')
        return json.load(stream)


def snapshot(request, registry):
    b = request['hosted_binding']
    if any(request.get(k) != b.get(k) for k in IDENTITY) or request['provider'] != PROVIDERS[b['execution_target']]:
        raise ValueError('Hosted request identity mismatch')
    validate_session(b)
    evidence = read_evidence(Path(registry) / (request['request_id'] + '.json'))
    if (any(evidence.get(k) != b.get(k) for k in (*IDENTITY, 'source_commit', 'runtime', 'thread_id', 'chat_url'))
            or evidence.get('runtime_verified') is not True
            or evidence.get('status') not in {'running', 'needs_review', 'failed'}):
        raise ValueError('Hosted evidence does not match the registered session')
    if evidence['status'] == 'needs_review' and not evidence.get('result', '').strip():
        raise ValueError('Terminal hosted result requires operator-verified result evidence')
    return {'status': evidence['status'], 'provider': request['provider'], 'request_id': request['request_id'],
            'execution_target': b['execution_target'], 'transport': 'verified-hosted-session',
            'thread_id': b['thread_id'], 'chat_url': b['chat_url'], 'runtime': b['runtime'],
            'runtime_verified': True, 'source_commit': b['source_commit'], 'delivery_required': False,
            'result': evidence.get('result', '')[:12000], 'error': evidence.get('error', '')[:1200]}


def track(request, registry, reservations):
    # Reserve before adoption and keep the task bound across restart/replay.
    b=request['hosted_binding']
    if any(request.get(k)!=b.get(k) for k in IDENTITY) or request['provider']!=PROVIDERS[b['execution_target']]:
        raise ValueError('Hosted request identity mismatch')
    state = HostedState(reservations)
    if request['hosted_binding']['mode']=='native_codex_launch':
        from codex_native_cloud import schedule, poll
        saved=state.reserve(request['task_id'],request['instruction_message_id'],request['execution_target'],
                            lambda:schedule(request))
        current=poll(request)
        if current is not None:
            saved=state.observe(request['task_id'],request['instruction_message_id'],request['execution_target'],current)
        return {**saved,'request_id':request['request_id'],'provider':'codex','execution_target':'codex_cloud',
                'transport':'codex-native-cloud','delivery_required':False}
    state.reserve(request['task_id'], request['instruction_message_id'], request['execution_target'],
                  lambda: {**snapshot(request, registry), 'status': 'submitted'})
    return snapshot(request, registry)
