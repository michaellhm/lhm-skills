import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from followups import plan

TODAY = date(2026, 12, 23)
ROW = dict(key="site:approval", threads=["a", "b"], tasks=["task"],
           verified=True, protected=False, state="waiting", sent="2026-12-18",
           waiting_for="client approval", reminders=0)


class FollowUps(unittest.TestCase):
    def run_case(self, expected, **changes):
        self.assertEqual(plan([{**ROW, **changes}], TODAY)[0]["action"], expected)

    def test_clock(self):
        self.run_case("prepare reminder 1")
        self.run_case("prepare reminder 1", sent="2026-10-01")
        self.run_case("hold", reminders=1, sent="2026-12-22")
        self.run_case("prepare reminder 2", reminders=1)
        self.run_case("review channel or park", reminders=2)
        self.run_case("hold", pending=True)
        self.run_case("hold", promised="2026-12-23")
        self.run_case("hold", defer_until="2027-01-15")
        self.run_case("prepare reminder 1", promised="2026-12-22")

    def test_guardrails(self):
        self.run_case("skip", protected=True)
        for kwargs in [dict(verified=False), dict(sent=None), dict(reminders=None),
                       dict(tasks=["one", "two"]), dict(sent="2027-01-01")]:
            self.run_case("reconcile", **kwargs)
        self.run_case("propose task link", state="work", tasks=[])
        self.run_case("reconcile", state="closed", delivered=True, open_items=1)
        self.run_case("archive preview", state="closed", delivered=True, open_items=0)

    def test_missing_date_does_not_hide_others(self):
        broken = dict(ROW, key="missing", sent="unknown")
        results = plan([broken, ROW], TODAY)
        self.assertEqual([r["action"] for r in results], ["reconcile", "prepare reminder 1"])

    def test_replay(self):
        self.assertEqual(plan([ROW, ROW], TODAY), plan([ROW], TODAY))
        changed = dict(ROW, state="reply")
        self.assertEqual(plan([ROW, changed, ROW], TODAY)[0]["action"], "reconcile")
        self.assertEqual(plan([changed], TODAY)[0]["label"], "Michael-Needs-Reply")
