#!/usr/bin/env python3
"""Read-only acceptance check for a fresh monthly report before delivery."""
import json
import re
import sys
from pathlib import Path

FIELDS = {'light', 'status_reason', 'stage', 'highlights', 'next_action'}
LIGHTS = {'red', 'orange', 'yellow', 'blue', 'green', 'unknown'}


def normal(value):
    return re.sub(r'\s+', ' ', re.sub(r'[*_`]', '', value)).strip()


def section(report, title):
    match = re.search(r'^#{1,6}\s+' + title + r'\s*\n(.*?)(?=^#{1,6}\s|\Z)',
                      report, re.M | re.S | re.I)
    if not match:
        raise ValueError('Missing human section: ' + title)
    return normal(match.group(1))


def validate_report(report):
    blocks = re.findall(r'^```ads_digest[ \t]*\r?\n(.*?)^```[ \t]*$', report, re.M | re.S)
    # Reject other explicit digest candidates instead of selecting an arbitrary one.
    candidates = re.findall(r'^```(?:json[ \t]+)?ads_digest\b', report, re.M)
    envelopes = re.findall(r'^```json[ \t]*\r?\n(.*?)^```[ \t]*$', report, re.M | re.S)
    for body in envelopes:
        try:
            value = json.loads(body)
        except ValueError:
            if re.search(r'"ads_digest"\s*:', body):
                raise ValueError('Malformed additional digest envelope')
            continue
        if isinstance(value, dict) and 'ads_digest' in value:
            raise ValueError('Use one literal ads_digest fence, not an envelope')
    if len(blocks) != 1 or len(candidates) != 1:
        raise ValueError('Expected exactly one literal ads_digest fence')
    card = json.loads(blocks[0])
    if not isinstance(card, dict) or set(card) != FIELDS:
        raise ValueError('Expected exactly the five newsletter summary fields')
    for name in FIELDS - {'highlights'}:
        if not isinstance(card[name], str) or not card[name].strip():
            raise ValueError('Invalid newsletter field: ' + name)
    if card['light'] not in LIGHTS:
        raise ValueError('Invalid newsletter zone')
    highlights = card['highlights']
    if not isinstance(highlights, list) or not 1 <= len(highlights) <= 4 or any(
            not isinstance(v, str) or not v.strip() for v in highlights):
        raise ValueError('Expected one to four nonempty highlights')
    human_highlights = section(report, 'Highlights')
    human_start = section(report, 'Start here')
    if any(normal(v) not in human_highlights for v in highlights):
        raise ValueError('Newsletter highlight missing from human Highlights')
    if normal(card['next_action']) not in human_start:
        raise ValueError('Newsletter action missing from human Start here')
    return card


def validate_monthly(report):
    """Check the human plan separately from the unchanged newsletter format."""
    validate_report(report)
    content = re.sub(r'^```[^\n]*\n.*?^```[ \t]*$', '', report, flags=re.M | re.S)
    headings = ('Review coverage', 'Top opportunities', 'AdPulse recommendations',
                'Zone checklist', 'Optimisation history', 'Keyword expansion',
                'Full action plan', 'Next review')
    sections = {}
    for title in headings:
        body = re.findall(r'^#{2,4}[ \t]+' + title + r'[ \t]*\r?\n(.*?)(?=^#{1,6} |\Z)',
                          content, re.M | re.S | re.I)
        if len(body) != 1 or not normal(body[0]):
            raise ValueError('Expected one populated section: ' + title)
        sections[title] = body[0]
    coverage = normal(sections['Review coverage']).lower()
    state = re.match(r'(complete|partial)\b', coverage)
    if not state:
        raise ValueError('Declare Complete or Partial in Review coverage')
    adpulse = normal(sections['AdPulse recommendations']).lower()
    if not re.search(r'optimi[sz]e\b', adpulse) or 'insights' not in adpulse:
        raise ValueError('Account for both Optimize and Insights')
    if state[1] == 'complete' and (not re.search(r'adpulse', coverage) or
            re.search(r'unavailable|not connected|manual fallback|incomplete coverage|not checked|not accessible|missing pages|not available|partial coverage',
                      coverage + ' ' + adpulse)):
        raise ValueError('Incomplete AdPulse reads must be labelled Partial')
    history = sections['Optimisation history'].lower()
    for item in ('copy', 'landing', 'sitelink', 'callout', 'snippet', 'competitor', 'structure'):
        if item not in history:
            raise ValueError('Missing optimisation history: ' + item)

    def ids(title):
        rows = sections[title].strip()
        if re.match('none justified', normal(rows), re.I):
            if re.search(r'^[-*] ', rows, re.M):
                raise ValueError('Conflicting empty plan')
            return []
        items = [re.match(r'^[-*]\s+([A-Za-z0-9_.-]+)\s*\|\s*(Critical|High|Medium|Opportunity)\s*\|\s*\S',
                          line.strip().replace('**', ''), re.I)
                 for line in rows.splitlines() if line.strip()]
        if not items or not all(items):
            raise ValueError('Use one bullet per action: - ID | Priority | detail in ' + title)
        return [(m[1].lower(), m[2].lower()) for m in items]

    plan = ids('Full action plan')
    if len({item[0] for item in plan}) != len(plan):
        raise ValueError('Duplicate action ID')
    order = ('critical', 'high', 'medium', 'opportunity')
    if plan != sorted(plan, key=lambda item: order.index(item[1])):
        raise ValueError('Order actions by priority')
    if ids('Top opportunities') != plan[:5]:
        raise ValueError('Summary must match first five or fewer ranked actions')
    return {'coverage': state[1], 'action_count': len(plan)}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report')
    args = parser.parse_args()
    try:
        metadata = validate_monthly(Path(args.report).read_text())
    except (ValueError, OSError) as exc:
        print(json.dumps({'state': 'correction_required', 'error': str(exc)}))
        return 1
    print(json.dumps({'state': 'report_format_passed', 'sending': False, **metadata,
                      'limitation': 'Format and human-summary agreement only; evidence and arithmetic require QA.'}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
