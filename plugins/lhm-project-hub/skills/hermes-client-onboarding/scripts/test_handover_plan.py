import unittest
from handover_plan import plan

class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.e = dict(verified_sender='marlon@enzango.com', classification='new-client-handover', client_id='fixture', message_id='m1', thread_id='t1')
        self.r = {'fixture': dict(verified_identity=True, knowledge_parent_id='k', work_parent_id='w', knowledge_root='/knowledge/client', work_root='/work/client')}
    def test_sender_and_content(self):
        for field in ('verified_sender', 'classification'):
            e = dict(self.e); e[field] = 'other'
            self.assertEqual(plan(e, self.r)['status'], 'ignored')
    def test_unknown_and_roots(self):
        self.assertEqual(plan(self.e, {})['status'], 'needs_identity')
        self.r['fixture']['work_root'] = '/knowledge/client'
        self.assertEqual(plan(self.e, self.r)['status'], 'needs_verified_roots')
    def test_resume_and_no_codex_fabrication(self):
        a = plan(self.e, self.r)
        self.e['message_id'] = 'm2'
        self.r['fixture']['receipts'] = {'overview': 'existing-id'}
        b = plan(self.e, self.r)
        self.assertEqual(a['steps'][0]['key'], b['steps'][0]['key'])
        self.assertEqual(b['steps'][0]['state'], 'verify_existing')
        self.assertEqual(b['steps'][-2]['state'], 'manual_project_creation_required')
    def test_read_only_fixture(self):
        self.r['fixture']['read_only_fixture'] = True
        self.assertEqual(plan(self.e, self.r)['steps'], [])

if __name__ == '__main__': unittest.main()
