"""Offline tests. Optionally run against the exact Ted router preimage."""
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import install
import planned

THREAD = '12345678-1234-1234-1234-123456789abc'
SOURCE = os.environ.get('TED_ROUTER_SOURCE')


class Cases(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)
        self.task = dict(id=27, title='Test: Website', project={'id': 9}, url='https://app.basicops.com/55?l=x',
                         status='Accepted', assignee={'id': 12})
        self.msg = dict(id='dm33', user=12, created='2026-01-01',
                        message='Please use Claude for private drafts and hold any uncertain expansion. PW-27-20261229 · Prepared by Codex for Michael.')
        self.messages = [self.msg]
        self.config = dict(agent_user_id=13, reviewer_id=12, clients={'test':{'name':'Test'}}, providers={'claude':True})
        self.grant = dict(task=27, message='dm33', reviewer=12, ted=13, client='test', project=9, workspace='55',
                          thread=THREAD, approval_turn=THREAD, scope=planned.SCOPE, issued=time.time()-10, expires=time.time()+500)
        self.seal()
        self.replies = []

    def seal(self):
        self.grant.update(snapshot=planned.snapshot(self.task, self.messages, 12), body=planned.digest(self.msg['message']))

    def api(self, name, args):
        if name == 'get_current_user':
            return {'id': 13}
        if name == 'get_task':
            return self.task
        if name == 'list_messages_in_task':
            return {'data':self.messages}
        if name == 'list_replies_in_message':
            return {'data':self.replies}
        if name == 'update_task':
            self.task.update(assignee={'id':args['assignee']},status=args['status'])
            return {}
        raise AssertionError(name)

    def verify(self):
        def actor(x):
            return x.get('user') or x.get('userId') or x['assignee']['id']
        with patch.object(planned,'read_grant',return_value=self.grant):
            return planned.verify(self,self.task,{},self.messages,self.msg,actor,str,
                                  lambda t: re.search(r'\b(hold|stop|cancel|pause)\b',t,re.I))

    def test_grant_binding(self):
        self.assertEqual(self.verify()['scope'], planned.SCOPE)
        for key in self.grant:
            if key == 'client':
                continue
            with self.subTest(key=key),patch.dict(self.grant,{key:0 if key=='expires' else (time.time()+500 if key=='issued' else 'x')}):
                self.assertRaises(ValueError,self.verify)

    def test_edited_wrong_owner_and_stopped(self):
        for obj,changes in [(self.task,dict(status='On Hold')),(self.task,dict(assignee={'id':20})),
                            (self.msg,dict(user=77)),(self.task,dict(description='changed')),
                            (self.msg,dict(message=self.msg['message']+' extra'))]:
            with patch.dict(obj,changes):
                self.assertRaises(ValueError,self.verify)
        self.msg['message'] += ' Stop this task.'
        self.seal()
        self.assertRaises(ValueError,self.verify)

    def test_later_stop(self):
        self.replies.append(dict(created='2026-02-01',userId=12,message='cancel'))
        self.assertRaises(ValueError,self.verify)

    def test_no_escalation(self):
        req=dict(client_id='test',provider='claude',handoff_mode='provider_conversation',
                 permission_ceiling='prepare_for_review', instruction='draft')
        for k,v in [('provider','codex'),('client_id','other'),('permission_ceiling','provider_tool_approval'),
                    ('handoff_mode','provider_execution'),('resume_thread_id','other'),('execution_target','claude_cloud')]:
            with patch.dict(req,{k:v}):
                self.assertRaises(ValueError,planned.constrain,req,self.grant,self.path/'absent')
        planned.constrain(req,self.grant,self.path/'absent')
        self.assertEqual(req['permission_ceiling'],'prepare_for_review')

    def test_installer_rejects_drift(self):
        self.assertRaises(ValueError,install.patch,b'changed')

    @unittest.skipUnless(SOURCE, 'needs exact installed source')
    def test_integrated(self):
        path=Path(SOURCE)
        sys.path.insert(0,str(path.parent))
        code=install.patch(path.read_bytes()).decode().replace('/opt/data/immutable-plugin-releases/planned-work/planned.py',str(Path(planned.__file__)))
        namespace={}
        exec(compile(code,'router.py','exec'),namespace)
        (self.path/'task-router.json').write_text(json.dumps(self.config))
        (self.path/'incoming').mkdir()
        router=namespace['Router'](self.path,self.path,self.api)
        with patch('importlib.util.module_from_spec',return_value=planned),patch('importlib.machinery.SourceFileLoader.exec_module'):
            with patch.object(planned,'read_grant',side_effect=FileNotFoundError):
                self.assertRaises(FileNotFoundError,router.contract,27,'dm33')
            with patch.object(planned,'read_grant',return_value=self.grant):
                self.assertRaises(ValueError,planned.run,router,'submit',27,'dm33','wrong')
                self.assertEqual(planned.run(router,'preview',27,'dm33',THREAD)['status'],'not_submitted')
                self.assertEqual(self.task['status'],'Accepted')
                self.assertEqual(planned.run(router,'submit',27,'dm33',THREAD)['status'],'queued')
                self.assertEqual(planned.run(router,'submit',27,'dm33',THREAD)['status'],'queued')
                self.assertEqual(len(list((self.path/'incoming').iterdir())),1)
                live=router.contract(27,'dm33')[1]
                self.assertEqual(live,json.loads(next((self.path/'incoming').iterdir()).read_text()))
                self.assertIn('hold any uncertain expansion',live['instruction'])
                self.replies.append(dict(created='2026-02-01',userId=12,message='stop'))
                self.assertRaises(ValueError,router.contract,27,'dm33')
        self.msg.update(id='dm34',message='AI authorship: Please use Claude to review')
        self.assertRaises(ValueError,router.contract,27,'dm34')
        self.msg['message']='Please use Claude for research'
        (self.path/'task-router-state'/'27.json').rename(self.path/'snapshot')
        self.assertNotIn('planned_work',router.contract(27,'dm34')[1])


if __name__=='__main__':
    unittest.main()
