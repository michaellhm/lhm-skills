import unittest
from handover_run import process, validate_trigger, exit_status

class RunnerTests(unittest.TestCase):
    def test_disabled_scheduler(self):
        with self.assertRaises(ValueError): validate_trigger({'enabled': False}, True)
        validate_trigger({'enabled': False}, False)
    def test_default_dry_run_never_calls_apply(self):
        def forbidden(*args): raise AssertionError('unexpected write')
        self.assertEqual(process([{}], {}, {}, forbidden)[0]['status'], 'ignored')
    def test_explicit_apply_and_errors_visible(self):
        calls = []
        def apply(e, r, c): calls.append(e); return {'status':'verified'}
        self.assertEqual(process([{'id':1}], {}, {'mode':'apply'}, apply), [{'status':'verified'}])
        self.assertEqual(len(calls), 1)
        def fail(*args): raise RuntimeError('readback failed')
        result = process([{}], {}, {'mode':'apply'}, fail)
        self.assertEqual(result[0]['status'], 'failed')
        self.assertEqual(exit_status(result), 1)

    def test_failure_does_not_skip_next_and_sanitizes(self):
        def apply(event, registry, config):
            if event['message_id'] == 'first': raise RuntimeError('secret token and private body')
            return {'status':'applied'}
        result=process([{'message_id':'first','thread_id':'t'}, {'message_id':'second'}], {}, {'mode':'apply'}, apply)
        self.assertEqual([row['status'] for row in result], ['failed','applied'])
        self.assertEqual(result[0]['message_id'], 'first')
        self.assertNotIn('secret', str(result))
        self.assertEqual(exit_status(result), 1)
        self.assertEqual(exit_status([{'status':'applied'}]), 0)
        self.assertEqual(exit_status([{'status':'needs_identity'}]), 1)

if __name__ == '__main__': unittest.main()
