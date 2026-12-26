"""Install only the checked Ads launch hook. Existing conversations keep running."""
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROUTER = Path('/usr/local/libexec/lhm-task-router/interactive.py')
BASE = 'd244f5493421cebf6126b925f0f81b31820f7b7015f0c59d2b5754e725455ec1'
MARK = "    receipt['resume_command'] = resume_command(work, cmd)"
BACKUPS = Path('/var/lib/lhm-task-router')


def candidate(base):
    if hashlib.sha256(base).hexdigest() != BASE or base.decode().count(MARK) != 1:
        raise ValueError('Router revision changed. Review before deployment.')
    # Install a single atomic file. The helper has no import-time probes.
    body = base.decode().replace(MARK, '    cmd[-1] += launch_note(request)\n' + MARK)
    code = body.rstrip() + '\n\n\n' + (HERE / 'adpulse.py').read_text()
    compile(code, 'interactive.py', 'exec')
    return code.encode()


def replace_if(expected, updated):
    with tempfile.NamedTemporaryFile(dir=ROUTER.parent, delete=False) as tmp:
        path = Path(tmp.name)
        try:
            tmp.write(updated)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.fchmod(tmp.fileno(), 0o755)
            if ROUTER.is_symlink() or ROUTER.read_bytes() != expected:
                raise ValueError('Concurrent router change')
            os.replace(path, ROUTER)
        finally:
            path.unlink(missing_ok=True)


def check(base):
    source = candidate(base)
    # Exercise the patched launcher up to (but never starting) the terminal.
    from unittest.mock import Mock, patch
    import types
    namespace = {}
    exec(source, namespace)
    command = ['claude', '--resume', 'original', '--', 'original instructions']
    probe = Mock(side_effect=['unavailable', 'connected'])
    namespace.update(command=lambda *args: list(command), connector_state=probe)
    guard = types.SimpleNamespace(transcript=None, preflight=None)
    for title, expected in [('Website', False), ('Google Ads', True)]:
        capture = Mock(side_effect=StopIteration)
        namespace['resume_command'] = capture
        with patch.dict(sys.modules, claude_guard=guard), patch('time.sleep'):
            try:
                namespace['run_session']({'provider': 'claude', 'title': title},
                                         None, None, None, {'thread_id': 'original'})
            except StopIteration:
                pass
        actual = capture.call_args.args[1]
        if (actual[:-1] != command[:-1] or not actual[-1].startswith(command[-1])
                or ('check: reconnected.' in actual[-1]) != expected
                or probe.call_count != (2 if expected else 0)):
            raise ValueError('Unexpected launch behaviour')
    subprocess.run([sys.executable, '-B', '-m', 'unittest', 'test_adpulse'],
                   cwd=HERE, env={'PATH': '/usr/bin:/bin'}, check=True, timeout=25)


def release(mode, commit):
    if not re.fullmatch('[a-f0-9]{40}', commit):
        raise ValueError('Expected a full commit ID')
    root = Path('/opt/lhm-claude-marketplace') / commit
    if os.geteuid() or HERE != root / 'plugins/lhm-system-ops/assets/ted-ads-orchestrator':
        raise ValueError('Use the reviewed root-owned marketplace release')
    for path in (root, HERE, Path(__file__), HERE / 'adpulse.py', HERE / 'test_adpulse.py',
                 ROUTER, ROUTER.parent):
        info = path.lstat()
        if info.st_uid or info.st_mode & 0o022 or stat.S_ISLNK(info.st_mode):
            raise ValueError('Unexpected owner or mode')
    backup = BACKUPS / ('ads-adpulse-backup-' + commit)
    if mode == 'rollback':
        base = (backup / 'interactive.py').read_bytes()
        replace_if(candidate(base), base)
        print('Restored', BASE)
        return
    base = ROUTER.read_bytes()
    check(base)
    new = candidate(base)
    backup.mkdir(mode=0o700)
    (backup / 'interactive.py').write_bytes(base)
    replace_if(base, new)
    try:
        if ROUTER.read_bytes() != new:
            raise ValueError('Unexpected installation')
        subprocess.run(['runuser', '-u', 'claudeworker', '--', '/usr/bin/python3', '-IB', '-c',
                        "import sys; sys.path.insert(0, '/usr/local/libexec/lhm-task-router'); "
                        "import interactive as i; assert i.launch_note({'title':'Other'}) == ''; "
                        "print(i.connector_state())"], cwd='/', check=True, timeout=22)
    except BaseException:
        replace_if(new, base)
        raise
    print('Installed', hashlib.sha256(new).hexdigest())


if __name__ == '__main__':
    mode, arg = sys.argv[1:]
    if mode == 'check':
        check(Path(arg).read_bytes())
    elif mode in ('deploy', 'rollback'):
        release(mode, arg)
    else:
        raise ValueError('Expected check FILE, deploy SHA or rollback SHA')
