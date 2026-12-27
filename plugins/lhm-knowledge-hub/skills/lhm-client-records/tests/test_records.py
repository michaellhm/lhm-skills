import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_records import LAYOUTS, PHASES, check


def example(role):
    body = "---\ntype: client\ncreated: 2026-01-01\nupdated: 2026-01-01\n---\n# Clinic\nLive. Onboarding verified.\n"
    for name, spec in LAYOUTS[role].items():
        body += "\n## " + name + "\n\n"
        if spec:
            n = len(spec.split("|"))
            body += "|" + spec + "|\n|" + "---|" * n + "\n|" + r"[[Note\|Link]]|" * n + "\n"
        elif name == "Project checklist":
            for i, phase in enumerate(PHASES, 1):
                body += f"### {i}. {phase}\n\n- [ ] Owner verifies result\n"
        elif spec == []:
            body += "- [ ] Owner checks result\n" * (7 if role == "onboarding" else 1)
        else:
            body += "No baseline.\n"
        if name == "Current position":
            body += "\n### Client review rounds\n\n|Round and version|Handoff and request|Response and next action|Calendar checks|\n|---|---|---|---|\n|One|Sent|Check|Pending|\n"
    return body


class LayoutTest(unittest.TestCase):
    def test_examples_and_documentation_agree(self):
        guide = (ROOT / "references/layouts.md").read_text()
        for role, layout in LAYOUTS.items():
            note = example(role)
            self.assertEqual(check(role, note + "\n## History\n### Earlier decision\n"), [])
            self.assertTrue(check(role, note.replace("## ", "### ", 1)))
            for name, spec in layout.items():
                self.assertIn(name, guide)
                if spec:
                    self.assertIn(spec.replace("|", " | "), guide)

    def test_timeline_and_table_regressions(self):
        note = example("current")
        for broken in (note.replace("Onboarding", "Status"), note.replace(r"\|", "|"),
                       note + "\n### 2026-12-01 Earlier approval\n",
                       note + "\n## History\n## Another snapshot\n",
                       note.replace("## Active", "## History\n## Active"),
                       note + "\n## History\n- [ ] Stale task\n"):
            self.assertTrue(check("current", broken))

    def test_missing_checks(self):
        self.assertTrue(check("onboarding", example("onboarding").replace("- [ ]", "-", 1)))
        self.assertTrue(check("website", example("website").replace("- [ ]", "-")))
        self.assertTrue(check("website", example("website").replace("Live.", "Ready.")))

    def test_website_and_migration_are_separate(self):
        phases = (ROOT / "references/website.md").read_text()
        for i, phase in enumerate(PHASES, 1):
            self.assertIn(f"### {i}. {phase}", phases)
        self.assertTrue(check("website", example("migration")))
        self.assertTrue(check("migration", example("website")))
        note = example("website")
        self.assertTrue(check("website", note.replace("### Client review rounds", "### Missing")))
        self.assertTrue(check("website", note.replace("### 4.", "#### 4.")))
        self.assertTrue(check("website", note.replace("- [ ] Owner verifies result", "", 1)))
        self.assertFalse(check("website", note.replace("- [ ] Owner verifies result", "Deferred · Owner decision", 1)))
