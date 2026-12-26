"""Ted operator only. One verified Ads task, account, target and read per invocation."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
PILOT = Path('/usr/local/libexec/lhm-ted-ads-pilot/current')
ROUTES = {'conversion': ('conversions/detail/settings', 'ctId'),
          'script': ('bulk/scripts/edit', 'scriptId'),
          'assets': ('assets', None)}
WORKFLOW = 'google-ads-orchestrator'


class Stop(Exception):
    pass


def require(ok, why):
    if not ok:
        raise Stop(why)


def validate(j):
    for value, pattern in [(j.task, r'[1-9][0-9]{0,15}'), (j.customer, r'[0-9]{10}'),
                           (j.ocid, r'[1-9][0-9]{0,18}'), (j.target, r'[1-9][0-9]{0,18}'),
                           (j.action, r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}')]:
        require(re.fullmatch(pattern, value), 'invalid_job')
    require(j.screen in ROUTES, 'unsupported_screen')
    if j.screen == 'assets':
        require(j.target == j.customer, 'account_scope_only')
    if j.preview:
        require(not j.request and not j.thread, 'mixed_authority')
    else:
        require(re.fullmatch('ted-route-'+j.task+r'-dm[1-9][0-9]*', j.request or '')
                and re.fullmatch(r'[a-zA-Z0-9_-]{8,100}', j.thread or ''), 'wrong_session')


def url(j):
    path, field = ROUTES[j.screen]
    params = dict(ocid=j.ocid, ascid=j.ocid)
    if field:
        params[field] = j.target
    return 'https://ads.google.com/aw/' + path + '?' + urlencode(params)


# Only a non-sensitive projection crosses the existing Ted API boundary.
LOOKUP = """
import json,sys
sys.path.insert(0,'/opt/data/profiles/lhm_chief_of_staff/task-router')
from server import instance
r=instance()
if r.api('get_current_user',{})['id']!=r.config['agent_user_id']: raise ValueError()
t=r.api('get_task',{'taskId':int(sys.argv[1])})
registry=json.load(open('/opt/data/profiles/lhm_brain/config/google-ads-clients.json'))['clients']
(slug,c),=[(k,v) for k,v in registry.items() if v['customer_id']==sys.argv[2]]
print(json.dumps(dict(task=t['id'],title=t['title'],project=t['project']['id'],
    service='service=google-ads;' in t['description'], status=t['status'],updated=t['updated'],
    owner=t['assignee']['id'],archived=t.get('archived',False),reviewer=r.config['reviewer_id'],
    slug=slug,name=c['name'],customer=c['customer_id'],manager=c['manager_id'])))
