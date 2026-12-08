import importlib.util
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SETUP = SKILL.parent / "client-repo-setup"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class CheckBrainTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scaffold = load("scaffold_client_repo", SETUP / "scripts" / "scaffold_client_repo.py")
        cls.check = load("check_brain", SKILL / "scripts" / "check_brain.py")

    def make_brain(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.scaffold.scaffold(root, "Woodlands Physio", "woodlands-physio", "lhm-test")
        return root / "brain"

    def test_scaffolded_brain_passes(self):
        self.assertEqual(self.check.check_brain(self.make_brain()), [])

    def test_missing_note(self):
        brain = self.make_brain()
        (brain / "Staff.md").unlink()
        self.assertIn("Staff.md: missing", self.check.check_brain(brain))

    def test_missing_brain_dir(self):
        with tempfile.TemporaryDirectory() as d:
            problems = self.check.check_brain(Path(d) / "nope")
            self.assertIn("Staff.md: missing", problems)

    def test_missing_frontmatter_key(self):
        brain = self.make_brain()
        p = brain / "Staff.md"
        p.write_text(p.read_text().replace("updated:", "changed:", 1))
        self.assertIn("Staff.md: missing frontmatter key updated", self.check.check_brain(brain))

    def test_no_frontmatter(self):
        brain = self.make_brain()
        (brain / "Staff.md").write_text("# Staff\n\n> gap: x\n")
        problems = self.check.check_brain(brain)
        for key in ("type", "client", "updated", "sources"):
            self.assertIn(f"Staff.md: missing frontmatter key {key}", problems)

    def test_unsourced_facts(self):
        brain = self.make_brain()
        (brain / "Services.md").write_text(
            '---\ntype: services\nclient: "X"\nupdated: 2026-11-25\nsources: []\n---\n\n# Services\n\nWe offer physio.\n')
        self.assertIn("Services.md: facts without sources", self.check.check_brain(brain))

    def test_inline_sources_pass(self):
        brain = self.make_brain()
        (brain / "Services.md").write_text(
            '---\ntype: services\nclient: "X"\nupdated: 2026-11-25\nsources: [fathom-123, site]\n---\n\n# Services\n\nWe offer physio.\n')
        self.assertEqual(self.check.check_brain(brain), [])

    def test_block_list_sources_pass(self):
        brain = self.make_brain()
        (brain / "Services.md").write_text(
            '---\ntype: services\nclient: "X"\nupdated: 2026-11-25\nsources:\n  - fathom call 2026-11-01\n  - prototype copy\n---\n\n# Services\n\nWe offer physio.\n')
        self.assertEqual(self.check.check_brain(brain), [])

    def test_empty_block_list_is_unsourced(self):
        brain = self.make_brain()
        (brain / "Services.md").write_text(
            '---\ntype: services\nclient: "X"\nupdated: 2026-11-25\nsources:\n---\n\n# Services\n\nWe offer physio.\n')
        self.assertIn("Services.md: facts without sources", self.check.check_brain(brain))

    def test_profile_missing_link(self):
        brain = self.make_brain()
        p = brain / "Profile.md"
        p.write_text(p.read_text().replace("[Staff](Staff.md) · ", ""))
        self.assertIn("Profile.md: missing link to Staff.md", self.check.check_brain(brain))

    def test_profile_needs_ai_section_and_sources_link(self):
        brain = self.make_brain()
        p = brain / "Profile.md"
        p.write_text(p.read_text().replace("## For the AI", "## Notes").replace("](sources/)", "]"))
        problems = self.check.check_brain(brain)
        self.assertIn("Profile.md: missing the For the AI section", problems)
        self.assertIn("Profile.md: missing link to sources/", problems)

    def test_content_rules_links_ahpra(self):
        brain = self.make_brain()
        p = brain / "Content Rules.md"
        p.write_text(p.read_text().replace("](AHPRA%20Compliance.md)", "]"))
        self.assertIn("Content Rules.md: missing link to AHPRA Compliance.md", self.check.check_brain(brain))

    def test_new_notes_required(self):
        brain = self.make_brain()
        (brain / "How We Treat.md").rename(brain / "x.md")
        (brain / "Overview.md").write_text("x")  # would look legacy, so add a marker note
        (brain / "x.md").rename(brain / "How We Treat.md")
        (brain / "AHPRA Compliance.md").unlink()
        self.assertIn("AHPRA Compliance.md: missing", self.check.check_brain(brain))

    def test_legacy_brain_checked_against_old_layout(self):
        brain = self.make_brain()
        for n in ("How We Treat", "AHPRA Compliance", "To Confirm", "Marketing and Ideas"):
            (brain / f"{n}.md").unlink()
        links = " ".join(f"[{n}]({n.replace(' ', '%20')}.md)" for n in self.check.LEGACY_NOTES if n != "Overview")
        (brain / "Overview.md").write_text(
            '---\ntype: overview\nclient: "X"\nupdated: 2026-11-25\nsources: []\n---\n\n' + links + "\n")
        self.assertEqual(self.check.check_brain(brain), [])

    def test_exempt_notes_with_facts_and_no_sources(self):
        brain = self.make_brain()
        (brain / "Project.md").write_text(
            '---\ntype: project\nclient: "X"\nupdated: 2026-11-25\nsources: []\n---\n\n# Project\n\n## Round 1\n\n- [ ] Home\n')
        p = brain / "Change Log.md"
        p.write_text(p.read_text().replace("(none yet)", "2026-11-25 brain created"))
        self.assertEqual(self.check.check_brain(brain), [])

    def test_bad_citation_timestamp_fails(self):
        brain = self.make_brain()
        (brain / "sources" / "2026-01-01 Call.md").write_text("**[0:10]** A: hi\n")
        p = brain / "Services.md"
        p.write_text(p.read_text() + "\n- Fact ([C 9:99](sources/2026-01-01%20Call.md))\n- Ok ([C 0:10](sources/2026-01-01%20Call.md))\n")
        problems = self.check.check_brain(brain)
        self.assertIn("Services.md: cites 9:99 not found in 2026-01-01 Call.md", problems)
        self.assertFalse(any("0:10" in x for x in problems))

    def test_length_warnings_are_soft(self):
        brain = self.make_brain()
        (brain / "topics" / "Back Pain.md").write_text("---\ntype: topic\n---\n\nshort\n")
        self.assertEqual(self.check.check_brain(brain), [])
        self.assertTrue(any("topics/Back Pain.md" in w for w in self.check.length_warnings(brain)))

    def test_cli_exit_codes(self):
        import subprocess, sys
        brain = self.make_brain()
        script = str(SKILL / "scripts" / "check_brain.py")
        self.assertEqual(subprocess.run([sys.executable, script, str(brain)], capture_output=True).returncode, 0)
        (brain / "Staff.md").unlink()
        r = subprocess.run([sys.executable, script, str(brain)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Staff.md: missing", r.stdout)


if __name__ == "__main__":
    unittest.main()
