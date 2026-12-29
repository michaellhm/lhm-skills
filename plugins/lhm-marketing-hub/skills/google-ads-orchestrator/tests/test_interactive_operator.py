"""Synthetic source turns and a fake service. Never read actual accounts or sessions."""
from copy import deepcopy
from pathlib import Path
import os
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import interactive_operator as op
import test_implementation


class Operator(unittest.TestCase):
    def setUp(self):
        fixture = test_implementation.Execution('test_exact_negative')
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.job, self.client = fixture.job, fixture.client
        self.root = Path(fixture.folder.name)
        self.file = self.root / 'frozen'
        proof = self.root / 'worker'
        proof.write_text('checked evidence')
        change = dict(operation='add_exact_negative', target='456', before='ABSENT',
                      after='PRESENT', term='manual', match='EXACT')
        self.job['actions'][0]['change'] = change
        policy = self.job['delegation']
        policy.update(source='origin/authorise', allowed=['add_exact_negative'])
        policy['items']['A'].update(change=deepcopy(change), observed_query='manual',
                                  evidence=str(proof), irrelevant=True,
                                  positive_and_brand_safe=True, conversions=0)
        self.client.resource = 'customers/1234567890/campaignCriteria/456~789'
        self.frozen = dict(issued=time.time()-5, expires=time.time()+60, journal=str(self.root),
                           register=deepcopy(self.job), origin='origin', owner='pw',
                           worker_evidence=str(proof), worker_hash=op.digest(proof.read_bytes()),
                           approval_turn='authorise', approval_hash='instruction',
                           delegation_turn='earlier', delegation_hash='delegated',
                           protected={}, paused=['monitor'])
        self.file.write_bytes(op.canonical(self.frozen))
        self.key = op.digest(self.file.read_bytes())
        self.latest = [[['authorise', 'instruction', 'request'],
                        ['owner-turn', 'payload', 'PW-ONE ' + self.key]], ['delegated']]
        for ctx in [patch.dict(os.environ, CODEX_THREAD_ID='pw'), patch.object(op, 'paused'),
                    patch.object(op, 'check_account'), patch.object(op, 'snapshot', return_value=self.latest)]:
            ctx.start()
            self.addCleanup(ctx.stop)

    def submit(self):
        return op.run_one(self.job, client=self.client, journal=self.root, decision=self.file,
                          commitment=self.key)

    def test_consumed_once_with_two_checks(self):
        self.assertEqual(self.submit()['resource'], self.client.resource)
        self.assertEqual(self.client.calls, [True, False])
        self.assertEqual(op.snapshot.call_count, 2)
        self.assertEqual(op.check_account.call_count, 2)
        self.assertEqual(op.paused.call_count, 2)
        with self.assertRaises(ValueError):
            self.submit()

    def test_changed_before_write(self):
        stopped = deepcopy(self.latest)
        stopped[0][0][0] = 'new-stop'
        op.snapshot.side_effect = [self.latest, stopped]
        with self.assertRaises(ValueError):
            self.submit()
        self.assertEqual(self.client.calls, [True])

    def test_modified_decision_wrong_owner_or_expiry(self):
        with patch.dict(os.environ, CODEX_THREAD_ID='other'), self.assertRaises(ValueError):
            self.submit()
        with patch.object(time, 'time', return_value=self.frozen['expires']), self.assertRaises(ValueError):
            self.submit()
        self.file.write_bytes(b'{}')
        with self.assertRaises(ValueError):
            self.submit()
        self.assertFalse(self.client.calls)

    def test_no_implicit_delegation_or_retargeting(self):
        self.latest[1] = []
        with self.assertRaises(ValueError):
            self.submit()
        self.latest[1] = ['delegated']
        self.latest[0][1][2] = 'PW-ONE other'
        with self.assertRaises(ValueError):
            self.submit()
        self.job['customer_id'] = '1111111111'
        with self.assertRaises(ValueError):
            self.submit()
        self.assertFalse(self.client.calls)

    def test_changed_evidence_or_pilot_resume(self):
        op.paused.side_effect = [None, ValueError('resumed')]
        with self.assertRaises(ValueError):
            self.submit()
        (self.root / 'worker').write_text('superseded')
        with self.assertRaises(ValueError):
            self.submit()
        self.assertEqual(self.client.calls, [True])

    def test_native_origin_only(self):
        def user(turn, content):
            return dict(id=turn, items=[dict(type='userMessage', content=[dict(type='text', text=content)])])
        origin = dict(id='control', turns=[user('initial', 'scope'), user('approved', 'one')])
        packet = '<codex_delegation><source_thread_id>control</source_thread_id><input>PW-ONE abc</input></codex_delegation>'
        item = dict(type='functionCallOutput', name='send_message_to_thread', namespace='codex_app',
                    output=packet)
        target = dict(id='owner', turns=[dict(id='sent', items=[item])])
        with patch.object(op, 'read_threads', return_value=[origin, target]):
            self.assertEqual(op.read_latest('initial', ['control', 'owner'])[0][1][2], 'PW-ONE abc')
            item['output'] = packet.replace('control', 'other')
            with self.assertRaises(ValueError):
                op.read_latest('initial', ['control', 'owner'])
            target['turns'].append(user('new', 'PW-ONE abc'))
            with self.assertRaises(ValueError):
                op.read_latest('initial', ['control', 'owner'])

    def test_shared_phrase_veto_even_if_term_status_is_none(self):
        from types import SimpleNamespace as Obj

        def get(query):
            if 'FROM campaign_shared_set' in query:
                return [Obj(shared_set=Obj(id=22, status=Obj(name='ENABLED'),
                                            type_=Obj(name='NEGATIVE_KEYWORDS')))]
            if 'FROM shared_criterion' in query:
                self.assertIn('IN (22)', query)
                key = Obj(text='Spare Part', match_type=Obj(name='PHRASE'))
                return [Obj(shared_criterion=Obj(keyword=key))]
            return []

        with self.assertRaisesRegex(ValueError, 'Existing shared exclusion'):
            op.check_exclusions(get, '456', 'buy spare part online')
        op.check_exclusions(get, '456', 'buy spare replacement part')

    def test_matching_existing_negatives(self):
        from types import SimpleNamespace as Obj
        term = 'order tool parts'
        for kind, words, expected in [('EXACT', 'tool parts', False), ('BROAD', 'parts tool', True),
                                      ('PHRASE', 'Tool parts', True), ('PHRASE', 'tools', False)]:
            self.assertEqual(op.covers(Obj(text=words, match_type=Obj(name=kind)), term), expected)

    def label_setup(self):
        from types import SimpleNamespace as Obj
        from unittest.mock import Mock
        self.job.pop('delegation')
        self.job.pop('campaign_id')
        self.job['actions'][0].update(authority='michael', approval_ref='origin/authorise',
            evidence=self.frozen['worker_evidence'], change=dict(operation='create_unattached_label',
            target='Process verification', before='ABSENT', after='PRESENT'))
        self.frozen.update(approved_label='Process verification', register=deepcopy(self.job))
        self.file.write_bytes(op.canonical(self.frozen))
        self.key = op.digest(self.file.read_bytes())
        self.latest[0][1][2] = 'PW-ONE ' + self.key
        account = patch.object(op, 'check_label_account')
        account.start()
        self.addCleanup(account.stop)
        self.client = Mock()
        service = self.client.get_service.return_value
        observed = Obj(label=Obj(name='Process verification', status=Obj(name='ENABLED'),
                                resource_name='customers/1234567890/labels/42'))
        service.mutate_labels.return_value = Obj(results=[observed.label])
        service.search.side_effect = [[], [], [observed]]
        return service, observed

    def test_personal_label_only(self):
        service, observed = self.label_setup()
        result = self.submit()
        self.assertEqual(result['resource'], observed.label.resource_name)
        self.assertEqual(result['associations_submitted'], 0)
        calls = service.mutate_labels.call_args_list
        self.assertEqual([c.kwargs['request']['validate_only'] for c in calls], [True, False])
        self.assertTrue(all(c.kwargs['retry'] is None for c in calls))
        self.client.get_type.assert_called_once_with('LabelOperation')
        self.assertEqual(calls[1].kwargs['request']['operations'][0].create.name, 'Process verification')
        with self.assertRaises(ValueError):
            self.submit()

    def test_existing_label_is_already_covered(self):
        service, observed = self.label_setup()
        service.search.side_effect = [[observed]]
        self.assertEqual(self.submit()['submitted'], 0)
        service.mutate_labels.assert_not_called()

    def test_wrong_label_or_delegated_authority(self):
        service, _ = self.label_setup()
        for field, value in [('authority', 'persistent_work'), ('approval_ref', 'other')]:
            original = deepcopy(self.job)
            self.job['actions'][0][field] = value
            self.frozen['register'] = self.job
            self.file.write_bytes(op.canonical(self.frozen))
            self.key = op.digest(self.file.read_bytes())
            self.latest[0][1][2] = 'PW-ONE ' + self.key
            with self.assertRaises(ValueError):
                self.submit()
            self.job = original
        service.mutate_labels.assert_not_called()

    def test_uncertain_label_no_retry(self):
        service, _ = self.label_setup()
        service.mutate_labels.side_effect = [None, TimeoutError()]
        with self.assertRaises(RuntimeError):
            self.submit()
        with self.assertRaises(ValueError):
            self.submit()
        self.assertEqual(service.mutate_labels.call_count, 2)
