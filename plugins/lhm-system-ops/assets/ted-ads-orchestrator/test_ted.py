import copy
from types import SimpleNamespace
import unittest
from unittest import mock
import ted_inspect as ted


class Admission(unittest.TestCase):
    def setUp(self):
        self.job = SimpleNamespace(task='123', customer='0123456789', ocid='55', action='A1',
                                   screen='conversion', target='123456', preview=True,
                                   request=None, thread=None)
        self.live = dict(slug='example', customer='0123456789', manager='1234567890', task=123,
                         project=49020, service=True, archived=False, name='Example', updated='today',
                         owner=36398, reviewer=36398, status='Accepted', title='Example: Google Ads - Review')

    def test_preview(self):
        j = self.job
        ted.validate(j)
        ted.check_account(j, self.live)
        self.assertEqual(ted.url(j), 'https://ads.google.com/aw/conversions/detail/settings?ocid=55&ascid=55&ctId=123456')
        self.assertEqual(ted.packet(j)['intent'], 'inspect')
        self.assertNotIn('ocid', ted.packet(j))

    def test_injection_and_scope(self):
        for k,v in dict(customer='unknown', target='1&ctId=2', ocid='55#x', action='../abc',
                        task='123/4', screen='editor', thread='different').items():
            invalid = copy.copy(self.job)
            setattr(invalid,k,v)
            with self.assertRaises(ted.Stop):
                ted.validate(invalid)
        self.job.screen = 'assets'
        with self.assertRaises(ted.Stop):
            ted.validate(self.job)

    def test_change_or_closure(self):
        for k,v in dict(customer='1234567890',task=124, project=1,service=False,archived=True,
                        owner=2,reviewer=3,status='Complete',title='Other: Google Ads').items():
            with self.assertRaises(ted.Stop):
                ted.check_account(self.job, {**self.live,k:v})

    def test_thread_required(self):
        self.job.preview = False
        for req in [None, 'ted-route-123-dm1', 'ted-route-124-dm1']:
            self.job.request = req
            with self.assertRaises(ted.Stop):
                ted.validate(self.job)
        self.job.thread = 'thread-123'
        with self.assertRaises(ted.Stop):
            ted.validate(self.job)
        self.job.request = 'ted-route-123-dm1'
        ted.validate(self.job)

    def test_no_reuse_of_open_pilot(self):
        pilot = mock.MagicMock()
        pilot.CONFIG.read_text.return_value = '{}'
        (pilot.STATE.__truediv__.return_value).read_text.return_value = '{"complete": false}'
        with self.assertRaises(ted.Stop):
            ted.check_enrolment(pilot, mock.Mock())


if __name__ == '__main__':
    unittest.main()
