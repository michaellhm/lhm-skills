#!/usr/bin/env python3
"""Validate pinned local SVG assets and render a self-contained comparison sheet."""
import argparse
import copy
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
ALLOWED_TAGS = {'svg', 'g', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline',
                'polygon', 'defs', 'clipPath', 'title', 'desc'}
ALLOWED_ATTRS = {'viewBox', 'width', 'height', 'x', 'y', 'x1', 'x2', 'y1', 'y2',
                 'cx', 'cy', 'r', 'rx', 'ry', 'd', 'points', 'fill', 'stroke',
                 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'fill-rule',
                 'clip-rule', 'opacity', 'fill-opacity', 'stroke-opacity',
                 'transform', 'id', 'clip-path', 'stroke-miterlimit', 'version'}


def local_file(value):
    path = (ASSETS / value).resolve()
    if not path.is_relative_to(ASSETS.resolve()):
        raise ValueError('Asset path escapes assets folder')
    return path


def validate_svg(data):
    if re.search(rb'<!\s*(DOCTYPE|ENTITY)', data, re.I):
        raise ValueError('SVG document declarations are not allowed')
    root = ET.fromstring(data)
    if root.tag.split('}')[-1] != 'svg' or 'viewBox' not in root.attrib:
        raise ValueError('Expected an SVG with a viewBox')
    dims = [float(n) for n in re.split(r'[\s,]+', root.attrib['viewBox'].strip())]
    if len(dims) != 4 or dims[2] <= 0 or dims[3] <= 0:
        raise ValueError('Invalid SVG viewBox')
    for node in root.iter():
        if node.tag.startswith('{') and not node.tag.startswith('{http://www.w3.org/2000/svg}'):
            raise ValueError('Unexpected XML namespace')
        if node.tag.split('}')[-1] not in ALLOWED_TAGS:
            raise ValueError('Unsupported SVG element: ' + node.tag)
        for name, value in node.attrib.items():
            if name not in ALLOWED_ATTRS:
                raise ValueError('Unsupported SVG attribute: ' + name)
            if re.search(r'url\s*\(', value, re.I) and not re.fullmatch(r'url\(#[A-Za-z0-9_-]+\)', value):
                raise ValueError('External SVG resource')
    return root


def svg_for_sheet(root, prefix):
    root = copy.deepcopy(root)
    ids = {n.attrib['id']: prefix + n.attrib['id'] for n in root.iter() if 'id' in n.attrib}
    for node in root.iter():
        # Strip namespace after validating it so inline HTML uses ordinary SVG tags.
        node.tag = node.tag.split('}')[-1]
        for name, value in list(node.attrib.items()):
            if name == 'id':
                node.set(name, ids[value])
            for old, new in ids.items():
                value = value.replace('url(#' + old + ')', 'url(#' + new + ')')
            if name != 'id':
                node.set(name, value)
        for name in ['fill', 'stroke']:
            if node.get(name, '').lower() in {'black', '#000', '#000000'}:
                node.set(name, 'currentColor')
    root.set('fill', root.get('fill', 'currentColor'))
    root.set('aria-hidden', 'true')
    root.set('focusable', 'false')
    return ET.tostring(root, encoding='unicode')


def render(ids, color, surface):
    manifest = json.loads((ASSETS / 'manifest.json').read_text())
    records = manifest['icons']
    by_id = {x['id']: x for x in records}
    if len(by_id) != len(records):
        raise ValueError('Duplicate manifest IDs')
    if ids:
        unknown = set(ids) - by_id.keys()
        if unknown:
            raise ValueError('Unknown icon IDs: ' + ', '.join(sorted(unknown)))
        records = [by_id[i] for i in ids]
    cards = []
    notices = {}
    for record in records:
        data = local_file(record['file']).read_bytes()
        if hashlib.sha256(data).hexdigest() != record['sha256']:
            raise ValueError('Checksum mismatch: ' + record['id'])
        root = validate_svg(data)
        notice = local_file(record['notice']).read_text()
        notices[record['family']] = notice
        samples = ''.join('<div class="sample"><span class="icon" style="--size:' + str(size) + 'px">' +
                          svg_for_sheet(root, record['id'] + '-' + str(size) + '-') +
                          '</span><small>' + str(size) + 'px</small></div>' for size in [24, 32, 48])
        esc = html.escape
        cards.append('<article><h2>' + esc(record['concept']) + '</h2><p>' + esc(record['id']) +
                     '</p><div class="samples">' + samples + '</div><p><a href="' + esc(record['source_url'], quote=True) +
                     '">Pinned upstream SVG</a> · ' + esc(record['license']) + '</p><p>' +
                     esc(record['status']) + '; ' + esc(', '.join(record['modifications']) or 'original geometry') + '</p></article>')
    licence_html = ''.join('<details><summary>' + html.escape(family) + ' licence</summary><pre>' +
                           html.escape(text) + '</pre></details>' for family, text in sorted(notices.items()))
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta name="robots" content="noindex,nofollow"><title>Icon comparison</title><style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui;margin:0;padding:clamp(16px,4vw,48px);background:SURFACE;color:#243047}
h1{margin-top:0}h2{font-size:18px;margin:0}p{overflow-wrap:anywhere}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:20px}
article{padding:24px;background:white;border:1px solid #d6dce4;border-radius:8px}article p{font-size:13px;color:#475569}
.samples{display:flex;align-items:center;gap:24px;min-height:120px}.sample{display:grid;justify-items:center;gap:12px}.icon{display:flex;width:var(--size);height:var(--size);color:COLOR}
.icon svg{display:block;width:100%;height:100%}small{font-size:12px}a{color:#003899}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}details{margin-top:16px}
</style><h1>Icon comparison</h1><p>Compare visual weight, clarity and geometry at real display sizes. These are source candidates, not a selected client icon set.</p>
<div class="grid">CARDS</div><h2>Source notices</h2>NOTICES</html>'''.replace('SURFACE', surface).replace('COLOR', color).replace('CARDS', ''.join(cards)).replace('NOTICES', licence_html)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ids', nargs='+', help='Manifest IDs; defaults to all bundled icons')
    parser.add_argument('--color', default='#003899')
    parser.add_argument('--surface', default='#EBF3FA')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    for color in (args.color, args.surface):
        if not re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?', color):
            parser.error('Colours must be three- or six-digit hex values')
    if args.output.resolve().is_relative_to(ASSETS.resolve()):
        parser.error('Write review output outside the source assets folder')
    try:
        output = render(args.ids, args.color, args.surface)
    except (ValueError, KeyError, OSError, ET.ParseError) as exc:
        parser.exit(1, str(exc) + '\n')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output)
    print(args.output.resolve())


if __name__ == '__main__':
    main()
