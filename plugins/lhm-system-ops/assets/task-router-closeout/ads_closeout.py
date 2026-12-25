"""A final Ads implementation receipt is distinct from an earlier findings handoff."""
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from findings import binding, discussion, ensure, digest, norm, summary, WORK

# Use the original router contract, including its current reviewer, freshness,
# human stop, client, provider and instruction checks. Never modify its state.
CHECK = """
import sys,json
sys.path.insert(0, '/opt/data/profiles/lhm_chief_of_staff/task-router')
from server import instance
from router import actor
r=instance()
ident=sys.argv[1]
saved=json.loads((r.state/(ident.split('-')[2]+'.json')).read_text())['request']
if saved['request_id']!=ident or saved['provider']!='claude':
    raise ValueError('Wrong admission')
task,current=r.contract(saved['task_id'],saved['instruction_message_id'])
if (r.config['clients'].get(saved['client_id'])!=saved['client']
    or saved['reviewer_id']!=r.config['reviewer_id'] or task.get('archived')
    or task.get('project',{}).get('id')!=49020):
    raise ValueError('Out of scope')
print(json.dumps([saved,current,task['status'],actor(task),r.config['agent_user_id']]))
"""


def routing_only(original, current, session_url):
    # Only the two known handoff labels and a single bound session URL can change.
    old = norm(original)
    new = norm(current)
    if old == new:
        return True
    if session_url not in old.split() and new.split().count(session_url) == 1:
        new = ' '.join(v for v in new.split() if v != session_url)
    for key, before, after in [('workflow_state', 'prepared', 'ready-for-review'),
                               ('approval_status', 'pending-michael', 'pending-human')]:
        token = key + '=' + before
        if old.count(key+'=') == new.count(key+'=') == 1 and token in old:
            new = re.sub(r'(?<!\S)' + key + '=' + after + r'(?=;|\s|$)', token, new)
    return old == new


def validate(snapshot, ident, session_url):
    req, live, status, owner, ted = snapshot
    ensure(req['request_id'] == ident and req['provider'] == 'claude'
           and req.get('reviewer_id') == 36398 and ted != 36398
           and req.get('handoff_mode') == 'provider_execution'
           and req.get('permission_ceiling') == 'provider_tool_approval'
           and not any(req.get(k) for k in ('review_only_retry','feedback_authority','execution_target','site_workspace'))
           and req['task_url'].startswith('https://app.basicops.com/481630853364967730?')
           and 'service=google-ads;' in req['description']
           and 'google ads' in req['title'].lower(), 'Only approved Michael Ads work is eligible')
    ensure((owner, status) in ((ted,'In Progress'),(36398,'Under Review')),
           'Task closed, paused or reassigned')
    ensure(set(live) == set(req) and all(live[k] == v for k,v in req.items() if k!='description')
           and routing_only(req['description'], live['description'], session_url),
           'Task scope or instruction changed. Review before proceeding.')
    return req


def snapshot(ident):
    result = subprocess.run(['docker','exec','--user','hermes','hermes',
                             '/opt/hermes/.venv/bin/python','-c',CHECK,ident],
                            capture_output=True,text=True,timeout=50)
    ensure(result.returncode == 0, 'Live instruction, client or stop check failed')
    return json.loads(result.stdout)


def verified_session(host, ident, thread):
    req = json.loads(host.read_file(WORK/ident/'request.json'))
    receipt = json.loads(host.read_file(WORK/ident/'receipt.json'))
    ensure(req.get('request_id') == ident and receipt.get('permission_ceiling') == 'provider_tool_approval'
           and receipt.get('expires_at',0) > time.time(), 'Execution session expired or read-only')
    recovery = WORK/ident/'interactive-recovery.json'
    if recovery.exists():
        ensure(not json.loads(host.read_file(recovery)).get('review_only_retry'), 'Review-only recovery')
    actual, url = binding(req, host.read_file)
    ensure(actual == thread, 'Conversation changed')
    live = snapshot(ident)
    ensure(validate(live,ident,url) == req, 'Task or client changed')
    return req, url, live


