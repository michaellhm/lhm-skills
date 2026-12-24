import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from agenda import SECTIONS, agenda


def sample(role="delivery"):
    return dict(person="1", verified_person="1", role=role, monday="2027-01-11",
                cutoff="2026-12-24", workspace="123",
                items=[{"for":"1", "access_checked":True, "group":g, "outcome":g,
                        "label":"Check", "text":"No current record. Confirm in planning."}
                       for g in SECTIONS[role]])


class AgendaTest(unittest.TestCase):
    def test_agendas_not_schedules(self):
        a=agenda(sample())
        b=agenda(sample("coordination"))
        self.assertTrue(a["future_example"])
        self.assertEqual(a["friday"], "2027-01-15")
        self.assertIn("Google Ads", a["sections"])
        self.assertNotIn("Google Ads", b["sections"])
        self.assertIn("Article marketing", b["sections"])
        self.assertEqual(a["writes"], [])
        self.assertTrue(b["prompt"].startswith("$staff-weekly-flow Plan the week"))

    def test_wrong_person_unverified_source_or_prescheduling(self):
        for change in ({"for":"2"}, {"access_checked":False}, {"day":"Friday"},
                       {"accepted":True}, {"url":"https://app.basicops.com/456?l=_42"},
                       {"text":"[private](https://example.org)"}, {"group":"Other"}):
            d=sample()
            d["items"][0].update(change)
            with self.assertRaises(ValueError):
                agenda(d)

    def test_duplicates_and_conflicts(self):
        d=sample()
        d["items"].append(d["items"][0].copy())
        self.assertEqual(len(agenda(d)["sections"]["Meetings"]), 1)
        d["items"][-1]["text"]="Different time"
        with self.assertRaises(ValueError):
            agenda(d)

    def test_missing_section_and_wrong_week(self):
        d=sample()
        d["monday"]="2027-01-12"
        with self.assertRaises(ValueError):
            agenda(d)
        d=sample()
        d["items"].pop()
        with self.assertRaises(ValueError):
            agenda(d)
