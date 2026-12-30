"""Flag emergency copy for editorial review in a rendered clinic site."""
import argparse
from html import unescape
from pathlib import Path
import re

PROMPT = re.compile(
    r"\b(?:urgent(?:ly)?|emergenc(?:y|ies)|ambulance|red flags?|triple (?:zero|0)|"
    r"(?:tel:|call|phone|dial)\s*\(?000|"
    r"(?:seek|get|need) (?:immediate |prompt )?(?:medical (?:care|advice|help|attention)|help)"
    r" (?:now|immediately|right away|straight away|without delay)|"
    r"(?:call|see|contact) (?:a |your )?(?:doctor|gp) (?:promptly|immediately|now|right away)|"
    r"(?:seek|get|need) immediate (?:medical )?(?:help|attention|care))\b", re.I
)


def flagged(root):
    pages = sorted(root.rglob("*.html"))
    if not pages:
        raise ValueError(f"No rendered HTML under {root}")
    hits = []
    for page in pages:
        html = unescape(page.read_text(encoding="utf-8"))
        # Include attributes and JSON-LD, then join phrases broken by inline tags.
        for value in (html, re.sub(r"<[^>]+>", " ", html)):
            match = PROMPT.search(" ".join(value.split()))
            if match:
                hits.append((page.relative_to(root), match.group()))
                break
    return len(pages), hits


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        count, hits = flagged(args.directory)
    except (ValueError, OSError) as err:
        parser.error(str(err))
    for path, phrase in hits:
        print(f"{path}: {phrase}")
    print(f"{count} pages checked, {len(hits)} require review")
    raise SystemExit(bool(hits))
