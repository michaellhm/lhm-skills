#!/usr/bin/env python3
"""Install only the scheduled Ads input adapter; preserve other profiles and staging."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time

EXPECTED = '420f77182ee434bf1aa4b4a5525b92106d2b1732666acc59871b555d7eea215d'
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
    # Upgrade the first scoped adapter without touching any other dispatcher code.
    prior = '/opt/lhm-plugin-releases/ads-context-1ff7232b38555f9d89043eab550e6bb6bbfa51ec/plugins/lhm-marketing-hub/skills/google-ads-monthly-review/scripts/ads_context.py'
    if original.decode().count(prior) != 1:
        raise ValueError('Prior scoped adapter changed; inspect before installation')
    updated = original.decode().replace(prior, str(module), 1)
    compile(updated, str(dispatcher), 'exec')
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
