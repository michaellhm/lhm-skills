import importlib.util
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ASSETS = Path(__file__).resolve().parents[1] / 'assets/ads-followups'
sys.path.insert(0, str(ASSETS))
import core
import host
spec = importlib.util.spec_from_file_location('followup_mail', ASSETS / 'mail.py')
mail = importlib.util.module_from_spec(spec);spec.loader.exec_module(mail)
spec = importlib.util.spec_from_file_location('followup_mcp', ASSETS / 'mcp.py')
mcp = importlib.util.module_from_spec(spec);spec.loader.exec_module(mcp)

NOW = datetime(2026, 12, 10, 4, 0, tzinfo=timezone.utc)
BIND = {'request_id': 'ted-route-123-dm456', 'session_id': '00000000-0000-0000-0000-000000000001',
        'client_id': 'example', 'client_name': 'Example', 'customer_id': '1234567890',
        'manager_id': '3947361921', 'task_id': 123, 'task_url': 'https://app.basicops.com/task123'}
SPEC = {'check_key': 'budget-check', 'run_at': '2026-12-22T08:00:00+11:00', 'timezone': 'Australia/Melbourne',
        'instruction_id': 'human-1', 'title': 'Budget and bidding follow-up', 'changes': 'Budget changed to $750, verified 10 December.',
        'baseline': 'Prior 28 days CPA $30; tracked calls, not unique patients.', 'expected_outcome': 'Budget remains $750; assess qualified CPA.',
        'success_stop_criteria': 'CPA <=$30; too early if fewer than 8 leads; no live changes.'}
RESULT = {'verdict': 'PASS', 'summary': 'Budget matches the agreed target.',
          'comparisons': ['Observed 22 December: $750 target, versus agreed $750.'],
          'next_action': 'Continue monitoring.', 'limitations': ['Not a count of confirmed patients.']}


def human(text='Check these changes in 12 days and email me the results.', ident='human-1', **extra):
    return {'type': 'user', 'uuid': ident, 'message': {'content': text}, **extra}


