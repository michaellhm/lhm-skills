"""Read-only consistency check for a host's Persistent Work watch snapshot.

The caller supplies independently verified identities. No authentication,
scheduling, reservation, authority or changes to the host ledger here.
"""
import argparse
import json
import sys
from datetime import datetime, timezone, timedelta


class Hold(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise Hold(reason)


def timestamp(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(stamp.utcoffset() is not None, "time needs timezone")
    return stamp


def check(role, actor, manager, observer, snapshot, now, *, slot=None, key=None,
          monitor=None, worker=None, tasks=None, deadline=None):
    require(isinstance(snapshot, dict), "missing watch status")
    require(role in ("oversight", "cto", "worker"), "unknown role")
    identities = [manager, observer, actor]
    require(all(isinstance(x, str) and x.isprintable() and x.strip() == x and x
                for x in identities), "missing identity")
    require(manager != observer, "manager cannot supervise itself")
    require(actor == dict(oversight=observer, cto=manager, worker=worker)[role],
            "wrong host thread")
    state = snapshot.get("state")
    require(state in ("inactive", "idle", "waiting", "due", "done", "expired",
                      "exhausted", "held", "failed", "cancelled", "no-progress"),
            "unknown watch status")
    receipt = dict(role=role, state=state, actor=actor, manager=manager)
    if role == "oversight":
        return dict(receipt, action="inspect-only")
    require(isinstance(slot, str) and slot and snapshot.get("slot") == slot,
            "shift mismatch")
    start, cutoff = timestamp(slot), timestamp(snapshot["cutoff_at"])
    require(start <= now < cutoff, "outside shift")
    ordinal = snapshot["ordinal"]
    require(type(ordinal) is int, "invalid ordinal")
    if state == "idle":
        require(role == "cto" and ordinal == 0 and not any(
            x is not None for x in (key, monitor, worker, tasks, deadline)),
            "no active assignment")
        return dict(receipt, action="plan-only", slot=slot)
    require(1 <= ordinal <= 3, "invalid handover")
    require(isinstance(tasks, list) and tasks and all(
        isinstance(t, str) and t.isprintable() and t.strip() == t and t for t in tasks)
        and len(set(tasks)) == len(tasks), "invalid task list")
    for name, value in (("dispatch_key", key), ("monitor_id", monitor), ("thread_id", worker)):
        require(isinstance(value, str) and value.isprintable() and value.strip() == value
                and value and snapshot.get(name) == value, "mismatched " + name)
    require(worker not in (manager, observer), "worker cannot be its own manager or observer")
    require(snapshot.get("task_ids") == tasks, "task mismatch")
    receipt.update(slot=slot, ordinal=ordinal, key=key, monitor=monitor, worker=worker, tasks=tasks)
    if state == "done":
        require(role == "cto" and snapshot.get("can_advance") is True and ordinal < 3
                and now < timestamp(snapshot["expires_at"])
                and now + timedelta(minutes=10) <= cutoff,
                "cannot advance")
        return dict(receipt, action="review-before-advance")
    require(state in ("waiting", "due"), "stopped watch")
    end = min(timestamp(snapshot["expires_at"]), cutoff)
    require(now < timestamp(deadline) <= end, "deadline elapsed or outside watch")
    return dict(receipt, action="assigned-work-only" if role == "worker" else "supervise",
                deadline=deadline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("oversight", "cto", "worker"))
    for field in ("actor", "manager", "observer", "slot", "key", "monitor", "worker", "deadline"):
        parser.add_argument("--" + field, required=field in ("actor", "manager", "observer"))
    parser.add_argument("--tasks", nargs="+")
    try:
        args = parser.parse_args()
        reply = check(**vars(args), snapshot=json.load(sys.stdin), now=datetime.now(timezone.utc))
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError) as exc:
        print(json.dumps(dict(action="hold", reason=str(exc) if isinstance(exc, Hold)
                              else "missing or invalid status or inputs")))
        return 1
    print(json.dumps(reply))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
