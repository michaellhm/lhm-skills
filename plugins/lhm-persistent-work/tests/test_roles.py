"""Synthetic host snapshots only. No account, scheduler or real ledger access."""

import json
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import roles

START = datetime.fromisoformat("2027-01-02T07:33:00+11:00")
SLOT = START.isoformat()
CUTOFF = (START + timedelta(minutes=55)).isoformat()
ACTORS = {"oversight": "design", "cto": "operations", "worker": "feature-1"}


def assignment(n=1):
    # Each host handover starts ten minutes after the previous one.
    start = START + timedelta(minutes=10 * (n - 1))
    params = dict(slot=SLOT, worker=f"feature-{n}", key=f"dispatch-{n}",
                  monitor=f"timer-{n}", tasks=[str(100 + n)],
                  deadline=(start + timedelta(minutes=20)).isoformat())
    status = dict(state="waiting", poll=False, feedback=False, checks=0,
                  ordinal=n, slot=SLOT, cutoff_at=CUTOFF, can_advance=False,
                  thread_id=params["worker"], dispatch_key=params["key"],
                  monitor_id=params["monitor"], task_ids=params["tasks"][:],
                  expires_at=(start + timedelta(minutes=25)).isoformat(),
                  next_at=(start + timedelta(minutes=5)).isoformat())
    return start, params, status


