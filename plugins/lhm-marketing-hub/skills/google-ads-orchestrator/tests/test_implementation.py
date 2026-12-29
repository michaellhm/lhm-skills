"""Offline operator with a deterministic Google Ads double. Never load credentials."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import test_delegation
from implementation import accept, execute, plan


class FakeClient:
    def __init__(self):
        self.calls = []
        self.status = 'ENABLED'
        self.resource = 'customers/1234567890/adGroups/101'
        self.enums = NS(AdGroupStatusEnum=NS(PAUSED='PAUSED'),
                        AdGroupCriterionStatusEnum=NS(PAUSED='PAUSED'),
                        KeywordMatchTypeEnum=NS(EXACT='EXACT'))
        self.fault = None

    def get_service(self, name):
        return self

    def get_type(self, name):
        return NS(update=NS(), update_mask=NS(paths=[]), create=NS(keyword=NS()))

    def search(self, customer_id, query, timeout):
        assert customer_id == '1234567890' and 'campaign.id = 456' in query
        if ' FROM campaign ' in query:
            amount = 2 if self.fault == 'drift' and self.status == 'PAUSED' else 1
            return [NS(customer=NS(id=1234567890, time_zone='Australia/Sydney'),
                       campaign=NS(status=NS(name='ENABLED'), campaign_budget='budget',
                                   bidding_strategy_type=NS(name='TARGET_SPEND')),
                       campaign_budget=NS(amount_micros=amount))]
        if ' FROM campaign_criterion ' in query:
            return [] if self.status == 'ENABLED' else [
                NS(campaign_criterion=NS(resource_name=self.resource,
                                         keyword=NS(text='manual', match_type=NS(name='EXACT'))))]
        assert self.resource in query
        item = NS(resource_name=self.resource, status=NS(name=self.status),
                  type_=NS(name='KEYWORD'), negative=False)
        if ' FROM ad_group_criterion ' in query:
            return [NS(ad_group_criterion=item, ad_group=NS(status=NS(name='ENABLED')))]
        return [NS(ad_group=item)]

    def mutate_ad_groups(self, request, retry, timeout):
        assert retry is None and not request['partial_failure']
        op, = request['operations']
        if 'campaignCriteria' in self.resource:
            assert op.create.negative and op.create.keyword.match_type == 'EXACT'
            assert op.create.keyword.text == 'manual'
        else:
            assert op.update.resource_name == self.resource and op.update.status == 'PAUSED'
            assert op.update_mask.paths == ['status']
        self.calls.append(request['validate_only'])
        if not request['validate_only']:
            if self.fault != 'unchanged':
                self.status = 'PAUSED'
            if self.fault == 'timeout':
                raise TimeoutError
        return NS(results=[NS(resource_name='wrong' if self.fault == 'wrong' else self.resource)])

    mutate_ad_group_criteria = mutate_campaign_criteria = mutate_ad_groups


class Execution(unittest.TestCase):
    def setUp(self):
        case = test_delegation.Delegation()
        case.setUp()
        self.job = json.loads(json.dumps(case.job).replace('customer-1', '1234567890')
                              .replace('campaign-1', '456').replace('group1', '101'))
        self.job.update(intent='implement', channel='google_ads_api')
        self.client = FakeClient()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        times = iter(datetime(2026, 12, 29, 1, 0, tzinfo=timezone.utc) + timedelta(seconds=i)
                     for i in range(100))
        clock = patch('implementation.now', side_effect=times)
        clock.start()
        self.addCleanup(clock.stop)

    def run_action(self, confirm=None):
        return execute(self.job, client=self.client, journal=self.folder.name,
                       confirm=confirm or (lambda: deepcopy(self.job)))

    def test_preparation_cannot_discharge_an_implementation(self):
        self.job['actions'] = [dict(id='draft', decision='approved', mutation_scope='prepare_only',
                                    execution_status='complete', dependencies=[], qa='pass', evidence='plan')]
        self.assertEqual(plan(self.job)['next_step'], 'missing_implementation_plan')
        self.assertFalse(plan(self.job)['all_verified'])

    def test_once_then_independent_qa(self):
        candidate = self.run_action()
        self.assertEqual(self.client.calls, [True, False])
        self.assertTrue(Path(candidate['readback']['ref']).exists())
        with self.assertRaises(ValueError):
            accept(self.job, 'A', candidate, '')
        final = accept(self.job, 'A', candidate, 'qa-1')
        self.assertTrue(plan(final)['all_verified'])
        self.assertFalse(final['delegation']['items']['A']['unused'])
        with self.assertRaises(ValueError):
            self.run_action()
        self.assertEqual(self.client.calls, [True, False])
        final['actions'][0]['receipt']['readback']['campaign_id'] = 'different'
        self.assertFalse(plan(final)['all_verified'])

    def test_protected_settings_and_wrong_or_lost_responses(self):
        for fault in ('timeout', 'wrong', 'drift', 'unchanged'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as path:
                self.client = FakeClient()
                self.client.fault = fault
                with self.assertRaises(RuntimeError):
                    execute(self.job, client=self.client, journal=path, confirm=lambda: self.job)
                with self.assertRaises(ValueError):
                    execute(self.job, client=self.client, journal=path, confirm=lambda: self.job)
                self.assertEqual(self.client.calls, [True, False])

    def test_pilot_stop_incomplete_history_wrong_operator_or_account(self):
        original = deepcopy(self.job)
        for field, value in [('mode', 'pilot'), ('mode', 'scheduled_review'), ('intent', 'review'),
                             ('channel', 'adpulse'), ('customer_id', '321')]:
            self.job = dict(original, **{field: value})
            with self.assertRaises(ValueError):
                self.run_action()
        self.job = deepcopy(original)
        self.job['delegation']['items']['A']['history']['comparable'] = False
        with self.assertRaises(ValueError):
            self.run_action()
        self.job = original
        with self.assertRaises(ValueError):
            self.run_action(lambda: dict(original, session='other'))
        self.assertFalse(self.client.calls)
        check = iter([original, None])
        with self.assertRaises(ValueError):
            self.run_action(lambda: next(check))
        self.assertEqual(self.client.calls, [True])

    def test_stale_attempt_and_channel_conflict(self):
        row = self.job['actions'][0]
        row['attempt_ref'] = 'interrupted'
        self.assertEqual(plan(self.job)['next_step'], 'reconcile_without_retry')
        with self.assertRaises(ValueError):
            self.run_action()
        del row['attempt_ref']
        row['channel'] = 'adpulse'
        self.assertEqual(plan(self.job)['next_step'], 'verify_channel_and_submit')
        with self.assertRaises(ValueError):
            self.run_action()
        self.assertFalse(self.client.calls)

    def test_pre_existing_is_never_submitted(self):
        self.client.status = 'PAUSED'
        with self.assertRaises(ValueError):
            self.run_action()
        self.assertEqual(self.client.calls, [True])

    def test_keyword(self):
        self.job = json.loads(json.dumps(self.job).replace('pause_ad_group', 'pause_keyword')
                              .replace('"101"', '"101~123"'))
        self.client.resource = 'customers/1234567890/adGroupCriteria/101~123'
        self.assertTrue(plan(accept(self.job, 'A', self.run_action(), 'qa-2'))['all_verified'])

    def test_exact_negative(self):
        change = dict(operation='add_exact_negative', target='456', before='ABSENT',
                      after='PRESENT', term='manual', match='EXACT')
        self.job['actions'][0]['change'] = change
        policy = self.job['delegation']
        policy['allowed'] = ['add_exact_negative']
        policy['items']['A'].update(change=deepcopy(change), observed_query='manual',
                                  irrelevant=True, positive_and_brand_safe=True, conversions=0)
        self.client.resource = 'customers/1234567890/campaignCriteria/456~789'
        self.assertTrue(plan(accept(self.job, 'A', self.run_action(), 'qa-3'))['all_verified'])
