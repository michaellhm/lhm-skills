import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reconcile import reconcile


class GateTest(unittest.TestCase):
    def setUp(self):
        self.row = json.loads((ROOT/'references/evidence.md').read_text().split('```')[1][4:])[0]
        self.gate = dict(name='billing', state='verified', owner='finance', current=True,
                         source_url='https://example.org/receipt', basis='Clearance confirmed')

    def check_row(self, **kwargs):
        row = dict(self.row, workflow='onboarding', task_status='Complete', scope_checked=True, required_gates=['billing'])
        return reconcile([{**row, **kwargs}])[0]

    def test_completed_card_is_insufficient(self):
        self.assertFalse(self.check_row()['propose'])
        for change in [dict(state='reported'), dict(current=False), dict(source_url=''),
                       dict(state='exception'), dict(basis=''), dict(state='conflicting')]:
            self.assertFalse(self.check_row(gates=[dict(self.gate, **change)])['propose'])
        self.assertFalse(self.check_row(gates=[self.gate], scope_checked=False)['propose'])

    def test_missing_prerequisite(self):
        result = self.check_row(required_gates=['handover','billing'], gates=[self.gate])
        self.assertFalse(result['propose'])

    def test_exception_replay(self):
        gates = [dict(self.gate, state='exception', authorised=True)]
        result = self.check_row(gates=gates, targets={'receipt':'present','project_note':'missing'})
        self.assertEqual(result['propose'], ['project_note'])
        self.assertEqual(result['confidence'], 'Verified')
        self.assertFalse(self.check_row(gates=gates, targets={'project_note':'present'})['propose'])

    def test_merged_conflict(self):
        result = reconcile([dict(self.row, conflicting=True)])[0]
        self.assertEqual((result['confidence'],result['propose']), ('Conflicting', []))
        self.assertEqual(reconcile([dict(self.row,event='reported')])[0]['confidence'], 'Reported')
