"""Read only Claude's existing AdPulse connector status before a Ted Ads launch."""
import os
from pathlib import Path
import pwd
import re
import subprocess
import time


WORKER_HOME = Path('/home/claudeworker')
CONNECTOR = 'claude.ai AdPulse MCP'


def is_ads(request):
    if (request.get('provider') != 'claude' or request.get('site_workspace')
            or request.get('execution_target') or request.get('feedback_authority')
            or request.get('permission_ceiling') == 'registered_prototype_revision'):
        return False
    return bool(re.search(r'\b(?:google[ -]ads|adpulse)\b', request.get('title', ''), re.I)
                or re.search(r'\bservice\s*=\s*google-ads\b', request.get('description', ''), re.I))


def connector_state():
    """A new native connection lets Claude use its saved OAuth grant. Never log CLI output."""
    try:
        if pwd.getpwuid(os.geteuid()).pw_name != 'claudeworker':
            return 'unavailable'
        result = subprocess.run(
            [str(WORKER_HOME / '.local/bin/claude'), 'mcp', 'get', CONNECTOR],
            cwd=WORKER_HOME, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, timeout=15,
            env={**os.environ, 'HOME': str(WORKER_HOME), 'NO_COLOR': '1',
                 'DISABLE_AUTOUPDATER': '1'})
    except (KeyError, OSError, ValueError, subprocess.TimeoutExpired):
        return 'unavailable'
    lines = [s.strip() for s in result.stdout.splitlines()]
    if result.returncode or lines.count(CONNECTOR + ':') != 1 or 'Scope: claude.ai config' not in lines:
        return 'unavailable'
    statuses = [s for s in lines if s.startswith('Status:')]
    if len(statuses) != 1:
        return 'unavailable'
    if re.fullmatch(r'Status:\s*[✔✓]?\s*Connected', statuses[0]):
        return 'connected'
    if re.fullmatch(r'Status:\s*[!]?\s*Needs authentication', statuses[0]):
        return 'needs_auth'
    return 'unavailable'


def launch_note(request):
    if not is_ads(request):
        return ''
    first = connector_state()
    status = first
    if first != 'connected':
        time.sleep(2)
        second = connector_state()
        if second == 'connected':
            status = 'reconnected'
        elif first != second:
            status = 'unavailable'
    prefix = '\nTed AdPulse startup check: ' + status + '. '
    if request.get('review_only_retry'):
        return prefix + ('Check tool availability only. Do not query client data, resume work, '
                         'request sign-in or repeat actions.')
    return prefix + ('Run the AdPulse preflight in lhm-marketing-hub:google-ads-orchestrator '
                     'after verifying scope, before diagnostics or action. Preserve the current task limits. '
                     'Verify in this session with the scoped read. A status alone never warrants a login '
                     'request. Retry the read once on connection failure. Do not replay writes.')