class RoleChecks(unittest.TestCase):
    def check(self, role, status, now=START, **kwargs):
        actor = kwargs.pop("actor", ACTORS.get(role))
        return roles.check(role, actor, "operations", "design", status, now, **kwargs)

    def test_inspection_does_not_claim_or_dispatch(self):
        inactive = dict(state="inactive", ordinal=0, poll=False, feedback=False,
                        cutoff_at=None, can_advance=False)
        idle = dict(inactive, state="idle", slot=SLOT, cutoff_at=CUTOFF)
        for status in (inactive, idle, assignment()[2]):
            before = json.dumps(status)
            result = self.check("oversight", status)
            self.assertEqual(result["action"], "inspect-only")
            self.assertEqual(json.dumps(status), before)
        self.assertEqual(self.check("cto", idle, slot=SLOT)["action"], "plan-only")
        with self.assertRaises(roles.Hold):
            self.check("worker", idle, slot=SLOT)
        with self.assertRaises(roles.Hold):
            self.check("cto", idle, **assignment()[1])

    def test_three_sequential_handovers_reject_stale_or_fourth_assignment(self):
        last = None
        for n in range(1, 4):
            now, params, status = assignment(n)
            if last:
                with self.assertRaises(roles.Hold):
                    self.check("worker", status, now, actor=last["worker"], **last)
            result = self.check("cto", status, now, **params)
            self.assertEqual(result["action"], "supervise")
            self.assertEqual(result["ordinal"], n)
            status.update(state="due")
            result = self.check("worker", status, now + timedelta(minutes=5),
                                actor=params["worker"], **params)
            self.assertEqual(result["action"], "assigned-work-only")
            for field, value in params.items():
                self.assertEqual(result[field], value)
            status.update(state="done", can_advance=True, checks=1, next_at=None)
            with self.assertRaises(roles.Hold):
                self.check("worker", status, now, actor=params["worker"], **params)
            if n < 3:
                result = self.check("cto", status, now + timedelta(minutes=9), **params)
                self.assertEqual(result["action"], "review-before-advance")
            else:
                with self.assertRaises(roles.Hold):
                    self.check("cto", status, now, **params)
            last = params
        now, params, status = assignment(4)
        with self.assertRaises(roles.Hold):
            self.check("cto", status, now, **params)

    def test_wrong_identity_or_role(self):
        now, params, status = assignment()
        for role, actor in (("oversight", "operations"), ("cto", "feature-1"),
                            ("worker", "design"), ("unknown", "operations")):
            with self.subTest(role=role), self.assertRaises(roles.Hold):
                self.check(role, status, actor=actor, **params)
        with self.assertRaises(roles.Hold):
            roles.check("cto", "same", "same", "same", status, now, **params)
        for worker in ("operations", "design", "  ", "feature\n1"):
            with self.subTest(worker=worker), self.assertRaises(roles.Hold):
                self.check("worker", dict(status, thread_id=worker), actor=worker,
                           **dict(params, worker=worker))

    def test_exact_binding_and_batch(self):
        _, params, status = assignment()
        for field in ("slot", "monitor_id", "thread_id", "dispatch_key", "task_ids"):
            with self.subTest(field=field), self.assertRaises(roles.Hold):
                self.check("worker", dict(status, **{field: "other"}), **params)
        for tasks in ([], ["101", "101"], [" 101"], [123], "101"):
            with self.subTest(tasks=tasks), self.assertRaises(roles.Hold):
                self.check("worker", dict(status, task_ids=tasks), **dict(params, tasks=tasks))
        tasks = ["101", "102"]
        self.assertEqual(self.check("worker", dict(status, task_ids=tasks),
                                    **dict(params, tasks=tasks))["tasks"], tasks)
        for ordinal in (0, -1, True, "1", 2.0):
            with self.subTest(ordinal=ordinal), self.assertRaises(roles.Hold):
                self.check("worker", dict(status, ordinal=ordinal), **params)

    def test_terminal_and_unknown_states_do_not_restart(self):
        _, params, status = assignment()
        for state in ("held", "cancelled", "failed", "no-progress", "exhausted",
                      "expired", "unknown", "inactive"):
            for role in ("worker", "cto"):
                with self.subTest(state=state, role=role), self.assertRaises(roles.Hold):
                    self.check(role, dict(status, state=state, can_advance=True), **params)

    def test_stale_advance_is_rejected(self):
        _, params, status = assignment()
        done = dict(status, state="done", can_advance=True, next_at=None)
        for flag in (False, 1, "true", None):
            with self.subTest(flag=flag), self.assertRaises(roles.Hold):
                self.check("cto", dict(done, can_advance=flag), **params)
        with self.assertRaises(roles.Hold):
            self.check("cto", done, datetime.fromisoformat(done["expires_at"]), **params)
        with self.assertRaises(roles.Hold):
            self.check("cto", dict(done, expires_at=CUTOFF), START + timedelta(minutes=46),
                       **params)

    def test_timezone_and_earliest_deadline(self):
        _, params, status = assignment()
        utc = START.astimezone(timezone.utc)
        end = datetime.fromisoformat(status["expires_at"])
        deadline = end.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        args = dict(params, deadline=deadline)
        result = self.check("worker", status, utc, **args)
        self.assertEqual(result["deadline"], deadline)
        for now in (utc - timedelta(seconds=1), end, datetime.fromisoformat(CUTOFF)):
            with self.subTest(now=now), self.assertRaises(roles.Hold):
                self.check("worker", status, now, **args)
        with self.assertRaises(roles.Hold):
            self.check("worker", dict(status, cutoff_at=params["deadline"]), **args)
        for value in (SLOT, CUTOFF, "2027-01-02T07:35:00"):
            with self.subTest(deadline=value), self.assertRaises(roles.Hold):
                self.check("worker", status, **dict(params, deadline=value))

    def test_cli_invalid_stdin_stops_without_traceback(self):
        command = [sys.executable, "-B", str(SCRIPTS / "roles.py"), "cto",
                   "--actor", "operations", "--manager", "operations",
                   "--observer", "design", "--slot", SLOT]
        for payload in ("{", "null", "[]", "{}", json.dumps(dict(state="idle", slot=SLOT)),
                        json.dumps(dict(state="idle", slot=SLOT, cutoff_at=42))):
            with self.subTest(payload=payload):
                proc = subprocess.run(command, input=payload, capture_output=True, text=True,
                                      timeout=10)
                self.assertEqual(proc.returncode, 1)
                self.assertEqual(proc.stderr, "")
                self.assertEqual(json.loads(proc.stdout)["action"], "hold")


if __name__ == "__main__":
    unittest.main()
