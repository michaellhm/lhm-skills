#!/usr/bin/env python3
"""Explicit on-demand intake. Importing this module never starts a watcher."""
import argparse
import asyncio
import json
from pathlib import Path
from handover_plan import plan


def validate_trigger(config, scheduled=False):
    if scheduled and (not config.get('enabled') or not config.get('activation_approval') or not config.get('cadence')):
        raise ValueError('trigger_disabled_or_activation_incomplete')


def process(events, registry, config, apply_fn=None):
    results = []
    for event in events:
        if event.get('status') not in (None, 'ready'):
            results.append(event)
            continue
        try:
            if config.get('mode', 'dry-run') == 'apply':
                if apply_fn is None:
                    from handover_apply import apply as apply_fn
                results.append(apply_fn(event, registry, config))
            else:
                prepared = dict(registry)
                cid = event.get('client_id')
                if cid in prepared:
                    prepared[cid] = dict(prepared[cid], knowledge_parent_id=config.get('knowledge_clients_parent_id'), work_parent_id=config.get('current_clients_parent_id'), knowledge_root=config.get('knowledge_clients_parent_id'), work_root=config.get('current_clients_parent_id'))
                results.append(plan(event, prepared))
        except Exception as exc:
            # Provider exception text may contain tokens, URLs or mail content.
            # Return only typed failure and trusted source references.
            results.append({'status': 'failed', 'pending': True,
                            'message_id': event.get('message_id'),
                            'thread_id': event.get('thread_id'),
                            'client_id': event.get('client_id'),
                            'reason': 'apply_or_plan_failed',
                            'error_type': type(exc).__name__})
    return results


def exit_status(results):
    success = {'applied', 'dry_run', 'ignored', 'read_only_fixture'}
    return 1 if any(row.get('status') not in success for row in results) else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True)
    parser.add_argument('--registry', required=True)
    parser.add_argument('--scheduled', action='store_true')
    parser.add_argument('--apply', action='store_true', help='Explicit one-shot apply; does not enable trigger')
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text())
    registry = json.loads(Path(args.registry).read_text())
    validate_trigger(config, args.scheduled)
    config['mode'] = 'apply' if args.apply else 'dry-run'
    from handover_email import poll
    events = asyncio.run(poll(config, registry))
    results = process(events, registry, config)
    print(json.dumps(results, indent=2))
    return exit_status(results)


if __name__ == '__main__':
    raise SystemExit(main())
