import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import codex_native_cloud as n
import hosted_dispatch as h
from test_hosted_dispatch import fixture


def registered():
    b=fixture();b.update(execution_target='codex_cloud',runtime='openai_hosted',mode='native_codex_launch',
        work_policy='read_only',environment_verified=True,environment_config_id='00000000-1111-2222-3333-444444444444~asenvcfg_saved',
        repository='example/skills',environment_config_version='hash~cecfgver_saved')
    b.pop('thread_id');b.pop('chat_url')
    return b


class NativeCloudTests(unittest.TestCase):
    def test_exact_native_argv_stdin_and_no_local_permission_flags(self):
        b=registered();a=n.argv(b)
        self.assertEqual(a[1:5],['exec','--cloud','--env',b['environment_config_id']])
        self.assertEqual(a[-3:],['--skip-git-repo-check','--json','-'])
        self.assertNotIn('--sandbox',a);self.assertNotIn('--dangerously-bypass-approvals-and-sandbox',a)
        for bad in ['asenvcfg_base','ccarenv_runtime','env;touch x','ccpool_selfhosted']:
            with self.assertRaises(ValueError):n.argv({**b,'environment_config_id':bad})
        for key,value in [('environment_verified',False),('work_policy','publish'),('execution_target','claude_cloud')]:
            with self.assertRaises(ValueError):n.argv({**b,key:value})

    def test_native_resume_cannot_select_another_environment_or_last_thread(self):
        from cloud_adapters import codex_native_resume_plan
        tid='00000000-1111-2222-3333-444444444444'
        command=codex_native_resume_plan(tid,executable='/opt/codex')
        self.assertEqual(command[1:4],['exec','resume','--cloud']);self.assertNotIn('--env',command)
        for value in ['--last','task_legacy','../thread']:
            with self.assertRaises(ValueError):codex_native_resume_plan(value,executable='/opt/codex')

    def test_polled_file_binds_source_and_environment_evidence(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b};tid='00000000-1111-2222-3333-444444444444'
        receipt={'request_id':r['request_id'],'execution_target':'codex_cloud','environment_config_id':b['environment_config_id'],
                 'environment_config_version_expected':b['environment_config_version'],'source_expected':b['source_commit'],
                 'status':'running','thread_id':tid,'chat_url':'https://chatgpt.com/local/'+tid}
        with tempfile.TemporaryDirectory() as d,patch.object(n,'ROOT',Path(d)),patch.object(n,'UID',os.getuid()):
            p=Path(d)/r['request_id']/'output';p.mkdir(parents=True)
            n.write(p/'receipt.json',receipt);self.assertEqual(n.poll(r)['thread_id'],tid)
            n.write(p/'receipt.json',{**receipt,'source_expected':'b'*40})
            with self.assertRaises(ValueError):n.poll(r)

    def test_interrupt_is_scoped_and_does_not_break_other_dispatch(self):
        with patch.object(n.subprocess,'run',side_effect=subprocess.TimeoutExpired('systemctl',10)):
            self.assertFalse(n.interrupt('ted-route-123-dm123'))
        with self.assertRaises(ValueError):n.interrupt('other;unit')

    def test_native_binding_remains_exact_human_client_contract(self):
        b=registered();cfg={'hosted_bindings':{b['request_id']:b}}
        args=dict(task_id=b['task_id'],instruction_id=b['instruction_message_id'],instruction_sha256=b['instruction_sha256'],target='codex_cloud')
        selected=h.binding(cfg,**args);self.assertEqual(selected['mode'],'native_codex_launch')
        self.assertNotIn('thread_id',selected)
        with self.assertRaises(ValueError):h.binding(cfg,**{**args,'instruction_sha256':'0'*64})

    def test_schedule_is_background_nonroot_and_preserves_existing_tools(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b}
        with tempfile.TemporaryDirectory() as d, patch.object(n,'ROOT',Path(d)), patch.object(n,'verify_cli'),patch.object(n.os,'chown'),patch.object(n.subprocess,'run') as run:
            self.assertEqual(n.schedule(r)['status'],'submitted')
            command=run.call_args.args[0]
            self.assertIn('--unit=lhm-cloud-'+r['request_id'],command)
            self.assertIn('--property=User=codexworker',command)
            self.assertIn('--property=ProtectHome=tmpfs',command)
            self.assertNotIn('worker.py',command)
            with self.assertRaises(FileExistsError):n.schedule(r)

    def test_replay_and_unknown_never_start_another_executor(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b}
        with tempfile.TemporaryDirectory() as d,patch.object(n,'schedule',return_value={'status':'launch_unknown'}) as schedule,patch.object(n,'poll',return_value=None):
            a=h.track(r,d,Path(d)/'state');z=h.track(r,d,Path(d)/'state')
            self.assertEqual(schedule.call_count,1);self.assertEqual(a,z);self.assertEqual(z['status'],'launch_unknown')

    def test_progress_and_result_pin_the_first_cloud_thread(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b}
        tid='00000000-1111-2222-3333-444444444444'
        result={'request_id':r['request_id'],'execution_target':'codex_cloud','environment_config_id':b['environment_config_id'],
                'thread_id':tid,'chat_url':'https://chatgpt.com/local/'+tid,'status':'running'}
        with tempfile.TemporaryDirectory() as d,patch.object(n,'schedule',return_value={'status':'submitted'}) as schedule,patch.object(n,'poll',side_effect=lambda _:copy.deepcopy(result)):
            a=h.track(r,d,Path(d)/'state');self.assertEqual(a['status'],'running')
            result.update(status='needs_review',result='Read-only result')
            z=h.track(r,d,Path(d)/'state');self.assertEqual(z['status'],'needs_review');self.assertEqual(schedule.call_count,1)
            result['thread_id']='00000000-1111-2222-3333-555555555555'
            with self.assertRaises(ValueError):h.track(r,d,Path(d)/'state')

    def test_poll_refuses_identity_swap_and_symlink(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b}
        with tempfile.TemporaryDirectory() as d,patch.object(n,'ROOT',Path(d)),patch.object(n,'read_json',return_value={'request_id':'other'}):
            p=Path(d)/r['request_id']/'output';p.mkdir(parents=True);(p/'receipt.json').write_text('{}')
            with self.assertRaises(ValueError):n.poll(r)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'file';p.write_text('{}');q=Path(d)/'link';q.symlink_to(p)
            with self.assertRaises(OSError):n.read_json(q,os.getuid())

    def test_real_worker_process_receipts_and_stdin(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b}
        tid='00000000-1111-2222-3333-444444444444'
        events=[{'type':'thread.started','thread_id':tid},{'type':'item.completed','item':{'type':'agent_message','phase':'final_answer','text':'Read-only result'}},{'type':'turn.completed'}]
        code='import sys,json; assert "Read-only hosted task" in sys.stdin.read(); '+ ';'.join('print('+repr(json.dumps(e))+',flush=True)' for e in events)
        with tempfile.TemporaryDirectory() as d,patch.object(n,'ROOT',Path(d)),patch.object(n,'CLI',Path(sys.executable)),patch.object(n,'verify_cli'),patch.object(n,'read_json',return_value=r),patch.object(n,'argv',return_value=[sys.executable,'-c',code]):
            run=Path(d)/r['request_id'];(run/'output').mkdir(parents=True)
            n.worker(run,timeout=10);v=json.loads((run/'output/receipt.json').read_text())
            self.assertEqual(v['status'],'needs_review');self.assertEqual(v['thread_id'],tid)
            self.assertEqual(v['result'],'Read-only result');self.assertFalse(v['source_verified'])

    def test_worker_timeout_keeps_unknown_without_retry(self):
        b=registered();r={**b,'provider':'codex','hosted_binding':b}
        code='import sys,time; sys.stdin.read(); time.sleep(5)'
        with tempfile.TemporaryDirectory() as d,patch.object(n,'ROOT',Path(d)),patch.object(n,'CLI',Path(sys.executable)),patch.object(n,'verify_cli'),patch.object(n,'read_json',return_value=r),patch.object(n,'argv',return_value=[sys.executable,'-c',code]):
            run=Path(d)/r['request_id'];(run/'output').mkdir(parents=True)
            n.worker(run,timeout=0.05);v=json.loads((run/'output/receipt.json').read_text())
            self.assertEqual(v['status'],'launch_unknown');self.assertNotIn('thread_id',v)


