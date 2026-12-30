from pathlib import Path
import runpy
import tempfile
import unittest

flagged = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/check_clinic_copy.py'))['flagged']


class ClinicCopy(unittest.TestCase):
    def test_flags_markup_metadata_and_schema(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'archive').mkdir()
            for i, phrase in enumerate((
                '<h2>Get urgent medical help now</h2>',
                '<details>When is it urgent?</details>',
                '<meta name="description" content="Go to an emergency department">',
                '<script type="application/ld+json">{"text":"Call 000"}</script>',
                'Call <b>000</b>', 'Get medical help&nbsp;right away', 'Dial triple zero',
                '<a href="tel:000">Call</a>', 'Seek immediate medical attention',
            )):
                (root / 'archive' / f'{i}.html').write_text(phrase)
            count, hits = flagged(root)
            self.assertEqual((count, len(hits)), (9, 9))

    def test_keeps_normal_clinic_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'index.html').write_text(
                'Call (02) 9890 7111. What prompted the scan? Tell us what your GP advised. '
                'Information is general and is not a substitute for individual assessment.')
            self.assertEqual(flagged(root), (1, []))

    def test_empty_build_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                flagged(Path(folder))
