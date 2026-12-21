#!/usr/bin/env python3
"""Prepare hash-bound live deltas, preserving scoped approval/feedback policies."""
import argparse
import ast
import hashlib
from pathlib import Path

ROUTERS = {'86f3740e1319b80d83f791bfdc8149e02e28140b6b12e493b1a4e22e0afa8862',
           '0409c9a84ad74493814caf79b1756feb737ec4a483d7efaa43b9190a7d7432d3'}
DISPATCH = 'fa76a77b66ecf0e69dd388773128401f26273a0b9e62a0a4353f6f49e031b6dd'


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Scoped anchor changed; reconcile source before deployment')
    return source.replace(before, after, 1)


def prepare(source, kind):
    digest=hashlib.sha256(source.encode()).hexdigest()
    allowed=ROUTERS if kind=='router' else {DISPATCH}
    if digest not in allowed:
        raise ValueError('Live preimage changed; reconcile before deployment')
    canonical=Path(__file__).with_name(kind+'.py').read_text()
    if kind=='router':
        a=canonical.index('    if receipt.get(\'execution_target\'):')
        b=canonical.index("    if provider == 'codex':",a)
        source=replace(source,"def session_link(provider, thread_id, config, receipt):\n",
                       "def session_link(provider, thread_id, config, receipt):\n"+canonical[a:b])
        before='''        target_environment = execution_target(instruction)
        if target_environment:
            raise ValueError("Explicit execution target " + target_environment
                             + " requires a verified hosted adapter; not submitted; no VPS substitution")
'''
        a=canonical.index('        target_environment = execution_target(instruction)')
        b=canonical.index('        self.check_freshness()',a)
        after=canonical[a:b]
        if 'from scoped_approval import admission_text' in source:
            after=after.replace('        hosted = None', "        if target_environment and feedback is not None:\n            raise ValueError('Hosted route requires direct human authority')\n        hosted = None")
        source=replace(source,before,after)
        a=canonical.index('        if hosted:\n            from hosted_dispatch import PROVIDERS')
        b=canonical.index("        existing = self.state",a)
        anchor="        existing = self.state / f'{task_id}.json'\n"
        source=replace(source,anchor,canonical[a:b]+anchor)
        a=canonical.index('        if hosted and existing.exists():')
        b=canonical.index('        if existing.exists():',a)
        anchor='        handoff = None\n'
        source=replace(source,anchor,anchor+canonical[a:b])
        anchor="                   'permission_ceiling': 'prepare_for_review', 'context_messages': context_messages}\n"
        source=replace(source,anchor,anchor+"        if hosted:\n            request.update(execution_target=target_environment, hosted_binding=hosted)\n")
        anchor="            request.update(handoff_mode='provider_execution', permission_ceiling='provider_tool_approval')\n"
        source=replace(source,anchor,anchor+"        if hosted:\n            request.update(handoff_mode='hosted_review', permission_ceiling='prepare_for_review')\n")
        anchor="        result = {k: request[k] for k in ['task_id', 'task_url', 'request_id', 'provider', 'reason', 'client_id', 'title']}\n"
        source=replace(source,anchor,"        if request.get('execution_target') != receipt.get('execution_target'):\n            receipt = {'status': 'failed', 'error': 'Execution target receipt mismatch'}\n"+anchor)
        # Preserve either live preview shape; add only explicit execution target.
        anchor="'provider', 'reason', 'permission_ceiling'"
        if source.count(anchor)!=1:raise ValueError('Preview shape changed')
        source=replace(source,anchor,anchor+", 'execution_target'")
    elif kind=='dispatch':
        for signature in ['def prepare(request):', 'def launch(request, run, client_root):']:
            source=replace(source, signature+'\n', signature+"\n    if request.get('execution_target'):\n        raise ValueError('Hosted request cannot enter a local provider worker')\n")
        anchor='            prepare(request)\n'
        a=canonical.index("            if request.get('execution_target'):")
        b=canonical.index('        except Exception as exc:',a)
        source=replace(source,anchor,canonical[a:b])
        a=canonical.index("        if receipt.get('execution_target'):")
        b=canonical.index('        work = WORK / run.name',a)
        anchor='        work = WORK / run.name\n'
        source=replace(source,anchor,canonical[a:b]+anchor)
    else:raise ValueError('Unknown repair kind')
    ast.parse(source)
    return source


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['router','dispatch'])
    p.add_argument('preimage',type=Path);p.add_argument('candidate',type=Path);a=p.parse_args()
    if a.candidate.exists():raise ValueError('Refuse to overwrite a candidate')
    value=prepare(a.preimage.read_text(),a.kind);a.candidate.write_text(value)
    print(hashlib.sha256(value.encode()).hexdigest())
