# Ted’s single-task Ads pilot

This supervisor follows one already authorised Claude Code request. It does not queue work, create another conversation, transfer session cookies, grant tool permissions, change budgets, send messages or close tasks. It keeps the provider state separate from the actual Ads result. The only supported edit is one named legacy UA action from Primary to Secondary.

## Operation

The operator binds a verified Ted request and follow-up, original Claude thread and link, client, current owner, complete discussion fingerprint including replies, account and campaign invariants, and an expiry of at most 72 hours. This private configuration stays off Git. The existing Claude session must have written the exact single-save request in its isolated task directory. That request cannot grant authority. The router’s current human approval, owner, expiry and stop checks remain mandatory.

Every five minutes the timer checks the live BasicOps task and the exact conversion and campaign via the read-only Google Ads connector. The full discussion and session checks run at least every 30 minutes while the pilot is healthy and before any browser action. These checks use no model. A new connection to Ted’s task_route_status tool includes ted_supervision for the exact request and thread. This advisory field never authorises an action. The private state.json records changes and verification time. Verified Secondary, BasicOps completion, cancellation, decline, archiving, a guard hold, three consecutive technical failures or the original deadline disable the timer. A closed task is never treated as proof of a conversion change. An ambiguous save permits readback only. A changed discussion, task or account blocks automation. A saved but expired conversation needs verified same-session recovery. The pilot does not replay the original implementation prompt or prolong its lease.

The operator-only console opens a temporary Chrome profile unless the operator has explicitly enrolled this Ads workflow. Sign in by hand if prompted, select the matching account and open the exact conversion. Enter check for a read-only account check, cancel to exit or Return to hand off for the authorised change. The original Return path requires an exact ID, customer and name match and a recognised per-action radio editor with a disabled Save button before selection. Ambiguous layouts require review. The only supported save requires another full check and a durable exclusive reservation. An uncertain response permits readback only. Never remove save.once to retry. Secondary verified is an observed state, not attribution of who changed it. No background process clicks Ads controls.

## Deployment and recovery

Run python3 -B -m unittest locally and node test_browser.cjs on the staged desktop as its own user. The browser fixture intercepts every network request. Stage a root-owned copy from an immutable Git commit in /usr/local/libexec/lhm-ted-ads-pilot/COMMIT. Run python3 -B install.py install PRIVATE_CONFIG from that directory. The installer pins the deployed router source, verifies the live task before activation, preserves the prior server, and rolls back a failed activation. No service outside the pilot is restarted. Existing long-running MCP clients may need to reconnect to load the status field.

Use python3 -B /usr/local/libexec/lhm-ted-ads-pilot/current/pilot.py with status, tick (read-only), probe (inspects authentication availability only) or console (attended login, scoped execution). The pilot never enters credentials or handles a Google challenge. An enrolled console reuses the existing Google session when Google allows it. For rollback, exit any active console then run python3 -B /usr/local/libexec/lhm-ted-ads-pilot/current/install.py rollback as the operator. Checkpoint and save reservation survive removal. Never overwrite a later router release. A rollback does not reverse an Ads edit.

For a running 0.9.107 pilot only, run python3 -B install.py upgrade from the new pinned release. This retains the original deadline, task, approval, checkpoint and save reservation. The installer preserves the previous timer and status implementation in before and restores them on activation failure. Never re-enable polling for a terminal pilot.


## One-hour sessions and the private Ads profile

A browser call lasts up to 60 minutes from launch. Finishing the call, an earlier task deadline or a failed check ends access sooner. The foreground console runs the five-minute read-only checks while it holds the supervisor lock. It rechecks the full authorisation before opening the editor and again before reserving the save. No automatic save occurs on login.

General jobs and probes use disposable profiles. Only the explicitly enrolled console receives a private profile bound to the current configuration. It runs in a dedicated dynamic service account with an operator-only pipe, a private state directory and a service-local Chrome policy. The policy limits navigation to Google Ads and Google sign-in, disables password storage and sync, and leaves Google account permissions unchanged. Treat the profile as sensitive. The authorised human operator can see the live window. Keep the shared display single-operator and trusted. Concurrent bridge jobs are excluded with a shared lock. Never copy cookies or pass this profile to another workflow.

