# FleetOne Tool Inventory — Source Reconciliation

Authoritative composite: `fleetone(20260822-052821).md`, SHA-256 `1b42e3c8871025ddb29a6c254a39a05706ff000a315c514fe4ffb5a3b22cb76b`.

The original #30 folder contained 15 exported file sections. Three basenames begin with digit `0` and are user-declared backups, so they are excluded. The remaining 12 active files were primarily Odoo tutorial scaffold: commented controller/demo/model/view templates, a base-only manifest and one historical ACL row. The meaningful business source was the intended folder-structure specification plus predecessor ownership contracts already published by Tracker #11.

Decisions:
- historical ACL XML ID: KEEP;
- Tool Inventory serialized-asset intent: KEEP_AND_HARDEN;
- movement/checklist/count intent: KEEP_AND_HARDEN;
- Tool Kit / Tool Assignment intent: MOVE_TO_NAMED_OWNER #31;
- commented public controller/demo/tutorial model: REJECT_WITH_REASON nonfunctional scaffold;
- digit-prefixed basenames: REJECT as backup;
- legacy SQL patterns: REWRITE to Odoo 19 `models.Constraint`.
