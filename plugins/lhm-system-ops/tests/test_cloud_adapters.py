import importlib.util
from pathlib import Path
import unittest
import json

spec = importlib.util.spec_from_file_location('cloud_adapters', Path(__file__).resolve().parents[1] / 'assets/task-router/cloud_adapters.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class CloudAdapters(unittest.TestCase):
    def test_anthropic_never_self_hosted(self):
        self.assertEqual(m.plan('claude_cloud','Read only',executable='/bin/claude'), ['/bin/claude','--cloud','Read only'])
        with self.assertRaises(ValueError):
            m.plan('claude_cloud','Read only',executable='/bin/claude',environment_id='ccpool_test')

    def test_codex_requires_environment_and_verified_cli(self):
        with self.assertRaises(ValueError):
            m.plan('codex_cloud','Read only',executable='/bin/codex')
        self.assertEqual(m.plan('codex_cloud','Read only',executable='/bin/codex',environment_id='env123',cli_family='cloud-exec')[1:5], ['cloud','exec','--env','env123'])

    def test_antigravity_does_not_guess_headless(self):
        with self.assertRaises(ValueError):
            m.plan('antigravity','Read only',executable='/bin/agy')

    def test_receipt_is_not_runtime_proof(self):
        r=m.claude_launch_receipt('View: https://claude.ai/code/session_abc?from=cli&m=0')
        self.assertEqual(r['status'],'submitted')
        self.assertFalse(r['runtime_verified'])
        self.assertEqual(m.claude_launch_receipt('local UUID')['status'],'launch_unknown')

    def test_claude_followup_inherits_exact_saved_session_and_uses_stdin(self):
        command = m.claude_followup_plan('session_saved', executable='/opt/claude')
        self.assertEqual(command, ['/opt/claude', '-p', '--cloud', 'session_saved', '--output-format', 'json'])
        self.assertNotIn('--teleport', command)
        self.assertNotIn('--environment', command)
        for target in ['Read my task', '--last', 'cse_unverified', 'session_x;echo y', '../session_x', None]:
            with self.assertRaises(ValueError):
                m.claude_followup_plan(target, executable='/opt/claude')

    def test_claude_send_ack_is_queued_not_running_or_completed(self):
        value = {'ok': True, 'session_id': 'session_saved',
                 'url': 'https://claude.ai/code/session_saved?from=cli&m=0'}
        result = m.claude_followup_receipt(json.dumps(value), expected_thread_id='session_saved')
        self.assertEqual(result['status'], 'queued')
        self.assertFalse(result['runtime_verified'])
        self.assertFalse(result['result_verified'])
        self.assertFalse(result['local_fallback'])
        self.assertEqual(result['chat_url'], 'https://claude.ai/code/session_saved')

    def test_claude_send_refuses_changed_receiver_or_redirect(self):
        value = {'ok': True, 'session_id': 'session_saved', 'url': 'https://claude.ai/code/session_saved'}
        for change in [{'session_id': 'session_other'}, {'url': 'https://evil.test/code/session_saved'},
                       {'url': 'https://claude.ai/code/session_other'}, {'url': 'http://claude.ai/code/session_saved'},
                       {'url': 'https://claude.ai/code/session_saved?redirect=other'},
                       {'url': 'https://claude.ai/code/session_saved#other'}, {'url': None}, {'ok': 1}, {'ok': False}]:
            with self.assertRaises(ValueError):
                m.claude_followup_receipt(json.dumps({**value, **change}), expected_thread_id='session_saved')

    def test_claude_ambiguous_send_requires_reconciliation(self):
        for output in ['local UUID', '{}', '[]', 'null', '{"ok":true}', 'x' * 32769]:
            with self.assertRaises(ValueError):
                m.claude_followup_receipt(output, expected_thread_id='session_saved')
