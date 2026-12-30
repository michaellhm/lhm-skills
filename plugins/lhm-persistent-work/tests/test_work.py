"""Private, synthetic end-to-end flows. No live provider or scheduler calls."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import review_queue
import work

DAY = "2027-03-08"
OWNER = "planned"
BOSS = "workshop"
WEB = dict(
    task="site",
    client="example",
    route="web-delivery",
    intent="prepare",
    outcome="Private site",
    pages=["/", "/team/"],
)
ADS = dict(
    task="ads",
    client="example",
    route="google-ads",
    intent="implement",
    customer="1234567890",
    outcome="Pause a group",
    required={"GA-01": "live", "audit": "check"},
)
PLAN = dict(
    task="plan", client="example", route="strategy", intent="prepare", outcome="Options"
)


class Flow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def call(self, cmd, who=OWNER, **event):
        if cmd not in ("init", "status"):
            event.setdefault("token", self.status["token"])
        self.status = work.transact(self.root, DAY, who, cmd, event)
        return self.status

    def start(self, *jobs):
        self.assertEqual(
            self.call("init", workshop=BOSS, selection="decision", jobs=jobs)["action"],
            "paused",
        )
        self.call("resume", ref="operator-start")

    def record(self, op, **kw):
        return self.call("record", task=self.status["task"], op=op, **kw)

    def dispatch(self):
        for op in ("brief", "reservation", "ted", "session", "context"):
            self.record(op, ref=op + "-ref")

    def step(self, key, **kw):
        self.record("result", step=key, proof=key + "-proof", **kw)

    def finish(self):
        self.record("gaps", gaps=[])
        handback = {k: k + "-reference" for k in work.HANDOFF}
        if self.status["route"] == "web-delivery":
            handback["revision"] = "rollout-proof"
        self.record("handback", **handback)
        self.assertEqual(self.status["action"], "await_workshop")

    def release(self):
        self.call(
            "release", BOSS, through=self.status["through"], inspection="workshop-check"
        )

    def web(self):
        self.dispatch()
        self.step("brain")
        self.step("brain_qa", brain="brain-proof")
        self.step(
            "rollout", brain="brain-proof", pages={p: "page" + p for p in WEB["pages"]}
        )
        for label in ("desktop", "mobile"):
            self.step(
                label, build="rollout-proof", pages={p: label + p for p in WEB["pages"]}
            )

    def receipt(self):
        change = dict(
            operation="pause_ad_group", target="321", before="ENABLED", after="PAUSED"
        )
        scope = dict(
            parent_id="ads",
            customer_id=ADS["customer"],
            campaign_id="100",
            action_id="GA-01",
            channel="adpulse",
            session="session-ref",
            approval_ref="decision",
            change=change,
        )
        resource = "customers/1234567890/adGroups/321"
        readback = dict(
            source="google_ads_gaql",
            ref="independent-read",
            resource=resource,
            campaign_id="100",
            change=change,
            protected_unchanged=True,
            at="2027-03-08T09:02:00+11:00",
        )
        return dict(
            scope=scope,
            channel="adpulse",
            resource=resource,
            write_ref="write",
            submitted_at="2027-03-08T09:01:00+11:00",
            status="accepted",
            qa="pass",
            qa_ref="qa",
            readback=readback,
        )

    def test_only_checked_build_reaches_workshop(self):
        self.start(WEB, PLAN)
        self.web()
        self.record("gaps", gaps=[])
        with self.assertRaisesRegex(ValueError, "tested build"):
            self.record("handback", **{k: k + "-ref" for k in work.HANDOFF})
        self.finish()
        stale = self.status["token"]
        self.call(
            "record",
            task="site",
            op="rework",
            step="mobile",
            reason="missing check",
            correction="inspection-ref",
        )
        self.assertEqual(self.status["ready"], ["mobile"])
        with self.assertRaises(ValueError):
            self.call("release", BOSS, through="site", inspection="stale", token=stale)
        self.step(
            "mobile",
            build="rollout-proof",
            pages={p: "updated" + p for p in WEB["pages"]},
        )
        self.finish()
        self.release()
        self.assertEqual(self.status["task"], "plan")

    def test_full_day(self):
        self.start(WEB, ADS, PLAN)
        self.web()
        self.finish()
        self.assertEqual(self.status["complete"], 1)
        self.release()
        self.dispatch()
        self.step("diagnosis")
        self.step("action_register")
        self.record("hold", step="GA-01", reason="authority missing")
        self.assertEqual(self.status["ready"], ["audit"])
        self.step("audit")
        self.assertEqual(self.status["action"], "blocked")
        self.record("unhold", step="GA-01", resolution="verified authority")
        receipt = self.receipt()
        self.record("bind", step="GA-01", scope=receipt["scope"])
        self.assertEqual(self.status["action"], "await_workshop")
        self.release()
        self.step("GA-01", receipt=receipt)
        self.finish()
        self.release()
        self.dispatch()
        for key in ("sources", "options", "decision"):
            self.step(key)
        self.finish()
        self.release()
        self.assertEqual(
            (self.status["complete"], self.status["action"]), (3, "closed")
        )
        self.assertEqual(self.call("status", BOSS)["action"], "closed")
        with self.assertRaises(ValueError):
            self.call("release", BOSS, through="plan", inspection="replayed")

    def test_stale_tokens_threads_pause_and_restart(self):
        self.start(PLAN)
        token = self.status["token"]
        self.record("brief", ref="scope")
        with self.assertRaises(ValueError):
            self.call("pause", token=token, ref="stale")
        with self.assertRaises(ValueError):
            self.call("status", "unrelated")
        self.record("reservation", ref="once")
        self.assertEqual(self.call("status")["action"], "reconcile_ted")
        with self.assertRaises(ValueError):
            self.record("reservation", ref="again")
        self.call("pause", ref="stop")
        with self.assertRaises(ValueError):
            self.record("ted", ref="claim")
        with self.assertRaises(ValueError):
            self.call("resume", BOSS, ref="workshop")
        self.assertEqual(self.call("resume", ref="yes")["action"], "reconcile_ted")
        with self.assertRaises(ValueError):
            self.start(PLAN)
        with self.assertRaises(OSError):
            work.transact(self.root, "2027-03-09", OWNER, "status", {})

    def test_scope_and_review(self):
        for jobs in (
            (WEB, WEB),
            (dict(ADS, intent="review"),),
            (dict(ADS, required={}),),
            (dict(WEB, pages=[]),),
            (dict(PLAN, required={"deploy": "live"}),),
        ):
            with self.assertRaises(ValueError):
                self.start(*jobs)
        self.start(dict(ADS, required={}, intent="review"))
        self.dispatch()
        self.step("diagnosis")
        self.step("action_register")
        self.record("gaps", gaps=["unverified evidence"])
        with self.assertRaises(ValueError):
            self.record("handback")
        self.finish()
        with self.assertRaises(ValueError):
            self.call("release", OWNER, through="ads", inspection="self")
        self.release()
        self.assertEqual(self.status["action"], "closed")

    def test_bad_binding_is_rejected_before_persistence(self):
        self.start(ADS)
        self.dispatch()
        self.step("diagnosis")
        self.step("action_register")
        scope = self.receipt()["scope"]
        for bad in (
            dict(scope, change={}),
            dict(scope, change=dict(scope["change"], target="")),
            dict(scope, channel="untrusted"),
            dict(scope, change=dict(scope["change"], after="ENABLED")),
        ):
            with self.assertRaises(ValueError):
                self.record("bind", step="GA-01", scope=bad)
        self.record("bind", step="GA-01", scope=scope)

    def test_order_and_viewports(self):
        self.start(WEB)
        self.dispatch()
        with self.assertRaises(ValueError):
            self.step("rollout")
        self.step("brain")
        with self.assertRaises(ValueError):
            self.step("brain_qa", brain="stale")
        self.step("brain_qa", brain="brain-proof")
        with self.assertRaises(ValueError):
            self.step("rollout", brain="brain-proof", pages={"/": "only"})
        pages = {p: "desktop" + p for p in WEB["pages"]}
        self.step("rollout", brain="brain-proof", pages=pages)
        with self.assertRaises(ValueError):
            self.step("mobile", build="stale", pages=pages)
        with self.assertRaises(ValueError):
            self.step(
                "desktop",
                build="rollout-proof",
                pages={p: "same" for p in WEB["pages"]},
            )
        self.step("desktop", build="rollout-proof", pages=pages)
        with self.assertRaises(ValueError):
            self.step(
                "mobile",
                build="rollout-proof",
                pages=dict(zip(WEB["pages"], reversed(list(pages.values())))),
            )
        with self.assertRaises(ValueError):
            self.step("mobile", build="rollout-proof", pages=pages)
        self.record("rework", step="brain", reason="feedback")
        self.assertEqual(self.status["ready"], ["brain"])
        self.assertEqual(len(self.status["remaining"]), 5)

    def test_ads_needs_real_receipt_shape(self):
        self.start(ADS)
        self.dispatch()
        self.step("diagnosis")
        self.step("action_register")
        good = self.receipt()
        with self.assertRaises(ValueError):
            self.record(
                "bind", step="GA-01", scope=dict(good["scope"], session="other")
            )
        self.record("bind", step="GA-01", scope=good["scope"])
        for bad in (
            dict(good, qa="fail"),
            dict(good, status="queued"),
            dict(good, readback=dict(good["readback"], protected_unchanged=False)),
            dict(good, readback=dict(good["readback"], source="worker")),
        ):
            with self.assertRaises(ValueError):
                self.step("GA-01", receipt=bad)
        self.step("GA-01", receipt=good)
        with self.assertRaises(ValueError):
            self.record("rework", step="GA-01", reason="replay")

    def test_review_does_not_occupy_the_slot(self):
        q = [
            dict(task="web", state="awaiting_review"),
            dict(task="next", state="ready", authorised=True, fresh=True),
        ]
        self.assertEqual(review_queue.next_item(q)["task"], "next")
        q[0]["state"] = "uncertain"
        self.assertEqual(review_queue.next_item(q)["action"], "reconcile_existing")

    def test_targeted_correction_and_reuse(self):
        self.start(WEB)
        self.web()
        self.record("rework", step="mobile", reason="overflow")
        self.assertEqual(self.status["ready"], ["mobile"])
        self.step(
            "mobile", build="rollout-proof", pages={p: "new" + p for p in WEB["pages"]}
        )
        self.finish()
        with self.assertRaises(ValueError):
            self.call("release", BOSS, through="other", inspection="wrong")
        self.release()
        self.assertEqual(self.status["action"], "closed")


    def relay(self, who=BOSS, **kw):
        from unittest.mock import patch
        from datetime import datetime
        args = dict(task="ads", session="session-ref", kind="approval", target=OWNER,
                    source_turn="decision", permission_turn="routing", idle=True,
                    steps=["GA-01"], token=self.status["token"],
                    start=DAY+"T09:00:00+11:00", end=DAY+"T16:55:00+11:00")
        args.update(kw)
        with patch.object(work, "datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime.fromisoformat(DAY+"T12:30:00+11:00")
            return work.transact(self.root, DAY, who, "wake", args)

    def test_stop_after_final_release_only(self):
        self.start(WEB)
        self.web()
        self.finish()
        self.assertNotIn("monitor", self.status)
        self.release()
        self.assertEqual(self.status["action"], "closed")
        self.assertEqual(self.status["monitor"], "stop")
        self.assertEqual(self.call("status", BOSS)["retired"], "site")
        self.assertIsNone(self.status["task"])

    def test_wake_only_released_successor_once(self):
        self.start(WEB, PLAN, ADS)
        self.web()
        self.finish()
        advance = dict(kind="advance", steps=["prepare"], selection="decision",
                       task="plan", session=None, through="site")
        with self.assertRaises(ValueError):
            self.relay(**advance)
        self.release()
        self.assertEqual(self.status["monitor"], "follow_next")
        advance.update(release_digest=self.status["release_digest"])
        for wrong in (dict(through="ads"), dict(task="ads"), dict(session="session-ref"),
                      dict(steps=["work"]), dict(selection="other"), dict(release_digest="old")):
            with self.assertRaises(ValueError):
                self.relay(**dict(advance, **wrong))
        self.call("pause", ref="owner-stop")
        with self.assertRaises(ValueError):
            self.relay(**advance)
        self.call("resume", ref="owner-resume")
        notice = self.relay(**advance)
        self.assertEqual(notice["action"], "notify_owner_once")
        self.assertNotIn("session", notice)
        self.assertEqual(self.relay(**advance, source_turn="later")["action"], "reconcile")
        self.record("brief", ref="plan-only")
        with self.assertRaises(ValueError):
            self.relay(**advance)

    def test_approval_after_ended_turn(self):
        self.start(ADS)
        self.dispatch()
        self.record("hold", step="GA-01", reason="operator")
        original = self.status
        notice = self.relay()
        self.assertEqual(notice["action"], "notify_owner_once")
        self.assertEqual(self.relay()["action"], "reconcile")
        self.assertEqual(self.call("status"), original)
        self.record("unhold", step="GA-01", resolution="verified by owner")
        event = dict(key=notice["key"], turn="resumed", target=OWNER)
        self.assertEqual(work.transact(self.root, DAY, BOSS, "ack-wake", event)["action"],
                         "delivered")
        with self.assertRaises(ValueError):
            work.transact(self.root, DAY, BOSS, "ack-wake", dict(event, turn="retry"))
        with self.assertRaises(ValueError):
            self.relay()

    def test_no_unsafe_wake(self):
        self.start(ADS)
        self.dispatch()
        self.record("hold", step="GA-01", reason="operator")
        for change in (dict(who=OWNER), dict(task="other"), dict(target=BOSS),
                       dict(session="other"), dict(token="old"), dict(steps=["audit"]),
                       dict(steps=[]), dict(idle=False), dict(permission_turn=""),
                       dict(end=DAY+"T12:30:00+11:00"), dict(kind="handback", steps=["handback"])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.relay(**change)
        self.call("pause", ref="stop")
        with self.assertRaises(ValueError):
            self.relay()
        self.assertFalse(list(self.root.glob("*.wake-*")))

    def test_handback_does_not_replay_work(self):
        self.start(WEB)
        self.web()
        args = dict(task="site", kind="handback", steps=["handback"])
        self.assertEqual(self.relay(**args)["action"], "notify_owner_once")
        self.record("gaps", gaps=[])
        self.assertEqual(self.relay(**args)["action"], "reconcile")
        self.finish()
        with self.assertRaises(ValueError):
            self.relay(**args)
        self.release()
        with self.assertRaises(ValueError):
            self.relay(**args)


if __name__ == "__main__":
    unittest.main()
