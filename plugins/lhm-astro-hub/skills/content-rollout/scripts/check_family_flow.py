#!/usr/bin/env python3
"""Compare a rendered service or condition template and its pages to the original family.

Use the immutable first detail page as the first argument. Run before briefing
with the proposed reference, then again with the built reference and every page.
This check supplements the source recipe, visual and background rhythm checks.
"""
import argparse
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


# Ordered roles in inner-pages-prototype/references/page-flows.md. Match structural
# classes, not copy, Astro hydration attributes, individual image URLs or prices.
FLOW = ("hero", "problems", "goals", "explanation", "assessment", "visits",
        "practitioners", "care", "faq", "related", "cta")
STRUCTURE = {"page-hero", "problem-light", "sec-alt", "problem", "on-dark",
             "outcome", "faq-dark", "related-white", "cta", "sec-sand"}
CARDS = {"prob", "cond", "offer-card", "lines-grid", "prob-grid", "cond-grid"}


class Scan(HTMLParser):
    def __init__(self, booking):
        super().__init__()
        self.booking = booking
        self.main = False
        self.depth = 0
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.main = True
        if not self.main:
            return
        attrs = dict(attrs)
        classes = set((attrs.get("class") or "").split())
        if tag == "section":
            if self.depth == 0:
                self.blocks.append((classes & STRUCTURE, Counter()))
            self.depth += 1
        if self.depth:
            counts = self.blocks[-1][1]
            counts.update(classes & CARDS)
            if tag in {"img", "form", "details", "h1"}:
                counts[tag] += 1
            if tag == "a":
                href = attrs.get("href") or ""
                if href.startswith("tel:"):
                    counts["phone"] += 1
                if href == self.booking:
                    counts["booking"] += 1

    def handle_endtag(self, tag):
        if self.main and tag == "section":
            self.depth -= 1
        if tag == "main":
            self.main = False


def scan(path, booking):
    page = Scan(booking)
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    if page.depth or len(page.blocks) != len(FLOW):
        raise ValueError(f"{path}: expected {len(FLOW)} complete sections, found {len(page.blocks)}")
    if not booking.strip():
        raise ValueError("Expected the current booking href")
    if not any(counts["booking"] for _, counts in page.blocks):
        raise ValueError(f"{path}: no booking link to {booking} in the family layout")
    return page.blocks


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--booking", required=True, help="Exact current booking href")
    parser.add_argument("original", type=Path, help="First full family prototype HTML")
    parser.add_argument("pages", type=Path, nargs="+", help="Reference and/or candidate HTML")
    args = parser.parse_args(argv)
    try:
        original = scan(args.original, args.booking)
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    failed = False
    for path in args.pages:
        try:
            actual = scan(path, args.booking)
        except (ValueError, OSError) as error:
            print(error, file=sys.stderr)
            failed = True
            continue
        differences = [role for role, expected, found in zip(FLOW, original, actual)
                       if expected != found]
        if differences:
            print(f"{path}: layout differs at {', '.join(differences)}", file=sys.stderr)
            failed = True
        else:
            print(f"{path}: matches {args.original} across {len(FLOW)} sections")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