def verify_prior(host, req, thread, url, ted, rows, content):
    from router import actor
    ident = req['request_id']
    ids = set()
    for kind in ('findings','supervised'):
        path = host.ROOT/(ident+'.'+kind+'.json')
        if not path.exists():
            continue
        rec = json.loads(host.read_file(path))
        ensure((kind=='supervised' or rec.get('status')=='verified')
               and all(rec.get(k)==req[k] for k in ('client_id','task_url','task_id','request_id','instruction_sha256'))
               and rec.get('thread_id')==thread and rec.get('session_url')==url,
               'Uncertain or mismatched prior findings')
        matches = [m for m in rows if m.get('id')==rec.get('message_id')]
        ensure(len(matches)==1 and actor(matches[0])==ted, 'Missing prior findings')
        body = norm(host.text_body(matches[0]['message']))
        ensure(digest(body)==rec.get('body_sha256') and norm(content.decode()) not in body,
               'Earlier findings changed or duplicate')
        ids.add(rec['message_id'])
    ensure(len(ids)<=1, 'Conflicting prior findings')
    ensure(any(m.get('id')==req['instruction_message_id'] and actor(m)==req['reviewer_id'] for m in rows),
           'Missing personal instruction')
    for m in rows:
        if m.get('id') in ids:
            continue
        body = host.text_body(m['message'])
        ensure('LHM task close-out: '+ident not in body and 'Ted review • '+ident not in body
               and norm(content.decode()) not in norm(body), 'Prior delivery needs reconciliation')


def finalize(host, ident, args):
    # Called only under the original exclusive broker lock. The CLI binds the thread.
    ensure(set(args)=={'thread','report'}, 'Expected the current session and one report')
    thread = args['thread']
    content = ('Google Ads implementation review\n\n'+summary(args['report'])).encode()
    req, url, live = verified_session(host,ident,thread)
    sys.path.insert(0,str(host.ROUTER))
    from router import actor
    tid = req['task_id']
    sha = hashlib.sha256(content).hexdigest()
    basic = host.ROOT/(ident+'.basicops.json')
    knowledge = host.ROOT/(ident+'.knowledge.json')
    def refresh():
        ensure(verified_session(host,ident,thread)==(req,url,live), 'Authority changed during close-out')
        task = host.api('get_task',{'taskId':tid})
        ensure(task.get('id')==tid and task.get('url')==req['task_url']
               and task.get('status')==live[2] and actor(task)==live[3]
               and host.api('get_current_user',{})['id']==live[4], 'Task or posting identity changed')
    if not basic.exists():
        ensure(not knowledge.exists() and host.knowledge_read(host.remote_note(req)) is None,
               'Existing note requires reconciliation')
        verify_prior(host,req,thread,url,live[4],discussion(host.api,tid),content)
        refresh()
        host.post(req,content,basic)
    else:
        prior = json.loads(host.read_file(basic))
        ensure(prior.get('sha256')==sha, 'Different report already reserved')
        if prior.get('status')!='verified':
            ensure(prior.get('attempted') is True, 'Uncertain receipt')
            host.post(req,content,basic)  # attempted marker prevents another send
    host.verify_basicops_receipt(req,content)
    refresh()
    if knowledge.exists():
        rec = json.loads(host.read_file(knowledge))
        note = host.knowledge_read(host.remote_note(req))
        ensure(rec.get('status')=='verified' and rec.get('sha256')==sha and note
               and rec.get('knowledge_path')==host.remote_note(req)
               and hashlib.sha256(note).hexdigest()==rec.get('note_sha256'), 'Prior note changed')
    else:
        rec = host.write_note(req,content,knowledge)
    return {'status':'verified','message_id':json.loads(host.read_file(basic))['message_id'],
            'sha256':sha, 'knowledge_path':rec['knowledge_path'], 'task_completion':'unchanged'}
