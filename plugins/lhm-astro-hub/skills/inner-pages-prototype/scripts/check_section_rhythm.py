#!/usr/bin/env python3
"""Check the section background rhythm of inner prototype pages.

Rules (Michael, 8 December 2026):
  1. No two consecutive sections share a background.
  2. The first section after the hero is white.
  3. The section directly before the final CTA is white (the CTA card sits on a white-to-navy split).
  4. No eyebrow (.kicker) inside a page hero that has a breadcrumb.
  5. No side callout boxes (.callout) in page content.

Background is read from section classes using the inner-pages class vocabulary:
  navy : page-hero, problem (on-dark), faq-dark
  mist : sec-alt
  sand : sec-sand
  white: everything else (sec, problem-light, outcome, offer, related-white, visit)
  cta  : cta (end marker)

Usage: check_section_rhythm.py <page.html> [<page.html> ...]
Exit 1 and print "<file>: <reason>" per finding, else exit 0.
"""
import sys
from html.parser import HTMLParser
from pathlib import Path


def background(classes):
    c = set(classes.split())
    if "cta" in c:
        return "cta"
    if "page-hero" in c or "faq-dark" in c or ("problem" in c and "problem-light" not in c):
        return "navy"
    if "sec-alt" in c:
        return "mist"
    if "sec-sand" in c:
        return "sand"
    return "white"


class _Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = False
        self.depth = 0
        self.sections = []  # (bg, classes)
        self.callouts = 0
        self.hero_open = False
        self.hero_has_crumbs = False
        self.hero_has_kicker = False
        self.hero_depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        if tag == "main":
            self.in_main = True
            return
        if not self.in_main:
            return
        if tag == "section":
            if self.depth == 0:
                self.sections.append((background(cls), cls))
                if "page-hero" in cls.split():
                    self.hero_open = True
            self.depth += 1
        if "callout" in cls.split():
            self.callouts += 1
        if self.hero_open:
            if "crumbs" in cls.split():
                self.hero_has_crumbs = True
            if "kicker" in cls.split():
                self.hero_has_kicker = True

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False
        elif tag == "section" and self.in_main:
            self.depth -= 1
            if self.depth == 0:
                self.hero_open = False


def check(path):
    s = _Scan()
    s.feed(Path(path).read_text(encoding="utf-8"))
    out = []
    bgs = [b for b, _ in s.sections]
    for i in range(1, len(bgs)):
        if bgs[i] != "cta" and bgs[i] == bgs[i - 1]:
            out.append(f"sections {i} and {i + 1} both {bgs[i]} ({s.sections[i - 1][1]!r} -> {s.sections[i][1]!r})")
    if len(bgs) > 1 and bgs[0] == "navy" and bgs[1] != "white":
        out.append(f"first section after the hero is {bgs[1]}, expected white")
    if "cta" in bgs:
        k = bgs.index("cta")
        if k > 0 and bgs[k - 1] != "white":
            out.append(f"section before the CTA is {bgs[k - 1]}, expected white")
    if s.hero_has_crumbs and s.hero_has_kicker:
        out.append("page hero has both a breadcrumb and an eyebrow (.kicker); remove the eyebrow")
    if s.callouts:
        out.append(f"{s.callouts} side callout box(es) (.callout); use normal text instead")
    return out, bgs


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        return 2
    bad = 0
    for p in argv[1:]:
        findings, bgs = check(p)
        if findings:
            bad += 1
            for f in findings:
                print(f"{p}: {f}")
        else:
            print(f"{p}: ok ({' > '.join(bgs)})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
