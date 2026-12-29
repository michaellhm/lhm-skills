import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1]/'scripts/review_queue.py'
spec = importlib.util.spec_from_file_location('review_queue', path)
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


class ReviewQueue(unittest.TestCase):
    def setUp(self):
        self.live = dict(task='site', id='review', reviewers=['owner'], revision='v1',
                         same_deliverable=True, pending=True, ours=True, editable=True, conflict=False)
        self.item = dict(task='site', reviewer='owner', revision='v2', supersedes='v1',
                         authorised=True, internal=True, verified=True, fresh=True,
                         uncertain=False, review=self.live)
        self.queue = [dict(task='site', state='awaiting_review'),
                      dict(task='ads1', state='ready', fresh=True, authorised=True),
                      dict(task='ads2', state='ready', fresh=True, authorised=True)]

    def test_update_and_advance_in_same_run(self):
        self.assertEqual(q.plan(dict(queue=self.queue,handback=self.item)),
                         dict(review='update_message', action='continue', task='ads1'))

    def test_repeat_is_read_only(self):
        self.live['revision']='v2'
        self.assertEqual(q.review_action(self.item),'current')
        self.queue[1]['state']='running'
        self.assertEqual(q.next_item(self.queue),dict(action='reconcile_existing',task='ads1'))

    def test_only_first_review(self):
        self.item['review']='absent'
        self.assertEqual(q.review_action(self.item),'reconcile')
        self.item['first']=True
        self.assertEqual(q.review_action(self.item),'request_review')

    def test_unavailable_edit_requires_permitted_reply(self):
        self.live.update(editable=False)
        self.assertEqual(q.review_action(self.item),'hold')
        self.live['reply_allowed']=True
        self.assertEqual(q.review_action(self.item),'create_reply_in_message')
        self.item['uncertain']=True
        self.assertEqual(q.review_action(self.item),'reconcile')

    def test_fresh_complete_authorised_internal_work_only(self):
        for field in ('internal','verified','authorised','fresh','uncertain','revision','supersedes'):
            with self.subTest(field=field):
                self.assertIn(q.review_action(dict(self.item,**{field:None})),('hold','reconcile'))

    def test_conflicts_do_not_reopen_or_overwrite(self):
        for change in [dict(pending=False),dict(ours=False),dict(task='other'),
                       dict(reviewers=['owner','other']),dict(conflict=True),
                       dict(revision='v3'),dict(same_deliverable=False),dict(id=None)]:
            self.assertIn(q.review_action(dict(self.item,review=dict(self.live,**change))),
                          ('hold','reconcile'))

    def test_blocked_handback_does_not_occupy_slot(self):
        self.queue[0]['state']='handback_pending'
        self.queue[1]['state']='blocked'
        self.item['uncertain']=True
        self.assertEqual(q.plan(dict(queue=self.queue,handback=self.item)),
                         dict(review='reconcile', action='continue', task='ads2'))

    def test_skip_unapproved_and_finished(self):
        for state in ('awaiting_review','handback_pending','done','blocked','deferred'):
            self.queue[1]['state']=state
            self.assertEqual(q.next_item(self.queue)['task'],'ads2')
        self.queue[1].update(state='ready',authorised=False)
        self.queue[2]['fresh']=False
        self.assertEqual(q.next_item(self.queue),dict(action='idle',task=None))

    def test_uncertain_execution_prevents_duplicate_dispatch(self):
        self.queue[2]['state']='uncertain'
        self.assertEqual(q.next_item(self.queue),dict(action='reconcile_existing',task='ads2'))

    def test_ambiguous_queue(self):
        with self.assertRaises(ValueError):
            q.next_item(self.queue+self.queue[:1])
        self.queue[1]['state']=self.queue[2]['state']='running'
        with self.assertRaises(ValueError):
            q.next_item(self.queue)

    def test_avoid_reexecuting_delivered_work(self):
        self.queue[0].update(state='ready',authorised=True,fresh=True)
        with self.assertRaises(ValueError):
            q.plan(dict(queue=self.queue,handback=self.item))
