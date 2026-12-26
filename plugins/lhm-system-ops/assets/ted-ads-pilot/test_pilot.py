import contextlib
import io
import json
from pathlib import Path
import tempfile
import time
from install import calendar
import unittest
from unittest.mock import patch
import browser
import pilot as p
from pilot import lifecycle as real_lifecycle
import overlay

C=dict(customer="1234567890",name="Fixture",conversion="81",label="Example form",
       campaign="1",budget=2,cap=3,followup="dm2",until=9999999999)
ID={'customer.id':1234567890,'customer.descriptive_name':'Fixture'}
A={**ID,'conversion_action.id':81,'conversion_action.name':'Example form',
   'conversion_action.type':'UNIVERSAL_ANALYTICS_GOAL','conversion_action.status':'ENABLED',
   'conversion_action.primary_for_goal':True}
B={**ID,'campaign.id':1,'campaign_budget.amount_micros':2,
   'campaign.target_spend.cpc_bid_ceiling_micros':3}
SECOND={**A,'conversion_action.primary_for_goal':False}


class TestPilot(unittest.TestCase):
    def setUp(self):
        ctx=contextlib.ExitStack()
        self.addCleanup(ctx.close)
        self.path=Path(ctx.enter_context(tempfile.TemporaryDirectory()))
        ctx.enter_context(patch.object(p,'STATE',self.path))
        self.life=ctx.enter_context(patch.object(p,'lifecycle'))
        self.ctl=ctx.enter_context(patch.object(p.subprocess,'run'))
        self.live=ctx.enter_context(patch.object(p,'route',return_value=True))
        self.ads=ctx.enter_context(patch.object(p,'ads',return_value=[A,B]))
        self.browser=ctx.enter_context(patch.object(browser,'Session'))
        self.ui=self.browser.return_value.__enter__.return_value
        ctx.enter_context(patch('time.sleep'))
        ctx.enter_context(contextlib.redirect_stdout(io.StringIO()))
        ctx.enter_context(contextlib.redirect_stderr(io.StringIO()))

    def test_wake_without_mutation(self):
        for _ in range(3):
            self.assertEqual('waiting_for_google',p.step(C,{},'tick'))
        self.browser.assert_not_called()

    def test_resume_saved_not_replay(self):
        self.live.return_value=False
        self.assertEqual('resume_original_required',p.step(C,{},'console'))
        self.browser.assert_not_called()

    def test_mismatch(self):
        for k in A:
            with self.assertRaises(p.Guard):
                p.primary(C,[{**A,k:None},B])
        for k in B:
            with self.assertRaises(p.Guard):
                p.primary(C,[A,{**B,k:None}])

    def test_approval(self):
        plan=dict(account=C['customer'],conversion='81',via='hermes_chrome',
                  action='primary_to_secondary',approval='dm2',max_saves=1,require_identity_and_editability=True)
        p.approval(C,plan)
        for name in [*plan,'other']:
            with self.assertRaises(p.Guard):
                p.approval(C,{**plan,name:0})

    def test_already_finished(self):
        self.ads.return_value=[SECOND,B]
        self.assertEqual('secondary_verified',p.step(C,{},'console'))
        self.browser.assert_not_called()

    def test_login(self):
        self.ui.ready.return_value=False
        with self.assertRaisesRegex(p.Guard,'login'):
            p.step(C,{},'console')
        self.ui.prepare.assert_not_called()
        self.ui.save_once.assert_not_called()

    def test_lost_contact_after_commit(self):
        self.ui.save_once.side_effect=TimeoutError
        with self.assertRaises(TimeoutError):
            p.step(C,{},'console')
        s=json.loads((self.path/'state.json').read_text())
        self.assertEqual('uncertain_save_review',p.step(C,s,'console'))
        self.assertEqual(1,self.ui.save_once.call_count)
        with self.assertRaises(FileExistsError):
            p.reserve({})
        self.ads.return_value=[SECOND,B]
        self.assertEqual('secondary_verified',p.step(C,s,'tick'))

    def test_before_save_stop(self):
        self.live.side_effect=[True,p.Guard('discussion_changed')]
        with self.assertRaises(p.Guard):
            p.step(C,{},'console')
        self.ui.save_once.assert_not_called()

    def test_external_change_during_login(self):
        self.ads.side_effect=[[A,B],[SECOND,B]]
        self.assertEqual('secondary_verified',p.step(C,{},'console'))
        self.ui.save_once.assert_not_called()

    def test_stale_panel(self):
        self.ui.confirm.return_value=False
        with self.assertRaises(p.Guard):
            p.step(C,{},'console')
        self.ui.save_once.assert_not_called()

    def test_save_requires_readback(self):
        s={}
        self.assertEqual('uncertain_save_review',p.step(C,s,'console'))
        self.ui.save_once.assert_called_once()
        self.assertNotIn('complete',s)

    def test_save_then_verify(self):
        self.ads.side_effect=[[A,B],[A,B],[A,B],[SECOND,B]]
        s={}
        self.assertEqual('secondary_verified',p.step(C,s,'console'))
        self.assertTrue(s['complete'])
        self.ui.save_once.assert_called_once()
        self.assertEqual('secondary_verified',p.step(C,s,'tick'))
        self.ui.save_once.assert_called_once()

    def test_restart_with_lost_checkpoint(self):
        (self.path/'save.once').write_text("1")
        cfg=self.path/'cfg'
        cfg.write_text(json.dumps(C))
        with patch.object(p,'CONFIG',cfg),patch.object(p,'project'),patch('sys.argv',['pilot','tick']):
            p.main()
        state=json.loads((self.path/'state.json').read_text())
        self.assertEqual('uncertain_save_review',state['phase'])
        self.browser.assert_not_called()

    def test_unrecognised_panel(self):
        self.ui.prepare.return_value=False
        self.assertEqual('browser_review_required',p.step(C,{},'console'))
        self.ui.save_once.assert_not_called()

    def test_recover_transient_failure(self):
        cfg=self.path/'cfg'
        cfg.write_text(json.dumps(C))
        self.ads.side_effect=[TimeoutError,[A,B]]
        with patch.object(p,'CONFIG',cfg),patch.object(p,'project'),patch('sys.argv',['pilot','tick']):
            p.main()
            p.main()
        state=json.loads((self.path/'state.json').read_text())
        self.assertEqual('waiting_for_google',state['phase'])
        self.assertEqual(0,state['failures'])
        self.browser.assert_not_called()

    def test_five_minutes(self):
        self.assertIn('[Timer]',calendar(0,1800).splitlines())
        self.assertIn('00:05,10,15,20,25:00 UTC',calendar(0,1800))
        self.assertIn('00:30:01 UTC',calendar(0,1800))
        self.assertNotIn('00:35:',calendar(0,1800))
        self.assertRaises(ValueError,calendar,100,100)

    def test_close_reasons(self):
        with patch.object(p,'run') as read:
            for status,archived,reason in [('Complete',False,'task_complete'),('Decline',False,'task_decline'),
                                          ('Cancelled',False,'task_cancelled'),('Complete',True,'task_archived'),
                                          ('On Hold',False,'ownership_changed')]:
                read.return_value=[5,status,archived,82491,'date']
                with self.assertRaisesRegex(p.Guard,reason):
                    real_lifecycle({'task':5})

    def test_closed_task_disables_without_ads(self):
        cfg=self.path/'cfg'
        cfg.write_text(json.dumps(C))
        self.life.side_effect=p.Guard('task_complete')
        with patch.object(p,'CONFIG',cfg),patch.object(p,'project'),patch('sys.argv',['pilot','tick']):
            p.main()
            self.ctl.assert_called_once_with(['systemctl','disable','--now',p.TIMER],check=True,timeout=30)
            self.ctl.reset_mock()
            p.main()
            self.life.assert_called_once()
        s=json.loads((self.path/'state.json').read_text())
        self.assertEqual(s['phase'],'task_complete')
        self.assertFalse(s.get('complete'))
        self.ads.assert_not_called()

    def test_secondary_disarms(self):
        s={'phase':'waiting_for_google','full_check_at':int(time.time()),'lease_until':time.time()+500}
        self.ads.return_value=[SECOND,B]
        s['phase']=p.step(C,s,'tick')
        self.assertEqual('secondary_verified',s['phase'])
        with patch.object(p,'project'):
            p.publish(C,s)
        self.ctl.assert_called_once()
        self.live.assert_not_called()
        self.browser.assert_not_called()

    def test_short_check(self):
        s={'phase':'waiting_for_google','full_check_at':int(time.time()),'lease_until':time.time()+500}
        with patch.object(p,'project'):
            self.assertEqual('waiting_for_google',p.step(C,s,'tick'))
            p.publish(C,s)
            self.ctl.assert_not_called()
        self.live.assert_not_called()
        self.life.assert_called_once()
        self.ads.assert_called_once()
        s['full_check_at']-=1801
        p.step(C,s,'tick')
        self.live.assert_called_once()

    def test_disarm_on_projection_error(self):
        with patch.object(p,'project',side_effect=OSError):
            with self.assertRaises(OSError):
                p.publish(C,{'phase':'pilot_expired'})
        self.ctl.assert_called_once()

    def test_clock(self):
        self.assertEqual('pilot_expired',p.step({**C,'until':0},{},'console'))
        self.live.assert_not_called()

    def test_overlay_refuses_drift(self):
        with self.assertRaises(ValueError):
            overlay.patched(b'unknown')

    def test_probe_cannot_save(self):
        self.ui.probe.return_value='waiting_for_google'
        self.assertEqual('waiting_for_google',p.step(C,{},'probe'))
        self.ui.save_once.assert_not_called()

    def test_retry_limit_and_binding(self):
        cfg=self.path/'cfg'
        cfg.write_text(json.dumps(C))
        self.live.side_effect=TimeoutError
        with patch.object(p,'CONFIG',cfg),patch.object(p,'project'),patch('sys.argv',['pilot','tick']):
            for _ in range(5):
                p.main()
            self.assertEqual(3,self.live.call_count)
            cfg.write_text(json.dumps({**C,'task':8}))
            with self.assertRaisesRegex(p.Guard,'binding_changed'):
                p.main()


    def test_waiting_can_stop_on_task_close(self):
        self.life.side_effect=[None, p.Guard('task_complete')]
        self.ui.ready.side_effect=lambda heartbeat:heartbeat()
        with self.assertRaisesRegex(p.Guard,'task_complete'):
            p.step(C,{},'console')
        self.ui.prepare.assert_not_called()
        self.ui.save_once.assert_not_called()

    def test_waiting_external_success_stops_before_prepare(self):
        self.live.return_value=int(time.time())+4000
        self.ads.side_effect=[[A,B],[SECOND,B]]
        self.ui.ready.side_effect=lambda heartbeat:heartbeat()
        state={}
        self.assertEqual('secondary_verified',p.step(C,state,'console'))
        self.assertTrue(state['complete'])
        self.ui.prepare.assert_not_called()
        self.ui.save_once.assert_not_called()

    def test_waiting_checks_do_not_open_editor(self):
        self.live.return_value=int(time.time())+4000
        def cancel(heartbeat):
            heartbeat()
            heartbeat()
            return False
        self.ui.ready.side_effect=cancel
        with patch.object(p,'project') as project,self.assertRaisesRegex(p.Guard,'login'):
            p.step(C,{},'console')
        self.assertEqual(2,project.call_count)
        self.assertEqual(3,self.ads.call_count)
        self.live.assert_called_once()
        self.ui.prepare.assert_not_called()

    def test_before_save_rechecks_after_preparing(self):
        self.live.side_effect=[True,True,p.Guard('discussion_changed')]
        with self.assertRaisesRegex(p.Guard,'discussion_changed'):
            p.step(C,{},'console')
        self.ui.prepare.assert_called_once()
        self.ui.save_once.assert_not_called()

    def test_probe_uses_generic_profile(self):
        p.step(C,{},'probe')
        self.browser.assert_called_once_with(C,attended=False)

    def test_exclusive(self):
        with (self.path/'lock').open('a') as lock,patch('sys.argv',['pilot','tick']):
            p.fcntl.flock(lock,p.fcntl.LOCK_EX)
            p.main()
            self.live.assert_not_called()


if __name__=='__main__':
    unittest.main()
