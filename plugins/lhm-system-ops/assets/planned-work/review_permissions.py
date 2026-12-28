"""Per-request Claude Code PermissionRequest hook for verified private reads."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import time
import uuid

ROOT = Path('/opt/lhm-plugin-releases/planned-work')
HOOK = Path('/usr/local/libexec/lhm-task-router/review_permissions.py')
ROUTE = re.compile(r'ted-route-([1-9][0-9]*)-(dm[1-9][0-9]*)')
SCOPE = 'claude-private-review-v1'
TOOLS = {
    'mcp__claude_ai_Gmail__get_thread': ('threadId', r'[a-f0-9]{12,32}'),
    'mcp__claude_ai_Google_Drive__get_file_metadata': ('fileId', r'[A-Za-z0-9_-]{10,180}'),
    'mcp__claude_ai_Google_Drive__read_file_content': ('fileId', r'[A-Za-z0-9_-]{10,180}'),
}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def trusted(path):
    for folder in (ROOT, path.parent):
        info = folder.lstat()
        if info.st_uid or info.st_mode & 0o022 or not stat.S_ISDIR(info.st_mode):
            raise ValueError('Untrusted policy directory')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(fd)
        if (info.st_uid or info.st_mode & 0o022 or info.st_nlink != 1
                or not stat.S_ISREG(info.st_mode) or info.st_size > 16384):
            raise ValueError('Untrusted record')
        return json.load(stream)


def grant_for(route, approval):
    tid, mid = ROUTE.fullmatch(route).groups()
    grant = trusted(ROOT / 'grants' / f'{tid}-{mid}.json')
    if (digest(grant) != approval or grant['task'] != int(tid) or grant['message'] != mid
            or grant['scope'] != SCOPE or not re.fullmatch('[a-z0-9-]+', grant['client'])
            or not grant['issued'] <= time.time() < grant['expires'] <= grant['issued'] + 72*3600):
        raise ValueError('Stale or mismatched private review')
    return grant


def fingerprint(tool, args):
    if tool in TOOLS:
        field, pattern = TOOLS[tool]
        if set(args) != {field} or not re.fullmatch(pattern, args[field]):
            raise ValueError('Unexpected read target')
    elif tool == 'mcp__claude_ai_GitHub__get_file_contents':
        if (set(args) != {'owner','repo','path','ref'}
                or not all(re.fullmatch(r'[a-zA-Z0-9_-][a-zA-Z0-9_.-]{0,99}', args[k]) for k in ('owner','repo'))
                or not re.fullmatch(r'[a-f0-9]{40}', args['ref'])
                or not re.fullmatch(r'[a-zA-Z0-9_./ -]{1,512}',args['path'])
                or any(p in ('', '.', '..') for p in args['path'].split('/'))):
            raise ValueError('Expected one pinned repository file')
    else:
        raise ValueError('Not an eligible read')
    return digest([tool,args])


def issue(route, approval, items):
    """Host operator only. Bind named resources from trusted evidence, never a worker suggestion."""
    if os.geteuid() != 0 or not isinstance(items, list) or not 1 <= len(items) <= 64:
        raise ValueError('Expected an operator-reviewed resource list')
    grant = grant_for(route, approval)
    allowed = sorted({fingerprint(i['tool_name'], i['tool_input']) for i in items})
    policy = dict(route=route, approval=approval, client=grant['client'], reads=allowed)
    path = ROOT / 'reads' / (route+'.json')
    with path.open('x') as f:
        json.dump(policy, f, sort_keys=True)
        os.fchmod(f.fileno(), 0o644)
    print('Registered',len(allowed),'specific private reads')


def permitted(route, session, approval, event):
    if (event.get('hook_event_name') != 'PermissionRequest'
            or str(uuid.UUID(session)) != session or event['session_id'] != session
            or event.get('agent_id') or event.get('permission_mode') not in ('default','acceptEdits')):
        return False
    tool = event['tool_name']
    # Only Anthropic-hosted connectors, never a project server with a copied name.
    server = event['mcp_server']
    name = tool.split('__')[1]
    if server['source'] != 'claudeai' or server['name'] not in (name, name.removeprefix('claude_ai_')):
        return False
    fingerprint_id = fingerprint(tool, event['tool_input'])
    grant = grant_for(route, approval)
    if event['cwd'] != '/var/lib/lhm-client-workspaces/claude/'+grant['client']+'/tasks/'+route:
        return False
    policy = trusted(ROOT / 'reads' / (route+'.json'))
    return (policy['approval'] == approval and policy['route'] == route
            and policy['client'] == grant['client'] and isinstance(policy['reads'],list)
            and fingerprint_id in policy['reads'])


def answer(route, session, approval, event):
    try:
        if permitted(route, session, approval, event):
            return {'hookSpecificOutput':{'hookEventName':'PermissionRequest','decision':{'behavior':'allow'}}}
    except (LookupError, TypeError, ValueError, AttributeError, OSError):
        pass
    return {}  # Normal Claude approval UI, never a blanket grant.


def settings(request, session, base):
    """For a new Planned Work session only. Never modify a shared settings file."""
    if not request.get('planned_work'):
        return str(base)
    route = request['request_id']
    approval = request['planned_work']['approval']
    if (request['provider'] != 'claude' or request.get('permission_ceiling') != 'prepare_for_review'
            or request.get('handoff_mode') != 'provider_conversation'
            or request['planned_work']['scope'] != SCOPE or not ROUTE.fullmatch(route)
            or not re.fullmatch('[a-f0-9]{64}',approval) or str(uuid.UUID(session)) != session
            or request.get('review_only_retry') or request.get('site_workspace')):
        return str(base)
    config = json.loads(base.read_text())
    if set(config) != {'permissions','allowedMcpServers'} or set(config['permissions']) != {'allow','ask'}:
        return str(base)
    # Inline only the known, nonsecret permission profile. Keep connector secrets out of argv.
    if any(not isinstance(i,dict) or not (
            (set(i) == {'serverName'} and re.fullmatch(r'[A-Za-z0-9_-]+',i['serverName']))
            or (set(i) == {'serverUrl'} and re.fullmatch(r'https://[A-Za-z0-9.-]+/[A-Za-z0-9_./-]*',i['serverUrl'])))
           for i in config['allowedMcpServers']):
        return str(base)
    if any(not isinstance(v,str) or not re.fullmatch(r'[a-zA-Z0-9_-]+',v)
           for group in config['permissions'].values() for v in group):
        return str(base)
    cmd = f'/usr/bin/python3 -IB {HOOK} check {route} {session} {approval}'
    config['hooks'] = {'PermissionRequest':[{'matcher':'^mcp__claude_ai_(Gmail|Google_Drive|GitHub)__',
        'hooks':[{'type':'command','command':cmd,'timeout':3}]}]}
    return json.dumps(config, separators=(',',':'))


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'issue':
        issue(sys.argv[2],sys.argv[3],json.load(sys.stdin))
    elif len(sys.argv) == 5 and sys.argv[1] == 'check':
        try:
            print(json.dumps(answer(*sys.argv[2:],json.loads(sys.stdin.buffer.read(131072)))))
        except (ValueError, RecursionError):
            print('{}')
    else:
        raise SystemExit('Expected issue or check')
