import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from next_action import plan


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(id=str(n), decision='approved', dependencies=[],
                          execution_status='not_started', eligible=True,
                          mutation_scope='prepare_only') for n in range(10)]
        self.job = dict(parent_id='task', customer_id='customer', session='s', actions=self.rows)

    def test_eight_then_resume_two(self):
        for n in (0, 4):
            self.rows[n].update(decision='pending', execution_status='waiting_approval')
        for n in (1, 2, 3, 5, 6, 7, 8, 9):
            self.assertEqual(plan(self.job)['next_id'], str(n))
            self.rows[n].update(execution_status='complete', qa='pass', evidence='checked')
        summary = plan(self.job)
        self.assertEqual(summary['decisions'], ['0', '4'])
        self.assertEqual(len(summary['verified']), 8)
        self.assertIsNone(summary['next_id'])
        self.assertFalse(summary['all_verified'])
        self.rows[4].update(decision='approved', execution_status='not_started')
        self.assertEqual(plan(self.job)['next_id'], '4')

    def test_dependency_and_unrelated_work(self):
        self.rows[0].update(execution_status='blocked')
        self.rows[1].update(dependencies=['0'])
        self.assertEqual(plan(self.job)['dependent'], ['1'])
        self.assertEqual(plan(self.job)['next_id'], '2')

    def test_live_needs_specific_reference_and_eligibility(self):
        row = self.rows[0]
        row.update(mutation_scope='consequential_approval', authority='lead')
        self.assertEqual(plan(self.job)['decisions'], ['0'])
        row.update(authority='michael')
        self.assertEqual(plan(self.job)['next_id'], '1')
        row.update(approval_ref='decision-7', eligible=False)
        self.assertEqual(plan(self.job)['held'], ['0'])
        row.update(eligible=True)
        self.assertEqual(plan(self.job)['next_id'], '0')

    def test_document_is_not_a_live_result(self):
        self.rows[0].update(mutation_scope='manual_execution', execution_status='complete',
                            evidence='pack', qa='pass')
        self.rows[1].update(dependencies=['0'])
        self.assertEqual(plan(self.job)['held'], ['0'])
        self.assertEqual(plan(self.job)['next_id'], '2')
        self.rows[0].update(live_readback='actual setting')
        self.assertEqual(plan(self.job)['held'], ['0'])
        self.rows[0].update(authority='michael', approval_ref='decision-1')
        self.assertEqual(plan(self.job)['next_id'], '2')
        self.assertIn('0', plan(self.job)['held'])

    def test_reconcile_before_replay(self):
        for status in ('uncertain', 'running', 'qa'):
            self.rows[-1].update(execution_status=status)
            result = plan(self.job)
            self.assertEqual((result['mode'], result['next_id']), ('reconcile', '9'))

    def test_malformed_and_conflicting_work(self):
        for override in ({'id': '1'}, {'customer_id': 'other'}, {'parent_id': 'other'},
                         {'session': 'different'}, {'dependencies': ['unknown']},
                         {'execution_status': 'maybe'}, {'mutation_scope': 'unknown'}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                plan(dict(self.job, actions=[dict(self.rows[0], **override), *self.rows[1:]]))

    def test_cycle_never_releases(self):
        self.rows[0].update(dependencies=['1'])
        self.rows[1].update(dependencies=['0'])
        self.assertEqual(plan(self.job)['next_id'], '2')
        self.assertEqual(plan(self.job)['dependent'], ['0', '1'])

    def test_unverified_prerequisite_cannot_release_chain(self):
        self.rows[0]['decision'] = 'pending'
        self.rows[1].update(dependencies=['0'], execution_status='complete', qa='pass', evidence='stale')
        self.rows[2].update(dependencies=['1'])
        self.assertEqual(plan(self.job)['next_id'], '3')
        self.assertEqual(plan(self.job)['held'], ['1'])

    def test_all_verified_needs_qa(self):
        for row in self.rows:
            row.update(execution_status='complete', evidence='receipt', qa='pass')
        self.assertTrue(plan(self.job)['all_verified'])
        self.rows[0]['qa'] = 'needs_evidence'
        self.assertFalse(plan(self.job)['all_verified'])
        self.assertEqual(plan(self.job)['held'], ['0'])
