"""Local, supervised Planned Work register. Never opens a provider or confers authority."""

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from zoneinfo import ZoneInfo

import supervision as gate
from ads_receipt import valid_receipt, valid_rsa_change

ROUTES = {
    "google-ads": {"diagnosis": "check", "action_register": "private"},
    "web-delivery": {
        "brain": "private",
        "brain_qa": "check",
        "rollout": "private",
        "desktop": "check",
        "mobile": "check",
    },
    "strategy": {"sources": "check", "options": "private", "decision": "private"},
}
DEPENDENCIES = {
    "brain_qa": ["brain"],
    "rollout": ["brain_qa"],
    "desktop": ["rollout"],
    "mobile": ["rollout"],
    "options": ["sources"],
    "decision": ["options"],
    "action_register": ["diagnosis"],
}
HANDOFF = ("revision", "qa", "report", "review", "note", "fyi")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def fields(data, names):
    require(
        isinstance(data, dict) and all(gate.text(data.get(k)) for k in names),
        "Expected nonempty " + ", ".join(names),
    )


def new_plan(spec, today, thread):
    fields(spec, ("workshop", "selection"))
    require(spec["workshop"] != thread, "Separate Workshop thread required")
    tasks = {}
    for entry in spec["jobs"]:
        fields(entry, ("task", "client", "outcome", "route", "intent"))
        key, route = entry["task"], entry["route"]
        require(
            key not in tasks and route in ROUTES, "Duplicate parent or unknown route"
        )
        extra = entry.get("required", {})
        require(
            isinstance(extra, dict)
            and all(gate.text(k) and v in gate.KINDS for k, v in extra.items())
            and not set(extra).intersection(set().union(*ROUTES.values())),
            "Invalid or reserved steps",
        )
        steps = {**ROUTES[route], **extra}
        intent = entry["intent"]
        if route == "google-ads":
            require(
                intent in ("review", "implement")
                and (intent == "implement") == ("live" in steps.values()),
                "Ads intent mismatch",
            )
            require(
                isinstance(entry.get("customer"), str)
                and entry["customer"].isascii()
                and entry["customer"].isdigit()
                and len(entry["customer"]) == 10,
                "Use verified ten-digit customer",
            )
        elif route == "web-delivery":
            pages = entry["pages"]
            require(
                intent == "prepare"
                and isinstance(pages, list)
                and pages
                and all(map(gate.text, pages))
                and len(set(pages)) == len(pages),
                "Exact pages required",
            )
        else:
            require(intent == "prepare", "Strategy produces an internal deliverable")
        require(
            route == "google-ads" or "live" not in steps.values(),
            "Separate live release required",
        )
        tasks[key] = dict(
            route=route,
            client=entry["client"],
            outcome=entry["outcome"],
            service="google_ads" if route == "google-ads" else "other",
            intent=intent,
            required=steps,
        )
        if route == "google-ads":
            tasks[key].update(
                customer=entry["customer"],
                ads_scope={k: {} for k, v in steps.items() if v == "live"},
            )
        if route == "web-delivery":
            tasks[key]["pages"] = pages
    require(tasks and gate.text(thread), "Missing queue or thread")
    return dict(
        version=1,
        date=today,
        thread=thread,
        workshop=spec["workshop"],
        selection=spec["selection"],
        order=list(tasks),
        tasks=tasks,
        paused=True,
        generation=0,
    )


def pending(row):
    results = row.get("results", {})
    remaining = [k for k in row["required"] if k not in results]
    held = row.get("holds", {})
    independent = []
    for key in remaining:
        deps = DEPENDENCIES.get(
            key, list(ROUTES[row["route"]]) if key not in ROUTES[row["route"]] else []
        )
        if key not in held and all(d in results for d in deps):
            independent.append(key)
    return remaining, independent


