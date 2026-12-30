import importlib.util
import unittest
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'scripts' / 'check_location_flow.py'
spec = importlib.util.spec_from_file_location('locations', script)
locations = importlib.util.module_from_spec(spec)
spec.loader.exec_module(locations)

ORDER = ['hero', 'team', 'topics', 'offer', 'services', 'visit', 'faq', 'closing']
CTA = '<a href="/book/">Book</a><a href="tel:+61234567890">Call</a>'
OFFER = '<section aria-labelledby="offer">First appointment</section>'
HTML = f"""
<section id="outside"></section><main>
<section data-location-block="hero"><h1>Clinic near Hills</h1>Visit us in Harbour Town. {CTA}</section>
<section id="team"><section>Practitioner</section></section>
<section aria-labelledby="topics">Concerns</section>
{OFFER}
<section id="services"></section>
<section id="visit"></section>
<section id="faq"></section>
<section id="closing">{CTA}</section>
</main>
<script type="application/ld+json">{{"@graph":[{{"address":{{"addressLocality":"Harbour Town"}}}}]}}</script>
"""


def audit(html):
    return locations.check(html, ORDER, '/book/', 'Harbour Town')


class LocationTest(unittest.TestCase):
    def test_mixed_identifiers_and_nested_sections(self):
        self.assertEqual(audit(HTML), [])

    def test_missing_duplicate_or_misplaced_offer(self):
        missing = HTML.replace(OFFER, '')
        for html in [missing, HTML.replace(OFFER, OFFER * 2), missing.replace('</main>', OFFER + '</main>')]:
            with self.subTest(html=html):
                self.assertTrue(audit(html))

    def test_real_address_in_hero_and_schema(self):
        self.assertTrue(audit(HTML.replace('in Harbour Town', 'in Hills')))
        self.assertTrue(audit(HTML.replace('"Harbour Town"', '"Hills"')))

    def test_hero_and_closing_actions(self):
        self.assertTrue(audit(HTML.replace('tel:+61234567890', '#', 1)))
        self.assertTrue(audit(HTML.replace('/book/', '/legacy/')))
        self.assertTrue(audit(HTML.replace('closing">'+CTA, 'closing">')))

    def test_only_one_main_heading(self):
        self.assertTrue(audit(HTML.replace('First appointment', '<h1>Duplicate</h1>')))
