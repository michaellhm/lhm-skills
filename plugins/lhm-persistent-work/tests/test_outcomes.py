"""Native membership, flat board duplication and stale reads."""
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import outcomes


def row(i):
    return dict(id=i, project={"id": 9}, title="Example", status="On Hold",
                updated="now", url=f"https://example.test/{i}", section={"id": 1})


class OutcomeTest(unittest.TestCase):
    def setUp(self):
        self.data = dict(project_id=9, parent_id=1, parent=row(1), registered_ids=[2, 3],
                         complete_pages=True, project_tasks=[row(1), row(2), row(4)],
                         subtasks=[row(3), row(2)])

    def test_flat_and_nested_once(self):
        self.assertEqual(outcomes.members(self.data), [2, 3])
        self.data["project_tasks"] = [row(1)]
        self.assertEqual(outcomes.members(self.data), [2, 3])

    def test_reconcile_membership(self):
        for change in (dict(complete_pages=False), dict(parent=row(4)),
                       dict(registered_ids=[1, 2, 3]), dict(registered_ids=[2, 2]),
                       dict(subtasks=[row(2)]), dict(subtasks=[row(2), row(2), row(3)]),
                       dict(project_id=8), dict(project_tasks=[row(2)]),
                       dict(subtasks=[row(2), row(3), row(5)])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                outcomes.members(dict(self.data, **change))

    def test_disagreeing_reads(self):
        for change in (dict(status="New"), dict(updated="later"), dict(parentTaskId=5),
                       dict(project={"id": 7}), dict(section={"id": 4})):
            data = deepcopy(self.data)
            data["subtasks"][1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                outcomes.members(data)

    def test_no_execution_or_completion_authority(self):
        for r in self.data["subtasks"]:
            r["status"] = "Complete"
        self.data["project_tasks"] = [row(1)]
        for payload, code, action in [(json.dumps(self.data), 0, "inspect-only"),
                                      ("{}", 1, "hold"), ("corrupt", 1, "hold")]:
            proc = subprocess.run([sys.executable, "-B", str(SCRIPTS/"outcomes.py")],
                                  text=True, input=payload, capture_output=True)
            self.assertEqual(proc.returncode, code)
            self.assertEqual(json.loads(proc.stdout)["action"], action)
