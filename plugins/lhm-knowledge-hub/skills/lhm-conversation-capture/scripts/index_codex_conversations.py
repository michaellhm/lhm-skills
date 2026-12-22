#!/usr/bin/env python3
"""Find local Codex conversations for a reviewed account and project scope.

Only emits thread IDs, dates and counts. Read selected turns through read_thread.
No messages, titles, account IDs, paths, tool data or private instructions leave here.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import UUID
from zoneinfo import ZoneInfo


def instant(value, local=None):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        if local is None or len(value) != 10:
            raise ValueError("Expected ISO date or timestamp with offset")
        dt = dt.replace(tzinfo=local)
    return dt.astimezone(timezone.utc)


def open_rows(path):
    if path.suffix != ".zst":
        with path.open("rb") as f:
            yield from f
        return
    # Stream without temporary transcript files, including on Python < 3.14.
    with subprocess.Popen(["zstd", "-dc", "--", str(path)], stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        with proc.stdout:
            yield from proc.stdout
        if proc.wait():
            raise OSError("Incomplete compressed history")


def identity(meta):
    if meta.get("account_scoped") is not True:
        return None
    pair = (meta.get("creator_account_id"), meta.get("creator_user_id"))
    return pair if all(isinstance(i, str) and i for i in pair) else None


def header(rows):
    obj = json.loads(next(rows, b""))
    if obj["type"] != "session_meta":
        raise ValueError("Missing metadata")
    meta = obj["payload"]
    return str(UUID(meta["id"])), meta


def primary(meta):
    return (isinstance(meta.get("source"), str)
            and meta.get("thread_source") in ("user", "agent_created_thread"))


def messages(rows, start, end):
    for raw in rows:
        if not raw.strip():
            continue
        row = json.loads(raw)
        if row.get("type") != "response_item":
            continue
        msg = row["payload"]
        if msg.get("type") != "message":
            continue
        role = msg.get("role")
        if role == "assistant" and msg.get("phase") not in (None, "final_answer"):
            continue
        if role not in ("user", "assistant"):
            continue
        when = instant(row["timestamp"])
        if not start <= when < end:
            continue
        kind = "input_text" if role == "user" else "output_text"
        parts = [p.get("text", "").strip() for p in msg["content"] if p.get("type") == kind]
        if not any(t and not t.startswith(("# AGENTS.md", "<environment_context>", "<skill>",
                       "<external_", "<in-app-browser-context", "<permissions instructions>",
                       "<turn_aborted>", "<subagent", "<app-context>", "<collaboration"))
                   for t in parts):
            continue
        yield when, role, msg.get("id") or row.get("ordinal")


def scan(home, anchor, projects, start, end):
    if end <= start or not projects:
        raise ValueError("Require a positive interval and explicit workspace scope")
    scopes = [Path(p).expanduser().resolve(strict=True) for p in projects]
    if any(not p.is_dir() or p in (Path(p.anchor), Path.home()) for p in scopes):
        raise ValueError("Use project directories")
    issues = Counter()
    paths = []
    def gap(_):
        issues["inaccessible_directory"] += 1

    for name in ("sessions", "archived_sessions"):
        folder = home / name
        if folder.is_symlink() or not folder.is_dir():
            issues["missing_" + name] += 1
            continue
        # os.walk surfaces permission errors that some Python versions' rglob hides.
        for base, _, names in os.walk(folder, onerror=gap):
            for name in names:
                if name.startswith("rollout-") and name.endswith((".jsonl", ".jsonl.zst")):
                    path = Path(base) / name
                    if path.is_file() and not path.is_symlink():
                        paths.append(path)
    anchor = str(UUID(anchor))
    owners = set()
    for path in paths:
        if not path.name.endswith((anchor + ".jsonl", anchor + ".jsonl.zst")):
            continue
        stream = open_rows(path)
        try:
            sid, meta = header(stream)
            if sid == anchor and primary(meta):
                owners.add(identity(meta))
        finally:
            stream.close()
    if len(owners) != 1 or None in owners:
        raise ValueError("No unique verified account reference")
    owner = owners.pop()
    events = {}
    for path in paths:
        rows = open_rows(path)
        try:
            # Never select by session start date. Old threads can receive new turns.
            if path.stat().st_mtime < start.timestamp():
                continue
            sid, meta = header(rows)
            if isinstance(meta.get("source"), dict) or meta.get("thread_source") in (
                    "guardian_review", "subagent", "automation"):
                continue
            if meta.get("timestamp") and instant(meta["timestamp"]) >= end:
                continue
            if not meta.get("cwd") or not Path(meta["cwd"]).is_absolute():
                issues["missing_workspace"] += 1
                continue
            cwd = Path(meta["cwd"]).resolve()
            if not any(cwd == p or p in cwd.parents for p in scopes):
                continue
            if not primary(meta) or not identity(meta):
                issues["unverified_metadata"] += 1
                continue
            if identity(meta) != owner:
                continue
            for when, role, key in messages(rows, start, end):
                events.setdefault(sid, set()).add((when, role, key))
        except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
            issues["incomplete_file"] += 1
        finally:
            rows.close()
    sessions = []
    for sid, turns in sorted(events.items()):
        times = [t[0] for t in turns]
        sessions.append(dict(thread_id=sid, first=min(times).isoformat(),
                             last=max(times).isoformat(), messages=len(turns)))
    return dict(start=start.isoformat(), end_exclusive=end.isoformat(), gaps=dict(issues),
                scope="local metadata only", sessions=sessions)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", required=True, help="Local date or offset timestamp")
    ap.add_argument("--end", required=True, help="Exclusive local date or offset timestamp")
    ap.add_argument("--timezone", default="Australia/Melbourne")
    ap.add_argument("--reference-thread", required=True, help="Known current participant thread UUID")
    ap.add_argument("--workspace", action="append", required=True, help="Approved project root, repeatable")
    args = ap.parse_args()
    try:
        zone = ZoneInfo(args.timezone)
        result = scan(Path.home() / ".codex", args.reference_thread, args.workspace,
                      instant(args.start, zone), instant(args.end, zone))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, OverflowError):
        ap.error("Check local access, reference identity, workspace and date bounds")
    print(json.dumps(result, indent=2))
    return 2 if result["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main())
