import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from email_review import valid


class MailTest(unittest.TestCase):
    def setUp(self):
        self.row = json.loads((ROOT / 'references/email-review.md').read_text().split('```')[1][4:])

    def test_review(self):
        self.assertTrue(valid(self.row))
        for key in list(self.row):
            self.assertFalse(valid({k:v for k,v in self.row.items() if k != key}))
        for key, value in [('approval_turn', 2), ('review_turn', 4), ('edited', True),
                           ('explicit_send', 'yes'), ('unused', False),
                           ('same_participant_and_chat', False)]:
            self.assertFalse(valid(dict(self.row, **{key:value})))

    def test_every_field(self):
        for key, old in self.row['current'].items():
            changed = old + ['new'] if isinstance(old, list) else old + '!'
            self.assertFalse(valid(dict(self.row, current=dict(self.row['current'], **{key:changed}))))
        for version in ('shown', 'current'):
            self.row[version]['mode'] = 'reply'
        self.assertFalse(valid(self.row))

    def test_cli(self):
        for value, code in [(json.dumps(self.row), 0), ('broken', 1), ('{}', 1)]:
            result = subprocess.run([sys.executable, '-B', str(ROOT/'scripts/email_review.py')],
                                    text=True, input=value, capture_output=True)
            self.assertEqual(result.returncode, code)
            self.assertEqual(result.stdout.strip(), 'HOLD' if code else 'MATCH')
