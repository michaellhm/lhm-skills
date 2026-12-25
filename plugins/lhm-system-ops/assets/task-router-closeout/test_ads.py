"""Offline tests with actual broker code and synthetic BasicOps and note storage."""
import hashlib
import json
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import ads_closeout as ads
import findings
import host_closeout as host
import closeout_mcp as mcp
import interactive

ID = 'ted-route-11-dm22'
THREAD = '11111111-1111-4111-8111-111111111111'
URL = 'https://claude.ai/code/session_Test'
TASK = 'https://app.basicops.com/481630853364967730?l=test'
DESC = 'LHM metadata: service=google-ads; workflow_state=prepared; approval_status=pending-michael https://example.org/report'
REPORT = dict(completed=True,findings='Delivery reviewed.',evidence='Verified live settings.',next_step='Check next month.')


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.rows = [dict(id='dm22',user=36398,message='Approved')]
        self.files = {}
        self.req = dict(request_id=ID, task_id=11, task_url=TASK, title='Clinic Google Ads review',
                        provider='claude', reviewer_id=36398, instruction_sha256='abc',
                        permission_ceiling='provider_tool_approval',handoff_mode='provider_execution',
                        client_id='clinic',client=dict(vault_prefix='20 Clients/Clinic'),
                        instruction='Approved',instruction_message_id='dm22',description=DESC)
        self.live = [self.req,dict(self.req),'In Progress',82,82]
        self.receipt = dict(request_id=ID,thread_id=THREAD,remote_session_url=URL,provider='claude',
                            status='interactive',permission_ceiling='provider_tool_approval',
                            session_verified=True,expires_at=time.time()+600,heartbeat_at=time.time(),
                            transport='claude-code-remote-control')
        self.run = root/ID
        self.run.mkdir()
        host.save(self.run/'request.json',self.req)
        host.save(self.run/'receipt.json',self.receipt)
        self.calls = 0
        def api(name,args):
            if name=='get_task':
                return dict(id=11,url=TASK,status=self.live[2],assignee=self.live[3])
            if name=='get_current_user':
                return dict(id=82)
            if name=='list_messages_in_task':
                return dict(data=self.rows)
            assert name=='create_message_in_task'
            self.calls += 1
            self.rows.append(dict(id='dm33',user=82,message=args['message']))
        def upload(cmd,**kw):
            assert cmd[1]=='copyto'
            self.files[host.remote_note(self.req)]=Path(cmd[2]).read_bytes()
            return types.SimpleNamespace(returncode=0)
        for ctx in [patch.object(host,'ROOT',root),patch.object(host,'ROUTER',root),
                    patch.object(host,'api',api),patch.object(host,'knowledge_read',self.files.get),
                    patch.object(host.subprocess,'run',upload),patch.object(ads,'WORK',root),
                    patch.object(findings,'WORK',root),patch.object(ads,'snapshot',lambda ident:self.live),
                    patch.dict(sys.modules,router=types.SimpleNamespace(actor=lambda x:x.get('user',x.get('assignee'))))]:
            ctx.start()
            self.addCleanup(ctx.stop)
        old = sys.path[:]
        self.addCleanup(lambda:sys.path.__setitem__(slice(None),old))

    def send(self,report=REPORT):
        return host.handle(dict(request_id=ID,operation='finalize_ads_review',
                                arguments=dict(thread=THREAD,report=report)))

    def test_ordinary_and_replay(self):
        self.assertEqual(self.send()['status'],'verified')
        self.assertEqual(self.send()['message_id'],'dm33')
        self.assertEqual(self.calls,1)
        self.assertEqual(len(self.files),1)
        self.assertRaises(ValueError,self.send,dict(REPORT,findings='Different findings'))

    def test_review(self):
        self.live[2:4]=['Under Review',36398]
        self.live[1]['description']=DESC.replace('prepared','ready-for-review').replace('pending-michael','pending-human').replace('https:', URL+' https:')
        self.assertEqual(self.send()['status'],'verified')
        self.assertEqual(self.live[2:4],['Under Review',36398])

    def test_stops(self):
        for state,owner in [('Complete',82),('On Hold',82),('Under Review',54),('In Progress',36398)]:
            self.live[2:4]=[state,owner]
            self.assertRaises(ValueError,self.send)
        self.assertEqual(self.calls,0)

    def test_drift(self):
        for key,value in [('description',DESC+' hold'),('client_id','different'),('instruction_sha256','x'),
                          ('description',DESC.replace('example.org','example.com')),('title','Another task')]:
            self.live[1]=dict(self.req,**{key:value})
            self.assertRaises(ValueError,self.send)
        self.assertEqual(self.calls,0)

    def test_session(self):
        for delta in [dict(thread_id='other'),dict(session_verified=False),dict(expires_at=1),
                      dict(heartbeat_at=1),dict(permission_ceiling='prepare_for_review')]:
            host.save(self.run/'receipt.json',dict(self.receipt,**delta))
            self.assertRaises(ValueError,self.send)
        host.save(self.run/'receipt.json',self.receipt)
        host.save(self.run/'interactive-recovery.json',dict(review_only_retry=True))
        self.assertRaises(ValueError,self.send)
        self.assertEqual(self.calls,0)

    def test_prior_findings(self):
        self.rows.append(dict(id='dm23',user=82,message='Earlier findings'))
        rec=dict(self.req,status='verified',thread_id=THREAD,session_url=URL,
                 message_id='dm23',body_sha256=ads.digest('Earlier findings'))
        for kind in ['findings','supervised']:
            host.save(host.ROOT/(ID+'.'+kind+'.json'),rec)
        self.assertEqual(self.send()['status'],'verified')
        self.assertEqual(self.calls,1)

    def test_uncertain_findings(self):
        host.save(host.ROOT/(ID+'.findings.json'),dict(status='attempted'))
        self.assertRaises(ValueError,self.send)
        self.assertEqual(self.calls,0)

    def test_interrupted(self):
        with patch.object(host,'write_note',side_effect=TimeoutError):
            self.assertRaises(TimeoutError,self.send)
        self.assertEqual(self.send()['status'],'verified')
        self.assertEqual(self.calls,1)
        self.files.clear()
        self.assertRaises(ValueError,self.send)

    def test_ambiguous_post(self):
        with patch.object(host,'api',side_effect=self.break_post(host.api)):
            self.assertRaises(TimeoutError,self.send)
        self.assertRaises(ValueError,self.send)
        self.assertEqual(self.calls,0)

    def break_post(self,real):
        def fail(name,args):
            if name=='create_message_in_task':
                raise TimeoutError()
            return real(name,args)
        return fail

    def test_exposure(self):
        self.assertIn('finalize_ads_review',[t['name'] for t in mcp.TOOLS])
        self.assertEqual(host.handle({'operation':'ads_health'}),'ads-ready')
        fake=types.SimpleNamespace(enabled=lambda *a:False,configure=None,ALLOW='',DENY='',NOTE='')
        with patch.dict(sys.modules,smart_makeover=fake),patch.object(interactive,'SETTINGS',Path(__file__)),patch.object(interactive,'ADS',Path(__file__)),patch.object(interactive,'ads_preflight') as probe:
            cmd=interactive.command(self.req,self.run,THREAD)
            probe.assert_called_once()
            self.assertNotIn(interactive.ADS_FINAL,cmd[cmd.index('--allowedTools')+1])
            self.assertIn('--mcp-config',interactive.resume_command(self.run,cmd))
            cmd=interactive.command(dict(self.req,review_only_retry=True),self.run,THREAD)
            self.assertIn(interactive.ADS_FINAL,cmd[cmd.index('--disallowedTools')+1])


if __name__=='__main__':
    unittest.main()
