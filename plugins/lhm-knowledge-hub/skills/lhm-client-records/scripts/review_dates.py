"""Calendar checkpoints for one verified review round. No external actions."""
import argparse
from datetime import date, timedelta
import json


def plan(today, strategy=None, approval=None, sent=None, closed=False, hold_until=None,
         recorded=(), internal=False, owner=None, forecast=None, blocked=False):
    def window(start, weeks):
        return [start + timedelta(weeks=w) for w in weeks] if start else []

    if any(d and d > today for d in (strategy, approval, sent)):
        raise ValueError("Use observed dates only")
    if internal and not owner:
        raise ValueError("Identify the internal decision owner")
    overall = window(strategy, (6, 8))
    delivery = window(approval, (4, 6))
    ends = [w[-1] for w in (overall, delivery) if w]
    overdue = bool(ends and today > min(ends))
    risk = bool(ends and forecast and forecast > min(ends))
    health = ("blocked" if blocked else "off track" if overdue else
              "at risk" if risk else "on track" if forecast and delivery and overall
              else "unverified")
    result = dict(overall=overall, delivery=delivery, health=health, review=[], preview=None)
    if closed or not sent:
        return result
    checkpoints = (7,) if internal else (7, 14, 21)
    due = {day: sent + timedelta(days=day) for day in checkpoints}
    result["review"] = list(due.values())
    reached = [d for d in checkpoints if due[d] <= today]
    if not reached or (hold_until and today <= hold_until):
        return result
    day = max(reached)
    if any(d >= day for d in recorded):
        return result
    people = [owner] if internal else ["Michael", "Kristalyn", "Aiya"]
    if day == 21:
        people.append("Marlon")
    result["preview"] = dict(day=day, people=people, urgent=day == 21)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("today", "strategy", "approval", "sent", "forecast", "hold-until"):
        parser.add_argument("--" + field, type=date.fromisoformat, required=field == "today")
    for field in ("closed", "internal", "blocked"):
        parser.add_argument("--" + field, action="store_true")
    parser.add_argument("--owner")
    parser.add_argument("--recorded", nargs="*", type=int, choices=(7, 14, 21), default=[])
    print(json.dumps(plan(**vars(parser.parse_args())), default=str, indent=2))
