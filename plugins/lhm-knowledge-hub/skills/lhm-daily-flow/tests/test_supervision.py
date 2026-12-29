import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

scripts = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(scripts))
spec = importlib.util.spec_from_file_location('supervision', scripts / 'supervision.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class Supervision(unittest.TestCase):
    def setUp(self):
        self.day, self.chat = '2026-12-29', 'planned'
        self.job = dict(required={'review': 'check', 'implement': 'live'},
                        results={'review': dict(kind='check', proof='report-v1')},
                        gaps=[], **{key: key + '-1' for key in gate.RECEIPTS})
        self.data = dict(date=self.day, thread=self.chat, order=['a', 'b'],
                         tasks=dict(a=self.job, b=dict(required={'page': 'private'})))

    def run_gate(self, release=None):
        return gate.check(self.data, self.day, self.chat, release)

    def finish(self):
        self.job['results']['implement'] = dict(kind='live', proof='diff+readback')
        return self.run_gate()['candidate']

    def test_review_with_preparation_and_external_automation_stays_open(self):
        for kind in ['check', 'private', 'external']:
            self.job['results']['implement'] = dict(kind=kind, proof='event')
            self.assertEqual(self.run_gate()['task'], 'a')
            self.assertEqual(self.run_gate()['complete'], 0)

    def test_eight_of_ten(self):
        self.job['required'] = {str(i): 'live' for i in range(10)}
        self.job['results'] = {str(i): dict(kind='live', proof='event'+str(i)) for i in range(8)}
        self.assertEqual(self.run_gate()['missing']['a'], ['step/8', 'step/9'])

    def test_pending_personal_review_and_release(self):
        self.job['personal_review'] = 'pending'
        release = self.finish()
        self.assertEqual(self.run_gate()['action'], 'await_workshop')
        self.assertEqual(self.run_gate(release)['action'], 'eligible')
        self.assertEqual(self.run_gate(release)['task'], 'b')
        self.data['tasks']['b']['revision'] = 'started'
        self.assertEqual(self.run_gate(release)['action'], 'reconcile_existing')

    def test_missing_receipts_and_open_gaps(self):
        receipt = self.finish()
        for key in gate.RECEIPTS:
            old = self.job.pop(key)
            self.assertEqual(self.run_gate(receipt)['task'], 'a')
            self.job[key] = old
        self.job['gaps'] = ['failed check']
        self.assertEqual(self.run_gate(receipt)['task'], 'a')

    def test_changed_revision_or_scope_invalidates_release(self):
        receipt = self.finish()
        self.job['revision'] = '2'
        self.assertEqual(self.run_gate(receipt)['action'], 'await_workshop')
        receipt = self.run_gate()['candidate']
        self.data['tasks']['b']['required']['more'] = 'check'
        self.assertEqual(self.run_gate(receipt)['action'], 'await_workshop')

    def test_scope_and_identity(self):
        for updates in [dict(thread='other'), dict(date='2026-12-28'), dict(order=[]),
                        dict(order=['a']), dict(order=['a', 'a', 'b'])]:
            with self.assertRaises(ValueError):
                gate.check(dict(self.data, **updates), self.day, self.chat)

    def test_close_only_after_final_receipt_and_reopen_on_new_gap(self):
        old = self.finish()
        self.data['tasks']['b'] = dict(self.job)
        result = self.run_gate(old)
        self.assertEqual(result['action'], 'await_workshop')
        self.assertEqual(result['complete'], 2)
        final = result['candidate']
        self.assertEqual(self.run_gate(final)['action'], 'closed')
        self.assertEqual(self.run_gate(final)['action'], 'closed')
        self.job['results']['implement']['proof'] = 'unknown'
        self.assertEqual(self.run_gate(final)['task'], 'a')

    def test_cli_fail_closed_and_repeat(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ('PW-' + self.day + '.json')
            def run():
                return subprocess.run([sys.executable, '-B', str(scripts / 'review_queue.py'),
                                       '--supervise', self.day, self.chat, str(path)],
                                      capture_output=True, text=True)
            self.assertEqual(run().returncode, 2)
            path.write_text('{"date":"old","date":"new"}')
            self.assertEqual(run().returncode, 2)
            receipt = self.finish()
            path.write_text(json.dumps(self.data))
            self.assertEqual(json.loads(run().stdout)['candidate'], receipt)
            path.with_suffix('.release.json').write_text(json.dumps(receipt))
            self.assertEqual(json.loads(run().stdout)['action'], 'eligible')
