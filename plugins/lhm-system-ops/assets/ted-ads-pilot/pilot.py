"""Bound supervisor for Ted's single approved Google Ads Chrome pilot."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROUTER = Path('/usr/local/libexec/lhm-task-router')
STATE = Path('/var/lib/lhm-ted-ads-pilot')
CONFIG = Path('/etc/lhm-ted-ads-pilot.json')
WORK = Path('/var/lib/lhm-task-router')
HOME = Path('/home/claudeworker')
HELPER = HOME/'workspaces/google_ads_mcp-v24'
sys.path.extend([str(ROUTER/'closeout'), str(ROUTER)])


class LoginStopped(Exception):
    pass


class Guard(Exception):
    pass


def require(value, reason):
    if not value:
        raise Guard(reason)


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def atomic(path, data):
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as f:
        json.dump(data, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def run(cmd, timeout=65, cwd='/'):
    p = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, cwd=cwd,
                       timeout=timeout, check=True, text=True)
    return json.loads(p.stdout)


# Use the existing Ted identity. Disallow even unrelated edits to this task
# during the pilot. The original router checks newer human stop messages too.
DISCUSSION = """
import sys,json,hashlib
sys.path.insert(0, '/opt/data/profiles/lhm_chief_of_staff/task-router')
from server import instance
from router import actor
r=instance()
tid,mid=int(sys.argv[1]),sys.argv[2]
api=r.api
if api('get_current_user',{})['id']!=r.config['agent_user_id']: raise ValueError()
t=api('get_task',{'taskId':tid})
d=api('list_messages_in_task',{'taskId':tid,'limit':50})
if t['id']!=tid or d.get('nextPage') or len(d['data'])>=50: raise ValueError()
msg,=[m for m in d['data'] if m['id']==mid]
if actor(msg)!=r.config['reviewer_id']: raise ValueError()
rows=[]
for m in d['data']:
 replies=api('list_replies_in_message',{'messageId':m['id']})
 if replies.get('nextPage') or len(replies['data'])>=50: raise ValueError()
 for item in [m]+replies['data']:
  rows.append((m['id'],item['id'],actor(item),item['message']))
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
print(json.dumps([t['updated'],digest(msg['message']),digest(json.dumps(sorted(rows)))]))
"""


def verify_discussion(c):
    v = run(['docker','exec','--user','hermes','hermes','/opt/hermes/.venv/bin/python',
             '-B','-c',DISCUSSION,str(c['task']),c['followup']])
    require(v == c['discussion'], 'discussion_changed')


def ads(c):
    return run(['runuser','-u','claudeworker','--',str(HELPER/'.venv/bin/python'),
                '-B',str(HERE/'read_ads.py'),c['customer'],c['manager'],c['conversion'],
                c['campaign']], cwd=HELPER, timeout=45)


def primary(c, rows):
    a, b = rows
    require(all(str(x['customer.id']) == c['customer'] and
                x['customer.descriptive_name'] == c['name'] for x in rows), 'wrong_customer')
    require(str(a['conversion_action.id']) == c['conversion'] and
            a['conversion_action.name'] == c['label'] and
            a['conversion_action.type'] == 'UNIVERSAL_ANALYTICS_GOAL' and
            a['conversion_action.status'] == 'ENABLED' and
            type(a['conversion_action.primary_for_goal']) is bool, 'conversion_changed')
    require(str(b['campaign.id']) == c['campaign'] and
            b['campaign_budget.amount_micros'] == c['budget'] and
            b['campaign.target_spend.cpc_bid_ceiling_micros'] == c['cap'], 'campaign_changed')
    return a['conversion_action.primary_for_goal']


def approval(c, plan):
    expected = dict(account=c['customer'], conversion=c['conversion'],
                    action='primary_to_secondary', via='hermes_chrome',
                    approval=c['followup'], require_identity_and_editability=True, max_saves=1)
    require(json.dumps(plan,sort_keys=True)==json.dumps(expected,sort_keys=True),'plan_changed')


def route(c, full=False):
    from host_closeout import read_file as read
    import ads_closeout
    from findings import binding
    rid = c['request']
    require(re.fullmatch(r'ted-route-[1-9]\d*-dm[1-9]\d*',rid) and
            rid.split('-')[2]==str(c['task']), 'wrong_request')
    d = WORK/rid
    saved = json.loads(read(d/'request.json'))
    require(sha(json.dumps(saved,sort_keys=True)) == c['request_hash'], 'request_changed')
    live = ads_closeout.snapshot(rid)
    require(live[2:] == ['In Progress',82491,82491], 'ownership_changed')
    require(ads_closeout.validate(live,rid,c['session']) == saved and
            saved['client_id']==c['client'] and saved['task_id']==c['task'], 'route_changed')
    if full:
        verify_discussion(c)
    rc = json.loads(read(d/'receipt.json'))
    require(rc.get('thread_id')==c['thread'] and rc.get('request_id')==rid and
            rc.get('session_verified') is True, 'conversation_changed')
    # Access the worker's own files only as that worker.
    task = Path('/var/lib/lhm-client-workspaces/claude')/c['client']/'tasks'/rid
    proof = run(['runuser','-u','claudeworker','--','/usr/bin/python3','-I','-B','-c',
        "import sys,json;sys.path.insert(0,sys.argv[1]);from claude_guard import transcript;"
        "from dispatch import read;from pathlib import Path;"
        "d=Path(sys.argv[2]);p=transcript(d,sys.argv[3]);"
        "print(json.dumps([bool(p),json.loads(read(d/'drafts/ga03-request-02.json',2048))]))",
        str(ROUTER),str(task),c['thread']])
    require(proof[0], 'saved_conversation_missing')
    approval(c,proof[1])
    if rc.get('status')!='interactive' or rc.get('expires_at',0)<=time.time()+120:
        return False
    require(binding(saved,read) == (c['thread'],c['session']) and
            rc.get('permission_ceiling')=='provider_tool_approval' and
            not (d/'interactive-recovery.json').exists(), 'session_changed')
    return int(rc['expires_at'])


def assess(c,s,live,rows):
    if not primary(c,rows):
        return 'secondary_verified'
    if s.get('attempt'):
        return 'uncertain_save_review'
    if not live:
        return 'resume_original_required'
    return 'waiting_for_google'



TIMER='lhm-ted-ads-pilot.timer'
LIFECYCLE = """
import sys,json
sys.path.insert(0, '/opt/data/profiles/lhm_chief_of_staff/task-router')
from server import instance
from router import actor
r=instance()
if r.api('get_current_user',{})['id']!=82491: raise ValueError()
t=r.api('get_task',{'taskId':int(sys.argv[1])})
print(json.dumps([t['id'], t['status'], bool(t.get('archived')), actor(t), t.get('updated')]))
"""


def lifecycle(c):
    task,status,archived,owner,updated=run([
        'docker','exec','--user','hermes','hermes','/opt/hermes/.venv/bin/python',
        '-B','-c',LIFECYCLE,str(c['task'])],timeout=35)
    require(task==c['task'],'wrong_task')
    if archived:
        raise Guard('task_archived')
    if status in ('Complete','Cancelled','Decline'):
        raise Guard('task_'+status.lower())
    require(status=='In Progress' and owner==82491,'ownership_changed')
    require(updated and updated==c['discussion'][0],'task_updated')


def terminal(s):
    return bool(s.get('complete') or s.get('hold') or s.get('phase')=='pilot_expired')


def publish(c,s):
    # Terminal state is already durable. Disarm even on projection failure.
    try:
        project(c,s)
    finally:
        if terminal(s):
            subprocess.run(['systemctl','disable','--now',TIMER],check=True,timeout=30)


def observe(c,s):
    # A lightweight observation cannot authorise a browser action. Re-run
    # the complete contract every 30 min and in console. Drift pauses the pilot.
    now=int(time.time())
    if (s.get('phase') not in ('waiting_for_google','browser_review_required',
                               'resume_original_required','uncertain_save_review')
            or not 0<=now-s.get('full_check_at',0)<1800):
        return check(c,s,True)
    lifecycle(c)
    if not primary(c,ads(c)):
        s.update(complete=True,verified_at=now)
        return 'secondary_verified'
    if s.get('attempt'):
        return 'uncertain_save_review'
    if s.get('lease_until',0)<=now+120:
        return 'resume_original_required'
    return s['phase']


def check(c,s,full=False):
    if full:
        lifecycle(c)
    live = route(c,full)
    state = assess(c,s,live,ads(c))
    if full:
        s['full_check_at']=int(time.time())
        s['lease_until']=live if type(live) is int else 0
    if state=='secondary_verified':
        s['verified_at']=int(time.time())
    return state


def record(s, phase):
    stamp=int(time.time())
    if s.get('phase')!=phase:
        s['history']=(s.get('history',[])+[[stamp,phase]])[-40:]
    s.update(phase=phase,checked_at=stamp)
    atomic(STATE/'state.json',s)
    print(phase,flush=True)


def reserve(s):
    require(not s.get('attempt'), 'uncertain_save_review')
    # Durable, exclusive, independent of the mutable checkpoint. A crash
    # before the click costs a manual review, never a second write.
    with (STATE/'save.once').open('x') as f:
        f.write(str(int(time.time())))
        f.flush()
        os.fsync(f.fileno())
    s['attempt']=True
    record(s,'save_reserved')


def step(c,s,mode):
    if s.get('complete'):
        return 'secondary_verified'
    if time.time()>=c['until']:
        return 'pilot_expired'
    require(not s.get('hold'), s.get('hold','hold'))
    phase=observe(c,s) if mode=='tick' else check(c,s,True)
    if phase=='secondary_verified':
        s['complete']=True
    if mode=='tick' and phase=='waiting_for_google' and s.get('phase')=='browser_review_required':
        return 'browser_review_required'
    if mode in ('tick','stage') or phase!='waiting_for_google':
        return phase
    require(time.time()+180<c['until'],'pilot_expired')
    from browser import Session
    # The console owns the supervisor lock while waiting. Keep read-only checks
    # live in that process, even if nobody responds to the login prompt.
    def heartbeat():
        require(time.time()+120 < c['until'], 'pilot_expired')
        phase=observe(c,s)
        if phase=='secondary_verified':
            s.update(complete=True,verified_at=int(time.time()))
        if phase!='waiting_for_google':
            raise LoginStopped(phase)
        record(s,phase)
        project(c,s)

    with Session(c,attended=mode=='console') as ui:
        if mode=='probe':
            return ui.probe()
        record(s,'waiting_for_google')
        try:
            require(ui.ready(heartbeat), 'manual_login_incomplete')
        except LoginStopped as stop:
            return str(stop)
        # The account, owner, task and lease can change during attended login.
        phase=check(c,s,True)
        if phase!='waiting_for_google':
            if phase=='secondary_verified':
                s.update(complete=True,verified_at=int(time.time()))
            return phase
        require(time.time()+120<c['until'],'pilot_expired')
        # Prepare only an exact per-action radio. Neither a goal-wide
        # dropdown nor an immediate-apply control is accepted.
        if not ui.prepare():
            return 'browser_review_required'
        phase=check(c,s,True)
        if phase!='waiting_for_google':
            if phase=='secondary_verified':
                s.update(complete=True,verified_at=int(time.time()))
            return phase
        require(ui.confirm(), 'browser_review_required')
        require(time.time()+120<c["until"],"pilot_expired")
        reserve(s)
        ui.save_once()
    for delay in (5,15,30):
        time.sleep(delay)
        if not primary(c,ads(c)):
            s.update(complete=True,verified_at=int(time.time()))
            return 'secondary_verified'
    return 'uncertain_save_review'



def project(c,s):
    # Non-authoritative, task-bound view. Never write through a mutable symlink.
    import stat
    view={k:c[k] for k in ('task','request','thread','until')}
    view.update(provider='claude',phase=s['phase'],checked_at=s['checked_at'],stopped=terminal(s),
                save_reserved=bool(s.get('attempt')),verified_at=s.get('verified_at'),
                action='GA-03 only. Preserve the existing session. No automatic resubmission.')
    dest='/home/hermes/.hermes/profiles/lhm_chief_of_staff/task-router-state'
    fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
    name='.ted-ads-'+os.urandom(12).hex()
    try:
        for part in Path(dest).parts[1:]:
            child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd)
            fd=child
        info=os.fstat(fd)
        require(stat.S_ISDIR(info.st_mode) and info.st_uid==10000, 'profile_changed')
        f=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
        with os.fdopen(f,'w') as stream:
            json.dump(view,stream)
            os.fchown(f,0,10000)
            os.fchmod(f,0o640)
            stream.flush()
            os.fsync(f)
        os.replace(name,'ted-ads-pilot.status',src_dir_fd=fd,dst_dir_fd=fd)
    finally:
        os.close(fd)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['tick','stage','probe','console','status'])
    mode=p.parse_args().mode
    os.umask(0o077)
    if mode=='status':
        print((STATE/'state.json').read_text())
        return
    with (STATE/'lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print('already_running')
            return
        c=json.loads(CONFIG.read_text())
        key=sha(json.dumps(c,sort_keys=True))
        path=STATE/'state.json'
        s=json.loads(path.read_text()) if path.exists() else {'binding':key}
        require(s['binding']==key,'binding_changed')
        if (STATE/'save.once').exists():
            s['attempt']=True
        if terminal(s):
            if mode!='stage':
                publish(c,s)
            print(s['phase'])
            if mode!='tick' and not s.get('complete'):
                raise SystemExit(1)
            return
        try:
            phase=step(c,s,mode)
            s['failures']=0
        except Guard as err:
            phase=str(err)
            if phase not in ('manual_login_incomplete','browser_review_required'):
                s['hold']=phase
        except Exception as err:
            s['failures']=s.get('failures',0)+1
            phase='uncertain_save_review' if s.get('attempt') else 'check_failed'
            print(type(err).__name__,file=sys.stderr)
            if s['failures']>=3:
                s['hold']='operator_review'
                phase='operator_review'
        record(s,phase)
        if mode!='stage':
            publish(c,s)
        if mode!='tick' and phase not in ('waiting_for_google','secondary_verified'):
            raise SystemExit(1)


if __name__=='__main__':
    main()
