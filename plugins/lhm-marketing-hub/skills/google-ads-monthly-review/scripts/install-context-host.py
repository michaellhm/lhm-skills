#!/usr/bin/env python3
"""Install only the scheduled Ads input adapter; preserve other profiles and staging."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time

EXPECTED = '19cc05bb8a9cdc50a4c806f8b3c703fc6ae50a4eab296ddd968cdb341a8b98f1'
START = "            prompt['evidence_pack'] = load_google_ads_evidence(client)"
END = "            prompt['evidence_pack'].extend(history_module.recent_change_evidence(VAULT, client))"


def patched_dispatcher(original, module):
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError('Scheduled Ads predecessor changed; reconcile before installation')
    start, end = original.index(START), original.index(END) + len(END)
    old = original[start:end]
    if len(old.splitlines()) != 6 or 'history_spec' not in old:
        raise ValueError('Unexpected scheduled Ads integration; refusing broad replacement')
    new = ("            import importlib.util\n"
           "            context_spec = importlib.util.spec_from_file_location('ads_context', " + repr(str(module)) + ")\n"
           "            context_module = importlib.util.module_from_spec(context_spec)\n"
           "            context_spec.loader.exec_module(context_module)\n"
           "            prompt['evidence_pack'] = context_module.load_refreshed_evidence(client)")
    updated = original[:start] + new + original[end:]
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
