import importlib.util
from pathlib import Path
import tempfile
import unittest
spec=importlib.util.spec_from_file_location('hosted_state',Path(__file__).resolve().parents[1]/'assets/task-router/hosted_state.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class HostedTests(unittest.TestCase):
    def test_restart_does_not_relaunch(self):
        with tempfile.TemporaryDirectory() as d:
            calls=[]
            def launch():calls.append(1);return {'status':'submitted','thread_id':'saved'}
            a=m.HostedState(d).reserve(1,'dm1','claude_cloud',launch)
            b=m.HostedState(d).reserve(1,'dm1','claude_cloud',launch)
            self.assertEqual(a,b);self.assertEqual(len(calls),1)
            with self.assertRaises(ValueError):m.HostedState(d).reserve(1,'dm2','codex_cloud',launch)

    def test_unknown_after_crash_blocks_retry(self):
        with tempfile.TemporaryDirectory() as d:
            def crash():raise TimeoutError()
            with self.assertRaises(TimeoutError):m.HostedState(d).reserve(1,'dm1','claude_cloud',crash)
            r=m.HostedState(d).reserve(1,'dm1','claude_cloud',lambda:self.fail('duplicate'))
            self.assertEqual(r['status'],'launch_unknown')
