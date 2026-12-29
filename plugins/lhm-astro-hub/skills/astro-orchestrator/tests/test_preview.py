import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/preview.py"
spec = importlib.util.spec_from_file_location("preview", SCRIPT)
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)


class TestPreview(unittest.TestCase):
    def setUp(self):
        self.facts = dict(brain_scaffolded=True, brand_written=True, site_built=True,
                          brain_built=True, rounds=[], awaiting_review=0, lhm_owed=0,
                          unprocessed_client_commits=False)
        self.batch = dict(built=["/", "/about/"], sitemap=["/", "/about", "/a", "/b"],
                          meeting_priorities=["/b", "/about", "/b/", "/a"], target_total=10)
        self.ctx = dict(head="rev", task="task", owner="operator", repo="/fixture", round="one",
                        brief_version="v2", verified_open_assignment=True, clear_to_prepare=True,
                        prototype_evidence="approved v2", sitemap_evidence="map v1", receipts={},
                        session_state="verified", session="existing", phase="first-batch",
                        conversion_checked=True, batch=self.batch)

    def plan(self, dirty=False, **kwargs):
        result = preview.plan("rev", dirty, self.facts, 0, dict(self.ctx, **kwargs))
        self.assertIs(result["dispatch"], False)
        return result

    def test_private_decisions_do_not_accept_or_dispatch_a_live_round(self):
        self.facts.update(rounds=["r1"], brain_tree="tree")
        self.ctx.update(phase="later-round", feedback_revision="f1",
                        private_decisions={"brain": "checked", "round": "batch"})
        first = self.plan()
        self.assertEqual(first["next"], "update-content-brain")
        self.ctx["receipts"][first["review_key"]] = dict(
            result="applied", brain_tree="tree", evidence="sources", skill_run="run",
            approval="decision", change_log="entry", independent_check="checked")
        self.assertEqual(self.plan()["next"], "hold")
        for field in ("sitemap_evidence", "prototype_evidence"):
            self.assertEqual(self.plan(round_approved=True, **{field: ""})["next"], "hold")
        self.facts.update(unprocessed_client_commits=None)
        self.assertEqual(self.plan(round_approved=True)["next"], "hold")

    def test_delegated_round_contract_is_available_to_each_entry(self):
        root = SCRIPT.parents[3]
        ref = root / "references/private-content-decisions.md"
        contract = ref.read_text()
        for heading in ("Decide the Brain first", "Decide the round separately",
                        "Verify before handback"):
            self.assertIn("## " + heading, contract)
        for skill in ("start-astro", "astro-orchestrator", "build-brain",
                      "update-content-brain", "content-rollout", "website-delivery-qa"):
            doc = root / "skills" / skill / "SKILL.md"
            self.assertIn("(../../references/private-content-decisions.md)", doc.read_text())
        self.assertIn("(../references/private-content-decisions.md)",
                      (root / "agents/astro-lead.md").read_text())

    def test_priority_and_short_list(self):
        p = self.plan()
        self.assertEqual(p["batch"]["propose"], ["/b", "/a"])
        self.assertEqual(p["batch"]["shortfall"], 6)
        self.assertEqual(p["session_plan"], "resume")
        self.assertEqual(p["key"], self.plan()["key"])

    def test_limit_counts_built_pages(self):
        pages = ["/p%d" % i for i in range(30)]
        self.batch.update(sitemap=pages, built=pages[:5], meeting_priorities=pages, target_total=15)
        self.assertEqual(self.plan()["batch"]["propose"], pages[5:15])

    def test_unapproved_routes(self):
        for route in ("/other", "//external", "/../a"):
            with self.assertRaises(ValueError):
                preview.shortlist(dict(self.batch, meeting_priorities=[route]))

    def test_holds(self):
        for override in (dict(dirty=True), dict(verified_open_assignment=False), dict(head="old"),
                         dict(clear_to_prepare=False), dict(session_state="none"), dict(receipts=None),
                         dict(session_state="unknown"), dict(session=""), dict(prototype_evidence=""),
                         dict(sitemap_evidence=""), dict(candidate_head="old"), dict(conversion_checked=False)):
            with self.subTest(override=override):
                self.assertEqual(self.plan(**override)["next"], "hold")

    def test_learning_precedes_fixes_then_wait(self):
        self.facts.update(rounds=["v1"], awaiting_review=34, lhm_owed=1, unprocessed_client_commits=True)
        self.facts["brain_tree"] = "tree"
        self.ctx["feedback_revision"] = "register-v1"
        self.assertEqual(self.plan()["next"], "update-content-brain")
        self.ctx["receipts"][self.plan()["review_key"]] = dict(
            result="applied", brain_tree="tree", evidence="sources", skill_run="run",
            approval="yes-ref", change_log="entry", independent_check="readback")
        self.assertEqual(self.plan()["next"], "hold")
        self.facts.update(unprocessed_client_commits=False)
        self.assertEqual(self.plan()["next"], "content-rollout:revisions")
        self.facts.update(lhm_owed=0)
        self.assertEqual(self.plan()["next"], "hold")
        self.facts.update(awaiting_review=0, unprocessed_client_commits=None)
        self.assertEqual(self.plan()["next"], "hold")
        self.facts.update(unprocessed_client_commits=False)
        self.assertEqual(self.plan(phase="later-round")["next"], "hold")
        self.assertEqual(self.plan(phase="later-round", round_approved=True)["next"],
                         "content-rollout:later-round")

    def test_feedback_without_client_commits_and_replay(self):
        self.facts.update(brain_tree="tree", rounds=["r1"], lhm_owed=1)
        self.assertEqual(self.plan(phase="revisions")["next"], "hold")
        self.ctx.update(phase="revisions", feedback_revision="email-1")
        p = self.plan()
        self.assertEqual(p["next"], "update-content-brain")
        self.assertEqual(self.plan(candidate_head="rev")["next"], "update-content-brain")
        done = dict(result="unchanged", brain_tree="tree", evidence="sources",
                    skill_run="run", independent_check="verified", reason="only page fixes")
        for bad in ("pending", None, {}, dict(done, result="applied"), dict(done, result="proposed"),
                    dict(done, independent_check=""), dict(done, reason=""), dict(done, brain_tree="old")):
            self.assertEqual(self.plan(receipts={p["review_key"]: bad})["next"], "hold")
        self.ctx["receipts"][p["review_key"]] = done
        r = self.plan()
        self.assertEqual(r["next"], "content-rollout:revisions")
        self.ctx["receipts"][r["key"]] = "in progress"
        self.assertEqual(self.plan()["next"], "hold")
        for change in (dict(task="other"), dict(feedback_revision="email-2"), dict(round="two")):
            self.assertEqual(self.plan(**change)["next"], "update-content-brain")
        self.facts["unprocessed_client_commits"] = None
        self.assertEqual(self.plan()["next"], "hold")

    def test_existing_legacy_site_does_not_start_over(self):
        self.facts.update(existing_site=True, brain_scaffolded=False, brain_built=False)
        result = self.plan()
        self.assertEqual(result["next"], "hold")
        self.assertIn("migration", result["reason"])

    def test_legacy_snapshot_with_real_git_and_no_register(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve()
            subprocess.run(["git", "init", "-q", tmp], check=True)
            (repo / "package.json").write_text('{"dependencies":{"astro":"5"}}')
            subprocess.run(["git", "-C", tmp, "add", "package.json"], check=True)
            subprocess.run(["git", "-C", tmp, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                            "commit", "-qm", "legacy fixture"], check=True)
            data = json.loads(subprocess.check_output([sys.executable, "-IB", str(SCRIPT), tmp]))
            self.assertFalse(data["dispatch"])
            self.assertEqual(data["next"], "hold")
            self.assertIn("migration", data["reason"])
            self.assertFalse((repo / "brain").exists())

    def test_feedback_before_first_batch_and_stale_source(self):
        self.ctx.update(feedback_revision="review-1")
        self.facts.update(brain_tree="tree")
        p = self.plan()
        self.assertEqual(p["next"], "update-content-brain")
        evidence = dict(skill_run="run", independent_check="report", brain_tree="tree",
                        result="applied", evidence="record", change_log="log")
        self.ctx["receipts"][p["review_key"]] = evidence
        self.assertEqual(self.plan()["next"], "hold")
        evidence.update(approval="approval reference")
        self.assertEqual(self.plan()["next"], "content-rollout:first-batch")
        other = preview.plan("rev2", False, self.facts, 0, dict(self.ctx, head="rev2"))
        self.assertEqual(other["next"], "update-content-brain")
        self.assertNotEqual(other["review_key"], p["review_key"])

    def test_conversion_and_replay(self):
        self.facts.update(site_built=False)
        p = self.plan(phase="conversion")
        self.assertEqual(p["next"], "astro-build")
        for state in ["unknown", "queued", "failed", "complete"]:
            self.assertEqual(self.plan(phase="conversion", receipts={p["key"]: state})["next"], "hold")

    def test_qa(self):
        p = self.plan(candidate_head="rev")
        self.assertEqual(p["next"], "website-delivery-qa")
        for state in ["blocked", "waiting_approval", "correction_required", "pass"]:
            r = self.plan(candidate_head="rev", receipts={p["key"]: state})
            self.assertEqual(r["next"], "aiya-review" if state == "pass" else "hold")

    def test_register_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", tmp], check=True)
            subprocess.run(["git", "-C", tmp, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                            "commit", "--allow-empty", "-qm", "fixture"], check=True)
            review = repo / ".lhm-review"
            review.mkdir()
            for text in ["{", "{}", '{"pages":[],"releases":[{"page_ids":["missing"]}],"schema_version":1}',
                         '{"pages":[{"id":"a","status":"needs-reconciliation"}],"releases":[{"page_ids":["a"]}],"schema_version":1}']:
                (review / "client-review.json").write_text(text)
                out = subprocess.run([sys.executable, "-IB", str(SCRIPT), tmp], text=True, capture_output=True)
                self.assertEqual(out.returncode, 2)
                self.assertEqual(json.loads(out.stdout)["next"], "hold")
