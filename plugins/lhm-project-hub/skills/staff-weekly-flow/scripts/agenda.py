"""Assemble one private Monday agenda from reviewed facts. No readers or writers."""
import json
import re
import sys
from datetime import date, timedelta
from urllib.parse import urlsplit

SECTIONS = {
    "delivery": ("Meetings", "Web projects", "Waiting on clients",
                 "BasicOps shortlist", "Google Ads"),
    "coordination": ("Waiting on clients", "Carryover to check", "Article marketing",
                     "Onboarding", "Web projects", "BasicOps follow-ups"),
}

PROMPT = ("$staff-weekly-flow Plan the week with me using the agenda below. Refresh my "
          "commitments and boards. Ask about capacity first, then help me choose what fits "
          "and pick a day for each item. Preview moves and dates. After I approve, update "
          "my weekly list, leave shared cards in place and save my commitments in Obsidian.")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def line(value):
    check(isinstance(value, str) and value.strip() and len(value.splitlines()) == 1
          and not any(c in value for c in "[]<>") and "://" not in value,
          "Use a short plain-text fact and a separate verified task link")
    return value.strip()


def agenda(data):
    person = data["person"]
    check(person and person == data["verified_person"], "Resolve participant first")
    week = date.fromisoformat(data["monday"])
    cutoff = date.fromisoformat(data["cutoff"])
    check(week.weekday() == 0, "Expected Monday")
    groups = {name: [] for name in SECTIONS[data["role"]]}
    seen = {}
    for row in data["items"]:
        check(row["for"] == person and row["access_checked"] is True, "Wrong audience")
        check("day" not in row and "accepted" not in row, "Choose days only in planning")
        group = row["group"]
        check(group in groups, "Check profile and section")
        label, text = line(row["label"]), line(row["text"])
        url = row.get("url")
        if url:
            parts = urlsplit(url)
            check(parts.scheme == "https" and parts.netloc == "app.basicops.com"
                  and data["workspace"].isdigit() and parts.path == "/" + data["workspace"]
                  and not parts.fragment and re.fullmatch(r"l=[A-Za-z0-9_-]+", parts.query),
                  "Only verified workspace task links")
        key = line(row["outcome"])
        if key in seen:
            check(seen[key] == row, "Reconcile conflicting evidence before briefing")
            continue
        seen[key] = row
        groups[group].append({"label": label, "text": text, "url": url})
    check(all(groups.values()), "Disclose missing coverage in its own section")
    return {"monday": str(week), "friday": str(week + timedelta(days=4)),
            "cutoff": str(cutoff), "future_example": cutoff < week,
            "sections": groups, "prompt": PROMPT, "writes": []}


if __name__ == "__main__":
    try:
        print(json.dumps(agenda(json.load(sys.stdin)), ensure_ascii=False, indent=2))
    except (KeyError, ValueError, AttributeError, TypeError) as exc:
        raise SystemExit(f"Hold for review: {exc}") from None