class Fake:
    def __init__(self): self.enqueues=[]; self.sends=[]; self.ready=False; self.fail_send=False
    def enqueue(self, request, binding):
        if request not in self.enqueues: self.enqueues.append(request)
    def result(self, ident):
        return {'text': '```ads_followup\n' + json.dumps(RESULT) + '\n```'} if self.ready else None
    def send(self, email, ident):
        self.sends.append((email, ident))
        if self.fail_send: raise TimeoutError()
        return {'id': '<test-message>'}
    def delivery(self, ident): return 'delivered'


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.store=core.Store(Path(self.tmp.name))
        self.authority=core.authorised_instruction([human()], 'human-1')
    def job(self):
        preview=self.store.preview(BIND, SPEC, self.authority, NOW)
        return self.store.schedule(preview, core.digest(preview))
    def get(self): return self.store.list(BIND['request_id'])[0]
    def test_preview_has_no_schedule_and_repeat_is_idempotent(self):
        preview=self.store.preview(BIND,SPEC,self.authority,NOW)
        self.assertEqual(self.store.list(BIND['request_id']),[])
        a=self.store.schedule(preview,core.digest(preview));b=self.store.schedule(preview,core.digest(preview))
        self.assertEqual(a,b);self.assertEqual(a['recipient'],core.RECIPIENT)
    def test_followups_remain_visible_across_same_task_feedback(self):
        job=self.job()
        self.assertEqual(self.store.list('ted-route-123-dm999')[0]['id'],job['id'])
        p=self.store.preview({**BIND,'request_id':'ted-route-123-dm999'},SPEC,self.authority,NOW)
        self.assertEqual(p['id'],job['id'])
        with self.assertRaises(ValueError):self.store.schedule(p,core.digest(p))
    def test_conflicting_retry_or_changed_preview_rejected(self):
        self.job(); p=self.store.preview(BIND,{**SPEC,'baseline':'Changed'},self.authority,NOW)
        with self.assertRaises(ValueError):self.store.schedule(p,core.digest(p))
        with self.assertRaises(ValueError):self.store.schedule(p,'bad')
    def test_time_must_be_explicit_future_and_dst_consistent(self):
        for value in ['2026-12-22T08:00:00', '2026-12-22T08:00:00+10:00','2026-12-09T08:00:00+11:00']:
            with self.subTest(value=value),self.assertRaises(ValueError):core.validate({**SPEC,'run_at':value},NOW)
        self.assertEqual(core.validate(SPEC,NOW)['run_at'],'2026-12-21T21:00:00+00:00')
    def test_recipient_and_arbitrary_accounts_are_not_inputs(self):
        for field in ['recipient','customer_id','command']:
            with self.assertRaises(ValueError):core.validate({**SPEC,field:'anything'},NOW)
    def test_only_native_human_check_and_email_authority_accepted(self):
        for message in [human(isMeta=True),human(isSidechain=True),human(sourceToolUseID='tool-1'),
                        human('Review this in 12 days'),human('Do not email me; check it later'),human('Check later, email me draft only'),human('Check later and create me a Gmail draft email'),human('Check in 12 days and email the client')]:
            with self.subTest(message=message),self.assertRaises(ValueError):core.authorised_instruction([message],'human-1')
        with self.assertRaises(ValueError):core.authorised_instruction([human(),human('Stop this followup','human-2')],'human-1')
    def test_cancel_before_due_and_cross_task_denied(self):
        j=self.job()
        with self.assertRaises(ValueError):self.store.cancel(j['id'],'ted-route-999-dm456')
        self.store.cancel(j['id'],BIND['request_id']);fake=Fake();core.tick(self.store,fake,NOW+timedelta(days=20))
        self.assertEqual(fake.enqueues,[]);self.assertEqual(fake.sends,[])
    def test_due_flow_enqueues_once_then_emails_once(self):
        self.job();fake=Fake();core.tick(self.store,fake,NOW)
        self.assertEqual(fake.enqueues,[])
        due=NOW+timedelta(days=13);core.tick(self.store,fake,due);core.tick(self.store,fake,due)
        self.assertEqual(len(fake.enqueues),1);self.assertEqual(fake.sends,[])
        self.assertEqual(fake.enqueues[0]['profile'],'google_ads_readonly')
        fake.ready=True;core.tick(self.store,fake,due);core.tick(self.store,fake,due)
        self.assertEqual(len(fake.sends),1);self.assertEqual(self.get()['state'],'delivered')
        self.assertEqual(fake.sends[0][0]['to'],core.RECIPIENT)
    def test_unknown_send_and_crash_are_never_resent(self):
        self.job();fake=Fake();fake.ready=True;fake.fail_send=True
        due=NOW+timedelta(days=13);core.tick(self.store,fake,due);core.tick(self.store,fake,due)
        self.assertEqual(len(fake.sends),1);self.assertEqual(self.get()['state'],'delivery_uncertain')
        job=self.get();job['state']='sending';core.atomic(self.store.path(job['id']),job)
        core.tick(self.store,fake,due);self.assertEqual(len(fake.sends),1)
    def test_reader_missing_result_emails_failure_not_pass(self):
        self.job();fake=Fake();due=NOW+timedelta(days=13)
        core.tick(self.store,fake,due);core.tick(self.store,fake,due+timedelta(hours=3))
        self.assertIn('UNABLE TO ASSESS',fake.sends[0][0]['subject'])
    def test_malformed_report_and_empty_pass_rejected(self):
        for text in ['', '```ads_followup\n{}\n```', '```ads_followup\n'+json.dumps({**RESULT,'comparisons':[]})+'\n```']:
            with self.assertRaises(ValueError):core.assessment(text)
    def test_existing_queue_admission_is_not_replaced(self):
        root=Path(self.tmp.name)/'queue'
        for name in ['incoming','processed','failed','runs']:(root/name).mkdir(parents=True,exist_ok=True)
        registry=Path(self.tmp.name)/'registry.json';registry.write_text(json.dumps({'clients':{'example':{'customer_id':BIND['customer_id'],'manager_id':BIND['manager_id']}}}))
        req=core.request_for(self.job())
        with patch.object(host,'QUEUE',root),patch.object(host,'REGISTRY',registry):
            a=host.Adapter();a.enqueue(req,BIND);a.enqueue(req,BIND)
            p=root/'incoming'/(req['run_id']+'.json');self.assertEqual(json.loads(p.read_text()),req)
            p.write_text('{}')
            with self.assertRaises(ValueError):a.enqueue(req,BIND)
            self.assertEqual(p.read_text(),'{}')
    def test_fixed_recipient_and_no_cc_mail_route(self):
        calls=[]
        def send(path,data=None,query=None):calls.append((path,data,query));return {'id':'test'}
        j=self.job();email=core.render(j,RESULT)
        self.assertEqual(mail.run('send',{'email':email,'followup_id':j['id']},send),{'id':'test'})
        self.assertEqual(calls[0][1]['to'],core.RECIPIENT);self.assertNotIn('cc',calls[0][1])
        with self.assertRaises(ValueError):mail.run('send',{'email':{**email,'to':'client@example.com'},'followup_id':j['id']},send)
    def test_mcp_exposes_only_five_bounded_tools(self):
        names={t['name'] for t in mcp.dispatch({'method':'tools/list'})['tools']}
        self.assertEqual(names,host.OPS)
        self.assertNotIn('update_task',names)
        value=mcp.dispatch({'method':'tools/call','params':{'name':'execute_command','arguments':{}}})
        self.assertTrue(value['isError'])
    def test_binding_uses_protected_intake_not_worker_owned_request(self):
        base=Path(self.tmp.name);brain=base/'brain';work=base/'work';projects=base/'projects'
        intake=brain/'dispatch/task-router/processed'/(BIND['request_id']+'.json')
        intake.parent.mkdir(parents=True)
        request={**BIND,'provider':'claude','reviewer_id':36398,'client':{'vault_prefix':'20 Clients/Example/'}}
        intake.write_text(json.dumps(request));intake.chmod(0o644)
        run=work/BIND['request_id'];run.mkdir(parents=True)
        (run/'request.json').write_text('{}')  # Deliberately not the authoritative source.
        (run/'receipt.json').write_text(json.dumps({'thread_id':BIND['session_id']}))
        native=projects/'task'/(BIND['session_id']+'.jsonl');native.parent.mkdir(parents=True)
        native.write_text(json.dumps(human())+'\n')
        registry=base/'registry.json';registry.write_text(json.dumps({'clients':{'example':{
            'name':'Example','customer_id':BIND['customer_id'],'manager_id':BIND['manager_id'],'evidence_prefix':'20 Clients/Example/'}}}))
        original_stat=Path.stat
        def trusted_stat(path,*args,**kwargs):
            result=original_stat(path,*args,**kwargs)
            if path==intake:
                values=list(result);values[4]=10000;return os.stat_result(values)
            return result
        with patch.object(host,'BRAIN',brain),patch.object(host,'WORK',work),patch.object(host,'REGISTRY',registry),patch.object(host,'PROJECTS',projects),patch.object(Path,'stat',trusted_stat):
            binding,messages=host.bound(BIND['request_id'],BIND['session_id'])
            self.assertEqual(binding['customer_id'],BIND['customer_id']);self.assertEqual(messages[0]['uuid'],'human-1')
            intake.chmod(0o666)
            with self.assertRaisesRegex(ValueError,'Protected Hermes'):host.bound(BIND['request_id'],BIND['session_id'])

    def test_account_binding_change_blocks_launch(self):
        p=Path(self.tmp.name)/'registry.json';p.write_text(json.dumps({'clients':{'example':{'customer_id':'other','manager_id':BIND['manager_id']}}}))
        with patch.object(host,'REGISTRY',p),self.assertRaises(ValueError):host.Adapter().enqueue(core.request_for(self.job()),BIND)

class InstallerTests(unittest.TestCase):
    def test_only_followup_ids_added_to_existing_readonly_route(self):
        s=importlib.util.spec_from_file_location('followup_install',ASSETS/'install.py')
        m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
        original='def validate(profile, prefix, run_id):\n'+m.OLD+'\n        return False\n    return True\n'
        result=m.patched_dispatcher(original)
        namespace={'re':__import__('re')};exec(result,namespace)
        validate=namespace['validate']
        rid='claude-gads-followup-'+'a'*24
        self.assertTrue(validate('google_ads_readonly','claude-gads',rid))
        self.assertFalse(validate('marketing_orchestrator_readonly','claude-mktg',rid))
        self.assertTrue(validate('google_ads_readonly','claude-gads','claude-gads-20261210-01'))
        with self.assertRaises(ValueError):m.patched_dispatcher(result)

if __name__=='__main__':unittest.main()
