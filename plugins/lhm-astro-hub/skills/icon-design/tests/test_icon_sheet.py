import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('icon_sheet', Path(__file__).parents[1] / 'scripts/icon_sheet.py')
sheet = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sheet)


class IconSheetTest(unittest.TestCase):
    def test_all_bundled_assets_render_with_notices(self):
        result = sheet.render(None, '#003899', '#EBF3FA')
        self.assertEqual(result.count('<article>'), 29)
        self.assertEqual(result.count('<svg '), 87)
        self.assertIn('Creative Commons Legal Code', result)
        self.assertIn('ISC License', result)
        self.assertIn('Font Awesome Free', result)
        self.assertIn('Copyright (c) 2023 Phosphor Icons', result)
        self.assertNotIn('src="http', result)

    def test_selected_set_and_unknown_ids(self):
        result = sheet.render(['phosphor-bold-desktop'], '#003899', '#EBF3FA')
        self.assertEqual(result.count('<article>'), 1)
        with self.assertRaises(ValueError):
            sheet.render(['not-an-icon'], '#003899', '#EBF3FA')

    def test_active_or_external_svg_rejected(self):
        unsafe = [
            '<svg viewBox="0 0 24 24"><script>alert(1)</script></svg>',
            '<svg viewBox="0 0 24 24" onload="alert(1)"/>',
            '<svg viewBox="0 0 24 24"><image href="https://example.com/a"/></svg>',
            '<svg viewBox="0 0 24 24"><path fill="url(https://example.com/a)"/></svg>',
            '<!DOCTYPE svg><svg viewBox="0 0 24 24"/>',
        ]
        for source in unsafe:
            with self.subTest(source=source), self.assertRaises(ValueError):
                sheet.validate_svg(source.encode())

    def test_asset_path_stays_local(self):
        with self.assertRaises(ValueError):
            sheet.local_file('../../outside.svg')

    def test_id_references_are_unique_and_recoloured(self):
        root = sheet.validate_svg(b'<svg viewBox="0 0 24 24"><defs><clipPath id="a"><rect width="10" height="10"/></clipPath></defs><path fill="black" clip-path="url(#a)" d="M0 0h5v5z"/></svg>')
        result = sheet.svg_for_sheet(root, 'sample-')
        self.assertIn('id="sample-a"', result)
        self.assertIn('url(#sample-a)', result)
        self.assertIn('fill="currentColor"', result)


if __name__ == '__main__':
    unittest.main()
