#!/usr/bin/env python3
"""Prepare only the native-Cloud callback delta against installed cbb755f files."""
import ast
import hashlib
from pathlib import Path
import argparse

PREIMAGES={'router':{'226cebcbbe50685142bd69b3b20891b0642849c7aa5e792c54eab18c170b2d40','08f0057faea667521754a8867ab5254bfef81f4ff37437342fded177340f9889'},
           'dispatch':{'5729febc89e9b2776a6352e2071273db8da9e613f1ec22271b4ecf9f6d488c97'}}

def replace(source,old,new):
    if source.count(old)!=1:raise ValueError('Scoped native Cloud anchor changed')
    return source.replace(old,new,1)


def prepare(source,kind):
    if hashlib.sha256(source.encode()).hexdigest() not in PREIMAGES[kind]:
        raise ValueError('Installed preimage changed; reconcile before deployment')
    canonical=Path(__file__).with_name(kind+'.py').read_text()
    if kind=='router':
        anchor="        result['notification'] = saved.get('notification')\n"
        source=replace(source,anchor,anchor+"        result['blocker_notification'] = saved.get('blocker_notification')\n")
        a=canonical.index('            blocker_key = ');b=canonical.index('                return state',a)
        source=replace(source,'            if not needs_link and not needs_result and not needs_delivery:\n',canonical[a:b])
        a=canonical.index('            if needs_blocker:');b=canonical.index('            if needs_link:',a)
        source=replace(source,'            if needs_link:\n',canonical[a:b]+'            if needs_link:\n')
    else:
        a=canonical.index("            except Exception:\n                if receipt.get('transport') == 'codex-native-cloud':")
        b=canonical.index('            atomic(run /',a)
        old="            except Exception:\n                current = {**receipt, 'status': 'blocked_on_evidence',\n                           'error': 'Hosted authority/evidence recheck failed; preserve saved session, no relaunch'}\n"
        source=replace(source,old,canonical[a:b])
    ast.parse(source);return source


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['router','dispatch']);p.add_argument('preimage',type=Path);p.add_argument('candidate',type=Path);a=p.parse_args()
    if a.candidate.exists():raise ValueError('Refuse to overwrite candidate')
    value=prepare(a.preimage.read_text(),a.kind);a.candidate.write_text(value);print(hashlib.sha256(value.encode()).hexdigest())
