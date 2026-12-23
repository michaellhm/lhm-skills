import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from reconcile import reconcile


class ReconcileTest(unittest.TestCase):
    def setUp(self):
        example = (ROOT / "references/evidence.md").read_text().split("```json")[1].split("```")[0]
        self.row = json.loads(example)[0]

    def preview(self, **changes):
        return reconcile([{**self.row, **changes}])[0]

    def test_delivery(self):
        result = self.preview()
        self.assertEqual(result["propose"], ["receipt", "complete after receipt readback",
                                             "handoff", "waiting", "project_note"])
        self.assertEqual(result["internal_check"], "2026-12-29")
        self.assertNotIn("warning", result)

    def test_partial_completion(self):
        result = self.preview(scope_done=False, separate_task_verified=False)
        self.assertEqual(result["propose"], ["receipt", "waiting", "project_note"])

    def test_replay_and_partial_recovery(self):
        targets = dict.fromkeys(self.row["targets"], "present")
        self.assertEqual(self.preview(task_status="Complete", targets=targets)["propose"], [])
        targets["project_note"] = "missing"
        self.assertEqual(self.preview(task_status="Complete", targets=targets)["propose"], ["project_note"])

    def test_missing_receipt_evidence(self):
        result = self.preview(targets={"receipt": "unknown"})
        self.assertFalse(result["propose"])
        self.assertIn("gap", result)

    def test_ambiguous_delivery(self):
        for flag in ("matched", "verified", "checks_passed", "recipient_match", "deliverable_match", "current"):
            for value in (False, None, "true"):
                with self.subTest(flag=flag, value=value):
                    self.assertFalse(self.preview(**{flag: value})["propose"])
        for key in ("source_id", "task_url", "source_url"):
            self.assertFalse(self.preview(**{key: ""})["propose"])

    def test_draft_ack_bounce_reply_and_holds(self):
        for event in ("draft", "ack", "reported", "unknown", "bounce", "reply", "blocked",
                      "prepared", "running", "deferred"):
            self.assertFalse(self.preview(event=event)["propose"])
        self.assertEqual(self.preview(deferred=True)["state"], "parked")
        for status in ("On Hold", "Cancelled", "Decline", "Under Review"):
            self.assertFalse(self.preview(task_status=status)["propose"])

    def test_same_outcome_across_chats(self):
        self.assertEqual(len(reconcile([self.row] * 3)), 1)
        result = reconcile([self.row, dict(self.row, event="reply")])[0]
        self.assertEqual((result["state"], result["propose"]), ("conflict", []))
        for field in ("outcome", "client", "task", "participant"):
            self.assertEqual(len(reconcile([self.row, dict(self.row, **{field: "other"})])), 2)

    def test_approval_gap_does_not_resend(self):
        result = self.preview(draft_approval=False)
        self.assertIn("warning", result)
        self.assertNotIn("send", result["propose"])
        self.assertEqual(result["state"], "waiting")

    def test_shared_task_scope(self):
        other = dict(self.row, outcome="setup", event="running")
        delivery, setup = reconcile([self.row, other])
        self.assertNotIn("complete after receipt readback", delivery["propose"])
        self.assertEqual(setup["propose"], [])
        self.assertFalse(self.preview(deferred="unknown")["propose"])

    def test_dates(self):
        self.assertEqual(self.preview(agreed_check="2027-01-11")["internal_check"], "2027-01-11")
        self.assertEqual(self.preview(sent_local_date="2026-12-30")["internal_check"], "2027-01-04")
        self.assertNotIn("waiting", self.preview(sent_local_date=None)["propose"])
        self.assertNotIn("waiting", self.preview(waiting_on=None)["propose"])

    def test_non_mail_and_unsupported_actions(self):
        self.assertEqual(self.preview(event="verified_work", waiting_on=None,
                                     targets={"project_note": "missing"})["propose"], ["project_note"])
        for action in ("send", "archive", "deploy", "invite"):
            with self.assertRaises(ValueError):
                self.preview(targets={action: "missing"})

    def test_cli(self):
        cmd = [sys.executable, "-B", str(ROOT / "scripts/reconcile.py")]
        out = subprocess.run(cmd, input=json.dumps([self.row]), capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), [self.preview()])
        for malformed in ("{}", "[null]", "[{}]", "broken"):
            self.assertNotEqual(subprocess.run(cmd, input=malformed, capture_output=True, text=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
