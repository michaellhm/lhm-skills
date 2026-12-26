"""Install one immutable supervisor release. No user, credential or router permission changes."""
from pathlib import Path
import datetime as dt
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
    def utc(t):
        return dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    # A finite calendar also bounds retries across reboots. No permanent polling.
    times=list(range(int(time.time())+1800,cfg['until'],1800))+[cfg['until']+10]
    timer='[Unit]\nDescription=Ted bounded read-only checks\n[Timer]\nAccuracySec=10s\nPersistent=yes\n'
    timer+=''.join('OnCalendar='+utc(t)+'\n' for t in times)+'[Install]\nWantedBy=timers.target\n'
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
        cmd('systemctl','enable','--now',TIMER.name)
    except BaseException:
        rollback()
        raise
    print('Active',SRC.name, state['phase'],utc(cfg['until']))


if __name__=='__main__':
    check(os.geteuid()==0 and SRC.parent==BASE and re.fullmatch('[0-9a-f]{40}',SRC.name),'Install from a pinned release')
    os.chdir(SRC)
    os.umask(0o077)
    if sys.argv[1:] == ['rollback']:
        check(LINK.resolve()==SRC,'Wrong release')
        rollback()
    elif len(sys.argv)==3 and sys.argv[1]=='install':
        install(Path(sys.argv[2]))
    else:
        raise SystemExit('install PRIVATE_CONFIG or rollback')
