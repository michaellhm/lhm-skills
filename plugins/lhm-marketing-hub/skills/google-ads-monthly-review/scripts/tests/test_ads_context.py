import fcntl
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
def load(name, file):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
context = load('ads_context', 'ads_context.py')
installer = load('install_context', 'install-context-host.py')


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.vault = self.root / 'vault-task-router'
        self.home = self.vault / '20 Clients/Example'
        self.home.mkdir(parents=True)
        self.status = self.root / 'refresh.json'
        self.lock = self.root / 'refresh.lock'
        self.lock.touch()
        self.now = 1796870000
        self.client = {'evidence_prefix': '20 Clients/Example/', 'evidence_files': [
            '20 Clients/Example/client_profile.md', '20 Clients/Example/Current Projects.md',
            '20 Clients/Example/project-management/Google Ads.md']}
        for rel in self.client['evidence_files'] + ['20 Clients/Example/Goals.md', '20 Clients/Example/Example.md']:
            p = self.vault / rel
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_text('# Current shared context')
        self.refresh()
    def refresh(self, **overrides):
        self.status.write_text(json.dumps({'status': 'ready', 'source': 'lhm-knowledge:',
            'cache': str(self.vault), 'completed_at': self.now - 30, **overrides}))
    def pack(self):
        return context.load_refreshed_evidence(self.client, self.vault, self.status, self.lock, now=self.now)
    def test_current_goals_overview_and_closeout_are_included(self):
        p = self.home / 'Task Close-outs/ted-route-123-dm456.md'
        p.parent.mkdir(); p.write_text('# Google Ads implementation\nApplied budget $750')
        os.utime(p, (self.now - 60, self.now - 60))
        pack = self.pack(); paths = [r['path'] for r in pack]
        self.assertIn('20 Clients/Example/Goals.md', paths)
        self.assertIn('20 Clients/Example/Example.md', paths)
        self.assertIn(str(p.relative_to(self.vault)), paths)
        receipt = json.loads(pack[-1]['content'])
        self.assertEqual(receipt['knowledge_root'], str(self.vault))
    def test_stale_failed_future_and_wrong_cache_never_fall_back(self):
        for change in [{'completed_at': self.now - 901}, {'status': 'failed'},
                       {'completed_at': self.now + 1}, {'cache': str(self.root / 'old')}, {'source': 'other:'}]:
            with self.subTest(change=change):
                self.refresh(**change)
                with self.assertRaises(ValueError): self.pack()
    def test_refresh_in_progress_fails_before_reading_context(self):
        with self.lock.open('rb') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            with self.assertRaisesRegex(ValueError, 'in progress'): self.pack()
    def test_unregistered_goals_missing_is_an_explicit_gap(self):
        (self.home / 'Goals.md').unlink()
        pack = self.pack()
        receipt = json.loads(pack[-1]['content'])
        self.assertEqual(receipt['missing_context'], ['20 Clients/Example/Goals.md'])
        self.assertNotIn('20 Clients/Example/Goals.md', receipt['canonical_files'])
    def test_explicitly_registered_missing_record_stops(self):
        (self.home / 'client_profile.md').unlink()
        with self.assertRaisesRegex(ValueError, 'client_profile.md'): self.pack()
    def test_large_canonical_record_matches_ted_bounded_snapshot(self):
        p = self.home / 'client_profile.md'
        p.write_text('# Context\n' + 'x' * 50000 + '\n## Latest decision\nNew budget verified')
        pack = self.pack()
        row = next(r for r in pack if r['path'].endswith('/client_profile.md'))
        self.assertIn('New budget verified', row['content'])
        self.assertIn('Bounded extract', row['content'])
        self.assertLess(len(row['content'].encode()), 32000)
        self.assertIn(row['path'], json.loads(pack[-1]['content'])['excerpted'])
    def test_cross_client_and_linked_inputs_rejected(self):
        self.client['evidence_files'].append('20 Clients/Other/Goals.md')
        with self.assertRaises(ValueError): self.pack()
        self.client['evidence_files'].pop()
        p = self.home / 'Goals.md'; p.unlink(); p.symlink_to(self.home / 'client_profile.md')
        with self.assertRaisesRegex(ValueError, 'Linked'): self.pack()
    def test_latest_closeout_survives_report_file_limit(self):
        p = self.home / 'Task Close-outs/closeout.md'; p.parent.mkdir()
        p.write_text('# Google Ads changes'); os.utime(p, (self.now - 100, self.now - 100))
        for i in range(12):
            r = self.home / ('Task Close-outs/ads-' + str(i) + '.md')
            r.write_text('# Google Ads report'); os.utime(r, (self.now - 500, self.now - 500))
        pack = self.pack()
        self.assertIn(str(p.relative_to(self.vault)), [r['path'] for r in pack])
        coverage = json.loads(next(r['content'] for r in pack if r['path'] == 'host:ads-history-coverage'))
        self.assertTrue(coverage['skipped'])
    def test_long_history_preserves_implementation_and_discloses_excerpt(self):
        p = self.home / 'project-management/google-ads-monthly-review-2026-10.md'
        p.write_text('# Review\n' + 'x' * 21000 + '\n## Applied changes\nBudget implemented')
        os.utime(p, (self.now - 100, self.now - 100))
        row = next(r for r in self.pack() if r['path'] == str(p.relative_to(self.vault)))
        self.assertIn('Budget implemented', row['content'])
        self.assertIn('Bounded excerpt', row['content'])
    def test_large_combined_pack_preserves_service_goals_and_recent_context(self):
        for path in self.home.rglob('*.md'):
            path.write_text('Header' + 'é' * 20000 + 'Latest decision')
        pack = self.pack()
        rows = [r for r in pack if not r['path'].startswith('host:')]
        self.assertEqual(len(rows), 4)
        self.assertLessEqual(sum(len(r['content'].encode()) for r in rows), 120000)
        for row in rows:
            self.assertTrue(row['content'].startswith('Header'))
            self.assertTrue(row['content'].endswith('Latest decision'))
            self.assertIn(row['path'], json.loads(pack[-1]['content'])['excerpted'])
            if row['path'].endswith(('Google Ads.md', 'Goals.md')):
                self.assertGreater(len(row['content'].encode()), 30000)

    def test_internal_account_without_registered_profile_or_goals(self):
        self.client['evidence_files'] = ['20 Clients/Example/Example.md',
                                         '20 Clients/Example/project-management/Google Ads.md']
        for name in ('client_profile.md', 'Goals.md'):
            (self.home/name).unlink()
        receipt = json.loads(self.pack()[-1]['content'])
        self.assertEqual(receipt['missing_context'], ['20 Clients/Example/client_profile.md',
                                                      '20 Clients/Example/Goals.md'])
        self.assertEqual(receipt['canonical_files'], self.client['evidence_files'])

    def test_months_are_distinct_and_separate_from_general_projects(self):
        for period in ['2026-05','2026-06','2026-08','2026-08-20','2026-11','2026-12','2027-01']:
            f = self.home / ('project-management/google-ads-monthly-review-' + period + '.md')
            f.write_text('Google Ads\n' + 'x' * 23000 + '\n## Actions\nHold copy')
        (self.home/'project-management/meeting.md').write_text('Mention Google Ads on first line')
        rows = self.pack()
        paths = [row['path'] for row in rows]
        self.assertFalse(any('meeting.md' in p or 'Current Projects.md' in p for p in paths))
        history = next(json.loads(r['content']) for r in rows if r['path']=='host:ads-history-coverage')
        self.assertEqual(history['prior_review_months'], ['2026-11','2026-08','2026-06'])
        self.assertEqual(len(history['included']), 3)
        self.assertTrue(all('Hold copy' in row['content'] for row in rows if 'monthly-review' in row['path']))

    def test_review_intervals(self):
        from datetime import date
        for key in ('copy','landing_page'):
            self.assertEqual(context.next_due(date(2026,12,1),key),date(2027,3,1))
        for key in ('sitelinks','callouts','snippets'):
            self.assertEqual(context.next_due(date(2027,8,31),key),date(2028,2,29))
        for key in ('competitors','structure'):
            self.assertEqual(context.next_due(date(2026,11,30),key),date(2027,2,28))

    def test_installer_changes_only_ads_branch(self):
        # Simulate the load inside the dispatcher function.
        original = "def route():\n    module = " + repr(installer.PRIOR) + "\n    if True:\n" + installer.LOAD + "\n    else:\n        deliver(VAULT)\n"
        updated = installer.patched_dispatcher(original, Path('/immutable/ads_context.py'))
        self.assertIn('deliver(VAULT)', updated)
        self.assertIn('wait_seconds=20', updated)
        self.assertIn('reject(path,', updated)
        with self.assertRaises(ValueError): installer.patched_dispatcher(updated, Path('/other'))


if __name__ == '__main__': unittest.main()