def state(data, release):
    require(data.get("version") == 1, "Legacy register. Use its original checker")
    decision = gate.check(data, data["date"], data["thread"], release)
    result = dict(
        token=digest([data, release]),
        total=decision["total"],
        complete=decision["complete"],
        task=decision["task"],
        action=decision["action"],
    )
    if data["paused"] is not False:
        return dict(result, action="paused")
    if decision["action"] == "await_workshop":
        return dict(result, through=decision["candidate"]["through"])
    # gate.check has validated the release against the whole completed prefix.
    if decision["action"] == "closed":
        return dict(result, monitor="stop", retired=release["through"])
    if not result["task"]:
        return result
    if release and release["next"] == result["task"]:
        result.update(monitor="follow_next", retired=release["through"],
                      release_digest=release["digest"], selection=data["selection"])
    row = data["tasks"][result["task"]]
    result.update(route=row["route"], intent=row["intent"], holds=row.get("holds", {}))
    for key, step in (
        ("brief", "prepare"),
        ("reservation", "reserve"),
        ("ted", "reconcile_ted"),
        ("session", "reconcile_claude"),
        ("context", "verify_context"),
    ):
        if key not in row:
            return dict(result, action=step)
    remaining, ready = pending(row)
    if remaining:
        return dict(
            result,
            action="work" if ready else "blocked",
            remaining=remaining,
            ready=ready,
        )
    if row.get("gaps") != []:
        return dict(result, action="resolve_gaps", gaps=row.get("gaps"))
    missing = [k for k in HANDOFF if k not in row]
    return dict(
        result,
        action="handback" if missing else "reconcile",
        missing=missing or decision["missing"][result["task"]],
    )


def check_binding(scope):
    """Reject incomplete immutable scope before recording it. Authority is checked separately."""
    require(
        scope["channel"] in ("adpulse", "google_ads_api", "ted_ui")
        and re.fullmatch("[0-9]+", scope["campaign_id"]),
        "Invalid campaign or channel",
    )
    change = scope["change"]
    fields(change, ("operation", "target"))
    op = change["operation"]
    if op == "update_rsa_copy":
        require(valid_rsa_change(change), "Invalid RSA substitution")
        return
    fields(change, ("before", "after"))
    pair = change["before"], change["after"]
    target = change["target"]
    if op in ("pause_keyword", "pause_ad_group"):
        pattern = r"[0-9]+~[0-9]+" if op == "pause_keyword" else r"[0-9]+"
        require(
            re.fullmatch(pattern, target) and pair == ("ENABLED", "PAUSED"),
            "Invalid pause",
        )
    elif op == "add_exact_negative":
        require(
            target == scope["campaign_id"]
            and pair == ("ABSENT", "PRESENT")
            and change.get("match") == "EXACT"
            and gate.text(change.get("term")),
            "Invalid exact negative",
        )
    elif op == "exclude_url":
        require(
            pair[0] != pair[1] and gate.text(change.get("url", target)),
            "Invalid exclusion",
        )
    else:
        raise ValueError("Unsupported operation. Reconcile with Ads orchestrator")


