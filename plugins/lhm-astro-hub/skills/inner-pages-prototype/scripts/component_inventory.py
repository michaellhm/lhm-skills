#!/usr/bin/env python3
"""Inventory the components an inner-page batch can reuse, before building anything.

Reads, in priority order:
  1. the client brain style guide   brain/Brand.md        (--brand)
  2. the UI UX Pro Max design system design-system/MASTER.md plus pages/*.md (--design-system, optional)
  3. the approved homepage prototype homepage/index.html  (--homepage; inline <style> or linked local CSS)

For every component the standard inner-page flows need, it reports whether the homepage
already has it (CSS class defined and used), whether Brand.md documents it, and what to do:
  reuse        homepage has it -> copy markup and classes exactly
  reuse+doc    homepage has it but Brand.md doesn't list it -> reuse, and propose a Brand.md entry
  new          nothing exists -> build from the inner-pages additions and propose it for Brand.md
It also flags drift: classes Brand.md names that the homepage CSS doesn't define, and Brand.md gaps.

Usage:
  component_inventory.py --homepage <homepage/index.html> [--brand <brain/Brand.md>] [--design-system <design-system dir>]
Prints a Markdown report. Exit 0 always (it informs, it doesn't block).
"""
import argparse
import re
from pathlib import Path

# component -> (classes that identify it, role in the inner-page flows)
NEEDED = {
    "Buttons": (["btn", "btn-cyan", "btn-navy", "btn-line", "btn-ghost"], "all CTAs, book and phone buttons"),
    "Section heading block": (["head", "kicker"], "section intros"),
    "Hero": (["hero"], "page hero (inner pages use .page-hero built on the hero styles)"),
    "Offer card": (["offer-card", "o-price", "o-list", "o-cta", "o-terms"], "new patient offer: section 2, Your care, Services"),
    "Services grid": (["bento", "svc", "feature"], "Services overview grid"),
    "Condition cards": (["cond-grid", "cond"], "Services concerns, Keep reading"),
    "Problem cards": (["prob-grid", "prob"], "Sound familiar?, assessment band, About approach"),
    "First visits": (["outcome", "ticks"], "first two visits section"),
    "Team cards": (["team-grid", "member"], "practitioners"),
    "FAQ accordion": (["details", "summary"], "FAQ sections (element selectors)"),
    "Facts list": (["facts"], "Contact getting here"),
    "Map": (["map"], "Contact map"),
    "CTA card": (["cta", "cta-card", "cta-team"], "final CTA on every page"),
    "Footer": (["footer"], "site footer (element selector)"),
    "Breadcrumb": (["crumbs"], "inner-page hero"),
    "Mobile menu": (["menu-toggle"], "inner pages below 1120px"),
    "Dropdown nav": (["has-sub", "sub"], "nav links to built pages"),
    "Contact form": (["contact-form", "field"], "Contact form"),
}


def css_text(homepage):
    html = homepage.read_text(encoding="utf-8", errors="replace")
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
    for href in re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"', html):
        if href.startswith("http"):
            continue
        p = (homepage.parent / href.split("?")[0]).resolve()
        if p.exists():
            css += "\n" + p.read_text(encoding="utf-8", errors="replace")
    return html, css


def defined_classes(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    selectors = " ".join(re.findall(r"([^{}]+)\{", css))
    return set(re.findall(r"\.([A-Za-z][\w-]*)", selectors)), selectors


def used_classes(html):
    out = set()
    for c in re.findall(r'class="([^"]+)"', html):
        out.update(c.split())
    return out


def brand_info(path):
    if not path or not path.exists():
        return None, [], set()
    t = path.read_text(encoding="utf-8", errors="replace")
    gaps = [m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*\n+\s*>\s*gap:", t, re.M)]
    comp = re.search(r"^##\s+Components\s*\n(.*?)(?=^##\s|\Z)", t, re.M | re.S)
    comp_text = comp.group(1) if comp else ""
    named = set(re.findall(r"`\.?([A-Za-z][\w-]*)`", comp_text)) | set(re.findall(r"\.([a-z][\w-]+)", comp_text))
    return t, gaps, named


def design_system_info(d):
    if not d or not d.exists():
        return []
    files = [d / "MASTER.md"] + sorted((d / "pages").glob("*.md")) if (d / "pages").exists() else [d / "MASTER.md"]
    return [f for f in files if f.exists()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--homepage", required=True, type=Path)
    ap.add_argument("--brand", type=Path)
    ap.add_argument("--design-system", type=Path)
    a = ap.parse_args()

    html, css = css_text(a.homepage)
    defined, selectors = defined_classes(css)
    used = used_classes(html)
    brand_text, gaps, named = brand_info(a.brand)
    ds_files = design_system_info(a.design_system)

    print("# Component inventory\n")
    print(f"- Homepage: `{a.homepage}` ({len(defined)} CSS classes defined, {len(used)} used in markup)")
    if brand_text is None:
        print("- Brand.md: **not found**. Use the homepage as the source and record this gap in the handback.")
    else:
        print(f"- Brand.md: `{a.brand}`" + (f"; gaps in: {', '.join(gaps)}" if gaps else "; no gaps"))
    print("- Design system: " + (", ".join(f"`{f}`" for f in ds_files) if ds_files else "not supplied"))
    print("\n| Component | Homepage | Brand.md | Action | Used for |\n|---|---|---|---|---|")
    for name, (classes, role) in NEEDED.items():
        element_only = all(c in ("details", "summary", "footer") for c in classes)
        if element_only:
            on_home = any(re.search(rf"(^|[\s,>]){c}\b", selectors) for c in classes)
        else:
            on_home = any(c in defined for c in classes)
        in_brand = bool(named & set(classes)) or (brand_text is not None and name.lower() in brand_text.lower())
        if on_home and (in_brand or brand_text is None):
            action = "reuse"
        elif on_home:
            action = "reuse+doc"
        else:
            action = "new"
        print(f"| {name} | {'yes' if on_home else 'no'} | {'yes' if in_brand else ('n/a' if brand_text is None else 'no')} | {action} | {role} |")
    drift = sorted(c for c in named if c not in defined and c not in ("details", "summary", "footer"))
    if brand_text is not None:
        print("\n## Drift\n")
        print("Brand.md names classes the homepage CSS doesn't define: " + (", ".join(f"`{c}`" for c in drift) if drift else "none"))
    print("\nRules: `reuse` means copy the homepage markup and classes exactly. `new` components use only existing tokens, "
          "come from assets/inner-pages-additions.css where possible, and go into the handback as proposed Brand.md additions "
          "(written locally; pushed only with approval).")


if __name__ == "__main__":
    main()
