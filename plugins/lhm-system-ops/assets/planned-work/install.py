"""Exact preimage installer. No change to agents, timers or other routes."""
import hashlib
import os
from pathlib import Path
import shutil
import sys

BASE = '6dc34e8dea867018ad53b5d6714644f709844133080675cb56b8235c6f371c88'
TARGET = Path('/home/hermes/.hermes/profiles/lhm_chief_of_staff/task-router/router.py')
DEST = Path('/opt/lhm-plugin-releases/planned-work')


def patch(src):
    if hashlib.sha256(src).hexdigest() != BASE:
        raise ValueError('Router changed, stop for review')
    text = src.decode()
    start = '        if feedback is None and (not msg or actor(msg)'
    end = '        if len(json.dumps(request).encode()) > 28000:'
    assert text.count(start) == text.count(end) == 1
    text = text.replace(start, '''        planned = None
        if feedback is None and msg and actor(msg) == self.config['reviewer_id'] and (
                re.search(r'\\bPW-[0-9]+-[0-9]{8}\\b', instruction)):
            spec = importlib.util.spec_from_file_location('planned_work', '/opt/data/immutable-plugin-releases/planned-work/planned.py')
            pw = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(pw)
            planned = pw.verify(self, task, response, messages, msg, actor, plain, has_task_stop)
            if explicit_provider(instruction) != 'claude' or execution_target(instruction):
                raise ValueError('Expected Claude Remote Control for private review')
        if planned is None and feedback is None and (not msg or actor(msg)''')
    text = text.replace(end, '''        if planned is not None:
            pw.constrain(request, planned, existing)
''' + end)
    compile(text, 'router.py', 'exec')
    return text.encode()


def install():
    import tempfile
    if os.geteuid() or TARGET.is_symlink() or TARGET.stat().st_uid:
        raise ValueError('Root-owned installer and router required')
    src = TARGET.read_bytes()
    data = patch(src)
    DEST.mkdir(mode=0o755)
    (DEST/'grants').mkdir(mode=0o755)
    shutil.copyfile(Path(__file__).with_name('planned.py'), DEST/'planned.py')
    (DEST/'planned.py').chmod(0o644)
    backup = Path(__file__).with_name('router.before')
    with backup.open('xb') as f:
        f.write(src)
    shutil.copystat(TARGET, backup)
    os.chown(backup, 0, TARGET.stat().st_gid)
    with tempfile.NamedTemporaryFile(dir=TARGET.parent, delete=False) as f:
        f.write(data)
        os.fchown(f.fileno(), 0, TARGET.stat().st_gid)
        os.fchmod(f.fileno(), TARGET.stat().st_mode & 0o777)
    if TARGET.read_bytes() != src:
        raise ValueError('Concurrent router change')
    os.replace(f.name, TARGET)
    assert TARGET.read_bytes() == data
    print('Installed', hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    install()
