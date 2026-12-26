"""One hour per attended call. General desktop jobs never receive Ted's profile."""
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LIMIT = 3600
DESKTOP = Path('/opt/lhm-desktop')
PROFILE = 'lhm-ted-ads-profile'
LOCK = str(DESKTOP / 'browser-mcp')
POLICIES = '/etc/opt/chrome/policies/managed'
UNIT = 'lhm-ted-ads-browser'


def enrolled(config):
    marker = HERE / 'before' / 'ads-profile.binding'
    if not marker.exists():
        return False
    digest = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    if (marker.is_symlink() or marker.stat().st_uid or marker.stat().st_mode & 0o077
            or marker.read_text() != digest):
        raise ValueError('Ads profile is bound to a different workflow')
    return True


def command(persistent, fixture=False):
    """An operator-only pipe. No agent socket, shared user or general job receives saved state."""
    name = UNIT + ('-fixture' if fixture else '')
    props = ['RuntimeMaxSec=' + str(LIMIT), 'PrivateTmp=yes', 'ProtectHome=yes',
             'NoNewPrivileges=yes', 'ProtectSystem=strict', 'UMask=0077']
    if persistent:
        props += [
            'DynamicUser=yes', 'User=' + name, 'RuntimeDirectory=' + name,
            'RuntimeDirectoryMode=0700', 'PrivateDevices=yes', 'ProtectKernelTunables=yes',
            'ProtectControlGroups=yes', 'LimitCORE=0', 'TasksMax=320',
            'MemoryHigh=1408M', 'MemoryMax=1664M', 'CPUQuota=130%', 'TimeoutStopSec=10',
            'LoadCredential=xauth:/run/lhm-desktop/Xauthority',
            'BindReadOnlyPaths=' + str(HERE / 'chrome-policy') + ':' + POLICIES,
            'InaccessiblePaths=-/var/lib/lhm-client-workspaces -/var/lib/lhm-task-router '
            '-/etc/lhm-desktop -/var/lib/lhm-desktop -/run/lhm-browser-private -/run/lhm-desktop',
            'PartOf=lhm-display.service', 'After=lhm-display.service',
        ]
        if fixture:
            props += ['IPAddressDeny=any']
        else:
            props += ['StateDirectory=' + PROFILE, 'StateDirectoryMode=0700',
                      'IPAddressDeny=127.0.0.0/8 ::1/128 169.254.0.0/16 fe80::/64 '
                      '10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 '
                      '100.64.0.0/10 fc00::/7', 'IPAddressAllow=127.0.0.53/32']
        exe = ['/usr/bin/flock', '-n', LOCK, '/usr/bin/python3', '-I', '-B', str(HERE / 'desktop_session.py'),
               'fixture' if fixture else 'ads']
    else:
        if fixture:
            raise ValueError('Fixtures cannot use the shared bridge')
        props += ['User=claudeworker', 'TemporaryFileSystem=/run/lhm-browser-job',
                  'BindReadOnlyPaths=/run/lhm-browser-private/agent.sock:/run/lhm-browser-job/agent.sock']
        exe = [str(DESKTOP / 'agent-stdio')]
    return (['systemd-run', '--quiet', '--pipe', '--collect', '--wait', '--unit=' + name]
            + [v for p in props for v in ('-p', p)] + exe)


def launch(mode):
    fixture = mode == 'fixture'
    if mode not in ('fixture', 'ads') or os.geteuid() == 0:
        raise SystemExit('Run only in the dedicated service')
    runtime = Path(os.environ['RUNTIME_DIRECTORY'])
    creds = Path(os.environ['CREDENTIALS_DIRECTORY'])
    if runtime != Path('/run') / (UNIT + ('-fixture' if fixture else '')):
        raise SystemExit('Wrong browser service')
    policy = Path(POLICIES) / 'ted.json'
    if policy.read_bytes() != (HERE / 'chrome-policy' / 'ted.json').read_bytes():
        raise SystemExit('Browser policy missing')
    os.chdir(runtime)
    env = dict(HOME=str(runtime), DISPLAY=':73', XAUTHORITY=str(creds / 'xauth'),
               XDG_RUNTIME_DIR=str(runtime), LANG='C.UTF-8', PATH='/usr/local/bin:/usr/bin:/bin')
    if fixture:
        if 'STATE_DIRECTORY' in os.environ:
            raise SystemExit('Fixtures require an empty temporary home')
        args = ['/usr/bin/node', str(HERE / 'test_profile.cjs')]
    else:
        state = Path(os.environ['STATE_DIRECTORY'])
        if state != Path('/var/lib') / PROFILE or state.stat().st_mode & 0o077:
            raise SystemExit('Profile is not private')
        args = [str(DESKTOP / 'node_modules/.bin/playwright-mcp'),
                '--browser', 'chrome', '--sandbox', '--config', str(HERE / 'playwright.json'),
                '--viewport-size', '1280x720',
                '--idle-timeout', str(LIMIT * 1000), '--user-data-dir', str(state / 'chrome'),
                '--output-dir', str(runtime)]
    os.execve(args[0], args, env)


if __name__ == '__main__':
    launch(sys.argv[1])
