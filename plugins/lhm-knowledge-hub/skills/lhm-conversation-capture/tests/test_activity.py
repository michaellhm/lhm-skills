import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import extract_hermes_conversations as hermes
import extract_claude_conversations as claude


class CaptureWindow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.start = datetime(2026, 12, 25, tzinfo=hermes.ZONE)
        self.end = self.start + timedelta(days=1)

    def test_hermes_and_remote_only_selected_resumed_turns(self):
        db = self.root / "state.db"
        s, e = self.start.timestamp(), self.end.timestamp()
        with sqlite3.connect(db) as c:
            c.executescript("""CREATE TABLE sessions(id TEXT, source TEXT, title TEXT, cwd TEXT,
                              started_at REAL, ended_at REAL);
                              CREATE TABLE messages(id INTEGER PRIMARY KEY, session_id TEXT,
                              role TEXT, content TEXT, timestamp REAL, active INTEGER);""")
            for key in ("mine", "other", "child"):
                c.execute("INSERT INTO sessions VALUES (?, ?, '', '', ?, NULL)",
                          (key, "subagent" if key == "child" else "cli", s-1800))
                for when, role, body, active in [(s-1,"user","earlier",1), (s,"assistant","result",1),
                                                 (s+1,"tool","ignore",1), (s+2,"user","inactive",0),
                                                 (e,"user","next day",1)]:
                    c.execute("INSERT INTO messages VALUES(NULL,?,?,?,?,?)",
                              (key, role, body, when, active))
        data = hermes.extract(db, self.start, self.end, 800, ["mine","child"])
        self.assertEqual([t["session_id"] for t in data], ["mine"])
        self.assertEqual([m["text"] for m in data[0]["messages"]], ["result"])
        remote = json.loads(subprocess.check_output([sys.executable, "-B", "-c", hermes.REMOTE_QUERY,
                            str(db), str(s), str(e), "mine", "child"]))
        self.assertEqual([r["session"]["id"] for r in remote], ["mine"])
        self.assertEqual([m["content"] for m in remote[0]["messages"]], ["result"])

    def test_claude_only_visible_text_in_window(self):
        path = self.root / "test.jsonl"
        rows = []
        for stamp, role, flags in [(self.start-timedelta(seconds=1),"user",{}),
                                   (self.start,"assistant",{}), (self.start,"user",{"isMeta":True}),
                                   (self.start,"assistant",{"isSidechain":True}), (self.end,"user",{})]:
            rows.append(json.dumps(dict(timestamp=stamp.isoformat(), type=role,
                             message=dict(role=role, content=[dict(type="text",text=role),
                             dict(type="thinking",thinking="ignore")]),**flags)))
        path.write_text("\n".join(rows))
        session = claude.extract_file(path,self.start,self.end,800)
        self.assertEqual([m["text"] for m in session["messages"]],["assistant"])