"""


def check_account(j, info):
    name = info['name']
    require(re.fullmatch('[a-z0-9-]{1,90}', info['slug']) and
            info['customer'] == j.customer and re.fullmatch('[0-9]{10}', info['manager'])
            and 1 < len(name) <= 120 and info['task'] == int(j.task) and info['updated']
            and info['project'] == 49020 and info['service'] and not info['archived']
            and info['title'].casefold().startswith(name.casefold()+': google ads')
            and info['reviewer'] == 36398, 'account_or_task_mismatch')
    if j.preview:
        require(info['owner'] == info['reviewer'] and info['status'] == 'Accepted',
                'preview_requires_active_reviewer_task')


def packet(j):
    return dict(workflow=WORKFLOW, intent='inspect', task=int(j.task), action=j.action,
                screen=j.screen, customer=j.customer, target=j.target)


def snapshot(j, pilot):
    info = pilot.run(['docker','exec','--user','hermes','hermes','/opt/hermes/.venv/bin/python',
                      '-B','-c',LOOKUP,j.task,j.customer],timeout=45)
    check_account(j, info)
    if j.preview:
        return info
    import host_closeout
    import ads_closeout
    req, _, _ = ads_closeout.verified_session(host_closeout, j.request, j.thread)
    require(req['client_id'] == info['slug'] and req['task_id'] == int(j.task)
            and req['title'] == info['title'], 'request_changed')
    # A request is data, never authority. Check it as the worker, never as root.
    task = Path('/var/lib/lhm-client-workspaces/claude')/info['slug']/'tasks'/j.request
    requested = pilot.run(['runuser','-u','claudeworker','--','/usr/bin/python3','-I','-B','-c',
        "import sys,json;sys.path.insert(0,sys.argv[1]);from dispatch import read;"
        "from pathlib import Path;print(json.dumps(json.loads(read(Path(sys.argv[2]),2048))))",
        str(pilot.ROUTER),str(task/'drafts'/('ted-ads-'+j.action+'.json'))])
    require(requested == packet(j), 'packet_changed')
    return info


def trusted(path):
    return path.stat().st_uid == 0 and not path.stat().st_mode & 0o022


def check_enrolment(pilot, desktop):
    c = json.loads(pilot.CONFIG.read_text())
    s = json.loads((pilot.STATE/'state.json').read_text())
    require(s.get('complete') is True and s.get('phase') == 'secondary_verified'
            and s['binding'] == pilot.sha(json.dumps(c,sort_keys=True))
            and desktop.enrolled(c) and desktop.LIMIT == 3600, 'profile_not_ready')


def inspect(j, info, browser, desktop):
    # Reuse the isolated, policy-bound systemd transport only. No pilot editor.
    class Reader:
        seq = 0
        rpc = browser.Session.rpc
        tool = browser.Session.tool
        __exit__ = browser.Session.__exit__

    reader = Reader()

    def evaluate(code):
        result = reader.tool('browser_evaluate',{'function':code})
        line, = [i['text'].splitlines()[1] for i in result['content']
                 if i.get('text','').startswith('### Result\n')]
        return json.loads(line)

    reader.proc = subprocess.Popen(desktop.command(True),stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    try:
        reader.rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},
                   clientInfo=dict(name='ted-ads-orchestrator',version='1')))
        reader.rpc('notifications/initialized',{},notify=True)
        if j.via_manager:
            manager = 'https://ads.google.com/aw/accounts?'+urlencode(dict(ocid=j.ocid,ascid=j.ocid))
            reader.tool('browser_navigate',{'url':manager})
            resolve = '() => ('+(HERE/'resolve.js').read_text()+')('+json.dumps({
                'name':info['name'],'manager':info['manager'],'customer':j.customer,'ocid':j.ocid})+')'
            for attempt in range(24):
                child = evaluate(resolve)
                if child in ('login','blocked'):
                    raise Stop(child)
                if re.fullmatch('[1-9][0-9]{0,18}',child) and child != j.ocid:
                    j.ocid = child
                    break
                if child in ('no_anchor','no_row','child_link_unverified','name_only') and attempt > 6:
                    raise Stop(child)
                time.sleep(1)
            else:
                raise Stop(child if child in ('manager_unverified','name_only','customer_not_visible',
                           'child_link_unverified','route_mismatch','paging','scrolling') else 'unverified')
        code = '() => ('+(HERE/'inspect.js').read_text()+')('+json.dumps({
            'name': info['name'], 'customer': j.customer, 'manager': info['manager'], 'url': url(j), 'screen': j.screen,
            'target': j.target})+')'
        reader.tool('browser_navigate',{'url':url(j)})
        deadline = time.monotonic()+90
        previous = None
        while time.monotonic() < deadline:
            status = evaluate(code)
            if status in ('login','wrong_customer','blocked','manager_and_customer','manager_only'):
                raise Stop(status)
            if status == previous and status in {
                'conversion': ('count_every','count_one'),
                'script': ('script_screen_only',),
                'assets': ('assets_screen_only',)
            }[j.screen]:
                return status
            previous = status
            time.sleep(2)
        raise Stop(previous if previous in ('route_mismatch','account_unverified','count_unverified',
                                             'entity_unverified') else 'unverified')
    finally:
        reader.__exit__()


def run(j):
    validate(j)
    require(os.geteuid() == 0 and sys.flags.isolated, 'ted_operator_required')
    root = PILOT.resolve(strict=True)
    require(all(trusted(x) for x in (HERE, HERE/'inspect.js', HERE/'ted_inspect.py', HERE/'resolve.js',
                root, root/'pilot.py',root/'desktop_session.py',root/'browser.py')),
            'untrusted_install')
    sys.path.insert(0,str(root))
    import pilot
    import desktop_session as desktop
    import browser
    with (pilot.STATE/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        check_enrolment(pilot, desktop)
        start = snapshot(j, pilot)
        value = inspect(j, start, browser, desktop)
        require(snapshot(j, pilot) == start, 'task_changed')
        check_enrolment(pilot, desktop)
        return dict(packet(j), status='read_only', observation=value, observed_at=int(time.time()))


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for field in ('task','customer','action','ocid','screen','target'):
        p.add_argument('--'+field,required=True)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--preview',action='store_true')
    group.add_argument('--request')
    p.add_argument('--thread')
    p.add_argument('--via-manager',action='store_true')
    j = p.parse_args()
    os.umask(0o077)
    signal.alarm(480)
    try:
        print(json.dumps(run(j)))
    except Stop as e:
        print(json.dumps(dict(status='blocked', reason=str(e))))
        return 1
    except Exception as e:
        print(json.dumps(dict(status='blocked', reason=type(e).__name__)))
        return 1


if __name__ == '__main__':
    sys.exit(main())
