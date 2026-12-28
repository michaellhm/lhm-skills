import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_records import LAYOUTS, OUTCOMES, PHASES, SKILL_PHASES, check


def example(role):
    body = "---\ntype: client\ncreated: 2026-01-01\nupdated: 2026-01-01\n---\n# Clinic\nLive. Onboarding verified.\n"
    for name, spec in LAYOUTS[role].items():
        body += "\n## " + name + "\n\n"
        if spec:
            n = len(spec.split("|"))
            body += "|" + spec + "|\n|" + "---|" * n + "\n|" + r"[[Note\|Link]]|" * n + "\n"
            if role == "profile" and name == "Business":
                for row in ("Services", "Programmes", "Differentiators", "Sources"):
                    body += f"|{row}|Verified example|\n"
        elif name == "Project checklist":
            for i, phase in enumerate(PHASES, 1):
                body += f"### {i}. {phase}\n\n"
                if i in OUTCOMES:
                    for route in SKILL_PHASES.get(i, ()):
                        body += f"`{route}`\n\n"
                    for label in OUTCOMES[i]:
                        body += f"- [ ] Owner · {label} · Verify with evidence\n"
                else:
                    body += "- [ ] Owner verifies result\n"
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

    def test_atomic_outcomes(self):
        note = example("website")
        row = "- [ ] Owner · Duplicates · Verify with evidence"
        for replacement in ("", row + "\n" + row, "- [x] Check Duplicates and all QA"):
            self.assertTrue(check("website", note.replace(row, replacement)))
        self.assertFalse(check("website", note.replace(row, "Unverified · Duplicates · No test access")))
        self.assertTrue(check("website", note.replace("`lhm-wordpress-hub:site-launch-qa`", "")))
        start, end = note.index("### 12."), note.index("### 13.")
        title = note[start:end].splitlines()[0]
        def replace_phase(line):
            return check("website", note[:start] + title + "\n" + line + "\n" + note[end:])
        self.assertFalse(replace_phase("Not applicable · Client excluded launch QA"))
        self.assertTrue(replace_phase("Deferred · Contact · Missing owner"))
        self.assertTrue(replace_phase("- [x] Owner completed all QA"))

    def test_astro_routes_and_register_rows(self):
        note = example("website").replace("Live.", "Astro preview.")
        self.assertFalse(check("website", note))
        for routes in SKILL_PHASES.values():
            for route in routes:
                self.assertTrue(check("website", note.replace(route, "other:skill")))
        note = example("onboarding")
        header = LAYOUTS["onboarding"]["Access register"]
        self.assertTrue(check("onboarding", note.replace(header, header.replace("|Owner", ""))))
        row = "|System|Source|Person|Pending|Unknown|Confirm|\n"
        self.assertTrue(check("onboarding", note.replace("\n## Checks", row * 2 + "\n## Checks")))

    def test_register_and_profile(self):
        self.assertTrue(check("onboarding", example("onboarding").replace("## Access register", "## Other")))
        self.assertTrue(check("profile", example("profile").replace("|Programmes|", "|Other|")))
        guide = (ROOT / "references/checks.md").read_text()
        for i, labels in OUTCOMES.items():
            self.assertIn(f"Phase {i} — " + ", ".join(labels), guide)

class MigrationChecks(unittest.TestCase):
    def test_registers(self):
        from check_records import MIGRATION_REGISTERS
        base = example("migration").replace("Live.", "Live WordPress to Astro.")
        tables = ""
        for title, spec in MIGRATION_REGISTERS.items():
            n = len(spec.split("|"))
            tables += f"\n### {title}\n|{spec}|\n|" + "---|" * n + "\n|" + "Evidence|" * n + "\n"
        valid = base.replace("## Customer journeys", tables + "\n## Customer journeys")
        self.assertEqual([], check("migration", valid))
        for title in MIGRATION_REGISTERS:
            self.assertTrue(check("migration", valid.replace("### " + title, "### Other")))
        self.assertTrue(check("migration", base + "\n## History\n" + tables))
        self.assertTrue(check("migration", valid.replace("Evidence|", "|", 1)))
        self.assertEqual([], check("migration", base.replace("WordPress", "Drupal")))
