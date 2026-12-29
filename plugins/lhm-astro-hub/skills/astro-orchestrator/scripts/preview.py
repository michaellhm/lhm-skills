"""Read-only Ted planning. No dispatcher, remote calls, writes or specialist execution."""
import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

DETECTOR = Path(__file__).resolve().parents[2] / "start-astro/scripts/detect_stage.py"
spec = importlib.util.spec_from_file_location("astro_stage", DETECTOR)
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)


def git(root, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(root), *args], text=True,
        stderr=subprocess.DEVNULL).strip()


def read_state(root):
    if not root.is_dir() or Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Expected the client repository root")
    head = git(root, "rev-parse", "HEAD")
    reg = root / ".lhm-review/client-review.json"
    approved = 0
    if reg.exists():
        data = json.loads(reg.read_text(encoding="utf-8"))
        pages, releases = data["pages"], data["releases"]
        if data["schema_version"] != 1 or not isinstance(pages, list) or not isinstance(releases, list):
            raise ValueError("Unknown review register")
        ids = {p["id"] for p in pages}
        linked = {pid for release in releases for pid in release["page_ids"]}
        if len(ids) != len(pages) or ids != linked or not all(isinstance(x, str) and x for x in ids):
            raise ValueError("Reconcile review membership")
        for page in pages:
            if page["status"] not in {"awaiting-review", "approved", "needs-lhm", "changes-underway"}:
                raise ValueError("Reconcile page status")
            approved += page["status"] == "approved"
    facts = stage.repo_facts(root)
    facts["existing_site"] = facts["site_built"] or (root / "package.json").is_file()
    if facts["brain_built"]:
        facts["brain_tree"] = git(root, "rev-parse", "--verify", "HEAD:brain")
    dirty = bool(git(root, "-c", "core.fsmonitor=false", "status", "--porcelain",
                     "--untracked-files=normal", "--ignore-submodules=all"))
    if head != git(root, "rev-parse", "HEAD"):
        raise ValueError("Repository changed during inspection")
    return head, dirty, facts, approved


def routes(items):
    if not isinstance(items, list) or any(
        not isinstance(x, str) or not x.startswith("/") or x.startswith("//")
        or any(c in x for c in "?#\\") or ".." in x.split("/") or any(c.isspace() for c in x)
        for x in items
    ):
        raise ValueError("Use local page routes")
    return list(dict.fromkeys(x.rstrip("/") or "/" for x in items))


def shortlist(batch):
    """Order by sourced meeting priority. Count the converted pages in the total."""
    built = routes(batch["built"])
    scope = set(routes(batch["sitemap"]))
    ranked = routes(batch["meeting_priorities"])
    limit = batch["target_total"]
    if type(limit) is not int or not 10 <= limit <= 15:
        raise ValueError("Check first-round total")
    if not built or len(built) > limit or not set(built + ranked) <= scope:
        raise ValueError("Reconcile first batch against the sitemap")
    todo = [x for x in ranked if x not in built][:max(0, limit - len(built))]
    return {"existing": built, "propose": todo, "total": len(built) + len(todo),
            "shortfall": max(0, limit - len(built) - len(todo))}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def reviewed(receipt, tree):
    """Check receipt structure and the committed Brain. The operator verifies the evidence."""
    if not isinstance(receipt, dict) or not nonempty(tree) or receipt.get("brain_tree") != tree:
        return False
    if not all(nonempty(receipt.get(k)) for k in ("skill_run", "evidence", "independent_check")):
        return False
    if receipt.get("result") == "applied":
        return nonempty(receipt.get("approval")) and nonempty(receipt.get("change_log"))
    return receipt.get("result") == "unchanged" and nonempty(receipt.get("reason"))


