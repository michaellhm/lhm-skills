"""Synthetic checks for the scheduled worker delta. No connections or client reads."""
import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('release', Path(__file__).parents[1]/'install-monthly-host.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class MonthlyRelease(unittest.TestCase):
    def setUp(self):
        self.files = {
            release.SETTINGS: json.dumps({'allowedMcpServers': [{'serverName': 'GoogleAds'}]}),
            release.WORKER: """google_ads_user_prompt = 'Keep the top-five limit Return at most five ranked new tests'
system = 'Use only the supplied read-only GoogleAds'
gsc_system_prompt = '''Unchanged'''
allowed_tools = 'Skill'
if is_google_ads:
    ga4_reads = []
""",
            release.DISPATCH: "ctx = '"+release.PRIOR+"'",
            release.DELIVERY: "spec = 'no more than five ordered Proposed actions. Both URLs and verified contents are required for complete.'",
        }
        self.prompt = ('Run the governed monthly Google Ads review for the latest complete 30 days versus the preceding 30 days. '
                       'Validate the report with the installed validate-report.py before handback')

    def test_only_ads_gets_two_additional_tools(self):
        files, prompt = release.build(self.files, self.prompt, 'Timing and priorities', '1'*40)
        for ads in (True, False):
            state = {'is_google_ads': ads}
            exec(files[release.WORKER], state)
            self.assertEqual(state['allowed_tools'].split(','), ['Skill'] + (list(release.TOOLS) if ads else []))
            self.assertIn('Timing and priorities', state['google_ads_user_prompt'])
        self.assertEqual(json.loads(files[release.SETTINGS])['allowedMcpServers'],
                         [{'serverName':'GoogleAds'}, {'serverUrl':release.URL}])
        self.assertIn('ALL Proposed actions',files[release.DELIVERY])
        self.assertIn('entire ranked plan',prompt)

    def test_no_replacement_on_drift(self):
        with self.assertRaises(ValueError):
            release.build(self.files, 'changed', 'reference', '1'*40)
