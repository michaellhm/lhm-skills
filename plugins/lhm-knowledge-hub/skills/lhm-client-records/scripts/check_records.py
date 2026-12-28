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
        "Access register": "System or asset|Location|Owner|Access or status|Last verified|Evidence or next check",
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


OUTCOMES = {
    9: ["Feedback", "Brain decision", "Polish"],
    11: ["Whole site", "Security", "Build"],
    12: ["Redirects", "Search", "Tags", "Event receipt", "Conversion",
         "Exclusions", "Duplicates", "Contact", "Mobile", "Retest"],
    13: ["Client approval", "Authority", "Recovery"],
    15: ["24 hours", "Two weeks"],
    17: ["Day 30", "Day 60", "Day 90"],
}
SKILL_PHASES = {
    9: ("lhm-project-hub:client-update", "lhm-astro-hub:update-content-brain"),
    11: ("lhm-wordpress-hub:astro-security-audit",),
    12: ("lhm-wordpress-hub:site-launch-qa",),
    15: ("lhm-wordpress-hub:post-launch-redirect-review",),
}
EXCEPTION = r"(?:Not applicable|Deferred|Unverified) · "
ROUTE = re.compile(r"`[a-z0-9-]+:[a-z0-9-]+`")


def check_phase(number, name, body, issues, astro):
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if len(lines) == 1 and re.fullmatch(EXCEPTION + r"\S.+", lines[0]):
        if lines[0].count(" · ") == 1:
            return  # Whole-phase exception, not a single excluded outcome.
    if number not in OUTCOMES:
        if not re.search(r"^(?:- \[[ xX]\] |" + EXCEPTION + r")\S", body, re.M):
            issues.append(name + " needs checks or an explicit exception")
        return
    if number in SKILL_PHASES and not ROUTE.search(body):
        issues.append(name + " needs an explicit plugin:skill reference in backticks")
    if astro:
        for route in SKILL_PHASES.get(number, ()):
            if f"`{route}`" not in body:
                issues.append(f"{name} needs {route} for Astro")
    for label in OUTCOMES[number]:
        pattern = (r"(?:- \[[ xX]\] [^·]+ · |" + EXCEPTION + ")"
                   + re.escape(label) + r" · \S.+")
        if sum(bool(re.fullmatch(pattern, line)) for line in lines) != 1:
            issues.append(f"{name} needs one separate outcome for {label}")


def cells(row):
    return [s.strip() for s in re.split(r"(?<!\\)\|", row.strip()[1:-1])]


MIGRATION_REGISTERS = {
    "WordPress changes": "Source change|Astro state|Brain state|Verification and owner",
    "Page reconciliation": "Path or collection|Plan and changes|Review register|Preview evidence|Decision or next check",
}


def check_migration(part, issues):
    blocks = re.split(r"^### (.+?)\s*$", part, flags=re.M)
    names = blocks[1::2]
    for title, spec in MIGRATION_REGISTERS.items():
        if names.count(title) != 1:
            issues.append("Include one " + title + " register under Next actions")
        else:
            check_table(title, blocks[2::2][names.index(title)], spec, issues)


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
            for idx, (phase, content) in enumerate(zip(parts[1::2], parts[2::2]), 1):
                check_phase(idx, phase, content, issues, bool(re.search(r"\bastro\b", intro, re.I)))
        if role == "migration" and name == "Next actions":
            if all(re.search(r"\b" + word + r"\b", intro, re.I) for word in ("astro", "wordpress")):
                check_migration(part, issues)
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
        if name == "Access register" or (role == "profile" and name == "Business"):
            keys = [cells(line)[0].casefold() for line in part.splitlines()
                    if line.strip().startswith("|") and line.strip().endswith("|")][2:]
            if name == "Access register" and len(keys) != len(set(keys)):
                issues.append("Name the individual asset, account or environment in each register row")
            if role == "profile":
                for key in ("services", "programmes", "differentiators", "sources"):
                    if key not in keys:
                        issues.append("Business needs a sourced row for " + key)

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
