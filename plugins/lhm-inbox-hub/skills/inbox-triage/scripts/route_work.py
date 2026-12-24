"""Offline planning only. One trusted, verified snapshot per run. No I/O except JSON."""
import json
import sys
from datetime import date

OWNERS = {"michael", "josephine", "kristalyn", "aiya", "jaimee"}
STATES = {"urgent", "decision", "reply", "quick", "work", "waiting", "info", "closed"}


def day(s):
    d = date.fromisoformat(s)
    if s != d.isoformat():
        raise ValueError("Use Melbourne YYYY-MM-DD")
    return d


def require(ok):
    if not ok:
        raise ValueError("Incomplete or contradictory snapshot. Reconcile before routing.")


def plan(data):
    today = day(data["today"])
    require(data["identity_checked"] is True)
    slots, checked_days = {}, set()
    for item in data["days"]:
        d = day(item["date"])
        cap, booked = item["capacity"], item["booked"]
        require(type(cap) is int and type(booked) is int and min(cap, booked) >= 0 and d not in checked_days)
        checked_days.add(d)
        if d > today and d.weekday() < 5:
            slots[d] = min(cap, 3 if d.weekday() == 4 else 5) - booked
    seen, routes, pending = {}, [], []
    for r in data["mail"]:
        k = r["outcome"]
        require(isinstance(k, str) and k.strip())
        if k in seen:
            require(seen[k] == r)
            continue
        seen[k] = r
        out = {"outcome": k, "route": "review"}
        routes.append(out)
        if r.get("protected") is not False:
            out["route"] = "exclude"
            continue
        owner, state = r.get("owner"), r.get("state")
        if r.get("verified") is not True or owner not in OWNERS or state not in STATES:
            continue
        out["owner"] = owner
        if state == "closed":
            out["route"] = "archive preview" if r.get("closure_verified") is True else "review"
        elif state == "waiting":
            out["route"] = "waiting"
        elif state == "urgent" and r.get("impact_verified") is True:
            out["route"] = "interrupt proposal"
            out["tradeoff"] = r.get("displace") or "confirm capacity or displacement"
        elif owner != "michael":
            out["route"] = "already owned" if r.get("claimed") else "handoff proposal"
        elif state in ("quick", "reply"):
            out["route"] = "email desk"
        elif state == "info":
            out["route"] = "record preview"
        elif state == "work":
            if r.get("scheduled"):
                out["route"] = "keep current plan"
            elif r.get("lookup") in ("unique", "absent"):
                out["task"] = "reuse" if r["lookup"] == "unique" else "propose"
                pending.append((day(r["deadline"]) if r.get("deadline") else date.max, k, r, out))
        else:
            out["route"] = "decision"
    for deadline, _, r, out in sorted(pending):
        earliest = day(r["after"]) if r.get("after") else today
        available = next((d for d in sorted(slots) if earliest <= d <= deadline and slots[d] > 0), None)
        if available:
            slots[available] -= 1
            out.update(route="planned work proposal", proposed_day=str(available))
        else:
            out["route"] = "capacity review"
    return {"mail": routes, "chats": chats(data, today), "writes": []}


def chats(data, today):
    # Only the verified BasicOps schedule can supply a launch candidate.
    if data.get("pins_complete") is not True or data.get("tasks_complete") is not True:
        return [{"action": "hold"}]
    pins = data["task_pins"]  # includes manual task pins, never core role pins
    pinned = {p["thread"] for p in pins}
    require(len(pinned) == len(pins) and all(pinned))
    actions, handled, known = [], set(), set()
    matches = {}
    for row in data["tasks"]:
        if row.get("id") and row.get("outcome"):
            pair = (row["id"], row["outcome"])
            for kind, token in zip(("task", "outcome"), pair):
                require(matches.setdefault((kind, token), row) == row)
    for p in pins:
        if (p.get("created_by_schedule") is True and p.get("finished_verified") is True
                and p.get("idle") is True and p.get("keep") is False):
            actions.append({"action": "unpin", "thread": p["thread"]})
    # Refresh the complete pin inventory before preparing replacements.
    if actions:
        return actions
    room = max(0, 4 - len(pinned))
    for t in data["tasks"]:  # caller supplies verified priority then deadline order
        if not (t.get("verified") is True and t.get("owner") == "michael"
                and t.get("ready") is True and t.get("status") in ("New", "Accepted", "In Progress")
                and t.get("scheduled") == str(today) and t.get("outcome")
                and t.get("id") and t.get("safe_prep") is True):
            continue
        key, task, thread = t["outcome"], t["id"], t.get("thread")
        if key in handled or task in known:
            continue
        handled.add(key)
        known.add(task)
        action = {"task": task, "action": "hold"}
        actions.append(action)
        if t.get("receipt") == "sent":
            action["action"] = "already prepared"
            continue
        if t.get("receipt") != "absent" or t.get("lookup") not in ("unique", "absent"):
            continue
        if t["lookup"] == "unique":
            if not thread or t.get("idle") is not True or t.get("thread_verified") is not True:
                continue
            if any(x.get("thread") == thread for x in actions):
                continue
            action["thread"] = thread
        elif thread:
            continue
        if thread not in pinned:
            if not room:
                action["action"] = "queue"
                continue
            room -= 1
        action["action"] = "resume" if thread else "create"
        action["pin"] = thread not in pinned
    return actions


if __name__ == "__main__":
    try:
        print(json.dumps(plan(json.load(sys.stdin)), indent=2))
    except (KeyError, TypeError, ValueError, AttributeError):
        sys.exit("Hold for verification. No plan produced.")
