"""Offline fixtures only. No advertising connection or persistent state."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from next_action import plan


class Delegation(unittest.TestCase):
    def setUp(self):
        binding = dict(parent_id='task-1', customer_id='customer-1', session='bound',
                       campaign_id='campaign-1', strategy_ref='strategy-v1')
        change = dict(operation='pause_ad_group', target='group1', before='ENABLED', after='PAUSED')
        self.row = dict(id='A', decision='approved', dependencies=[], eligible=True,
                        mutation_scope='manual_execution', authority='persistent_work',
                        approval_ref='decision-A', execution_status='not_started', change=change)
        self.item = dict(change=deepcopy(change), decision_ref='decision-A', fresh=True,
                         within_strategy=True, locks_checked=True, no_conflict=True,
                         protected_settings_unchanged=True, before_verified=True, unused=True,
                         rollback='restore prior state', review_trigger='next review',
                         reason='cohort above target', evidence='verified aggregate',
                         coverage_preserved=True, serving=['group1', 'group2'], start='2026-11-29', end='2026-12-28',
                         metrics={'group1': dict(spend=60, conversions=0),
                                  'group2': dict(spend=65, conversions=1)})
        recent = dict(start='2026-09-30', end='2026-12-28', complete=True,
                      impressions=950, clicks=59, spend='120.52', conversions=0)
        previous = dict(start='2026-07-02', end='2026-09-29', complete=True,
                        impressions=1020, clicks=60, spend=110, conversions=0)
        read = dict(target='group1', operation='pause_ad_group', customer_id='customer-1',
                    campaign_id='campaign-1', time_zone='Australia/Sydney',
                    recent=recent, previous=previous)
        self.history = dict(worker=dict(read, ref='worker-read'),
                            independent=dict(deepcopy(read), ref='independent-read'),
                            tracking_healthy=True, lag_checked=True, adequate_exposure=True,
                            comparable=True)
        self.item['history'] = self.history
        self.rule = dict(protected=[], entities=['group1', 'group2'], days=30, max_cpa=100)
        self.policy = dict(binding, issuer='michael', verified=True, current=True,
                           source='direct-instruction', stopped=False, allowed=['pause_ad_group'],
                           thresholds={'pause_ad_group': self.rule}, items={'A': self.item})
        self.job = dict(binding, account_today='2026-12-29', time_zone='Australia/Sydney',
                        workflow='persistent_work', mode='interactive_execution',
                        delegation=self.policy, actions=[self.row])

    def test_scalar_authority_or_proposal_is_insufficient(self):
        for override in [dict(delegation=None), dict(workflow='ordinary'), dict(mode='scheduled_review'),
                         dict(mode='pilot'), dict(mode='test'), dict(mode='preview')]:
            self.assertEqual(plan(dict(self.job, **override))['decisions'], ['A'])
        for field in ['parent_id', 'campaign_id', 'customer_id', 'session', 'strategy_ref',
                      'issuer', 'verified', 'source', 'stopped', 'current', 'allowed']:
            job = deepcopy(self.job)
            del job['delegation'][field]
            self.assertFalse(plan(job)['ready'], field)

    def test_strict_matching(self):
        for field in ['decision_ref','fresh','within_strategy','locks_checked','no_conflict',
                      'protected_settings_unchanged','before_verified','unused','rollback',
                      'review_trigger','reason','evidence','coverage_preserved']:
            job = deepcopy(self.job)
            del job['delegation']['items']['A'][field]
            self.assertFalse(plan(job)['ready'], field)
        for field in ['operation', 'target', 'before', 'after']:
            job = deepcopy(self.job)
            job['actions'][0]['change'][field] = 'other'
            self.assertFalse(plan(job)['ready'])

    def test_cohort_does_not_pause_converters_or_under_target(self):
        self.assertEqual(plan(self.job)['ready'], ['A'])
        self.item['metrics']['group1']['conversions'] = 0.1
        self.assertFalse(plan(self.job)['ready'])
        self.item['metrics']['group1']['conversions'] = 0
        self.item['metrics']['group2']['spend'] = 40
        self.assertFalse(plan(self.job)['ready'])
        self.item['metrics']['group2']['conversions'] = 0
        self.assertFalse(plan(self.job)['ready'])
        self.rule['zero_conversion_spend'] = 100
        self.assertEqual(plan(self.job)['ready'], ['A'])

    def test_bad_metrics_wrong_period_and_partial_cohort(self):
        for bad in (True, None, 0, -1, 'NaN', 'Infinity', 'broken'):
            self.item['metrics']['group1']['spend'] = bad
            self.assertFalse(plan(self.job)['ready'])
        self.item['metrics']['group1']['spend'] = 60
        self.item['end'] = '2026-12-27'
        self.assertFalse(plan(self.job)['ready'])
        self.item['end'] = '2026-12-28'
        del self.item['metrics']['group2']
        self.assertFalse(plan(self.job)['ready'])

    def test_only_named_routine_controls(self):
        for op in ('budget', 'bid', 'enable_campaign', 'pause_campaign', 'tracking',
                   'strategy', 'geo', 'new_campaign', 'shared_list', 'other'):
            self.policy['allowed'] = [op]
            self.row['change']['operation'] = self.item['change']['operation'] = op
            self.assertFalse(plan(self.job)['ready'])
        self.row['change']['operation'] = self.item['change']['operation'] = 'pause_keyword'
        for source in ('worker', 'independent'):
            self.history[source]['operation'] = 'pause_keyword'
        self.policy['allowed'] = ['pause_keyword']
        self.assertFalse(plan(self.job)['ready'])
        self.policy['thresholds']['pause_keyword'] = self.rule
        self.assertEqual(plan(self.job)['ready'], ['A'])
        self.row['mutation_scope'] = 'consequential_approval'
        self.assertFalse(plan(self.job)['ready'])

    def test_any_recent_credit_and_protected_targets_are_retained(self):
        for source in ('worker', 'independent'):
            self.history[source]['recent']['conversions'] = '0.000001'
        self.assertFalse(plan(self.job)['ready'])
        for source in ('worker', 'independent'):
            self.history[source]['recent']['conversions'] = 0
        self.rule['protected'] = ['group1']
        self.assertFalse(plan(self.job)['ready'])

    def test_prior_credit_needs_explanation_of_decline(self):
        for source in ('worker', 'independent'):
            self.history[source]['previous']['conversions'] = 1
        self.assertFalse(plan(self.job)['ready'])
        self.history['decline_review'] = 'Comparable exposure, confirmed lost lead volume'
        self.assertEqual(plan(self.job)['ready'], ['A'])

    def test_incomplete_overlapping_stale_or_unreconciled_comparisons(self):
        for window, key, bad in [
                ('recent', 'end', '2026-12-29'), ('previous', 'end', '2026-09-30'),
                ('recent', 'start', '2026-10-01'), ('previous', 'start', '2026-07-01'),
                ('recent', 'conversions', None), ('previous', 'conversions', 'NaN'),
                ('previous', 'complete', False), ('previous', 'impressions', 0),
                ('recent', 'spend', 10), ('recent', 'clicks', 0)]:
            job = deepcopy(self.job)
            for source in ('worker', 'independent'):
                job['delegation']['items']['A']['history'][source][window][key] = bad
            self.assertFalse(plan(job)['ready'], key)
        for key in ('tracking_healthy','lag_checked','adequate_exposure','comparable'):
            self.history[key] = False
            self.assertFalse(plan(self.job)['ready'], key)
            self.history[key] = True
        for key, bad in [('ref','worker-read'), ('target','other'), ('campaign_id','other'),
                         ('customer_id','other'), ('time_zone','UTC')]:
            read = self.history['independent']
            original = read[key]
            read[key] = bad
            self.assertFalse(plan(self.job)['ready'], key)
            read[key] = original
        self.history['worker']['previous']['spend'] = 111
        self.assertFalse(plan(self.job)['ready'])
        del self.item['history']
        self.assertFalse(plan(self.job)['ready'])

    def test_batch_cannot_pause_all_coverage(self):
        other = deepcopy(self.row)
        other.update(id='B', approval_ref='decision-B')
        other['change']['target'] = 'group2'
        self.job['actions'].append(other)
        self.assertFalse(plan(self.job)['ready'])

    def test_exact_negative(self):
        change = dict(operation='add_exact_negative', target='campaign-1', before='ABSENT',
                      after='PRESENT', term='unrelated product manual', match='EXACT')
        self.policy['allowed'] = ['add_exact_negative']
        self.row['change'] = change
        self.item.update(change=deepcopy(change), observed_query=change['term'], irrelevant=True,
                         positive_and_brand_safe=True, conversions=0)
        self.assertEqual(plan(self.job)['ready'], ['A'])
        for field, value in [('irrelevant', False), ('positive_and_brand_safe', False),
                             ('observed_query', 'other'), ('conversions', 1)]:
            old = self.item[field]
            self.item[field] = value
            self.assertFalse(plan(self.job)['ready'])
            self.item[field] = old
        for field, value in [('match','PHRASE'), ('target','shared'), ('budget','100')]:
            self.row['change'] = self.item['change'] = dict(change, **{field: value})
            self.assertFalse(plan(self.job)['ready'])

    def test_uncertain_duplicate_and_resume(self):
        self.job['actions'].append(dict(self.row, id='dup'))
        self.assertFalse(plan(self.job)['ready'])
        self.job['actions'].pop()
        self.row.update(execution_status='uncertain')
        self.assertEqual(plan(self.job)['mode'], 'reconcile')
        self.row.update(execution_status='complete', qa='pass', evidence='proof', live_readback='read')
        self.assertFalse(plan(self.job)['all_verified'])
        self.row.update(write_receipt='write-1', verified_change=self.item['change'])
        self.item['unused'] = False
        # Free text and a write ID alone must no longer pass.
        self.assertFalse(plan(self.job)['all_verified'])
        self.row['execution_status'] = 'not_started'
        self.assertFalse(plan(self.job)['ready'])

    def test_cli_and_independent_hold(self):
        self.job['actions'].insert(0,dict(id='budget',decision='pending',dependencies=[],
            mutation_scope='consequential_approval',execution_status='waiting_approval'))
        r = subprocess.run([sys.executable,'-B',str(SCRIPTS/'next_action.py')],
                           input=json.dumps(self.job),text=True,capture_output=True,check=True)
        result = json.loads(r.stdout)
        self.assertEqual(result['decisions'], ['budget'])
        self.assertEqual(result['next_id'], 'A')
