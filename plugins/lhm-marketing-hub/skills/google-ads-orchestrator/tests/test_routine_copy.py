"""Exercise routine text delegation with synthetic ads and no account connection."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as Obj
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import test_implementation
from implementation import plan, accept


class AdClient(test_implementation.FakeClient):
    pinned = False

    def get_type(self, name):
        if name == 'AdTextAsset':
            return Obj(pinned_field=Obj(name='UNSPECIFIED'))
        if name == 'AdOperation':
            return Obj(update=Obj(responsive_search_ad=Obj(headlines=[], descriptions=[])),
                       update_mask=Obj(paths=[]))
        raise AssertionError(name)

    def search(self, customer_id, query, timeout):
        if ' FROM ad_group_ad ' not in query:
            return super().search(customer_id, query, timeout)
        assert 'ad_group_ad.ad.id = 4567' in query
        rsa = Obj(path1='', path2='')
        for key, values in self.copy.items():
            setattr(rsa, key, [Obj(text=text, pinned_field=Obj(
                name='HEADLINE_1' if self.pinned else 'UNSPECIFIED')) for text in values])
        ad = Obj(type_=Obj(name='RESPONSIVE_SEARCH_AD'), resource_name=self.resource,
                 responsive_search_ad=rsa, final_urls=['https://example.org'], final_mobile_urls=[],
                 tracking_url_template='', final_url_suffix='')
        return [Obj(campaign=Obj(id=456), ad_group=Obj(id=67, status=Obj(name='ENABLED')),
                    ad_group_ad=Obj(status=Obj(name='ENABLED'), ad=ad))]

    def mutate_ads(self, request, retry, timeout):
        op, = request['operations']
        assert retry is None and not request['partial_failure']
        assert op.update_mask.paths == ['responsive_search_ad.headlines']
        assert op.update.resource_name == self.resource
        self.calls.append(request['validate_only'])
        if not request['validate_only']:
            self.copy['headlines'] = [a.text for a in op.update.responsive_search_ad.headlines]
        return Obj(results=[Obj(resource_name=self.resource)])


class RoutineCopy(unittest.TestCase):
    def setUp(self):
        self.fixture = test_implementation.Execution('test_exact_negative')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.job = self.fixture.job
        self.client = self.fixture.client = AdClient()
        self.client.resource = 'customers/1234567890/ads/4567'
        before = dict(headlines=['Clinic', 'Our team', 'Open today'],
                      descriptions=['Description one', 'Description two'])
        after = deepcopy(before)
        after['headlines'][2] = 'Check opening times'
        self.client.copy = deepcopy(before)
        change = dict(operation='update_rsa_copy', target='4567', group_id='67',
                      before=before, after=after)
        self.job['actions'][0]['change'] = change
        policy = self.job['delegation']
        policy.update(allowed=['update_rsa_copy'], copy_source='direct-delegation')
        self.item = policy['items']['A']
        self.item.update(protected_ad=[['https://example.org'], [], '', '', '', ''],
                         change=deepcopy(change), existing_ad=True, unpinned=True, single_group=True,
                         unchanged_offer=True, no_new_claims=True, sources_agree=True,
                         editorial_pass=True, verified_destination=True, worker_ref='review',
                         independent_ref='readback', source_fact='holiday closure',
                         purpose='correct_hours_or_availability', removes_unsupported_claim=True)

    def test_once_and_receipt(self):
        receipt = self.fixture.run_action()
        final = accept(self.job, 'A', receipt, 'accepted')
        self.assertTrue(plan(final)['all_verified'])
        self.assertEqual(self.client.calls, [True, False])
        self.assertEqual(self.client.copy['headlines'][2], 'Check opening times')
        self.assertEqual(self.client.copy['descriptions'], ['Description one', 'Description two'])
        with self.assertRaises(ValueError):
            self.fixture.run_action()

    def test_booking_requires_current_capacity(self):
        self.item['purpose'] = 'booking_cta'
        self.assertFalse(plan(self.job)['ready'])
        self.item.update(capacity_confirmed=True, capacity_ref='verified calendar')
        self.assertEqual(plan(self.job)['ready'], ['A'])
        self.item['sources_agree'] = False
        self.assertFalse(plan(self.job)['ready'])

    def test_other_copy_rejected(self):
        for key in ('existing_ad', 'unpinned', 'single_group', 'no_new_claims', 'sources_agree',
                    'editorial_pass', 'verified_destination', 'unchanged_offer', 'removes_unsupported_claim'):
            self.item[key] = False
            self.assertFalse(plan(self.job)['ready'])
            self.item[key] = True
        self.item['purpose'] = 'new_offer'
        self.assertFalse(plan(self.job)['ready'])
        self.item['purpose'] = 'correct_hours_or_availability'
        del self.job['delegation']['copy_source']
        self.assertFalse(plan(self.job)['ready'])

    def test_bad_fields_duplicates_lengths_and_wrong_resource(self):
        for changed in (['Clinic', 'Our team', 'CLINIC'], ['Clinic', 'Our team', 'x' * 31],
                        ['New Clinic', 'New Team', 'Hours'], ['Clinic', 'Our team', '{KeyWord:a}']):
            job = deepcopy(self.job)
            job['actions'][0]['change']['after']['headlines'] = changed
            job['delegation']['items']['A']['change'] = deepcopy(job['actions'][0]['change'])
            self.assertFalse(plan(job)['ready'])
        receipt = self.fixture.run_action()
        receipt['resource'] = receipt['readback']['resource'] = 'customers/1234567890/ads/4568'
        with self.assertRaises(ValueError):
            accept(self.job, 'A', receipt, 'checked')

    def test_pin_or_text_drift_stops_before_live_write(self):
        self.client.pinned = True
        with self.assertRaises(ValueError):
            self.fixture.run_action()
        self.client.pinned = False
        self.client.copy['headlines'][2] = 'Changed'
        with self.assertRaises(ValueError):
            self.fixture.run_action()
        self.assertFalse(any(not validate for validate in self.client.calls))

    def test_direct_copy_handoff_rechecks_source_and_protected_url(self):
        import os
        import time
        import interactive_operator as op
        from unittest.mock import patch
        root = Path(self.fixture.folder.name)
        evidence = root / 'worker.json'
        evidence.write_bytes(b'{}')
        self.job['delegation'].update(source='origin/implementation', copy_source='origin/copy')
        self.item['evidence'] = str(evidence)
        decision = root / 'decision.json'
        data = dict(issued=time.time()-1, expires=time.time()+60, journal=str(root),
                    register=self.job, origin='origin', owner='owner', worker_evidence=str(evidence),
                    worker_hash=op.digest(evidence.read_bytes()), approval_turn='implementation',
                    approval_hash='instruction', delegation_turn='copy', delegation_hash='copy-ok',
                    protected={}, paused=['monitor'])

        def run():
            decision.write_bytes(op.canonical(data))
            key = op.digest(decision.read_bytes())
            latest = [[['implementation', 'instruction', 'request'], ['run', 'payload', 'PW-ONE '+key]],
                      ['copy-ok']]
            with patch.dict(os.environ, CODEX_THREAD_ID='owner'), patch.object(op, 'paused'), \
                    patch.object(op, 'snapshot', return_value=latest), patch.object(op, 'check_account'):
                return op.run_one(self.job, client=self.client, journal=root, decision=decision, commitment=key)

        data['delegation_turn'] = 'unrelated'
        with self.assertRaises(ValueError):
            run()
        data['delegation_turn'] = 'copy'
        self.item['protected_ad'][0] = ['https://example.org/wrong']
        with self.assertRaises(ValueError):
            run()
        self.item['protected_ad'][0] = ['https://example.org']
        self.assertEqual(run()['status'], 'accepted')
        self.assertEqual(self.client.calls.count(False), 1)
