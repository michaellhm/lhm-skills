import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import browser
import pilot as p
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
        self.ads.side_effect=[[A,B],[A,B],[SECOND,B]]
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

    def test_exclusive(self):
        with (self.path/'lock').open('a') as lock,patch('sys.argv',['pilot','tick']):
            p.fcntl.flock(lock,p.fcntl.LOCK_EX)
            p.main()
            self.live.assert_not_called()


if __name__=='__main__':
    unittest.main()
