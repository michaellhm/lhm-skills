"""Offline check for early notifications on a new Planned Work brief.

This never verifies authority, submits work or edits an existing message.
"""
import html
import re
import sys
import unicodedata


def check(task, day, body):
    if not (re.fullmatch(r'[1-9][0-9]*', task) and re.fullmatch(r'[0-9]{8}', day)):
        raise ValueError('Check the intended task and date')
    # Only accept plain paragraphs, without active user links or mention markup.
    plain = html.unescape(re.sub(r'</?p>|<br\s*/?>', ' ', body, flags=re.I))
    plain = ' '.join(unicodedata.normalize('NFKC', plain).split())
    if any(c in plain for c in '<>@') or html.unescape(plain) != plain:
        raise ValueError('Use plain Ted text and plain paragraphs without mention markup')
    if (not re.match(r'^Ted\b', plain) or not re.search(r'\buse Claude( Code)?\b', plain, re.I)
            or not re.search(r'\bprivate drafts?\b', plain, re.I)
            or 'Prepared by Codex for Michael' not in plain
            or re.findall(r'\bPW-\d+-\d+\b', plain) != [f'PW-{task}-{day}']):
        raise ValueError('Check the Claude private scope, task marker and attribution')


if __name__ == '__main__':
    try:
        if len(sys.argv) != 3:
            raise ValueError('Supply the numeric task and YYYYMMDD, and pass the brief on stdin')
        check(sys.argv[1], sys.argv[2], sys.stdin.read())
    except ValueError as exc:
        sys.exit(str(exc))
    print('Plain brief format checked. Verify authority, saved body and route separately.')
