"""Reversible browser-only upgrade of the existing enrolled 0.9.108 pilot."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time

import desktop_session as desktop
import install as host
from pilot import sha, terminal

PREVIOUS = host.BASE / '62515cfbf11e0ccf31ef2a16e9de48c65e954647'
GENERIC = Path(desktop.LOCK)
NOTES = desktop.DESKTOP / 'OPERATIONS.md'
UNIT = host.SYSTEM / 'lhm-browser@.service'
DROP = UNIT.with_name(UNIT.name + '.d') / '60-session.conf'
ORIGINAL = {
    GENERIC: '3ad48e677f1be374385a1acbe91efef7c76fddff297191eca166f3ba85f33630',
    NOTES: 'd8120417aaf930b7eb134db23c735bf9ddcd600f236bb93c452f5093328b19aa',
    UNIT: 'f77a928a9c9ddee3610af38c1d0ba2b9fcd67cf774886b46aae2dc3e2e1e5e8d',
}
OVERRIDE = (f'[Service]\nRuntimeMaxSec={desktop.LIMIT}\nExecStart=\n'
            f'ExecStart=/usr/bin/flock -n {GENERIC} {GENERIC}\n').encode()


def validate(path, data):
    meta = path.lstat()
    host.check(not meta.st_uid and stat.S_ISREG(meta.st_mode) and not meta.st_mode & 0o022
               and hashlib.sha256(data).hexdigest() == ORIGINAL[path], 'Desktop drift: ' + path.name)


def changes(old):
    new = old[GENERIC].replace(b"'--idle-timeout','300000'",
                               f"'--idle-timeout','{desktop.LIMIT * 1000}'".encode())
    notes = old[NOTES].replace(b'Five minute idle browser timeout, thirty minute service limit.',
        b'One hour maximum per browser job. The enrolled Ted Ads console alone uses its own '
        b'private profile. It shares the display lock, never the general job socket. '
        b'Only Ads and Google sign-in navigation are allowed there. Do not run other '
        b'interactive work during a signed-in session.')
    host.check(new != old[GENERIC] and notes != old[NOTES], 'Unexpected desktop configuration')
    return {GENERIC: new, NOTES: notes}


def quiet():
    from subprocess import check_output
    host.check(check_output(['systemctl','show','lhm-browser.socket','-p','NConnections',
                             '--value'],text=True).strip() == '0', 'Desktop is occupied')
    for unit in (desktop.UNIT, desktop.UNIT+'-fixture'):
        state = check_output(['systemctl','show',unit+'.service','-p','ActiveState','--value'],
                             text=True).strip()
        host.check(state == 'inactive', 'Browser service is occupied')


def reload_units():
    host.cmd('systemctl','daemon-reload')
    host.cmd('systemd-analyze','verify','lhm-browser@sessioncheck.service')
    host.cmd('systemctl','is-active','--quiet','lhm-browser.socket')


def activate(old, new, reverse):
    if reverse:
        if DROP.exists():
            host.check(DROP.read_bytes() == OVERRIDE, 'Drop-in drift')
            DROP.unlink()
        for p in new:
            host.check(p.read_bytes() in (new[p], old[p]), 'Concurrent desktop change')
            host.replace(p,old[p],p.stat())
        host.switch(PREVIOUS)
    else:
        DROP.parent.mkdir(exist_ok=True,mode=0o755)
        with DROP.open('xb') as f:
            f.write(OVERRIDE)
            os.fchmod(f.fileno(),0o644)
        for p in new:
            host.check(p.read_bytes() == old[p], 'Concurrent desktop change')
            host.replace(p,new[p],p.stat())
    reload_units()
    if not reverse:
        host.switch(host.SRC)


def migrate(reverse=False):
    expected = host.SRC if reverse else PREVIOUS
    host.check(host.LINK.resolve() == expected, 'Pilot release mismatch')
    with (host.STATE/'lock').open('a') as guard, GENERIC.open('rb') as browser:
        for handle in (guard,browser):
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        quiet()
        validate(UNIT, UNIT.read_bytes())
        old = {p: ((host.BACKUP/p.name) if reverse else p).read_bytes() for p in (GENERIC,NOTES)}
        for p in old:
            validate(p, old[p])
        new = changes(old)
        if reverse:
            host.check(all(p.read_bytes()==v for p,v in new.items()) and DROP.read_bytes()==OVERRIDE,
                       'Browser files have changed')
            activate(old,new,True)
            (host.BACKUP/'ads-profile.binding').rename(host.BACKUP/'disabled.binding')
            return
        host.check(not host.BACKUP.exists() and not DROP.exists() and not DROP.is_symlink(),
                   'Existing browser configuration')
        host.check(not Path('/var/lib/private',desktop.PROFILE).exists() and
                   not os.path.lexists('/var/lib/'+desktop.PROFILE), 'Existing profile requires review')
        host.check(not any(Path(desktop.POLICIES).glob('*')), 'Existing machine policies')
        state = json.loads((host.STATE/'state.json').read_text())
        cfg = json.loads(host.CONFIG.read_text())
        digest = sha(json.dumps(cfg,sort_keys=True))
        host.check(not terminal(state) and not state.get('attempt') and not (host.STATE/'save.once').exists()
                   and state['binding']==digest and time.time()+180 < cfg['until'], 'Ineligible pilot')
        host.cmd('systemctl','is-active','--quiet',host.TIMER.name)
        host.cmd('/usr/bin/python3','-B','-m','unittest','-q')
        host.BACKUP.mkdir(mode=0o700)
        for p in old:
            (host.BACKUP/p.name).write_bytes(old[p])
        (host.BACKUP/'ads-profile.binding').write_text(digest)
        try:
            activate(old,new,False)
        except BaseException:
            activate(old,new,True)
            raise
