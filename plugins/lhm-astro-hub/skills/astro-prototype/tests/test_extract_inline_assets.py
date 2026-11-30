import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


extract = load("extract_inline_assets")
check = load("check_no_inline")

SINGLE_FILE = """<!DOCTYPE html>
<html lang="en-AU">
<head>
<style>
:root { --brand: #3B7D23; }
</style>
<style>
.hero-section { color: var(--brand); }
</style>
<script type="application/ld+json">{"@type": "MedicalClinic"}</script>
</head>
<body>
<section class="hero-section">Hi</section>
<script src="https://example.com/lib.js"></script>
<script>
document.documentElement.classList.add('js');
</script>
<script>
console.log('menu');
</script>
</body>
</html>
"""


def run_cli(page, *extra):
    return subprocess.run([sys.executable, str(SCRIPTS / "extract_inline_assets.py"), str(page), *extra],
                          capture_output=True, text=True)


class ExtractInlineAssetsTest(unittest.TestCase):
    def test_single_file_becomes_check_clean(self):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "index.html"
            page.write_text(SINGLE_FILE, encoding="utf-8")
            res = run_cli(page)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(check.find_inline(d), [])
            html = page.read_text()
            self.assertEqual(html.count('href="./assets/css/style.css"'), 1)
            self.assertEqual(html.count('src="./assets/js/main.js"'), 1)
            self.assertIn("application/ld+json", html)
            self.assertIn("https://example.com/lib.js", html)
            css = (Path(d) / "assets/css/style.css").read_text()
            self.assertLess(css.index("--brand"), css.index(".hero-section"))
            js = (Path(d) / "assets/js/main.js").read_text()
            self.assertLess(js.index("classList"), js.index("menu"))

    def test_style_attribute_reported_not_converted(self):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "index.html"
            page.write_text('<html>\n<body>\n<p style="color:red">Hi</p>\n</body>\n</html>\n')
            res = run_cli(page)
            self.assertEqual(res.returncode, 1)
            self.assertIn("index.html:3: style attribute left", res.stdout)
            self.assertIn('style="color:red"', page.read_text())

    def test_existing_assets_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "index.html"
            page.write_text(SINGLE_FILE)
            css = Path(d) / "assets/css/style.css"
            css.parent.mkdir(parents=True)
            css.write_text(".keep {}\n")
            res = run_cli(page)
            self.assertEqual(res.returncode, 2)
            self.assertEqual(css.read_text(), ".keep {}\n")
            self.assertEqual(page.read_text(), SINGLE_FILE)
            self.assertEqual(run_cli(page, "--force").returncode, 0)

    def test_module_script_stops(self):
        with self.assertRaises(ValueError):
            extract.split('<script type="module">import x from "./x.js"</script>')


if __name__ == "__main__":
    unittest.main()
