"""One participant at a time. Normalised evidence in, private planning preview out."""
import json
import re
import sys
from datetime import date, timedelta
from urllib.parse import urlsplit


def monday(key):
    year, week = key.split("-W")
    day = date.fromisocalendar(int(year), int(week), 1)
    if key != f"{int(year):04d}-W{int(week):02d}":
        raise ValueError("Use YYYY-Www")
    return day


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        require(isinstance(key, str) and key.strip(), "Missing stable ID")
        require(key not in result or result[key] == row, "Conflicting records, refresh evidence")
        result[key] = row
    return result


def preview(data):
    actor = data["person"]
    require(isinstance(actor, str) and actor and data["verified_person"] == actor,
            "Resolve authenticated person or authorised review subject")
    start = monday(data["week"])
    previous = data["last_confirmed"]
    if previous is not None:
        require(monday(previous["week"]) < start and previous["person"] == actor,
                "Wrong prior person or week")
    require(isinstance(data["workspace"], str) and data["workspace"].isdigit(), "Missing workspace")
    sections = data["weekly_sections"]
    require(isinstance(sections, list) and sections and all(isinstance(s,str) and s for s in sections)
            and isinstance(data["inbox"], str) and data["inbox"] and data["inbox"] not in sections,
            "Verify the personal section map")
    tasks = index(data["tasks"], "id")
    for t in tasks.values():
        url = urlsplit(t["url"])
        require(t["owner"] == actor and t["access_checked"] is True
                and url.netloc == "app.basicops.com" and url.scheme == "https"
                and url.path == "/" + data["workspace"] and re.fullmatch(r"l=[A-Za-z0-9_-]+", url.query)
                and t["board"] in ("personal", "web", "onboarding"), "Scope or task link mismatch")
    require(len({t["url"] for t in tasks.values()}) == len(tasks), "Check duplicate task links")
    commitments = index(previous["rows"], "id") if previous else {}
    results, finished = [], set()
    for cid, c in commitments.items():
        require(isinstance(c["tasks"],list) and all(isinstance(k,str) and k for k in c["tasks"]), "Invalid task IDs")
        ids = set(c["tasks"])
        require(ids and c["accepted"] is True, "Prior record must contain confirmed commitments only")
        states = {k: tasks[k]["status"] if k in tasks else "Unknown" for k in sorted(ids)}
        closed = {k for k, v in states.items() if v == "Complete"}
        finished.update(closed)
        result = "review outstanding"
        if "Unknown" in states.values():
            result = "missing evidence"
        elif closed == ids:
            result = "verified outcome" if c.get("finish_verified") is True and c.get("proof") else "board complete"
        elif any(v in ("On Hold", "Blocked") for v in states.values()):
            result = "held or blocked"
        elif closed:
            result = "partial"
        results.append(dict(id=cid, status=result, tasks=states))
    days = {str(start + timedelta(days=n)): [] for n in range(5)}
    placements, help_needed, used = [], [], set()
    for choice in index(data["choices"], "outcome").values():
        key, when = choice["task"], choice["day"]
        require(key not in used and when in days and key in tasks, "Duplicate, missing or outside planning week")
        used.add(key)
        t = tasks[key]
        require(type(choice["accepted"]) is bool, "Confirm candidate or commitment")
        require(t["status"] in ("Accepted", "New", "In Progress")
                and choice["ready"] is True, "Exclude unresolved or inactive work")
        days[when].append(key)
        route = "candidate only"
        if choice["accepted"] is True:
            if t["board"] != "personal" or t["nested"] is not False:
                route = "link in place"
            elif t["section"] in data["weekly_sections"]:
                route = "already weekly"
            elif t["section"] == data["inbox"] and choice.get("destination") in data["weekly_sections"]:
                route = "preview move"
            else:
                route = "confirm section"
        placements.append(dict(task=key, day=when, route=route, url=t["url"],
                               destination=choice.get("destination") if route == "preview move" else None))
        if choice.get("help"):
            help_needed.append(key)
    limits = data.get("day_limits", {})
    for day, items in days.items():
        if day in limits:
            require(type(limits[day]) is int and limits[day] >= 0, "Invalid capacity")
    return dict(week=data["week"], prior_week=previous["week"] if previous else None,
                confirmed=len(commitments) if previous else None, results=results,
                unique_tasks_marked_complete=len(finished) if previous else None,
                verified_outcomes=sum(r["status"] == "verified outcome" for r in results) if previous else None,
                proposed=len(placements), chosen=sum(p["route"]!="candidate only" for p in placements),
                days=days, placements=placements, help_requested=help_needed,
                capacity_review=[d for d, ks in days.items() if ks and (d not in limits or len(ks) > limits[d])],
                writes=[])


if __name__ == "__main__":
    try:
        print(json.dumps(preview(json.load(sys.stdin)), indent=2))
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        raise SystemExit(f"Hold for review: {exc}") from None
