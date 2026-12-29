import importlib.util
import json
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location('validate_report', Path(__file__).parents[1] / 'scripts/validate-report.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

class ReportValidation(unittest.TestCase):
    def setUp(self):
        self.card = dict(light='green', status_reason='CPA meets target', stage='30 complete days; medium confidence', highlights=['Bookings rose.'], next_action='Check call overlap.')
    def report(self, body=None, fence='ads_digest'):
        return '## Highlights\n- Bookings rose.\n## Start here\nCheck call overlap.\n## Evidence\nDetails.\n```'+fence+'\n'+json.dumps(self.card if body is None else body)+'\n```\n'
    def test_accepts_all_zones_and_human_agreement(self):
        for zone in v.LIGHTS:
            self.card['light']=zone
            self.assertEqual(v.validate_report(self.report()), self.card)
    def test_rejects_three_observed_production_failures(self):
        for report in [self.report({'ads_digest':self.card},'json'), self.report(dict(self.card, customer_id='123')), self.report(fence='json ads_digest')]:
            with self.assertRaises(ValueError): v.validate_report(report)
    def test_rejects_missing_duplicate_or_unmatched_summary(self):
        for report in ['## Highlights\nNo summary', self.report()+self.report(), self.report().replace('Bookings rose.','Bookings fell.',1), self.report().replace('Check call overlap.','Change budget.',1)]:
            with self.assertRaises(ValueError): v.validate_report(report)
    def test_rejects_excess_highlights_and_invalid_zone(self):
        for card in [dict(self.card, highlights=['Bookings rose.']*5),dict(self.card,light='purple')]:
            with self.assertRaises(ValueError): v.validate_report(self.report(card))
if __name__ == '__main__': unittest.main()

class MonthlyPlan(unittest.TestCase):
    def pack(self, n=8):
        card = ReportValidation()
        card.setUp()
        plan = ['- GA-%02d | High | test action' % i for i in range(1,n+1)]
        def rows(items):
            return '\n'.join(items) or 'None justified given recent changes'
        return card.report() + '\n' + '\n'.join([
            '## Review coverage', 'Complete. AdPulse on pace.',
            '## AdPulse recommendations', 'Optimize 0 / Insights 0 verified',
            '## Zone checklist', 'Green, working as planned.',
            '## Optimisation history', 'Copy landing sitelinks callouts snippets competitors structure unknown',
            '## Keyword expansion', 'Search Console and Keywords Everywhere checked.',
            '## Top opportunities', rows(plan[:5]), '## Full action plan', rows(plan),
            '## Next review', 'Check the new landing page next month.'])

    def test_zero_short_and_long_plans(self):
        for n in (0,1,5,6,15):
            self.assertEqual(v.validate_monthly(self.pack(n))['action_count'], n)

    def test_preserve_partial_findings(self):
        report = self.pack().replace('Optimize 0', 'Optimize unavailable')
        with self.assertRaises(ValueError):
            v.validate_monthly(report)
        self.assertEqual(v.validate_monthly(report.replace('Complete.', 'Partial.'))['coverage'], 'partial')

    def test_detect_mismatch_missing_duplicate_and_unranked(self):
        for report in (self.pack().replace('GA-01','GA-09',1),
                       self.pack().replace('GA-07','GA-06'),
                       self.pack().replace('GA-08 | High','GA-08 | Critical'),
                       self.pack().replace('## Next review','## To do'),
                       self.pack().replace('snippets','')):
            with self.assertRaises(ValueError):
                v.validate_monthly(report)
