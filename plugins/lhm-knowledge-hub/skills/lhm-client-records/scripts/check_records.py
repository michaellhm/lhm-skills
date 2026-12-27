"""Read-only layout checks. No client data is emitted or written."""
import argparse
import re
from pathlib import Path

# Required H2s and table headers. None means prose, [] means a checklist.
LAYOUTS = {
    "overview": {
        "People and scope": "Role|Person|Responsibility",
        "Websites and access": "System|Location|Owner or access",
        "Accounts and measurement": "Account|Identifier or link|Verification",
    },
    "profile": {
        "Business at a glance": "Topic|Detail",
        "Locations and contact": "Location|Services|Contact and hours|Booking or listing",
    },
    "goals": {
        "Outcomes": "Service|Outcome|Measure|Target or status",
        "Measurement notes": None,
    },
    "current": {
        "Active projects and support": "Work|Stage|Next owner|Next action|Checklist or task",
        "Waiting on the client": "Waiting for|Last verified contact|Follow-up owner|Next check|Evidence",
        "Internal blockers": "What needs resolving|Owner|What it affects|What can continue|Evidence",
        "Recently completed · last 30 days": "Date|Result|Client communication|Record",
    },
    "onboarding": {
        "Readiness": "Phase|Verified|Open or excluded|Owner",
        "Checks": [],
    },
    "website": {
        "Delivery status": "Milestone|State|Owner|Evidence or next step",
        "Next actions": [],
        "Customer journeys": "Route|Expected result|Evidence or gap",
        "Release and recovery": [],
        "Handover and reviews": [],
    },
}


def cells(row):
    return [s.strip() for s in re.split(r"(?<!\\)\|", row.strip()[1:-1])]


def check(role, text):
    issues = []
    front = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not front or any(not re.search(r"^" + key + r":[ \t]*\S", front[1], re.M)
                        for key in ("type", "created", "updated")):
        issues.append("Check frontmatter type, created and updated")
    body = text[front.end():] if front else text
    active = re.split(r"^## History\s*$", body, maxsplit=1, flags=re.M)[0]
    if re.search(r"^#{2,6} .*?\b(?:20\d\d-\d\d-\d\d|\d{1,2} [A-Za-z]+ 20\d\d)\b", active, re.M):
        issues.append("Move dated log headings below History")
    blocks = re.split(r"^## (.+?)\s*$", body, flags=re.M)
    intro, names = blocks[0], blocks[1::2]
    layout = LAYOUTS[role]
    if names not in (list(layout), list(layout) + ["History"]):
        issues.append("Use ordered H2s: " + " / ".join(layout) + " / optional History last")
    if len(re.findall(r"^# ", body, re.M)) != 1:
        issues.append("Keep a single title")
    if not re.sub(r"^# .*", "", intro, flags=re.M).strip() or len(intro) > 900:
        issues.append("Lead with a short current answer")
    if role == "current" and "onboarding" not in intro.lower():
        issues.append("Show onboarding above the four tables")
    if role == "website" and not re.search(r"(?i)\b(live|production|staging|preview|launch)\b", intro):
        issues.append("State the release position in the opening")
    for name, part in zip(names, blocks[2::2]):
        if name == "History":
            if re.search(r"^\s*- \[ \] ", part, re.M):
                issues.append("Resolve duplicate task checkboxes in History")
            continue
        if name not in layout:
            continue
        spec = layout[name]
        if not part.strip():
            issues.append(name + " is empty")
        if spec is None:
            continue
        if spec == []:
            n = len(re.findall(r"^- \[[ xX]\] \S", part, re.M))
            if not n or (role == "onboarding" and n != 7):
                issues.append(name + " needs " + ("seven top-level checks" if role == "onboarding" else "checkboxes"))
            continue
        header = spec.split("|")
        rows = [cells(r) for r in part.splitlines() if r.strip().startswith("|") and r.strip().endswith("|")]
        if len(rows) < 3 or rows[0] != header or any(len(r) != len(header) or not all(r) for r in rows):
            issues.append(name + " needs populated rows under " + spec)
        elif not all(re.fullmatch(r":?-{3,}:?", x) for x in rows[1]):
            issues.append(name + " needs a Markdown table separator")
        if len(re.findall(r"^ *\|", part, re.M)) != len(rows):
            issues.append(name + " has an incomplete table row")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=LAYOUTS)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    if not args.file.is_file():
        parser.error("No file found. Check aliases and existing records.")
    result = check(args.role, args.file.read_text(encoding="utf-8-sig"))
    print(args.role + ": " + ("\n".join(result) if result else "layout OK; verify facts separately"))
    raise SystemExit(bool(result))
