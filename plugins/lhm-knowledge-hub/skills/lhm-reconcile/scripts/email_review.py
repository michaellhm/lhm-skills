"""Compare trusted chat evidence to the final outbound payload. Never send or log mail."""
import json
import sys

FIELDS = {"sender", "to", "cc", "bcc", "subject", "body", "links", "attachments",
          "thread", "schedule", "mode"}


def valid(row):
    if not isinstance(row, dict):
        return False
    shown, current = row.get("shown"), row.get("current")
    if not isinstance(shown, dict) or set(shown) != FIELDS or current != shown:
        return False
    if not all(isinstance(shown[k], str) for k in ("sender", "subject", "body", "thread", "schedule")):
        return False
    if not shown["sender"].strip() or not shown["body"].strip():
        return False
    for key in ("to", "cc", "bcc", "links", "attachments"):
        if not isinstance(shown[key], list) or any(
                not isinstance(v, str) or not v.strip() for v in shown[key]):
            return False
    if not shown["to"] or shown["mode"] not in ("new", "reply", "forward"):
        return False
    if shown["mode"] != "new" and not shown["thread"].strip():
        return False
    review, approval = row.get("review_turn"), row.get("approval_turn")
    return (type(review) is int and type(approval) is int and 0 < review < approval
            and row.get("explicit_send") is True and row.get("unused") is True
            and row.get("same_participant_and_chat") is True and row.get("edited") is False)


if __name__ == "__main__":
    try:
        allowed = valid(json.load(sys.stdin))
    except (ValueError, TypeError):
        allowed = False
    print("MATCH" if allowed else "HOLD")
    sys.exit(0 if allowed else 1)
