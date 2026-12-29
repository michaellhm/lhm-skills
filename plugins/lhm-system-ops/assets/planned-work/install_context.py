"""Exact-base install for Ted's local Claude context handoff. No service or task starts."""
from pathlib import Path
import hashlib
import os
import stat
import sys
import tempfile
import textwrap

HERE = Path(__file__).resolve().parent
LIVE = Path('/usr/local/libexec/lhm-task-router')
BASE = {'dispatch.py':'11226e9414d33271fa1d6768c1b4955edfa9e1263210f17f0b1c02f4e08013ac',
        'interactive.py':'45ef20c8e8058126aba8e08d850c98372b406933d6ee86ccc1341b6b3430f60b'}


def patch(filename, source):
    if hashlib.sha256(source).hexdigest() != BASE[filename]:
        raise ValueError('Unexpected live revision: '+filename)
    s = source.decode()
    if filename == 'dispatch.py':
        a = s.index('    sources, size = [], 0')
        b = s.index("    (workspace / 'task-context.json').write_text", a)
        s = s[:a] + """    import client_context
    required = None
    if client_context.applies(request):
        sources, missing, required = client_context.prepare(request, workspace, VAULT)
    else:
""" + textwrap.indent(s[a:b], '    ') + s[b:]
        original = "'sources': sources, 'snapshot_limit': '32 markdown files, 160KB; missing evidence must be reported'"
        if s.count(original) != 1:
            raise ValueError('Unknown context format')
        s = s.replace(original, """'sources': sources, **({'required_context': required,
        'snapshot_limit': '640KB selected notes; stop for any gaps'} if required else
        {'snapshot_limit': '32 markdown files, 160KB; missing evidence must be reported'})""")
    else:
        anchor = "    site = request.get('site_workspace')"
        if s.count(anchor) != 1:
            raise ValueError('Unknown prompt structure')
        s = s.replace(anchor, """    import client_context
    context_note = client_context.launch_note(task, bool(request.get('planned_work'))) if client_context.applies(request) else ''
""" + anchor)
        s = s.replace("        + authority +", "        + context_note + authority +")
        s = s.replace("    site = request.get('site_workspace')", """    if context_note and request.get('planned_work'):
        return context_note
    site = request.get('site_workspace')""")
        if s.count('+ context_note +') != 1:
            raise ValueError('Unknown prompt integration')
    compile(s, filename, 'exec')
    return s.encode()


def safe(path):
    st = path.lstat()
    if st.st_uid or st.st_mode & 0o022 or not stat.S_ISREG(st.st_mode):
        raise ValueError('Unexpected release file metadata')
    return path.read_bytes()


def replace(path, before, data):
    if safe(path) != before:
        raise ValueError('Concurrent change')
    st = path.stat()
    with tempfile.NamedTemporaryFile(dir=LIVE, delete=False) as f:
        os.fchown(f.fileno(), st.st_uid, st.st_gid)
        os.fchmod(f.fileno(), stat.S_IMODE(st.st_mode))
        f.write(data)
    os.replace(f.name, path)


def main(mode, backup):
    if os.geteuid() or mode not in ('check','apply','rollback'):
        raise ValueError('Expected operator check, apply or rollback')
    helper = LIVE/'client_context.py'
    data = safe(HERE/helper.name)
    compile(data, helper.name, 'exec')
    before = {n:safe((backup if mode == 'rollback' else LIVE)/n) for n in BASE}
    after = {n:patch(n, s) for n,s in before.items()}
    if mode == 'check':
        print('Exact dispatcher and prompt patch validated')
        return
    if mode == 'rollback':
        if any(safe(LIVE/n) != after[n] for n in BASE) or safe(helper) != data:
            raise ValueError('Live installation changed')
        for n in BASE:
            replace(LIVE/n, after[n], before[n])
        print('Dispatcher and prompt restored. Retain helper for active sessions.')
        return
    backup.mkdir(mode=0o700)
    for n in BASE:
        (backup/n).write_bytes(before[n])
    with helper.open('xb') as f:
        f.write(data)
        os.fchmod(f.fileno(),0o644)
    installed = []
    try:
        for n in reversed(BASE):
            replace(LIVE/n, before[n], after[n])
            installed.append(n)
        if any(safe(LIVE/n) != after[n] for n in BASE) or safe(helper) != data:
            raise ValueError('Readback failed')
    except Exception:
        for n in reversed(installed):
            replace(LIVE/n, after[n], before[n])
        raise
    print('Context handoff installed and verified')


if __name__ == '__main__':
    main(sys.argv[1], Path(sys.argv[2]))
