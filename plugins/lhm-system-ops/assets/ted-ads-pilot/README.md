# Ted’s single-task Ads pilot

This supervisor follows one already authorised Claude Code request. It does not queue work, create another conversation, transfer session cookies, grant tool permissions, change budgets, send messages or close tasks. It keeps the provider state separate from the actual Ads result. The only supported edit is one named legacy UA action from Primary to Secondary.

## Operation

The operator binds a verified Ted request and follow-up, original Claude thread and link, client, current owner, complete discussion fingerprint including replies, account and campaign invariants, and an expiry of at most 72 hours. This private configuration stays off Git. The existing Claude session must have written the exact single-save request in its isolated task directory. That request cannot grant authority. The router’s current human approval, owner, expiry and stop checks remain mandatory.

Every 30 minutes the installed timer reads the live BasicOps contract and the existing read-only Google Ads connector. These checks use no model. A new connection to Ted’s task_route_status tool includes ted_supervision for the exact request and thread. This advisory field never authorises an action. The private state.json records changes and verification time. Three consecutive technical failures cause a manual hold. A changed discussion, task or account blocks automation. A saved but expired conversation needs verified same-session recovery. The pilot does not replay the original implementation prompt or prolong its lease.

The operator-only console opens an isolated Chrome profile using the existing desktop bridge. Sign in by hand, select the matching account and open Conversions. Return to the console after authentication. The adapter only handles an exact ID, customer and name match and a recognised per-action radio editor with a disabled Save button before selection. Ambiguous layouts require review. The only supported save requires another full check and a durable exclusive reservation. An uncertain response permits readback only. Never remove save.once to retry. Secondary verified is an observed state, not attribution of who changed it. No background process clicks Ads controls.

## Deployment and recovery

Run python3 -B -m unittest locally and node test_browser.cjs on the staged desktop as its own user. The browser fixture intercepts every network request. Stage a root-owned copy from an immutable Git commit in /usr/local/libexec/lhm-ted-ads-pilot/COMMIT. Run python3 -B install.py install PRIVATE_CONFIG from that directory. The installer pins the deployed router source, verifies the live task before activation, preserves the prior server, and rolls back a failed activation. No service outside the pilot is restarted. Existing long-running MCP clients may need to reconnect to load the status field.

Use python3 -B /usr/local/libexec/lhm-ted-ads-pilot/current/pilot.py with status, tick (read-only), probe (inspects authentication availability only) or console (attended login, scoped execution). The pilot has no unattended sign-in. For rollback, exit any active console then run python3 -B /usr/local/libexec/lhm-ted-ads-pilot/current/install.py rollback as the operator. Checkpoint and save reservation survive removal. Never overwrite a later router release. A rollback does not reverse an Ads edit.
