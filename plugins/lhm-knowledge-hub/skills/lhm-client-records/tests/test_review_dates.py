import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from review_dates import plan

START = date(2026, 12, 23)


class ReviewDatesTest(unittest.TestCase):
    def test_rounds(self):
        for n in (0, 30, 60):
            sent = START + timedelta(days=n)
            for day in (7, 14, 21):
                now = sent + timedelta(days=day)
                preview = plan(now, sent=sent)["preview"]
                self.assertEqual(preview["day"], day)
                self.assertEqual(preview["people"], ["Michael", "Kristalyn", "Aiya"] +
                                 (["Marlon"] if day == 21 else []))
                self.assertEqual(preview["urgent"], day == 21)
                for opts in (dict(hold_until=now), dict(recorded=[day]), dict(closed=True)):
                    self.assertIsNone(plan(now, sent=sent, **opts)["preview"])
        self.assertIsNone(plan(START)["preview"])
        self.assertIsNone(plan(START, sent=START)["preview"])
        self.assertEqual(plan(START, sent=START)["review"][-1], date(2027, 1, 13))

    def test_internal_and_targets(self):
        now = START + timedelta(days=7)
        self.assertEqual(plan(now, sent=START, internal=True, owner="Michael")["preview"]["people"], ["Michael"])
        p = plan(now, strategy=START, approval=now, forecast=START + timedelta(weeks=8))
        self.assertEqual(p["overall"][1], date(2027, 2, 17))
        self.assertEqual(p["delivery"][1], date(2027, 2, 10))
        self.assertEqual(p["health"], "at risk")
        self.assertEqual(plan(now, blocked=True)["health"], "blocked")
        self.assertEqual(plan(now)["health"], "unverified")
        self.assertEqual(plan(now, strategy=START, approval=now, forecast=now)["health"], "on track")
        self.assertEqual(plan(now + timedelta(weeks=8), approval=now)["health"], "off track")
        with self.assertRaises(ValueError):
            plan(START, sent=now)
