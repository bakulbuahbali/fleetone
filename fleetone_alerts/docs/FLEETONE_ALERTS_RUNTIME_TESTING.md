# FleetOne Alerts — Runtime Acceptance

This package is source/static validated only. Real acceptance must run in the user's
Odoo 19 Community Windows environment after replacing the complete addon folder.

Required acceptance: clean install/activation; execute all prepared `fleetone_alerts`
tests; open all seven owned Search/List/Form views; run one manual rule; verify one
source condition creates one Alert and repeated evaluation updates the same dedupe event;
verify cooldown; acknowledge/resolve/reopen/dismiss permissions; verify source drill-down
respects source ACLs; create Activity and queued Email delivery evidence; prepare manual
and scheduled digests; run hourly and daily cron; render both QWeb reports; verify
cross-company isolation; verify a formal `fleetone.compliance.certification` reaching the
configured lead window produces a Certificate-expiry Alert; verify manual source evaluation
rejects cross-company Rule/source combinations; verify a non-Alerts-Manager cannot change
`alerts_bridge_enabled`; then perform at least one upgrade/idempotency cycle.

If runtime fails, consume the earliest exact traceback and fix only the proven
Alerts-owned root-cause family. Preserve all previous architecture/security/preservation
gates. Codex, if used, is limited to two bounded correction cycles per failure family.
Do not patch predecessor addons or Odoo core without direct source/runtime evidence.