import test_task_router as base
import hashlib

class NativeRouterPipelineTests(unittest.TestCase):
    setUp=base.RoutingTests.setUp

    def native_request(self):
        instruction='@Ted use Codex Cloud to investigate. Do not make site changes.'
        self.messages[0]['message']=instruction
        b=registered();b['instruction_sha256']=hashlib.sha256(instruction.encode()).hexdigest()
        self.router.config['hosted_bindings']={b['request_id']:b}
        self.assertEqual(self.router.preview(123,'dm123')['execution_target'],'codex_cloud')
        self.router.submit(123,'dm123')
        request=json.loads((self.queue/'incoming'/(b['request_id']+'.json')).read_text())
        run=self.queue/'runs'/b['request_id'];run.mkdir(parents=True)
        return b,request,run

    def test_human_intake_native_tracking_and_single_handback(self):
        b,r,run=self.native_request();tid='00000000-1111-2222-3333-444444444444'
        receipt={'request_id':r['request_id'],'execution_target':'codex_cloud','environment_config_id':b['environment_config_id'],
                 'status':'running','thread_id':tid,'chat_url':'https://chatgpt.com/local/'+tid}
        with patch.object(n,'schedule',return_value={'status':'submitted'}) as schedule,patch.object(n,'poll',side_effect=lambda _:copy.deepcopy(receipt)):
            current=h.track(r,self.root/'evidence',self.root/'reservations');(run/'receipt.json').write_text(json.dumps(current))
            self.assertEqual(self.router.reconcile(123)['chat_url'],receipt['chat_url'])
            receipt.update(status='needs_review',result='Read-only source review')
            current=h.track(r,self.root/'evidence',self.root/'reservations');(run/'receipt.json').write_text(json.dumps(current))
            self.assertTrue(self.router.reconcile(123)['notification']['verified'])
            count=len(self.messages);self.router.reconcile(123);self.assertEqual(count,len(self.messages))
            self.assertEqual(schedule.call_count,1)

    def test_unknown_blocker_is_once_and_does_not_suppress_later_result(self):
        b,r,run=self.native_request()
        receipt={'request_id':r['request_id'],'provider':'codex','execution_target':'codex_cloud','status':'launch_unknown','error':'Admission uncertain'}
        (run/'receipt.json').write_text(json.dumps(receipt))
        state=self.router.reconcile(123);self.assertIsNotNone(state['blocker_notification']);self.assertIsNone(state['notification'])
        count=len(self.messages);self.router.reconcile(123);self.assertEqual(count,len(self.messages))
        tid='00000000-1111-2222-3333-444444444444'
        receipt.update(status='needs_review',thread_id=tid,chat_url='https://chatgpt.com/local/'+tid,result='Reconciled existing result')
        (run/'receipt.json').write_text(json.dumps(receipt))
        self.assertTrue(self.router.reconcile(123)['notification']['verified'])
