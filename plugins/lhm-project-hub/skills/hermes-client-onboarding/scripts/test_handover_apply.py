import tempfile
import unittest
from pathlib import Path
from handover_apply import apply

class PreflightTests(unittest.TestCase):
    def test_fixture_alias_blocked(self):
        self.assertEqual(apply({'client_id':'preventive-plus'},{}, {})['status'],'read_only_fixture')
    def test_wrong_sender_no_service(self):
        self.assertEqual(apply({'verified_sender':'other'},{}, {})['status'],'ignored')
    def test_invalid_month_before_service(self):
        event=dict(verified_sender='marlon@enzango.com',classification='new-client-handover',client_id='qa',message_id='m',thread_id='t')
        with self.assertRaisesRegex(ValueError,'month'):
            apply(event,{'qa':dict(name='QA',verified_identity=True,interview_month='../x')},{})
    def test_unapproved_fact_before_service(self):
        event=dict(verified_sender='marlon@enzango.com',classification='new-client-handover',client_id='qa',message_id='m',thread_id='t')
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/'prompt';p.write_text('interview')
            with self.assertRaisesRegex(ValueError,'Unapproved'):
                apply(event,{'qa':dict(name='QA',verified_identity=True,interview_month='2026-12',verified_facts={'price':{}})},{'interview_template_path':str(p)})
if __name__=='__main__':unittest.main()
