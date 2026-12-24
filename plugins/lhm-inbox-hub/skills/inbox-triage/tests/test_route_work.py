import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from route_work import plan

TODAY = "2027-01-07"
MAIL = dict(outcome="ivr", owner="michael", state="work", verified=True,
            protected=False, lookup="absent")
TASK = dict(outcome="build", id="1", owner="michael", scheduled=TODAY,
            status="Accepted", verified=True, ready=True, safe_prep=True,
            lookup="absent", receipt="absent")


def run(mail=(), tasks=(), pins=(), **opts):
    data = dict(today=TODAY, identity_checked=True, mail=mail, tasks=tasks,
                task_pins=pins, pins_complete=True, tasks_complete=True,
                days=[dict(date="2027-01-08", capacity=5, booked=3),
                      dict(date="2027-01-11", capacity=5, booked=4)])
    return plan({**data, **opts})


class Routing(unittest.TestCase):
    def test_mail_is_not_a_launch(self):
        a = run([MAIL, MAIL])
        self.assertEqual(a["chats"], [])
        self.assertEqual(a["writes"], [])
        self.assertEqual(len(a["mail"]), 1)
        self.assertEqual(a["mail"][0]["proposed_day"], "2027-01-11")

    def test_priority_and_capacity(self):
        a = run([MAIL, dict(MAIL, outcome="other", deadline="2027-01-11")])
        self.assertEqual(a["mail"][0]["route"], "capacity review")
        self.assertEqual(a["mail"][1]["proposed_day"], "2027-01-11")
        self.assertEqual(run([dict(MAIL, deadline=TODAY)])["mail"][0]["route"], "capacity review")

    def test_delegation_and_holds(self):
        for changes, route in [({"owner":"josephine"}, "handoff proposal"),
                               ({"owner":"aiya", "claimed":True}, "already owned"),
                               ({"lookup":"unknown"}, "review"), ({"protected":True}, "exclude"),
                               ({"state":"closed"}, "review"), ({"state":"waiting"}, "waiting"),
                               ({"state":"urgent"}, "decision"),
                               ({"state":"urgent","impact_verified":True}, "interrupt proposal")]:
            self.assertEqual(run([{**MAIL, **changes}])["mail"][0]["route"], route)
        with self.assertRaises(ValueError):
            run([MAIL, dict(MAIL, owner="jaimee")])

    def test_four_including_manual_and_dedupe(self):
        rows = [dict(TASK, id=str(i), outcome=str(i)) for i in range(5)]
        result = run(tasks=rows + [rows[0]], pins=[dict(thread="manual")])
        self.assertEqual([x["action"] for x in result["chats"]], ["create"]*3+["queue"]*2)

    def test_recheck_and_reuse(self):
        t = dict(TASK, lookup="unique", thread="a", thread_verified=True, idle=True)
        self.assertEqual(run(tasks=[t], pins=[dict(thread="a")])["chats"][0]["pin"], False)
        for changes, action in [({"receipt":"sent"}, "already prepared"), ({"receipt":"unknown"}, "hold"),
                                ({"idle":False}, "hold"), ({"thread_verified":False}, "hold")]:
            self.assertEqual(run(tasks=[{**t,**changes}])["chats"][0]["action"], action)
        for changes in [{"ready":False}, {"status":"On Hold"}, {"scheduled":"2027-01-08"},
                        {"owner":"josephine"}, {"safe_prep":False}]:
            self.assertFalse(run(tasks=[{**t,**changes}])["chats"])
        self.assertEqual(run(tasks=[t], pins_complete=False)["chats"], [{"action":"hold"}])

    def test_retire_only_managed_finished(self):
        p = dict(thread="a", idle=True, keep=False, created_by_schedule=True, finished_verified=True)
        pins = [p, dict(p, thread="b", keep=True), dict(p, thread="c", created_by_schedule=False),
                dict(p, thread="d", finished_verified=False)]
        self.assertEqual(run(pins=pins, tasks=[TASK])["chats"], [{"action":"unpin","thread":"a"}])

    def test_inconsistent_identity_and_conflicting_task(self):
        with self.assertRaises(ValueError):
            run(identity_checked=False)
        with self.assertRaises(ValueError):
            run(tasks=[TASK,dict(TASK,status="Complete")])