def record(row, task, event, stage):
    op = event["op"]
    if op in ("brief", "reservation", "ted", "session", "context"):
        expect = dict(
            brief="prepare",
            reservation="reserve",
            ted="reconcile_ted",
            session="reconcile_claude",
            context="verify_context",
        )
        require(stage == expect[op], "Out of sequence or already recorded")
        fields(event, ["ref"])
        row[op] = event["ref"]
        return
    require("context" in row, "Verify context first")
    remaining, ready = pending(row)
    if op in ("hold", "unhold", "bind", "result"):
        key = event["step"]
        require(key in remaining, "Unknown or completed step")
        holds = row.setdefault("holds", {})
        if op == "hold":
            require(key not in holds, "Hold already recorded")
            fields(event, ["reason"])
            holds[key] = event["reason"]
            return
        if op == "unhold":
            require(key in holds, "No such hold")
            fields(event, ["resolution"])
            row.setdefault("resolutions", {})[key] = event["resolution"]
            del holds[key]
            return
        require(key in ready, "Held step or missing dependency")
        live = row["required"][key] == "live"
        if op == "bind":
            scope = event["scope"]
            require(live and not row["ads_scope"].get(key), "Bind live steps once")
            fields(
                scope,
                [
                    "parent_id",
                    "customer_id",
                    "campaign_id",
                    "session",
                    "action_id",
                    "approval_ref",
                    "channel",
                ],
            )
            require(
                (
                    scope["parent_id"],
                    scope["action_id"],
                    scope["customer_id"],
                    scope["session"],
                )
                == (task, key, row["customer"], row["session"]),
                "Wrong Ads target",
            )
            check_binding(scope)
            row["ads_scope"][key] = scope
            return
        fields(event, ["proof"])
        evidence = dict(kind=row["required"][key], proof=event["proof"])
        results = row.setdefault("results", {})
        if live:
            receipt = event["receipt"]
            require(
                valid_receipt(row["ads_scope"][key], receipt),
                "Invalid Ads write, readback or QA",
            )
            require(
                all(
                    x.get("receipt", {}).get("write_ref") != receipt["write_ref"]
                    for x in results.values()
                ),
                "Reused write",
            )
            evidence["receipt"] = receipt
        if row["route"] == "web-delivery":
            if key in ("brain_qa", "rollout"):
                require(
                    event["brain"] == results["brain"]["proof"], "Stale Brain revision"
                )
                evidence["brain"] = event["brain"]
            if key in ("desktop", "mobile", "rollout"):
                pages = event["pages"]
                require(
                    isinstance(pages, dict)
                    and set(pages) == set(row["pages"])
                    and all(map(gate.text, pages.values()))
                    and len(set(pages.values())) == len(pages),
                    "Incomplete page evidence",
                )
                evidence["pages"] = pages
                if key != "rollout":
                    require(
                        event["build"] == results["rollout"]["proof"], "Stale preview"
                    )
                    other = "mobile" if key == "desktop" else "desktop"
                    require(
                        other not in results
                        or (
                            results[other]["proof"] != event["proof"]
                            and set(results[other]["pages"].values()).isdisjoint(
                                pages.values()
                            )
                        ),
                        "Separate viewport evidence required",
                    )
                    evidence["build"] = event["build"]
        results[key] = evidence
    elif op == "gaps":
        gaps = event["gaps"]
        require(
            isinstance(gaps, list) and all(map(gate.text, gaps)),
            "Explicit gap list required",
        )
        row["gaps"] = gaps
    elif op == "handback":
        require(stage == "handback", "Resolve work and gaps before final handback")
        fields(event, HANDOFF)
        require(
            len({event[k] for k in HANDOFF}) == len(HANDOFF),
            "Distinct handback references required",
        )
        if row["route"] == "web-delivery":
            require(
                event["revision"] == row["results"]["rollout"]["proof"],
                "Handback revision differs from tested build",
            )
        row.update({k: event[k] for k in HANDOFF})
    elif op == "rework":
        key = event["step"]
        fields(event, ["reason"])
        if stage == "await_workshop":
            fields(event, ["correction"])
            prior = {k: row.pop(k) for k in HANDOFF}
            row.setdefault("returned", []).append(
                dict(
                    previous=prior,
                    reason=event["reason"],
                    correction=event["correction"],
                )
            )
            row.pop("gaps", None)
            if key == "handback":
                return
        require(key in row.get("results", {}), "Unknown prior result")
        affected = {key}
        for k in row["required"]:
            deps = DEPENDENCIES.get(
                k, list(ROUTES[row["route"]]) if k not in ROUTES[row["route"]] else []
            )
            if affected.intersection(deps):
                affected.add(k)
        require(
            all(row["required"][k] != "live" for k in affected if k in row["results"]),
            "Preserve verified live results. Reconcile scope first",
        )
        old = {k: row["results"].pop(k) for k in affected if k in row["results"]}
        row.setdefault("corrections", []).append(
            dict(reason=event["reason"], superseded=old)
        )
        row.pop("gaps", None)
    else:
        raise ValueError("Unknown record operation")


