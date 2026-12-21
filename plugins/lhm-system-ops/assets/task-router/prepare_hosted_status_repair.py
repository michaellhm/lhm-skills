#!/usr/bin/env python3
"""Prepare only the observed fcbb39a router status-race repair; never install."""
import ast
import hashlib
from pathlib import Path
import argparse

PREIMAGES={'3ff115165ebcf8cf2f34e83b5c639dafeb4da54730376549fd558c1e6ec3f884',
           '214db31a80c2f668a60ce7bee21ffae0f74b520650a4730f51516caa29e01c2b'}


def prepare(source):
    if hashlib.sha256(source.encode()).hexdigest() not in PREIMAGES:
        raise ValueError('Installed router changed; reconcile before deployment')
    before="        if request.get('execution_target') != receipt.get('execution_target'):\n"
    after="        pending_hosted = (request.get('execution_target') and receipt.get('execution_target') is None\n                          and receipt.get('status') in {'queued', 'starting'})\n        if request.get('execution_target') != receipt.get('execution_target') and not pending_hosted:\n"
    if source.count(before)!=1:raise ValueError('Status guard changed')
    out=source.replace(before,after,1);ast.parse(out);return out


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('preimage',type=Path);p.add_argument('candidate',type=Path);a=p.parse_args()
    if a.candidate.exists():raise ValueError('Refuse to overwrite candidate')
    value=prepare(a.preimage.read_text());a.candidate.write_text(value)
    print(hashlib.sha256(value.encode()).hexdigest())
