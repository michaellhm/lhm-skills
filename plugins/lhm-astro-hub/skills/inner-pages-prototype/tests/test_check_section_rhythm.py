import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_section_rhythm as c  # noqa: E402


def page(*sections):
    body = "".join(sections)
    return f"<html><body><header></header><main>{body}</main><footer></footer></body></html>"


HERO = '<section class="page-hero"><div class="wrap"><nav class="crumbs"></nav><h1>x</h1></div></section>'
CTA = '<section class="cta"></section>'


def run(html):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(html)
    return c.check(f.name)[0]


class RhythmTests(unittest.TestCase):
    def test_good_condition_flow_passes(self):
        html = page(HERO, '<section class="sec problem-light"></section>', '<section class="sec sec-alt"></section>',
                    '<section class="sec"></section>', '<section class="sec problem on-dark"></section>',
                    '<section class="sec related-white"></section>', CTA)
        self.assertEqual(run(html), [])

    def test_consecutive_same_background_fails(self):
        html = page(HERO, '<section class="sec"></section>', '<section class="sec outcome"></section>', CTA)
        self.assertTrue(any("both white" in f for f in run(html)))

    def test_second_section_must_be_white(self):
        html = page(HERO, '<section class="sec sec-alt"></section>', '<section class="sec"></section>', CTA)
        self.assertTrue(any("after the hero" in f for f in run(html)))

    def test_section_before_cta_must_be_white(self):
        html = page(HERO, '<section class="sec"></section>', '<section class="sec sec-sand"></section>', CTA)
        self.assertTrue(any("before the CTA" in f for f in run(html)))

    def test_eyebrow_under_breadcrumb_fails(self):
        hero = '<section class="page-hero"><nav class="crumbs"></nav><span class="kicker">x</span><h1>x</h1></section>'
        self.assertTrue(any("eyebrow" in f for f in run(page(hero, '<section class="sec"></section>', CTA))))

    def test_callout_fails(self):
        html = page(HERO, '<section class="sec"><div class="callout">x</div></section>', CTA)
        self.assertTrue(any("callout" in f for f in run(html)))

    def test_nested_sections_ignored(self):
        html = page(HERO, '<section class="sec"><section class="sec"></section></section>', '<section class="sec sec-alt"></section>', '<section class="sec"></section>', CTA)
        self.assertEqual(run(html), [])


if __name__ == "__main__":
    unittest.main()