def write(path, payload):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(payload, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def load(path):
    require(not path.is_symlink(), "Linked register")
    return json.loads(path.read_text(), object_pairs_hook=gate.unique)


def wake(path, data, current, event, now):
    """Reserve one internal notice under the day lock. No network or queue edits."""
    fields(event, ("source_turn", "permission_turn", "target", "task", "kind"))
    require(event["target"] == data["thread"], "Wrong Planned Work thread")
    require(event["task"] == current.get("task") and event["idle"] is True,
            "Wrong parent or owner busy")
    row = data["tasks"][event["task"]]
    advance = event["kind"] == "advance"
    if advance:
        require(current.get("monitor") == "follow_next" and current["action"] == "prepare"
                and event.get("through") == current["retired"]
                and event.get("release_digest") == current["release_digest"]
                and event.get("selection") == current["selection"]
                and event.get("session") is None and "reservation" not in row,
                "Expected a released, unstarted next commitment")
    else:
        fields(event, ("session",))
        require(event["session"] == row.get("session"), "Wrong worker session")
    start, end = (datetime.fromisoformat(event[k]) for k in ("start", "end"))
    require(all(t.tzinfo and t.date() == now.date() and t.utcoffset() == now.utcoffset()
                for t in (start, end)) and now.date().isoformat() == data["date"]
            and start <= now < end, "Outside local execution window")
    steps = event["steps"]
    require(isinstance(steps, list) and all(map(gate.text, steps))
            and len(set(steps)) == len(steps), "Invalid steps")
    if advance:
        require(steps == ["prepare"], "Advance only to preparation")
    elif event["kind"] == "approval":
        require(current["action"] in ("blocked", "work") and steps
                and set(steps) <= set(current["holds"]) & set(current["remaining"]),
                "Approval must match outstanding holds")
    else:
        require(event["kind"] == "handback" and steps == ["handback"]
                and current["action"] in ("resolve_gaps", "handback"),
                "Only handback may remain")
    # One source turn per parent and purpose, independent of changed tokens or step order.
    key = digest([data["date"], data["thread"], data["workshop"], event["task"],
                  event["kind"], None if advance else event["source_turn"]])
    file = path.with_suffix(".wake-" + key + ".json")
    require(not file.is_symlink(), "Unsafe wake path")
    if file.exists():
        prior = load(file)
        require(prior["key"] == key and prior["target"] == data["thread"],
                "Reconcile wake record")
        return dict(action="reconcile", key=key, turn=prior.get("turn"))
    notice = {k: event[k] for k in ("task", "source_turn", "permission_turn",
                                     "target", "kind", "steps", "token", "start", "end")}
    if advance:
        notice.update(through=current["retired"], release_digest=current["release_digest"],
                      selection=current["selection"])
    else:
        notice["session"] = event["session"]
    notice.update(key=key, workshop=data["workshop"], at=now.isoformat())
    write(file, notice)
    return dict(action="notify_owner_once", **notice)


def acknowledge(path, data, event):
    fields(event, ("key", "turn", "target"))
    key = event["key"]
    require(re.fullmatch("[0-9a-f]{64}", key), "Invalid wake key")
    file = path.with_suffix(".wake-" + key + ".json")
    notice = load(file)
    require(notice["key"] == key and notice["workshop"] == data["workshop"]
            and notice["target"] == event["target"] == data["thread"]
            and notice.get("turn", event["turn"]) == event["turn"], "Wrong acknowledgement")
    notice["turn"] = event["turn"]
    write(file, notice)
    return dict(action="delivered", key=key, turn=event["turn"])


def transact(directory, today, thread, command, event, *, zone="Australia/Melbourne"):
    import fcntl
    from datetime import date

    require(date.fromisoformat(today).isoformat() == today, "Expected ISO date")
    require(
        directory.is_dir()
        and not directory.is_symlink()
        and not directory.resolve().is_relative_to(Path(__file__).resolve().parents[1]),
        "Use an existing private directory outside this plugin",
    )
    path = directory / ("PW-" + today + ".json")
    receipt = path.with_suffix(".release.json")
    lockfile = path.with_suffix(".lock")
    with os.fdopen(
        os.open(lockfile, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600), "r+b"
    ) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        require(not path.is_symlink() and not receipt.is_symlink(), "Unsafe register")
        if command == "init":
            require(
                not path.exists() and not receipt.exists(),
                "Reconcile existing register",
            )
            data = new_plan(event, today, thread)
            result = state(data, None)
            write(path, data)
            return result
        data = load(path)
        require(
            data.get("version") == 1, "Use the original checker for an existing pilot"
        )
        require(
            data["date"] == today and thread in (data["thread"], data["workshop"]),
            "Wrong thread or date",
        )
        release = load(receipt) if receipt.exists() else None
        current = state(data, release)
        if command == "status":
            return current
        if command in ("wake", "ack-wake"):
            require(thread == data["workshop"], "Only Workshop can relay a decision")
            if command == "ack-wake":
                return acknowledge(path, data, event)
            require(event["token"] == current["token"], "Stale snapshot. Read status again")
            return wake(path, data, current, event, datetime.now(ZoneInfo(zone)))
        require(event["token"] == current["token"], "Stale snapshot. Read status again")
        if command == "release":
            require(
                thread == data["workshop"] and current["action"] == "await_workshop",
                "No Workshop release available",
            )
            require(event["through"] == current["through"], "Wrong predecessor")
            fields(event, ["inspection"])
            decision = gate.check(data, today, data["thread"], release)
            candidate = decision["candidate"]
            result = state(data, candidate)
            audit = path.with_suffix(".inspection-" + candidate["digest"] + ".json")
            require(not audit.is_symlink(), "Unsafe inspection path")
            write(
                audit,
                dict(
                    candidate=candidate, inspection=event["inspection"], thread=thread
                ),
            )
            write(receipt, candidate)
            return result
        require(thread == data["thread"], "Only Planned Work owns execution")
        if command in ("pause", "resume"):
            require(current["action"] != "closed", "Day already closed")
            fields(event, ["ref"])
            data.update(paused=command == "pause", control_ref=event["ref"])
        else:
            if current["action"] == "await_workshop":
                require(
                    command == "record"
                    and event["op"] == "rework"
                    and event["task"] == current["through"],
                    "Workshop release pending",
                )
            else:
                require(
                    command == "record"
                    and current["action"] not in ("paused", "closed")
                    and event["task"] == current["task"],
                    "Task outside current slot",
                )
            record(
                data["tasks"][event["task"]], event["task"], event, current["action"]
            )
        data.setdefault("history", []).append(
            dict(
                generation=data["generation"],
                command=command,
                previous=current["token"],
                task=event.get("task"),
                op=event.get("op"),
                step=event.get("step"),
                at=datetime.now().astimezone().isoformat(),
                ref=event.get("ref"),
            )
        )
        data["generation"] += 1
        result = state(data, release)
        write(path, data)
        return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "command", choices=["init", "status", "record", "release", "pause", "resume", "wake", "ack-wake"]
    )
    cli.add_argument("directory", type=Path)
    cli.add_argument("thread")
    cli.add_argument("--zone", default="Australia/Melbourne")
    args = cli.parse_args()
    try:
        today = datetime.now(ZoneInfo(args.zone)).date().isoformat()
        event = (
            {}
            if args.command == "status"
            else json.load(sys.stdin, object_pairs_hook=gate.unique)
        )
        print(
            json.dumps(
                transact(args.directory, today, args.thread, args.command, event, zone=args.zone)
            )
        )
    except (
        OSError,
        KeyError,
        ValueError,
        TypeError,
        AttributeError,
        IndexError,
    ) as exc:
        print(json.dumps(dict(action="reconcile", error=str(exc))))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
