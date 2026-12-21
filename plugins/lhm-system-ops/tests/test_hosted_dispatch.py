import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import hosted_dispatch as h
import test_task_router as base


def fixture(task_id=123, instruction='@Ted use Claude Cloud to investigate. Do not make site changes.'):
    return {'enabled': True, 'request_id':f'ted-route-{task_id}-dm123', 'task_id':task_id,
            'instruction_message_id':'dm123', 'instruction_sha256':hashlib.sha256(instruction.encode()).hexdigest(),
            'client_id':'example', 'execution_target':'claude_cloud', 'mode':'existing_session',
            'permission_ceiling':'prepare_for_review', 'runtime':'anthropic_hosted',
            'source_commit':'a'*40, 'thread_id':'session_saved', 'chat_url':'https://claude.ai/code/session_saved'}


class HostedDispatchTests(unittest.TestCase):
    def test_no_binding_no_fallback_and_exact_hash_required(self):
        b=fixture(); config={'hosted_bindings':{b['request_id']:b}}
        args=dict(task_id=123,instruction_id='dm123',instruction_sha256=b['instruction_sha256'],target='claude_cloud')
        self.assertEqual(h.binding(config,**args)['thread_id'],'session_saved')
        with self.assertRaisesRegex(ValueError,'no VPS substitution'): h.binding({},**args)
        with self.assertRaises(ValueError): h.binding(config,**{**args,'instruction_sha256':'0'*64})
        for key,value in [('runtime','vps'),('permission_ceiling','publish'),('chat_url','https://evil.test/code/session_saved'),('mode','launch')]:
            bad=copy.deepcopy(config);bad['hosted_bindings'][b['request_id']][key]=value
            with self.assertRaises(ValueError):h.binding(bad,**args)

    def test_replay_tracks_same_session_and_rejects_rebound_client(self):
        b=fixture();request={**b,'provider':'claude','hosted_binding':b}
        evidence={**b,'runtime_verified':True,'status':'running'}
        with tempfile.TemporaryDirectory() as d, patch.object(h,'read_evidence',side_effect=lambda _:copy.deepcopy(evidence)):
            a=h.track(request,d,Path(d)/'reservations')
            evidence.update(status='needs_review',result='Verified one-row query')
            z=h.track(request,d,Path(d)/'reservations')
            self.assertEqual(a['thread_id'],z['thread_id']);self.assertEqual(z['status'],'needs_review')
            self.assertFalse(z['delivery_required'])
            evidence['client_id']='other'
            with self.assertRaises(ValueError):h.track(request,d,Path(d)/'reservations')

    def test_current_and_legacy_codex_links_require_exact_identity(self):
        for thread,path in [('task_saved','/codex/tasks/task_saved'),
                            ('00000000-1111-2222-3333-444444444444','/local/00000000-1111-2222-3333-444444444444')]:
            value={'execution_target':'codex_cloud','thread_id':thread,'chat_url':'https://chatgpt.com'+path}
            h.validate_session(value)
            for url in ['https://chatgpt.com'+path+'?hostId=other','https://evil.test'+path,
                        'https://chatgpt.com/local/00000000-1111-2222-3333-555555555555']:
                with self.assertRaises(ValueError):h.validate_session({**value,'chat_url':url})

    def test_runtime_and_result_evidence_cannot_be_assumed(self):
        b=fixture();request={**b,'provider':'claude','hosted_binding':b}
        for e in [{**b,'status':'needs_review','result':'x'}, {**b,'status':'needs_review','runtime_verified':True}]:
            with patch.object(h,'read_evidence',return_value=e), self.assertRaises(ValueError):h.snapshot(request,'/tmp')

    def test_hosted_request_cannot_start_local_provider_worker(self):
        import dispatch
        request={'execution_target':'claude_cloud'}
        with patch.object(dispatch.subprocess,'run',side_effect=AssertionError('local worker started')):
            with self.assertRaisesRegex(ValueError,'cannot enter a local'):dispatch.prepare(request)
            with self.assertRaisesRegex(ValueError,'cannot enter a local'):dispatch.launch(request,None,None)

    def test_evidence_refuses_provider_owned_file_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'receipt.json';p.write_text('{}');p.chmod(0o666)
            with self.assertRaises(ValueError):h.read_evidence(p)
            q=Path(d)/'link.json';q.symlink_to(p)
            with self.assertRaises(OSError):h.read_evidence(q)


class HostedRouterTests(unittest.TestCase):
    setUp = base.RoutingTests.setUp
    def test_registered_session_admission_and_handback(self):
        instruction='@Ted use Claude Cloud to investigate. Do not make site changes.'
        self.messages[0]['message']=instruction
        b=fixture(instruction=instruction)
        self.router.config['hosted_bindings']={b['request_id']:b}
        preview=self.router.preview(123,'dm123')
        self.assertEqual(preview['execution_target'],'claude_cloud')
        self.router.submit(123,'dm123')
        request=json.loads((self.queue/'incoming'/f"{b['request_id']}.json").read_text())
        self.assertEqual(self.router.contract(123,'dm123')[1],request)
        run=self.queue/'runs'/b['request_id'];run.mkdir(parents=True)
        with patch.object(h,'read_evidence',return_value={**b,'runtime_verified':True,'status':'needs_review','result':'Verified Cloud result'}):
            receipt=h.snapshot(request,'/tmp')
        (run/'receipt.json').write_text(json.dumps(receipt))
        state=self.router.reconcile(123)
        self.assertEqual(state['chat_url'],b['chat_url'])
        self.assertTrue(state['notification']['verified'])
        count=len(self.messages);self.router.reconcile(123);self.assertEqual(count,len(self.messages))
        self.messages.append({'id':'dm124','user':36398,'created':2,'message':'Stop work'})
        with self.assertRaises(ValueError):self.router.contract(123,'dm123')

    def test_hosted_queue_transition_does_not_report_a_failure(self):
        self.messages[0]['message']='@Ted use Claude Cloud to investigate. Do not make site changes.'
        b=fixture();self.router.config['hosted_bindings']={b['request_id']:b}
        state=self.router.submit(123,'dm123');self.assertEqual(state['status'],'queued')
        run=self.queue/'runs'/state['request_id'];run.mkdir(parents=True)
        (run/'receipt.json').write_text(json.dumps({'status':'starting','provider':'claude'}))
        self.assertEqual(self.router.status(123)['status'],'starting')
        (run/'receipt.json').write_text(json.dumps({'status':'running','provider':'claude'}))
        self.assertEqual(self.router.status(123)['status'],'failed')

    def test_local_receipt_cannot_claim_a_hosted_session(self):
        state=self.router.submit(123,'dm123')
        run=self.queue/'runs'/state['request_id'];run.mkdir(parents=True)
        b=fixture()
        (run/'receipt.json').write_text(json.dumps({**b,'status':'needs_review'}))
        state=self.router.status(123)
        self.assertEqual(state['status'],'failed');self.assertIsNone(state['chat_url'])

    def test_existing_local_executor_cannot_be_relabelled_cloud(self):
        self.router.submit(123,'dm123')
        self.messages[0]['message']='@Ted use Claude Cloud to investigate. Do not make site changes.'
        b=fixture();self.router.config['hosted_bindings']={b['request_id']:b}
        with self.assertRaisesRegex(ValueError,'Existing executor differs'):self.router.submit(123,'dm123')
