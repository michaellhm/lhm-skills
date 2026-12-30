"""Plan one internal review transition and the next authorised work item.

Pure decisions only. The owning chat checks live evidence, performs allowed
actions, and verifies readback. Neither this input nor its output grants access.
"""
import json
import sys


def present(value):
    return isinstance(value, str) and bool(value.strip())


def review_action(item):
    """Require a fresh live comparison, including nested replies, before writing."""
    if not isinstance(item, dict) or not all(present(item.get(k)) for k in
                                              ('task', 'revision', 'reviewer')):
        return 'reconcile'
    if not all(item.get(k) is True for k in ('authorised', 'internal', 'verified', 'fresh')):
        return 'hold'
    if item.get('uncertain') is not False:
        return 'reconcile'
    live = item.get('review')
    if live == 'absent':
        return 'request_review' if item.get('first') is True else 'reconcile'
    if not isinstance(live, dict) or not present(live.get('id')):
        return 'reconcile'
    if (live.get('task') != item['task'] or live.get('reviewers') != [item['reviewer']]
            or live.get('pending') is not True or live.get('same_deliverable') is not True):
        return 'hold'
    if live.get('revision') == item['revision']:
        return 'current'
    if (not present(live.get('revision')) or live.get('revision') != item.get('supersedes')
            or live.get('ours') is not True or live.get('conflict') is not False):
        return 'reconcile'
    if live.get('editable') is True:
        return 'update_message'
    if live.get('editable') is False and live.get('reply_allowed') is True:
        return 'create_reply_in_message'
    return 'hold'


def next_item(queue):
    """Use today's ordered, reconciled selection. A running job owns the slot."""
    if not isinstance(queue, list):
        raise ValueError('Expected the ordered queue')
    seen = set()
    ready = active = None
    for row in queue:
        if not isinstance(row, dict) or not present(row.get('task')) or row['task'] in seen:
            raise ValueError('Reconcile missing or duplicate task identities')
        task = row['task']
        seen.add(task)
        state = row.get('state')
        if state in ('running', 'uncertain'):
            if active:
                raise ValueError('Reconcile competing active runs')
            active = task
        elif state == 'ready':
            if ready is None and row.get('authorised') is True and row.get('fresh') is True:
                ready = task
        elif state not in ('awaiting_review', 'handback_pending', 'done', 'blocked', 'deferred'):
            raise ValueError('Unknown work state')
    if active:
        return {'action': 'reconcile_existing', 'task': active}
    return {'action': 'continue' if ready else 'idle', 'task': ready}


def plan(data):
    result = next_item(data.get('queue'))
    if 'handback' in data:
        handback = data['handback']
        result['review'] = review_action(handback)
        if isinstance(handback, dict) and result['task'] == handback.get('task'):
            raise ValueError('Separate delivered work from active execution')
    return result


if __name__ == '__main__':
    try:
        if len(sys.argv) == 5 and sys.argv[1] == '--supervise':
            from supervision import from_files
            result = from_files(*sys.argv[2:])
        elif len(sys.argv) == 1:
            result = plan(json.load(sys.stdin))
        else:
            raise ValueError('Unknown arguments')
        print(json.dumps(result))
    except (ValueError, TypeError, AttributeError, KeyError, OSError, ImportError):
        print(json.dumps({'action': 'reconcile', 'review': 'hold'}))
        sys.exit(2)
