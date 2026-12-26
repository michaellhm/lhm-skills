from pathlib import Path
import io
import json
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

import browser
import desktop_session as d
import profile_upgrade as upgrade
from test_pilot import C


class TestSession(unittest.TestCase):
    def test_profile_installer_modes(self):
        with patch.object(upgrade,'migrate') as migrate:
            upgrade.host.dispatch(['enable-ads-profile'])
            migrate.assert_called_once_with(False)
            upgrade.host.dispatch(['rollback-ads-profile'])
            migrate.assert_called_with(True)
            with self.assertRaises(SystemExit):
                upgrade.host.dispatch(['enable-ads-profile','another-profile'])

    def test_runtime(self):
        for persistent in (True,False):
            self.assertIn('RuntimeMaxSec=3600',d.command(persistent))
        self.assertIn(b'RuntimeMaxSec=3600',upgrade.OVERRIDE)
        self.assertIn(b'flock -n',upgrade.OVERRIDE)
        changes=upgrade.changes({upgrade.GENERIC:b"'--isolated','--idle-timeout','300000'",
            upgrade.NOTES:b'Five minute idle browser timeout, thirty minute service limit.'})
        self.assertIn(b"'--isolated','--idle-timeout','3600000'",changes[upgrade.GENERIC])

    def test_persistent_access_only_when_enrolled(self):
        with tempfile.TemporaryDirectory() as root,patch.object(d,'HERE',Path(root)):
            self.assertFalse(d.enrolled(C))
            marker=Path(root)/'before'/'ads-profile.binding'
            marker.parent.mkdir()
            marker.write_text('unrelated')
            marker.chmod(0o600)
            with self.assertRaises(ValueError):
                d.enrolled(C)
        with patch.object(d,'enrolled',return_value=True) as enrolled:
            self.assertFalse(browser.Session(C).persistent)
            enrolled.assert_not_called()
            self.assertTrue(browser.Session(C,attended=True).persistent)
            enrolled.assert_called_once_with(C)

    def test_transient_unit_uses_numeric_prefixes(self):
        import ipaddress
        service=d.command(True)
        rule,=[arg for arg in service if arg.startswith('IPAddressDeny=')]
        ranges={str(ipaddress.ip_network(v)) for v in rule.split('=',1)[1].split()}
        self.assertEqual(ranges,{'127.0.0.0/8','::1/128','169.254.0.0/16','fe80::/64',
                                 '10.0.0.0/8','172.16.0.0/12','192.168.0.0/16',
                                 '100.64.0.0/10','fc00::/7'})
        self.assertIn('IPAddressAllow=127.0.0.53/32',service)

    def test_only_unsupported_flag_filtered(self):
        opts=json.loads((d.HERE/'playwright.json').read_text())
        self.assertEqual(opts,{'browser':{'launchOptions':{
            'ignoreDefaultArgs':['--disable-blink-features=AutomationControlled']}}})

    def test_memory_limits_apply_only_to_private_chrome(self):
        for arg in ('MemoryHigh=1408M','MemoryMax=1664M'):
            self.assertIn(arg,d.command(True))
            self.assertIn(arg,d.command(True,True))
            self.assertNotIn(arg,d.command(False))

    def test_private_service(self):
        ads=d.command(True)
        self.assertIn('StateDirectory='+d.PROFILE,ads)
        self.assertIn('StateDirectoryMode=0700',ads)
        self.assertIn('DynamicUser=yes',ads)
        self.assertIn(d.LOCK,ads)
        self.assertNotIn('agent.sock',' '.join(ads))
        self.assertNotIn('claudeworker',' '.join(ads))
        for cmd in (d.command(False),d.command(True,True)):
            self.assertNotIn('StateDirectory=', ' '.join(cmd))
        self.assertIn('IPAddressDeny=any',d.command(True,True))

    def test_policy(self):
        policy=json.loads((d.HERE/'chrome-policy'/'ted.json').read_text())
        self.assertEqual(['*'],policy['URLBlocklist'])
        self.assertCountEqual(['https://.ads.google.com','https://.accounts.google.com',
                               'https://.accounts.google.com.au:443/accounts/SetSID'],
                              policy['URLAllowlist'])
        self.assertFalse(policy['PasswordManagerEnabled'])
        self.assertTrue(policy['SyncDisabled'])
        self.assertEqual(0,policy['BrowserSignin'])

    def ready(self,text,limit=3600):
        s=browser.Session(C)
        s.proc=Mock()
        s.proc.poll.return_value=None
        s.act=Mock(return_value='ready')
        s.deadline=time.monotonic()+limit
        with patch.object(browser.sys,'stdin',io.StringIO(text)),patch('builtins.print'), \
                patch.object(browser.select,'select',return_value=([1],[],[])):
            ok=s.ready(Mock())
        return ok,s.act

    def test_status_and_cancel_are_read_only(self):
        for text in ('cancel\n','','  \n'):
            ok,act=self.ready(text)
            self.assertFalse(ok)
            act.assert_not_called()
        ok,act=self.ready('check\ncancel\n')
        self.assertFalse(ok)
        act.assert_called_once_with('ready')
        ok,act=self.ready('\n')
        self.assertTrue(ok)
        act.assert_called_once_with('ready')

    def test_expired_input_never_releases(self):
        ok,act=self.ready('\n',-1)
        self.assertFalse(ok)
        act.assert_not_called()

    def test_five_minute_counter(self):
        s=browser.Session(C)
        s.deadline=3600
        s.proc=Mock()
        s.proc.poll.return_value=None
        heartbeat=Mock()
        with patch.object(browser.sys,'stdin',io.StringIO('cancel\n')),patch('builtins.print'), \
                patch.object(browser.time,'monotonic',side_effect=[0,0,300,301,302]), \
                patch.object(browser.select,'select',side_effect=[([],[],[]),([1],[],[])]) as wait:
            self.assertFalse(s.ready(heartbeat))
            heartbeat.assert_called_once()
            self.assertEqual(300,wait.call_args_list[0].args[-1])

    def test_attended_inspect_is_read_only(self):
        with patch.object(d,'enrolled',return_value=True):
            s=browser.Session(C,attended=True)
        s.proc=Mock()
        s.proc.poll.return_value=None
        s.deadline=time.monotonic()+3600
        s.act=Mock(return_value='primary_ready')
        with patch.object(browser.select,'select',return_value=([1],[],[])),patch('builtins.print'):
            for command in ('inspect\ncancel\n','prepare 82\n','save 81\n'):
                with patch.object(browser.sys,'stdin',io.StringIO(command)):
                    self.assertFalse(s.ready(Mock()))
                    self.assertFalse(s.settings)
            s.act.assert_called_once_with('attended_inspect')
            with patch.object(browser.sys,'stdin',io.StringIO('prepare 81\n')):
                self.assertTrue(s.ready(Mock()))
                self.assertTrue(s.settings)
                self.assertFalse(s.confirm())
                with self.assertRaises(RuntimeError):
                    s.save_once()

    def test_separate_review_is_required(self):
        for line in ('','\n','cancel\n','save 81\n','save 81 other\n','save 81 abc123\n'):
            with patch.object(d,'enrolled',return_value=True):
                s=browser.Session(C,attended=True)
            s.settings=True
            s.deadline=time.monotonic()+3600
            s.act=Mock(side_effect=lambda step: {'attended_select':'selected',
                'attended_save':'submitted','attended_confirm':'confirmed'}[step])
            with patch.object(browser.sys,'stdin',io.StringIO(line)),patch('builtins.print'), \
                    patch('secrets.token_hex',return_value='abc123'),patch.object(browser.time,'sleep'), \
                    patch.object(browser.select,'select',return_value=([1],[],[])):
                ok=line=='save 81 abc123\n'
                self.assertEqual(s.prepare(),ok)
                self.assertEqual(s.confirm(),ok)
                if ok:
                    s.save_once()
                    s.act.assert_called_with('attended_save')
                with self.assertRaises(RuntimeError):
                    s.save_once()

    def test_review_timeout(self):
        s=browser.Session(C)
        s.persistent=s.settings=True
        s.deadline=time.monotonic()+3600
        s.act=Mock(side_effect=['selected','confirmed'])
        with patch.object(browser.time,'sleep'),patch('builtins.print'), \
                patch.object(browser.select,'select',return_value=([],[],[])):
            self.assertFalse(s.prepare())
            self.assertFalse(s.confirm())
            with self.assertRaises(RuntimeError):
                s.save_once()
