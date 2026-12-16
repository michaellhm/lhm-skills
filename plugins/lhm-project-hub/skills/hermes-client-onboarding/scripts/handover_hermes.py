#!/usr/bin/env python3
"""Root operator bridge: host Gmail worker, container Drive; no credential copies."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from handover_run import process, validate_trigger, exit_status


def invoke(command, payload):
    result = subprocess.run(command, input=json.dumps(payload), text=True, capture_output=True, timeout=600)
    if result.returncode:
        raise RuntimeError('bounded_transport_failed')
    return json.loads(result.stdout)


def run(config, registry, apply=False, scheduled=False, self_test=False):
    validate_trigger(config, scheduled)
    root = Path(__file__).resolve().parent
    code = "import sys,json,asyncio;sys.path.insert(0,sys.argv[1]);from handover_email import poll;c,r=json.load(sys.stdin);print(json.dumps(asyncio.run(poll(c,r))))"
    events = invoke(['runuser','-u','codexworker','--','/opt/lhm-workspace-mcp/bin/python','-c',code,str(root)], [config,registry])
    cfg = dict(config, mode='apply' if apply else 'dry-run')
    remote_root = config['container_scripts_path']
    if not remote_root.startswith('/opt/data/immutable-plugin-releases/') or '..' in Path(remote_root).parts:
        raise ValueError('immutable_container_release_required')
    if self_test:
        code = "import sys,json;sys.path.insert(0,sys.argv[1]);from handover_apply import metadata;import importlib.util;c=json.load(sys.stdin);s=importlib.util.spec_from_file_location('g',c['google_api_path']);g=importlib.util.module_from_spec(s);s.loader.exec_module(g);d=g.build_service('drive','v3');from drive_delivery import verify_parent;[(verify_parent(d,c[p],c[a])) for p,a in [('knowledge_clients_parent_id','knowledge_drive_id'),('current_clients_parent_id','workspace_drive_id')]];assert metadata(d,c['knowledge_clients_parent_id'])['name']=='20 Clients';assert metadata(d,c['current_clients_parent_id'])['name']=='Current Clients';print(json.dumps({'roots_verified':True}))"
        check=invoke(['docker','exec','-i','hermes','python','-c',code,remote_root], cfg)
        return {'self_test':check,'events':process(events,registry,dict(cfg,mode='dry-run'))}
    def remote_apply(event, records, settings):
        code = "import sys,json;sys.path.insert(0,sys.argv[1]);from handover_apply import apply;e,r,c=json.load(sys.stdin);print(json.dumps(apply(e,r,c)))"
        return invoke(['docker','exec','-i','hermes','python','-c',code,remote_root],[event,records,settings])
    return process(events,registry,cfg,remote_apply)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',required=True);p.add_argument('--registry',required=True)
    p.add_argument('--apply',action='store_true');p.add_argument('--scheduled',action='store_true');p.add_argument('--self-test',action='store_true')
    a=p.parse_args();c=json.loads(Path(a.config).read_text());r=json.loads(Path(a.registry).read_text())
    result=run(c,r,a.apply,a.scheduled,a.self_test);print(json.dumps(result,indent=2))
    return exit_status(result['events'] if a.self_test else result)

if __name__=='__main__':sys.exit(main())
