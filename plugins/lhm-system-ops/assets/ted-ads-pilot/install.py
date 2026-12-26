"""Install one immutable supervisor release. No user, credential or router permission changes."""
from pathlib import Path
import datetime as dt
import fcntl
import shutil
from pilot import terminal, sha
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
import overlay

SRC=Path(__file__).resolve().parent
P=Path('/home/hermes/.hermes/profiles/lhm_chief_of_staff')
SERVER=P/'task-router/server.py'
VIEW=P/'task-router-state/ted-ads-pilot.status'
UNIT='lhm-ted-ads-pilot'
SYSTEM=Path('/etc/systemd/system')
BASE=Path('/usr/local/libexec')/UNIT
STATE=Path('/var/lib')/UNIT
LINK=BASE/'current'
CONFIG=Path('/etc')/(UNIT+'.json')
SERVICE=SYSTEM/(UNIT+'.service')
TIMER=SYSTEM/(UNIT+'.timer')
BACKUP=SRC/'before'
SAVED=BACKUP/'server.py'


def check(ok,err):
    if not ok:
        raise ValueError(err)


def cmd(*args):
    subprocess.run(args,check=True,timeout=200)


def replace(path,content,metadata):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as out:
        out.write(content)
        os.fchown(out.fileno(),metadata.st_uid,metadata.st_gid)
        os.fchmod(out.fileno(),stat.S_IMODE(metadata.st_mode))
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name,path)


def rollback():
    old=SAVED.read_bytes()
    check(SERVER.read_bytes() in (old,overlay.patched(old)), 'Ted source changed since install')
    if TIMER.exists():
        cmd('systemctl','disable','--now',TIMER.name)
    if SERVICE.exists():
        cmd('systemctl','stop',SERVICE.name)
    replace(SERVER,old,SERVER.stat())
    if LINK.is_symlink():
        check(LINK.resolve()==SRC,'Different pilot release active')
        LINK.unlink()
    for f in (SERVICE,TIMER,CONFIG):
        if f.exists():
            f.rename(BACKUP/f.name)
    cmd('systemctl','daemon-reload')
    print('Restored prior router. Retained the checkpoint and any save reservation.')


def utc(t):
    return dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')


def calendar(start,until):
    check(start<until<=start+72*3600,'Invalid pilot duration')
    # Finite UTC schedule across reboots. No rescheduling the deadline on upgrade.
    hours={}
    for t in range(start-start%300+300,until,300):
        if until-t<30:
            continue
        hours.setdefault(utc(t)[:14],[]).append(utc(t)[14:16])
    timer='[Unit]\nDescription=Ted bounded read-only checks\n[Timer]\nAccuracySec=1s\nPersistent=yes\n'
    for hour,mins in hours.items():
        timer+='OnCalendar='+hour+','.join(mins)+':00 UTC\n'
    return timer+'OnCalendar='+utc(until+1)+'\n[Install]\nWantedBy=timers.target\n'


def switch(target):
    temp=BASE/('.switch-'+os.urandom(8).hex())
    temp.symlink_to(target)
    os.replace(temp,LINK)


