
# FleetOne Mobile — Runtime Acceptance

Source/static PASS is not Windows Odoo runtime PASS. Required acceptance after full folder
replacement: clean install/activation; upgrade/idempotency cycle; open all six Search/List/
Form views plus Device Kanban and Sync/GPS analysis; create Device; issue one pairing code;
pair as assigned User; verify access/refresh token rotation/revocation; verify Device
suspend invalidates Sessions; run each authorized owner operation and corresponding denial
without the predecessor role; verify duplicate idempotency returns same Sync item; verify
retry/dead-letter; upload media within/over limit; submit GPS; test own-user and cross-company
rules; run both crons; verify inherited smart buttons and Settings compile.

If runtime fails, use the earliest exact traceback. A proven Mobile-owned failure family
gets at most two bounded correction cycles. Do not patch predecessor addons or Odoo core
without direct evidence.

## Runtime repair acceptance — 19.0.2.0.1

Fresh activation must first prove module import/registry load with no `get_module_resource` ImportError. After install, request `/fleetone/mobile/sw.js` and `/fleetone/mobile/manifest.webmanifest` and verify HTTP 200 plus their expected content types. This specifically closes the Odoo 19 static-resource compatibility defect proven on 2026-08-27.

