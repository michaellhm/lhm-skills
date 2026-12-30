#!/usr/bin/env python3
"""Check rendered Astro location sections against a previously agreed order."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.main = self.depth = self.headings = 0
        self.blocks = []
        self.schema = []
        self.script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.script = []
        if tag == 'main':
            self.main += 1
        if not self.main:
            return
        if tag == 'section':
            if self.depth == 0:
                key = attrs.get('data-location-block') or attrs.get('aria-labelledby') or attrs.get('id')
                self.blocks.append(dict(key=key, links=[], text=[], h1=False))
            self.depth += 1
        if tag == 'h1':
            self.headings += 1
            if self.depth:
                self.blocks[-1]['h1'] = True
        if self.depth and tag == 'a':
            self.blocks[-1]['links'].append(attrs.get('href') or '')

    def handle_data(self, data):
        if self.script is not None:
            self.script.append(data)
        elif self.depth:
            self.blocks[-1]['text'].append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self.script is not None:
            self.schema.append(json.loads(''.join(self.script)))
            self.script = None
        if tag == 'section' and self.main:
            self.depth -= 1
        if tag == 'main':
            self.main -= 1


def localities(node):
    if isinstance(node, list):
        for entry in node:
            yield from localities(entry)
    if isinstance(node, dict):
        if 'addressLocality' in node:
            locality = node['addressLocality']
            yield locality.get('name', '') if isinstance(locality, dict) else locality
        for entry in node.values():
            yield from localities(entry)


def check(html, order, booking, clinic):
    page = Page()
    page.feed(html)
    page.close()
    found = [block['key'] for block in page.blocks]
    if found != order:
        return [f'expected {order}, got {found}']
    errors = []
    first, last = page.blocks[0], page.blocks[-1]
    if page.headings != 1 or not first['h1']:
        errors.append('expected one H1 in the hero')
    intro = ' '.join(' '.join(first['text']).split())
    if not re.search(r'(?<!\w)' + re.escape(clinic) + r'(?!\w)', intro, re.I):
        errors.append(f'hero must identify {clinic}')
    for block in (first, last):
        if booking not in block['links'] or not any(re.fullmatch(r'tel:\+?[0-9(). -]*\d[0-9(). -]*', x) for x in block['links']):
            errors.append(f"{block['key']} needs {booking} and a phone link")
    for value in localities(page.schema):
        if str(value).strip().casefold() != clinic.casefold():
            errors.append(f'check structured locality {value!r} against {clinic!r}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--order', required=True)
    parser.add_argument('--booking', required=True)
    parser.add_argument('--clinic', required=True)
    parser.add_argument('pages', nargs='+', type=Path)
    args = parser.parse_args()
    order = [key.strip() for key in args.order.split(',')]
    if len(order) < 2 or not all(order) or len(set(order)) != len(order):
        parser.error('use unique, nonempty section identifiers in approved order')
    failed = False
    for path in args.pages:
        try:
            errors = check(path.read_text(encoding='utf-8'), order, args.booking, args.clinic)
        except (OSError, ValueError) as exc:
            errors = [str(exc)]
        print(f"{path}: {'; '.join(errors) or 'pass'}")
        failed |= bool(errors)
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
