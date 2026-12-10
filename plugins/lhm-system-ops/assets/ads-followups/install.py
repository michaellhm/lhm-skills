#!/usr/bin/env python3
"""Root-owned scoped install from a published immutable source commit, with rollback bytes."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

DISPATCH_SHA = 'e8674991bafbf817c4966da49704ed0190d40d419a941c955bc7fba1560a76b4'
INSTRUCTION_SHA = '5d78e8d83561a8c379bb6bc33430caa2061af2c9f7bbee343d3560a6181c9b9b'
OLD = "    if not re.fullmatch(prefix + r'-[0-9]{8}-[0-9]{2}', run_id):"
NEW = "    if not (re.fullmatch(prefix + r'-[0-9]{8}-[0-9]{2}', run_id) or (profile == 'google_ads_readonly' and re.fullmatch(r'claude-gads-followup-[a-f0-9]{24}', run_id))):"
RULES = '''

## Google Ads checks after implementation

When Michael asks to check the current client's changes later and email him, use LHMFollowup
(get_followup_context -> preview_ads_followup -> schedule_ads_followup), not Anthropic cloud
routines. The check runs through Hermes on this VPS with the existing Google Ads MCP and fresh
Obsidian inputs. Capture actual applied changes, dated baseline, expected outcome and recorded
success/stop criteria. Use an explicit absolute time and IANA timezone; ask only for materially
ambiguous/missing scheduling information. A missing baseline is "not recorded", never invented.
Use the native human instruction ID for the request authorising both the check and automatic email.
Preview first, verify the local date/time, then submit the exact preview hash through normal native
tool approval. Do not require a second typed "go" after an explicit request. Return the durable
follow-up ID, local time, recipient and read-only scope. Native tool approval is not an email sent.
Use list_ads_followups to verify status or reconcile retries; reuse check_key rather than duplicate.
Only Michael receives these emails. No Ads changes, BasicOps posts or task completion are allowed.
Existing task chats may need /mcp to reconnect LHMFollowup after this configuration is installed;
new task sessions load it automatically. An ordinary Anthropic-cloud session cannot use this local
server merely by choosing an environment name.
'''


def patched_dispatcher(text):
    if text.count(OLD) != 1: raise ValueError('Dispatcher run-ID contract changed')
    result = text.replace(OLD, NEW, 1); compile(result, 'dispatcher', 'exec');return result


def atomic_existing(path, content):
    tmp=path.with_name(path.name+'.ads-followup.tmp');tmp.write_bytes(content)
    shutil.copystat(path,tmp);s=path.stat();os.chown(tmp,s.st_uid,s.st_gid);os.replace(tmp,path)


def upgrade_empty_install(source, commit):
    dispatcher=Path('/usr/local/libexec/lhm-claude-dispatcher')
    link=Path('/usr/local/libexec/lhm-ads-followups')
    if hashlib.sha256(dispatcher.read_bytes()).hexdigest()!='0db4ecf3286e8ba26e91fbcaf3346c473ef76438f9f3d99937884f7872ee6ec6':
        raise ValueError('Installed dispatcher changed; inspect before upgrade')
    if list(Path('/var/lib/lhm-ads-followups').glob('ads-followup-*.json')):
        raise ValueError('Nonempty follow-up state requires explicit migration review')
    old=link.resolve();backup=Path('/var/lib/lhm-ads-followup-install')/commit
    backup.mkdir(mode=0o700)
    (backup/'previous-source.txt').write_text(str(old)+'\n')
    subprocess.run(['systemctl','stop','lhm-ads-followups-tick.timer','lhm-ads-followups-tick.service','lhm-ads-followups.service'],check=True)
    try:
        temporary=link.with_name(link.name+'.upgrade');temporary.symlink_to(source,target_is_directory=True);os.replace(temporary,link)
        subprocess.run(['systemctl','start','lhm-ads-followups.service','lhm-ads-followups-tick.timer'],check=True)
        subprocess.run(['systemctl','is-active','--quiet','lhm-ads-followups.service','lhm-ads-followups-tick.timer'],check=True)
        receipt={'source_commit':commit,'source':str(source),'previous_source':str(old),'schedule_count':0,'email_sent':False,
                 'backup':str(backup),'dispatcher_sha256':hashlib.sha256(dispatcher.read_bytes()).hexdigest(),
                 'source_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir() if p.is_file()}}
        (backup/'installation-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    except BaseException:
        temporary=link.with_name(link.name+'.rollback');temporary.symlink_to(old,target_is_directory=True);os.replace(temporary,link)
        subprocess.run(['systemctl','start','lhm-ads-followups.service','lhm-ads-followups-tick.timer'],capture_output=True)
        raise


def install(release, commit):
    if os.geteuid()!=0 or len(commit)!=40 or any(c not in '0123456789abcdef' for c in commit):
        raise ValueError('Root and a verified full source commit required')
    source=release/'plugins/lhm-system-ops/assets/ads-followups'
    for p in source.glob('*.py'):compile(p.read_text(),str(p),'exec')
    if Path('/usr/local/libexec/lhm-ads-followups').is_symlink():
        return upgrade_empty_install(source,commit)
    dispatcher=Path('/usr/local/libexec/lhm-claude-dispatcher')
    instructions=Path('/home/claudeworker/.claude/CLAUDE.md')
    if hashlib.sha256(dispatcher.read_bytes()).hexdigest()!=DISPATCH_SHA:raise ValueError('Dispatcher predecessor changed')
    if hashlib.sha256(instructions.read_bytes()).hexdigest()!=INSTRUCTION_SHA:raise ValueError('Worker instructions changed; reconcile first')
    if not Path('/usr/local/libexec/lhm-task-router/closeout/closeout_mcp.py').is_file():raise ValueError('Existing task binding helper required')
    bridge=Path('/home/claudeworker/.config/lhm-bridge')
    config=bridge/'voyager-review.mcp.json';settings=bridge/'task-execution.settings.json'
    cfg=json.loads(config.read_text());permissions=json.loads(settings.read_text())
    if 'LHMFollowup' in cfg['mcpServers']:raise ValueError('Already configured; inspect existing installation')
    if 'GoogleAds' not in cfg['mcpServers']:raise ValueError('Existing Google Ads MCP required')
    link=Path('/usr/local/libexec/lhm-ads-followups')
    units=['lhm-ads-followups.service','lhm-ads-followups-tick.service','lhm-ads-followups-tick.timer']
    if link.exists() or link.is_symlink() or any((Path('/etc/systemd/system')/n).exists() for n in units):
        raise ValueError('Existing follow-up runtime must be reconciled, not overwritten')
    backup=Path('/var/lib/lhm-ads-followup-install')/commit
    backup.mkdir(parents=True,mode=0o700)
    paths=[dispatcher,instructions,config,settings]
    for p in paths:
        target=backup/p.name;shutil.copy2(p,target);target.chmod(0o600)
    cfg['mcpServers']['LHMFollowup']={'type':'stdio','command':'/usr/bin/python3','args':['-B',str(link/'mcp.py')]}
    allowed=permissions.setdefault('allowedMcpServers',[])
    if {'serverName':'LHMFollowup'} not in allowed:allowed.append({'serverName':'LHMFollowup'})
    rules=permissions.setdefault('permissions',{})
    for name in ['schedule_ads_followup','cancel_ads_followup']:
        value='mcp__LHMFollowup__'+name
        if value not in rules.setdefault('ask',[]):rules['ask'].append(value)
    for name in ['get_followup_context','preview_ads_followup','list_ads_followups']:
        value='mcp__LHMFollowup__'+name
        if value not in rules.setdefault('allow',[]):rules['allow'].append(value)
    try:
        atomic_existing(dispatcher,patched_dispatcher(dispatcher.read_text()).encode())
        atomic_existing(instructions,(instructions.read_text()+RULES).encode())
        atomic_existing(config,(json.dumps(cfg,indent=2)+'\n').encode())
        atomic_existing(settings,(json.dumps(permissions,indent=2)+'\n').encode())
        link.symlink_to(source,target_is_directory=True)
        for name in units:shutil.copy2(source/name,Path('/etc/systemd/system')/name)
        state=Path('/var/lib/lhm-ads-followups');state.mkdir(mode=0o700);state.chmod(0o700)
        subprocess.run(['systemctl','daemon-reload'],check=True)
        subprocess.run(['systemctl','enable','--now','lhm-ads-followups.service','lhm-ads-followups-tick.timer'],check=True,capture_output=True)
        subprocess.run(['systemctl','is-active','--quiet','lhm-ads-followups.service','lhm-ads-followups-tick.timer'],check=True)
        receipt={'source_commit':commit,'source':str(source),'backup':str(backup),'recipient':'michael@localhealthmarketing.com.au',
                 'schedule_count':len(list(state.glob('ads-followup-*.json'))),'email_sent':False,
                 'existing_sessions':'not restarted; reconnect MCP as needed','ads_permissions':'existing read-only reader unchanged',
                 'dispatcher_sha256':hashlib.sha256(dispatcher.read_bytes()).hexdigest(),
                 'source_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir() if p.is_file()}}
        (backup/'installation-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(json.dumps(receipt))
    except BaseException:
        subprocess.run(['systemctl','disable','--now','lhm-ads-followups-tick.timer','lhm-ads-followups.service'],capture_output=True)
        for p in paths:atomic_existing(p,(backup/p.name).read_bytes())
        for name in units:(Path('/etc/systemd/system')/name).unlink(missing_ok=True)
        if link.is_symlink():link.unlink()
        subprocess.run(['systemctl','daemon-reload'],capture_output=True)
        raise

if __name__=='__main__':install(Path(sys.argv[1]).resolve(),sys.argv[2])
