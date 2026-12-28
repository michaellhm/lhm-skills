"""Record an operator-verified authorisation. Install on the host only."""
import json
import os
from pathlib import Path
import re
import sys
import time

ROOT = Path('/opt/lhm-plugin-releases/planned-work/grants')


def record(payload):
    if os.geteuid() or len(payload) > 4096:
        raise ValueError('Bounded operator input required')
    data = json.loads(payload)
    required = {'task', 'message', 'reviewer', 'ted', 'workspace', 'project', 'client',
                'body', 'snapshot', 'thread', 'approval_turn', 'expires'}
    if set(data) != required or type(data['task']) is not int or data['task'] < 1:
        raise ValueError('Invalid grant schema')
    if not re.fullmatch(r'dm[1-9][0-9]*', data['message']) or not all(
            re.fullmatch(r'[a-f0-9]{64}', data[k]) for k in ('body', 'snapshot')):
        raise ValueError('Exact task, message and reviewed snapshot are required')
    now = int(time.time())
    if type(data['expires']) is not int or not now < data['expires'] <= now + 72 * 3600:
        raise ValueError('Invalid expiry')
    data.update(scope='claude-private-review-v1', issued=now)
    path = ROOT / ('%s-%s.json' % (data['task'], data['message']))
    with path.open('x') as fp:
        json.dump(data, fp, sort_keys=True)
        os.fchmod(fp.fileno(), 0o644)
    print(path.name, data['scope'], data['expires'])


if __name__ == '__main__':
    record(sys.stdin.read(4097))
