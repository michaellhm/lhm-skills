#!/usr/bin/env python3
"""Produce a scoped router candidate; never writes to production or changes metadata."""
import argparse
import ast
import hashlib
from pathlib import Path

PREIMAGES = {
    '25ec6c38ae2495520c58ad47ea743109bbf6974e6b872eb6aa8e6e0c4cd1dfa7',
    '81c7b68f8e0f09d84020cc7c50bfe93a9a56657a789cf3797c4439ae44f3b998',
}

def prepare(source):
    if hashlib.sha256(source.encode()).hexdigest() not in PREIMAGES:
        raise ValueError('Live preimage changed; reconcile before deployment')
    canonical = Path(__file__).with_name('router.py').read_text()
    start = canonical.index('\ndef admission_text')
    end = canonical.index('\ndef explicit_provider', start)
    out = source.replace('\ndef explicit_provider', canonical[start:end].replace('def admission_text(', 'def bounded_admission_text(')+'\ndef explicit_provider', 1)
    if "from scoped_approval import admission_text" in source:
        old = "        admission = admission_text(instruction, explicit_provider(instruction)) if feedback is None else instruction"
        if old not in out:
            raise ValueError('Existing scoped approval contract changed')
        out = out.replace(old,old+"\n        admission = bounded_admission_text(admission)",1)
    else:
        old = "        instruction = plain(msg.get('message', '')) if msg else ''"
        out = out.replace(old,old+"\n        authority_text = bounded_admission_text(instruction)",1)
        old = 'or re.search(r"\\b(do not|don\'t|never|stop|cancel|hold|pause)\\b", instruction, re.I)):'
        if old not in out:
            raise ValueError('Admission guard changed')
        out = out.replace(old,old.replace('instruction, re.I', 'authority_text, re.I'),1)
    start = canonical.index('        target_environment = execution_target(instruction)')
    end = canonical.index('        self.check_freshness()',start)
    old = '        self.check_freshness()\n        context_messages'
    if old not in out:
        raise ValueError('Context boundary changed')
    out = out.replace(old,canonical[start:end]+old,1)
    ast.parse(out)
    return out

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('preimage',type=Path)
    p.add_argument('candidate',type=Path)
    args=p.parse_args()
    if args.candidate.exists():
        raise ValueError('Refuse to overwrite existing candidate')
    data=prepare(args.preimage.read_text())
    args.candidate.write_text(data)
    print(hashlib.sha256(data.encode()).hexdigest())
