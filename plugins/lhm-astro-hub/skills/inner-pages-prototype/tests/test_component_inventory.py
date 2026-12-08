import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "component_inventory.py"

HOME = """<html><head><style>
.btn{x:1}.offer-card{x:1}.cond{x:1}.cond-grid{x:1}.prob{x:1}details{x:1}summary{x:1}footer{x:1}
</style></head><body><a class="btn">b</a><div class="offer-card"></div></body></html>"""


def run(brand=None):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "index.html").write_text(HOME)
        args = [sys.executable, str(SCRIPT), "--homepage", str(d / "index.html")]
        if brand is not None:
            (d / "Brand.md").write_text(brand)
            args += ["--brand", str(d / "Brand.md")]
        return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def row(out, name):
    return next(l for l in out.splitlines() if l.startswith(f"| {name} |"))


class InventoryTests(unittest.TestCase):
    def test_without_brand_reuses_homepage_and_flags_missing_brand(self):
        out = run()
        self.assertIn("Brand.md: **not found**", out)
        self.assertIn("| reuse |", row(out, "Offer card"))
        self.assertIn("| new |", row(out, "Contact form"))

    def test_brand_documented_component_is_reuse(self):
        out = run("---\ntype: brand\n---\n# Brand\n\n## Components\n\n- Offer card: `.offer-card`\n- Buttons `.btn`\n")
        self.assertIn("| yes | yes | reuse |", row(out, "Offer card"))

    def test_undocumented_homepage_component_is_reuse_plus_doc(self):
        out = run("---\ntype: brand\n---\n# Brand\n\n## Components\n\n- Buttons `.btn`\n")
        self.assertIn("reuse+doc", row(out, "Condition cards"))

    def test_brand_gaps_reported(self):
        out = run("# Brand\n\n## Colours\n\n> gap: not yet captured\n\n## Components\n\n> gap: not yet captured\n")
        self.assertIn("gaps in: Colours, Components", out)

    def test_drift_reported(self):
        out = run("# Brand\n\n## Components\n\n- Hero `.hero-banner`\n- Buttons `.btn`\n")
        self.assertIn("`hero-banner`", out.split("## Drift")[1])

    def test_element_selectors_detected(self):
        out = run()
        self.assertIn("| yes |", row(out, "FAQ accordion"))


if __name__ == "__main__":
    unittest.main()
