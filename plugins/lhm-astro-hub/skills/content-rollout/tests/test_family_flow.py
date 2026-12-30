import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_family_flow import main


class FamilyFlow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.original = Path(tmp.name) / "original.html"
        self.page = Path(tmp.name) / "candidate.html"
        self.parts = ['<section class="{}"></section>'.format(c) for c in (
            "page-hero", "problem-light", "sec-alt", "sec", "problem on-dark",
            "outcome", "sec-alt", "sec", "faq-dark", "related-white", "cta")]
        self.parts[0] = '<section class="page-hero"><a href="/book/">Book</a></section>'
        self.parts[8] = '<section class="faq-dark">' + '<details></details>' * 5 + '</section>'
        self.original.write_text(self.html(self.parts))

    def html(self, parts):
        return '<header><section></section></header><main>' + ''.join(parts) + '</main>'

    def check(self, parts):
        self.page.write_text(self.html(parts))
        return main(["--booking", "/book/", str(self.original), str(self.page)])

    def test_copy_and_nested_sections_do_not_change_flow(self):
        self.parts[3] = '<section><section>Different wording</section></section>'
        self.assertEqual(self.check(self.parts), 0)

    def test_compact_reference_cannot_validate_itself(self):
        compact = self.parts[:1] + self.parts[3:4] + self.parts[8:]
        self.assertEqual(self.check(compact), 1)
        self.original.write_text(self.html(compact))
        self.assertEqual(self.check(compact), 1)

    def test_reordered_sections(self):
        self.parts[1], self.parts[2] = self.parts[2], self.parts[1]
        self.assertEqual(self.check(self.parts), 1)

    def test_faq_booking_image_and_card_drift(self):
        for before, after in [('<details></details>', ''), ('/book/', '/other/'),
                              ('Book', '<img>'), ('Book', '<div class="cond"></div>')]:
            with self.subTest(after=after):
                self.assertEqual(self.check([x.replace(before, after) for x in self.parts]), 1)