For the approved 0.9.108 to 0.9.110 upgrade, stage the exact release as above. Run python3 -B -m unittest and the offline browser tests. Run the session fixture from the staged directory.

```sh
python3 -B -c "import subprocess, desktop_session as d; subprocess.run(d.command(True, True), check=True)"
```

This fixture denies external networking and uses a disposable home. With separate approval to retain the Google session, run python3 -B install.py enable-ads-profile. The migration checks the old service and launcher, preserves browser restrictions and records the old files. It leaves the timer, router, expiry, approval and checkpoint intact. Verify the installed service, timeout, restricted navigation and read-only status before handing off.

If 0.9.109 stopped on network prefix parsing before a profile was created, use its rollback-ads-profile first and verify 0.9.108 is active. Never reset an existing profile during an upgrade.

To disable reuse, exit the console and run python3 -B install.py rollback-ads-profile from the same immutable release. This restores the prior browser configuration and pilot, leaving the private profile dormant. To revoke the Google session, sign out through Google's device management. Revoke separately before retiring or replacing the profile. Never reassign saved account state to another task.

Version 0.9.111 filters the unsupported Chromium AutomationControlled override that Playwright MCP adds. It leaves Chrome warnings, automation signalling and sandboxing enabled. For the 0.9.110 update, copy the existing root-only rollback files and binding into the verified replacement release while the console and desktop bridge are idle. Verify both bindings against the current configuration under the supervisor lock, then switch the current link atomically. The profile stays in its existing private state directory. Use rollback-ads-profile to disable reuse and restore 0.9.108.

Version 0.9.112 adds the Australian Google sign-in redirect to Ted's private Chrome policy. Chrome matches the exact host over HTTPS on port 443 and uses a case-sensitive path prefix for /accounts/SetSID. Keep real redirects and their parameters out of logs. The offline fixture tests the redirect with synthetic data and rejects unrelated paths, subdomains, HTTP and alternate ports.

The private browser now has a 1408 MiB soft memory limit and a 1664 MiB hard limit. The previous 700 MiB soft limit stalled the Google Ads account selector during direct reclaim. Check memory.events and memory.pressure in the service cgroup if the page becomes unresponsive. The shared browser and one-hour limit are unchanged.

For the 0.9.111 update, follow the immutable release procedure above with both browsers idle. Preserve the binding, deadline, timer and save reservation. To undo just this update, switch the current link back to the verified previous release under both locks while idle. Do not reset the profile or checkpoint.

Version 0.9.113 adds an attended path for the reviewed Settings layout. In the enrolled console, open the approved action, click Settings and expand Action optimisation without changing the selection. Use inspect for a read-only check. The only accepted starting state is primary_ready. The heading and labelled name must both match. The URL and immutable type ID must agree, the source must be Analytics (UA), and the separate panel must contain just the two recognised options and unique Save and Cancel controls.

Type prepare followed by a space and the approved conversion ID. This asks the supervisor to recheck the task, session and live conversion before selecting Secondary in the panel. The initial Save button may already be active in this layout. Check the ID, customer, conversion name, selection and panel on screen. Enter the fresh confirmation phrase shown by the console within two minutes to continue or cancel to stop. The pilot checks the live approval and editor again, then reserves one save before submission. The reservation is final even on timeouts. The five-minute timer only reads. Use the idle, locked switch described above from 0.9.112 and preserve its rollback files.

Version 0.9.114 distinguishes empty fixed dialog containers from actionable dialogs. Modal, focused, populated or interactive dialogs block the attended path. A separate hit test rejects covered controls. The rendered heading must precede the Details and Settings tabs and the matching labelled conversion name must precede the exact type ID. Use the same locked deployment and rollback procedure from 0.9.113.