def plan(head, dirty, facts, approved, ctx=None):
    detected = stage.next_stage(facts)
    result = {"mode": "preview", "dispatch": False, "head": head, "detected": detected,
              "approved_in_register": approved, "awaiting_review": facts["awaiting_review"],
              "lhm_owed": facts["lhm_owed"]}

    def stop(reason):
        return dict(result, next="hold", reason=reason)

    if dirty:
        return stop("Reconcile local changes before preparing a handover.")
    if facts.get("existing_site") and not facts["brain_scaffolded"]:
        return stop("Existing site without a Brain. Locate any separate Brain and assess "
                    "legacy migration with build-brain before setup or rollout.")
    if facts.get("brain_tree"):
        result["brain_tree"] = facts["brain_tree"]
    if ctx is None:
        return stop("Snapshot only. Verify the task, approval evidence and repository.")
    if not isinstance(ctx, dict) or ctx.get("head") != head:
        return stop("Missing or stale task snapshot.")
    if not all(isinstance(ctx.get(x), str) and ctx[x].strip()
               for x in ("task", "brief_version", "owner", "repo", "round")):
        return stop("Identify task, brief, owner, repository and round.")
    if ctx.get("verified_open_assignment") is not True or ctx.get("clear_to_prepare") is not True:
        return stop("Resolve assignment, hold or conflicting sources.")
    if not all(isinstance(ctx.get(x), str) and ctx[x].strip()
               for x in ("sitemap_evidence", "prototype_evidence")):
        return stop("Confirm approved sitemap and exact prototype scope.")
    if ctx.get("session_state") not in ("none", "verified"):
        return stop("Reconcile the existing session before retrying.")
    if ctx["session_state"] == "none" and ctx.get("session"):
        return stop("Reconcile the existing session before retrying.")
    if ctx["session_state"] == "verified" and not str(ctx.get("session") or "").strip():
        return stop("Missing existing session reference.")
    result["session_plan"] = "resume" if ctx["session_state"] == "verified" else "one new session"
    if detected in {"repo-setup", "prototype", "build-brain"}:
        return stop("Resolve prerequisite with Astro Lead: " + detected)
    if facts["rounds"] and facts["unprocessed_client_commits"] is None:
        return stop("Verify reviewer identities and commit history.")
    phase = ctx.get("phase")
    if phase not in {"conversion", "first-batch", "revisions", "later-round"}:
        return stop("Verify the requested phase.")
    if ctx.get("candidate_head") and ctx["candidate_head"] != head:
        return stop("Refresh the stale candidate before QA.")
    feedback = ctx.get("feedback_revision")
    needs_review = (phase in ("revisions", "later-round") or detected == "lhm-fixes"
                    or "feedback_revision" in ctx or bool(facts["rounds"]))
    if detected != "update-content-brain" and needs_review:
        if not facts["brain_built"] or facts["unprocessed_client_commits"] is None:
            return stop("Verify the Brain, client identity and history before feedback review.")
        if not nonempty(feedback):
            return stop("Provide the current feedback_revision, including register and correspondence.")
    identity = [ctx[k] for k in ("task", "brief_version", "owner", "repo", "round")]
    receipts = ctx.get("receipts")
    if not isinstance(receipts, dict):
        return stop("Read the existing action receipts first.")
    legacy = identity + [head, phase]
    if needs_review and nonempty(feedback):
        identity.append(feedback)
    if detected == "update-content-brain" or needs_review:
        review_key = hashlib.sha256(json.dumps(identity + [head, "update-content-brain"]).encode()).hexdigest()
        result["review_key"] = review_key
        if review_key not in receipts:
            previous = hashlib.sha256(json.dumps(legacy + ["update-content-brain", None]).encode()).hexdigest()
            if previous in receipts:
                return stop("Reconcile the previous Brain attempt before resuming.")
            return dict(result, next="update-content-brain", key=review_key, reviewer="Aiya")
        if detected == "update-content-brain" or not reviewed(receipts[review_key], facts.get("brain_tree")):
            return stop("Reconcile Brain review, pending approval, validation or unprocessed commits.")
    if ctx.get("candidate_head") == head:
        if not facts["site_built"]:
            return stop("Verify the staged build first.")
        action = "website-delivery-qa"
    elif detected == "lhm-fixes":
        action = "content-rollout:revisions"
    elif detected == "client-review":
        return stop("Await the client. Do not start another batch.")
    elif detected == "astro-build" and phase == "conversion":
        action = "astro-build"
    elif detected != "content-round":
        return stop("Requested phase conflicts with repository.")
    elif phase == "first-batch" and not facts["rounds"] and ctx.get("conversion_checked") is True:
        result["batch"] = shortlist(ctx["batch"])
        if not result["batch"]["propose"]:
            return stop("Aiya to check existing coverage and outstanding priorities.")
        action = "content-rollout:first-batch"
    elif phase == "later-round" and facts["rounds"] and ctx.get("round_approved") is True:
        action = "content-rollout:later-round"
    else:
        return stop("Verify prior work, candidate revision or round scope.")
    identity += [head, phase, action, result.get("batch")]
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    result["key"] = key
    old_key = hashlib.sha256(json.dumps(legacy + [action, result.get("batch")], sort_keys=True).encode()).hexdigest()
    if key != old_key and old_key in receipts and key not in receipts:
        return stop("Reconcile the previous action against this feedback before resuming.")
    if key in receipts:
        state = receipts[key]
        if action == "website-delivery-qa" and state == "pass":
            return dict(result, next="aiya-review", reason="Check the QA evidence and scope.")
        return stop("Reconcile prior attempt or result. Do not repeat the action.")
    return dict(result, next=action, reviewer="Aiya")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("--context", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    try:
        root = args.repo.resolve()
        ctx = json.load(args.context) if args.context else None
        if ctx is not None and ctx.get("repo") != str(root):
            raise ValueError("Wrong client folder")
        output = plan(*read_state(root), ctx)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.CalledProcessError):
        output = {"mode": "preview", "dispatch": False, "next": "hold",
                  "reason": "Verify repository, review register and context."}
    print(json.dumps(output, indent=2))
    return 2 if "head" not in output else 0


if __name__ == "__main__":
    raise SystemExit(main())
