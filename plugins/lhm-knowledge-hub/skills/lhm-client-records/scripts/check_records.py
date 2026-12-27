"""Read-only layout checks. No client data is emitted or written."""
import argparse
import re
from pathlib import Path

# Required H2s and table headers. None means prose, [] means a checklist.
LAYOUTS = {
    "overview": {
        "Business": "Field|Details",
        "People": "Role|Person|Responsibility",
        "Engagement": "Service|Status|LHM owner|Project",
        "Google Ads": "Field|Details",
        "Google Analytics": "Field|Details",
        "Google Search Console": "Field|Details",
        "Other platforms": "Platform|Account or purpose|Access",
        "Website": "Field|Details",
        "Development": "Field|Details",
        "Infrastructure": "Field|Details",
        "Brain": "Field|Details",
        "Working files": "Resource|Location",
    },
    "profile": {
        "Business": "Topic|Detail",
        "Locations": "Location|Services|Contact and hours|Booking or listing",
        "Marketing context": "Topic|Detail",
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
        "Onboarding and readiness": "Requirement|Status|Owner|Link",
        "Outcome and scope": None,
        "Current position": "Field|Current position",
        "Project checklist": [],
        "Decisions and evidence": "Date|Decision|Owner|Evidence",
        "Completion and handover": [],
    },
    "handover": {
        "Client guide": [],
        "Developer guide": [],
        "Acceptance": None,
    },
    "migration": {
        "Delivery status": "Milestone|State|Owner|Evidence or next step",
        "Next actions": [],
        "Customer journeys": "Route|Expected result|Evidence or gap",
        "Release and recovery": [],
        "Handover and reviews": [],
    },
}


PHASES = [
    "Strategy and planning",
    "Existing website baseline",
    "Homepage prototype",
    "Remaining prototypes",
    "Client prototype approval",
    "Astro handover",
    "Astro development",
    "Initial content rollout",
    "Client review and feedback",
    "Remaining website rollout",
    "Astro security and final polish",
    "SEO and QA",
    "Ready to launch",
    "Launch",
    "Post-launch verification",
    "Client handover",
    "Reporting and strategy"
]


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
    if role in ("website", "migration") and not re.search(r"(?i)\b(live|production|staging|preview|launch)\b", intro):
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
        if role == "website" and name == "Project checklist":
            parts = re.split(r"^### (.+?)\s*$", part, flags=re.M)
            if parts[1::2] != [f"{i}. {phase}" for i, phase in enumerate(PHASES, 1)]:
                issues.append("Use all 17 website phases in order from references/website.md")
            for phase, content in zip(parts[1::2], parts[2::2]):
                if not re.search(r"^(?:- \[[ xX]\] |(?:Unverified|Deferred|Not applicable) · )\S", content, re.M):
                    issues.append(phase + " needs checks or an explicit exception")
        if spec == []:
            n = len(re.findall(r"^- \[[ xX]\] \S", part, re.M))
            if not n or (role == "onboarding" and n != 7):
                issues.append(name + " needs " + ("seven top-level checks" if role == "onboarding" else "checkboxes"))
            continue
        if role == "website" and name == "Current position":
            first, sep, rounds = part.partition("### Client review rounds")
            expected = "Round and version|Handoff and request|Response and next action|Calendar checks"
            if not sep:
                issues.append("Include Client review rounds, even if no handoff is verified")
            else:
                check_table("Client review rounds", rounds, expected, issues)
            part = first
        check_table(name, part, spec, issues)
    return issues


def check_table(name, part, spec, issues):
    header = spec.split("|")
    rows = [cells(r) for r in part.splitlines() if r.strip().startswith("|") and r.strip().endswith("|")]
    if len(rows) < 3 or rows[0] != header or any(len(r) != len(header) or not all(r) for r in rows):
        issues.append(name + " needs populated rows under " + spec)
    elif not all(re.fullmatch(r":?-{3,}:?", x) for x in rows[1]):
        issues.append(name + " needs a Markdown table separator")
    if len(re.findall(r"^ *\|", part, re.M)) != len(rows):
        issues.append(name + " has an incomplete table row")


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
