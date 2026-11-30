#!/usr/bin/env python3
"""Move a prototype page's inline CSS and JavaScript into external asset files.

The homepage is designed and iterated as one self-contained HTML file. Before
check_no_inline.py runs, this script splits it:

  - every <style> block      -> assets/css/style.css (in document order), replaced
                                by one <link rel="stylesheet"> where the first block was
  - every classic inline <script> (no src) -> assets/js/main.js (in document order),
                                replaced by one <script src> where the last block was
  - <script type="application/ld+json"> stays inline (check_no_inline.py allows it)

style="..." attributes are not converted automatically, because a class rule has
lower priority than an inline style and the class names must be descriptive and
stable for the Astro build. They are listed so they can be moved by hand.

Usage: extract_inline_assets.py <page.html> [--force]

Asset paths are relative to the page's folder. Existing non-empty asset files are
never overwritten unless --force is given. Exit codes: 0 extracted with no style
attributes left, 1 style attributes remain (fix by hand, then run
check_no_inline.py), 2 usage or safety error.
"""
import re
import sys
from pathlib import Path

CSS_REL = "assets/css/style.css"
JS_REL = "assets/js/main.js"

STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.I | re.S)
SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.I | re.S)
TYPE_RE = re.compile(r"""\btype\s*=\s*["']?([^"'\s>]+)""", re.I)
SRC_RE = re.compile(r"\bsrc\s*=", re.I)
STYLE_ATTR_RE = re.compile(r"""<[a-zA-Z][^>]*?\sstyle\s*=\s*("[^"]*"|'[^']*')""", re.S)
CLASSIC_TYPES = {"", "text/javascript", "application/javascript"}


def _line(text, pos):
    return text.count("\n", 0, pos) + 1


def split(html):
    """Return (new_html, css, js, style_attr_lines). Raises ValueError on unsafe input."""
    css_parts = []

    def take_style(m):
        css_parts.append(m.group(1).strip("\n"))
        if len(css_parts) == 1:
            return f'<link rel="stylesheet" href="./{CSS_REL}">'
        return ""

    html = STYLE_RE.sub(take_style, html)

    inline = []
    for m in SCRIPT_RE.finditer(html):
        attrs = m.group(1)
        if SRC_RE.search(attrs):
            continue
        tm = TYPE_RE.search(attrs)
        stype = tm.group(1).lower() if tm else ""
        if stype == "application/ld+json":
            continue
        if stype not in CLASSIC_TYPES:
            raise ValueError(
                f"line {_line(html, m.start())}: inline <script type=\"{stype}\"> needs a manual move"
            )
        inline.append(m)

    js_parts = [m.group(2).strip("\n") for m in inline]
    if inline:
        out, last = [], 0
        for i, m in enumerate(inline):
            out.append(html[last:m.start()])
            if i == len(inline) - 1:
                out.append(f'<script src="./{JS_REL}"></script>')
            last = m.end()
        out.append(html[last:])
        html = "".join(out)

    attr_lines = [_line(html, m.start()) for m in STYLE_ATTR_RE.finditer(html)]
    css = "\n\n".join(p for p in css_parts if p.strip())
    js = "\n\n".join(p for p in js_parts if p.strip())
    return html, css, js, attr_lines


def _write(path, text, force):
    if not text:
        return False
    if path.exists() and path.read_text(encoding="utf-8").strip() and not force:
        raise FileExistsError(f"{path} already has content; re-run with --force to replace it")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
    return True


def main(argv):
    args = [a for a in argv[1:] if a != "--force"]
    force = "--force" in argv[1:]
    if len(args) != 1 or not args[0].lower().endswith(".html"):
        print("usage: extract_inline_assets.py <page.html> [--force]", file=sys.stderr)
        return 2
    page = Path(args[0])
    if not page.is_file():
        print(f"not found: {page}", file=sys.stderr)
        return 2
    try:
        html, css, js, attr_lines = split(page.read_text(encoding="utf-8"))
        root = page.parent
        wrote_css = _write(root / CSS_REL, css, force)
        wrote_js = _write(root / JS_REL, js, force)
    except (ValueError, FileExistsError) as exc:
        print(f"stopped, nothing written to the page: {exc}", file=sys.stderr)
        return 2
    page.write_text(html, encoding="utf-8")
    print(f"{page.name}: CSS -> {CSS_REL if wrote_css else 'none'}, JS -> {JS_REL if wrote_js else 'none'}")
    for line in attr_lines:
        print(f"{page.name}:{line}: style attribute left, move it to a named class in {CSS_REL}")
    return 1 if attr_lines else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
