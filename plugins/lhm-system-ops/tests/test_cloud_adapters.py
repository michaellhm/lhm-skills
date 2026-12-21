import importlib.util
from pathlib import Path
import unittest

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
