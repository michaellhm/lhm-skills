#!/usr/bin/env python3
"""Scoped, guarded Hermes Ads learning deployment; run from a verified source release."""
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import time


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Live contract changed; reconcile the exact patch before deployment')
    return text.replace(old, new, 1)


def atomic_text(path, text):
    temporary = path.with_name(path.name + '.ads-learning.tmp')
    temporary.write_text(text)
    shutil.copystat(path, temporary)
    stat = path.stat()
    os.chown(temporary, stat.st_uid, stat.st_gid)
    os.replace(temporary, path)


def install(release, commit):
    import yaml  # Existing Hermes host dependency; never download software here.
    assert len(commit) == 40 and all(c in '0123456789abcdef' for c in commit)
    source = release / 'plugins/lhm-marketing-hub'
    skill = source / 'skills/google-ads-monthly-review'
    brain = Path('/home/hermes/.hermes/profiles/lhm_brain')
    ads = Path('/home/hermes/.hermes/profiles/lhm_google_ads')
    bridge = Path('/home/claudeworker/.config/lhm-bridge')
    worker = Path('/usr/local/libexec/lhm-claude-worker')
    dispatcher = Path('/usr/local/libexec/lhm-claude-dispatcher')
    registry = json.loads(Path('/home/claudeworker/.claude/plugins/installed_plugins.json').read_text())
    live = Path(registry['plugins']['lhm-marketing-hub@lhm-marketing-skills'][0]['installPath'])
    jobs = json.loads((ads / 'cron/jobs.json').read_text())
    job = next(j for j in jobs['jobs'] if j['id'] == 'b0ec0fbc005c')
    assert job['enabled'] and job['schedule']['expr'] == '0 17,18 * * 0'
    assert 'monthly-learning-and-growth' not in job['prompt'], 'Already deployed; inspect receipt'
    assert not any(p.name.endswith('.running') for p in (brain / 'dispatch/claude').glob('*'))
    backup = release / 'rollback-learning'
    backup.mkdir(mode=0o700)
    for path in (worker, dispatcher):
        shutil.copy2(path, backup / path.name)
    (backup / 'ads-job.json').write_text(json.dumps(job, indent=2) + '\n')
    # Private configuration backups remain private on the same host, never in Git/source output.
    private_backup = bridge / ('ads-learning-backup-' + commit[:12])
    private_backup.mkdir(mode=0o700)
    config = bridge / 'google-ads-scheduled-review.mcp.json'
    settings = bridge / 'google-ads-scheduled-review.settings.json'
    for path in (config, settings):
        shutil.copy2(path, private_backup / path.name)
        os.chmod(private_backup / path.name, 0o600)
    servers = json.loads(config.read_text())
    gsc = json.loads((bridge / 'seo-gsc-readonly.mcp.json').read_text())['mcpServers']['gscServer']
    servers['mcpServers']['gscServer'] = gsc
    # Reuse the existing account key only with the provider's official HTTPS MCP endpoint.
    ke = yaml.safe_load(Path('/home/hermes/.hermes/config.yaml').read_text())['mcp_servers'].get('keywords-everywhere', {})
    key = ke.get('env', {}).get('KEYWORDS_EVERYWHERE_API_KEY', '')
    ke_available = isinstance(key, str) and bool(key.strip()) and not key.startswith('${')
    if ke_available:
        servers['mcpServers']['keywords-everywhere'] = {
            'type': 'http', 'url': 'https://mcp.keywordseverywhere.com/mcp',
            'headers': {'Authorization': 'Bearer ' + key}}
    permitted = json.loads(settings.read_text())
    for name in ('gscServer', 'keywords-everywhere'):
        if name in servers['mcpServers'] and {'serverName': name} not in permitted['allowedMcpServers']:
            permitted['allowedMcpServers'].append({'serverName': name})
    if ke_available and {'serverUrl': 'https://mcp.keywordseverywhere.com/mcp'} not in permitted['allowedMcpServers']:
        permitted['allowedMcpServers'].append({'serverUrl': 'https://mcp.keywordseverywhere.com/mcp'})
    old_worker = worker.read_text()
    new_worker = replace_once(old_worker,
        'Use only the supplied read-only GoogleAds, GA4 analytics-mcp and Fathom tools for live evidence.',
        'Use only the supplied read-only GoogleAds, GA4 analytics-mcp, Fathom, gscServer and keywords-everywhere tools for live evidence. GSC reads must match the verified client website/property from canonical evidence; list_sites is discovery only, never query another client property. Keywords Everywhere reads are limited to the client service themes and country. Research at most three seed themes, ten related results per seed and ten shortlisted keyword metrics per client; check credits first, skip paid reads when balance is unavailable/insufficient, never buy credits. Read the supplied Monthly learning and growth contract, assess prior change outcomes and bottom-of-funnel additions. Preserve the read-only ceiling.')
    reference = (skill / 'references/monthly-learning-and-growth.md').read_text()
    # Supply the contract directly as well as via the deployed packaged skill.
    marker = "gsc_system_prompt = '''"
    new_worker = replace_once(new_worker, marker,
        'google_ads_user_prompt += ' + repr('\n\nMonthly learning and growth contract:\n' + reference) + '\n\n' + marker)
    new_worker = replace_once(new_worker,
        "    provisioned_tools = 'Skill,ToolSearch'",
        "    allowed_tools += ',mcp__gscServer__list_sites,mcp__gscServer__search_analytics'\n"
        "    allowed_tools += ',mcp__keywords-everywhere__get_credit_balance,mcp__keywords-everywhere__get_countries,mcp__keywords-everywhere__get_currencies,mcp__keywords-everywhere__get_related_keywords,mcp__keywords-everywhere__get_keyword_data'\n"
        "    provisioned_tools = 'Skill,ToolSearch'")
    new_dispatcher = replace_once(dispatcher.read_text(),
        "            prompt['evidence_pack'] = load_google_ads_evidence(client)",
        "            prompt['evidence_pack'] = load_google_ads_evidence(client)\n"
        "            import importlib.util\n"
        f"            history_spec = importlib.util.spec_from_file_location('ads_learning', {str(skill / 'scripts/ads_learning.py')!r})\n"
        "            history_module = importlib.util.module_from_spec(history_spec)\n"
        "            history_spec.loader.exec_module(history_module)\n"
        "            prompt['evidence_pack'].extend(history_module.recent_change_evidence(VAULT, client))")
    compile(new_worker, str(worker), 'exec')
    compile(new_dispatcher, str(dispatcher), 'exec')
    objective = 'Read the monthly-review monthly-learning-and-growth reference. Include last month\'s changes and outcomes beside Highlights and use them in recommendations. Assess bottom-of-funnel keyword additions for active Search using available verified-client GSC and Keywords Everywhere reads; report unavailable sources explicitly. '
    prompt = replace_once(job['prompt'], 'Reconcile prior commitments, run every required diagnostic', objective + 'Reconcile prior commitments, run every required diagnostic')
    links = []
    try:
        for path, text in ((config, json.dumps(servers, indent=2) + '\n'), (settings, json.dumps(permitted, indent=2) + '\n')):
            atomic_text(path, text)
        atomic_text(dispatcher, new_dispatcher)
        atomic_text(worker, new_worker)
        for name in ('google-ads-monthly-review', 'keyword-optimizer', 'google-ads-implementation'):
            target = live / 'skills' / name
            prior = backup / name
            if target.exists() or target.is_symlink():
                target.rename(prior)
            else:
                prior = None
            target.symlink_to(source / 'skills' / name, target_is_directory=True)
            links.append((target, prior))
        subprocess.run(['docker', 'exec', '--user', 'hermes', '-e',
            'HERMES_HOME=/opt/data/profiles/lhm_google_ads', 'hermes', 'hermes', 'cron', 'edit',
            job['id'], '--prompt', prompt], check=True, stdout=subprocess.DEVNULL)
        current = next(j for j in json.loads((ads / 'cron/jobs.json').read_text())['jobs'] if j['id'] == job['id'])
        assert current['prompt'] == prompt
        for field in ('enabled', 'schedule', 'deliver', 'model', 'provider'):
            assert current[field] == job[field], field
        receipt = {'commit': commit, 'job_id': job['id'], 'schedule_preserved': True,
            'worker_sha256': digest(worker), 'dispatcher_sha256': digest(dispatcher),
            'gsc_configured': True, 'keywords_everywhere_configured': ke_available,
            'skills': {n: digest(live / 'skills' / n / 'SKILL.md') for n in ('google-ads-monthly-review', 'keyword-optimizer', 'google-ads-implementation')},
            'ads_mutations': False, 'validation': 'Installation readback; live connector smoke test separate'}
        (release / 'learning-installation-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        print(json.dumps(receipt))
    except BaseException:
        for target, prior in reversed(links):
            target.unlink()
            if prior is not None:
                prior.rename(target)
        for path in (worker, dispatcher):
            atomic_text(path, (backup / path.name).read_text())
        for path in (config, settings):
            atomic_text(path, (private_backup / path.name).read_text())
        subprocess.run(['docker', 'exec', '--user', 'hermes', '-e',
            'HERMES_HOME=/opt/data/profiles/lhm_google_ads', 'hermes', 'hermes', 'cron', 'edit',
            job['id'], '--prompt', job['prompt']], check=True, stdout=subprocess.DEVNULL)
        raise


def refresh_history(release, commit):
    """Advance only the bounded history module after a scoped install; preserve live router."""
    assert len(commit) == 40 and all(c in '0123456789abcdef' for c in commit)
    module = release / 'plugins/lhm-marketing-hub/skills/google-ads-monthly-review/scripts/ads_learning.py'
    compile(module.read_text(), str(module), 'exec')
    dispatcher = Path('/usr/local/libexec/lhm-claude-dispatcher')
    original = dispatcher.read_text()
    pattern = r"history_spec = importlib.util.spec_from_file_location\('ads_learning', '[^']+'\)"
    assert len(re.findall(pattern, original)) == 1
    updated = re.sub(pattern, "history_spec = importlib.util.spec_from_file_location('ads_learning', " + repr(str(module)) + ")", original)
    compile(updated, str(dispatcher), 'exec')
    backup = release / 'rollback-history'
    backup.mkdir(mode=0o700)
    shutil.copy2(dispatcher, backup / dispatcher.name)
    atomic_text(dispatcher, updated)
    assert str(module) in dispatcher.read_text()
    # HTTP MCP policy matches the provider URL as well as its configured name.
    settings = Path('/home/claudeworker/.config/lhm-bridge/google-ads-scheduled-review.settings.json')
    d = json.loads(settings.read_text())
    item = {'serverUrl': 'https://mcp.keywordseverywhere.com/mcp'}
    if item not in d['allowedMcpServers']:
        d['allowedMcpServers'].append(item)
        atomic_text(settings, json.dumps(d, indent=2) + '\n')
    receipt = {'commit': commit, 'history_module_sha256': digest(module),
               'dispatcher_sha256': digest(dispatcher), 'cron_unchanged': True,
               'previous_dispatcher': str(backup / dispatcher.name)}
    (release / 'history-refresh-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    if sys.argv[1] == '--refresh-history':
        refresh_history(Path(sys.argv[2]).resolve(), sys.argv[3])
    else:
        install(Path(sys.argv[1]).resolve(), sys.argv[2])
