"""Offline contract checks for the linked prompt skills. No connectors or live writes."""
from pathlib import Path
import re
import unittest

HUB = Path(__file__).resolve().parents[3]
SHARED = HUB / "references/sales-to-delivery.md"
RULES = SHARED.read_text()
SKILLS = {name: HUB / "skills" / name / "SKILL.md" for name in (
    "sales-handover", "client-onboarding", "website-kickoff", "existing-client-website-handover"
)}


class SalesContract(unittest.TestCase):
    def test_same_reference_at_every_entry(self):
        for path in SKILLS.values():
            with self.subTest(skill=path.parent.name):
                links = re.findall(r"\]\(([^)]+sales-to-delivery.md)\)", path.read_text())
                self.assertEqual([(path.parent / link).resolve() for link in links], [SHARED])

    def test_routes(self):
        rows = {cells[1].strip(): cells[2] for line in RULES.splitlines()
                if line.startswith("|") for cells in [line.split("|")]}
        for route, expected in [
            ("New direct sale", ["Josephine", "in parallel"]),
            ("New Marlon sale", ["Kristalyn", "no billing task", "no assumed receipt"]),
            ("Existing client buys a website", ["Kristalyn acceptance", "Never restart"]),
            ("Ads only, maintenance or interim landing pages", ["Profile", "No full website project"]),
            ("Mixed scope", ["never releases a held rebuild"]),
            ("Audit, uncertain identity or sale not established", ["Read only"]),
        ]:
            for phrase in expected:
                with self.subTest(route=route, phrase=phrase):
                    self.assertIn(phrase, rows[route])

    def test_no_legacy_scaffolds(self):
        for path in SKILLS.values():
            self.assertNotRegex(path.read_text(), r"(?i)create or reuse exactly|one BasicOps subtask per milestone")
        kickoff = SKILLS["website-kickoff"].read_text()
        self.assertNotIn("68655", kickoff)
        self.assertIn("68635", kickoff)
        self.assertIn("prepare-only", kickoff)
        self.assertIn("Reuse the linked master", kickoff)
        self.assertIn("No changes on a repeat", RULES)

    def test_layout_roles_and_guards(self):
        for role in ("overview", "profile", "goals", "current", "onboarding", "website", "migration", "handover"):
            self.assertIn(role, RULES.split("each proposed and saved applicable role")[1].split(")")[0])
        for term in ("17-phase", "client_profile.md", "Website Migration.md", "Website Handover.md",
                     "68921", "68635", "7/14/21", "full prototype approval",
                     "Access register", "No new shares"):
            self.assertIn(term, RULES)
        for path in SKILLS.values():
            self.assertIn("explicit send approval in a later message", path.read_text())
