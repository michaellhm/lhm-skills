"""Guarded one-release upgrade for the existing scheduled review. Never trigger a job."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

PROFILES = Path('/home/hermes/.hermes/profiles')
JOBS = PROFILES/'lhm_google_ads/cron/jobs.json'
JOB_ID = 'b0ec0fbc005c'
BIN = Path('/usr/local/libexec')
WORKER = BIN/'lhm-claude-worker'
DISPATCH = BIN/'lhm-claude-dispatcher'
DELIVERY = BIN/'lhm-monthly-delivery-dispatcher'
SETTINGS = Path('/home/claudeworker/.config/lhm-bridge/google-ads-scheduled-review.settings.json')
LINK = PROFILES/'lhm_brain/scripts/ads-weekly-digest'
OLD = '../skill-releases/ads-weekly-digest/aa2e9a940fa51951bdb494d095dbd85b46526203'
PRIOR = 'ads-context-02b19cf3d3cb1dedded7aff601c3dfcaf049e6fb'
HASHES = {
    WORKER: 'e52e0e90b4a2ff40224efcf31aeb24ec5d42777f6217bbbba224a1f53078b8e6',
    DISPATCH: '5a713674aad323b9468e0d6b0dfad906095a18300e6268f2939e078c9d31706a',
    DELIVERY: '07820850bdfdaf72a85d8628f58c45e6eae7c2fc9566eb65ee2805507b5a1cde',
    SETTINGS: 'b4c988c50ff521c42b036709f1a0989238ecf124edc2d223dc50db28be3d6690',
}
PROMPT_SHA = 'c5de089e663b02677d22a49966f4ddce2e1dc21e3c3d96056c1331780a286df6'
TOOLS = ('mcp__claude_ai_AdPulse_MCP__adpulse_graphql_query',
         'mcp__claude_ai_AdPulse_MCP__adpulse_graphql_schema_search')
URL = 'https://au.api.adpulse.app/mcp'
GUIDANCE = ('Apply the small-account monthly priorities contract in the scheduled worker. '
            'Report the entire ranked plan and a summary of up to five. '
            'Include current AdPulse Optimize and Insights coverage and timing decisions. ')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Expected one matching predecessor: ' + old[:55])
    return text.replace(old, new)


def build(originals, prompt, reference, commit):
    worker = originals[WORKER]
    # Embed the required reference for the sandboxed reader which has no file tools.
    worker = once(worker, 'Keep the top-five limit', 'Limit only the executive summary to five')
    worker = once(worker, 'Return at most five ranked new tests', 'Return all supported ranked new tests')
    worker = once(worker, 'Use only the supplied read-only GoogleAds',
                  'Use only the supplied read-only AdPulse (query and schema search only, '
                  'no mutations or cross-account requests), GoogleAds')
    marker = 'gsc_system_prompt = ' + chr(39)*3
    worker = once(worker, marker, 'google_ads_user_prompt += ' + repr(
        '\n\nRequired monthly priorities, overriding earlier frequency and action limits:\n' +
        reference) + '\n\n' + marker)
    worker = once(worker, 'if is_google_ads:\n    ga4_reads',
                  'if is_google_ads:\n    allowed_tools += ' + repr(',' + ','.join(TOOLS)) + '\n    ga4_reads')
    settings = json.loads(originals[SETTINGS])
    settings['allowedMcpServers'].append({'serverUrl': URL})
    delivery = once(originals[DELIVERY], 'no more than five ordered Proposed actions',
                    'up to five executive priorities, ALL Proposed actions in ranked order with stable IDs, '
                    'owners, verification and due dates, AdPulse coverage and gaps, next review')
    delivery = once(delivery, 'Both URLs and verified contents are required for complete.',
                    'Both URLs and verified contents are required for complete. Verify the BasicOps action IDs '
                    'match the entire Full action plan, including items past five. Preserve partial coverage '
                    'in the task. Delivery status describes the records only.')
    dispatcher = once(originals[DISPATCH], PRIOR, 'ads-monthly-' + commit)
    files = {WORKER: worker, DELIVERY: delivery, DISPATCH: dispatcher,
             SETTINGS: json.dumps(settings, indent=2)+'\n'}
    for path, text in files.items():
        if path != SETTINGS:
            compile(text, str(path), 'exec')
    marker = 'Run the governed monthly Google Ads review for the latest complete 30 days versus the preceding 30 days. '
    prompt = once(prompt, marker, marker + GUIDANCE)
    prompt = once(prompt, 'Validate the report with the installed validate-report.py before handback',
                  'Return the report for the router to run validate-report.py before delivery')
    return files, prompt


def job():
    return next(j for j in json.loads(JOBS.read_text())['jobs'] if j['id']==JOB_ID)


def edit_cron(prompt):
    subprocess.run(['docker','exec','--user','hermes','-e',
        'HERMES_HOME=/opt/data/profiles/lhm_google_ads','hermes','hermes','cron','edit',
        JOB_ID,'--prompt',prompt],check=True,stdout=subprocess.DEVNULL,timeout=60)


def swap_link(target):
    with tempfile.TemporaryDirectory(dir=LINK.parent) as td:
        tmp = Path(td)/'pointer'
        tmp.symlink_to(target)
        os.replace(tmp, LINK)


def atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        info = path.stat()
        os.chown(temp,info.st_uid,info.st_gid)
        shutil.copystat(path,temp)
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def install(commit, apply):
    if os.geteuid() or not re.fullmatch('[a-f0-9]{40}',commit):
        raise ValueError('Expected operator and full release SHA')
    skill = Path(__file__).resolve().parents[1]
    release = Path('/opt/lhm-plugin-releases/ads-monthly-'+commit)
    if apply and skill != release/'plugins/lhm-marketing-hub/skills/google-ads-monthly-review':
        raise ValueError('Unexpected release path')
    before = job()
    originals = {p:p.read_text() for p in HASHES}
    for path, digest in HASHES.items():
        if path.is_symlink() or sha(originals[path].encode()) != digest:
            raise ValueError('Predecessor changed: '+path.name)
    if sha(before['prompt'].encode()) != PROMPT_SHA or os.readlink(LINK) != OLD:
        raise ValueError('Review job or digest changed')
    if sha((LINK/'validate-report.py').read_bytes()) != '815145fda837c4c61c0333a91c96565383d0398ed158b5585f1d4d0312666976':
        raise ValueError('Validator changed')
    reference = (skill/'references/monthly-priorities.md').read_text()
    files, prompt = build(originals, before['prompt'], reference, commit)
    for name in ('ads_context.py','validate-report.py'):
        compile((skill/'scripts'/name).read_bytes(),name,'exec')
    if not apply:
        print('Predecessors, plan, worker and adapter compile checks passed')
        return
    backup = Path('/var/lib/lhm-task-router')/('ads-monthly-backup-'+commit[:12])
    backup.mkdir(mode=0o700)
    for p in files:
        shutil.copy2(p,backup/p.name)
    (backup/'cron-job.json').write_text(json.dumps(before,indent=2)+'\n')
    dest = LINK.resolve().parent/commit
    shutil.copytree(LINK.resolve(),dest,ignore=shutil.ignore_patterns('__pycache__'))
    validator = dest/'validate-report.py'
    atomic(validator,(skill/'scripts/validate-report.py').read_bytes())
    changed = []
    switched = edited = False
    try:
        for p, s in files.items():
            if p.read_text()!=originals[p]:
                raise ValueError('Concurrent update: '+p.name)
            atomic(p,s.encode())
            changed.append(p)
        if os.readlink(LINK)!=OLD or job()['prompt']!=before['prompt']:
            raise ValueError('Concurrent change to job or digest')
        swap_link(os.path.relpath(dest,LINK.parent))
        switched = True
        edited = True
        edit_cron(prompt)
        after = job()
        if after['prompt']!=prompt or any(after.get(k)!=before.get(k) for k in
                ('schedule','enabled','deliver','model','provider','next_run_at')):
            raise ValueError('Cron did not preserve delivery or timing')
        if any(p.read_text()!=s for p,s in files.items()) or LINK.resolve()!=dest:
            raise ValueError('Installed files do not match')
        info = dict(commit=commit, backup=str(backup), old_link=OLD,
                    sha256={str(p):sha(p.read_bytes()) for p in [*files,validator]},
                    timing_verified=True, started_reviews=0)
        (backup/'installation-receipt.json').write_text(json.dumps(info,indent=2)+'\n')
        print(json.dumps(info))
    except BaseException:
        if switched:
            swap_link(OLD)
        for p in reversed(changed):
            atomic(p,originals[p].encode())
        if edited and job()['prompt']==prompt:
            edit_cron(before['prompt'])
        raise


if __name__ == '__main__':
    install(sys.argv[1], sys.argv[2:]==['--apply'])
