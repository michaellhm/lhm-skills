import importlib.util
from pathlib import Path
from datetime import datetime, timezone

spec = importlib.util.spec_from_file_location('ads_learning', Path(__file__).parents[1] / 'scripts/ads_learning.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def history_check(tmp_path):
    home = tmp_path / '20 Clients/Example'
    logs = home / 'project-management/google_ads/2026-11'
    logs.mkdir(parents=True)
    (logs / 'implementation-log-2026-11-20.md').write_text('Google Ads: updated copy; expected lower qualified CPA')
    (logs / 'review-2026-11-19.md').write_text('Google Ads prior results')
    (logs / 'large-2026-11-21.md').write_text('Google Ads\n' + 'x' * 120001)
    (logs / 'old-2026-01-01.md').write_text('Google Ads old history')
    other = tmp_path / '20 Clients/Other'; other.mkdir()
    (other / 'private.md').write_text('Google Ads unrelated')
    (logs / 'linked-2026-11-22.md').symlink_to(other / 'private.md')
    client = {'evidence_prefix': '20 Clients/Example/', 'evidence_files': []}
    result = module.recent_change_evidence(tmp_path, client, datetime(2026,12,4,tzinfo=timezone.utc), max_files=1)
    assert len(result) == 2
    assert result[0]['content'].startswith('Google Ads: updated copy')
    coverage = result[-1]['content']
    assert 'history_limit' in coverage and 'linked_path' in coverage
    assert 'unrelated' not in str(result)
    assert 'old-2026-01' not in str(result)


def scope_check(tmp_path):
    import unittest
    for prefix in ('../Other', '/tmp/Other'):
        with unittest.TestCase().assertRaises(ValueError):
            module.recent_change_evidence(tmp_path, {'evidence_prefix': prefix})

import unittest
import tempfile
class AdsHistoryTests(unittest.TestCase):
    def test_history(self):
        with tempfile.TemporaryDirectory() as directory:
            history_check(Path(directory))
    def test_long_review_retains_change_section(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            logs = root / '20 Clients/Example/project-management'
            logs.mkdir(parents=True)
            (logs / 'google-ads-review-2026-11.md').write_text('Google Ads\n## Background\n' + 'x' * 25000 + '\n## Implementation changes\nRSA changed with CPA hypothesis')
            result = module.recent_change_evidence(root, {'evidence_prefix': '20 Clients/Example'}, datetime(2026,12,4,tzinfo=timezone.utc))
            self.assertIn('RSA changed', result[0]['content'])
            self.assertLess(len(result[0]['content'].encode()), 20000)
            self.assertIn('excerpted_long_record', result[-1]['content'])
    def test_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            scope_check(Path(directory))
if __name__ == '__main__': unittest.main()
