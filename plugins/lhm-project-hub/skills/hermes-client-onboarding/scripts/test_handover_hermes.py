import unittest
from unittest.mock import patch
import handover_hermes as h

class BridgeTests(unittest.TestCase):
    def test_disabled_schedule_before_transport(self):
        with patch.object(h,'invoke') as call:
            with self.assertRaises(ValueError):h.run({}, {}, scheduled=True)
            call.assert_not_called()
    def test_self_test_read_only(self):
        cfg={'container_scripts_path':'/opt/data/immutable-plugin-releases/onboarding/sha/plugins/lhm-project-hub/skills/hermes-client-onboarding/scripts'}
        with patch.object(h,'invoke',side_effect=[[],{'roots_verified':True}]) as call:
            self.assertTrue(h.run(cfg,{},self_test=True)['self_test']['roots_verified'])
            self.assertEqual(call.call_count,2)
            self.assertIn('runuser',call.call_args_list[0].args[0])
    def test_no_mutation_default(self):
        cfg={'container_scripts_path':'/opt/data/immutable-plugin-releases/onboarding/sha/scripts'}
        with patch.object(h,'invoke',return_value=[]) as call:
            self.assertEqual(h.run(cfg,{}),[])
            self.assertEqual(call.call_count,1)
