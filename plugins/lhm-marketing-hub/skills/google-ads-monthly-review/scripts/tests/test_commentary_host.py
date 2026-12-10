import importlib.util
from pathlib import Path
import unittest

SCRIPTS=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('commentary',SCRIPTS/'install-commentary-host.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class CommentaryTests(unittest.TestCase):
    def test_report_and_basicops_get_short_recap_without_changing_other_profiles(self):
        worker="google_ads_user_prompt = 'old learning table'\n"+"gsc_system_prompt = "+chr(39)*3+"unchanged SEO"+chr(39)*3+"\n"
        delivery="prompt=f"+chr(39)*3+"Same delivery gates\nREPORT CONTENT\n---\n{report}"+chr(39)*3+"\n"
        prompt="Existing schedule. Include last month's changes and outcomes beside Highlights and use them in recommendations. No mutations."
        ref=(SCRIPTS.parent/'references/learning-commentary.md').read_text()
        w,d,p=m.build(worker,delivery,prompt,ref)
        self.assertIn('old learning table',w)
        self.assertIn('unchanged SEO',w)
        self.assertIn('What we learned since last review',w)
        self.assertIn('60–120 words',w)
        self.assertIn('after Performance summary and before Proposed actions',d)
        self.assertIn('Same delivery gates',d)
        self.assertIn('{report}',d)
        self.assertIn('No mutations.',p)
        self.assertIn('three to five plain-language bullets',p)
        self.assertIn('five-field ads_digest unchanged',p)
    def test_changed_or_duplicate_contract_stops_before_mutations(self):
        with self.assertRaises(ValueError):m.build('changed','changed','changed','ref')
        with self.assertRaises(ValueError):m.once('repeat repeat','repeat','new')
    def test_skill_has_recap_in_executive_template(self):
        skill=(SCRIPTS.parent/'SKILL.md').read_text()
        template=skill[skill.index('# Google Ads Monthly Review: [Client Name]'):]
        self.assertLess(template.index('### Highlights'),template.index('### What we learned since last review'))
        self.assertLess(template.index('### What we learned since last review'),template.index('### Start here'))

if __name__=='__main__':unittest.main()
