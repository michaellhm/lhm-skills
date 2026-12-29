#!/usr/bin/env python3
"""Install only the scheduled Ads input adapter; preserve other profiles and staging."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time

EXPECTED = '0db4ecf3286e8ba26e91fbcaf3346c473ef76438f9f3d99937884f7872ee6ec6'
PRIOR = '/opt/lhm-plugin-releases/ads-context-348807d0df803800f7b2891d0e13cca0bc494fb6/plugins/lhm-marketing-hub/skills/google-ads-monthly-review/scripts/ads_context.py'
LOAD = "            prompt['evidence_pack'] = context_module.load_refreshed_evidence(client)"


def patched_dispatcher(original, module):
    if original.count(PRIOR) != 1 or original.count(LOAD) != 1:
        raise ValueError('Scheduled Ads predecessor changed')
    # A context exception otherwise leaves a half-created run that the next
    # queue pass misreports as a duplicate. Reject the unlaunched request once.
    replacement = """            try:
                prompt['evidence_pack'] = context_module.load_refreshed_evidence(client, wait_seconds=20)
            except (ValueError, OSError) as exc:
                reject(path, 'Ads context unavailable before launch: ' + str(exc))
                return"""
    updated = original.replace(PRIOR, str(module)).replace(LOAD, replacement)
    compile(updated, 'lhm-claude-dispatcher', 'exec')
    return updated


def install(release, commit):
    if os.geteuid() != 0 or len(commit) != 40 or any(c not in '0123456789abcdef' for c in commit):
        raise ValueError('Root and verified full source commit required')
    module = release / 'plugins/lhm-marketing-hub/skills/google-ads-monthly-review/scripts/ads_context.py'
    compile(module.read_text(), str(module), 'exec')
    dispatcher = Path('/usr/local/libexec/lhm-claude-dispatcher')
    original = dispatcher.read_bytes()
    if hashlib.sha256(original).hexdigest() != EXPECTED:
        raise ValueError('Dispatcher hash changed; inspect rather than overwrite')
    updated = patched_dispatcher(original.decode(), module)
    backup = Path('/var/lib/lhm-task-router') / ('ads-context-backup-' + commit[:12])
    backup.mkdir(mode=0o700)  # Existing backup means stop; never overwrite rollback evidence.
    shutil.copy2(dispatcher, backup / dispatcher.name)
    temporary = dispatcher.with_name(dispatcher.name + '.ads-context.tmp')
    try:
        temporary.write_text(updated)
        shutil.copystat(dispatcher, temporary)
        info = dispatcher.stat()
        os.chown(temporary, info.st_uid, info.st_gid)
        os.replace(temporary, dispatcher)
        if dispatcher.read_text() != updated:
            raise ValueError('Dispatcher readback failed')
        receipt = {'source_commit': commit, 'installed_at': int(time.time()),
                   'dispatcher_before_sha256': EXPECTED,
                   'dispatcher_after_sha256': hashlib.sha256(dispatcher.read_bytes()).hexdigest(),
                   'module_sha256': hashlib.sha256(module.read_bytes()).hexdigest(),
                   'backup': str(backup), 'knowledge_root': '/home/hermes/.hermes/profiles/lhm_brain/vault-task-router',
                   'existing_workers': 'unchanged', 'cron': 'unchanged', 'ads_mutations': False,
                   'report_staging_and_delivery': 'unchanged'}
        (backup / 'installation-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        print(json.dumps(receipt))
    except BaseException:
        shutil.copy2(backup / dispatcher.name, dispatcher)
        raise
    finally:
        if temporary.exists():
            temporary.unlink()


if __name__ == '__main__':
    install(Path(sys.argv[1]).resolve(), sys.argv[2])
