"""Deterministic, read-only reconciliation of normalised evidence. JSON stdin/stdout only."""

import json
import sys
from datetime import date, timedelta

KEY = ("participant", "client", "task", "outcome")
EVENTS = {"sent", "verified_work", "draft", "ack", "reported", "prepared",
          "running", "unknown", "bounce", "reply", "blocked", "deferred"}
TARGETS = ("receipt", "handoff", "waiting", "project_note")


def identity(row):
    parts = tuple(row.get(field) for field in KEY)
    if not all(isinstance(p, str) and p.strip() for p in parts):
        raise ValueError("Missing participant, client, task ID or outcome")
    return parts


def gate_state(row):
    """Require evidence for every applicable prerequisite, including any exception."""
    if row.get("workflow") != "onboarding" and "gates" not in row:
        return None
    gates = row.get("gates")
    if not isinstance(gates, list) or not gates or row.get("scope_checked") is not True:
        return "verify onboarding scope"
    required = row.get("required_gates")
    if (not isinstance(required, list) or not required
            or not all(isinstance(k, str) and k.strip() for k in required)
            or len(set(required)) != len(required)
            or [g.get("name") if isinstance(g, dict) else None for g in gates] != required):
        return "verify onboarding scope"
    for gate in gates:
        if not isinstance(gate, dict) or gate.get("state") == "conflicting":
            return "conflict"
        if (gate.get("state") not in ("verified", "exception")
                or gate.get("current") is not True
                or not all(isinstance(gate.get(k), str) and gate[k].strip()
                           for k in ("name", "owner", "source_url", "basis"))):
            return "verify onboarding gate"
        if gate["state"] == "exception" and gate.get("authorised") is not True:
            return "verify onboarding exception"
    return None


def proposal(row):
    """One current snapshot per outcome. Never infer an approval from a match."""
    event = row.get("event")
    result = dict(zip(KEY, identity(row)))
    actions = result["propose"] = []
    result["state"] = "verify"
    if event not in EVENTS:
        raise ValueError("Unknown event")
    if event == "sent" and row.get("draft_approval") is not True:
        result["warning"] = "Exact email approval not evidenced. Never resend."
    if row.get("deferred") is True or event == "deferred":
        result["state"] = "parked"
        return result
    if row.get("deferred", False) is not False:
        return result
    if row.get("current") is not True or row.get("matched") is not True:
        return result
    hold = gate_state(row)
    if row.get("conflicting", False) is not False or hold:
        result["state"] = "conflict" if row.get("conflicting", False) is not False else hold
        return result
    if event not in ("sent", "verified_work"):
        result["state"] = {"reply": "review reply", "bounce": "delivery failed",
                           "reported": "recover evidence", "unknown": "verify"}.get(event, event)
        return result
    if not all(isinstance(row.get(k), str) and row[k].strip()
               for k in ("source_id", "source_url", "task_url")):
        return result
    if row.get("verified") is not True:
        return result
    if event == "sent" and (row.get("recipient_match") is not True or
                            row.get("deliverable_match") is not True):
        return result
    targets = row.get("targets", {})
    if not isinstance(targets, dict) or set(targets) - set(TARGETS):
        raise ValueError("Unexpected destination")
    if any(v not in ("present", "missing", "unknown") for v in targets.values()):
        raise ValueError("Invalid destination state")
    result["evidence"] = row["source_url"]
    result["task_url"] = row["task_url"]
    if row.get("checks_passed") is not True:
        result["state"] = "verify remaining checks"
        return result
    result["state"] = "delivered"
    if row.get("task_status") not in ("New", "Accepted", "In Progress", "Complete"):
        result["state"] = "verify task disposition"
        return result
    if targets.get("receipt") == "missing":
        actions.append("receipt")
    if (row["task_status"] != "Complete" and row.get("scope_done") is True
            and targets.get("receipt") in ("present", "missing")):
        actions.append("complete after receipt readback")
    if targets.get("handoff") == "missing" and row.get("separate_task_verified") is True:
        actions.append("handoff")
    if row.get("waiting_on"):
        result["state"] = "waiting"
        result["waiting_on"] = row["waiting_on"]
        if row.get("agreed_check"):
            result["internal_check"] = date.fromisoformat(row["agreed_check"]).isoformat()
        elif event == "sent" and row.get("sent_local_date"):
            sent = date.fromisoformat(row["sent_local_date"])
            result["internal_check"] = (sent + timedelta(days=5)).isoformat()
        if targets.get("waiting") == "missing" and result.get("internal_check"):
            actions.append("waiting")
    if targets.get("project_note") == "missing":
        actions.append("project_note")
    if "unknown" in targets.values():
        result["gap"] = "Unverified destinations skipped"
    return result


def reconcile(rows):
    """Group repeated snapshots. Conflicting evidence requires a fresh provider read."""
    grouped = {}
    for row in rows:
        key = identity(row)
        grouped.setdefault(key, []).append(row)
    results = []
    for key, copies in grouped.items():
        if any(c != copies[0] for c in copies[1:]):
            results.append(dict(zip(KEY, key), state="conflict", propose=[]))
        else:
            results.append(proposal(copies[0]))
    for item in results:
        item["confidence"] = ("Conflicting" if item["state"] == "conflict" else
                              "Verified" if item["state"] in ("delivered", "waiting") else
                              "Reported" if item["state"] == "recover evidence" else "Unverified")
    # Separate milestones can share a parent. Never offer duplicate closures
    # or close one while another known obligation on that task remains open.
    for item in results:
        close = "complete after receipt readback"
        if close in item["propose"] and any(
            other is not item and other["task"] == item["task"]
            and other["participant"] == item["participant"] for other in results
        ):
            item["propose"].remove(close)
            item["gap"] = "Check all outcomes on this task before closure"
    return results


if __name__ == "__main__":
    try:
        batch = json.load(sys.stdin)
        if not isinstance(batch, list) or not all(isinstance(r, dict) for r in batch):
            raise ValueError("Expected an array of snapshots")
        print(json.dumps(reconcile(batch), ensure_ascii=False))
    except (ValueError, TypeError) as exc:
        sys.exit(f"Invalid reconciliation input: {exc}")
