# Scoped Cloud transport candidate

Status: bridge 4d9e52b installed and Funnel activated with explicit approval.
The existing Anthropic Cloud session returned HTTP 200 and one mhealth row.
Its completed task capability is disabled. The steps below document the rollout.

The primary connection's actual grant is exactly webmasters.readonly and its
exact mhealth Search Analytics query succeeded in the VPS preflight.
The agency analytics account consent is active with the same read-only grant,
but its query returns Google 403 insufficient permission for this property.
Use primary account ca_YGvxE2ji9qlM for this pilot. Do not add Google permissions
or substitute another property to make the test pass.

## Exact change requiring deployment approval
Install these modules from one immutable approved feature commit in
/opt/lhm-gsc-cloud/<commit>/, leaving Ted router copies unchanged:
gsc_cloud_readonly.py, gsc_composio_transport.py, gsc_registry.py,
gsc_http_bridge.py, and gsc-cloud-bridge.service.
Replace APPROVED_COMMIT in the unit with that exact commit.
Use systemd DynamicUser and LoadCredential; do not chmod the project key
readable by a shared provider user.

Write root-only gsc-cloud-bridge.json with registry schema_version 1, account
identity primary, its exact account/auth config/user binding, verified status,
and exactly the approved mhealth client/property mapping. Include one enabled
capability for task2227075 / dm2712798, primary identity, fixed mhealth property,
expiry no later than 24 hours after issue and token_sha256 for a newly generated
32-byte random bearer. Keep the bearer separately root-only; never log or put it
in Git, task discussions or a model prompt.

The server binds ONLY 127.0.0.1:8743. To reach it from the Anthropic-managed VM,
the proposed HTTPS proxy is Tailscale Funnel on
hermes-vps.tail84f48c.ts.net:443 to loopback port 8743.
At initial preparation no Serve/Funnel configuration existed. Enabling creates a NEW
internet-reachable authenticated endpoint and needs explicit approval.
Do not change tailnet policy, DNS or existing service ports automatically.

Store only the task-limited bearer in the provider's supported host-scoped
network secret store for hermes-vps.tail84f48c.ts.net, Authorization header.
Do not give the VM the Composio project key or generic Composio tools. Check that
the Cloud environment can reach this exact hostname over HTTPS without a broad
network-policy change. Resume session_01J8xV11izhkLrx1yrFhzsi3; never create another
pilot for a transport retry.

## Verification and rollback
Before public exposure, verify unit sandboxing, owner/modes, exact installed
hashes, localhost connection, unknown bearer rejection, injected property
rejection and unsupported write-route rejection. Run one authorised query from
the SAME Cloud session through /v1/search-analytics. Report actual dates, final
data state, row limit and returned row count separately from VPS preflight.
No GSC site/sitemap writes, site edits or client communication.
Expire/revoke the pilot capability when done.

Rollback: disable/remove only this new bridge unit and its exact Funnel rule,
restore any captured prior proxy configuration, remove the Cloud network-secret
binding, and retain protected audit receipts. Never restart existing workers
or erase their queue/session state. A public HTTPS URL alone is not a verified
Cloud query or finished Ted hosted supervisor.
