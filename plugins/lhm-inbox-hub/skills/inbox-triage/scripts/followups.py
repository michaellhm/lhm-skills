"""Read a JSON array of verified outcome records from stdin. Return proposals only."""
import json
import sys
from datetime import date, timedelta

LABELS = {"reply": "Michael-Needs-Reply", "decision": "Michael-Needs-Decision",
          "work": "Michael-Active-Work", "waiting": "Michael-Waiting-On"}


def _review(row, today):
    if row.get("protected") is not False:
        return {"action": "skip"}
    out = {"key": row["key"], "threads": sorted(set(row["threads"])),
           "tasks": sorted(set(row["tasks"]))}
    if not out["threads"] or len(out["tasks"]) > 1 or row.get("verified") is not True:
        return dict(out, action="reconcile")
    state = row["state"]
    if state == "closed":
        if row.get("delivered") is True and row.get("open_items") == 0:
            return dict(out, action="archive preview")
        return dict(out, action="reconcile")
    if state not in LABELS:
        return dict(out, action="reconcile")
    if state == "work" and not out["tasks"]:
        return dict(out, action="propose task link")
    if state != "waiting":
        return dict(out, action=state, label=LABELS[state])
    if not row.get("sent") or not row.get("waiting_for"):
        return dict(out, action="reconcile")
    sent = date.fromisoformat(row["sent"])
    count = row.get("reminders")
    if sent > today or type(count) is not int or count < 0:
        return dict(out, action="reconcile")
    out.update(label=LABELS[state], waiting_for=row["waiting_for"])
    # A promised date is inclusive. The earliest overdue check is the next day.
    due = sent + timedelta(days=5)
    if row.get("promised"):
        promised = date.fromisoformat(row["promised"])
        if promised < sent:
            return dict(out, action="reconcile")
        due = promised + timedelta(days=1)
    if row.get("defer_until"):
        due = max(due, date.fromisoformat(row["defer_until"]))
    out["check"] = due.isoformat()
    if row.get("pending") or today < due:
        return dict(out, action="hold")
    if count >= 2:
        return dict(out, action="review channel or park")
    return dict(out, action=f"prepare reminder {count + 1}")


def review(row, today):
    try:
        return _review(row, today)
    except (TypeError, KeyError, ValueError, OverflowError):
        return {"key": row["key"], "action": "reconcile"}


def plan(rows, today):
    """Conflicting snapshots require reconciliation, even if presented out of order."""
    groups = {}
    for row in rows:
        key = row["key"]
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Missing outcome key")
        if key in groups and groups[key] != row:
            groups[key] = None
        else:
            groups[key] = row
    return [review(row, today) if row else {"action": "reconcile", "key": key}
            for key, row in groups.items()]


if __name__ == "__main__":
    print(json.dumps(plan(json.load(sys.stdin), date.fromisoformat(sys.argv[1]))))