def upgrade():
    # Only the original immutable pilot can be updated by this migration.
    prev=BASE/'9d1146e040ee1ff0ba4e68f791443f084e00e6cc'
    check(LINK.resolve()==prev and not BACKUP.exists(),'Existing pilot release mismatch')
    old=(prev/'before/server.py').read_bytes()
    prior=SERVER.read_bytes()
    new=overlay.patched(old)
    check(prior==new.replace(b">900 and not view.get('stopped')",b'>5400'),'Status source changed')
    cfg=json.loads(CONFIG.read_text())
    timer=calendar(int(time.time()),cfg['until'])
    cmd('/usr/bin/python3','-B','-m','unittest','-q')
    cmd('systemctl','is-active','--quiet',TIMER.name)
    with (STATE/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        state=json.loads((STATE/'state.json').read_text())
        check(not terminal(state),'Pilot is stopped')
        check(state['binding']==sha(json.dumps(cfg,sort_keys=True)),'Config drift')
        BACKUP.mkdir(mode=0o700)
        SAVED.write_bytes(old)
        shutil.copyfile(TIMER,BACKUP/'prior.timer')
        (BACKUP/'prior.py').write_bytes(prior)
        cmd('systemctl','stop',TIMER.name)
        try:
            replace(TIMER,timer.encode(),TIMER.stat())
            cmd('systemd-analyze','verify',str(TIMER))
            check(SERVER.read_bytes()==prior,'Concurrent router update')
            replace(SERVER,new,SERVER.stat())
            switch(SRC)
            cmd('systemctl','daemon-reload')
            cmd('systemctl','start',TIMER.name)
        except BaseException:
            switch(prev)
            if SERVER.read_bytes()==new:
                replace(SERVER,prior,SERVER.stat())
            replace(TIMER,(BACKUP/'prior.timer').read_bytes(),TIMER.stat())
            cmd('systemctl','daemon-reload')
            cmd('systemctl','start',TIMER.name)
            raise


def install(path):
    check(path.stat().st_uid==0 and path.stat().st_mode & 0o077==0,'Operator-only enrolment required')
    for p in (LINK,CONFIG,SERVICE,TIMER,BACKUP,STATE,VIEW):
        check(not p.is_symlink() and not p.exists(),'Existing pilot or state. Inspect before install.')
    old=SERVER.read_bytes()
    check(not SERVER.is_symlink() and SERVER.stat().st_uid==0,'Unexpected server')
    new=overlay.patched(old)
    cmd('/usr/bin/python3','-B','-m','unittest','-q')
    cfg=json.loads(path.read_text())
    check(time.time()<cfg['until']<=time.time()+72*3600,'Invalid pilot duration')
    timer=calendar(int(time.time()),cfg['until'])
    service=f"""[Unit]
Description=Ted single Ads task supervision (read-only)
After=network-online.target docker.service
[Service]
Type=oneshot
UMask=0077
ExecStart=/usr/bin/python3 -B {LINK}/pilot.py tick
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths={STATE} {P}/task-router-state
TimeoutStartSec=200
"""
    BACKUP.mkdir(mode=0o700)
    SAVED.write_bytes(old)
    STATE.mkdir(mode=0o700)
    try:
        CONFIG.write_text(json.dumps(cfg))
        CONFIG.chmod(0o600)
        LINK.symlink_to(SRC)
        cmd('/usr/bin/python3','-B',str(LINK/'pilot.py'),'stage')
        SERVICE.write_text(service)
        TIMER.write_text(timer)
        TIMER.chmod(0o644)
        SERVICE.chmod(0o644)
        cmd('systemd-analyze','verify',str(SERVICE),str(TIMER))
        check(SERVER.read_bytes()==old,'Concurrent change')
        replace(SERVER,new,SERVER.stat())
        cmd('systemctl','daemon-reload')
        cmd('systemctl','start',SERVICE.name)
        state=json.loads((STATE/'state.json').read_text())
        check(state['phase'] in ('waiting_for_google','secondary_verified') and VIEW.is_file(),'Pilot probe failed')
        if not terminal(state):
            cmd('systemctl','enable','--now',TIMER.name)
    except BaseException:
        rollback()
        raise
    print('Active',SRC.name, state['phase'],utc(cfg['until']))


def dispatch(args):
    if args in (['enable-ads-profile'],['rollback-ads-profile']):
        import profile_upgrade
        profile_upgrade.migrate(args[0]=='rollback-ads-profile')
    elif args==['rollback']:
        check(not (BACKUP/'ads-profile.binding').exists(),'Use rollback-ads-profile first')
        check(LINK.resolve()==SRC,'Wrong release')
        rollback()
    elif args==['upgrade']:
        upgrade()
    elif len(args)==2 and args[0]=='install':
        install(Path(args[1]))
    else:
        raise SystemExit('install PRIVATE_CONFIG, upgrade, rollback, enable-ads-profile or rollback-ads-profile')


if __name__=='__main__':
    check(os.geteuid()==0 and SRC.parent==BASE and re.fullmatch('[0-9a-f]{40}',SRC.name),'Install from a pinned release')
    os.chdir(SRC)
    os.umask(0o077)
    dispatch(sys.argv[1:])
