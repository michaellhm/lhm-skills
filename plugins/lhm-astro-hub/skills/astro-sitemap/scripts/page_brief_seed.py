#!/usr/bin/env python3
"""
Read the brief fields for one page out of sitemap.json, or check that every new or
enhanced page has them.

Usage:
    python3 page_brief_seed.py sitemap.json "<page name>"   print the seed as JSON
    python3 page_brief_seed.py sitemap.json "<page name>" --route [FAMILY]   add writing instructions
    python3 page_brief_seed.py sitemap.json --check         list missing fields, exit 1 if any

A page needs primary_keyword, audience and intent when its status is "new" or "enh".
A page with no status is treated as "new", which matches build_sitemap_html.py.
"""
import json
import sys

REQUIRED = ("primary_keyword", "audience", "intent")
NEEDS_BRIEF = ("new", "enh")


def _pages(spec):
    """Yield (section title, page) for every page in every section and card."""
    for section in spec.get("sections", []):
        for card in section.get("cards", []):
            for page in card.get("items", []):
                yield section.get("title", ""), page


def missing_brief_fields(spec):
    missing = []
    for _title, page in _pages(spec):
        if page.get("status", "new") not in NEEDS_BRIEF:
            continue
        for field in REQUIRED:
            if not page.get(field):
                missing.append(f"{page.get('name', '?')}: {field}")
    return missing


def seed(spec, page_name):
    for title, page in _pages(spec):
        if page.get("name") == page_name:
            return {
                "page": page["name"],
                "slug": page.get("slug"),
                "primary_keyword": page.get("primary_keyword"),
                "secondary_keywords": list(page.get("secondary_keywords") or []),
                "audience": page.get("audience"),
                "intent": page.get("intent"),
                "h1": page.get("h1"),
                "template": page.get("template"),
                "section": title,
            }
    raise KeyError(f"Page not found in sitemap: {page_name}")


# Keep the original seed shape for callers that only need SEO fields.
ROUTES = {
    "home": ("astro-prototype", "homepage"),
    "about": ("inner-pages-prototype", "about"),
    "service": ("inner-pages-prototype", "service detail"),
    "condition": ("inner-pages-prototype", "condition detail"),
    "location": ("astro-location-pages", "verify branch or catchment"),
    "overview": ("inner-pages-prototype", "directory"),
    "contact": ("inner-pages-prototype", "contact"),
}


def routed_seed(spec, page_name, family=None):
    matches = [p for _, p in _pages(spec) if p.get("name") == page_name]
    if len(matches) > 1:
        raise ValueError(f"Ambiguous sitemap name: {page_name}. Resolve the correct row first.")
    result = seed(spec, page_name)
    recorded = matches[0].get("page_family")
    if family is None:
        family = recorded
    if not isinstance(family, str) or family not in ROUTES:
        raise ValueError("Choose a page family: " + ", ".join(ROUTES))
    if recorded and recorded != family:
        raise ValueError(f"Family conflict for {page_name}: {recorded} vs {family}")
    skill, flow = ROUTES[family]
    result["writing"] = {
        "page_family": family,
        "skill": skill,
        "flow": flow,
        "guide": "references/page-writing.md",
        "voice_source": "brain/Content Rules.md",
        "brief_evidence": ["voice examples", "client action and source", "approved CTA and destination"],
    }
    return result


def main(argv):
    routed = len(argv) in (4, 5) and argv[3] == "--route" and argv[2] != "--check"
    if len(argv) != 3 and not routed:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        spec = json.load(f)
    if argv[2] == "--check":
        missing = missing_brief_fields(spec)
        if missing:
            print("Missing brief fields:")
            for line in missing:
                print(f"  {line}")
            return 1
        print("All new and enhanced pages have keyword, audience and intent.")
        return 0
    try:
        result = routed_seed(spec, argv[2], *argv[4:]) if routed else seed(spec, argv[2])
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (KeyError, ValueError) as e:
        print(e.args[0], file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
