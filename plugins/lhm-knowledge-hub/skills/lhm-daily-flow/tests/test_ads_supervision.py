from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from supervision import check, RECEIPTS


class AdsRelease(unittest.TestCase):
    def setUp(self):
        change = dict(operation='pause_ad_group', target='321', before='ENABLED', after='PAUSED')
        scope = dict(channel='adpulse', parent_id='one', customer_id='1234567890', campaign_id='100', session='s',
                     action_id='pause', approval_ref='d1', change=change)
        resource = 'customers/1234567890/adGroups/321'
        read = dict(source='google_ads_gaql', ref='query', resource=resource, campaign_id='100',
                    change=deepcopy(change), protected_unchanged=True, at='2026-12-30T09:02:00+11:00')
        receipt = dict(scope=deepcopy(scope), write_ref='response', resource=resource,
                       channel='adpulse', submitted_at='2026-12-30T09:01:00+11:00',
                       readback=read, qa='pass', qa_ref='qa-check', status='accepted')
        self.job = dict(service='google_ads', intent='implement', ads_scope={'pause': scope},
                        required={'pause': 'live'}, gaps=[], personal_review='pending',
                        results={'pause': dict(kind='live', proof='evidence', receipt=receipt)},
                        **{k: k + '-v1' for k in RECEIPTS})
        self.data = dict(date='2026-12-30', thread='pw', order=['one', 'two'],
                         tasks={'one': self.job, 'two': dict(required={'draft': 'private'})})

    def run_gate(self, release=None):
        return check(self.data, self.data['date'], 'pw', release)

    def test_release_only_after_independent_receipt(self):
        release = self.run_gate()['candidate']
        self.assertEqual(self.run_gate(release)['action'], 'eligible')
        self.job['results']['pause'].pop('receipt')
        self.assertEqual(self.run_gate(release)['missing']['one'], ['receipt/pause'])
        self.job.pop('service')
        self.assertEqual(self.run_gate(release)['task'], 'one')

    def test_wrong_resource_before_write_external_or_drift(self):
        result = self.job['results']['pause']
        good = result['receipt']
        for key, bad in [('write_ref', 'query'), ('qa', 'missing'), ('status', 'queued'),
                         ('channel', 'external'), ('channel', 'google_ads_api'), ('resource', 'customers/1234567890/adGroups/11'),
                         ('submitted_at', '2026-12-30T09:05:00+11:00')]:
            result['receipt'] = dict(good, **{key: bad})
            self.assertEqual(self.run_gate()['task'], 'one')
        for field, value in [('source', 'provider'), ('campaign_id', '200'),
                             ('protected_unchanged', False), ('change', {}), ('at', 'unknown')]:
            result['receipt'] = dict(good, readback=dict(good['readback'], **{field: value}))
            self.assertEqual(self.run_gate()['task'], 'one')

    def test_no_downgrade_or_stale_release(self):
        release = self.run_gate()['candidate']
        self.job['ads_scope']['pause']['session'] = 'other'
        self.assertEqual(self.run_gate(release)['task'], 'one')
        self.job.update(ads_scope={}, required={'draft': 'private'},
                        results={'draft': dict(kind='private', proof='plan')})
        self.assertEqual(self.run_gate(release)['task'], 'one')

    def test_scope_changes_on_next_task_invalidate_release(self):
        release = self.run_gate()['candidate']
        self.data['tasks']['two'].update(service='google_ads', intent='review')
        self.assertEqual(self.run_gate(release)['action'], 'await_workshop')
