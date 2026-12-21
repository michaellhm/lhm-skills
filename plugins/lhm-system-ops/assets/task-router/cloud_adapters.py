"""Supported hosted launch plans. No credentials, shell interpolation or local fallback."""
import re

TARGETS = {
    'claude_cloud': {
        'provider': 'claude', 'runtime': 'anthropic_hosted',
        'handoff_url': 'https://claude.ai/code',
        'requirements': ['claude.ai login', 'GitHub repository connection',
                         'Anthropic-managed environment', 'cloud-scoped connectors'],
    },
    'codex_cloud': {
        'provider': 'codex', 'runtime': 'openai_hosted',
        'handoff_url': 'https://chatgpt.com/',
        'requirements': ['ChatGPT login', 'verified saved Cloud configuration (not runtime ID)',
                         'repository connection', 'cloud-scoped connectors'],
    },
    'antigravity': {
        'provider': 'antigravity', 'runtime': 'google_hosted',
        'handoff_url': 'https://antigravity.google.com',
        'requirements': ['eligible signed-in account', 'Hosted remote agents enabled',
                         'remote project resources', 'cloud-scoped connectors'],
    },
}



def saved_codex_environment(value):
    return (isinstance(value,str) and value!='asenvcfg_base' and bool(re.fullmatch(
        r'(?:[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}~)?asenvcfg_[A-Za-z0-9_-]{1,160}',value)))


def plan(target, prompt, *, executable, environment_id=None, project=None,
         cli_family=None):
    """Construct argv only after installed CLI support and identity are verified."""
    if target not in TARGETS or not isinstance(prompt, str) or not prompt.strip():
        raise ValueError('Exact hosted target and bounded prompt required')
    if not executable.startswith('/') or len(prompt.encode()) > 28000:
        raise ValueError('Absolute verified executable and bounded prompt required')
    if target == 'claude_cloud':
        # --environment ccpool selects SELF-HOSTED; never use it for Anthropic-hosted.
        if environment_id:
            raise ValueError('Self-hosted environment override forbidden')
        return [executable, '--cloud', prompt]
    if target == 'codex_cloud':
        if cli_family == 'native-cloud-exec':
            if not saved_codex_environment(environment_id):
                raise ValueError('Verified saved repository-bound configuration required, not runtime ID')
            # Native Cloud cannot enforce local sandbox/profile flags. Prompt is stdin.
            return [executable,'exec','--cloud','--env',environment_id,'--skip-git-repo-check','--json','-']
        if not environment_id or not re.fullmatch(r'[A-Za-z0-9_-]{1,160}', environment_id):
            raise ValueError('Verified Codex Cloud environment ID required')
        # This installed CLI family targets Legacy Cloud. Browser Cloud proof
        # does not establish a callable legacy environment or task namespace.
        if cli_family == 'cloud-exec':
            return [executable, 'cloud', 'exec', '--env', environment_id, prompt]
        raise ValueError('Installed Codex Cloud CLI family must be verified')
    # Official Remote Agents docs establish interactive --remote-agent, not the
    # headless combination. Do not invent unattended support from separate flags.
    raise ValueError('Antigravity remote project handoff required; unattended combination unverified')



def codex_native_resume_plan(thread_id, *, executable):
    if (not executable.startswith('/') or not re.fullmatch(
            r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',thread_id)):
        raise ValueError('Exact saved native Cloud thread and verified executable required')
    # Resume inherits the saved environment/model; never supply a new --env.
    return [executable,'exec','resume','--cloud','--skip-git-repo-check','--json',thread_id,'-']


def capability(target):
    return {**TARGETS[target], 'status': 'needs_setup',
            'launch_verified': False, 'local_fallback': False}


def claude_launch_receipt(output):
    match = re.search(r'https://claude\.ai/code/(session_[A-Za-z0-9]+)(?:\?[^\s]*)?', output)
    if not match:
        return {'status': 'launch_unknown', 'runtime_verified': False}
    return {'status': 'submitted', 'thread_id': match.group(1),
            'chat_url': 'https://claude.ai/code/' + match.group(1),
            'runtime_verified': False}
