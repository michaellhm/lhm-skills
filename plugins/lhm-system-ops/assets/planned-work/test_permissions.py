import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
import uuid

import install_permissions as installer
import review_permissions as policy

ROUTE = 'ted-route-42-dm123'
SESSION = str(uuid.uuid4())
TOOL = 'mcp__claude_ai_Gmail__get_thread'
ARGS = {'threadId':'1234567890abcdef'}
ALLOW = {'hookSpecificOutput':{'hookEventName':'PermissionRequest','decision':{'behavior':'allow'}}}
SOURCE = os.environ.get('PW_LAUNCHER')
SETTINGS = os.environ.get('PW_SETTINGS')


class Tests(unittest.TestCase):
    def setUp(self):
        grant = dict(task=42,message='dm123',scope=policy.SCOPE,client='example',
                     issued=time.time()-60,expires=time.time()+120)
        self.grant = grant
        self.sha = policy.digest(grant)
        self.request = dict(provider='claude',permission_ceiling='prepare_for_review',request_id=ROUTE,
                            planned_work=dict(approval=self.sha,scope=policy.SCOPE),handoff_mode='provider_conversation')
        self.reads = dict(route=ROUTE,client='example',approval=self.sha,reads=[policy.fingerprint(TOOL,ARGS)])
        self.event = dict(hook_event_name='PermissionRequest',session_id=SESSION,permission_mode='acceptEdits',
            cwd='/var/lib/lhm-client-workspaces/claude/example/tasks/'+ROUTE,
            tool_name=TOOL,tool_input=ARGS,mcp_server={'source':'claudeai','name':'claude_ai_Gmail'})
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/'settings.json'
        self.path.write_text(json.dumps(dict(permissions=dict(ask=['mcp__Ted__publish'],allow=['Read']),
            allowedMcpServers=[dict(serverName='Tool'),dict(serverUrl='https://example.invalid/mcp')])))

    def decide(self, **changes):
        with patch.object(policy,'trusted',side_effect=[self.grant,self.reads]):
            return policy.answer(ROUTE,SESSION,self.sha,dict(self.event,**changes))

    def test_read(self):
        self.assertEqual(self.decide(),ALLOW)
        self.assertEqual(self.decide(),ALLOW)
        for other in ('send','create_draft','list_threads','search','delete','update'):
            self.assertEqual(self.decide(tool_name='mcp__claude_ai_Gmail__'+other),{})

    def test_exact_only(self):
        for change in (dict(tool_input={**ARGS,'extra':True}), dict(tool_input={'threadId':'1111111111111111'}),
                       dict(session_id=str(uuid.uuid4())),dict(cwd='/tmp'), dict(agent_id='other'),
                       dict(permission_mode='plan'),dict(hook_event_name='PreToolUse'),dict(tool_name='Bash'),
                       dict(mcp_server={'name':'claude_ai_Gmail','source':'project'}),
                       dict(mcp_server={'name':'other','source':'claudeai'}),dict(mcp_server=None)):
            with self.subTest(change=change):
                self.assertEqual(self.decide(**change),{})

    def test_missing_expired_and_revoked(self):
        with patch.object(policy,'trusted',side_effect=FileNotFoundError):
            self.assertEqual(policy.answer(ROUTE,SESSION,self.sha,self.event),{})
        with patch.object(policy.time,'time',return_value=self.grant['expires']):
            self.assertEqual(self.decide(),{})
        for change in (dict(route='ted-route-43-dm123'),dict(approval='x'),dict(client='other'),dict(reads=[])):
            with patch.dict(self.reads,change):
                self.assertEqual(self.decide(),{})
        self.grant['expires']+=1
        self.assertEqual(self.decide(),{})

    def test_pinned_repo_and_drive(self):
        for tool,args in [
            ('mcp__claude_ai_GitHub__get_file_contents',dict(owner='example',repo='site',path='brief.md',ref='a'*40)),
            ('mcp__claude_ai_Google_Drive__read_file_content',dict(fileId='file20260101')),
            ('mcp__claude_ai_Google_Drive__get_file_metadata',dict(fileId='file20260101'))]:
            self.reads['reads']=[policy.fingerprint(tool,args)]
            server={'source':'claudeai','name':tool.split('__')[1]}
            self.assertEqual(self.decide(tool_name=tool,tool_input=args,mcp_server=server),ALLOW)
            self.assertEqual(self.decide(tool_name=tool,tool_input={**args,'path':'../credentials'},mcp_server=server),{})
        self.assertRaises(ValueError,policy.fingerprint,'mcp__claude_ai_GitHub__get_file_contents',
                           dict(owner='org',repo='site',path='file',ref='main'))

    def assert_profile(self, base):
        original = base.read_bytes()
        result = json.loads(policy.settings(self.request,SESSION,base))
        hook = result.pop('hooks')['PermissionRequest'][0]['hooks'][0]
        self.assertIn(' check '+ROUTE+' '+SESSION+' '+self.sha, hook['command'])
        self.assertEqual(result,json.loads(original))
        self.assertEqual(base.read_bytes(),original)

    def test_launcher_settings(self):
        self.assert_profile(self.path)
        for change in (dict(planned_work=None),dict(provider='codex'),dict(request_id='*'),
                       dict(site_workspace=True),dict(permission_ceiling='provider_tool_approval')):
            self.assertEqual(policy.settings(dict(self.request,**change),SESSION,self.path),str(self.path))
        self.path.write_text('{"env":{"SECRET":"test"}}')
        self.assertEqual(policy.settings(self.request,SESSION,self.path),str(self.path))

    @unittest.skipUnless(SOURCE,'Needs pinned launcher')
    def test_exact_patch(self):
        src=Path(SOURCE).read_bytes()
        self.assertIn(b'planned_settings(request, session, SETTINGS)',installer.patch(src))
        self.assertRaises(ValueError,installer.patch,src+b'\n')

    @unittest.skipUnless(SETTINGS,'Needs deployed connector settings')
    def test_real_settings(self):
        self.assert_profile(Path(SETTINGS))


if __name__=='__main__':
    unittest.main()
