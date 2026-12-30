import json
from pathlib import Path
import tempfile
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ads_context as ctx
import review_access as access


class ReferenceTests(unittest.TestCase):
    def test_bound_inputs(self):
        pack = access.reference_pack()
        self.assertEqual(pack.count('--- REFERENCE '), len(access.PACK))
        for token in ('monthly-learning-and-growth.md','monday-digest.md','monthly-checklist.md',
                      'adpulse-preflight.md','budgetCampaignBudgets(budgetId:', 'InsightInterface',
                      'scan_meeting_summaries tool first', 'BLOCKED_CONVERTERS', 'offsetInfo', 'resultType:enabled_only'):
            self.assertIn(token, pack)
        self.assertNotIn('Return at most five ranked new tests', pack)
        self.assertNotIn('mutation {',pack)

    def test_missing_reference_fails_before_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,'Missing'):
                access.reference_pack(Path(tmp))

    def test_ids_are_scoped_and_include_suffixes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            prefix = Path('20 Clients/Demo')
            folder = prefix/'project-management'
            (root/folder).mkdir(parents=True)
            c = {'report_directory':str(folder)}
            path = root/folder/'google-ads-monthly-review-2026-12.md'
            self.assertIsNone(ctx.current_register(root,c,prefix,'2026-12'))
            path.write_text('## Full action plan\n- GA-01 | High | One\n- GA-05b | Medium | Two\n'
                            '- IC-2 | Opportunity | Three\n## Closing\n- GA-88 | High | Wrong')
            row = ctx.current_register(root,c,prefix,'2026-12')
            self.assertEqual(row['ids_and_subjects'],{'GA-01':'One','GA-05b':'Two','IC-2':'Three'})
            path.write_text('1. **GA-03: Caulfield**\n| GA-03 | Wrong |\n')
            self.assertEqual(ctx.current_register(root,c,prefix,'2026-12')['ids_and_subjects'],{'GA-03':'Caulfield'})
            c['report_directory']='20 Clients/Other/project-management'
            with self.assertRaises(ValueError):
                ctx.current_register(root,c,prefix,'2026-12')


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.ids=['GA-01','GA-05b','IC-2','GA-03','GA-06','GA-09']
        self.report='## Full action plan\n' + ''.join('- '+k+' | High | Detail\n' for k in self.ids)
        self.row=dict(client='demo',delivery_status='complete',readback_verified=True,workflow_preserved=True,
                      all_files_verified=True,ancestry_verified=True,action_ids=self.ids,
                      verified_drive_url='https://docs.google.com/document/d/demo/edit',
                      verified_basicops_url='https://app.basicops.com/123?l=abc')

    def verify(self,**kw):
        result='```ads_delivery\n'+json.dumps({**self.row,**kw})+'\n```'
        return access.verify_delivery(self.report,'demo',result)

    def test_receipt(self):
        self.assertTrue(self.verify())
        for key in ('readback_verified','workflow_preserved','all_files_verified','ancestry_verified'):
            self.assertFalse(self.verify(**{key:False}))
        self.assertFalse(self.verify(action_ids=self.ids[:5]))
        self.assertFalse(self.verify(action_ids=self.ids[::-1]))
        self.assertFalse(self.verify(client='other'))
        self.assertFalse(self.verify(verified_drive_url='https://example.com/'))
        self.assertFalse(self.verify(verified_basicops_url='https://app.basicops.com.example.com/?l=abc'))
        self.assertFalse(access.verify_delivery(self.report,'demo','pending'))

    def test_no_actions(self):
        self.report='## Full action plan\nNone justified. No issue found.'
        self.assertTrue(self.verify(action_ids=[]))

    def test_duplicate_id(self):
        self.report+='- GA-05b | Medium | Different\n'
        self.assertFalse(self.verify())
