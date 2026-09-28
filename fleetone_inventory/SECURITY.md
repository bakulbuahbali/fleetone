# FleetOne Inventory Security

## Roles

- **Inventory Viewer** — read operational inventory information.
- **Inventory User** — operate draft Quick Receive/Return workflows and controlled stock operations.
- **Inventory Auditor** — read-only historical/commercial audit evidence.
- **Inventory Manager** — maintain Part/Bin/Inventory Master policy and post Adjustments; implies Odoo Stock Manager.
- **Inventory Administrator** — Inventory configuration administration; immutable history is still protected.

## Backend invariants

UI `groups`, readonly and invisible expressions are not authorization. Python methods enforce:

- controlled document state transitions;
- immutable posted documents and inventory ledger;
- controlled system snapshots and document-to-picking links;
- Part product/company/code identity after activation/evidence;
- Odoo Product identity changes cannot bypass Part identity locking;
- FleetOne Inventory Locations cannot be disabled while active Inventory Master profiles remain;
- cost snapshots can only change through owner workflows;
- company record rules for all FleetOne-owned persistent transaction models.

Private module-level Python object tokens are used only as in-process capabilities for controlled writes. A normal RPC client cannot serialize or reproduce those objects.

