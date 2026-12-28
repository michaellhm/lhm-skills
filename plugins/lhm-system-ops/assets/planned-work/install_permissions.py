"""Patch only Claude's new-session settings argument, preserving the native approval mode."""
import hashlib
import os
from pathlib import Path
import tempfile

BASE = 'ae1692c98a69bc3e6d5d6868c4a3302bc1d6b1994f2b9765e154c46215b0d183'
DIR = Path('/usr/local/libexec/lhm-task-router')
TARGET = DIR/'interactive.py'
HOOK = DIR/'review_permissions.py'
READS = Path('/opt/lhm-plugin-releases/planned-work/reads')


def patch(src):
    if hashlib.sha256(src).hexdigest() != BASE:
        raise ValueError('Launcher drift, review the change first')
    old = "    integration = ['--settings', str(SETTINGS), '--mcp-config', str(ADS)]"
    new = old + """
    if request.get('planned_work'):
        from review_permissions import settings as planned_settings
        integration[1] = planned_settings(request, session, SETTINGS)"""
    if src.count(old.encode()) != 1:
        raise ValueError('Unexpected command structure')
    data = src.replace(old.encode(), new.encode())
    compile(data, 'interactive.py', 'exec')
    return data


def install():
    if os.geteuid() or TARGET.is_symlink() or TARGET.stat().st_uid or HOOK.exists():
        raise ValueError('Expected original root-owned launcher')
    before = TARGET.read_bytes()
    updated = patch(before)
    hook = Path(__file__).with_name(HOOK.name).read_bytes()
    compile(hook, 'review_permissions.py', 'exec')
    backup = Path(__file__).with_name('interactive.before')
    with backup.open('xb') as f:
        f.write(before)
        os.fchmod(f.fileno(), 0o700)
    READS.mkdir(mode=0o755)
    with HOOK.open('xb') as f:
        f.write(hook)
        os.fchmod(f.fileno(), 0o644)
    with tempfile.NamedTemporaryFile(dir=DIR,delete=False) as f:
        f.write(updated)
        os.fchown(f.fileno(),0,TARGET.stat().st_gid)
        os.fchmod(f.fileno(),TARGET.stat().st_mode & 0o777)
    if TARGET.read_bytes()!=before:
        raise ValueError('Concurrent edit')
    os.replace(f.name,TARGET)
    if TARGET.read_bytes()!=updated or HOOK.read_bytes()!=hook:
        raise RuntimeError('Release readback failed')
    print('Installed',hashlib.sha256(updated).hexdigest(),hashlib.sha256(hook).hexdigest())


if __name__ == '__main__':
    install()
