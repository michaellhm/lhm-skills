# Engineering role and timer procedure

Use one authorised host, the existing shift and watch ledgers and a stable local CTO thread. An oversight thread, the manager and the assigned task thread must be distinct. Resolve actual identities from trusted host metadata and compare them to the private register. The script checks consistency of supplied data only. It neither verifies identity nor changes state.

## Role check

Pipe the live JSON output of the approved watch status command to the installed scripts/roles.py using Python 3.9 or newer. Use pipefail. Set the variables below from the host and the confirmed handoff. Do not use a saved example as live evidence.

```sh
watch_status | python3 -B "$PLUGIN/scripts/roles.py" oversight --actor "$SELF" --manager "$CTO" --observer "$DESIGN"
watch_status | python3 -B "$PLUGIN/scripts/roles.py" cto --actor "$SELF" --manager "$CTO" --observer "$DESIGN" --slot "$SLOT"
watch_status | python3 -B "$PLUGIN/scripts/roles.py" "$ROLE" --actor "$SELF" --manager "$CTO" --observer "$DESIGN" --slot "$SLOT" --worker "$WORKER" --key "$KEY" --monitor "$MONITOR" --deadline "$DEADLINE" --tasks "$TASK"
```

Here watch_status denotes the host's read-only status command. The second form is for an idle claimed shift only. The final form uses cto or worker, one argument per ordered task ID, and an offset-aware deadline within the watch and the original shift. Use the active slot, including on interactive assignments. Use the earlier of native and ledger cutoffs. A nonzero exit or missing status means hold. A stopped watch cannot authorise work. Only a completed watch with host confirmation that it can advance permits the CTO to review a successor. The host separately confirms the old writer is idle, time remains and no human hold exists.

The expected host fields are state, slot, ordinal and cutoff_at. A bound assignment also supplies monitor_id, thread_id, dispatch_key, task_ids and expires_at. Advancement requires can_advance. Consult the host's trusted clock and check the actual timer target, watch and original user limits every time.

## Native checks

- In a verified claim use the host's monitor planner. Match existing schedules by exact owner, role, slot and assignment. Reconcile on ambiguity. Create only one bounded task check in the CTO thread when explicitly authorised. Confirm the native ID, target, dates, cadence and expiry before binding. Never start an unmonitored worker.
- The engineering pilot allows at most three sequential handovers within the original 55 minutes. Keep at least ten minutes for a new handover, at most four checks five minutes apart per assignment, and one writer. Honour earlier cutoffs. Never extend these bounds by recreating a timer. Reject late starts. Use the guarded host tick before observation. A status read does not consume a tick.
- At handback pause, verify and retire only the matching temporary timer. Preserve the standing schedule. Confirm writer exit and evidence before marking done. Re-read status before the next assignment. On an uncertain result preserve the claim and escalate. Monitoring in the separate Planned Work queue remains subject to its read-only rules.
