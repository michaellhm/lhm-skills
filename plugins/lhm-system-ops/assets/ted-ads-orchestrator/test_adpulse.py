import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import adpulse as ap

ADS = dict(provider='claude', title='Example Google Ads')
CONNECTED = '✔ Connected'
LOGIN = '! Needs authentication'


def cli(status, code=0):
    output = f'{ap.CONNECTOR}:\n  Scope: claude.ai config\n  Status: {status}\n  URL: PRIVATE'
    return subprocess.CompletedProcess([], code, stdout=output)


class Startup(unittest.TestCase):
    def setUp(self):
        for target, name in [('pwd.getpwuid', 'user'), ('subprocess.run', 'run'), ('time.sleep', 'sleep')]:
            p = patch('adpulse.' + target)
            setattr(self, name, p.start())
            self.addCleanup(p.stop)
        self.user.return_value = SimpleNamespace(pw_name='claudeworker')

    def check(self, request, expected, *outputs):
        self.run.side_effect = outputs
        note = ap.launch_note(request)
        self.assertIn('check: ' + expected + '.', note)
        self.assertNotIn('PRIVATE', note)
        self.assertEqual(self.run.call_count, len(outputs))
        self.assertEqual(self.sleep.call_count, len(outputs) - 1)
        for args, kw in self.run.call_args_list:
            self.assertEqual(args[0], ['/home/claudeworker/.local/bin/claude', 'mcp', 'get', ap.CONNECTOR])
            self.assertEqual(kw['cwd'], ap.WORKER_HOME)
            self.assertEqual(kw['stdin'], subprocess.DEVNULL)
            self.assertEqual(kw['stderr'], subprocess.DEVNULL)
            self.assertLessEqual(kw['timeout'], 15)
        return note

    def test_connected(self):
        self.assertIn('google-ads-orchestrator', self.check(ADS, 'connected', cli(CONNECTED)))

    def test_resumed_reconnect(self):
        self.check(dict(ADS, title='Review', description='service=google-ads;', resume_thread_id='same'),
                   'reconnected', cli(LOGIN), cli(CONNECTED))

    def test_timeout_recovers(self):
        self.check(dict(ADS, title='AdPulse sweep'), 'reconnected',
                   subprocess.TimeoutExpired(['private'], 15), cli(CONNECTED))

    def test_consistent_needs_auth_only(self):
        self.check(ADS, 'needs_auth', cli(LOGIN), cli(LOGIN))

    def test_unclear_never_demands_login(self):
        for failure in (cli(LOGIN, 1), OSError('PRIVATE'), cli('Not checked'),
                        cli('Connected\nStatus: ! Needs authentication'), cli('403 Forbidden'),
                        cli('Connected extra'), cli('429'), cli('503'), cli('permission denied')):
            with self.subTest(failure=type(failure).__name__):
                self.run.reset_mock()
                self.sleep.reset_mock()
                self.check(ADS, 'unavailable', failure, cli(LOGIN))

    def test_wrong_worker(self):
        self.user.return_value = SimpleNamespace(pw_name='other')
        self.assertEqual(ap.connector_state(), 'unavailable')
        self.run.assert_not_called()

    def test_unrelated_and_excluded_jobs(self):
        for changes in (dict(title='Website', instruction='check Google Ads'),
                        dict(site_workspace={'repo': 'example'}), dict(execution_target='remote'),
                        dict(provider='codex'), dict(feedback_authority=True),
                        dict(permission_ceiling='registered_prototype_revision')):
            self.assertEqual(ap.launch_note({**ADS, **changes}), '')
        self.run.assert_not_called()

    def test_review_only(self):
        note = self.check(dict(ADS, review_only_retry=True), 'connected', cli(CONNECTED))
        self.assertIn('availability only', note)
        self.assertNotIn('Run the AdPulse preflight', note)
        self.assertNotIn('scoped read', note)

    def test_fresh_check_each_time(self):
        self.run.side_effect = [cli(CONNECTED), cli(LOGIN), cli(LOGIN)]
        self.assertIn('check: connected.', ap.launch_note(ADS))
        self.assertIn('check: needs_auth.', ap.launch_note(ADS))
        self.assertEqual(self.run.call_count, 3)

    def test_wrong_connector_and_scope_cannot_pass(self):
        other = cli(CONNECTED)
        other.stdout = other.stdout.replace(ap.CONNECTOR, 'Other')
        local = cli(CONNECTED)
        local.stdout = local.stdout.replace('claude.ai config', 'local')
        self.check(ADS, 'unavailable', other, local)


if __name__ == '__main__':
    unittest.main()
