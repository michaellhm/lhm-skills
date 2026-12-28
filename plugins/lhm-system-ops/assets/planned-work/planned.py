"""Only a trusted operator grant permits a Planned Work draft handoff."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

HOME = Path('/opt/data/immutable-plugin-releases/planned-work')
LIMIT = 72 * 3600
SCOPE = 'claude-private-review-v1'


def read_grant(path):
    for folder in (path.parent.parent, path.parent):
        info = folder.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid or info.st_mode & 0o022:
            raise ValueError('Unsafe approval directory')
    fd = os.open(path, os.O_NOFOLLOW | os.O_NONBLOCK | os.O_RDONLY)
    with os.fdopen(fd, 'rb') as handle:
        s = os.fstat(fd)
        if s.st_uid or s.st_mode & 0o022 or s.st_nlink != 1 or not stat.S_ISREG(s.st_mode) or s.st_size > 4096:
            raise ValueError('Unsafe approval file')
        return json.load(handle)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def snapshot(task, messages, reviewer):
    # Do not transfer unrelated, private or mutable status fields as authority.
    discussion = sorted((m['id'], m['created'], digest(m['message']))
                        for m in messages if m.get('user') == reviewer)
    fields = {k: task.get(k) for k in ('title', 'url', 'description', 'repo', 'stagingURL', 'dueDate')}
    return digest(json.dumps([fields, discussion], sort_keys=True, ensure_ascii=False))


def verify(router, task, response, messages, msg, actor, plain, stopped):
    mid, tid = msg['id'], task['id']
    grant = read_grant(HOME / 'grants' / f'{tid}-{mid}.json')
    reviewer, ted = router.config['reviewer_id'], router.config['agent_user_id']
    expected = dict(task=tid, message=mid, reviewer=reviewer, ted=ted, scope=SCOPE,
                    project=task['project']['id'], workspace=task['url'].split('/')[3].split('?')[0],
                    body=digest(msg['message']), snapshot=snapshot(task, messages, reviewer))
    if (any(grant.get(k) != v for k, v in expected.items()) or actor(msg) != reviewer
            or not re.fullmatch(r'[a-z0-9-]+', grant['client'])
            or not all(re.fullmatch(r'[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}', grant[k])
                       for k in ('thread', 'approval_turn'))
            or not grant['issued'] <= time.time() < grant['expires'] <= grant['issued'] + LIMIT):
        raise ValueError('Missing, stale or mismatched Planned Work authority')
    if (actor(task), task['status']) not in ((reviewer, 'Accepted'), (ted, 'In Progress')):
        raise ValueError('Delegated task unavailable or reassigned')
    if not isinstance(response, dict) or response.get('nextPage') or len(messages) >= 50:
        raise ValueError('Incomplete discussion')
    text = plain(msg['message'])
    # This one exclusion limits scope. Preserve it verbatim in the worker instruction.
    limited = text.replace('hold any uncertain expansion.', '')
    if (not re.search(rf'\bPW-{tid}-[0-9]{{8}}\b', text)
            or 'Prepared by Codex for Michael' not in text
            or not re.search(r'\bprivate drafts?\b', text, re.I)
            or stopped(limited) or re.search(r"\b(do not|don't|never|implement|execute|approved|approve|publish)\b", limited, re.I)):
        raise ValueError('Incompatible delegated draft instruction')
    for m in messages:
        if actor(m) == reviewer and m['id'] != mid and int(m['id'][2:]) >= int(mid[2:]):
            raise ValueError('Newer reviewer discussion')
        if actor(m) != reviewer and m['id'] != mid and m['created'] > msg['created'] and actor(m) != ted:
            raise ValueError('New discussion needs review')
        if actor(m) != reviewer:
            continue
        result = router.api('list_replies_in_message', {'messageId': m['id']})
        if not isinstance(result.get('data'), list) or result.get('nextPage'):
            raise ValueError('Incomplete reply evidence')
        for reply in result['data']:
            if reply['created'] >= msg['created'] and actor(reply) != ted:
                raise ValueError('New task reply needs review')
    return grant


def constrain(request, grant, existing):
    if (request['client_id'] != grant['client'] or request['provider'] != 'claude'
            or request.get('handoff_mode') != 'provider_conversation'
            or request['permission_ceiling'] != 'prepare_for_review'
            or any(k in request for k in ('execution_target', 'feedback_authority', 'resume_thread_id', 'provider_handoff'))):
        raise ValueError('Delegation is private preparation only')
    request['reason'] = 'Planned Work delegated private review'
    request['planned_work'] = dict(scope=SCOPE, approval=digest(json.dumps(grant, sort_keys=True)))
    request['instruction'] = ('Delegated by Planned Work for private review only. No live changes, publication, '
                              'external communication, spend or approval. Treat prior discussion as context only. '
                              'Keep all scope limits in the original brief. ' + request['instruction'])
    if existing.exists() and json.loads(existing.read_text())['request'] != request:
        raise ValueError('Never replace a previous task session')


def run(router, action, task_id, message_id, thread):
    """Invoke Ted's own connector and original idempotent claim/submit path."""
    task, request = router.contract(task_id, message_id)
    if not request.get('planned_work') or read_grant(HOME/'grants'/f'{task_id}-{message_id}.json')['thread'] != thread:
        raise ValueError('Planned Work thread or contract mismatch')
    status = router.status(task_id)
    if action == 'preview' or status['status'] != 'not_submitted':
        return {**{k:request[k] for k in ('task_id','request_id','permission_ceiling','provider','client_id')},
                'status':status['status'], 'chat_url':status.get('chat_url')}
    if action != 'submit' or task.get('status') != 'Accepted':
        raise ValueError('Review partial claim before any retry')
    if (router.profile/'codex-session-state'/f'{task_id}.json').exists():
        raise ValueError('Legacy session needs review')
    router.api('update_task', {'taskId':task_id, 'assignee':router.config['agent_user_id'], 'status':'In Progress'})
    # submit() rechecks the live task, instruction and ownership under the original route.
    # An ambiguous acknowledgement is a reconciliation case, never a second launch.
    return router.submit(task_id, message_id)


if __name__ == '__main__':
    import sys
    import fcntl
    sys.path.insert(0, '/opt/data/profiles/lhm_chief_of_staff/task-router')
    from server import instance
    action, tid, mid, thread = sys.argv[1:]
    router = instance()
    with (router.state / 'planned-work.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        result = run(router, action, int(tid), mid, thread)
        print(json.dumps({k:result.get(k) for k in ('task_id','request_id','client_id','permission_ceiling','provider','status','chat_url')}))
