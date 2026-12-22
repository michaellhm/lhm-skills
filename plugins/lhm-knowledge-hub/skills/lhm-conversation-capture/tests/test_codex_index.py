"""Read-only discovery contracts with synthetic Codex history."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from index_codex_conversations import instant, scan


def message(at="2025-12-22T00:10:00Z", role="user", phase=None, text="confidential"):
    kind = "input_text" if role == "user" else "output_text"
    return dict(timestamp=at, type="response_item", payload=dict(
        role=role, type="message", phase=phase, id=str(uuid4()),
        content=[dict(type=kind, text=text)]))


class IndexTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.project = self.root / "work"
        self.project.mkdir()
        self.live = self.root / "sessions" / "2025" / "11"
        self.live.mkdir(parents=True)
        self.archive = self.root / "archived_sessions"
        self.archive.mkdir()
        self.ref = str(uuid4())
        self.write(self.ref, [])
        self.zone = ZoneInfo("Australia/Melbourne")
        self.start = instant("2025-12-22", self.zone)
        self.end = instant("2025-12-23", self.zone)

    def write(self, sid, entries, **changes):
        meta = dict(id=sid, source="vscode", creator_account_id="org", creator_user_id="me",
                    thread_source="user", timestamp="2025-11-12T15:00:00Z",
                    account_scoped=True, cwd=str(self.project))
        meta.update(changes)
        rows = [dict(type="session_meta", payload=meta), *entries]
        path = self.live / ("rollout-2025-11-13-" + sid + ".jsonl")
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        return path

    def run_scan(self):
        return scan(self.root, self.ref, [self.project], self.start, self.end)

    def test_resumed_and_deduplicated_without_text(self):
        sid = str(uuid4())
        path = self.write(sid, [message("2025-12-21T12:59:59Z"),
                                message("2025-12-21T13:00:00Z"),
                                message(role="assistant", phase="final_answer"),
                                message("2025-12-22T13:00:00Z")])
        shutil.copy(path, self.archive)
        result = self.run_scan()
        self.assertEqual(result["sessions"], [dict(thread_id=sid, messages=2,
            first="2025-12-21T13:00:00+00:00", last="2025-12-22T00:10:00+00:00")])
        for private in ["confidential", str(self.root), "creator_user_id"]:
            self.assertNotIn(private, json.dumps(result))

    def test_account_workspace_and_noise(self):
        for key, value in [("creator_account_id", "other"), ("creator_user_id", "other"),
                           ("thread_source", "guardian_review"), ("thread_source", "subagent"),
                           ("thread_source", "automation"), ("source", {"subagent": {}}),
                           ("cwd", str(self.root / "work-other"))]:
            self.write(str(uuid4()), [message()], **{key: value})
        self.write(str(uuid4()), [message(role="assistant", phase="commentary"),
                                  message(role="developer"), message(text="<skill>hidden"),
                                  message(text="# AGENTS.md instructions"),
                                  dict(type="response_item", payload=dict(type="function_call_output"))])
        self.assertEqual(self.run_scan()["sessions"], [])

    def test_final_answer_only_and_agent_created_thread(self):
        self.write(str(uuid4()), [message(role="assistant", phase="final_answer")],
                   thread_source="agent_created_thread")
        self.assertEqual(self.run_scan()["sessions"][0]["messages"], 1)

    def test_corrupt_and_unknown_sources_do_not_erase_successes(self):
        self.write(str(uuid4()), [message()])
        self.write(str(uuid4()), [message()], creator_user_id=None)
        self.write(str(uuid4()), []).write_text("{")
        result = self.run_scan()
        self.assertEqual(len(result["sessions"]), 1)
        self.assertEqual(result["gaps"], {"unverified_metadata": 1, "incomplete_file": 1})

    def test_require_verified_identity(self):
        self.write(self.ref, [], account_scoped=False)
        with self.assertRaises(ValueError):
            self.run_scan()

    def test_interval_and_timezone(self):
        with self.assertRaises(ValueError):
            scan(self.root, self.ref, [self.project], self.end, self.start)
        with self.assertRaises(ValueError):
            instant("2025-12-22T16:00:00", self.zone)
        self.assertEqual((instant("2025-10-06", self.zone) -
                          instant("2025-10-05", self.zone)).total_seconds(), 23 * 3600)

    @unittest.skipUnless(shutil.which("zstd"), "zstd unavailable")
    def test_compressed_archive(self):
        path = self.write(str(uuid4()), [message()])
        archived = self.archive / (path.name + ".zst")
        subprocess.run(["zstd", "-q", str(path), "-o", str(archived)], check=True)
        path.unlink()
        result = self.run_scan()
        self.assertFalse(result["gaps"])
        self.assertEqual(len(result["sessions"]), 1)


if __name__ == "__main__":
    unittest.main()
