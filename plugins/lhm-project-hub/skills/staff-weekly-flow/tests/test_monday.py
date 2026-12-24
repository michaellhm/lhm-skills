import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from monday import preview


class MondayTest(unittest.TestCase):
    def setUp(self):
        self.t = dict(id="42", owner="9", board="personal", section="1", nested=False,
                      access_checked=True, status="New", url="https://app.basicops.com/123?l=_42")
        self.c = dict(outcome="review", task="42", ready=True, accepted=False,
                      day="2027-01-11", destination="2")
        self.old = dict(id="C01", tasks=["41"], accepted=True)
        self.data = dict(person="9", verified_person="9", workspace="123", week="2027-W02",
                         inbox="1", weekly_sections=["2"], tasks=[self.t],
                         last_confirmed=dict(week="2026-W52", person="9", rows=[self.old]),
                         choices=[self.c], day_limits={"2027-01-11": 1})

    def route(self):
        return preview(self.data)["placements"][0]["route"]

    def test_candidate_does_not_authorise_a_move(self):
        self.assertEqual(self.route(), "candidate only")
        self.c["accepted"] = True
        self.assertEqual(self.route(), "preview move")
        self.assertEqual(preview(self.data)["writes"], [])
        self.t["section"] = "2"
        self.assertEqual(self.route(), "already weekly")

    def test_shared_and_nested_stay_in_place(self):
        self.c["accepted"] = True
        for board, nested in (("web", False), ("onboarding", False), ("personal", True)):
            self.t.update(board=board, nested=nested)
            self.assertEqual(self.route(), "link in place")

    def test_mismatched_destination(self):
        self.c.update(accepted=True, destination="999")
        self.assertEqual(self.route(), "confirm section")

    def test_no_cross_person_or_cross_workspace(self):
        for update in (dict(owner="8"), dict(access_checked=False),
                       dict(url="https://app.basicops.com/456?l=_42")):
            self.data["tasks"] = [dict(self.t, **update)]
            with self.assertRaises(ValueError):
                preview(self.data)

    def test_no_missing_as_zero(self):
        self.assertEqual(preview(self.data)["results"][0]["status"], "missing evidence")
        self.data["last_confirmed"] = None
        self.assertIsNone(preview(self.data)["confirmed"])

    def test_count_once_and_distinguish_proof(self):
        closed = dict(self.t, id="41", status="Complete", url="https://app.basicops.com/123?l=_41")
        self.data["tasks"].extend([closed, closed])
        self.data["last_confirmed"]["rows"].extend([self.old, dict(self.old,id="C02")])
        self.old.update(finish_verified=True, proof="proof-1")
        r=preview(self.data)
        self.assertEqual((r["confirmed"], r["unique_tasks_marked_complete"], r["verified_outcomes"]), (2,1,1))

    def test_partial(self):
        self.old["tasks"].append("42")
        self.data["tasks"].append(dict(self.t, id="41", status="Complete", url="https://app.basicops.com/123?l=_41"))
        self.assertEqual(preview(self.data)["results"][0]["status"], "partial")

    def test_no_accidental_repeat_or_conflict(self):
        self.data["choices"].append(self.c)
        self.assertEqual(preview(self.data)["proposed"], 1)
        self.data["choices"].append(dict(self.c, day="2027-01-12"))
        with self.assertRaises(ValueError):
            preview(self.data)

    def test_holds_and_weekends(self):
        for day, status in (("2027-01-16","New"),("2027-01-04","New"),
                            ("2027-01-11","Complete"),("2027-01-11","On Hold")):
            self.c["day"], self.t["status"] = day, status
            with self.assertRaises(ValueError):
                preview(self.data)

    def test_overflow_and_help(self):
        self.data["day_limits"]["2027-01-11"]=0
        self.c["help"]=True
        r=preview(self.data)
        self.assertEqual(r["capacity_review"], ["2027-01-11"])
        self.assertEqual(r["help_requested"], ["42"])
