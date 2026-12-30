"""Export only reviewed plugin files at HEAD into an empty staging directory."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "plugins/lhm-persistent-work/"
FILES = {
    "README.md",
    ".claude-plugin/plugin.json",
    "references/register.md",
    "references/handoff.md",
    "scripts/work.py",
    "scripts/ads_receipt.py",
    "scripts/supervision.py",
    "scripts/review_queue.py",
    "tests/test_work.py",
    *(
        "skills/" + s + "/SKILL.md"
        for s in (
            "chief-of-staff",
            "automation-workshop",
            "strategy",
            "web-delivery",
            "google-ads",
        )
    ),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def export(destination):
    commit = git("rev-parse", "HEAD").decode().strip()
    rows = (
        git("ls-tree", "-r", "--name-only", commit, "--", PREFIX).decode().splitlines()
    )
    if set(rows) != {PREFIX + f for f in FILES}:
        raise ValueError("Review the standalone file list before releasing")
    destination.mkdir(mode=0o700)
    for item in rows:
        path = destination / item
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(git("show", commit + ":" + item))
    market = json.loads(git("show", commit + ":.claude-plugin/marketplace.json"))
    plugin = next(p for p in market["plugins"] if p["name"] == "lhm-persistent-work")
    if plugin["source"] != "./plugins/lhm-persistent-work":
        raise ValueError("Unexpected plugin root")
    meta = {
        "name": "persistent-work-tools",
        "owner": {"name": "LHM Digital"},
        "metadata": {
            "version": plugin["version"],
            "description": "Independent Persistent Work distribution",
        },
        "plugins": [plugin],
    }
    (destination / ".claude-plugin").mkdir()
    (destination / ".claude-plugin/marketplace.json").write_text(
        json.dumps(meta, indent=2) + "\n"
    )
    (destination / ".gitignore").write_text(
        "__pycache__/\n*.pyc\n.env*\n.DS_Store\nPW-*\n"
    )
    (destination / "README.md").write_text(
        """# Persistent Work

Private distribution for Codex and Claude Code. [Read the operating guide](plugins/lhm-persistent-work/README.md).

Install from this checkout in **one** marketplace only. Skip the standalone installation if the LHM marketplace version is already installed.

## Claude Code

```sh
claude plugin marketplace add .
claude plugin install lhm-persistent-work@persistent-work-tools
```

## Codex

```sh
codex plugin marketplace add .
codex plugin add lhm-persistent-work@persistent-work-tools
```

Reopen your session after installation. Run the offline checks with `python3 -B -m unittest discover -s plugins/lhm-persistent-work/tests -v`. The plugin starts no schedules. Store private state outside the checkout. Live integrations and permission grants must be supplied locally.

Source revision `"""
        + commit
        + """`. This is a bounded export of the LHM skill repository. Maintain the canonical source there and refresh this distribution from a reviewed commit.
"""
    )


if __name__ == "__main__":
    export(Path(sys.argv[1]))
