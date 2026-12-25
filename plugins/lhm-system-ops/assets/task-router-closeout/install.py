"""Pin the source snapshot, exercise it offline, then replace four files with rollback."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

SOURCE = Path(__file__).resolve().parent
ROOT = Path('/usr/local/libexec/lhm-task-router')
UNIT = 'lhm-task-closeout.service'
BASE = json.loads((SOURCE/'base.json').read_text())
FILES = ('ads_closeout.py','host_closeout.py','closeout_mcp.py','interactive.py')


def target(name):
    return (ROOT if name=='interactive.py' else ROOT/'closeout')/name


def stage(src, out):
    for name, sha in BASE.items():
        path = src(name)
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            raise ValueError('Unexpected baseline: '+name)
        shutil.copy2(path,out/name)
        if name!='findings.py':
            subprocess.run(['patch','-s','-f','-F','0',str(out/name)],
                           input=(SOURCE/(name+'.patch')).read_bytes(),check=True)
    shutil.copy2(SOURCE/'ads_closeout.py',out/'ads_closeout.py')
    subprocess.run([sys.executable,'-B',str(SOURCE/'test_ads.py')],check=True,
                   cwd=out,env={'PATH':'/usr/bin:/bin','PYTHONPATH':str(out)})


def replace(src, dst):
    with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False) as f:
        f.write(src.read_bytes())
        f.flush()
        os.fsync(f.fileno())
        os.fchmod(f.fileno(),0o755 if dst.name=='interactive.py' else 0o644)
    os.replace(f.name,dst)


def restart():
    subprocess.run(['systemctl','restart',UNIT],check=True,timeout=30)
    subprocess.run(['systemctl','is-active','--quiet',UNIT],check=True)


def deploy(commit):
    if os.getuid()!=0 or SOURCE.stat().st_uid or SOURCE.name!='ads-'+commit:
        raise ValueError('Use the root-owned commit directory')
    if target('ads_closeout.py').exists():
        raise ValueError('Already installed or different release present')
    backup=SOURCE/'before'
    backup.mkdir(mode=0o700)
    for name in BASE:
        shutil.copy2(target(name),backup/name)
    out=SOURCE/'candidate'
    out.mkdir()
    stage(target,out)
    sockets=subprocess.check_output(['ss','-xH','-a'],text=True)
    if any('lhm-task-closeout/broker.sock' in l and 'LISTEN' not in l for l in sockets.splitlines()):
        raise ValueError('Broker busy. No changes applied.')
    try:
        for name in FILES:
            replace(out/name,target(name))
        restart()
        check=['runuser','-u','claudeworker','--','/usr/bin/python3','-B','-c',
               "import sys;sys.path.insert(0,'/usr/local/libexec/lhm-task-router');import interactive;interactive.ads_preflight()"]
        for attempt in range(5):
            time.sleep(1)
            if subprocess.run(check,cwd='/',capture_output=True,timeout=18).returncode==0:
                break
        else:
            raise RuntimeError('Worker preflight failed')
        for name in FILES:
            if target(name).read_bytes()!=(out/name).read_bytes():
                raise RuntimeError('Installed file drift')
    except BaseException:
        for name in FILES:
            if (backup/name).exists():
                replace(backup/name,target(name))
        target('ads_closeout.py').unlink(missing_ok=True)
        restart()
        raise
    print('Verified broker, worker connector and installed sources',commit)


if __name__=='__main__':
    if sys.argv[1]=='check':
        with tempfile.TemporaryDirectory() as temp:
            stage(lambda name:Path(sys.argv[2])/name, Path(temp))
    elif sys.argv[1]=='deploy' and len(sys.argv)==3:
        deploy(sys.argv[2])
    else:
        raise ValueError('Expected check BASE or deploy COMMIT')
